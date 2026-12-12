-- SAM-2 migration 0007: analysis runs and independent assessment dimensions
BEGIN;

CREATE TABLE analysis_runs (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    analysis_type text NOT NULL CHECK (analysis_type IN ('classification','summary','fact_extraction','eligibility','risk_review')),
    engine_name text NOT NULL,
    engine_version text,
    prompt_version text,
    input_fingerprint text NOT NULL,
    status text NOT NULL CHECK (status IN ('queued','running','succeeded','partial','failed','rejected')),
    output_payload jsonb,
    validation_status text NOT NULL DEFAULT 'pending'
      CHECK (validation_status IN ('pending','valid','invalid','needs_review')),
    error_summary text,
    started_at timestamptz NOT NULL DEFAULT now(),
    finished_at timestamptz,
    CHECK (finished_at IS NULL OR finished_at >= started_at),
    CHECK (output_payload IS NULL OR jsonb_typeof(output_payload)='object')
);

CREATE INDEX ix_analysis_runs_item_time ON analysis_runs(item_id,started_at DESC);
CREATE INDEX ix_analysis_runs_status_time ON analysis_runs(status,started_at DESC);

CREATE TABLE item_assessments (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    assessment_dimension text NOT NULL
      CHECK (assessment_dimension IN ('relevance','source_confidence','importance','urgency')),
    score numeric(5,2) NOT NULL CHECK (score BETWEEN 0 AND 100),
    assessment_status text NOT NULL DEFAULT 'proposed'
      CHECK (assessment_status IN ('proposed','accepted','overridden','rejected')),
    rationale text NOT NULL,
    assessment_origin text NOT NULL CHECK (assessment_origin IN ('rule','model','human')),
    analysis_run_id uuid REFERENCES analysis_runs(id) ON DELETE RESTRICT,
    taxonomy_version_id uuid REFERENCES taxonomy_versions(id) ON DELETE RESTRICT,
    assessed_at timestamptz NOT NULL DEFAULT now(),
    supersedes_assessment_id uuid REFERENCES item_assessments(id) ON DELETE RESTRICT,
    CHECK (length(trim(rationale)) > 0)
);

CREATE INDEX ix_item_assessments_item_dimension ON item_assessments(item_id,assessment_dimension,assessed_at DESC);
CREATE INDEX ix_item_assessments_dimension_score ON item_assessments(assessment_dimension,score DESC,assessed_at DESC);

CREATE TABLE analysis_evidence (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    analysis_run_id uuid NOT NULL REFERENCES analysis_runs(id) ON DELETE RESTRICT,
    observation_id uuid NOT NULL REFERENCES source_observations(id) ON DELETE RESTRICT,
    evidence_role text NOT NULL CHECK (evidence_role IN ('input','supporting','contradictory','context')),
    locator text,
    note text,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(analysis_run_id,observation_id,evidence_role)
);

CREATE TRIGGER trg_analysis_evidence_immutable
BEFORE UPDATE OR DELETE ON analysis_evidence
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

CREATE TRIGGER trg_item_assessments_immutable
BEFORE UPDATE OR DELETE ON item_assessments
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

COMMIT;
