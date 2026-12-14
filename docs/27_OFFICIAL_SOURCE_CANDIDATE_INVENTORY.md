# Initial Environmental Source Candidate Inventory — Research Baseline

**Document ID:** SRC-001  
**Status:** Research candidates only — none are registered, tested, approved, or enabled in SAM-2.  
**Research date:** 2026-12-13  
**Active geographic scope:** all 22 League of Arab States members across Africa and Asia, plus East Asia, South Asia and all of Europe. Global institutional publishers may be retained where their material is relevant to these regions; country-level expansion elsewhere is not active. Arabic and English discovery; RSS/Atom adapters only in the current collector.

## 1. Purpose and non-activation rule

This inventory identifies official or primary institutional publishing surfaces for the Environment & Conservation domain only. It is an initial environmental candidate list, not a complete source inventory for SAM-2's three-domain personal-intelligence scope. Education & Opportunities requirements are defined separately in [28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md](28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md). The initial Scientific Research & Technology candidate tranche is documented separately in [54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md](54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md); it is not exhaustive. These surfaces may be evaluated for controlled onboarding. It is not a source approval, endpoint test, legal/terms review, or authorization to collect.

Every candidate must remain outside the active source registry until its owner, terms, robots policy, privacy, copyright, access method, endpoint URL, cadence, rate limits, and source-specific reviewer are documented. Where an official RSS/Atom URL has not been verified, the candidate is a discovery-only HTML page and is not eligible for the current collector.

No candidate in this document may be activated automatically. No source URL is to be fetched by production workers as a result of this inventory.

## 2. Candidate inventory

| ID | Institution / official source surface | Coverage and relevance | Access evidence found | Initial disposition |
|---|---|---|---|---|
| SRC-C001 | UN Geneva — Press Releases RSS | Global official UN press releases; multilingual UN information | Official RSS index links to https://www.ungeneva.org/news-media/press-releases-list/rss.xml | Feed candidate; exact endpoint still requires safe fixture/staging test and terms review |
| SRC-C002 | UN Geneva — Meeting Summaries RSS | Official UN meeting outcomes and institutional developments | https://www.ungeneva.org/news-media/meeting-summaries-list/rss.xml | Feed candidate; test and governance review required |
| SRC-C003 | UN Geneva — All Press Items RSS | Broad official UN Geneva press stream | https://www.ungeneva.org/news-media/press-items-list/rss.xml | Feed candidate; likely overlaps C001/C002; compare before onboarding to avoid duplicate coverage |
| SRC-C004 | Convention on Biological Diversity (CBD) — RSS directory | Biodiversity, biosafety, notifications, reports, meetings | Official RSS directory advertises daily headlines, latest news, latest notifications, final reports, upcoming meetings, biosafety and related feeds | Feed directory candidate; exact feed URLs must be extracted from the official page and individually validated |
| SRC-C005 | NOAA — RSS directory / general RSS | Ocean, coasts, ecosystems, water research, wildfires and environmental science; exclude weather forecasts and meteorological bulletins | Official directory identifies topic feeds and gives https://www.noaa.gov/rss.xml as a general feed; select only environmental research/ecosystem topics and exclude weather/forecast feeds | Feed candidate; select narrow topic feeds where possible to limit noise |
| SRC-C006 | UNFCCC — CDM RSS service | Climate mechanisms, project activities, validation/review and CER issuance | Official CDM RSS directory at https://cdm.unfccc.int/CDMNews/rss.html | Narrow feed candidate; not a substitute for the full UNFCCC news stream |
| SRC-C007 | UN News — Middle East Arabic feed | Arabic regional developments, including environment and humanitarian context | Candidate URL surfaced as https://news.un.org/feed/subscribe/ar/news/region/middle-east/feed/rss.xml; the exact feed URL was surfaced by a third-party feed directory, not independently verified from the official UN News feed directory in this review | Discovery-only pending official-domain verification and endpoint test |
| SRC-C008 | FAO Regional Office for Near East and North Africa — English news | Food systems, agriculture, land, water scarcity, livestock, plant health, regional science and capacity building | Official regional news page: https://www.fao.org/neareast/news/ | Official HTML candidate; feed URL not verified; no current adapter ingestion |
| SRC-C009 | FAO Regional Office for Near East and North Africa — Arabic news | Arabic regional coverage of agriculture, food systems and related opportunities | Official Arabic page: https://www.fao.org/neareast/news/ar | Official HTML candidate; feed URL not verified |
| SRC-C010 | UNEP — Calls for Proposals | Official calls and partner opportunities | https://www.unep.org/en/call-proposals lists UNEP calls for proposals | High editorial value; official HTML discovery surface, not RSS-eligible until a supported feed is confirmed |
| SRC-C011 | UNEP — Thematic Feeds | Climate, land, nature, biodiversity, pollution, reports and events | Official thematic feed directory: https://www.unep.org/en/whats-new/thematic-feeds | Feed directory candidate; individual feed URLs and formats must be confirmed |
| SRC-C012 | UNDP Arab States — regional portal/news centre | MENA regional environment, energy, resilience, youth, innovation, development and opportunities | Official regional portal: https://www.undp.org/arab-states | Official HTML candidate; no RSS endpoint verified |
| SRC-C013 | UNFCCC — News | Climate negotiations, statements, press releases, reports and policy developments | Official news listing: https://unfccc.int/news | Official HTML candidate; feed URL not verified; avoid adding unsupported scraper |
| SRC-C014 | WHO Eastern Mediterranean — regional portal and Virtual Health Sciences Library | One Health, environmental health, AMR, public health research and regional publications | Official regional portal: https://www.emro.who.int/; official library: https://vlibrary.emro.who.int/ | Official HTML/library candidate; API/feed contract and terms require separate review |
| SRC-C015 | International Agency for Research on Cancer (IARC) — RSS page | Cancer research, publications and scientific updates | Official RSS information page: https://www.iarc.who.int/cards_page/iarcrssfeeds/ | Feed candidate; current page did not expose a verified endpoint URL in this research pass |





