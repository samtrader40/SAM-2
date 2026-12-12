-- SAM-2 migration 0025: security event monitoring and incident response.
BEGIN;

CREATE TABLE reviewer_security_events (
  id bigserial PRIMARY KEY,
  event_type text NOT NULL CHECK (event_type IN (
    'auth.login_success','auth.login_failure',
    'session.created','session.revoked',
    'account.created','account.updated'
  )),
  severity text NOT NULL CHECK (severity IN ('info','warning','high','critical')),
  actor_user_id uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  username_key text,
  client_ip inet,
  session_id uuid,
  details jsonb NOT NULL DEFAULT '{}'::jsonb,
  occurred_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX reviewer_security_events_time_idx
  ON reviewer_security_events(occurred_at DESC,id DESC);
CREATE INDEX reviewer_security_events_actor_idx
  ON reviewer_security_events(actor_user_id,occurred_at DESC);
CREATE INDEX reviewer_security_events_ip_idx
  ON reviewer_security_events(client_ip,occurred_at DESC)
  WHERE client_ip IS NOT NULL;
CREATE INDEX reviewer_security_events_type_idx
  ON reviewer_security_events(event_type,occurred_at DESC);

CREATE FUNCTION reject_reviewer_security_event_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'Reviewer security events are immutable';
END;
$$;
CREATE TRIGGER reviewer_security_events_immutable
BEFORE UPDATE OR DELETE ON reviewer_security_events
FOR EACH ROW EXECUTE FUNCTION reject_reviewer_security_event_mutation();

CREATE FUNCTION capture_reviewer_login_security_event() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  actor_id uuid;
BEGIN
  SELECT id INTO actor_id FROM reviewer_users WHERE lower(username)=NEW.username_key;
  INSERT INTO reviewer_security_events(
    event_type,severity,actor_user_id,username_key,client_ip,details
  ) VALUES (
    CASE WHEN NEW.succeeded THEN 'auth.login_success' ELSE 'auth.login_failure' END,
    CASE WHEN NEW.succeeded THEN 'info' ELSE 'warning' END,
    actor_id,NEW.username_key,NEW.client_ip,
    jsonb_build_object('attempt_id',NEW.id)
  );
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_login_security_event
AFTER INSERT ON reviewer_login_attempts
FOR EACH ROW EXECUTE FUNCTION capture_reviewer_login_security_event();

CREATE FUNCTION capture_reviewer_session_security_event() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  actor_id uuid;
BEGIN
  IF TG_OP='INSERT' THEN
    INSERT INTO reviewer_security_events(event_type,severity,actor_user_id,session_id,details)
    VALUES ('session.created','info',NEW.user_id,NEW.id,'{}'::jsonb);
  ELSIF OLD.revoked_at IS NULL AND NEW.revoked_at IS NOT NULL THEN
    actor_id := NULLIF(current_setting('sam.reviewer_actor_id',true),'')::uuid;
    actor_id := COALESCE(actor_id,NEW.user_id);
    INSERT INTO reviewer_security_events(event_type,severity,actor_user_id,session_id,details)
    VALUES ('session.revoked',
            CASE WHEN actor_id=NEW.user_id THEN 'warning' ELSE 'high' END,
            actor_id,NEW.id,jsonb_build_object('revoked_at',NEW.revoked_at));
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_session_created_security_event
AFTER INSERT ON reviewer_sessions
FOR EACH ROW EXECUTE FUNCTION capture_reviewer_session_security_event();
CREATE TRIGGER reviewer_session_revoked_security_event
AFTER UPDATE OF revoked_at ON reviewer_sessions
FOR EACH ROW EXECUTE FUNCTION capture_reviewer_session_security_event();

CREATE FUNCTION capture_reviewer_account_security_event() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  actor_id uuid;
  before_data jsonb;
  after_data jsonb;
BEGIN
  actor_id := NULLIF(current_setting('sam.reviewer_actor_id',true),'')::uuid;
  IF TG_OP='INSERT' THEN
    after_data := jsonb_build_object('role',NEW.role,'enabled',NEW.enabled);
    INSERT INTO reviewer_security_events(event_type,severity,actor_user_id,username_key,details)
    VALUES ('account.created','warning',actor_id,lower(NEW.username),after_data);
  ELSE
    IF OLD.role IS NOT DISTINCT FROM NEW.role
       AND OLD.enabled IS NOT DISTINCT FROM NEW.enabled
       AND OLD.password_hash IS NOT DISTINCT FROM NEW.password_hash
       AND OLD.password_salt IS NOT DISTINCT FROM NEW.password_salt THEN
      RETURN NEW;
    END IF;
    before_data := jsonb_build_object('role',OLD.role,'enabled',OLD.enabled);
    after_data := jsonb_build_object('role',NEW.role,'enabled',NEW.enabled,
      'password_changed',(OLD.password_hash IS DISTINCT FROM NEW.password_hash
                         OR OLD.password_salt IS DISTINCT FROM NEW.password_salt));
    INSERT INTO reviewer_security_events(event_type,severity,actor_user_id,username_key,details)
    VALUES ('account.updated','high',actor_id,lower(NEW.username),
      jsonb_build_object('before',before_data,'after',after_data));
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_account_security_event
AFTER INSERT OR UPDATE ON reviewer_users
FOR EACH ROW EXECUTE FUNCTION capture_reviewer_account_security_event();

CREATE TABLE reviewer_security_incidents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  fingerprint text NOT NULL UNIQUE CHECK (fingerprint ~ '^[a-f0-9]{64}$'),
  category text NOT NULL CHECK (category IN ('login_account_threshold','login_ip_threshold','privilege_change')),
  severity text NOT NULL CHECK (severity IN ('medium','high','critical')),
  status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','acknowledged','resolved')),
  title text NOT NULL CHECK (length(trim(title)) BETWEEN 5 AND 180),
  subject_hash text NOT NULL CHECK (subject_hash ~ '^[a-f0-9]{64}$'),
  occurrence_count integer NOT NULL CHECK (occurrence_count >= 1),
  first_seen_at timestamptz NOT NULL,
  last_seen_at timestamptz NOT NULL,
  created_by uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  acknowledged_by uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  acknowledged_at timestamptz,
  resolved_by uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  resolved_at timestamptz,
  resolution text NOT NULL DEFAULT '',
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK ((status='resolved') = (resolved_at IS NOT NULL)),
  CHECK (status <> 'acknowledged' OR acknowledged_at IS NOT NULL)
);
CREATE INDEX reviewer_security_incidents_status_idx
  ON reviewer_security_incidents(status,updated_at DESC);

