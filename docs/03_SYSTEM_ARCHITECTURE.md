# System Architecture

## Style
SAM uses a modular, pipeline-oriented architecture with explicit boundaries between source adapters, processing services, persistence, reporting, and delivery. A modular monolith is preferred initially over microservices to reduce operational complexity; boundaries should permit later extraction if justified.

## Logical pipeline
Source Registry → Scheduler/Run Manager → Source Adapters → Raw Capture → Extraction → Normalization → Validation → Deduplication → Classification and Analysis → Review Queue → Canonical Database → Report Builder → Telegram / API / Dashboard / Archive.

Raw captures and canonical records are distinct. Reprocessing should be possible without recollecting source pages where lawful and practical.

## Accepted architecture decisions
- ADR-001 — Database: PostgreSQL is the selected authoritative relational database.
- ADR-002 — Scoring: relevance, source confidence, importance, and urgency remain separate. No aggregate score or numeric thresholds are approved yet.
- ADR-003 — Telegram: mixed publication policy. Deterministic gates permit automatic publication of eligible low-risk records; uncertain, conflicting, high-impact, or flagged records require human approval.
- ADR-004 — Taxonomy: use the versioned controlled taxonomy in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md) as the authoritative classification reference. Taxonomy assignments are data with stable identifiers and version references, not hard-coded labels scattered across services.

## Components
- Source Registry: normalized source identities, independently schedulable endpoints, append-only governance reviews, lifecycle gates, and derived health from run history. See [SOURCE_REGISTRY_ARCHITECTURE.md](20_SOURCE_REGISTRY_ARCHITECTURE.md).
- Scheduler: triggers jobs and controls concurrency.
- Adapters: RSS/Atom, documented APIs, HTML, and permitted browser-rendered pages only where necessary.
- Processing: parsing, normalization, validation, matching, classification, scoring, and summarization. Classification resolves only approved taxonomy identifiers; taxonomy administration/versioning is separated from record-level assignment.
- Review: human decisions and overrides.
- Storage: PostgreSQL relational source of truth for source registry, observations, canonical items, evidence, versions, reviews, reports, and delivery/audit metadata.
- Delivery: report generation and Telegram integration.
- Interfaces: API and dashboard over a permission-checked service layer.
- Observability: logs, metrics, health checks, and alerts.

## Technology direction
Python is preferred. Consider typed validation models, maintained HTTP/feed and HTML parsing libraries, PostgreSQL, a lightweight scheduler, FastAPI, Telegram Bot API, Docker, and automated tests. Exact libraries and versions require compatibility, licensing, maintenance, and cost review.

## Contracts and reliability
Each stage accepts versioned input and returns structured output, status, warnings, and provenance. Classification outputs include taxonomy version and stable identifiers. Jobs are idempotent and safe to retry. Failures should be isolated per source/item. No stage may silently overwrite original evidence.

## Deployment
Initial topology may be one application worker, scheduler, PostgreSQL, and Telegram integration. Separate development, test, and production configuration. Record significant architecture decisions with context, options, and consequences. Do not add queues, vector databases, browser automation, cloud services, or paid AI APIs without demonstrated need.


## Source lifecycle and run-manager contract
The operational control-plane contract is defined in [SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md](21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md). The scheduler claims due endpoints through PostgreSQL transactions, workers execute bounded runs outside long-lived transactions, and all eligibility is rechecked before network access. This remains a modular-monolith design; no queue or microservice is required for the first implementation.
