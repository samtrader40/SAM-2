# Scientific Research & Technology — Initial Source Candidate Inventory

**Document ID:** SCI-TECH-SRC-001  
**Status:** Initial research candidates only — none are registered, endpoint-tested, approved for collection, or enabled.  
**Research date:** 2026-12-13  
**Active geographic scope:** all 22 League of Arab States members across Africa and Asia, plus East Asia, South Asia and all of Europe. Global scholarly services and cross-border funders may be retained where relevant to these regions; country-specific expansion outside the active scope is not active.  
**Language baseline:** Arabic and English discovery; Arabic-first reporting while preserving original titles, names, terminology, and source links.

## 1. Purpose and non-activation rule

This document establishes the first source-research tranche for SAM-2's Scientific Research & Technology coverage. It complements, and does not replace, the environmental candidate inventory (27), the Education & Opportunities source inventory (29), and the country/university coverage register (30).

The inventory deliberately separates:
- Primary funders and official research programme owners.
- Institutional research repositories and scholarly metadata services.
- Preprint services and publisher/repository feeds.
- Secondary scholarly discovery indexes.

A candidate appearing here is not an approved source, a tested endpoint, or permission to collect. No source URL is to be fetched by production workers because it appears in this document.

The current collection runtime is limited to its implemented RSS/Atom adapters. API, OAI-PMH, SPARQL, bulk-download, HTML, and authenticated portal candidates remain discovery-only until the relevant adapter, endpoint contract, licensing/access review, and source-specific tests are separately approved.

## 2. Candidate inventory

| ID | Official source / service | Coverage and value | Access surface / evidence | Initial disposition |
|---|---|---|---|---|
| SCI-C001 | NCBI PubMed | Biomedical and life-science literature metadata, citations, abstracts, and query-based discovery | PubMed search pages and NCBI E-utilities; PubMed can create query-specific RSS feeds. Official E-utilities base: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/ | High-priority discovery source. Query and feed definitions must be deliberately bounded; follow NCBI usage guidance and do not infer full-text reuse rights from metadata access. |
| SCI-C002 | PubMed Central (PMC) | Repository metadata and full text for the subset of articles whose licences permit reuse | Official PMC developer services: https://pmc.ncbi.nlm.nih.gov/tools/developers/; OAI-PMH, BioC, E-utilities and other documented services | Metadata/full-text candidate with strict per-article licence handling. Automated retrieval must use the documented services; no systematic scraping of article pages. |
| SCI-C003 | Europe PMC | Life-science literature metadata, abstracts, selected full text, preprints, and linked grant information | Official developer portal: https://dev.europepmc.org/developers; REST, OAI and bulk-download services | High-priority life-science discovery candidate. Confirm service-specific rate limits, data provenance, and article licence before storing or redistributing text. |
| SCI-C004 | NIH RePORTER | NIH and selected non-NIH federal research awards, funded organisations, project descriptions, and linked publications | Official API: https://api.reporter.nih.gov/ | Primary authority for the award records it administers. US-focused coverage; API adapter and bounded query policy required. Do not generalise its coverage to global grants. |
| SCI-C005 | CORDIS — European Commission | EU-funded research and innovation projects, organisations, results, and programme-level project discovery | Official services page: https://cordis.europa.eu/about/services; RSS feeds, search exports, SPARQL and open datasets | Primary institutional source for CORDIS project records. RSS is a possible first adapter candidate; test exact feed, pagination/updates, terms and overlap before onboarding. |
| SCI-C006 | arXiv | Preprints across physics, mathematics, computer science, quantitative biology and related fields | Official service: https://arxiv.org/; RSS/Atom and API documentation must be verified from arXiv's own help pages before endpoint selection | Discovery source for preprints, not a peer-review or publication-quality signal. Preserve preprint status and version history; do not describe a preprint as peer-reviewed. |
| SCI-C007 | bioRxiv | Biology preprints, including molecular biology, genomics, microbiology, immunology, bioinformatics and related fields | Official RSS directory: https://www.biorxiv.org/rss; official Atom feed service: https://connect.biorxiv.org/; metadata API: https://api.medrxiv.org/ | High-priority biology discovery candidate. Feeds expose recent preprints; retain preprint status, version, DOI and any later journal-publication relationship. |
| SCI-C008 | medRxiv | Health and medical-science preprints | Official RSS/Atom feed information: https://www.medrxiv.org/content/alertsrss and https://connect.medrxiv.org/; metadata API: https://api.medrxiv.org/ | Discovery-only. Clearly label preprints as not peer-reviewed; apply additional caution to clinical claims and do not treat them as medical guidance. |
| SCI-C009 | OpenAlex | Cross-disciplinary scholarly works, authors, institutions, sources and topics | Official API documentation: https://help.openalex.org/api/; API base: https://api.openalex.org | Secondary discovery/indexing source, not the issuing authority or publisher. Basic access is available without a key, but rate limits and key/budget rules must be reviewed before any integration. |
| SCI-C010 | NASA NSPIRES / NASA research proposal calls | NASA research announcements, proposal opportunities, and science/technology funding calls | NASA proposal information: https://www.nasa.gov/intelligent-systems-division/proposal-calls/; NSPIRES is the official NASA proposal system | Primary source for the specific NASA calls it administers. Discovery page is HTML; no current RSS/API contract assumed. Check eligibility and applicant/institution restrictions call by call. |
| SCI-C011 | Kuwait Foundation for the Advancement of Sciences (KFAS) — Research Grants | Fundamental/applied research, research infrastructure, policy research, and young-researcher support | Official grant overview: https://www.kfas.org.kw/research/grants; research portal: https://research.kfas.org.kw/ | High-priority MENA institutional funding source. Confirm each programme's eligible applicant, institutional affiliation, geography, deadline, and current call rules. |
| SCI-C012 | Saudi Research, Development and Innovation Authority (RDIA) — Funding | Saudi research grants, basic science, applied research, technology development, and innovation support | Official funding portal: https://rdia.gov.sa/en/programs/funding/ | High-priority MENA primary funder source. Eligibility and submission conditions vary by programme; endpoint is currently an HTML discovery surface. |
| SCI-C013 | Saudi National Institute of Health (Saudi NIH) — Grants | National health research funding and related grant policies, forms and programme information | Official grants page: https://snih.gov.sa/en/our-services/grants/ | MENA health-research funding candidate. Verify the exact grant programme, applicant type, institutional requirements, and current call before reporting eligibility. |
| SCI-C014 | Qatar University — Office of Research Support | Institutional research funding guidance and signposting to Qatar-based and external funders, including QRDI programmes | Official grants and funding page: https://www.qu.edu.qa/en-us/Research/offices/research-support/grants-and-funding/ | Institutional discovery source, not the primary authority for every external call. Follow each programme to the named funder and official call document. |
| SCI-C015 | Qatar Research, Development and Innovation Council (QRDI) programmes | Academic research, national-priority research, graduate research sponsorship, technology development and innovation calls | Initial programme discovery through official university/funder references; QRDI call ownership and exact canonical pages require a separate direct verification pass | Priority MENA candidate family. Do not register a guessed endpoint or treat a university summary as the authoritative call. Verify the current QRDI domain, call documents and application route first. |

## 3. Initial prioritization

### Priority A — validate first
1. PubMed / NCBI E-utilities and Europe PMC for biomedical and molecular-life-science metadata.
2. CORDIS for official European research and innovation projects, beginning with its documented RSS service.
3. bioRxiv and medRxiv for recent preprint discovery, with explicit non-peer-reviewed labelling.
4. KFAS and Saudi RDIA for MENA research-funding discovery.
5. NIH RePORTER for official US federal award records and linked publications.

### Priority B — validate after the first controlled tests
- arXiv for computer science, AI, quantitative biology, physics and mathematics.
- OpenAlex as a secondary cross-disciplinary index, with source provenance retained.
- NASA NSPIRES for research announcements and proposal opportunities.
- Saudi NIH and Qatar-based institutional/QRDI funding routes after the primary programme pages are verified.

## 4. Source authority and research-quality safeguards

- A funder, grant administrator, university, research institute, publisher, or programme owner is authoritative only for the records it actually issues or administers.
- Scholarly indexes (including OpenAlex) are discovery and metadata services; they do not replace the publisher, repository, funder, or institution for consequential claims.
- Preprint services are not peer-review certification. Preserve preprint status and version; do not imply peer review, clinical validation, or consensus.
- PubMed and Europe PMC records are bibliographic/metadata records. Full-text access and reuse depend on the relevant repository and article licence.
- A grant record is not proof that a new funding call is open. Verify the current call, cycle, eligibility, budget, deadline, and official submission route.
- A paper's abstract, title, or indexed keywords are not sufficient evidence for strong causal, clinical, or policy claims.
- Conflicting records remain conflicted and require human review; do not silently resolve material differences using an aggregator.

## 5. Required onboarding evidence per candidate

Before creating an active source or endpoint record, capture:
1. Source owner, canonical domain, authority tier, geographic scope, and record families.
2. Exact endpoint URL and protocol (RSS, Atom, REST, OAI-PMH, SPARQL, bulk data, or manual HTML discovery).
3. Official documentation linking the endpoint to the source owner.
4. Terms, licence, copyright, privacy, robots/access policy, authentication, and permitted storage/reuse.
5. Rate limits, request identification requirements, pagination, update cadence, response-size bounds, and failure behaviour.
6. Adapter/parser key and version from the reviewed allowlist; unsupported formats remain manual/reviewer-assisted.
7. Source-specific tests for redirects, TLS/DNS/IP safety, content type, timestamps, identifiers, pagination, and deduplication.
8. Accountable source owner/reviewer and explicit source lifecycle approval.
9. Evidence of primary-source traceability for every consequential claim.

