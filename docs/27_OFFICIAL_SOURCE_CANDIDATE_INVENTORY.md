# Initial Environmental Source Candidate Inventory — Research Baseline

**Document ID:** SRC-001  
**Status:** Research candidates only — none are registered, tested, approved, or enabled in SAM-2.  
**Research date:** 2026-12-12  
**Active geographic scope:** North Africa; the Middle East including the Levant; the Gulf and Arabian Peninsula; East Asia; South Asia; and all of Europe. Global institutional publishers may be retained where their material is relevant to these regions; country-level expansion outside the approved regions is not active. Arabic and English discovery; RSS/Atom adapters only in the current collector.

## 1. Purpose and non-activation rule

This inventory identifies official or primary institutional publishing surfaces for the Climate & Environment domain only. It is an initial environmental candidate list, not a complete source inventory for SAM-2's three-domain personal-intelligence scope. Education & Opportunities requirements are defined separately in [28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md](28_EDUCATION_AND_OPPORTUNITIES_INTELLIGENCE.md). The initial Scientific Research & Technology candidate tranche is documented separately in [54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md](54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md); it is not exhaustive. These surfaces may be evaluated for controlled onboarding. It is not a source approval, endpoint test, legal/terms review, or authorization to collect.

Every candidate must remain outside the active source registry until its owner, terms, robots policy, privacy, copyright, access method, endpoint URL, cadence, rate limits, and source-specific reviewer are documented. Where an official RSS/Atom URL has not been verified, the candidate is a discovery-only HTML page and is not eligible for the current collector.

No candidate in this document may be activated automatically. No source URL is to be fetched by production workers as a result of this inventory.

## 2. Candidate inventory

| ID | Institution / official source surface | Coverage and relevance | Access evidence found | Initial disposition |
|---|---|---|---|---|
| SRC-C001 | UN Geneva — Press Releases RSS | Global official UN press releases; multilingual UN information | Official RSS index links to https://www.ungeneva.org/news-media/press-releases-list/rss.xml | Feed candidate; exact endpoint still requires safe fixture/staging test and terms review |
| SRC-C002 | UN Geneva — Meeting Summaries RSS | Official UN meeting outcomes and institutional developments | https://www.ungeneva.org/news-media/meeting-summaries-list/rss.xml | Feed candidate; test and governance review required |
| SRC-C003 | UN Geneva — All Press Items RSS | Broad official UN Geneva press stream | https://www.ungeneva.org/news-media/press-items-list/rss.xml | Feed candidate; likely overlaps C001/C002; compare before onboarding to avoid duplicate coverage |
| SRC-C004 | Convention on Biological Diversity (CBD) — RSS directory | Biodiversity, biosafety, notifications, reports, meetings | Official RSS directory advertises daily headlines, latest news, latest notifications, final reports, upcoming meetings, biosafety and related feeds | Feed directory candidate; exact feed URLs must be extracted from the official page and individually validated |
| SRC-C005 | NOAA — RSS directory / general RSS | Climate, coasts, ocean, research, water, wildfires, weather and environmental science | Official directory identifies topic feeds and gives https://www.noaa.gov/rss.xml as a general feed | Feed candidate; select narrow topic feeds where possible to limit noise |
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


