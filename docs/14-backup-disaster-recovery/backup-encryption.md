# Backup Encryption Checklist

## Metadata

- **Checklist ID:** BDR-ENCRYPTION
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Backup repositories, object vaults, KMS/HSM platforms, offline media, and cross-region replicas
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Backups consolidate years of sensitive databases, intellectual property, credentials, and regulated personal records into portable
archives and offsite repositories. Unencrypted backups, weak cipher modes, or encryption keys stored alongside the ciphertext expose the
entire historical estate to theft if storage media, cloud buckets, or snapshots are compromised. Conversely, losing decryption keys
without escrowed recovery renders valid backups permanently unreadable during a disaster.

This checklist specifies controls for authenticated encryption at rest, independent key custody, key rotation, dual-custody master key
escrow, client-side pre-transmission encryption for lower-trust targets, and cryptographic erasure verification.

## 2. Scope

**In scope**

- Authenticated encryption at rest for backup archives (`BDR-ENCRYPTION-001`)
- Segregated backup encryption key custody (`BDR-ENCRYPTION-002`)
- Backup key rotation and re-encryption lifecycle (`BDR-ENCRYPTION-003`)
- Escrowed break-glass recovery of master decryption keys (`BDR-ENCRYPTION-004`)
- Pre-transmission client-side encryption for untrusted targets (`BDR-ENCRYPTION-005`)
- Cryptographic erasure verification for expired backups (`BDR-ENCRYPTION-006`)

**Out of scope**

- TLS transport encryption of backup streams (see [Backup Security](backup-security.md)).
- General enterprise cryptography and KMS architecture (see [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)).

## 3. Applicability

This checklist applies to all local, network-attached, cloud-hosted, and offline backup archives, snapshots, and catalogs across
production environments. Controls bind whenever backup payloads contain confidential, regulated, or business-critical information.

## 4. Prerequisites

- **Access required:** Read-only access to backup repository encryption settings, cloud KMS/Key Vault policies, key rotation schedules,
  and break-glass escrow documentation.
- **Permissions:** Security auditor or KMS metadata reader role (read-only access to key policies and metadata without key material export
  or decryption rights).
- **Preparation:** Obtain the cryptographic inventory for backup repositories, KMS keys, and escrow custodians before verification.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the data and cryptography owners, and must
  not extend beyond the agreed scope.

### Verification safety

- Reading encryption policies, cipher configurations, KMS key policies, and rotation metadata is passive and safe during normal
  operations.
- Testing master key escrow recovery or cryptographic erasure MUST occur only in isolated non-production environments or against
  designated non-production test archives so live production recovery keys are never disrupted.

## 5. Security Checklist

### BDR-ENCRYPTION-001 Authenticated Encryption at Rest for Backup Archives

- **Requirement:** All backup archives, filesystem snapshots, database dumps, and offsite replicas MUST be encrypted at rest using
  NIST-approved algorithms (such as AES-256-GCM, AES-256-XTS for block volumes, or AES-256-CBC with HMAC-SHA-256) providing at least
  128 bits of cryptographic strength.
- **Security Objective:** Protect confidentiality and detect unauthorized tampering of stored backup payloads across disks, object
  storage, and portable media.
- **Risk:** Unencrypted or weakly encrypted backup files (or deprecated ciphers such as 3DES, RC4, or AES-ECB) expose plaintext sensitive
  data if storage media or cloud buckets are accessed or stolen.
- **Applicability:** All backup repositories, cloud vaults, snapshots, and portable backup media.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query backup repository and cloud vault encryption properties using read-only CLI tools:

     ```bash
     aws backup describe-backup-vault --backup-vault-name prod-vault
     az backup vault show --name prod-vault --resource-group rg-backup
     ```

  2. Inspect on-premises backup server settings and encryption policies to confirm AES-256 or equivalent approved algorithms are enforced
     for every job and catalog.
  3. Confirm no unencrypted backup targets, legacy cipher modes, or disabled encryption exceptions exist for in-scope data.
- **Expected Result:** Every backup vault, storage repository, and snapshot confirms active encryption at rest using approved AES-256
  ciphers with no unencrypted exceptions.
- **Evidence:** Cloud vault configuration JSON exports, backup server encryption policy screenshots, and algorithm compliance logs.
- **Remediation:** Enable AES-256 encryption across all backup jobs and destination vaults, re-encrypt legacy unencrypted archives, and
  enforce policy blocks against creating unencrypted vaults.
- **References:** NIST SP 800-53 Rev. 5, SC-28, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-57 Part 1 Rev. 5, Section 5.6 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  OWASP ASVS v5.0.0-V11.3.2 — <https://asvs.owasp.org/>

