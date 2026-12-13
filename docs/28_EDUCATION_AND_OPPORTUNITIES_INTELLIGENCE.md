# Education & Opportunities Intelligence — Approved Regional Coverage and Verification

**Document ID:** EDU-001  
**Status:** Approved planning baseline; source onboarding and live collection are not authorized by this document alone.  
**Scope:** North Africa; the Middle East including the Levant; the Gulf and Arabian Peninsula; East Asia; South Asia; and all of Europe. Within these regions, cover relevant countries, universities, public bodies, funders, research institutions, organizers, and eligible opportunity providers.  
**Language baseline:** Arabic and English discovery; Arabic-first reporting while preserving original titles, names, terminology, and source links.

## 1. Purpose

This document defines SAM-2's second personal-intelligence domain: discovery and verified reporting within the approved regions of education, academic, research, training, event, innovation, competition, and funding opportunities.

The discovery scope is comprehensive within the approved regions. No country, university, institution, provider type, academic level, discipline, delivery format, or opportunity funding model is excluded by default within those regions. Do not add countries or sources from other regions. Coverage is expanded only to close verified gaps in the approved scope; SAM-2 must not claim exhaustive indexing.

This document defines the editorial and source-governance requirements. It does not activate sources, authorize arbitrary crawling, or make the current RSS/Atom collector capable of ingesting every website.

## 2. Coverage catalogue

All 50 user-reviewed entries are retained in the following six families.

### 2.1 Scholarships

1. Government scholarships — fully funded.
2. Government scholarships — partially funded.
3. Government tuition-fee scholarships or waivers, full or partial.
4. University scholarships.
5. Foundation, institutional, and fund scholarships.
6. Joint or co-funded scholarships.
7. Research-linked scholarships.

For each scholarship, capture the provider, host university, country, degree level, field, eligible nationalities/residencies, academic and language requirements, application route, opening and closing dates, and official evidence.

Funding must be decomposed rather than inferred from a label. Capture tuition, stipend/living allowance, accommodation, health insurance, travel, research costs, dependants support where explicitly offered, other benefits, and costs borne by the applicant. Preserve the provider's own wording and mark unknown components as unknown. Do not label an award fully funded unless the evidence supports the stated coverage and any material exclusions are visible.

### 2.2 Fellowships and research opportunities

1. Research Fellowships.
2. Graduate Research Positions.
3. Postgraduate Research Opportunities.
4. Visiting Researcher Programs.
5. Postdoctoral Fellowships.
6. Research Assistantships.
7. Research Internships.
8. University Research Programs.
9. International Research Exchanges.

Capture the institution, department/laboratory, project or research theme, supervisor where named, role/level, required qualifications, contract or programme duration, compensation/funding, location or remote status, eligible applicants, application documents, deadline, and official application route.

### 2.3 Training and academic development

1. Practical and laboratory training.
2. Summer training and internships.
3. International training programmes.
4. Summer and winter schools.
5. Specialist academic courses.
6. Student exchange programmes.
7. Professional development programmes.

Include in-person, hybrid, and online formats; free and paid programmes; funded and self-funded participation. Clearly capture fees, travel/accommodation expectations, certificates or credits only when stated, prerequisites, duration, and target audience.

### 2.4 Conferences and scientific events

1. International and student scientific conferences.
2. Scientific seminars.
3. Workshops.
4. Academic forums.
5. Scientific meetings.
6. Virtual conferences.
7. Supported participation and travel grants.

Capture organizer, event subject, dates and time zone, venue/country or online format, registration and abstract deadlines, attendance or submission fees, travel support, eligibility, and official registration/submission links. Distinguish event dates from application, registration, and abstract deadlines.

### 2.5 Innovation, competitions, and entrepreneurship

1. Hackathons.
2. Innovation Challenges.
3. Climate Challenges.
4. Scientific Competitions.
5. Research Competitions.
6. Data Science Competitions.
7. Environmental Innovation Programs.
8. Startup Competitions.
9. Entrepreneurship Programs.
10. Incubators & Accelerators.
11. Student Innovation Programs.
12. International Awards.

