# Roadmap and Acceptance Criteria

## Delivery phases
0. Governance and scope: approve scope, initial taxonomy, roles, source policy, and decision log.
1. Requirements and architecture: approve requirements, pipeline, data model, security boundaries, and technology choices; translate the logical data model into a physical PostgreSQL schema and migration plan (see [PostgreSQL Physical Schema Design](19_POSTGRESQL_SCHEMA_DESIGN.md)).
2. Source foundation: implement registry, a small representative set of compliant sources, run tracking, and raw candidate capture.
3. Reliable processing: extraction, normalization, validation, provenance, and review queue.
4. Canonical intelligence: deduplication, taxonomy resolution and versioning, scoring, AI summaries, and evaluation.
5. Reporting: templates, quality gates, archive records, and preview workflow.
6. Telegram: allowlisted access, scheduled briefs, search/detail commands, idempotent delivery, and operational controls.
7. Dashboard/API: authenticated search, filters, record details, review tools, and archive.
8. Production readiness: security review, failure tests, backups, monitoring, deployment, and runbooks.

Phases may overlap only when dependencies and acceptance evidence permit. Do not skip foundational gates for visible features.

## Approved project scope baseline
- Geography: all 22 League of Arab States members across Africa and Asia, plus East Asia, South Asia and all of Europe. The all-22 Arab-state commitment explicitly includes Comoros, Djibouti, Somalia and Sudan; do not exclude an Arab member solely because it falls outside the narrower North Africa/Middle East/Gulf subregions. Other regions remain out of active scope.
- Collection languages: Arabic and English.
- Reporting: Arabic first, retaining original titles, organization names, official terminology, dates, and source links.
- Editorial priority: opportunities and research first, followed by significant environmental and scientific developments; this is a ranking preference, not an exclusion rule.
- Source policy: prefer official and primary sources for authoritative facts; use credible secondary sources for discovery and corroboration without replacing an available primary source for consequential facts.

## Accepted architecture baseline
- PostgreSQL is the authoritative relational database.
- Source, source observation, and canonical item are distinct entities with traceable evidence links.
- Material facts and updates retain provenance and history.
- Source reliability, extraction confidence, claim verification, review state, and lifecycle state are independent.
- Relevance, source confidence, importance, and urgency remain separate assessment dimensions; no aggregate score is assumed.
- Telegram uses mixed publication: deterministic auto-publication for eligible low-risk records and human approval for uncertain, conflicting, high-impact, or flagged records.

## Taxonomy baseline
The controlled initial taxonomy is defined only in [TAXONOMY_AND_CLASSIFICATION.md](TAXONOMY_AND_CLASSIFICATION.md). It contains ten primary item types, ten opportunity subtypes, eighteen primary topic domains, subordinate subtopics, and four independent assessment dimensions. The taxonomy is a governed starting point, not a claim that every category is already implemented in software. It may be simplified, expanded, renamed, merged, split, deprecated, or retired through reviewed, versioned changes.

## Taxonomy acceptance criteria
- Every canonical item has exactly one active primary item type.
- Opportunity subtypes are assigned only to records whose item type is opportunity.
- Topic domains are multi-label where supported by evidence; they are not item types or assessment dimensions.
- Every subtopic references a valid parent domain, and the parent is also assigned to the record.
- All assignments retain stable identifiers, taxonomy version, origin, and rationale/evidence where available.
- Unknown, retired, or mismatched identifiers are rejected or routed to review.
- AI may suggest approved identifiers but cannot create or activate taxonomy entries.
- Taxonomy additions, renames, merges, splits, deprecations, and removals require impact assessment, explicit mappings where needed, audit history, and migration tests.
- Historical assignments remain interpretable; no silent destructive remapping is permitted.

## Acceptance criteria
- Active sources are registered, reviewed, compliant, and monitored.
- Source selection and editorial ordering reflect the approved geographic, language, source-authority, and priority settings.
- Arabic-first reports preserve original titles, organization names, official terminology, dates, and source links.
- PostgreSQL schema migrations, constraints, transactions, backups, and restore procedures are tested. The first core migration must pass the acceptance tests in [19_POSTGRESQL_SCHEMA_DESIGN.md](19_POSTGRESQL_SCHEMA_DESIGN.md).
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
Maintain decisions for scope changes, source exceptions, paid dependencies, public access, scoring thresholds, retention, and publication rules. Taxonomy governance follows the controlled process in the unified taxonomy document.