CREATE TABLE reviewer_security_incident_events (
  id bigserial PRIMARY KEY,
  incident_id uuid NOT NULL REFERENCES reviewer_security_incidents(id) ON DELETE RESTRICT,
  actor_user_id uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  event_type text NOT NULL CHECK (event_type IN ('created','refreshed','acknowledged','resolved','reopened')),
  details jsonb NOT NULL DEFAULT '{}'::jsonb,
  reason text NOT NULL CHECK (length(trim(reason)) BETWEEN 5 AND 500),
  occurred_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX reviewer_security_incident_events_idx
  ON reviewer_security_incident_events(incident_id,occurred_at DESC);

CREATE FUNCTION reject_reviewer_security_incident_event_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'Reviewer incident events are immutable';
END;
$$;
CREATE TRIGGER reviewer_security_incident_events_immutable
BEFORE UPDATE OR DELETE ON reviewer_security_incident_events
FOR EACH ROW EXECUTE FUNCTION reject_reviewer_security_incident_event_mutation();

COMMENT ON TABLE reviewer_security_events IS
  'Append-only, secret-free security telemetry generated from reviewer authentication and identity lifecycle events.';
COMMENT ON TABLE reviewer_security_incidents IS
  'Administrator-managed incident cases derived from threshold alerts; no external notifications are sent.';
COMMENT ON TABLE reviewer_security_incident_events IS
  'Append-only audit trail for incident creation, acknowledgement, resolution, and reopening.';

COMMIT;