Capture organizer, challenge statement, eligible countries and participant types, individual/team rules, disciplines, stages, deliverables, dates, prizes, grants, incubation, mentoring, travel support, equity or participation terms when relevant, costs, and official rules/application links.

### 2.6 Research funding and publication opportunities

1. Research Grants.
2. Research Funding Calls.
3. Calls for Papers.
4. Special Issue Submissions.
5. Publication Awards.
6. Student Research Funding.
7. Early Career Researcher Funding.
8. Scientific Project Funding.

Capture funder or publisher, call scope, eligible applicants/institutions/countries, award size and currency, eligible and ineligible costs, co-funding requirements, project duration, submission requirements, publication venue or special issue, article processing charges where applicable, deadlines, and official call documents.

## 3. Classification relationship

The six families above are editorial groupings, not six new primary item types. Each record must use the canonical item-type and opportunity-subtype taxonomy in `TAXONOMY_AND_CLASSIFICATION.md`.

- Scholarships, fellowships, research positions, internships, training programmes, grants, awards, and funding calls are normally `opportunity` records with the closest approved opportunity subtype.
- Conferences, seminars, workshops, meetings, and other dated events may be `event` records when the record describes the event itself.
- Calls for papers remain opportunities when the actionable item is the call; the resulting paper is a separate `research` or `publication` record as appropriate.
- A competition or hackathon may be an `event` or an `opportunity` depending on the primary action being offered. Classification must follow the record's purpose, not keyword matching alone.
- Incubators, accelerators, and structured programmes are normally opportunities; an announcement about them may be a separate `announcement` record if it does not itself constitute the application opportunity.
- Topic domains describe subject matter and remain separate from opportunity type. A scholarship in biotechnology, for example, is an opportunity with a relevant scientific topic domain.

Do not create new database enum values or silently expand the controlled taxonomy as a side effect of source discovery. If a genuine taxonomy gap is found, document it and follow the taxonomy change-control process.

## 4. Approved-region source discovery model

### 4.1 Primary and authoritative sources

The authoritative source is the entity responsible for issuing, funding, hosting, or organizing the opportunity. Depending on the record, this may be:

- A government, ministry, public agency, embassy, or official national scholarship authority.
- A university's official admissions, graduate school, scholarship, department, laboratory, or research-vacancy page.
- A named foundation, trust, scholarship fund, or funding body.
- A research institute, laboratory, principal investigator, or official research project page.
- An official conference, workshop, competition, hackathon, award, incubator, or accelerator organizer.
- A publisher or journal for calls for papers and special issues.
- An official international or regional organization issuing its own programme or call.

For consequential facts, verify against the original issuing/organizing body's official page or official call document. An official application portal may be hosted by a contracted platform; it must be linked back to the responsible provider and checked for consistency.

### 4.2 Discovery sources

Discovery is open and may include specialist opportunity directories, scholarship aggregators, academic mailing lists, university directories, research vacancy boards, conference calendars, professional associations, newsletters, reputable media, and community listings.

A discovery source is a lead, not final authority. Its record must be traced to the primary provider. If no primary source can be located or accessed, do not send the item as verified. It may remain in an internal review queue with its uncertainty clearly recorded.

### 4.3 Source registry growth

The source registry must support controlled addition of countries, universities, government agencies, funders, institutes, organizers, publishers, and discovery services only within the approved regions. A fixed shortlist must not be treated as complete coverage.

For every source, record stable identity, canonical domain, source class, authority role, language, geography, topic hints, access method, terms/robots/privacy/copyright review evidence, endpoint details, owner/reviewer, lifecycle state, and last review. A publisher may have multiple independently governed endpoints.

No source is activated merely because it appears in this strategy. Exact endpoints and access methods require individual review and testing.

## 5. Verification policy before delivery

A candidate can be marked verified for delivery only after the following checks:

