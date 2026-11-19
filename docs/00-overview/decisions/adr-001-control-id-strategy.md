# ADR-001: Control ID Strategy

## Status

Accepted

## Context

The repository needs a stable, unique identifier for every security control that
can be referenced across documents, mappings, and assessments.

## Decision

Control IDs follow the format `<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>` (e.g.,
`WEB-AUTH-001`). The registry is append-only: IDs are never reused, renamed, or
deleted. Retired controls are marked as Retired, not removed.

## Consequences

- Every control has a permanent, traceable identifier.
- References in mappings and assessments remain valid over time.
- The registry grows monotonically.
