# Project Handover — NaaB Security Checklist

- **Last updated:** 2026-12-25

## A. Project Overview

NaaB Security Checklist is an open-source repository of security checklists
covering 20 security domains. Each checklist provides verifiable security
requirements with assessment procedures, evidence requirements, and remediation
guidance. The repository is designed to be usable by security engineers,
auditors, developers, and AI agents.

## B. Current Project State

| Domain | Status | Checklists | Profiles | Total Docs | Controls |
|---|---|---:|---:|---:|---:|
| 01 — Governance, Risk & Compliance | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 02 — Network Security | Draft / Authoring Complete | 17 | 1 | 18 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 0 | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 0 | 38 | 312 |
| 05 — API & Web Services Security | Draft / Authoring Complete | 20 | 0 | 20 | 140 |
| 06 — Database Security | Draft / Authoring Complete | 15 | 6 | 21 | 147 |
| 07 — Cloud Security | Draft / Authoring Complete | 14 | 3 | 17 | 119 |
| 08 — Container & Orchestration Security | Draft / Authoring Complete | 17 | 0 | 17 | 119 |
| 09 — DevSecOps & Software Development Security | Draft / Authoring Complete | 17 | 0 | 17 | 119 |
| 10 — Identity & Access Management | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 11 — Data Protection & Privacy | Draft / Authoring Complete | 10 | 0 | 10 | 60 |
| 12 — Cryptography & Secrets Management | Draft / Authoring Complete | 10 | 0 | 10 | 60 |
| 13 — Logging, Monitoring & SIEM | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 14 — Backup, Recovery & Disaster Recovery | Draft / Authoring Complete | 11 | 0 | 11 | 66 |
| 15 — Incident Response | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 16 — Email, DNS & Domain Security | Draft / Authoring Complete | 13 | 0 | 13 | 77 |
| 17 — Endpoint Security | Draft / Authoring Complete | 11 | 0 | 11 | 66 |
| 18 — Mobile Security | Draft / Authoring Complete | 11 | 0 | 11 | 66 |
| 19 — Physical Security | Draft / Authoring Complete | 9 | 0 | 9 | 54 |
| 20 — Artificial Intelligence Security | Draft / Authoring Complete | 13 | 0 | 13 | 78 |
| Environment profiles in `docs/profiles/` (Cisco technology profile counted under Domain 02) | Draft / Authoring Complete | 0 | 13 | 13 | — |
| **Total** | | **304** | **23** | **327** | **2165** |

No domain is Published. All require independent technical review.

## C. Development History

Chronological history (`git log --reverse`) as recorded at commit `6aeb133`
(last updated 2026-12-25); commits after that point are not listed here — run
`git log` for the current, complete history.
Early subjects use “Publish” loosely; every domain nevertheless remains at
`Draft / Authoring Complete` (see §B) — passing automated validation has never
promoted a checklist. Full commit bodies are available via `git show <hash>`.