| SRC-C073 | Algeria | Office National de la Météorologie (ONM): https://www.meteo.dz/ | National meteorological service; official portal publishes weather forecasts, vigilance/warnings and climate information. Its official contact page identifies the climate/network and forecasting functions. | Official national service identified. Current pages are public HTML; no RSS/Atom/API contract, terms approval or SAM-2 endpoint test is established. Manual discovery only. |
| SRC-C074 | Algeria | Agence Nationale des Ressources Hydriques (ANRH): https://anrh.dz/missions/ ; products and data publications: https://anrh.dz/produits/ | Public scientific/technical institution responsible for hydrological and hydrogeological studies, national hydro-climatological monitoring networks, groundwater/surface-water and water-quality observation, and water/soil datasets and bulletins. | Strong official water-data provider lead. The agency states access to some data is governed by rules set by its supervisory administration; do not infer unrestricted bulk/API access. HTML/manual discovery only pending access review. |
| SRC-C075 | Egypt | Egyptian Meteorological Authority (EMA): http://www.ema.gov.eg ; WMO authority record: https://alertingauthority.wmo.int/authorities.php?recId=45 | WMO's Register of Alerting Authorities identifies EMA as Egypt's issuing organization, mandated to broadcast/exchange/distribute meteorological and environmental information and issue weather/marine forecasts and warnings. | National authority verified through WMO's official member register; the registered forecast URL uses HTTP and the CAP feeds are hosted on an external WMO/AWS distribution host. Verify the current official domain, redirect/TLS and feed ownership before any technical use. |
| SRC-C076 | Egypt | National Water Research Center (NWRC): https://nwrc.gov.eg/ ; Ministry of Water Resources and Irrigation mandate: https://www.mwri.gov.eg/mwri2/?lang=en&page_id=36440 | National water-research institution under the water-sector system; its official material describes hydrological research and a national surface-water monitoring network with more than 200 hydrological stations. The Ministry mandate includes monitoring water levels, discharges and water quality. | Official research/monitoring provider, not a substitute for the Ministry's regulatory/policy role. No public machine-readable endpoint or collection permission is established. |
| SRC-C077 | Libya | Libyan National Meteorological Centre (LNMC): https://lnmc.org.ly/index ; WMO authority record: https://alertingauthority.wmo.int/authorities.php?recId=86 | National meteorological issuing organization identified by WMO. Official LNMC portal publishes weather and marine forecasts, satellite imagery and daily/monthly/seasonal rainfall bulletins. | Official portal identified, but current data availability is intermittent: the portal reports some forecast data unavailable and the displayed observations have a last-update timestamp. Treat as manual discovery only; do not infer a stable feed/API. |
| SRC-C078 | Mauritania | Office National de la Météorologie (ONM): https://meteomauritanie.mr/ ; creation decree: https://meteomauritanie.mr/publications/d%C3%A9cret-de-création-de-loffice-national-de-la-météorologie-onm/ | Official ONM portal publishes its establishing decree and describes the ONM as a public administrative institution under the Ministry of Equipment and Transport, responsible for weather/climate observation, forecasting, dissemination, disaster prevention and national representation to WMO. | Direct national authority and legal-basis lead verified. Portal content is HTML/document discovery; exact data endpoints, terms and technical access remain untested. |
| SRC-C079 | Morocco | Direction Générale de la Météorologie (DGM): https://www.marocmeteo.ma/fr ; mission: https://www.marocmeteo.ma/fr/missions | Official DGM portal identifies the national meteorological directorate and its mandate for atmospheric and marine observation, climate records, forecasting and climate services. A 2026 Ministry of Finance climate-budget report also identifies DGM and the ministry's hydraulic directorate. | Official national service identified. The portal reported forecast-service unavailability during the research check; preserve the service identity but do not treat current data delivery as reliable or endpoint-tested. |
| SRC-C080 | Tunisia | Institut National de la Météorologie (INM): https://www.meteo.tn/fr ; institutional mandate: https://www.meteo.tn/fr/node/244 | Public non-administrative institution under the transport ministry, with official functions covering meteorological observation, forecasts, climatology, climate data bank, geophysics/seismology and public data/products. Current portal displays weather bulletins and monthly climate publications. | National authority and public information surfaces identified. No RSS/Atom/API contract, terms approval or SAM-2 endpoint test is established; manual discovery only. |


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

The source map now has initial national environmental leads for Brazil and South Africa and a regional EU environmental publisher, in addition to the existing UN, FAO, UNEP, CBD, NOAA, WHO EMRO and UNFCCC surfaces. This is not a complete national environmental inventory. Each country still requires a separate scan of environment/climate ministry, meteorological and hydrological service, biodiversity authority, protected-area agency, environmental regulator, research institute, official data portal, and local-language channels. Missing rows mean **not yet mapped**, not that an agency or source does not exist.

Priority follow-up regions: the remaining MENA national systems; West, East, Central and Southern Africa; South, East and Southeast Asia; Latin America; national European agencies beyond EEA; Canada and Mexico; Australia, New Zealand and Pacific island administrations.

### 8.2 Yemen national environmental authority leads (2026-12-13)

