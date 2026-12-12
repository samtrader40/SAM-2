# Data Model and Persistence Design

**Selected database: PostgreSQL.** It is the authoritative relational source of truth.

## Design principles
Use stable identifiers, foreign-key integrity, explicit lifecycle states, claim-level provenance, version history, and auditable changes. Preserve original extracted values alongside normalized values. Use PostgreSQL transactions for merges, review decisions, canonical updates, report creation, and delivery scheduling.

## Identity boundaries
- Source: a registered publisher, institution, website, feed, API, or monitored origin.
- Source observation: an immutable record of what SAM collected or extracted from a source at a specific time, including URL, retrieval metadata, parser version, and evidence payload/reference.
- Canonical item: the real-world opportunity, research work, event, policy, initiative, report, or development represented once in SAM.
- Evidence/fact: a claim or field value supported by one or more source observations.

One source can produce many observations. One canonical item can be supported by many observations from one or more sources. An observation may initially be unlinked, then associated with a canonical item after validation and matching.

## Core PostgreSQL entities
1. sources: publisher/source identity, canonical domain, class, authority tier, languages, geography, discovery topic hints, owner, lifecycle, and review scheduling metadata.
2. source_endpoints: independently managed feed/API/dataset/page endpoints with URL, type, access method, adapter/parser identifiers, lifecycle, cadence, limits, conditional-fetch metadata, checkpoint, and non-secret adapter options.
3. source_reviews: append-only governance evidence for terms, robots, privacy, copyright, and access-policy reviews, including outcome, reviewer, timestamp, evidence reference, and notes.
4. source_runs: run ID, source and optional endpoint FKs, start/end, status, counts, errors, effective adapter/parser/config version, and checkpoint.
5. source_observations: observation ID, source/run FKs, observed URL, canonical URL, retrieved timestamp, source publication/update date text, permitted evidence payload/reference, extracted payload, fingerprint, parser version.
4. items: canonical ID, item type, original title/language, normalized title, Arabic title/summary, publisher/entity references, lifecycle state, first/last seen, created/updated timestamps.
5. item_observations: many-to-many association between items and observations, with evidence role, linked-at timestamp, and decision reference.
6. item_facts: typed facts for deadline, eligibility, funding, location, event dates, and organizer; store original and normalized values, evidence references, and fact status.
7. item_versions: version snapshots or change sets, actor/process, timestamp, reason, and linked evidence.
8. taxonomy_nodes and item_taxonomy_assignments (logical entities; physical table names may be refined during schema design): controlled taxonomy entries and record assignments. Nodes store stable ID, machine key, display name, definition, node type (item_type, opportunity_subtype, topic_domain, or subtopic), parent reference where applicable, lifecycle state, and taxonomy version. Assignments store item reference, node reference, taxonomy version, origin (model/rule/human), confidence where available, rationale/evidence references, and override history. Enforce valid node types, active-state rules, opportunity-subtype applicability, and parent/subtopic integrity.
9. entities: organizations, institutions, locations, journals, and recurring event/opportunity series; personal data only when necessary.
10. claim_verifications: fact reference, verification state, evidence, method, verifier, timestamp, rationale.
11. review_tasks: reason, priority, assignee, state, timestamps, decision, and notes.
12. duplicate_candidates and duplicate_decisions: candidate pairs, matching signals, decision, reviewer/rule version, merge/split history, and reversibility reference.
13. analysis_results: provider/model/version, prompt/schema version, generated summary, classification suggestions, separate scores, rationale, and evidence references.
14. reports and report_items: report type, coverage window/timezone, version, generated/published state, ordered item membership, correction linkage.
15. delivery_destinations, delivery_jobs, and delivery_attempts: authorized destination, opt-in/status, idempotency key, report/item reference, attempt state, external message ID, retry metadata, timestamps.
16. audit_events: actor/action/object, before/after references, timestamp, correlation ID, and reason.

## Taxonomy relationships and evolution
The authoritative definitions are maintained in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). The taxonomy is controlled data, not a set of free-text labels embedded in application code. Each record has one primary item type; an opportunity may have one applicable subtype; topic domains are multi-label; subtopics are linked to valid parent domains. Assessment dimensions and operational statuses are stored separately from taxonomy nodes.

Taxonomy entries use stable identifiers that do not change when display labels are translated or edited. Retain the taxonomy version used for each assignment. A rename may preserve an identifier when meaning is unchanged; a semantic change, split, merge, or retirement requires a documented migration decision. Do not hard-delete nodes referenced by historical records. Use active/deprecated/retired lifecycle handling and explicit replacement mappings, preserving historical assignments and audit events.

## Independent status dimensions
Do not use one overloaded status field:
- Source operational status: proposed, testing, active, degraded, paused, retired.
- Observation processing status: captured, parsed, normalized, rejected, failed.
- Claim verification: unverified, machine_checked, corroborated, human_verified, conflicted, rejected.
- Human review: not_required, pending, approved, rejected, returned_for_changes.
- Item lifecycle: active, expired, withdrawn, superseded, archived.
- Delivery state: queued, sending, sent, retrying, failed, cancelled.

Source reliability, extraction confidence, claim verification, review state, and lifecycle state are separately represented.

## Time and provenance
Store timestamps as timezone-aware PostgreSQL timestamptz values in UTC; retain source date text and explicit timezone where supplied. Keep publication time, source update time, deadline, event start/end, first-seen, last-seen, and retrieval time distinct. Unknown timezone remains unknown. Every material fact should point to supporting observation(s), with conflicting values retained until resolved.

## Constraints and indexing
Use primary/foreign keys, unique constraints for stable external identifiers where available, and a unique idempotency key per destination/action. Index canonical URLs, source IDs, item type, lifecycle/review/verification states, dates, taxonomy joins, and full-text search fields. Define deletion behavior explicitly; preserve evidence and audit history. Use transactions for merges and publication.

## Schema evolution and retention
Manage schema changes through reviewed, versioned migrations. Avoid destructive migrations without backup, compatibility plan, and rollback strategy. Define retention separately for raw captures, observations, canonical items, reports, delivery metadata, and audit records. Minimize personal data and restrict reviewer-only fields.

The source registry architecture is specified in [docs/20_SOURCE_REGISTRY_ARCHITECTURE.md](20_SOURCE_REGISTRY_ARCHITECTURE.md). The physical implementation baseline is specified in [docs/19_POSTGRESQL_SCHEMA_DESIGN.md](19_POSTGRESQL_SCHEMA_DESIGN.md). Migrations currently implement the core source/item/taxonomy foundation, typed facts and claim verification, duplicate review/merge history, and independent analysis assessment dimensions. Additional entities in this logical model remain planned until their migrations and tests are committed.


## Source lifecycle and execution state
The source-management control plane includes endpoint-scoped governance reviews, immutable representative endpoint tests tied to a configuration revision, endpoint due-time scheduling metadata, and source-run idempotency/worker leases. The lifecycle and collection operations contract is defined in [docs/21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md](21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md).