| SRC-C081 | Libya | Ministry of Water Resources: https://www.mwr.gov.ly/ | Official Government of National Unity ministry portal for water resources; national water-sector policy and institutional announcements. | Ministry identity verified from its official portal. Use only official policy, programme, report, tender and opportunity publications; operational hydrological monitoring and raw water-series data are out of scope. |
| SRC-C082 | Libya | Libyan Authority for Heritage and Wildlife: https://lawhs.ly/en/about-us/ | Government authority established under Prime Minister Decision No. 130 of 2024 and operational from 19 May 2025; identifies national responsibility for natural heritage, wildlife and biodiversity conservation. | Official authority and mandate lead identified. National protected-area inventory, datasets, regional offices and data-access conditions remain to verify. |
| SRC-C083 | Mauritania | Ministry of Hydraulics and Sanitation: https://www.hydraulique.gov.mr/ ; official administrative services: https://www.procedures.gov.mr/fr/procedure/742 | National water-sector ministry. Government administrative services identify the Directorate of Hydraulics and Directorate of Hydrology and Dams as responsible for well/drilling and dam-related procedures; official ministry portal publishes water-sector information and infrastructure indicators. | Primary ministry and directorate lead verified. Use only official water-sector policies, programme notices, reports, tenders and opportunities; hydrological station datasets and raw monitoring series are out of scope. |
| SRC-C084 | Mauritania | Mauritania Biodiversity Clearing-House Mechanism: https://mr.chm-cbd.net/en/implementation ; CBD national focal-point directory: https://www.cbd.int/countries/nfp?country=mr | National biodiversity information and reporting portal. The country profile identifies Ministry of Environment directorates as CBD and protected-area focal points; the clearing-house describes national biodiversity strategy, reports, legislation and competent authorities. | National biodiversity discovery/clearing-house lead, not a substitute for a statutory regulator or primary field-data publisher. Verify currency of national reports, named authority ownership and reuse/access terms. |
| SRC-C085 | Morocco | National Agency for Water and Forests (ANEF): https://anef.ma/ ; agency mandate: https://anef.ma/agence ; biodiversity and protected areas: https://anef.ma/thematiques/biodiversite | Public institution established under Law No. 52-20 and operational from 1 January 2022; implements state policy for forests, biodiversity, protected areas, national parks, desertification and natural-resource protection. | National biodiversity/forest/protected-area authority identified. Separate ANEF policy/management information from individual protected-area datasets, research outputs and any permit or access-controlled records. |
| SRC-C088 | Tunisia | Ministry of Environment — Nature and Environment Protection: https://www.environnement.gov.tn/la-protection-de-la-nature-et-du-milieu | Official ministry legal and institutional information on wildlife, forests, national parks, natural reserves and marine/coastal protected areas, with relevant laws and decrees. | Primary policy/legal reference. Day-to-day protected-area management, forest operations, biodiversity monitoring datasets and access terms remain to map separately. |
| SRC-C089 | Djibouti | Ministry of Environment and Sustainable Development (MESD), Prime Minister's Office official mandate page: https://primature.gouv.dj/attributions-des-ministeres/ | Article 18 assigns the Ministry responsibility for national environmental policy/programmes, ecosystems and coastal protection, environmental standards and impact assessments, biodiversity regulation and environmental education. | Official mandate source. Direct ministry publication portal and exact report/opportunity channels remain to map; no collection endpoint is inferred. |
| SRC-C090 | Sudan | Ministry of Environment and Sustainability, Government of Sudan official announcement: https://sudan.gov.sd/رئيس-الوزراء-يطلع-على-سير-الاداء-بوزارة-البيئة-والاستدامة/ | Government reporting dated 10 December 2026 identifies the Minister and Ministry and describes its 2027–2037 strategic plan. HCENR remains a separate technical coordination/publication body (SRC-C064). | Current ministry identity confirmed from the official government portal. The Ministry's direct publication portal and legal allocation of responsibilities with HCENR require further verification. |
| SRC-C091 | Egypt | Ministry of Environment — Protected Areas portal: https://parks.moenv.gov.eg/ ; About: https://parks.moenv.gov.eg/about | Official Ministry portal dedicated to Egypt's natural protectorates; its regional pages organize protected areas and its About page states the Ministry's environmental-policy and biodiversity-conservation objectives and cites the protected-area legal framework. | Official protected-area discovery and conservation-programme surface. Treat as a separate ministry portal from EEAA; verify page ownership, terms, exact URLs and update cadence before any technical onboarding. |


## 3. Initial prioritization

### Priority A — validate first
1. UN Geneva press releases and meeting summaries: official RSS endpoints are directly linked from the UN Geneva RSS directory.
2. CBD: strong biodiversity and policy relevance; obtain exact official feed endpoints.
3. NOAA: useful environmental science coverage; prefer narrow topical feeds over the broad feed.
4. FAO NENA: strong MENA relevance and Arabic/English coverage, but feed support must be confirmed before implementation.
5. UNEP calls and thematic feeds: high-value opportunity and environmental coverage; confirm feed format and terms.

### Priority B — validate after the first staging pilot
- UN News Arabic Middle East feed (first verify from official UN News documentation).
- UNFCCC news and CDM feed family.
- UNDP Arab States regional portal.
- WHO EMRO and its Virtual Health Sciences Library.
- IARC scientific RSS service.

## 4. Overlap and ingestion policy

- Do not register broad and narrow feeds from the same institution without a documented coverage reason.
- UN Geneva Press Releases and All Press Items are potentially overlapping; measure overlap on fixtures or a controlled sample before selecting both.
- An institution may have several endpoints, but they must be separate endpoint records under one source identity where they represent distinct feeds.
- A source may be used for discovery while a primary source remains authoritative for consequential facts.
- Do not fetch entry links recursively. The current RSS/Atom worker captures the feed observation only.
- Candidate pages that lack an RSS/Atom contract must not be silently treated as feeds or scraped by the current collector.

## 5. Required onboarding evidence per candidate

