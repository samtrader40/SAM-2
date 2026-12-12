-- SAM-2 duplicate review and merge authorization smoke tests
BEGIN;
DO $$
DECLARE
  item_a uuid;
  item_b uuid;
  candidate_id uuid;
  v_decision_id uuid;
  rejected boolean := false;
BEGIN
  INSERT INTO items(public_id,original_title,normalized_title)
  VALUES('DUP-SMOKE-A','Duplicate candidate A','duplicate candidate')
  RETURNING id INTO item_a;
  INSERT INTO items(public_id,original_title,normalized_title)
  VALUES('DUP-SMOKE-B','Duplicate candidate B','duplicate candidate')
  RETURNING id INTO item_b;

  INSERT INTO duplicate_candidates(item_left_id,item_right_id,candidate_method,candidate_score)
  VALUES(LEAST(item_a,item_b),GREATEST(item_a,item_b),'normalized_title',91)
  RETURNING id INTO candidate_id;

  -- A model/rule candidate alone cannot authorize a merge.
  rejected := false;
  BEGIN
    INSERT INTO item_merge_history(duplicate_candidate_id,source_item_id,target_item_id,decision_id,merge_reason,merged_by)
    VALUES(candidate_id,item_a,item_b,gen_random_uuid(),'unauthorized test merge','system');
  EXCEPTION WHEN foreign_key_violation OR raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Unauthorized merge was not rejected'; END IF;

  UPDATE duplicate_candidates SET status='confirmed_duplicate',reviewed_at=now() WHERE id=candidate_id;
  INSERT INTO duplicate_decisions(candidate_id,decision,decision_reason,decision_origin,actor_ref)
  VALUES(candidate_id,'confirm_duplicate','Both records refer to the same source announcement.','human','smoke-reviewer')
  RETURNING id INTO v_decision_id;

  INSERT INTO item_merge_history(duplicate_candidate_id,source_item_id,target_item_id,decision_id,merge_reason,merged_by)
  VALUES(candidate_id,item_a,item_b,v_decision_id,'Human-confirmed duplicate in smoke test','smoke-reviewer');

  rejected := false;
  BEGIN
    UPDATE item_merge_history SET merge_reason='tampered' WHERE item_merge_history.decision_id=v_decision_id;
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Merge history mutation was not rejected'; END IF;
END $$;
ROLLBACK;
