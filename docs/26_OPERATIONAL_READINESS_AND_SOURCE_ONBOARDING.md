# Operational Readiness and Controlled Source Onboarding

**Document ID:** OPS-003  
**Status:** Implementation in progress. Production source activation remains disabled.

## 1. Objective

Move the fixture-validated collector toward a controlled staging and production posture without weakening the security gates established in the Secure Collection Runtime & Adapters phase.

## 2. Current baseline

- Secure RSS/Atom collection runtime is accepted for fixture-only operation.
- PostgreSQL exposes endpoint health, failure-class, and queue/lease metric views.
- sam2-healthcheck emits a safe JSON health snapshot, synchronizes durable operational alert state, records lifecycle transitions, and returns a process exit code. External notification delivery remains unconfigured.
- Collection Operations Runbook documents source onboarding, pause/incident response, SQL checks, and release controls.
- No production source endpoint is enabled.

## 3. Work packages

### 3.1 Monitoring integration

1. Implemented: `sam2-healthcheck` evaluates fixed health reasons and synchronizes current alert state into `operational_alerts`; opened, reopened, severity-changed, and resolved transitions are retained in append-only `operational_alert_events`.
2. Validate thresholds and alert transitions in staging using normal, queued, expired-lease, repeated-failure, security-failure, and recovery fixtures.
3. Select and connect an external monitoring/alert destination only after its credentials, ownership, access scope, security model, and cost are reviewed. No provider or destination is assumed or enabled.
4. Add external delivery receipts, acknowledgement, escalation, and incident ownership after the destination is approved. Durable database state is not external alert delivery.
5. Keep health/readiness distinct from individual source health; one failed source must not make the entire scheduler unavailable.

### 3.2 Deployment readiness

1. Implemented for a fresh isolated database and CI: separate `sam2_migration` and `sam2_runtime` NOLOGIN roles, migrations applied under `SET ROLE sam2_migration`, and integration tests executed through a non-superuser runtime login. Production credentials and existing-database ownership transfer remain deployment-specific.
2. Configure process supervision, restart policy, resource limits, stable worker IDs, and graceful shutdown.
3. Verify PostgreSQL backup, restore, retention, and recovery objectives. CI performs a custom-format `pg_dump`/`pg_restore` roundtrip and compares core collection-table row counts; this is a regression check, not a substitute for deployment backup retention or a production restore drill.
4. Run the complete migration, unit, SQL smoke, and local HTTPS worker integration suites before each release.

### 3.3 Source onboarding

1. The initial [Environmental Source Candidate Inventory](27_OFFICIAL_SOURCE_CANDIDATE_INVENTORY.md) covers environmental candidates only; it is not the complete SAM-2 source universe. The approved-region Education & Opportunities discovery and verification policy is defined in [28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md](28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md). Its initial evidence-backed candidate sources are listed in [29_EDUCATION_OPPORTUNITY_SOURCE_CANDIDATES.md](29_EDUCATION_OPPORTUNITY_SOURCE_CANDIDATES.md); those candidates remain unregistered and disabled. Scientific research and technology candidates are listed in [document 54](54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md), with cross-domain country coverage consolidated in [document 55](55_GLOBAL_SOURCE_COVERAGE_MATRIX.md). The staging execution requirements are consolidated in [document 56](56_STAGING_OPERATIONS_PACK.md). None of these planning documents registers or enables a source.
2. Build and review separate candidate inventories for all three domains. Opportunity discovery must cover countries and provider types within the approved geographic scope without default exclusions inside that scope, and must trace discovered listings to the original issuer/organizer before delivery.
3. For each candidate, document owner, domain, authority role, terms, robots policy, privacy, copyright, access method, endpoint format, expected cadence, and rate limits. Discovery-only sources must never replace an available primary source for consequential opportunity facts.
4. Keep candidate records proposed/testing and disabled by default.
5. Run endpoint tests against the exact current configuration revision.
6. Require current governance approval and an accountable reviewer before activation.
7. Start with one low-risk staging endpoint. Inspect logs, queue metrics, observation provenance, parser output, and retry behavior before considering another source.
8. Do not enable production collection until the user has reviewed the candidate source list and the operational owner has approved each source.

## 4. Explicit non-goals for this phase

- Do not activate a production endpoint automatically.
- Do not collect arbitrary websites, crawl discovered links, or add unreviewed adapters.
- Do not add paid APIs, external monitoring subscriptions, or alert destinations without documented approval.
- Do not enable Telegram publication or downstream classification/AI pipelines as a side effect of source onboarding.

