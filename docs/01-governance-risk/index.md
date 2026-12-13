---
title: 01 Governance, Risk and Compliance
---

# 01 · Governance, Risk & Compliance

**Status:** Planned

## Scope

This domain covers the organisational foundations that make every other security domain
enforceable: the policy framework, the risk methodology that decides what to prioritise, the
asset inventory that gives the inventory of what is actually being protected, the third-party
assurance that extends trust beyond the organisation's boundary, and the compliance and audit
activity that proves the controls are operating.

It deliberately does **not** contain technical configuration. A firewall rule belongs in
[02 · Network Security](../02-network-security/index.md); a password hashing parameter belongs
in [10 · Identity & Access Management](../10-identity-access-security/index.md). This domain
governs *whether and how* those controls are managed, not what they contain.

Governance content addresses two distinct audiences. Control requirements are written so that
an IT or security operator can verify them. Risk-treatment content is written for a business
owner who must make and fund a decision. Both are needed, and they are kept separate.

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Security Governance | `GRC-GOV` | Planned |
| Security Policies and Procedures | `GRC-POL` | Planned |
| Security Risk Assessment | `GRC-RISK` | Planned |
| Asset Inventory and Classification | `GRC-ASSET` | Planned |
| Security Awareness and Training | `GRC-AWARE` | Planned |
| Third-Party and Vendor Security | `GRC-TP` | Planned |
| Vulnerability Management | `GRC-VULN` | Planned |
| Security Compliance and Auditing | `GRC-COMP` | Planned |
| Business Continuity Management | `GRC-BCM` | Planned |
| Security Roles and Responsibilities | `GRC-ROLE` | Planned |
| Security Program Management | `GRC-PGM` | Planned |
| Risk Treatment and Acceptance | `GRC-TREAT` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST Cybersecurity Framework (CSF) | 2.0 | Govern, Identify, Protect, Detect, Respond, Recover — the organising function model used across this domain. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | Program management, assessment and authorisation, supply chain risk management control families. |
| NIST SP 800-218 (SSDF) | 1.1 | Software supply chain governance practices, referenced by the third-party and vulnerability management checklists. |
| NIST SP 800-161 | Rev. 1 | Cybersecurity supply chain risk management practices for the third-party checklist. |
| CIS Controls | v8.1 | Identification and asset management, risk assessment, audit and log management, third-party risk management safeguards. |
| OWASP Application Security Verification Standard | v5.0.0 | V13 Configuration and V15 Secure Coding and Architecture requirements referenced where programme governance touches application security. |

## Development Notes

- **Risk methodology first.** The risk assessment and risk treatment checklists are the
  dependency for the prioritisation logic used by
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md) and
  [15 · Incident Response](../15-incident-response/index.md).
- **Third-party content handling.** CIS Controls and CIS Benchmarks are member-gated. This
  domain references their identifiers and names only; it never reproduces their text or
  creates derivative content from it. See
  `THIRD_PARTY_NOTICES.md` at the repository root.
- **Policy documents are organisational artefacts.** Controls in this domain verify the
  *existence, approval, distribution and enforcement* of a policy, rather than prescribing
  the policy text itself.

## Related Domains

- [10 · Identity & Access Management](../10-identity-access-security/index.md) — access
  review and separation-of-duties requirements depend on the governance model defined here.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — audit trail
  requirements are specified here and implemented there.
- [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md) —
  business continuity planning overlaps with the continuity management checklist.