Before creating a source/endpoint record:
1. Official ownership and canonical domain.
2. Exact RSS/Atom endpoint URL, if applicable, verified from the institution's own website.
3. Terms of use, robots policy, privacy, copyright and permitted reuse.
4. Adapter key, parser key and parser version from the reviewed allowlist.
5. Expected update cadence and conservative endpoint/host rate limits.
6. Named accountable source owner and reviewer.
7. Endpoint test evidence bound to the current config revision.
8. A documented reason for including the feed and a duplicate/overlap assessment.

## 6. Research references

- UN Geneva RSS directory: https://www.ungeneva.org/en/news-media/rss
- CBD RSS directory: https://www.cbd.int/rss/default.shtml
- NOAA RSS directory: https://www.noaa.gov/rss-feeds
- UNFCCC CDM RSS directory: https://cdm.unfccc.int/CDMNews/rss.html
- UN News candidate feed discovery page: https://feeder.co/discover/ab2a28f36f/news-un-org-en
- FAO NENA English news: https://www.fao.org/neareast/news/
- FAO NENA Arabic news: https://www.fao.org/neareast/news/ar
- UNEP Calls for Proposals: https://www.unep.org/en/call-proposals
- UNEP Thematic Feeds: https://www.unep.org/en/whats-new/thematic-feeds
- UNDP Arab States: https://www.undp.org/arab-states
- UNFCCC News: https://unfccc.int/news
- WHO EMRO: https://www.emro.who.int/
- WHO EMRO Virtual Health Sciences Library: https://vlibrary.emro.who.int/
- IARC RSS information: https://www.iarc.who.int/cards_page/iarcrssfeeds/

## 7. Acceptance status

This research document is complete as an initial candidate list. It does not satisfy source-governance approval, exact endpoint verification for all candidates, live connectivity tests, or staging pilot acceptance. Source activation remains disabled.


## 8. Additional regional environmental source tranche

The following official institutional surfaces extend the initial list beyond UN/global publishers. They are manual-discovery candidates unless an exact RSS/Atom endpoint is explicitly identified. No HTML scraper or new adapter is implied.

| ID | Country / coverage | Official source | Role and subject coverage | Access / disposition |
|---|---|---|---|---|
| SRC-C016 | European Union / Europe | European Environment Agency (EEA) — RSS feeds | Official European environmental reporting, indicators, publications, press releases and maps | Official RSS directory: https://www.eea.europa.eu/en/newsroom/rss-feeds . Individual feed URLs, terms and overlap require endpoint-level review. |
| SRC-C017 | Brazil | Ministry of Environment and Climate Change (MMA) — News | National biodiversity, climate, conservation, environmental policy, restoration, water and land news | Official Portuguese HTML discovery: https://www.gov.br/mma/pt-br/noticias . No feed contract assumed; preserve Portuguese originals and use a reviewed HTML adapter only if separately approved. |
| SRC-C018 | South Africa | Department of Forestry, Fisheries and the Environment (DFFE) — Media Releases | National biodiversity, conservation, forestry, fisheries, environmental policy and enforcement announcements | Official HTML discovery: https://www.dffe.gov.za/media-releases . No RSS/API verified in this pass. |
| SRC-C019 | South Africa | South African Government — Environment portfolio | Government-level environmental policy and agency discovery | Official institutional overview: https://www.gov.za/about-sa/forestry-fisheries-and-environment . Discovery context only; follow through to the responsible department for primary notices. |

### 8.1 Geographic coverage control

The source map contains environmental policy and opportunity publishers, biodiversity authorities, protected-area agencies, environmental regulators, research institutes and official report/call channels. Weather forecasts, meteorological services, climate bulletins, raw climate observations and operational monitoring feeds are excluded. Missing rows mean **not yet mapped**, not that an agency or source does not exist.

Priority follow-up regions: the remaining MENA national systems; West, East, Central and Southern Africa; South, East and Southeast Asia; Latin America; national European agencies beyond EEA; Canada and Mexico; Australia, New Zealand and Pacific island administrations.

### 8.2 Yemen national environmental authority leads (2026-12-13)

| ID | Country | Official source | Authority role | Access / disposition |
|---|---|---|---|---|
| SRC-C020 | Yemen | Ministry of Water and Environment: https://www.mwe.gov.ye/Default_E.aspx ; ministry mandate page: https://www.mwe.gov.ye/ministry/source_water.aspx | Official ministry portal contains an environment sector, reserves/environmental sites, laws/regulations, reports and an institutional description of the Ministry's environmental-protection, biodiversity, pollution-control, policy and coordination responsibilities. The current portal branding and territorial operating arrangements require reconciliation against current government/legal notices. | Official government discovery surface and mandate lead. Use environmental policy, legal notices, conservation, reports and programmes only; exclude raw water/environmental monitoring feeds. Verify exact publication paths and access terms before onboarding. |
| SRC-C021 | Yemen | Environment Protection Authority (EPA): https://epa-ye.org/ ; official national focal-point records: https://cdm.unfccc.int/DNA/DNA/view.html?CID=239 ; https://www.thegef.org/who-we-are/focal-points?filter=Y | EPA's direct portal publishes official environmental news, events, conservation and programme information. UNFCCC identifies EPA as Yemen's Designated National Authority, and GEF's current focal-point directory identifies its Acting Chairman as the Operational Focal Point (updated 17 September 2026). | Direct EPA publication surface and national authority identity verified. Separate it from the Ministry of Water and Environment; preserve Aden/Sana'a institutional and territorial context. No RSS/API, endpoint test or collection permission is inferred. |

These entries improve Yemen's authority map but do not establish a verified RSS/Atom feed or permission for collection. The MWE and EPA pages remain discovery-only until exact endpoint and access review.


## 9. Updated acceptance boundary

This document is a candidate inventory only. SRC-C016–SRC-C019 have not been endpoint-tested, terms-reviewed, assigned accountable source owners, registered in PostgreSQL, approved, or enabled. EEA's RSS directory is evidence that feeds are advertised, not evidence that a specific feed has passed SAM-2's transport/parser/security tests. Brazil and South Africa entries are HTML discovery surfaces and are not eligible for the current RSS/Atom-only collector without a separately reviewed adapter.


## 10. Pacific regional environment discovery tranche (2026-12-13)

