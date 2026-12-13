# Secure Data Disposal Checklist

## Metadata

- **Checklist ID:** DPB-DISPOSAL
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** On-premises storage media, SSD/NVMe arrays, cloud volumes, managed
  databases, third-party SaaS/processors, and backup archives
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Deleting a file in an operating system or returning a cloud disk merely removes pointers while leaving
residual plaintext blocks or cached flash cells intact until overwritten. Across modern NVMe/SSD
wear-leveling controllers, virtualized cloud volumes, and third-party SaaS processors, naive file
deletion fails to guarantee confidentiality at decommissioning or hardware disposal.

This checklist specifies verifiable requirements for program-level media and logical sanitization,
cryptographic erasure verification, physical media destruction, backup expiration alignment, vendor
decommissioning assurance, and audit Certificates of Sanitization aligned with NIST SP 800-88 Rev. 2
(Sep 2025) and NIST SP 800-53 Rev. 5 (`MP-6`).

## 2. Scope

**In scope**

- Media and logical sanitization program policy aligned to data sensitivity and media type (`DPB-DISPOSAL-001`)
- Cryptographic erasure verification for cloud volumes, managed databases, and SSDs (`DPB-DISPOSAL-002`)
- Physical destruction and verified Purge for decommissioned on-premises media (`DPB-DISPOSAL-003`)
- Backup snapshot and archive expiration synchronization on data disposal (`DPB-DISPOSAL-004`)
- Third-party processor and cloud tenant decommissioning sanitization verification (`DPB-DISPOSAL-005`)
- Audit-ready Certificate of Sanitization and independent validation records (`DPB-DISPOSAL-006`)

**Out of scope**

- Cryptographic key zeroization procedures inside HSMs and KMS platforms — see
  [Encryption Key Management](../12-cryptography-secrets/encryption-key-management.md) (`CRY-KM-006`)
- Retention durations and automated application record purging — see
  [Data Retention](data-retention.md) (`DPB-RETENTION`)
- Immutable backup vault architecture and WORM lock controls — see
  [Immutable and Offline Backups](../14-backup-disaster-recovery/immutable-and-offline-backups.md) (`BDR-IMMUTABLE`)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All corporate and production environments decommissioning storage devices, cloud instances, or
  cloud accounts (`DPB-DISPOSAL-001`, `DPB-DISPOSAL-006`).
- Encrypted SSD/NVMe storage, cloud block/object stores, and virtualized volumes (`DPB-DISPOSAL-002`).
- Physical data centres, colocation racks, and managed endpoints retiring disks, tapes, or optical
  media (`DPB-DISPOSAL-003`).
- Systems retaining snapshots or backups of data designated for disposal (`DPB-DISPOSAL-004`).
- Organizations offboarding SaaS providers or external data processors (`DPB-DISPOSAL-005`).

## 4. Prerequisites

- **Access required:** Read-only access to the media sanitization policy, hardware asset retirement
  tickets, KMS key deletion/revocation audit logs, vendor Certificate of Destruction/Sanitization
  repositories, and cloud snapshot lifecycle settings.
- **Permissions:** Security auditor read permissions across ITSM hardware disposal records, cloud
  KMS audit logs, and third-party vendor offboarding checklists.
- **Preparation:** Identify the media types in scope (magnetic HDD, NVMe/SSD flash, cloud EBS/managed
  disks, KMS-encrypted volumes, tapes) and confirm approved sanitization standards (NIST SP 800-88
  Rev. 2 / IEEE 2883 methods).
- **Authorisation:** Verification must be performed by, or with written authorisation from, the asset
  management, infrastructure, and security owners within the agreed scope.

### Verification safety

- All policy, asset register, KMS audit trail, and certificate reviews are passive and safe during
  normal operations.
- Never run sanitize, secure-erase, shred, or KMS key-destruction commands against active or
  unapproved test drives; validation sampling of Purge/Destroy results applies solely to formally
  decommissioned media inside an approved asset-disposal workflow.

## 5. Security Checklist

### DPB-DISPOSAL-001 Media and Storage Sanitization Program Policy Aligned to Risk Tier

- **Requirement:** Organizations MUST maintain a documented, risk-based media and logical data
  sanitization program aligned with NIST SP 800-88 Rev. 2 (and IEEE 2883 or equivalent modern
  storage standards for SSD/NVMe/cloud media), defining mandatory decision criteria between Clear,
  Purge, and Destroy methods based on data classification (`DPB-CLASS-001`), media technology, and
  whether media leaves organizational physical control.