| Commit | Description |
|---|---|
| `8db9e6a` | Establish the NaaB Security Checklist repository foundation |
| `54a69f8` | Resolve the Phase 1 preflight review findings |
| `278f098` | Publish Domain 02 — Network Security |
| `46b5969` | Correct Domain 02 lifecycle and add Layer 2 switching coverage |
| `bcea9c3` | Publish Domain 03 — Server & OS Security (partial: SRV, LNX, WND families) |
| `784a5b4` | Publish Domain 04 — Web Application Security |
| `d861a13` | chore: prepare repository for independent handover |
| `57e9b09` | feat(domain-05): author Batch 1 protocol foundations and apply review refinements |
| `4672e0d` | feat(domain-05): author Batch 2 access control and identity checklists |
| `e32e918` | feat(domain-05): author Batch 3 token and federation checklists |
| `597b7ae` | fix(tooling): support docs/mappings in check_mappings and update documentation state |
| `8046df3` | fix(domain-05): apply Batch 3 technical corrections and register logout/JWA sources |
| `5112219` | feat(domain-05): author Batch 4 traffic, data and lifecycle checklists (Domain 05 complete) |
| `4869cc2` | feat(sources): register 6 vendor database documentation sources |
| `7caf9fd` | feat(domain-06): author Batch 1 database access, authentication and network checklists |
| `79049c5` | chore(registry): sync control registry section mappings |
| `fd18a13` | feat(domain-06): author Batch 2 cryptography, hardening and injection protection checklists |
| `c5071dd` | feat(domain-06): author Batch 3 operations, auditing, resilience and data lifecycle checklists |
| `552beee` | feat(domain-06): author Batch 4 vendor technology profiles (Domain 06 complete) |
| `ec3bbbe` | docs(status): sync documentation and project status for Domain 06 completion |
| `98b258b` | feat(profiles): refine database vendor version scopes, classifications, and workflow permissions |
| `1aaa723` | feat(domain-07): author Batch 1 architecture, identity, and governance checklists |
| `b9598e2` | feat(domain-07): author Batch 2 network, compute, storage, and workload checklists |
| `f7f3303` | feat(domain-07): author Batch 3 data protection, operations, and exposure checklists |
| `7875136` | feat(domain-07): author Batch 4 AWS, Azure, and GCP provider hardening profiles |
| `83839ff` | docs: sync current commit reference to 7875136 |
| `38ee885` | ci(security): integrate reusable gitleaks and trivy workflows |
| `522e32b` | Merge pull request #1 from ci/use-reusable-workflows |
| `1dcd361` | fix(domain-07): align SCC baseline with Premium tier and clarify provider prerequisites |
| `7521140` | feat(domain-08): author Batch 1 Docker, image, runtime, and isolation checklists |
| `8ac7512` | feat(domain-08): author Batch 2 network, registry, signing, vulnerability, and supply chain checklists |
| `0fad924` | feat(domain-08): author Batch 3 Kubernetes security, RBAC, PSS, and admission control checklists |
| `6ff656d` | feat(domain-08): author Batch 4 network policies, secrets, audit logging, and runtime threat detection checklists |
| `5a954a9` | docs(domain-08): synchronize project metrics, profiles count, and development history |
| `17252e4` | refactor(domain-08): apply targeted refinements to admission, PSS, SLSA, vulnerability SLAs, and runtime prerequisites |
| `aa12771` | docs: synchronize project status and development history with Domain 08 refinements |
| `95f35e1` | feat(domain-09): author Batch 1 SSDLC, secure coding, source code, and git repository security checklists |
| `748fd55` | feat(domain-09): author Batch 2 code review, secrets scanning, CI/CD, and build environment checklists |
| `682494e` | feat(domain-09): author Batch 3 IaC, SAST, DAST, and SCA security checklists |
| `c04509d` | feat(domain-09): author Batch 4 dependency, SBOM, artifact, release, and supply chain security checklists |
| `3999d3c` | docs: synchronize project status, handover, and AGENTS metrics for Domain 09 completion |
| `2fcf3ba` | fix(ci,docs): update broken OWASP URLs and gate GHAS/Pages jobs |
| `b2c3509` | chore(ci,config): adopt org defaults, dependabot, and reusable workflows |
| `6a0fe3c` | build: bump the codeql-actions group with 2 updates |
| `57f5ba6` | build: bump actions/deploy-pages from 4.0.5 to 5.0.1 |
| `932a9cc` | build: bump actions/upload-pages-artifact from 3.0.1 to 5.0.0 |
| `48e3cda` | build: bump DavidAnson/markdownlint-cli2-action from 24.2.0 to 25.1.0 |
| `c0fbcaa` | build: bump actions/checkout from 4.2.2 to 7.0.1 |
| `51d794a` | build: bump pyyaml from 6.0.3 to 6.0.4 |
| `aab5e2e` | build: bump mkdocs-material from 9.8.1 to 9.8.2 |
| `86a3ac8` | fix(ci): remove release-drafter to respect write-permission allowlist |
| `ab8d0e7` | Merge branch 'main' into dependabot/pip/mkdocs-material-9.8.2 |
| `85273cc` | Merge branch 'main' into dependabot/pip/pyyaml-6.0.4 |
| `4fc5fa3` | Merge branch 'main' into dependabot/github_actions/actions/checkout-7.0.1 |
| `524def6` | Merge branch 'main' into dependabot/github_actions/DavidAnson/markdownlint-cli2-action-25.1.0 |
| `c0cc28b` | Merge branch 'main' into dependabot/github_actions/actions/upload-pages-artifact-5.0.0 |
| `31a0ed1` | Merge branch 'main' into dependabot/github_actions/actions/deploy-pages-5.0.1 |
| `f372bdf` | Merge branch 'main' into dependabot/github_actions/codeql-actions-9cc24aa95a |
| `45082f2` | Merge pull request #2 from NaaBTech/dependabot/github_actions/codeql-actions-9cc24aa95a |
| `f89796a` | Merge pull request #3 from NaaBTech/dependabot/github_actions/actions/deploy-pages-5.0.1 |
| `8ece7b7` | Merge pull request #4 from NaaBTech/dependabot/github_actions/actions/upload-pages-artifact-5.0.0 |
| `0be590a` | Merge pull request #5 from NaaBTech/dependabot/github_actions/DavidAnson/markdownlint-cli2-action-25.1.0 |
| `0d774a1` | Merge pull request #6 from NaaBTech/dependabot/github_actions/actions/checkout-7.0.1 |
| `79f9c49` | Merge pull request #7 from NaaBTech/dependabot/pip/pyyaml-6.0.4 |
| `b77b800` | Merge pull request #8 from NaaBTech/dependabot/pip/mkdocs-material-9.8.2 |
| `7e28e22` | build: bump actions/setup-python from 5.4.0 to 7.1.0 |
| `2e8d5aa` | Merge pull request #9 from NaaBTech/dependabot/github_actions/actions/setup-python-7.1.0 |
| `d9b20de` | Audit and remediate tooling, schema, technical accuracy, citations, and docs |
| `bf3ab90` | chore: align org workflows, SHA pins, security, and lint configs |
| `55fca43` | docs: add standard workflow and metadata badges to README |
| `7c01763` | chore(audit): harden workflows, pin latest .github reusables, and fix metadata/docs |
| `6d94967` | chore(ci): pin latest NaaBTech/.github security reusable workflows |
| `277f95e` | fix(audit): remediate citations, CLI checks, docs, and validator rules |
| `c72d3d6` | feat: add Domains 10 and 12-15, environment profiles, mappings, and validator checks |
| `65c0ec0` | chore(ci): update NaaBTech/.github workflow pin to 8e17d76864da17c8aab885d95f6cd80323c03a1e |
| `59dd54a` | chore(audit): harden validation, align docs/workflows, and fix technical defects |
| `ce83a65` | feat(domain-11): author Data Protection & Privacy checklists and sync docs |
| `b5b80a9` | feat(domain-16): author Email, DNS & Domain Security checklists and sync docs |
| `52bb382` | feat(domain-17): author Endpoint Security checklists and sync docs |
| `b6c6755` | feat(domain-18): author Mobile Security checklists, MASVS mapping, and sync docs |
| `0e6b320` | feat(domain-19): author Physical Security checklists, mappings, and sync docs |
| `47ede36` | feat(domain-20): author AI Security checklists, LLM Top 10 mapping, and sync docs |
| `d67298f` | feat(domain-01): author GRC checklists (all 20 domains complete) and sync docs |
| `b409954` | docs(audit): sync 20/20 profile refs, SP 800-52 labels, handover, and review tracker |
| `ebefb64` | fix(content): expand 147 thin remediations in Domains 03-04 into actionable guidance |
| `2516b28` | feat(mappings): expand NIST CSF 2.0 and SP 800-53 Rev. 5 across all 20 domains |
| `092f0d3` | fix(domain-04): expand 63 thin Evidence/Expected Result fields and WEB-BOUNDARY-004 |
| `2b5df3d` | fix(refs,mappings): fix 404 URLs, expand OWASP/SSDF mappings (808 rows), update review tracker |
| `bf1528d` | Merge pull request #11 from NaaBTech/dependabot/pip/pyyaml-6.0.5 |
| `3476b76` | Merge pull request #12 from NaaBTech/dependabot/github_actions/github-actions-ea78d7b159 |
| `0cb1311` | Merge pull request #13 from NaaBTech/dependabot/github_actions/codeql-actions-dceba9cf0f |
| `f6b8577` | chore(ci): bump NaaBTech/.github reusable workflows pin to dbc9c068 |
| `a9ac11a` | fix(codeql,docs): resolve 13 CodeQL alerts and sync public repo/Pages docs |
| `4e32572` | Merge pull request #19 from NaaBTech/feat/pre-v1-hardening-and-exporter |
| `6aeb133` | Merge pull request #20 from NaaBTech/chore/zero-codeql-security-policy-docs |