| ID | Institution / official source surface | Coverage and relevance | Initial disposition |
|---|---|---|---|
| SRC-C022 | Secretariat of the Pacific Regional Environment Programme (SPREP): https://www.sprep.org/ | Regional intergovernmental environmental organisation supporting Pacific Island countries and territories on climate, biodiversity, pollution, ocean and environmental governance. | Regional discovery source; verify exact news/publication endpoints, terms, access and source-family overlap before onboarding. |
| SRC-C023 | SPREP Pacific Regional Information System (PRISMSS) country profiles: https://prismss.sprep.org/country-profiles | Country/territory environmental profiles and biodiversity/invasive-species context across Pacific members. | Structured discovery/reference surface, not assumed to be a feed or authoritative national policy endpoint; identify data provenance and update cadence. |
| SRC-C024 | Pacific Community (SPC): https://www.spc.int/ | Regional scientific and technical organisation publishing Pacific data, research, technical guidance and environmental/ocean-related information. | Regional discovery source; distinguish SPC technical outputs from national government policy and verify exact endpoints. |
| SRC-C025 | Pacific Islands Forum Secretariat: https://forumsec.org/ | Regional intergovernmental policy, climate and sustainable-development announcements. | Discovery-only; not a national regulator or environmental permit authority. |

SPREP, SPC and the Pacific Islands Forum have different mandates and membership boundaries. Their regional coverage must not be treated as complete national coverage. No feed endpoint, parser, access permission or source activation is established by these entries.


## 11. Central American environment discovery cross-check (2026-12-13)

| ID | Institution / official source surface | Coverage and relevance | Initial disposition |
|---|---|---|---|
| SRC-C027 | Costa Rica Ministry of Environment and Energy (MINAE): https://www.minae.go.cr/ | National environment and energy ministry. | Official national discovery lead; verify current sub-agency responsibilities, publication channels, terms and supported access method. |
| SRC-C028 | Guatemala Ministry of Environment and Natural Resources (MARN): https://www.marn.gob.gt/ | National environment and natural resources authority. | Official national discovery lead; verify current pages, environmental agency roles and any exact RSS/Atom endpoints. |
| SRC-C029 | Panama Ministry of Environment: https://www.miambiente.gob.pa/ | National environment authority and policy publication surface. | Official national discovery lead; verify current notices, datasets, access terms and exact supported endpoints. |

This is an initial environmental-authority cross-check only. It does not complete national biodiversity, protected-area, environmental-report, programme, competition, local-language or event coverage in these countries.


## 12. Belize, El Salvador, Honduras and Nicaragua environmental authority tranche (2026-12-13)

| ID | Country | Official source surface | Authority role and coverage | Initial disposition |
|---|---|---|---|---|
| SRC-C030 | Belize | Department of the Environment: https://doe.gov.bz/ | Statutory environmental regulator under the Ministry of Sustainable Development, Climate Change and Disaster Risk Management; pollution control, natural-resource conservation, environmental clearances and public environmental notices. | Official national HTML discovery surface. Current pages show online permitting and resource-library/news areas; no RSS/Atom endpoint or SAM-2 collection permission verified. |
| SRC-C032 | El Salvador | Ministry of Environment and Natural Resources (MARN): https://www.ambiente.gob.sv/ | National environmental policy authority; its official institutional mandate includes environmental governance, the Observatory of Threats and Natural Resources, water security, ecosystems and biodiversity. | Official current government portal with active news and scientific monitoring content. Treat as HTML discovery only until endpoint, terms and supported adapter are reviewed. |
| SRC-C033 | Honduras | Secretariat of Natural Resources and Environment (SERNA): https://serna.gob.hn/ | National environmental authority covering environmental licensing, forest management, water protection, biodiversity and climate-related directorates. | Official government portal and news surface; no RSS/Atom endpoint or automated access approval established. |
| SRC-C035 | Nicaragua | Ministry of Environment and Natural Resources (MARENA): https://www.marena.gob.ni/ | National environmental policy and regulatory ministry; publishes environmental notices, protected-area and biodiversity information, research-permit information and environmental publications. | Official current Spanish-language portal with active 2026 notices; HTML discovery only pending endpoint and access review. |

The four-country environmental-authority gap is materially reduced, but this tranche does not complete each country's hydrological sub-agencies, biodiversity/protected-area bodies, environmental data catalogues, local-language/community channels or event calendars. The Government of Belize e-library directory (https://www.edc.gov.bz/elibrary/site/contact) is retained as a cross-check for agency identity, not as the primary publisher. No endpoint has been tested by SAM-2, registered, or enabled.

## 13. North African Arab-state environmental authority and data-provider tranche (2026-12-13)

