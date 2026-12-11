# Reporting and Intelligence Brief System

## Purpose
Convert verified canonical records into concise, readable, actionable intelligence products without losing provenance or uncertainty.

## Report types
Daily Intelligence Brief; Weekly Intelligence Summary; Monthly Trends Report; Priority Alert; Opportunities Digest; Research and Publications Digest; Conferences and Events Digest; Source Health and Data Quality Report.

## Daily brief structure
1. Report date and coverage window with timezone.
2. Priority items requiring timely attention.
3. Opportunities: type, provider, eligibility/location, deadline, verified benefit, official link.
4. Research/publications: title, institution/journal, date, concise finding, limitations.
5. Significant environmental developments, policies, and initiatives.
6. Upcoming events and deadlines.
7. Source and verification note.

## Classification display
Use the item type and topic labels from the controlled, versioned taxonomy in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). Display concise, human-readable labels rather than internal identifiers in reader-facing reports. Show a relevant subtype for opportunities and relevant subtopics when they add useful precision; avoid listing every assigned topic when it adds no value. Do not present assessment dimensions or operational statuses as content categories.

## Editorial rules
Use clear Modern Standard Arabic. Preserve official English titles and organization names where useful. Keep summaries concise and neutral. Distinguish announcement date from deadline and event date. Use unambiguous dates and timezone where relevant. Do not imply endorsement or guaranteed eligibility.

## Inclusion and ordering
Only records passing the publication gate are included. Apply the approved taxonomy, relevance, source confidence, importance, urgency, freshness, and duplicate suppression. Keep the four score dimensions separately interpretable; do not collapse them into a single unexplained ranking number. Initial editorial ordering may prioritize opportunities and research, while exceptional urgency or importance can elevate another category. Do not fill reports with low-value items to meet a quota. If no qualifying item exists, say so.

## Corrections and traceability
Each report item links to a canonical record and evidence. Corrections create a new report version or correction notice; delivered content remains auditable. Record report version, item IDs, generation time, publication status, and taxonomy version used for classification.

## Quality checks
Before publication, check date window, expired opportunities, duplicate membership, links, unsupported claims, Arabic rendering, message length, and Telegram formatting.