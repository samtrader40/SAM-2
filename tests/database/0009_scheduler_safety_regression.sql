-- SAM-2 scheduler hardening regression tests
BEGIN;
DO $$
DECLARE
  sid uuid; eid uuid; rid uuid; claimed source_runs%ROWTYPE;
  failed_test_rejected boolean := false;
BEGIN
  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('scheduler-latest-test','Latest Test Source','latest-test.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO sid;
  INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
  SELECT sid,r.review_type,'approved','latest-test'
  FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type);
  INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled)
  VALUES(sid,'feed','Feed','rss','https://latest-test.invalid/feed','rss_atom','rss-v1','testing',false)
  RETURNING id INTO eid;
  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref,tested_at)
  SELECT sid,eid,config_revision,'success','test',now() FROM source_endpoints WHERE id=eid;
  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref,tested_at)
  SELECT sid,eid,config_revision,'failure','test',now()+interval '1 second' FROM source_endpoints WHERE id=eid;
  BEGIN
    UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id=eid;
  EXCEPTION WHEN raise_exception THEN failed_test_rejected := true;
  END;
  IF NOT failed_test_rejected THEN RAISE EXCEPTION 'A stale earlier success overrode the latest failed endpoint test'; END IF;
END $$;
ROLLBACK;
