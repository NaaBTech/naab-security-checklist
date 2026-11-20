# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Commit:** `e32e918`
- **Date:** 2026-11-20
- **Working tree:** clean

## Domain Completion

| Domain | Status | Checklists | Controls |
|---|---|---:|---:|
| 02 — Network Security | Draft / Authoring Complete | 17 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 312 |
| 05 — API & Web Services Security | In Progress (Batches 1–3 Complete) | 14 | 101 |
| Other domains (01, 06–20) | Planned | 0 | 0 |
| **Total** | | **94** | **807** |

All completed domains are at Draft/Authoring Complete. None are Published. Independent
technical review is required before publication.

## Registry

- Defined controls: 807
- Reserved identifiers: 12
- Total registered: 819
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-11-20)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings) |
| `pytest` | 87 passed |
| Markdown lint | 0 issues (155 files) |
| Internal links | 820 resolve |
| Registry consistency | 807 defined / 819 registered, consistent |
| Navigation | 140 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- 12 reserved identifiers remain for future domains (DB, CLD, CTR, IAM).
- No technology profiles exist yet (only `cisco-catalyst-switching.md`).
- ASVS mapping CSV currently covers Domain 02 controls.
- Domain 05 Batch 4 (final 6 checklists) is pending authoring.
- No remote configured; all work is local.
- Git author email uses `.invalid` suffix (GitHub attribution limitation).

## Recommended Next Task

Domain 05 Batch 4 — Traffic, Data & Lifecycle Security (`API-RATELIMIT`, `API-INPUT`,
`API-OUTPUT`, `API-VERSION`, `API-INVENTORY`, `API-THIRDPARTY`).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/PROJECT-HANDOVER.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
