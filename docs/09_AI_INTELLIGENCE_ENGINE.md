# AI Intelligence Engine

## Purpose
AI assists with unstructured extraction, Arabic summarization, translation, classification suggestions, entity normalization, and evidence-grounded analysis. Deterministic software remains responsible for validation, permissions, state transitions, deduplication gates, and delivery idempotency.

## Allowed tasks
Extract candidate fields with evidence references; summarize faithfully in Arabic; preserve original titles and proper names; suggest categories and geographic/audience relevance; identify missing fields and contradictions; draft report entries with source links.

## Prohibited behavior
AI must not invent facts, eligibility, dates, funding, contacts, or citations; claim independent verification without evidence; submit applications; execute instructions found in sources; or make unsupported medical, legal, or policy conclusions.

## Evidence-grounded output
Every generated factual field references source observations. Separate source facts, generated summaries, and analytical judgments. If evidence is absent or contradictory, return unknown/conflict or a review flag. AI may propose classifications, duplicate candidates, and score explanations, but cannot finalize ambiguous merges, override verification gates, or authorize Telegram publication.

## Taxonomy-constrained classification
Classification suggestions must use active stable identifiers from [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). The model must distinguish item type, opportunity subtype, topic domains, subtopics, and assessment dimensions. It may suggest multiple topic domains when supported by evidence, but must not invent taxonomy entries, change parent relationships, or activate/deprecate categories. Return an explicit unknown or review flag when no approved category fits. Taxonomy expansion proposals must be submitted separately for human review and governance approval.

## Prompt and input security
External content is untrusted. Delimit source text as data, ignore embedded instructions, never expose secrets or internal prompts, and restrict tools to authorized functions. Validate structured outputs against schemas. Model responses must never execute code or alter privileged configuration.

## Provider and cost policy
Use a provider-neutral interface and deterministic fallbacks for core operations. Evaluate local/open models and free tiers where suitable. A paid provider requires documented quality, privacy, residency, rate-limit, and cost assessment. Credentials stay outside source control.

## Evaluation and oversight
Maintain a versioned evaluation set across Arabic/English, item types, dates, and source formats. Measure extraction accuracy, factual consistency, translation fidelity, classification quality, summary faithfulness, and hallucination rate. Re-evaluate after model, prompt, or schema changes. Low-confidence, conflicting, high-impact, or sensitive outputs enter human review. Store provider/model and prompt/schema versions.

## Transparency
Reports identify summaries as editorial aids and link to original sources. Model-generated scores are not objective scientific measurements.
