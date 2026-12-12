-- SAM-2 migration 0014: bounded Retry-After support for source run retries
BEGIN;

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
  v_retry_after integer := 0;
  v_retry_after_text text;
BEGIN
  IF p_max_attempts < 1 OR p_base_delay_seconds < 1
     OR p_max_delay_seconds < p_base_delay_seconds
     OR p_max_delay_seconds > 86400 THEN
    RAISE EXCEPTION 'invalid retry policy';
  END IF;

  SELECT * INTO prior FROM source_runs
  WHERE id=p_failed_run_id AND status='failed'
  FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'only failed runs can be retried'; END IF;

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

  -- The worker stores only a parsed, integer Retry-After hint in its run checkpoint.
  -- Treat checkpoint data as untrusted and independently validate/cap it here.
  IF jsonb_typeof(prior.checkpoint)='object'
     AND prior.checkpoint ? 'retry_after_seconds' THEN
    v_retry_after_text := prior.checkpoint->>'retry_after_seconds';
    IF v_retry_after_text ~ '^[0-9]{1,5}$' THEN
      v_retry_after := LEAST(p_max_delay_seconds, v_retry_after_text::integer);
    END IF;
  END IF;
  v_delay := LEAST(p_max_delay_seconds, GREATEST(v_delay, v_retry_after));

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

COMMENT ON FUNCTION retry_source_run(uuid,integer,integer,integer) IS
  'Creates an idempotent retry using exponential backoff and a validated, capped Retry-After checkpoint hint.';

COMMIT;
