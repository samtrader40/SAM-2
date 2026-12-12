-- SAM-2 source registry and endpoint integrity smoke tests
BEGIN;
DO $$
DECLARE
  source_a uuid;
  source_b uuid;
  endpoint_a uuid;
  endpoint_b uuid;
  run_a uuid;
  rejected boolean;
BEGIN
  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('registry-source-a','Registry Source A','shared.registry.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO source_a;

  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('registry-source-b','Registry Source B','shared.registry.invalid','test','B','manual','approved','testing','SAM operations')
  RETURNING id INTO source_b;
  IF source_a=source_b THEN RAISE EXCEPTION 'Source identities unexpectedly collided'; END IF;

  INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
  SELECT source_a, r.review_type, 'approved', 'smoke-test'
  FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) AS r(review_type);

  INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled)
  VALUES(source_a,'rss-main','Main RSS','rss','https://shared.registry.invalid/feed.xml','rss_atom','rss-v1','testing',false)
  RETURNING id INTO endpoint_a;

  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref)
  SELECT source_a,endpoint_a,config_revision,'success','smoke-test'
  FROM source_endpoints WHERE id=endpoint_a;
  UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id=endpoint_a;

  INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled,last_tested_at)
  VALUES(source_a,'api-secondary','Secondary API','api','https://shared.registry.invalid/api','public_api','json-api-v1','paused',false,now())
  RETURNING id INTO endpoint_b;

  -- Independent endpoint pause must not affect the active sibling.
  IF (SELECT lifecycle_state FROM source_endpoints WHERE id=endpoint_a) <> 'active'
     OR (SELECT lifecycle_state FROM source_endpoints WHERE id=endpoint_b) <> 'paused' THEN
    RAISE EXCEPTION 'Endpoint lifecycle isolation failed';
  END IF;

  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('registry-source-c','Registry Source C','c.registry.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO source_b;

  rejected := false;
  BEGIN
    INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled,last_tested_at)
    VALUES(source_b,'not-cleared','Not cleared','rss','https://c.registry.invalid/feed','rss_atom','rss-v1','active',true,now());
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Endpoint activated without governance reviews'; END IF;

  INSERT INTO source_runs(source_id,endpoint_id,status)
  VALUES(source_a,endpoint_a,'running') RETURNING id INTO run_a;

  rejected := false;
  BEGIN
    INSERT INTO source_runs(source_id,endpoint_id,status)
    VALUES(source_b,endpoint_a,'running');
  EXCEPTION WHEN foreign_key_violation THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Run accepted endpoint belonging to another source'; END IF;

  -- Source activation is allowed only after owner, governance and tested active endpoint exist.
  UPDATE sources SET status='active' WHERE id=source_a;
END $$;
ROLLBACK;
