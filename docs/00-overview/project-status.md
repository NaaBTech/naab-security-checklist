# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Commit:** `7875136`
- **Date:** 2026-11-21
- **Working tree:** clean

## Domain Completion

| Domain | Status | Checklists | Profiles | Total Docs | Controls |
|---|---|---:|---:|---:|---:|
| 02 — Network Security | Draft / Authoring Complete | 17 | 0 | 17 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 0 | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 0 | 38 | 312 |
| 05 — API & Web Services Security | Draft / Authoring Complete | 20 | 0 | 20 | 140 |
| 06 — Database Security | Draft / Authoring Complete | 15 | 6 | 21 | 147 |
| 07 — Cloud Security | Draft / Authoring Complete | 14 | 3 | 17 | 119 |
| 08 — Container & Orchestration Security | In Progress (Batch 1–3 Complete) | 13 | 0 | 13 | 91 |
| Other domains (01, 09–20) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **147** | **9** | **156** | **1203** |

All completed domains are at Draft/Authoring Complete. None are Published. Independent
technical review is required before publication.

## Registry

- Defined controls: 1203
- Reserved identifiers: 1
- Total registered: 1204
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-11-21)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings) |
| `pytest` | 87 passed |
| Markdown lint | 0 issues (199 files) |
| Internal links | 899 resolve |
| Registry consistency | 1203 defined / 1204 registered, consistent |
| Navigation | 184 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- 2 reserved identifiers remain for future domains (CTR: 1, IAM: 1).
- 10 technology profiles exist (6 database profiles + 3 cloud profiles + `cisco-catalyst-switching.md`).
- ASVS mapping CSV currently covers Domain 02 controls.
- No remote configured; all work is local.
- Git author email uses `.invalid` suffix (GitHub attribution limitation).

## Recommended Next Task

Phase 4: Domain 08 — Container & Orchestration Security (Docker, Kubernetes, container images, runtime security, service mesh).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/PROJECT-HANDOVER.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
