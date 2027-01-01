# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Version numbering applies to the **content release** of the knowledge base. The tooling under
`scripts/` follows the same repository version.

## [Unreleased]

### Changed

- **Org consistency (2026-12-28):** README brand header (light/dark logo
  SVGs under `assets/brand/`, licensed in the `LICENSE` component table)
  and "Part of NaaB Tech" footer; `.gitignore` no longer ignores the
  tracked `dist/catalog/` export (only other `dist/*` output and
  `*manual-apply*.zip`). The validator enforces the header/footer,
  hygiene files and gitignore rule (`ORG-CONSISTENCY-*`) so they cannot
  drift back. The stale gitignored `site/` build on the maintainer PC was
  deliberately not rewritten.

- **Complete deep review (2026-12-28):** Validator now verifies backticked control/ASVS
  citations, rejects raw-HTML injection, publishable web files under `docs/`, citations of
  undefined (Reserved/Retired) controls, root-absolute links and future registry dates, and
  scans `AGENTS.md`, `GITHUB-PUBLICATION.md` and `LICENSES/README.md` (396 documents);
  quadratic link/autolink regexes bounded. `check-links --external` refuses non-global
  destinations and redirects (SSRF guard) and redacts credentials in output; navigation
  `not_in_nav` globs can no longer switch the checker off; Markdown lint verifies the
  linted-file count; catalog export validates mapping headers, neutralises CSV formula
  cells and writes atomically; workflow checker flags `pull_request_target` head checkout,
  expression injection in `run:`, `secrets: inherit` and unpinned container images.
  CI: `pip-audit` now audits both hash-pinned lockfiles, new
  `scripts/check-requirements.py` gates txt/lock drift, Dependabot grouping fixed,
  validate matrix covers Python 3.11 + 3.12. Site: Roboto/Roboto Mono self-hosted
  (`docs/assets/fonts/`, Apache-2.0) — zero load-time external requests; dark-mode header
  contrast fixed; vendored-artefact provenance page added to navigation. Content:
  `WND-LSP-004` aligned with `IAM-PASSWORD-003` (no composition quotas, no periodic
  expiry), `WEB-COOKIE` contradictions and evidence redaction fixed, evidence-handling
  rule added, mapping-coverage and licence/CIS-policy claims corrected. Test suite:
  245 → 426 tests. Catalog export regenerated.

- **Deep audit fixes & metadata alignment:** Updated stale mapping counts (`657` → `808`) on
  the live documentation home (`docs/index.md`) and `docs/00-overview/roadmap.md`; updated stale
  Phase 4 wording in `README.md` and `roadmap.md`; added missing
  `OWASP Top 10 CI/CD Security Risks` (`SRC-OWASP-CICD-TOP10`) entry to `THIRD_PARTY_NOTICES.md`;
  added `requirements*.lock` matching to `.github/labeler.yml`; added GitHub Discussions contact
  link to `.github/ISSUE_TEMPLATE/config.yml`; created the 5 missing issue-template labels on
  GitHub (`needs-triage`, `content: correction`, `content: new-checklist`,
  `content: new-control`, `content: reference`); and updated
  `docs/00-overview/project-handover.md` (`6aeb133`).

- **Final CodeQL alert cleanup, `SECURITY.md` links & docs sync:** Imported `github_anchor`
  directly from `naabcheck.anchors` in `tests/test_validator.py` and removed the unused
  re-export block in `scripts/naabcheck/parser.py` (targeting CodeQL alert `#29`); added direct
  GitHub Security Advisory, Security tab, Issues, and Discussions links to `SECURITY.md` and
  removed stale private-repo prose (targeting Scorecard `SecurityPolicyID`); cleaned up the
  stale `(private)` comment in `.github/workflows/links.yml`; documented
  `scripts/export-catalog.py`, hashed lockfiles, live GitHub Pages, CodeQL/Scorecard badges,
  and GitHub Discussions in `README.md` and `CONTRIBUTING.md`; and synchronized
  `docs/00-overview/project-handover.md` and `project-status.md` (`245` tests).

- **Hashed lockfiles & cyclic-import cleanup:** Generated `requirements-dev.lock` and
  `requirements-audit.lock` with SHA-256 hashes and switched all CI workflows to
  `pip install --require-hashes`; extracted heading-anchor helpers into
  `scripts/naabcheck/anchors.py` to remove the `model.py` ↔ `parser.py` cyclic import.

- **Public repository activation, `NaaBTech/.github` sync & CodeQL remediation:** Switched
  repository visibility to `public` (`0.10.0-draft`) with GitHub Pages live at
  `https://naabtech.github.io/naab-security-checklist/`, secret scanning + push protection enabled,
  Code Scanning default setup disabled in favor of `.github/workflows/codeql.yml`, and
  `NaaBTech/.github` reusable workflow pin updated to `dbc9c068`; merged Dependabot PRs #11–#13;
  and resolved 13 CodeQL alerts across `scripts/` and `tests/` (high URL substring checks, regex
  anchors, unused loop/local variables, unused/repeated imports, `BaseException` catch, and empty
  `except` comment).

- **Pre-review verification, URL remediation & OWASP/SSDF mapping expansion:** Ran live HTTP
  reachability checks across all 255 registered sources (updating `SRC-NIST-AI-600-1` to lowercase
  `/ai/`, `SRC-NIST-IR8062` to NVLPubs PDF, `SRC-VENDOR-ANDROID-SEC` to `/security`, and
  `SRC-NIST-SP800-160` to final `Vol. 1 Rev. 1` across `source-registry.csv`,
  `source-registry.md`, `THIRD_PARTY_NOTICES.md`, and 24 checklist files); verified 0 unclosed
  code fences and 0 deprecated CLI recommendations; expanded `owasp-asvs.csv` (`+30` → `118`),
  `owasp-top10.csv` (`+14` → `63`), `owasp-wstg.csv` (`+8` → `28`), and `nist-ssdf.csv` (`+10` →
  `31`), bringing total verified mappings to `808` rows across 9 CSVs; and updated
  `docs/00-overview/technical-review-tracker.md` with the automated pre-review snapshot.

- **Quality hardening & 20-domain NIST mapping expansion:** Removed stale `planned` prose across
  13 environment profiles and `docs/profiles/index.md`; added `(under review)` labels to all
  `NIST SP 800-52 Rev. 2` citations across 16 earlier checklists/profiles; created
  `docs/00-overview/technical-review-tracker.md` for independent human technical review; aligned
  `THIRD_PARTY_NOTICES.md` with `source-registry.csv`; expanded 147 thin remediations across
  Domains `03` and `04` into actionable engineering steps; and added 89 verified traceability rows
  (`+44` to `nist-csf.csv` → `198`, `+45` to `nist-sp-800-53.csv` → `247`; `746` total across 9
  CSVs) so both NIST mappings cover all 20 security domains (`01`–`20`), including Domain `05`
  (`API`).

### Added

