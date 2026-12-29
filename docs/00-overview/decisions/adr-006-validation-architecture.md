# ADR-006: Validation Architecture

## Status

Accepted

## Context

The repository needs automated quality gates to ensure consistency and
correctness.

## Decision

Eight validation gates, all of which must pass before any change is committed:
`validate-checklists.py --strict` (structure, fields, ASVS citations, registry
consistency, links, navigation), pytest (unit tests), `mkdocs build --strict`
(documentation build), `check-markdown.py` (markdownlint-cli2, Markdown style),
`check-links.py` (internal and external links), `build-registry.py --check`
(registry consistency), `build-nav.py --check` (navigation consistency), and
`check-workflows.py` (workflow validation).

## Consequences

- Quality is enforced automatically.
- Validation rules are not weakened to force success.
- New validation checks can be added as needed.
