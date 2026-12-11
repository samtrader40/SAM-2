# SAM-2 — Taxonomy and Classification Framework

**Document ID:** TAXONOMY-001  
**Document Title:** Taxonomy and Classification Framework  
**Project:** SAM-2  
**Status:** Approved for Initial Implementation  
**Version:** 1.0  
**Language:** English

---

## 1. Purpose

This document defines the unified taxonomy and classification framework for SAM-2.

Its purpose is to establish a consistent, extensible, and controlled method for classifying collected records, including opportunities, research, publications, conferences, events, announcements, initiatives, policies, reports, and news developments.

The framework separates content identity, subject classification, and assessment dimensions to prevent inconsistent categorization and to support reliable search, filtering, reporting, and future system development.

This document is the central reference for taxonomy definitions and classification rules across SAM-2. The taxonomy is an initial working version and is intentionally designed to evolve. Categories may be added, revised, merged, deprecated, or removed through the governance process defined in this document.

## 2. Core Classification Structure

SAM-2 uses three distinct classification layers, supported by an independent assessment layer.

### 2.1 Item Type

Identifies what a record represents. Each record must have one primary item type.

### 2.2 Opportunity Subtype

Provides additional classification when the primary item type is `opportunity`. An opportunity should have one appropriate subtype where applicable.

### 2.3 Topic Domain

Identifies the subject areas covered by a record. A record may be associated with multiple topic domains when its content genuinely covers more than one subject.

### 2.4 Assessment Dimensions

Evaluate the record independently across four dimensions:

- Relevance
- Source Confidence
- Importance
- Urgency

These dimensions must not be merged into a single aggregate score.

## 3. Primary Item Types

SAM-2 recognizes ten initial primary item types.

| ID | Item Type | Definition |
|---|---|---|
| IT-01 | `opportunity` | An application-based or participation-based opportunity offering funding, education, professional development, research participation, or recognition. |
| IT-02 | `research` | A research activity, project, study, or scientific investigation. |
| IT-03 | `publication` | A published scientific, academic, technical, or institutional work. |
| IT-04 | `conference` | An organized academic or professional conference, symposium, congress, or comparable scholarly gathering. |
| IT-05 | `event` | A scheduled activity, workshop, webinar, seminar, training session, or other organized event that is not primarily classified as a conference. |
| IT-06 | `announcement` | An official notice or communication providing information about an institutional activity, decision, opening, update, or change. |
| IT-07 | `initiative` | An organized program, campaign, project, or action intended to achieve a defined objective. |
| IT-08 | `policy` | A formal policy, regulation, resolution, strategy, framework, or institutional decision. |
| IT-09 | `report` | A structured document presenting findings, assessments, statistics, monitoring results, or institutional analysis. |
| IT-10 | `news_development` | A significant recent development or verified update relevant to SAM-2's coverage areas. |

### 3.1 Item Type Assignment Rules

1. Every record must have exactly one primary item type.
2. Classification must reflect the record's actual purpose and nature, not merely its subject.
3. A record must not receive multiple primary item types to represent different aspects of the same content.
4. If a record contains several distinct items, it should be separated into individual records when appropriate.
5. Uncertain classifications must be marked for review rather than assigned arbitrarily.

## 4. Opportunity Subtypes

Opportunity subtypes apply only when the primary item type is `opportunity`.

SAM-2 recognizes ten initial opportunity subtypes.

| ID | Subtype | Definition |
|---|---|---|
| OS-01 | `scholarship` | Financial support for academic study or degree programs. |
| OS-02 | `grant` | Financial support for research, projects, initiatives, or other eligible activities. |
| OS-03 | `fellowship` | A structured professional, academic, or research development opportunity. |
| OS-04 | `research_position` | An opportunity to participate in or undertake research within an institution or project. |
| OS-05 | `internship` | Practical work experience or structured professional training within an organization. |
| OS-06 | `training` | A structured learning or skills-development opportunity. |
| OS-07 | `award` | Recognition or a prize awarded for achievement, contribution, or excellence. |
| OS-08 | `call_for_papers` | An invitation to submit academic or scientific contributions for publication or presentation. |
| OS-09 | `funding_call` | A formal invitation to apply for financial support under a defined funding program. |
| OS-10 | `professional_program` | A structured professional development, leadership, exchange, or capacity-building program. |

