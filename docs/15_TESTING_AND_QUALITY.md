# Testing and Quality Assurance

## Goals
Prove records are traceable, correctly processed, non-duplicative, safely published, and recoverable. Test normal behavior and failure modes.

## Test layers
- Unit: parsers, normalizers, date handling, taxonomy resolution, scoring, validation, matching, formatters.
- Integration: database transactions/migrations, source adapters, scheduler, Telegram adapter with mocks/test destinations.
- End-to-end: source fixture through canonical record, review, report, and delivery simulation.
- Regression: known pages, parser changes, date edge cases, duplicate examples, Arabic/English output, and taxonomy-version migrations.
- Security: secret scanning, access controls, prompt injection resilience, URL/SSRF protections, dependency checks.
- Operational: restart recovery, retries, rate limits, backup restore, idempotent jobs.

## Fixtures
Maintain sanitized, versioned fixtures for official calls, research, event pages, policies, Arabic/English sources, changed pages, malformed dates, near-duplicates, and taxonomy edge cases. Taxonomy test fixtures must reference the controlled definitions in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). Never include credentials or unnecessary personal data.

## Critical invariants
- Every published item has evidence; unknown fields are never fabricated.
- Re-running jobs creates neither duplicate canonical records nor duplicate deliveries.
- Merges preserve evidence and can be reversed; conflicts trigger review.
- Expired/withdrawn records are not shown as active.
- One failed source does not stop unrelated sources.
- PostgreSQL migrations preserve referential integrity; transactional updates prevent partial merges or publication.
- Separate score dimensions remain independently stored and interpretable.
- Telegram automatic publication is impossible when any required gate fails.
- Every canonical item has exactly one primary item type.
- Opportunity subtypes are rejected for non-opportunity records.
- Every assigned taxonomy node exists in the referenced taxonomy version and is valid for the record.
- Every subtopic has a valid parent domain, and the parent is assigned to the record.
- Unknown, retired, or mismatched taxonomy identifiers are rejected or routed for review rather than silently remapped.
- Taxonomy migrations preserve historical assignments and record explicit replacement mappings where required.
- AI classification cannot create, activate, or redefine taxonomy entries.

## Metrics
Extraction completeness and accuracy; date accuracy; verification error rate; duplicate precision/recall and false-merge rate; summary faithfulness; classification precision/recall and reviewer agreement; report correctness; delivery success; mean recovery time.

## Release gates
Automated tests, lint/type checks, migration checks, dependency/security scan, secret scan, and manual acceptance review must pass. No release with critical defects or unreviewed schema changes.

## Environments
Separate development, test, and production credentials/data. Telegram tests use a private test bot/chat, never a public audience.

## Source registry acceptance invariants

- A source may own multiple endpoints; endpoint keys are unique within a source, not globally.
- Multiple source identities may share a canonical host.
- Endpoint pause/retirement does not pause unrelated endpoints belonging to the same source.
- An endpoint cannot be activated without required governance approvals and a representative test.
- Restricted/rejected governance reviews block activation; unknown/missing reviews are not approvals.
- A run's endpoint must belong to the run's source; an observation's source must match the run source.
- Credentials never appear in source, endpoint, review, checkpoint, or safe error fields.
- Scheduler eligibility requires active source, active enabled endpoint, and cleared governance gates.
- Endpoint-specific limits and host-wide limits are both enforced by collection services.
- Unsafe URLs, redirects, private/loopback/link-local/metadata destinations, and DNS rebinding attempts are rejected by URL/network validation.
- Historical governance reviews, runs, and observations remain available after pause or retirement.


## Source lifecycle and scheduler acceptance invariants

- Invalid lifecycle transitions are rejected; retired source/endpoint identities cannot be reactivated.
- Paused source/endpoint records are ineligible for new scheduled work; endpoint pause does not affect sibling endpoints.
- Endpoint-specific governance overrides source-level reviews; missing, expired, unknown, restricted, or rejected effective reviews block collection.
- A successful endpoint test must match the current configuration revision; a configuration change invalidates earlier tests.
- Endpoint test and governance histories are append-only.
- Only active, enabled, due, tested, policy-cleared endpoints with supported adapters are eligible.
- Concurrent schedulers cannot claim the same endpoint schedule slot or create duplicate active runs for the same idempotency key.
- Workers must re-check eligibility immediately before network access.
- Run status transitions and lease recovery are deterministic; terminal runs cannot restart.
- Retries are bounded and limited to transient failures; blocked, forbidden, policy-held, and unsafe-target outcomes are not retried automatically.
- One failed endpoint does not stop unrelated endpoints.
- Run snapshots preserve the exact endpoint config revision, adapter/parser versions, and effective limits used.
- Lifecycle, governance, and operational state changes are auditable; evidence and historical runs survive pause/retirement.
- No database smoke test performs external network retrieval or activates a production source.