- **First independent review pack (2027-01-01):** Domain 10 (Identity &
  Access Management, 12 checklists / 72 controls) selected as the first
  one-domain independent technical review, with rationale, draft-exit
  criteria, reviewer checklist and evidence template in
  `docs/00-overview/technical-review-tracker.md`. No checklist changed
  state, version stays `0.10.0-draft`, and no Stable claim was added.

- **Control Explorer, Excel export and printable pages (2027-01-01):**
  `docs/00-overview/control-explorer.md` filters all 2,165 controls by
  domain, priority, verification type and text over a same-site generated
  index (`docs/assets/data/controls-index.json`, sync-tested against the
  catalog); `scripts/export-catalog.py` also writes `controls.xlsx`
  (stdlib-only, deterministic, formula-safe inline-string cells) beside
  the JSON/CSV exports; print CSS drops site chrome and shows link
  targets for Print → PDF assessment reports. A curated short profile is
  documented as a concept pending independent technical review — no
  checklist changed state and no Stable label was added.

- **Machine-readable catalog exporter (`scripts/export-catalog.py`):** Exports all `2,165`
  controls (11-field model), `304` checklists, `23` profiles, `808` mappings, and `255` sources
  to deterministic `catalog.json`, `controls.csv`, and `mappings.csv` (tested in
  `tests/test_export_catalog.py`); enabled GitHub Discussions and opened Wave 1 technical review
  issues (`#14`–`#18`) for Domains `04`, `05`, `07`, `08`, and `10`.

- **Domain 01 — Governance, Risk & Compliance (`Draft / Authoring Complete` — 20/20 domains
  authored):** Authored 12 checklists totaling 72 verifiable controls (`GRC-GOV`, `GRC-POL`,
  `GRC-RISK`, `GRC-ASSET`, `GRC-AWARE`, `GRC-TP`, `GRC-VULN`, `GRC-COMP`, `GRC-BCM`, `GRC-ROLE`,
  `GRC-PGM`, `GRC-TREAT`) aligned with NIST CSF 2.0 (`GV.*`, `ID.*`, `PR.AT`), NIST SP 800-53
  Rev. 5, NIST SP 800-30 Rev. 1, SP 800-34 Rev. 1, SP 800-37 Rev. 2, SP 800-39, SP 800-40 Rev. 4,
  and SP 800-161 Rev. 1; registered 2 new sources (`NIST SP 800-37 Rev. 2` and `NIST SP 800-39`,
  bringing total sources to 255); added 26 representative Domain 01 mapping rows across
  `nist-csf.csv` and `nist-sp-800-53.csv` (657 mapping rows total across 9 CSVs); updated Domain
  01 cross-references across all 13 environment profiles; and completed authoring of **all 20
  security domains** at 304 checklists, 23 profiles, 327 security documents, and 2,165 defined
  and registered controls (`0` Reserved).

- **Domain 20 — Artificial Intelligence Security (`Draft / Authoring Complete`):** Authored 13
  checklists totaling 78 verifiable controls (`AIS-LLM`, `AIS-PROMPT`, `AIS-INDIRECT`, `AIS-RAG`,
  `AIS-AGENT`, `AIS-TOOLS`, `AIS-ACCESS`, `AIS-TRAINING`, `AIS-DISCLOSURE`, `AIS-SUPPLY`,
  `AIS-OUTPUT`, `AIS-ABUSE`, `AIS-EVAL`) aligned with OWASP Top 10 for LLM Applications (2025),
  OWASP GenAI Security Project (`ASI01`–`ASI10`), NIST AI RMF 1.0 (under revision), NIST AI 600-1,
  NIST SP 800-218A, and MITRE ATLAS; registered 2 new sources (`MITRE ATLAS` and `OWASP GenAI
  Security Project`, bringing total sources to 253); added `docs/mappings/owasp-llm-top10.csv`
  (37 rows covering `LLM01:2025`–`LLM10:2025`) plus 14 representative rows across `nist-csf.csv`
  and `nist-sp-800-53.csv` (631 mapping rows total across 9 CSVs); and brought repository totals
  to 292 checklists, 23 profiles, 315 security documents, and 2,093 defined and registered controls
  (`0` Reserved).

- **Domain 19 — Physical Security (`Draft / Authoring Complete`):** Authored 9 checklists
  totaling 54 verifiable controls (`PHY-DATACENTER`, `PHY-SERVERROOM`, `PHY-ACS`, `PHY-CCTV`,
  `PHY-ENV`, `PHY-HARDWARE`, `PHY-DISPOSAL`, `PHY-VISITOR`, `PHY-ACCESSLOG`) aligned with
  NIST SP 800-53 Rev. 5 (`PE-*`, `MP-2`–`MP-6`), NIST SP 800-88 Rev. 2, NIST SP 800-34 Rev. 1,
  and NIST CSF 2.0 (`PR.AA-06`, `PR.IR-02`, `PR.PS-04`), added 21 representative Domain 19
  mapping rows across `nist-csf.csv` and `nist-sp-800-53.csv` (580 mapping rows total across
  8 CSVs), updated Domain 19 cross-references across 9 environment profiles, and brought
  repository totals to 279 checklists, 23 profiles, 302 security documents, and 2,015 defined
  and registered controls (`0` Reserved).

- **Domain 18 — Mobile Security (`Draft / Authoring Complete`):** Authored 11 checklists
  totaling 66 verifiable controls (`MOB-ANDROID`, `MOB-IOS`, `MOB-APP`, `MOB-AUTH`,
  `MOB-STORAGE`, `MOB-IPC`, `MOB-NETWORK`, `MOB-CRYPTO`, `MOB-RUNTIME`, `MOB-TESTING`,
  `MOB-MDM`), registered 6 new authoritative sources (`OWASP Mobile Top 10:2024`, Android
  Developers Security, AOSP Platform Security, Google Play Integrity API, Apple App Attest, and
  Apple App Attest server validation; updated `OWASP MASTG` to `v2.0.0`, bringing total sources
  to 251), added `docs/mappings/owasp-masvs.csv` (43 rows covering all 24 MASVS v2.1.0 controls)
  plus 20 representative Domain 18 rows across `nist-csf.csv` and `nist-sp-800-53.csv` (559
  mapping rows total across 8 CSVs), bringing repository totals to 270 checklists, 23 profiles,
  293 security documents, and 1,961 defined and registered controls (`0` Reserved).

- **Domain 17 — Endpoint Security (`Draft / Authoring Complete`):** Authored 11 checklists
  totaling 66 verifiable controls (`END-DESKTOP`, `END-LAPTOP`, `END-HARDEN`, `END-EDR`,
  `END-FIREWALL`, `END-ENCRYPT`, `END-USB`, `END-APPCONTROL`, `END-PATCH`, `END-MONITOR`,
  `END-COMPLIANCE`), registered 6 authoritative sources (`NIST SP 800-111`, `NIST SP 800-124
  Rev. 2`, `NIST SP 800-167`, `NIST SP 800-83 Rev. 1`, `NIST SP 800-193`, and `Apple Platform
  Security Guide`, bringing total sources to 245), added 20 Domain 17 mapping rows across
  `nist-csf.csv` and `nist-sp-800-53.csv` (496 mapping rows total), and integrated Domain 17
  across composite environment profiles (`cicd-environment`, `enterprise-network`,
  `security-operations-environment`, plus updated server profile cross-references), bringing
  repository totals to 259 checklists, 23 profiles, 282 security documents, and 1,895 defined
  and registered controls (`0` Reserved).