## 6. Taxonomy and scope gaps to resolve separately

The existing taxonomy includes general research/publication item types but its initial topic-domain set is weighted toward environmental coverage. It does not yet provide a complete cross-disciplinary map for molecular biology, biotechnology, genomics, microbiology, AI, machine learning, computational biology, data science, robotics, and other technology areas.

This inventory does not create new taxonomy values. A separate taxonomy-gap proposal must map candidate subject areas to existing domains, identify genuine gaps, assess database/reporting compatibility, and follow the taxonomy change-control process before any new topic-domain or subtopic is implemented.

## 7. Geographic coverage gaps

This is an initial global service inventory with a limited MENA funding tranche, not a country-by-country research map. Further research is required for:
- Yemen and the wider Arabian Peninsula.
- Jordan, Lebanon, Iraq, Palestine, Egypt, Morocco, Tunisia, Algeria and other MENA systems.
- African national research councils and public research institutes.
- South, East and Southeast Asian science agencies and research councils.
- Latin American research funders and repositories.
- European national research councils and institutional repositories beyond EU-level CORDIS.
- North American agencies beyond NIH and NASA.
- Oceania and Pacific research systems.

No country is excluded because it is absent from this first tranche. Record mapped, verified, access-tested, approved and enabled states separately.

## 8. Research references

- NCBI E-utilities Quick Start: https://www.ncbi.nlm.nih.gov/books/NBK25500/
- NCBI E-utilities In-Depth and usage guidance: https://www.ncbi.nlm.nih.gov/sites/books/NBK25499/
- PMC developer services and reuse restrictions: https://pmc.ncbi.nlm.nih.gov/tools/developers/
- Europe PMC developer resources: https://dev.europepmc.org/developers
- NIH RePORTER API: https://api.reporter.nih.gov/
- CORDIS services and reuse information: https://cordis.europa.eu/about/services
- bioRxiv RSS: https://www.biorxiv.org/rss
- bioRxiv Atom feeds: https://connect.biorxiv.org/
- medRxiv RSS/Atom feed information: https://www.medrxiv.org/content/alertsrss
- medRxiv machine-access and text/data-mining policy: https://www.medrxiv.org/tdm
- bioRxiv/medRxiv metadata API: https://api.medrxiv.org/
- OpenAlex API reference and authentication: https://help.openalex.org/api/ and https://help.openalex.org/api/authentication/
- NASA research proposal calls: https://www.nasa.gov/intelligent-systems-division/proposal-calls/
- KFAS research grants: https://www.kfas.org.kw/research/grants
- KFAS research portal: https://research.kfas.org.kw/
- Saudi RDIA funding: https://rdia.gov.sa/en/programs/funding/
- Saudi NIH grants: https://snih.gov.sa/en/our-services/grants/
- Qatar University research grants and funding: https://www.qu.edu.qa/en-us/Research/offices/research-support/grants-and-funding/

## 9. Acceptance status

This document is complete as an initial candidate tranche only. It does not establish exhaustive global coverage, exact endpoint verification for every candidate, terms/licence approval, adapter implementation, live connectivity tests, staging acceptance, or source activation. All candidates remain outside the active source registry until the mandatory onboarding evidence is complete.

**Next research step:** expand the MENA and country-level research-agency map, verify the QRDI primary call pages and official arXiv API/feed documentation, then select a small RSS/API pilot only after adapter and governance readiness are separately approved.


## 10. MENA national research-system expansion — verified institutional leads

This tranche adds institution-level discovery candidates based on official institutional pages reviewed on 2026-12-13. It is not a country-complete map, does not imply that a current call is open, and does not authorize registration or collection. Where an institution coordinates research policy or project administration rather than publishing a machine-readable call feed, retain it as an official HTML/manual-discovery candidate.

| Candidate ID | Country / coverage | Official institution / candidate | Evidence of role | Candidate surface | Current operational status |
|---|---|---|---|---|---|
| SRT-MENA-001 | Algeria | Directorate-General for Scientific Research and Technological Development (DGRSDT) | Official mandate covers national research policy implementation, university research, technological development, research evaluation, cooperation, infrastructure and research-programme financing. | https://www.dgrsdt.dz/en/about_dgrsdt | Official HTML/manual discovery; no feed/API verified |
| SRT-MENA-002 | Egypt | Science, Technology & Innovation Funding Authority / Science & Technology Development Fund (STDF) | Official grant documents describe its mandate to fund scientific research and technological development and provide programme-specific eligibility and funding rules. | https://stdf.eg/ | Official grant/call pages; endpoint and terms review required |
| SRT-MENA-003 | Jordan | Higher Council for Science and Technology (HCST) | Official department page states that it calls and evaluates R&D proposals and provides financial support to research and development projects. | https://hcst.gov.jo/en/node/196 | Official HTML/manual discovery; no feed/API verified |
| SRT-MENA-004 | Lebanon | National Council for Scientific Research – Lebanon (CNRS-L) | Official programme page describes annual research-grant calls for Lebanese universities and research centres; separate official pages list research programmes and doctoral grants. | https://cnrs.edu.lb/calls/research-programs-calls/ | Official HTML/manual discovery; call status must be checked per programme |
| SRT-MENA-005 | Morocco | National Centre for Scientific and Technical Research (CNRST) | Official calls page publishes project calls and eligibility/administrative requirements for Moroccan research institutions. | https://www.cnrst.ma/fr/21-appels-a-projets-en-cours | Official HTML/manual discovery; no feed/API verified |
| SRT-MENA-006 | Tunisia | National Agency for the Promotion of Scientific Research (ANPR) | Official agency page describes international project financial management, researcher support, project development and innovation-capacity services. | https://www.anpr.tn/ | Official HTML/manual discovery; distinguish agency services from issuer-owned calls |
| SRT-MENA-007 | Kuwait | Kuwait Foundation for the Advancement of Sciences (KFAS) | Official grants page lists fundamental/applied research, infrastructure, young-researcher and policy-research grant families. | https://www.kfas.org.kw/research/grants | Official HTML/manual discovery; eligibility and active cycles vary by programme |
| SRT-MENA-008 | Oman | Ministry of Higher Education, Research and Innovation — Block Funding Programme | Official programme page describes research, graduate-research and undergraduate-research grant categories and an RIMS submission route. | https://mohcsr.gov.om/moheri/bfp/ | Official programme page; confirm current application state and RIMS terms |
| SRT-MENA-009 | Saudi Arabia | Research, Development and Innovation Authority (RDIA) | Official national portal identifies RDIA as the national RDI authority; official guidebook describes basic-science, applied-research/technology and laboratory-rebuilding grant initiatives. | https://rdia.gov.sa/en/ | Official HTML/manual discovery; call-specific eligibility and cycle required |
| SRT-MENA-010 | United Arab Emirates | UAE Researcher Platform / Sandooq Al Watan | UAE government portal describes the platform as a national research-funding and researcher-support platform with fellowship, SWARD and grant programmes. | https://u.ae/en/about-the-uae/science-and-technology/scientific-research/researcher-platform | Official HTML/manual discovery; programme eligibility is scheme-specific |
| SRT-MENA-011 | Regional MENA | TWAS Grants for Transformative and Collaborative Research — MENA eligibility | Official TWAS page lists the programme's eligible MENA countries, including Algeria, Egypt, Iraq, Jordan, Lebanon, Libya, Morocco, Palestine, Syria, Tunisia and Yemen. This is a regional programme lead, not a national agency. | https://twas.org/subset/gtcr-mena | Official programme page; verify each call cycle and applicant conditions |

### 10.1 Coverage gaps retained explicitly

The following country systems remain unresolved in this research pass and must not be marked as having no research funder merely because a verified source was not found here:

- **Yemen:** the Ministry of Higher Education and Scientific Research and university research offices remain discovery leads; a current, authoritative national research-grant call platform and machine-readable endpoint were not verified in this pass.
- **Iraq:** ministry and university scientific-affairs pages are discovery leads; a central national funding programme with a current official call endpoint remains to be verified.
- **Palestine:** the Higher Council for Innovation and Excellence and the Ministry's research-science channels are institutional discovery leads; do not treat innovation-support material as proof of a general national research-grant programme.
- **Libya:** the Libyan Authority for Scientific Research is a candidate institution; its current official calls, authority scope, and accessible endpoint require verification.
- **Qatar:** QRDI Council and its programme families are important candidate leads; capture and verify the current official programme/call URLs and access terms in a separate pass before adding an endpoint.
- **Bahrain:** national research-funding authority status remains unresolved; do not infer absence of a funder from this inventory.
- **Syria, Sudan, Mauritania, Somalia, Comoros and other MENA/African systems:** country-level research-council and university coverage remains incomplete.

### 10.2 Research references and evidence limits

- DGRSDT official mandate: https://www.dgrsdt.dz/en/about_dgrsdt
- STDF official grant documentation: https://stdf.eg/web/download/349637
- HCST official project-management remit: https://hcst.gov.jo/en/node/196
- CNRS-L official research-programme calls: https://cnrs.edu.lb/calls/research-programs-calls/
- CNRST official calls: https://www.cnrst.ma/fr/21-appels-a-projets-en-cours
- ANPR official agency portal: https://www.anpr.tn/
- KFAS official grant programmes: https://www.kfas.org.kw/research/grants
- Oman official Block Funding Programme: https://mohcsr.gov.om/moheri/bfp/
- Saudi RDIA official portal: https://rdia.gov.sa/en/
- UAE government Researcher Platform page: https://u.ae/en/about-the-uae/science-and-technology/scientific-research/researcher-platform
- TWAS GTCR-MENA eligibility page: https://twas.org/subset/gtcr-mena
- Arab Council for Scientific Research (regional institutional directory; discovery context only): https://web2.fasrc.org/membership/
- DFG country/region partner overview (cross-check context, not a national-source authority): https://www.dfg.de/en/research-funding/funding-opportunities/countries-regions

