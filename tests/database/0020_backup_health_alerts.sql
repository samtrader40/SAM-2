-- SAM-2 database smoke test 0020: fixed backup freshness and integrity alert counters
BEGIN;

DO $$
DECLARE
  v_key text := 'ci_backup_health';
  v_status text;
  v_severity text;
  v_age numeric;
  v_missing numeric;
  v_integrity numeric;
BEGIN
  PERFORM sync_operational_alerts(
    jsonb_build_array(jsonb_build_object(
      'key',v_key,'severity','critical',
      'payload',jsonb_build_object(
        'status','degraded',
        'expired_leases',0,
        'oldest_queued_age_seconds',0,
        'degraded_active_endpoints',0,
        'security_failures_24h',0,
        'backup_age_seconds',0,
        'backup_missing',1,
        'backup_integrity_failures',0
      )
    ))
  );

  SELECT status,severity,
         (payload->>'backup_age_seconds')::numeric,
         (payload->>'backup_missing')::numeric,
         (payload->>'backup_integrity_failures')::numeric
    INTO v_status,v_severity,v_age,v_missing,v_integrity
    FROM operational_alerts WHERE alert_key=v_key;
  IF v_status <> 'active' OR v_severity <> 'critical'
     OR v_age <> 0 OR v_missing <> 1 OR v_integrity <> 0 THEN
    RAISE EXCEPTION 'backup-missing alert payload was not preserved';
  END IF;

  BEGIN
    PERFORM sync_operational_alerts(
      jsonb_build_array(jsonb_build_object(
        'key',v_key,'severity','critical',
        'payload',jsonb_build_object('status','degraded','backup_missing',2)
      ))
    );
    RAISE EXCEPTION 'Invalid backup_missing counter unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Invalid backup_missing counter unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%zero or one%' THEN RAISE; END IF;
  END;

  BEGIN
    PERFORM sync_operational_alerts(
      jsonb_build_array(jsonb_build_object(
        'key',v_key,'severity','critical',
        'payload',jsonb_build_object('status','degraded','backup_integrity_failures',-1)
      ))
    );
    RAISE EXCEPTION 'Negative backup integrity counter unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Negative backup integrity counter unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%non-negative%' THEN RAISE; END IF;
  END;

  BEGIN
    PERFORM sync_operational_alerts(
      jsonb_build_array(jsonb_build_object(
        'key',v_key,'severity','critical',
        'payload',jsonb_build_object('status','degraded','backup_path','/private/path')
      ))
    );
    RAISE EXCEPTION 'Backup path payload unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Backup path payload unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%unsupported fields%' THEN RAISE; END IF;
  END;
  PERFORM sync_operational_alerts('[]'::jsonb);
  SELECT status INTO v_status
    FROM operational_alerts WHERE alert_key=v_key;
  IF v_status <> 'resolved' THEN
    RAISE EXCEPTION 'Healthy recovery snapshot did not resolve backup alert';
  END IF;
  IF NOT EXISTS (
    SELECT 1 FROM operational_alert_events
    WHERE alert_key=v_key AND event_type='resolved'
  ) THEN
    RAISE EXCEPTION 'Backup alert resolution event was not persisted';
  END IF;
END;
$$;

ROLLBACK;
