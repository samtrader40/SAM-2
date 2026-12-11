# Data Validation and Verification Policy

## Principles
Validation checks structure and plausibility; verification checks whether claims are supported by credible evidence. They are not interchangeable. AI confidence is never a substitute for evidence.

## Validation layers
- Schema: required types, lengths, enumerations, and stable IDs.
- URL: valid scheme, canonicalization, redirects, and domain consistency.
- Dates: parseability, date-type distinction, timezone, and chronology.
- Completeness: mandatory fields by item type.
- Consistency: compare deadlines, locations, organization names, and dates across evidence.
- Freshness: detect expired opportunities and stale pages.
- Provenance: every factual claim presented as verified links to supporting evidence.

## Independent status dimensions
Do not combine these into one status or confidence value:
- Source reliability: authority and operational quality of a registered source.
- Extraction confidence: whether the parser/model captured source content correctly.
- Claim verification: whether a specific claim is supported by evidence.
- Review state: whether human review is required, pending, completed, or rejected.
- Item lifecycle: active, expired, withdrawn, superseded, or archived.

Suggested claim-verification states: unverified, machine_checked, corroborated, human_verified, conflicted, rejected. Suggested review states: not_required, pending, approved, rejected, returned_for_changes. Every transition records actor, timestamp, reason, and evidence.

## Taxonomy validation
Validate classification against the active, versioned taxonomy in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md):
- The primary item type must be one active approved item type.
- An opportunity subtype is allowed only when the item type is `opportunity`, and must be an active approved subtype.
- Topic assignments may contain multiple active topic domains when supported by the record's content.
- Every assigned subtopic must exist, be active, and reference a valid parent domain that is also assigned.
- Unknown, deprecated, or mismatched identifiers must be rejected or routed for review; do not silently map them to a superficially similar category.
- Store taxonomy version, assignment origin, confidence where available, and override history with each classification decision.
- Taxonomy changes must be checked for affected assignments and migrated through an explicit, auditable mapping where needed.

## Evidence policy
For opportunities, prioritize official call/provider pages; for research, the paper, journal, repository, or institution; for policy, official legal/institutional text. Independent sources may corroborate but do not override primary evidence without a documented reason.

## Confidence
Store source reliability, extraction confidence, and claim verification separately. High extraction confidence can coexist with low factual confidence. Unknown and conflicting information must remain explicit. Never invent eligibility, funding, deadlines, locations, or organizers.

## Human review triggers
Conflicting deadlines/eligibility; unclear source authority; high-impact policy or health claims; uncertain duplicate merges; consequential alerts; suspected misinformation; low-confidence extraction.

## Publication gate
Automatic publication is permitted only when item-specific mandatory fields, traceable primary evidence or a documented approved exception, freshness, and duplicate checks pass; extraction is sufficiently reliable; no material conflict exists; and the record is not high-impact or otherwise flagged for review. The gate is deterministic and auditable. Any failed or uncertain mandatory condition routes the record to review or holds it.

## Corrections
Preserve old/new values, evidence, editor, and timestamp. Material source changes or withdrawals require status updates and correction notices where appropriate.
