-- SAM-2 database smoke test 0021: fixed backup storage capacity counters
BEGIN;

DO $$
DECLARE
  v_key text := 'ci_backup_storage';
  v_status text;
  v_free_bytes numeric;
  v_free_percent numeric;
  v_inode_percent numeric;
BEGIN
  PERFORM sync_operational_alerts(
    jsonb_build_array(jsonb_build_object(
      'key',v_key,'severity','warning',
      'payload',jsonb_build_object(
        'status','degraded',
        'backup_storage_free_bytes',1073741824,
        'backup_storage_free_percent',4.5,
        'backup_storage_free_inodes_percent',2.5
      )
    ))
  );
  SELECT status,
         (payload->>'backup_storage_free_bytes')::numeric,
         (payload->>'backup_storage_free_percent')::numeric,
         (payload->>'backup_storage_free_inodes_percent')::numeric
    INTO v_status,v_free_bytes,v_free_percent,v_inode_percent
    FROM operational_alerts WHERE alert_key=v_key;
  IF v_status <> 'active' OR v_free_bytes <> 1073741824
     OR v_free_percent <> 4.5 OR v_inode_percent <> 2.5 THEN
    RAISE EXCEPTION 'backup storage capacity counters were not preserved';
  END IF;

  BEGIN
    PERFORM sync_operational_alerts(
      jsonb_build_array(jsonb_build_object(
        'key',v_key,'severity','warning',
        'payload',jsonb_build_object('status','degraded','backup_storage_free_percent',100.1)
      ))
    );
    RAISE EXCEPTION 'Out-of-range disk free percentage unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Out-of-range disk free percentage unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%must not exceed 100%' THEN RAISE; END IF;
  END;

  BEGIN
    PERFORM sync_operational_alerts(
      jsonb_build_array(jsonb_build_object(
        'key',v_key,'severity','warning',
        'payload',jsonb_build_object('status','degraded','backup_directory','/private/backups')
      ))
    );
    RAISE EXCEPTION 'Backup directory payload unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Backup directory payload unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%unsupported fields%' THEN RAISE; END IF;
  END;
END;
$$;

ROLLBACK;