- **Security Objective:** Prevent residual data leakage when physical media, virtualized storage, or
  logical datasets are reassigned, returned under warranty, recycled, or disposed of.
- **Risk:** Applying legacy single-pass overwrites to flash SSDs leaves remapped blocks intact, while
  applying Clear methods to media leaving organizational custody risks forensic recovery.
- **Applicability:** All physical IT hardware, mobile/endpoint devices, and cloud/virtualized storage.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the media sanitization policy and confirm explicit mapping of `Clear`, `Purge`, and
     `Destroy` requirements per data sensitivity tier and destination (internal reuse vs. external
     release/disposal).
  2. Verify the policy prohibits legacy magnetic-only overwriting assumptions on SSD/NVMe flash media
     and requires Purge/Cryptographic Erase (per SP 800-88 Rev. 2 / IEEE 2883) or physical destruction.
  3. Confirm broken/failed drives incapable of electronic Purge require physical `Destroy` (shredding,
     disintegration, or incineration).
- **Expected Result:** A current NIST SP 800-88 Rev. 2 aligned sanitization policy specifies risk-based
  Clear/Purge/Destroy criteria covering magnetic, flash/NVMe, cloud, and failed media.
- **Evidence:** Approved media sanitization policy document and media-type decision matrix.
- **Remediation:** Update the media disposal policy to NIST SP 800-88 Rev. 2, eliminate legacy flash
  overwrite misconceptions, and mandate physical destruction for unreadable failed media.
