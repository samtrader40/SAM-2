-- SAM-2 migration 0012: scheduler eligibility and cancellation hardening
BEGIN;

-- A successful test is valid only when it is the latest test for the current
-- endpoint configuration revision. A later failed test revokes prior success.
CREATE OR REPLACE FUNCTION endpoint_has_successful_current_test(
  p_source_id uuid,p_endpoint_id uuid,p_config_revision integer
) RETURNS boolean
LANGUAGE sql STABLE AS $$
  SELECT COALESCE((
    SELECT t.outcome='success'
    FROM source_endpoint_tests t
    WHERE t.source_id=p_source_id AND t.endpoint_id=p_endpoint_id
      AND t.config_revision=p_config_revision
    ORDER BY t.tested_at DESC,t.id DESC
    LIMIT 1
  ),false);
$$;

CREATE OR REPLACE FUNCTION validate_source_endpoint_activation() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE parent_status text;
BEGIN
  IF NEW.lifecycle_state='active' AND NEW.enabled THEN
    SELECT status INTO parent_status FROM sources WHERE id=NEW.source_id;
    IF parent_status NOT IN ('testing','active') THEN
      RAISE EXCEPTION 'Endpoint activation requires a source in testing or active state';
    END IF;
    IF NOT endpoint_has_successful_current_test(NEW.source_id,NEW.id,NEW.config_revision) THEN
      RAISE EXCEPTION 'Endpoint activation requires latest successful test for current config revision';
    END IF;
    IF NOT endpoint_has_clear_governance(NEW.source_id,NEW.id) THEN
      RAISE EXCEPTION 'Endpoint activation requires current cleared effective governance reviews';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

CREATE OR REPLACE FUNCTION validate_source_activation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.status='active' THEN
    IF NEW.owner_label IS NULL OR length(trim(NEW.owner_label))=0 THEN
      RAISE EXCEPTION 'Source activation requires an accountable owner';
    END IF;
    IF NOT source_has_clear_governance(NEW.id) THEN
      RAISE EXCEPTION 'Source activation requires cleared current source governance reviews';
    END IF;
    IF NOT EXISTS (
      SELECT 1 FROM source_endpoints e
      WHERE e.source_id=NEW.id AND e.lifecycle_state='active' AND e.enabled=true
        AND endpoint_has_successful_current_test(e.source_id,e.id,e.config_revision)
        AND endpoint_has_clear_governance(e.source_id,e.id)
    ) THEN
      RAISE EXCEPTION 'Source activation requires at least one tested, policy-cleared active endpoint';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

CREATE OR REPLACE VIEW source_endpoint_scheduling_eligibility AS
SELECT e.id AS endpoint_id, e.source_id, e.endpoint_key, e.adapter_key,
       e.config_revision, e.next_due_at, e.priority, e.poll_interval_seconds,
       e.rate_limit_per_minute, e.timeout_seconds, e.max_response_bytes,
       e.max_pages_per_run
FROM source_endpoints e
JOIN sources s ON s.id=e.source_id
WHERE s.status='active'
  AND e.lifecycle_state='active' AND e.enabled=true
  AND e.operational_hold=false
  AND e.next_due_at <= now()
  AND endpoint_has_successful_current_test(e.source_id,e.id,e.config_revision)
  AND endpoint_has_clear_governance(e.source_id,e.id);

-- Manual enqueue and worker claims use the exact same latest-test predicate.
CREATE OR REPLACE FUNCTION request_manual_source_run(
  p_endpoint_id uuid,p_request_key text,p_actor text,p_reason text
) RETURNS uuid
LANGUAGE plpgsql AS $$
DECLARE ep source_endpoints%ROWTYPE; v_id uuid; v_host text;
BEGIN
  IF p_request_key IS NULL OR length(trim(p_request_key))=0
     OR p_actor IS NULL OR length(trim(p_actor))=0
     OR p_reason IS NULL OR length(trim(p_reason))=0 THEN
    RAISE EXCEPTION 'manual run requires request key, actor, and reason';
  END IF;
  SELECT e.* INTO ep
  FROM source_endpoints e JOIN sources s ON s.id=e.source_id
  WHERE e.id=p_endpoint_id AND s.status='active'
    AND e.lifecycle_state='active' AND e.enabled=true AND e.operational_hold=false
    AND endpoint_has_clear_governance(e.source_id,e.id)
    AND endpoint_has_successful_current_test(e.source_id,e.id,e.config_revision)
  FOR UPDATE OF e;
  IF NOT FOUND THEN RAISE EXCEPTION 'Endpoint is not eligible for manual execution'; END IF;
  v_host := source_endpoint_host(ep.endpoint_url);
  INSERT INTO source_runs(
    source_id,endpoint_id,status,started_at,scheduled_for,available_at,
    adapter_version,parser_version,effective_config,idempotency_key,
    logical_job_key,attempt_number,run_kind,host_key,requested_by,request_reason
  ) VALUES(
    ep.source_id,ep.id,'queued',NULL,now(),now(),ep.parser_version,ep.parser_version,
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
  ) RETURNING id INTO v_id;
  RETURN v_id;
