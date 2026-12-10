# Classification and Scoring Framework

## Three distinct classification layers
1. Item type: what the record is.
2. Topic taxonomy: what the record concerns; multiple topics may apply.
3. Assessment dimensions: how relevant, credible, significant, and time-sensitive it is.

Do not use a topic as an item type or an assessment score as a category.

## Item types
opportunity, research, publication, conference, event, announcement, initiative, policy, report, news_development.

Opportunity subtypes include scholarship, grant, fellowship, research position, internship, training, award, call for papers, funding call, and professional program.

## Topic domains
climate; mitigation; adaptation; sustainability; biodiversity; ecosystems; conservation; pollution; waste; environmental health; One Health; environmental microbiology; water; energy; food systems; governance; education and capacity building. Taxonomy expands only through governed, versioned changes.

## Classification rules
Use stable controlled identifiers. Store assigned labels, evidence, taxonomy version, origin (rule/model/human), confidence where applicable, and human override history. Multiple topics are allowed. Unclear cases remain explicitly unclassified or needs_review. AI suggestions do not constitute final verification.

## Separate assessment dimensions (0–100 where measurable)
- Relevance: fit to SAM scope, intended audiences, geographic coverage, and practical usefulness.
- Source confidence: quality and authority of evidence supporting the record; distinct from a source's static authority tier.
- Importance: likely environmental, scientific, institutional, or opportunity significance, based on evidence.
- Urgency: time sensitivity, such as a verified closing deadline or imminent event.

These dimensions remain separate in storage, APIs, and reporting. No weighted aggregate score, universal ranking number, or fixed numeric priority threshold is approved at this stage.

## Separate opportunity-completeness indicator
Track eligibility-information completeness independently from relevance and importance. Suggested components: target audience known, nationality/geography restrictions known, academic/professional requirements known, funding/benefit details known, deadline known, and official application route available. Use complete, partial, insufficient, or unknown. Missing information must be visible; it must not automatically be treated as ineligibility.

## Evidence and missing data
Each dimension stores value or unknown, rationale, evidence references, method, assessment version, and timestamp. Missing values are not silently converted to zero. A missing deadline does not imply low relevance; an uncertain deadline must not create artificial urgency. Monitor bias toward English-language and highly indexed sources.

## Editorial priority
Initial editorial preference is opportunities and research, with exceptional urgency or importance allowed to elevate other developments. This is a configurable editorial rule, not a mathematical aggregate. Reports show concise reasons for ordering and must not imply scores are objective scientific measurements.

## Calibration and governance
Begin with explainable rules and reviewer judgments. Build a labeled evaluation set across item types, languages, and regions. Evaluate consistency, ranking usefulness, calibration, and bias before setting thresholds or considering any combined score. Changes require versioning and documented approval.