| ID | Country | Official source | Authority role | Access / disposition |
|---|---|---|---|---|
| SRC-C020 | Yemen | Ministry of Water and Environment: https://www.mwe.gov.ye/Default_E.aspx | National water/environment ministry portal with environment, reserves/sites, laws/regulations, water resources and environmental authority sections. | Official government discovery surface; verify current content paths, agency responsibility, terms, language and exact endpoints. |
| SRC-C021 | Yemen | Environment Protection Authority (EPA) and Climate Change Unit (CCU), identified in Yemen NDC 3.0: https://unfccc.int/sites/default/files/2026-11/Yemen%20NDC%203.0%202026.pdf | NDC identifies MWE, CCU and EPA as core national environmental/climate governance actors; EPA is the technical/operational arm and CCU the UNFCCC/Paris Agreement focal coordination hub. | Official UNFCCC-hosted national submission is authority evidence, not a collection endpoint. Find the current direct EPA/CCU official publication channels before onboarding. |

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

This is an initial Central American environment-authority cross-check only. It does not complete national meteorological, water, biodiversity, protected-area, climate-office, local-language or event coverage in these countries.


## 12. Belize, El Salvador, Honduras and Nicaragua environmental authority tranche (2026-12-13)

| ID | Country | Official source surface | Authority role and coverage | Initial disposition |
|---|---|---|---|---|
| SRC-C030 | Belize | Department of the Environment: https://doe.gov.bz/ | Statutory environmental regulator under the Ministry of Sustainable Development, Climate Change and Disaster Risk Management; pollution control, natural-resource conservation, environmental clearances and public environmental notices. | Official national HTML discovery surface. Current pages show online permitting and resource-library/news areas; no RSS/Atom endpoint or SAM-2 collection permission verified. |
| SRC-C031 | Belize | National Meteorological Service: https://nms.gov.bz/ | National meteorological service; official Government of Belize directory lists the service and its contact channel. | Official authority lead; current publication endpoints, data terms, update cadence and machine-readable access require direct verification. |
| SRC-C032 | El Salvador | Ministry of Environment and Natural Resources (MARN): https://www.ambiente.gob.sv/ | National environmental policy authority; its official institutional mandate includes environmental governance, the Observatory of Threats and Natural Resources, water security, ecosystems and biodiversity. | Official current government portal with active news and scientific monitoring content. Treat as HTML discovery only until endpoint, terms and supported adapter are reviewed. |
| SRC-C033 | Honduras | Secretariat of Natural Resources and Environment (SERNA): https://serna.gob.hn/ | National environmental authority covering environmental licensing, forest management, water protection, biodiversity and climate-related directorates. | Official government portal and news surface; no RSS/Atom endpoint or automated access approval established. |
| SRC-C034 | Honduras | Centre for Atmospheric, Oceanographic and Seismic Studies (CENAOS): https://cenaos.copeco.gob.hn/ | National meteorological/oceanographic/seismic monitoring and forecast service under the national risk-management authority; publishes forecasts, precipitation, temperature, hurricane tracking and model products. | Official operational information surface; endpoint stability, terms and data reuse conditions require review. |
| SRC-C035 | Nicaragua | Ministry of Environment and Natural Resources (MARENA): https://www.marena.gob.ni/ | National environmental policy and regulatory ministry; publishes environmental notices, protected-area and biodiversity information, research-permit information and environmental publications. | Official current Spanish-language portal with active 2026 notices; HTML discovery only pending endpoint and access review. |
| SRC-C036 | Nicaragua | Nicaraguan Institute of Territorial Studies (INETER): https://www.ineter.gob.ni/ | National scientific-technical institute publishing meteorological, hydrological, geological, geophysical, cartographic and territorial information; maintains monitoring and bulletin products. | Official national data and bulletin surface with recent December 2026 products; no RSS/API contract or collection permission inferred. |

The four-country environmental-authority gap is materially reduced, but this tranche does not complete each country's hydrological sub-agencies, biodiversity/protected-area bodies, environmental data catalogues, local-language/community channels or event calendars. The Government of Belize e-library directory (https://www.edc.gov.bz/elibrary/site/contact) is retained as a cross-check for agency identity, not as the primary publisher. No endpoint has been tested by SAM-2, registered, or enabled.

