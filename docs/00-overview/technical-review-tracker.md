# Technical Review Tracker — NaaB Security Checklist

**Status:** Open — awaiting independent human technical review
**Last updated:** 2026-12-25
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
| 10 — Identity & Access Management | 12 | 0 | 72 | Draft / Authoring Complete | Unassigned | — | Pending (Issue #18) |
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
