---
title: 11 Data Protection and Privacy
---

# 11 · Data Protection & Privacy

**Status:** Planned

## Scope

This domain covers how data is understood, handled, protected, retained and disposed of:
classification, loss prevention, protection of sensitive data, personal data protection,
retention, secure disposal, masking, anonymisation and pseudonymisation, privacy by design
and privacy impact assessment.

The domain covers the *data* rather than the *system*. A control here states a property of
the data — that it is classified, minimised, masked at the point of presentation, retained
for a defined period and irreversibly destroyed at the end of that period — and identifies
where it must be enforced.

It does **not** cover the encryption mechanisms themselves, which are
[12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md), nor the
storage platforms, which are [06 · Database Security](../06-database-security/index.md) and
[07 · Cloud Security](../07-cloud-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Data Classification | `DPB-CLASS` | Planned |
| Data Loss Prevention | `DPB-DLP` | Planned |
| Sensitive Data Protection | `DPB-SENSITIVE` | Planned |
| Personal Data Protection | `DPB-PRIVACY` | Planned |
| Data Retention | `DPB-RETENTION` | Planned |
| Secure Data Disposal | `DPB-DISPOSAL` | Planned |
| Data Masking | `DPB-MASKING` | Planned |
| Data Anonymization and Pseudonymization | `DPB-ANON` | Planned |
| Privacy by Design | `DPB-DESIGN` | Planned |
| Privacy Impact Assessment | `DPB-PIA` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST Privacy Framework | 1.0 | Privacy risk assessment and the Govern, Identify, Control, Communicate, Protect-Person data functions. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | PII Processing and Transparency (PT) and Media Protection (MP) families. |
| NIST SP 800-88 | Rev. 2 (2025) | Guidelines for Media Sanitization — the basis for the secure disposal checklist. |
| NIST Privacy Engineering Program | — | Risk model for privacy-relevant data flows. |
| OWASP ASVS | v5.0.0 | V14 Data Protection and V13.4 Unintended Information Leakage. |
| OWASP Cheat Sheet Series | — | User Privacy Protection, Logging, Cryptographic Storage and Data Masking cheat sheets. |
| CIS Controls | v8.1 | Data loss prevention, data retention and destruction safeguards. |
| ISO/IEC 27701 | — | Referenced for the privacy information management context; confirm the current edition at authoring time. |
| GDPR / applicable privacy legislation | — | Jurisdiction-specific obligations are referenced by name and are **not** restated or paraphrased here. |

## Development Notes

- **Jurisdiction-specific law is referenced, not reproduced.** The checklists state the
  control outcome and cite the applicable regulation by name. Legal text is never copied,
  and the checklists are explicitly not legal advice.
- **Anonymisation and pseudonymisation are distinguished.** Pseudonymisation keeps the data
  linkable and is therefore a security control with a residual re-identification risk;
  anonymisation intends to make re-identification infeasible. The controls state the
  threat model each one does and does not address.
- **Retention is a security control.** Over-retention expands the blast radius of a breach.
  The retention checklist requires a defined period, an enforced deletion mechanism, and
  evidence that deletion actually runs.
- **De-identification is verified, not asserted.** The verification procedure for masking
  and anonymisation requires demonstrating that the released dataset does not permit
  re-identification for the stated adversary, rather than relying on the transformation
  having been applied.

## Related Domains

- [06 · Database Security](../06-database-security/index.md) — sensitive data protection at
  the data layer.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) —
  cryptographic protection of data at rest and in transit.
- [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md) —
  retention and disposal of backup media.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — risk assessment
  that consumes the privacy impact assessment.