This tranche improves the MENA institutional map but does not close the global or MENA coverage gap. Exact endpoints, legal/access terms, supported adapters, source-specific tests, accountable owners and approvals remain mandatory before source registration or activation.



| SRT-MENA-015 | Mauritania | Ministry of Higher Education and Scientific Research (MESRS), Directorate of Scientific Research and Innovation: https://www.mesrs.gov.mr/fr/directions | Official ministry directorate responsible for orienting and evaluating scientific research activities; the ministry also identifies a separate Directorate of Orientation, Scholarships and International Cooperation. | National research-system authority/coordination lead verified. No distinct competitive national research-funding portal, grant issuer or current call was confirmed in this pass. Do not classify the directorate as a grant funder without programme evidence. |


## 11. Global regional research-funder expansion

This tranche extends the initial MENA list with official research-funding and science-system anchors across Africa, Asia, Europe, the Americas and Oceania. It is intentionally an institutional map, not a claim that each country has one central funder or that each portal accepts foreign individual applications.

| ID | Country / region | Official institution / source | Role and evidence | Access / onboarding disposition |
|---|---|---|---|---|
| SRT-GLOBAL-001 | Ghana | Ghana National Research Fund (GNRF) — https://www.gnrf.gov.gh/ | National research and innovation funding; official portal publishes calls and programme conditions. | Official HTML discovery; current call pages and terms require endpoint review. |
| SRT-GLOBAL-002 | South Africa | National Research Foundation (NRF) — https://www.nrf.ac.za/funding/ | National research grants, postgraduate scholarships, postdoctoral, infrastructure and targeted funding programmes. | Official HTML discovery; application systems and applicant restrictions are scheme-specific. |
| SRT-GLOBAL-003 | Kenya | National Research Fund (NRF) — https://www.nrf.go.ke/funding-mechanisms-and-eligibility/; NACOSTI mandate — https://www.nacosti.go.ke/mandate-functions/ | NRF is the national research grant funder; NACOSTI coordinates priorities, regulates/accredits research and liaises with NRF. | Official funding-mechanism and statutory-role pages identified; exact calls, eligibility and endpoint access require source-specific review. |
| SRT-GLOBAL-004 | Nigeria | Federal Ministry of Innovation, Science and Technology — https://fmst.gov.ng/ | National STI policy and agency discovery lead. | Map programme owner and grant application system separately; no single call endpoint assumed. |
| SRT-GLOBAL-005 | Africa, multi-country | Science Granting Councils Initiative (SGCI) — https://sgci.africa/ | Network of national science-granting councils; official regional call platform demonstrates multi-country funding and council participation. | Regional discovery only; country/thematic eligibility and each national council's role must be checked per call. |
| SRT-GLOBAL-006 | India | Department of Science and Technology (DST) — https://www.dst.gov.in/offerings/call-for-proposals | Official national research and science-policy call catalogue. | Official HTML calls; each call's PI, host, nationality and submission requirements apply. |
| SRT-GLOBAL-007 | Pakistan | Higher Education Commission (HEC) Research & Development — https://www.hec.gov.pk/english/services/RnD/Pages/Research-Grants.aspx | Official catalogue of competitive research, technology transfer, mobility, innovation and research-support grants. | Official HTML catalogue; many calls are institution/PI based and require university endorsement. |
| SRT-GLOBAL-008 | Japan | Japan Society for the Promotion of Science (JSPS) — https://www.jsps.go.jp/english/e-programs/ | National research grants, KAKENHI, fellowships and international academic collaboration programmes. | Official programme catalogue; exact application rules and institutional route are scheme-specific. |
| SRT-GLOBAL-009 | Brazil | National Council for Scientific and Technological Development (CNPq) — https://www.gov.br/cnpq/pt-br/chamadas/abertas-para-submissao | National research grants and public calls. | Official calls; complement with CAPES and state-level FAP agencies; verify each edital and applicant route. |
| SRT-GLOBAL-010 | Germany | German Research Foundation (DFG) — https://www.dfg.de/en/research-funding/funding-opportunities/programmes | Broad national research-funding portfolio for individuals and institutions. | Official programme catalogue; many schemes require eligible German host/research institutions. |
| SRT-GLOBAL-011 | France | French National Research Agency (ANR) — https://anr.fr/fr/appels/ | National and transnational research project calls. | Official call catalogue; language, consortium and eligibility rules vary by call. |
| SRT-GLOBAL-012 | United States | National Science Foundation (NSF) — https://www.nsf.gov/funding | Science and engineering grants, cooperative agreements, fellowships and award discovery. | Official funding portal; most awards are institution/PI constrained, not individual international scholarships. |
| SRT-GLOBAL-013 | Canada | Canadian Institutes of Health Research (CIHR) — https://cihr-irsc.gc.ca/e/51605.html | Health-research funding opportunities and upcoming-call notices. | Official health-domain source only; not a national all-discipline research inventory. |
| SRT-GLOBAL-014 | Australia | Australian Research Council (ARC) — https://www.arc.gov.au/funding-research/applying-grant | National Competitive Grants Program and research-funding guidance. | Official funding guidance; ARC grants are made to eligible organisations, with submissions through their research offices. |
| SRT-GLOBAL-015 | New Zealand | Royal Society Te Apārangi — https://www.royalsociety.org.nz/what-we-do/funds-and-opportunities/ | Research funds, fellowships and science opportunities. | Official funding directory candidate; programme-level eligibility and endpoint review required. |
| SRT-GLOBAL-016 | Taiwan | National Science and Technology Council (NSTC) — https://www.nstc.gov.tw/ | National science and technology policy, research funding and international cooperation calls. | Official portal; specific English-language call and access surfaces require validation. |

### 11.1 Regional discovery controls and retained gaps

- **Africa:** the official SGCI directory now provides a 20-country sub-Saharan council cross-check and this inventory has added a substantial tranche of its members. Direct call authority remains to be checked for ministry/regulator members and countries outside SGCI; North, Central and other non-member African systems plus national university/research-institute sources remain incomplete.
- **Asia:** official research-funding anchors now include India, Pakistan, Japan, Taiwan, Singapore, Bangladesh, Nepal, Sri Lanka, Thailand, Vietnam, Philippines and Indonesia. China, Republic of Korea, Malaysia, Mongolia, Central Asia and additional national university/research institute systems remain country-level work items; do not infer that no national funder exists.
- **Europe:** Germany, France, Poland, Portugal, Romania, Spain and Türkiye now have national research-agency leads in addition to EU CORDIS. The United Kingdom, Italy, Netherlands, Nordics, Central/Eastern Europe, Balkans and smaller states still require separate national-council mapping. EU programmes do not replace national funders.
- **Americas:** Brazil, United States, Canada, Argentina, Colombia, Ecuador, Panama, Peru and Uruguay now have national authority leads. Chile, Mexico, other Central American states, state/provincial agencies remain to be mapped.
- **Oceania/Pacific:** Australia and New Zealand have official funding leads. Pacific island country/territory systems and regional university/research centres remain unresolved.
- **MENA:** Qatar QRDI, Iraq's national research management portal, Yemen's higher-education ministry and environmental authorities, and Bahrain's scholarship/university research channels are now mapped. Libya's national science/technology authority has unresolved legal establishment; Palestine's innovation-support role is not a general research grant authority. Bahrain and Yemen still lack a verified national competitive research-grant portal in this pass. Syria, Sudan, Mauritania, Somalia, Comoros and Djibouti require further national authority mapping.

### 11.2 Research taxonomy coverage

The source map must classify records across, at minimum: molecular biology; biotechnology and bioengineering; microbiology and infectious disease; genomics, sequencing and gene technologies; immunology and virology; medical and public-health research; agriculture and food systems; biodiversity and environmental science; climate and water; AI/ML and data science; bioinformatics/computational biology; robotics and engineering; materials/energy; social sciences and interdisciplinary policy. A source's broad science mandate does not imply that every discipline or opportunity is present in its calls.

### 11.3 Official evidence references and limits

- Ghana National Research Fund: https://www.gnrf.gov.gh/
- Kenya National Research Fund funding mechanisms: https://www.nrf.go.ke/funding-mechanisms-and-eligibility/
- Kenya NACOSTI statutory mandate: https://www.nacosti.go.ke/mandate-functions/
- South African NRF funding and 2026/2027 calls: https://www.nrf.ac.za/funding/ and https://www.nrf.ac.za/funding/nrf-call-for-proposals-for-funding-in-2026-and-2027/
- SGCI regional council network: https://sgci.africa/ and official matchmaking/call portal: https://call.sgci.africa/
- India DST calls: https://www.dst.gov.in/offerings/call-for-proposals
- Pakistan HEC research grants: https://www.hec.gov.pk/english/services/RnD/Pages/Research-Grants.aspx
- Japan JSPS programmes: https://www.jsps.go.jp/english/e-programs/
- Brazil CNPq open calls: https://www.gov.br/cnpq/pt-br/chamadas/abertas-para-submissao
- Germany DFG programmes: https://www.dfg.de/en/research-funding/funding-opportunities/programmes
- France ANR calls: https://anr.fr/fr/appels/
- United States NSF funding: https://www.nsf.gov/funding
- Canada CIHR upcoming opportunities: https://cihr-irsc.gc.ca/e/51605.html
- Australia ARC grants: https://www.arc.gov.au/funding-research/applying-grant
- New Zealand Royal Society Te Apārangi: https://www.royalsociety.org.nz/what-we-do/funds-and-opportunities
- Taiwan NSTC: https://www.nstc.gov.tw/

