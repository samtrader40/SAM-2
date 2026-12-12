# SAM — Personal Intelligence System

SAM is a personal intelligence system spanning three primary domains: Climate & Environment; Education & Opportunities; and Scientific Research & Technology. It discovers, verifies, organizes, analyzes, and communicates relevant developments and opportunities from traceable sources.

Its planned primary delivery channel is Telegram, supported by a searchable archive and a future dashboard. The repository contains project specifications and an initial, CI-tested database implementation foundation; application services and automated delivery are still under development.

## Objectives

- Monitor relevant, permitted sources across climate and environment, education and opportunities, and scientific research and technology.
- Discover scholarships, academic and research positions, training, conferences, events, competitions, funding calls, research, publications, initiatives, policies, reports, and material developments.
- Preserve source provenance, original titles, publication/update dates, and collection timestamps.
- Validate facts, distinguish uncertainty, and consolidate duplicates without losing evidence.
- Produce concise Arabic intelligence reports while retaining original titles and source links.
- Use AI as an assistive layer with schema validation and human oversight.
- Deliver reliable Telegram reports and maintain an auditable archive.

## Approved coverage and editorial baseline

The following project-level settings are approved:

- **Geography:** Global coverage, with priority attention to the Middle East and North Africa (MENA). This is a priority, not an exclusion of other regions.
- **Collection languages:** Arabic and English.
- **Reporting language:** Arabic first. Preserve original titles, organization names, official terminology, and source links alongside Arabic summaries.
- **Editorial priority:** Opportunities and research first, followed by significant environmental and scientific developments. This is a ranking preference, not an exclusion rule.
- **Source policy:** Prefer official and primary sources for authoritative facts. Other credible sources may be used for discovery and corroboration; they do not replace an available primary source.

These settings are approved requirements and must be reflected consistently in affected specifications and implementation.

## Taxonomy baseline

The initial controlled taxonomy is defined in [Taxonomy and Classification Framework](docs/TAXONOMY_AND_CLASSIFICATION.md). Global education and opportunity discovery, verification, and deduplication requirements are specified in [Education & Opportunities Intelligence](docs/28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md). It separates 10 item types, 10 opportunity subtypes, 18 topic domains, subordinate subtopics, and four independent assessment dimensions. The taxonomy is versioned and may evolve through reviewed changes; the framework is not a claim that every category is already implemented in software.

## Operating principles

1. Prefer primary, official, and authoritative sources.
2. Preserve traceability and distinguish publication time from discovery time.
3. Keep source reliability, extraction confidence, and claim verification separate.
4. Never fabricate missing facts, dates, eligibility, funding, or citations.
5. Preserve corroborating source evidence during deduplication.
6. Route ambiguous, conflicting, and high-impact records to human review.
7. Treat external content as untrusted and defend against prompt injection.
8. Respect source terms, access controls, rate limits, copyright, and privacy.
9. Avoid mandatory paid services; justify and approve paid dependencies before adoption.
10. Keep the system modular, maintainable, auditable, and independent of unrelated projects.

## Conceptual workflow

Source Registry → Collection → Extraction → Normalization → Validation → Deduplication → Classification and Analysis → Human Review → Canonical Records → Reporting → Telegram / API / Dashboard / Archive.

This is a target design, not an implemented pipeline.

## Documentation index

The specifications and implementation records are maintained in the docs directory:

| # | Document |
|---|---|
| 01 | [Project Vision and Scope](docs/01_PROJECT_VISION_AND_SCOPE.md) |
| 02 | [Software Requirements](docs/02_SOFTWARE_REQUIREMENTS.md) |
| 03 | [System Architecture](docs/03_SYSTEM_ARCHITECTURE.md) |
| 04 | [Source Registry](docs/04_SOURCE_REGISTRY.md) |
| 05 | [Data Collection](docs/05_DATA_COLLECTION.md) |
| 06 | [Data Validation](docs/06_DATA_VALIDATION.md) |
| 07 | [Deduplication Engine](docs/07_DEDUPLICATION_ENGINE.md) |
| 08 | [Data Model](docs/08_DATA_MODEL.md) |
| 09 | [AI Intelligence Engine](docs/09_AI_INTELLIGENCE_ENGINE.md) |
| 10 | [Scoring and Classification](docs/10_SCORING_AND_CLASSIFICATION.md) |
| — | [Unified Taxonomy and Classification Framework](docs/TAXONOMY_AND_CLASSIFICATION.md) |
| 11 | [Reporting System](docs/11_REPORTING_SYSTEM.md) |
| 12 | [Telegram Bot](docs/12_TELEGRAM_BOT.md) |
| 13 | [Dashboard and Archive](docs/13_DASHBOARD_AND_ARCHIVE.md) |
| 14 | [Security and Privacy](docs/14_SECURITY_AND_PRIVACY.md) |
| 15 | [Testing and Quality](docs/15_TESTING_AND_QUALITY.md) |
| 16 | [Deployment and Operations](docs/16_DEPLOYMENT_AND_OPERATIONS.md) |
| 17 | [Monitoring and Logging](docs/17_MONITORING_AND_LOGGING.md) |
| 18 | [Roadmap and Acceptance](docs/18_ROADMAP_AND_ACCEPTANCE.md) |
| 19 | [PostgreSQL Physical Schema Design](docs/19_POSTGRESQL_SCHEMA_DESIGN.md) |
| 20 | [Source Registry Architecture](docs/20_SOURCE_REGISTRY_ARCHITECTURE.md) |
| 21 | [Source Lifecycle and Collection Operations](docs/21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md) |
| 22 | [Scheduler and Run Manager](docs/22_SCHEDULER_AND_RUN_MANAGER.md) |
| 23 | [Scheduler Safety Hardening](docs/23_SCHEDULER_SAFETY_HARDENING.md) |
| 24 | [Secure Collection Runtime and Adapters](docs/24_SECURE_COLLECTION_RUNTIME_AND_ADAPTERS.md) |
| 25 | [Collection Operations Runbook](docs/25_COLLECTION_OPERATIONS_RUNBOOK.md) |
| 26 | [Operational Readiness and Source Onboarding](docs/26_OPERATIONAL_READINESS_AND_SOURCE_ONBOARDING.md) |
| 27 | [Initial Environmental Source Candidate Inventory](docs/27_OFFICIAL_SOURCE_CANDIDATE_INVENTORY.md) |
| 28 | [Education and Opportunities Intelligence](docs/28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md) |
| 29 | [Education Opportunity Source Candidates](docs/29_EDUCATION_OPPORTUNITY_SOURCE_CANDIDATES.md) |
| 30 | [Country and University Coverage Register](docs/30_COUNTRY_AND_UNIVERSITY_COVERAGE_REGISTER.md) |
| 31 | [Opportunity Intelligence Engine](docs/31_OPPORTUNITY_INTELLIGENCE_ENGINE.md) |
| 32 | [Opportunity PostgreSQL Integration](docs/32_OPPORTUNITY_POSTGRESQL_INTEGRATION.md) |
| 33 | [Opportunity Candidate Intake](docs/33_OPPORTUNITY_CANDIDATE_INTAKE.md) |
| 34 | [Opportunity Feed Extraction](docs/34_OPPORTUNITY_FEED_EXTRACTION.md) |
| 35 | [Opportunity Intake Orchestration](docs/35_OPPORTUNITY_INTAKE_ORCHESTRATION.md) |
| 36 | [Official Opportunity Evidence](docs/36_OFFICIAL_OPPORTUNITY_EVIDENCE.md) |
| 37 | [Opportunity Human Review Workflow](docs/37_OPPORTUNITY_HUMAN_REVIEW_WORKFLOW.md) |
| 38 | [Authenticated Review API and Console](docs/38_AUTHENTICATED_REVIEW_API_AND_CONSOLE.md) |
| 39 | [Reviewer Administration and Access Governance](docs/39_REVIEWER_ADMINISTRATION_AND_ACCESS_GOVERNANCE.md) |
| 40 | [Reviewer API Production Hardening](docs/40_REVIEWER_API_PRODUCTION_HARDENING.md) |
| 41 | [Security Event Monitoring and Incident Response](docs/41_SECURITY_EVENT_MONITORING_AND_INCIDENT_RESPONSE.md) |
| 42 | [Operational Alert Integrity and Recovery](docs/42_OPERATIONAL_ALERT_INTEGRITY_AND_RECOVERY.md) |
| 43 | [Database Role Separation and Runtime Permissions](docs/43_DATABASE_ROLE_SEPARATION_AND_RUNTIME_PERMISSIONS.md) |
| 44 | [Process Lifecycle and Graceful Shutdown](docs/44_PROCESS_LIFECYCLE_AND_GRACEFUL_SHUTDOWN.md) |
| 45 | [Backup Operations and Recovery Evidence](docs/45_BACKUP_OPERATIONS_AND_RECOVERY_EVIDENCE.md) |
| 46 | [Backup Freshness Monitoring and Failure Detection](docs/46_BACKUP_FRESHNESS_MONITORING_AND_FAILURE_DETECTION.md) |
| 47 | [Backup Storage Capacity Monitoring and Retention Guardrails](docs/47_BACKUP_STORAGE_CAPACITY_MONITORING_AND_RETENTION_GUARDRAILS.md) |
| 48 | [Read-only Operational Metrics Exporter](docs/48_READ_ONLY_OPERATIONAL_METRICS_EXPORTER.md) |
| 49 | [Prometheus Alert Rules and Operational Contract](docs/49_PROMETHEUS_ALERT_RULES_AND_OPERATIONAL_CONTRACT.md) |
| 50 | [Atomic Prometheus Textfile Output](docs/50_ATOMIC_PROMETHEUS_TEXTFILE_OUTPUT.md) |
| 51 | [Optional systemd Metrics Scheduling](docs/51_OPTIONAL_SYSTEMD_METRICS_SCHEDULING.md) |
| 52 | [Read-only Metrics Deployment Preflight](docs/52_READ_ONLY_METRICS_DEPLOYMENT_PREFLIGHT.md) |
| 53 | [Read-only Metrics Database Identity](docs/53_METRICS_READONLY_DATABASE_IDENTITY.md) |

