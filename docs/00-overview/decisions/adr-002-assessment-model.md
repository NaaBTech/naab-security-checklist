# ADR-002: Assessment Model

## Status

Accepted

## Context

Checklists need a consistent way to record assessment results.

## Decision

Four axes: Priority (Required/Recommended/Advanced), Status
(PASS/FAIL/PARTIAL/NOT-TESTED/N/A), Verification Type (Manual/Automated), and
Review State (Authoring In Progress/Authoring Complete/Technical Review/Published).
Status and Review State are distinct: a checklist's release state (Status) is
separate from a control's lifecycle state (Review State).

## Consequences

- Assessments are reproducible and comparable.
- Automated validation does not promote checklists to Published.
- Independent technical review is required before publication.