The links above establish official discovery/authority leads only. They do not establish that all pages are machine-readable, that an RSS/Atom endpoint exists, that collection is permitted, or that any particular call is open or eligible for a given applicant.
 
## 11. Additional verified regional council and programme leads (2026-12-13)

The following additions use official national portals or the official SGCI council directory. SGCI is used as an authoritative discovery and membership cross-check; a membership profile is not substituted for a council's own current grant-call endpoint.

| ID | Country / coverage | Official institution or programme | Authority role and evidence | Access / disposition |
|---|---|---|---|---|
| SRT-AFR-001 | Angola | Foundation for Scientific and Technological Development (FUNDECIT): https://www.fundecit.ao/submissao_projectos.aspx?id=13&menu=Submit_Project | Statutory public scientific and technological development foundation, created in 2021. Official portal publishes research-project calls (including Editais 1/2026 and 2/2026), scientific-publication support, conference participation and institutional-capacity funding. | Direct official project-submission page verified. Applicant/project roles require affiliation with eligible Angolan higher-education or R&D institutions; Edital 5/2026 conference-support application form is available, but its exact closing date must be confirmed from the official guide before displaying it as open. |
| SRT-AFR-002 | Botswana | Ministry of Tertiary Education, Research, Science and Technology — SGCI member directory: https://sgciafrica.org/science-granting-councils/ | National policy/coordination lead for tertiary education, research and science. | Not to be treated automatically as a standalone competitive grant fund; map current ministry programmes and national university funding. |
| SRT-AFR-003 | Burkina Faso | Fonds de Soutien à l’Éducation et à la Recherche (FOSER), research and innovation window (ex-FONRID): https://foser.bf/guichets/recherche-innovation ; calls: https://foser.bf/guichets/recherche-innovation/appels-a-projets | National fund created in 2025 by merging FONER, FONRID and FAFPA into one fund with three distinct financing windows. The research window funds projects for researchers, innovators and research institutions. | Official current portal verified. The 2026 research-development call was restricted to multidisciplinary multi-institutional consortia and closed 9 December 2026; the research window currently lists zero open calls. Do not treat the separate student-allocation window as a research grant. |
| SRT-AFR-004 | Côte d’Ivoire | Fonds pour la Science, la Technologie et l’Innovation (FONSTI): https://fonsti.org/ ; applied research calls: https://fonsti.org/appels_a_projets/recherche-appliquee/ ; current-call index: https://fonsti.org/nos-appels-a-projets/ | National research and innovation funding body established by Ordinance No. 2018-593; publishes competitive research-project calls and application documents. | Official fund and call surfaces verified. Applied-research documents were updated 21 August 2026; the current-call listing is dynamically rendered, so the active status of each call must be rechecked before presenting it as open. Applicants are research teams affiliated with national higher-education/research institutions; international partners may participate only under the specific call rules. |
| SRT-AFR-005 | Ethiopia | Higher Education, TVET & Research–Industry Innovation Linkage System (HETRIIL), Ministry of Education: https://hetriil.moe.gov.et/hetriil/research-calls | Official Ministry of Education network portal publishing research calls from universities, industry and partners; it is an opportunity-discovery aggregator, not itself the grant issuer. | Direct government-hosted portal verified with 41 research-call records. Listings include incomplete titles and some apparently stale deadlines; verify each issuer, date, eligibility and application URL before ingestion or display. National research-funder authority remains unresolved in this pass. |
| SRT-AFR-006 | Malawi | National Commission for Science and Technology (NCST): https://ncst.mw/ ; grants portal: https://www.grants.ncst.mw/ ; Small Grants Scheme: https://ncst.mw/ncst-small-grants-scheme/ | Statutory national science and technology coordination body administering the Science and Technology Fund and research/innovation grant programmes. Its Small Grants Scheme includes Master's/doctoral dissertation research, travel and research-dissemination support aligned with national priorities. | Official grant portal and scheme pages verified. The portal showed zero active calls; the PPP research call closed 4 December 2026. Applicant, institutional affiliation and national-priority requirements apply; this is not a general foreign-student scholarship. |
| SRT-AFR-007 | Mozambique | Fundo Nacional de Investigação (FNI): https://fni.gov.mz/ ; official call/event portal: https://eventos.fni.gov.mz/ ; service catalogue: https://fni.gov.mz/tempo-atendimento-servicos/ | National research fund financing scientific research, innovation, technology transfer and some Master's/doctoral thesis work for public/private research-oriented entities. | Direct official FNI pages verified. 2026 innovation/technology-transfer calls closed 23 August and 30 October 2026; the SGCI multilateral call closed 25 September 2026. Applicant must be based in Mozambique and affiliated with an eligible research or higher-education institution under the call. |
| SRT-AFR-008 | Namibia | National Commission on Research, Science and Technology (NCRST): https://www.ncrst.na/ ; calls: https://www.ncrst.na/calls/ ; grants management: https://gms.ncrst.na/ ; Research Fund FAQ: https://www.ncrst.na/about-ncrst/faqs/ | Statutory national commission administering the National Research, Science and Technology Fund under the Research, Science and Technology Act, 2004. Its grant families include research projects, young/independent researchers and postgraduate research support. | Direct official fund and grant portal verified. Grants portal showed zero active calls; the public calls page lists 2027 Research Excellence Award nominations and journal call-for-papers, which are not equivalent to an open research grant. NCRST advertises calls annually subject to available funding; no unsolicited application should be assumed accepted. |
| SRT-AFR-009 | Nigeria | Tertiary Education Trust Fund: https://tetfund.gov.ng/ | Public tertiary institution intervention and project funding body; institutional funding, not an individual international scholarship. | Official national site; separate eligible institutions, calls and research support schemes. |
| SRT-AFR-010 | Rwanda | National Council for Science and Technology (NCST): https://www.ncst.gov.rw/ ; National Research and Innovation Fund (NRIF) / RIGMS: https://rigms.ncst.gov.rw/ | Statutory national council managing the NRIF and competitive research/innovation grant schemes in national priority areas including life and health sciences, food security, digital services, energy and climate resilience. | Direct official council and grant-system links verified. The Transition-to-Scale call published 10 November 2026 closed its EOI on 7 December 2026; the climate-resilience call closed 7 October 2026. No current open deadline was confirmed in this pass. Calls require eligible Rwanda-based institutional leads. |
| SRT-AFR-011 | Senegal | Ministry of Higher Education, Research and Innovation (MESRI), Directorate for Financing Scientific Research and Technological Development (DFRSDT): https://mesrisenegal.sn/page/la-direction-du-financement-de-la-recherche-scientifique-et-du-developpement-technologique | Official ministry directorate responsible for diversifying research finance, managing mobilized research resources, coordinating the President's Science Prize and coordinating competitive calls for ministry research funds; ministry portal links the FIRST research-funding mechanism. | Direct official ministry mandate verified. The 2026 SGCI multilateral call managed by DFRSDT closed 25 September 2026. Distinguish the ministry's competitive research funds from external calls administered through its platform. |
| SRT-AFR-012 | Sierra Leone | Ministry of Technical and Higher Education (MTHE) and National Science, Technology and Innovation Council (NSTIC): https://www.mothe.gov.sl/2026/02/02/mthe-nstic-review-grant-funded-research-projects-as-studies-near-completion/ | MTHE is the national policy ministry; NSTIC is the national STI council. The ministry documents five research/innovation projects supported by grants secured through NSTIC and funded by the African Centre for Technology Studies (ACT). | Direct ministry evidence confirms council coordination and external grant mobilization, not a standalone national grant fund. Do not label ACT-supported projects as domestically financed by the government. Current national competitive-call portal remains unverified. |
| SRT-AFR-013 | Tanzania | Tanzania Commission for Science and Technology (COSTECH): https://costech.or.tz/ ; National Information System for STI Research Grant Register: https://nissti.costech.or.tz/information-portal/grants-permits-rd/grant-register | National statutory commission coordinating and promoting research and technology development; through the National Fund for Science and Technology (NFAST), it supports research and innovation and publishes a public register of grant calls. | Official grant register verified. COSTECH's published procedures describe competitive research grants for Tanzanians attached to public/private research or higher-learning institutions; the reviewer call found during this pass closed in 2025. No current general open national research call was confirmed. |
| SRT-AFR-014 | Uganda | Uganda National Council for Science and Technology (UNCST): https://www.uncst.go.ug/ ; National Research Information Management System (NRIMS): https://research.uncst.go.ug/ | National science and technology coordination/regulatory council. NRIMS provides research registration/clearance, ethics and institutional services, and a grant-management/funding-application module. | Official council and platform verified. NRIMS showed zero active calls at verification; distinguish UNCST's regulatory/coordination role and platform from the actual funder named in each opportunity. |
| SRT-AFR-015 | Zambia | National Science and Technology Council (NSTC): https://www.nstc.org.zm/ ; Science, Technology and Innovation Youth Fund (STIYF): https://www.nstc.org.zm/index.php/science-technology-and-innovation-youth-fund-stiyf-page-layout-content/ | National science and technology council with a youth innovation funding programme for research, product development and commercialization. | Official programme page verified. STIYF eligibility is limited to Zambian youth aged 18–35 with a valid national registration card; calls are described as annual, with up to ZMW 1,000,000 per project and typical duration 6–12 months. No currently open application deadline was verified. |
| SRT-AFR-016 | Zimbabwe | Research Council of Zimbabwe (RCZ): https://rcz.ac.zw/ ; research opportunities: https://rcz.ac.zw/opportunities.php ; Grants Management System: https://grants.rczgrants.org/ ; foreign researcher procedures: https://rcz.ac.zw/procedures_frc.php | Statutory national research coordination body; maintains a public opportunities catalogue, grants-management system, research database and foreign-researcher registration service. | Public opportunities page contains grant/funding, scholarship, call, event and vacancy categories; current visible items reviewed were mostly closed. Foreign researchers require prior RCZ registration and a Zimbabwean institutional affiliation; general registration fee is US$400, with separate field-specific ethics approvals. No currently open national research grant was confirmed. |
| SRT-AFR-017 | Botswana | Botswana Innovation Fund (BIF): https://bif.co.bw/ ; funding guidelines: https://bif.co.bw/funding-guidelines/ | Public-funded innovation grant facility supporting Botswana's private-sector product development, prototyping, validation and pre-commercialisation (TRL 4–8). It is an innovation-commercialisation fund, not a general national research council. | Official fund and eligibility pages verified. Eligible applicants are Botswana-domiciled private-sector companies; IP must reside in a Botswana-registered company and a valid tax clearance is required. The fund states that no call is open at verification. |
| SRT-AFR-018 | Senegal | National Agency for Applied Scientific Research (ANRSA): https://anrsa.sn/ ; opportunities: https://anrsa.sn/les-opportunites/ ; Sen-ReVaRT: https://anrsa.sn/sen-revart/ | Public agency under MESRI established by Decree 2008-513 (amended 2014); supports valorisation, transfer and commercialization of research, links research institutions with industry and maintains a cross-domain opportunity-discovery platform. | Official agency pages verified. Opportunities include third-party calls and scholarships, so the original award issuer controls eligibility. ForSciences 2026 exhibition call deadline is 16 December 2026; this is an event/exhibition call, not a research grant. Do not infer that ANRSA directly funds every listing. |
| SRT-AFR-019 | Togo | Ministry of Higher Education and Research: https://edusup.gouv.tg/ ; SGCI country profile: https://sgciafrica.org/council/ministry-of-higher-education-and-research-togo/ | National higher-education and research policy ministry. The national science and innovation funding mechanism is still being developed; a feasibility study has been conducted but the proposal has not been adopted. | Official ministry identity and SGCI system-status evidence verified. No operational national competitive research-fund portal or active grant issuer was confirmed. Retain as a policy/coverage lead, not as an active funder. |
| SRT-ASIA-001 | Sri Lanka | National Research Council — Investigator Driven Research Grants: https://www.nrc.gov.lk/index.php/investigator-driven-research-grants/ | Official national research grants; the page states eligibility is for researchers in public R&D organisations in Sri Lanka and advertises 2026 IDG material. | Primary grant page verified; not an individual foreign-student scholarship. Call dates, institution eligibility and endpoint tests are call-specific. |
| SRT-ASIA-002 | Thailand | National Research Council of Thailand (NRCT): https://en.nrct.go.th/hilghlight/detail/488 | Official NRCT funding programmes cover research, innovation, agriculture, AI/robotics and environment; proposal submission routes through NRIIS. | Current 2026 official funding description identified; exact NRIIS endpoints, schemes and applicant eligibility need separate validation. |

