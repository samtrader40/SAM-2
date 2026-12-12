-- SAM-2 migration 0011: scheduler, worker claims, host budgets, retries and recovery
BEGIN;

-- Queued runs are not running yet. started_at is populated only on worker claim.
ALTER TABLE source_runs
  ALTER COLUMN started_at DROP NOT NULL,
  ALTER COLUMN started_at DROP DEFAULT,
  ADD COLUMN logical_job_key text,
  ADD COLUMN parent_run_id uuid REFERENCES source_runs(id) ON DELETE RESTRICT,
  ADD COLUMN run_kind text NOT NULL DEFAULT 'scheduled'
    CHECK (run_kind IN ('scheduled','manual','retry')),
  ADD COLUMN scheduled_for timestamptz,
  ADD COLUMN available_at timestamptz NOT NULL DEFAULT now(),
  ADD COLUMN host_key text,
  ADD COLUMN cancel_requested_at timestamptz,
  ADD COLUMN cancel_reason text,
  ADD CONSTRAINT ck_source_run_kind_logical_key
    CHECK (logical_job_key IS NULL OR length(trim(logical_job_key)) > 0);

-- Existing rows remain valid; all new scheduler-created runs have both keys.
CREATE UNIQUE INDEX uq_source_runs_logical_attempt
  ON source_runs(logical_job_key, attempt_number)
  WHERE logical_job_key IS NOT NULL;

ALTER TABLE source_endpoints
  ADD COLUMN next_request_at timestamptz NOT NULL DEFAULT '-infinity'::timestamptz;

CREATE TABLE source_host_runtime (
  host_key text PRIMARY KEY,
  max_concurrent_runs integer NOT NULL DEFAULT 1 CHECK (max_concurrent_runs BETWEEN 1 AND 100),
  min_interval_ms integer NOT NULL DEFAULT 1000 CHECK (min_interval_ms BETWEEN 0 AND 3600000),
  next_request_at timestamptz NOT NULL DEFAULT '-infinity'::timestamptz,
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (length(trim(host_key)) > 0)
);

CREATE INDEX ix_source_runs_available_queue
  ON source_runs(available_at, created_at)
  WHERE status='queued';

CREATE INDEX ix_source_runs_host_active
  ON source_runs(host_key, lease_expires_at)
  WHERE status='running';

-- Deterministic host extraction is only a scheduling key. Application workers must
-- still resolve DNS and validate every address and redirect immediately before fetch.
CREATE FUNCTION source_endpoint_host(p_url text) RETURNS text
LANGUAGE sql IMMUTABLE STRICT AS $$
  SELECT lower(regexp_replace(p_url, '^https?://([^/:?#]+).*$','\1','i'));
$$;

-- Enqueue one catch-up run per endpoint schedule slot. Locking the endpoint row
-- prevents two scheduler processes from creating the same slot concurrently.
CREATE FUNCTION enqueue_due_source_runs(
  p_batch_size integer DEFAULT 50,
  p_jitter_seconds integer DEFAULT 30
) RETURNS integer
LANGUAGE plpgsql AS $$
DECLARE
  ep record;
  v_host text;
  v_slot text;
  v_inserted integer;
  v_total integer := 0;
  v_next_due timestamptz;
