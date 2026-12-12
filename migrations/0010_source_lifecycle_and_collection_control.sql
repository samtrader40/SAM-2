-- SAM-2 migration 0010: source lifecycle and collection control-plane integrity
BEGIN;

-- Governance may be scoped to a particular endpoint. Endpoint decisions override
-- source-wide decisions for the same review type.
ALTER TABLE source_reviews
  ADD COLUMN endpoint_id uuid,
  ADD CONSTRAINT fk_source_reviews_endpoint_same_source
    FOREIGN KEY (source_id, endpoint_id)
    REFERENCES source_endpoints(source_id, id) ON DELETE RESTRICT;
CREATE INDEX ix_source_reviews_endpoint_latest
  ON source_reviews(endpoint_id, review_type, reviewed_at DESC)
  WHERE endpoint_id IS NOT NULL;

ALTER TABLE source_endpoints
  ADD COLUMN config_revision integer NOT NULL DEFAULT 1 CHECK (config_revision > 0),
  ADD COLUMN next_due_at timestamptz NOT NULL DEFAULT now(),
  ADD COLUMN last_attempt_at timestamptz,
  ADD COLUMN consecutive_failures integer NOT NULL DEFAULT 0 CHECK (consecutive_failures >= 0),
  ADD COLUMN operational_hold boolean NOT NULL DEFAULT false;

-- Immutable proof of a representative test against a precise endpoint revision.
CREATE TABLE source_endpoint_tests (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_id uuid NOT NULL,
  endpoint_id uuid NOT NULL,
  config_revision integer NOT NULL CHECK (config_revision > 0),
  outcome text NOT NULL CHECK (outcome IN ('success','failure')),
  tested_at timestamptz NOT NULL DEFAULT now(),
  tester_ref text NOT NULL,
  adapter_version text,
  parser_version text,
  http_status integer CHECK (http_status IS NULL OR http_status BETWEEN 100 AND 599),
  content_type text,
  safe_error_summary text,
  evidence_ref text,
  FOREIGN KEY (source_id, endpoint_id)
    REFERENCES source_endpoints(source_id, id) ON DELETE RESTRICT,
  CHECK (length(trim(tester_ref)) > 0),
  CHECK (outcome <> 'success' OR safe_error_summary IS NULL)
);
CREATE INDEX ix_source_endpoint_tests_latest
  ON source_endpoint_tests(endpoint_id, tested_at DESC, id DESC);

CREATE TRIGGER trg_source_endpoint_tests_immutable
BEFORE UPDATE OR DELETE ON source_endpoint_tests
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

-- A review must refer to an endpoint owned by the same source.
CREATE FUNCTION validate_source_review_scope() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.endpoint_id IS NOT NULL AND NOT EXISTS (
    SELECT 1 FROM source_endpoints e
    WHERE e.id=NEW.endpoint_id AND e.source_id=NEW.source_id
  ) THEN
    RAISE EXCEPTION 'Endpoint-scoped review must reference an endpoint of the same source';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_validate_source_review_scope
BEFORE INSERT ON source_reviews
FOR EACH ROW EXECUTE FUNCTION validate_source_review_scope();

-- Every material configuration change invalidates previous test evidence.
CREATE FUNCTION bump_source_endpoint_config_revision() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF ROW(NEW.endpoint_key,NEW.display_name,NEW.endpoint_type,NEW.endpoint_url,
         NEW.access_method,NEW.adapter_key,NEW.parser_key,NEW.parser_version,
         NEW.poll_interval_seconds,NEW.priority,NEW.rate_limit_per_minute,
         NEW.timeout_seconds,NEW.max_response_bytes,NEW.max_pages_per_run,
         NEW.adapter_options,NEW.secret_ref)
     IS DISTINCT FROM
     ROW(OLD.endpoint_key,OLD.display_name,OLD.endpoint_type,OLD.endpoint_url,
         OLD.access_method,OLD.adapter_key,OLD.parser_key,OLD.parser_version,
         OLD.poll_interval_seconds,OLD.priority,OLD.rate_limit_per_minute,
         OLD.timeout_seconds,OLD.max_response_bytes,OLD.max_pages_per_run,
         OLD.adapter_options,OLD.secret_ref) THEN
    NEW.config_revision := OLD.config_revision + 1;
  END IF;
  NEW.updated_at := now();
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_source_endpoint_config_revision
BEFORE UPDATE ON source_endpoints
FOR EACH ROW EXECUTE FUNCTION bump_source_endpoint_config_revision();

