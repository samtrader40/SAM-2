# Official Evidence & Opportunity Enrichment

## Purpose and boundary
This layer attaches immutable evidence to individual opportunity facts and creates versioned verification snapshots. It runs after candidate intake. It does not discover or fetch sources, activate endpoints, change source governance, score relevance, approve human review, or publish Telegram messages. Tests use synthetic fixtures only.

## Architecture review
The existing item_facts and fact_evidence model preserves fact history and source-observation provenance, but current opportunity intake associates each observation with every normalized fact. That is insufficient for strict field-level verification. Migration 0019 adds a dedicated field-scoped evidence ledger and immutable assessment snapshots while leaving intake unchanged.

Authority is an explicit reviewed assertion: official_primary, supporting_only, discovery_only, or unknown. The system never infers authority from a URL, domain, organization name, or the presence of a primary label alone. An official-primary assertion stores reviewer identity, review time, rationale, observation timestamp, exact opportunity cycle, and a quote or locator. Migration 0020 enforces these fields at the database boundary. A field is verified only when cycle-matched official-primary evidence explicitly supports that exact field and value.

## Field-level rules
- Required facts include issuer, host institution, cycle, nationality and degree eligibility, opening/deadline/timezone, application route, and all eight funding components.
- Evidence is attached to one fact_key; it cannot verify a different field.
- Discovery and supporting evidence may inform review but cannot independently verify.
- A missing or ambiguous cycle cannot verify a current-cycle fact. Evidence for another cycle is review-required, never silently reused.
- Expired evidence is stale. Unknown remains unknown; no inference or marketing-label shortcut is permitted.
- Conflicting official-primary values or an explicit official contradiction produce conflicted and require human resolution.
- Overall verified requires every required field to be verified. This automated assessment is not human approval or publication authorization.

## Audit and idempotency
Evidence rows and assessment snapshots are append-only. Official-primary authority cannot be persisted without reviewer-attributed attestation metadata; the persistence API rejects missing reviewer identity, rationale, quote/locator, timestamp, or cycle. Reassessment creates a new snapshot linked through supersedes_assessment_id; historical evidence is never overwritten. Evidence insertion is idempotent for item, field, observation, and relation. Quotes and locators retain evidence context; source observations remain the captured source-of-record.

## API
sam_runtime.opportunity_evidence.assess_opportunity_evidence accepts already captured evidence mappings and returns per-field statuses (verified, unknown, review_required, conflicted, stale) and an overall status. It performs no network or database access. Authority must be supplied explicitly by a trusted review workflow.

Each persisted assessment is linked to a human-review task in the same transaction. The queue is implemented in [Opportunity Human Review Workflow](37_OPPORTUNITY_HUMAN_REVIEW_WORKFLOW.md); automated status remains distinct from reviewer decision status.\n\n## Acceptance boundary
Fixture-only. No live source retrieval, source activation, scheduled production enrichment, Telegram, public delivery, or human verification is enabled. CI must pass on Python 3.11/3.12 and PostgreSQL 16 before acceptance.
