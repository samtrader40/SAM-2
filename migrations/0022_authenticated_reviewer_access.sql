-- SAM-2 migration 0022: authenticated reviewer identities, roles, and sessions
BEGIN;
CREATE TABLE reviewer_users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  username text NOT NULL UNIQUE CHECK (username ~ '^[a-zA-Z0-9_.@-]{3,120}$'),
  display_name text NOT NULL CHECK (length(trim(display_name)) BETWEEN 1 AND 160),
  password_salt bytea NOT NULL,
  password_hash bytea NOT NULL,
  password_iterations integer NOT NULL CHECK (password_iterations BETWEEN 200000 AND 1000000),
  role text NOT NULL CHECK (role IN ('admin','reviewer','reader')),
  enabled boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  last_login_at timestamptz
);
CREATE TABLE reviewer_sessions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES reviewer_users(id) ON DELETE RESTRICT,
  token_hash bytea NOT NULL UNIQUE,
  created_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz NOT NULL,
  revoked_at timestamptz,
  last_seen_at timestamptz NOT NULL DEFAULT now(),
  CHECK (expires_at > created_at)
);
CREATE INDEX reviewer_sessions_active_idx ON reviewer_sessions(user_id,expires_at)
 WHERE revoked_at IS NULL;
CREATE TABLE reviewer_login_attempts (
  id bigserial PRIMARY KEY,
  username_key text NOT NULL,
  attempted_at timestamptz NOT NULL DEFAULT now(),
  succeeded boolean NOT NULL
);
CREATE INDEX reviewer_login_attempts_window_idx ON reviewer_login_attempts(username_key,attempted_at DESC);
CREATE FUNCTION protect_reviewer_identity_history() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP='DELETE' THEN RAISE EXCEPTION 'Reviewer identity history cannot be deleted'; END IF;
  IF OLD.id IS DISTINCT FROM NEW.id OR OLD.username IS DISTINCT FROM NEW.username
     OR OLD.created_at IS DISTINCT FROM NEW.created_at THEN
    RAISE EXCEPTION 'Reviewer identity keys are immutable';
  END IF;
  RETURN NEW;
END;
$$;
CREATE TRIGGER reviewer_identity_keys_immutable
BEFORE UPDATE OR DELETE ON reviewer_users
FOR EACH ROW EXECUTE FUNCTION protect_reviewer_identity_history();
COMMENT ON TABLE reviewer_users IS 'Authenticated human reviewer accounts. Passwords are PBKDF2-HMAC-SHA256 hashes; plaintext is never stored.';
COMMENT ON TABLE reviewer_sessions IS 'Opaque bearer sessions stored only as SHA-256 token hashes; revocable and time-limited.';
COMMIT;
