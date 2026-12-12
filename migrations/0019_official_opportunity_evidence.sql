-- SAM-2 migration 0019: immutable, field-scoped opportunity evidence and assessments
BEGIN;
CREATE TABLE opportunity_evidence_records (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
 fact_key text NOT NULL,
 observation_id uuid NOT NULL REFERENCES source_observations(id) ON DELETE RESTRICT,
 evidence_role text NOT NULL CHECK (evidence_role IN ('discovery','primary','supporting','contradictory','update')),
 source_authority text NOT NULL CHECK (source_authority IN ('unknown','discovery_only','supporting_only','official_primary')),
 claim_relation text NOT NULL CHECK (claim_relation IN ('supports','contradicts','context')),
 claim_value_json jsonb,
 opportunity_cycle text,
 quoted_text text,
 locator text,
 observed_at timestamptz,
 valid_until timestamptz,
 recorded_at timestamptz NOT NULL DEFAULT now(),
 CHECK (length(trim(fact_key)) > 0),
 CHECK (claim_relation <> 'supports' OR claim_value_json IS NOT NULL),
 CHECK (source_authority <> 'official_primary' OR evidence_role IN ('primary','update'))
);
CREATE UNIQUE INDEX opportunity_evidence_idempotency_idx ON opportunity_evidence_records(item_id,fact_key,observation_id,claim_relation);
CREATE INDEX opportunity_evidence_fact_idx ON opportunity_evidence_records(item_id,fact_key,recorded_at DESC);
CREATE INDEX opportunity_evidence_observation_idx ON opportunity_evidence_records(observation_id);
CREATE TABLE opportunity_verification_assessments (
 id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
 opportunity_cycle text,
 overall_status text NOT NULL CHECK (overall_status IN ('verified','review_required','conflicted','incomplete','stale')),
 field_results_json jsonb NOT NULL,
 policy_version text NOT NULL,
 assessed_at timestamptz NOT NULL DEFAULT now(),
 supersedes_assessment_id uuid REFERENCES opportunity_verification_assessments(id) ON DELETE RESTRICT,
 rationale text NOT NULL,
 CHECK (length(trim(policy_version)) > 0),
 CHECK (length(trim(rationale)) > 0)
);
CREATE INDEX opportunity_verification_latest_idx ON opportunity_verification_assessments(item_id,assessed_at DESC);
CREATE TABLE opportunity_assessment_evidence (
 assessment_id uuid NOT NULL REFERENCES opportunity_verification_assessments(id) ON DELETE RESTRICT,
 evidence_id uuid NOT NULL REFERENCES opportunity_evidence_records(id) ON DELETE RESTRICT,
 PRIMARY KEY(assessment_id,evidence_id)
);
CREATE TRIGGER trg_opportunity_evidence_immutable BEFORE UPDATE OR DELETE ON opportunity_evidence_records FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();
CREATE TRIGGER trg_opportunity_assessments_immutable BEFORE UPDATE OR DELETE ON opportunity_verification_assessments FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();
CREATE TRIGGER trg_opportunity_assessment_evidence_immutable BEFORE UPDATE OR DELETE ON opportunity_assessment_evidence FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();
COMMENT ON TABLE opportunity_evidence_records IS 'Immutable field-scoped evidence. Authority is an explicit reviewed assertion, never inferred from a URL/domain.';
COMMENT ON TABLE opportunity_verification_assessments IS 'Immutable per-cycle verification snapshots. New assessments supersede by reference; old snapshots remain auditable.';
COMMIT;
