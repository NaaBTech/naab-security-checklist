---
title: 11 Data Protection and Privacy
---

# 11 · Data Protection & Privacy

**Status:** Draft

## Scope

This domain defines verifiable security and privacy engineering controls across the full data
lifecycle: formal classification, data loss prevention (DLP), sensitive and personal data
safeguards, retention, media sanitization, masking, anonymization, privacy by design, and
Privacy Impact Assessments (PIAs). All 10 checklists are authored at `Draft / Authoring Complete`
and await independent technical review before publication.

Specifically, Domain 11 covers:

- Formal data sensitivity taxonomies, authoritative discovery inventories, and labelling gates
- Network, SaaS, endpoint, shadow AI, and bulk-export Data Loss Prevention controls
- Technical protection levels for URLs, proxy/client caches, trackers, file metadata, and logs
- Personal data processing records, purpose/consent enforcement, DSR workflows, and transfers
- Automated retention schedules, tamper-resistant legal holds, and purge verification sweeps
- NIST SP 800-88 Rev. 2 Clear, Purge, and Destroy media sanitization and cryptographic erasure
- Dynamic, deterministic, and irreversible static masking before non-production environment use
- Cryptographic pseudonymization, k-anonymity/re-identification risk testing, and DP evaluation
- Privacy-by-design defaults, schema minimization, unlinkability, and AI training privacy gates
- Mandatory PIA/DPIA trigger thresholds, data flow mapping, scoring, and mitigation tracking

## Planned Checklists

| ID | Topic | Status | Review State | Controls | Checklist |
|---|---|---|---|---:|---|
| `DPB-CLASS` | Data Classification | Draft | Authoring Complete | 6 | [View](data-classification.md) |
| `DPB-DLP` | Data Loss Prevention | Draft | Authoring Complete | 6 | [View](data-loss-prevention.md) |
| `DPB-SENSITIVE` | Sensitive Data Protection | Draft | Authoring Complete | 7 | [View](sensitive-data-protection.md) |
| `DPB-PRIVACY` | Personal Data Protection | Draft | Authoring Complete | 6 | [View](personal-data-protection.md) |
| `DPB-RETENTION` | Data Retention | Draft | Authoring Complete | 6 | [View](data-retention.md) |
| `DPB-DISPOSAL` | Secure Data Disposal | Draft | Authoring Complete | 6 | [View](secure-data-disposal.md) |
| `DPB-MASKING` | Data Masking | Draft | Authoring Complete | 6 | [View](data-masking.md) |
| `DPB-ANON` | Anonymization & Pseudonymization | Draft | Authoring Complete | 6 | [View](data-anonymization-and-pseudonymization.md) |
| `DPB-DESIGN` | Privacy by Design | Draft | Authoring Complete | 6 | [View](privacy-by-design.md) |
| `DPB-PIA` | Privacy Impact Assessment | Draft | Authoring Complete | 5 | [View](privacy-impact-assessment.md) |

### Summary & Quick Navigation

- **Domain coverage:** 10 security documents · 60 controls
- **Priority breakdown:** `Required`: 40 · `Recommended`: 19 · `Advanced`: 1
- **Verification breakdown:** `Manual`: 27 · `Automated`: 12 · `Hybrid`: 21
- **Profiles:** [Web App](../profiles/internet-facing-web-application.md),
  [Public API](../profiles/public-api-service.md),
  [SaaS Multi-Tenant](../profiles/saas-multi-tenant-platform.md),
  [Cloud](../profiles/cloud-environment.md),
  [Production Database](../profiles/production-database.md)
- **Mappings:** [OWASP ASVS](../mappings/owasp-asvs.csv),
  [NIST SP 800-53](../mappings/nist-sp-800-53.csv),
  [NIST CSF 2.0](../mappings/nist-csf.csv)

## Relevant Standards

| Standard | Version | Scope |
|---|---|---|
| NIST Privacy Framework | v1.1 (CSWP 40, Dec 2026) | Organizational privacy risk and data governance. |
| ISO/IEC 27701 | 2025 | Privacy Information Management System (PIMS) baseline. |
| NIST SP 800-122 | Apr 2010 | Guide to Protecting Confidentiality of PII. |
| NISTIR 8062 | Jan 2017 | Privacy engineering objectives (predictability, manageability, disassociability). |
| NIST SP 800-226 | Mar 2025 | Guidelines for Evaluating Differential Privacy Guarantees. |
| NIST SP 800-88 | Rev. 2 (Sep 2025) | Media sanitization (Clear, Purge, Destroy) and cryptographic erase. |
| Regulation (EU) 2016/679 (GDPR) | 2016 | Technical safeguard capabilities (not legal advice). |
| OWASP ASVS | v5.0.0 | Data protection documentation, caching, and privacy controls (`V14`). |
| NIST SP 800-53 | Rev. 5 (Rel. 5.2.0) | Security and privacy controls (`PT`, `RA-8`, `MP-6`, `SI-12`). |

## Development Notes

- Every checklist in Domain 11 uses the project's canonical 11-field control structure with
  authoritative references verified in [source-registry.md](../references/source-registry.md).
- Technical safeguards for GDPR, NIST Privacy Framework v1.1, and ISO/IEC 27701:2025 are framed
  as verifiable engineering capabilities rather than legal compliance determinations.
- Cryptographic primitives, database-native TDE/RLS, IAM consent scopes, and backup vault
  immutability cross-reference Domains `06`, `10`, `12`, and `14` to avoid duplicating controls.

## Related Domains

- [06 · Database Security](../06-database-security/index.md) — database-native encryption, RLS, and masking
- [10 · Identity & Access Security](../10-identity-access-security/index.md) — consent scopes and access governance
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — cryptographic algorithms and key custody
- [14 · Backup & Disaster Recovery](../14-backup-disaster-recovery/index.md) — backup vault retention and sanitization
