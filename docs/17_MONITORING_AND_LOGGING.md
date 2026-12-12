# Monitoring, Logging, and Observability

## Goals
Detect broken sources, stale data, processing failures, quality regressions, delivery problems, and security events before they materially affect users.

## Structured logs
Include timestamp, severity, environment, component, source/run/item/report IDs, correlation ID, event name, duration, and safe error details. Never log secrets, sensitive payloads, or unnecessary personal data.

## Metrics
- Source: last successful run, failure rate, latency, discovered items, parser-empty rate.
- Pipeline: candidates processed, validation failures, review queue size/age, duplicate proposals/reversals.
- Quality: freshness, required-field completeness, source-tier distribution, date conflicts, extraction-confidence distribution, claim-verification outcomes, review-state backlog, and separate score distributions.
- Taxonomy: assignments by taxonomy version and node; unknown/retired/mismatched identifier rejections; unclassified and review-required rates; reviewer override rate; migration failures; and deprecated-node usage in historical versus current records.
- PostgreSQL: connection saturation, query latency, storage growth, migration status, backup age, and restore-test results.
- Reporting: reports generated, items included, publication delays.
- Telegram: delivery success/failure, retries, rate limits, duplicate suppression.
- Infrastructure: CPU, memory, disk, database connections, backup age.

## Alerts
Alert on prolonged source failures, collection-volume anomalies, parser/schema breakage, growing review backlog, missed reports, repeated Telegram failures, backup failures, taxonomy migration failures, and unusual authentication activity. Group alerts and use severity levels to avoid fatigue.

## Health checks
Provide liveness and readiness checks. Readiness verifies essential dependencies without exposing internals. Source health is separate so one unavailable site does not make the whole service appear offline.

## Audit trail
Record administrative changes, source status changes, reviewer decisions, merges/splits, manual edits, report approvals, publication actions, and configuration changes where safe. Taxonomy additions, edits, deprecations, merges, splits, and retirements must follow the governance process in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md) and record actor, timestamp, reason, version, and affected mappings. Audit events should be append-only to ordinary application roles.

## Retention and review
Set retention for operational logs, audit events, raw captures, and reports. Apply rotation and storage limits. Review source health, quality, delivery, costs, and incidents periodically.

## Runtime observability

The scheduler logs per-cycle recovered, retried, and enqueued counts. The worker logs run IDs, adapter identifiers, entry counts, idempotent-capture outcomes, and fixed failure classes without logging URLs, query strings, credentials, response bodies, or raw external exceptions. Retry-After hints are stored as bounded integer checkpoint values. PostgreSQL views `source_run_operations`, `source_endpoint_scheduling_eligibility`, `source_collection_health`, `source_collection_failure_metrics`, and `source_collection_queue_metrics`, plus the operational queries in [Collection Operations Runbook](25_COLLECTION_OPERATIONS_RUNBOOK.md), provide queue, lease, retry, host, endpoint-health, failure-class, and eligibility visibility. The sam2-healthcheck command emits a read-only JSON snapshot and exit code for external monitors. Operational alert events are append-only, and the database synchronization function accepts only fixed health-state fields and non-negative counters. The local read-only Prometheus text exporter `sam2-metrics` is available; it writes to stdout only and does not open a network port or mutate alert state. External alert delivery integration and production dashboards are not yet deployed. See [Read-only Operational Metrics Exporter](48_READ_ONLY_OPERATIONAL_METRICS_EXPORTER.md).


## Backup freshness and integrity checks

The `sam2-healthcheck` command checks the latest managed logical backup under `SAM_BACKUP_DIR` (default `/var/lib/sam2/backups`). It validates the manifest, archive byte size, SHA-256 digest, and timezone-aware timestamp, then reports missing, stale, or invalid backup states using fixed safe counters. The default maximum age is 36 hours and is configurable with `SAM_HEALTH_MAX_BACKUP_AGE_SECONDS`. The checksum is recomputed on every healthcheck run, so schedule this check based on archive size and storage throughput rather than using it as a high-frequency liveness probe. Alerts are persisted in the existing PostgreSQL operational-alert lifecycle; no external notification is sent. See [Backup Freshness Monitoring and Failure Detection](46_BACKUP_FRESHNESS_MONITORING_AND_FAILURE_DETECTION.md).