## 13. North African Arab-state environmental authority and data-provider tranche (2026-12-13)

The following are national primary-source discovery records. Their roles are deliberately separated: policy ministry, environmental regulator, environmental data observatory and operational agencies are not interchangeable. These entries remain discovery candidates; no RSS/Atom/API endpoint or SAM-2 collection permission is inferred.

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C037 | Algeria | Ministry of Environment and Quality of Life: https://www.me.gov.dz/ | Current official ministry portal covering environmental policy, climate change, biodiversity, coastal/marine environment, waste and environmental legal framework; it identifies institutions under ministry supervision. | Primary national policy and publication lead. Identify each supervised agency and its exact legal role separately; no collection endpoint approved. |
| SRC-C038 | Egypt | Egyptian Environmental Affairs Agency (EEAA): https://eeaa.gov.eg/ | Official government agency portal publishes environmental impact assessment services, environmental inspection/compliance, licensing, air-quality and environmental programmes. The current portal identifies its ministry-level government context. | Primary operational/environmental regulatory and service surface for the agency's remit. Track the responsible ministry and other agencies separately; verify each data product's access conditions. |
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

**Coverage effect:** six North African Arab states now have direct official environmental policy, regulator or data-provider leads in this tranche. This does not complete national meteorological, hydrological, protected-area, biodiversity, local-language or climate-focal-point coverage, and does not establish any live endpoint or automated access permission.

## 14. Levant and Iraq Arab-state environmental authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C051 | Iraq | Ministry of Environment: https://moen.gov.iq/ | Official ministry portal publishes environmental approvals, CITES services, central environmental laboratory, air quality, biosafety, contaminated sites, nature reserves, climate change and environmental open-data/library resources. | Primary national policy/regulatory and environmental information surface. Separate operational data services and protected-area authorities as their mandates are verified. |
| SRC-C052 | Jordan | Ministry of Environment: https://moenv.gov.jo/Default/EN | Official ministry portal covers climate change, environmental monitoring (air, water and soil), hazardous substances and waste, nature conservation, biodiversity and water resources; its e-services include environmental approvals/licensing and monitoring information. | Primary national policy and environmental regulatory/service surface. National meteorological and hydrological service records remain separate. |
| SRC-C053 | Lebanon | Ministry of Environment: https://moe.gov.lb/ | Official ministry portal publishes environmental news, circulars, protected-area information and environmental indicators. Its official organizational chart identifies environmental pollution control, natural-resource/ecosystem protection, environmental monitoring/statistics and environmental police/regional departments. | Primary ministry and regulatory coordination surface. Map protected-area, water, climate and waste bodies separately where legally independent. |
| SRC-C054 | Palestine | Environment Quality Authority (EQA): https://environment.ps/ | Official authority portal states that EQA is the Palestinian institution responsible for environmental monitoring and protection, pollution prevention, biodiversity, sensitive areas, environmental information, awareness and integration of environmental protection into national policy. | Primary national environmental authority and publication source. Verify separate meteorological, hydrological and protected-area data providers. |

**Syria handling (updated 2026-12-13):** the Ministry of Local Administration and Environment's direct official portal https://molae.gov.sy/ has now been opened and verified. It publishes ministry news, legal/legislative material, decisions/circulars, projects, tenders and official contact details; the homepage identifies the ministry and its remit for sustainable local and environmental development. This verifies the ministry publication surface, not the legal detail of every environmental directorate or the existence of machine-readable feeds. The Ministry of Higher Education and Scientific Research domain https://mohe.gov.sy/ did not load in the direct check; retain its official-domain lead but do not claim a verified current institution register.

**Coverage effect (updated 2026-12-13):** Iraq, Jordan, Lebanon, Palestine and Syria now have direct official environmental ministry/authority portals identified; Syria's MOLA&E portal was directly opened and checked in the later Syria/Asia tranche. This does not establish endpoint access approval or automated collection permission.

