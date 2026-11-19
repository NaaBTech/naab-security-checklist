# Project Handover — NaaB Security Checklist

## A. Project Overview

NaaB Security Checklist is an open-source repository of security checklists
covering 20 security domains. Each checklist provides verifiable security
requirements with assessment procedures, evidence requirements, and remediation
guidance. The repository is designed to be usable by security engineers,
auditors, developers, and AI agents.

## B. Current Project State

| Domain | Status | Checklists | Controls |
|---|---|---:|---:|
| 02 — Network Security | Draft / Authoring Complete | 17 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 312 |
| Other domains (01, 05–20) | Planned | 0 | 0 |
| **Total** | | **85** | **706** |

No domain is Published. All require independent technical review.

## C. Development History

| Commit | Description |
|---|---|
| `8db9e6a` | Establish repository foundation (Phase 0 + Phase 1) |
| `54a69f8` | Resolve Phase 1 preflight review findings |
| `278f098` | Publish Domain 02 — Network Security |
| `46b5969` | Correct Domain 02 lifecycle + add Layer 2 switching coverage |
| `bcea9c3` | Publish Domain 03 — Server & OS Security |
| `784a5b4` | Publish Domain 04 — Web Application Security |

## D. Architecture and Key Decisions

- **20 security domains**, each with its own namespace code.
- **Control ID scheme:** `<DOMAIN>-<TOPIC>-<NNN>` (e.g., `WEB-AUTH-001`).
- **Append-only registry:** IDs are never reused, renamed, or deleted.
- **Four-axis assessment model:** Priority, Status, Verification Type, Review State.
- **Lifecycle:** Draft → Authoring Complete → Technical Review → Published.
- **Reference registry:** All cited URLs registered in `source-registry.csv`.
- **ASVS mapping:** ASVS 5.0.0 is primary source for web app security.
- **Validation:** `validate-checklists.py --strict`, pytest, markdown lint, link
  checker, registry check, nav check, workflow validation, MkDocs strict build.
- **Licensing:** CC BY-SA 4.0 (docs), Apache 2.0 (scripts), original licenses
  for third-party.

See `docs/00-overview/phase-0-architecture.md` for full details.

## E. Current Statistics

- Checklists: 85
- Controls: 706
- Reserved identifiers: 13
- Retired identifiers: 0
- References: 151
- Mapping rows: 7 (ASVS, Domain 02 only)
- Automated tests: 86
- Control registry: 719 rows (706 defined + 13 reserved)

## F. Known Limitations

1. 13 reserved identifiers remain for future domains.
2. No technology profiles except `cisco-catalyst-switching.md`.
3. ASVS mapping CSV has only 7 rows (Domain 02). Domain 04 mappings not populated.
4. No remote configured; all work is local.
5. Git author email uses `.invalid` suffix.
6. Domains 01, 05–20 are planned but not authored.

## G. Next Development Steps

1. Complete registry reconciliation (done — see `registry-reconciliation.md`).
2. Independent technical review of Domains 02–04.
3. Domain 05 — API & Web Services Security.
4. Populate ASVS mapping CSV for Domains 03–04.
5. Create technology profiles for major platforms.

## H. How to Start With a New Agent

1. Read `AGENTS.md`.
2. Read `docs/00-overview/project-status.md`.
3. Run `git status` and `git log`.
4. Run the full validation suite.
5. Read `docs/00-overview/registry-reconciliation.md` for control count details.
6. Read `docs/00-overview/contributing-checklist.md` for authoring standards.
7. Do not start Domain 05 without presenting a completion report.

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-status.md` — Current status
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
- `docs/00-overview/phase-0-architecture.md` — Architecture
