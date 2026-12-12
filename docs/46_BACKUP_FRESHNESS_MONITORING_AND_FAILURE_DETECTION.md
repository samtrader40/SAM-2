# Backup Freshness Monitoring & Failure Detection

## Scope and safety boundary

Stage 46 extends the existing read-only health snapshot and destination-neutral operational alert lifecycle to monitor the latest local SAM-2 logical backup. It detects a missing archive, a stale archive, or an archive/manifest integrity failure and records a durable alert state in PostgreSQL.

This stage does not create, restore, copy, encrypt, or delete backups. It does not install or enable a timer, send email/chat/webhook notifications, activate real sources, or enable Telegram publishing. The backup directory is read-only from the healthcheck's perspective.

## Detection rules

The `sam2-healthcheck` command reads:

- `SAM_BACKUP_DIR` (default `/var/lib/sam2/backups`).
- `SAM_HEALTH_MAX_BACKUP_AGE_SECONDS` (default `129600`, 36 hours).

The newest managed archive is selected by its embedded UTC timestamp in the canonical `sam2-YYYYMMDDTHHMMSSffffffZ.dump` filename, not by mutable filesystem modification time. The corresponding manifest must exist and pass format, filename, timezone-aware creation timestamp, byte-size, and SHA-256 checks. A future timestamp beyond a small clock-skew allowance is rejected.

Health states:

| Condition | Health reason | Severity |
|---|---|---|
| No managed archive and no orphan manifest | `backup_missing` | Critical |
| Latest archive age exceeds configured maximum | `backup_stale` | Warning |
| Latest archive, manifest, checksum, timestamp, or managed filename is invalid | `backup_integrity_failure` | Critical |
| Latest archive is present, valid, and within the age limit | No backup degradation | — |

An orphaned manifest with no matching archive is treated as an integrity failure rather than as a cleanly missing backup. The health summary contains only status, age in seconds, and byte size; it never includes the backup path, filename, database name, connection URL, or checksum.

The integrity check recalculates SHA-256 over the selected archive during each healthcheck run. Schedule the healthcheck at a frequency appropriate for the archive size and storage throughput; do not run it at a high-frequency liveness interval.

## Durable alert lifecycle

Migration `0027_backup_health_alerts.sql` extends the allowlisted operational-alert payload with three numeric counters:

- `backup_age_seconds`
- `backup_missing` (0 or 1)
- `backup_integrity_failures` (0 or 1)

The existing `sync_operational_alerts` function still rejects arbitrary fields, non-numeric counters, negative values, and duplicate alert keys. Alert state transitions and append-only event history remain in the existing database lifecycle. A healthy subsequent snapshot resolves a prior backup alert; a later failure reopens it.

No external notification transport is implemented. Operators can inspect `operational_alerts` and `operational_alert_events` using the existing runbook queries.

## Runtime behavior

`sam2-healthcheck` uses the configured database URL for metrics and durable alert state, and checks the backup directory locally. Exit codes:

- `0`: no monitored degradation.
- `1`: at least one monitored degradation, including backup missing/stale/integrity failure.
- `2`: health query, configuration, or alert synchronization unavailable.

The health command does not run `pg_restore` and does not perform a restore rehearsal. Stage 45's `sam2-backup --verify-only` checks archive structure; the full isolated restore remains a separate CI and operator procedure.

## Verification

Unit tests cover fresh, stale, missing, corrupt, and manifest-orphan states; SHA-256 and metadata checks; stable newest-backup selection independent of filesystem mtime; fixed alert severities; and payload minimization.

PostgreSQL 16 smoke and integration tests verify the new allowlisted counters, reject invalid values and arbitrary path fields, persist a critical missing-backup alert, and resolve it after a healthy recovery snapshot. Python 3.11/3.12 and the complete existing runtime/database suite remain merge gates.

## Remaining production gates

- Choose and approve the real healthcheck schedule based on backup size and hashing cost.
- Configure log/metric scraping or an approved alert destination and delivery ownership; this stage only persists alert state.
- Protect the backup directory with host access controls and encrypted storage, preferably off-host as required by Stage 45.
- Agree on backup age thresholds, retention, storage-capacity monitoring, and escalation policy.
- Complete a staging restore drill with measured recovery evidence.

No live source collection, external alert delivery, or Telegram publishing is enabled.


## Follow-on capacity guardrails (Stage 47)

The next stage adds read-only filesystem free-space and inode monitoring around the backup directory. It does not change backup creation, pruning, or retention behavior. See [Backup Storage Capacity Monitoring and Retention Guardrails](47_BACKUP_STORAGE_CAPACITY_MONITORING_AND_RETENTION_GUARDRAILS.md).
