-- SAM-2 migration 0005: typed facts, claims, evidence, and verification history
BEGIN;

CREATE TABLE item_facts (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    fact_key text NOT NULL,
    value_type text NOT NULL CHECK (value_type IN ('text','number','boolean','date','datetime','url','json')),
    value_text text,
    value_number numeric,
    value_boolean boolean,
    value_date date,
    value_datetime timestamptz,
    value_json jsonb,
    unit text,
    language_code text,
    valid_from timestamptz,
    valid_until timestamptz,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CHECK (length(trim(fact_key)) > 0),
    CHECK (valid_until IS NULL OR valid_from IS NULL OR valid_until >= valid_from),
    CHECK (
      (value_type='text' AND value_text IS NOT NULL AND value_number IS NULL AND value_boolean IS NULL AND value_date IS NULL AND value_datetime IS NULL AND value_json IS NULL)
      OR (value_type='number' AND value_text IS NULL AND value_number IS NOT NULL AND value_boolean IS NULL AND value_date IS NULL AND value_datetime IS NULL AND value_json IS NULL)
      OR (value_type='boolean' AND value_text IS NULL AND value_number IS NULL AND value_boolean IS NOT NULL AND value_date IS NULL AND value_datetime IS NULL AND value_json IS NULL)
      OR (value_type='date' AND value_text IS NULL AND value_number IS NULL AND value_boolean IS NULL AND value_date IS NOT NULL AND value_datetime IS NULL AND value_json IS NULL)
      OR (value_type='datetime' AND value_text IS NULL AND value_number IS NULL AND value_boolean IS NULL AND value_date IS NULL AND value_datetime IS NOT NULL AND value_json IS NULL)
      OR (value_type IN ('url','json') AND value_text IS NULL AND value_number IS NULL AND value_boolean IS NULL AND value_date IS NULL AND value_datetime IS NULL AND value_json IS NOT NULL)
    )
);

CREATE INDEX ix_item_facts_item_key ON item_facts(item_id,fact_key);
CREATE INDEX ix_item_facts_key ON item_facts(fact_key);

CREATE TABLE fact_evidence (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    fact_id uuid NOT NULL REFERENCES item_facts(id) ON DELETE RESTRICT,
    observation_id uuid NOT NULL REFERENCES source_observations(id) ON DELETE RESTRICT,
    evidence_role text NOT NULL DEFAULT 'supporting'
      CHECK (evidence_role IN ('primary','supporting','contradictory','contextual')),
    quoted_text text,
    locator text,
    captured_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(fact_id,observation_id,evidence_role)
);

CREATE INDEX ix_fact_evidence_observation ON fact_evidence(observation_id);

CREATE TABLE claims (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    claim_key text NOT NULL,
    claim_text text NOT NULL,
    language_code text,
    claim_scope text NOT NULL DEFAULT 'item'
      CHECK (claim_scope IN ('item','source','organization','event','general')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    CHECK (length(trim(claim_key)) > 0),
    CHECK (length(trim(claim_text)) > 0),
    UNIQUE(item_id,claim_key)
);

CREATE TABLE claim_evidence (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    claim_id uuid NOT NULL REFERENCES claims(id) ON DELETE RESTRICT,
    observation_id uuid NOT NULL REFERENCES source_observations(id) ON DELETE RESTRICT,
    evidence_role text NOT NULL CHECK (evidence_role IN ('supports','contradicts','context')),
    quoted_text text,
    locator text,
    recorded_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(claim_id,observation_id,evidence_role)
);

CREATE INDEX ix_claim_evidence_claim ON claim_evidence(claim_id);
CREATE INDEX ix_claim_evidence_observation ON claim_evidence(observation_id);

CREATE TABLE claim_verifications (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    claim_id uuid NOT NULL REFERENCES claims(id) ON DELETE RESTRICT,
    verification_status text NOT NULL
      CHECK (verification_status IN ('unverified','machine_checked','corroborated','human_verified','conflicted','rejected')),
    method text NOT NULL CHECK (method IN ('rule','cross_source','official_source','human_review','external_check')),
    confidence numeric(5,2) CHECK (confidence IS NULL OR confidence BETWEEN 0 AND 100),
    rationale text NOT NULL,
    verifier_type text NOT NULL CHECK (verifier_type IN ('system','user','service')),
    verifier_ref text,
    verified_at timestamptz NOT NULL DEFAULT now(),
    supersedes_verification_id uuid REFERENCES claim_verifications(id) ON DELETE RESTRICT,
    CHECK (length(trim(rationale)) > 0)
);

CREATE INDEX ix_claim_verifications_latest ON claim_verifications(claim_id,verified_at DESC);
CREATE INDEX ix_claim_verifications_status ON claim_verifications(verification_status,verified_at DESC);

CREATE TABLE claim_verification_evidence (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    verification_id uuid NOT NULL REFERENCES claim_verifications(id) ON DELETE RESTRICT,
    claim_evidence_id uuid NOT NULL REFERENCES claim_evidence(id) ON DELETE RESTRICT,
    interpretation text,
    UNIQUE(verification_id,claim_evidence_id)
);

-- Evidence and verification records are historical facts; corrections append new rows.
CREATE TRIGGER trg_fact_evidence_immutable
BEFORE UPDATE OR DELETE ON fact_evidence
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

CREATE TRIGGER trg_claim_evidence_immutable
BEFORE UPDATE OR DELETE ON claim_evidence
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

CREATE TRIGGER trg_claim_verifications_immutable
BEFORE UPDATE OR DELETE ON claim_verifications
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

CREATE TRIGGER trg_claim_verification_evidence_immutable
BEFORE UPDATE OR DELETE ON claim_verification_evidence
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

COMMIT;
