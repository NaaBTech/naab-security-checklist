---
title: 15 Incident Response
---

# 15 · Incident Response

**Status:** Draft

## Scope

This domain covers the organisational and technical capability to detect, classify, contain,
eradicate and recover from a security incident, and to learn from it afterwards: incident
response planning, detection, classification, triage, containment, eradication, recovery,
digital forensics, evidence preservation, incident communication, post-incident review and
lessons learned.

It is written against **NIST SP 800-61 Rev. 3 (April 2025)**, which is a significant change
from the widely cited Rev. 2. Rev. 3 is titled *Incident Response Recommendations and
Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*. The
prescriptive four-phase lifecycle — Preparation; Detection and Analysis; Containment,
Eradication and Recovery; Post-Incident Activity — described in Rev. 2 **is no longer the
current model**. Rev. 3 reframes incident response as a set of recommendations integrated
with CSF 2.0 risk management, and the checklist domain index names are retained because they
remain the natural decomposition of the capability, but the control wording follows Rev. 3
rather than Rev. 2.

This domain does **not** cover the detection engineering that produces the initial signal;
see [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Incident Response Planning | `IR-PLANNING` | Draft | Authoring Complete | 6 | [View](incident-response-planning.md) |
| Incident Detection | `IR-DETECTION` | Draft | Authoring Complete | 6 | [View](incident-detection.md) |
| Incident Classification | `IR-CLASSIFICATION` | Draft | Authoring Complete | 6 | [View](incident-classification.md) |
| Incident Triage | `IR-TRIAGE` | Draft | Authoring Complete | 6 | [View](incident-triage.md) |
| Incident Containment | `IR-CONTAINMENT` | Draft | Authoring Complete | 6 | [View](incident-containment.md) |
| Incident Eradication | `IR-ERADICATION` | Draft | Authoring Complete | 6 | [View](incident-eradication.md) |
| Incident Recovery | `IR-RECOVERY` | Draft | Authoring Complete | 6 | [View](incident-recovery.md) |
| Digital Forensics | `IR-FORENSICS` | Draft | Authoring Complete | 6 | [View](digital-forensics.md) |
| Evidence Preservation | `IR-EVIDENCE` | Draft | Authoring Complete | 6 | [View](evidence-preservation.md) |
| Incident Communication | `IR-COMMUNICATION` | Draft | Authoring Complete | 6 | [View](incident-communication.md) |
| Post-Incident Review | `IR-PIR` | Draft | Authoring Complete | 6 | [View](post-incident-review.md) |
| Lessons Learned | `IR-LESSONS` | Draft | Authoring Complete | 6 | [View](lessons-learned.md) |
| **Total** | | | | **72** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 12 security documents · 72 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 45 · `Recommended`: 18 · `Advanced`: 9 |
| **Verification types** | `Automated`: 14 · `Hybrid`: 22 · `Manual`: 36 |
| **Related environment profiles** | [`security-operations-environment.md`](../profiles/security-operations-environment.md), [`cloud-environment.md`](../profiles/cloud-environment.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-61 Rev. 3 | Apr 2025 | Primary source. Incident response recommendations and considerations as a CSF 2.0 Community Profile. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | IR (Incident Response) family, including IR-4 Incident Handling, IR-6 Incident Reporting, IR-8 Incident Response Plan, IR-9 Information Exchange. |
| NIST SP 800-86 | 2006 | Guide to Integrating Forensic Techniques into Incident Response. |
| NIST SP 800-101 | Rev. 1 | Mobile Device Forensics. |
| NIST CSF 2.0 | — | The Detect, Respond and Recover functions that Rev. 3 is written against. |
| CIS Controls | v8.1 | Incident response management and data recovery safeguards. |
| OWASP ASVS | v5.0.0 | V16 Security Logging and Error Handling — the application-side detection surface. |

## Development Notes

- **Containment is not automatically the first action.** The triage checklist requires the
  responder to decide deliberately between containment and continued observation, and to
  record the reasoning. Preservation of volatile evidence before containment is treated as a
  decision point with an explicit cost trade-off, not a reflex.
- **Forensic readiness is verified before it is needed.** The digital forensics checklist
  covers acquisition capability, chain of custody, write-blocked acquisition and the
  preservation of volatile data — verified in a controlled exercise, not assumed to exist on
  the night of the incident.
- **Legal and notification constraints are surfaced.** Evidence handling checklists state that
  the collection, preservation and disclosure of evidence may be subject to legal and
  regulatory constraints, without restating any specific legal text.
- **Communication paths are tested.** The incident communication checklist requires
  evidence of a tested escalation path, alternate channel and contact list, because
  communication failure is a recurring cause of delayed containment.

## Related Domains

- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — detection
  engineering and the evidence substrate.
- [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md) —
  the recovery capability invoked during eradication and recovery.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — incident response
  programme management.
- [20 · Artificial Intelligence Security](../20-ai-security/index.md) — AI-specific
  incident scenarios.
