# Operational Alert Integrity & Recovery Rehearsal

## Scope

Stage 42 hardens the existing destination-neutral operational alert state and verifies its lifecycle against PostgreSQL. It does not introduce an external monitoring provider, send notifications, deploy scheduler/worker processes, register sources, or activate live collection.

## Database integrity controls

Migration `0026_operational_alert_integrity.sql`, extended by `0027_backup_health_alerts.sql` and `0028_backup_storage_capacity_alerts.sql`:

- Makes `operational_alert_events` append-only; UPDATE and DELETE are rejected by database triggers.
- Prevents deletion or identity-key changes to `operational_alerts`.
- Requires operational alert state updates to occur through `sync_operational_alerts`, not ad hoc application SQL.
- Restricts alert input objects to `key`, `severity`, and `payload`.
- Restricts payload fields to fixed health state and non-negative counters: `status`, `expired_leases`, `oldest_queued_age_seconds`, `degraded_active_endpoints`, and `security_failures_24h`, `backup_age_seconds`, `backup_missing`, and `backup_integrity_failures`, `backup_storage_free_bytes`, `backup_storage_free_percent`, and optional `backup_storage_free_inodes_percent`.
- Rejects arbitrary payload keys, including URLs, credentials, raw errors, or external response data.

The synchronization function uses a transaction-local context marker for its own state updates. Current alert rows remain mutable only through that synchronization lifecycle; event history remains immutable.

## Recovery lifecycle

The PostgreSQL integration rehearsal verifies:

1. A new warning alert is opened.
2. A severity change is recorded without losing the original event.
3. Absence from the next snapshot resolves the alert.
4. A later matching alert reopens the existing alert record.
5. A second absence resolves it again.
6. Event history cannot be updated.
7. The real health snapshot reads PostgreSQL metrics and emits only fixed, safe health fields.
8. A missing-backup condition opens a critical alert and a subsequent healthy snapshot resolves it.

The SQL smoke test also attempts direct state mutation and unsafe payload injection and expects database rejection.

## Operator workflow

Run `sam2-healthcheck` with `SAM_DATABASE_URL` configured. Exit codes remain:

- `0`: health snapshot is healthy.
- `1`: one or more monitored degradation reasons are present.
- `2`: configuration, database query, or alert synchronization is unavailable.

The command persists alert state only. It does not deliver notifications or acknowledge/resolve incidents externally. An operator must inspect `operational_alerts` and `operational_alert_events` through the existing runbook queries.

## Verification boundary

CI uses PostgreSQL 16 and synthetic records. It verifies database lifecycle and recovery behavior, not a deployed staging environment, a real alert destination, backup retention, or production recovery objectives.

Still outstanding before any production source activation:

- Separate migration/runtime database roles and least-privilege grants verified against the deployment environment.
- Process supervision, restart policy, resource limits, stable worker identity, and graceful shutdown in a real staging deployment.
- Backup retention, recovery objectives, and an operator-led restore drill.
- An approved external alert destination with credentials, ownership, access scope, cost review, delivery receipts, acknowledgement, and escalation.
- Reviewed domain-specific source inventories and source-by-source governance.
- One approved low-risk staging endpoint pilot with no production source enabled.

No source collection or Telegram publishing is enabled by this stage.