### 11.1 SGCI regional coverage cross-check

The official SGCI council directory and its current alliance overview identify 20 participating sub-Saharan African countries: Angola, Botswana, Burkina Faso, Côte d’Ivoire, Ethiopia, Ghana, Kenya, Malawi, Mozambique, Namibia, Nigeria, Rwanda, Senegal, Sierra Leone, South Africa, Tanzania, Togo, Uganda, Zambia and Zimbabwe. This list is used to prevent country omissions in the African research-council workstream. SGCI membership does not mean every member is a national competitive grant agency: some entries are ministries, regulators or coordination bodies, and Togo's profile states that the national science and innovation fund is still being developed. Individual national role and call authority must therefore be validated separately.

### 11.2 Regional leads requiring further primary-source validation

The SGCI directory is the starting point for the 20-country set. Basic official institutional or discovery-source records now exist for all 20 SGCI member countries. Direct publisher checks cover national funders or councils in Angola, Botswana, Burkina Faso, Côte d’Ivoire, Ghana, Kenya, Malawi, Mozambique, Namibia, Nigeria, Rwanda, Senegal, South Africa, Tanzania, Uganda, Zambia and Zimbabwe; Ethiopia's HETRIIL and Sierra Leone's NSTIC/MTHE are classified as discovery/coordination systems, while Togo's proposed fund remains under development. Remaining work is funder-level completeness, current calls, university registers, environment systems and exact endpoint/access validation. Togo is specifically a ministry-led system whose national science and innovation fund is still being developed; it must not be represented as an established competitive grant portal. For other African countries outside SGCI, absence from the initiative is not evidence that a national research funder does not exist.


## 12. MENA authority-status refinement (2026-12-13)

| ID | Country | Official institution / portal | Verified role and status | Disposition |
|---|---|---|---|---|
| SRT-MENA-012 | Qatar | QRDI Council — https://qrdi.org.qa/en-US/ ; Scientific Research: https://qrdi.org.qa/en-US/Scientific-Research | National research, development and innovation council. Official programme description identifies a national research fund and research calls/programmes including academic research, climate/environment, food security and precision medicine. | Authority/programme family identified. Many schemes are institution/PI and Qatar-host dependent; verify each current call, applicant eligibility, official application portal and access terms. |
| SRT-MENA-013 | Iraq | Iraqi Research Management System (MoHESR): https://rms.mohesr.gov.iq/ ; funding guide: https://rms.mohesr.gov.iq/guide | Official national academic research platform led by Iraq's Ministry of Higher Education and Scientific Research. Public discovery covers publications, researcher profiles, institutions and journals; authenticated workspace includes proposal and funding-opportunity functions. | Research discovery/management portal identified. Do not assume its funding section contains open, externally eligible national grants; current call issuer and programme rules need verification. |
| SRT-MENA-014 | Libya | National Authority for Science and Technology (NAST): https://www.nast.ly/ | The official site advertises research/innovation grant programmes, but its April 2026 notices state that the establishing law was still awaiting final parliamentary approval after committee review. | **Institutional/legal status unresolved.** Record as a pending institutional lead, not as a confirmed statutory national funding authority or an active grant issuer until legal establishment and authority are verified. |

### 12.1 MENA coverage status

Qatar now has separate government scholarship (document 29) and national RDI/research-funding leads. Iraq has a national research discovery/management portal but the presence of a funding menu is not evidence of an open call. Libya has a science/technology authority website whose own notices describe its establishing law as pending; this is explicitly not treated as a fully established authority. Bahrain and Yemen remain unresolved for a verified national research-grant portal; this means not yet verified, not absent. Palestine's innovation council remains distinct from a general research-grant authority.


## 13. Latin America and Europe — official national research agency leads (2026-12-13)

| ID | Country | Official institution / portal | Role and evidence | Access / disposition |
|---|---|---|---|---|
| SRT-LAC-001 | Argentina | National science and technology authority: https://www.argentina.gob.ar/ciencia | Official national government science and technology policy/coordination portal with calls, federal science programmes and institutional ecosystem links. | Authority discovery lead; identify the current call issuer and separate CONICET funding/programmes before endpoint approval. |
| SRT-LAC-002 | Brazil | CNPq: https://www.gov.br/cnpq/pt-br | National Council for Scientific and Technological Development; official portal lists scholarships, grants, open calls, calls under evaluation and results. | Official national portal; current calls and individual/institutional eligibility must be checked per scheme. |
| SRT-LAC-003 | Brazil | CONFAP: https://confap.org.br/ | National forum of state research-support foundations. | Federation/coordination layer; map each state FAP separately and avoid treating CONFAP as a single grant issuer. |
| SRT-LAC-004 | Colombia | Minciencias: https://minciencias.gov.co/ | National Ministry of Science, Technology and Innovation; official government science and innovation programmes/calls. | Primary national authority; verify current call pages, eligibility and application system per programme. |
| SRT-LAC-006 | Ecuador | SENESCYT: https://www.educacionsuperior.gob.ec/ | Secretariat for Higher Education, Science, Technology and Innovation; national higher-education/science authority. | Official government portal identified; verify current programmes and call-specific application route. |
| SRT-LAC-007 | Panama | SENACYT: https://www.senacyt.gob.pa/ | National Secretariat for Science, Technology and Innovation; national science/technology programmes and calls. | Official national portal; distinguish scholarship, research and innovation call families. |
| SRT-LAC-008 | Peru | CONCYTEC: https://www.gob.pe/concytec | National Council for Science, Technology and Technological Innovation. | Official government authority page; verify current funding programme and application portal links. |
| SRT-LAC-009 | Uruguay | ANII: https://anii.org.uy/ | National Agency for Research and Innovation; official funding and innovation programmes. | Official agency portal; verify each current call, target applicant and host restrictions. |
| SRT-EUR-001 | Poland | National Centre for Research and Development (NCBR): https://www.gov.pl/web/ncbr | Government research and development funding agency. | Official government portal; verify each programme's applicant, consortium and institution eligibility. |
| SRT-EUR-002 | Portugal | Foundation for Science and Technology (FCT): https://www.fct.pt/ | National public funding agency for science and technology. | Official agency portal; verify current calls and exact programme eligibility. |
| SRT-EUR-003 | Romania | UEFISCDI: https://uefiscdi.gov.ro/ | Executive agency for higher education, research, development and innovation funding. | Official agency domain identified through EU-CELAC funding-agency directory; verify current programme pages and calls. |
| SRT-EUR-004 | Spain | State Research Agency (AEI): https://www.aei.gob.es/ | National state research funding agency. | Official agency portal; verify calls, host/institution requirements and deadlines. |
| SRT-EUR-005 | Spain | FECYT: https://www.fecyt.es/ | National foundation supporting science, innovation, science communication and research-system services. | Supporting science-system/discovery source; do not classify every FECYT programme as a competitive research grant. |
| SRT-EUR-006 | Türkiye | TÜBİTAK: https://tubitak.gov.tr/tr | National scientific and technological research council; research support, scholarships and international cooperation programmes. | Official council portal; preserve Turkish originals and validate English call availability and eligibility per programme. |