### BDR-ENCRYPTION-002 Segregated Backup Encryption Key Custody

- **Requirement:** Backup encryption keys MUST be managed in a dedicated KMS, HSM, or vault whose administrative and IAM boundaries are
  segregated from the backup storage location and primary workload accounts, prohibiting storage of plaintext keys alongside backup files.
- **Security Objective:** Ensure compromise of the backup storage tier or primary production account does not automatically grant access
  to the keys needed to decrypt backup archives.
- **Risk:** Storing encryption keys on the same filesystem, backup server configuration, or workload account allows an attacker who
  breaches storage or production IAM to decrypt or destroy backups at once.
- **Applicability:** All encrypted backup repositories, cross-account cloud vaults, and KMS-integrated backup tools.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect KMS key policies and key locations for primary and replicated backup vaults.
  2. Verify that backup repositories in isolated DR accounts or separate storage domains encrypt data under destination-owned Customer
     Managed Keys (CMEK) rather than shared production keys.
  3. Inspect backup server configuration directories to verify plaintext passphrases or raw master keys are absent from repository paths.
- **Expected Result:** Backup key custody is separated from storage and workload administration, and replicated backups use independent
  destination keys.
- **Evidence:** KMS key policy documents, cross-account vault encryption mappings, and filesystem inspection logs.
- **Remediation:** Provision dedicated KMS keys or HSM partitions controlled solely by recovery key custodians and re-encrypt cross-account
  replicas using destination-scoped keys.
- **References:** NIST SP 800-53 Rev. 5, SC-12, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-57 Part 1 Rev. 5, Section 5.3 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### BDR-ENCRYPTION-003 Backup Key Rotation and Re-Encryption Lifecycle

- **Requirement:** Key-encryption keys (KEKs) protecting backup archives MUST undergo scheduled rotation (at least annually or upon
  suspected compromise) while retaining prior key versions securely until all archives encrypted under them expire.
- **Security Objective:** Limit the cryptographic exposure window of any single key while guaranteeing older backups remain decryptable
  throughout their retention lifecycle.
- **Risk:** Never rotating backup keys enlarges the blast radius of key compromise, while prematurely deleting superseded key versions
  permanently bricks historical backups.
- **Applicability:** All KMS-managed, HSM-managed, and passphrase-protected backup encryption keys.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query automatic key rotation status on cloud KMS keys and HSM key policies used by backup platforms:

     ```bash
     aws kms get-key-rotation-status --key-id <backup-kms-key-id>
     ```

  2. Verify that backup key rotation schedules align with NIST SP 800-57 cryptoperiod policy and prior key versions remain enabled for
     decryption within active backup retention windows.
  3. Confirm documented procedures exist for emergency key rotation and re-encryption if a key is suspected compromised.
- **Expected Result:** Scheduled key rotation is active, historical key versions are preserved for valid retention periods, and emergency
  rotation runbooks are documented.
- **Evidence:** KMS rotation status outputs, key lifecycle policy records, and historical key version retention inventory.
- **Remediation:** Enable automated annual KMS key rotation, enforce key-deletion protection while dependent backups exist, and document
  emergency re-keying procedures.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 5.3.6 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-ENCRYPTION-004 Escrowed Break-Glass Recovery of Master Decryption Keys

- **Requirement:** Master backup decryption keys or recovery passphrases MUST be escrowed offline using dual-custody or split-knowledge
  (M-of-N) protection so authorized personnel can decrypt backups even if the primary KMS, password manager, or directory is unavailable.
- **Security Objective:** Prevent catastrophic cryptographic lockout during a total identity, KMS, or infrastructure outage while avoiding
  single-person custody risk.
- **Risk:** If master backup keys live only inside an encrypted production vault or a single administrator's memory, a complete site outage
  or personnel departure renders all backups permanently unrecoverable.
- **Applicability:** All enterprise backup systems, encrypted tape libraries, and client-side encrypted repositories.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the key escrow policy and verify that master recovery passphrases or KMS external recovery materials are split across at
     least two independent custodians (e.g., Shamir secret sharing or hardware token quorum).
  2. Inspect tamper-evident storage logs or physical safe custody records verifying quarterly custodian attestation.
  3. Review the last non-production test verifying escrowed key material successfully reconstructs and decrypts a test backup archive.
- **Expected Result:** Offline dual-custody escrow exists independently of production systems, custodian inventory logs are current, and
  test reconstruction succeeded within the past year.
