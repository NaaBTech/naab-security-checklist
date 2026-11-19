# Project Status — NaaB Security Checklist

## Current State

- **Branch:** `main`
- **Commit:** `784a5b4`
- **Date:** 2026-11-19
- **Working tree:** clean

## Domain Completion

| Domain | Status | Checklists | Controls |
|---|---|---:|---:|
| 02 — Network Security | Draft / Authoring Complete | 17 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 312 |
| Other domains (01, 05–20) | Planned | 0 | 0 |
| **Total** | | **85** | **706** |

All domains are at Draft/Authoring Complete. None are Published. Independent
technical review is required before publication.

## Registry

- Defined controls: 706
- Reserved identifiers: 13
- Total registered: 719
- Duplicate IDs: 0
- Retired IDs: 0

## Validation Status (last run: 2026-11-19)

| Check | Result |
|---|---|
| `validate-checklists.py --strict` | PASSED (0 errors, 0 warnings) |
| `pytest` | 86 passed |
| Markdown lint | 0 issues (116 files) |
| Internal links | 759 resolve |
| Registry consistency | 706 defined / 719 registered, consistent |
| Navigation | 116 documents consistent |
| Workflows | valid |
| `mkdocs build --strict` | built successfully |

## Known Limitations

- 13 reserved identifiers remain for future domains.
- No technology profiles exist yet (only `cisco-catalyst-switching.md`).
- ASVS mapping CSV has only 7 rows (Domain 02). Domain 04 mappings not yet
  populated.
- No remote configured; all work is local.
- Git author email uses `.invalid` suffix (GitHub attribution limitation).

## Recommended Next Task

Domain 05 — API & Web Services Security (after independent review of
Domains 02–04).

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/PROJECT-HANDOVER.md` — Handover document
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