- **Domain 16 — Email, DNS & Domain Security (`Draft / Authoring Complete`):** Authored 13
  checklists totaling 77 verifiable controls (`EDM-SERVER`, `EDM-SPF`, `EDM-DKIM`, `EDM-DMARC`,
  `EDM-SMTP`, `EDM-GATEWAY`, `EDM-AUTH`, `EDM-PHISHING`, `EDM-DNS`, `EDM-DNSSEC`, `EDM-DOMAIN`,
  `EDM-HIJACK`, `EDM-CT`), registered 29 authoritative sources (`NIST SP 800-81 Rev. 3`,
  `NIST SP 800-177 Rev. 1`, `RFC 9989`/`9990`/`9991` DMARCbis, `RFC 9904`/`9905` DNSSEC SHA-1
  deprecation, `RFC 9162` CT v2.0, `RFC 8461`/`8460`/`7672`/`8617`/`8601`/`8301`/`8314`,
  `ICANN SAC044`, and `M3AAWG`, bringing total sources to 239), added 22 Domain 16 mapping rows
  across `owasp-asvs.csv`, `nist-csf.csv`, and `nist-sp-800-53.csv` (476 mapping rows total),
  and integrated Domain 16 controls across 4 composite environment profiles (`enterprise-network`,
  `internet-facing-web-application`, `public-api-service`, and `saas-multi-tenant-platform`),
  bringing repository totals to 248 checklists, 23 profiles, 271 security documents, and 1,829
  defined and registered controls (`0` Reserved).

- **Domain 11 — Data Protection & Privacy (`Draft / Authoring Complete`):** Authored 10
  checklists totaling 60 verifiable controls (`DPB-CLASS`, `DPB-DLP`, `DPB-SENSITIVE`,
  `DPB-PRIVACY`, `DPB-RETENTION`, `DPB-DISPOSAL`, `DPB-MASKING`, `DPB-ANON`, `DPB-DESIGN`,
  `DPB-PIA`), registered 5 new authoritative sources (`SRC-NIST-PRIVACY` for NIST Privacy
  Framework v1.1 CSWP 40, `SRC-NIST-SP800-122`, `SRC-NIST-IR8062`, `SRC-NIST-SP800-226`, and
  `SRC-EU-GDPR` bringing sources to 210), added 30 Domain 11 mapping rows across
  `owasp-asvs.csv`, `nist-csf.csv`, and `nist-sp-800-53.csv` (454 mapping rows total), and
  integrated Domain 11 controls across 5 composite environment profiles (`cloud-environment`,
  `internet-facing-web-application`, `production-database`, `public-api-service`, and
  `saas-multi-tenant-platform`), bringing repository totals to 235 checklists, 23 profiles,
  258 security documents, and 1,752 defined and registered controls (`0` Reserved).

### Fixed

- **Deep audit remediation (validator, registry builder, CI and content).** Hardened the
  validator against silent-pass defects (malformed control headings, leading-slash link
  traversal, BOM/frontmatter parsing, bare and line-wrapped ASVS citations, registry
  title/checklist/domain/successor drift, retired-control handling, duplicate registry
  rows, and assessment-summary count mismatches) and aligned `build-registry.py` to fail
  cleanly on corrupt input, write atomically, and derive registry dates from checklist
  metadata. Repaired the assessment-summary counts in Domains 02–04 (85 documents),
  replaced dead or redirected canonical URLs (Google Cloud security hub, NIST AI 600-1
  path case, Oracle Database Security Guide 23ai → 26ai), gated the Pages deploy on the
  full validation suite, and corrected stale counts and statements across the status,
  handover, roadmap, mapping and domain-index documents. Corrected the vendored ASVS
  provenance URL to the byte-identical tagged source file (the generated release asset
  differs), completed a non-deploying Zensical trial build (ADR-008), and made the
  external link checker authenticate `github.com` probes so this private repository's
  own URLs resolve truthfully in CI. Automated tests grew from 103 to 158.

- **Follow-up deep-review remediation.** Repaired a broken Markdown-lint gate
  (list numbering in `GITHUB-PUBLICATION.md`) left by the audit above; removed the
  invalid `timeout-minutes` keys from the reusable-workflow caller jobs in
  `security.yml` (GitHub rejects the whole file), made the Trivy gate fail on
  CRITICAL/HIGH findings, restricted the Pages deploy to the `main` ref by
  construction, added the strict MkDocs build to the pull-request validation
  workflow, and hardened the workflow checker (caller-job key allow-list,
  duplicate-YAML-key rejection, composite-action pinning, `steps` structure).
  Made the control registry genuinely append-only in its dates: `--update` no
  longer rewrites `first_published` or moves `last_reviewed` backwards (353
  per-control review dates that an earlier regeneration had moved backwards
  were restored from the committed registry), refuses to write on ambiguous
  input, and `--check` now compares domain codes and date validity in step
  with the validator. Stopped one unreadable registry from cascading into
  thousands of secondary validator findings, stripped the GitHub probe token
  on redirects, excluded inline-code contents from link/URL/citation
  extraction, flagged empty link destinations, made internal-link resolution
  case-exact on every platform, and fixed stale counts (handover test count,
  `AGENTS.md` profile split, ASVS provenance wording, Zensical version).
  Automated tests grew from 158 to 192.

- **Round-2 deep-review remediation (content accuracy, hygiene, tooling).** Corrected
  22 sampled content defects across the checklists: `X-Frame-Options`-only clickjacking
  passes, the Windows password-policy contradiction with Domain 10, four ASVS citations
  pointing at unrelated requirements, five procedures that could not be executed as
  written (`klist -s`, invented `ldp.exe` CLI syntax, Dependabot `pin-digests`, invalid
  Pod Security YAML, a fixed admission-config path), the RFC 7518 iteration "mandate"
  that is a recommendation, SameSite=Lax and session-cookie expiration misdescriptions,
  and stale Top 10:2021 URLs; registered RFC 6265 as a source (204 sources). Closed
  tooling silent-pass/crash holes (invalid-UTF-8 and malformed-IPv6 handling, fenced-code
  assessment summaries, bogus-`Reserved` registry rows, colon-in-title navigation order,
  workflow structure validation, builder/validator alignment) and cut validator runtime
  from ~8s to ~2.4s (cached prose/link resolution, precompiled placeholder patterns).
  Removed the dead `markdown-it-py` pin and unused MkDocs plugins/extensions, classified
  configuration/CI artefacts under Apache-2.0 in `LICENSE`/`NOTICE`, redacted a personal
  workspace path from a published page, fixed template defects (summary counts, a reused
  live control ID in the worked example, a missing `NOT-TESTED` column), documented the
  Node.js prerequisite for the Markdown lint gate, and deleted the orphaned
  `.yamllint.yml`. Automated tests grew from 192 to 211. All 242 external URLs were
  probed: the only failures are this private repository's own URLs without a token.