-- Lifecycle transitions are explicit. Retired identities are terminal.
CREATE FUNCTION enforce_source_lifecycle_transition() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.status IS NOT DISTINCT FROM OLD.status THEN RETURN NEW; END IF;
  IF OLD.status='retired'
     OR NOT (
       (OLD.status='proposed' AND NEW.status IN ('testing','paused','retired')) OR
       (OLD.status='testing' AND NEW.status IN ('active','degraded','paused','retired')) OR
       (OLD.status='active' AND NEW.status IN ('degraded','paused','retired')) OR
       (OLD.status='degraded' AND NEW.status IN ('testing','active','paused','retired')) OR
       (OLD.status='paused' AND NEW.status IN ('testing','retired'))
     ) THEN
    RAISE EXCEPTION 'Invalid source lifecycle transition: % -> %', OLD.status, NEW.status;
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_source_lifecycle_transition
BEFORE UPDATE OF status ON sources
FOR EACH ROW EXECUTE FUNCTION enforce_source_lifecycle_transition();

CREATE FUNCTION enforce_endpoint_lifecycle_transition() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.lifecycle_state IS NOT DISTINCT FROM OLD.lifecycle_state THEN RETURN NEW; END IF;
  IF OLD.lifecycle_state='retired'
     OR NOT (
       (OLD.lifecycle_state='proposed' AND NEW.lifecycle_state IN ('testing','paused','retired')) OR
       (OLD.lifecycle_state='testing' AND NEW.lifecycle_state IN ('active','degraded','paused','retired')) OR
       (OLD.lifecycle_state='active' AND NEW.lifecycle_state IN ('degraded','paused','retired')) OR
       (OLD.lifecycle_state='degraded' AND NEW.lifecycle_state IN ('testing','active','paused','retired')) OR
       (OLD.lifecycle_state='paused' AND NEW.lifecycle_state IN ('testing','retired'))
     ) THEN
    RAISE EXCEPTION 'Invalid endpoint lifecycle transition: % -> %', OLD.lifecycle_state, NEW.lifecycle_state;
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_endpoint_lifecycle_transition
BEFORE UPDATE OF lifecycle_state ON source_endpoints
FOR EACH ROW EXECUTE FUNCTION enforce_endpoint_lifecycle_transition();

-- Current governance decision: endpoint override first, then source-wide fallback.
CREATE OR REPLACE FUNCTION source_has_clear_governance(p_source_id uuid) RETURNS boolean
LANGUAGE sql STABLE AS $$
  SELECT NOT EXISTS (
    SELECT required.review_type
    FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy'))
      AS required(review_type)
    LEFT JOIN LATERAL (
      SELECT r.outcome, r.next_review_at
      FROM source_reviews r
      WHERE r.source_id=p_source_id AND r.endpoint_id IS NULL
        AND r.review_type=required.review_type
      ORDER BY r.reviewed_at DESC, r.created_at DESC, r.id DESC LIMIT 1
    ) latest ON true
    WHERE latest.outcome IS NULL
       OR latest.outcome NOT IN ('approved','not_applicable')
       OR (latest.next_review_at IS NOT NULL AND latest.next_review_at < now())
  );
$$;

CREATE FUNCTION endpoint_has_clear_governance(p_source_id uuid,p_endpoint_id uuid) RETURNS boolean
LANGUAGE sql STABLE AS $$
  SELECT NOT EXISTS (
    SELECT required.review_type
    FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy'))
      AS required(review_type)
    LEFT JOIN LATERAL (
      SELECT r.outcome, r.next_review_at
      FROM source_reviews r
      WHERE r.source_id=p_source_id AND r.endpoint_id=p_endpoint_id
        AND r.review_type=required.review_type
      ORDER BY r.reviewed_at DESC, r.created_at DESC, r.id DESC LIMIT 1
    ) endpoint_review ON true
    LEFT JOIN LATERAL (
      SELECT r.outcome, r.next_review_at
      FROM source_reviews r
      WHERE r.source_id=p_source_id AND r.endpoint_id IS NULL
        AND r.review_type=required.review_type
      ORDER BY r.reviewed_at DESC, r.created_at DESC, r.id DESC LIMIT 1
    ) source_review ON true
    CROSS JOIN LATERAL (
      SELECT COALESCE(endpoint_review.outcome,source_review.outcome) AS outcome,
             COALESCE(endpoint_review.next_review_at,source_review.next_review_at) AS next_review_at
    ) effective
    WHERE effective.outcome IS NULL
       OR effective.outcome NOT IN ('approved','not_applicable')
       OR (effective.next_review_at IS NOT NULL AND effective.next_review_at < now())
  );
