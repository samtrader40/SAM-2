# Initial Environmental Source Candidate Inventory — Research Baseline

**Document ID:** SRC-001  
**Status:** Research candidates only — none are registered, tested, approved, or enabled in SAM-2.  
**Research date:** 2026-12-12  
**Collection boundary:** Global coverage with MENA priority; Arabic and English discovery; RSS/Atom adapters only in the current collector.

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