- **Evidence:** Dual-custody escrow attestation logs, Shamir/quorum configuration records, and non-production decryption drill evidence.
- **Remediation:** Split master recovery passphrases across M-of-N custodians in separate tamper-evident physical safes and verify key
  reconstruction during annual DR tests.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 7 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-ENCRYPTION-005 Pre-Transmission Client-Side Encryption for Untrusted Targets

- **Requirement:** When backups are written to third-party SaaS vaults, shared colocation storage, or multi-tenant object stores outside the
  organization's direct physical or administrative control, payloads MUST be encrypted client-side before leaving trusted infrastructure.
- **Security Objective:** Ensure external storage operators, third-party administrators, or multi-tenant compromises cannot read plaintext
  backup contents.
- **Risk:** Relying solely on provider-managed server-side encryption allows cloud or vendor support staff, subpoena access, or provider
  control-plane breaches to expose backup data.
- **Applicability:** Backups replicated to third-party storage providers, colocation vaults, or lower-trust cloud tiers.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Identify all backup repositories hosted by third-party vendors or multi-tenant object storage services.
  2. Inspect backup client or proxy configuration (such as Restic, Borg, Rclone crypt, or enterprise backup client encryption) to verify
     encryption occurs prior to network upload.
  3. Confirm the external storage provider holds zero access to decryption keys or passphrases.
- **Expected Result:** Backup archives stored on third-party or shared platforms are ciphertext-only at arrival and decryption keys remain
  exclusively under internal organizational control.
- **Evidence:** Client-side encryption policy configs, repository metadata listings showing encrypted chunks, and key custody diagrams.
- **Remediation:** Enable client-side encryption with customer-held keys on backup proxies prior to uploading to external or untrusted
  repositories.
- **References:** NIST SP 800-53 Rev. 5, SC-28(1), CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V11.3.3 — <https://asvs.owasp.org/>

### BDR-ENCRYPTION-006 Cryptographic Erasure Verification for Expired Backups

- **Requirement:** When cryptographic erasure is used to retire expired encrypted backup datasets or decommissioned vaults, the process MUST
  destroy every copy of the corresponding data-encryption and key-encryption keys across all HSMs, KMS replicas, and escrow records per
  NIST SP 800-88 Rev. 2 Purge criteria.
- **Security Objective:** Ensure retired backups become permanently unreadable across all replicas without leaving orphaned decryption keys
  in key vaults or escrows.
- **Risk:** Deleting encrypted storage references while leaving backup keys intact in KMS or escrows fails to sanitize expired data,
  preserving regulatory and breach exposure.
- **Applicability:** Environments utilizing cryptographic erasure for backup expiration, tenant offboarding, or media retirement.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review cryptographic erasure procedures for retired backup datasets and confirm alignment with NIST SP 800-88 Rev. 2 Purge guidance.
  2. Audit key destruction logs to verify that all KMS key versions, HSM replicas, and physical escrow copies associated with a retired
     dataset are purged together.
  3. Attempt a controlled decryption test in a non-production environment against a purged test archive to confirm unreadable failure.
- **Expected Result:** Cryptographic erasure destroys all active and escrowed key copies for the retired dataset, leaving archived
  ciphertext permanently unrecoverable.
- **Evidence:** Key destruction audit certificates, KMS scheduled deletion completion logs, and escrow purge sign-off records.
- **Remediation:** Update decommissioning runbooks to require synchronized deletion of key material across primary KMS, replicas, and
  offline escrows before certifying cryptographic erasure.
- **References:** NIST SP 800-88 Rev. 2, Section 4.4 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>;
  NIST SP 800-57 Part 1 Rev. 5, Section 5.3.6 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-ENCRYPTION-001 | Authenticated Encryption at Rest for Backup Archives | Required | `NOT-TESTED` | | | | |
| BDR-ENCRYPTION-002 | Segregated Backup Encryption Key Custody | Required | `NOT-TESTED` | | | | |
| BDR-ENCRYPTION-003 | Backup Key Rotation and Re-Encryption Lifecycle | Recommended | `NOT-TESTED` | | | | |
| BDR-ENCRYPTION-004 | Escrowed Break-Glass Recovery of Master Decryption Keys | Required | `NOT-TESTED` | | | | |
| BDR-ENCRYPTION-005 | Pre-Transmission Client-Side Encryption for Untrusted Targets | Recommended | `NOT-TESTED` | | | | |
| BDR-ENCRYPTION-006 | Cryptographic Erasure Verification for Expired Backups | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0), CP-9, SC-12, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Recommendation for Key Management: Part 1 – General (Rev. 5) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-88 Guidelines for Media Sanitization (Rev. 2, Sep 2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V11.3.2, V11.3.3 — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