The following are national primary-source discovery records. Their roles are deliberately separated: policy ministry, environmental regulator, environmental data observatory and operational agencies are not interchangeable. These entries remain discovery candidates; no RSS/Atom/API endpoint or SAM-2 collection permission is inferred.

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C037 | Algeria | Ministry of Environment and Quality of Life: https://www.me.gov.dz/ | Current official ministry portal covering environmental policy, climate change, biodiversity, coastal/marine environment, waste and environmental legal framework; it identifies institutions under ministry supervision. | Primary national policy and publication lead. Identify each supervised agency and its exact legal role separately; no collection endpoint approved. |
| SRC-C038 | Egypt | Egyptian Environmental Affairs Agency (EEAA): https://eeaa.gov.eg/ ; reports: https://eeaa.gov.eg/Reports/Index ; notices: https://www.eeaa.gov.eg/Notification/Index ; Environmental Protection Fund support: https://www.eeaa.gov.eg/Service/68/144/index ; protected areas: https://www.eeaa.gov.eg/Topics/85/36/Details | Official government agency portal publishes environmental impact assessment services, environmental inspection/compliance, licensing, annual/state-of-environment reports, official notices, training and Environmental Protection Fund support information. The protected-area page publishes legal/protectorate materials and reports 31 declared natural protectorates as of 2025. | Primary environmental regulatory and official publication surface for the agency's remit. Use reports, notices, training and programme-specific support calls; exclude air-quality and other raw monitoring feeds. Track the responsible Ministry and separate protected-area portal SRC-C091 independently. |
| SRC-C039 | Libya | Ministry of Environment: https://environment.gov.ly/about-ministry/ | Official ministry page states that the ministry sets environmental policy and covers natural resources, pollution control, biodiversity and sustainable development. It explains that the former Environment General Authority was upgraded to a ministry by Cabinet Decision 67/2021. | Primary ministry and policy authority for the publishing government. Record the institutional transition; do not retain the former authority as a parallel current ministry without separate legal evidence. |
| SRC-C040 | Morocco | Ministry of Energy Transition and Sustainable Development — Department of Environment: https://environnement.gov.ma/fr/departement-de-l-environnement/contacts | Official ministry department lists climate and biodiversity, environmental assessment/control, circular economy/pollution and information-system functions. | Primary policy and departmental discovery surface. Confirm the current ministerial portal and each operational agency's own mandate. |
| SRC-C041 | Morocco | National Environmental Observatory (ONEM): https://www.environnement.gov.ma/fr/?id=173&view=article | Ministry-published mandate describes national environmental data and indicator collection, processing, decision-support and publication; regional observatories are also identified. | Environmental monitoring/data-provider candidate, not a statutory enforcement regulator. Verify current portal paths and dataset/update terms. |
| SRC-C042 | Morocco | National Laboratory for Pollution Studies and Monitoring (LNESP), via ministry contacts: https://environnement.gov.ma/fr/departement-de-l-environnement/contacts | Ministry directory identifies the laboratory as a national pollution studies and monitoring structure. | Technical monitoring/research body; distinguish its measurements and reports from ministry policy and enforcement decisions. |
| SRC-C043 | Tunisia | Ministry of Environment — institutional directory: https://www.environnement.gov.tn/annuaire | Current ministry directory, updated 22 May 2026, lists the ministry and supervised public institutions including ANPE, ANGED, APAL, CITET, ONAS and the National Gene Bank. | Primary institutional directory for the environmental portfolio; each supervised body is represented separately below to preserve mandate boundaries. |
| SRC-C044 | Tunisia | National Agency for Environmental Protection (ANPE): https://www.anpe.nat.tn/ | Ministry's institutional framework states that ANPE combats pollution and records environmental violations. | National environmental regulator/enforcement lead; verify current publication and data channels directly. |
| SRC-C045 | Tunisia | National Waste Management Agency (ANGED): https://www.anged.nat.tn/ | Ministry directory and institutional framework assign national waste-management programme and implementation responsibilities to ANGED. | Operational waste authority, not the general environmental regulator. |
| SRC-C046 | Tunisia | Coastal Protection and Planning Agency (APAL): https://www.apal.nat.tn/ | Ministry directory identifies APAL as the coastal protection/planning body, including marine and coastal protected-area responsibilities. | Coastal and marine conservation/management authority; map its coastal data and protected-area publications separately. |
| SRC-C047 | Tunisia | National Sanitation Office (ONAS): https://www.onas.nat.tn/ | Ministry identifies ONAS as the principal operator for wastewater sanitation infrastructure and action against water-pollution sources. | Water/wastewater operational agency; not the national hydrological service. |
| SRC-C048 | Tunisia | International Centre for Environmental Technologies of Tunis (CITET): https://www.citet.nat.tn/ | Ministry identifies CITET as a technical training and environmental-technology dissemination institution. | Technical capacity-building and environmental technology source; not a regulator. |
| SRC-C049 | Tunisia | National Gene Bank (BNG): http://www.bng.nat.tn/ | Ministry identifies BNG as responsible for evaluation and conservation of local, acclimatized and exotic genetic resources, including threatened and economically/ecologically important resources. | Biodiversity/genetic-resource conservation data candidate; confirm current data-publication and access policies. |
| SRC-C050 | Mauritania | National Observatory for Environment and Coast (ONEL): https://onel.gov.mr/ar/ | Official national observatory publishes environmental indicators, maps, databases and reports, and monitors climate, desertification, biodiversity, pollution and coastal systems. Its official page describes it as a public institution under the Ministry of Environment and Sustainable Development. | National environmental monitoring/data provider, not the ministry or a general enforcement regulator. Its 2023 official-gazette instrument and current site should be used to verify mandate and governance. |

**Coverage effect:** six North African Arab states now have direct official environmental policy, regulator or data-provider leads in this tranche. This does not complete national protected-area, biodiversity, local-language or climate-focal-point coverage, and does not establish any live endpoint or automated access permission.

## 14. Levant and Iraq Arab-state environmental authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C051 | Iraq | Ministry of Environment: https://moen.gov.iq/ | Official ministry portal publishes environmental approvals, CITES services, central environmental laboratory, air quality, biosafety, contaminated sites, nature reserves, climate change and environmental open-data/library resources. | Primary national policy/regulatory and environmental information surface. Separate operational data services and protected-area authorities as their mandates are verified. |
| SRC-C052 | Jordan | Ministry of Environment: https://moenv.gov.jo/Default/EN | Official ministry portal covers environmental policy, hazardous substances and waste, nature conservation, biodiversity and water resources; its e-services include environmental approvals and licensing. Use its reports, policies, programmes and opportunity notices; raw monitoring data are out of scope. | Primary national environmental policy and regulatory surface. Prioritize policy, reports, programmes, tenders and opportunities. |
| SRC-C053 | Lebanon | Ministry of Environment: https://moe.gov.lb/ | Official ministry portal publishes environmental news, circulars, protected-area information and environmental indicators. Its official organizational chart identifies environmental pollution control, natural-resource/ecosystem protection, environmental monitoring/statistics and environmental police/regional departments. | Primary ministry and regulatory coordination surface. Map protected-area, water, climate and waste bodies separately where legally independent. |
| SRC-C054 | Palestine | Environment Quality Authority (EQA): https://environment.ps/ | Official authority portal states that EQA is the Palestinian institution responsible for environmental monitoring and protection, pollution prevention, biodiversity, sensitive areas, environmental information, awareness and integration of environmental protection into national policy. | Primary national environmental authority and publication source. Prioritize official reports, calls, programmes, competitions, biodiversity and protected-area publications. |

