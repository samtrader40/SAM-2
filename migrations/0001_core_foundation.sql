-- SAM-2 PostgreSQL migration 0001: core foundation
-- Requires PostgreSQL 15+. Apply with a migration role, never the runtime role.
BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE taxonomy_versions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    version_label text NOT NULL UNIQUE,
    status text NOT NULL CHECK (status IN ('draft','active','superseded','retired')),
    effective_at timestamptz,
    change_note text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (length(trim(version_label)) > 0)
);

CREATE UNIQUE INDEX uq_taxonomy_one_active_version
    ON taxonomy_versions ((status)) WHERE status = 'active';

CREATE TABLE taxonomy_nodes (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    taxonomy_version_id uuid NOT NULL REFERENCES taxonomy_versions(id) ON DELETE RESTRICT,
    stable_key text NOT NULL,
    legacy_code text,
    node_type text NOT NULL CHECK (node_type IN ('item_type','opportunity_subtype','topic_domain','subtopic')),
    display_name text NOT NULL,
    definition text NOT NULL,
    parent_node_id uuid REFERENCES taxonomy_nodes(id) ON DELETE RESTRICT,
    lifecycle_state text NOT NULL DEFAULT 'active'
        CHECK (lifecycle_state IN ('active','deprecated','retired')),
    sort_order integer NOT NULL DEFAULT 0,
    metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (taxonomy_version_id, stable_key),
    UNIQUE (taxonomy_version_id, id),
    CHECK (stable_key ~ '^[a-z][a-z0-9_]*$'),
    CHECK (
      (node_type IN ('item_type','topic_domain') AND parent_node_id IS NULL)
      OR (node_type IN ('opportunity_subtype','subtopic') AND parent_node_id IS NOT NULL)
    )
);

CREATE INDEX ix_taxonomy_nodes_type_state
    ON taxonomy_nodes(taxonomy_version_id, node_type, lifecycle_state);
CREATE INDEX ix_taxonomy_nodes_parent
    ON taxonomy_nodes(parent_node_id) WHERE parent_node_id IS NOT NULL;

CREATE TABLE sources (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_key text NOT NULL UNIQUE,
    name text NOT NULL,
    canonical_domain text NOT NULL,
    source_class text NOT NULL,
    authority_tier text NOT NULL CHECK (authority_tier IN ('A','B','C')),
    language_codes text[] NOT NULL DEFAULT ARRAY[]::text[],
    geography_codes text[] NOT NULL DEFAULT ARRAY[]::text[],
    access_method text NOT NULL,
    entry_points jsonb NOT NULL DEFAULT '[]'::jsonb,
    terms_review_status text NOT NULL DEFAULT 'pending'
      CHECK (terms_review_status IN ('pending','approved','restricted','rejected')),
    terms_reviewed_at timestamptz,
    robots_reviewed_at timestamptz,
    rate_limit_per_minute integer CHECK (rate_limit_per_minute IS NULL OR rate_limit_per_minute > 0),
    status text NOT NULL DEFAULT 'proposed'
      CHECK (status IN ('proposed','testing','active','degraded','paused','retired')),
    last_reviewed_at timestamptz,
    next_review_at timestamptz,
    owner_label text,
    operational_notes text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CHECK (length(trim(name)) > 0),
    CHECK (length(trim(canonical_domain)) > 0),
    CHECK (jsonb_typeof(entry_points) = 'array')
);

CREATE INDEX ix_sources_status_review ON sources(status, next_review_at);
CREATE INDEX ix_sources_authority ON sources(authority_tier, status);

CREATE TABLE source_runs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id uuid NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
    status text NOT NULL CHECK (status IN ('queued','running','succeeded','partial','failed','cancelled')),
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    adapter_version text,
    parser_version text,
    discovered_count integer NOT NULL DEFAULT 0 CHECK (discovered_count >= 0),
    captured_count integer NOT NULL DEFAULT 0 CHECK (captured_count >= 0),
    failed_count integer NOT NULL DEFAULT 0 CHECK (failed_count >= 0),
    checkpoint jsonb NOT NULL DEFAULT '{}'::jsonb,
    safe_error_summary text,
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK (finished_at IS NULL OR finished_at >= started_at)
);

CREATE INDEX ix_source_runs_source_started ON source_runs(source_id, started_at DESC);
CREATE INDEX ix_source_runs_status_started ON source_runs(status, started_at DESC);

