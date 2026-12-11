-- SAM-2 migration smoke tests
-- Run after migrations 0001 and 0002 in a disposable test database.
-- The transaction is rolled back; no test fixtures remain.
BEGIN;

DO $$
DECLARE
  v_id uuid;
  source_id uuid;
  run_id uuid;
  observation_id uuid;
  item_id uuid;
  item_type_id uuid;
  subtype_id uuid;
  domain_id uuid;
  subtopic_id uuid;
  bad_assignment_rejected boolean := false;
  orphan_subtopic_rejected boolean := false;
BEGIN
  SELECT id INTO v_id FROM taxonomy_versions WHERE version_label='1.0' AND status='active';
  IF v_id IS NULL THEN RAISE EXCEPTION 'Active taxonomy v1.0 not found'; END IF;

  IF (SELECT count(*) FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND node_type='item_type') <> 10 THEN
    RAISE EXCEPTION 'Expected 10 item types';
  END IF;
  IF (SELECT count(*) FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND node_type='opportunity_subtype') <> 10 THEN
    RAISE EXCEPTION 'Expected 10 opportunity subtypes';
  END IF;
  IF (SELECT count(*) FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND node_type='topic_domain') <> 18 THEN
    RAISE EXCEPTION 'Expected 18 topic domains';
  END IF;
  IF (SELECT count(*) FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND node_type='subtopic') <> 36 THEN
    RAISE EXCEPTION 'Expected 36 subtopics';
  END IF;

  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status)
  VALUES ('smoke-test-source','Smoke Test Source','example.invalid','test','A','manual','approved','testing')
  RETURNING id INTO source_id;

  INSERT INTO source_runs(source_id,status) VALUES(source_id,'running') RETURNING id INTO run_id;

  INSERT INTO source_observations(source_id,source_run_id,observed_url,content_fingerprint,extracted_payload)
  VALUES(source_id,run_id,'https://example.invalid/test','smoke-fingerprint-0001','{"title":"Smoke test"}'::jsonb)
  RETURNING id INTO observation_id;

  INSERT INTO items(public_id,original_title,original_language,normalized_title)
  VALUES('SMOKE-0001','Smoke test opportunity','en','smoke test opportunity')
  RETURNING id INTO item_id;

  SELECT id INTO item_type_id FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND stable_key='opportunity';
  SELECT id INTO subtype_id FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND stable_key='scholarship';
  SELECT id INTO domain_id FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND stable_key='environmental_science_and_innovation';
  SELECT id INTO subtopic_id FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND stable_key='environmental_biotechnology_applications';

  INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin)
  VALUES(item_id,v_id,item_type_id,'item_type','human');

  INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin,confidence)
  VALUES(item_id,v_id,subtype_id,'opportunity_subtype','human',95);

  INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin)
  VALUES(item_id,v_id,domain_id,'topic_domain','human');

  INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin)
  VALUES(item_id,v_id,subtopic_id,'subtopic','human');

  -- A non-opportunity cannot receive an opportunity subtype.
  BEGIN
    INSERT INTO items(public_id,original_title,normalized_title)
    VALUES('SMOKE-0002','Smoke research item','smoke research item')
    RETURNING id INTO item_id;
    SELECT id INTO item_type_id FROM taxonomy_nodes WHERE taxonomy_version_id=v_id AND stable_key='research';
    INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin)
    VALUES(item_id,v_id,item_type_id,'item_type','human');
    INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin)
    VALUES(item_id,v_id,subtype_id,'opportunity_subtype','human');
  EXCEPTION WHEN OTHERS THEN
    bad_assignment_rejected := true;
  END;
  IF NOT bad_assignment_rejected THEN RAISE EXCEPTION 'Invalid subtype assignment was not rejected'; END IF;

  -- A subtopic cannot be assigned without its parent domain.
  BEGIN
    INSERT INTO items(public_id,original_title,normalized_title)
    VALUES('SMOKE-0003','Smoke orphan subtopic','smoke orphan subtopic')
    RETURNING id INTO item_id;
    INSERT INTO item_taxonomy_assignments(item_id,taxonomy_version_id,node_id,assignment_role,origin)
    VALUES(item_id,v_id,subtopic_id,'subtopic','human');
  EXCEPTION WHEN OTHERS THEN
    orphan_subtopic_rejected := true;
  END;
  IF NOT orphan_subtopic_rejected THEN RAISE EXCEPTION 'Orphan subtopic assignment was not rejected'; END IF;

  -- Processing annotations may change, but captured evidence may not.
  UPDATE source_observations SET processing_status='parsed' WHERE id=observation_id;
  BEGIN
    UPDATE source_observations SET content_fingerprint='tampered-fingerprint' WHERE id=observation_id;
    RAISE EXCEPTION 'Captured evidence immutability trigger did not reject update';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM = 'Captured evidence immutability trigger did not reject update' THEN RAISE; END IF;
  END;
END $$;

ROLLBACK;
