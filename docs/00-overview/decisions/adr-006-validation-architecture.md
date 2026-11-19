# ADR-006: Validation Architecture

## Status

Accepted

## Context

The repository needs automated quality gates to ensure consistency and
correctness.

## Decision

Multiple validation tools: `validate-checklists.py --strict` (structure, fields,
ASVS citations, registry consistency, links, navigation), pytest (unit tests),
markdownlint-cli2 (Markdown style), `mkdocs build --strict` (documentation build),
and `check-links.py` (internal and external links). All must pass before any
change is committed.

## Consequences

- Quality is enforced automatically.
- Validation rules are not weakened to force success.
- New validation checks can be added as needed.
