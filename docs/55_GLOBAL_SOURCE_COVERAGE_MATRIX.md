# SAM-2 Global Source Coverage Matrix

**Document ID:** GOV-SRC-055  
**Status:** Cross-domain discovery baseline; not exhaustive and not an onboarding approval.  
**Research date:** 2026-12-13  
**Domains:** Education & Opportunities; Climate & Environment; Scientific Research & Technology.  
**Active geographic policy:** North Africa; the Middle East including the Levant; the Gulf and Arabian Peninsula; East Asia; South Asia; and all of Europe. Arabic/English discovery with local-language preservation.  
**Operational boundary:** Inclusion does not register, endpoint-test, approve or enable a source.

**Scope lock (2026-12-13):** Only the regions in the active geographic policy above are maintained and counted toward project completion. All other regional entries already present in this historical matrix are legacy reference material only: do not expand, refresh, or count them as active coverage. Do not add new regional sections or duplicate country/source entries. East Asia and South Asia are in scope; Southeast Asia is not included unless a country is independently within one of the explicitly approved regions.

## 1. Purpose

This matrix consolidates country/region coverage across the three SAM-2 domains. It prevents a single portal or famous institution from being treated as full national coverage. It is the navigation and gap-control layer over:

- [Environmental candidate inventory (27)](27_OFFICIAL_SOURCE_CANDIDATE_INVENTORY.md)
- [Education & Opportunities candidate inventory (29)](29_EDUCATION_OPPORTUNITY_SOURCE_CANDIDATES.md)
- [Country and university coverage register (30)](30_COUNTRY_AND_UNIVERSITY_COVERAGE_REGISTER.md)
- [Scientific Research & Technology candidate inventory (54)](54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md)

## 2. Required coverage dimensions

| Code | Source family | Minimum discovery targets |
|---|---|---|
| EDU-GOV | Education and scholarships | Higher-education ministry, national scholarship board, foreign-affairs/embassy nomination route, official international-student portal |
| EDU-UNI | Universities and recognition | National regulator/recognition register, official university directory, international admissions, graduate school, scholarships, faculty/lab vacancies, research office, events |
| SCI-FUND | Research funding | Science ministry, national research council/fund, innovation agency, public grant portal, health/agriculture/environment research funders |
| SCI-KNOW | Research and knowledge | National academies, public research institutes, university research centres, official repositories, scholarly metadata and preprint sources |
| ENV-GOV | Climate and environment | Environment ministry, climate office, meteorological/hydrological service, biodiversity authority, protected-area agency, environmental regulator |
| EVENTS | Events and innovation | Official university calendars, scientific societies, academies, incubators, public challenge and innovation portals |
| LANG | Local-language coverage | Native-language official announcements and call documents; preserve original names, titles, dates and eligibility terms |

## 3. Coverage states

| State | Meaning | Evidence required |
|---|---|---|
| Not mapped | No reliable country-specific source lead recorded | Discovery task only |
| Identified | Institution or discovery lead located | Canonical institutional name and candidate URL |
| Authority-verified | Source authority for the specific record family confirmed | Official mandate, statute, programme page or issuer documentation |
| Endpoint/access-tested | Exact endpoint tested against current SAM-2 transport/configuration | TLS/DNS/IP safety, redirects, content type, size, parser, timestamps, rate limits, terms and reproducible evidence |
| Governance-approved | Source-specific governance approved | Owner, reviewer, terms, robots/access, privacy, copyright, retention, cadence, rate limits, rationale and approval record |
| Enabled | Explicit controlled lifecycle transition executed | Approved source/endpoint records, change evidence, monitored pilot and rollback path |

States are not interchangeable. An identified source is not authority-verified; an official web page is not an endpoint test; an endpoint test is not permission; governance approval is not activation.

## 4. Regional coverage matrix

The entries below are official starting points or clearly labelled discovery leads. They do not imply complete national coverage or eligibility for foreign applicants.

