# Prometheus Alert Rules & Operational Alert Contract

## Scope and safety boundary

Stage 49 adds a version-controlled Prometheus rule group for the metrics emitted by `sam2-metrics`. The rules cover degraded health, collection queue delay, expired leases, repeated endpoint failures, collection security failures, backup freshness/integrity, and backup filesystem capacity.

The rule pack defines alert conditions only. It does not configure Prometheus scrape jobs, Alertmanager, receivers, webhooks, email/chat destinations, escalation, or notification credentials. It is not installed or loaded by this repository. No external notification is sent, and no source collection or Telegram publishing is enabled.

## Rule file

- `ops/prometheus/sam2-alerts.yml`
- Group: `sam2-operational-alerts`
- Severity labels: `warning` and `critical`.
- Component labels are fixed: `sam2`, `collection`, `security`, `backup`, and `backup_storage`.
- Every rule has a `for` duration to reduce transient noise.

The rules use only fixed metrics and labels produced by `sam2-metrics`. They do not add labels from source identifiers, URLs, file paths, database identities, reviewer identities, or external content.

## Alert coverage

| Area | Conditions |
|---|---|
| Overall health | Health snapshot remains degraded |
| Collection | Oldest queue age, expired leases, repeated endpoint failures |
| Security | Security-classified collection failures in the rolling 24-hour metric |
| Backup | Missing archive, invalid archive/manifest, age beyond the 36-hour default |
| Backup storage | Free bytes below 5 GiB, free percentage below 10%, free inodes below 5%, unavailable or invalid storage path |

The defaults mirror the current implementation baselines. If operators change the environment thresholds for `sam2-healthcheck`/`sam2-metrics`, update the corresponding rule thresholds and review alert durations in the same change.

## Validation

- Unit contract tests verify unique alert names, a hold duration for every alert, and that every referenced metric is emitted by the exporter.
- Unit tests reject sensitive labels and any Alertmanager/receiver/webhook configuration in this rule file.
- CI runs the pinned Prometheus `promtool check rules` validator against the YAML file.
- The existing Python 3.11/3.12 and PostgreSQL 16 suites remain required.

## Operator activation procedure

Before loading these rules into an actual Prometheus deployment, an operator must:

1. Confirm the local metrics collector is configured to scrape the correct `sam2-metrics` output.
2. Review thresholds against the actual host, queue workload, backup growth, and approved operational policy.
3. Configure Alertmanager separately with an approved owner, route, receiver, credentials, delivery test, and escalation policy.
4. Confirm no sensitive labels or unapproved notification destinations are introduced by the deployment configuration.
5. Test firing and resolution in staging before production use.

This repository only supplies the alert-rule file and validation. It does not deploy Prometheus or Alertmanager.
