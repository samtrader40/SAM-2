-- SAM-2 Retry-After backoff regression test
BEGIN;
DO $$
DECLARE
  sid uuid;
  eid uuid;
  rid uuid;
  retry_id uuid;
  claimed source_runs%ROWTYPE;
  started_at timestamptz;
  retry_at timestamptz;
  endpoint_runs bigint;
  endpoint_failures bigint;
  rate_limited_failures bigint;
  v_queued_runs bigint;
  v_rejected boolean;
BEGIN
  INSERT INTO sources(
    source_key,name,canonical_domain,source_class,authority_tier,
    access_method,terms_review_status,status,owner_label
  ) VALUES(
    'retry-after-'||gen_random_uuid()::text,'Retry-After Source',
    'retry-after.invalid','test','A','manual','approved','testing','SAM CI'
  ) RETURNING id INTO sid;

  INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
  SELECT sid,r.review_type,'approved','retry-after-test'
  FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type);

  INSERT INTO source_endpoints(
    source_id,endpoint_key,display_name,endpoint_type,endpoint_url,
    access_method,adapter_key,lifecycle_state,enabled
  ) VALUES(
    sid,'feed','Retry Feed','rss','https://retry-after.invalid/feed',
    'rss_atom','rss-v1','testing',false
  ) RETURNING id INTO eid;

  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref)
  SELECT sid,eid,config_revision,'success','retry-after-test'
  FROM source_endpoints WHERE id=eid;

  UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id=eid;
  UPDATE sources SET status='active' WHERE id=sid;

  rid := request_manual_source_run(eid,'retry-after-manual-'||gen_random_uuid()::text,
                                   'sam-ci','test bounded Retry-After');
  SELECT * INTO claimed FROM claim_source_run('retry-after-worker',120);
  IF claimed.id IS DISTINCT FROM rid THEN
    RAISE EXCEPTION 'Retry-After fixture run was not claimed';
  END IF;

  started_at := clock_timestamp();
  IF NOT finish_source_run(
    rid,'retry-after-worker','failed','rate_limited',0,0,1,
    'Rate limited; retry later','{"retry_after_seconds":120}'::jsonb
  ) THEN
    RAISE EXCEPTION 'Rate-limited run did not finish';
  END IF;

  retry_id := retry_source_run(rid,5,30,3600);
  SELECT available_at INTO retry_at FROM source_runs WHERE id=retry_id;
  IF retry_id IS NULL OR retry_at < started_at + interval '115 seconds' THEN
    RAISE EXCEPTION 'Retry did not honor the bounded Retry-After hint';
  END IF;
  IF retry_source_run(rid,5,30,3600) IS DISTINCT FROM retry_id THEN
    RAISE EXCEPTION 'Retry-After retry creation was not idempotent';
  END IF;

  SELECT runs_24h,failures_24h INTO endpoint_runs,endpoint_failures
  FROM source_collection_health WHERE endpoint_id=eid;
  IF endpoint_runs < 1 OR endpoint_failures < 1 THEN
    RAISE EXCEPTION 'Per-endpoint collection health view is incorrect';
  END IF;
  SELECT failures_24h INTO rate_limited_failures
  FROM source_collection_failure_metrics WHERE failure_class='rate_limited';
  IF rate_limited_failures < 1 THEN
    RAISE EXCEPTION 'Failure-class metrics view is incorrect';
  END IF;
  SELECT queued_runs INTO v_queued_runs FROM source_collection_queue_metrics;
  IF v_queued_runs < 1 THEN
    RAISE EXCEPTION 'Queue metrics view is incorrect';
  END IF;

  IF source_endpoint_host('https://EXAMPLE.ORG.:443/feed') <> 'example.org' THEN
    RAISE EXCEPTION 'Host scheduling key was not canonicalized';
  END IF;
  v_rejected := false;
  BEGIN
    PERFORM source_endpoint_host('https://127.0.0.1/feed');
  EXCEPTION WHEN OTHERS THEN
    v_rejected := true;
  END;
  IF NOT v_rejected THEN
    RAISE EXCEPTION 'IP-literal host scheduling key was accepted';
  END IF;
  v_rejected := false;
  BEGIN
    PERFORM source_endpoint_host('https://user@example.org/feed');
  EXCEPTION WHEN OTHERS THEN
    v_rejected := true;
  END;
  IF NOT v_rejected THEN
    RAISE EXCEPTION 'Credential-bearing host scheduling key was accepted';
  END IF;
END $$;
ROLLBACK;