## Project status

**Latest accepted phase:** Secure Collection Runtime & Adapters — accepted for fixture-only collection after CI validation.

**Next phase:** Operational Readiness & Controlled Source Onboarding ([plan](docs/26_OPERATIONAL_READINESS_AND_SOURCE_ONBOARDING.md)). The read-only health snapshot now includes backup freshness, integrity, and storage-capacity checks with durable internal alert state; production source activation remains disabled until external monitoring/alert delivery, operational ownership, and source-specific governance are approved.

The repository includes PostgreSQL migrations through 0029, with separate migration/runtime/backup/metrics database roles in the CI baseline, cooperative SIGTERM/SIGINT shutdown for scheduler and worker processes, bounded worker fetch deadlines, and hardened systemd service templates, a dedicated read-only PostgreSQL backup role, verified logical backup CLI with SHA-256 manifests and bounded retention, daily backup timer template, and backup freshness/integrity monitoring, read-only disk/inode capacity checks, and durable internal alert-state transitions, a local Prometheus text exporter, atomic textfile output, versioned Prometheus alert rules, and optional hardened systemd metrics scheduling templates, a dedicated read-only metrics database identity limited to aggregate health views, the source registry and lifecycle control plane, a database-backed scheduler/run manager, a pinned-address HTTPS transport, strict RSS/Atom adapters, hardened XML parsing, lease- and governance-guarded idempotent observation persistence, conditional retrieval, bounded Retry-After retry scheduling, PostgreSQL collection-health/queue metrics views, and read-only JSON healthcheck, Prometheus stdout metrics, atomic local metrics-file commands, and optional hardened systemd metrics scheduling templates. The opportunity domain now includes deterministic normalization and validation, transactional PostgreSQL persistence, an explicit candidate-intake service, and conservative title-rule extraction from captured RSS/Atom entries. A separate PostgreSQL-backed intake processor discovers captured candidate observations, claims them with SKIP LOCKED leases, and handles retries independently from collection. Extracted candidates remain discovery leads with incomplete fields visible and mandatory human review. The official-evidence layer adds immutable field-scoped evidence records, explicit source-authority classification, cycle-aware deterministic assessments, reviewer-attributed official-source attestations, and append-only assessment history. The opportunity human-review workflow adds leased reviewer claims, field-by-field dispositions, immutable decisions, and audit events. Authenticated reviewer access adds password-hashed accounts, role-enforced API access, revocable sessions, field-scoped evidence display, and a browser console. Reviewer administration adds administrator-only account provisioning, role and enabled-state changes, password resets, session revocation, last-administrator safeguards, and database-triggered append-only access audit. Reviewer API hardening adds a Gunicorn production entrypoint, loopback-only development server, request/host/origin controls, security headers, PostgreSQL-backed account/IP login throttling, and absolute plus idle session expiry. Security monitoring adds an immutable reviewer security event stream, rolling login-threshold and privilege-change alerts, an administrator-only incident register, and actor-attributed acknowledgement/resolution history. Operational alert integrity hardens the destination-neutral health-alert lifecycle, makes transition history append-only, and rejects arbitrary payload fields. Neither layer sends external notifications or authorizes publishing. None of these layers fetch sources or authorizes publishing.

The latest CI suite validates Python 3.11 and 3.12, cooperative process lifecycle, backup integrity/retention/freshness/storage-capacity tests, metrics-role permission tests, PostgreSQL 16 migrations and SQL smoke tests, database ownership/idempotency checks, opportunity persistence/intake integration, and a local HTTPS fixture that exercises the worker, real transport, parser, extractor, and PostgreSQL without contacting external sources. No production source endpoint is enabled. Live official issuer corroboration, source-by-source production onboarding, scoring/reporting orchestration, external alert delivery, Alertmanager routing, dashboards, and downstream delivery remain under development. The intake processor is available as an explicit CLI and as an independently guarded scheduler subtask; it does not activate sources or publish messages.

This is not yet a live production intelligence service, Telegram bot, AI service, or dashboard.

## Project independence

SAM is a standalone environmental and sustainability intelligence project with its own scope, requirements, architecture, data model, sources, and implementation decisions. It must not inherit datasets, credentials, workflows, schemas, prompts, or domain assumptions from unrelated projects.

## Working method

**Design → Discuss → Approve → Document → Implement**
