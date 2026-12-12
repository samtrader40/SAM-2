-- Authenticated reviewer account/session schema smoke test.
BEGIN;
INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,password_iterations,role)
VALUES ('ci.reviewer','CI Reviewer',decode('00112233445566778899aabbccddeeff','hex'),
        decode('ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100','hex'),
        310000,'reviewer');
INSERT INTO reviewer_sessions(user_id,token_hash,expires_at)
SELECT id,digest('synthetic-ci-token','sha256'),now()+interval '1 hour'
FROM reviewer_users WHERE username='ci.reviewer';
DO $$
BEGIN
  IF (SELECT count(*) FROM reviewer_users WHERE username='ci.reviewer' AND role='reviewer')<>1 THEN
    RAISE EXCEPTION 'Reviewer account was not persisted';
  END IF;
  IF (SELECT count(*) FROM reviewer_sessions WHERE token_hash=digest('synthetic-ci-token','sha256')
       AND revoked_at IS NULL AND expires_at>now())<>1 THEN
    RAISE EXCEPTION 'Opaque reviewer session was not persisted';
  END IF;
  BEGIN
    INSERT INTO reviewer_users(username,display_name,password_salt,password_hash,password_iterations,role)
    VALUES ('ci.invalid','Invalid Role',decode('00112233445566778899aabbccddeeff','hex'),
            decode('ffeeddccbbaa99887766554433221100ffeeddccbbaa99887766554433221100','hex'),
            310000,'publisher');
    RAISE EXCEPTION 'Invalid role unexpectedly accepted';
  EXCEPTION WHEN check_violation THEN NULL;
  END;
END $$;
ROLLBACK;
