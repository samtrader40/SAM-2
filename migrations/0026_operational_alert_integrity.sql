-- SAM-2 migration 0026: operational alert integrity and safe payload enforcement.
BEGIN;

CREATE FUNCTION protect_operational_alert_state() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP='DELETE' THEN
    RAISE EXCEPTION 'Operational alert state cannot be deleted; resolve it through synchronization';
  END IF;
  IF current_setting('sam.operational_alert_sync',true) IS DISTINCT FROM 'on' THEN
    RAISE EXCEPTION 'Operational alert state must be changed through sync_operational_alerts';
  END IF;
  IF TG_OP='UPDATE' AND OLD.alert_key IS DISTINCT FROM NEW.alert_key THEN
    RAISE EXCEPTION 'Operational alert identity is immutable';
  END IF;
  RETURN NEW;
END;
$$;

CREATE TRIGGER operational_alert_state_guard
BEFORE INSERT OR UPDATE OR DELETE ON operational_alerts
FOR EACH ROW EXECUTE FUNCTION protect_operational_alert_state();

CREATE FUNCTION protect_operational_alert_event() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP='INSERT'
     AND current_setting('sam.operational_alert_sync',true)='on' THEN
    RETURN NEW;
  END IF;
  RAISE EXCEPTION 'Operational alert events are append-only and managed by synchronization';
END;
$$;

CREATE TRIGGER operational_alert_events_immutable
BEFORE INSERT OR UPDATE OR DELETE ON operational_alert_events
FOR EACH ROW EXECUTE FUNCTION protect_operational_alert_event();

CREATE OR REPLACE FUNCTION sync_operational_alerts(p_alerts jsonb)
RETURNS integer
LANGUAGE plpgsql
AS $$
DECLARE
  item jsonb;
  v_key text;
  v_severity text;
  v_payload jsonb;
  prior operational_alerts%ROWTYPE;
  v_id uuid;
  v_event text;
  v_count integer := 0;
  v_active_keys text[] := ARRAY[]::text[];
BEGIN
  IF jsonb_typeof(p_alerts) <> 'array' THEN
    RAISE EXCEPTION 'operational alerts must be a JSON array';
  END IF;

  PERFORM set_config('sam.operational_alert_sync','on',true);
  FOR item IN SELECT value FROM jsonb_array_elements(p_alerts)
  LOOP
    IF jsonb_typeof(item) <> 'object'
       OR jsonb_typeof(item->'key') <> 'string'
       OR jsonb_typeof(item->'severity') <> 'string'
       OR COALESCE(jsonb_typeof(item->'payload'),'object') <> 'object' THEN
      RAISE EXCEPTION 'invalid operational alert object';
    END IF;
    IF EXISTS (
      SELECT 1 FROM jsonb_object_keys(item) AS supplied(key)
      WHERE supplied.key NOT IN ('key','severity','payload')
    ) THEN
      RAISE EXCEPTION 'operational alert contains unsupported fields';
    END IF;

    v_key := item->>'key';
    v_severity := item->>'severity';
    v_payload := COALESCE(item->'payload','{}'::jsonb);
    IF v_key !~ '^[a-z][a-z0-9_]{1,79}$'
       OR v_severity NOT IN ('warning','high','critical') THEN
      RAISE EXCEPTION 'invalid operational alert key or severity';
    END IF;
    IF EXISTS (
      SELECT 1 FROM jsonb_object_keys(v_payload) AS supplied(key)
      WHERE supplied.key NOT IN (
        'status','expired_leases','oldest_queued_age_seconds',
        'degraded_active_endpoints','security_failures_24h'
      )
    ) THEN
      RAISE EXCEPTION 'operational alert payload contains unsupported fields';
    END IF;
    IF v_payload ? 'status'
       AND (jsonb_typeof(v_payload->'status') <> 'string'
            OR v_payload->>'status' NOT IN ('ok','degraded')) THEN
      RAISE EXCEPTION 'operational alert status must be a fixed health state';
    END IF;
    IF EXISTS (
      SELECT 1 FROM jsonb_each(v_payload) AS entry(key,value)
      WHERE entry.key <> 'status' AND jsonb_typeof(entry.value) <> 'number'
    ) THEN
      RAISE EXCEPTION 'operational alert counters must be numbers';
    END IF;
    IF EXISTS (
      SELECT 1 FROM jsonb_each(v_payload) AS entry(key,value)
      WHERE entry.key <> 'status' AND (entry.value #>> '{}')::numeric < 0
    ) THEN
      RAISE EXCEPTION 'operational alert counters must be non-negative';
    END IF;
    IF v_key = ANY(v_active_keys) THEN
      RAISE EXCEPTION 'duplicate operational alert key';
    END IF;
    v_active_keys := array_append(v_active_keys,v_key);

    SELECT * INTO prior FROM operational_alerts
      WHERE alert_key=v_key FOR UPDATE;
    IF NOT FOUND THEN
      INSERT INTO operational_alerts(alert_key,severity,status,payload)
      VALUES(v_key,v_severity,'active',v_payload)
      RETURNING id INTO v_id;
      v_event := 'opened';
    ELSE
      v_id := prior.id;
      IF prior.status='resolved' THEN
        v_event := 'reopened';
      ELSIF prior.severity IS DISTINCT FROM v_severity THEN
        v_event := 'severity_changed';
      ELSE
        v_event := NULL;
      END IF;
      PERFORM set_config('sam.operational_alert_sync','on',true);
      UPDATE operational_alerts
      SET severity=v_severity,status='active',last_seen_at=now(),
          resolved_at=NULL,occurrence_count=occurrence_count+1,
          payload=v_payload,updated_at=now()
      WHERE id=v_id;
    END IF;

    IF v_event IS NOT NULL THEN
      INSERT INTO operational_alert_events(alert_id,alert_key,event_type,severity,payload)
      VALUES(v_id,v_key,v_event,v_severity,v_payload);
    END IF;
    v_count := v_count+1;
  END LOOP;

  PERFORM set_config('sam.operational_alert_sync','on',true);
  FOR prior IN
    SELECT * FROM operational_alerts
    WHERE status='active' AND NOT (alert_key=ANY(v_active_keys))
    FOR UPDATE
  LOOP
    UPDATE operational_alerts
      SET status='resolved',resolved_at=now(),updated_at=now()
      WHERE id=prior.id;
    INSERT INTO operational_alert_events(alert_id,alert_key,event_type,severity,payload)
      VALUES(prior.id,prior.alert_key,'resolved',prior.severity,prior.payload);
  END LOOP;

  PERFORM set_config('sam.operational_alert_sync','off',true);
  RETURN v_count;
END;
$$;

COMMENT ON FUNCTION sync_operational_alerts(jsonb) IS
  'Synchronizes fixed, safe health counters only; rejects arbitrary fields and records durable lifecycle events.';

COMMIT;
