# SAM-2 — Personal Intelligence System

SAM-2 is a PostgreSQL-backed intelligence platform for **Education & Opportunities**, **Environment & Conservation**, and **Scientific Research & Technology**. It provides source lifecycle controls, scheduled collection workers, evidence-backed opportunity intake, human review, deterministic assessment, Silver/Gold records, JSON/HTML reports, a reviewer API, operational readiness checks, and opt-in Telegram delivery.

The repository is software-implemented and CI-tested. Source discovery inventories are maintained separately from the active source registry: **no external source is automatically activated by geographic inclusion**. Live collection requires individually onboarded, access-tested and governance-approved sources. Telegram publishing is disabled by default.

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

## Runtime workflow

Approved Source Registry → Scheduler / Secure RSS-Atom Worker → Observation Intake → Silver Normalization → Gold Snapshots → Deterministic Assessment → Human Verification and Review → JSON / HTML Reports → Optional Telegram Publication.

Not every candidate source is onboarded, and no source is live merely because its country is in scope. Dashboard-grade end-user delivery is not claimed.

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

**Software baseline:** The repository includes runtime services, PostgreSQL migrations, Docker deployment, source lifecycle controls, fixture-based secure collection, opportunity intake and evidence, human review, analysis, reports, readiness checks, and an opt-in Telegram publisher. The current main branch is validated by GitHub Actions; consult the latest workflow run for the exact commit and result.

**Geographic policy:** The machine-readable scope defines all 22 Arab League members, East Asia, South Asia, and Europe; it includes a validator executed in CI. The policy also defines source domains, required source-family categories, language coverage, and excluded weather / meteorological / raw climate and hydrology data. This closes the geographic configuration and validation code path; it does not certify that every country has a complete set of verified source endpoints.

**Source coverage status:** Country and domain inventories remain research candidates and gap-control records. Some regional/country source families are still partially mapped. The active source registry remains fail-closed; no live external source is enabled. Authority verification, endpoint/access tests, terms and governance approval are required per source before onboarding.

**Operational status:** Docker Compose provisions PostgreSQL, applies migrations, starts the reviewer API, and offers opt-in collection and publishing profiles. CI validates builds, migrations, tests, and the geographic policy. A successful CI run is not a staging-host deployment, production acceptance, source governance approval, or proof of external Telegram delivery.

## Project independence

SAM is a standalone environmental and sustainability intelligence project with its own scope, requirements, architecture, data model, sources, and implementation decisions. It must not inherit datasets, credentials, workflows, schemas, prompts, or domain assumptions from unrelated projects.

## Working method

**Design → Discuss → Approve → Document → Implement**


## Quick start — Docker Compose

Requirements: Docker Engine with the Compose plugin, Git, and OpenSSL.

1. Clone the repository and enter it:
   ```bash
   git clone https://github.com/samtrader40/SAM-2.git
   cd SAM-2
   ```
2. Create the private environment file:
   ```bash
   cp .env.example .env
   chmod 600 .env
   ```
3. Generate strong secrets:
   ```bash
   openssl rand -hex 32
   ```
   Set unique values in .env for SAM_DB_BOOTSTRAP_PASSWORD and SAM_RUNTIME_DB_PASSWORD. Use the exact runtime password in both SAM_RUNTIME_DB_PASSWORD and the password segment of SAM_DATABASE_URL. The example uses URL-safe hexadecimal values. Never commit .env.
4. Build and start the database, migrations, and reviewer API:
   ```bash
   docker compose up --build -d api
   ```
   Compose starts PostgreSQL and applies pending migrations before starting the API. The API is bound to 127.0.0.1:8080 by default.
5. Check readiness and view logs:
   ```bash
   docker compose run --rm --no-deps --entrypoint sam2-ready api
   docker compose logs -f db migrate api
   ```
6. Stop services (database volume is retained):
   ```bash
   docker compose down
   ```
   To intentionally delete the local database volume as well, use docker compose down -v.

## Enable controlled source collection

Geographic scope is defined in config/source_coverage_scope.json and validated by:

```bash
python scripts/validate-source-scope.py
```

The command reports the configured countries, domains, source families, languages, and exclusions. It does not register or activate sources. Before collection, each source must have an authoritative owner, canonical URL/feed, endpoint and transport test, access/terms/privacy/copyright review, rate limits, cadence, accountable reviewer, and explicit lifecycle approval recorded in the source registry.

After approved sources have been onboarded, start the scheduler and worker explicitly:

```bash
docker compose --profile collection up --build -d scheduler worker
docker compose --profile collection logs -f scheduler worker
```

The profile alone does not make an unapproved source live. The default stack does not start collection workers.

## Configure Telegram delivery

1. Create a Telegram bot through BotFather and obtain its bot token. Determine the destination chat/channel ID and add the bot with the required posting permission.
2. In the private .env, set:
   ```dotenv
   SAM_TELEGRAM_PUBLISH_ENABLED=true
   SAM_TELEGRAM_BOT_TOKEN=YOUR_BOT_TOKEN
   SAM_TELEGRAM_CHAT_ID=YOUR_DESTINATION_ID
   ```
3. First inspect the eligible queue without sending:
   ```bash
   docker compose --profile publishing run --build --rm telegram-publisher sam2-telegram-publish --dry-run
   ```
4. When the queue and destination are verified, run the publisher explicitly:
   ```bash
   docker compose --profile publishing run --build --rm telegram-publisher
   ```

Publishing is disabled by default and only selects Gold items that have passed machine verification and the required human approval. The publisher is a one-shot command, not a continuously scheduled Telegram service. Keep the token private and rotate it if exposed.

## Operational commands

```bash
sam2-ready
sam2-silver-gold --observation-id UUID
sam2-silver-gold --snapshot-item-id UUID
sam2-assess --item-id UUID
sam2-report --format json
sam2-report --format html --output report.html
sam2-telegram-publish --dry-run
```

Run these commands inside the application container or an installed runtime environment with the required database configuration. Replace UUID with an existing record identifier.

## Configuration and safety

- .env.example is a template only; copy it to .env and never store real credentials in Git.
- SAM_TELEGRAM_PUBLISH_ENABLED defaults to false; collection and publishing are separate opt-in Compose profiles.
- Source inventories are not source activation. Keep unverified, inaccessible, or unapproved sources disabled.
- Geographic discovery includes all 22 Arab League members, East Asia, South Asia, and Europe. Weather forecasts, meteorological observations, temperature monitoring, raw climate time series, hydrological monitoring, and raw environmental sensor feeds are excluded.
- CI and local Docker tests do not replace a deployment-specific security review, backup/restore rehearsal, staging exercise, or production approval.
