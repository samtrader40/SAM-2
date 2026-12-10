# Roadmap and Acceptance Criteria

## Delivery phases
0. Governance and scope: approve scope, taxonomy, roles, source policy, and decision log.
1. Requirements and architecture: approve requirements, pipeline, data model, security boundaries, and technology choices.
2. Source foundation: implement registry, a small representative set of compliant sources, run tracking, and raw candidate capture.
3. Reliable processing: extraction, normalization, validation, provenance, and review queue.
4. Canonical intelligence: deduplication, taxonomy, scoring, AI summaries, and evaluation.
5. Reporting: templates, quality gates, archive records, and preview workflow.
6. Telegram: allowlisted access, scheduled briefs, search/detail commands, idempotent delivery, and operational controls.
7. Dashboard/API: authenticated search, filters, record details, review tools, and archive.
8. Production readiness: security review, failure tests, backups, monitoring, deployment, and runbooks.

Phases may overlap only when dependencies and acceptance evidence permit. Do not skip foundational gates for visible features.

## Accepted architecture baseline
- PostgreSQL is the authoritative relational database.
- Source, source observation, and canonical item are distinct entities with traceable evidence links.
- Material facts and updates retain provenance and history.
- Source reliability, extraction confidence, claim verification, review state, and lifecycle state are independent.
- Relevance, source confidence, importance, and urgency remain separate score dimensions; no aggregate score is assumed.
- Telegram uses mixed publication: deterministic auto-publication for eligible low-risk records and human approval for uncertain, conflicting, high-impact, or flagged records.

## Acceptance criteria
- Every active source is registered, reviewed, compliant, and monitored.
- PostgreSQL schema migrations, constraints, transactions, backups, and restore procedures are tested.
- A canonical item can link to multiple source observations without losing provenance or version history.
- Independent status dimensions and separate score dimensions are stored and displayed without conflation.
- Telegram publication gates are tested for both automatic and human-review paths.
- Every published item has canonical ID, source evidence, collection timestamp, type, status, and traceable dates.
- Original and normalized values are distinguishable.
- Unknown/conflicting facts remain explicit.
- Validation and publication gates are testable.
- Duplicate handling preserves evidence and supports reversal.
- Classification and scores carry version and rationale.
- AI summaries are evidence-grounded and evaluated.
- Uncertain/high-impact items reach human review.
- Reports use correct date windows, suppress duplicates, and link to sources.
- Telegram is access-controlled, idempotent, logged, and recoverable.
- Archive search and record history work.
- Secrets are absent from source control; backups restore successfully.
- CI, tests, monitoring, and runbooks pass release checks.

## Definition of done
A component is done only when requirements, design, implementation, tests, security implications, monitoring, documentation, and operational ownership are complete. A merged code change alone is insufficient.

## Governance
Maintain decisions for scope changes, source exceptions, paid dependencies, public access, scoring thresholds, retention, and publication rules. Update all affected specifications together.

## Initial non-goals
No broad scraping before source governance; no fully autonomous publication of ambiguous/high-impact claims; no paid dependency without approval; no microservices or advanced infrastructure without measured need; no mixing with unrelated projects or datasets.