BEGIN
  IF p_batch_size < 1 OR p_batch_size > 500 THEN
    RAISE EXCEPTION 'batch size must be between 1 and 500';
  END IF;
  IF p_jitter_seconds < 0 OR p_jitter_seconds > 300 THEN
    RAISE EXCEPTION 'jitter seconds must be between 0 and 300';
  END IF;

  FOR ep IN
    SELECT e.*
    FROM source_endpoint_scheduling_eligibility eligible
    JOIN source_endpoints e ON e.id=eligible.endpoint_id
    ORDER BY e.next_due_at, e.priority DESC, e.id
    FOR UPDATE OF e SKIP LOCKED
    LIMIT p_batch_size
  LOOP
    v_host := source_endpoint_host(ep.endpoint_url);
    v_slot := 'schedule:' || ep.id::text || ':' ||
      to_char(ep.next_due_at AT TIME ZONE 'UTC','YYYYMMDD"T"HH24MISS.US"Z"');

    INSERT INTO source_runs(
      source_id,endpoint_id,status,started_at,scheduled_for,available_at,
      adapter_version,parser_version,effective_config,idempotency_key,
      logical_job_key,attempt_number,run_kind,host_key
    )
    VALUES(
      ep.source_id,ep.id,'queued',NULL,ep.next_due_at,GREATEST(now(),ep.next_due_at),
      ep.parser_version,ep.parser_version,
      jsonb_build_object(
        'endpoint_url',ep.endpoint_url,
        'endpoint_type',ep.endpoint_type,
        'access_method',ep.access_method,
        'adapter_key',ep.adapter_key,
        'parser_key',ep.parser_key,
        'parser_version',ep.parser_version,
        'config_revision',ep.config_revision,
        'poll_interval_seconds',ep.poll_interval_seconds,
        'rate_limit_per_minute',ep.rate_limit_per_minute,
        'timeout_seconds',ep.timeout_seconds,
        'max_response_bytes',ep.max_response_bytes,
        'max_pages_per_run',ep.max_pages_per_run,
        'adapter_options',ep.adapter_options,
        'secret_ref',ep.secret_ref
      ),
      v_slot || ':attempt:1',v_slot,1,'scheduled',v_host
    )
    ON CONFLICT (idempotency_key) DO NOTHING;

    GET DIAGNOSTICS v_inserted = ROW_COUNT;
    IF v_inserted=1 THEN
      v_next_due := GREATEST(ep.next_due_at,now())
        + make_interval(secs => ep.poll_interval_seconds
          + CASE WHEN p_jitter_seconds=0 THEN 0
            ELSE mod(abs(hashtextextended(ep.id::text,0)),p_jitter_seconds+1)::integer END);
      UPDATE source_endpoints
      SET next_due_at=v_next_due,last_attempt_at=now(),updated_at=now()
      WHERE id=ep.id;
      v_total := v_total + 1;
    END IF;
  END LOOP;
  RETURN v_total;
END;
$$;

-- Manual runs bypass cadence only; never bypass lifecycle, governance, test,
-- operational-hold, or adapter-registration checks. URL safety remains a worker gate.
CREATE FUNCTION request_manual_source_run(
  p_endpoint_id uuid,
  p_request_key text,
  p_actor text,
  p_reason text
) RETURNS uuid
LANGUAGE plpgsql AS $$
DECLARE
  ep source_endpoints%ROWTYPE;
  v_id uuid;
  v_host text;
BEGIN
  IF p_request_key IS NULL OR length(trim(p_request_key))=0
     OR p_actor IS NULL OR length(trim(p_actor))=0
     OR p_reason IS NULL OR length(trim(p_reason))=0 THEN
    RAISE EXCEPTION 'manual run requires request key, actor, and reason';
  END IF;

  SELECT e.* INTO ep
  FROM source_endpoints e
  JOIN sources s ON s.id=e.source_id
  WHERE e.id=p_endpoint_id
    AND s.status='active' AND e.lifecycle_state='active'
    AND e.enabled=true AND e.operational_hold=false
    AND endpoint_has_clear_governance(e.source_id,e.id)
    AND EXISTS (
      SELECT 1 FROM source_endpoint_tests t
      WHERE t.endpoint_id=e.id AND t.config_revision=e.config_revision AND t.outcome='success'
    )
  FOR UPDATE OF e;

  IF NOT FOUND THEN
    RAISE EXCEPTION 'Endpoint is not eligible for manual execution';
  END IF;

  v_host := source_endpoint_host(ep.endpoint_url);
  INSERT INTO source_runs(
    source_id,endpoint_id,status,started_at,scheduled_for,available_at,
    adapter_version,parser_version,effective_config,idempotency_key,
    logical_job_key,attempt_number,run_kind,host_key,requested_by,request_reason
  )
  VALUES(
    ep.source_id,ep.id,'queued',NULL,now(),now(),
    ep.parser_version,ep.parser_version,
    jsonb_build_object(
      'endpoint_url',ep.endpoint_url,'endpoint_type',ep.endpoint_type,
      'access_method',ep.access_method,'adapter_key',ep.adapter_key,
      'parser_key',ep.parser_key,'parser_version',ep.parser_version,
      'config_revision',ep.config_revision,'poll_interval_seconds',ep.poll_interval_seconds,
      'rate_limit_per_minute',ep.rate_limit_per_minute,'timeout_seconds',ep.timeout_seconds,
      'max_response_bytes',ep.max_response_bytes,'max_pages_per_run',ep.max_pages_per_run,
      'adapter_options',ep.adapter_options,'secret_ref',ep.secret_ref
    ),
    'manual:'||p_request_key||':attempt:1','manual:'||p_request_key,1,'manual',v_host,p_actor,p_reason
  )
  RETURNING id INTO v_id;
  RETURN v_id;