## Initial non-goals
No broad scraping before source governance; no fully autonomous publication of ambiguous/high-impact claims; no paid dependency without approval; no microservices or advanced infrastructure without measured need; no mixing with unrelated projects or datasets.

## Scheduler and run-manager delivery status

The source lifecycle control plane and database-backed scheduler/run manager are implemented through migrations 0010–0013. The Python runtime provides scheduler and worker entry points, bounded configuration, lease recovery, retry processing, due-run enqueueing, and fail-closed worker dispatch. The secure collection slice is now under implementation: pinned-address HTTPS transport, DNS answer validation, redirect revalidation, strict RSS/Atom adapter allowlisting, hardened XML parsing, bounded response/parser resources, lease-aware idempotent observation persistence, and conditional retrieval have been added with fixture-based unit tests. CI must pass on Python 3.11/3.12 and PostgreSQL 16. The Secure Collection Runtime & Adapters phase is accepted for fixture-only operation: PostgreSQL persistence and local HTTPS worker integration, collection health/failure/queue metric views, and Python 3.11/3.12 security test suites pass. Production metrics export, alert delivery/dashboards, and source-specific governance readiness are the next Operational Readiness & Controlled Source Onboarding phase. No production endpoint is enabled. The local HTTPS-to-worker-to-PostgreSQL fixture integration, bounded Retry-After parsing/persistence/scheduling, Python 3.11/3.12 tests, and PostgreSQL 16 smoke/integration suites pass. No production source is activated and no live collection is enabled.


## Backup and recovery delivery status

Stage 45 adds a dedicated read-only PostgreSQL backup role, custom-format logical backup utility, SHA-256 manifest and archive verification, bounded retention, and a daily systemd timer template. CI performs a full isolated restore and compares core source records. Production encryption, off-host storage, approved retention, RPO/RTO, and an operator-led staging restore drill remain release gates.

## Current implementation and operational acceptance status

The numbered documents through Stage 52 describe a mixture of specifications, implemented components, and CI-tested artifacts. They must not be interpreted as 52 uniformly completed or production-accepted phases. The canonical per-area status and outstanding evidence are maintained in [Implementation Status and Acceptance Register](53_IMPLEMENTATION_STATUS_AND_ACCEPTANCE_REGISTER.md).

At the reviewed baseline, the source lifecycle/scheduler, fixture-only secure collection, opportunity intake and persistence, field-scoped official evidence, human review and reviewer access controls, security/operational alert records, database role separation, backup utilities, and read-only metrics tooling are implemented in the repository. CI has validated relevant Python 3.11/3.12 and PostgreSQL 16 paths, including an isolated backup/restore roundtrip. These results do not establish a staging or production deployment.

Operational Readiness remains in progress. Host installation, operator-led process restart rehearsal, production backup encryption/off-host replication/retention/RPO/RTO, staging restore drill, approved external alert routing, and a low-risk staging source pilot remain outstanding. The three source-domain inventories and consolidated coverage matrix have been expanded, but country-by-country university, environment, scholarship, research, events and local-language coverage remains non-exhaustive; exact endpoint and governance verification is outstanding. No production source or live collection is enabled.

Scoring/evaluation/reporting/archive integration and end-user Telegram/dashboard delivery are not accepted as complete. Telegram and downstream publication remain disabled pending their own implementation, testing, operational ownership, and release approval.



## Approved regional source coverage and Staging readiness continuation

The current Operational Readiness & Controlled Source Onboarding workstream continues after the Stage 52 read-only metrics preflight. Documents [54](54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md), [55](55_GLOBAL_SOURCE_COVERAGE_MATRIX.md) and [56](56_STAGING_OPERATIONS_PACK.md) expand the research-source inventory, consolidate country/source-family gaps, and specify the Staging operations and evidence requirements. These are documentation and discovery deliverables only. Country coverage remains non-exhaustive; sources are not registered or enabled; Staging is not verified until an operator executes the host-side runbook and supplies deployment evidence.