END;
$$;

CREATE OR REPLACE FUNCTION claim_source_run(
  p_worker_id text,p_lease_seconds integer DEFAULT 120
) RETURNS SETOF source_runs
LANGUAGE plpgsql AS $$
DECLARE
  candidate record; host_row source_host_runtime%ROWTYPE;
  v_active integer; v_endpoint_interval integer;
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
    FOR UPDATE OF r SKIP LOCKED LIMIT 25
  LOOP
    IF NOT EXISTS (
      SELECT 1 FROM source_endpoints e JOIN sources s ON s.id=e.source_id
      WHERE e.id=candidate.endpoint_id AND e.source_id=candidate.source_id
        AND s.status='active' AND e.lifecycle_state='active'
        AND e.enabled=true AND e.operational_hold=false
        AND endpoint_has_clear_governance(e.source_id,e.id)
        AND endpoint_has_successful_current_test(e.source_id,e.id,e.config_revision)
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
    SELECT count(*) INTO v_active FROM source_runs r
    WHERE r.status='running' AND r.host_key=candidate.host_key
      AND r.lease_expires_at > v_now;
    IF v_active >= host_row.max_concurrent_runs THEN CONTINUE; END IF;
    PERFORM 1 FROM source_endpoints e
    WHERE e.id=candidate.endpoint_id AND e.next_request_at <= v_now
      AND NOT EXISTS (
        SELECT 1 FROM source_runs active
        WHERE active.endpoint_id=e.id AND active.status='running'
          AND active.lease_expires_at > v_now
      )
    FOR UPDATE OF e;
    IF NOT FOUND THEN CONTINUE; END IF;
    SELECT GREATEST(1,ceil(60.0/rate_limit_per_minute)::integer)
    INTO v_endpoint_interval FROM source_endpoints WHERE id=candidate.endpoint_id;
    UPDATE source_host_runtime
    SET next_request_at=v_now+make_interval(secs => host_row.min_interval_ms/1000.0),
        updated_at=v_now WHERE host_key=candidate.host_key;
    UPDATE source_endpoints
    SET next_request_at=v_now+make_interval(secs => COALESCE(v_endpoint_interval,1)),
        last_attempt_at=v_now,updated_at=v_now WHERE id=candidate.endpoint_id;
    RETURN QUERY
    UPDATE source_runs SET status='running',started_at=v_now,
      lease_owner=p_worker_id,lease_expires_at=v_now+make_interval(secs => p_lease_seconds),
      host_key=candidate.host_key
    WHERE id=candidate.id RETURNING *;
    RETURN;
  END LOOP;
  RETURN;
END;
$$;

-- A cancellation request wins over a success/partial/failure reported after it.
CREATE OR REPLACE FUNCTION finish_source_run(
  p_run_id uuid,p_worker_id text,p_outcome text,
  p_failure_class text DEFAULT NULL,
  p_discovered integer DEFAULT 0,p_captured integer DEFAULT 0,p_failed integer DEFAULT 0,
  p_safe_error text DEFAULT NULL,p_checkpoint jsonb DEFAULT '{}'::jsonb
) RETURNS boolean
LANGUAGE plpgsql AS $$
DECLARE v_endpoint uuid; v_count integer; v_final_outcome text;
BEGIN
  IF p_outcome NOT IN ('succeeded','partial','failed','cancelled')
     OR p_discovered < 0 OR p_captured < 0 OR p_failed < 0
     OR jsonb_typeof(p_checkpoint) <> 'object' THEN
    RAISE EXCEPTION 'invalid run completion payload';
  END IF;
  UPDATE source_runs
  SET status=CASE WHEN cancel_requested_at IS NOT NULL THEN 'cancelled' ELSE p_outcome END,
      finished_at=clock_timestamp(),
      failure_class=CASE WHEN cancel_requested_at IS NOT NULL THEN 'cancelled' ELSE p_failure_class END,
      discovered_count=p_discovered,captured_count=p_captured,failed_count=p_failed,
      safe_error_summary=CASE WHEN cancel_requested_at IS NOT NULL
        THEN COALESCE(cancel_reason,'Cancellation requested') ELSE p_safe_error END,
      checkpoint=p_checkpoint
  WHERE id=p_run_id AND status='running' AND lease_owner=p_worker_id
    AND lease_expires_at > clock_timestamp()
  RETURNING endpoint_id,status INTO v_endpoint,v_final_outcome;
  GET DIAGNOSTICS v_count=ROW_COUNT;
  IF v_count=0 THEN RETURN false; END IF;
  IF v_final_outcome='succeeded' THEN
    UPDATE source_endpoints SET last_success_at=now(),consecutive_failures=0,
      updated_at=now() WHERE id=v_endpoint;
  ELSIF v_final_outcome IN ('failed','partial') THEN
    UPDATE source_endpoints SET consecutive_failures=consecutive_failures+1,
      updated_at=now() WHERE id=v_endpoint;
  END IF;
  RETURN true;
END;
$$;

COMMIT;
