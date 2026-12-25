---
title: 01 Governance, Risk and Compliance
---

# 01 · Governance, Risk & Compliance

**Status:** Draft

*Draft / Authoring Complete — 12 checklists, 72 verifiable controls (awaiting independent technical
review). Last updated: 2026-12-25.*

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

| Checklist | Checklist ID | Controls | Status |
|---|---|---:|---|
| [Security Governance](security-governance.md) | `GRC-GOV` | 6 | Draft / Authoring Complete |
| [Security Policies and Procedures](security-policies-and-procedures.md) | `GRC-POL` | 6 | Draft / Authoring Complete |
| [Security Risk Assessment](security-risk-assessment.md) | `GRC-RISK` | 6 | Draft / Authoring Complete |
| [Asset Inventory and Classification](asset-inventory-and-classification.md) | `GRC-ASSET` | 6 | Draft / Authoring Complete |
| [Security Awareness and Training](security-awareness-and-training.md) | `GRC-AWARE` | 6 | Draft / Authoring Complete |
| [Third-Party and Vendor Security](third-party-and-vendor-security.md) | `GRC-TP` | 6 | Draft / Authoring Complete |
| [Vulnerability Management](vulnerability-management.md) | `GRC-VULN` | 6 | Draft / Authoring Complete |
| [Security Compliance and Auditing](security-compliance-and-auditing.md) | `GRC-COMP` | 6 | Draft / Authoring Complete |
| [Business Continuity Management](business-continuity-management.md) | `GRC-BCM` | 6 | Draft / Authoring Complete |
| [Security Roles and Responsibilities](security-roles-and-responsibilities.md) | `GRC-ROLE` | 6 | Draft / Authoring Complete |
| [Security Program Management](security-program-management.md) | `GRC-PGM` | 6 | Draft / Authoring Complete |
| [Risk Treatment and Acceptance](risk-treatment-and-acceptance.md) | `GRC-TREAT` | 6 | Draft / Authoring Complete |

### Summary & Quick Navigation

- **Totals:** 12 checklists · 72 controls (`Required`: 59 · `Recommended`: 13 · `Advanced`: 0)
- **Verification types:** `Manual`: 50 · `Automated`: 16 · `Hybrid`: 6
- **Standards mapping:** Representative Domain 01 rows in [`../mappings/nist-csf.csv`](../mappings/nist-csf.csv)
  (`GV.*`, `ID.AM-*`, `ID.RA-01`, `PR.AT-01`) and [`../mappings/nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv)
  (`PM-*`, `PL-1`, `RA-*`, `AT-*`, `SR-6`, `CA-*`, `CP-4`, `AC-5`).
- **Quick start:** Start with `GRC-GOV` / `GRC-ROLE` / `GRC-POL` for leadership mandate and policy,
  `GRC-RISK` / `GRC-TREAT` / `GRC-ASSET` for prioritization foundations, `GRC-AWARE` / `GRC-TP` /
  `GRC-VULN` for ongoing risk execution, and `GRC-COMP` / `GRC-BCM` / `GRC-PGM` for assurance and
  continuity.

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
