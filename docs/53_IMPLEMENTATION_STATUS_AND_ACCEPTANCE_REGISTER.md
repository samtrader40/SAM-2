# SAM-2 Implementation Status and Acceptance Register

**Register version:** 1.0  
**Baseline branch:** main  
**Latest repository checkpoint reviewed:** 22f914cd76e48e0d6132f87367b234e740932173 (main)  
**Status:** Living governance record.

## 1. Status vocabulary

| State | Meaning |
|---|---|
| Specified | Requirements or design are documented; implementation is not implied. |
| Implemented | Code or operational artifacts exist in the repository. |
| CI-verified | Relevant automated checks passed. This is not host deployment evidence. |
| Fixture-only accepted | Tested against synthetic/local fixtures; no live external source is implied. |
| Staging-verified | Installed and exercised in staging with recorded operator evidence. |
| Production-approved | Explicit operational/governance approval exists for the exact deployment or source. |
| Active | The capability is actually enabled in the target environment. |

A passing CI run cannot establish Staging-verified, Production-approved, or Active.

## 2. Repository baseline

The repository contains numbered records through Stage 52 plus the taxonomy framework. The implementation baseline includes PostgreSQL migrations, source lifecycle and scheduler services, fixture-based secure collection, opportunity intake/evidence processing, human review and reviewer access controls, security/operational alert records, backup tooling, and read-only metrics artifacts.

