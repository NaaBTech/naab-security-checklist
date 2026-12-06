# ADR-002: Assessment Model

## Status

Accepted

## Context

Checklists need a consistent way to record assessment results.

## Decision

Four-axis assessment model: Priority (`Required` / `Recommended` / `Advanced`),
Risk (free text), Applicability (free text), and Assessment Status (`PASS` / `FAIL` /
`PARTIAL` / `NOT-TESTED` / `N/A`), alongside Verification Type (`Manual` / `Automated` /
`Hybrid`). Checklist document release `Status` (`Draft` / `Review` / `Published` /
`Retired`) and `Review State` (`Authoring In Progress` / `Authoring Complete` /
`Technical Review` / `Published`) are kept distinct from assessment outcomes and from
per-control registry status (`Reserved` / `Draft` / `Published` / `Retired`).

## Consequences

- Assessments are reproducible and comparable.
- Automated validation does not promote checklists to Published.
- Independent technical review is required before publication.
