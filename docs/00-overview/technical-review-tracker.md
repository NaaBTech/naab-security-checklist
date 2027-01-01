# Technical Review Tracker — NaaB Security Checklist

**Status:** Open — awaiting independent human technical review
**Last updated:** 2027-01-01
**Scope:** All 20 security domains (`01`–`20`), 304 checklists, 23 profiles, 2,165 controls

> **Important:** Automated validation gates (`validate-checklists.py --strict`, `pytest`,
> `mkdocs build --strict`, `check-markdown.py`, `check-links.py`, `build-registry.py --check`,
> `build-nav.py --check`, `check-workflows.py`) verify structure, traceability, links, and
> schema compliance. They are **not** a substitute for independent human technical review.
> Do **not** promote any checklist or profile from `Authoring Complete` to `Technical Review`
> or `Published` until a qualified human reviewer completes the checklist criteria below and
> signs off on this tracker (and in each document's own `Review State` / `Status` header).

## Review Lifecycle

`Draft` / `Authoring Complete` → `Technical Review` → `Published`

Per `AGENTS.md` Rule 8–9 and `docs/00-overview/decisions/adr-007-publication-lifecycle.md`:

- **Authoring Complete:** Content drafted and passes all 8 strict automated validation gates.
- **Technical Review:** Assigned independent reviewer actively verifying technical accuracy,
  current vendor guidance, edition/licensing notes, and verifiability of procedures.
- **Published:** Reviewer sign-off recorded, findings resolved, `Status` and `Review State`
  updated, and all 8 strict gates re-run and passing.

## Per-Document Review Criteria

Every reviewer must verify each checklist and profile against these criteria:

1. **Technical accuracy:** Commands, configuration keys, API names, protocol versions, and
   vendor behavior match current official vendor documentation (no deprecated defaults or
   fabricated flags).
2. **Version & edition scope:** Edition/tier restrictions, OS/cloud/runtime version
   prerequisites, and regional availability caveats are stated explicitly where relevant.
3. **Verifiability:** Each control's *Verification Procedure* states concrete, reproducible
   steps, required privileges, and expected compliant output/evidence.
4. **Source traceability:** Cited URLs resolve to authoritative sources in
   `docs/references/source-registry.csv`; any `under-review`, `draft`, or `obsolete` source
   is explicitly labeled at the citation point.
5. **Control independence & scope:** Controls are distinct and actionable; profiles never
   restate control text and reference only valid, defining control IDs.
6. **Standards mappings:** Every mapped requirement ID (ASVS, Top 10, API Top 10, WSTG,
   MASVS, LLM Top 10, CSF, SP 800-53, SSDF) accurately aligns without claiming false
   equivalence.
7. **Licensing compliance:** Third-party text is not reproduced verbatim; CIS material uses
   identifiers only (no safeguard text).

## Domain Review Status Matrix

| Domain | Checklists | Profiles | Controls | Current State | Reviewer | Review Date | Decision |
|---|---:|---:|---:|---|---|---|---|
| 01 — Governance, Risk & Compliance | 12 | 0 | 72 | Draft / Authoring Complete | Unassigned | — | Pending |
| 02 — Network Security | 17 | 1 | 163 | Draft / Authoring Complete | Unassigned | — | Pending |
| 03 — Server & OS Security | 30 | 0 | 231 | Draft / Authoring Complete | Unassigned | — | Pending |
| 04 — Web Application Security | 38 | 0 | 312 | Draft / Authoring Complete | Unassigned | — | Pending (Issue #14) |
| 05 — API & Web Services Security | 20 | 0 | 140 | Draft / Authoring Complete | Unassigned | — | Pending (Issue #15) |
| 06 — Database Security | 15 | 6 | 147 | Draft / Authoring Complete | Unassigned | — | Pending |
| 07 — Cloud Security | 14 | 3 | 119 | Draft / Authoring Complete | Unassigned | — | Pending (Issue #16) |
| 08 — Container & Orchestration Security | 17 | 0 | 119 | Draft / Authoring Complete | Unassigned | — | Pending (Issue #17) |
| 09 — DevSecOps & Software Development Security | 17 | 0 | 119 | Draft / Authoring Complete | Unassigned | — | Pending |
| 10 — Identity & Access Management | 12 | 0 | 72 | Draft / Authoring Complete | Unassigned | — | Pending — first review pack prepared 2027-01-01 (Issue #18) |
| 11 — Data Protection & Privacy | 10 | 0 | 60 | Draft / Authoring Complete | Unassigned | — | Pending |
| 12 — Cryptography & Secrets Management | 10 | 0 | 60 | Draft / Authoring Complete | Unassigned | — | Pending |
| 13 — Logging, Monitoring & SIEM | 12 | 0 | 72 | Draft / Authoring Complete | Unassigned | — | Pending |
| 14 — Backup, Recovery & Disaster Recovery | 11 | 0 | 66 | Draft / Authoring Complete | Unassigned | — | Pending |
| 15 — Incident Response | 12 | 0 | 72 | Draft / Authoring Complete | Unassigned | — | Pending |
| 16 — Email, DNS & Domain Security | 13 | 0 | 77 | Draft / Authoring Complete | Unassigned | — | Pending |
| 17 — Endpoint Security | 11 | 0 | 66 | Draft / Authoring Complete | Unassigned | — | Pending |
| 18 — Mobile Security | 11 | 0 | 66 | Draft / Authoring Complete | Unassigned | — | Pending |
| 19 — Physical Security | 9 | 0 | 54 | Draft / Authoring Complete | Unassigned | — | Pending |
| 20 — Artificial Intelligence Security | 13 | 0 | 78 | Draft / Authoring Complete | Unassigned | — | Pending |
| Environment Profiles (`docs/profiles/`) | 0 | 13 | — | Draft / Authoring Complete | Unassigned | — | Pending |
| **Total** | **304** | **23** | **2165** | **Draft / Authoring Complete** | — | — | **0 / 21 reviewed** |

*Note:* Domain 02's profile count (`1`) is `docs/profiles/cisco-catalyst-switching.md`.
Domain 06 (`105` core + `42` profile controls = `147`) and Domain 07 (`98` core + `21`
profile controls = `119`) include their technology profile controls in the domain totals.

## Additional Pre-Publication Gates (Human-Gated)

| Gate | Owner | Current Status | Notes |
|---|---|---|---|
| CIS Controls v8.1 mapping (`cis-controls.csv`) | Maintainer w/ CIS access | Pending | Member-gated; identifiers only — do not invent IDs. |
| CIS Benchmarks mapping (`cis-benchmarks.csv`) | Maintainer w/ CIS access | Pending | Member-gated; benchmark name + verification date only. |
| Non-stable source refresh (`SP 800-52`, `AI RMF`, `SP 800-63`) | Domain reviewers | Tracking | All `under-review` citations labeled; `SP 800-160` updated to final Vol. 1 Rev. 1 (`stable`). |
| Git commit identity decision | Repo maintainer | Pending | Decide policy before public release / tags (see `GITHUB-PUBLICATION.md`). |
| GitHub Pages & GHAS configuration | Repo maintainer | Complete | Pages live (`workflow` mode), secret scanning + push protection enabled, CodeQL custom workflow active (`default-setup` disabled). |
| Repository visibility & `v1.0.0` release | Repo maintainer | Public (`0.10.0-draft`) | Visibility set to `public` (Pages + CI/CodeQL/Scorecard live); `v1.0.0` tag held until target reviews complete. |

## Automated Pre-Review Verification Snapshot (2026-12-25)

These automated checks prepare the repository for human reviewers; they do **not** promote
any document beyond `Draft / Authoring Complete`.

- **Control prose depth:** `0` thin fields remaining across all `2,165` controls (`Requirement`,
  `Security Objective`, `Risk`, `Applicability`, `Expected Result`, `Evidence`, `Remediation`,
  and `Verification Procedure`).
- **Syntax & deprecated-pattern checks:** `0` unclosed Markdown code fences; `0` deprecated
  `apt-key`, `kubectl --generator`, `helm init`, `docker-compose v1`, legacy Kubernetes API,
  `public-read-write`, or `python2`/`pip2` recommendations.
- **Live source URL reachability (`255` registered sources):** `235` returned `2xx`/`3xx`,
  `14` returned `403` (bot/auth-protected Cisco, ISO, MySQL, and OWASP GenAI endpoints — not
  bypassed), `0` timed out/errored, and `6` initially returned `404` (`SRC-NIST-AI-600-1`,
  `SRC-NIST-IR8062`, `SRC-VENDOR-ANDROID-SEC`, and `SRC-NIST-SP800-160` updated to verified
  `200 OK` canonical URLs; `SRC-NIST-SP800-119` confirmed `200 OK` on retry; obsolete
  `SRC-NIST-SP800-63` Rev. 3 retained as historical record superseded by registered `SP 800-63-4`).
- **Unused registry URLs (`26` not directly URL-cited in `docs/**/*.md`):** `7` retained for
  `THIRD_PARTY_NOTICES.md` or historical `obsolete`/`draft` tracking; `2` Juniper BPDU guides
  and `17` RFC/IEEE/Cisco baseline entries retained for reference coverage.
- **Standards mappings:** `808` verified traceability rows across `9` CSVs, with full
  20-domain (`01`–`20`) coverage in `nist-csf.csv` (`198`) and `nist-sp-800-53.csv` (`247`).

## First Independent Review Pack — Domain 10 (prepared 2027-01-01)

**Decision (maintainer, 2027-01-01):** independent technical review starts with
**one domain only** — Domain **10, Identity & Access Management** (12 checklists,
72 controls). The project stays at `0.10.0-draft` with changes in Unreleased.
No checklist changes state by preparing this pack, and **no Stable claim** is made
for the domain or the project.

### Why Domain 10 first

- **Bounded and finishable:** 12 checklists / 72 controls is a realistic single
  reviewer assignment, unlike Domain 04 (38 / 312) or Domain 03 (30 / 231).
- **High reuse:** identity, MFA, privileged access, service accounts and access
  reviews apply to almost every other domain and to NaaB products directly
  (WordPress administration, gate/syscheck access, service credentials), so the
  review standard set here transfers.
- **Checkable against primary sources:** NIST SP 800-63 family and vendor IAM
  documentation give concrete, current references for passwords, MFA, SSO and
  lifecycle claims — including the known alignment point that `IAM-PASSWORD-003`
  follows NIST guidance (no composition quotas, no periodic expiry).
- **Risk if wrong is visible:** incorrect IAM guidance causes lockouts or silent
  privilege exposure, so errors found here calibrate reviewer strictness early.

### Scope of this pack

All 12 checklists under `docs/10-identity-access-security/`:
`identity-and-access-management`, `user-lifecycle-management`,
`password-policies`, `multi-factor-authentication`, `single-sign-on`,
`role-based-access-control`, `attribute-based-access-control`,
`privileged-access-management`, `service-accounts`, `machine-identities`,
`access-reviews`, `account-recovery-security` (plus the domain `index.md`).
Out of scope: other domains, profiles, CIS mapping completion, and any
executable CLI.

### Reviewer requirements

- Independent of the author: the reviewer must not be the person (or agent
  session) that authored the content; self-review does not count.
- Named reviewer, review date and conflicts of interest recorded in the
  evidence template below before work starts.
- Reviewer checks claims against primary sources, not against this
  repository's own summaries.

### Exit criteria — leaving draft for this domain

Domain 10 may move `Authoring Complete` → `Technical Review` → `Published`
only when **all** of the following hold:

1. Every one of the 72 controls was individually checked for technical
   accuracy, version/edition scope, verifiability, source traceability,
   independence and mapping accuracy (the per-document criteria above).
2. Every finding is recorded with severity; all Critical/High findings are
   fixed and re-verified, Medium findings are fixed or explicitly
   risk-accepted by the maintainer in writing.
3. Cited sources resolve to the registered primary source; any
   `under-review`/`draft`/`obsolete` citation is labeled at the point of use.
4. No control text reproduces third-party material verbatim; CIS references,
   if any, are identifiers only.
5. All 8 automated gates pass again after fixes
   (`validate-checklists.py --strict`, `pytest`, `mkdocs build --strict`,
   `check-markdown.py`, `check-links.py`, `build-registry.py --check`,
   `build-nav.py --check`, `check-workflows.py`).
6. Reviewer sign-off is recorded here and in each document's
   `Review State` / `Status` header; the matrix row for Domain 10 is updated
   with reviewer, date and decision.
7. Even then, only Domain 10 is `Published`; the project version stays
   `0.10.0-draft` and no `v1.0.0` tag or Stable label is used until the
   majority of domains are `Published`.

### Reviewer checklist (per checklist document)

- [ ] Commands, settings, API names and defaults match current vendor docs.
- [ ] Password/MFA guidance matches current NIST SP 800-63 guidance.
- [ ] Privilege, break-glass and recovery procedures cannot lock out all admins.
- [ ] Service-account and machine-identity guidance covers rotation and ownership.
- [ ] Each Verification Procedure is reproducible with stated privileges and
      expected evidence; no step requires undisclosed tooling.
- [ ] Evidence examples contain no real secrets, tokens or personal data.
- [ ] Mappings (CSF / SP 800-53 / ASVS where present) align without claiming
      false equivalence.
- [ ] Cross-references to other domains resolve and do not restate control text.

### Evidence template (copy per review)

```text
Domain: 10 — Identity & Access Management
Reviewer (name/handle):
Independence statement / conflicts:
Review dates:
Repository state reviewed (commit or archive hash):
Checklists reviewed (12/12 list):
Controls reviewed (72/72):
Primary sources consulted:
Findings: Critical __ / High __ / Medium __ / Low __
Findings fixed and re-verified:
Risk-accepted findings (maintainer sign-off):
Automated gates re-run (8/8, date, result):
Decision: Published / Return to Authoring Complete
Reviewer sign-off:
Maintainer sign-off:
```
