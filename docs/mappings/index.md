# Standards Mappings

**Status:** Planned — no mapping content is published yet.

## What a mapping is

A mapping records the relationship between an **internal control** in this repository and an
**external requirement** in a recognised standard. It exists so that an assessor working
against a control catalogue can find the internal control that satisfies a given external
requirement, and so that an organisation can show which standards its controls address.

A mapping is a **traceability record**. It is not a certification, not an audit result, and
not a claim of equivalence.

## Planned mapping files

| File | External standard | Version |
|---|---|---|
| `owasp-asvs.csv` | OWASP Application Security Verification Standard | v5.0.0 |
| `owasp-top10.csv` | OWASP Top 10 | 2025 |
| `owasp-api-top10.csv` | OWASP API Security Top 10 | 2023 |
| `owasp-wstg.csv` | OWASP Web Security Testing Guide | v4.2 |
| `owasp-masvs.csv` | OWASP Mobile Application Security Verification Standard | v2.1.0 |
| `nist-csf.csv` | NIST Cybersecurity Framework | 2.0 |
| `nist-sp-800-53.csv` | NIST SP 800-53 | Rev. 5, Release 5.2.0 |
| `nist-ssdf.csv` | NIST SP 800-218 Secure Software Development Framework | 1.1 |
| `cis-controls.csv` | CIS Critical Security Controls | v8.1 |
| `cis-benchmarks.csv` | CIS Benchmarks | per product — alignment only |

The files are created in **Phase 4**, when the controls they reference exist. Creating them
earlier would produce files full of rows that point at nothing.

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
- No duplicate row for the same internal control and standard.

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