- **Round-3 deep-review remediation (content accuracy II, rendered-site QA, tooling
  residuals).** Corrected 4 wrong-and-harmful content defects: CTR-DOCKER-003 mandated
  the retired Docker Content Trust (Notary v1 shut down 8 Dec 2026) — replaced with
  Cosign/Notation signature enforcement and the registry title resynchronised;
  DEV-IAC-003 claimed Vault data sources keep secrets out of Terraform state (they do
  not — ephemeral credentials plus state protection are now required); DB-MONGODB-006
  gave `dropDatabase()` as a verification step and DB-BACKUP-002 attempted deletion of
  a real protected backup (both are now read-only listing / disposable dummy-object
  tests). Plus wrong-format Deprecation headers (RFC 9745 Structured Fields), seven
  wrong-topic ASVS citations fixed or removed, WSUS deprecation flagged in
  WND-PATCH-002, and further imprecise procedures corrected (TDS-aware TLS testing,
  IMDS endpoint guidance, SNI on pinned-IP connections, NOEXEC limits, stale EOL
  examples, secret-staging volume scoping, `show ipv6 routers`, nonexistent example
  control IDs in the profiles index). Rendered-site QA over all 279 built pages found
  zero broken links or anchors; the two latent issues were fixed — distinct `<title>`s
  for the 23 domain/section index pages via front-matter titles (MD025 configured to
  match), and a validator warning (`ANCHOR-SITE-SLUG`) for fragments that match GitHub
  anchors but not MkDocs slugs. Closed remaining tooling gaps (link-cache invalidation
  at run boundaries, builder/validator registry-integrity parity for orphan rows,
  successor prescan, checklist/source date format and future checks, nav YAML title
  quoting, broken-symlink accounting, ASVS-export missing-file cascade suppression),
  aborted Markdown-lint batching on first timeout, and added subprocess CLI smoke
  tests for every entry point. Automated tests grew from 211 to 223; validator runtime
  remains ~2.4s.

- **Round-4 deep-review remediation (content accuracy III, supply chain, tooling
  residuals).** Fixed 8 wrong-and-harmful content defects: password complexity/rotation
  mandates in DB-AUTH-004 and Oracle `PASSWORD_LIFE_TIME 90` (now aligned with ASVS
  V6.2.5/V6.2.10 — length, screening, history, no calendar expiry); an admission-control
  test that deployed an unsigned pod into the production namespace (now staging-only);
  ECR tag immutability conflated with undeletability (overwrite vs delete separated,
  destructive test moved to a disposable artifact); an unsigned-commit test pushing to
  the wrong branch (now a disposable equivalent-ruleset repository); auto-escaping
  presented as the SSTI remediation; unconditional retry/timeout mandates for third-party
  APIs (now idempotency-aware per ASVS V13.1.3); and `chmod`-style execute-bit removal on
  storage directories (now handler/`noexec`-mount based). Plus 10 nonexistent-command
  fixes (Cisco `show authentication sessions`, RADIUS type-0 secrets, `netsh lan`,
  MariaDB `--skip-ssl`, MySQL `SQL SECURITY` defaults, KMS rotation evidence,
  `falcon-sensor` unit, fork-PR approval endpoint, ECR CloudTrail auditing, Deployment
  Manager), 20+ wrong-topic ASVS citations corrected across the authorization/tenant
  files and scattered controls, and imprecise guidance repaired (dormant-account
  evidence sources, MariaDB encryption join, test-object hygiene, session-control
  specifics, UUID entropy wording, deprecated `Pragma`/ETag/Vary handling, SNI vs
  hostname verification, webhook dispatch-time SSRF testing, native-VLAN and
  split-horizon consistency, TCP-AO over TCP MD5, Docker entrypoint-independent image
  inspection, production sanitizer guidance, inverted RPO/drill logic, and safety-section
  passive/active claims in eight checklists). Supply chain: corrected the documented
  Python floor to 3.11+ (mkdocs-material 9.8.2 requires it), bumped the org
  reusable-workflow pin to NaaBTech/.github HEAD `2381438b` and codeql-action to
  v4.39.6, added a pinned `pip-audit` gate for transitive dependencies (pip-audit and a
  full gitleaks history scan both clean), allowlisted generated `site/` output in
  `.gitleaks.toml`, and added a 7-day Dependabot cooldown. Tooling residuals closed:
  MkDocs-only anchor fragments are no longer false `BROKEN-ANCHOR`s, slug mirrors now
  operate on rendered heading text with `toc.unique` semantics, link/prose caches are
  invalidated at run boundaries, smoke tests assert content and exact exit codes in
  `tmp_path` isolation, and `check-links`/`validate` gained external-probe and
  cascade-suppression regression tests. Automated tests grew from 223 to 226.

- **Round-5 (final) deep-review remediation (content sampling IV, adversarial
  tooling).** A further ~320-control sample fixed 5 more wrong-and-harmful defects:
  Linux password complexity/max-age mandates contradicting NIST SP 800-63B-4
  (LNX-USERS-003, now length/screening/history only, with `pam_pwquality`/`pam_faillock`
  replacing the removed `pam_cracklib`/`pam_tally2`); a 12-character password floor below
  NIST's 15 for single-factor passwords (WEB-PWD-001); an egress test probing unroutable
  TEST-NET space plus harvesting instance metadata from the database host
  (DB-NETWORK-007, now controlled-endpoint and rule inspection); a second
  production-namespace admission probe (CTR-SUPPLY-005); and a false KMS encryption-context
  tenant-isolation claim (CLD-MULTITENANT-005 — context is caller-supplied, isolation now
  rests on per-tenant keys and principal policies). Plus 13 wrong-but-benign command
  defects (Suricata `host_key`, umask overrideability, MSSQL T-SQL syntax, CRI-O
  capabilities evidence, GitHub audit-log query/retention, legacy RateLimit headers,
  `Pragma` MUSTs, ACR health vs scanning, consent-request queries, GCP filter syntax,
  Junos command names, RFC 9846-for-ECH) and ~24 imprecise items (bcrypt/Argon2id
  parameter wording, Retry-After section and zero value, NFC/NFKC blanket normalisation,
  test-object hygiene, IMDS endpoint guidance, SNI vs revocation, webhook dispatch-time
  SSRF, cloud CLI argument errors, Docker entrypoint-blind verification,
  sanitizer/`strncpy`/RSA-threshold guidance, inverted RPO drill logic, and stale
  EOL/PAM references). Adversarial red-teaming of the validator closed 8 verified bypass
  classes (wrong-level/context pseudo-controls, HTML-comment invisibility, ASVS citation
  evasions including code-spanned fake IDs in References fields, duplicate/HTML
  assessment-summary forgery, cross-document Checklist ID reuse, Unicode-digit control
  IDs, builder registry corruption on whitespace-padded IDs, successor cycles) and
  4 crash paths (malformed IPv6 canonical URLs, oversized CSV fields, deeply nested
  composite-action and mkdocs YAML), plus smaller leniencies (uppercase bare URLs,
  multiline/unquoted links, scheme-like targets, unverified nav anchors, dead/blanket
  exclusion patterns — the latter now fail loudly, catching an uncommitted ADR — and
  source duplicate-normalisation gaps). A clean-copy simulation (no `.git`/`site`/caches)
  verified every gate passes standalone. Automated tests grew from 226 to 244.