END;
$$;

-- Claim a single run atomically. Host row locking serializes cross-endpoint budget
-- checks. No transaction is held while the worker performs network I/O.
CREATE FUNCTION claim_source_run(
  p_worker_id text,
  p_lease_seconds integer DEFAULT 120
) RETURNS SETOF source_runs
LANGUAGE plpgsql AS $$
DECLARE
  candidate record;
  host_row source_host_runtime%ROWTYPE;
  v_active integer;
  v_endpoint_interval integer;
  v_now timestamptz := clock_timestamp();
BEGIN
  IF p_worker_id IS NULL OR length(trim(p_worker_id))=0
     OR p_lease_seconds < 15 OR p_lease_seconds > 3600 THEN
    RAISE EXCEPTION 'valid worker id and lease duration (15..3600 seconds) required';
  END IF;

  FOR candidate IN
    SELECT r.id,r.endpoint_id,r.host_key,r.source_id
    FROM source_runs r
    WHERE r.status='queued' AND r.available_at <= v_now
      AND r.cancel_requested_at IS NULL
    ORDER BY r.available_at,r.created_at,r.id
    FOR UPDATE OF r SKIP LOCKED
    LIMIT 25
  LOOP
    -- Recheck all mutable policy and lifecycle gates immediately before claim.
    IF NOT EXISTS (
      SELECT 1 FROM source_endpoints e JOIN sources s ON s.id=e.source_id
      WHERE e.id=candidate.endpoint_id AND e.source_id=candidate.source_id
        AND s.status='active' AND e.lifecycle_state='active'
        AND e.enabled=true AND e.operational_hold=false
        AND endpoint_has_clear_governance(e.source_id,e.id)
        AND EXISTS (
          SELECT 1 FROM source_endpoint_tests t
          WHERE t.endpoint_id=e.id AND t.config_revision=e.config_revision AND t.outcome='success'
        )
    ) THEN
      UPDATE source_runs SET status='cancelled',
        safe_error_summary='Cancelled: endpoint no longer meets execution eligibility'
      WHERE id=candidate.id;
      CONTINUE;
    END IF;

    INSERT INTO source_host_runtime(host_key) VALUES(candidate.host_key)
    ON CONFLICT(host_key) DO NOTHING;
    SELECT * INTO host_row FROM source_host_runtime
    WHERE host_key=candidate.host_key FOR UPDATE;

    IF host_row.next_request_at > v_now THEN CONTINUE; END IF;

    SELECT count(*) INTO v_active
    FROM source_runs r
    WHERE r.status='running' AND r.host_key=candidate.host_key
      AND r.lease_expires_at > v_now;

    IF v_active >= host_row.max_concurrent_runs THEN CONTINUE; END IF;

    -- Endpoint serialization and endpoint-specific request spacing.
    PERFORM 1 FROM source_endpoints e
    WHERE e.id=candidate.endpoint_id
      AND e.next_request_at <= v_now
      AND NOT EXISTS (
        SELECT 1 FROM source_runs active
        WHERE active.endpoint_id=e.id AND active.status='running'
          AND active.lease_expires_at > v_now
      )
    FOR UPDATE OF e;
    IF NOT FOUND THEN CONTINUE; END IF;

    SELECT GREATEST(1,ceil(60.0/rate_limit_per_minute)::integer)
    INTO v_endpoint_interval
    FROM source_endpoints WHERE id=candidate.endpoint_id;

    UPDATE source_host_runtime
    SET next_request_at=v_now + make_interval(secs => host_row.min_interval_ms/1000.0),
        updated_at=v_now
    WHERE host_key=candidate.host_key;

    UPDATE source_endpoints
    SET next_request_at=v_now + make_interval(secs => COALESCE(v_endpoint_interval,1)),
        last_attempt_at=v_now,updated_at=v_now
    WHERE id=candidate.endpoint_id;

    RETURN QUERY
    UPDATE source_runs
    SET status='running',started_at=v_now,lease_owner=p_worker_id,
        lease_expires_at=v_now + make_interval(secs => p_lease_seconds),
        host_key=candidate.host_key
    WHERE id=candidate.id
    RETURNING *;
    RETURN;
  END LOOP;
  RETURN;