| Region | Country / group | Verified starting points | Coverage interpretation and remaining work |
|---|---|---|---|
| MENA | Yemen | Ministry of Higher Education announcements: https://www.moheye.net/ministry-ads/ | Education discovery lead only. Verify current ministry domain/mandate, scholarship nomination channels, national research funding owner, universities, environment agencies and local-language pages. |
| MENA | Iraq | Ministry of Higher Education and Scientific Research: https://mohesr.gov.iq/en; Iraqi Research Management System: https://rms.mohesr.gov.iq/ | Official national research discovery/management portal includes research profiles and funding/proposal workspace. Current open calls and external eligibility remain unverified. |
| MENA | Palestine | Higher Council for Innovation and Excellence: https://hcie.ps/ | Innovation/research-capacity lead. Separate innovation support from general research grants; map education ministry, universities, research centres and environment authorities. |
| MENA | Libya | National Authority for Science and Technology: https://www.nast.ly/ | Site advertises research grants but its own 2026 notices say establishing law awaits final parliamentary approval. Pending institutional/legal status; do not classify as established grant authority yet. |
| MENA | Qatar | QRDI Council: https://qrdi.org.qa/en-US/Scientific-Research; Government Scholarship Platform: https://scholarship.edu.gov.qa | QRDI identifies national research funding and scheme families; the Ministry scholarship platform publishes current-year rules. Verify each programme's call, host and nationality eligibility. |
| MENA | Bahrain | Country-specific ministry, scholarship, research and environment authority discovery pending | Unresolved, not absent. Do not infer that no national funder or source exists. |
| MENA | Algeria | DGRSDT: https://www.dgrsdt.dz/en/about_dgrsdt | Research-system authority lead; university and environment source families remain to be mapped. |
| MENA | Egypt | STDF: https://stdf.eg/ | Research funding lead; add education, university, environment and local-language call sources. |
| MENA | Jordan | HCST: https://hcst.gov.jo/en/node/196 | R&D support lead; complete university, scholarship, environment and national research institute coverage. |
| MENA | Lebanon | CNRS-L: https://cnrs.edu.lb/calls/research-programs-calls/ | Research programme/call lead; complete university, scholarship and environment mapping. |
| MENA | Morocco | CNRST: https://www.cnrst.ma/fr/21-appels-a-projets-en-cours | Research call lead; complete university, scholarship and environment mapping. |
| MENA | Tunisia | ANPR: https://www.anpr.tn/ | Research-promotion lead; distinguish programme manager from call issuer and map education/environment agencies. |
| MENA | Kuwait | KFAS: https://www.kfas.org.kw/research/grants | Research grants lead; complete scholarship, university and environment mapping. |
| MENA | Oman | MoHERI Block Funding: https://mohcsr.gov.om/moheri/bfp/ | Research funding lead; complete scholarship, university and environment mapping. |
| MENA | Saudi Arabia | RDIA: https://rdia.gov.sa/en/ | National RDI lead; add scheme-specific eligibility, university, scholarship and environmental agency sources. |
| MENA | UAE | UAE Researcher Platform: https://u.ae/en/about-the-uae/science-and-technology/scientific-research/researcher-platform | Government research-funding discovery; trace each award to its issuer and add education/environment agencies. |
| Africa | Ghana | Ghana National Research Fund: https://www.gnrf.gov.gh/ | National research funder identified; map national universities, scholarship bodies, environment and local-language sources. |
| Africa | South Africa | NRF: https://www.nrf.ac.za/funding/ | National research/postgraduate funder identified; map universities, education and environmental regulators. |
| Africa | Kenya | National Research Fund: https://www.nrf.go.ke/funding-mechanisms-and-eligibility/; NACOSTI mandate: https://www.nacosti.go.ke/mandate-functions/ | NRF is the national research grant funder; NACOSTI sets priorities, regulates/accredits research and liaises with NRF. Map universities, scholarships and environmental agencies separately. |
| Africa | Nigeria | Federal Ministry of Innovation, Science and Technology: https://fmst.gov.ng/ | STI policy lead; map research funders, scholarship board, NUC, universities and environmental agencies. |
| Africa | SGCI countries | SGCI: https://sgci.africa/ | Regional network of national science-granting councils; country and thematic eligibility vary. Use to map individual national councils, not as their substitute. |
| Africa | Other national systems | Ethiopia, Uganda, Tanzania, Rwanda, Senegal, Botswana, Burkina Faso, Côte d'Ivoire, Malawi, Mozambique, Namibia, Sierra Leone, Zambia, Zimbabwe, Togo and others | Individual research councils, scholarship boards, universities, environment ministries and local-language portals remain to be mapped. |
| South Asia | India | DST calls: https://www.dst.gov.in/offerings/call-for-proposals | National research-call anchor; map other councils, scholarship portals, universities and environment agencies. |
| South Asia | Pakistan | HEC R&D: https://www.hec.gov.pk/english/services/RnD/Pages/Research-Grants.aspx | Research funding catalogue; many grants require local institutional PI/endorsement. Map foreign-student awards separately. |
| South Asia | Bangladesh | UGC research grants: https://ugc.portal.gov.bd/ | Official government portal advertises research projects, research assistance and MPhil/PhD/postdoctoral support; verify current notices, eligibility and canonical subpages. |
| South Asia | Nepal / Sri Lanka | Country-specific higher-education and science agencies | Not yet systematically mapped; do not infer absence of funding or official scholarship sources. |
| East Asia | Japan | JSPS: https://www.jsps.go.jp/english/e-programs/ | Research grants/fellowships identified; map MEXT, university and environment sources. |
| East Asia | China | Ministry of Education national HEI list (2026) and MEE environmental portal: https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/202606/t20260618_1441074.html ; https://english.mee.gov.cn/ | National register reports 3,196 mainland HEIs as of 17 June 2026; MEE publishes environmental quality, water, air and climate material. NSFC remains the research-funding authority; university-level international admission and individual calls remain separate checks. |
| East Asia | Taiwan | NSTC: https://www.nstc.gov.tw/ | National science and technology authority; map scholarship and university systems. |
| East Asia | Republic of Korea | AcademyInfo university disclosure: https://www.academyinfo.go.kr/ ; MCEE: https://eng.mcee.go.kr/ | National university disclosure system covers 402 institutions (Oct 2026 ministry/KCUE notice) with institution-level data; MCEE covers climate, air, water, ecosystem and waste policy. NRF funding catalogue remains separate; check programme eligibility and host requirements. |
| Southeast Asia | Indonesia | KNB Scholarship: https://knb.kemdiktisaintek.go.id/; IGTS: https://igts.kemdiktisaintek.go.id/ | Education discovery leads; map BRIN, universities and environment agencies separately. |
| Southeast Asia | Malaysia | MOHE/JPT public university directory: https://jpt.mohe.gov.my/portal/index.php/en/hei/public-hei/public-universities ; MQA MQR: https://www.mqa.gov.my/mqr/english/eperutusan.cfm ; DOE: https://www.doe.gov.my/en/utama-english/ | MOHE 2026–2035 blueprint reports 20 public universities and 544 HEIs across all categories; MQA maintains accredited-programme register; DOE publishes national air, river and marine monitoring. MTCP remains the international scholarship lead. |
| Southeast Asia | Thailand / Vietnam / Philippines | National science ministries and research councils | Country-level source mapping remains open; cross-border calls do not replace national authority. |
| Southeast Asia | Singapore / Brunei / Cambodia / Laos / Myanmar / Timor-Leste | National education, science, environment and university systems | Not yet systematically mapped; discover local-language official sources and country-specific restrictions. |
| Europe | Germany | DFG: https://www.dfg.de/en/research-funding/funding-opportunities/programmes | Research funder identified; map DAAD, universities, national environment agencies and recognition registers. |
| Europe | France | ANR: https://anr.fr/fr/appels/ | Research funder identified; map Campus France, universities and environment agencies. |
| Europe | United Kingdom | UKRI: https://www.ukri.org/opportunity/ | National research-funding family lead; map each research council, scholarships, universities and environment regulators. |
| Europe | EU-wide | CORDIS: https://cordis.europa.eu/about/services | EU project discovery; not a replacement for national councils or country-specific eligibility. |
| Europe | Other countries | Spain, Italy, Netherlands, Nordics, Central/Eastern Europe, Balkans, Baltics and smaller states | National councils, education ministries, recognition registers and university calls require separate mapping. |
| Americas | United States | NSF: https://www.nsf.gov/funding | National science funding lead; add NIH, NASA, agencies, universities and environmental regulators by domain. |
| Americas | Canada | CIHR: https://cihr-irsc.gc.ca/e/51605.html | Health-research funder lead; add NSERC, SSHRC, federal/provincial scholarship and environment sources. |
| Americas | Brazil | CNPq: https://www.gov.br/cnpq/pt-br/chamadas/abertas-para-submissao; CAPES: https://www.gov.br/capes/ | National research/postgraduate funding leads; add state FAPs, universities and environmental agencies. |
| Americas | Colombia | ICETEX: https://snibce.icetex.gov.co/; Minciencias calls: https://minciencias.gov.co/convocatorias/TODAS | Scholarship discovery and official science/technology calls; verify each call issuer, dates and recognition register. |
| Americas | Mexico / Argentina / Chile / Peru | National science councils and scholarship authorities | Country-level source map remains open; identify national calls, universities, environment agencies and local-language systems. |
| Americas | Central America | National scholarship, university, science and environment authorities | Not yet systematically mapped; include small-state and regional university systems. |
| Oceania | Australia | ARC: https://www.arc.gov.au/funding-research/applying-grant | National research funding guidance; awards are made to eligible organisations, not directly to any individual. Map scholarships, universities and environment agencies. |
| Oceania | New Zealand | Royal Society Te Apārangi: https://www.royalsociety.org.nz/what-we-do/funds-and-opportunities | Research funds/fellowships discovery; map Education NZ, universities and environment authorities. |
| Pacific | Pacific island countries and territories | National ministries, regional universities and research institutions | Country/territory-specific coverage remains open; do not assume Australia/New Zealand sources cover the Pacific. |

## 5. Cross-domain global discovery sources

