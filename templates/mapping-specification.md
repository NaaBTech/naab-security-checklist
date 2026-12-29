# Standards Mapping — Column Specification

Each standards mapping lives in its own file under `docs/mappings/`, named after the
external standard in lowercase with hyphens. The nine files present today are
(808 rows in total):

```text
docs/mappings/owasp-asvs.csv       (118 rows)
docs/mappings/owasp-top10.csv      (63 rows)
docs/mappings/owasp-api-top10.csv  (43 rows)
docs/mappings/owasp-wstg.csv       (28 rows)
docs/mappings/owasp-masvs.csv      (43 rows)
docs/mappings/owasp-llm-top10.csv  (37 rows)
docs/mappings/nist-csf.csv         (198 rows)
docs/mappings/nist-sp-800-53.csv   (247 rows)
docs/mappings/nist-ssdf.csv        (31 rows)
```

Planned (not yet present — do not cite them as existing files):
`docs/mappings/cis-controls.csv` and `docs/mappings/cis-benchmarks.csv`
(awaiting CIS safeguard verification).

Every file uses the same header row, defined in `templates/mapping-template.csv`:

```text
internal_control_id,external_standard,external_control_id,external_version,relationship,notes
```

---

## Column definitions

| Column | Required | Definition |
|---|---|---|
| `internal_control_id` | Yes | The internal control identifier, e.g. `WEB-AUTH-001`. Must exist in `docs/references/control-registry.csv`. The validator rejects rows whose internal control is unknown. |
| `external_standard` | Yes | Name of the external standard, matching the `name` value in `docs/references/source-registry.csv` for the corresponding `source_id`. |
| `external_control_id` | Yes | The external identifier exactly as published — e.g. `V6.2.1` for ASVS, `AC-2(1)` for NIST SP 800-53, `API1:2023` for the OWASP API Top 10. For ASVS the identifier is checked mechanically against the vendored 5.0.0 requirement list. |
| `external_version` | Yes | The version of the external standard that the identifier belongs to, e.g. `5.0.0`, `Rev. 5 Release 5.2.0`, `2023`, `v4.2`. Identifiers are not stable across versions, so this column is mandatory. |
| `relationship` | Yes | One of `Direct`, `Partial`, `Related` — see below. |
| `notes` | Conditional | Mandatory for `Partial` and `Related`. For `Direct`, optional. Free text, no commas unless the field is quoted. |

## Relationship types

| Value | Meaning | `notes` requirement |
|---|---|---|
| `Direct` | The external requirement and the internal control address the **same** security requirement. A reader who satisfies the external requirement satisfies the internal control for the same reason. | Optional, but any narrowing must be stated. |
| `Partial` | The internal control **covers part of** the external requirement, or the external requirement **covers part of** the internal control. | **Mandatory.** State which part and which direction. |
| `Related` | The internal control and the external requirement address the **same topic** but impose **different or non-overlapping obligations**. | **Mandatory.** State what differs. |

### Rules that must not be broken

- **Never claim equivalence.** `Direct` means the requirements address the same security
  outcome — it does not mean the wording, scope or verification method match. Where they
  differ materially, use `Partial` and say so.
- **`Direct` requires reading the external requirement.** Do not infer a relationship from a
  control name.
- **Scope differences must be recorded.** A control that covers only part of a broader
  external requirement is `Partial`, even when it is the project's only implementation of
  that area.
- **One control may map to many external requirements, and vice versa.** Both directions are
  expected and are not a duplicate.
- **Do not map to a standard the control does not use.** A mapping row is a traceable
  relationship, not a wish list.

## CIS material

`docs/mappings/cis-controls.csv` and `docs/mappings/cis-benchmarks.csv` follow the same column
structure, with additional constraints from the licensing position recorded in
`THIRD_PARTY_NOTICES.md`:

- `external_control_id` records the **identifier and name only**.
- No CIS description, safeguard text, assessment procedure or implementation guidance is
  reproduced in the mapping file or in any note.
- `external_version` records the verified CIS Controls version (for example `v8.1`) or, for
  benchmarks, the benchmark name; the verification date is recorded in the source
  registry (`docs/references/source-registry.csv`), not in each row.
- Notes state **alignment**, not requirement. The wording used is:
  `Alignment only — CIS control description is member-gated and is not reproduced here.`

## CSV formatting

- UTF-8 encoding, no byte-order mark.
- Header row present in every file, exactly as specified above.
- One row per relationship. A control with no mapping to a standard simply has no row.
- Fields containing commas, quotes or newlines are quoted using RFC 4180 rules.
- No row ordering is enforced: rows are grouped by authoring batch and are not
  guaranteed sorted by `internal_control_id` or `external_standard`. Do not rely on
  row order; sort on read if order matters.

## Validation

`scripts/validate-checklists.py` performs the following checks on every mapping file:

| Check | Severity |
|---|---|
| Header row matches the specification exactly | error |
| Every `internal_control_id` exists in the control registry | error |
| `external_standard` is a known standard name from the source registry | error |
| `external_version` is non-empty | error |
| `relationship` is one of `Direct`, `Partial`, `Related` | error |
| `notes` is non-empty for `Partial` and `Related` | error |
| For ASVS only: `external_control_id` exists in the vendored 5.0.0 requirement list | error |
| `(internal_control_id, external_standard, external_control_id)` is not duplicated within the same file | error |

Run the checks with:

```text
py -3 scripts/validate-checklists.py --strict
```

On Linux, macOS and GitHub Actions use `python3 scripts/validate-checklists.py --strict`.
