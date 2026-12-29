# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Last updated:** 2026-12-28
- **Working tree:** All 20 security domains (`01`–`20`), 13 composite profiles,
  10 technology profiles, and 9 standards mapping files authored (public pre-release `0.10.0-draft`,
  GitHub Pages live at `https://naabtech.github.io/naab-security-checklist/`)

## Domain Completion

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

All authored domains and profiles are at `Draft / Authoring Complete`. None are `Published`.
Independent technical review is required before publication, and all checklists remain
`Draft / Authoring Complete` (no `v1.0.0` release tag) until independent technical reviews conclude.

## Registry

- Defined controls: 2165 (`Required`: 1786 · `Recommended`: 348 · `Advanced`: 31)
- Verification types: `Manual`: 1020 · `Automated`: 902 · `Hybrid`: 243
- Reserved identifiers: 0 (`IAM-MFA-001` promoted)
- Total registered: 2165
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-12-28)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings; 396 docs) |
| `pytest` | 426 tests (421 passed, 5 skipped on Windows) |
| Markdown lint | 0 issues (384 applicable files) |
| Internal links | 2881 resolve |
| Registry consistency | 2165 defined / 2165 registered, consistent; 255 sources synced |
| Navigation | 369 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- All 20 planned security domains (`01`–`20`) are authored at `Draft / Authoring Complete`;
  independent human technical review is required before promoting any checklist to `Published`.
- Standards mapping CSVs cover representative baselines (`808` rows across 9 files, including
  `owasp-masvs.csv`, `owasp-llm-top10.csv`, and full 20-domain coverage in `nist-csf.csv` and
  `nist-sp-800-53.csv`); `cis-controls.csv` / `cis-benchmarks.csv` await
  CIS safeguard verification.
- Direct Python dependencies are exact-pinned in `requirements-dev.txt`, and transitive
  dependencies are hash-pinned in `requirements-dev.lock` (plus `requirements-audit.lock` for
  `pip-audit`) for reproducible CI installs.
- Repository is public at pre-release `0.10.0-draft` (GitHub Pages live, CI/CodeQL/Scorecard active),
  but no `v1.0.0` release tag is cut until independent technical reviews complete.
  Commit authorship is mixed: earlier bootstrap commits retain `.invalid`
  metadata, while recent commits use the maintainer's personal name and email. Before any
  public push, decide the publication identity deliberately (for example a project or
  `users.noreply.github.com` address for future commits); do not rewrite history casually —
  see [`GITHUB-PUBLICATION.md`](../../GITHUB-PUBLICATION.md).

## Recommended Next Task

All 20 security domains (`01`–`20`) are authored. Next phase: independent technical review
(`Authoring Complete` → `Technical Review` → `Published`) across Domains `01`–`20`, plus
CIS member-gated safeguard mapping verification (`cis-controls.csv` / `cis-benchmarks.csv`) and
publication-readiness review (`GITHUB-PUBLICATION.md`).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-handover.md` — Handover document
- `docs/00-overview/technical-review-tracker.md` — Independent technical review tracker
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