- IAU/UNESCO World Higher Education Database: https://www.whed.net/
- ENIC-NARIC recognised higher-education institutions and country pages: https://enic-naric.net/
- Science Granting Councils Initiative: https://sgci.africa/
- Kenya National Research Fund funding mechanisms: https://www.nrf.go.ke/funding-mechanisms-and-eligibility/
- Bangladesh UGC research support portal: https://ugc.portal.gov.bd/
- Minciencias Colombia calls: https://minciencias.gov.co/convocatorias/TODAS
- National Research Foundation of Korea programme catalogue: https://eng.nrf.re.kr/page/5301bb32-ad33-4031-8de1-a8b3275956a2
- NSFC international cooperation calls: https://www.nsfc.gov.cn/english/site_1/international/D6/index.html
- TWAS opportunities and fellowships: https://twas.org/opportunities
- European Commission CORDIS services: https://cordis.europa.eu/about/services
- OpenAlex scholarly metadata: https://help.openalex.org/api/
- PubMed / NCBI E-utilities: https://eutils.ncbi.nlm.nih.gov/entrez/eutils/
- Europe PMC developer services: https://dev.europepmc.org/developers
- EEA RSS feeds: https://www.eea.europa.eu/en/newsroom/rss-feeds

Aggregators and directories are discovery layers. Consequential eligibility, award, event, institutional-recognition and environmental-policy claims require the responsible primary authority.

## 6. Global taxonomy and multilingual coverage

At minimum classify scholarships, admissions, fellowships, research positions, research grants, conferences, calls for abstracts, competitions, innovation challenges, climate, biodiversity, pollution, water, agriculture, environmental health, molecular biology, biotechnology, microbiology, infectious disease, genomics, sequencing, immunology, virology, AI/ML, bioinformatics, computational biology, data science, robotics, engineering, energy and interdisciplinary policy.

For each source preserve original title, institution and language; separate translation; local date/time zone and normalized UTC timestamp; issuer, host, funder, organizer and application portal as separate roles; original call document and URL; publication/update/checked timestamps; country, nationality, institution, career-stage and discipline restrictions; provenance and duplicate relationships.

## 6.1 Additional country-level research and scholarship coverage (2026-12-13)

| Region | Country | Official starting point | Authority role and remaining validation |
|---|---|---|---|
| MENA | Qatar | Government Scholarship Platform: https://scholarship.edu.gov.qa (discovery page: https://www.edu.gov.qa/en/Content/scholarshipInOutQatar) | Ministry scholarship platform with current-year guidelines, approved universities, majors, internal/external scholarship rules and application service. This is education-only; verify current-year applicant nationality and degree eligibility. |
| Africa | Angola | SGCI council directory: https://sgciafrica.org/science-granting-councils/ | Foundation for Scientific and Technological Development (FUNDECIT) listed; direct national portal and call issuer need validation. |
| Africa | Botswana | SGCI council directory: https://sgciafrica.org/science-granting-councils/ | Ministry of Tertiary Education, Research, Science and Technology listed; policy role is not automatically a competitive research grant programme. |
| Africa | Burkina Faso | SGCI council directory: https://sgciafrica.org/science-granting-councils/ | FONRID listed as national research and innovation funding lead; verify official domain and current calls. |
| Africa | Côte d’Ivoire | FONSTI: https://fonsti.org/fr | National research support fund; current call pages and language/access tests remain. |
| Africa | Ethiopia | Ministry of Innovation and Technology: http://www.mint.gov.et/ | National STI policy/coordination lead; separate the ministry role from grant issuer. |
| Africa | Malawi | NCST: https://www.ncst.mw/ | National science/technology/research advisory and coordination body; verify direct grant programmes. |
| Africa | Mozambique | SGCI council directory: https://sgciafrica.org/science-granting-councils/ | Fundo Nacional de Investigação listed as research funding lead; verify current national domain and calls. |
| Africa | Namibia | NCRST: https://ncrst.na/ | National research/science/technology coordination and promotion authority. |
| Africa | Nigeria | TETFund: https://tetfund.gov.ng/ | Public tertiary institution intervention fund; do not classify institutional grants as individual scholarships. |
| Africa | Rwanda | SGCI council directory: https://sgciafrica.org/science-granting-councils/ | National Council for Science and Technology listed as research-system lead; direct canonical council portal and specific funding authority remain to be validated. |
| Africa | Senegal | SGCI council directory: https://sgciafrica.org/science-granting-councils/ | MESRI policy/research coordination lead; identify current separate grant issuer. |
| Africa | Sierra Leone | MTHE: https://mthe.gov.sl/ | Tertiary/higher-education ministry; verify research-funding programmes separately. |
| Africa | Tanzania | COSTECH: https://www.costech.or.tz/ | National science and technology coordination and research development body. |
| Africa | Uganda | UNCST: https://www.uncst.go.ug/ | National science/research coordination body; distinguish regulation from funding. |
| Africa | Zambia | NSTC: https://nstc.org.zm/ | National science and technology council; SGCI profile confirms it manages competitive research calls in national priority areas. Verify each current call's eligibility and endpoint. |
| Africa | Zimbabwe | RCZ: https://www.rcz.ac.zw/ | National research promotion/coordination body; SGCI profile identifies it as a conduit for financial/infrastructural support and manager of research calls. Verify the current call documents and eligibility. |
| South Asia | Sri Lanka | National Research Council: https://www.nrc.gov.lk/index.php/investigator-driven-research-grants/ | Official investigator-driven research grants for researchers at Sri Lankan public R&D organisations; not an individual international scholarship. |
| Southeast Asia | Thailand | NRCT funding: https://en.nrct.go.th/hilghlight/detail/488 | National research and innovation funding programmes; submission through NRIIS and scheme-specific eligibility. |

**Regional evidence note:** SGCI's official directory identifies 20 participating sub-Saharan African countries: Angola, Botswana, Burkina Faso, Côte d’Ivoire, Ethiopia, Ghana, Kenya, Malawi, Mozambique, Namibia, Nigeria, Rwanda, Senegal, Sierra Leone, South Africa, Tanzania, Togo, Uganda, Zambia and Zimbabwe. The alliance is a discovery cross-check, not a substitute for each country's primary authority or a claim that all 20 entries are grant-making agencies. Togo's current profile describes a ministry-led research system and a fund still under development.

**Education evidence note:** Qatar's Ministry of Education describes a government scholarship platform containing current-year guidelines, approved universities, majors and internal/external scholarship rules. It must be treated as a Qatar government scholarship channel; eligibility for non-Qatari applicants must be checked in the current call.

These entries are candidate/discovery leads only. They have not been registered, endpoint-tested by SAM-2, governance-approved or enabled.


## 6.2 Latin America and Europe national research agency tranche (2026-12-13)

