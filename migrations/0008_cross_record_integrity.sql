-- SAM-2 migration 0008: cross-record integrity guards
BEGIN;

-- A source observation may only reference a collection run owned by the same source.
CREATE FUNCTION validate_observation_source_run() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  run_source_id uuid;
BEGIN
  IF NEW.source_run_id IS NULL THEN
    RETURN NEW;
  END IF;
  SELECT source_id INTO run_source_id FROM source_runs WHERE id=NEW.source_run_id;
  IF run_source_id IS NULL OR run_source_id <> NEW.source_id THEN
    RAISE EXCEPTION 'Observation source must match its collection run source';
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_observation_source_run
BEFORE INSERT OR UPDATE OF source_id,source_run_id ON source_observations
FOR EACH ROW EXECUTE FUNCTION validate_observation_source_run();

-- A verification can only cite evidence belonging to the same claim.
CREATE FUNCTION validate_claim_verification_evidence_claim() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  verification_claim_id uuid;
  evidence_claim_id uuid;
BEGIN
  SELECT claim_id INTO verification_claim_id
  FROM claim_verifications WHERE id=NEW.verification_id;
  SELECT claim_id INTO evidence_claim_id
  FROM claim_evidence WHERE id=NEW.claim_evidence_id;
  IF verification_claim_id IS NULL OR evidence_claim_id IS NULL
     OR verification_claim_id <> evidence_claim_id THEN
    RAISE EXCEPTION 'Verification evidence must belong to the verified claim';
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_claim_verification_evidence_claim
BEFORE INSERT OR UPDATE ON claim_verification_evidence
FOR EACH ROW EXECUTE FUNCTION validate_claim_verification_evidence_claim();

-- A superseding verification must continue the history of the same claim.
CREATE FUNCTION validate_claim_verification_supersession() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  prior_claim_id uuid;
BEGIN
  IF NEW.supersedes_verification_id IS NULL THEN
    RETURN NEW;
  END IF;
  SELECT claim_id INTO prior_claim_id
  FROM claim_verifications WHERE id=NEW.supersedes_verification_id;
  IF prior_claim_id IS NULL OR prior_claim_id <> NEW.claim_id THEN
    RAISE EXCEPTION 'Superseded verification must belong to the same claim';
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_claim_verification_supersession
BEFORE INSERT ON claim_verifications
FOR EACH ROW EXECUTE FUNCTION validate_claim_verification_supersession();

-- Duplicate merges require an explicitly human-originated decision.
CREATE OR REPLACE FUNCTION validate_item_merge_decision() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  candidate_status text;
  decision_value text;
  decision_origin_value text;
  candidate_left uuid;
  candidate_right uuid;
BEGIN
  SELECT c.status,c.item_left_id,c.item_right_id,d.decision,d.decision_origin
    INTO candidate_status,candidate_left,candidate_right,decision_value,decision_origin_value
  FROM duplicate_candidates c
  JOIN duplicate_decisions d ON d.id=NEW.decision_id AND d.candidate_id=c.id
  WHERE c.id=NEW.duplicate_candidate_id;

  IF NOT FOUND
     OR decision_value <> 'confirm_duplicate'
     OR decision_origin_value <> 'human'
     OR candidate_status <> 'confirmed_duplicate' THEN
    RAISE EXCEPTION 'Merge requires a human confirm_duplicate decision and confirmed candidate';
  END IF;

  IF NOT (
    (NEW.source_item_id=candidate_left AND NEW.target_item_id=candidate_right)
    OR (NEW.source_item_id=candidate_right AND NEW.target_item_id=candidate_left)
  ) THEN
    RAISE EXCEPTION 'Merge items must match the duplicate candidate pair';
  END IF;
  RETURN NEW;
END;
$$;

-- An assessment linked to an analysis run must concern the same item.
CREATE FUNCTION validate_assessment_analysis_item() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  run_item_id uuid;
BEGIN
  IF NEW.analysis_run_id IS NULL THEN
    RETURN NEW;
  END IF;
  SELECT item_id INTO run_item_id FROM analysis_runs WHERE id=NEW.analysis_run_id;
  IF run_item_id IS NULL OR run_item_id <> NEW.item_id THEN
    RAISE EXCEPTION 'Assessment item must match its analysis run item';
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER trg_validate_assessment_analysis_item
BEFORE INSERT OR UPDATE OF item_id,analysis_run_id ON item_assessments
FOR EACH ROW EXECUTE FUNCTION validate_assessment_analysis_item();

COMMIT;
