-- Reviewer authentication hardening migration smoke test.
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.columns
     WHERE table_schema='public' AND table_name='reviewer_login_attempts'
       AND column_name='client_ip' AND data_type='inet'
  ) THEN
    RAISE EXCEPTION 'reviewer_login_attempts.client_ip inet column is missing';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_indexes
     WHERE schemaname='public' AND tablename='reviewer_login_attempts'
       AND indexname='reviewer_login_attempts_ip_window_idx'
  ) THEN
    RAISE EXCEPTION 'Reviewer peer-IP throttling index is missing';
  END IF;

  IF NOT EXISTS (
    SELECT 1 FROM pg_indexes
     WHERE schemaname='public' AND tablename='reviewer_sessions'
       AND indexname='reviewer_sessions_idle_expiry_idx'
  ) THEN
    RAISE EXCEPTION 'Reviewer idle-expiry index is missing';
  END IF;
END;
$$;