- **References:** NIST SP 800-88 Rev. 2 (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP 800-53 Rev. 5, MP-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 3 —
  <https://www.cisecurity.org/controls>

### DPB-DISPOSAL-002 Cryptographic Erasure Verification for Cloud Volumes, Managed Databases, and SSDs

- **Requirement:** Where Cryptographic Erase (CE) is used to sanitize cloud block/object volumes,
  managed databases, self-encrypting drives (SEDs), or multi-tenant storage, the encryption key MUST
  be verified to meet approved strength and module validation (`CRY-ALGO-001`, `CRY-KM-003`), cover
  100% of user data blocks from volume creation (no prior unencrypted plaintext history), and undergo
  verified key zeroization or KMS key destruction (`CRY-KM-006`) across all replicas and backups
  exempted from retention.
- **Security Objective:** Ensure Cryptographic Erase achieves true Purge assurance by eliminating all
  usable key material rather than leaving plaintext remnants or recoverable key escrow copies.
- **Risk:** Invoking CE on a drive encrypted after initial plaintext writes, with weak KDFs, or with
  backed-up master keys leaves sensitive blocks or ciphertext decryptable post-disposal.
- **Applicability:** Cloud infrastructure (AWS EBS/S3, Azure Managed Disks, GCP persistent disks),
  managed databases, and enterprise SED/NVMe arrays.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify that volumes and buckets using CE for decommissioning had Customer-Managed Keys (CMK) or
     validated SED media encryption active from initial provisioning.
  2. Inspect KMS decommissioning runbooks and CloudTrail/Activity Log records for destroyed/retired
     tenant or workload keys to confirm key deletion completed after any safety grace period and key
     backups are absent outside approved archive-retention exceptions.
  3. On SED/NVMe hardware slated for CE reuse or disposal, verify firmware Sanitize/Crypto Scramble
     completion logs confirm key regeneration before release.
- **Expected Result:** Volumes relying on CE were encrypted from creation with validated algorithms,
  and decommissioning destroys/zeroizes keys completely with verified audit logs.
- **Evidence:** Volume encryption-at-creation compliance policy, KMS scheduled/completed key deletion
  logs, and SED Sanitize completion outputs.
- **Remediation:** Enforce encryption-at-creation guardrails across cloud/storage provisioning, bind
  customer-managed keys per tenant or workload boundary, and verify key deletion on asset teardown.
- **References:** NIST SP 800-88 Rev. 2, Cryptographic Erase & Key Zeroization (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP 800-53 Rev. 5, MP-6, SC-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-57 Part 1 Rev. 5 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### DPB-DISPOSAL-003 Physical Destruction and Verified Purge for Decommissioned On-Premises Media

- **Requirement:** On-premises storage media (HDDs, NVMe/SSD cards, backup tapes, HSM/smartcards, and
  copier/printer drives) leaving organizational custody MUST undergo verified electronic Purge (for
  example NVMe Format/Sanitize Block Erase) or physical Destroy (NIST SP 800-88 Rev. 2 / IEEE 2883
  compliant cross-cut shredding, disintegration, or incineration with particle sizes sized to flash
  die density), while awaiting disposal in locked chain-of-custody containers.
- **Security Objective:** Prevent forensic data extraction from retired enterprise hardware, failed
  disks, or leased multifunction equipment.
- **Risk:** Decommissioned RAID drives and SSDs auctioned or sent to unvetted e-waste recyclers
  frequently contain recoverable customer databases and credentials.
- **Applicability:** On-premises data centres, branch servers, endpoints, and leased office hardware.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect physical storage/staging logs at data centres and offices to confirm retired drives await
     sanitization in locked, access-controlled bins with serial-number inventory tracking.
  2. Review third-party IT asset disposition (ITAD) vendor contracts and NAID AAA (or equivalent)
     certifications to confirm witnessed or serialized on-site/bonded destruction meeting SSD chip-size
     limits (significantly finer than traditional HDD shred widths).
  3. Sample five recently retired server or laptop asset tickets and trace every serial number to a
     completed Purge or physical Destroy record.
- **Expected Result:** Retired media remains under chain of custody until serialized Purge or fine
  physical destruction completes with 100% asset reconciliation.
- **Evidence:** Chain-of-custody bin logs, ITAD vendor accreditation records, and sampled retirement
  ticket serial reconciliations.
- **Remediation:** Establish locked chain-of-custody media cages, enforce finer SSD/flash shred specs
  matching SP 800-88 Rev. 2, and require serial-tracked destruction on all hardware offboarding.
- **References:** NIST SP 800-88 Rev. 2 (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP 800-53 Rev. 5, MP-6, MP-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-DISPOSAL-004 Backup Snapshot and Archive Expiration Synchronization on Data Disposal

- **Requirement:** Data disposal procedures for systems, datasets, and storage volumes MUST explicitly
  account for backup snapshots, replication replicas, and long-term archives—either expiring those
  copies on documented immutable backup cycles (`BDR-IMMUTABLE`) or executing cryptographic erasure
  where immediate permanent disposal is required (`BDR-ENCRYPTION-006`)—and MUST prevent backup restores
  from silently resurrecting erased personal data (`DPB-PRIVACY-005`).
- **Security Objective:** Close the gap where erased data persists in snapshots or re-appears in
  production after a disaster recovery restore.
- **Risk:** Wiping a live volume while retaining unencrypted or un-tracked snapshots leaks disposed
  data and causes "zombie" restoration of erased user profiles after recovery drills.
- **Applicability:** Cloud snapshots (EBS, RDS, Azure, GCP), database WAL/archive logs, and enterprise
  backup vaults.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect offboarding/disposal runbooks for volumes and databases to verify snapshot enumeration
     and deletion steps are included alongside primary resource teardown.
  2. Inspect disaster-recovery restore runbooks to confirm post-restore DSR suppression/replay lists
     re-apply recent erasures (`DPB-PRIVACY-005`) if a backup predating erasure must be restored.
  3. Verify backup snapshot retention schedules align with `DPB-RETENTION-001` rather than keeping
     unbounded manual snapshots.
- **Expected Result:** Volume decommissioning removes unrequired snapshots, bounded backup retention
  expires archives on schedule, and DR runbooks prevent resurrection of erased personal data.
- **Evidence:** Decommissioning runbook excerpts, snapshot age audit query, and DR post-restore
  erasure-replay procedure.
- **Remediation:** Add automated snapshot cleanup to infrastructure teardown pipelines, enforce maximum
  backup snapshot retention, and maintain a PII-free post-restore erasure-replay log.
- **References:** NIST SP 800-88 Rev. 2 (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP 800-53 Rev. 5, CP-9, MP-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-DISPOSAL-005 Third-Party Processor and Cloud Tenant Decommissioning Sanitization Verification

- **Requirement:** When offboarding a SaaS platform, cloud account, or external data processor holding
  Confidential or personal data, contracts and offboarding runbooks MUST mandate complete data export
  verification followed by written processor attestation of irreversible data deletion and media/key
  sanitization across primary, replica, and backup copies within agreed timelines.
- **Security Objective:** Prevent sensitive customer or corporate records from lingering inside
  defunct vendor accounts, multi-tenant vendor caches, or subcontractor storage.
- **Risk:** Simply canceling a SaaS subscription often leaves exported tenant tables, search
  indexes, and logs sitting on third-party infrastructure long after the relationship ends.
- **Applicability:** All external SaaS vendors, PaaS/analytics providers, and B2B sub-processors.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect vendor contract templates and DPA offboarding clauses to verify mandatory post-termination
     data return and certified deletion within defined deadlines.
  2. Inspect the vendor offboarding checklist and review the past 12 months of terminated SaaS/vendor
     offboardings to verify written deletion attestations were collected before closing vendor tickets.
  3. Confirm API tokens, OAuth grants, SSO SCIM provisioning, and KMS key grants associated with the
     offboarded vendor were revoked simultaneously.
- **Expected Result:** Vendor contracts mandate post-termination erasure, recent offboardings record
  written vendor deletion confirmations, and all access/key grants are revoked.
- **Evidence:** Sample offboarded vendor deletion attestations, DPA disposal clause template, and
  revoked OAuth/KMS deprovisioning records.
- **Remediation:** Add vendor disposal attestation gates to procurement offboarding workflows and
  audit historical closed vendor accounts for missing deletion confirmations.
- **References:** NIST SP 800-53 Rev. 5, SA-9, PS-6, MP-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (CT.DM-P,
  GV.SC-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  ISO/IEC 27701:2025 (PIMS — named reference only)

### DPB-DISPOSAL-006 Audit-Ready Certificate of Sanitization and Independent Validation Records

- **Requirement:** Every sanitization event for Confidential or Restricted media and retired cloud
  environments MUST produce an auditable Certificate of Sanitization recording unique asset/volume
  identifiers, sanitization method (Clear/Purge/Destroy), tool/command and version used, operator
  and verifier identities, timestamp, and independent validation result (post-wipe verification read or
  witnessed destruction) per NIST SP 800-88 Rev. 2.
- **Security Objective:** Prove that sanitization actually succeeded rather than assuming a tool or
  vendor performed erasure effectively.
- **Risk:** Unvalidated erase scripts fail silently due to controller errors or locked sectors, leaving
  recoverable sensitive data while paperwork falsely claims disposal succeeded.
- **Applicability:** All retired physical media, sanitized endpoint fleets, and decommissioned
  high-sensitivity storage environments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the organization's Certificate of Sanitization template and stored disposal records against
     NIST SP 800-88 Rev. 2 minimum fields (media type, serial/UUID, method, tool, verification step,
     date, and dual signatures/operator record).
  2. Sample five disposal certificates from the past year and verify each includes an explicit
     verification step (e.g., sector-read spot verification / SMART Sanitize Log status / physical
     destruction witness sign-off) rather than just a tool invocation log.
  3. Confirm disposal records are retained securely according to audit retention requirements without
     storing sensitive content from the disposed media.
- **Expected Result:** Completed disposal events retain complete, verified Certificates of
  Sanitization evidencing independent validation results.
- **Evidence:** Sampled Certificates of Sanitization, tool verification logs, and asset register
  closure cross-references.
- **Remediation:** Standardize Certificate of Sanitization templates to NIST SP 800-88 Rev. 2 and
  enforce independent read-back verification or witnessed destruction sign-off before ticket closure.
- **References:** NIST SP 800-88 Rev. 2, Certificate of Sanitization & Verification (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP 800-53 Rev. 5, MP-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-DISPOSAL-001 | Media and Storage Sanitization Program Policy Aligned to Risk Tier | Required | NOT-TESTED | | | | |
| DPB-DISPOSAL-002 | Cryptographic Erasure Verification for Cloud Volumes, Managed Databases, and SSDs | Required | NOT-TESTED | | | | |
| DPB-DISPOSAL-003 | Physical Destruction and Verified Purge for Decommissioned On-Premises Media | Required | NOT-TESTED | | | | |
| DPB-DISPOSAL-004 | Backup Snapshot and Archive Expiration Synchronization on Data Disposal | Required | NOT-TESTED | | | | |
| DPB-DISPOSAL-005 | Third-Party Processor and Cloud Tenant Decommissioning Sanitization Verification | Recommended | NOT-TESTED | | | | |
| DPB-DISPOSAL-006 | Audit-Ready Certificate of Sanitization and Independent Validation Records | Required | NOT-TESTED | | | | |

**Status definitions**

| Status | Meaning |
|---|---|
| `PASS` | Requirement is implemented and was verified. |
| `FAIL` | Requirement is not satisfied. |
| `PARTIAL` | Requirement is partially satisfied. |
| `NOT-TESTED` | Requirement has not been assessed. |
| `N/A` | Requirement does not apply. **A written justification is mandatory.** |

**Summary**

| Metric | Count |
|---|---|
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-88 Rev. 2, _Guidelines for Media Sanitization_ (Sep 2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls, v8.1 — <https://www.cisecurity.org/controls> —
  PROPRIETARY-MEMBER-GATED
- ISO/IEC 27701:2025, _Information security, cybersecurity and privacy protection — Privacy
  information management systems — Requirements and guidance_ (named reference only)

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