**Syria handling (updated 2026-12-13):** the Ministry of Local Administration and Environment's direct official portal https://molae.gov.sy/ has now been opened and verified. It publishes ministry news, legal/legislative material, decisions/circulars, projects, tenders and official contact details; the homepage identifies the ministry and its remit for sustainable local and environmental development. This verifies the ministry publication surface, not the legal detail of every environmental directorate or the existence of machine-readable feeds. The Ministry of Higher Education and Scientific Research domain https://mohe.gov.sy/ did not load in the direct check; retain its official-domain lead but do not claim a verified current institution register.

**Coverage effect (updated 2026-12-13):** Iraq, Jordan, Lebanon, Palestine and Syria now have direct official environmental ministry/authority portals identified; Syria's MOLA&E portal was directly opened and checked in the later Syria/Asia tranche. This does not establish endpoint access approval or automated collection permission.

## 15. Gulf and Arabian Peninsula Arab-state environmental authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C055 | Bahrain | Supreme Council for Environment (SCE), Bahrain National Portal environmental licensing services: https://services.bahrain.bh/wps/portal/SCE_en | Government portal identifies SCE environmental licensing services and provides online environmental licence application routes. The official Bahrain government environment page describes SCE's national strategy, coordination and habitat/resource-protection mandate. | National environmental policy/licensing authority lead. Verify direct SCE publication and data endpoints; the government services portal is a discovery/transaction surface. |
| SRC-C056 | Kuwait | Environment Public Authority (EPA): https://epa.gov.kw/en-us/ | Official authority portal describes the EPA's environmental affairs remit and provides environmental violation inquiry, marine sample permits, natural-reserve maps, biodiversity, coastal/marine, waste, environmental research and policy channels. Exclude raw air-quality, pollution-monitoring and weather data. | National environmental authority and publisher of policy, reports, programmes, permits and opportunities. |
| SRC-C057 | Oman | Environment Authority: https://ea.gov.om/en/ | Official authority portal provides protected-area information, nature conservation, environmental assessment and permits, environmental research, programmes and annual reports. Exclude raw monitoring and weather data. | National environmental authority and publisher of reports, programmes, permits and conservation notices. |
| SRC-C058 | Qatar | Ministry of Environment and Climate Change (MECC): https://www.mecc.gov.qa/ | Official ministry department publishes environmental assessment and permitting mandate, including inspections, environmental permits, EIA and strategic environmental assessment approvals, standards and consultant registration. | National policy and environmental permitting/regulatory authority. Map official environmental reports, biodiversity/conservation programmes, research calls and public opportunities; exclude operational monitoring feeds. |
| SRC-C059 | Saudi Arabia | National Center for Environmental Compliance (NCEC): https://www.ncec.gov.sa/en/Pages/default.aspx | Official center states it was established in 2020 as an independent entity to monitor compliance with environmental laws and standards; its in-scope publication role is regulatory notices, environmental permits, compliance policy, reports and biodiversity/protected-area programmes. Exclude air-quality monitoring feeds and raw operational data. | National environmental compliance regulator. Keep separate from environment policy ministry and other national environmental centers. |
| SRC-C060 | United Arab Emirates | Ministry of Climate Change and Environment (MOCCAE), official UAE Government directory and ministry portal: https://www.moccae.gov.ae/en/home.aspx | UAE Government portal identifies MOCCAE as the federal ministry and links its official site; the ministry is the federal policy and coordination authority for environmental protection. | Federal policy authority. Map emirate-level environmental regulators, biodiversity/protected-area authorities, official reports, programmes and calls separately; do not treat MOCCAE as the only environmental regulator in every emirate. |

**Yemen handling:** the Ministry of Water and Environment (SRC-C020) and Environment Protection Authority (SRC-C021) now have direct official publication/mandate leads. Keep them as separate source identities: the Ministry is the policy/coordination authority, while EPA is the environmental authority with its own official portal and national focal-point roles. Yemen's institutional and territorial operating context still requires source-by-source validation; do not collapse the ministry, EPA, Aden-based environmental focal points or water authorities into one record.

**Coverage effect:** Bahrain, Kuwait, Oman, Qatar, Saudi Arabia and the UAE now have direct government/authority environmental leads. Yemen's existing candidates remain under verification. No endpoint has been tested by SAM-2 or authorized for collection.

## 16. Remaining African Arab-state environmental authority and focal-point tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C061 | Comoros | Ministry of Agriculture, Fisheries, Environment, Tourism and Handicrafts: https://minagripe.egouv.km/en/ ; Directorate-General of Environment and Forests (DGEF), official biodiversity focal-point register: https://www.cbd.int/countries/nfp?country=km ; national framework law: https://faolex.fao.org/docs/pdf/com11718.pdf | The official Union of the Comoros e-government portal links this ministry as a government institution and its official subsite. The ministry site identifies the combined agriculture/fisheries/environment portfolio. CBD national focal-point records identify DGEF under the ministry for biodiversity-related responsibilities; the environmental framework law identifies the national environment policy and DGEF role. | Official ministry publication surface and DGEF authority discovery lead. The portal's current publication freshness and the post-2025 legal/administrative structure require further verification; no data feed or endpoint is inferred. |
| SRC-C062 | Djibouti | Prime Minister's Office — official ministerial attributions, Article 18: https://primature.gouv.dj/attributions-des-ministeres/ ; Ministry of Environment and Sustainable Development (MESD) | The official Prime Minister's Office assigns MESD responsibility for national environmental policy and programmes, ecosystems/coastal protection, environmental standards and impact assessments, biodiversity regulation, and environmental education. UNEP/Adaptation Fund focal-point records corroborate the ministry's identity. | Official government mandate verified. A direct ministry publication portal and source-specific environmental report/opportunity channels remain to be mapped; no endpoint or collection permission is inferred. |
| SRC-C063 | Somalia | Ministry of Environment and Climate Change (MOECC): https://moecc.gov.so/ | Official federal ministry portal publishes environmental policy, environmental assessment, licensing, reports, programmes and conservation notices. Exclude weather, climate-observation and raw monitoring feeds. The Federal Government ministries directory identifies MOECC as a federal ministry established in August 2022. | Primary federal environmental policy/regulatory publication surface. Map federal/member-state environmental authorities and their reports, calls, competitions and conservation programmes. |
| SRC-C064 | Sudan | Higher Council for Environment and Natural Resources (HCENR): https://hcenr.gov.sd/ | The official Council portal publishes environmental reports, studies, laws, strategies, projects, tenders and service notices. Its October 2026 official notice describes the HCENR Secretary-General as the technical arm/partner of the Ministry of Environment and Sustainability. | National technical coordination and environmental publication source; keep distinct from the Ministry. Confirm the current legal allocation of policy, coordination and enforcement powers; do not infer that HCENR is the sole regulator. |

