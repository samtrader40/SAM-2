-- SAM-2 migration 0021: opportunity human-review queue and immutable decisions
BEGIN;

ALTER TABLE review_tasks
  ADD COLUMN assessment_id uuid REFERENCES opportunity_verification_assessments(id) ON DELETE RESTRICT,
  ADD COLUMN claim_expires_at timestamptz,
  ADD COLUMN claim_token uuid;
ALTER TABLE review_tasks
  ADD CONSTRAINT review_task_assessment_type_check
  CHECK (assessment_id IS NULL OR task_type='opportunity_verification');
-- Legacy in-progress opportunity tasks had no lease contract; release them to the queue.
UPDATE review_tasks
   SET status='pending', assignee_ref=NULL, claim_expires_at=NULL, updated_at=now()
 WHERE task_type='opportunity_verification' AND status='in_progress';
ALTER TABLE review_tasks
  ADD CONSTRAINT review_task_claim_state_check
  CHECK (
    task_type<>'opportunity_verification'
    OR (
      (status='in_progress' AND assignee_ref IS NOT NULL AND claim_expires_at IS NOT NULL AND claim_token IS NOT NULL)
      OR (status<>'in_progress' AND claim_expires_at IS NULL AND claim_token IS NULL)
    )
  );
CREATE UNIQUE INDEX review_tasks_assessment_unique_idx
  ON review_tasks(assessment_id) WHERE assessment_id IS NOT NULL;
CREATE INDEX review_tasks_opportunity_ready_idx
  ON review_tasks(priority,created_at)
  WHERE task_type='opportunity_verification' AND status IN ('pending','in_progress');

CREATE TABLE opportunity_review_decisions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  review_task_id uuid NOT NULL REFERENCES review_tasks(id) ON DELETE RESTRICT,
  assessment_id uuid NOT NULL REFERENCES opportunity_verification_assessments(id) ON DELETE RESTRICT,
  reviewer_ref text NOT NULL CHECK (length(trim(reviewer_ref))>0),
  claim_token uuid NOT NULL,
  decision text NOT NULL CHECK (decision IN ('approve_verified','reject','return_for_changes','defer')),
  rationale text NOT NULL CHECK (length(trim(rationale))>0),
  supersedes_decision_id uuid REFERENCES opportunity_review_decisions(id) ON DELETE RESTRICT,
  decided_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE(id,review_task_id)
);
CREATE INDEX opportunity_review_decisions_task_idx
  ON opportunity_review_decisions(review_task_id,decided_at DESC);

CREATE TABLE opportunity_review_decision_fields (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  decision_id uuid NOT NULL REFERENCES opportunity_review_decisions(id) ON DELETE RESTRICT,
  field_key text NOT NULL CHECK (length(trim(field_key))>0),
  disposition text NOT NULL CHECK (disposition IN ('confirm','challenge','request_evidence')),
  rationale text NOT NULL CHECK (length(trim(rationale))>0),
  UNIQUE(decision_id,field_key)
);
CREATE TABLE opportunity_review_decision_evidence (
  decision_field_id uuid NOT NULL REFERENCES opportunity_review_decision_fields(id) ON DELETE RESTRICT,
  evidence_id uuid NOT NULL REFERENCES opportunity_evidence_records(id) ON DELETE RESTRICT,
  PRIMARY KEY(decision_field_id,evidence_id)
);

CREATE FUNCTION validate_opportunity_review_decision() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  task_item uuid;
  task_assessment uuid;
  assessment_item uuid;
  assessment_status text;
  prior_id uuid;
  task_status text;
  assigned_reviewer text;
  claim_expiry timestamptz;
  task_claim_token uuid;
