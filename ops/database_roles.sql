-- Bootstrap group roles for a fresh SAM-2 database.
-- Run once as the database administrator before applying migrations.
-- No passwords or LOGIN roles are created here; credentials belong in secret storage.

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='sam2_migration') THEN
    EXECUTE 'CREATE ROLE sam2_migration NOLOGIN';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='sam2_runtime') THEN
    EXECUTE 'CREATE ROLE sam2_runtime NOLOGIN';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='sam2_backup') THEN
    EXECUTE 'CREATE ROLE sam2_backup NOLOGIN';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname='sam2_metrics') THEN
    EXECUTE 'CREATE ROLE sam2_metrics NOLOGIN';
  END IF;
END;
$$;

DO $$
BEGIN
  EXECUTE format('GRANT CONNECT, CREATE ON DATABASE %I TO sam2_migration', current_database());
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO sam2_runtime', current_database());
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO sam2_backup', current_database());
  EXECUTE format('GRANT CONNECT ON DATABASE %I TO sam2_metrics', current_database());
END;
$$;

REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO sam2_migration;
GRANT USAGE ON SCHEMA public TO sam2_runtime;
GRANT USAGE ON SCHEMA public TO sam2_backup;
GRANT USAGE ON SCHEMA public TO sam2_metrics;

-- Existing objects, if this is an upgrade rehearsal. Ownership remains with the
-- existing owner; these grants provide runtime access without granting ownership.
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO sam2_runtime;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO sam2_runtime;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO sam2_backup;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO sam2_backup;
REVOKE EXECUTE ON ALL FUNCTIONS IN SCHEMA public FROM PUBLIC;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO sam2_runtime;

-- Objects created by the migration role receive runtime DML/execute rights.
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO sam2_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  GRANT SELECT ON TABLES TO sam2_backup;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  GRANT USAGE, SELECT ON SEQUENCES TO sam2_runtime;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  GRANT SELECT ON SEQUENCES TO sam2_backup;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC;
ALTER DEFAULT PRIVILEGES FOR ROLE sam2_migration IN SCHEMA public
  GRANT EXECUTE ON FUNCTIONS TO sam2_runtime;

COMMENT ON ROLE sam2_migration IS
  'NOLOGIN group role for schema migrations; use only through a separately managed migration identity.';
COMMENT ON ROLE sam2_runtime IS
  'NOLOGIN group role for SAM-2 application processes; intentionally has no schema CREATE or database CREATE privilege.';
COMMENT ON ROLE sam2_backup IS
  'NOLOGIN read-only group role for SAM-2 logical backups; no application DML or schema changes.';
COMMENT ON ROLE sam2_metrics IS
  'NOLOGIN read-only group role for SAM-2 operational metrics; SELECT on approved health views only.';