| Region | Country | Official starting point | Authority role and remaining validation |
|---|---|---|---|
| Latin America | Argentina | https://www.argentina.gob.ar/ciencia | Government science/technology authority and programme discovery; identify the issuer for each grant and map CONICET separately. |
| Latin America | Brazil | https://www.gov.br/cnpq/pt-br ; https://confap.org.br/ | CNPq national scholarships/grants/calls; CONFAP is a federation of state research-support foundations, so map each state FAP separately. |
| Latin America | Colombia | https://minciencias.gov.co/ | National Ministry of Science, Technology and Innovation; validate programme/call and eligibility. |
| Latin America | Ecuador | https://www.educacionsuperior.gob.ec/ | SENESCYT national higher-education/science authority; validate current scholarship/research calls. |
| Latin America | Panama | https://www.senacyt.gob.pa/ | SENACYT national science and technology authority; separate research, scholarship and innovation calls. |
| Latin America | Peru | https://www.gob.pe/concytec | CONCYTEC national science/technology council; trace current calls to programme issuer. |
| Latin America | Uruguay | https://anii.org.uy/ | ANII national research and innovation agency; verify each call's applicant and host rules. |
| Europe | Poland | https://www.gov.pl/web/ncbr | NCBR national R&D funding agency; verify scheme eligibility. |
| Europe | Portugal | https://www.fct.pt/ | FCT national science funding agency; verify current call requirements. |
| Europe | Romania | https://uefiscdi.gov.ro/ | UEFISCDI national higher-education/research funding agency; verify programme pages and access. |
| Europe | Spain | https://www.aei.gob.es/ ; https://www.fecyt.es/ | AEI national research funding agency; FECYT is a supporting science-system foundation, not interchangeable with the grant issuer. |
| Europe | Türkiye | https://tubitak.gov.tr/tr | TÜBİTAK national research council; preserve Turkish originals and validate scheme-specific English access. |

The EU-CELAC funding-agency directory and DFG international partner overview are discovery cross-checks only. National official portals remain primary for mandates and calls. This tranche does not complete Latin America or Europe country coverage.


## 6.3 South and Southeast Asia national research funding tranche (2026-12-13)

| Region | Country | Official starting point | Authority role and remaining validation |
|---|---|---|---|
| South Asia | Bangladesh | https://most.gov.bd/ ; https://ims.ictd.gov.bd/ | Science ministry 2026–27 research grants/NST fellowships and ICT Division research/fellowship schemes. ICT Division programme eligibility is citizen-restricted; preserve Bangla originals. |
| South Asia | Nepal | https://nhrc.gov.np/notice-call-for-health-research-grants-2026/ | Nepal Health Research Council official 2026 postgraduate, PhD, provincial and health research grants; health-specific, not a general science funder. |
| South Asia | India | https://www.pib.gov.in/PressReleasePage.aspx?PRID=2291153&lang=1&reg=1 ; https://www.indiascienceandtechnology.gov.in/funding-opportunities-individual | Government-confirmed ANRF funding programmes and national individual research funding directory; verify scheme host and applicant restrictions. |
| Southeast Asia | Singapore | https://www.nrf.gov.sg/grants/ ; https://www.nrf.gov.sg/grants/rgp/ | NRF grants catalogue and Research Grants Portal; NRF Fellowship explicitly accepts all nationalities for research conducted in Singapore, subject to programme/host requirements. |

This tranche is a discovery baseline. It does not complete the remaining South Asian or Southeast Asian national systems, nor university-level coverage.


## 6.4 Yemen and Bahrain country coverage refinement (2026-12-13)

| Region | Country | Official starting point | Authority role and remaining validation |
|---|---|---|---|
| MENA | Yemen | https://www.moheye.net/ministry-ads/ ; https://scholarship.moheye.net ; https://www.mwe.gov.ye/Default_E.aspx | Ministry scholarship announcements/portal and Ministry of Water and Environment official portal now identified. NDC 3.0 identifies EPA and CCU roles. A national competitive research-grant portal remains unverified; no inference of absence. |
| MENA | Bahrain | https://www.bahrain.bh/ ; https://scholarship.moe.gov.bh ; University of Bahrain research funding: https://www.uob.edu.bh/research/research-funding-projects/ | National scholarship service is primarily for Bahraini students; university internal research funding is institutional, not a national research fund. National research funding authority remains unresolved. |

The Yemen NDC is official national-submission evidence hosted by UNFCCC, not an EPA feed. Bahrain's university research page does not close the national funder gap. Exact endpoints and governance remain untested.


## 6.5 Southeast Asia national research-funding coverage refinement (2026-12-13)

| Country | Official source | Authority role and remaining validation |
|---|---|---|
| Vietnam | https://nafosted.gov.vn/portal-en/trang-chu.html | NAFOSTED national research funding portal with basic/applied/international cooperation and strategic technology calls; preserve Vietnamese originals and check legal eligibility/host conditions. |
| Philippines | https://pcieerd.dost.gov.ph/agency/philippine-council-for-industry-energy-and-emerging-technology-dost-pcieerd/ | DOST-PCIEERD national sectoral research and development council with calls for eligible universities, institutes, companies and organisations. |
| Indonesia | https://pendanaan-risnov.brin.go.id/ | BRIN official research funding portal; current calls can require BRIN-affiliated researchers and multi-institutional teams. |

The entries are programme discovery leads. Their endpoint, parser, terms, access and source-governance status remains untested.


## 6.6 African scholarship and student-funding coverage tranche (2026-12-13)

| Country | Official starting point | Authority role and remaining validation |
|---|---|---|
| Ghana | https://scholarships.gov.gh/opportunities ; https://getfund.gov.gh/ | Ghana Scholarships Authority publishes domestic/foreign notices for eligible Ghanaians; GETFund local scholarships include postgraduate study. |
| Nigeria | https://education.gov.ng/federal-scholarships-board-fsb/ | Federal scholarship policy/implementation for Nigerian students. New BEA awards have been discontinued by official ministry decision; don't report as active. |
| Rwanda | https://www.hec.gov.rw/updates/scholarships ; https://hecmis.hec.gov.rw/ | HEC scholarship notices and application management; check scheme-level nationality/degree requirements. |
| Kenya | https://education.go.ke/scholarships/ ; https://www.universitiesfund.go.ke/ | Ministry bilateral scholarship noticeboard and domestic public-university student funding; distinct source types. |
| Namibia | https://www.nsfaf.na/ | National student assistance fund for Namibian tertiary students locally and abroad; citizenship and scheme restrictions apply. |

These are national scholarship channels for their own eligible populations. They do not imply eligibility for international applicants from other countries.


## 7. Global gap register and next coverage pass

This matrix is not complete country coverage. The next research cycle must systematically map every sovereign state and relevant territory:

1. Complete MENA authorities, university directories and environment systems. Qatar, Iraq, Yemen and Bahrain now have partial scholarship/research/environment leads; Palestine, Libya, Syria, Sudan, Mauritania, Somalia, Comoros and Djibouti still need authority-role and source-family completion. Resolve Libya's legal status before treating NAST as an established authority.
2. Use the official SGCI 20-country directory as the sub-Saharan cross-check, then validate each member's direct grant portal and distinguish ministry/regulator/council roles; expand to North and Central Africa and non-SGCI countries.
3. Complete South/East/Southeast Asia. Bangladesh, Nepal, Sri Lanka, India, Singapore, Thailand, Vietnam, Philippines and Indonesia now have research-funding leads; China, Republic of Korea, Malaysia, Mongolia, Central Asia and smaller systems remain to be mapped.
4. Map national research councils and university/recognition systems across Europe beyond the current Germany, France, Poland, Portugal, Romania, Spain, Türkiye and UK leads; Italy, Netherlands, Nordics, Balkans and smaller states remain incomplete.
5. Map Latin America and Central America national research councils, state/provincial agencies and environmental authorities. Argentina, Brazil, Colombia, Ecuador, Panama, Peru and Uruguay now have starting points; Chile, Mexico and additional Central American systems remain incomplete.
6. Map Canada/Mexico and US domain-specific federal agency sources.
7. Map Pacific island states and territories separately from Australia/New Zealand.
8. For each country, add university-level sources from the competent regulator's institution list; no arbitrary shortlist substitutes for a regulator-derived inventory.

