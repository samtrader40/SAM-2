# Software Requirements Specification

**Status:** Proposed baseline aligned with approved project scope. Implementation must wait until requirements and architecture are approved.

## Approved scope requirements
1. Geographic coverage is global, with priority attention to the Middle East and North Africa; other regions are not excluded.
2. Collection supports Arabic and English source content.
3. Reports are Arabic-first and retain original titles, organization names, official terminology, dates, and source links.
4. Editorial ordering prioritizes opportunities and research, followed by significant environmental and scientific developments; this is not an exclusion rule.
5. Official and primary sources are preferred for authoritative facts. Credible secondary sources may be used for discovery and corroboration, but must not displace an available primary source for consequential facts.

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
6. Source registry: store identity, domain, type, language, topics, geography, access method, authority tier, status, terms/robots review, and review date.
7. Collection: scheduled/manual runs with rate limits, retries, checkpoints, and run logs.
8. Extraction: capture title, description, canonical URL, publisher, relevant dates, location, eligibility, deadlines, and metadata when available.
9. Normalization: normalize text, dates, time zones, URLs, and controlled vocabularies while retaining original values.
10. Validation: flag missing, conflicting, stale, or implausible data.
11. Deduplication: identify exact/probable duplicates and preserve evidence in canonical records.
12. Classification: assign exactly one primary item type, an opportunity subtype when applicable, and one or more approved topic domains/subtopics with taxonomy version, provenance, and confidence where applicable. Use the controlled taxonomy in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md); AI suggestions do not create or approve taxonomy entries.
13. Analysis: produce evidence-grounded summaries, relevance rationale, scores, and highlights.
14. Review: queue uncertain, conflicting, high-impact, or policy-sensitive records.
15. Reporting: daily/periodic digests, category digests, and priority alerts.
16. Telegram: publish approved reports, support configured commands, prevent duplicate delivery, and log status.
17. Archive/API: authorized search, filtering, item detail, source evidence, and report history.
18. Audit/monitoring: record runs, changes, review decisions, errors, and delivery attempts.
19. Global opportunity discovery: support continuous discovery across all countries, universities, government bodies, funders, research institutions, event organizers, publishers, and other eligible providers without default geographic or provider exclusions.
20. Primary-source verification: do not deliver an opportunity as verified until its issuing/organizing provider, current cycle, eligibility, funding/costs, dates/status, and official application or registration route have been checked against authoritative evidence.
21. Opportunity coverage: include funded and unfunded, free and paid, open and officially announced upcoming opportunities; display fees and applicant-borne costs clearly and retain unknown values as unknown.
22. Opportunity lifecycle: keep discovered, verification, upcoming/open/closing/closed/withdrawn/on-hold, review, and delivery states distinct.
23. Opportunity deduplication: maintain one canonical record per opportunity per cycle, attach multiple discovery/source observations, suppress duplicate new-item deliveries, and issue a single update for material changes.
24. Global source expansion: allow the source registry to grow continuously while preserving source-specific governance and endpoint activation gates.

Global opportunity requirements are specified in [28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md](28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md). The document is the domain-specific reference for the six opportunity families, official-source verification, cost disclosure, lifecycle, and cycle-aware deduplication.

## Classification requirements
- Item type, opportunity subtype, topic domain, subtopic, assessment dimensions, and operational statuses must be represented as distinct concepts.
- Every record has exactly one primary item type. Opportunity subtype is applicable only to opportunity records.
- Multiple topic domains may be assigned when supported by the record; subtopics must reference valid parent domains.
- Taxonomy entries use stable identifiers and versioned definitions. Assignments retain the taxonomy version used.
- Taxonomy changes must be governed and must not silently rewrite historical classifications. Merges, deprecations, and removals require a migration or replacement-mapping plan where existing records are affected.
- Uncertain classifications remain explicitly unclassified or require review; missing classification must not be fabricated.

## Non-functional requirements
Reliability through recoverable, idempotent jobs; security through secret isolation and least privilege; performance through bounded concurrency and pagination; maintainability through modular adapters and versioned schemas; observability through structured logs and health metrics; usability through mobile-readable reports and Arabic RTL support; portability through documented deployment.

## Data quality
Every published item needs a stable ID, at least one source URL, collection time, item type, lifecycle state, and clear distinction between source facts and generated interpretation. Each material fact must be traceable to supporting observations. Source reliability, extraction confidence, claim verification, review state, and lifecycle state remain separate. Deadline-bearing opportunities require a timezone or a visible unknown-timezone warning.

## Constraints
Prefer official public pages, feeds, and documented APIs. Respect terms, robots directives, rate limits, copyright, and privacy obligations. Paid dependencies require documented alternatives and cost review. Each requirement must map to a component and testable acceptance criterion; unresolved decisions remain OPEN.