## [0.10.0-draft] — 2026-12-07

### Added

- **Domains 10, 12, 13, 14, and 15 — Core Phase 3 Expansion (57 checklists, 342 controls; Draft / Authoring Complete).**
  Promoted the final reserved identifier (`IAM-MFA-001`) and authored five core operational domains,
  bringing repository totals to 225 checklists, 23 profiles (13 composite environment + 10 technology),
  248 security documents, and 1,692 defined and registered controls (`0` Reserved):
  - **Domain 10 — Identity & Access Management:** 12 checklists (`IAM-CORE`, `IAM-MFA`, `IAM-SSO`,
    `IAM-PASSWORD`, `IAM-PAM`, `IAM-RBAC`, `IAM-ABAC`, `IAM-LIFECYCLE`, `IAM-SERVICE`, `IAM-MACHINE`,
    `IAM-REVIEWS`, `IAM-RECOVERY`), 72 controls.
  - **Domain 12 — Cryptography & Secrets Management:** 10 checklists (`CRY-ALGO`, `CRY-KM`, `CRY-CERT`,
    `CRY-TLS`, `CRY-PKI`, `CRY-SECRETS`, `CRY-ROTATION`, `CRY-HASHING`, `CRY-RANDOM`, `CRY-AUDIT`), 60 controls.
  - **Domain 13 — Logging, Monitoring & SIEM:** 12 checklists (`LOG-SECURITY`, `LOG-AUDIT`, `LOG-CENTRAL`,
    `LOG-INTEGRITY`, `LOG-RETENTION`, `LOG-MONITORING`, `LOG-SIEM`, `LOG-ALERTS`, `LOG-CORRELATION`,
    `LOG-TIME`, `LOG-ACCESS`, `LOG-DETECTION`), 72 controls.
  - **Domain 14 — Backup, Recovery & Disaster Recovery:** 11 checklists (`BDR-STRATEGY`, `BDR-SECURITY`,
    `BDR-ENCRYPTION`, `BDR-ACCESS`, `BDR-IMMUTABLE`, `BDR-INTEGRITY`, `BDR-RESTORE`, `BDR-DR`,
    `BDR-BCM`, `BDR-RTO`, `BDR-RANSOMWARE`), 66 controls.
  - **Domain 15 — Incident Response:** 12 checklists (`IR-PLANNING`, `IR-DETECTION`, `IR-CLASSIFICATION`,
    `IR-TRIAGE`, `IR-CONTAINMENT`, `IR-ERADICATION`, `IR-RECOVERY`, `IR-FORENSICS`, `IR-EVIDENCE`,
    `IR-COMMUNICATION`, `IR-PIR`, `IR-LESSONS`), 72 controls aligned to NIST SP 800-61 Rev. 3.
- **Composite Environment Profiles (`docs/profiles/`).** Authored all 13 planned cross-domain environment
  profiles (`production-server.md`, `internet-facing-web-application.md`, `public-api-service.md`,
  `linux-production-server.md`, `windows-production-server.md`, `enterprise-network.md`,
  `cloud-environment.md`, `saas-multi-tenant-platform.md`, `docker-host.md`, `kubernetes-cluster.md`,
  `production-database.md`, `cicd-environment.md`, `security-operations-environment.md`) referencing
  authoritative control IDs without duplicating requirement text.
- **Standards Mappings Expansion (`docs/mappings/`).** Added four new mapping CSVs (`owasp-top10.csv`
  49 rows, `owasp-api-top10.csv` 43 rows, `owasp-wstg.csv` 20 rows, `nist-ssdf.csv` 21 rows) and
  expanded `owasp-asvs.csv` (76 rows), `nist-csf.csv` (85 rows), and `nist-sp-800-53.csv` (130 rows)
  to cover the authored domains (02–04, 06–10, 12–15; Domain 05 in the OWASP files) (**424 rows total** across 7 active mapping files).
- **Authoritative Sources (`docs/references/source-registry.csv`).** Registered nine additional verified
  standards (`FIPS 140-3`, `NIST SP 800-57 Part 2 Rev. 1`, `SP 800-88 Rev. 2`, `SP 800-86`,
  `SP 800-101 Rev. 1`, `IETF RFC 4086`, `RFC 5280`, `W3C WebAuthn Level 3`, `FIDO CTAP2`), bringing
  verified sources to **202**.
- **Summary Metrics & Role Navigation.** Added knowledge-base summaries and role-based quick-navigation
  matrices to `README.md`, `docs/index.md`, `docs/profiles/index.md`, and all 13 authored domain indexes.

### Changed

- **Parser & Validator Enhancements (`scripts/naabcheck/`, `tests/test_validator.py`).**
  - Supported indented fenced code blocks inside list items (`parser.py`) so multi-line verification
    commands with `#` comments, JSON brackets, and API URLs stay isolated from prose hygiene checks.
  - Added same-domain control title duplicate (`CONTROL-DUPLICATE-TITLE`) and high-similarity
    (`CONTROL-SIMILAR-TITLE`) checks in `checks.py` and disambiguated five existing control titles
    across Domains 03 and 04.
  - Hardened `read_csv_rows` (`registry.py`) to raise a clear `ValueError` on malformed CSV rows with
    extra unquoted fields, and expanded automated validator tests (`103 passed`).
- **Pre-Release Documentation (`0.10.0-draft`, Private Repository).** Updated `mkdocs.yml`,
  `GITHUB-PUBLICATION.md`, `AGENTS.md`, `project-status.md`, and `project-handover.md` with pre-publication
  release gates; all content stays `Draft` and private until remaining domains and technical reviews conclude.

- **Domain 08 — Container & Orchestration Security (Batch 4: Network Policies, Secrets, Auditing, and Threat Detection — Domain Complete).**
  Four checklists, 28 controls, completing Domain 08 at 17 security documents (119 controls) and bringing repository totals to
  151 security checklist documents, 10 technology profiles, 161 total security documents, 1231 defined controls,
  and 1232 registered identifiers (with 1 remaining reserved identifier: `IAM-MFA-001`):
  - `CTR-NETPOL` Kubernetes Network Policies — 7 controls
  - `CTR-SECRETS` Kubernetes Secrets and Vault Integration — 7 controls
  - `CTR-AUDIT` Kubernetes Control Plane Audit Logging — 7 controls
  - `CTR-THREAT` Container Runtime Threat Detection — 7 controls