Every follow-up must record last-checked date, official evidence, unresolved authority/endpoint/access questions and source-family state. Do not mark a region complete while any required dimension is unassessed.

## 8. Non-activation and acceptance boundary

This matrix does not create source or endpoint records, initiate HTTP requests from the collector, authorize scraping or approve collection. No source may be added to PostgreSQL until authority, exact endpoint, access method, terms, robots/access policy, privacy, copyright, retention, rate limit, owner, reviewer, parser compatibility and source-specific tests are recorded and approved. The collector remains fixture-only; no live collection, Telegram publishing or external alert delivery is authorized by this document.
 






## 6.7 European national research-funder cross-check (2026-12-13)

Science Europe's official member directory identifies national research-funding organisations across 31 European countries and distinguishes funding organisations from research-performing organisations. It is used here as a discovery cross-check, not as a substitute for each agency's legal mandate, current call, eligibility rules or national university/environment source map.

| Country | Official research-funder lead | Role and remaining validation |
|---|---|---|
| Austria | Austrian Science Fund (FWF): https://www.fwf.ac.at/ | National basic-research funding organisation; verify current programme and international applicant/host rules. |
| Belgium | F.R.S.-FNRS: https://www.frs-fnrs.be/ ; Research Foundation Flanders (FWO): https://www.fwo.be/ | Separate funders for French-speaking and Flemish research systems; map regional education/environment authorities separately. |
| Bulgaria | Bulgarian National Science Fund: https://www.fni.bg/ | National research-funding lead; verify current calls, legal applicant and host requirements. |
| Croatia | Croatian Science Foundation: https://hrzz.hr/ | National research funding and science-development lead; verify programme eligibility. |
| Czechia | Czech Science Foundation (GAČR): https://gacr.cz/ | Basic-research funding organisation; distinguish from applied-innovation agencies. |
| Denmark | Independent Research Fund Denmark: https://dff.dk/ ; Danish National Research Foundation: https://dg.dk/ | Two distinct national funders with different grant purposes; validate each call independently. |
| Estonia | Estonian Research Council: https://etag.ee/ | National research funding and researcher-support agency. |
| Finland | Research Council of Finland: https://www.aka.fi/ | National public research funder; preserve Finnish/Swedish/English programme variants. |
| Hungary | National Research, Development and Innovation Office: https://nkfih.gov.hu/ | National RDI funding and programme administration; check current calls and eligible applicants. |
| Iceland | Icelandic Centre for Research (Rannís): https://www.rannis.is/ | National research and innovation funding/administration lead; verify current scheme and host conditions. |
| Ireland | Research Ireland: https://www.researchireland.ie/ ; Health Research Board: https://www.hrb.ie/ | National cross-disciplinary research funder and separate health-research funder. |
| Italy | Ministry of University and Research (MUR): https://www.mur.gov.it/ ; National Research Council (CNR): https://www.cnr.it/ | Ministry policy/programme authority and major public research-performing organisation are distinct roles; identify the actual grant issuer per call. |
| Latvia | Latvian Council of Science: https://lzp.gov.lv/ | National science-policy and funding programme lead; validate call and language coverage. |
| Lithuania | Research Council of Lithuania: https://www.lmt.lt/ | National research funding and programme lead. |
| Luxembourg | Luxembourg National Research Fund: https://www.fnr.lu/ | National research funder; validate investigator/host eligibility. |
| Netherlands | Dutch Research Council (NWO): https://www.nwo.nl/ | National research funding organisation; preserve Dutch and English call content. |
| Norway | Research Council of Norway: https://www.forskningsradet.no/en/ | National research and innovation funding organisation. |
| Serbia | Science Fund of the Republic of Serbia: https://fondzanauku.gov.rs/ | National research funding lead; validate current calls and foreign-partner eligibility. |
| Slovakia | Slovak Research and Development Agency (APVV): https://www.apvv.sk/ | National R&D funding lead; verify programme and host restrictions. |
| Slovenia | Slovenian Research and Innovation Agency (ARIS): https://www.aris-rs.si/en/ | National research and innovation funding agency. |
| Sweden | Swedish Research Council: https://www.vr.se/ ; FORMAS: https://formas.se/en/ ; Vinnova: https://www.vinnova.se/en/ | Separate general research, environment/agriculture/spatial-planning, and innovation funders; do not merge their authority roles. |
| Switzerland | Swiss National Science Foundation (SNSF): https://www.snf.ch/en | National research funder; check current international collaboration and applicant rules. |
| Ukraine | National Research Foundation of Ukraine: https://nrfu.org.ua/ | National research funder; assess current operational status and call availability in the context of the country's conditions. |

**Evidence and limits:** Science Europe's member directory (https://www.scienceeurope.org/about-us/members/?type=Research+Funding+Organisation+(RFO)) describes its members as major national research-system organisations and identifies their roles. It is a discovery cross-check. It does not establish that every listed institution accepts foreign individual applications or that a call is currently open. University directories, scholarships, environmental authorities, events and local-language channels remain separate work.

## 6.8 Pacific regional education, research and environment coverage (2026-12-13)

| Regional source | Official starting point | Authority role and coverage boundary |
|---|---|---|
| University of the South Pacific (USP) | https://www.usp.ac.fj/ | Regional tertiary institution jointly owned by 13 Pacific Island countries; maps education, postgraduate research, university events and regional research centres. It is not a substitute for each country's national university regulator. |
| USP postgraduate research scholarships | https://www.usp.ac.fj/research/pg-affairs/post-graduate-scholarships/ | Official postgraduate scholarship discovery surface. The 2027 Pacific Scholarship for Excellence in Research & Innovation (PSERI) page advertises Masters/PhD research awards; eligibility, host-unit, nationality and deadline must be checked against the current call. |
| USP PEUMP II scholarship | https://www.usp.ac.fj/institute-of-marine-resources/pacific-european-union-marine-partnership-peump-ii-scholarship/ | 2027 Masters/PhD call for eligible citizens of named Pacific Island countries in fisheries, oceans, ecosystems, climate, blue economy and related themes; not a general global award. |
| Australia Awards Pacific Scholarships | https://www.dfat.gov.au/people-to-people/australia-awards/australia-awards-pacific-scholarships-aaps | Australian Government regional scholarship route for specified Pacific developing countries and Pacific tertiary institutions. Participating-country and host-country restrictions are explicit and can change. |
| Pacific Community (SPC) | https://www.spc.int/ | Intergovernmental regional technical, scientific and research organisation serving Pacific members; discovery for regional research, data, technical publications and events, not a national grant authority. |
| Pacific Regional Environment Programme (SPREP) | https://www.sprep.org/ ; country profiles: https://prismss.sprep.org/country-profiles | Regional environmental organisation and country-profile discovery layer for Pacific Island countries/territories; national environment ministries and regulators must still be mapped individually. |
| Pacific Islands Forum Secretariat | https://forumsec.org/ | Regional intergovernmental policy and announcements source; not a national scholarship or research-funder substitute. |

