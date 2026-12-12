-- SAM-2 migration 0023: reviewer administration and immutable governance audit.
BEGIN;

-- Enforce the last-enabled-administrator invariant even for direct SQL updates.
CREATE FUNCTION protect_last_enabled_reviewer_admin() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  enabled_admin_count integer;
BEGIN
  IF TG_OP = 'INSERT' THEN
    IF NEW.role='admin' AND NEW.enabled THEN
      PERFORM pg_advisory_xact_lock(721904223);
    END IF;
    RETURN NEW;
  END IF;
  IF OLD.role='admin' AND OLD.enabled
     AND (NEW.role IS DISTINCT FROM 'admin' OR NEW.enabled IS DISTINCT FROM true) THEN
    PERFORM pg_advisory_xact_lock(721904223);
    SELECT count(*) INTO enabled_admin_count
      FROM reviewer_users WHERE role='admin' AND enabled=true;
    IF enabled_admin_count <= 1 THEN
      RAISE EXCEPTION 'The last enabled administrator cannot be demoted or disabled';
    END IF;
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_last_admin_guard
BEFORE INSERT OR UPDATE OF role,enabled ON reviewer_users
FOR EACH ROW EXECUTE FUNCTION protect_last_enabled_reviewer_admin();

CREATE TABLE reviewer_admin_events (
  id bigserial PRIMARY KEY,
  actor_user_id uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  target_user_id uuid REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  event_type text NOT NULL CHECK (event_type IN (
    'account_created','account_updated','session_revoked'
  )),
  details jsonb NOT NULL DEFAULT '{}'::jsonb,
  reason text NOT NULL DEFAULT '',
  occurred_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE INDEX reviewer_admin_events_target_idx
  ON reviewer_admin_events(target_user_id, occurred_at DESC);
CREATE INDEX reviewer_admin_events_actor_idx
  ON reviewer_admin_events(actor_user_id, occurred_at DESC);

CREATE FUNCTION reject_reviewer_admin_event_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'Reviewer administration audit events are immutable';
END;
$$;
CREATE TRIGGER reviewer_admin_events_immutable
BEFORE UPDATE OR DELETE ON reviewer_admin_events
FOR EACH ROW EXECUTE FUNCTION reject_reviewer_admin_event_mutation();

CREATE FUNCTION audit_reviewer_user_change() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  actor_id uuid;
  event_kind text;
  before_data jsonb;
  after_data jsonb;
  action_reason text;
BEGIN
  actor_id := NULLIF(current_setting('sam.reviewer_actor_id', true), '')::uuid;
  action_reason := COALESCE(NULLIF(current_setting('sam.reviewer_action_reason', true), ''), '');
  IF TG_OP = 'INSERT' THEN
    event_kind := 'account_created';
    before_data := '{}'::jsonb;
    after_data := jsonb_build_object(
      'username',NEW.username,'display_name',NEW.display_name,
      'role',NEW.role,'enabled',NEW.enabled
    );
  ELSE
    event_kind := 'account_updated';
    before_data := jsonb_build_object(
      'username',OLD.username,'display_name',OLD.display_name,
      'role',OLD.role,'enabled',OLD.enabled
    );
    after_data := jsonb_build_object(
      'username',NEW.username,'display_name',NEW.display_name,
      'role',NEW.role,'enabled',NEW.enabled
    );
    IF OLD.display_name IS NOT DISTINCT FROM NEW.display_name
       AND OLD.role IS NOT DISTINCT FROM NEW.role
       AND OLD.enabled IS NOT DISTINCT FROM NEW.enabled
       AND OLD.password_hash IS NOT DISTINCT FROM NEW.password_hash THEN
      RETURN NEW;
    END IF;
    IF OLD.password_hash IS DISTINCT FROM NEW.password_hash THEN
      after_data := after_data || jsonb_build_object('password_changed',true);
    END IF;
  END IF;
  INSERT INTO reviewer_admin_events(actor_user_id,target_user_id,event_type,details,reason)
  VALUES (actor_id,NEW.id,event_kind,
          jsonb_build_object('before',before_data,'after',after_data),action_reason);
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_user_admin_audit
AFTER INSERT OR UPDATE ON reviewer_users
FOR EACH ROW EXECUTE FUNCTION audit_reviewer_user_change();

CREATE FUNCTION audit_reviewer_session_revocation() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  actor_id uuid;
  action_reason text;
BEGIN
  IF OLD.revoked_at IS NULL AND NEW.revoked_at IS NOT NULL THEN
    actor_id := NULLIF(current_setting('sam.reviewer_actor_id', true), '')::uuid;
    action_reason := COALESCE(NULLIF(current_setting('sam.reviewer_action_reason', true), ''), '');
    INSERT INTO reviewer_admin_events(actor_user_id,target_user_id,event_type,details,reason)
    VALUES (actor_id,NEW.user_id,'session_revoked',
      jsonb_build_object('session_id',NEW.id,'revoked_at',NEW.revoked_at),action_reason);
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_session_revocation_audit
AFTER UPDATE OF revoked_at ON reviewer_sessions
FOR EACH ROW EXECUTE FUNCTION audit_reviewer_session_revocation();

COMMENT ON TABLE reviewer_admin_events IS
  'Append-only audit history for reviewer account changes and administrative session revocations.';

COMMIT;
