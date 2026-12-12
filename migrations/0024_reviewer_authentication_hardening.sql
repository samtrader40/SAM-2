-- SAM-2 migration 0024: reviewer authentication throttling and session indexes.
BEGIN;

ALTER TABLE reviewer_login_attempts
  ADD COLUMN client_ip inet;

CREATE INDEX reviewer_login_attempts_ip_window_idx
  ON reviewer_login_attempts(client_ip, attempted_at DESC)
  WHERE succeeded = false AND client_ip IS NOT NULL;

CREATE INDEX reviewer_sessions_idle_expiry_idx
  ON reviewer_sessions(last_seen_at, expires_at)
  WHERE revoked_at IS NULL;

COMMENT ON COLUMN reviewer_login_attempts.client_ip IS
  'Observed WSGI peer address; forwarded headers are deliberately not trusted by the application.';

COMMIT;
