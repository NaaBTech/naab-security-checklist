---
title: Reference Registry
---

# Reference Registry

**Status:** Active — the source registry tracks 255 authoritative sources; the control registry tracks
2,165 Draft identifiers across all 20 domains (01–20; 0 Reserved identifiers remain).

## Contents

| Artefact | Purpose |
|---|---|
| [`source-registry.csv`](source-registry.csv) | Machine-readable registry of every authoritative source: current version, publication date, verification date, lifecycle status, canonical URL and licence. |
| [`source-registry.md`](source-registry.md) | Human-readable companion to the CSV, grouped by publisher. |
| [`control-registry.csv`](control-registry.csv) | The append-only ledger of control identifiers. |
| [`vendor/`](vendor/README.md) | The vendored OWASP ASVS 5.0.0 requirement export and its attribution. |

## Source registry

Every source used as the basis for a control is recorded before it is cited. The registry
answers, for each source:

| Question | Column |
|---|---|
| What exactly is this? | `name` |
| Which version is current? | `current_version` |
| When was it published? | `publication_date` |
| When did we last verify it against the publisher? | `verification_date` |
| Is it still current? | `status` |
| Where is the authoritative copy? | `canonical_url` |
| What licence applies? | `license` |
| What should a reader know about it? | `notes` |

### Lifecycle status

| Status | Meaning |
|---|---|
| `stable` | The current published version. Safe to cite as normative. |
| `draft` | A draft or initial public draft. Cite with the draft status stated. |
| `archived` | Superseded but retained by the publisher. Do not cite as current. |
| `deprecated` | Explicitly deprecated by the publisher. Cite only to explain history. |
| `obsolete` | Obsoleted by a successor. Historical reference only. |
| `under-review` | Currently under revision by the publisher. Cite, but state the status. |

A source that is `deprecated`, `obsolete` or `under-review` may still be cited —
NIST SP 800-52 Rev. 2 (`under-review`) is cited in this repository — but the control's
reference line states the status. (The CIS Benchmarks are registered `stable`; their
constraint is member-gating, not lifecycle status.) Citing a superseded source as
though it were current is a finding.

### Adding or updating a source

1. Fetch the source from the publisher. Not from a mirror, a summary or a search result.
2. Confirm the current version and its publication date.
3. Confirm the licence. **Do not assume that all resources from the same organisation
   carry the same licence** — each OWASP project was verified individually (in the
   event, every registered OWASP project verified to CC BY-SA 4.0, subject to the
   Top 10 website-footer discrepancy recorded in `THIRD_PARTY_NOTICES.md`).
4. Record the verification date. This is what makes drift detectable.
5. Add the row to `source-registry.csv` and the matching entry to `source-registry.md`.

## Control registry

The control registry is the project's ledger of identifiers. It is **append-only**.

| Rule | Reason |
|---|---|
| An identifier is never reused. | A reused identifier silently changes the meaning of every mapping, profile and assessment record that references it. |
| A renamed control keeps its identifier. | The requirement did not change; only its wording did. |
| A materially different requirement gets a new identifier. | The old identifier still describes the old requirement. |
| A withdrawn control is marked `Retired` and records its successor. | History stays auditable, and readers of an old assessment can follow the trail. |

### Registry statuses

| Registry state | Meaning |
|---|---|
| `Published` | The control has passed independent technical review and is released. |
| `Draft` | The control is written and validated in a checklist at `Authoring Complete` or `Authoring In Progress`, awaiting independent technical review. |
| `Reserved` | The identifier is reserved — typically for a planned control or for an identifier cited in documentation — but no control is defined yet. |
| `Retired` | The control has been withdrawn. The identifier is permanently unavailable. |

The validator enforces the registry against the documents: a control defined in a document
but missing from the registry is an error, and a registry row marked `Published` with no
defining document is an error.

### Updating the registry

```text
py -3 scripts/build-registry.py --check     # verify consistency
py -3 scripts/build-registry.py --update    # append newly defined controls
```

`--update` appends newly defined controls and never removes a row; its one in-place
change is promoting a `Reserved` row to its defined state when the reserved control
is authored. Retiring a control is a manual edit that changes the `status` to
`Retired` and records the `successor_id`.

## Vendored artefact

The one third-party file redistributed in this repository is the **OWASP ASVS 5.0.0
machine-readable requirement export**, vendored so that every ASVS citation in the
repository can be verified offline and deterministically.

Its licence, attribution, redistribution terms and the update procedure are documented in
[`vendor/README.md`](vendor/README.md).

## Related documents

- [`../00-overview/index.md`](../00-overview/index.md) — how the registry is used
  from a checklist.
- `THIRD_PARTY_NOTICES.md` — the full third-party
  attribution record.
