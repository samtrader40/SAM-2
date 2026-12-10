# Deployment and Operations

## Principles
Prefer simple, reproducible deployment with minimal moving parts. PostgreSQL is the selected authoritative relational database. Initial production topology may be one application/scheduler deployment and PostgreSQL, subject to operational feasibility.

Prefer simple, reproducible deployment with minimal moving parts. Initial production topology may be one application/scheduler deployment and PostgreSQL, subject to operational feasibility.

## Environments
Development uses local configuration and synthetic/test data. Test/staging uses isolated database and Telegram test destination. Production uses restricted secrets, durable database, backups, monitoring, and controlled releases. Never reuse production credentials in development.

## Configuration
Use typed, validated configuration loaded from environment variables or secret storage. Separate operational settings from source registry data. Fail safely at startup if required settings are absent. Example environment files contain placeholders only.

## Artifacts
Potential artifacts include project metadata and lockfile, Dockerfile, compose configuration for local development, migrations, and CI workflows. Final form depends on approved technology choices; avoid speculative infrastructure.

## Release process
Review changes → run tests/security checks → build artifact → apply backward-compatible migrations → deploy → health checks → monitor → document. Maintain rollback instructions and backup before risky migrations.

## Backup and recovery
Define backup frequency, retention, encryption, access controls, and restore tests for PostgreSQL and associated retained evidence. A backup is not reliable until restoration has been tested. Define recovery point/time objectives before production. Use reviewed, versioned migrations and take appropriate backups before risky schema changes.

Define backup frequency, retention, encryption, access controls, and restore tests. A backup is not reliable until restoration has been tested. Define recovery point/time objectives before production.

## Runbooks
Maintain procedures for source outage, parser breakage, scheduler failure, database exhaustion, Telegram delivery failure, credential rotation, backup restore, and emergency publication pause.

## Cost governance
Track hosting, database, bandwidth, storage, and AI usage. Set budgets and alerts. Prefer free/open-source options where suitable. Paid services require documented justification and approval.

## Production readiness
Do not launch until monitoring, backups, access controls, secrets, recovery, source compliance, publication review, and operational ownership are confirmed.
