# Read-only Operational Metrics Exporter

## Scope and safety boundary

Stage 48 adds `sam2-metrics`, a one-shot command that collects the existing read-only operational health snapshot and renders it in Prometheus text exposition format to standard output.

The command does not start an HTTP server, open a network port, mutate alert state, create or prune backups, contact external services, activate sources, or publish Telegram messages. It is intended for an operator-controlled local metrics collector or textfile-collector workflow.

## Usage

After installing the runtime and configuring a dedicated metrics login that is a member of `sam2_metrics`:

~~~bash
sam2-metrics > /var/lib/node_exporter/textfile_collector/sam2.prom
~~~

Use an atomic file replacement in the host's collector job if the file is consumed by a textfile collector. The repository does not install node_exporter, create a scheduled job, or assume that this path exists. Choose a destination writable only by the dedicated metrics job and readable by the collector.

Environment settings are shared with the healthcheck:

- `SAM_METRICS_DATABASE_URL` (required; read-only metrics login)
- `SAM_BACKUP_DIR`
- `SAM_HEALTH_MAX_QUEUE_AGE_SECONDS`
- `SAM_HEALTH_FAILURE_THRESHOLD`
- `SAM_HEALTH_MAX_BACKUP_AGE_SECONDS`
- `SAM_HEALTH_MIN_BACKUP_FREE_BYTES`
- `SAM_HEALTH_MIN_BACKUP_FREE_PERCENT`
- `SAM_HEALTH_MIN_BACKUP_FREE_INODES_PERCENT`

The exporter connects only through `SAM_METRICS_DATABASE_URL`, which must use the `sam2_metrics` role. That identity can read only the three approved operational health views; it cannot read application base tables or mutate alert state. The exporter also inspects the local backup directory using the service account's filesystem read access. It does not call `sync_operational_alerts`; only the healthcheck CLI persists alert lifecycle state.

## Exported metric families

The exporter uses fixed metric names and bounded label values:

- `sam2_health_healthy` and `sam2_health_state`
- Collection queue depth, oldest queue age, running runs, expired leases, and failures over 24 hours.
- Degraded active endpoint count and security-classified failure count.
- Backup state, presence, integrity validity, age, and archive size.
- Backup filesystem state, free bytes, free percentage, and available inode percentage when supported.
- Fixed health degradation reason labels.

It does not export source IDs, endpoint URLs, hostnames, file paths, filenames, database names, usernames, checksums, credentials, raw errors, opportunity content, or reviewer information. It does not create labels from database values. Numeric values are clamped to finite non-negative output; status and reason labels come from fixed allowlists.

## Exit behavior

- `0`: metrics were collected and rendered, whether the health state is healthy or degraded.
- `2`: the database URL is missing or a health query/filesystem collection failure prevents a complete snapshot. A short safe error is written to stderr; no partial metrics are emitted.

A degraded health snapshot is represented by metrics, not by a non-zero exit code. Use `sam2-healthcheck` separately when an exit code and durable internal alert synchronization are required.

## Verification

Unit tests cover metric names, numeric formatting, fixed labels, missing/unavailable backup states, non-finite/negative values, CLI configuration failures, and the guarantee that metrics collection does not mutate alert state. PostgreSQL integration tests render a real health snapshot and check that database connection details and endpoint data are absent.

## Production boundary

This is a local stdout exporter, not an HTTP endpoint or a complete monitoring deployment. Before production use, the operator must approve the collector, file destination/permissions, scrape interval, retention, alert routing, and ownership. The exporter must run on a host that can access the intended backup directory; the healthcheck performs a SHA-256 scan of the latest archive and should not be scheduled at high frequency for large archives.

No external notification delivery, live source collection, or Telegram publishing is enabled.


## Alert rule pack (Stage 49)

A separate version-controlled Prometheus rule group now references the metrics emitted by this CLI. The rules are checked by `promtool` in CI but are not deployed, and no Alertmanager or external receiver is configured. See [Prometheus Alert Rules and Operational Contract](49_PROMETHEUS_ALERT_RULES_AND_OPERATIONAL_CONTRACT.md).


## Atomic textfile output (Stage 50)

The `sam2-metrics-file` CLI writes the same exposition to an operator-selected local textfile using a same-directory temporary file, fsync, and atomic replacement. It rejects symlink destinations and does not create directories or enable a timer. See [Atomic Prometheus Textfile Output](50_ATOMIC_PROMETHEUS_TEXTFILE_OUTPUT.md).