## 5. Acceptance gates

- Health snapshot unit tests pass on Python 3.11 and 3.12.
- Health snapshot integration reads real PostgreSQL metric views without exposing URLs, credentials, or payloads.
- Durable alert lifecycle, safe payload enforcement, and recovery transitions are tested; an approved external alert destination is configured and tested, or production activation remains blocked.
- Backup restore is demonstrated, not merely configured.
- Source inventory and governance evidence are reviewed; each staging endpoint passes the current endpoint test and lifecycle gates.
- A staging pilot completes without unsafe URL, TLS, redirect, parser, lease, or idempotency regressions.
- Production sources remain disabled until explicit source-by-source approval.

### Process lifecycle baseline (Stage 44)

Cooperative shutdown and bounded fetch deadlines are implemented and covered by Python CI. Hardened systemd templates define process identities, restart policy, resource limits, and filesystem/kernel restrictions. They have not been installed on a staging host; operator-led in-flight SIGTERM/restart rehearsal and host capacity measurements remain outstanding. See [Process Lifecycle and Graceful Shutdown](44_PROCESS_LIFECYCLE_AND_GRACEFUL_SHUTDOWN.md).


### Backup operations baseline (Stage 45)

A dedicated read-only backup role, verified custom-format logical backup CLI, SHA-256 manifests, bounded retention, and daily systemd timer template are implemented. CI now creates backups with the backup role and restores them into an isolated database. Production storage encryption, off-host replication, approved retention, RPO/RTO, and a staging restore drill remain outstanding. See [Backup Operations and Recovery Evidence](45_BACKUP_OPERATIONS_AND_RECOVERY_EVIDENCE.md).


### Backup freshness monitoring (Stage 46)

The read-only health command now checks the latest managed backup for presence, age, manifest validity, size, and SHA-256 integrity. Missing and integrity failures create critical internal operational alerts; stale backups create warnings. A healthy snapshot resolves the active alert. This is database-persisted alert state only: no external notification delivery, backup creation, restore, or source activation is performed. See [Backup Freshness Monitoring and Failure Detection](46_BACKUP_FRESHNESS_MONITORING_AND_FAILURE_DETECTION.md).


### Backup storage capacity guardrails (Stage 47)

The healthcheck now reads filesystem free bytes, free percentage, and available inode percentage for the backup directory. Low capacity is warning-level; an unavailable filesystem check or invalid directory is critical. The check does not delete files, prune backups, or alter retention. Thresholds remain defaults pending owner approval. See [Backup Storage Capacity Monitoring and Retention Guardrails](47_BACKUP_STORAGE_CAPACITY_MONITORING_AND_RETENTION_GUARDRAILS.md).


### Read-only metrics export (Stage 48)

The `sam2-metrics` CLI exports fixed operational gauges in Prometheus text format to stdout. It does not open a network port, mutate alert state, or send notifications. A host operator must separately approve and configure a local collector, file destination, permissions, scrape cadence, and alert routing. See [Read-only Operational Metrics Exporter](48_READ_ONLY_OPERATIONAL_METRICS_EXPORTER.md).


### Read-only Prometheus alert rules (Stage 49)

A version-controlled Prometheus rule group covers operational health, collection queue/lease failures, security failures, backup integrity/freshness, and backup storage capacity. CI validates rule syntax and metric references. The rules are not installed or loaded into a live Prometheus deployment; no Alertmanager receiver, external notification, or escalation route is configured. Operators must approve thresholds, scrape configuration, ownership, routing, and staging firing/resolution tests. See [Prometheus Alert Rules and Operational Contract](49_PROMETHEUS_ALERT_RULES_AND_OPERATIONAL_CONTRACT.md).

### Atomic metrics textfile output (Stage 50)

The sam2-metrics-file command writes a bounded, fixed metrics snapshot using a same-directory temporary file, fsync, symlink/target checks, and atomic replacement. CI tests replacement and failure behavior. The command does not create directories, set group ownership, install Node Exporter, or schedule itself. Host permissions and collector integration remain operator tasks. See [Atomic Prometheus Textfile Output](50_ATOMIC_PROMETHEUS_TEXTFILE_OUTPUT.md).

### Optional metrics systemd scheduling (Stage 51)

Hardened oneshot service and hourly timer templates are present and syntax/security-contract tested in CI. They are not installed, enabled, or started by CI. Host identities, environment file, directories, permissions, Node Exporter integration, cadence, and manual write/read test must be verified before an operator chooses to enable the timer. See [Optional systemd Metrics Scheduling](51_OPTIONAL_SYSTEMD_METRICS_SCHEDULING.md).