### European source-coverage continuation and Pacific historical record (2026-12-13)

The discovery inventories now include a first European national research-funder cross-check and Pacific regional education, research and environment discovery sources (documents 27, 29, 30, 54 and 55). These additions are documentation-only and do not close the country-by-country university, environment, scholarship, event or local-language coverage requirement. The Operational Readiness & Controlled Source Onboarding workstream remains in progress; the Staging execution gate remains closed pending completion and acceptance of source mapping and its governance evidence.


### Historical out-of-scope source-coverage record — Central America, Mexico and Chile (2026-12-13)

Documents 27, 29, 30, 54 and 55 now record initial official research, scholarship and environmental discovery leads for Guatemala, Panama, Mexico, Chile, Costa Rica and Mexico and Central America programmes. Cycle closures and nationality/institution restrictions are retained. This tranche does not close national coverage in Belize, El Salvador, Honduras, Nicaragua , nor university, environment and local-language dimensions. Source mapping remains in progress and the Staging execution gate remains closed.


### Belize, El Salvador, Honduras and Nicaragua source-coverage continuation (2026-12-13)

The source inventories now contain official environmental, education/scholarship and research-system discovery leads for Belize, El Salvador, Honduras and Nicaragua (documents 27, 29, 30, 54 and 55). The four-country discovery-presence gap is closed, but this is not full national coverage: Nicaragua's current national competitive research-funder successor remains unverified; Belize has no verified national competitive research council in this pass; Honduras funding evidence is institution-restricted to UNAH; and El Salvador's 2026 complementary scholarship is restricted to Salvadoran residents and closed. University regulator-derived lists, institution-by-institution graduate/research channels, environmental sub-agencies, events, local-language and exact endpoint/governance checks remain outstanding. These are discovery-only documentation updates; no source registry, live collection, Staging, Telegram or production activation is authorized by this tranche. Operational Readiness remains in progress and the Staging execution gate remains closed.


### Geographic scope control (2026-12-13)

The current active country-discovery scope is limited to North Africa, the Middle East including the Levant, the Gulf and Arabian Peninsula, East Asia, South Asia and all of Europe. All other regions are historical references only and must not be expanded, refreshed or counted toward completion. This scope control does not authorize source registration, live collection or Staging; the existing acceptance gates remain unchanged.

### African national research-funder verification continuation (2026-12-13)

The source inventory and country register now carry direct national publisher evidence for Burkina Faso (FOSER), Côte d’Ivoire (FONSTI), Malawi (NCST), Tanzania (COSTECH), Uganda (UNCST) and Zambia (NSTC). Current-call closures and applicant/institution restrictions are explicit. These are research-funding discovery candidates, not general international scholarships. University-level, environmental, education and local-language source families remain to be mapped; no source registration or live collection is authorized. Operational Readiness remains in progress and the Staging gate remains closed.

### African national fund and innovation-source verification continuation (2026-12-13)

The source inventory and country register now include direct publisher evidence for Angola (FUNDECIT), Mozambique (FNI), Namibia (NCRST), Rwanda (NCST/NRIF) and Botswana (Botswana Innovation Fund). Current-call closures, institutional restrictions and the distinction between research funding and private-sector commercialisation funding are explicit. National university and environmental source families remain incomplete; no source registration or live collection is authorized. Operational Readiness remains in progress and the Staging gate remains closed.

### African research-policy and opportunity-discovery continuation (2026-12-13)

Direct publisher checks now distinguish Ethiopia's HETRIIL aggregator, Senegal's MESRI/DFRSDT and ANRSA, Sierra Leone's MTHE/NSTIC coordination, Togo's policy ministry with a fund still under development, and Zimbabwe's RCZ opportunity and permit systems. Third-party grants are not attributed to national ministries, and expired calls are not presented as open. National university, environment and local-language source families remain incomplete; no source registration or live collection is authorized. Operational Readiness remains in progress and the Staging gate remains closed.


### All 22 Arab States — national university and environmental authority coverage baseline (2026-12-13)