### 13.1 Regional cross-check and authority limits

The EU-CELAC funding-agency directory is used as a secondary discovery cross-check for Latin American and European agency names; the linked national agency/government sites above are the preferred primary portals. DFG's country/region partner overview independently identifies national research cooperation partners in Latin America, including CONICET (Argentina), CNPq/CAPES (Brazil), partner institutions in Colombia, CONARE (Costa Rica), SENESCYT (Ecuador) and SECIHTI/UNAM (Mexico). These partnership records establish research-system relationships, not an open call or blanket eligibility for foreign applicants.

The country map remains incomplete for Bolivia, Chile, Costa Rica, Guatemala, Mexico's current restructured science authority, Paraguay, Venezuela,  and European countries not listed above. Belize, El Salvador, Honduras and Nicaragua have separate candidate/status records in section 15; these do not establish a national grant funder in every country. Do not infer absence from this tranche.


## 14. South and Southeast Asia — national funding and research programme leads (2026-12-13)

| ID | Country | Official institution / portal | Role and evidence | Access / disposition |
|---|---|---|---|---|
| SRT-ASIA-003 | Singapore | National Research Foundation grants: https://www.nrf.gov.sg/grants/ ; Research Grants Portal: https://www.nrf.gov.sg/grants/rgp/ | Official national research funding portal lists Competitive Research Programme, NRF Fellowship, Investigatorship and grant management across NRF/MOH/MOE/A*STAR. NRF Fellowship explicitly welcomes outstanding young scientists of all nationalities for research based in Singapore. | Strong official funding lead. Individual scheme, host, citizenship, residency and portal authentication rules must be recorded separately. |
| SRT-ASIA-004 | Bangladesh | Ministry of Science and Technology: https://most.gov.bd/ ; ICT Division Research, Fellowship and Special Grants: https://ims.ictd.gov.bd/ | Official ministry portal lists 2026–27 R&D project grants, special research grants and NST fellowships. ICT Division portal offers ICT innovation grants, special grants and Master's/MPhil/PhD/postdoctoral fellowships. | Official national programmes identified. ICT Division portal states citizen eligibility for its programmes; do not surface as globally open without verifying applicant nationality. Preserve Bangla originals and English versions. |
| SRT-ASIA-005 | Nepal | Nepal Health Research Council: https://nhrc.gov.np/notice-call-for-health-research-grants-2026/ | Official 11 December 2026 notice advertises postgraduate, PhD, provincial and health research grants. | Primary official health-research call notice; each PDF controls eligibility, deadline, affiliation and subject scope. Not a general all-discipline funder. |
| SRT-ASIA-006 | India | Anusandhan National Research Foundation (ANRF) — Government of India confirmation: https://www.pib.gov.in/PressReleasePage.aspx?PRID=2291153&lang=1&reg=1 ; funding opportunities directory: https://www.indiascienceandtechnology.gov.in/funding-opportunities-individual | Government source confirms ANRF establishment under DST and lists multiple research funding programmes including early-career, advanced, postdoctoral and translational research schemes. | Official government confirmation and discovery catalogue. Map individual ANRF scheme pages and current application portals; many awards require Indian host institutions or defined eligibility. |

These sources extend research-funding coverage but do not replace national university, scholarship, environment, research-institute and local-language mapping. A programme for citizens or researchers hosted in the country must not be treated as an international scholarship merely because it is visible on an official portal.


### 14.1 Yemen and Bahrain research-system status (2026-12-13)

| Country | Authority evidence | Current disposition |
|---|---|---|
| Yemen | UNESCO's 2025 higher-education country profile identifies the Ministry of Higher Education and Scientific Research as responsible for supervising higher education and scientific research, including management of students sent abroad and recognition of foreign institutions: https://www.unesco.org/sites/default/files/medias/fichiers/2025/09/HED-country-profile-yemen.pdf | Ministry authority is established for sector supervision and scholarship administration. A current national competitive research-grant portal or machine-readable grant-call endpoint has not been verified in this pass. Map university research offices and ministry announcements; do not infer there are no grants. |
| Bahrain | University of Bahrain Research Funding Projects: https://www.uob.edu.bh/research/research-funding-projects/ | University-level internal research funding and application mechanism identified. This is not evidence of a national competitive research fund. A national research-funder/agency endpoint remains unresolved. |

Bahrain's research-funding gap is therefore narrowed to an institutional university-level lead, not closed at national level. Yemen's higher-education ministry authority is recorded separately from the unresolved national research-funding portal.


## 15. Additional Southeast Asian research-funding authorities (2026-12-13)

| ID | Country | Official institution / portal | Role and evidence | Access / disposition |
|---|---|---|---|---|
| SRT-ASIA-007 | Vietnam | National Foundation for Science and Technology Development (NAFOSTED): https://nafosted.gov.vn/portal-en/trang-chu.html ; funding announcements: https://nafosted.gov.vn/portal-en/thong-bao-tai-tro.html | National research funding foundation with official English-language funding announcements across basic/applied research, international cooperation and strategic technologies. Its 2026 basic-research plan specifies eligibility for organisations/individuals engaged in S&T activities in Vietnam or persons with rights/obligations under Vietnamese law/treaties. | Primary funding portal identified; preserve Vietnamese originals and verify each call's legal eligibility, host, application system and current status. |
| SRT-ASIA-008 | Philippines | DOST-PCIEERD: https://pcieerd.dost.gov.ph/agency/philippine-council-for-industry-energy-and-emerging-technology-dost-pcieerd/ ; R&D support: https://pcieerd.dost.gov.ph/programs/support-for-research-development/ | DOST sectoral planning council supporting R&D proposals in industry, energy and emerging technologies. Official call portal lists 2026/2027 calls; grant support is for eligible HEIs, research institutes, companies and other organisations. | Primary agency and calls surface identified. Validate each call's Filipino host, lead applicant and co-funding conditions; not an individual international scholarship. |
| SRT-ASIA-009 | Indonesia | BRIN research funding portal: https://pendanaan-risnov.brin.go.id/ ; official BRIN call announcement: https://www.brin.go.id/en/news/130703/brin-buka-rupa-future-society-2026-antisipasi-polikrisis-menuju-indonesia-emas | National Research and Innovation Agency (BRIN) publishes competitive research calls through its official funding portal; 2026 RUPA Future Society call describes team and BRIN researcher participation requirements. | Official funding portal identified. Current calls may require BRIN-affiliated team members and national institutional partners; verify per call. |

These sources improve country coverage but do not complete the national university, scholarship, environmental, institute, or local-language map for these countries.


## 7. European national research-funding candidate tranche (2026-12-13)

| Candidate ID | Country | Official source surface | Authority role | Initial disposition |
|---|---|---|---|---|
| SRT-EU-001 | Austria | Austrian Science Fund (FWF): https://www.fwf.ac.at/ | Central national funding organisation for basic research. | Official funder identified; verify current call, exact programme endpoints, applicant/host eligibility and access terms. |
| SRT-EU-002 | Belgium | F.R.S.-FNRS: https://www.frs-fnrs.be/ ; FWO: https://www.fwo.be/ | Distinct research funders for French-speaking and Flemish research systems. | Keep as separate sources; map regional university and environment authorities. |
| SRT-EU-003 | Bulgaria | Bulgarian National Science Fund: https://www.fni.bg/ | National competitive research funding lead. | Verify current calls, legal applicants and official call documents. |
| SRT-EU-004 | Croatia | Croatian Science Foundation: https://hrzz.hr/ | National research funding and science-development organisation. | Verify active programme and eligibility. |
| SRT-EU-005 | Czechia | Czech Science Foundation: https://gacr.cz/ | Basic research funding organisation. | Distinguish basic research grants from applied-innovation funding. |
| SRT-EU-006 | Denmark | Independent Research Fund Denmark: https://dff.dk/ ; Danish National Research Foundation: https://dg.dk/ | Separate national funders with distinct programme purposes. | Separate source identities; validate each call and host rule. |
| SRT-EU-007 | Estonia | Estonian Research Council: https://etag.ee/ | National R&D funding and researcher-support organisation. | Verify call pages and Estonian/English coverage. |
| SRT-EU-008 | Finland | Research Council of Finland: https://www.aka.fi/ | National public research funder. | Preserve Finnish, Swedish and English source content; verify programme restrictions. |
| SRT-EU-009 | Hungary | National Research, Development and Innovation Office: https://nkfih.gov.hu/ | National RDI funding and programme administration. | Verify call-specific eligibility and endpoints. |
| SRT-EU-010 | Iceland | Icelandic Centre for Research (Rannís): https://www.rannis.is/ | National research and innovation funding/administration. | Verify current programmes and international collaboration rules. |
| SRT-EU-011 | Ireland | Research Ireland: https://www.researchireland.ie/ ; Health Research Board: https://www.hrb.ie/ | Cross-disciplinary national research funder and separate health-research funder. | Keep funding mandates separate; validate calls and applicant/host rules. |
| SRT-EU-012 | Italy | Ministry of University and Research: https://www.mur.gov.it/ ; National Research Council: https://www.cnr.it/ | Ministry-level programme/policy authority and major public research-performing institution. | Do not classify CNR as the issuer of every national grant; trace each call to the competent programme owner. |
| SRT-EU-013 | Latvia | Latvian Council of Science: https://lzp.gov.lv/ | National science policy and funding-programme lead. | Verify current programmes and local-language notices. |
| SRT-EU-014 | Lithuania | Research Council of Lithuania: https://www.lmt.lt/ | National research funding and programme lead. | Verify calls, host rules and Lithuanian originals. |
| SRT-EU-015 | Luxembourg | Luxembourg National Research Fund: https://www.fnr.lu/ | National research funder. | Verify investigator/host eligibility and current calls. |
| SRT-EU-016 | Netherlands | Dutch Research Council (NWO): https://www.nwo.nl/ | National research funding organisation. | Preserve Dutch and English call details; verify scheme-level eligibility. |
| SRT-EU-017 | Norway | Research Council of Norway: https://www.forskningsradet.no/en/ | National research and innovation funding organisation. | Verify calls, programme-specific international participation and host conditions. |
| SRT-EU-018 | Serbia | Science Fund of the Republic of Serbia: https://fondzanauku.gov.rs/ | National research funding organisation. | Verify current call and international partner eligibility. |
| SRT-EU-019 | Slovakia | Slovak Research and Development Agency: https://www.apvv.sk/ | National R&D funding agency. | Verify current programmes and Slovak-language coverage. |
| SRT-EU-020 | Slovenia | Slovenian Research and Innovation Agency (ARIS): https://www.aris-rs.si/en/ | National research and innovation funding agency. | Verify current call, applicant and host rules. |
| SRT-EU-021 | Sweden | Swedish Research Council: https://www.vr.se/ ; FORMAS: https://formas.se/en/ ; Vinnova: https://www.vinnova.se/en/ | Separate general research, environment/agriculture and innovation funders. | Maintain separate source identities and programme taxonomies. |
| SRT-EU-022 | Switzerland | Swiss National Science Foundation: https://www.snf.ch/en | National research funder. | Verify current international collaboration and applicant conditions. |
| SRT-EU-023 | Ukraine | National Research Foundation of Ukraine: https://nrfu.org.ua/ | National research funder. | Check current operational status, active calls and access before treating as current opportunity source. |