- **Domain 08 — Container & Orchestration Security (Batch 3: Kubernetes Architecture, RBAC, and Workload Governance).**
  Four checklists, 28 controls, bringing Domain 08 to 13 security documents (91 controls) and repository totals to
  147 security checklist documents, 10 technology profiles, 157 total security documents, 1203 defined controls,
  and 1204 registered identifiers (with 1 remaining reserved identifier: IAM-MFA-001):
  - CTR-K8S Kubernetes Architecture and Control Plane Security — 7 controls
  - CTR-RBAC Kubernetes Role-Based Access Control — 7 controls
  - CTR-PSS Kubernetes Pod Security Standards — 7 controls
  - CTR-ADMISSION Dynamic Admission Control and Policy-as-Code — 7 controls

- **Domain 08 — Container & Orchestration Security (Batch 2: Network, Registry, Signing, Vulnerability, and Supply Chain).**
  Five checklists, 35 controls, bringing Domain 08 to 9 security documents (63 controls) and repository totals to
  143 security checklist documents, 10 technology profiles, 153 total security documents, 1175 defined controls,
  and 1176 registered identifiers (with 1 remaining reserved identifier: IAM-MFA-001):
  - CTR-NETWORK Container Network Security — 7 controls
  - CTR-REGISTRY Container Registry Security — 7 controls
  - CTR-SIGNING Image Signing and Verification — 7 controls
  - CTR-VULN Container Vulnerability Management — 7 controls
  - CTR-SUPPLY Container Supply Chain Security — 7 controls

- **Domain 08 — Container & Orchestration Security (Batch 1: Engine, Images, Runtime, and Isolation).** Four checklists,
  28 controls, promoting the reserved container image identifier (CTR-IMAGE-001), bringing Domain 08
  to 4 security documents (28 controls) and repository totals to 138 security checklist documents, 10 technology profiles,
  148 total security documents, 1140 defined controls, and 1141 registered identifiers (with 1 remaining
  reserved identifier: IAM-MFA-001):
  - CTR-DOCKER Docker Engine Security — 7 controls
  - CTR-IMAGE Container Image Security — 7 controls (promoted CTR-IMAGE-001)
  - CTR-RUNTIME Container Runtime Security — 7 controls
  - CTR-ISOLATION Container Isolation and Sandboxing — 7 controls

- **Domain 07 — Cloud Security (Complete; Batch 4: Provider Hardening Profiles).** Three technology profiles,
  21 controls, promoting the 3 reserved cloud identifiers (`CLD-AWS-001`, `CLD-AZURE-001`, `CLD-GCP-001`),
  bringing Domain 07 to 17 security documents (14 universal checklists, 98 controls; 3 provider profiles,
  21 controls; 119 total controls) and repository totals to 134 security checklist documents, 9 technology profiles,
  143 total security documents, 1112 defined controls, and 1114 registered identifiers (with 2 remaining
  reserved identifiers: `CTR-IMAGE-001` and `IAM-MFA-001`):
  - `CLD-AWS` Amazon Web Services Cloud Security Hardening Profile — 7 controls (promoted `CLD-AWS-001`)
  - `CLD-AZURE` Microsoft Azure Cloud Security Hardening Profile — 7 controls (promoted `CLD-AZURE-001`)
  - `CLD-GCP` Google Cloud Platform Security Hardening Profile — 7 controls (promoted `CLD-GCP-001`)

- **Domain 07 — Cloud Security (Batch 3: Data Protection, Operations, and Exposure).** Six checklists,
  42 controls, bringing repository totals to 134 security checklist documents, 6 technology profiles,
  140 total security documents, 1091 defined controls, and 1096 registered identifiers (with 5 remaining
  reserved identifiers):
  - `CLD-LOGGING` Cloud Logging and Monitoring Security — 7 controls
  - `CLD-ENCRYPTION` Cloud Encryption and Key Management Security — 7 controls
  - `CLD-BACKUP` Cloud Backup and Disaster Recovery Security — 7 controls
  - `CLD-EXPOSURE` Cloud Resource Exposure and Attack Surface Management — 7 controls
  - `CLD-SAAS` SaaS Security and Third-Party Cloud Integration — 7 controls
  - `CLD-MULTITENANT` Multi-Tenant Cloud Architecture Security — 7 controls

- **Domain 07 — Cloud Security (Batch 2: Infrastructure, Network, and Workloads).** Four checklists,
  28 controls, bringing repository totals to 128 security checklist documents, 6 technology profiles,
  134 total security documents, 1049 defined controls, and 1054 registered identifiers (with 5 remaining
  reserved identifiers):
  - `CLD-NETWORK` Cloud Network Security — 7 controls
  - `CLD-COMPUTE` Cloud Compute Security — 7 controls
  - `CLD-STORAGE` Cloud Storage Security — 7 controls
  - `CLD-WORKLOAD` Cloud Workload Protection — 7 controls

- **Domain 07 — Cloud Security (Batch 1: Architecture, Identity, and Governance).** Four checklists,
  28 controls, bringing repository totals to 124 security checklist documents, 6 technology profiles,
  130 total security documents, 1021 defined controls, and 1026 registered identifiers (with 5 remaining
  reserved identifiers):
  - `CLD-ARCH` Cloud Architecture Security — 7 controls
  - `CLD-CONFIG` Cloud Configuration Management and Posture Governance — 7 controls
  - `CLD-IAM` Cloud Identity and Access Management Security — 7 controls
  - `CLD-SHARED` Cloud Shared Responsibility Model Security — 7 controls

