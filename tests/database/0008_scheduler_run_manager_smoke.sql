-- SAM-2 scheduler and worker control-plane regression tests
BEGIN;
DO $$
DECLARE
  source_id_a uuid;
  source_id_b uuid;
  endpoint_a uuid;
  endpoint_b uuid;
  run_id_a uuid;
  run_id_b uuid;
  retry_id uuid;
  claimed source_runs%ROWTYPE;
  count_queued integer;
  cancelled boolean;
BEGIN
  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('scheduler-source-a','Scheduler Source A','scheduler-a.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO source_id_a;

  INSERT INTO sources(source_key,name,canonical_domain,source_class,authority_tier,access_method,terms_review_status,status,owner_label)
  VALUES('scheduler-source-b','Scheduler Source B','scheduler-b.invalid','test','A','manual','approved','testing','SAM operations')
  RETURNING id INTO source_id_b;

  INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
  SELECT source_id_a,r.review_type,'approved','scheduler-test'
  FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type);
  INSERT INTO source_reviews(source_id,review_type,outcome,reviewer_ref)
  SELECT source_id_b,r.review_type,'approved','scheduler-test'
  FROM (VALUES ('terms'),('robots'),('privacy'),('copyright'),('access_policy')) r(review_type);

  INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled)
  VALUES(source_id_a,'feed-a','Feed A','rss','https://shared-scheduler.invalid/a','rss_atom','rss-v1','testing',false)
  RETURNING id INTO endpoint_a;
  INSERT INTO source_endpoints(source_id,endpoint_key,display_name,endpoint_type,endpoint_url,access_method,adapter_key,lifecycle_state,enabled)
  VALUES(source_id_b,'feed-b','Feed B','rss','https://shared-scheduler.invalid/b','rss_atom','rss-v1','testing',false)
  RETURNING id INTO endpoint_b;

  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref)
  SELECT source_id_a,endpoint_a,config_revision,'success','scheduler-test' FROM source_endpoints WHERE id=endpoint_a;
  INSERT INTO source_endpoint_tests(source_id,endpoint_id,config_revision,outcome,tester_ref)
  SELECT source_id_b,endpoint_b,config_revision,'success','scheduler-test' FROM source_endpoints WHERE id=endpoint_b;

  UPDATE source_endpoints SET lifecycle_state='active',enabled=true WHERE id IN (endpoint_a,endpoint_b);
  UPDATE sources SET status='active' WHERE id IN (source_id_a,source_id_b);

  UPDATE source_host_runtime SET max_concurrent_runs=1,min_interval_ms=0
  WHERE host_key='shared-scheduler.invalid';
  INSERT INTO source_host_runtime(host_key,max_concurrent_runs,min_interval_ms)
  VALUES('shared-scheduler.invalid',1,0) ON CONFLICT(host_key)
  DO UPDATE SET max_concurrent_runs=1,min_interval_ms=0,next_request_at='-infinity';

  SELECT enqueue_due_source_runs(10,0) INTO count_queued;
  IF count_queued <> 2 THEN RAISE EXCEPTION 'Expected 2 due runs, got %',count_queued; END IF;

  -- Enqueue is idempotent and does not duplicate already-advanced schedule slots.
  SELECT enqueue_due_source_runs(10,0) INTO count_queued;
  IF count_queued <> 0 THEN RAISE EXCEPTION 'Duplicate scheduler enqueue occurred'; END IF;

  SELECT * INTO claimed FROM claim_source_run('worker-a',120);
  IF claimed.id IS NULL OR claimed.status <> 'running' THEN
    RAISE EXCEPTION 'Worker did not atomically claim a run';
  END IF;
  run_id_a := claimed.id;

  -- Host concurrency cap is shared across two separate sources/endpoints.
  SELECT * INTO claimed FROM claim_source_run('worker-b',120);
  IF claimed.id IS NOT NULL THEN RAISE EXCEPTION 'Host concurrency limit was exceeded'; END IF;

  IF NOT renew_source_run_lease(run_id_a,'worker-a',120) THEN
    RAISE EXCEPTION 'Lease renewal failed for owning worker';
  END IF;
  IF renew_source_run_lease(run_id_a,'worker-b',120) THEN
    RAISE EXCEPTION 'Non-owner worker renewed a lease';
  END IF;

  IF NOT finish_source_run(run_id_a,'worker-a','failed','transient_network',0,0,1,'temporary network failure','{}'::jsonb) THEN
    RAISE EXCEPTION 'Owner could not finish claimed run';
  END IF;
  retry_id := retry_source_run(run_id_a,3,1,10);
  IF retry_source_run(run_id_a,3,1,10) <> retry_id THEN
    RAISE EXCEPTION 'Repeated retry request created a second retry attempt';
  END IF;
  IF retry_id IS NULL OR NOT EXISTS (
    SELECT 1 FROM source_runs WHERE id=retry_id AND status='queued'
      AND attempt_number=2 AND parent_run_id=run_id_a AND run_kind='retry'
  ) THEN RAISE EXCEPTION 'Transient failure retry was not created'; END IF;

  -- Non-transient failure classes must not be retried.
  UPDATE source_runs SET failure_class='forbidden' WHERE id=retry_id;
  cancelled := false;
  BEGIN
    PERFORM retry_source_run(retry_id,3,1,10);
  EXCEPTION WHEN raise_exception THEN cancelled := true;
  END;
  IF NOT cancelled THEN RAISE EXCEPTION 'Forbidden run was automatically retried'; END IF;

  -- Queued manual cancellation is terminal and does not require a worker.
  run_id_b := request_manual_source_run(endpoint_b,'manual-smoke-001','operator-test','verify manual queue');
  IF run_id_b IS NULL THEN RAISE EXCEPTION 'Manual run request returned no id'; END IF;
  IF request_source_run_cancellation(run_id_b,'test cancellation') <> 'cancelled' THEN
    RAISE EXCEPTION 'Queued run cancellation failed';
  END IF;
  IF EXISTS (SELECT 1 FROM source_runs WHERE id=run_id_b AND status='queued') THEN
    RAISE EXCEPTION 'Cancelled manual run remained queued';
  END IF;

  -- Expired worker leases are converted into failed attempts for explicit recovery.
  -- Create a second claimed run to exercise lease expiry recovery.
  UPDATE source_endpoints SET next_due_at=now()-interval '1 second' WHERE id=endpoint_b;
  PERFORM enqueue_due_source_runs(10,0);
  SELECT * INTO claimed FROM claim_source_run('worker-recovery',120);
  IF claimed.id IS NULL THEN RAISE EXCEPTION 'Could not claim recovery fixture run'; END IF;
  UPDATE source_runs SET lease_expires_at=now()-interval '1 second' WHERE id=claimed.id;
  IF recover_expired_source_run_leases(10) <> 1 THEN
    RAISE EXCEPTION 'Expired lease recovery did not mark one run failed';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM source_runs WHERE id=claimed.id AND status='failed' AND failure_class='worker_lease_expired') THEN
    RAISE EXCEPTION 'Expired worker attempt was not preserved as failed';
  END IF;
END $$;
ROLLBACK;