## D. Architecture and Key Decisions

- **20 security domains** with 22 namespace codes (Domain 03 uses `SRV`, `LNX` and `WND`).
- **Control ID scheme:** `<DOMAIN>-<TOPIC>-<NNN>` (e.g., `WEB-AUTH-001`).
- **Append-only registry:** IDs are never reused, renamed, or deleted.
- **Four-axis assessment model:** Priority, Risk, Applicability and Assessment
  Status (`PASS`/`FAIL`/`PARTIAL`/`NOT-TESTED`/`N/A`), with Verification Type
  recorded alongside and the publication lifecycle tracked separately.
- **Lifecycle:** Draft → Authoring Complete → Technical Review → Published.
- **Reference registry:** All cited URLs registered in `source-registry.csv`.
- **ASVS mapping:** ASVS 5.0.0 is primary source for web app security.
- **Validation:** `validate-checklists.py --strict`, pytest, markdown lint, link
  checker, registry check, nav check, workflow validation, MkDocs strict build.
- **Licensing:** CC BY-SA 4.0 (docs), Apache 2.0 (scripts), original licenses
  for third-party.

See `docs/00-overview/phase-0-architecture.md` for full details.

## E. Current Statistics

- Security checklist documents: 304
- Profiles: 23 (13 composite environment profiles + 10 technology profiles)
- Total security documents: 327
- Defined controls: 2165
- Reserved identifiers: 0 (`IAM-MFA-001` promoted)
- Total registered identifiers: 2165
- Retired identifiers: 0
- References: 255
- Mapping rows: 808 across 9 CSV files (`owasp-asvs.csv`, `owasp-top10.csv`, `owasp-api-top10.csv`,
  `owasp-wstg.csv`, `owasp-masvs.csv`, `owasp-llm-top10.csv`, `nist-csf.csv`, `nist-sp-800-53.csv`,
  `nist-ssdf.csv`)
