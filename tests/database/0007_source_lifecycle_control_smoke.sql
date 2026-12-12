-- SAM-2 source lifecycle and collection control-plane regression tests
BEGIN;
DO $$
DECLARE
  source_a uuid;
  source_b uuid;
  endpoint_a uuid;
  endpoint_b uuid;
  run_a uuid;
  test_id uuid;
  rejected boolean;
  revision_now integer;
BEGIN
  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('lifecycle-source-a','Lifecycle Source A','lifecycle-a.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO source_a;

  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('lifecycle-source-b','Lifecycle Source B','lifecycle-b.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO source_b;

  INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
  SELECT source_a,r.review_type,'approved','lifecycle-test'
  FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type);

  INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled)
  VALUES(source_a,'main','Main feed','rss','https://lifecycle-a.invalid/feed','rss_atom','rss-v1','testing',false)
  RETURNING id INTO endpoint_a;

  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref)
  SELECT source_a,endpoint_a,config_revision,'success','smoke-test'
  FROM source_endpoints WHERE id=endpoint_a;

  UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id=endpoint_a;

  -- Source-level approvals are inherited, but a restricted endpoint override blocks it.
  INSERT INTO source_reviews(source_id,endpoint_id,review_type,outcome,reviewer_ref)
  VALUES(source_a,endpoint_a,'robots','restricted','policy-reviewer');

  IF EXISTS (SELECT 1 FROM source_endpoint_scheduling_eligibility WHERE endpoint_id=endpoint_a) THEN
    RAISE EXCEPTION 'Endpoint with restricted endpoint-level governance became eligible';
  END IF;

  INSERT INTO source_reviews(source_id,endpoint_id,review_type,outcome,reviewer_ref)
  VALUES(source_a,endpoint_a,'robots','approved','policy-reviewer');
  UPDATE source_reviews SET reviewed_at=now()+interval '1 second'
  WHERE source_id=source_a AND endpoint_id=endpoint_a AND review_type='robots' AND outcome='approved';

  UPDATE sources SET status='active' WHERE id=source_a;
  IF NOT EXISTS (SELECT 1 FROM source_endpoint_scheduling_eligibility WHERE endpoint_id=endpoint_a) THEN
    RAISE EXCEPTION 'Eligible endpoint missing from scheduling view';
  END IF;

  -- Configuration change increments revision and invalidates prior test evidence.
  UPDATE source_endpoints SET poll_interval_seconds=poll_interval_seconds+60 WHERE id=endpoint_a;
  SELECT config_revision INTO revision_now FROM source_endpoints WHERE id=endpoint_a;
  IF revision_now <> 2 THEN RAISE EXCEPTION 'Endpoint config revision did not increment'; END IF;
  IF EXISTS (SELECT 1 FROM source_endpoint_scheduling_eligibility WHERE endpoint_id=endpoint_a) THEN
    RAISE EXCEPTION 'Stale endpoint test incorrectly passed after config revision';
  END IF;

  rejected := false;
  BEGIN
    UPDATE source_endpoints SET lifecycle_state='retired' WHERE id=endpoint_a;
    UPDATE source_endpoints SET lifecycle_state='active' WHERE id=endpoint_a;
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Retired endpoint was reactivated'; END IF;

  -- Run idempotency key is unique.
  INSERT INTO source_runs(source_id,endpoint_id,status,idempotency_key)
  VALUES(source_a,endpoint_a,'queued','slot:lifecycle-a:001') RETURNING id INTO run_a;
  rejected := false;
  BEGIN
    INSERT INTO source_runs(source_id,endpoint_id,status,idempotency_key)
    VALUES(source_a,endpoint_a,'queued','slot:lifecycle-a:001');
  EXCEPTION WHEN unique_violation THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Duplicate schedule slot was accepted'; END IF;

  -- Run transitions are one-way; terminal run cannot be restarted.
  UPDATE source_runs SET status='running',lease_owner='worker-1',lease_expires_at=now()+interval '1 minute' WHERE id=run_a;
  UPDATE source_runs SET status='succeeded' WHERE id=run_a;
  rejected := false;
  BEGIN
    UPDATE source_runs SET status='running' WHERE id=run_a;
  EXCEPTION WHEN raise_exception THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Terminal run restarted'; END IF;

  -- Endpoint-specific review cannot be attached to another source's endpoint.
  rejected := false;
  BEGIN
    INSERT INTO source_reviews(source_id,endpoint_id,review_type,outcome,reviewer_ref)
    VALUES(source_b,endpoint_a,'terms','approved','smoke-test');
  EXCEPTION WHEN raise_exception OR foreign_key_violation THEN rejected := true;
  END;
  IF NOT rejected THEN RAISE EXCEPTION 'Cross-source governance review accepted'; END IF;
END $$;
ROLLBACK;
