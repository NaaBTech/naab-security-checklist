# ADR-003: Licensing Strategy

## Status

Accepted

## Context

The repository contains both documentation and code, with different licensing
needs.

## Decision

Split licensing: CC BY-SA 4.0 for project-authored documentation, Apache 2.0 for
original scripts and tooling. Third-party materials (including vendored ASVS data)
retain their original licenses.

## Consequences

- Documentation can be freely shared and adapted with attribution.
- Scripts can be used in proprietary projects.
- Third-party attribution is preserved.
- The repository does not present a single uniform license.
