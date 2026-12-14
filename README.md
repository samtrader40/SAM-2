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

- **Geography:** North Africa; the Middle East including the Levant; the Gulf and Arabian Peninsula; East Asia; South Asia; and all of Europe. All other regions are outside the active project scope.
- **Collection languages:** Arabic and English.
- **Reporting language:** Arabic first. Preserve original titles, organization names, official terminology, and source links alongside Arabic summaries.
- **Editorial priority:** Opportunities and research first, followed by significant environmental and scientific developments. This is a ranking preference, not an exclusion rule.
- **Source policy:** Prefer official and primary sources for authoritative facts. Other credible sources may be used for discovery and corroboration; they do not replace an available primary source.

These settings are approved requirements and must be reflected consistently in affected specifications and implementation.

## Taxonomy baseline

The initial controlled taxonomy is defined in [Taxonomy and Classification Framework](docs/TAXONOMY_AND_CLASSIFICATION.md). Approved-region education and opportunity discovery, verification, and deduplication requirements are specified in [Education & Opportunities Intelligence](docs/28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md). It separates 10 item types, 10 opportunity subtypes, 18 topic domains, subordinate subtopics, and four independent assessment dimensions. The taxonomy is versioned and may evolve through reviewed changes; the framework is not a claim that every category is already implemented in software.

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
| 53 | [Implementation Status and Acceptance Register](docs/53_IMPLEMENTATION_STATUS_AND_ACCEPTANCE_REGISTER.md) |
| 54 | [Scientific Research and Technology Source Candidates](docs/54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md) |
| 55 | [Global Source Coverage Matrix](docs/55_GLOBAL_SOURCE_COVERAGE_MATRIX.md) |
| 56 | [Staging Operations Pack](docs/56_STAGING_OPERATIONS_PACK.md) |
| 57 | [Arab States University and Environment Coverage](docs/57_ARAB_STATES_UNIVERSITY_AND_ENVIRONMENT_COVERAGE.md) |

## Project status

**Implementation baseline:** Stages 01–52 are documented. Their delivery states are not uniform; consult the [Implementation Status and Acceptance Register](docs/53_IMPLEMENTATION_STATUS_AND_ACCEPTANCE_REGISTER.md) for the evidence-based breakdown.

**Latest reviewed implementation stage:** Stage 52 — Read-only Metrics Deployment Preflight. The repository also contains a separate read-only full systemd inventory preflight with fail-closed state/exit-code validation. Both are advisory checks with automated test coverage; neither has been run against or deployed to a staging or production host.

**Current release posture:** Operational Readiness & Controlled Source Onboarding remains in progress. Secure Collection Runtime & Adapters is accepted for fixture-only operation, not live external collection. No production source endpoint is enabled, and live collection is not active.

The repository includes a growing implementation foundation: PostgreSQL migrations and separated database roles; source registry/lifecycle and scheduler; constrained fixture-based RSS/Atom collection; deterministic opportunity intake and persistence; field-scoped official evidence; human review and authenticated reviewer administration; security and durable internal operational alert records; backup/restore tooling and health checks; and read-only Prometheus metrics artifacts. The existence of these components does not mean the complete intelligence pipeline or production service is ready.

The latest reviewed runtime CI result (run `49238063649`, commit `22f914cd76e48e0d6132f87367b234e740932173`) passed on Python 3.11 and 3.12, including the systemd state/exit-code regression tests. Stage 51 PostgreSQL CI also passed migration, SQL smoke/integration, backup, and isolated restore checks. These are automated test results, not evidence of staging-host deployment, production recovery readiness, or operational approval.

**Outstanding gates:** staging installation and process restart rehearsal; operator-led backup/restore drill and approved encryption/off-host retention/RPO/RTO; approved external alert delivery and ownership; complete source inventories for all three domains (including scientific research and technology); source-by-source governance and a controlled staging pilot; end-to-end scoring/evaluation/reporting/archive; and separately approved Telegram/dashboard delivery.

This is not yet a live production intelligence service, live source collector, Telegram publishing service, or completed end-user dashboard.

## Project independence

SAM is a standalone environmental and sustainability intelligence project with its own scope, requirements, architecture, data model, sources, and implementation decisions. It must not inherit datasets, credentials, workflows, schemas, prompts, or domain assumptions from unrelated projects.

## Working method

**Design → Discuss → Approve → Document → Implement**


## Silver, Gold, analysis and controlled outputs

- Apply the ordered SQL migrations in `migrations/` with the dedicated migration role. The Docker Compose stack tracks applied migration filenames in `sam_schema_migrations`.
- Normalize one persisted observation: `sam2-silver-gold --observation-id UUID`.
- Create an append-only Gold snapshot: `sam2-silver-gold --snapshot-item-id UUID`.
- Run independent rule assessments: `sam2-assess --item-id UUID`. Dimensions are separate; no composite score or eligibility guarantee is produced.
- Export the Gold read model: `sam2-report --format json` or `sam2-report --format html --output report.html`.
- Check database/schema readiness: `sam2-ready`. The staging smoke script is `scripts/staging-smoke.sh`.
- Telegram delivery is explicit, opt-in and restricted to machine-verified, human-approved records: `sam2-telegram-publish --dry-run`. Live publishing additionally requires `SAM_TELEGRAM_PUBLISH_ENABLED=true`, a bot token and destination ID; successful deliveries are recorded to prevent routine duplicates.
- Local container setup: copy `.env.example` to `.env`, replace the bootstrap and runtime secrets, then run `docker compose up --build`. Collection workers and Telegram publishing are opt-in Compose profiles; they are not started by the default stack.
- Geographic discovery scope is frozen in `config/source_coverage_scope.json`. Inclusion is not source approval or activation. Weather, meteorological observations, temperature monitoring and raw climate/hydrology feeds are excluded.
