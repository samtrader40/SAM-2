# Database Role Separation & Runtime Permission Verification

## Scope

Stage 43 separates schema migration authority from application runtime access. It establishes two NOLOGIN group roles and proves that the integration suite can run through a dedicated, non-superuser runtime login.

This stage does not create production passwords, provision a public database, deploy processes, activate source endpoints, or enable Telegram.

## Roles

`ops/database_roles.sql` is a DBA-run bootstrap script for a fresh isolated SAM-2 database.

- `sam2_migration` is a NOLOGIN group role with database/schema CREATE privileges. Migration operators receive membership through a separately managed login and execute migrations using `SET ROLE sam2_migration`.
- `sam2_runtime` is a NOLOGIN group role for application processes. It receives schema USAGE, data-plane SELECT/INSERT/UPDATE/DELETE on application tables, sequence USAGE/SELECT, and function EXECUTE.
- `sam2_backup` is a NOLOGIN group role for logical backups. It receives database CONNECT, schema USAGE, and SELECT on tables and sequences only; it cannot perform application DML or schema changes.
- The runtime role receives no database CREATE, schema CREATE, LOGIN, SUPERUSER, ownership, or migration authority.
- CI creates temporary `sam2_runtime_ci` and `sam2_backup_ci` logins with synthetic passwords and grants them membership in their respective restricted group roles. That credential exists only inside the ephemeral CI database and is not a deployment secret.

Default privileges are configured for objects created by `sam2_migration`, so new migrations continue to grant the runtime role the required data-plane permissions.

## Migration and runtime procedure

For a fresh isolated database:

1. Connect as a database administrator.
2. Run `psql -v ON_ERROR_STOP=1 -d sam2_staging -f ops/database_roles.sql`.
3. Create a separate migration LOGIN role through the organization's secret-management process and grant it membership in `sam2_migration`. Do not put its password in the repository.
4. Apply every migration after executing `SET ROLE sam2_migration` in the same database session.
5. Create a separate runtime LOGIN role through secret management and grant it membership in `sam2_runtime`.
6. Supply the runtime login only to scheduler, worker, healthcheck, reviewer API, and other application processes. Never give it to migration jobs.
7. Verify that `current_user` is not a superuser, cannot create database/schema objects, and can perform only the required application data-plane operations.

The bootstrap script is intentionally a fresh-database baseline. An existing database may have tables, functions, sequences, or extensions owned by a different role. Do not apply this script to an existing deployment and assume ownership is transferred. Plan and review an explicit ownership handoff or controlled object-by-object grants before adopting it there.

## CI verification

The database workflow now:

- Creates the migration and runtime group roles.
- Applies migrations while the active role is `sam2_migration`.
- Runs SQL smoke tests with the CI administrator identity.
- Runs all Python PostgreSQL integration tests through `sam2_runtime_ci`, not the database owner.
- Verifies that the runtime identity is not superuser, has no database/schema CREATE privilege, and has the required table/function access.
- Retains the PostgreSQL backup/restore regression check.

This verifies permission separation on a fresh CI database. It is not a production credential provisioning or deployment exercise.

## Remaining operational gates

- Production runtime, migration, and backup login roles and credentials must be provisioned outside source control.
- Existing-database ownership transfer needs a separately reviewed plan.
- Process supervision, restart policy, resource limits, stable worker IDs, and cooperative graceful shutdown now have tested runtime support and reviewed systemd templates (Stage 44); host installation, capacity measurement, and an operator-led in-flight shutdown/restart rehearsal remain outstanding.
- Backup retention, recovery objectives, and an operator-led restore drill remain outstanding.
- External alert delivery and source-by-source governance approval remain outstanding.
- All real source endpoints remain disabled; this stage does not authorize collection or publishing.