- Automated tests: 426
- Control registry: 2165 rows (2165 defined + 0 reserved)

## F. Known Limitations

1. All 20 planned domains are authored (`01`–`20`); none are yet `Published` pending independent
   technical reviews.
2. `cis-controls.csv` and `cis-benchmarks.csv` remain planned pending CIS member-gated safeguard
   verification.
3. Commit authorship in Git history is mixed: earlier Phase 0–3 bootstrap commits retain
   `.invalid` email attribution, while recent commits use the maintainer's personal name and
   email (`git config user.email`). Decide the publication identity policy deliberately before
   cutting a `v1.0.0` release tag (see `GITHUB-PUBLICATION.md`); history rewriting is
   destructive and needs an explicit maintainer decision.
4. Repository is public at pre-release `0.10.0-draft` (GitHub Pages live); no `v1.0.0` release
   tag is cut until independent technical reviews promote checklists to `Published`.

## G. Next Development Steps

1. Independent technical review of Domains 01–20 (`Authoring Complete` → `Technical Review` → `Published`).
2. Complete member-gated CIS safeguard mappings (`cis-controls.csv`, `cis-benchmarks.csv`).
3. Maintain source re-verification and cross-standard mappings (including `cis-*` once member-gated
   safeguards are verified). See `docs/00-overview/technical-review-tracker.md`.

## H. How to Start With a New Agent

1. Read `AGENTS.md`.
2. Read `docs/00-overview/project-status.md`.
3. Run `git status` and `git log`.
4. Run the full validation suite.
5. Read `docs/00-overview/registry-reconciliation.md` for historical Domain 02–04 reconciliation details.
6. Read `docs/00-overview/contributing-checklist.md` for authoring standards.
7. Begin independent technical review across Domains `01`–`20` (`Authoring Complete` → `Technical Review` → `Published`).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-status.md` — Current status
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
- `docs/00-overview/phase-0-architecture.md` — Architecture