END;
$$;

CREATE FUNCTION renew_source_run_lease(
  p_run_id uuid,p_worker_id text,p_lease_seconds integer DEFAULT 120
) RETURNS boolean
LANGUAGE plpgsql AS $$
DECLARE v_count integer;
BEGIN
  IF p_lease_seconds < 15 OR p_lease_seconds > 3600 THEN
    RAISE EXCEPTION 'lease duration must be between 15 and 3600 seconds';
  END IF;
  UPDATE source_runs
  SET lease_expires_at=clock_timestamp()+make_interval(secs => p_lease_seconds)
  WHERE id=p_run_id AND status='running' AND lease_owner=p_worker_id
    AND lease_expires_at > clock_timestamp()
    AND cancel_requested_at IS NULL;
  GET DIAGNOSTICS v_count=ROW_COUNT;
  RETURN v_count=1;
END;
$$;

CREATE FUNCTION source_run_cancellation_requested(p_run_id uuid,p_worker_id text)
RETURNS boolean
LANGUAGE sql STABLE AS $$
  SELECT EXISTS (
    SELECT 1 FROM source_runs
    WHERE id=p_run_id AND status='running' AND lease_owner=p_worker_id
      AND (cancel_requested_at IS NOT NULL OR NOT EXISTS (
        SELECT 1 FROM source_endpoints e JOIN sources s ON s.id=e.source_id
        WHERE e.id=source_runs.endpoint_id AND s.status='active'
          AND e.lifecycle_state='active' AND e.enabled=true
          AND e.operational_hold=false
          AND endpoint_has_clear_governance(e.source_id,e.id)
      ))
  );
$$;

CREATE FUNCTION request_source_run_cancellation(p_run_id uuid,p_reason text)
RETURNS text
LANGUAGE plpgsql AS $$
DECLARE v_status text;
BEGIN
  UPDATE source_runs
  SET status=CASE WHEN status='queued' THEN 'cancelled' ELSE status END,
      cancel_requested_at=now(),cancel_reason=p_reason,
      safe_error_summary=CASE WHEN status='queued' THEN 'Cancelled before worker claim' ELSE safe_error_summary END
  WHERE id=p_run_id AND status IN ('queued','running')
  RETURNING status INTO v_status;
  RETURN v_status;
END;
$$;

CREATE FUNCTION finish_source_run(
  p_run_id uuid,p_worker_id text,p_outcome text,
  p_failure_class text DEFAULT NULL,
  p_discovered integer DEFAULT 0,p_captured integer DEFAULT 0,p_failed integer DEFAULT 0,
  p_safe_error text DEFAULT NULL,p_checkpoint jsonb DEFAULT '{}'::jsonb
) RETURNS boolean
LANGUAGE plpgsql AS $$
DECLARE
  v_endpoint uuid;
  v_status text;
  v_count integer;