$$;

-- Activation now requires immutable successful test evidence for the current revision.
DROP TRIGGER trg_validate_source_endpoint_activation ON source_endpoints;

CREATE OR REPLACE FUNCTION validate_source_endpoint_activation() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE parent_status text;
BEGIN
  IF NEW.lifecycle_state='active' AND NEW.enabled THEN
    SELECT status INTO parent_status FROM sources WHERE id=NEW.source_id;
    IF parent_status NOT IN ('testing','active') THEN
      RAISE EXCEPTION 'Endpoint activation requires a source in testing or active state';
    END IF;
    IF NOT EXISTS (
      SELECT 1 FROM source_endpoint_tests t
      WHERE t.endpoint_id=NEW.id AND t.source_id=NEW.source_id
        AND t.config_revision=NEW.config_revision AND t.outcome='success'
      ORDER BY t.tested_at DESC, t.id DESC LIMIT 1
    ) THEN
      RAISE EXCEPTION 'Endpoint activation requires successful test evidence for current config revision';
    END IF;
    IF NOT endpoint_has_clear_governance(NEW.source_id,NEW.id) THEN
      RAISE EXCEPTION 'Endpoint activation requires current cleared effective governance reviews';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_source_endpoint_activation
BEFORE INSERT OR UPDATE OF lifecycle_state,enabled,source_id ON source_endpoints
FOR EACH ROW EXECUTE FUNCTION validate_source_endpoint_activation();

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
        AND EXISTS (
          SELECT 1 FROM source_endpoint_tests t
          WHERE t.endpoint_id=e.id AND t.source_id=e.source_id
            AND t.config_revision=e.config_revision AND t.outcome='success'
        )
        AND endpoint_has_clear_governance(e.source_id,e.id)
    ) THEN
      RAISE EXCEPTION 'Source activation requires at least one tested, policy-cleared active endpoint';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

-- Scheduler idempotency and worker lease metadata.
ALTER TABLE source_runs
  ADD COLUMN idempotency_key text,
  ADD COLUMN attempt_number integer NOT NULL DEFAULT 1 CHECK (attempt_number > 0),
  ADD COLUMN failure_class text,
  ADD COLUMN lease_owner text,
  ADD COLUMN lease_expires_at timestamptz,
  ADD COLUMN requested_by text,
  ADD COLUMN request_reason text,
  ADD CONSTRAINT uq_source_runs_idempotency_key UNIQUE (idempotency_key),
  ADD CONSTRAINT ck_source_runs_lease_pair
    CHECK ((lease_owner IS NULL) = (lease_expires_at IS NULL)),
  ADD CONSTRAINT ck_source_runs_terminal_time
    CHECK (status IN ('queued','running') OR finished_at IS NOT NULL);

CREATE INDEX ix_source_runs_claim_queue
  ON source_runs(status, started_at)
  WHERE status='queued';
CREATE INDEX ix_source_runs_expired_leases
  ON source_runs(lease_expires_at)
  WHERE status='running';

CREATE FUNCTION enforce_source_run_state_transition() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.status=OLD.status THEN RETURN NEW; END IF;
  IF NOT (
    (OLD.status='queued' AND NEW.status IN ('running','cancelled','failed')) OR
    (OLD.status='running' AND NEW.status IN ('succeeded','partial','failed','cancelled'))
  ) THEN
    RAISE EXCEPTION 'Invalid source run state transition: % -> %', OLD.status, NEW.status;
  END IF;
  IF NEW.status IN ('succeeded','partial','failed','cancelled') THEN
    NEW.finished_at := COALESCE(NEW.finished_at,now());
    NEW.lease_owner := NULL;
    NEW.lease_expires_at := NULL;
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_source_run_state_transition
BEFORE UPDATE OF status ON source_runs
FOR EACH ROW EXECUTE FUNCTION enforce_source_run_state_transition();

-- Read-only eligibility projection. Adapter availability, URL safety, and host budgets
-- are rechecked by the application at claim and immediately before network access.
CREATE VIEW source_endpoint_scheduling_eligibility AS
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
  AND EXISTS (
    SELECT 1 FROM source_endpoint_tests t
    WHERE t.endpoint_id=e.id AND t.source_id=e.source_id
      AND t.config_revision=e.config_revision AND t.outcome='success'
  )
  AND endpoint_has_clear_governance(e.source_id,e.id);

COMMIT;
