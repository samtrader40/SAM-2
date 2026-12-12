-- SAM-2 migration 0009: normalized source endpoints and governance
BEGIN;

ALTER TABLE sources
  ADD COLUMN discovery_topics text[] NOT NULL DEFAULT ARRAY[]::text[];

-- Retain legacy entry_points for compatibility during migration; new configuration
-- is managed exclusively through source_endpoints.
COMMENT ON COLUMN sources.entry_points IS
  'Legacy compatibility field. New endpoint configuration belongs in source_endpoints.';

CREATE TABLE source_endpoints (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id uuid NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
    endpoint_key text NOT NULL,
    display_name text NOT NULL,
    endpoint_type text NOT NULL
      CHECK (endpoint_type IN ('api','rss','atom','dataset','sitemap','web_page','other')),
    endpoint_url text NOT NULL,
    access_method text NOT NULL
      CHECK (access_method IN ('public_api','rss_atom','download','static_html','browser_rendered','manual')),
    adapter_key text NOT NULL,
    parser_key text,
    parser_version text,
    lifecycle_state text NOT NULL DEFAULT 'proposed'
      CHECK (lifecycle_state IN ('proposed','testing','active','degraded','paused','retired')),
    enabled boolean NOT NULL DEFAULT false,
    poll_interval_seconds integer NOT NULL DEFAULT 3600 CHECK (poll_interval_seconds BETWEEN 60 AND 2592000),
    priority smallint NOT NULL DEFAULT 100 CHECK (priority BETWEEN 1 AND 1000),
    rate_limit_per_minute integer NOT NULL DEFAULT 6 CHECK (rate_limit_per_minute BETWEEN 1 AND 600),
    timeout_seconds integer NOT NULL DEFAULT 30 CHECK (timeout_seconds BETWEEN 1 AND 300),
    max_response_bytes bigint NOT NULL DEFAULT 5242880 CHECK (max_response_bytes BETWEEN 1024 AND 104857600),
    max_pages_per_run integer NOT NULL DEFAULT 20 CHECK (max_pages_per_run BETWEEN 1 AND 10000),
    etag text,
    last_modified text,
    checkpoint jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(checkpoint)='object'),
    adapter_options jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(adapter_options)='object'),
    secret_ref text,
    last_tested_at timestamptz,
    last_success_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (source_id, endpoint_key),
    UNIQUE (source_id, id),
    CHECK (length(trim(endpoint_key)) > 0),
    CHECK (length(trim(display_name)) > 0),
    CHECK (length(trim(endpoint_url)) > 0),
    CHECK (length(trim(adapter_key)) > 0),
    CHECK (endpoint_url ~ '^https?://')
);

CREATE INDEX ix_source_endpoints_schedule
  ON source_endpoints(lifecycle_state, enabled, priority, poll_interval_seconds);
CREATE INDEX ix_source_endpoints_source
  ON source_endpoints(source_id, lifecycle_state);

CREATE TABLE source_reviews (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id uuid NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
    review_type text NOT NULL
      CHECK (review_type IN ('terms','robots','privacy','copyright','access_policy')),
    outcome text NOT NULL
      CHECK (outcome IN ('approved','restricted','rejected','unknown','not_applicable')),
    reviewed_at timestamptz NOT NULL DEFAULT now(),
    reviewer_ref text NOT NULL,
    evidence_url text,
    evidence_ref text,
    notes text,
    next_review_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (length(trim(reviewer_ref)) > 0),
    CHECK (evidence_url IS NULL OR evidence_url ~ '^https?://')
);

CREATE INDEX ix_source_reviews_latest
  ON source_reviews(source_id, review_type, reviewed_at DESC);

ALTER TABLE source_runs
  ADD COLUMN endpoint_id uuid,
  ADD COLUMN effective_config jsonb NOT NULL DEFAULT '{}'::jsonb
    CHECK (jsonb_typeof(effective_config)='object'),
  ADD CONSTRAINT fk_source_runs_endpoint_same_source
    FOREIGN KEY (source_id, endpoint_id)
    REFERENCES source_endpoints(source_id, id) ON DELETE RESTRICT;

CREATE INDEX ix_source_runs_endpoint_started
  ON source_runs(endpoint_id, started_at DESC)
  WHERE endpoint_id IS NOT NULL;

-- An endpoint can be activated only after it has been tested and the parent source
-- has the required current governance decisions.
CREATE FUNCTION source_has_clear_governance(p_source_id uuid) RETURNS boolean
LANGUAGE sql STABLE AS $$
  SELECT NOT EXISTS (
    SELECT required.review_type
    FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy'))
      AS required(review_type)
    LEFT JOIN LATERAL (
      SELECT r.outcome
      FROM source_reviews r
      WHERE r.source_id=p_source_id
        AND r.review_type=required.review_type
      ORDER BY r.reviewed_at DESC, r.created_at DESC, r.id DESC
      LIMIT 1
    ) latest ON true
    WHERE latest.outcome IS NULL
       OR latest.outcome NOT IN ('approved','not_applicable')
  );
$$;

CREATE FUNCTION validate_source_endpoint_activation() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  parent_status text;
BEGIN
  IF NEW.lifecycle_state='active' AND NEW.enabled THEN
    SELECT status INTO parent_status FROM sources WHERE id=NEW.source_id;
    IF parent_status NOT IN ('testing','active') THEN
      RAISE EXCEPTION 'Endpoint activation requires a source in testing or active state';
    END IF;
    IF NEW.last_tested_at IS NULL THEN
      RAISE EXCEPTION 'Endpoint activation requires a successful representative test timestamp';
    END IF;
    IF NOT source_has_clear_governance(NEW.source_id) THEN
      RAISE EXCEPTION 'Endpoint activation requires cleared current source governance reviews';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_source_endpoint_activation
BEFORE INSERT OR UPDATE ON source_endpoints
FOR EACH ROW EXECUTE FUNCTION validate_source_endpoint_activation();

CREATE FUNCTION validate_source_activation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.status='active' THEN
    IF NEW.owner_label IS NULL OR length(trim(NEW.owner_label))=0 THEN
      RAISE EXCEPTION 'Source activation requires an accountable owner';
    END IF;
    IF NOT source_has_clear_governance(NEW.id) THEN
      RAISE EXCEPTION 'Source activation requires cleared current governance reviews';
    END IF;
    IF NOT EXISTS (
      SELECT 1 FROM source_endpoints e
      WHERE e.source_id=NEW.id
        AND e.lifecycle_state='active'
        AND e.enabled=true
        AND e.last_tested_at IS NOT NULL
    ) THEN
      RAISE EXCEPTION 'Source activation requires at least one tested active endpoint';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_source_activation
BEFORE INSERT OR UPDATE OF status ON sources
FOR EACH ROW EXECUTE FUNCTION validate_source_activation();

-- Governance evidence is append-only. Corrections are new review events.
CREATE TRIGGER trg_source_reviews_immutable
BEFORE UPDATE OR DELETE ON source_reviews
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

COMMIT;
