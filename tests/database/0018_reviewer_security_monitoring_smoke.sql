-- Reviewer security event monitoring and incident audit smoke test.
BEGIN;

INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,password_iterations,role)
VALUES ('ci.security.admin','CI Security Admin',decode('00112233445566778899aabbccddeeff','hex'),
        decode('ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100','hex'),
        310000,'admin');

INSERT INTO reviewer_login_attempts(username_key,client_ip,succeeded)
VALUES ('ci.security.admin','203.0.113.101',false),
       ('ci.security.admin','203.0.113.101',false),
       ('ci.security.admin','203.0.113.101',true);

INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
SELECT id,digest('ci-security-session','sha256'),now()+interval '1 hour'
FROM reviewer_users WHERE username='ci.security.admin';

UPDATE reviewer_sessions SET revoked_at=now()
WHERE token_hash=digest('ci-security-session','sha256');

DO $$
DECLARE
  event_count integer;
  security_user uuid;
  v_incident_id uuid;
BEGIN
  SELECT id INTO security_user FROM reviewer_users WHERE username='ci.security.admin';
  SELECT count(*) INTO event_count FROM reviewer_security_events
   WHERE username_key='ci.security.admin' AND event_type='auth.login_failure'
     AND client_ip='203.0.113.101'::inet;
  IF event_count <> 2 THEN RAISE EXCEPTION 'Failed login security events were not captured'; END IF;

  IF NOT EXISTS (SELECT 1 FROM reviewer_security_events
      WHERE username_key='ci.security.admin' AND event_type='account.created') THEN
    RAISE EXCEPTION 'Reviewer account creation security event missing';
  END IF;
  IF (SELECT count(*) FROM reviewer_security_events
       WHERE actor_user_id=security_user AND event_type IN ('session.created','session.revoked')) <> 2 THEN
    RAISE EXCEPTION 'Reviewer session lifecycle security events missing';
  END IF;

  INSERT INTO reviewer_security_incidents(
    fingerprint,category,severity,status,title,subject_hash,occurrence_count,
    first_seen_at,last_seen_at,created_by
  ) VALUES (
    repeat('a',64),'login_account_threshold','high','open',
    'Synthetic login threshold incident',repeat('b',64),2,now(),now(),security_user
  ) RETURNING id INTO v_incident_id;

  INSERT INTO reviewer_security_incident_events(
    incident_id,actor_user_id,event_type,details,reason
  ) VALUES (v_incident_id,security_user,'created','{}'::jsonb,'Synthetic SQL incident creation');

  BEGIN
    UPDATE reviewer_security_events SET severity='critical'
     WHERE username_key='ci.security.admin';
    RAISE EXCEPTION 'Security event mutation unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Security event mutation unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%immutable%' THEN RAISE; END IF;
  END;

  BEGIN
    DELETE FROM reviewer_security_incident_events WHERE reviewer_security_incident_events.incident_id=v_incident_id;
    RAISE EXCEPTION 'Incident event deletion unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Incident event deletion unexpectedly succeeded' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%immutable%' THEN RAISE; END IF;
  END;
END $$;

ROLLBACK;
