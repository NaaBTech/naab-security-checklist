# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Last updated:** 2026-12-11
- **Working tree:** Phases 2–3 core operational domains (`02`–`10`, `12`–`15`), 13 composite profiles,
  and 7 standards mapping files authored (private pre-release `0.10.0-draft`)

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
| 12 — Cryptography & Secrets Management | Draft / Authoring Complete | 10 | 0 | 10 | 60 |
| 13 — Logging, Monitoring & SIEM | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 14 — Backup, Recovery & Disaster Recovery | Draft / Authoring Complete | 11 | 0 | 11 | 66 |
| 15 — Incident Response | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| Environment profiles in `docs/profiles/` (Cisco technology profile counted under Domain 02) | Draft / Authoring Complete | 0 | 13 | 13 | — |
| Remaining domains (01, 11, 16–20) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **225** | **23** | **248** | **1692** |

All authored domains and profiles are at `Draft / Authoring Complete`. None are `Published`.
Independent technical review is required before publication, and the repository remains
private (`0.10.0-draft`) until remaining planned domains and reviews conclude.

## Registry

- Defined controls: 1692 (`Required`: 1423 · `Recommended`: 246 · `Advanced`: 23)
- Verification types: `Manual`: 837 · `Automated`: 732 · `Hybrid`: 123
- Reserved identifiers: 0 (`IAM-MFA-001` promoted)
- Total registered: 1692
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-12-11)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings; 311 docs) |
| `pytest` | 244 passed |
| Markdown lint | 0 issues (304 applicable files) |
| Internal links | 2356 resolve |
| Registry consistency | 1692 defined / 1692 registered, consistent; 205 sources synced |
| Navigation | 289 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- Seven security domains remain `Planned`: `01` (GRC), `11` (Data Protection & Privacy),
  `16` (Email/DNS), `17` (Endpoint), `18` (Mobile), `19` (Physical), `20` (AI Security).
- Standards mapping CSVs cover representative baselines (`424` rows across 7 files);
  `owasp-masvs.csv` awaits Domain 18 and `cis-controls.csv` / `cis-benchmarks.csv` await CIS
  safeguard verification.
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

Phase 3 (continued): Domain 11 — Data Protection & Privacy (`11-data-privacy-security/`),
followed by Domains `16`–`20`, Domain `01`, and independent technical review of Domains `02`–`10`
and `12`–`15`.

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-handover.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
