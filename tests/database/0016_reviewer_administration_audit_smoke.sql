-- Reviewer administration audit must be append-only and omit password material.
BEGIN;
INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,password_iterations,role)
VALUES ('ci.admin.audit','CI Admin',decode('00112233445566778899aabbccddeeff','hex'),
        decode('ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100','hex'),
        310000,'admin');
INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,password_iterations,role)
VALUES ('ci.reader.audit','CI Reader',decode('00112233445566778899aabbccddeeff','hex'),
        decode('ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100','hex'),
        310000,'reader');
DO $$
BEGIN
  BEGIN
    UPDATE reviewer_users SET role='reader' WHERE username='ci.admin.audit';
    RAISE EXCEPTION 'Last enabled administrator was unexpectedly demoted';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Last enabled administrator was unexpectedly demoted' THEN RAISE; END IF;
    IF SQLERRM NOT LIKE '%last enabled administrator%' THEN RAISE; END IF;
  END;
END $$;

SELECT set_config('sam.reviewer_actor_id',
  (SELECT id::text FROM reviewer_users WHERE username='ci.admin.audit'), true);
SELECT set_config('sam.reviewer_action_reason','Synthetic CI role update and session revoke',true);
UPDATE reviewer_users SET role='reviewer',updated_at=now()
 WHERE username='ci.reader.audit';
INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
SELECT id,digest('synthetic-admin-audit-session','sha256'),now()+interval '1 hour'
FROM reviewer_users WHERE username='ci.reader.audit';
UPDATE reviewer_sessions SET revoked_at=now()
 WHERE token_hash=digest('synthetic-admin-audit-session','sha256');

DO $$
DECLARE audit_id bigint;
BEGIN
  SELECT id INTO audit_id FROM reviewer_admin_events
   WHERE target_user_id=(SELECT id FROM reviewer_users WHERE username='ci.reader.audit')
     AND event_type='account_created' ORDER BY id DESC LIMIT 1;
  IF audit_id IS NULL THEN RAISE EXCEPTION 'Account creation was not audited'; END IF;
  IF (SELECT details::text FROM reviewer_admin_events WHERE id=audit_id) LIKE '%password_hash%' THEN
    RAISE EXCEPTION 'Password material leaked into audit event';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM reviewer_admin_events
      WHERE target_user_id=(SELECT id FROM reviewer_users WHERE username='ci.reader.audit')
        AND event_type='account_updated' AND actor_user_id=(SELECT id FROM reviewer_users WHERE username='ci.admin.audit')) THEN
    RAISE EXCEPTION 'Account update was not attributed to its administrator';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM reviewer_admin_events
      WHERE target_user_id=(SELECT id FROM reviewer_users WHERE username='ci.reader.audit')
        AND event_type='session_revoked' AND actor_user_id=(SELECT id FROM reviewer_users WHERE username='ci.admin.audit')) THEN
    RAISE EXCEPTION 'Session revocation was not attributed to its administrator';
  END IF;
  BEGIN
    UPDATE reviewer_admin_events SET reason='tampered' WHERE id=audit_id;
    RAISE EXCEPTION 'Audit event update unexpectedly succeeded';
  EXCEPTION WHEN raise_exception THEN
    IF SQLERRM='Audit event update unexpectedly succeeded' THEN RAISE; END IF;
  END;
END $$;
ROLLBACK;
