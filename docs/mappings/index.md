---
title: Standards Mappings
---

# Standards Mappings

**Status:** Active — nine mapping files (808 rows) form a representative baseline
across the 20 authored domains (`01`–`20`), covering 518 of 2,165 controls (24%);
they are not a complete mapping of every control. CIS benchmark and safeguard
mappings remain planned pending member-gated verification.

## What a mapping is

A mapping records the relationship between an **internal control** in this repository and an
**external requirement** in a recognised standard. It exists so that an assessor working
against a control catalogue can find the internal control that satisfies a given external
requirement, and so that an organisation can show which standards its controls address.

A mapping is a **traceability record**. It is not a certification, not an audit result, and
not a claim of equivalence.

## Mapping files

| File | External standard | Version | Rows | State |
|---|---|---|---|---|
| [`owasp-asvs.csv`](owasp-asvs.csv) | OWASP Application Security Verification Standard | v5.0.0 | 118 | Domains 02, 04, 05, 10–14, 16 |
| [`owasp-top10.csv`](owasp-top10.csv) | OWASP Top 10 | 2025 | 63 | Domains 02, 04–10, 12, 13, 18, 20 |
| [`owasp-api-top10.csv`](owasp-api-top10.csv) | OWASP API Security Top 10 | 2023 | 43 | Domain 05 |
| [`owasp-wstg.csv`](owasp-wstg.csv) | OWASP Web Security Testing Guide | v4.2 | 28 | Domains 02, 04 |
| [`nist-csf.csv`](nist-csf.csv) | NIST Cybersecurity Framework | 2.0 | 198 | Domains 01–20 |
| [`nist-sp-800-53.csv`](nist-sp-800-53.csv) | NIST SP 800-53 | Rev. 5, Release 5.2.0 | 247 | Domains 01–20 |
| [`nist-ssdf.csv`](nist-ssdf.csv) | NIST SP 800-218 Secure Software Development Framework | 1.1 | 31 | Domains 04, 05, 08, 09, 20 |
| [`owasp-masvs.csv`](owasp-masvs.csv) | OWASP Mobile Application Security Verification Standard | v2.1.0 | 43 | Domain 18 |
| [`owasp-llm-top10.csv`](owasp-llm-top10.csv) | OWASP Top 10 for LLM and GenAI Applications | 2025 | 37 | Domain 20 |
| `cis-controls.csv` | CIS Critical Security Controls | v8.1 | — | Planned |
| `cis-benchmarks.csv` | CIS Benchmarks | per product — alignment only | — | Planned |

A mapping file is created **when the controls it references exist**. A file written before
its internal controls were authored would contain rows pointing at nothing, which the
validator rejects. The nine active mapping files (**808 traceability rows total**,
covering **518 of 2,165 controls — 24%**) are a representative baseline drawn from
across the twenty authored security domains (`01`–`20`), not an exhaustive mapping
of every control in those domains. They include
all 24 OWASP MASVS v2.1.0 controls and all 10 OWASP LLM Top 10 (2025) risks; CIS safeguard
identifier tables await member-gated verification.

### How the external identifiers were verified

Each mapping file is written only after every external identifier in it has been checked
against the authoritative publication of that standard, not against a remembered list:

| Standard | Authoritative source used |
|---|---|
| OWASP ASVS 5.0.0 | The machine-readable requirement export vendored unmodified in `docs/references/vendor/`, whose identifiers the validator also checks on every build. |
| NIST SP 800-53 Rev. 5 | The control catalogue published by NIST in the `usnistgov/oscal-content` repository, which supplies the 324 base control identifiers and their statements. |
| NIST CSF 2.0 | *NIST Cybersecurity Framework (CSF) 2.0*, NIST CSWP 29, the core publication itself, from which all 106 subcategory identifiers were extracted. |

The CIS files are deferred until an authoritative list of CIS Controls v8.1 identifiers and
safeguard names is available for verification. The repository's licence position permits the
**identifier and name only** of a CIS control or safeguard, and requires that no description
or guidance be reproduced, so a mapping row cannot be written from a remembered identifier.

## Schema

All mapping files share one schema, specified in full in
`templates/mapping-specification.md` and
seeded by `templates/mapping-template.csv`:

```text
internal_control_id,external_standard,external_control_id,external_version,relationship,notes
```

| Column | Purpose |
|---|---|
| `internal_control_id` | The internal control, e.g. `WEB-AUTH-001`. Must exist in the control registry. |
| `external_standard` | The standard name, exactly as recorded in the source registry. |
| `external_control_id` | The external identifier exactly as published. |
| `external_version` | The version of the external standard the identifier belongs to. |
| `relationship` | `Direct`, `Partial` or `Related`. |
| `notes` | Mandatory for `Partial` and `Related`: what the scope difference is. |

## Relationship semantics

| Value | Use it when | `notes` |
|---|---|---|
| `Direct` | The external requirement and the internal control address the same security requirement. | Optional, but state any narrowing. |
| `Partial` | One covers part of the other. | **Required.** State which part and which direction. |
| `Related` | Same topic, different or non-overlapping obligations. | **Required.** State what differs. |

The distinction is not cosmetic. A control that covers only the password half of a
multi-factor authentication requirement is `Partial`, and the note has to say so. A control
that addresses the same weakness through a different mechanism is `Related`, and the note
has to explain the difference. Writing `Direct` for both would overstate coverage and
mislead an organisation relying on the mapping for assurance.

## Mechanical verification

The validator checks every mapping file:

- The header matches the schema exactly.
- Every `internal_control_id` exists in the append-only control registry.
- Every `external_standard` is a known standard name from the source registry.
- `external_version` is present, because identifiers are not stable across versions.
- `relationship` is one of the three permitted values.
- `notes` is present for `Partial` and `Related` rows.
- For the ASVS mapping specifically, every `external_control_id` exists in the vendored
  ASVS 5.0.0 requirement list — so an invented ASVS requirement identifier fails the build.
- No duplicate `(internal_control_id, external_standard, external_control_id)` mapping row within the same file.

## CIS material

The CIS mapping files follow the same schema with two additional constraints, arising from
the licensing position recorded in
`THIRD_PARTY_NOTICES.md`:

- `external_control_id` records the **identifier and name only**.
- No CIS description, safeguard text, assessment procedure or implementation guidance is
  reproduced in the mapping file or in any note.
- Notes state **alignment**, using the wording:
  `Alignment only — CIS control description is member-gated and is not reproduced here.`

## Related documents

- [`../references/source-registry.csv`](../references/source-registry.csv) — the standard
  names, versions and licences the mappings reference.
- [`../references/control-registry.csv`](../references/control-registry.csv) — the internal
  controls the mappings reference.
- `templates/mapping-specification.md` — the
  full column specification.
