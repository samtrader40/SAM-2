# Database Role Separation & Runtime Permission Verification

## Scope

Stage 43 separates schema migration authority from application runtime access. Stage 53 adds a third least-privilege identity for metrics collection. The bootstrap establishes NOLOGIN group roles and CI verifies each login against its intended permission boundary.

This stage does not create production passwords, provision a public database, deploy processes, activate source endpoints, or enable Telegram.

## Roles

`ops/database_roles.sql` is a DBA-run bootstrap script for a fresh isolated SAM-2 database.

- `sam2_migration` is a NOLOGIN group role with database/schema CREATE privileges. Migration operators receive membership through a separately managed login and execute migrations using `SET ROLE sam2_migration`.
- `sam2_runtime` is a NOLOGIN group role for application processes. It receives schema USAGE, data-plane SELECT/INSERT/UPDATE/DELETE on application tables, sequence USAGE/SELECT, and function EXECUTE.
- `sam2_backup` is a NOLOGIN group role for logical backups. It receives database CONNECT, schema USAGE, and SELECT on tables and sequences only; it cannot perform application DML or schema changes.
- `sam2_metrics` is a NOLOGIN group role for Prometheus metrics. Migration `0029_metrics_readonly_role.sql` creates a narrow aggregate view (`source_collection_active_endpoint_failure_counts`) and grants SELECT only on it plus `source_collection_failure_metrics` and `source_collection_queue_metrics`. It deliberately does not grant access to the detailed per-endpoint `source_collection_health` view. It receives no direct SELECT on source, reviewer, opportunity, or other base tables, no DML, no sequence rights, and no function execution. PUBLIC function execution is revoked in the database bootstrap/migration and explicitly granted back only to `sam2_runtime`.
- The runtime role receives no database CREATE, schema CREATE, LOGIN, SUPERUSER, ownership, or migration authority.
- CI creates temporary `sam2_runtime_ci`, `sam2_backup_ci`, and `sam2_metrics_ci` logins with synthetic passwords and grants them membership in their respective group roles. The metrics login is tested separately against the three approved health views. That credential exists only inside the ephemeral CI database and is not a deployment secret.

Default privileges are configured for objects created by `sam2_migration`, so new migrations continue to grant the runtime role the required data-plane permissions. Metrics-view access is intentionally explicit and must be granted only to the reviewed aggregate views in a migration; do not add broad default table SELECT privileges to `sam2_metrics`.

## Migration and runtime procedure

For a fresh isolated database:

1. Connect as a database administrator.
2. Run `psql -v ON_ERROR_STOP=1 -d sam2_staging -f ops/database_roles.sql`.
3. Create a separate migration LOGIN role through the organization's secret-management process and grant it membership in `sam2_migration`. Do not put its password in the repository.
4. Apply every migration after executing `SET ROLE sam2_migration` in the same database session.
5. Create a separate runtime LOGIN role through secret management and grant it membership in `sam2_runtime`.
6. Supply the runtime login only to scheduler, worker, healthcheck, reviewer API, and other application processes. Never give it to migration jobs.
7. Create a separate LOGIN member of `sam2_metrics` and set `SAM_METRICS_DATABASE_URL` only for `sam2-metrics` and `sam2-metrics-file`. Keep `SAM_DATABASE_URL` for the healthcheck and application processes; the metrics commands do not fall back to it.
8. Verify that `current_user` is not a superuser, cannot create database/schema objects, and can perform only the required application data-plane operations.

For an existing database, a DBA must create the `sam2_metrics` group role and grant CONNECT/schema USAGE before applying migration 0029; do not assume the migration role can create PostgreSQL roles.

The bootstrap script is intentionally a fresh-database baseline. An existing database may have tables, functions, sequences, or extensions owned by a different role. Do not apply this script to an existing deployment and assume ownership is transferred. Plan and review an explicit ownership handoff or controlled object-by-object grants before adopting it there.

## CI verification

The database workflow now:

- Creates the migration, runtime, backup, and metrics group roles.
- Applies migrations while the active role is `sam2_migration`.
- Runs SQL smoke tests with the CI administrator identity.
- Runs application integration tests through `sam2_runtime_ci` and the metrics-only checks through `sam2_metrics_ci`, not the database owner.
- Verifies that the runtime identity is not superuser, has no database/schema CREATE privilege, and has the required table/function access.
- Verifies that the metrics identity can SELECT the three approved health views but cannot read base/source/reviewer tables, perform DML, or inherit runtime/backup privileges.
- Retains the PostgreSQL backup/restore regression check.

This verifies permission separation on a fresh CI database. It is not a production credential provisioning or deployment exercise.

## Remaining operational gates

- Production runtime, migration, and backup login roles and credentials must be provisioned outside source control.
- Existing-database ownership transfer needs a separately reviewed plan.
- Process supervision, restart policy, resource limits, stable worker IDs, and cooperative graceful shutdown now have tested runtime support and reviewed systemd templates (Stage 44); host installation, capacity measurement, and an operator-led in-flight shutdown/restart rehearsal remain outstanding.
- Backup retention, recovery objectives, and an operator-led restore drill remain outstanding.
- External alert delivery and source-by-source governance approval remain outstanding.
- All real source endpoints remain disabled; this stage does not authorize collection or publishing.