The USP is jointly owned by 13 Pacific Island governments, while SPREP and SPC have broader and different membership/mandate boundaries. Do not treat their membership lists as identical or infer that a regional programme covers every Pacific territory. The Australia Awards Pacific Scholarships page currently identifies participating countries and specific study locations; eligibility must be taken from the current official notice.

## 7. Global gap register and next coverage pass

This matrix remains non-exhaustive. The next research cycle must systematically map every sovereign state and relevant territory:

1. Complete MENA authorities, university directories and environment systems. Qatar, Iraq, Yemen and Bahrain have partial scholarship/research/environment leads; Palestine, Libya, Syria, Sudan, Mauritania, Somalia, Comoros and Djibouti still need authority-role and source-family completion.
2. Continue African national research councils, scholarship boards, universities and environmental regulators. Basic official institutional/discovery records now exist for all 20 SGCI member countries. Direct funder/council checks cover Angola, Botswana, Burkina Faso, Côte d’Ivoire, Ghana, Kenya, Malawi, Mozambique, Namibia, Nigeria, Rwanda, Senegal, South Africa, Tanzania, Uganda, Zambia and Zimbabwe; Ethiopia and Sierra Leone are classified as discovery/coordination systems, and Togo's proposed fund remains under development. Funder-level completeness and non-SGCI systems remain open.
3. Complete South/East/Southeast Asia, including China, Republic of Korea, Malaysia, Mongolia, Central Asia and smaller systems; keep national and university sources distinct.
4. Extend European country coverage beyond the current funder leads to national education/scholarship portals, university recognition registers, environment regulators, local-language channels and current programme verification. The funder cross-check does not close national coverage.
5. Complete Latin American and Central American national research councils, state/provincial agencies, scholarships, universities and environmental authorities; Chile, Mexico and parts of Central America remain open.
6. Complete Canada and United States domain-specific federal, provincial/state, scholarship, university and environment sources.
7. Use Pacific regional institutions as cross-border discovery anchors, then map national education, research, university and environment authorities for each Pacific state and territory individually.
8. For every country, derive university-level coverage from the competent regulator's official institution list; no arbitrary shortlist substitutes for a regulator-derived inventory.

Every follow-up must record last-checked date, official evidence, unresolved authority/endpoint/access questions and source-family state. Do not mark a region complete while any required dimension is unassessed.


## 6.9 Central America, Mexico and Chile funding discovery tranche (2026-12-13)

| Region | Country / programme | Official starting point | Authority role and remaining validation |
|---|---|---|---|
| Central America | Guatemala | FONACYT / SENACYT: https://fondo.senacyt.gob.gt/ ; open-call status: https://fondo.senacyt.gob.gt/index.php/convocatorias-abiertas | National competitive science and technology fund administered through SENACYT, with human-capital, research, innovation and science-popularisation lines. The official open-calls page currently says no FONACYT calls are active; do not present archived 2026 programmes as open. Citizen and institutional registration requirements apply by scheme. |
| Central America | Panama | SENACYT calls: https://www.senacyt.gob.pa/convocatorias/ ; research and development funding: https://www.senacyt.gob.pa/en/convocatoria-publica-de-fomento-a-la-investigacion-y-desarrollo-fid-2026/ | National science/technology authority with research grants, mobility and human-capital programmes. The FID 2026 proposal window closed 6 October 2026; the closed-call archive is useful for historical programme discovery, not current availability. Applicant entity and Panama-affiliation requirements apply. |
| Central America | Costa Rica | MICITT: https://micitt.go.cr/ ; 2026 CTI scholarship discovery: https://micitt.go.cr/el-sector-informa/oportunidades-de-becas-2026 | National science, technology and telecommunications ministry; the scholarship page is a curated disclosure service, not the issuer of each award. Trace each opportunity to the cooperating institution and verify current cycle and nationality rules. |
| Mexico | Mexico | SECIHTI research call: https://secihti.mx/sala-de-prensa/secihti-lanza-convocatoria-nacional-de-investigacion-cientifica-y-humanistica-2026/ ; national scholarships: https://secihti.mx/becas-nacionales/ ; AMEXCID foreign scholarships: https://www.gob.mx/amexcid/en/acciones-y-programas/becas-para-extranjeros-29785 | SECIHTI is the federal science, humanities, technology and innovation authority and publishes research calls and national postgraduate scholarships. National scholarship eligibility includes foreign nationals enrolled in eligible Mexican postgraduate programmes under each call. AMEXCID's 2026 foreign-student scholarship call is a separate international-student route; verify cycle and bilateral country eligibility. |
| Chile | Chile | ANID: https://www.anid.cl/ ; Ministry funding/calls: https://minctci.gob.cl/financiamiento ; scholarship information: https://minctci.gob.cl/becas | ANID administers national research funding and human-capital scholarships; the ministry pages provide official programme discovery. Some national scholarship schemes require Chilean nationality or permanent residence; do not assume open international eligibility. |

**Unresolved country coverage after this tranche:** Belize, El Salvador, Honduras and Nicaragua now have country-level primary authority/discovery leads, but the remaining Central American national university/environment systems are not mapped completely. A country lead is not proof of national research-funder coverage. Preserve Spanish-language originals and distinguish funder, policy ministry, scholarship administrator, university host and external programme issuer.

## 7. Global gap register and next coverage pass

This matrix remains non-exhaustive. The next research cycle must systematically map every sovereign state and relevant territory:

1. Complete MENA authorities, university directories and environment systems. Qatar, Iraq, Yemen and Bahrain have partial scholarship/research/environment leads; Palestine, Libya, Syria, Sudan, Mauritania, Somalia, Comoros and Djibouti still need authority-role and source-family completion.
2. Complete African national research councils, scholarship boards, universities and environmental regulators beyond the current SGCI cross-check and selected national tranches.
3. Complete South/East/Southeast Asia, including China, Republic of Korea, Malaysia, Mongolia, Central Asia and smaller systems; keep national and university sources distinct.
4. Extend European country coverage beyond current funder leads to national education/scholarship portals, university recognition registers, environment regulators, local-language channels and current programme verification.
5. Complete Latin America and Central America national research councils, state/provincial agencies, scholarships, universities and environmental authorities. Chile and Mexico now have federal science/research leads; Guatemala and Panama have research-funding leads; country-level discovery leads have now been added for Belize, El Salvador, Honduras and Nicaragua; their national university, research-funder and environment sub-agency coverage remains partial, and related national coverage remains open.
6. Complete Canada and United States domain-specific federal, provincial/state, scholarship, university and environment sources.
7. Use Pacific regional institutions as cross-border discovery anchors, then map national education, research, university and environment authorities for each Pacific state and territory individually.
8. For every country, derive university-level coverage from the competent regulator's official institution list; no arbitrary shortlist substitutes for a regulator-derived inventory.

Every follow-up must record last-checked date, official evidence, unresolved authority/endpoint/access questions and source-family state. Do not mark a region complete while any required dimension is unassessed.


## 6.10 Belize, El Salvador, Honduras and Nicaragua — authority coverage update (2026-12-13)