- **Domain 06 — Database Security (Complete).** Twenty-one security documents (15 universal checklists,
  105 controls; 6 technology profiles, 42 controls), bringing repository totals to 120 security checklist
  documents, 6 technology profiles, 126 total security documents, 993 defined controls, and 998 registered
  identifiers (with 5 remaining reserved identifiers):
  - `DB-ACCESS` Database Access Control Security — 7 controls (including promotion of reserved `DB-ACCESS-001`)
  - `DB-AUTH` Database Authentication Security — 7 controls
  - `DB-PRIV` Database Privilege Management Security — 7 controls
  - `DB-NETWORK` Database Network Exposure Security — 7 controls
  - `DB-ENCREST` Database Encryption at Rest Security — 7 controls
  - `DB-ENCTRANSIT` Database Encryption in Transit Security — 7 controls
  - `DB-HARDENING` Database Configuration Hardening Security — 7 controls
  - `DB-SQLI` Database SQL Injection Protection — 7 controls
  - `DB-AUDIT` Database Auditing Security — 7 controls
  - `DB-BACKUP` Database Backup Security — 7 controls
  - `DB-REPLICATION` Database Replication Security — 7 controls
  - `DB-MONITOR` Database Monitoring Security — 7 controls
  - `DB-DATA` Sensitive Data Protection — 7 controls
  - `DB-PATCH` Database Patch Management Security — 7 controls
  - `DB-AVAIL` Database Availability and Resilience Security — 7 controls
  - `DB-MYSQL` MySQL Database Security Hardening Profile — 7 controls (including promotion of reserved `DB-MYSQL-001`)
  - `DB-MARIADB` MariaDB Database Security Hardening Profile — 7 controls (including promotion of reserved `DB-MARIADB-001`)
  - `DB-PGSQL` PostgreSQL Database Security Hardening Profile — 7 controls (including promotion of reserved `DB-PGSQL-001`)
  - `DB-MSSQL` Microsoft SQL Server Database Security Hardening Profile — 7 controls (including promotion of reserved `DB-MSSQL-001`)
  - `DB-ORACLE` Oracle Database Security Hardening Profile — 7 controls (including promotion of reserved `DB-ORACLE-001`)
  - `DB-MONGODB` MongoDB Database Security Hardening Profile — 7 controls (including promotion of reserved `DB-MONGODB-001`)
- **Domain 05 — API & Web Services Security (Complete).** Twenty checklists, **140** controls
  authored to the standard 11-field model:
  - `API-REST` REST API Security — 8 controls
  - `API-SOAP` SOAP Web Services Security — 7 controls
  - `API-GRAPHQL` GraphQL Security — 7 controls
  - `API-GRPC` gRPC Security — 7 controls
  - `API-GATEWAY` API Gateway Security — 7 controls
  - `API-AUTH` API Authentication — 8 controls
  - `API-AUTHZ` API Authorization — 8 controls
  - `API-BOLA` Broken Object Level Authorization — 7 controls (including promotion of reserved `API-BOLA-001`)
  - `API-BFLA` Broken Function Level Authorization — 7 controls
  - `API-KEYS` API Key Management — 7 controls
  - `API-OAUTH2` OAuth 2.0 Security — 8 controls
  - `API-OIDC` OpenID Connect Security — 7 controls
  - `API-JWT` JSON Web Token Security — 7 controls
  - `API-WEBHOOK` Webhook Security — 6 controls
  - `API-RATELIMIT` Rate Limiting and Throttling — 7 controls
  - `API-INPUT` API Input Validation — 7 controls
  - `API-OUTPUT` API Output Filtering and BOPLA — 7 controls
  - `API-VERSION` API Versioning and Deprecation — 6 controls
  - `API-INVENTORY` API Inventory and Exposure Management — 6 controls
  - `API-THIRDPARTY` Third-Party API Integration Security — 6 controls
- **Domain 04 — Web Application Security.** Thirty-eight checklists, **312** controls.
- **Domain 03 — Server & OS Security.** Thirty checklists, **231** controls (Linux and Windows).
- **Domain 02 — Network Security.** Seventeen checklists, **163** controls, all authored to
  the Phase 1 standard: every control carries all eleven required fields, one independently
  verifiable requirement, a verification procedure with the exact command or configuration
  path, the platform and version it applies to, the privilege level required, an
  interpretation of the expected output, a disruptive-effect warning and a rollback where
  one applies, and a reference to a source recorded in the source registry.
  - `NET-ARCH` Network Architecture Security — 9 controls
  - `NET-SEG` Network Segmentation and Isolation — 9 controls
  - `NET-FW` Firewall Security — 12 controls
  - `NET-DEV` Router and Switch Security — 20 controls
  - `NET-VPN` VPN Security — 10 controls
  - `NET-REMOTE` Remote Access Security — 8 controls
  - `NET-WIRELESS` Wireless Network Security — 9 controls
  - `NET-DNS` DNS Security — 9 controls
  - `NET-DHCP` DHCP Security — 8 controls
  - `NET-NAC` Network Access Control — 8 controls
  - `NET-IDSIPS` IDS/IPS Security — 9 controls
  - `NET-DDOS` DDoS Protection — 8 controls
  - `NET-MON` Network Traffic Monitoring — 9 controls
  - `NET-PROTO` Secure Network Protocols — 10 controls
  - `NET-TLS` TLS Configuration — 9 controls
  - `NET-ZTNA` Zero Trust Network Architecture — 8 controls
  - `NET-EXPOSE` Network Exposure Management — 8 controls
- **Thirty-three further sources** registered in the source registry, each verified against
  its canonical URL at the time of authoring: the IETF specifications for SSH, SNMPv3 and
  its access control model, IPsec, RADIUS, TACACS+, Kerberos, LDAP, syslog, NTP and
  Network Time Security, plus DNS over TLS and HTTPS, DANE, the DOTS signal channel, TSIG
  and the routing protocol security specifications.
- **Standards mappings for Domain 02.**
  - `docs/mappings/nist-sp-800-53.csv` — 87 rows. Every control identifier was verified
    against the NIST control catalogue published in the `usnistgov/oscal-content`
    repository, which supplies the 324 base control identifiers and their statements.
  - `docs/mappings/nist-csf.csv` — 50 rows. Every subcategory identifier was extracted
    from the CSF 2.0 core publication itself (NIST CSWP 29), which yields all 106
    subcategories.
  - `docs/mappings/owasp-asvs.csv` — 7 rows. Every requirement identifier was verified
    against the vendored ASVS 5.0.0 export, which the validator also checks on every
    build.
  - `docs/mappings/index.md` now records which files exist, which are still planned, and
    how each external identifier was verified.
- `scripts/check-markdown.py` — a Markdown lint runner that discovers the applicable
  files, runs `markdownlint-cli2` against an explicit file list, and reports how many
  files were discovered, processed and ignored, with a reason for each exclusion.
- `scripts/check-workflows.py` — a GitHub Actions workflow validator that checks
  workflow structure, permission hygiene and commit-SHA action pinning.
- `docs/00-overview/index.md` — an **Identifier taxonomy** section distinguishing the
  checklist document identifier, the security control identifier, the reserved control
  identifier and the planned checklist topic.
- Regression tests for the Markdown lint discovery policy, the control identifier scheme,
  the registry reservation-to-publication transition and the navigation generator.

### Fixed

- **Comprehensive repository-wide technical, structural, citation, and tooling audit.**
  Normalized 78 checklists and technology profiles across Domains 05–09 to the canonical
  template (`Metadata`, Sections `1`–`7`, `Verification safety`, `NOT-TESTED` summaries, LF
  endings); hardened validation tooling and added regression tests (97 passed); differentiated
  duplicate Kerberos controls (`WND-AD-005` vs. `WND-AUTH-002`); resolved vendor CLI, config,
  and tier inaccuracies across Database, Cloud, Container, and DevSecOps domains; aligned OWASP
  ASVS v5.0.0, OWASP Top 10:2025, IETF RFC 9846, CIS Benchmark names, and NIST SP 800-63B-4 /
  SP 800-90A Rev. 1 / SP 800-132 references (`source-registry.csv` updated to 192 sources);
  and backfilled 347 missing `checklist_id` cells in `control-registry.csv`.
