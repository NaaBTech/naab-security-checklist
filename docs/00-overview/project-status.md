# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Commit:** `a1256b7`
- **Date:** 2026-11-20
- **Working tree:** clean

## Domain Completion

| Domain | Status | Checklists | Profiles | Total Docs | Controls |
|---|---|---:|---:|---:|---:|
| 02 — Network Security | Draft / Authoring Complete | 17 | 0 | 17 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 0 | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 0 | 38 | 312 |
| 05 — API & Web Services Security | Draft / Authoring Complete | 20 | 0 | 20 | 140 |
| 06 — Database Security | Draft / Authoring Complete | 15 | 6 | 21 | 147 |
| 07 — Cloud Security (Batches 1–3) | In Progress | 14 | 0 | 14 | 98 |
| Other domains (01, 08–20) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **134** | **6** | **140** | **1091** |

All completed domains are at Draft/Authoring Complete. None are Published. Independent
technical review is required before publication.

## Registry

- Defined controls: 1091
- Reserved identifiers: 5
- Total registered: 1096
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-11-21)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings) |
| `pytest` | 87 passed |
| Markdown lint | 0 issues (196 files) |
| Internal links | 896 resolve |
| Registry consistency | 1091 defined / 1096 registered, consistent |
| Navigation | 181 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- 5 reserved identifiers remain for future domains (CLD: 3, CTR: 1, IAM: 1).
- 7 technology profiles exist (6 database profiles + `cisco-catalyst-switching.md`).
- ASVS mapping CSV currently covers Domain 02 controls.
- No remote configured; all work is local.
- Git author email uses `.invalid` suffix (GitHub attribution limitation).

## Recommended Next Task

Phase 3: Domain 07 — Cloud Security (AWS, Azure, and GCP architecture, IAM, networking, storage, logging, and key management controls).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/PROJECT-HANDOVER.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
