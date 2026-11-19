# ADR-005: Reference Registry Design

## Status

Accepted

## Context

Checklists cite external standards and sources. These citations must be verifiable
and consistent.

## Decision

All cited URLs are registered in `docs/references/source-registry.csv` with
source ID, name, version, publication date, verification date, status, canonical
URL, license, and notes. The validator checks that every URL in a document is
registered.

## Consequences

- Citations are traceable and verifiable.
- Unregistered URLs are flagged by validation.
- The registry must be updated when new sources are cited.