The Arab-state source-coverage workstream is explicitly expanded to all 22 League of Arab States members across Africa and Asia. It is not limited to North Africa or to the African continent. The country-by-country control register is documented in [docs/57](57_ARAB_STATES_UNIVERSITY_AND_ENVIRONMENT_COVERAGE.md) and linked from docs/30 and docs/55.

The next research batches will verify national higher-education regulators and recognized-university registers, then institution-level graduate/research channels, environmental regulators, biodiversity and protected-area authorities, official environmental reports/studies, competitions, calls, programmes, research funders and scholarship routes. Weather, meteorological, climate-observation, hydrological-monitoring and raw environmental time-series sources are excluded. Regional directories are discovery aids only; national primary authorities remain the source of legal recognition and mandate evidence. This documentation baseline does not mark the 22 countries complete, register or activate sources, or authorize Staging. Operational Readiness remains in progress and the Staging gate remains closed.

### North African Arab-state university and environmental authority verification (2026-12-13)

The first Arab-state country batch has official higher-education and environmental authority leads for Algeria, Egypt, Libya, Mauritania, Morocco and Tunisia. National university registers and environmental roles are documented in docs/30, docs/27 and docs/57. The evidence distinguishes university totals from wider higher-education establishment counts, and separates policy ministries, regulators, data observatories, laboratories and operational environmental agencies.

This batch is only partially mapped. Institution-by-institution admissions, postgraduate, scholarship, research, laboratory, career and event channels remain outstanding, as do environmental report, competition, programme, biodiversity and protected-area publishers. The remaining 16 Arab states still require country-level verification. No source registration, endpoint test, live collection or Staging is authorized by this tranche; Operational Readiness remains in progress and the Staging gate remains closed.

### Levant and Iraq Arab-state university and environmental authority verification (2026-12-13)

The next Arab-state batch now has direct national higher-education and environmental authority leads for Iraq, Jordan, Lebanon and Palestine. The evidence is recorded in docs/30 and docs/27 and summarized in docs/57. Iraq's federal and Kurdistan Region university registers remain separate pending reconciliation; Jordan's AQAC is distinguished from the ministry's university lists; Lebanon's licensing procedures are not treated as a complete institution register; Palestine's reported institution totals retain their 2023/2024 date.

Syria remains open because its current official ministry website and complete institution register were not directly verified. No unofficial directory has been substituted for a national authority. These are discovery-only updates; no source registration, endpoint test, live collection or Staging is authorized. Operational Readiness remains in progress and the Staging gate remains closed.

### Gulf and Arabian Peninsula Arab-state authority verification (2026-12-13)

The Gulf/Arabian Peninsula batch now has national authority or register leads for Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, the United Arab Emirates and Yemen. The sources and limitations are recorded in docs/27, docs/30 and docs/57. The register distinguishes provider reviews from licences, foreign-university recommendations from domestic registers, mixed institution guides from university-only counts, public from private universities, and active from revoked UAE licences.

All seven states remain partially mapped. Yemen's EPA and Ministry of Water and Environment channels require additional direct verification and territorial reconciliation. These updates do not register sources, test endpoints or authorize live collection or Staging. Operational Readiness remains in progress and the Staging gate remains closed.

### Remaining African Arab-state verification (2026-12-13)

Comoros, Djibouti, Somalia and Sudan now have national higher-education authority/register leads and environmental authority or focal-point leads in docs/30 and docs/27. The register distinguishes Comoros' universities from higher schools, Djibouti's universities from research affiliates, Somalia's 124 HEMIS registered institutions from university-only counts, and Sudan's admission directory from proof of current operating status during conflict.

Somalia has a direct federal environment ministry portal; Comoros, Djibouti and Sudan require further direct legal/portal confirmation for environmental authority mandates. Syria also remains open at direct official portal/register verification. No source registration, endpoint test, live collection or Staging is authorized. Operational Readiness remains in progress and the Staging gate remains closed.

### Syria and East Asian authority verification; Southeast Asia historical only (2026-12-13)

Syria's Ministry of Local Administration and Environment now has a directly verified official portal at molae.gov.sy, resolving the environment-ministry website gap. The Ministry of Higher Education domain did not load during the direct check, so the current domestic university register remains unresolved. The country stays partially mapped.

