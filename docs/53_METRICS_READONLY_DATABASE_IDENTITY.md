# Read-only Metrics Database Identity

## Scope and safety boundary

Stage 53 separates Prometheus metrics collection from the application's write-capable runtime identity. `sam2-metrics` and `sam2-metrics-file` now require `SAM_METRICS_DATABASE_URL`, which must authenticate as a LOGIN member of the `sam2_metrics` NOLOGIN group role.

The metrics role can read only three aggregate operational views. It cannot read detailed endpoint records, source or reviewer tables, opportunity data, backup tables, or operational alert records. It cannot write data, use sequences, execute application functions, or inherit the runtime/backup roles. PUBLIC execution on application functions is revoked, while explicit function execution remains granted to `sam2_runtime`.

The application `SAM_DATABASE_URL` remains reserved for the application runtime and `sam2-healthcheck`, which must persist alert-state transitions. The metrics commands do not fall back to `SAM_DATABASE_URL`.

## Database grants

`ops/database_roles.sql` creates `sam2_metrics` as a NOLOGIN group role and grants only database CONNECT and schema USAGE.

Migration `0029_metrics_readonly_role.sql` creates `source_collection_active_endpoint_failure_counts`, a security-barrier aggregate view with no endpoint identifiers, and grants SELECT only on:

- `source_collection_active_endpoint_failure_counts`
- `source_collection_failure_metrics`
- `source_collection_queue_metrics`

The existing detailed `source_collection_health` view remains inaccessible to `sam2_metrics`. PUBLIC function execution is revoked for application functions and explicitly granted to `sam2_runtime`; the metrics role receives no function execution. No broad default table privileges are configured for the metrics role. Future metrics requirements must add a reviewed, minimal aggregate view and an explicit grant rather than widening table access.

## Runtime configuration

Provision a separate LOGIN role through secret management and grant it membership in `sam2_metrics`. Set the connection URL only in the metrics service environment:

~~~ini
SAM_METRICS_DATABASE_URL=postgresql://metrics_login:REDACTED@db-host:5432/sam2
SAM_BACKUP_DIR=/var/lib/sam2/backups
SAM_HEALTH_MAX_BACKUP_AGE_SECONDS=129600
SAM_HEALTH_MIN_BACKUP_FREE_BYTES=5368709120
SAM_HEALTH_MIN_BACKUP_FREE_PERCENT=10
SAM_HEALTH_MIN_BACKUP_FREE_INODES_PERCENT=5
SAM_METRICS_OUTPUT_FILE=/var/lib/node_exporter/textfile_collector/sam2.prom
~~~

Protect the environment file as a secret (for example, root-owned and readable only by the `sam2` service group). Do not put the application `SAM_DATABASE_URL` or backup credentials in this file.

The optional Stage 51 systemd service reads `/etc/sam2/metrics.env`. It is a template only and remains disabled until an operator provisions the login, environment file, output directory, Node Exporter group access, and tests a manual metrics-file write/read.

For an existing database, a DBA must create the `sam2_metrics` group role and grant CONNECT/schema USAGE before applying migration 0029. The migration role is not granted CREATEROLE and must not create PostgreSQL roles.

## CI verification

The PostgreSQL 16 workflow creates a synthetic `sam2_metrics_ci` login and grants it membership in `sam2_metrics`. Integration tests verify:

- The metrics identity is not a superuser and has no database/schema CREATE rights.
- SELECT succeeds on the three approved aggregate views.
- SELECT is denied on detailed per-endpoint health, source, run, reviewer, and application tables.
- INSERT/UPDATE/DELETE are denied.
- Membership in `sam2_runtime` and `sam2_backup` is absent.
- The metrics exporter can collect a real CI health snapshot using only the metrics login.
- The `sam2-healthcheck` remains on the application runtime identity for durable alert synchronization.

Python 3.11/3.12, SQL smoke, PostgreSQL migration/integration, backup/restore, and systemd template tests remain required.

## Production boundary

No production login or password is created by this stage. No service or timer is installed or enabled. No external source is contacted, no alert is sent externally, and no Telegram publishing is enabled.

The operator must provision the production metrics login outside source control, protect its environment file, and verify the actual database grants before enabling the optional timer.
