# ADR-007: Checklist Publication Lifecycle

## Status

Accepted

## Context

Checklists must go through a review process before publication.

## Decision

Checklist release `Status` (`Draft` → `Review` → `Published` → `Retired`) is paired
with `Review State` (`Authoring In Progress` → `Authoring Complete` → `Technical Review`
→ `Published`). Passing automated validation does not promote a checklist. Independent
technical review is required before publication. All current checklists are at `Status: Draft`
and `Review State: Authoring Complete`.

## Consequences

- No checklist is presented as approved without review.
- The distinction between automated validation and human review is clear.
- Publication requires explicit action.
