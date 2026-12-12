-- SAM-2 migration 0013: idempotent retry orchestration
BEGIN;

-- Make retry creation safe when scheduler replicas process the same failed run.
CREATE OR REPLACE FUNCTION retry_source_run(
  p_failed_run_id uuid,p_max_attempts integer DEFAULT 5,
  p_base_delay_seconds integer DEFAULT 30,p_max_delay_seconds integer DEFAULT 3600
) RETURNS uuid
LANGUAGE plpgsql AS $$
DECLARE
  prior source_runs%ROWTYPE;
  v_new_id uuid;
  v_existing_id uuid;
  v_next_attempt integer;
  v_delay integer;
BEGIN
  IF p_max_attempts < 1 OR p_base_delay_seconds < 1 OR p_max_delay_seconds < p_base_delay_seconds THEN
    RAISE EXCEPTION 'invalid retry policy';
  END IF;

  SELECT * INTO prior FROM source_runs
  WHERE id=p_failed_run_id AND status='failed'
  FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'only failed runs can be retried'; END IF;

  -- A prior invocation may already have created the next attempt.
  SELECT id INTO v_existing_id FROM source_runs
  WHERE parent_run_id=prior.id AND run_kind='retry'
  ORDER BY attempt_number DESC LIMIT 1;
  IF v_existing_id IS NOT NULL THEN RETURN v_existing_id; END IF;

  IF prior.failure_class NOT IN ('transient_network','timeout','rate_limited','worker_lease_expired') THEN
    RAISE EXCEPTION 'failure class is not retryable';
  END IF;
  v_next_attempt := prior.attempt_number+1;
  IF v_next_attempt > p_max_attempts THEN RETURN NULL; END IF;
  IF prior.logical_job_key IS NULL THEN RAISE EXCEPTION 'run has no logical job key'; END IF;
  v_delay := LEAST(p_max_delay_seconds,
    p_base_delay_seconds * (2 ^ LEAST(prior.attempt_number-1,10))::integer);

  INSERT INTO source_runs(
    source_id,endpoint_id,status,started_at,scheduled_for,available_at,
    adapter_version,parser_version,effective_config,idempotency_key,logical_job_key,
    attempt_number,parent_run_id,run_kind,host_key,requested_by,request_reason
  )
  VALUES(
    prior.source_id,prior.endpoint_id,'queued',NULL,now(),
    now()+make_interval(secs => v_delay),
    prior.adapter_version,prior.parser_version,prior.effective_config,
    prior.logical_job_key||':attempt:'||v_next_attempt,prior.logical_job_key,
    v_next_attempt,prior.id,'retry',prior.host_key,prior.requested_by,prior.request_reason
  )
  RETURNING id INTO v_new_id;
  RETURN v_new_id;
END;
$$;

-- Scheduler maintenance: recover expired leases, then create at most one next
-- attempt for each retryable failed run. Row locks coordinate multiple schedulers.
CREATE FUNCTION process_source_run_retries(
  p_limit integer DEFAULT 100,p_max_attempts integer DEFAULT 5,
  p_base_delay_seconds integer DEFAULT 30,p_max_delay_seconds integer DEFAULT 3600
) RETURNS integer
LANGUAGE plpgsql AS $$
DECLARE
  failed_run record;
  v_retry_id uuid;
  v_total integer := 0;
BEGIN
  IF p_limit < 1 OR p_limit > 1000 THEN
    RAISE EXCEPTION 'retry processing limit must be between 1 and 1000';
  END IF;
  FOR failed_run IN
    SELECT r.id
    FROM source_runs r
    WHERE r.status='failed'
      AND r.failure_class IN ('transient_network','timeout','rate_limited','worker_lease_expired')
      AND r.logical_job_key IS NOT NULL
      AND r.attempt_number < p_max_attempts
      AND NOT EXISTS (SELECT 1 FROM source_runs child WHERE child.parent_run_id=r.id)
    ORDER BY r.finished_at,r.id
    FOR UPDATE OF r SKIP LOCKED
    LIMIT p_limit
  LOOP
    v_retry_id := retry_source_run(failed_run.id,p_max_attempts,
                                   p_base_delay_seconds,p_max_delay_seconds);
    IF v_retry_id IS NOT NULL THEN v_total := v_total+1; END IF;
  END LOOP;
  RETURN v_total;
END;
$$;

COMMIT;