## 15. Gulf and Arabian Peninsula Arab-state environmental authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C055 | Bahrain | Supreme Council for Environment (SCE), Bahrain National Portal environmental licensing services: https://services.bahrain.bh/wps/portal/SCE_en | Government portal identifies SCE environmental licensing services and provides online environmental licence application routes. The official Bahrain government environment page describes SCE's national strategy, coordination and habitat/resource-protection mandate. | National environmental policy/licensing authority lead. Verify direct SCE publication and data endpoints; the government services portal is a discovery/transaction surface. |
| SRC-C056 | Kuwait | Environment Public Authority (EPA): https://epa.gov.kw/en-us/ | Official authority portal describes the EPA's environmental affairs remit and provides air-quality application, environmental violation inquiry, marine sample permits, natural-reserve maps, biodiversity, coastal/marine, waste, pollution monitoring, climate change and research channels. | National environmental authority and data/service publisher. Identify separate meteorological and water-data authorities. |
| SRC-C057 | Oman | Environment Authority: https://ea.gov.om/en/ | Official authority portal provides open environmental data, environmental indicators, protected-area information, nature conservation, climate affairs, pollution monitoring, environmental assessment and permits, environmental research and annual reports. | National environmental authority and primary data/service source; distinguish its regulatory and monitoring products from separate meteorological/water agencies. |
| SRC-C058 | Qatar | Ministry of Environment and Climate Change (MECC): https://www.mecc.gov.qa/ | Official ministry department publishes environmental assessment and permitting mandate, including inspections, environmental permits, EIA and strategic environmental assessment approvals, standards and consultant registration. | National policy and environmental permitting/regulatory authority. Verify ministry's other monitoring, climate, biodiversity and research channels. |
| SRC-C059 | Saudi Arabia | National Center for Environmental Compliance (NCEC): https://www.ncec.gov.sa/en/Pages/default.aspx | Official center states it was established in 2020 as an independent entity to monitor compliance with environmental laws and standards; publishes environmental permits, open data, branches and air-quality monitoring information. | National environmental compliance regulator. Keep separate from environment policy ministry and other national environmental centers. |
| SRC-C060 | United Arab Emirates | Ministry of Climate Change and Environment (MOCCAE), official UAE Government directory and ministry portal: https://www.moccae.gov.ae/en/home.aspx | UAE Government portal identifies MOCCAE as the federal ministry and links its official site; the ministry is the national policy and federal coordination source for climate/environment. | Federal policy authority. Map emirate-level environment agencies and federal data providers separately; do not treat MOCCAE as the only environmental regulator in every emirate. |

**Yemen handling:** existing Yemen environment leads remain in docs/27 and docs/30. The official biodiversity clearing-house and UNFCCC national-contact records identify the Environment Protection Authority (EPA), while the Ministry of Water and Environment is separately listed in official diplomatic/government contact material. Yemen's institutional and territorial operating context requires source-by-source validation; do not collapse the ministry, EPA, Aden-based environmental focal points or water authorities into one record.

**Coverage effect:** Bahrain, Kuwait, Oman, Qatar, Saudi Arabia and the UAE now have direct government/authority environmental leads. Yemen's existing candidates remain under verification. No endpoint has been tested by SAM-2 or authorized for collection.

## 16. Remaining African Arab-state environmental authority and focal-point tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C061 | Comoros | Directorate General of Environment and Forests (DGEF), Ministry responsible for Agriculture, Fisheries, Environment, Tourism and Crafts; official biodiversity focal-point register: https://www.cbd.int/countries/nfp?country=km | CBD's official national focal-point directory identifies DGEF and ministry officials for biodiversity, protected areas, biosafety and clearing-house responsibilities. The ministry and directorate structure is also documented in international environment-law references; national framework law 94-018 was amended in 2025. | National authority discovery lead only. The direct national ministry/agency publication portal and current legal mandate must be confirmed; do not use the treaty contact directory as a national data endpoint. |
| SRC-C062 | Djibouti | Ministry of Environment and Sustainable Development (MESD), designated authority and UNEP focal-point records: https://www.adaptation-fund.org/apply-funding/designated-authorities/ ; https://www.unep.org/ar/node/32717 | Adaptation Fund lists MESD as Djibouti's designated national authority; UNEP lists ministry environmental focal points. The ministry's mandate and current institutional identity are corroborated by official partner/government publications. | National policy authority discovery lead. Direct ministry website, legal mandate page and environmental data portals remain to be verified; no live source endpoint is approved. |
| SRC-C063 | Somalia | Ministry of Environment and Climate Change (MOECC): https://moecc.gov.so/ | Official federal ministry portal publishes environmental policy, climate information, adaptation planning, environmental assessment and licensing services. The Federal Government ministries directory identifies MOECC as a federal ministry established in August 2022. | Primary federal environment and climate policy/regulatory publication surface. Map federal member-state agencies and national meteorological/water services separately. |
| SRC-C064 | Sudan | Higher Council for Environment and Natural Resources (HCENR): https://hcenr.gov.sd/ | Official HCENR project portal identifies the Council's executive committee, chaired by its Secretary General, and includes wildlife protection, forestry, agricultural research and state-level environment representatives. UNEP lists HCENR as Sudan's national focal-point institution. | National environment/natural-resources coordination and protected-area discovery source. Verify current statutory mandate, ministry relationship, operational status and direct data channels before treating it as an enforcement regulator. |

