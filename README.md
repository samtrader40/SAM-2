# SAM — Sustainability & Environmental Intelligence

SAM is an independent environmental and sustainability intelligence system. It discovers, verifies, organizes, analyzes, and communicates relevant opportunities and developments from traceable sources.

Its planned primary delivery channel is Telegram, supported by a searchable archive and a future dashboard. The repository contains project specifications and an initial, CI-tested database implementation foundation; application services and automated delivery are still under development.

## Objectives

- Monitor relevant, permitted sources across environmental and sustainability domains.
- Discover opportunities, research, publications, conferences, events, initiatives, policies, reports, and material developments.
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

The initial controlled taxonomy is defined in [Taxonomy and Classification Framework](docs/TAXONOMY_AND_CLASSIFICATION.md). It separates 10 item types, 10 opportunity subtypes, 18 topic domains, subordinate subtopics, and four independent assessment dimensions. The taxonomy is versioned and may evolve through reviewed changes; the framework is not a claim that every category is already implemented in software.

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

The specifications are maintained in the docs directory:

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
| — | [Unified Taxonomy and Classification Framework](docs/TAXONOMY_AND_CLASSIFICATION.md) |\n| 19 | [PostgreSQL Physical Schema Design](docs/19_POSTGRESQL_SCHEMA_DESIGN.md) |
| 11 | [Reporting System](docs/11_REPORTING_SYSTEM.md) |
| 12 | [Telegram Bot](docs/12_TELEGRAM_BOT.md) |
| 13 | [Dashboard and Archive](docs/13_DASHBOARD_AND_ARCHIVE.md) |
| 14 | [Security and Privacy](docs/14_SECURITY_AND_PRIVACY.md) |
| 15 | [Testing and Quality](docs/15_TESTING_AND_QUALITY.md) |
| 16 | [Deployment and Operations](docs/16_DEPLOYMENT_AND_OPERATIONS.md) |
| 17 | [Monitoring and Logging](docs/17_MONITORING_AND_LOGGING.md) |
| 18 | [Roadmap and Acceptance](docs/18_ROADMAP_AND_ACCEPTANCE.md) |

## Project status

**Current stage:** PostgreSQL data foundation and automated migration testing.

The repository now includes a physical PostgreSQL schema, ordered migrations for core records, taxonomy, facts and verification, and duplicate-review workflow, separate analysis/assessment tables, plus database smoke tests and GitHub Actions automation. This does not yet constitute a running application, production database, collection pipeline, AI service, Telegram bot, or dashboard. The latest CI result must pass before the database layer is considered validated.

## Project independence

SAM is a standalone environmental and sustainability intelligence project with its own scope, requirements, architecture, data model, sources, and implementation decisions. It must not inherit datasets, credentials, workflows, schemas, prompts, or domain assumptions from unrelated projects.

## Working method

**Design → Discuss → Approve → Document → Implement**
