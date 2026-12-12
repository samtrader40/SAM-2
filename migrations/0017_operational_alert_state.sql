-- SAM-2 migration 0017: durable operational alert state and append-only event history
BEGIN;

CREATE TABLE operational_alerts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  alert_key text NOT NULL UNIQUE,
  severity text NOT NULL CHECK (severity IN ('warning','high','critical')),
  status text NOT NULL CHECK (status IN ('active','resolved')),
  first_seen_at timestamptz NOT NULL DEFAULT now(),
  last_seen_at timestamptz NOT NULL DEFAULT now(),
  resolved_at timestamptz,
  occurrence_count bigint NOT NULL DEFAULT 1 CHECK (occurrence_count > 0),
  payload jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(payload)='object'),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK ((status='active' AND resolved_at IS NULL) OR
         (status='resolved' AND resolved_at IS NOT NULL))
);

CREATE INDEX operational_alerts_active_idx
  ON operational_alerts(severity, last_seen_at DESC)
  WHERE status='active';

CREATE TABLE operational_alert_events (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  alert_id uuid NOT NULL REFERENCES operational_alerts(id),
  alert_key text NOT NULL,
  event_type text NOT NULL CHECK (event_type IN ('opened','reopened','severity_changed','resolved')),
  severity text NOT NULL CHECK (severity IN ('warning','high','critical')),
  payload jsonb NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(payload)='object'),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX operational_alert_events_history_idx
  ON operational_alert_events(alert_key, created_at DESC);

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

  FOR item IN SELECT value FROM jsonb_array_elements(p_alerts)
  LOOP
    IF jsonb_typeof(item) <> 'object'
       OR jsonb_typeof(item->'key') <> 'string'
       OR jsonb_typeof(item->'severity') <> 'string'
       OR COALESCE(jsonb_typeof(item->'payload'),'object') <> 'object' THEN
      RAISE EXCEPTION 'invalid operational alert object';
    END IF;
    v_key := item->>'key';
    v_severity := item->>'severity';
    v_payload := COALESCE(item->'payload','{}'::jsonb);
    IF v_key !~ '^[a-z][a-z0-9_]{1,79}$'
       OR v_severity NOT IN ('warning','high','critical') THEN
      RAISE EXCEPTION 'invalid operational alert key or severity';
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

  RETURN v_count;
END;
$$;

COMMENT ON TABLE operational_alerts IS
  'Current durable operational alert state; payloads must contain safe counters and fixed reason codes only.';
COMMENT ON TABLE operational_alert_events IS
  'Append-only lifecycle history for operational alerts; not an external notification delivery receipt.';
COMMENT ON FUNCTION sync_operational_alerts(jsonb) IS
  'Synchronizes active health alerts and records opened, reopened, severity-changed, and resolved transitions. Does not deliver external notifications.';

COMMIT;
