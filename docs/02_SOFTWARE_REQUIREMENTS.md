# Software Requirements Specification

**Status:** Proposed baseline. Implementation must wait until requirements and architecture are approved.

## Roles
- Administrator: manages configuration, sources, schedules, access, and health.
- Reviewer: resolves uncertain records, edits classifications/summaries, and approves or rejects publication.
- Reader: receives reports and searches published records through authorized interfaces.

## Functional requirements
1. PostgreSQL is the authoritative relational database, with versioned migrations, foreign-key integrity, and transactional updates.
2. Registered sources, source observations, and canonical items are distinct entities; one canonical item can be supported by multiple observations.
3. Material facts retain claim-level provenance and change history.
4. Relevance, source confidence, importance, and urgency are stored as separate assessment dimensions; no aggregate score is required.
5. Telegram uses mixed publication: eligible low-risk records may publish automatically after deterministic gates; uncertain, conflicting, high-impact, or flagged records require human review.


1. Source registry: store identity, domain, type, language, topics, geography, access method, authority tier, status, terms/robots review, and review date.
2. Collection: scheduled/manual runs with rate limits, retries, checkpoints, and run logs.
3. Extraction: capture title, description, canonical URL, publisher, relevant dates, location, eligibility, deadlines, and metadata when available.
4. Normalization: normalize text, dates, time zones, URLs, and controlled vocabularies while retaining original values.
5. Validation: flag missing, conflicting, stale, or implausible data.
6. Deduplication: identify exact/probable duplicates and preserve evidence in canonical records.
7. Classification: assign item type and topic labels with confidence.
8. Analysis: produce evidence-grounded summaries, relevance rationale, scores, and highlights.
9. Review: queue uncertain, conflicting, high-impact, or policy-sensitive records.
10. Reporting: daily/periodic digests, category digests, and priority alerts.
11. Telegram: publish approved reports, support configured commands, prevent duplicate delivery, and log status.
12. Archive/API: authorized search, filtering, item detail, source evidence, and report history.
13. Audit/monitoring: record runs, changes, review decisions, errors, and delivery attempts.

## Non-functional requirements
Reliability through recoverable, idempotent jobs; security through secret isolation and least privilege; performance through bounded concurrency and pagination; maintainability through modular adapters and versioned schemas; observability through structured logs and health metrics; usability through mobile-readable reports and Arabic RTL support; portability through documented deployment.

## Data quality
Every published item needs a stable ID, source URL, collection time, item type, lifecycle state, and clear distinction between source facts and generated interpretation. Each material fact must be traceable to supporting observations. Source reliability, extraction confidence, claim verification, review state, and lifecycle state remain separate.

Every published item needs a stable ID, at least one source URL, collection time, item type, status, and clear distinction between source facts and generated interpretation. Deadline-bearing opportunities require a timezone or visible unknown-timezone warning.

## Constraints
Prefer official public pages, feeds, and documented APIs. Respect terms, robots directives, rate limits, copyright, and privacy obligations. Paid dependencies require documented alternatives and cost review. Each requirement must map to a component and testable acceptance criterion; unresolved decisions remain OPEN.
