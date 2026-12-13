# Pull Request

## What changed

<!-- Describe the change in one or two sentences. -->

## Why the change is needed

<!--
State the problem this change solves. Link the issue it addresses, or explain why
no issue is needed. If this corrects an existing control, quote the incorrect
wording and explain the consequence a reader would have faced.
-->

## Which official sources support it

<!--
List every external source this change relies on, with the version and the exact
section or requirement identifier. If the change is based on the project's own
engineering judgement rather than a standard, say so explicitly and explain the
basis.

Do not cite a source you have not opened. The version is mandatory: identifiers
are not stable across versions.
-->

| Source | Version | Section or requirement identifier | URL |
|---|---|---|---|
| | | | |

## Affected checklist IDs

<!--
List every internal control identifier affected by this change, and state what
happens to each.

  - Added:     NEW-ID-001
  - Amended:   EXISTING-ID-002
  - Retired:   OLD-ID-003  (successor: NEW-ID-004)

Renaming a control keeps its identifier. A materially different requirement
receives a new identifier. An identifier is never reused.
-->

| Control ID | Change | Notes |
|---|---|---|
| | | |

## Validation

<!--
Every command below must pass. Tick each one only after running it locally.
The full gate list is in AGENTS.md / CONTRIBUTING.md (including
build-registry --check, build-nav --check, check-workflows.py,
check-links.py and check-markdown.py).
-->

- [ ] `py -3 scripts/validate-checklists.py --strict` exits 0
- [ ] `py -3 -m pytest tests -q` passes
- [ ] `py -3 -m mkdocs build --strict` succeeds
      *(use `python3` in place of `py -3` on Linux, macOS and CI)*
- [ ] Every internal link resolves
- [ ] Every ASVS citation was verified against the vendored 5.0.0 requirement list
- [ ] No duplicate control identifiers were introduced

## Third-party material

- [ ] This change contains **no** text copied from a third-party source
- [ ] This change contains **no** CIS Controls or CIS Benchmark content
      (identifiers and names only)
- [ ] Any new external URL is registered in `references/source-registry.csv`
      with its version, verification date, status and licence
- [ ] Any new vendored file has its licence and attribution recorded in
      `THIRD_PARTY_NOTICES.md` and `references/vendor/`

## Licensing

- [ ] My contribution is licensed under **CC BY-SA 4.0** (documentation content)
- [ ] Or my contribution is licensed under **Apache-2.0** (tooling under `scripts/` or `tests/`)
- [ ] I have the right to license this contribution and have identified any
      third-party material in it

## Safety

- [ ] Any verification procedure I added is classified as passive, active or
      disruptive
- [ ] Any active or disruptive procedure states the authorisation requirement
- [ ] Any remediation that could lock an administrator out states the order of
      operations and the rollback path
- [ ] No real credential, token, key or internal hostname appears in the change

## Warnings

<!--
If the strict validator reports a warning you cannot fix, quote it here and
explain why it is acceptable. An unexplained warning fails CI.
-->

<!-- None -->

## Review checklist for the author

- [ ] I opened or referenced an issue before starting (except for trivial fixes)
- [ ] The change is scoped to the issue
- [ ] I did not duplicate a requirement that already exists elsewhere in the
      repository — profiles and mappings reference control identifiers instead
- [ ] I read `docs/00-overview/contributing-checklist.md`
