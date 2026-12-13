# Licences

Complete, unmodified licence texts for every licence used by this repository.

| File | Licence | Applies to |
|---|---|---|
| [`CC-BY-SA-4.0.txt`](CC-BY-SA-4.0.txt) | Creative Commons Attribution-ShareAlike 4.0 International | Project-authored documentation, checklists, profiles, mappings and templates; the vendored OWASP ASVS requirement export |
| [`Apache-2.0.txt`](Apache-2.0.txt) | Apache License, Version 2.0 | Original Python scripts, validators and tooling under `scripts/` and `tests/`; project configuration and CI artefacts (`.github/`, `mkdocs.yml`, `requirements-dev.txt`, `pytest.ini`, listed dotfiles) |

## Notes

- These files are byte-for-byte copies of the licence texts published by the relevant
  organisations. **Do not edit them.** To change the licence of a component, add a new file
  here and update `LICENSE` and `THIRD_PARTY_NOTICES.md`.
- The Apache License 2.0 includes an `APPENDIX` section with placeholders
  (`[yyyy] [name of copyright owner]`) because it is the unapplied template published by
  the Apache Software Foundation. The licence grants themselves are unaffected by the
  placeholders; the actual copyright line for this project ("Copyright the NaaB Security
  Checklist Maintainers") is stated in [`../NOTICE`](../NOTICE). Source headers carry the
  SPDX identifier and licence name, from which the holder line in `NOTICE` applies.

## Third-party licences

No third-party licence text is stored in this directory. The only redistributed third-party
artefact is the OWASP ASVS 5.0.0 requirement export, which is distributed under the upstream
**CC BY-SA 4.0** terms whose full text is already present here as `CC-BY-SA-4.0.txt`. See
[`../docs/references/vendor/README.md`](../docs/references/vendor/README.md) for its attribution and
redistribution terms.

---

*Last reviewed: 2026-11-12.*
