# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this
project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Version numbering applies to the **content release** of the knowledge base. The tooling under
`scripts/` follows the same repository version.

## [Unreleased]

### Added

- Nothing yet.

## [0.1.0] — 2026-11-12

Initial release. Establishes the repository foundation and the documentation architecture.

### Added

- **Documentation architecture** — 20 security domain directories, each with an index page
  describing scope, planned checklist topics, relevant authoritative standards, development
  status, and links to published checklists.
- **Overview domain** (`docs/00-overview/`) — project scope, the four-axis assessment model,
  control identifier scheme, authoring standards, roadmap, and the Phase 0 architecture report.
- **Templates** (`templates/`) — checklist skeleton, single-control template, assessment report
  template, risk acceptance memo template, and the standards-mapping column specification.
- **Reference management** (`docs/references/`) — a seeded source registry recording the current
  version, publication date, verification date, status and licence of every authoritative source
  used as a basis for the checklists, plus an append-only control identifier registry.
- **Vendored authoritative artefact** — the OWASP ASVS 5.0.0 machine-readable requirement
  export, distributed unmodified under its upstream CC BY-SA 4.0 licence, so that every
  ASVS citation in this repository can be verified mechanically and offline.
- **Validation tooling** (`scripts/`, Apache-2.0) — a strict repository validator covering
  control identifier uniqueness and format, checklist structure, required control fields,
  enumeration validation, internal link resolution, control reference resolution, ASVS
  citation authenticity, source registry coverage, filename conventions and orphaned
  documents; plus a standalone link checker, a registry builder and a documentation
  navigation consistency checker.
- **Automated tests** (`tests/`, Apache-2.0) — unit and fixture-driven tests for the
  validator, the link checker and the registry builder.
- **Continuous integration** — GitHub Actions workflows for strict validation, Markdown
  linting, scheduled external link checking, documentation site build and deploy, and
  CodeQL analysis of the Python tooling. Third-party actions are pinned to commit SHAs and
  workflows run with minimal permissions.
- **Documentation website** — MkDocs with the Material for MkDocs theme, client-side search,
  syntax highlighting, and a reserved locale directory so that future translations
  (including Persian) do not require restructuring the English content tree.
- **Governance documents** — root `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`,
  `SECURITY.md` and this changelog.
- **Licensing** — a split licensing model: project-authored documentation under CC BY-SA 4.0,
  original tooling under Apache-2.0, and third-party material retaining its original licence.
  Full licence texts in `LICENSES/`, attribution and redistribution terms in
  `THIRD_PARTY_NOTICES.md`, and per-component scope in `LICENSE` and `NOTICE`.

### Notes

- No security checklist content is published in this release. All 20 domain indexes record an
  honest development status; none is presented as complete.
- Control identifier registry is established and holds 18 reserved identifiers for the
  examples used in the documentation. Identifiers are append-only and are never reused once
  published.
- `profiles/`, `mappings/` and `references/` live under `docs/` so that the documentation site
  can navigate them; `templates/` stays at the repository root because MkDocs reserves the
  name `docs/templates/` for theme template overrides. No document is duplicated anywhere.

<!-- Release links are intentionally omitted: no canonical repository URL exists yet.
     Add them here once the remote repository is published. -->

[Unreleased]: ./CHANGELOG.md#unreleased
[0.1.0]: ./CHANGELOG.md#010--2026-11-12