### Read-only metrics deployment preflight (Stage 52)

sam2-preflight-metrics checks fixed host-readiness conditions, including service identities, protected environment file, directories, writer executable, installed unit syntax, and read-only PostgreSQL connectivity. It is advisory and read-only: it does not install, enable, start, or modify units or files. CI uses synthetic identities and temporary directories; it does not run against a production host. A passing result is not authorization to enable the timer. See [Read-only Metrics Deployment Preflight](52_READ_ONLY_METRICS_DEPLOYMENT_PREFLIGHT.md).

## 5. Current acceptance boundary

- **Implemented / CI-tested:** repository components and automated checks explicitly described above and in the implementation register.
- **Fixture-only accepted:** secure collection and opportunity intake integration against local/synthetic fixtures.
- **Not staging-verified:** no operator-led host installation, service restart rehearsal, live monitoring integration, or staging source pilot is evidenced here.
- **Not production-approved or active:** production source collection, external alert delivery, Telegram publishing, and dashboard deployment.
- **Still incomplete:** exhaustive country-by-country coverage and endpoint/governance verification across the three source inventories; end-to-end scoring/evaluation/reporting/archive integration; production backup and recovery arrangements.

The canonical status matrix, release gates, and next controlled sequence are in [Implementation Status and Acceptance Register](53_IMPLEMENTATION_STATUS_AND_ACCEPTANCE_REGISTER.md). Do not promote any capability to a later status without its own evidence.


## 6. In-scope inventory and Staging preparation continuation

The three source domains now have an expanded, linked discovery baseline:

- [Environmental candidate inventory (27)](27_OFFICIAL_SOURCE_CANDIDATE_INVENTORY.md) includes additional regional institutional leads. HTML pages remain discovery-only unless a supported adapter is separately approved.
- [Education & Opportunities candidate inventory (29)](29_EDUCATION_OPPORTUNITY_SOURCE_CANDIDATES.md) adds national funding and country-discovery anchors and reinforces issuer/host eligibility controls.
- [Country and university coverage register (30)](30_COUNTRY_AND_UNIVERSITY_COVERAGE_REGISTER.md) now includes cross-domain country leads, authority-role distinctions and explicit unresolved systems.
- [Scientific Research & Technology candidate inventory (54)](54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md) adds official research-funder anchors across multiple regions.
- [Global Source Coverage Matrix (55)](55_GLOBAL_SOURCE_COVERAGE_MATRIX.md) is the consolidated country/region and source-family gap-control layer.

These updates improve discovery coverage but do not complete every in-scope country's university, environment, research, scholarship, event or local-language source map. They do not verify exact endpoints, terms, adapter fit or eligibility for every source. No candidate is registered in PostgreSQL or enabled.

The [Staging Operations Pack (56)](56_STAGING_OPERATIONS_PACK.md) consolidates host, identity, secrets, PostgreSQL, process supervision, backup/recovery, metrics, incident response, source-governance and acceptance evidence requirements. It is a preparation document only. There is no recorded staging host, operator-led rehearsal, off-host encrypted backup, staging restore drill, measured RPO/RTO, or staging acceptance in this update.

The source-governance gate remains ahead of source registration. The staging pack must not be interpreted as authorization for live collection, Telegram, external alert delivery or production deployment.


## 7. Locked geographic and environmental scope (2026-12-13)

Operational readiness and controlled source onboarding apply only to **all 22 League of Arab States members across Africa and Asia**, plus **East Asia, South Asia, and all of Europe**. The Arab-state commitment explicitly includes Comoros, Djibouti, Somalia and Sudan; do not narrow it to North Africa, the Levant or the Gulf. Do not expand or refresh source discovery in any other region. Existing out-of-scope records are legacy references only and must not be counted toward active coverage. The consolidated matrix (55) is the sole geographic gap-control layer; do not create parallel regional inventories.

Environmental coverage is limited to official policy and regulatory publications, reports and studies, biodiversity and protected-area information, conservation programmes, calls, competitions, awards, initiatives, projects, training and events. Weather forecasts, city temperatures, meteorological services, climate observations/bulletins, early-warning products, hydrological monitoring, air/water-quality monitoring feeds and raw environmental time-series data are excluded in every country. Water-sector authorities may be considered only for their policy, report, programme, tender and opportunity publications.