**Discovery cross-check:** Science Europe's official member directory (https://www.scienceeurope.org/about-us/members/?type=Research+Funding+Organisation+(RFO)) identifies major national research funding organisations and distinguishes research funders from research-performing organisations. The directory is a discovery control only; the direct national agency remains primary for current calls and legal eligibility.

## 8. Pacific regional research and postgraduate opportunity candidates

| Candidate ID | Official source surface | Coverage and relevance | Initial disposition |
|---|---|---|---|
| SRT-PAC-001 | University of the South Pacific (USP) postgraduate research: https://www.usp.ac.fj/research/pg-affairs/post-graduate-scholarships/ | Regional postgraduate research scholarships, including Masters/PhD research opportunities for Pacific-related research. | Regional university candidate; verify each award's citizenship, host unit, degree prerequisites, deadline and award conditions. |
| SRT-PAC-002 | USP Pacific Scholarship for Excellence in Research & Innovation (PSERI): https://www.usp.ac.fj/research/pg-affairs/post-graduate-scholarships/pacific-scholarship-for-excellence-in-research-innovation-pseri/ | Official 2027 Masters/PhD by-research call in USP strategic themes including climate resilience, oceans, health, wellbeing, innovation and sustainability. | Current call page identified; capture exact eligibility, close date and required host-unit acceptance from the live notice. |
| SRT-PAC-003 | USP PEUMP II scholarship: https://www.usp.ac.fj/institute-of-marine-resources/pacific-european-union-marine-partnership-peump-ii-scholarship/ | 2027 Masters/PhD scholarship call for citizens of specified Pacific Island countries in fisheries, blue economy, oceans, ecosystems and climate. | Regional/citizenship-restricted opportunity; do not generalise to non-eligible nationalities. |
| SRT-PAC-004 | Pacific Community (SPC): https://www.spc.int/ | Regional technical and scientific organisation publishing research, statistics, regional programme and event information. | Discovery candidate; identify exact publication endpoints and terms before adapter review. |

These candidates extend discovery coverage only. They are not RSS/Atom endpoint approvals, source-registry entries or permission to collect.


## 9. Central American, Mexican and Chilean research-funding candidates (2026-12-13)

| Candidate ID | Country | Official source surface | Authority role | Initial disposition |
|---|---|---|---|---|
| SRT-LAC-010 | Guatemala | FONACYT: https://fondo.senacyt.gob.gt/ ; SENACYT: https://senacyt.gob.gt/ | National competitive, non-reimbursable science and technology fund administered through SENACYT, including research, human-capital and innovation programmes. | Official fund and programmes identified. The official open-calls page currently reports no active FONACYT calls; do not surface archived 2026 calls as open. Verify researcher/institution registration and citizen eligibility. |
| SRT-LAC-011 | Panama | SENACYT calls: https://www.senacyt.gob.pa/convocatorias/ ; FID 2026: https://www.senacyt.gob.pa/en/convocatoria-publica-de-fomento-a-la-investigacion-y-desarrollo-fid-2026/ | National science and technology authority administering competitive research and development support. | Official 2026 FID call identified; proposal-intention deadline was 6 October 2026 and is closed. Candidate for future-call discovery, not an active opportunity claim. |
| SRT-LAC-012 | Mexico | SECIHTI research calls: https://secihti.mx/sala-de-prensa/secihti-lanza-convocatoria-nacional-de-investigacion-cientifica-y-humanistica-2026/ ; national postgraduate scholarships: https://secihti.mx/becas-nacionales/ | Federal science, humanities, technology and innovation authority; research calls and postgraduate support. | Official 2026 call family identified. National scholarship eligibility can include foreign students enrolled in eligible Mexican postgraduate programmes; verify current terms and programme registration. |
| SRT-LAC-013 | Chile | ANID: https://www.anid.cl/ ; Ministry funding/calls: https://minctci.gob.cl/financiamiento | ANID administers competitive research funding and human-capital programmes under the national science system. | Official programme surfaces identified. Verify each call's host, nationality/residence, investigator and institutional requirements. |

**Cross-domain eligibility note:** AMEXCID's Government of Mexico Excellence Scholarships for Foreigners (https://www.gob.mx/amexcid/en/acciones-y-programas/becas-para-extranjeros-29785) are an international student scholarship channel, not a research-grant authority. Chile's national Magíster scholarship schemes may require Chilean nationality or permanent residence. Preserve those restrictions and do not classify either as globally open without call-level evidence.

These are official discovery candidates only. No exact endpoint, parser, access terms or source-specific governance review has been completed by SAM-2.


## 15. Belize, El Salvador, Honduras and Nicaragua — research-system and funding authority refinement (2026-12-13)

| Candidate ID | Country | Official source / institution | Verified role and evidence | Access / eligibility / status |
|---|---|---|---|---|
| SRT-CAM-001 | Belize | University of Belize — Environmental Research Institute: https://www.ub.edu.bz/environmental-research-institute/ | University-based research institute and research-performing organisation with environmental research and education scope. It is not a national grant agency. | Official institutional research lead; verify current research programmes, postgraduate pathways, project notices and any data endpoints. |
| SRT-CAM-002 | Belize | Belize Fund for a Sustainable Future — Grants Award Program: https://belizefund.bz/how-to-apply/ | Conservation/climate funding mechanism supporting scientific research, climate adaptation, conservation and blue-economy projects focused on Belize's coastal and marine resources. | Non-governmental grant fund, not a national science council or individual scholarship. Its calls invite eligible non-government entities; verify each annual call and organisational eligibility. |
| SRT-CAM-003 | El Salvador | CONACYT and National Platform for Science and Technology: https://www.conacyt.gob.sv/ ; https://plataformacyt.conacyt.gob.sv/ | National science and technology system authority/discovery platform. Official platform exposes research capacity, project and researcher directories, indicators, publications and cooperation opportunities. | Official research-system lead. The 2026 complementary scholarship call is restricted to Salvadoran residents and closed 15 November 2026; no claim of open funding for foreign applicants. |
| SRT-CAM-004 | Honduras | UNAH Directorate of Scientific, Humanistic and Technological Research (DICIHT): https://diciht.unah.edu.hn/ ; calls: https://diciht.unah.edu.hn/becas | University-level research funding and capacity-building office. The official 2026 II research scholarship call includes undergraduate, postgraduate and faculty postgraduate support; the official listing marks the call open as checked 13 December 2026. | Institution-restricted to active UNAH students/faculty and linked research structures. Not a national grant agency or general international scholarship. |
| SRT-CAM-005 | Nicaragua | Current national science-governance successor — research status lead: official 2022 legal instrument, National Assembly legal repository: https://digesto.asamblea.gob.ni/consultas/util/pdf.php?rdd=ZZ%2BZBVv4Qow%3D&type=rdd | The official instrument repeals Decree No. 5-95 that created CONICYT and describes a new National Cabinet for Science, Knowledge, Technology, Research and Innovation. This establishes a governance transition, not an operational grant agency. | **National competitive research-funder status unresolved.** Do not list legacy CONICYT as active; identify the current cabinet's operational secretariat, programmes, budget and calls before treating any body as a funder. |

### 15.1 Cross-domain evidence and remaining research tasks