## Backup storage capacity

The healthcheck also inspects the backup filesystem with `statvfs` without recursively walking files. Defaults are a 5 GiB free-byte floor, 10% free-space floor, and 5% free-inode floor; configure them with `SAM_HEALTH_MIN_BACKUP_FREE_BYTES`, `SAM_HEALTH_MIN_BACKUP_FREE_PERCENT`, and `SAM_HEALTH_MIN_BACKUP_FREE_INODES_PERCENT`. Disk and inode pressure create warning alert states; inability to inspect the filesystem or an invalid backup directory creates a critical state. Capacity values only are stored—no path, mount, or device identifiers. The check never deletes files or prunes backups. See [Backup Storage Capacity Monitoring and Retention Guardrails](47_BACKUP_STORAGE_CAPACITY_MONITORING_AND_RETENTION_GUARDRAILS.md).


## Prometheus text exposition

The `sam2-metrics` one-shot CLI exports a fixed, bounded-cardinality set of health, queue, backup, and filesystem-capacity gauges in Prometheus text format. It uses the same environment thresholds as `sam2-healthcheck`, writes metrics only to stdout, and never emits paths, URLs, credentials, source IDs, or raw errors. It does not persist alert state or expose an HTTP listener. Schedule it through an operator-managed local collector/textfile workflow with a scrape cadence appropriate for archive hashing cost. See [Read-only Operational Metrics Exporter](48_READ_ONLY_OPERATIONAL_METRICS_EXPORTER.md).


## Prometheus alert rules

The versioned rule pack `ops/prometheus/sam2-alerts.yml` covers health degradation, collection backlog/leases, security-classified failures, backup freshness/integrity, and backup storage pressure. It is validated in CI with Prometheus `promtool`, but is not loaded into a live Prometheus server. Alertmanager, receivers, escalation, and notification delivery are separate operator-approved deployment tasks. See [Prometheus Alert Rules and Operational Contract](49_PROMETHEUS_ALERT_RULES_AND_OPERATIONAL_CONTRACT.md).


## Atomic textfile collector output

The optional `sam2-metrics-file --output <path>` command atomically replaces a local Prometheus textfile for a host-managed Node Exporter textfile collector. It uses mode `0640`, rejects symlink/non-regular destinations, fsyncs before and after rename, and preserves the previous complete file if writing fails. It does not create the output directory or enable a schedule. The operator must provision directory permissions and configure the collector separately. See [Atomic Prometheus Textfile Output](50_ATOMIC_PROMETHEUS_TEXTFILE_OUTPUT.md).


## Optional systemd metrics scheduling

The repository includes an optional hardened oneshot service and hourly timer for `sam2-metrics-file` under `ops/systemd/`. They are not installed, enabled, or started by CI. The template assumes operator-provisioned `sam2` and `node-exporter` identities, a protected runtime environment file, a read-only backup directory, and one explicit writable textfile collector directory. Review the paths and permissions before enabling. See [Optional systemd Metrics Scheduling](51_OPTIONAL_SYSTEMD_METRICS_SCHEDULING.md).


## Metrics deployment preflight

The `sam2-preflight-metrics` CLI provides a read-only readiness report before an operator enables the optional metrics timer. It checks secure environment-file permissions, service identities, backup/textfile directory access, metrics writer executable, installed systemd unit validation, and a read-only PostgreSQL `SELECT 1` connection. It prints only fixed check identifiers and pass/fail states; it never prints paths, URLs, credentials, or raw errors, and it never modifies files or systemd state. See [Read-only Metrics Deployment Preflight](52_READ_ONLY_METRICS_DEPLOYMENT_PREFLIGHT.md).
