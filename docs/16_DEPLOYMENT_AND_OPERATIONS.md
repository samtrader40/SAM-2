# Deployment and Operations

## Principles
Prefer simple, reproducible deployment with minimal moving parts. PostgreSQL is the selected authoritative relational database. Initial production topology may be one application/scheduler deployment and PostgreSQL, subject to operational feasibility.

## Environments
Development uses local configuration and synthetic/test data. Test/staging uses isolated database and Telegram test destination. Production uses restricted secrets, durable database, backups, monitoring, and controlled releases. Never reuse production credentials in development.

## Configuration
Use typed, validated configuration loaded from environment variables or secret storage. Separate operational settings from source registry data. Fail safely at startup if required settings are absent. Example environment files contain placeholders only.

## Artifacts
Potential artifacts include project metadata and lockfile, Dockerfile, compose configuration for local development, migrations, and CI workflows. Final form depends on approved technology choices; avoid speculative infrastructure.

## Release process
Review changes → run tests/security checks → build artifact → apply backward-compatible migrations → deploy → health checks → monitor → document. Maintain rollback instructions and backup before risky migrations.

## Database migration and taxonomy changes
Use reviewed, versioned PostgreSQL migrations. Apply them through a dedicated migration identity that assumes `sam2_migration`; application services use the separate `sam2_runtime` role and must not own schema objects. The fresh-database bootstrap and CI permission verification are documented in [Database Role Separation and Runtime Permissions](43_DATABASE_ROLE_SEPARATION_AND_RUNTIME_PERMISSIONS.md). Do not apply that fresh-database bootstrap to an existing deployment without a reviewed ownership-transfer plan. Taxonomy definitions and governance are authoritative in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). Taxonomy updates must be treated as controlled data migrations when they affect persisted identifiers or relationships. Before applying a taxonomy migration:
- Identify current and historical assignments affected.
- Define explicit replacement mappings for merges, splits, deprecations, or retirements.
- Preserve historical taxonomy versions, assignment provenance, and audit history.
- Avoid hard deletion of taxonomy nodes referenced by records.
- Test migration, rollback/forward-recovery strategy, and referential integrity in an isolated environment.
- Do not silently remap records or alter historical classifications.

## Backup and recovery
Define backup frequency, retention, encryption, access controls, and restore tests for PostgreSQL and associated retained evidence. A backup is not reliable until restoration has been tested. Define recovery point/time objectives before production. Take appropriate backups before risky schema or taxonomy-data changes.

## Runbooks
Maintain procedures for source outage, parser breakage, scheduler failure, database exhaustion, Telegram delivery failure, credential rotation, backup restore, and emergency publication pause.

## Cost governance
Track hosting, database, bandwidth, storage, and AI usage. Set budgets and alerts. Prefer free/open-source options where suitable. Paid services require documented justification and approval.

## Production readiness
Do not launch until monitoring, backups, access controls, secrets, recovery, source compliance, publication review, and operational ownership are confirmed.

## Scheduler runtime operations

Install the package with `pip install -e .`, configure `SAM_DATABASE_URL` and the optional `SAM_SCHEDULER_*` / `SAM_WORKER_*` environment variables, then run `sam2-scheduler` and `sam2-worker` as separate supervised processes. The scheduler creates and maintains database runs. The worker now supports only the explicitly allowlisted rss-v1 and atom-v1 adapters through the pinned-address HTTPS transport, hardened XML parser, and lease/governance-guarded observation persistence. It refuses unsupported adapters and unsafe destinations. The runtime is CI-tested with a local HTTPS fixture and PostgreSQL integration, but no production endpoint is enabled by default. Follow [Collection Operations Runbook](25_COLLECTION_OPERATIONS_RUNBOOK.md); do not activate a real source until source-specific governance, monitoring, backups, and operational ownership are approved.


## Process lifecycle and service supervision

The scheduler and worker handle SIGTERM/SIGINT cooperatively and stop accepting new work. Worker retrieval is bounded by endpoint timeout, lease budget, and `SAM_WORKER_MAX_FETCH_SECONDS` (default 30 seconds). Reviewed systemd templates provide restart policy, process identity, filesystem/kernel restrictions, and CPU/memory/task limits: see [Process Lifecycle and Graceful Shutdown](44_PROCESS_LIFECYCLE_AND_GRACEFUL_SHUTDOWN.md). These are templates only; no host deployment has been performed. The reviewer API template binds to loopback and does not configure public TLS termination.


## Logical backups

Use the dedicated read-only `sam2_backup` identity and `sam2-backup` CLI to create a custom-format PostgreSQL dump, SHA-256 manifest, and archive verification. The optional daily systemd timer is a template only. See [Backup Operations and Recovery Evidence](45_BACKUP_OPERATIONS_AND_RECOVERY_EVIDENCE.md) for the credential boundary, retention behavior, restore rehearsal, and outstanding encryption/RPO/RTO decisions. Do not store production backups unencrypted on the database host or treat a checksum/listing check as a restore drill.


## Read-only Prometheus metrics identity

The `sam2-metrics` and `sam2-metrics-file` commands require `SAM_METRICS_DATABASE_URL`, backed by a dedicated LOGIN member of the `sam2_metrics` NOLOGIN group role. That group can SELECT only the three approved collection-health views; it cannot read application base tables, mutate data, or synchronize alert state. Keep `SAM_DATABASE_URL` for application services and `sam2-healthcheck`, which must persist internal alert lifecycle changes. See [Database Role Separation and Runtime Permissions](43_DATABASE_ROLE_SEPARATION_AND_RUNTIME_PERMISSIONS.md). The optional metrics timer uses `/etc/sam2/metrics.env` and is not installed or enabled by this repository.
