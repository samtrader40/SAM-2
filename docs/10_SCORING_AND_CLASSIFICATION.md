# Classification and Scoring Framework

**Status:** Implementation guidance aligned with the unified taxonomy  
**Authoritative taxonomy:** [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md)

## 1. Classification model

SAM-2 separates three classification layers from an independent assessment layer:

1. **Item type:** what the record is.
2. **Opportunity subtype:** what kind of opportunity it is, when the item type is `opportunity`.
3. **Topic taxonomy:** what subject area or areas the record concerns.
4. **Assessment dimensions:** how relevant, credible, significant, and time-sensitive it is.

Do not use a topic as an item type, an opportunity subtype as a primary item type, or an assessment value as a category.

The authoritative definitions, identifiers, domain list, subtopics, and governance rules are maintained in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). This document defines assessment and operational implementation guidance; it must not maintain a competing taxonomy list.

## 2. Assignment rules

- Assign exactly one primary item type to each canonical item.
- Assign an opportunity subtype only when the primary item type is `opportunity`.
- Assign one or more topic domains when supported by the record's actual subject.
- Assign subtopics only from the approved taxonomy and with valid parent-domain relationships.
- Store stable identifiers, taxonomy version, assignment origin (rule/model/human), confidence where applicable, rationale/evidence, and human override history.
- Unclear cases remain explicitly unclassified or `needs_review`; do not force a best-guess label.
- AI suggestions do not constitute final verification and cannot create or modify taxonomy definitions.
- Taxonomy changes are governed, versioned, and migrated without silently rewriting historical assignments.

## 3. Separate assessment dimensions (0–100 where measurable)

- **Relevance:** fit to SAM-2 scope, intended audiences, geographic coverage, and practical usefulness.
- **Source confidence:** quality and authority of evidence supporting the record; distinct from a source's static authority tier.
- **Importance:** likely environmental, scientific, institutional, or opportunity significance, based on evidence.
- **Urgency:** time sensitivity, such as a verified closing deadline or imminent event.

These dimensions remain separate in storage, APIs, and reporting. No weighted aggregate score, universal ranking number, or fixed numeric priority threshold is approved.

Each dimension stores its value or unknown state, rationale, evidence references, method, assessment version, and timestamp. Missing values are not silently converted to zero. A missing deadline does not imply low relevance; an uncertain deadline must not create artificial urgency.

## 4. Separate opportunity-completeness indicator

Track eligibility-information completeness independently from relevance and importance.

Suggested components:
- Target audience known.
- Nationality/geography restrictions known.
- Academic/professional requirements known.
- Funding/benefit details known.
- Deadline known.
- Official application route available.

Use `complete`, `partial`, `insufficient`, or `unknown`. Missing information must be visible; it must not automatically be treated as ineligibility.

## 5. Editorial priority

Initial editorial preference is opportunities and research, with exceptional urgency or importance allowed to elevate other developments. This is a configurable editorial rule, not a mathematical aggregate. Reports show concise reasons for ordering and must not imply scores are objective scientific measurements.

## 6. Calibration and governance

Begin with explainable rules and reviewer judgments. Build a labeled evaluation set across item types, languages, and regions. Evaluate consistency, ranking usefulness, calibration, and bias before setting thresholds or considering any combined score. Changes to assessment methodology require versioning and documented approval.

Monitor bias toward English-language and highly indexed sources.