BEGIN
  SELECT item_id,assessment_id,status,assignee_ref,claim_expires_at,claim_token
    INTO task_item,task_assessment,task_status,assigned_reviewer,claim_expiry,task_claim_token
    FROM review_tasks WHERE id=NEW.review_task_id FOR UPDATE;
  SELECT item_id,overall_status INTO assessment_item,assessment_status
    FROM opportunity_verification_assessments WHERE id=NEW.assessment_id;

  IF task_item IS NULL OR task_assessment IS DISTINCT FROM NEW.assessment_id
     OR assessment_item IS DISTINCT FROM task_item THEN
    RAISE EXCEPTION 'Review decision task, item, and assessment must match';
  END IF;
  IF task_status<>'in_progress' OR assigned_reviewer IS DISTINCT FROM NEW.reviewer_ref
     OR claim_expiry IS NULL OR claim_expiry<=clock_timestamp()
     OR task_claim_token IS DISTINCT FROM NEW.claim_token THEN
    RAISE EXCEPTION 'Decision requires the active, unexpired claim held by this reviewer';
  END IF;

  SELECT id INTO prior_id FROM opportunity_review_decisions
   WHERE review_task_id=NEW.review_task_id
   ORDER BY decided_at DESC,id DESC LIMIT 1;
  IF prior_id IS DISTINCT FROM NEW.supersedes_decision_id THEN
    RAISE EXCEPTION 'Review decision must supersede the latest prior decision';
  END IF;

  IF NEW.decision='approve_verified' AND assessment_status<>'verified' THEN
    RAISE EXCEPTION 'Human approval requires a fully machine-verified assessment';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_validate_opportunity_review_decision
BEFORE INSERT ON opportunity_review_decisions
FOR EACH ROW EXECUTE FUNCTION validate_opportunity_review_decision();


CREATE FUNCTION validate_opportunity_review_field_decision() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  assessment_value uuid;
  field_status text;
BEGIN
  SELECT d.assessment_id INTO assessment_value
    FROM opportunity_review_decisions d WHERE d.id=NEW.decision_id;
  SELECT a.field_results_json->'fields'->NEW.field_key->>'status'
    INTO field_status
    FROM opportunity_verification_assessments a WHERE a.id=assessment_value;
  IF field_status IS NULL THEN
    RAISE EXCEPTION 'Reviewer field must exist in the linked assessment';
  END IF;
  IF NEW.disposition='confirm' AND field_status<>'verified' THEN
    RAISE EXCEPTION 'A reviewer cannot confirm a field not verified by the evidence engine';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_validate_opportunity_review_field_decision
BEFORE INSERT ON opportunity_review_decision_fields
FOR EACH ROW EXECUTE FUNCTION validate_opportunity_review_field_decision();

CREATE FUNCTION validate_opportunity_review_field_evidence() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  field_key_value text;
  decision_value text;
  assessment_value uuid;
  field_status text;
  field_disposition text;
  evidence_field text;
  evidence_authority text;
  evidence_cycle text;
  assessment_cycle text;
BEGIN
  SELECT f.field_key,d.decision,d.assessment_id,f.disposition
    INTO field_key_value,decision_value,assessment_value,field_disposition
    FROM opportunity_review_decision_fields f
    JOIN opportunity_review_decisions d ON d.id=f.decision_id
   WHERE f.id=NEW.decision_field_id;
  SELECT e.fact_key,e.source_authority,e.opportunity_cycle
    INTO evidence_field,evidence_authority,evidence_cycle
    FROM opportunity_evidence_records e
    JOIN opportunity_assessment_evidence ae ON ae.evidence_id=e.id
       AND ae.assessment_id=assessment_value
   WHERE e.id=NEW.evidence_id;
  IF NOT FOUND THEN
    RAISE EXCEPTION 'Review evidence must be attached to the assessed evidence snapshot';
  END IF;
  SELECT a.opportunity_cycle,a.field_results_json->'fields'->field_key_value->>'status'
    INTO assessment_cycle,field_status
    FROM opportunity_verification_assessments a WHERE a.id=assessment_value;

  IF evidence_field IS DISTINCT FROM field_key_value THEN
    RAISE EXCEPTION 'Review evidence must match the reviewed fact field';
  END IF;
  IF evidence_cycle IS DISTINCT FROM assessment_cycle THEN
    RAISE EXCEPTION 'Review evidence cycle must match the assessment cycle';
  END IF;
  IF field_disposition='confirm'
     AND (evidence_authority<>'official_primary' OR field_status<>'verified') THEN
    RAISE EXCEPTION 'Confirmed field evidence must be official-primary and machine verified';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER trg_validate_opportunity_review_field_evidence