1. **Issuer identity:** confirm the responsible institution/organizer and official domain or explicitly documented official application platform.
2. **Existence:** confirm that the specific programme/call/event and current application cycle exist.
3. **Eligibility:** verify degree/academic level, nationality/residency, discipline, age or career-stage restrictions, institution/employment conditions, and other material criteria when stated.
4. **Funding and cost:** verify each stated funding component, amount/currency, fee, co-funding requirement, and applicant-borne cost. Unknown details remain unknown.
5. **Dates and status:** verify opening date, deadline, event dates, time zone where available, and whether the call is upcoming, open, closed, suspended, or withdrawn.
6. **Application route:** verify the official instructions and destination link; do not imply that a third-party directory is the application portal.
7. **Consistency:** compare material claims across the official call page, call document, and official portal. Record conflicts instead of silently choosing a value.
8. **Evidence timestamp:** record when the official source was last checked and retain the source URL and relevant evidence reference.

If an official source is temporarily unavailable, inaccessible, or contradictory, the item is not presented as verified. Route it to review or omit it from confirmed delivery. A third-party listing alone cannot satisfy the verification gate.

## 6. Inclusion policy

- Include funded and unfunded opportunities.
- Include free and paid opportunities; display fees and other applicant costs prominently and never imply that a paid opportunity is funded.
- Include opportunities that are open now, announced but not yet open, and scheduled for a future cycle when the official source confirms them.
- Include opportunities that have closed only when needed to report a material update, result, or historical reference; do not present closed calls as actionable.
- Do not exclude an item solely because it is outside MENA, is online, is highly specialized, or is offered by a less familiar institution.
- Eligibility is a fact to report, not a reason to hide a real opportunity. Clearly identify when the user's nationality, residence, degree, or career stage is not eligible or remains unknown.
- Avoid promotional claims and distinguish an opportunity's official description from SAM-2's own assessment.

## 7. Deduplication and update identity

A single opportunity in a specific application cycle must have one canonical record, even when discovered through multiple directories, university pages, newsletters, and official portals.

Deduplication should compare, where available:

- Issuing/funding/organizing entity and programme identity.
- Official canonical URL and application portal.
- Programme title and normalized title variants.
- Academic year, cohort, call identifier, cycle, and deadline.
- Host institution, degree level, field, country, and funding scheme.

Rules:

1. Multiple URLs or discovery sources for the same opportunity are attached as provenance to one canonical record; they do not create duplicate deliveries.
2. Reposts and translations of the same call are merged with the original record while preserving source evidence.
3. A deadline extension, corrected eligibility condition, changed funding amount, or newly opened application portal updates the existing record and creates a versioned change event.
4. A genuinely new annual/cohort/application cycle is a new record linked to the previous cycle, not a duplicate.
5. Similar programme names are not sufficient to merge records; ambiguous matches go to human review.
6. Delivery history is idempotent: the same unchanged opportunity is not sent again as a new item. A material update may generate one clearly labelled update notification.
7. Preserve all corroborating sources and timestamps when records are consolidated.

## 8. Opportunity lifecycle and reporting

Use distinct lifecycle states and do not conflate them with verification or source health:

- `discovered`: found through a source; not yet verified.
- `verification_pending`: primary-source check is in progress or evidence is incomplete.
- `upcoming`: officially announced, but applications/registration have not opened.
- `open`: applications or registration are currently open.
- `closing_soon`: open and within a configured deadline-warning window.
- `closed`: deadline passed or intake closed.
- `withdrawn`: issuer cancelled or withdrew the opportunity.
- `on_hold`: issuer explicitly paused the process.
- `superseded`: replaced by a newer call or cycle.

Verification state, lifecycle state, review state, and delivery state must be stored separately. A closed or upcoming opportunity may still be verified; a source being healthy does not make its content verified.