**Coverage effect:** Somalia has a direct federal environment ministry portal. Comoros, Djibouti and Sudan have official international focal-point or national-council leads, but their direct national environmental publication systems and current legal mandates require further verification. These records are discovery candidates only; no endpoint has been tested or enabled.


## 17. Syria and selected Asian national university/environment authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C065 | Syria | Ministry of Local Administration and Environment: https://molae.gov.sy/ | Direct official ministry portal opened successfully. Homepage publishes news, legal and legislative materials, ministry work/projects, decisions/circulars, agreements/projects, employment opportunities, tenders/announcements and ministry contact details. It identifies the Ministry of Local Administration and Environment and its sustainable local/environmental development remit. | Verified national ministry publication surface and policy discovery source. Environmental directorates, protected areas, climate, meteorology, water and biodiversity agencies remain separate mapping tasks. No machine feed or collection route inferred. |
| SRC-C066 | China | Ministry of Ecology and Environment (MEE): https://english.mee.gov.cn/ ; official Chinese portal: https://www.mee.gov.cn/ | Official English and Chinese ministry portals publish current policy/news, laws, standards, environmental quality bulletins, national air-quality forecasts/status, surface-water and seawater quality monitoring, annual environmental reports, marine ecosystem reports and other datasets. MEE's mandate explicitly covers national environmental monitoring and climate policy. | Primary national policy, regulatory and environmental data discovery source. Preserve Chinese originals and distinguish ministry data products from provincial authorities and specialist agencies. |
| SRC-C067 | Republic of Korea | Ministry of Climate, Energy and Environment (MCEE): https://eng.mcee.go.kr/ ; official Korean portal: https://www.mcee.go.kr/ | Official ministry portal identifies responsibilities for climate change, air pollution, water resources, land/waste, ecosystems and health; lists National Institute of Environmental Research (NIER), National Institute of Biological Resources (NIBR), Greenhouse Gas Inventory and Research Center (GIR), National Institute of Ecology and related specialist bodies. | Primary national environment/climate policy and institutional discovery source. Register subsidiary bodies separately by mandate; map direct monitoring and data services before source onboarding. |
| SRC-C068 | Malaysia | Department of Environment (DOE): https://www.doe.gov.my/en/utama-english/ ; environmental quality system: https://eqms.doe.gov.my/ | Official DOE portal provides environmental quality monitoring, EIA public displays, data-sharing/reporting, annual and environmental quality reports, environmental data applications, and linked air (APIMS), river-water (RQIMS) and marine-water (MQIMS) monitoring systems. DOE describes a nationwide monitoring network and an Environmental Data Center. | Primary national environmental regulator and monitoring/data publisher. Review each system's access terms and data endpoint separately; no API, scraping permission or collector compatibility inferred. |

**Syria education verification note:** the Ministry of Higher Education domain https://mohe.gov.sy/ did not respond to the direct check. Ministry-originated recognition decisions for foreign institutions are discoverable as document copies and 2026 sector summaries exist, but these are not a substitute for a directly verified current national register of Syrian degree-awarding institutions. Keep the country partially mapped.

**Coverage effect:** Syria's direct environment-ministry publication surface is now verified. China, Republic of Korea and Malaysia have direct official environmental authority/data portals verified. This tranche is discovery only and does not test or enable any source endpoint.


