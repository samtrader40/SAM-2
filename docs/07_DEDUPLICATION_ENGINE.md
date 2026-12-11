# Deduplication and Entity Resolution

## Objective
Represent one real-world opportunity, publication, event, policy, or development as one canonical item while retaining source references and matching history.

## Duplicate classes
Exact duplicate: same canonical URL or stable identifier. Near duplicate: same item with minor URL/title/text changes. Syndicated copy: same announcement reproduced elsewhere. Related but distinct: annual calls, separate event editions, updates, or different opportunities from one provider; do not merge solely because titles resemble each other.

## Matching signals
Canonical URL, provider/organizer, external ID, normalized title, dates/deadline, location, approved topic-domain and subtopic assignments, description similarity, and source relationships. Topic similarity is supporting evidence only; records must not be merged merely because they share a taxonomy label. Taxonomy assignments must use the controlled, versioned framework in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). Apply deterministic rules first. Similarity models may propose candidates but must not silently merge ambiguous records.

## Workflow
Normalize URLs, titles, entities, and dates; check exact identifiers; retrieve candidate matches; compute explainable signals; apply thresholds calibrated on labeled examples; auto-link only high-certainty duplicates; route borderline cases to review; preserve all source links; record merge/split decisions and allow audited reversal.

## Canonical record and evidence model
A canonical item represents the real-world opportunity, publication, event, policy, initiative, report, or development. A source observation is an immutable capture/extraction from a registered source at a particular time. One canonical item may link to many observations through an association record that records evidence role and linkage history. Source observations are never deleted as a side effect of merging.

Keep source, observation, and canonical item identities distinct. A changed deadline or eligibility value creates a new fact/version with provenance; do not overwrite prior evidence. Preserve conflicting values until resolved.

## Taxonomy interaction
Taxonomy similarity may contribute to duplicate-candidate ranking but is never sufficient by itself to establish identity. Taxonomy changes (rename, merge, split, deprecation, or retirement) must not trigger automatic canonical-item merges or splits. Preserve each item's taxonomy version and assignment history independently of duplicate-resolution history.

## Updates and recurrence
A changed deadline or material update may update the same item with version history. A new annual edition, cohort, or event occurrence is a new item linked to a series/entity. Expired items remain archived.

## Quality
Measure precision/recall on reviewed examples, false-merge rate, missed-duplicate rate, review volume, and reversal rate. Favor precision where false merges could hide distinct opportunities.

**Non-negotiable:** Deduplication consolidates representation; it never deletes source evidence.