- Belize's Department of the Environment and Ministry of Sustainable Development are environmental authorities, while the University of Belize Environmental Research Institute is a research-performing unit; these roles must remain separate.
- El Salvador's CONACYT platform is a useful national research-system discovery source. Its 2026 complementary scholarship programme covers priority science, biotechnology, biomedical/health, infectious-disease and environmental areas but is nationality/residence restricted and closed on 15 November 2026.
- Honduras has a demonstrable institutional funding channel through UNAH DICIHT. Its grants support UNAH students/faculty and must not be represented as an open national or foreign-applicant scholarship.
- Nicaragua's 2022 legal repeal means historical CONICYT pages/directories are not sufficient evidence of a current grant issuer. The current national cabinet's implementation, research funding and programme publication channels remain to be verified.
- No candidate in this tranche has been endpoint-tested by SAM-2, registered in PostgreSQL, approved for automated collection, or enabled.

### 11.3 Direct national-source verification — Africa follow-up (2026-12-13)

This pass upgraded six existing SGCI-derived discovery records using direct national portals. It does not add duplicate source IDs or treat the SGCI directory as a substitute for the national publisher.

| Existing source ID | Verified national publisher and direct surface | Current-cycle and eligibility interpretation |
|---|---|---|
| SRT-AFR-003 — Burkina Faso | FOSER research and innovation window; the official FOSER portal confirms the merger of FONER, FONRID and FAFPA into one fund with three separate windows. | Research-development call FOSER/AAP1/PCD/2026 closed 9 December 2026 and was restricted to multidisciplinary, multi-institutional consortia including research/innovation and development actors. The research window listed no open calls at verification. The separate higher-education allocation window must not be conflated with research funding. |
| SRT-AFR-004 — Côte d’Ivoire | FONSTI official applied-research and current-call pages. | Official application documents were updated 21 August 2026. The current-call listing is dynamically rendered, so no active-call status is asserted from the static page. Research teams must be affiliated with eligible national institutions; international participation is governed by the specific call. |
| SRT-AFR-006 — Malawi | NCST official site, grants-management portal and Small Grants Scheme. | Small Grants Scheme categories include Master's/doctoral dissertation research, travel and dissemination support aligned with national priorities. The portal showed zero active calls; the PPP research call expired 4 December 2026. |
| SRT-AFR-013 — Tanzania | COSTECH and the NISSTI public Research Grant Register. | COSTECH's NFAST supports research and innovation. Published procedures limit competitive grant applicants to Tanzanians attached to eligible research or higher-learning institutions. No current general open national call was confirmed in this pass. |
| SRT-AFR-014 — Uganda | UNCST and NRIMS. | NRIMS supports research funding applications alongside research clearance, ethics and registration services; it showed zero active calls at verification. UNCST is not automatically the award issuer for every item listed on its platform. |
| SRT-AFR-015 — Zambia | NSTC and the STI Youth Fund. | STIYF is restricted to Zambian youth aged 18–35 with a valid national registration card; the page describes annual calls and a maximum project ceiling of ZMW 1,000,000. No currently open deadline was verified. |

**Source-access boundary:** these are official HTML/manual-discovery and application-platform candidates. No RSS/API contract, SAM-2 endpoint test, source-owner approval, PostgreSQL registration, or automated collection permission is implied.

### 11.4 Direct national-source verification — Africa continuation (2026-12-13)

This pass upgrades existing SGCI-derived records with direct national evidence and adds one distinct innovation-funding instrument. These sources remain discovery candidates and are not approved for collection.

| Existing/new source ID | Verified national publisher and direct surface | Current-cycle and eligibility interpretation |
|---|---|---|
| SRT-AFR-001 — Angola | FUNDECIT official research-project submission portal. | Official portal lists 2026 research-project, publication and conference-support notices. Project leads and institutional roles are tied to eligible Angolan higher-education/R&D institutions. The conference-support form is accessible; confirm the official guide's deadline before marking it open. |
| SRT-AFR-007 — Mozambique | FNI official portal, service catalogue and official call platform. | FNI supports research/innovation projects and Master's/doctoral thesis work. The 2026 innovation/technology-transfer calls closed 23 August and 30 October; the multilateral call closed 25 September. Institution affiliation and Mozambique-based research leadership apply. |
| SRT-AFR-008 — Namibia | NCRST official research fund, grant management system and call pages. | The statutory fund supports research and postgraduate development. The grant system showed zero active calls; a 2027 research excellence award nomination notice is not an open research grant. |
| SRT-AFR-010 — Rwanda | NCST and the National Research and Innovation Fund / RIGMS. | The Transition-to-Scale RFP closed 7 December 2026; the climate-resilience call closed 7 October 2026. Eligible Rwanda-based institutions lead proposals; no current open deadline was confirmed. |
| SRT-AFR-017 — Botswana | Botswana Innovation Fund official portal and guidelines. | Public innovation grants support Botswana-domiciled private-sector companies at TRL 4–8; IP must reside in a Botswana-registered company. The official guidelines state there is no open call at verification. This is not an individual scholarship or a general research grant. |

**Role distinction:** FUNDECIT and FNI are research-funding bodies; NCRST and NCST manage national research-funding systems; BIF funds private-sector innovation and pre-commercialisation. Their mandates and applicant types must not be collapsed into one generic scholarship category.

### 11.5 Africa national authority and discovery-portal verification (2026-12-13)

| Existing/new source ID | Country | Direct official evidence | Role and current status |
|---|---|---|---|
| SRT-AFR-005 | Ethiopia | HETRIIL portal hosted by the Ministry of Education. | A research-call aggregator with 41 published opportunities from universities, industry and partners. Some entries have incomplete titles or stale deadlines; validate each original issuer before use. No national research-funder authority is claimed from the aggregator alone. |
| SRT-AFR-011 | Senegal | MESRI's DFRSDT official mandate page and FIRST funding link. | Directorate coordinates competitive calls for ministry research funds. The 2026 SGCI multilateral call closed 25 September 2026. |
| SRT-AFR-012 | Sierra Leone | MTHE official report on NSTIC/ACT-funded research projects. | Confirms NSTIC's role in coordinating and mobilizing external research grants; five projects were supported through ACT. This is not evidence of a standalone government-funded national grant scheme. |
| SRT-AFR-016 | Zimbabwe | RCZ opportunities catalogue, grants-management portal and foreign-researcher procedures. | Public opportunity listings reviewed were mostly closed. Foreign researchers need prior registration and local institutional affiliation; field-specific approvals apply. No current open national grant was confirmed. |
| SRT-AFR-018 | Senegal | ANRSA official opportunity and research-valorisation pages. | Public agency and discovery platform; listings may be third-party opportunities. ForSciences 2026 exhibition deadline is 16 December 2026, not a research-grant deadline. |
| SRT-AFR-019 | Togo | Ministry of Higher Education and Research official portal and SGCI country profile. | National research/innovation fund remains under development; no operational competitive national grant portal verified. |

**Control:** discovery aggregators, policy ministries, statutory councils, non-profit funds and actual grant issuers remain separate source roles. Do not collapse them into a single national-funder category.


## 16. Active-scope and historical-record control (2026-12-13)

All 22 Arab League member states across Africa and Asia, East Asian, South Asian and European records are active. Latin American, North American, non-Arab sub-Saharan African, Southeast Asian, Central Asian, Pacific and Oceania country tranches are historical references only; do not expand, refresh or count them toward current coverage. Repeated SRT source IDs in later evidence tables are cross-references to the canonical candidate rows, not new source records. Maintain one canonical source identity and use evidence notes to update it rather than creating another ID.


## 17. North African research-system status reconciliation (2026-12-13)

- Algeria: DGRSDT remains the national scientific research and technological development authority lead (SRT-MENA-001); current scheme and endpoint validation remain open.
- Egypt: STDF is the identified national research-funding authority (SRT-MENA-002); individual call eligibility and endpoint review remain open.
- Libya: NAST remains a pending institutional/legal lead (SRT-MENA-014); its own notices described the establishing law as awaiting final approval. No national grant authority is accepted as established from that evidence.
- Mauritania: MESRS's Directorate of Scientific Research and Innovation is now recorded as a research coordination/evaluation authority (SRT-MENA-015); no separate competitive national grant issuer was confirmed.
- Morocco: CNRST remains the national research call/support lead (SRT-MENA-005); verify each call and its institutional applicant rules.
- Tunisia: ANPR remains the research-promotion and project-support lead (SRT-MENA-006); distinguish programme management from the original call issuer.

This is an authority-role reconciliation only. It does not assert that any national grant is currently open or that an individual international applicant is eligible.


## 18. South Asia — Maldives national research-funding programme evidence (2026-12-14)

The Maldives National University (MNU) publishes two distinct research-funding routes:

- **National Research Fund — Emerging Research Grants (NRF-ERG):** https://mnu.edu.mv/research-development/national-research-fund/ . MNU's official page states that the initiative is supported by the National Research Council under the Ministry responsible for higher education, with MNU acting as Grant Management Institution. The recorded call opened 13 November 2025 and closed 31 January 2026. External researchers may participate as co-investigators/collaborators, but the principal investigator must be a full-time MNU staff member or postgraduate research student.
- **MNU University Research Grants (URG):** https://mnu.edu.mv/research-development/research-grants/ . The 2026 Call 2 was open to full-time MNU staff and full-time doctoral or master's-by-research students; the published deadline was 17 October 2026. It is an institutional research grant, not a general international scholarship.

**Authority and eligibility boundary:** these pages establish MNU as the official grant-management/application channel and identify National Research Council support for NRF-ERG. They do not establish a public national grant portal or unrestricted eligibility for foreign individual applicants. Both listed 2026 deadlines have passed as of this register update. Preserve the programme issuer, grant manager, principal-investigator restriction and cycle dates separately. No endpoint was tested by SAM-2, and no source or live collection is enabled.
