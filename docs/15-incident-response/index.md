# 15 · Incident Response

**Status:** Planned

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

| Checklist | Checklist ID | Status |
|---|---|---|
| Incident Response Planning | `IR-PLANNING` | Planned |
| Incident Detection | `IR-DETECTION` | Planned |
| Incident Classification | `IR-CLASSIFICATION` | Planned |
| Incident Triage | `IR-TRIAGE` | Planned |
| Incident Containment | `IR-CONTAINMENT` | Planned |
| Incident Eradication | `IR-ERADICATION` | Planned |
| Incident Recovery | `IR-RECOVERY` | Planned |
| Digital Forensics | `IR-FORENSICS` | Planned |
| Evidence Preservation | `IR-EVIDENCE` | Planned |
| Incident Communication | `IR-COMMUNICATION` | Planned |
| Post-Incident Review | `IR-PIR` | Planned |
| Lessons Learned | `IR-LESSONS` | Planned |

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