### 4.1 Opportunity Subtype Rules

- Opportunity subtypes must not be used as primary item types.
- A subtype should be assigned when the opportunity clearly matches a defined category.
- A record must not be assigned an unrelated subtype merely to complete a field.
- If an opportunity legitimately covers multiple mechanisms, one primary subtype should be selected and additional distinctions may be recorded through structured metadata where needed.
- New subtypes require a documented taxonomy change.

## 5. Topic Domain Taxonomy

### 5.1 Overview

The initial topic taxonomy contains eighteen primary domains. The domains cover SAM-2's environmental, scientific, research, sustainability, and institutional interests.

A record may be associated with more than one domain.

| ID | Topic Domain | Definition |
|---|---|---|
| TD-01 | `climate` | Climate systems, climate science, climate variability, climate impacts, and climate-related research. |
| TD-02 | `mitigation` | Actions, technologies, policies, and research intended to reduce greenhouse gas emissions or address their causes. |
| TD-03 | `adaptation` | Strategies, measures, research, and solutions intended to reduce vulnerability and strengthen resilience to environmental and climate impacts. |
| TD-04 | `sustainability` | Sustainable development, resource management, sustainable practices, and integrated environmental, social, and economic approaches. |
| TD-05 | `biodiversity` | Biological diversity, species, genetic diversity, ecological interactions, and biodiversity assessment. |
| TD-06 | `ecosystems` | Ecosystem structure, function, processes, restoration, ecosystem services, and ecological systems. |
| TD-07 | `conservation` | Protection, management, restoration, and sustainable use of species, habitats, and natural resources. |
| TD-08 | `pollution` | Environmental contamination, pollutants, exposure, monitoring, prevention, and remediation. |
| TD-09 | `waste` | Waste management, recycling, circular economy, waste reduction, and treatment technologies. |
| TD-10 | `environmental_health` | Relationships between environmental conditions and human health, including environmental exposure and associated health risks. |
| TD-11 | `one_health` | Integrated approaches connecting human, animal, plant, and environmental health. |
| TD-12 | `environmental_microbiology` | Microorganisms and microbial processes in environmental systems, including microbial ecology, environmental monitoring, and bioremediation. |
| TD-13 | `water` | Water resources, water quality, aquatic systems, water security, treatment, and management. |
| TD-14 | `energy` | Energy systems, renewable energy, energy efficiency, and environmental aspects of energy production and use. |
| TD-15 | `food_systems` | Food production, food security, food sustainability, food safety, and the environmental dimensions of food systems. |
| TD-16 | `governance` | Environmental governance, institutional frameworks, environmental law, policy implementation, and decision-making. |
| TD-17 | `education_and_capacity_building` | Environmental education, scientific learning, institutional capacity development, and professional skills development. |
| TD-18 | `environmental_science_and_innovation` | Interdisciplinary environmental science, scientific innovation, emerging environmental technologies, applied environmental research, and cross-cutting environmental solutions. |

### 5.2 Environmental Science and Innovation

`environmental_science_and_innovation` is an independent primary topic domain.

It provides a dedicated classification for interdisciplinary environmental research and innovation that cannot be adequately represented by a single existing domain.

It may cover:

- Interdisciplinary environmental science.
- Environmental research and technological innovation.
- Emerging environmental solutions.
- Applied environmental science.
- Environmental monitoring technologies.
- Cross-cutting scientific approaches to environmental challenges.
- Research and innovation connecting multiple environmental disciplines.

This domain must not become a default category for every environmental record. When a record clearly belongs to a more specific domain, that domain should be assigned. Environmental Science and Innovation should be used when the interdisciplinary or innovative environmental dimension is central to the record.

## 6. Subtopic Structure

Subtopics provide additional precision without unnecessarily expanding the list of primary topic domains. They are subordinate classifications and must remain linked to their parent domains.