## 18. Central Asia and Mongolia — national university/environment authority tranche (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C069 | Kazakhstan | Ministry of Ecology and Natural Resources: https://www.gov.kz/org/ecogeo/about?lang=en ; national environmental monitoring bulletins: https://www.gov.kz/org/ecogeo/activities/14830 | Official ministry portal defines its national mandate over environmental policy, waste, water, forestry, wildlife and specially protected natural territories. Government environmental bulletins document national monitoring of air, precipitation, water resources, soil, meteorology, radiation and transboundary pollution, with Kazhydromet identified as an operational monitoring provider. | Primary environment policy authority and official monitoring publication surface. Keep Kazhydromet and other specialist providers as separate source records once their endpoints and legal roles are individually reviewed. |
| SRC-C070 | Uzbekistan | National Committee on Ecology and Climate Change: https://gov.uz/en/eco/faq ; environmental monitoring: https://gov.uz/en/eco/activity_page/atrof-muhit-monitoringi ; ECODATA announcement: https://gov.uz/en/migration/news/view/199584 | Official government portal identifies the national ecology/climate authority. Its monitoring page describes the national environmental monitoring system and distributes responsibilities among the Committee, Hydrometeorological Service Agency, Water Resources, Geology, Agriculture and Forestry bodies. The 28 July 2026 government notice confirms ECODATA, a national geospatial database for biodiversity, protected areas, water, forests, pastures and environmental monitoring, with seven modules and 60+ linked tables. | Primary policy/monitoring coordination and biodiversity-data discovery source. Distinguish the Committee, Hydrometeorological Service Agency, water ministry, forestry agency and ECODATA platform. Review public access and data-use terms before any technical integration. |
| SRC-C071 | Mongolia | Ministry of Environment and Climate Change (MECC): https://mecc.gov.mn/en/Policy%20and%20Priorities | Official ministry policy page identifies MECC as the central authority for environmental protection, climate mitigation/adaptation, pollution reduction, natural resources and green transition. | Primary national policy authority. Direct operational monitoring, weather/hydrology, biodiversity and protected-area data systems remain to map; do not infer that the policy page itself is a data feed. |

**Coverage effect:** Kazakhstan and Uzbekistan now have official environmental policy and national monitoring/data publication leads; Mongolia has a direct environmental ministry mandate portal. The monitoring providers and data systems are not interchangeable with the policy ministry, and no endpoint has been tested or enabled.


## 19. Uganda — national higher-education and environmental authority verification (2026-12-13)

| ID | Country | Official institution / source | Verified role and evidence | Initial disposition |
|---|---|---|---|---|
| SRC-C072 | Uganda | National Environment Management Authority (NEMA): https://www.nema.go.ug/en/ ; institutional framework: https://www.nema.go.ug/en/institutional-framework/ ; National Environment Act 2019: https://nema.go.ug/sites/all/themes/nema/docs/National%20Environment%20Act%2C%202019%20%281%29.pdf | NEMA identifies itself as Uganda's principal statutory agency for coordinating, monitoring, regulating and supervising environmental management. Its institutional framework places it under the ministry responsible for environment (Ministry of Water and Environment) and distinguishes policy direction, NEMA, lead agencies and local authorities. The official portal exposes environmental licensing/permits through ELMIS, compliance and enforcement, environmental standards, wetlands and lakeshore management. The National Environment Act 2019 provides the statutory basis and mandate. | Primary environmental regulator and licensing/compliance discovery source. Ministry policy, water resources, meteorology, biodiversity and protected-area data providers remain separate mapping tasks. Review ELMIS terms and any public data endpoints before technical onboarding. |

**Coverage effect:** Uganda now has a directly verified national environmental regulator and statutory basis in addition to the previously identified NCHE university register. This is discovery/documentation only; no endpoint was tested by SAM-2 or enabled.


## 20. Active-scope and historical-record control (2026-12-13)

Only environmental sources relevant to the approved regions are active coverage candidates. The Pacific and Central American sections, the non-North-African African sections, and any other out-of-scope country records are historical references only; do not expand, refresh, or count them toward current coverage. The existing candidate IDs remain stable. A repeated ID in an acceptance note or cross-reference is not a second candidate record; the canonical candidate is the row in section 2 or its explicitly identified later update.
