---
title: 14 Backup, Recovery and Disaster Recovery
---

# 14 · Backup, Recovery & Disaster Recovery

**Status:** Draft

## Scope

This domain covers the ability to restore service and data after loss, corruption, deletion
or destruction: backup strategy and scope, the security of the backup process itself, backup
encryption, backup access control, immutable and offline copies, integrity verification,
restore testing, disaster recovery planning, business continuity, recovery time and recovery
point objectives, and the specific recovery path from ransomware.

Backup security is treated as a first-class concern rather than a subset of general data
protection. A backup estate is a high-value target: it frequently contains the same sensitive
data as production, it is often less monitored, and — most importantly — an attacker who can
write to backups can defeat the recovery that backups exist to provide.

This domain does **not** cover platform-specific backup implementation, which is specified in
the relevant platform checklist and referenced here.

## Planned Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Backup Strategy | `BDR-STRATEGY` | Draft | Authoring Complete | 6 | [View](backup-strategy.md) |
| Backup Security | `BDR-SECURITY` | Draft | Authoring Complete | 6 | [View](backup-security.md) |
| Backup Encryption | `BDR-ENCRYPTION` | Draft | Authoring Complete | 6 | [View](backup-encryption.md) |
| Backup Access Control | `BDR-ACCESS` | Draft | Authoring Complete | 6 | [View](backup-access-control.md) |
| Immutable and Offline Backups | `BDR-IMMUTABLE` | Draft | Authoring Complete | 6 | [View](immutable-and-offline-backups.md) |
| Backup Integrity Verification | `BDR-INTEGRITY` | Draft | Authoring Complete | 6 | [View](backup-integrity-verification.md) |
| Restore Testing | `BDR-RESTORE` | Draft | Authoring Complete | 6 | [View](restore-testing.md) |
| Disaster Recovery Planning | `BDR-DR` | Draft | Authoring Complete | 6 | [View](disaster-recovery-planning.md) |
| Business Continuity | `BDR-BCM` | Draft | Authoring Complete | 6 | [View](business-continuity.md) |
| Recovery Time and Recovery Point Objectives | `BDR-RTO` | Draft | Authoring Complete | 6 | [View](recovery-time-and-rpo-objectives.md) |
| Ransomware Recovery | `BDR-RANSOMWARE` | Draft | Authoring Complete | 6 | [View](ransomware-recovery.md) |
| **Total** | | | | **66** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 11 security documents · 66 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 48 · `Recommended`: 16 · `Advanced`: 2 |
| **Verification types** | `Automated`: 18 · `Hybrid`: 22 · `Manual`: 26 |
| **Related environment profiles** | [`production-database.md`](../profiles/production-database.md), [`production-server.md`](../profiles/production-server.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv), [`owasp-asvs.csv`](../mappings/owasp-asvs.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-34 Rev. 1 | 2010 | Contingency planning guide — continuity, recovery and backup concepts. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | CP (Contingency Planning) family: CP-9 System Backup, CP-10 Recovery and Reconstitution, CP-11 Alternate Processing. |
| NIST SP 800-88 Rev. 2 | Sep 2025 | Media sanitisation (Clear, Purge, Destroy) for backup and storage media. |
| NIST CSF 2.0 | — | The Recover function and its outcomes. |
| CIS Controls | v8.1 | Data backup and recovery safeguards, including the requirement to test restoration. |
| OWASP ASVS | v5.0.0 | V5.3 File Storage and V11.3 Encryption Algorithms — storage and cryptographic requirements. |
| BSI / national implementations | current | Where an applicable national implementation of the SP 800-34 concepts exists, it is cited by name. |

## Development Notes

- **A backup that has never been restored is an assumption, not a control.** The restore
  testing checklist requires an actual restore from the backup medium — not a snapshot
  listing, not a successful job log — and requires the restore to have been performed
  against data at least as old as the stated recovery point objective.
- **Immutability is verified by attempting to change it.** The immutable backup checklist
  requires evidence of the write-once or retention-lock mechanism and, where safe to do so,
  a demonstration that a deletion attempt was refused.
- **Recovery objectives are expressed as measurable service properties.** RTO and RPO are
  stated per system and service, derived from a business impact analysis, and verified
  against the observed recovery time of the last test.
- **Ransomware recovery is a separate path.** It covers the specific failure mode where the
  adversary has administrative access, has used that access to reach the backup estate, and
  may have destroyed or encrypted the backups. The verification procedures here are read-only
  by default.

## Related Domains

- [06 · Database Security](../06-database-security/index.md) — database-native backup and
  replication security.
- [07 · Cloud Security](../07-cloud-security/index.md) — cloud backup and recovery services.
- [15 · Incident Response](../15-incident-response/index.md) — the recovery phase of
  incident handling.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — business continuity
  management.