- **Standards mapping validator path resolution and relationship uniqueness.** `check_mappings`
  looked in `root / "mappings"` rather than `root / "docs" / "mappings"`, skipping validation
  of actual repository mapping files. Furthermore, mapping uniqueness was checked on
  `(internal_control_id, external_standard)` rather than the triplet including `external_control_id`,
  falsely flagging legitimate one-to-many mappings. The validator now inspects `docs/mappings/`
  with fallback to `mappings/` and enforces triplet uniqueness.
- **Control identifiers with a long topic code were silently rejected.** The identifier
  scheme limited the topic code to five characters, but the Phase 1 domain indexes had
  already published `NET-REMOTE`, `NET-WIRELESS`, `NET-IDSIPS` and `NET-EXPOSE`. The
  validator rejected those identifiers and parsed the documents as containing no controls
  at all — an error that produces no diagnostic. The topic code now permits up to eight
  characters; the published identifiers are unchanged, and the rule is documented in the
  architecture report, the overview and the authoring guide. A regression test asserts
  that every published checklist parses as defining at least one control.
- **The navigation generator could not reproduce the navigation it validated.** It emitted
  paths relative to the repository root rather than to the documentation directory, and
  derived entry titles from file names, which produced labels such as "Ids Ips Security".
  It now reads each document's own heading and emits documentation-relative paths, so its
  output can be pasted into `mkdocs.yml` and satisfies the navigation check.
- **A reservation could not become a published control.** `build-registry.py --update` was
  strictly append-only, so a control whose identifier had been reserved in advance was
  appended a second time with a different status and the registry became inconsistent. The
  tool now promotes a reservation in place, preserving the row's position and its history.
- **`DB-ACCESS-001` was cited in the architecture report but never reserved.** The
  identifier is now reserved, so that the example in the report cannot be reused for an
  unrelated requirement.
- **Two source registry entries were mislabelled.** RFC 7208 is the SPF specification, not
  DANE, and RFC 6376 is the DKIM specification, not SPF. Both entries now carry their
  correct titles, DANE is registered as RFC 7671, and the corrections are recorded in the
  registry notes.
- **The ASVS source registry note still stated the old requirement count.** The note
  recorded 346 requirements after the count was corrected to 345 elsewhere. It now states
  345.
- **Markdown lint coverage.** The lint configuration excluded the pull request template
  and two project-authored index pages that should have been linted. The exclusion list
  is now narrowed to the third-party files and the deliberately malformed test fixtures:
  47 Markdown files are discovered, 43 are linted and 4 are ignored with a stated reason.
- **Markdown linter version.** The CI workflow pinned `markdownlint-cli2` v0.17.2 while
  local runs resolved v0.24.1, so CI and local runs could disagree. The workflow is now
  pinned to v0.24.1, the version the configuration was written and verified against.
- **Roadmap domain accounting.** The domain counts are now stated explicitly: 20 security
  domains, 5 in Phase 2 and 15 in Phase 3, with no domain merged or omitted.
- **ASVS requirement count.** The authoritative OWASP ASVS 5.0.0 export contains **345**
  requirements, not 346. The Phase 0 report stated 346; the vendored dataset was always
  correct and its SHA-256 matches the upstream release asset exactly. All downstream
  counts, tests and documentation now state 345.

### Verified

- The vendored ASVS export is byte-for-byte identical to the upstream v5.0.0 release
  asset (SHA-256 `6124dba176dc563f66363a11ae0c47f9b86b8a4a84c66a793670bd196ed86cd5`),
  and an independent count of the requirement identifiers in the 17 upstream chapter
  files also returns 345.

## [0.1.0] — 2026-11-12

Initial release. Establishes the repository foundation and the documentation architecture.

### Added

- **Documentation architecture** — 20 security domain directories, each with an index page
  describing scope, planned checklist topics, relevant authoritative standards, development
  status, and links to published checklists.
- **Overview domain** (`docs/00-overview/`) — project scope, the four-axis assessment model,
  control identifier scheme, authoring standards, roadmap, and the Phase 0 architecture report.
- **Templates** (`templates/`) — checklist skeleton, single-control template, assessment report
  template, risk acceptance memo template, and the standards-mapping column specification.
- **Reference management** (`docs/references/`) — a seeded source registry recording the current
  version, publication date, verification date, status and licence of every authoritative source
  used as a basis for the checklists, plus an append-only control identifier registry.
- **Vendored authoritative artefact** — the OWASP ASVS 5.0.0 machine-readable requirement
  export, distributed unmodified under its upstream CC BY-SA 4.0 licence, so that every
  ASVS citation in this repository can be verified mechanically and offline.
- **Validation tooling** (`scripts/`, Apache-2.0) — a strict repository validator covering
  control identifier uniqueness and format, checklist structure, required control fields,
  enumeration validation, internal link resolution, control reference resolution, ASVS
  citation authenticity, source registry coverage, filename conventions and orphaned
  documents; plus a standalone link checker, a registry builder and a documentation
  navigation consistency checker.
- **Automated tests** (`tests/`, Apache-2.0) — unit and fixture-driven tests for the
  validator, the link checker and the registry builder.
- **Continuous integration** — GitHub Actions workflows for strict validation, Markdown
  linting, scheduled external link checking, documentation site build and deploy, and
  CodeQL analysis of the Python tooling. Third-party actions are pinned to commit SHAs and
  workflows run with minimal permissions.
- **Documentation website** — MkDocs with the Material for MkDocs theme, client-side search,
  syntax highlighting, and a reserved locale directory so that future translations
  (including Persian) do not require restructuring the English content tree.
- **Governance documents** — root `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`,
  `SECURITY.md` and this changelog.
- **Licensing** — a split licensing model: project-authored documentation under CC BY-SA 4.0,
  original tooling under Apache-2.0, and third-party material retaining its original licence.
  Full licence texts in `LICENSES/`, attribution and redistribution terms in
  `THIRD_PARTY_NOTICES.md`, and per-component scope in `LICENSE` and `NOTICE`.

### Notes

- No security checklist content is published in this release. All 20 domain indexes record an
  honest development status; none is presented as complete.
- Control identifier registry is established and holds 18 reserved identifiers for the
  examples used in the documentation. Identifiers are append-only and are never reused once
  published.
- `profiles/`, `mappings/` and `references/` live under `docs/` so that the documentation site
  can navigate them; `templates/` stays at the repository root because MkDocs reserves the
  name `docs/templates/` for theme template overrides. No document is duplicated anywhere.

[Unreleased]: ./CHANGELOG.md#unreleased
[0.10.0-draft]: ./CHANGELOG.md#0100-draft--2026-12-07
[0.1.0]: ./CHANGELOG.md#010--2026-11-12
