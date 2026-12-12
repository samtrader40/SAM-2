# Backup Operations & Recovery Evidence

## Scope and safety boundary

Stage 45 adds a dedicated read-only PostgreSQL backup identity, a verified logical-backup command, checksum manifests, bounded retention, and a daily systemd service/timer template. CI creates a backup through the restricted identity and restores it into an isolated disposable database for comparison.

No production database is accessed. No service or timer is installed or enabled by CI. No production backup destination, encryption key, off-site replication, or RPO/RTO commitment is created by this stage.

## Database identity

The DBA-run `ops/database_roles.sql` bootstrap now creates three NOLOGIN group roles:

- `sam2_migration`: schema migration authority.
- `sam2_runtime`: application data-plane access.
- `sam2_backup`: read-only logical backup access.

The backup role receives database CONNECT, schema USAGE, SELECT on existing tables/views and sequences, and matching default SELECT privileges for objects created by `sam2_migration`. It receives no application INSERT/UPDATE/DELETE rights, no sequence modification rights, no database/schema CREATE, no object ownership, and no superuser/login capability.

A real backup process uses a separate LOGIN member of `sam2_backup`. CI creates the synthetic `sam2_backup_ci` identity and verifies its effective privileges. Do not use the migration or runtime login for backups.

## Backup command

Install the package and PostgreSQL client utilities compatible with the database major version. Configure:

- `SAM_BACKUP_DATABASE_URL`: secret connection URL for the read-only backup identity.
- `SAM_BACKUP_DIR`: backup directory (default `/var/lib/sam2/backups`).
- `SAM_BACKUP_RETENTION_DAYS`: age window (default 30 days).
- `SAM_BACKUP_RETENTION_COUNT`: minimum number of newest complete backups to retain (default 14).

Run:

~~~bash
sam2-backup --prune
~~~

The command:

1. Creates a PostgreSQL custom-format logical dump using `pg_dump --no-owner --no-acl`.
2. Uses a short-lived, mode-0600 PostgreSQL password file. The database URL and password are removed from the child process environment; the password is not placed in command arguments.
3. Writes the dump to a temporary file in the destination directory, applies mode 0600, and atomically renames the completed archive.
4. Writes a JSON manifest containing UTC creation time, database name, archive filename, byte size, pg_dump version, and SHA-256 digest. It contains no host, username, or password.
5. Verifies archive filename, manifest format, timezone-aware creation timestamp against the timestamp embedded in the archive filename, byte size, SHA-256 digest, and `pg_restore --list` readability. The manifest creation time is captured when the backup starts and remains bound to the archive identity even when `pg_dump` runs for an extended period.
6. If `--prune` is supplied, removes only complete SAM-2 archive/manifest pairs that are older than the retention window and outside the newest retained count. Orphaned or temporary files are not deleted automatically.

Verify an existing archive without a database connection:

~~~bash
sam2-backup --verify-only /var/lib/sam2/backups/sam2-YYYYMMDDTHHMMSSffffffZ.dump
~~~

A successful archive verification proves checksum consistency and readable PostgreSQL archive structure. It is not a full restore test.

## Scheduling template

- `ops/systemd/sam2-backup.service`: one-shot backup command, runs as Unix user `sam2`, has filesystem/kernel hardening and resource limits, and a bounded 30-minute start window.
- `ops/systemd/sam2-backup.timer`: daily schedule at 02:30 with persistence and randomized delay.

These files are templates only. They are not enabled or installed. The runtime environment file must provide `SAM_BACKUP_DATABASE_URL` for the read-only backup identity and must be protected by the host's secret-management policy.

## CI restore rehearsal

The PostgreSQL workflow:

- Creates the dedicated backup role and a synthetic CI login.
- Verifies the backup login has SELECT but no application DML, schema CREATE, database CREATE, sequence UPDATE, or superuser rights.
- Creates and verifies the archive through `sam2-backup` using that backup identity.
- Restores the archive into a separate ephemeral `sam_restore` database using the CI administrator identity.
- Compares row counts for core source, endpoint, run, and observation tables, and checks required health views exist.

This is a repeatable CI restore rehearsal with synthetic data. It does not establish a production recovery time or guarantee recovery of an external storage system.

## Retention, encryption, and recovery policy

The 30-day / 14-backup values are implementation defaults, not an approved organizational retention policy. Before deployment, the data owner must approve retention, storage capacity, legal/terms constraints, encryption at rest, encryption key ownership/rotation, off-host/off-site copy, access logging, and deletion controls.

The tool creates logical backups; it does not encrypt files, replicate them, archive WAL, or provide point-in-time recovery. Store production backups only on an encrypted, access-controlled destination. A local copy on the same database host is not sufficient disaster recovery.

No RPO or RTO target is declared here. The service owner must define and approve both from business impact, backup frequency, restore throughput, and acceptable data loss. An operator-led restore drill on an isolated staging database must record measured recovery time, restored record checks, schema version, and any recovery gaps.

## Remaining production gates

- Provision a dedicated backup LOGIN outside source control and verify its read-only membership.
- Select encrypted and preferably off-host storage with access controls and monitored capacity.
- Approve retention and deletion policy; validate default 30 days / 14 copies against storage budget and legal requirements.
- Define and approve RPO/RTO; add WAL/PITR only if required by those targets.
- Perform an operator-led restore drill using a production-like staging backup and record measured recovery evidence.
- Approve storage-capacity thresholds and configure an approved external notification route. Internal backup freshness/integrity and filesystem capacity detection are implemented in [Backup Freshness Monitoring and Failure Detection](46_BACKUP_FRESHNESS_MONITORING_AND_FAILURE_DETECTION.md) and [Backup Storage Capacity Monitoring and Retention Guardrails](47_BACKUP_STORAGE_CAPACITY_MONITORING_AND_RETENTION_GUARDRAILS.md).
- Install and enable the systemd service/timer only after staging approval.

No live source collection, external alert delivery, or Telegram publishing is enabled by this stage.
