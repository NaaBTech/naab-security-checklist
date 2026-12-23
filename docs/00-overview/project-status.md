# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Last updated:** 2026-12-23
- **Working tree:** Phases 2–3 operational domains (`02`–`20`), 13 composite profiles,
  10 technology profiles, and 9 standards mapping files authored (private pre-release `0.10.0-draft`)

## Domain Completion

| Domain | Status | Checklists | Profiles | Total Docs | Controls |
|---|---|---:|---:|---:|---:|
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
| Remaining domain (01) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **292** | **23** | **315** | **2093** |

All authored domains and profiles are at `Draft / Authoring Complete`. None are `Published`.
Independent technical review is required before publication, and the repository remains
private (`0.10.0-draft`) until remaining planned domains and reviews conclude.

## Registry

- Defined controls: 2093 (`Required`: 1727 · `Recommended`: 335 · `Advanced`: 31)
- Verification types: `Manual`: 970 · `Automated`: 886 · `Hybrid`: 237
- Reserved identifiers: 0 (`IAM-MFA-001` promoted)
- Total registered: 2093
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-12-20)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings; 380 docs) |
| `pytest` | 244 passed |
| Markdown lint | 0 issues (371 applicable files) |
| Internal links | 2797 resolve |
| Registry consistency | 2093 defined / 2093 registered, consistent; 253 sources synced |
| Navigation | 356 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- One security domain remains `Planned`: `01` (Governance, Risk & Compliance).
- Standards mapping CSVs cover representative baselines (`631` rows across 9 files, including
  `owasp-masvs.csv` and `owasp-llm-top10.csv`); `cis-controls.csv` / `cis-benchmarks.csv` await
  CIS safeguard verification.
- Direct Python dependencies are exact-pinned in `requirements-dev.txt`, but transitives
  resolve fresh at install time (no hashed lockfile yet); the scheduled `pip-audit` job in
  the Security workflow is the detection gate for known-vulnerable transitives.
- Repository stays private (`0.10.0-draft`) until remaining domains and independent technical
  reviews complete. Commit authorship is mixed: earlier bootstrap commits retain `.invalid`
  metadata, while recent commits use the maintainer's personal name and email. Before any
  public push, decide the publication identity deliberately (for example a project or
  `users.noreply.github.com` address for future commits); do not rewrite history casually —
  see `GITHUB-PUBLICATION.md`.

## Recommended Next Task

Phase 3 (final domain): Domain 01 — Governance, Risk & Compliance (`01-governance-risk/`),
followed by independent technical review of Domains `01`–`20`.

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-handover.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