### 6.1 Marine and Coastal Environment

**Parent domains:** `ecosystems`, `conservation`, and other relevant domains when the subject warrants them.

Marine and Coastal Environment is not an independent primary domain in the initial taxonomy.

| Subtopic ID | Subtopic | Parent Domain |
|---|---|---|
| ST-MAR-01 | Marine Ecosystems | `ecosystems` |
| ST-MAR-02 | Coastal Ecosystems | `ecosystems` |
| ST-MAR-03 | Marine Biodiversity | `biodiversity` |
| ST-MAR-04 | Marine Conservation | `conservation` |
| ST-MAR-05 | Coastal Conservation | `conservation` |
| ST-MAR-06 | Coral Reefs | `ecosystems` |
| ST-MAR-07 | Marine Protected Areas | `conservation` |
| ST-MAR-08 | Ocean Pollution | `pollution` |
| ST-MAR-09 | Marine Plastic Pollution | `pollution` |
| ST-MAR-10 | Coastal Restoration | `conservation` |
| ST-MAR-11 | Ocean and Coastal Monitoring | `ecosystems` |
| ST-MAR-12 | Marine and Coastal Resource Management | `conservation` |

A marine or coastal record should receive the relevant parent topic domain and, where supported, one or more specific subtopics.

### 6.2 Agriculture and Land Systems

**Parent domains:** `food_systems`, `ecosystems`, and other relevant domains when the subject warrants them.

Agriculture and Land Systems is not an independent primary domain in the initial taxonomy.

| Subtopic ID | Subtopic | Parent Domain |
|---|---|---|
| ST-AGR-01 | Sustainable Agriculture | `food_systems` |
| ST-AGR-02 | Agroecology | `food_systems` |
| ST-AGR-03 | Agricultural Biodiversity | `biodiversity` |
| ST-AGR-04 | Soil Health | `ecosystems` |
| ST-AGR-05 | Soil Conservation | `conservation` |
| ST-AGR-06 | Land Degradation | `ecosystems` |
| ST-AGR-07 | Land Restoration | `conservation` |
| ST-AGR-08 | Sustainable Land Management | `ecosystems` |
| ST-AGR-09 | Climate-Smart Agriculture | `food_systems` |
| ST-AGR-10 | Sustainable Food Production | `food_systems` |
| ST-AGR-11 | Agricultural Water Management | `water` |
| ST-AGR-12 | Land Use and Land-Use Change | `ecosystems` |

The selected parent domain must reflect the actual subject of the record. For example, soil conservation should be classified under `conservation`, while sustainable food production should be classified under `food_systems`.

### 6.3 Environmental Biotechnology

**Parent domains:** `environmental_microbiology` and `environmental_science_and_innovation`, with other relevant domains used where the application requires them.

Environmental Biotechnology is not an independent primary domain in the initial taxonomy.

| Subtopic ID | Subtopic | Parent Domain |
|---|---|---|
| ST-BIO-01 | Bioremediation | `environmental_microbiology` |
| ST-BIO-02 | Microbial Bioremediation | `environmental_microbiology` |
| ST-BIO-03 | Environmental Biotechnology Applications | `environmental_science_and_innovation` |
| ST-BIO-04 | Industrial Biotechnology for Environmental Applications | `environmental_science_and_innovation` |
| ST-BIO-05 | Microbial Biotechnology | `environmental_microbiology` |
| ST-BIO-06 | Wastewater Biotechnology | `water` |
| ST-BIO-07 | Biosensors for Environmental Monitoring | `environmental_science_and_innovation` |
| ST-BIO-08 | Biological Waste Treatment | `waste` |
| ST-BIO-09 | Bio-based Environmental Solutions | `environmental_science_and_innovation` |
| ST-BIO-10 | Microbial Resource Recovery | `environmental_microbiology` |
| ST-BIO-11 | Environmental Molecular Biotechnology | `environmental_microbiology` |
| ST-BIO-12 | Biodegradation and Biotransformation | `environmental_microbiology` |

Environmental biotechnology records should be classified according to their scientific focus and application.