CREATE TABLE source_observations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id uuid NOT NULL REFERENCES sources(id) ON DELETE RESTRICT,
    source_run_id uuid REFERENCES source_runs(id) ON DELETE RESTRICT,
    observed_url text NOT NULL,
    canonical_url text,
    retrieved_at timestamptz NOT NULL DEFAULT now(),
    source_published_at_text text,
    source_updated_at_text text,
    http_status integer CHECK (http_status IS NULL OR http_status BETWEEN 100 AND 599),
    content_type text,
    content_fingerprint text NOT NULL,
    parser_version text,
    extracted_payload jsonb NOT NULL DEFAULT '{}'::jsonb,
    permitted_evidence_ref text,
    processing_status text NOT NULL DEFAULT 'captured'
      CHECK (processing_status IN ('captured','parsed','normalized','rejected','failed')),
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (source_id, content_fingerprint),
    CHECK (jsonb_typeof(extracted_payload) = 'object')
);

CREATE INDEX ix_observations_source_retrieved ON source_observations(source_id, retrieved_at DESC);
CREATE INDEX ix_observations_canonical_url ON source_observations(canonical_url) WHERE canonical_url IS NOT NULL;
CREATE INDEX ix_observations_run ON source_observations(source_run_id);
CREATE INDEX ix_observations_status ON source_observations(processing_status, retrieved_at DESC);

CREATE TABLE items (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    public_id text NOT NULL UNIQUE,
    original_title text NOT NULL,
    original_language text,
    normalized_title text NOT NULL,
    arabic_title text,
    arabic_summary text,
    publisher_name text,
    lifecycle_state text NOT NULL DEFAULT 'active'
      CHECK (lifecycle_state IN ('active','expired','withdrawn','superseded','archived')),
    first_seen_at timestamptz NOT NULL DEFAULT now(),
    last_seen_at timestamptz NOT NULL DEFAULT now(),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CHECK (length(trim(original_title)) > 0),
    CHECK (length(trim(normalized_title)) > 0),
    CHECK (last_seen_at >= first_seen_at)
);

CREATE INDEX ix_items_lifecycle_seen ON items(lifecycle_state, first_seen_at DESC);
CREATE INDEX ix_items_normalized_title ON items(normalized_title);

CREATE TABLE item_observations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    observation_id uuid NOT NULL REFERENCES source_observations(id) ON DELETE RESTRICT,
    evidence_role text NOT NULL DEFAULT 'supporting'
      CHECK (evidence_role IN ('discovery','primary','supporting','contradictory','update')),
    link_method text NOT NULL DEFAULT 'manual'
      CHECK (link_method IN ('rule','model_candidate','human','manual')),
    decision_ref text,
    linked_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (item_id, observation_id)
);

CREATE INDEX ix_item_observations_observation ON item_observations(observation_id);

CREATE TABLE item_taxonomy_assignments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    taxonomy_version_id uuid NOT NULL REFERENCES taxonomy_versions(id) ON DELETE RESTRICT,
    node_id uuid NOT NULL,
    assignment_role text NOT NULL
      CHECK (assignment_role IN ('item_type','opportunity_subtype','topic_domain','subtopic')),
    origin text NOT NULL CHECK (origin IN ('rule','model','human','import')),
    confidence numeric(5,2) CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 100),
    rationale text,
    evidence_observation_id uuid REFERENCES source_observations(id) ON DELETE RESTRICT,
    assigned_at timestamptz NOT NULL DEFAULT now(),
    supersedes_assignment_id uuid REFERENCES item_taxonomy_assignments(id) ON DELETE RESTRICT,
    FOREIGN KEY (taxonomy_version_id, node_id)
      REFERENCES taxonomy_nodes(taxonomy_version_id, id) ON DELETE RESTRICT
);

CREATE UNIQUE INDEX uq_item_one_type_per_version
    ON item_taxonomy_assignments(item_id, taxonomy_version_id)
    WHERE assignment_role = 'item_type';
CREATE UNIQUE INDEX uq_item_one_subtype_per_version
    ON item_taxonomy_assignments(item_id, taxonomy_version_id)
    WHERE assignment_role = 'opportunity_subtype';
CREATE UNIQUE INDEX uq_item_node_role_per_version
    ON item_taxonomy_assignments(item_id, taxonomy_version_id, node_id, assignment_role);
CREATE INDEX ix_item_taxonomy_node ON item_taxonomy_assignments(taxonomy_version_id, node_id);
CREATE INDEX ix_item_taxonomy_item ON item_taxonomy_assignments(item_id, taxonomy_version_id);

