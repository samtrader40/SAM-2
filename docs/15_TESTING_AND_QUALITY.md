# Testing and Quality Assurance

## Goals
Prove records are traceable, correctly processed, non-duplicative, safely published, and recoverable. Test normal behavior and failure modes.

## Test layers
- Unit: parsers, normalizers, date handling, taxonomy, scoring, validation, matching, formatters.
- Integration: database transactions/migrations, source adapters, scheduler, Telegram adapter with mocks/test destinations.
- End-to-end: source fixture through canonical record, review, report, and delivery simulation.
- Regression: known pages, parser changes, date edge cases, duplicate examples, Arabic/English output.
- Security: secret scanning, access controls, prompt injection resilience, URL/SSRF protections, dependency checks.
- Operational: restart recovery, retries, rate limits, backup restore, idempotent jobs.

## Fixtures
Maintain sanitized, versioned fixtures for official calls, research, event pages, policies, Arabic/English sources, changed pages, malformed dates, and near-duplicates. Never include credentials or unnecessary personal data.

## Critical invariants
Every published item has evidence. Unknown fields are never fabricated. Re-running jobs creates neither duplicate canonical records nor duplicate deliveries. Merges preserve evidence and can be reversed. Conflicts trigger review. Expired/withdrawn records are not shown as active. One failed source does not stop unrelated sources. PostgreSQL migrations preserve referential integrity; transactional updates prevent partial merges or publication. Separate score dimensions remain independently stored and interpretable. Telegram automatic publication is impossible when any required gate fails.

Every published item has evidence. Unknown fields are never fabricated. Re-running jobs creates neither duplicate canonical records nor duplicate deliveries. Merges preserve evidence and can be reversed. Conflicts trigger review. Expired/withdrawn records are not shown as active. One failed source does not stop unrelated sources.

## Metrics
Extraction completeness and accuracy; date accuracy; verification error rate; duplicate precision/recall and false-merge rate; summary faithfulness; classification quality; report correctness; delivery success; mean recovery time.

## Release gates
Automated tests, lint/type checks, migration checks, dependency/security scan, secret scan, and manual acceptance review must pass. No release with critical defects or unreviewed schema changes.

## Environments
Separate development, test, and production credentials/data. Telegram tests use a private test bot/chat, never a public audience.