The implementation checkpoint is Stage 52, `bf572bd140aefdd600b164c61c00a67364aa51a9`, followed by documentation-only regional inventory updates through `863682fefb6f6a850bc21e9cb7c7ebb78d86b9c8`. Stage 52 Runtime CI run `48997151305` (#341) completed successfully. Stage 51 PostgreSQL workflow and backup/restore CI evidence are recorded separately below. These establish automated test evidence only, not staging or production deployment.

## 3. Delivery register

| Area / documents | Repository evidence | Current state | Remaining acceptance evidence |
|---|---|---|---|
| Scope, requirements, architecture, taxonomy (01–18 and taxonomy) | Approved project baseline and specifications | Specified / governed | Implement downstream capabilities; taxonomy coverage in code is not assumed. |
| PostgreSQL schema and source control plane (19–23) | Migrations, source registry/lifecycle, scheduler and run manager | Implemented; CI-tested | Deployment-specific database ownership, credentials, migration rehearsal, operator evidence. |
| Secure collection runtime (24–25) | Pinned-address HTTPS transport, constrained RSS/Atom parsing, safe persistence, runbook | Fixture-only accepted; CI-tested | Source governance, endpoint-specific test, staging pilot, explicit activation approval. |
| Operational readiness and onboarding (26) | Health snapshot, durable internal alert lifecycle, procedures | In progress | Staging host rehearsal, external alert route approval/testing, accountable operator, restore drill, source governance. |
| Candidate inventories and domain policies (27–30, 54–55) | Expanded environmental, education/opportunity and scientific research candidate inventories; cross-domain country coverage register and global source coverage matrix | Existing discovery baseline; in-scope regional completeness remains non-exhaustive and sources are not onboarded | Complete and reconcile all 22 Arab League member states across Africa and Asia, plus East Asia, South Asia and all of Europe. Do not expand other regions. Verify authority, exact endpoint, access terms and adapter fit before any source-specific onboarding. Documentation does not activate a source. |
| Opportunity processing and persistence (31–35) | Deterministic normalization, validation, PostgreSQL persistence, candidate intake, feed extraction/orchestration | Implemented; CI-tested on fixtures | Broader evidence-backed validation and controlled staging source pilot. No live source enabled. |
| Official evidence and human review (36–40) | Field-level evidence, immutable assessments/decisions, reviewer leases, authenticated API/console, administration/hardening | Implemented; CI-tested | Operational deployment, security review, reviewer ownership and production access approval. |
| Security events and operational alert lifecycle (41–42) | Append-only security/incident and alert transition records | Implemented; CI-tested | Staging validation and separately approved external delivery/incident escalation. |
| Database roles and process lifecycle (43–44) | Migration/runtime role separation; cooperative shutdown and hardened systemd templates | Implemented; CI-tested | Host installation, least-privilege credentials, capacity measurement, operator-led SIGTERM/restart rehearsal. |
| Backup and recovery (45–47) | Read-only backup role, verified archive/manifest, retention controls, freshness/integrity/capacity checks | Implemented; isolated CI restore-tested | Encrypted production storage, off-host replication, approved retention, RPO/RTO, staging restore drill. |
| Metrics and alert rules (48–49) | Read-only exporter and versioned Prometheus alert rules | Implemented; CI-verified | Host collector, threshold review, Prometheus scrape, Alertmanager ownership and delivery test. |
| Atomic metrics output and optional schedule (50–51) | Atomic local textfile writer and hardened optional systemd templates | Implemented; CI-verified | Host provisioning, permissions, manual write/read test, installation and operator-controlled timer activation. |
| Metrics deployment preflight (52) | Read-only host readiness command | Implemented; CI-verified | Run against intended host; ready is advisory, not authorization to enable timer. |
| Scoring, integrated intelligence, reporting and archive | Requirements and upstream evidence/intake components | Not accepted end-to-end | Complete evidence-grounded scoring/evaluation/reporting/archive with versioned rationale and human controls. |
| Telegram and dashboard/API delivery | Specifications and selected reviewer API/console | Not accepted as end-user delivery; disabled | Publication policy enforcement, idempotency, access controls, archive integration, deployment tests, release approval. |

## 4. Mandatory release gates

1. **Scope and isolation:** changes belong to SAM-2 only; do not import unrelated project data, credentials, schemas, or workflows.
2. **Evidence before status:** every status claim links to code/tests or an operator-approved deployment record.
3. **Source governance:** no endpoint activation without source-specific authority, terms, privacy, copyright, robots/access, rate-limit, endpoint, and owner review.
4. **Fail closed:** unknown, conflicting, unsafe, or unverified data remains pending/review-required; never fabricate facts or imply approval.
5. **Human review:** material uncertainty, conflict, high impact, or policy flags require accountable human disposition.
6. **Operational separation:** CI, fixture acceptance, staging verification, production approval, and active state are recorded separately.
7. **Database and recovery:** migrations, role boundaries, backups, restore evidence, retention, and recovery objectives require target-environment review.
8. **External integrations:** monitoring destinations, paid services, Telegram, and public dashboard exposure require explicit security, ownership, and release approval.
9. **No side effects from preflight:** health checks, metrics exporters, preflight commands, and documentation remain read-only unless separately authorized.
10. **Phase progression:** do not start a dependent release phase until current tests and acceptance evidence are reviewed and pass.

## 5. Current blockers

- No production source endpoint is enabled; live collection is not active.
- No staging-host deployment or operator-led process restart rehearsal is evidenced by reviewed CI records.
- No production encrypted/off-host backup arrangement, approved retention, RPO/RTO, or staging restore drill is evidenced.
- External alert delivery, Alertmanager routing, and incident escalation are not configured or approved.
- Coverage across all 22 Arab states, East Asia, South Asia and Europe remains non-exhaustive; exact endpoint/access and source-governance verification are outstanding. Other regions are frozen as legacy reference material and must not receive further expansion.
- End-to-end scoring/evaluation/reporting/archive delivery is not accepted.
- Telegram publishing and end-user dashboard delivery remain disabled/not accepted.

## 6. Next controlled sequence

1. Reconcile the existing inventories against the locked active scope: all 22 Arab League members across Africa and Asia, East Asia, South Asia and all of Europe. Deduplicate country, institution and source records across documents 27, 29, 30, 54 and 55. Do not add or expand any other region.
2. Use the Staging Operations Pack (56) to provision and review an isolated staging host, identities, secrets, process supervision, backup target, metrics collector and accountable operators.
3. Execute operator-led staging rehearsals and record results; do not infer them from CI.
4. Conduct a staging backup/restore drill and document recovery measurements and approved objectives.
5. Approve and test one low-risk staging source only after its complete governance record is reviewed and the user/operational approval gate is satisfied.
6. Integrate scoring, evaluation, reporting and archive as a separately tested phase.
7. Revisit Telegram and dashboard only after preceding evidence and publication gates are accepted.

## 7. Change control

Update this register with each material phase change. Record commit SHA, exact workflow/run evidence, test scope, limitations, operator identity/approval where relevant, and remaining blockers. Never convert a fixture/CI result into a deployment claim.


## 8. Latest controlled verification

- **Backup timestamp identity correction:** `src/sam_runtime/backup.py` now captures one UTC creation timestamp before `pg_dump` and uses it for both the archive filename and manifest. This prevents a long-running dump from producing a valid archive that fails the five-minute manifest/filename identity check.
- **Regression coverage:** `tests/unit/test_backup.py` simulates a ten-minute elapsed interval and verifies that the manifest remains bound to the archive's start timestamp.
- **Evidence:** commit `2b9fce3ab51644182ed4919e6daaf1bd4cf44f26`; Runtime tests run `49038346966` completed successfully on Python 3.11 and 3.12, including unit tests, compile checks, service-template checks, and Prometheus rule syntax validation.
- **Limit:** this is CI verification of the timestamp correction only. It does not establish a staging restore drill, production backup deployment, encrypted/off-host storage, approved retention, or RPO/RTO. Existing PostgreSQL 16 backup/restore CI evidence remains a separate CI result and is not promoted to staging or production acceptance.

- **Scientific Research & Technology inventory:** initial candidate tranche added in `docs/54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md` (commit `dd3d9d14bcb18c4adc10f59b092f68f045c28c7a`). This closes the missing-inventory documentation gap only; country coverage, source governance, exact endpoint tests, adapter support, and activation remain outstanding.


## 9. Backup and recovery CI evidence review

- **Stage 45 isolated restore rehearsal:** PostgreSQL workflow run `48992324205` completed successfully. The job passed role preparation, migrations, SQL smoke tests, integration tests, PostgreSQL 16 client wrapper preparation, backup creation and verification using the dedicated read-only backup identity, and restore into the separate `sam_restore` database with core-table row-count comparison.
- **Stage 46 backup freshness:** PostgreSQL workflow run `48993664781` completed successfully, including the same backup/restore path and the database integration suite for freshness and integrity alert behavior.
- **Stage 47 storage capacity:** PostgreSQL workflow run `48994459050` completed successfully, including the backup/restore path and database integration for storage-capacity alert persistence and recovery.
- **Current interpretation:** these are PostgreSQL 16 CI rehearsals against disposable synthetic test data. They verify archive creation, archive readability, isolated restore execution, and the configured core-table row-count checks. They do not prove byte-for-byte or row-by-row equivalence of every table, staging-host restore performance, off-host recovery, production encryption, approved retention, or measured RPO/RTO.
- **Branch hygiene:** the three historical backup branches remain diverged from `main`; their changes are not to be merged wholesale. Relevant backup, freshness, and storage-capacity functionality is already present on `main`, and the recovery workflow content is already present there. Any remaining branch-only change requires file-level review before selective adoption.


- **Restore content-equivalence strengthening:** database workflow commit `ab128674bda1d32a24d0f13d9774b3e46180e4b3` adds deterministic row-content MD5 comparisons, in addition to row counts, for `sources`, `source_endpoints`, `source_runs`, and `source_observations` after isolated restore. Database migrations workflow run `49039089338` (run #283) completed successfully; job `postgres-migrations` and the `Restore backup and compare core records` step both completed successfully. Job logs confirm that both original/restored digest queries and equality assertions executed. This is stronger CI evidence for those four core tables only; it is not a full-database cryptographic equivalence proof or a staging/production restore drill.


- **Scientific research/technology inventory expansion:** `docs/54_SCIENTIFIC_RESEARCH_AND_TECHNOLOGY_SOURCE_CANDIDATES.md` now includes an initial verified MENA institutional tranche (Algeria, Egypt, Jordan, Lebanon, Morocco, Tunisia, Kuwait, Oman, Saudi Arabia and UAE) plus a regional TWAS programme lead. The update records official institutional evidence and explicitly retains unresolved coverage for Yemen, Iraq, Palestine, Libya, Qatar, Bahrain and other countries. This is a documentation/research improvement only: it does not complete the global inventory, verify exact machine endpoints or access terms, create source records, or activate collection. Commit `104e56a9ba0348f620904438386b63ff1df5f27c`.


## 10. Controlled continuation — global inventory and Staging pack

- **Global source inventory expansion:** commits `0bf742a476c08211d1ffe3978f63572bccc87719` (27), `8e554ec7204b4a7b54294d134dd614b732a9dfcf` (29), `c3f80ab675382703fd7767afa98ffb537b3d8120` (30), and `2152f6c6ff8797988aba569a973aa99d4263b252` (54) add regional environmental, education/research-funding and cross-domain country leads. These are documentation/research updates, not endpoint tests or source approvals.
- **Global coverage matrix:** document 55 consolidates source families, coverage states, regional leads and explicit gaps. It is a control register, not proof of exhaustive country or university coverage.
- **Staging preparation:** document 56 defines a controlled staging runbook and evidence template for host isolation, secrets, PostgreSQL roles, process lifecycle, backups, metrics, alerting, source governance, rollback and acceptance.
- **Current state:** Staging pack is prepared on paper only. No staging host was provisioned or tested by these commits. No source or endpoint records were inserted into PostgreSQL; no live collection, Telegram publishing or external alert delivery was enabled.
- **Remaining evidence:** exhaustive country/university mapping; source-specific endpoint and legal/access review; staging host and operator rehearsal; encrypted off-host backup; staging restore drill; measured and approved RPO/RTO; monitoring/alert ownership; security review and signed staging acceptance.


- **Final documentation commit references:** environmental inventory 27: `0bf742a476c08211d1ffe3978f63572bccc87719`; education inventory 29: `8e554ec7204b4a7b54294d134dd614b732a9dfcf`; country register 30: `da7081c64a87b4f506144a51ec720dc4c7052cc6`; scientific research inventory 54 (final authority refinement): `f7ae001c9d4977fb19b6fe8f7d5e90f1e6f9c7ab`; global matrix 55 (final authority refinement): `fe05b646ddb10efa4a7ff571f392b5f38168074f`; staging pack 56: `8fcd3ac0e0b8c6cfb6d4e09c2248eac9b678ff4f`; operational readiness cross-link 26: `2edea46f78bf66e3dade064f4a2d14df3ac551a9`. The source inventory and staging-pack work is documentation-only; no application code or database migration changed and no CI result is claimed for these commits.
- **Documentation validation:** all eight updated/created documents were fetched again from main; every relative Markdown link checked against the docs directory resolved. This is repository-document/link validation, not runtime, endpoint, staging or collection testing.


- **Global source coverage continuation:** commits `b22dfa7c55140bf2c29ad2cb15e4837ce343293b` (54), `42ad2da6c81ec588d7be47ae464c56b2d486a24c` (55), `ea452b87b0e7aaf1062e2b6a89f93597975ea293` (29), and `e34fe0ce1141427600d9b3a6d9f768ee1eee501b` (30) add an SGCI-based 20-country sub-Saharan research-system cross-check, additional African council/ministerial leads, Sri Lanka and Thailand research-funding leads, and Qatar's government scholarship portal. These remain discovery/candidate records. The SGCI directory is a regional cross-check, not proof that each member is a competitive grant issuer.
- **Research evidence:** official SGCI directory and 20-country membership overview; National Research Council of Sri Lanka investigator-driven grant page; Thailand NRCT funding page; Qatar Ministry of Education scholarship information. Their authority roles and limits are explicitly recorded in documents 29, 30, 54 and 55.
- **No operational side effects:** no source/endpoint database records, live collection, staging host changes, Telegram, or external alert delivery resulted from this documentation pass.


- **MENA authority refinement:** commits `9bee781e82749d2af7c2dfc53b2d186f52b7fe5a` (54), `e4e454cd28d5385b15e517e60d116f160bad0b00` (55), and `4ca9a877b3d4b62903ea259c68e4cdc8e46181b7` (30) add Qatar QRDI's official national research programme, Iraq's Ministry-led Iraqi Research Management System, and Libya's National Authority for Science and Technology with its pending legal-establishment status. Qatar scholarship eligibility is separately documented in 29. Bahrain and Yemen remain explicitly unresolved for a verified national research-grant portal.
- **Authority caution:** Iraq's research portal is classified as a national research discovery/management platform, not proof of an open grant call; Libya's authority is not treated as legally established until its own establishment status is confirmed; Qatar programme eligibility is call-specific. No source or endpoint is registered or enabled.
- **Staging pack alignment:** commit `0b3c7f2f8c2859f076af24986138a7aa650d2e0c` (56) inventories the seven repository systemd templates and clarifies that Stage 52 preflight checks only metrics-specific host prerequisites, not full service deployment health. It adds safe host-side validation and isolated database rehearsal instructions. No host-side commands were executed.


- **Latin America/Europe source expansion:** commits `92f81767c1165620476747f6de50491cd1ba8940` (54), `bf17fe4f0e1ccc28ac571e197af187a8752873e9` (55; section ordering corrected in a follow-up commit), and `10bfa5cae8af802e5ee75031f05e650824ec44f7` (30) add national research agency leads for Argentina, Brazil, Colombia, Ecuador, Panama, Peru, Uruguay, Poland, Portugal, Romania, Spain and Türkiye. Direct official government/agency portals were cross-checked against the EU-CELAC funding-agency directory and, where relevant, DFG's international partner overview. These are discovery records, not source approvals or endpoint tests.


- **South/Southeast Asia source expansion:** commits `e3afe706b973b657c287d25772710c28d9103dcc` (54), `b63a118aa0a5fb3e46a02db554a62de6c4b0b27b` (55; section order corrected in follow-up), `c559a7fb11e3ec28478aa4f1222fdade24db3c95` (29), and `4bdf472f97016921e14881438dfddc577e9615ee` (30) add Singapore NRF grants/fellowships, Bangladesh Ministry of Science and Technology and ICT Division research fellowships, Nepal Health Research Council grants, and Government of India ANRF programme evidence. Bangladesh ICT Division scheme eligibility is citizen-restricted; Nepal's new call is health-specific; Singapore's NRF Fellowship accepts all nationalities but requires Singapore-hosted research. No source registration or activation occurred.


- **MENA country coverage refinement:** commits `d46a130497bc0f85cdc8a779b5135c09de8b2c42` (29), `92586d5a570d640fb337a2938809915d79487dfb` (30), `a388825209d2f9a2981ae316296ad9482d5ed1e2` (27), `dbeecd41b68c864dc85e169f49c78abf0400f272` (54), and `501368301da4adf1121d320968d06766749b2dbc` (55; section ordering corrected in follow-up) add Yemen ministry scholarship and environment authority leads, Bahrain ministry scholarship and university research funding leads, and clarify that Yemen's national research grant portal and Bahrain's national research funder remain unverified. Yemen NDC 3.0 is used as authority evidence for EPA/CCU roles, not as a machine collection endpoint. No live sources or database records were added.


- **Southeast Asia source expansion:** commits `acb478d7e713d887a426d0347effe79f5d99413c` (54), `aed9671377b733894818d301cbb0ea6071c39b24` (55; section ordering corrected in follow-up), and `e19d430528ca60ece809d53670add67f606f8817` (30) add Vietnam NAFOSTED, Philippines DOST-PCIEERD and Indonesia BRIN official research-funding portals. Call-specific eligibility and host restrictions are retained; no source has been endpoint-tested or onboarded.


- **Africa scholarship-source expansion:** commits `ed71c83e5a0f8bd16075251291b5257570788729` (29), `7e4f142feb579a2c15959b85c586801113ea26e8` (30), and `d648f9b47e40cab5c84cda7f5354f3dc27080c26` (55; regional section order corrected in follow-up) add Ghana Scholarships Authority/GETFund, Nigeria Federal Scholarships Board, Rwanda HEC, Kenya Ministry of Education/Universities Fund and Namibia NSFAF. Nigeria's discontinued new BEA scholarship awards are explicitly marked inactive. These are candidate discovery sources, not individual source approvals or eligibility determinations.


- **Africa scholarship and coverage-gap refresh:** commits `ed71c83e5a0f8bd16075251291b5257570788729` (29), `7e4f142feb579a2c15959b85c586801113ea26e8` (30), `d648f9b47e40cab5c84cda7f5354f3dc27080c26` (55; section order corrected in follow-up), `721a622738c0d506c2bcf7c74ffbace2a0afbcc7` (54) and `523faeb3cbd0393bd593582cb958fabe08fd7705` (55) add or refresh African scholarship channels and explicitly update remaining regional gaps after the MENA, Asia, Europe and Americas tranches. Coverage is still non-exhaustive; this update is documentation-only.


## 11. Controlled continuation — European funders and Pacific regional coverage (2026-12-13)

- **European research-funder discovery tranche:** `docs/54` and `docs/55` now include official national funding leads for Austria, Belgium, Bulgaria, Croatia, Czechia, Denmark, Estonia, Finland, Hungary, Iceland, Ireland, Italy, Latvia, Lithuania, Luxembourg, the Netherlands, Norway, Serbia, Slovakia, Slovenia, Sweden, Switzerland and Ukraine. Science Europe's member directory was used as a cross-check of national research-system organisations; direct national agency pages remain authoritative for mandates and calls. Research-performing organisations, ministries and grant issuers are kept distinct.
- **Pacific regional discovery tranche:** `docs/27` records SPREP, SPC, the Pacific Islands Forum Secretariat and PRISMSS country profiles as regional environment/science/policy discovery sources. `docs/29` records USP postgraduate scholarship routes, the 2027 PSERI and PEUMP II calls, and Australia Awards Pacific Scholarships with their country/host restrictions. `docs/30` and `docs/55` distinguish USP, SPC and SPREP mandates and membership boundaries; regional coverage does not replace national mapping.
- **Candidate inventory:** `docs/54` adds 23 European national research-funder leads and four Pacific research/postgraduate discovery candidates. Candidate identifiers were checked for duplicates within the SRT inventory; no duplicate IDs were found.
- **Repository validation:** the five updated candidate/coverage documents were fetched again from `main`. Relative Markdown links across those five documents and the roadmap/register resolved against the repository docs directory (zero broken links). The SRT inventory contains 97 candidate IDs with no duplicate IDs.
- **Commits:** matrix 55 `bef6deafd73b3135905803a8420f365c0e060f24`; country register 30 `2fe46edb908ab36c1b144de098076be3f8af0284`; research inventory 54 `6fe2cddd23c1f46faa727920a9c44c14938168f3`; opportunity inventory 29 `0bc211fc1feb1649bd4e0fab6e216cd62f94cfea`; environment inventory 27 `130932ab4030aecbb171f7b1d04dc4617cb6f8e3`.
- **Test scope and limits:** this was a documentation/research validation pass only. No application code, schema or source registry changed; no CI/runtime test is claimed. No candidate endpoint was tested by SAM-2, no source was registered or enabled, no live collection was run, and no Staging host was provisioned. Country-by-country university, environment, scholarship, event and local-language coverage remains incomplete.
- **Acceptance decision:** this discovery tranche is recorded as completed documentation work, not as completion of the global source-mapping workstream. The workstream remains in progress; do not advance to Staging execution or mark the operational-readiness phase accepted.


## 12. Controlled continuation — Central America, Mexico and Chile discovery (2026-12-13)

- **Research-funding and science authorities:** the country register and research inventory now include Guatemala FONACYT/SENACYT, Panama SENACYT, Mexico SECIHTI and Chile ANID. Current-cycle state is preserved: Guatemala's official FONACYT open-calls page reports no active calls; Panama's FID 2026 deadline passed on 6 October 2026; Mexico's 2026 research and scholarship programmes have scheme-specific eligibility; Chile's national Magíster scholarships can require Chilean nationality or permanent residence.
- **Environmental discovery:** the environmental inventory adds Costa Rica MINAE, Guatemala MARN, Panama MiAmbiente and the UNEP LAC ministry directory as a historical/contact cross-check only. National meteorological, water, biodiversity, protected-area and local-language channels remain unassessed.
- **Source inventory hygiene:** the scientific inventory now contains 101 candidate IDs. A duplicate-ID collision found during validation was corrected; a fresh full ID scan reports zero duplicates.
- **Repository validation:** the five updated source/coverage documents were fetched from `main`; relative Markdown links resolved against the docs directory with zero broken links. This is static repository validation only.
- **Commits:** matrix 55 `b061273d4f5504ad0b21bec8ce82e4ec3947c51b`; country register 30 `daa82e010a19c2c020b9117b8b825175f86cf944`; research inventory 54 final ID correction `e53944bd33db03b5bb385c10112a8b2180a7d376`; opportunity inventory 29 `858a8050558717ed09dab818e4db5eea3f09fd00`; environment inventory 27 `2de55fdb5fac465e43839c3c3bc823cff24c0bdf`.
- **Test scope and limits:** documentation and source-discovery checks only; no CI/runtime test is claimed. No SAM-2 endpoint test, source registry insertion, live collection, Staging deployment, Telegram publication or external alert delivery occurred.
- **Acceptance decision:** this is a completed discovery tranche only. Global source mapping remains incomplete; Belize, El Salvador, Honduras, Nicaragua, and national university/environment/source-family coverage remain open. Do not advance to Staging execution or accept the Operational Readiness workstream.


## 13. Controlled continuation — Belize, El Salvador, Honduras and Nicaragua discovery tranche (2026-12-13)

- **Environmental authorities:** docs/27 adds Belize's Department of the Environment and National Meteorological Service, El Salvador MARN, Honduras SERNA and CENAOS, and Nicaragua MARENA and INETER. Their mandates and HTML/bulletin discovery roles are recorded separately; no RSS/API contract or collection permission is assumed.
- **Education and scholarship channels:** docs/29 adds Belize MoECST scholarship notices, El Salvador CONACYT's 2026 complementary postgraduate/research scholarship (restricted to Salvadorans resident in El Salvador; closed 15 November 2026), ESCO as an international-cooperation discovery channel, and UNAH DICIHT's institution-restricted research scholarships. The official UNAH page marks its 2026 II call open as checked 13 December 2026; it is not a general foreign-applicant scholarship.
- **Research-system status:** docs/54 adds University of Belize's Environmental Research Institute, Belize Fund for a Sustainable Future (non-governmental project grants for eligible organisations), El Salvador CONACYT's national research platform, Honduras UNAH DICIHT and Nicaragua's legal/governance status. Nicaragua's 2022 legal instrument repealed the 1995 CONICYT founding decree; no current national competitive research funder is claimed.
- **Coverage register and matrix:** docs/30 records education, research and environmental authority roles and university-level gaps. docs/55 closes only the four-country discovery-presence gap while retaining unresolved national funder, university-register, sub-agency and local-language work.
- **Research evidence:** official Belize DOE/MoECST/MET/Belize Fund pages; El Salvador CONACYT and MARN pages; Honduras UNAH DICIHT, SERNA and CENAOS pages; Nicaragua MARENA, INETER and National Assembly legal repository.
- **Source inventory hygiene:** the scientific inventory now contains 106 candidate IDs, all unique (zero duplicates); the opportunity inventory contains 25 unique EDU-S identifiers. The environment inventory has 36 distinct SRC-C identifiers; repeated mentions of two earlier IDs occur only in explanatory text, not duplicate inventory rows.
- **Validation boundary:** this is documentation and source-discovery work only. No source or endpoint records were inserted into PostgreSQL; no endpoint was tested by SAM-2; no live collection, Staging deployment, Telegram publishing or external alert delivery occurred. No CI/runtime test is claimed for these documentation-only changes.
- **Acceptance decision:** accept this tranche as a completed discovery/documentation increment after successful post-write retrieval of all seven updated files and source-identifier uniqueness checks. No CI or runtime test is claimed. Keep the global coverage workstream and Operational Readiness & Controlled Source Onboarding in progress. Do not advance to Staging execution.


## 14. User-directed geographic scope reduction (2026-12-13)

- **Scope change:** remove all country and territory candidates, region-specific scholarship programmes, regional authority directories and associated discovery references belonging to the removed geographic region. Keep Belize classified under Central America; retain Mexico, Chile, Guatemala, Panama, Costa Rica, El Salvador, Honduras and Nicaragua.
- **Documents revised:** docs/27, docs/29, docs/30, docs/54, docs/55, docs/18 and this register. Removed the regional directory candidate SRC-C026, the associated country-level research lead SRT-LAC-005, and all related country-specific scholarship and regional-programme references. No unrelated Pacific island-country coverage was changed.
- **Static validation:** all seven revised files were fetched again from main. No excluded country/territory or programme names remain in these files; all relative Markdown links resolve against the repository tree (zero broken links). The environment inventory contains 35 distinct SRC-C IDs (two repeated mentions are explanatory references), the opportunity inventory contains 25 unique EDU-S IDs, and the research inventory contained 105 unique SRT IDs at the time of this cleanup; subsequent Africa verification tranches added SRT-AFR-017, SRT-AFR-018 and SRT-AFR-019, bringing the current total to 108 unique IDs.
- **Validation boundary:** documentation-only change. No CI/runtime test is claimed; no code, schema, PostgreSQL source registry, live collection, Staging, Telegram or production setting was changed.
- **Acceptance decision:** accept the scope-cleanup documentation increment after static validation. Continue the existing roadmap within the retained mainland and other previously approved coverage; Operational Readiness remains in progress and the Staging gate remains closed.

## 15. Controlled continuation — African national research-funder verification (2026-12-13)

- **Existing candidate records upgraded:** docs/54 updates SRT-AFR-003, 004, 006, 013, 014 and 015 with direct national publisher pages and current mandate/status evidence. No duplicate source IDs were created.
- **Burkina Faso:** FOSER is the 2025 successor fund merging FONER, FONRID and FAFPA. Its research window is separate from the student-allocation window; the 2026 research-development consortium call closed 9 December 2026 and the research window listed no open calls.
- **Côte d’Ivoire:** FONSTI's official applied-research and call pages are recorded. Application documents updated 21 August 2026; dynamic call listing means current open status is not inferred.
- **Malawi:** NCST's statutory fund, grants portal and Small Grants Scheme are documented. The scheme includes Master's/doctoral dissertation research; the PPP research call closed 4 December 2026 and the portal showed zero active calls.
- **Tanzania:** COSTECH's NFAST and NISSTI grant register are documented. Competitive grant procedures are restricted to eligible Tanzanian researchers attached to research/higher-learning institutions; no current general open call was confirmed.
- **Uganda:** UNCST's NRIMS provides grant-application and regulatory services; it showed zero active calls. The actual award issuer must be identified for each listed opportunity.
- **Zambia:** NSTC's STI Youth Fund supports youth research and innovation but is restricted to Zambian youth aged 18–35 with a valid national registration card; no open deadline was verified.
- **Validation boundary:** this is official-source discovery and documentation only. No endpoint was tested by SAM-2; no source was registered in PostgreSQL or approved/enabled; no live collection, CI/runtime test, Staging deployment, Telegram publishing or external alert delivery occurred.
- **Acceptance decision:** accept this increment as a completed national-source verification tranche after static link and identifier checks. The Africa and global coverage workstreams remain in progress; Operational Readiness remains unaccepted and the Staging gate remains closed.

## 16. Controlled continuation — African national fund and innovation-source verification (2026-12-13)

- **Existing source records upgraded:** docs/54 updates SRT-AFR-001 (FUNDECIT), SRT-AFR-007 (FNI), SRT-AFR-008 (NCRST) and SRT-AFR-010 (Rwanda NCST/NRIF) with direct official portals, call status and applicant constraints.
- **New distinct source:** SRT-AFR-017 records Botswana Innovation Fund separately from the SGCI-listed ministry lead. It funds Botswana-domiciled private companies at TRL 4–8, not individual students or general investigator-led research.
- **Angola:** FUNDECIT's official portal publishes research-project, publication and conference-support notices. Institutional and applicant-role conditions apply; deadline status must be read from each edital guide.
- **Mozambique:** FNI's official pages document research, innovation, technology-transfer and thesis-related funding. The 2026 calls reviewed in this pass have closed; eligible institutional affiliation and country-based leadership apply.
- **Namibia:** NCRST's statutory research fund and grant portal are confirmed; the grant portal showed zero active calls. A 2027 excellence-award nomination notice is not treated as an open grant.
- **Rwanda:** NCST manages the NRIF. The Transition-to-Scale EOI closed 7 December 2026 and the climate-resilience call closed 7 October 2026; eligible Rwanda-based institutions lead proposals.
- **Validation boundary:** documentation and official-source verification only. No SAM-2 endpoint test, source registration, PostgreSQL insertion, collection approval, live collection, CI/runtime test, Staging deployment, Telegram publication or external alert delivery occurred.
- **Acceptance decision:** accept this increment as a completed direct-source verification tranche after static link and identifier checks. The African/global coverage workstreams remain in progress; Operational Readiness remains unaccepted and the Staging gate remains closed.

## 17. Controlled continuation — African research-policy and opportunity-discovery verification (2026-12-13)

- **Existing records upgraded:** docs/54 updates SRT-AFR-005 (Ethiopia), 011 (Senegal), 012 (Sierra Leone) and 016 (Zimbabwe) with direct national publisher evidence and role boundaries.
- **New records:** SRT-AFR-018 adds Senegal's ANRSA applied-research valorisation agency and opportunity platform; SRT-AFR-019 records Togo's research-policy ministry and the status of its proposed funding mechanism.
- **Ethiopia:** HETRIIL, hosted by the Ministry of Education, lists 41 research calls from universities, industry and partners. Some entries contain incomplete titles or stale dates; every opportunity must be traced to its original issuer. HETRIIL is not treated as a national grant funder.
- **Senegal:** MESRI's DFRSDT coordinates competitive calls for ministry research funds and links to FIRST. ANRSA supports research valorisation and discovery; its opportunity platform includes third-party awards. The 2026 SGCI call closed 25 September; ForSciences 2026 is an exhibition call, not a research grant.
- **Sierra Leone:** MTHE confirms NSTIC coordinated five ACT-supported research/innovation projects. This proves external grant mobilization, not a standalone national government grant fund.
- **Togo:** the national research/innovation fund is still under development; no operational competitive grant portal was verified.
- **Zimbabwe:** RCZ maintains an opportunity catalogue, grants portal and foreign-researcher registration. Foreign researchers need prior local institutional affiliation and permits; no current open national research grant was confirmed.
- **Validation boundary:** official-source discovery and documentation only. No source endpoint was tested by SAM-2, no PostgreSQL source was inserted, no automated collection or external publication was enabled, and no CI/runtime or Staging test is claimed.
- **Acceptance decision:** accept this increment as a completed source-role verification tranche after static link and identifier checks. Africa/global coverage remains in progress; Operational Readiness remains unaccepted and the Staging gate remains closed.


## 18. Arab States scope correction and national-register-first coverage baseline (2026-12-13)

- **Scope correction:** the Arab-state workstream covers all 22 League of Arab States members across Africa and Asia, not only African countries or North Africa. The African members are Algeria, Comoros, Djibouti, Egypt, Libya, Mauritania, Morocco, Somalia, Sudan and Tunisia; the Asian members are Bahrain, Iraq, Jordan, Kuwait, Lebanon, Oman, Palestine, Qatar, Saudi Arabia, Syria, United Arab Emirates and Yemen.
- **New control document:** docs/57_ARAB_STATES_UNIVERSITY_AND_ENVIRONMENT_COVERAGE.md defines the 22-state scope, regional official discovery references, required source families and country-by-country coverage controls.
- **Registry methodology:** university discovery must begin with the competent national higher-education/accreditation authority and its recognized-institution register. AARU and quality-assurance networks are supplementary discovery sources, not proof of national recognition. Environmental focal-point directories are leads; each country's environment regulator, climate authority, meteorological/hydrological services and biodiversity authorities require direct mandate verification.
- **Related documents linked:** docs/30 and docs/55 now point to the new Arab-state control register and explicitly state that country coverage remains open until individual national verification is complete.
- **Validation boundary:** this is a documentation/scope-control update. It does not assert that all 22 country lists have been verified, and it does not insert sources into PostgreSQL, test endpoints, enable live collection, deploy Staging, activate Telegram or change production settings. No CI/runtime test is claimed.
- **Acceptance decision:** accept the 22-state scope baseline and research-control document as a documentation increment after post-write retrieval, link and identifier checks. The Arab-state country mapping remains in progress; Operational Readiness remains unaccepted and the Staging gate remains closed.

## 19. North African Arab-state university and environmental authority verification (2026-12-13)

- **Countries checked:** Algeria, Egypt, Libya, Mauritania, Morocco and Tunisia. This tranche follows the all-22-Arab-state scope established in section 18; it does not replace the remaining Arab-state batches.
- **Higher education:** docs/30 records national primary-source leads: Algeria MESRS university network and 2024/2025 aggregates; Egypt SCU directory and current institution categories; Libya NCQAAETI recognized/accredited institution lists; Mauritania MESRS public/private establishment directory; Morocco ministry public-university statistics and private-programme accreditation lists; Tunisia MES official list of 13 universities and 206 supervised higher-education/research institutions.
- **Environment:** docs/27 adds distinct candidate records SRC-C037 through SRC-C050 for Algeria's environment ministry, Egypt's EEAA, Libya's Ministry of Environment, Morocco's environment department/ONEM/LNESP, Tunisia's ministry and supervised environmental agencies (ANPE, ANGED, APAL, ONAS, CITET and BNG), and Mauritania's ONEL.
- **Role safeguards:** environmental policy ministries, enforcement regulators, coastal/waste/wastewater operators, observatories, laboratories and genetic-resource institutions are kept distinct. Higher-education establishment counts are not treated as university counts; recognized status and accreditation status are not conflated.
- **Validation boundary:** official-source discovery and documentation only. No SAM-2 endpoint was tested, no source was registered in PostgreSQL, and no automated collection, Staging deployment, Telegram publication or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept this increment as a partially verified North African discovery tranche after post-write retrieval, all-22 country-row checks, internal-link checks and source-ID uniqueness checks. Algeria, Egypt, Libya, Mauritania, Morocco and Tunisia remain partially mapped; the remaining Arab states and all country-specific sub-agency/institution channels remain open. Operational Readiness remains unaccepted and the Staging gate remains closed.

## 20. Levant and Iraq Arab-state university and environmental authority verification (2026-12-13)

- **Countries checked:** Iraq, Jordan, Lebanon, Palestine and Syria.
- **Higher education:** docs/30 records MoHESR and Kurdistan Region registers for Iraq; Jordan MOHE's separate official/private/university-college lists and AQAC; Lebanon MEHE licensing and recognition procedures; Palestine MOHE institution lists and national accreditation commission; Syria's official ministry-domain lead with direct website/register access left unresolved.
- **Environment:** docs/27 adds SRC-C051 Iraq Ministry of Environment, SRC-C052 Jordan Ministry of Environment, SRC-C053 Lebanon Ministry of Environment and SRC-C054 Palestine Environment Quality Authority. Syria remains a documented discovery gap pending direct verification of its current official ministry website.
- **Role safeguards:** Iraq's federal and Kurdistan regional university registers are not merged without reconciliation. Jordan's accreditation service transfer to AQAC is recorded. Lebanon licensing procedures are not treated as a current exhaustive list. Palestine's 2023/2024 institution count is dated and retained as such. Syria's unofficial directories are not promoted to national authorities.
- **Validation boundary:** official-source discovery and documentation only. No SAM-2 endpoint test, PostgreSQL source registration, automated collection, Staging deployment, Telegram publication or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept this increment as a partially verified Levant/Iraq discovery tranche after post-write retrieval, 22-country row checks, internal-link checks and source-ID uniqueness checks. Iraq, Jordan, Lebanon and Palestine remain partially mapped; Syria remains open. The remaining Arab-state countries and all institution-level channels remain open. Operational Readiness remains unaccepted and the Staging gate remains closed.

## 21. Gulf and Arabian Peninsula Arab-state authority verification (2026-12-13)

- **Countries checked:** Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, United Arab Emirates and Yemen.
- **Higher education:** docs/30 records BQA provider review/listing evidence for Bahrain; Kuwait Government Online's civil university/college list and NBAQ's foreign recommendation system; Oman's MOE mixed university/college guide; Qatar MOEHE public/private and recognized-programme lists; Saudi MOE public-university directory and NCAAA; UAE CAA institution register and Federal Decree-Law 31/2025 national-register provisions; and Yemen CAQA institution/accreditation portal with Ministry licensing reconciliation outstanding.
- **Environment:** docs/27 adds SRC-C055 Bahrain SCE, SRC-C056 Kuwait EPA, SRC-C057 Oman Environment Authority, SRC-C058 Qatar MECC, SRC-C059 Saudi NCEC and SRC-C060 UAE MOCCAE. Yemen's existing EPA and Ministry of Water and Environment leads are retained rather than duplicated.
- **Role safeguards:** BQA review/listing is not assumed to be a full licence register; Kuwait NBAQ foreign-university recommendation is not a domestic university register; Oman's 106 guide entries are not described as 106 universities; Saudi public universities are not confused with private institutions; UAE revoked licences are not active providers; Yemen CAQA institution display is not conflated with programme accreditation or all licensing decisions.
- **Validation boundary:** official-source discovery and documentation only. No SAM-2 endpoint test, PostgreSQL source registration, automated collection, Staging deployment, Telegram publication or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept this increment as a partially verified Gulf/Arabian Peninsula discovery tranche after post-write retrieval, 22-country row checks, internal-link checks and source-ID uniqueness checks. All seven states remain partially mapped; all institution-level opportunity channels and country-specific meteorological/water/biodiversity data providers remain open. Operational Readiness remains unaccepted and the Staging gate remains closed.

## 22. Remaining African Arab-state authority verification (2026-12-13)

- **Countries checked:** Comoros, Djibouti, Somalia and Sudan.
- **Higher education:** docs/30 records the Comoros Ministry's licensed university/higher-school list; Djibouti MENSUR and UNESCO's competent-authority profile; Somalia NCHE statutory establishment under the 2024 Higher Education Law and its 124-entry HEMIS register; and Sudan MoHE's 2026/2027 government/private admission guide and 2026 legal/accreditation directory.
- **Environment:** docs/27 adds SRC-C061 Comoros DGEF focal-point lead, SRC-C062 Djibouti MESD designated-authority/focal-point lead, SRC-C063 Somalia MOECC official portal and SRC-C064 Sudan HCENR.
- **Role safeguards:** Comoros' licensed higher schools are not all labelled universities; Djibouti research centres/observatories are separated from degree-awarding institutions; Somalia's 124 HEMIS entries are registered institutions, not 124 universities, and regional recognition requires reconciliation; Sudan's 2026/2027 admission guide is not assumed to prove each institution is operating at its pre-conflict campus.
- **Environmental limitations:** Comoros, Djibouti and Sudan still need direct national legal/portal confirmation for some environmental authorities; Somalia has a direct federal ministry portal but federal-member-state authorities remain to map.
- **Validation boundary:** official-source discovery and documentation only. No SAM-2 endpoint test, PostgreSQL source registration, automated collection, Staging deployment, Telegram publication or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept this increment as a partially verified remaining-African-Arab-state discovery tranche after post-write retrieval, all-22 country-row checks, internal-link checks and source-ID uniqueness checks. These four states remain partially mapped; Syria remains open at direct official portal/register verification. Operational Readiness remains unaccepted and the Staging gate remains closed.

## 23. Syria and East/Southeast Asian university/environment authority verification (2026-12-13)

- **Syria environment:** direct official Ministry of Local Administration and Environment portal https://molae.gov.sy/ was opened and checked. It exposes official ministry news, legislation, projects, decisions/circulars, agreements, jobs, tenders and contact details. Added as SRC-C065. The previous claim that no direct portal had been verified is superseded.
- **Syria higher education:** https://mohe.gov.sy/ did not load in the direct check. Third-party/archived copies of ministry-originated recognition decisions and sector summaries are not treated as a current exhaustive domestic university register. Syria remains partially mapped.
- **China:** Ministry of Education's 18 June 2026 list reports 3,196 mainland higher-education institutions as of 17 June 2026 (2,952 regular and 244 adult), excluding Hong Kong, Macao and Taiwan. MEE official portal and mandate pages cover national monitoring, air/water/marine quality and climate policy. Added environmental record SRC-C066.
- **Republic of Korea:** AcademyInfo/KCUE's university information-disclosure system and Study in Korea's accredited-institution list were identified. October 2026 ministry/KCUE notice reports 402 institutions subject to disclosure; this is not a count of universities. MCEE official portal identifies climate, water, air, ecosystem and waste responsibilities and subsidiary institutes. Added SRC-C067.
- **Malaysia:** MOHE's 2026–2035 blueprint reports 544 higher-education institutions across categories, including 20 public universities; MQA maintains the statutory Malaysian Qualifications Register for accredited programmes and providers. DOE/MyEQMS publish national air, river and marine water monitoring and environmental quality reporting. Added SRC-C068.
- **Validation boundary:** source discovery and documentation only. No endpoint was tested by SAM-2, no source was registered in PostgreSQL, and no automated collection, Staging deployment, Telegram publication or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept this increment as a discovery/documentation tranche only after post-write retrieval, source-ID uniqueness, Arab-state 22-row coverage and internal-link checks. Syria remains partially mapped at higher education; China, Republic of Korea and Malaysia remain partially mapped at institution and sub-agency level. Operational Readiness remains unaccepted and the Staging gate remains closed.


## 24. Central Asia and Mongolia higher-education/environment authority verification (2026-12-13)

- **Kazakhstan:** Ministry of Science and Higher Education's EPVO national platform and government HEI list identified; official government page reports 132 operating HEIs with state, non-state and branch categories. Ministry of Ecology mandate and national monitoring bulletins verified. Added SRC-C069. Kazhydromet remains a distinct operational provider.
- **Uzbekistan:** government briefing reports 207 HEIs (101 state, 74 non-state and 32 foreign/branches). Ministry-linked HEMIS statistics page was checked but returned zero records at retrieval time; this is recorded as a retrieval failure, not a zero-university conclusion. National ecology authority, distributed environmental monitoring responsibilities and ECODATA biodiversity/protected-area system verified. Added SRC-C070.
- **Mongolia:** Ministry of Education 2026/2027 statistics report 68 universities and colleges (46 universities, 22 colleges); the Ministry lists MNCEA as an affiliated accreditation body. MECC policy mandate portal verified. Added SRC-C071.
- **Role safeguards:** Kazakhstan's HEI total is not conflated with a single public-university list; Uzbekistan's HEMIS empty response is not interpreted as absence; Mongolia's 68 universities-and-colleges are not described as 68 universities. Environmental policy ministries are distinguished from operational meteorological/hydrological and biodiversity data agencies.
- **Validation boundary:** discovery and documentation only. No SAM-2 endpoint was tested, no source was registered in PostgreSQL, and no live collection, Staging, Telegram or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept as a partially verified documentation tranche only after post-write retrieval, source-ID uniqueness, internal-link and country-scope checks. Kazakhstan, Uzbekistan and Mongolia remain partially mapped at institution/sub-agency level. Operational Readiness remains unaccepted and Staging remains closed.


## 25. Uganda — higher-education register and environmental regulator verification (2026-12-13)

- **Higher education:** NCHE's official licensed-institutions register directly displays 170 mixed entries: 64 universities, 21 Other Degree Awarding Institutions, 68 Other Tertiary Institutions and 17 campuses. The Ministry of Education and Sports separately lists public and private universities. The counts are preserved by category; the 170 entries are not described as 170 universities. NCHE public notices also publish revoked licences, so current institution status must be retained and checked.
- **Environment:** NEMA's official portal and institutional framework identify it as the principal national environmental regulator under the National Environment Act 2019. The Ministry of Water and Environment, NEMA, lead agencies and local authorities are kept distinct according to mandate. Added source record SRC-C072.
- **Evidence:** NCHE register https://unche.or.ug/institutions/ ; university list https://unche.or.ug/universities/ ; Ministry higher-education page https://www.education.go.ug/higher-education/ ; NEMA https://www.nema.go.ug/en/ ; statutory Act https://nema.go.ug/sites/all/themes/nema/docs/National%20Environment%20Act%2C%202019%20%281%29.pdf.
- **Validation boundary:** official-source discovery and documentation only. No SAM-2 endpoint test, PostgreSQL source registration, live collection, Staging deployment, Telegram publication or production activation occurred. No CI/runtime test is claimed.
- **Acceptance decision:** accept this increment as a partially verified documentation tranche after post-write retrieval, source-ID uniqueness, internal-link and category-consistency checks. Uganda remains partially mapped because university-level opportunity channels and specialist environmental data agencies remain outstanding. Operational Readiness remains unaccepted and Staging remains closed.


## 10. Regional scope lock and current checkpoint (2026-12-13)

**Active scope:** all 22 League of Arab States members across Africa and Asia, plus East Asia, South Asia and all of Europe. All 22 Arab states remain active even when they fall outside the narrower North Africa/Middle East/Gulf subregions. All other regions are out of active scope. Existing records for those regions are legacy reference only: do not extend, refresh, or count them as active coverage. Do not create new inventories or duplicate source entries.

**Current checkpoint:** the numbered implementation sequence reached Stage 52. Stage 52 Runtime CI run `48997151305` (#341) succeeded. The latest repository head reviewed for this register is `863682fefb6f6a850bc21e9cb7c7ebb78d86b9c8`; the subsequent Uganda changes are documentation-only and have no associated CI run. Stage 52 is CI-verified, not staging-verified. The Stage 50–52 metrics capability remains optional and has not been installed or enabled on a host.

**Next controlled work:** finish the existing in-scope country/source mapping without duplication, then reconcile it against source-governance requirements and the existing Staging Operations Pack (56). No source registration, endpoint activation, live collection, external alert routing, Telegram publishing or production deployment is authorized by this documentation checkpoint.


**Supersession note:** Earlier dated acceptance entries in this register that refer to global coverage, Africa-wide expansion, Pacific, Central America, Central Asia, or other out-of-scope regional work describe historical documentation increments only. They are not current work instructions and do not override the locked geographic scope in this section. Do not continue those regional workstreams.


## 11. Approved-region inventory reconciliation and matrix consolidation (2026-12-13)

**Superseded scope baseline:** North Africa; the Middle East including the Levant; the Gulf and Arabian Peninsula; East Asia; South Asia; and all of Europe. This was superseded by the later user-directed all-22 Arab-state commitment recorded in section 15; Comoros, Djibouti, Somalia and Sudan are active, not historical.

**Completed documentation changes:**
- Document 55 was converted into the single active regional gap-control matrix. Its active table now groups seven active coverage sets (North Africa, other African Arab states, the Levant/Iraq, Gulf/Arabian Peninsula, East Asia, South Asia and Europe), summarizes baseline coverage and outstanding work, and points to the detailed source inventories instead of copying their source rows.
- Three repeated `Global gap register and next coverage pass` sections were removed from document 55 and replaced by one active in-scope gap register and controlled completion sequence.
- Documents 18, 27, 29, 30 and 54 were aligned to the approved geographic scope. Out-of-scope regional tranches are explicitly historical and must not be expanded, refreshed or counted toward completion.
- Existing source IDs were preserved. Repeated IDs in evidence/acceptance notes in documents 27 and 54 are cross-references to canonical candidate rows, not new source records; do not create replacement IDs.

**Commits:**
- Document 55 matrix consolidation: `93a8586ec1741d93ef423e9f8379426ec6e4df2d`.
- Document 27 scope control: `6bfa99934963afd2eefd960a84241716b1faf099`.
- Document 29 scope control: `e00ad724aadc0f69ab7ae223a626a3c3f108ad69`.
- Document 30 scope control: `7b29724d6160ede6d07c0e17600678fbfc3ba563`.
- Document 54 scope control: `97458caae79a4901ad957472437739bcb5f5172d`.
- Document 18 roadmap supersession: `5b6c27913b4fef242f41f9313c7660e30d9d15e9`.

**Validation performed:** post-write retrieval confirmed the scope language in all six updated documents. Document 55 now contains one active section 7 gap register; its active matrix has six regional groups and no out-of-scope region rows. This is a documentation/static consistency check only. No CI run is claimed for these documentation commits; no live endpoint test, PostgreSQL source registration, Staging deployment, Telegram publishing or production activation occurred.

**Acceptance decision:** accept this increment as a documentation governance and deduplication-control improvement only. Do not mark country coverage complete. The next task is country-by-country reconciliation across all 22 Arab states, East Asia, South Asia and Europe, beginning with existing country and university records, before adding any genuinely missing source.


## 12. North Africa specialist meteorological and hydrological source tranche (2026-12-13)

**Countries covered:** Algeria, Egypt, Libya, Mauritania, Morocco and Tunisia.

**Canonical source records added to document 27:**
- `SRC-C073` — Algeria, Office National de la Météorologie (ONM).
- `SRC-C074` — Algeria, Agence Nationale des Ressources Hydriques (ANRH).
- `SRC-C075` — Egypt, Egyptian Meteorological Authority (EMA).
- `SRC-C076` — Egypt, National Water Research Center (NWRC).
- `SRC-C077` — Libya, Libyan National Meteorological Centre (LNMC).
- `SRC-C078` — Mauritania, Office National de la Météorologie (ONM).
- `SRC-C079` — Morocco, Direction Générale de la Météorologie (DGM).
- `SRC-C080` — Tunisia, Institut National de la Météorologie (INM).

**Country register:** document 57 now records the specialist provider roles and the remaining data-family gaps. Document 55's North Africa row reflects the newly identified meteorological services and hydrological leads. Existing IDs were checked before allocation; each new ID appears once in the canonical inventory.

**Official evidence basis:** national ONM/ANRH/EMA/NWRC/LNMC/ONM/DGM/INM portals, the Egyptian Ministry of Water Resources and Irrigation mandate page, and WMO's member authority register for Egypt and Libya. The Mauritanian ONM establishing decree and Moroccan Ministry of Finance climate-budget report are retained as mandate evidence.

**Validation performed:** post-write retrieval confirmed all three modified documents. The eight new source IDs each occur exactly once in document 27. This is an official-source discovery and documentation tranche only. No SAM-2 endpoint/TLS/parser/access test, source-governance approval, PostgreSQL registration, live collection, CI/runtime test, Staging deployment, Telegram publication or production activation is claimed.

**Acceptance decision:** accept as a partially verified North Africa specialist environmental-source discovery increment. All six countries remain partially mapped; this tranche does not complete their water, biodiversity, protected-area, university, scholarship, research-funding or local-language source families. Continue with existing country gaps only; do not duplicate these eight sources.


## 13. North Africa water-resource and biodiversity source tranche (2026-12-13)

**Countries covered:** Libya, Mauritania, Morocco and Tunisia.

**Canonical source records added to document 27:**
- `SRC-C081` — Libya Ministry of Water Resources.
- `SRC-C082` — Libyan Authority for Heritage and Wildlife.
- `SRC-C083` — Mauritania Ministry of Hydraulics and Sanitation, including the Hydraulics and Hydrology/Dams directorates.
- `SRC-C084` — Mauritania national biodiversity clearing-house and CBD focal-point discovery.
- `SRC-C085` — Morocco National Agency for Water and Forests (ANEF).
- `SRC-C086` — Morocco Sebou Hydraulic Basin Agency water-data service.
- `SRC-C087` — Tunisia SINEAU national water-information system / ANPE.
- `SRC-C088` — Tunisia Ministry of Environment nature/protected-area information.

**Country and matrix updates:** document 57 now records the provider roles, source references and unresolved data-family gaps. Document 55's North Africa summary was updated to reflect the new water and biodiversity leads without duplicating source rows.

**Access and role constraints preserved:** Mauritania's water portal is a ministry/administrative-service lead, not a verified hydrological data API. Morocco's Sebou Basin Agency is one basin-level provider and charges for third-party data; it is not a national all-basin feed. Tunisia's SINEAU page described the system as being in testing/implementation. Libya's ministry portal and biodiversity authority do not establish that operational hydrological datasets or protected-area data are publicly reusable.

**Validation performed:** post-write retrieval confirmed all three modified documents. Each new ID SRC-C081 through SRC-C088 appears once in the canonical environmental inventory. This is official-source discovery/documentation only. No SAM-2 endpoint/API/authentication/TLS/parser/terms test, source-governance approval, PostgreSQL registration, live collection, CI/runtime test, Staging deployment, Telegram publication or production activation is claimed.

**Acceptance decision:** accept as a partially verified North Africa water/biodiversity discovery increment. The six North African countries remain partially mapped. Do not treat any of these leads as a completed national data service; continue only with the remaining source-family gaps and institution-level coverage.


## 14. North Africa education and research authority reconciliation (2026-12-13)

**Countries covered:** Algeria, Egypt, Libya, Mauritania, Morocco and Tunisia.

**Canonical education/opportunity records added to document 29:**
- `EDU-S026` — Algeria, Study in Algeria (MESRS).
- `EDU-S027` — Egypt, Study in Egypt (Ministry / Central Administration for International Students).
- `EDU-S028` — Mauritania, MESRS Directorate of Orientation, Scholarships and International Cooperation.
- `EDU-S029` — Morocco, Moroccan Agency for International Cooperation (AMCI).
- `EDU-S030` — Tunisia, MESRS International Cooperation and International Students channels.

**Canonical research-system record added to document 54:**
- `SRT-MENA-015` — Mauritania MESRS Directorate of Scientific Research and Innovation. This is a research coordination/evaluation authority, not a verified competitive grant issuer.

**Country and matrix updates:** document 30 now records the six-country scholarship/research-system status. Document 55's North Africa row reflects the new official channels and explicitly retains Libya's scholarship-channel gap, Mauritania's unverified competitive grant-issuer gap, and Libya's pending NAST legal status.

**Eligibility and status safeguards:** the 2026 Study in Algeria application cycle is closed; Study in Egypt admission is not itself a scholarship award; AMCI awards depend on partner-country agreements/quotas; Tunisia distinguishes tuition-based international admission from bilateral scholarship quotas; Mauritania's directorate is not treated as a national grant funder; no Libya Ministry scholarship portal was confirmed.

**Validation performed:** post-write retrieval confirmed all four modified documents. Each new ID has one canonical source row; later occurrences are status cross-references only. This is official-source discovery/documentation only. No endpoint test, source-governance approval, PostgreSQL registration, live collection, CI/runtime test, Staging deployment, Telegram publication or production activation is claimed.

**Acceptance decision:** accept as a partially verified North Africa education/research discovery increment. All six countries remain partially mapped. Institution-level postgraduate admissions, university scholarships, laboratory/research vacancies, events and local-language source coverage remain outstanding. Continue with the existing gaps only; do not duplicate these records.


## 14. Environmental scope correction — weather and monitoring data excluded (2026-12-13)

**User-directed scope decision:** remove the meteorological/weather and operational monitoring-data workstream from SAM-2. This is a permanent scope exclusion, not a temporary pause.

**Out of scope in every country and region:**
- National meteorological centres and weather services as source families.
- Daily forecasts, city temperatures, weather bulletins, alerts, warnings and storm tracking.
- Climate observations, climate-data banks, climate bulletins and early-warning products.
- Hydrological station feeds, rainfall/river-level time series, raw water-quality monitoring series and operational environmental monitoring feeds.
- Any attempt to build city-level weather/news coverage (for example, daily temperature for Baghdad or any other city).

**Environmental content that remains in scope:** official environmental reports and studies, calls for proposals, grants and funding notices, competitions and awards, fellowships, initiatives, programmes, projects, training, conferences/events, conservation and biodiversity/protected-area publications, environmental policy and regulatory announcements where they carry actionable information.

**Repository cleanup performed:** removed the North African meteorological provider records and monitoring-data-only candidates from document 27, including SRC-C073–SRC-C080 and data-only records SRC-C086/SRC-C087; removed legacy weather-service candidates SRC-C031, SRC-C034 and SRC-C036; removed the Arab-state specialist meteorological/hydrological tranche and the SRC-C086 basin data-service reference from document 57. (No new source IDs were allocated.) NOAA's broad feed is restricted to relevant environmental research/ecosystem topics; weather/forecast feeds are excluded. Water-sector ministries may remain only as publishers of policy, reports, tenders, programmes and opportunities—not as raw monitoring-data sources. Historical notes in this acceptance register preserve the earlier work solely for audit; they are not active source candidates or roadmap tasks.

**Validation and acceptance boundary:** post-write retrieval and static repository-wide searches must confirm no meteorological/weather source records, no weather/forecast/temperature/early-warning work packages, and no raw monitoring-feed requirements remain in active scope. Historical implementation notes may describe the deleted tranche solely to document this reversal. This is documentation/scope governance only: no CI, runtime, endpoint, PostgreSQL, Staging, Telegram or production test is claimed by this correction. Staging remains closed.


## 15. Active-scope reconciliation — all 22 Arab states (2026-12-13)

**User-directed scope clarification:** the active Arab-state coverage requirement is all 22 League of Arab States members across Africa and Asia. Comoros, Djibouti, Somalia and Sudan are active workstreams alongside North Africa, the Levant/Iraq and the Gulf/Arabian Peninsula; they must not be excluded because they sit outside a narrower subregional label. East Asia, South Asia and all of Europe remain active. Other regions remain historical/out of scope.

**Documents aligned:** docs/18, docs/27, docs/29, docs/30, docs/53, docs/54 and docs/55. Document 55 now includes a separate “Other African Arab states” row for Comoros, Djibouti, Somalia and Sudan, and its top-level active-scope policy and accounting now reflect the all-22 commitment. Document 57 remains the canonical 22-country list and authority-first research method.

**Commits:**
- docs/18 roadmap scope baseline and supersession: `329a9a8cd8923f3073a40e2f424b2e0862d6debc`.
- docs/53 active-scope checkpoint: `47354e0b2b0ca59b81c4bfbf3d232a645ac637f8`.
- docs/27 environmental inventory scope: `0f2c56c930ce7cc5e25f2f0aeca4e0161b3db3dc`.
- docs/29 education inventory scope: `b21270fe80b12e796cc62c2bacc4b846ae849dff`.
- docs/30 country register scope: `bc90cf0bacbc5ef965cff4fa477f578e480b6c94`.
- docs/54 research inventory scope: `c00f8b05efc6fe13455853584966c5ef7fd64b1e`.
- docs/55 matrix scope and other-African-Arab row: `2ebe8b5b281e2e163c635bce4f6053612c04ad7f`, followed by matrix reconciliation `a669b03f19b0e8d47048603ccee3831724353896`.

**Static validation:** post-write retrieval confirmed the active-scope wording across the roadmap and all three domain inventories; the 22 Arab-state names are present in docs/57 and docs/55; Comoros, Djibouti, Somalia and Sudan are explicitly active in the matrix; the prior matrix exclusions for those states are removed. The existing weather/meteorological/temperature/early-warning and raw environmental monitoring-data exclusion remains in force. This was a documentation-only scope reconciliation: no source was registered, no endpoint was tested, no live collection or Staging was run, and no CI/runtime success is claimed.

**Acceptance decision:** accept the scope-reconciliation increment as a documentation consistency correction only. Country/source coverage remains partially mapped; no country is declared complete. Continue the existing matrix sequence with country normalization and source-family gap closure before any source-governance or Staging gate.


## 16. Remaining African Arab-state environmental authority verification (2026-12-13)

**Countries updated:** Comoros, Djibouti and Sudan. Somalia's federal Ministry of Environment and Climate Change remains separately recorded as the direct federal publication surface; federal/member-state authority reconciliation remains open.

**Evidence and source-role decisions:**
- **Comoros:** updated existing `SRC-C061` rather than creating a duplicate. The official e-government portal links the Ministry of Agriculture, Fisheries, Environment, Tourism and Handicrafts and its ministry subsite; CBD focal-point records identify DGEF, while the national environmental framework law supplies mandate context. The ministry portal's publication freshness and DGEF's post-2025 legal/administrative status remain to verify.
- **Djibouti:** updated existing `SRC-C062` and added `SRC-C089` for the Prime Minister's Office official ministerial-attributions page. Article 18 confirms the Ministry of Environment and Sustainable Development's national environmental policy, programmes, biodiversity, coastal protection, standards and impact-assessment responsibilities. A direct ministry publication portal and exact report/opportunity channels remain unmapped.
- **Sudan:** updated existing `SRC-C064` to distinguish HCENR as a technical coordination/publication body and added `SRC-C090` for the Ministry of Environment and Sustainability. The Government of Sudan's 10 December 2026 announcement identifies the Minister and the Ministry's 2027–2037 strategic plan; HCENR's October 2026 notice describes its technical relationship with the Ministry. The current legal allocation of policy, coordination and enforcement powers remains to verify.

**Documents changed:** docs/27 (existing authority rows and new IDs SRC-C089/SRC-C090), docs/57 (country status and remaining limitations), and docs/55 (Other African Arab States matrix status).

**Commits:**
- docs/27: `4ac4ddc033dff8b7421cd1231abb8b0b4a608663`.
- docs/55: `3de7e09e2862d616b8c4f85362bdd058b0aaa2b8`.
- docs/57: `2b90c194e2f6b82e2bfdf995e388efc993b73000`.

**Validation boundary:** these are official-authority discovery and documentation updates only. Source IDs are reused for existing entities and two new IDs are allocated to distinct official publishers; no source or endpoint was registered, endpoint-tested by SAM-2, enabled, or collected. No CI/runtime/Staging/Telegram/production test is claimed. Comoros, Djibouti, Somalia and Sudan remain partially mapped.

**Acceptance decision:** accept this increment as a partially verified official-authority discovery update. Continue institution-level university-register reconciliation and the remaining environmental report, conservation, biodiversity, programme and opportunity publisher mapping; do not mark any of the four countries complete.


## 17. Environmental candidate scope filter — monitoring-data exclusion (2026-12-13)

**User-directed boundary:** environmental coverage is for policy, official reports/studies, biodiversity and protected-area publications, conservation programmes, regulatory notices, calls, competitions, events and actionable opportunities. Do not build weather, forecast, temperature, meteorological, climate-observation, air/water-quality monitoring, hydrological station or raw environmental time-series coverage.

**Repository changes:** docs/27 now describes the in-scope publication role for Qatar MECC, Saudi NCEC, UAE MOCCAE, China MEE, Republic of Korea MCEE, Malaysia DOE and Mongolia MECC without presenting operational monitoring feeds as active candidates. Docs/57 now applies the same boundary to Kuwait, Oman, Saudi Arabia and Somalia. Existing official authority identities are retained; monitoring-only endpoints/data products are excluded.

**Commits:** docs/27 `016b7bfda6c9d1e87ae45f4d4d0f98d048e9626b`; docs/57 `5b1ed6784eee94ce170094854e25915034010ed0`.

**Validation boundary:** documentation/static review only. No source IDs were added or deleted by this wording filter; no source was registered, endpoint-tested, enabled or collected. No CI/runtime/Staging test is claimed. Weather and raw monitoring data remain out of scope in every country.

**Acceptance decision:** accept as an environmental source-description scope correction only. Continue with official environmental authorities and opportunity publishers, not operational monitoring services.


## 18. Yemen environmental authority publication-surface verification (2026-12-13)

**Existing identities retained:**
- `SRC-C020` — Ministry of Water and Environment. The ministry's official portal and mandate page expose the environment sector, protected/reserve sites, laws/regulations, reports and environmental policy/protection responsibilities. The current portal branding and territorial/legal operating arrangements remain to reconcile.
- `SRC-C021` — Environment Protection Authority (EPA). The direct EPA portal `https://epa-ye.org/` is verified as an official environmental news/events/publication surface. UNFCCC identifies EPA as Yemen's Designated National Authority; GEF lists its Acting Chairman as Operational Focal Point from 17 September 2026.

**Documents updated:** docs/27 and docs/57. The Ministry and EPA remain separate source identities; no Climate Change Unit was merged into either source. No weather/climate-observation or raw monitoring feeds were added.

**Commits:** docs/27 `929798510fb3be6b99ec0d46a3ff8e4e5d1a8d33`; docs/57 `6967a15785d62010dc2f37fdd74d3d1655243584`.

**Validation boundary:** official publication/mandate discovery only. No endpoint transport/parser test, terms approval, PostgreSQL registration, activation, live collection, CI/runtime, Staging, Telegram or production activity is claimed. Yemen remains partially mapped; reconcile Sana'a/Aden institutional and territorial arrangements and map the remaining environmental reports, conservation programmes, calls and events.

**Acceptance decision:** accept the source-identity and publication-surface discovery increment only. Continue country-level coverage reconciliation; do not mark Yemen complete.


## 19. Acceptance-register scope consistency correction (2026-12-13)

The top-level delivery register, current blockers and next controlled sequence previously retained the superseded six-subregion wording after the all-22 Arab-state scope decision. Those active instructions now explicitly use all 22 Arab states across Africa and Asia, plus East Asia, South Asia and Europe. The earlier narrower scope paragraph is labelled as a superseded baseline for audit only. The matrix grouping is correctly described as seven active coverage sets, including “Other African Arab states.”

**Commit:** `45a4d61fa0ec8fbc5f4309e70bcd441b6e2d5e7e`.

**Validation boundary:** post-write retrieval/static wording checks only; no CI/runtime/Staging or source activation claim. This closes a documentation consistency defect, not the country/source coverage workstream.


## 20. All-22 Arab-state authority discovery baseline — static reconciliation (2026-12-13)

**Scope checked:** all 22 League of Arab States members across Africa and Asia.

**Repository reconciliation results:**
- docs/57 contains exactly 22 country-control rows; each of the 22 named Arab states has a row.
- docs/27 contains 76 canonical environmental source-candidate rows with 76 unique source IDs; every one of the 22 Arab states has at least one country-specific environmental authority/source candidate.
- docs/30 contains country/university authority evidence for all 22 Arab states; institution categories and register links remain subject to country-specific normalization.
- docs/55 includes all 22 Arab states as active coverage workstreams, grouped across North Africa, other African Arab states, the Levant/Iraq and the Gulf/Arabian Peninsula.

**Static checks:** 22/22 country rows in docs/57; 22/22 countries represented in docs/27 environmental candidates; 22/22 represented in docs/30; 76/76 environmental source IDs unique; all 22 active in docs/55. These are repository consistency and discovery-presence checks, not independent legal verification of every authority, not endpoint tests, and not proof that every university or agency has been enumerated.

**Acceptance decision:** accept the all-22 authority discovery baseline as a completed documentation subtask. All 22 countries remain **partially mapped**, not complete. Next work is institution-level university register normalization and the country-specific environmental report, biodiversity/protected-area, conservation programme and opportunity publisher lists. No source registration, endpoint activation, live collection, Staging, Telegram or production operation is authorized by this result.


## 21. North African university-register refresh (2026-12-13)

**Countries refreshed:** Algeria, Egypt, Libya, Mauritania, Morocco and Tunisia. Documents 30 and 57 now use current official ministry/regulator material and distinguish legal institution categories rather than treating every listed establishment as a university.

**Verified updates:**
- Algeria: live MESRS network page lists universities by region and separately identifies university centres, national higher schools, normal schools and approved private institutions. Dynamic counters returned zero during retrieval; no live total is asserted. The 117-establishment 2024/2025 figure is retained only as a dated baseline.
- Egypt: SCU's current portal reports 28 public, 33 national, 39 private and 12 public technological universities, plus separate foreign-branch/special-category registers.
- Libya: NCQAAETI separates recognized government, accredited government, accredited private and private institutions; its private-accredited category currently reports 57 universities, 4 colleges, 8 schools and 3 institutes. These are category counts, not a complete legal count.
- Mauritania: MESRS's live directory reports 17 public and 10 private higher-education establishments and distinguishes universities, schools and institutes.
- Morocco: 2023/2024 ministry statistics identify 11 public universities, 163 component establishments and 3 research institutes; 2024/2025 authorized-private and state-recognition lists are separate.
- Tunisia: the 13-university/206-institution figure is explicitly marked historical (2015/2016). Current ministry material includes a 2025/2026 licensed-private list and 2025 circulars; the current consolidated public register remains open.

**Commits:** docs/30 `e21bd7230917ffda1f4937b9ffa82cf9e53b7a0a`; docs/57 `7fcf8b226c2f4804bdbe0e0849848f6f9855eda9`.

**Acceptance decision:** accept as a partially verified six-country university-register refresh. Do not equate mixed university/college/institute counts or stale statistics with current legal university counts. Institution-by-institution normalization and postgraduate/research/opportunity channels remain open. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 22. Levant and Iraq university-register refresh (2026-12-13)

**Countries refreshed:** Iraq, Jordan, Lebanon, Palestine and Syria. Documents 30 and 57 now distinguish current official register evidence from rankings, recognition lists and limited programme-specific subsets.

**Verified updates:**
- Iraq: MoHESR's 2026/2027 central-admission and private-university guides are current institution/programme channels; the 2025 ranking evaluated 103 institutions but is not the legal register. KRG registers remain separate.
- Jordan: MOHE's direct register separates official/private universities, university colleges, special-law universities, regional institutions and recognized foreign universities; AQAC remains the quality/accreditation authority.
- Lebanon: MEHE's current licensing and recognition process is official; the 15-institution freshman-year authorization list is only a limited subset, and the general 41-university statement is not accepted as a current legal count.
- Palestine: MOHE's live university, university-college and community-college lists plus the 2026 guidance bulletin provide current names, categories, addresses and official websites. The 2023/2024 count of 51 institutions remains a dated baseline.
- Syria: a current domestic register is still not directly verified. A 2026 Ministry decision about recognition of foreign institutions is not treated as the Syrian domestic university list.

**Commits:** docs/30 `57e7d2d7efb52a0a82ecfb996c1d5df35d7b050d`; docs/57 `5157f5bba23fe7c96cd7ae1c3019b055c869ad2f`.

**Acceptance decision:** accept as a partially verified five-country university-register refresh. Syria remains an explicit register gap; Lebanon's complete current legal register also requires retrieval. Preserve public/private, university-college, community-college, research-centre and foreign-recognition distinctions. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 23. Gulf and Arabian Peninsula university-register refresh (2026-12-13)

**Countries refreshed:** Bahrain, Kuwait, Oman, Qatar, Saudi Arabia, United Arab Emirates and Yemen. Documents 30 and 57 now distinguish domestic legal directories, accreditation lists, programme registers, foreign-recognition systems and mixed institution categories.

**Verified updates:**
- Bahrain: BQA's live higher-education reports directory exposes providers, active/listing status, NQF status, institutional-review judgements and reports through 2026.
- Kuwait: Government Online's July 2026 list names four private civil universities and separately lists private colleges; NBAQ's recommended-universities search is for foreign institutions.
- Oman: Ministry guide reports 106 mixed university/college entries and 2,577 programme/specialty results; this is not 106 universities.
- Qatar: MOEHE's recognized-institutions list and 2026/2027 programme-alignment material are recorded with branch, partnership and teaching-location distinctions.
- Saudi Arabia: MOE public-university directory is dated 2 February 2025; its live directories page returns 29 government-university results. NCAAA public/private accreditation remains a separate dataset.
- UAE: CAA's all-institutions register is the federal licensing/accreditation primary list; emirate-level and free-zone licensing routes remain distinct under the 2025 framework.
- Yemen: CAQA's institution display and accreditation-records database are separate. The institution display alone does not establish current accreditation/licensing; reconcile each record with Ministry decisions.

**Commits:** docs/30 `6c65adfd8bc9b266b91670f791a38ec2cff7e9e0`; docs/57 `7acc592894cc4153062d6f2864cfb0c1a11c5489`.

**Acceptance decision:** accept as a partially verified seven-country directory refresh. Institution-level legal status and current recognition remain unresolved where the public directory does not expose the status directly. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 24. Remaining African Arab-state university-register reconciliation (2026-12-13)

**Countries refreshed:** Comoros, Djibouti, Somalia and Sudan. The existing country table retains the official national starting points and separates universities from colleges, schools, institutes, research centres and affiliated bodies.

**New reconciliation findings:**
- Comoros: the Ministry of National Education, Higher Education and Scientific Research publishes a licensed-institution list. It names the University of Comoros, island university centres and other higher schools/providers; the categories must not be collapsed into a university count.
- Djibouti: MENSUR remains the competent ministry authority; its portal and the UNESCO country profile identify the University of Djibouti and separate research/technical affiliates (CERD, ISSS, CEALT, ORREC and the Space Agency). The exhaustive current recognized-institution register still needs retrieval.
- Somalia: NCHE was established by the Higher Education Law signed 4 December 2024. HEMIS provides individual institution IDs and a public registration-verification service. A count discrepancy was found: the institutions page presents 124 records, while the homepage dashboard reports 95 registered universities and 124 total applications. Therefore, 124 is not accepted as a confirmed active registry count pending reconciliation.
- Sudan: the Ministry's 2026 digital portal describes its University and Colleges Guide as the unified legal/accreditation reference and reports 37 public universities, 26 private universities, 92 private colleges, 9 institutes/academies, 2 foreign branches and 9 research centres. Keep all institution types separate and reconcile the detailed directory against admission lists and current operating status.

**Commits:** docs/30 `6f0e5e7f96f66faa247a6df3096613347296481e`; docs/57 `ae3c6c3a36a8bedcb62383d4aed060b167cdbd35`.

**Acceptance decision:** accept as a partially verified four-country register refresh. The Somalia count is explicitly unresolved; Djibouti's exhaustive recognized list and current legal statuses remain open; Comoros and Sudan need institution-by-institution type and active-status normalization. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 25. Arab-state matrix evidence refresh (2026-12-13)

Document 55's active matrix now reflects the country-level university-register evidence from the latest four batches and preserves the unresolved gaps rather than implying complete coverage. It records the Comoros/Djibouti/Somalia/Sudan register status (including the Somalia HEMIS count conflict), the Iraq/Jordan/Lebanon/Palestine/Syria distinctions, and the Bahrain/Kuwait/Oman/Qatar/Saudi/UAE/Yemen register categories. The matrix remains a gap-control summary, not a duplicate source inventory.

**Commit:** `eea0dd6d9e3540388976bedbdf8aa381976ae336`.

**Acceptance decision:** accept the matrix update as documentation alignment only. University authority discovery exists for all 22 Arab states, but the university-register subtask is still partially mapped because several legal/current lists and institution statuses remain unresolved. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 26. Syria domestic university register verified from Ministry-issued list (2026-12-13)

Syria's higher-education register gap is narrowed. The Ministry issued a domestic list on 12 February 2025, reported by SANA and published through the Ministry's official channel: 11 public universities, 9 public higher institutes and 39 private universities. The Ministry's official channel also publishes 2026/2027 domestic admission, vacancy and transfer announcements. The October 2026 decision adding 37 international institutions applies to foreign recognition and is not conflated with the domestic register.

**Documents updated:** docs/30, docs/55 and docs/57.

**Commits:** docs/30 `e5f16175219b34d28c08d51d889f11c60ae7deae`; docs/57 `75424923ca75f8b6f650233bcbd39ebea3e7ebf8`; docs/55 `6e9d7b44752f45757b2ee6fc5337d096ea51344a`.

**Acceptance decision:** accept the Ministry-issued domestic list as an official register lead. The 2025 list's post-2025 changes, current institution statuses and territorial/regional coverage still require reconciliation; do not mark Syria complete. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 27. Lebanon and Tunisia university-register evidence refinement (2026-12-13)

**Lebanon:** MEHE's official site exposes an Accredited Universities directory and legal licensing/recognition services. Its freshman-year authorization list is programme-specific and not the full register. A current UNHCR Lebanon directory based on MEHE-accredited lists reports 1 public university, 36 private universities, 9 private university institutes/colleges and 3 religious-studies institutes. The Ministry's 2026 Official Gazette decisions continue to document programme/institution authorization. Keep the categories separate and use MEHE decisions as primary legal evidence.

**Tunisia:** the Ministry's 13-university/206-institution figure remains explicitly historical (2015/2016). Current ministry pages provide a 2025/2026 licensed-private-institution list, 2025/2026 calendar circular, 2026/2027 engineering entrance notices and 2026/2027 scholarship announcements. The consolidated current public university-by-university register remains open.

**Documents updated:** docs/30, docs/55 and docs/57 for Lebanon; docs/30 and docs/57 for Tunisia.

**Commits:** Lebanon docs/30 `478eee0576f7d0f227895d61855dca4e90f9639b`, docs/57 `d4b4b9fbcae8322548123bff4b09eb600388d23b`, docs/55 `725024616c2f888fc0fb89c48dacab329756595c`; Tunisia docs/30 `ccbfcc40161ba47e8e08e5923351da56e173b949`, docs/57 `4bf43da8a4aa4961b0d03212e03c987d1b3fd275`.

**Acceptance decision:** accept as official directory/channel evidence refinement. Lebanon's complete current legal register and Tunisia's consolidated public list remain open; neither country is marked complete. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 28. Arab-state education and scholarship source expansion (2026-12-13)

**New canonical candidates:** EDU-S031–EDU-S046 add official scholarship/mobility publishers for Bahrain, Comoros, Djibouti, Iraq, Jordan, Kuwait, Lebanon, Libya (Ministry portal and separate FDRL public-fund portal), Oman, Palestine, Qatar, Saudi Arabia, Sudan, Syria and the UAE. Existing Yemen source EDU-S017 now includes the direct 2026/2027 Ministry scholarship-results portal. The inventory records citizenship, residency, regional and degree-level eligibility rather than implying universal access.

**Somalia refinement:** EDU-S047 records the Ministry of Agriculture/S-FSRP project scholarship (2026 call closed); EDU-S048 records the Ministry of Foreign Affairs' 120-scholarship annual Morocco quota under the 2026–2028 bilateral roadmap (application route not yet published); EDU-S049 records Banadir's regional scholarship administration (not national). Somalia has no verified central national scholarship portal in this pass, but official project, bilateral and regional sources now exist.

**Documents updated:** docs/29 and docs/55. The top-level scope in docs/29 and docs/54 now aligns with all 22 Arab states plus East Asia, South Asia and Europe.

**Commits:** docs/29 main expansion `b0a41bdd67a3d1493f1a5fb867dc84a6ed964646`; docs/29 scope/section reconciliation `9173b3d04c151833bf2632df924ef9d3bc9d1de9`; docs/54 scope `0940be0662b78d38548b2edf441f00a3c3c35904`; docs/55 matrix `6df587f00677cd560c006adfcbd61c3f58d968b4`; Somalia refinement docs/29 `a597a4fbf04190ed78516dc60ccd8acc022c8027`, matrix `25b3aa6c13880e208d5f8980da3d21316dec6e09`, final notes `f1e1b5ea37a5ec512dfe91e085ebe554928f0356`.

**Static validation:** the education inventory now contains 49 unique candidate IDs; Arab-state national/official discovery sources are represented for all 22 states, with Somalia's national-portal gap explicitly preserved and project/bilateral/regional sources separated. Eligibility and closed-call states are retained; no opportunity is marked open solely because a portal exists.

**Acceptance decision:** accept the Arab-state scholarship-source discovery tranche as a completed inventory increment, not as complete opportunity coverage. Somalia's central portal, Libya's nationwide authority alignment, current calls and eligibility must be reconciled per opportunity. No source registration, endpoint activation, CI/runtime/Staging or production test is claimed.


## 11. Operational scope alignment correction (2026-12-13)

- **Change:** document 26 now states the locked scope explicitly as all 22 League of Arab States members across Africa and Asia, plus East Asia, South Asia and all of Europe. It explicitly prevents narrowing the Arab-state commitment to North Africa, the Levant or the Gulf, and repeats the permanent exclusion of weather, meteorological, climate-observation, early-warning, hydrological-monitoring, air/water-quality monitoring-feed and raw environmental time-series work.
- **Terminology:** document 55 now labels the environmental domain as **Environment & Conservation**, rather than the broader and potentially misleading **Climate & Environment** label.
- **Commits:** document 26 082d65f6df89621c3245be835f1acafb41cadd08; document 55 0cf9905bf95a667a1d5c3ef93476bc9dedb27b6f.
- **Verification:** both files were fetched again from main after their updates; the new scope/label text was present and the replaced wording absent. Relative Markdown links in the seven reviewed source/operations documents (26, 27, 29, 30, 54, 55, 57) resolved against the repository tree.
- **Test boundary:** these were documentation-only changes. GitHub reported no workflow runs and no commit status checks for either commit; no CI, runtime, endpoint, PostgreSQL, Staging, live collection or production test is claimed. Existing source onboarding and operational release gates remain unchanged.


## 12. Egypt environmental publication and protected-area discovery increment (2026-12-13)

- **Canonical source update:** existing EEAA source SRC-C038 now includes the official reports index, notifications, Environmental Protection Fund support information, training and protected-area publication surfaces. A distinct Ministry Protected Areas portal is added as SRC-C091; its source identity is kept separate from EEAA.
- **Official evidence:** EEAA's reports index lists the State of the Environment in Egypt 2023 report (published 10 November 2025); the notifications index publishes official notices, procurement/expressions of interest, training and programme notices; the Environmental Protection Fund page describes programme-specific support conditions; EEAA's protected-area page reports 31 declared protectorates as of 2025. The Ministry portal describes its protectorate and biodiversity remit. These records are documented in docs/27 and summarized in docs/57 and docs/55.
- **Commits:** docs/27 source expansion `b8c4fdc74699aada8ac749920465cf62d7d047b6`; docs/57 country register `fe9539a11588f43511d9d29781b208450998f0bd`; docs/55 active matrix `ae7dfd640be142661e0be72e6601c98851b940a5`; docs/27 canonical EEAA row completion `bafbfa70b4821e1f71a8a593a9f10a8770b5218e`.
- **Static verification:** post-write retrieval confirmed SRC-C091 occurs once in the canonical environmental inventory, SRC-C038 carries the EEAA publication links, and Egypt's country and North Africa matrix summaries reflect the added publishers. Relative Markdown links in docs/27, docs/55 and docs/57 resolved against the repository tree.
- **Inventory metadata:** document 27 research date refreshed to 2026-12-13 in commit `fedaec11d41b5aef9dbce7b62578a8c5a424e749`.
- **Test and activation boundary:** this is official-source discovery and documentation only. No RSS/Atom/API endpoint test, source-governance approval, PostgreSQL registration, live collection, Staging, CI/runtime or production test is claimed. HTML surfaces remain discovery-only until the normal source-onboarding gates are satisfied. Weather, meteorological, climate-observation, hydrological and raw environmental monitoring data remain excluded.


## 11. Staging preflight fail-closed hardening

- **Implementation:** `src/sam_runtime/staging_preflight.py` now validates both the textual `systemctl is-enabled` / `is-active` state and the documented exit status. Contradictory combinations are blocked instead of being accepted from stdout alone.
- **Regression tests:** `tests/unit/test_staging_preflight.py` includes explicit cases where `disabled` or `inactive` text is returned with an inconsistent successful exit status; both must remain blocked.
- **Commits:** implementation `0e2f90017db2403b1c1dad361661b762d1acabc7`; regression tests `22f914cd76e48e0d6132f87367b234e740932173`.
- **Evidence:** Runtime tests run `49238063649` completed successfully on Python 3.11 and 3.12. Both jobs passed compile, unit tests, service-template exposure guards, `systemd-analyze verify`, and Prometheus rule validation.
- **Boundary:** this is repository/CI hardening of a read-only preflight. It does not install or exercise systemd units on a staging host, change service state, approve sources, or authorize live collection, alert delivery, Telegram, or production deployment.



## 12. South Asia country-discovery continuation

- **Countries:** Afghanistan, Bhutan and Maldives.
- **Repository updates:** country/university register (30), environmental candidate inventory (27), scientific research/technology inventory (54), and the consolidated coverage matrix (55).
- **Evidence added:** Afghanistan's MoHE legacy public-institution list and NEPA policy/conservation portal; Bhutan's BQPCA/HEQC accreditation authority, National Environment Commission and National Biodiversity Centre; Maldives' current higher-education ministry/legal registration pages, environmental ministry and separate Environmental Regulatory Authority, and MNU's restricted National Research Fund / University Research Grants channels.
- **Commits:** document 30 `9dcd1139815b5a30a3c8ebaea82b164127aab5df`; document 27 `326c538408c1819045005df6d9e5cf84aab9c5e4`; document 54 `f529bb5d95dca19876097cb43a8c7ec2d266ed57`; document 55 `e47ee6622c80422b10a54abdccaa8aacd5b4b298`.
- **Acceptance:** accept as a country-discovery and authority-lead tranche only. Afghanistan's current institution status and research-funding system, Bhutan's exhaustive HEI register and research-funder map, and Maldives' current HEI register, national research-council publication portal and scholarship routes remain open. DPR Korea remains an East Asia discovery gap.
- **Boundary:** no source was registered in PostgreSQL, no endpoint or adapter was tested by SAM-2, and no live collection, Staging, Telegram or external publishing was enabled.