**Coverage effect:** Somalia has a direct federal environment ministry portal. Comoros, Djibouti and Sudan have official international focal-point or national-council leads, but their direct national environmental publication systems and current legal mandates require further verification. These records are discovery candidates only; no endpoint has been tested or enabled.


## 17. Syria and selected Asian national university/environment authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C065 | Syria | Ministry of Local Administration and Environment: https://molae.gov.sy/ | Direct official ministry portal opened successfully. Homepage publishes news, legal and legislative materials, ministry work/projects, decisions/circulars, agreements/projects, employment opportunities, tenders/announcements and ministry contact details. It identifies the Ministry of Local Administration and Environment and its sustainable local/environmental development remit. | Verified national ministry publication surface and policy discovery source. Environmental directorates, protected areas, biodiversity agencies, reports and opportunity channels remain separate mapping tasks. No machine feed or collection route inferred. |
| SRC-C066 | China | Ministry of Ecology and Environment (MEE): https://english.mee.gov.cn/ ; official Chinese portal: https://www.mee.gov.cn/ | Official English and Chinese ministry portals publish policy/news, laws, standards, annual environmental reports, marine ecosystem studies, biodiversity and conservation programmes. Exclude national air-quality forecasts/status, surface-water and seawater monitoring feeds, and raw environmental datasets. | Primary national policy and environmental-report/opportunity discovery source. Preserve Chinese originals and distinguish ministry policy publications from provincial authorities and specialist agencies. |
| SRC-C067 | Republic of Korea | Ministry of Climate, Energy and Environment (MCEE): https://eng.mcee.go.kr/ ; official Korean portal: https://www.mcee.go.kr/ | Official ministry portal identifies national environmental responsibilities and lists specialist bodies including the National Institute of Biological Resources (NIBR) and National Institute of Ecology. Use policy, biodiversity, conservation, reports and programme publishers; exclude climate, air/water monitoring feeds and raw time-series data. | Primary national environment policy and institutional discovery source. Register subsidiary bodies separately by mandate; do not onboard monitoring services. |
| SRC-C068 | Malaysia | Department of Environment (DOE): https://www.doe.gov.my/en/utama-english/ ; environmental quality system: https://eqms.doe.gov.my/ | Official DOE portal provides EIA public displays, annual/environmental quality reports, regulatory notices and environmental programme information. The linked APIMS, RQIMS and MQIMS air/river/marine monitoring systems and raw monitoring datasets are explicitly out of scope. | Primary national environmental regulator and publisher of official reports, notices and programmes; monitoring feeds are not active candidates. |

**Syria education verification note:** the Ministry of Higher Education domain https://mohe.gov.sy/ did not respond to the direct check. Ministry-originated recognition decisions for foreign institutions are discoverable as document copies and 2026 sector summaries exist, but these are not a substitute for a directly verified current national register of Syrian degree-awarding institutions. Keep the country partially mapped.

**Coverage effect:** Syria's direct environment-ministry publication surface is now verified. China, Republic of Korea and Malaysia have direct official environmental authority/data portals verified. This tranche is discovery only and does not test or enable any source endpoint.


## 18. Central Asia and Mongolia — national university/environment authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C069 | Kazakhstan | Ministry of Ecology and Natural Resources: https://www.gov.kz/org/ecogeo/about?lang=en | Official ministry portal defines its national mandate over environmental policy, waste, water, forestry, wildlife and specially protected natural territories. The ministry's environmental policy, biodiversity, forestry and protected-area mandate is relevant; use official reports, programmes, calls and conservation notices. | Primary environmental policy authority and official reports/opportunity publisher.  |
| SRC-C070 | Uzbekistan | National Committee on Ecology and Climate Change: https://gov.uz/en/eco/faq ; ECODATA announcement: https://gov.uz/en/migration/news/view/199584 | Official government portal identifies the national ecology/climate authority. Its institutional material describes responsibilities across ecology, water resources, geology, agriculture and forestry bodies; exclude hydrometeorological and raw monitoring services. The 28 July 2026 government notice confirms ECODATA, a national geospatial database for biodiversity, protected areas, water, forests, pastures and environmental monitoring, with seven modules and 60+ linked tables. | Primary environmental policy and biodiversity/opportunity discovery source. Distinguish the Committee, water ministry, forestry agency and ECODATA biodiversity platform; exclude hydrometeorological and raw monitoring services. Review public access and data-use terms before any technical integration. |
| SRC-C071 | Mongolia | Ministry of Environment and Climate Change (MECC): https://mecc.gov.mn/en/Policy%20and%20Priorities | Official ministry policy page identifies MECC as the central authority for environmental protection, pollution prevention, natural resources, biodiversity and green transition. | Primary national policy authority. Map official biodiversity/protected-area publications, environmental reports, programmes and opportunities; exclude weather, hydrology and raw monitoring systems. |

**Coverage effect:** Kazakhstan and Uzbekistan now have official environmental policy and national monitoring/data publication leads; Mongolia has a direct environmental ministry mandate portal. The monitoring providers and data systems are not interchangeable with the policy ministry, and no endpoint has been tested or enabled.