BEGIN
  IF p_outcome NOT IN ('succeeded','partial','failed','cancelled')
     OR p_discovered < 0 OR p_captured < 0 OR p_failed < 0
     OR jsonb_typeof(p_checkpoint) <> 'object' THEN
    RAISE EXCEPTION 'invalid run completion payload';
  END IF;

  UPDATE source_runs
  SET status=p_outcome,finished_at=clock_timestamp(),failure_class=p_failure_class,
      discovered_count=p_discovered,captured_count=p_captured,failed_count=p_failed,
      safe_error_summary=p_safe_error,checkpoint=p_checkpoint
  WHERE id=p_run_id AND status='running' AND lease_owner=p_worker_id
    AND lease_expires_at > clock_timestamp()
  RETURNING endpoint_id INTO v_endpoint;
  GET DIAGNOSTICS v_count=ROW_COUNT;
  IF v_count=0 THEN RETURN false; END IF;

  IF p_outcome='succeeded' THEN
    UPDATE source_endpoints SET last_success_at=now(),consecutive_failures=0,
      updated_at=now() WHERE id=v_endpoint;
  ELSIF p_outcome IN ('failed','partial') THEN
    UPDATE source_endpoints SET consecutive_failures=consecutive_failures+1,
      updated_at=now() WHERE id=v_endpoint;
  END IF;
  RETURN true;
END;
$$;

-- Retry is a new immutable attempt under the same logical job. Only transient
-- failure classes may be retried; forbidden/policy/unsafe outcomes are terminal.
CREATE FUNCTION retry_source_run(
  p_failed_run_id uuid,p_max_attempts integer DEFAULT 5,
  p_base_delay_seconds integer DEFAULT 30,p_max_delay_seconds integer DEFAULT 3600
) RETURNS uuid
LANGUAGE plpgsql AS $$
DECLARE
  prior source_runs%ROWTYPE;
  v_new_id uuid;
  v_next_attempt integer;
  v_delay integer;
BEGIN
  SELECT * INTO prior FROM source_runs
  WHERE id=p_failed_run_id AND status='failed'
  FOR UPDATE;
  IF NOT FOUND THEN RAISE EXCEPTION 'only failed runs can be retried'; END IF;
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

-- Recover expired workers without reviving the same run row. Recovery produces a
-- terminal failed attempt; retry_source_run creates a separately auditable attempt.
CREATE FUNCTION recover_expired_source_run_leases(p_limit integer DEFAULT 100)
RETURNS integer
LANGUAGE plpgsql AS $$
DECLARE v_count integer;
BEGIN
  WITH expired AS (
    SELECT id FROM source_runs
    WHERE status='running' AND lease_expires_at < clock_timestamp()
    ORDER BY lease_expires_at
    FOR UPDATE SKIP LOCKED
    LIMIT p_limit
  )
  UPDATE source_runs r
  SET status='failed',failure_class='worker_lease_expired',
      safe_error_summary='Worker lease expired; execution outcome is unknown',
      finished_at=clock_timestamp(),lease_owner=NULL,lease_expires_at=NULL
  FROM expired
  WHERE r.id=expired.id;
  GET DIAGNOSTICS v_count=ROW_COUNT;
  RETURN v_count;
END;
$$;

CREATE VIEW source_run_operations AS
SELECT r.id,r.source_id,r.endpoint_id,r.status,r.run_kind,r.attempt_number,
       r.parent_run_id,r.scheduled_for,r.available_at,r.started_at,r.finished_at,
       r.lease_owner,r.lease_expires_at,r.failure_class,r.discovered_count,
       r.captured_count,r.failed_count,r.host_key,r.cancel_requested_at,
       CASE
         WHEN r.status='queued' AND r.available_at>now() THEN 'waiting_retry_or_schedule'
         WHEN r.status='queued' THEN 'ready'
         WHEN r.status='running' AND r.lease_expires_at<now() THEN 'lease_expired'
         WHEN r.status='running' THEN 'in_progress'
         ELSE r.status
       END AS operational_state
FROM source_runs r;

COMMIT;