BEFORE INSERT ON opportunity_review_decision_evidence
FOR EACH ROW EXECUTE FUNCTION validate_opportunity_review_field_evidence();


CREATE FUNCTION validate_confirmed_review_field_has_evidence() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF NEW.disposition='confirm' AND NOT EXISTS (
    SELECT 1 FROM opportunity_review_decision_evidence
     WHERE decision_field_id=NEW.id
  ) THEN
    RAISE EXCEPTION 'Confirmed field requires at least one linked evidence record';
  END IF;
  RETURN NULL;
END;
$$;
CREATE CONSTRAINT TRIGGER trg_confirmed_review_field_has_evidence
AFTER INSERT ON opportunity_review_decision_fields
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION validate_confirmed_review_field_has_evidence();

CREATE FUNCTION validate_opportunity_review_approval_complete() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  expected_count integer;
  confirmed_count integer;
  linked_count integer;
BEGIN
  IF NEW.decision='return_for_changes' AND NOT EXISTS (
    SELECT 1 FROM opportunity_review_decision_fields
     WHERE decision_id=NEW.id AND disposition IN ('challenge','request_evidence')
  ) THEN
    RAISE EXCEPTION 'Returned review must identify a challenged or evidence-needed field';
  END IF;
  IF NEW.decision<>'approve_verified' THEN RETURN NULL; END IF;
  SELECT (SELECT count(*) FROM jsonb_object_keys(field_results_json->'fields'))
    INTO expected_count
    FROM opportunity_verification_assessments WHERE id=NEW.assessment_id;
  SELECT count(*) FILTER (WHERE disposition='confirm'), count(*)
    INTO confirmed_count, linked_count
    FROM opportunity_review_decision_fields WHERE decision_id=NEW.id;
  IF linked_count<>expected_count OR confirmed_count<>expected_count THEN
    RAISE EXCEPTION 'Approval requires an explicit confirmation for every assessed field';
  END IF;
  IF EXISTS (
    SELECT 1 FROM opportunity_review_decision_fields f
     WHERE f.decision_id=NEW.id AND NOT EXISTS (
       SELECT 1 FROM opportunity_review_decision_evidence e
        WHERE e.decision_field_id=f.id
     )
  ) THEN
    RAISE EXCEPTION 'Every confirmed field requires linked evidence';
  END IF;
  RETURN NULL;
END;
$$;
CREATE CONSTRAINT TRIGGER trg_opportunity_review_approval_complete
AFTER INSERT ON opportunity_review_decisions
DEFERRABLE INITIALLY DEFERRED
FOR EACH ROW EXECUTE FUNCTION validate_opportunity_review_approval_complete();

CREATE TRIGGER trg_opportunity_review_decisions_immutable
BEFORE UPDATE OR DELETE ON opportunity_review_decisions
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();
CREATE TRIGGER trg_opportunity_review_fields_immutable
BEFORE UPDATE OR DELETE ON opportunity_review_decision_fields
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();
CREATE TRIGGER trg_opportunity_review_evidence_immutable
BEFORE UPDATE OR DELETE ON opportunity_review_decision_evidence
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

COMMENT ON TABLE opportunity_review_decisions IS
 'Append-only human decisions. Approval requires a fully verified machine assessment and field-by-field evidence confirmation; it does not authorize publication.';
COMMENT ON TABLE opportunity_review_decision_fields IS
 'Immutable reviewer dispositions for each fact field considered in a human decision.';
COMMENT ON TABLE opportunity_review_decision_evidence IS
 'Evidence links used by the reviewer; database trigger enforces field and cycle scope.';
COMMENT ON COLUMN review_tasks.claim_expires_at IS
 'Lease expiry for a reviewer claim; expired in-progress tasks can be safely reclaimed.';

COMMIT;
