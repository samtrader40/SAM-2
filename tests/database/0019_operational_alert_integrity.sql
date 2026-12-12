-- SAM-2 database smoke test 0019: durable operational alert lifecycle
BEGIN;

DO $$
DECLARE
  v_count integer;
  v_status text;
  v_events integer;
  v_key text := 'ci_alert_lifecycle';
BEGIN
  v_count := sync_operational_alerts(
    jsonb_build_array(jsonb_build_object(
      'key',v_key,'severity','warning',
      'payload',jsonb_build_object('status','degraded','expired_leases',1,'oldest_queued_age_seconds',700,'degraded_active_endpoints',0,'security_failures_24h',0)
    ))
  );
  IF v_count <> 1 THEN RAISE EXCEPTION 'alert sync did not process one active alert'; END IF;

  SELECT status INTO v_status FROM operational_alerts WHERE alert_key=v_key;
  IF v_status <> 'active' THEN RAISE EXCEPTION 'alert was not opened'; END IF;

  PERFORM sync_operational_alerts(
    jsonb_build_array(jsonb_build_object(
      'key',v_key,'severity','critical',
      'payload',jsonb_build_object('status','degraded','expired_leases',1,'oldest_queued_age_seconds',700,'degraded_active_endpoints',1,'security_failures_24h',2)
    ))
  );
  SELECT count(*) INTO v_events FROM operational_alert_events
    WHERE alert_key=v_key AND event_type IN ('opened','severity_changed');
  IF v_events <> 2 THEN RAISE EXCEPTION 'alert severity transition was not recorded'; END IF;

  PERFORM sync_operational_alerts('[]'::jsonb);
  SELECT status INTO v_status FROM operational_alerts WHERE alert_key=v_key;
  IF v_status <> 'resolved' THEN RAISE EXCEPTION 'stale alert was not resolved'; END IF;

  PERFORM sync_operational_alerts(
    jsonb_build_array(jsonb_build_object(
      'key',v_key,'severity','critical','payload',jsonb_build_object('status','degraded','expired_leases',1)
    ))
  );
  SELECT count(*) INTO v_events FROM operational_alert_events
    WHERE alert_key=v_key AND event_type='reopened';
  IF v_events <> 1 THEN RAISE EXCEPTION 'alert reopening was not recorded'; END IF;

  BEGIN
    UPDATE operational_alert_events SET severity='warning' WHERE alert_key=v_key;
    RAISE EXCEPTION 'Operational alert event mutation unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Operational alert event mutation unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%append-only%' THEN RAISE; END IF;
  END;

  BEGIN
    INSERT INTO operational_alert_events(alert_id,alert_key,event_type,severity,payload)
    SELECT id,alert_key,'opened','warning','{}'::jsonb
      FROM operational_alerts WHERE alert_key=v_key;
    RAISE EXCEPTION 'Direct operational alert event insertion unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Direct operational alert event insertion unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%append-only%' THEN RAISE; END IF;
  END;

  BEGIN
    INSERT INTO operational_alerts(alert_key,severity,status)
    VALUES ('direct_alert_insert','warning','active');
    RAISE EXCEPTION 'Direct operational alert insertion unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Direct operational alert insertion unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%sync_operational_alerts%' THEN RAISE; END IF;
  END;

  BEGIN
    UPDATE operational_alerts SET status='resolved',resolved_at=now() WHERE alert_key=v_key;
    RAISE EXCEPTION 'Direct operational alert state mutation unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Direct operational alert state mutation unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%sync_operational_alerts%' THEN RAISE; END IF;
  END;

  BEGIN
    PERFORM sync_operational_alerts(
      jsonb_build_array(jsonb_build_object(
        'key',v_key,'severity','warning',
        'payload',jsonb_build_object('raw_url','https://secret.example')
      ))
    );
    RAISE EXCEPTION 'Unsafe operational alert payload unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Unsafe operational alert payload unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%unsupported fields%' THEN RAISE; END IF;
  END;
END;
$$;

ROLLBACK;