| Country | Education / scholarships | Research / technology | Environment / climate | Current gap status |
|---|---|---|---|---|
| Belize | MoECST official scholarship noticeboard; 2026/27 Commonwealth notice was restricted to Belize nationals/refugees permanently resident and its study start date has passed. | University of Belize Environmental Research Institute mapped; Belize Fund for a Sustainable Future is a non-governmental project grant fund for eligible organisations, not individual scholarships. No national competitive research council verified. | Department of the Environment, Ministry of Sustainable Development, and National Meteorological Service identified. | Country-level leads added; university register, national research-funder verification, fisheries/forestry/biodiversity and water sub-agencies remain open. |
| El Salvador | CONACYT 2026 complementary scholarship programme identified but restricted to Salvadorans resident in El Salvador and closed 15 November 2026; ESCO is a foreign-opportunity coordination/discovery channel. | CONACYT and National Science and Technology Platform provide national research-system, project, researcher and indicator discovery. | MARN and its Observatory of Threats and Natural Resources identified as national environment and monitoring authority. | Country-level primary leads added; current institutional remit, university register and individual research-office coverage remain open. |
| Honduras | UNAH DICIHT research scholarships identified; eligibility is limited to active UNAH students/faculty and its official 2026 II call was marked open on 13 December 2026. | UNAH DICIHT is an institutional funding and research-development channel; no separate national competitive research funder established in this pass. | SERNA and CENAOS identified as environmental authority and national atmospheric/oceanographic/seismic monitoring service. | Country-level primary leads added; national research-funder verification, university register and water/biodiversity/protected-area coverage remain open. |
| Nicaragua | MINED is a national education authority; no current national postgraduate scholarship board verified. | CONICYT is not current: the official 2022 legal instrument repealed its 1995 founding decree and describes a new national science/knowledge/technology/research/innovation cabinet. Current operational funder and grant programmes remain unverified. | MARENA and INETER identified as national environment and scientific/meteorological/hydrological/territorial authorities. | Country-level authority leads added; current research-governance successor, national funding, university register and biodiversity/water/local-language channels remain open. |

**Interpretation:** the four-country *discovery presence gap* is closed for Belize, El Salvador, Honduras and Nicaragua: each now has at least one primary official authority/source lead recorded across the relevant national systems. This does **not** close the full country coverage requirement, certify a national grant agency in every country, or establish exhaustive university, scholarship, environmental sub-agency, event and local-language coverage. Nicaragua's national research-funder gap remains explicitly unresolved. All entries are research candidates only; none is registered, endpoint-tested, approved or enabled.

## 6.11 African national research-funder direct verification tranche (2026-12-13)

| Country | National authority / official source | Research and funding role | Current status / eligibility boundary |
|---|---|---|---|
| Burkina Faso | FOSER research window: https://foser.bf/guichets/recherche-innovation | Successor funding structure merging FONER, FONRID and FAFPA; separate research/innovation, higher-education and vocational-training windows. | Research call FOSER/AAP1/PCD/2026 closed 9 December 2026; research window currently reports no open calls. |
| Côte d’Ivoire | FONSTI: https://fonsti.org/ ; applied-research calls: https://fonsti.org/appels_a_projets/recherche-appliquee/ | National competitive research and innovation fund. | Official application documents updated 21 August 2026; current-call index is dynamically rendered. Do not mark any call open without a live call-specific check. |
| Malawi | NCST: https://ncst.mw/ ; grants portal: https://www.grants.ncst.mw/ | National science and technology fund administration, including small dissertation, travel and research-dissemination grants. | Grants portal showed zero active calls; PPP research call expired 4 December 2026. |
| Tanzania | COSTECH: https://costech.or.tz/ ; NISSTI grant register: https://nissti.costech.or.tz/information-portal/grants-permits-rd/grant-register | National research coordination and NFAST funding; public grant register supports source discovery. | Competitive grant procedures are institutionally/nationally restricted to eligible Tanzanian researchers; no current general open call verified. |
| Uganda | UNCST: https://www.uncst.go.ug/ ; NRIMS: https://research.uncst.go.ug/ | National science and technology coordination/regulatory body; NRIMS supports funding applications, research clearance and ethics services. | NRIMS showed zero active calls. UNCST platform presence does not make UNCST the award issuer for every listing. |
| Zambia | NSTC STI Youth Fund: https://www.nstc.org.zm/index.php/science-technology-and-innovation-youth-fund-stiyf-page-layout-content/ | Youth-focused research, product development and innovation programme. | Zambian youth aged 18–35 with a valid national registration card; annual calls, no currently open deadline verified. |

**Coverage effect:** direct national evidence now strengthens six previously identified country leads. It does not establish that any programme is open to foreign individual applicants, nor that every country's university, research, environment and scholarship source families are complete.

## 6.12 African research and innovation fund direct verification (2026-12-13)

| Country | National authority / official source | Research and funding role | Current status / eligibility boundary |
|---|---|---|---|
| Angola | FUNDECIT: https://www.fundecit.ao/submissao_projectos.aspx?id=13&menu=Submit_Project | Public scientific and technological development foundation with 2026 research-project, publication and conference-support notices. | Research project calls require eligible Angolan institutional leadership; confirm deadlines in each edital guide. |
| Botswana | Botswana Innovation Fund: https://bif.co.bw/ | Public innovation grant facility for Botswana-domiciled private-sector companies, supporting TRL 4–8 product development and commercialisation. | No open call; not a general national research fund or individual scholarship. |
| Mozambique | FNI: https://fni.gov.mz/ ; official calls: https://eventos.fni.gov.mz/ | National research fund for scientific research, innovation, technology transfer and thesis-related support. | 2026 innovation calls have closed; institutional and country-based eligibility applies. |
| Namibia | NCRST: https://www.ncrst.na/ ; grants: https://gms.ncrst.na/ | Statutory national research fund and grants management authority. | Zero active grants shown at verification; annual calls depend on available funding. |
| Rwanda | NCST / NRIF: https://www.ncst.gov.rw/ ; RIGMS: https://rigms.ncst.gov.rw/ | National competitive research and innovation fund across priority science domains. | 2026 calls reviewed in this pass closed in October and December; eligible Rwanda-based institutions lead proposals. |

**Coverage effect:** five additional direct national authority/fund checks have been completed, including one separate private-sector innovation fund. The broader Africa and global country map remains incomplete.

## 6.13 African research policy and opportunity-discovery coverage (2026-12-13)

| Country | Official authority / source | Role | Status / eligibility interpretation |
|---|---|---|---|
| Ethiopia | HETRIIL, Ministry of Education: https://hetriil.moe.gov.et/hetriil/research-calls | Research-call aggregator for universities, industry and partners. | 41 records listed; incomplete/stale records require issuer-level verification. Not a national grant funder. |
| Senegal | MESRI/DFRSDT: https://mesrisenegal.sn/page/la-direction-du-financement-de-la-recherche-scientifique-et-du-developpement-technologique ; ANRSA: https://anrsa.sn/ | National research-funding directorate, applied-research valorisation agency and opportunity discovery. | SGCI 2026 call closed 25 September; ANRSA's ForSciences exhibition call closes 16 December 2026 and is not a research grant. |
| Sierra Leone | MTHE / NSTIC: https://www.mothe.gov.sl/2026/02/02/mthe-nstic-review-grant-funded-research-projects-as-studies-near-completion/ | National STI council and ministry; external grant mobilization and research coordination. | Five ACT-supported projects are documented; no standalone national grant fund or active national call is established by this evidence. |
| Togo | Ministry of Higher Education and Research: https://edusup.gouv.tg/ | National research-policy lead. | National science and innovation fund is still under development; no operational competitive grant fund verified. |
| Zimbabwe | RCZ: https://rcz.ac.zw/ ; opportunities: https://rcz.ac.zw/opportunities.php | Research council, grants portal and research-permit regulator. | No current open national grant was confirmed; foreign researcher registration and local affiliation requirements apply. |

