# Source Registry Architecture and Governance

**Document ID:** SRC-001  
**Status:** Approved design baseline — documentation phase  
**Version:** 1.0

## 1. Architectural decisions

SAM uses a normalized relational source-management model. A publisher, institution, or monitored origin is a source. Each independently monitored feed, API route, dataset, sitemap, or page target is a source endpoint. Collection executions are source runs; captured evidence is stored as source observations.

The model separates four concerns:
1. Source identity (sources): publisher identity, authority, languages, geography, discovery-topic hints, ownership, and lifecycle.
2. Collection endpoints (source_endpoints): independently configured targets, methods, cadence, limits, adapter/parser configuration, and enablement.
3. Governance history (source_reviews): append-only evidence of terms, robots, privacy, copyright, and access-policy reviews.
4. Operational history (source_runs): execution outcomes, counters, checkpoints, and safe errors. Health is derived from run history and endpoint state, not duplicated as a manually maintained reliability score.

A source has many endpoints and reviews. An endpoint belongs to one source and has many runs. An observation belongs to one source and may reference only a run from that same source.

## 2. Why endpoints are first-class records

Do not store endpoint configuration as a JSON array on sources. A relational endpoint table enables independent scheduling, pausing, retiring, testing, rate limiting, adapter selection, parser versioning, and failure isolation. A broken HTML page must not disable a healthy RSS feed from the same publisher.

Use typed columns for fields used in querying, constraints, scheduling, or operations. A bounded JSONB object is permitted only for adapter-specific non-secret options. Credentials and tokens must never be stored in these tables; use secret references only.

## 3. Source identity

A source represents a stable publisher or monitored origin, not an individual URL. It carries:
- Stable unique source key, display name, and normalized canonical domain.
- Source class and authority tier (A primary, B recognized institutional, C discovery).
- Supported language and geography codes.
- Discovery topic hints, explicitly separate from record taxonomy.
- Ownership/contact label and operational notes.
- Lifecycle: proposed, testing, active, degraded, paused, retired.
- Created/updated timestamps and review scheduling metadata.

Do not impose uniqueness on canonical domain: multiple distinct publishers or departments may legitimately share a host. Normalize domains in application validation.

## 4. Endpoint model

Each endpoint has:
- Stable endpoint key unique within its source; display name and endpoint type (api, rss, atom, dataset, sitemap, web_page, other).
- Absolute endpoint URL and access method (public_api, rss_atom, download, static_html, browser_rendered, manual).
- Adapter key and optional parser key/version.
- Independent lifecycle (proposed, testing, active, degraded, paused, retired) and enabled flag.
- Polling interval, priority, per-endpoint requests-per-minute, timeout, response-size and pagination limits.
- Conditional-fetch metadata (ETag and Last-Modified) and opaque checkpoint state, updated by the run manager.
- Bounded adapter-specific JSONB options validated by the adapter schema.
- Optional secret reference identifier only; never secret material.

The endpoint URL need not share the canonical source domain. Validate allowed schemes and reject unsafe targets at the application/network boundary, including loopback, link-local, private, metadata-service, and disallowed redirect destinations. Revalidate redirects and DNS resolutions to mitigate SSRF and rebinding. Never fetch arbitrary URLs extracted from page content without the same policy.

## 5. Governance and activation gates

Governance is recorded as review events, not overwritten status fields alone. Each review records review type (terms, robots, privacy, copyright, access_policy), outcome (approved, restricted, rejected, unknown), reviewed timestamp, reviewer/actor, evidence URL/reference, notes, and optional next-review date.

A source or endpoint must not become operationally active unless:
- A source identity and accountable owner are recorded.
- At least one endpoint is configured and passes a representative test.
- Access is permitted; applicable terms, robots, privacy, and copyright considerations are reviewed.
- Rate, timeout, response-size, and concurrency limits are defined or inherit explicit safe defaults.
- Adapter/parser support and failure handling are documented.
- No authentication, paywall, CAPTCHA, access control, or technical restriction is bypassed.

Restricted or rejected outcomes block activation. Unknown or missing reviews require resolution; absence of a robots directive is not blanket permission to ignore other access rules.

## 6. Scheduling, limits, and health

Scheduling is endpoint-based. Source-level defaults may be applied by the scheduler, but effective endpoint settings must be recorded in each run's operational context. Apply per-host global rate limits in addition to endpoint limits.

Use bounded retries with backoff for transient failures only. Respect Retry-After. Distinguish blocked, forbidden, rate-limited, transient, permanent, schema-changed, malformed, and content-empty outcomes. Persist safe error summaries; do not persist secrets, sensitive headers, or unnecessary response bodies.

Health is computed from recent run outcomes, freshness expectations, failure streaks, and endpoint state. Do not equate authority tier with technical reliability or factual correctness. A Tier A source can be unavailable; a technically reliable Tier C source remains discovery-only.

## 7. Provenance and immutability

Each source run references one source and, where endpoint-driven, one endpoint from that source. Each observation references the same source and may reference only a run from that source. Preserve captured observations as immutable evidence. Endpoint configuration changes must not rewrite historical run context: snapshot effective adapter/parser/config versions and relevant limits in each run.

Do not deduplicate different endpoints merely because their URLs share a domain. Content fingerprints and canonical item matching operate at observation/item layers.

## 8. Lifecycle and change management

- proposed → testing → active is the normal onboarding path.
- degraded indicates operational trouble and may trigger reduced scheduling or review.
- paused is reversible and prevents new scheduled runs.
- retired prevents new collection while preserving all history.
- Endpoint lifecycle is independent from source lifecycle. A source can remain active while one endpoint is paused or retired.
- Changes to URLs, access method, adapter/parser, cadence, or limits are auditable configuration changes.
- Periodically review source authority and policy evidence based on risk and source change rate.

## 9. Security, privacy, and retention

Use least-privilege database roles. Registry administrators manage configuration; workers read approved endpoints and write runs/observations; ordinary runtime roles must not delete governance or evidence history. Store no credentials in registry rows, logs, checkpoints, or JSONB options. Minimize personal data and retain only necessary excerpts, metadata, and permitted evidence references.

## 10. Implementation boundary

This design establishes the data model and governance rules. It does not yet implement a live scheduler, adapters, source-management UI, automatic discovery, or production source onboarding. Those are later stages and must consume only active, policy-cleared endpoints. The first implementation provides schema constraints, migration tests, and auditability without introducing microservices, queues, or paid dependencies.


## Lifecycle and collection operations

The authoritative lifecycle, governance-scope, endpoint-test, scheduling, run-state, idempotency, retry, and recovery contract is defined in [docs/21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md](21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md). The database and service implementation must conform to that contract.