Arabic-first reports should show:
- Original opportunity/programme title and Arabic rendering where useful.
- Opportunity family and subtype.
- Provider, host institution, country, and delivery mode.
- Degree/target audience and eligibility, including nationality restrictions.
- Funding components and all known fees/costs.
- Current status and all relevant dates with time zone or an explicit unknown warning.
- Official announcement and official application links.
- Last official verification timestamp.
- Whether this is a new opportunity or a material update.

## 9. Search, collection, and operational constraints

Coverage within the approved regions is a discovery objective, not permission for unrestricted crawling. Use documented public APIs, official RSS/Atom feeds, official downloadable datasets, and permitted pages in accordance with source terms and applicable governance.

The current collection runtime is limited to its implemented adapters (currently RSS/Atom). HTML discovery pages, browser-rendered portals, APIs, PDFs, and other formats require separately reviewed and tested adapters or manual/reviewer-assisted discovery. Never treat an HTML page as a feed, recursively crawl arbitrary links, bypass login/paywalls/CAPTCHAs, or evade access controls.

Before onboarding an endpoint, document the exact URL, owner, terms, robots policy, privacy/copyright considerations, access method, adapter/parser allowlist, cadence, rate limits, endpoint test, and accountable reviewer. Apply SSRF protections, bounded response sizes, timeouts, host-wide rate limits, safe redirect validation, and secret isolation.

No live source collection, production endpoint activation, paid API, external service, or Telegram publication is enabled by this document. Existing source-by-source governance and operational readiness gates remain mandatory.

## 10. Acceptance criteria for this domain specification

1. All six opportunity families and all 50 reviewed entries are represented.
2. Discovery within the approved regions does not exclude countries, universities, provider types, or opportunity funding models by default.
3. Primary sources are authoritative for final consequential facts; discovery sources only identify leads.
4. No opportunity is sent as verified without primary-source evidence.
5. Funding, fees, eligibility, dates, and application routes are separately captured; unknowns are not fabricated.
6. Paid and unfunded opportunities are included with clear cost labels.
7. Upcoming opportunities are included when officially confirmed.
8. One canonical record and one new-item delivery exist per opportunity per cycle; material updates are versioned and not re-sent as new items.
9. New annual/cohort cycles are distinguishable from duplicate reposts.
10. Source, verification, opportunity lifecycle, review, and delivery states remain separate.
11. The existing secure collection and source-governance gates are preserved.
12. The source registry can expand continuously within the approved regions without claiming exhaustive coverage.

## 11. Relationship to other documents

- `01_PROJECT_VISION_AND_SCOPE.md`: overall personal-intelligence scope and three primary domains.
- `02_SOFTWARE_REQUIREMENTS.md`: functional requirements for approved-region opportunity discovery, verification, and deduplication.
- `04_SOURCE_REGISTRY.md`: source classes, authority, and governance.
- `06_DATA_VALIDATION.md`: evidence, dates, eligibility, and verification checks.
- `07_DEDUPLICATION_ENGINE.md`: canonical identity and update handling.
- `11_REPORTING_SYSTEM.md`: Arabic-first opportunity cards and non-duplicate delivery.
- `18_ROADMAP_AND_ACCEPTANCE.md`: implementation gates.
- `26_OPERATIONAL_READINESS_AND_SOURCE_ONBOARDING.md`: endpoint review and activation restrictions.
- `27_OFFICIAL_SOURCE_CANDIDATE_INVENTORY.md`: initial environmental source candidates only; it is not the complete SAM-2 source universe.
- `29_EDUCATION_OPPORTUNITY_SOURCE_CANDIDATES.md`: initial evidence-backed opportunity-source candidates; not exhaustive and not activated.

**GitHub target:** `samtrader40/SAM-2`, branch `main`.


## 15. Geographic scope lock (2026-12-13)

The active geographic scope is limited to North Africa, the Middle East including the Levant, the Gulf and Arabian Peninsula, East Asia, South Asia, and all of Europe. Other regions are not eligible for new discovery, expansion, refresh, or completion accounting. Existing out-of-scope references remain historical only. The cross-domain matrix (55) controls regional gap tracking; do not create duplicate regional lists in this document.
