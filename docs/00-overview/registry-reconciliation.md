# Registry Reconciliation Report

> **Historical record (Domains 02–04 bootstrap, November 2026).** The counts in
> this document (85 checklists, 706 defined controls) describe that bootstrap
> scope at that time. Current repository totals are **225 checklists, 1,692
> defined and registered controls, 0 reserved** — see
> [`project-status.md`](project-status.md). This file is retained as the audit
> trail of the original Domain 04 heading-pattern discrepancy and is not a
> statement of current totals.

## Purpose

This document reconciles the control counts reported in previous completion reports
with the actual contents of the repository. The source of truth is the checklist
documents themselves, not the previous reports.

## Methodology

Two independent counting methods were used:

1. **Regex heading scan** — every Markdown file in `docs/02-network-security/`,
   `docs/03-server-os-security/`, and `docs/04-web-application-security/` was
   scanned for headings matching `^### <DOMAIN>-<TOPIC>-<NNN>`. The count of
   matching headings is the number of defined controls.

2. **Registry parser** — `scripts/naabcheck/parser.py` extracts control headings
   using `CONTROL_HEADING_RE`. The registry (`docs/references/control-registry.csv`)
   is built from this parser's output.

## Findings

### Root cause of the Domain 04 discrepancy

The `CONTROL_HEADING_RE` regular expression in `scripts/naabcheck/model.py`
limited the topic code to 2–8 characters:

```text
[A-Z]{2,5}-[A-Z0-9]{2,8}-\d{3}
```

Domain 04 introduced topic codes longer than 8 characters (e.g., `ACCTABUSE`,
`AUTHRECOVERY`, `BROWSERSEC`, `TENANTAUTHZ`, `TENANTISO`, `TENANTLEAK`,
`TENANTRES`). These controls were silently not parsed, so they were absent from
the registry and from the validator's view. The validator reported "PASSED"
because a document with zero parsed controls produces zero errors.

This is the same class of bug that affected Domain 02's `NET-REMOTE`,
`NET-WIRELESS`, `NET-IDSIPS`, and `NET-EXPOSE` identifiers (Phase 1), which was
fixed by widening the rule from 2–5 to 2–8 characters. Domain 04 required a
further widening to 2–15 characters.

### Reconciliation

| Domain | Checklists | Controls (actual) | Controls (registry, before fix) | Missing |
|---|---:|---:|---:|---:|
| Domain 02 — Network Security | 17 | 163 | 163 | 0 |
| Domain 03 — Server & OS Security | 30 | 231 | 231 | 0 |
| Domain 04 — Web Application Security | 38 | 312 | 218 | 94 |
| **Total** | **85** | **706** | **612** | **94** |

The 94 missing controls were all in Domain 04, caused by the topic-code length
limit. They have been registered by widening the regex and re-running
`build-registry.py --update`.

### Post-reconciliation state

| Metric | Value |
|---|---:|
| Total checklists | 85 |
| Total defined controls | 706 |
| Total registered controls | 719 (706 defined + 13 reserved) |
| Reserved identifiers | 13 |
| Promoted reservations | 3 (LNX-SSH-001, LNX-SSH-002, WEB-AUTH-001) |
| Retired identifiers | 0 |
| Duplicate IDs | 0 |

### Corrections made

1. Widened `CONTROL_ID_RE`, `CONTROL_ID_TOKEN_RE`, `CHECKLIST_ID_RE`, and
   `CONTROL_HEADING_RE` in `scripts/naabcheck/model.py` from `{2,8}` to
   `{2,15}`.
2. Updated `docs/00-overview/contributing-checklist.md` to reflect the new
   maximum topic-code length.
3. Re-ran `build-registry.py --update` to append the 94 missing controls.
4. Added regression coverage: the existing test
   `test_published_checklists_yield_controls` now passes for all 85 documents.

### Historical report discrepancy

The Domain 04 completion report claimed 312 controls. The actual count is 312.
The discrepancy was between the *reported* registry count (612 defined) and the
*actual* count (706 defined), not between the reported and actual control counts.
The report's control count of 312 was correct; the registry simply failed to
register 94 of them.

### Unresolved items

None. All 706 controls are now registered and the registry is consistent.

## Verification

```bash
py -3 scripts/validate-checklists.py --strict   -> PASSED (0 errors, 0 warnings)
py -3 scripts/build-registry.py --check          -> 706 defined, 719 registered, consistent
py -3 -m pytest tests -q                        -> 86 passed
```
