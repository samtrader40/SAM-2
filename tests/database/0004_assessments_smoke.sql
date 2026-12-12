-- SAM-2 independent assessment dimension smoke tests
BEGIN;
DO $$
DECLARE
  v_item_id uuid;
  assessment_count integer;
  rejected boolean := false;
BEGIN
  INSERT INTO items(public_id,original_title,normalized_title)
  VALUES('ASSESS-SMOKE-0001','Assessment smoke item','assessment smoke item')
  RETURNING id INTO v_item_id;

  INSERT INTO item_assessments(v_item_id,assessment_dimension,score,rationale,assessment_origin)
  VALUES
    (v_item_id,'relevance',88,'Directly matches the approved scope.','rule'),
    (v_item_id,'source_confidence',95,'Primary source with clear provenance.','human'),
    (v_item_id,'importance',70,'Material but not system-wide impact.','human'),
    (v_item_id,'urgency',45,'No imminent deadline identified.','rule');

  SELECT count(*) INTO assessment_count FROM item_assessments WHERE item_assessments.item_id=v_item_id;
  IF assessment_count <> 4 THEN RAISE EXCEPTION 'Expected four independent assessments, found %',assessment_count; END IF;

  rejected := false;
  BEGIN
    INSERT INTO item_assessments(v_item_id,assessment_dimension,score,rationale,assessment_origin)
    VALUES(v_item_id,'combined_score',90,'Must not be aggregated.','rule');
  EXCEPTION WHEN check_violation THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Unsupported aggregate assessment dimension was accepted'; END IF;

  rejected := false;
  BEGIN
    UPDATE item_assessments SET score=100 WHERE item_assessments.item_id=v_item_id;
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Assessment history mutation was not rejected'; END IF;
END $$;
ROLLBACK;