Examples:

- Microbial degradation of pollutants: `environmental_microbiology` + Bioremediation.
- Biological wastewater treatment: `water` + Wastewater Biotechnology.
- Development of a new environmental biosensor: `environmental_science_and_innovation` + Biosensors for Environmental Monitoring.

## 7. Assessment Dimensions

Assessment is separate from item types and topic domains. SAM-2 evaluates each record using four independent dimensions.

| Dimension | Definition |
|---|---|
| `relevance` | How closely the record matches SAM-2's scope, priorities, and intended audience. |
| `source_confidence` | The level of confidence in the source and the reliability of the information presented. |
| `importance` | The significance of the record in terms of scientific, environmental, institutional, or practical impact. |
| `urgency` | How time-sensitive the record is, including deadlines, application windows, scheduled activities, or rapidly developing events. |

### 7.1 Assessment Rules

1. Each dimension must be evaluated independently.
2. Each dimension may use a 0–100 scale where measurable.
3. No aggregate score may be calculated or presented as the overall SAM-2 score.
4. A high value in one dimension must not automatically increase another dimension.
5. Assessment results must retain their individual values and, where applicable, supporting evidence.
6. Missing or insufficient evidence must not be replaced with invented numerical values.
7. Assessment methodology and thresholds require separate documentation and approval.

## 8. Operational Classification Metadata

The following classifications support system operations but are not content taxonomy categories.

### 8.1 Source Authority Tiers

| Tier | Name | Description |
|---|---|---|
| Tier A | Primary Authority | Original and official sources directly responsible for the information. |
| Tier B | Recognized Institutional | Recognized institutions, research organizations, professional associations, and trusted organizations. |
| Tier C | Discovery Source | Sources useful for discovering information or identifying leads that require verification. |

Official and original sources take priority for material factual claims. Other reliable sources may support discovery and corroboration.

### 8.2 Claim Verification Status

- `unverified`
- `machine_checked`
- `corroborated`
- `human_verified`
- `conflicted`
- `rejected`

### 8.3 Review Status

- `not_required`
- `pending`
- `approved`
- `rejected`
- `returned_for_changes`

### 8.4 Lifecycle Status

- `active`
- `expired`
- `withdrawn`
- `superseded`
- `archived`

These operational values must remain separate from item types, opportunity subtypes, topic domains, and assessment dimensions.

## 9. Classification Rules and Decision Logic

### 9.1 General Rules

1. Every record must receive one primary item type.
2. Opportunity subtypes are applicable only to opportunity records.
3. Every record should receive at least one topic domain when the subject is identifiable.
4. Multiple topic domains are allowed when supported by the record's actual content.
5. Subtopics must be connected to their approved parent domains.
6. Assessment dimensions must remain independent.
7. Operational metadata must not be treated as content classification.
8. Uncertain records must be flagged for review.

### 9.2 Multi-Domain Classification

A record may cover multiple domains.

For example, a research project on microbial treatment of agricultural wastewater may be classified under:

- `environmental_microbiology`
- `water`
- `food_systems`, if the agricultural food-production connection is substantive.

Domains should not be assigned merely because a term appears in the record.

### 9.3 Parent and Subtopic Integrity

A subtopic must not exist independently of its parent domain.

The system must validate that:

- Every subtopic references an existing parent domain.
- A subtopic cannot be assigned without its parent domain.
- A subtopic cannot be assigned to an unrelated domain.
- Parent-domain changes must be versioned and traceable.

### 9.4 Uncertain Classification

If the system cannot confidently determine the appropriate classification:

- Preserve the original record.
- Avoid arbitrary assignment.
- Mark the classification as requiring review.
- Retain the classification evidence and confidence information where available.
- Allow authorized human correction.

## 10. Taxonomy Governance and Versioning

The taxonomy must be managed as a controlled and versioned system component.

### 10.1 Stable Identifiers

Every primary type, subtype, topic domain, and subtopic must have a stable identifier. Identifiers must not depend on display names or translations.

### 10.2 Definitions

Each taxonomy entry should include:

