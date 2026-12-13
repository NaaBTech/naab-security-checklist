# ADR-008: MkDocs Material End-of-Life and Successor Evaluation

## Status

Proposed — trial evaluation completed 2026-12-10 (see below); the production
migration itself remains pending explicit maintainer approval.

## Context

The documentation site is built with MkDocs 1.6.1 and the Material theme
(`mkdocs-material==9.8.2`, pinned in `requirements-dev.txt`). Material for
MkDocs reaches end of life on 5 May 2027; its maintainers direct users to
Zensical, built by the same team, as the maintained successor
(<https://zensical.org/docs/compatibility/mkdocs/migration/>). The MkDocs
build itself emits this end-of-life warning on every build.

A migration is an architectural change: it touches `mkdocs.yml` (theme name,
the `material.extensions.emoji.*` markdown extensions, theme features),
`requirements-dev.txt`, and the `Documentation` workflow. It must not be
undertaken silently, and it must not be left until the pinned theme stops
receiving critical fixes.

## Decision

1. **Record now, migrate deliberately.** Stay on the pinned MkDocs + Material
   combination while it receives critical fixes, and complete the evaluation
   below well before May 2027.
2. **Evaluate Zensical against the current tree** with an experimental,
   non-deploying build job (or a local trial build) that checks, in order:
   configuration compatibility (`site_url`, `validation:`, `exclude_docs`,
   `not_in_nav`, `nav`), the emoji extension imports, search behaviour over
   ~300 documents, and strict-mode equivalence with `mkdocs build --strict`.
3. **Migrate only on evidence.** If the trial build is output-equivalent,
   replace the theme/toolchain in one change with its own validation run;
   otherwise record the findings here and consider pinning the last
   maintained Material release as an interim measure.
4. **No silent registry or navigation changes** are permitted as part of the
   migration: the generated navigation must remain identical.

## Trial evaluation (2026-12-10)

A non-deploying trial built a copy of the current tree (same `mkdocs.yml`,
same `docs/`) with Zensical 0.1.6:

- `zensical build` and `zensical build --strict` both exit 0 with
  "No issues found" — configuration compatibility (`site_url`,
  `validation:`, `exclude_docs`, `not_in_nav`, `nav`), the emoji extensions
  and strict-mode behaviour all carry over unchanged.
- Output parity: the same **279 HTML pages** as `mkdocs build --strict`,
  with spot-checked page content identical in substance (for example the
  Domain 02 TLS checklist renders its controls and references). Differences
  are confined to the asset pipeline (bundle hashes, a web-worker search
  implementation instead of the Lunr language files, and the theme's
  classic/modern stylesheet variants).
- No setting in the current `mkdocs.yml` needed modification for the trial,
  and the repository's own navigation checker (which reads `mkdocs.yml`)
  is unaffected because Zensical consumes the same file.

Remaining before a production switch: a visual/search sanity pass over the
trial output, pinning the exact Zensical release in `requirements-dev.txt`,
and updating the documented build commands (README, CONTRIBUTING, AGENTS,
workflows) in the same change. None of that was done here: per the project
rule that major architectural changes need approval, this ADR records the
evidence and leaves the switch as a single follow-up change.

## Consequences

- The end-of-life date is tracked as a decision with an owner and a trigger,
  rather than discovered when builds start failing.
- The site keeps building reproducibly on pinned versions in the meantime.
- The migration, when it happens, is a reviewable single change with a
  parity check instead of an emergency.
