# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Commit:** `c04509d`
- **Date:** 2026-11-22
- **Working tree:** clean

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
| Other domains (01, 10–20) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **168** | **10** | **178** | **1350** |

All completed domains are at Draft/Authoring Complete. None are Published. Independent
technical review is required before publication.

## Registry

- Defined controls: 1350
- Reserved identifiers: 1
- Total registered: 1351
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-11-22)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings) |
| `pytest` | 87 passed |
| Markdown lint | 0 issues (233 files) |
| Internal links | 933 resolve |
| Registry consistency | 1350 defined / 1351 registered, consistent |
| Navigation | 218 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- 1 reserved identifier remains for future domains (`IAM-MFA-001`).
- 10 technology profiles exist (6 database profiles + 3 cloud profiles + `cisco-catalyst-switching.md`).
- ASVS mapping CSV currently covers Domain 02 controls.
- No remote configured; all work is local.
- Git author email uses `.invalid` suffix (GitHub attribution limitation).

## Recommended Next Task

Phase 5: Domain 10 — Identity & Access Management (IAM core architecture, MFA, SSO,
password policy, PAM, RBAC, ABAC, user lifecycle, service accounts, machine identities,
access reviews, account recovery).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/PROJECT-HANDOVER.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
