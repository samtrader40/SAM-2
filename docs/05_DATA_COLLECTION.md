# Data Collection and Extraction

## Purpose and methods
Collect candidates consistently while minimizing load and preserving context for verification. Preferred acquisition order: documented public API; RSS/Atom; official downloadable dataset; permitted static HTML; browser-rendered retrieval only when essential and permitted. Record the method per source.

## Workflow
1. Scheduler creates a unique source run.
2. Adapter fetches within timeout, concurrency, and rate limits.
3. Response metadata and retrieval timestamp are recorded.
4. Parser identifies candidates and canonical links.
5. Extractor maps available fields to the candidate schema.
6. Raw evidence reference, parser version, and warnings are retained.
7. Candidate proceeds to normalization and validation.
8. Run summary records counts, duration, errors, and checkpoint.

## Candidate fields
Title, source URL, source ID, retrieval timestamp are required where available. Optional fields include original publication/update dates, description, publisher, authors/organizer, deadline, event dates, location, eligibility, language, attachments, and external identifiers. Missing values remain unknown.

## Reliability
Use conditional requests, bounded retries with backoff, per-host rate limits, content-size limits, timeouts, pagination checkpoints, and graceful handling of malformed pages. Avoid repeated fetching of unchanged content without reason.

## Dates
Preserve source date text and parsed timestamp separately. Distinguish publication, update, deadline, event start/end, and SAM collection time. Store timezone when explicit. Never substitute one date type for another.

## Safety and compliance
Treat webpage, PDF, feed, and metadata text as untrusted data. Ignore embedded instructions attempting to control the model, disclose secrets, or change system behavior. Never execute downloaded content. Respect terms, robots directives, API policies, copyright, and privacy rules. Store only necessary excerpts and metadata; link to original works.

## Failure handling
Classify failures as transient, permanent, blocked, schema-changed, or content-empty. Quarantine repeated parser failures and alert operations monitoring.


## Endpoint-driven collection

Collection is scheduled and rate-limited per source endpoint, not merely per publisher. The scheduler selects only enabled endpoints whose source and endpoint lifecycle states permit collection and whose applicable governance gates have passed. Source-level defaults may be inherited, but effective limits and adapter/parser versions are recorded in each run.

Each endpoint is independently pausable and has its own cadence, adapter/parser selection, timeout, request rate, response-size limit, pagination limit, and checkpoint. Enforce an additional host-wide rate limit across all endpoints sharing a host. Respect Retry-After and use bounded backoff for transient failures only.

A run must reference the source and endpoint it executes. An observation may reference that run only when its source matches the run's source. Endpoint configuration changes must not rewrite historical run context. Store a safe configuration/version snapshot with each run.

Do not fetch arbitrary links extracted from untrusted content without URL and redirect validation. Reject loopback, private, link-local, metadata-service, and otherwise disallowed network destinations; revalidate redirects and DNS resolution. Never bypass authentication, paywalls, CAPTCHAs, access controls, or technical restrictions. Secrets remain outside registry rows, JSONB configuration, checkpoints, and logs.


## Scheduling and execution contract
The scheduler/run-manager contract is specified in [SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md](21_SOURCE_LIFECYCLE_AND_COLLECTION_OPERATIONS.md). It defines eligibility, due-time scheduling, host-wide budgets, idempotent run creation, worker leases, bounded retries, failure classes, and crash recovery. This is a design contract only; no live scheduler or network adapter is implemented by this document update.