**Coverage effect:** policy, research-coordination and discovery systems have been directly checked in five additional country systems. These records do not imply a currently open grant or foreign-applicant eligibility.


## 6.14 Arab States — complete 22-country coverage baseline (2026-12-13)

The Arab-state coverage scope includes all 22 League of Arab States members across Africa and Asia: Algeria, Bahrain, Comoros, Djibouti, Egypt, Iraq, Jordan, Kuwait, Lebanon, Libya, Mauritania, Morocco, Oman, Palestine, Qatar, Saudi Arabia, Somalia, Sudan, Syria, Tunisia, United Arab Emirates and Yemen.

The detailed country-by-country work register is [docs/57 — Arab States University and Environment Coverage](57_ARAB_STATES_UNIVERSITY_AND_ENVIRONMENT_COVERAGE.md). UNESCO/ENIC-NARIC country authority information, the Association of Arab Universities, INQAAHE and UNEP national focal-point directories are discovery/cross-check layers only. The competent national authority remains primary for recognized university lists and legal environmental mandates.

**Coverage state:** all 22 states are in scope; this baseline does not mark any country complete. National regulator-derived university lists, institution-level graduate/research channels, environmental regulators, climate/meteorological/hydrological/biodiversity agencies, scholarship/research funders and local-language channels remain to be checked country by country. No source registration, endpoint test, live collection or Staging is authorized by this matrix update.

## 6.15 East and Southeast Asia — university and environmental authority verification tranche (2026-12-13)

| Country | Higher-education authority/register | Environmental authority/data source | Coverage and limitations |
|---|---|---|---|
| China | Ministry of Education national HEI list (2026-06-18): https://www.moe.gov.cn/jyb_xxgk/s5743/s5744/202606/t20260618_1441074.html | Ministry of Ecology and Environment: https://english.mee.gov.cn/ ; https://www.mee.gov.cn/ | National register reports 3,196 mainland HEIs, excluding Hong Kong, Macao and Taiwan. MEE publishes air, water, marine, climate and environmental-quality information. Chinese-language normalization and provincial authorities remain to map. |
| Republic of Korea | AcademyInfo university disclosure system: https://www.academyinfo.go.kr/ ; KCUE system overview: https://www.kcue.or.kr/en/work/disclosure.php | Ministry of Climate, Energy and Environment: https://eng.mcee.go.kr/ | 402 institutions subject to disclosure in October 2026; 65 disclosure items across 14 areas. Distinguish disclosed institutions from universities, accredited institutions and visa-certified providers. MCEE lists NIER, NIBR, GIR and other subsidiary bodies for separate mapping. |
| Malaysia | MOHE/JPT public-university directory: https://jpt.mohe.gov.my/portal/index.php/en/hei/public-hei/public-universities ; MQA Malaysian Qualifications Register: https://www.mqa.gov.my/mqr/english/eperutusan.cfm | Department of Environment: https://www.doe.gov.my/en/utama-english/ ; MyEQMS: https://eqms.doe.gov.my/ | MOHE's 2026–2035 blueprint reports 544 HEIs across multiple categories, including 20 public universities; MQA maintains programme/qualification accreditation data. DOE's national monitoring includes air, river and marine water. 544 is not a university count; system access terms remain to review. |

**Coverage effect:** the previous Asia gap list is narrowed for China, Republic of Korea and Malaysia at the national authority/register level. This does not complete their universities, research-funder schemes, graduate-school opportunities, subnational environmental agencies, or source endpoint validation.


## 6.16 Central Asia and Mongolia — national higher-education/environment authority tranche (2026-12-13)

| Country | Higher-education authority/register | Environmental authority/data source | Coverage and limitations |
|---|---|---|---|
| Kazakhstan | Ministry of Science and Higher Education EPVO (https://epvo.kz) and official government HEI list (updated 20 February 2026). Government portal reports 132 operating HEIs across state, non-state and branch categories. | Ministry of Ecology and Natural Resources (https://www.gov.kz/org/ecogeo/about?lang=en); national monitoring bulletins (https://www.gov.kz/org/ecogeo/activities/14830). | Environmental monitoring includes air, precipitation, water, soil, meteorology, radiation and transboundary pollution; Kazhydromet is a separate operational provider. Reconcile the EPVO and current legal HEI register. |
| Uzbekistan | Ministry-linked HEMIS statistical platform (https://stat.edu.uz/higher-edu/universities); government briefing reports 207 HEIs (101 state, 74 non-state, 32 foreign/branches). | National Committee on Ecology and Climate Change (https://gov.uz/en/eco/faq); national monitoring system and ECODATA biodiversity platform (https://gov.uz/en/eco/activity_page/atrof-muhit-monitoringi ; https://gov.uz/en/migration/news/view/199584). | The statistical page returned zero rows during this check despite describing live HEMIS data; do not interpret as zero institutions. Environmental monitoring is distributed across the ecology committee, hydrometeorological service, water, geology, agriculture and forestry bodies. |
| Mongolia | Ministry of Education and Science 2026/2027 statistics (https://moe.gov.mn/statistics-industry?category_id=11403); MNCEA is listed as an affiliated accreditation body. | Ministry of Environment and Climate Change policy page (https://mecc.gov.mn/en/Policy%20and%20Priorities). | Ministry reports 68 universities and colleges (46 universities, 22 colleges); obtain current MNCEA accreditation register. Environmental ministry mandate verified; monitoring, hydrology, meteorology and biodiversity data systems remain to map. |

**Coverage effect:** three Central Asian/Mongolian country systems now have official higher-education and environment authority leads. The Uzbekistan live HEI list retrieval failure and the need for MNCEA accreditation records remain explicit gaps. No source has been registered, endpoint-tested or enabled.


## 6.17 Uganda — national higher-education and environmental authority verification (2026-12-13)

| Country | Higher-education authority/register | Environmental authority/data source | Coverage and limitations |
|---|---|---|---|
| Uganda | NCHE live licensed-institutions register (https://unche.or.ug/institutions/) and university list (https://unche.or.ug/universities/); Ministry of Education and Sports higher-education page (https://www.education.go.ug/higher-education/). | National Environment Management Authority (NEMA): https://www.nema.go.ug/en/ ; institutional framework: https://www.nema.go.ug/en/institutional-framework/ ; National Environment Act 2019. | NCHE lists 170 mixed higher-learning entries: 64 universities, 21 ODAIs, 68 OTIs and 17 campuses. These categories must not be conflated. NEMA is the principal national environmental regulator; Ministry of Water and Environment and specialist water, meteorological and biodiversity data providers remain separate mapping tasks. |

**Coverage effect:** Uganda's regulator-derived institution list and statutory environmental regulator are now directly identified. Institution-level graduate/research channels and specialist environmental data services remain outstanding. No source registration, endpoint test, live collection or Staging is authorized by this documentation update.
