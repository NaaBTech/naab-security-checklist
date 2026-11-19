# ADR-004: ASVS Mapping Strategy

## Status

Accepted

## Context

Web application security requirements need to be traceable to an authoritative
standard.

## Decision

OWASP ASVS 5.0.0 is the primary mapping source for web application security.
Every ASVS citation must name a real requirement ID verified against the vendored
requirement list. Mappings use Direct, Partial, or Related relationships, with
notes explaining Partial and Related mappings.

## Consequences

- Requirements are traceable to a recognised standard.
- Partial and Related mappings are explicitly justified.
- The vendored ASVS CSV must be kept in sync with the cited version.