## 19. Uganda — national higher-education and environmental authority verification (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C072 | Uganda | National Environment Management Authority (NEMA): https://www.nema.go.ug/en/ ; institutional framework: https://www.nema.go.ug/en/institutional-framework/ ; National Environment Act 2019: https://nema.go.ug/sites/all/themes/nema/docs/National%20Environment%20Act%2C%202019%20%281%29.pdf | NEMA identifies itself as Uganda's principal statutory agency for coordinating, monitoring, regulating and supervising environmental management. Its institutional framework places it under the ministry responsible for environment (Ministry of Water and Environment) and distinguishes policy direction, NEMA, lead agencies and local authorities. The official portal exposes environmental licensing/permits through ELMIS, compliance and enforcement, environmental standards, wetlands and lakeshore policy. The National Environment Act 2019 provides the statutory basis and mandate. | Primary environmental regulator and licensing/compliance discovery source. Prioritize official reports, regulatory notices, calls, competitions, biodiversity and protected-area programmes. Review ELMIS terms and any public data endpoints before technical onboarding. |

**Coverage effect:** Uganda now has a directly verified national environmental regulator and statutory basis in addition to the previously identified NCHE university register. This is discovery/documentation only; no endpoint was tested by SAM-2 or enabled.


## 20. Active-scope and historical-record control (2026-12-13)

Only environmental sources relevant to the active scope are active coverage candidates: all 22 Arab states, East Asia, South Asia and Europe. The Pacific, Central America and other non-Arab African/Asian out-of-scope country sections remain historical references only; do not expand, refresh or count them toward current coverage. The existing candidate IDs remain stable. A repeated ID in an acceptance note or cross-reference is not a second candidate record; the canonical candidate is the row in section 2 or its explicitly identified later update.


## 21. Egypt — environmental reports, opportunities and protected-area publisher verification (2026-12-13)

The Egypt environmental discovery map is expanded using direct official Ministry/EEAA publication surfaces:

- **EEAA reports:** https://eeaa.gov.eg/Reports/Index publishes official reports including the State of the Environment in Egypt 2023 report (published 10 November 2025), the 2022 report and annual ministry achievement reports.
- **EEAA notifications:** https://www.eeaa.gov.eg/Notification/Index publishes official notices, requests for proposals/expressions of interest, project announcements, training notices and environmental programme opportunities. Each notice must be checked for issuer, audience, closing date and whether it is a procurement, training, grant or public event.
- **Environmental Protection Fund support:** https://www.eeaa.gov.eg/Service/68/144/index describes financial-support procedures, environmental priorities, programme conditions and application routes. Eligibility is programme-specific; do not present it as an unrestricted individual scholarship or grant.
- **Protected-area and biodiversity publishers:** EEAA's official protected-area page https://www.eeaa.gov.eg/Topics/85/36/Details lists 31 declared natural protectorates as of 2025 and links legal instruments and protected-area materials. The separate Ministry Protected Areas portal is recorded as SRC-C091; it presents protectorates by region and explains the Ministry's biodiversity and protected-area policy role.

**Disposition:** SRC-C038 remains the canonical EEAA source identity and now includes its reports, notices, training and environmental-support publication surfaces. SRC-C091 is a separate Ministry protected-areas portal. These are official HTML discovery candidates only; no RSS/Atom/API endpoint, SAM-2 transport test, terms approval, PostgreSQL registration, live collection or activation is claimed. Do not collect raw air-quality, weather, meteorological, hydrological or other operational monitoring data.


## 22. Afghanistan, Bhutan and Maldives — environmental authority and publication leads (2026-12-14)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C092 | Afghanistan | National Environmental Protection Agency (NEPA): https://www.nepa.gov.af/ ; policies and strategies: https://www.nepa.gov.af/showEnglishPage/9 ; about/mandate: https://www.nepa.gov.af/aboutus | NEPA identifies itself as the national environmental agency and publishes environmental policy, natural-heritage, conservation and programme information. Its policy index includes pollution control, waste management, biodiversity strategy and environmental/social impact assessment. | Primary national environmental policy/regulatory discovery source. Prioritize policy, biodiversity, conservation, protected-area, reports, calls and programme publications. Do not ingest weather, meteorological, air-quality monitoring or raw environmental time-series feeds. |
| SRC-C093 | Bhutan | National Environment Commission (NEC): https://nec.gov.bt/aboutus ; publications/reports: https://nec.gov.bt/publications/reports ; policies/plans: https://nec.gov.bt/publications/policies-plans-and-strategies ; National Biodiversity Centre: https://nbc.gov.bt/ | NEC states that it is the highest national decision-making and coordinating body for environmental protection and conservation; it publishes environmental policies, legislation and State of Environment reports and promotes environmental research. NBC is a separate biodiversity institution with national biodiversity platforms and strategy-monitoring material. | Primary environmental governance and publication lead; NBC is a separate specialist biodiversity/research publisher. Use reports, conservation, biodiversity, policy and programme content only; exclude weather and operational monitoring feeds. |
| SRC-C094 | Maldives | Ministry of Climate Change, Environment and Energy: https://environment.gov.mv/ ; official publications and opportunities are linked from the ministry portal. | The current ministry portal publishes environmental news, tenders, events, job opportunities, laws, publications, conservation projects, protected-area information, national initiatives and the Maldives Green Fund. The President's Office recorded the ministry's establishment under the 2026 administrative restructuring. | Primary environmental policy and official opportunity/publication discovery source. Use policy, conservation, biodiversity, protected-area, programme, tender, training and report content; exclude climate observations, early-warning, weather and operational monitoring data. |
| SRC-C095 | Maldives | Environmental Regulatory Authority (ERA): https://www.era.gov.mv/ | ERA identifies itself as the national regulatory and scientific body for environmental protection and conservation. Its official newsroom/resources expose publications, protected-area material and conservation guidance. | Separate national environmental regulator/scientific publisher; do not merge its identity with the Ministry. Review exact publication endpoints and access terms before any technical onboarding. |

**Coverage effect:** Afghanistan, Bhutan and Maldives now have direct environmental policy/regulatory publication leads, with separate biodiversity/regulatory roles retained where appropriate. These are discovery candidates only. No endpoint was tested by SAM-2, no source was inserted into PostgreSQL, and no live collection or activation is authorized.