CREATE TABLE review_tasks (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid REFERENCES items(id) ON DELETE RESTRICT,
    observation_id uuid REFERENCES source_observations(id) ON DELETE RESTRICT,
    task_type text NOT NULL,
    reason text NOT NULL,
    priority text NOT NULL DEFAULT 'normal' CHECK (priority IN ('low','normal','high','critical')),
    status text NOT NULL DEFAULT 'pending'
      CHECK (status IN ('pending','in_progress','approved','rejected','returned_for_changes','deferred')),
    assignee_ref text,
    decision text,
    reviewer_notes text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    completed_at timestamptz,
    CHECK (item_id IS NOT NULL OR observation_id IS NOT NULL)
);

CREATE INDEX ix_review_queue ON review_tasks(status, priority, created_at);
CREATE INDEX ix_review_assignee ON review_tasks(assignee_ref, status);

CREATE TABLE audit_events (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_type text NOT NULL CHECK (actor_type IN ('system','user','service','migration')),
    actor_ref text,
    action text NOT NULL,
    object_type text NOT NULL,
    object_id text NOT NULL,
    reason text,
    correlation_id text,
    before_snapshot jsonb,
    after_snapshot jsonb,
    occurred_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX ix_audit_object_time ON audit_events(object_type, object_id, occurred_at DESC);
CREATE INDEX ix_audit_action_time ON audit_events(action, occurred_at DESC);

-- Verify that assignment role matches the referenced taxonomy node type.
CREATE FUNCTION validate_taxonomy_assignment() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    node_record taxonomy_nodes%ROWTYPE;
    item_type_key text;
    parent_key text;
BEGIN
    SELECT * INTO node_record
    FROM taxonomy_nodes
    WHERE id = NEW.node_id AND taxonomy_version_id = NEW.taxonomy_version_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Taxonomy node % not found in version %', NEW.node_id, NEW.taxonomy_version_id;
    END IF;

    IF node_record.lifecycle_state <> 'active' THEN
        RAISE EXCEPTION 'Cannot create new assignment to non-active taxonomy node %', node_record.stable_key;
    END IF;

    IF (NEW.assignment_role = 'item_type' AND node_record.node_type <> 'item_type')
       OR (NEW.assignment_role = 'opportunity_subtype' AND node_record.node_type <> 'opportunity_subtype')
       OR (NEW.assignment_role = 'topic_domain' AND node_record.node_type <> 'topic_domain')
       OR (NEW.assignment_role = 'subtopic' AND node_record.node_type <> 'subtopic') THEN
        RAISE EXCEPTION 'Assignment role does not match taxonomy node type';
    END IF;

    IF NEW.assignment_role = 'opportunity_subtype' THEN
        SELECT n.stable_key INTO item_type_key
        FROM item_taxonomy_assignments a
        JOIN taxonomy_nodes n ON n.id = a.node_id
          AND n.taxonomy_version_id = a.taxonomy_version_id
        WHERE a.item_id = NEW.item_id
          AND a.taxonomy_version_id = NEW.taxonomy_version_id
          AND a.assignment_role = 'item_type'
        LIMIT 1;
        IF item_type_key IS DISTINCT FROM 'opportunity' THEN
            RAISE EXCEPTION 'Opportunity subtype is valid only for opportunity items';
        END IF;
    END IF;

    IF NEW.assignment_role = 'subtopic' THEN
        SELECT stable_key INTO parent_key FROM taxonomy_nodes WHERE id = node_record.parent_node_id;
        IF NOT EXISTS (
            SELECT 1 FROM item_taxonomy_assignments a
            JOIN taxonomy_nodes n ON n.id = a.node_id
              AND n.taxonomy_version_id = a.taxonomy_version_id
            WHERE a.item_id = NEW.item_id
              AND a.taxonomy_version_id = NEW.taxonomy_version_id
              AND a.assignment_role = 'topic_domain'
              AND n.stable_key = parent_key
        ) THEN
            RAISE EXCEPTION 'Parent topic domain must be assigned before its subtopic';
        END IF;
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_taxonomy_assignment
BEFORE INSERT OR UPDATE ON item_taxonomy_assignments
FOR EACH ROW EXECUTE FUNCTION validate_taxonomy_assignment();

-- Prevent mutation/deletion of captured observations and audit events.
CREATE FUNCTION reject_immutable_row_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION '% is immutable; create a new record or corrective event', TG_TABLE_NAME;
END;
$$;

CREATE TRIGGER trg_observations_immutable
BEFORE UPDATE OR DELETE ON source_observations
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

CREATE TRIGGER trg_audit_events_immutable
BEFORE UPDATE OR DELETE ON audit_events
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

COMMIT;