The next non-Arab Asia tranche identifies official national university/environment systems for China, Republic of Korea and Malaysia. China’s national list reports 3,196 mainland HEIs (including adult and vocational categories); Korea's AcademyInfo disclosure system covers 402 institutions, not 402 universities; Malaysia's 2026–2035 blueprint reports 544 HEIs across multiple categories, while MQA maintains programme accreditation records. These counts must not be conflated with university totals or international admissions eligibility.

No source registration, endpoint testing by SAM-2, live collection or Staging is authorized by this documentation tranche. Continue country-level authority discovery, institution normalization, and scheme/eligibility checks before Operational Readiness can be accepted.


### Central Asia and Mongolia authority verification (2026-12-13)

Kazakhstan, Uzbekistan and Mongolia now have official higher-education and environmental authority leads documented in docs/30, docs/27 and docs/55. Kazakhstan's EPVO and the reported 132 HEIs require normalization; Uzbekistan's HEMIS-derived university page returned zero rows during retrieval and remains an explicit data-quality gap despite the government-reported 207 HEIs; Mongolia's 68 institutions comprise 46 universities and 22 colleges and require reconciliation against the MNCEA accreditation register.

Environmental responsibilities are separated between policy ministries/committees and specialist monitoring providers. No endpoint has been tested by SAM-2, no source has been registered or enabled, and no Staging or external publishing is authorized. Continue only the remaining East Asian and South Asian country systems inside the approved scope, then reconcile source roles and university registers before considering Operational Readiness. Central Asia outside Mongolia is not an active workstream.


### Uganda university and environmental authority continuation (2026-12-13)

The country coverage registers now include Uganda's NCHE licensed-institution register and Ministry of Education higher-education list, preserving the distinction among universities, Other Degree Awarding Institutions, Other Tertiary Institutions and campuses. The environmental inventory records NEMA's statutory national regulatory mandate under the National Environment Act 2019, separately from the Ministry of Water and Environment and specialist data providers. This is discovery/documentation only; institution-level opportunity mapping, specialist environmental data mapping, source governance, endpoint testing and operational onboarding remain outstanding. The Staging gate remains closed.


## Regional scope lock and execution checkpoint (2026-12-13)

The active geographic scope is all 22 League of Arab States members across Africa and Asia, plus East Asia, South Asia and all of Europe. The 22 Arab states are active regardless of whether a member falls within the narrower North Africa, Levant, or Gulf subregions. Do not expand any other region. Existing out-of-scope records remain historical only; do not refresh or count them. Do not create replacement inventories or duplicate country/source records. Continue from the existing consolidated inventories and the acceptance register.

The current documented implementation checkpoint is Stage 52 (read-only metrics deployment preflight). Stage 52 has CI evidence, but it is not a staging deployment. The next project work remains the existing Operational Readiness and controlled source-onboarding sequence, bounded by the regional scope above. No live source, staging host, external alert route, Telegram publishing, or production deployment is enabled by this checkpoint.


## Regional scope supersession (2026-12-13)

This scope lock supersedes earlier dated roadmap entries that described global, Africa-wide, Pacific, Central American, Latin American, North American, Southeast Asian or Central Asian expansion, except that all 22 Arab League members are explicitly active under the later user-directed Arab-state commitment. The active scope is all 22 Arab states across Africa and Asia, East Asia, South Asia and all of Europe. Document 55 is the sole active regional gap-control matrix. No parallel region lists or new coverage documents are to be created.


### Environmental scope correction — weather and operational monitoring excluded (2026-12-13)

The environmental domain is limited to actionable environmental content: official reports and studies, calls, competitions, awards, funding, initiatives, programmes, projects, training, events, conservation, biodiversity and protected-area publications, and relevant policy/regulatory announcements. National meteorological services, weather forecasts, city temperatures, alerts/warnings, climate observations/bulletins, early-warning products, hydrological monitoring feeds and raw environmental time-series data are not part of SAM-2's scope in any country. Do not reintroduce these categories during country expansion or source onboarding. See the user-directed scope decision and repository cleanup in docs/53. Staging remains gated by the original Operational Readiness criteria.
