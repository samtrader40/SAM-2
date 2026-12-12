-- SAM-2 migration 0006: duplicate candidates, review decisions, and merge history
BEGIN;

CREATE TABLE duplicate_candidates (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    item_left_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    item_right_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    candidate_method text NOT NULL CHECK (candidate_method IN ('exact_url','fingerprint','normalized_title','semantic','human_report')),
    candidate_score numeric(5,2) CHECK (candidate_score IS NULL OR candidate_score BETWEEN 0 AND 100),
    candidate_features jsonb NOT NULL DEFAULT '{}'::jsonb,
    status text NOT NULL DEFAULT 'pending'
      CHECK (status IN ('pending','confirmed_duplicate','confirmed_distinct','deferred','superseded')),
    detected_at timestamptz NOT NULL DEFAULT now(),
    reviewed_at timestamptz,
    CHECK (item_left_id < item_right_id),
    CHECK (item_left_id <> item_right_id),
    CHECK (reviewed_at IS NULL OR reviewed_at >= detected_at),
    UNIQUE(item_left_id,item_right_id,candidate_method)
);

CREATE INDEX ix_duplicate_candidates_queue ON duplicate_candidates(status,detected_at);
CREATE INDEX ix_duplicate_candidates_left ON duplicate_candidates(item_left_id);
CREATE INDEX ix_duplicate_candidates_right ON duplicate_candidates(item_right_id);

CREATE TABLE duplicate_decisions (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    candidate_id uuid NOT NULL REFERENCES duplicate_candidates(id) ON DELETE RESTRICT,
    decision text NOT NULL CHECK (decision IN ('confirm_duplicate','confirm_distinct','defer','reopen')),
    decision_reason text NOT NULL,
    decision_origin text NOT NULL CHECK (decision_origin IN ('rule','model_suggestion','human')),
    actor_ref text,
    decided_at timestamptz NOT NULL DEFAULT now(),
    supersedes_decision_id uuid REFERENCES duplicate_decisions(id) ON DELETE RESTRICT,
    CHECK (length(trim(decision_reason)) > 0)
);

CREATE INDEX ix_duplicate_decisions_candidate ON duplicate_decisions(candidate_id,decided_at DESC);

CREATE TABLE item_merge_history (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    duplicate_candidate_id uuid NOT NULL REFERENCES duplicate_candidates(id) ON DELETE RESTRICT,
    source_item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    target_item_id uuid NOT NULL REFERENCES items(id) ON DELETE RESTRICT,
    decision_id uuid NOT NULL REFERENCES duplicate_decisions(id) ON DELETE RESTRICT,
    merge_reason text NOT NULL,
    merged_by text NOT NULL,
    merged_at timestamptz NOT NULL DEFAULT now(),
    CHECK (source_item_id <> target_item_id),
    CHECK (length(trim(merge_reason)) > 0),
    UNIQUE(source_item_id)
);

CREATE INDEX ix_item_merge_target ON item_merge_history(target_item_id,merged_at DESC);

CREATE TRIGGER trg_duplicate_decisions_immutable
BEFORE UPDATE OR DELETE ON duplicate_decisions
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

CREATE TRIGGER trg_item_merge_history_immutable
BEFORE UPDATE OR DELETE ON item_merge_history
FOR EACH ROW EXECUTE FUNCTION reject_immutable_row_mutation();

-- Only a human-confirmed duplicate decision may authorize a merge history row.
CREATE FUNCTION validate_item_merge_decision() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  candidate_status text;
  decision_value text;
  candidate_left uuid;
  candidate_right uuid;
BEGIN
  SELECT c.status,c.item_left_id,c.item_right_id,d.decision
    INTO candidate_status,candidate_left,candidate_right,decision_value
  FROM duplicate_candidates c
  JOIN duplicate_decisions d ON d.id=NEW.decision_id AND d.candidate_id=c.id
  WHERE c.id=NEW.duplicate_candidate_id;

  IF NOT FOUND OR decision_value <> 'confirm_duplicate' OR candidate_status <> 'confirmed_duplicate' THEN
    RAISE EXCEPTION 'Merge requires a recorded confirm_duplicate decision and confirmed candidate';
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

CREATE TRIGGER trg_validate_item_merge_decision
BEFORE INSERT ON item_merge_history
FOR EACH ROW EXECUTE FUNCTION validate_item_merge_decision();

COMMIT;