- Stable identifier.
- Machine-readable key.
- Display name.
- Definition.
- Parent identifier, where applicable.
- Status.
- Version information.

### 10.3 Change Management

The taxonomy is an evolving initial framework, not a permanently fixed list. Changes may include:

- Adding a new item type, subtype, topic domain, or subtopic.
- Renaming or redefining an entry.
- Merging overlapping entries.
- Splitting an overly broad entry.
- Deprecating or removing an entry that is no longer useful.
- Changing a definition or parent relationship.

Before a change is implemented, its effect on existing records, filters, reports, database relationships, automated classification rules, and related documentation must be assessed.

Where an entry is removed or merged, existing records must be migrated or mapped to an approved replacement where appropriate. Historical classification information and change history must remain traceable; changes must not silently erase or reinterpret historical data.

### 10.4 Version Compatibility

Historical records must retain enough information to understand the taxonomy version used at the time of classification. A taxonomy update must not silently alter historical classifications.

### 10.5 Approval

New taxonomy entries and structural changes require review and approval before implementation. Small wording corrections may follow a lighter review process, provided they do not change classification meaning.

## 11. Relationship to Other SAM-2 Documents

This document is the central reference for taxonomy definitions and classification rules.

The following documents must remain consistent with it:

| Document | Relationship |
|---|---|
| `docs/01_PROJECT_VISION_AND_SCOPE.md` | Defines project scope and coverage areas. |
| `docs/02_SOFTWARE_REQUIREMENTS.md` | Defines classification-related system requirements. |
| `docs/04_SOURCE_REGISTRY.md` | Defines source categories and authority levels. |
| `docs/06_DATA_VALIDATION.md` | Defines validation requirements for classification and source data. |
| `docs/08_DATA_MODEL.md` | Defines how taxonomy entities and their relationships are stored. |
| `docs/09_AI_INTELLIGENCE_ENGINE.md` | Defines automated classification support and confidence handling. |
| `docs/10_SCORING_AND_CLASSIFICATION.md` | Defines assessment dimensions, scoring, and classification implementation rules. |
| `docs/12_TELEGRAM_BOT.md` | Defines how classified records are presented and published. |
| `docs/18_ROADMAP_AND_ACCEPTANCE.md` | Defines taxonomy-related implementation and acceptance requirements. |

If a conflict exists between this document and another document's taxonomy definitions, the conflict must be reviewed and resolved through a documented change.

## 12. Acceptance Criteria

The initial taxonomy framework is ready for implementation when:

1. All ten primary item types are defined.
2. All ten opportunity subtypes are defined.
3. All eighteen primary topic domains are defined.
4. Marine and Coastal Environment is represented through subtopics under relevant existing domains.
5. Agriculture and Land Systems is represented through subtopics under relevant existing domains.
6. Environmental Biotechnology is represented through subtopics under relevant existing domains.
7. Environmental Science and Innovation is established as an independent primary domain.
8. The four assessment dimensions remain independent.
9. Operational metadata remains separate from content taxonomy.
10. Parent-subtopic relationships are validated.
11. Stable identifiers and taxonomy versioning are supported.
12. Uncertain classifications can be routed for review.
13. Related SAM-2 documents are consistent with this framework.

## 13. Initial Taxonomy Summary

| Classification Layer | Initial Structure |
|---|---|
| Primary Item Types | 10 |
| Opportunity Subtypes | 10 |
| Primary Topic Domains | 18 |
| Marine and Coastal Environment | Subtopics under existing domains |
| Agriculture and Land Systems | Subtopics under existing domains |
| Environmental Biotechnology | Subtopics under existing domains |
| Assessment Dimensions | 4 independent dimensions |
| Source Authority Tiers | 3 operational tiers |
| Claim Verification Statuses | 6 operational statuses |
| Review Statuses | 5 operational statuses |
| Lifecycle Statuses | 5 operational statuses |

---

**End of Document**

**Document Status:** Approved for Initial Implementation  
**Implementation Status:** Taxonomy documentation established; software implementation pending  
**GitHub Target:** `samtrader40/SAM-2`, branch `main`
