# Database Encryption at Rest Security Checklist

## Metadata

- **Checklist ID:** DB-ENCREST
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Relational, document, and NoSQL database servers (on-premises and
  cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Encryption at rest is a foundational security control that protects sensitive database contents against physical theft of storage media,
unauthorized access to underlying operating system volume blocks, storage volume cloning, and decommissioned disk exposure.
This checklist establishes verifiable technical requirements for deploying cryptographic safeguards across relational and NoSQL
databases, encompassing Transparent Data Encryption (TDE), tablespace encryption, cryptographic key hierarchies, hardware security
module (HSM) and cloud Key Management Service (KMS) integration, zero-downtime key rotation, and backup snapshot encryption.

## 2. Scope

**In scope**

- Transparent Data Encryption (TDE) for tablespaces, database files, transaction write-ahead logs (WAL), and tempdb files.
- Operating system storage volume, virtual disk, and block storage encryption.
- Cryptographic key hierarchies, master key protection, and separation of key management from database operations.
- Integration with external Enterprise Key Management (EKM) systems, cloud KMS, and PKCS#11 hardware security modules.
- Application-layer and column-level encryption for high-risk sensitive data elements (PII, PCI-DSS, authentication credentials).
- Key lifecycle governance, automated zero-downtime key re-encryption, and keystore backup procedures.
- Mandatory encryption of all automated database snapshots, differential backups, and archival export files.

**Out of scope**

- Transport-layer encryption (TLS client connections and inter-node replication wire security) is governed in
- database encryption in transit controls (DB-ENCTRANSIT). Database-side injection mitigation is covered in
- `sql-injection-protection.md`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Effective database encryption at rest relies on a multi-tiered cryptographic architecture:

1. **Two-Tier Key Hierarchy (Envelope Encryption):**
   - **Data Encryption Key (DEK):** Fast symmetric cipher key (e.g., AES-256 in CBC, XTS, or GCM mode) used by the database engine to
     encrypt and decrypt physical tablespace pages, database blocks, redo logs, and undo logs on the fly.
   - **Key Encryption Key (KEK / Master Key):** Asymmetric or high-assurance symmetric key stored in an external KMS or secure keystore
     wallet that encrypts and protects the DEK. Database administrators cannot read the KEK in plaintext.
2. **Transparent Data Encryption (TDE):** The database engine performs real-time I/O encryption and decryption of data and log files at
   the block layer. Data is encrypted prior to writing to disk and decrypted when read into shared memory buffers, rendering the control
   transparent to client applications while protecting raw storage media.
3. **Application and Column-Level Cryptography:** For specialized high-compliance attributes (such as primary account numbers, national
   identification numbers, and biometric hashes), field-level cryptographic envelopes protect data even against privileged DBAs inspecting
   in-memory buffers.
4. **Keystore and Wallet Lifecycle:** Storage of database master keys in hardware-backed keystores (AWS KMS, Azure Key Vault, HashiCorp
   Vault, Oracle Wallet, or PKCS#11 HSMs) decoupled from database data volumes.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Database administrative privileges (`SYSDBA`, `SUPERUSER`, `CONTROL SERVER`, or cloud database administrator role).
- Access to database server host operating system and cloud storage configuration consoles.
- Access to enterprise KMS or HSM administrative audit logs and access policy configurations.
- Execution of database queries checking encryption status of tablespaces, logs, and database files.
- Inspection of database backup manifests to verify ciphertext status prior to off-site replication.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-ENCREST-001 Transparent Data Encryption (TDE) for Database Storage

- **Requirement:** Database engines MUST enable Transparent Data Encryption (TDE) or native storage file encryption for all databases
  containing sensitive, confidential, or regulated data. TDE MUST protect user tablespaces, system catalog tables, transaction write-ahead
  logs (WAL/redo logs), rollback/undo segments, and temporary storage files (`tempdb` / temporary tablespaces). Strong symmetric
  encryption ciphers (AES-256 or AES-128 in approved modes) MUST be enforced.
- **Security Objective:** Ensure that database files, logs, and temporary structures cannot be read or extracted from disk blocks,
  san storage, or virtual disk images without the cryptographic keys.
- **Risk:** Unencrypted database storage files can be copied, mounted, or read directly by unauthorized virtualization administrators,
  storage engineers, or attackers obtaining raw disk access, bypassing all database access controls.
- **Applicability:** All relational and NoSQL database instances processing sensitive or regulated data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Microsoft SQL Server, execute `SELECT name, is_encrypted, encryption_state FROM sys.databases;` and verify `is_encrypted = 1`.
  2. In Oracle Database, query `V$ENCRYPTED_TABLESPACES` and `V$ENCRYPTION_WALLET` to verify all tablespaces are encrypted.
  3. In MySQL / MariaDB, query `information_schema.innodb_tablespaces` and check `ENCRYPTION = 'Y'`, and inspect `my.cnf` for
     `innodb_undo_log_encrypt = ON` and `innodb_redo_log_encrypt = ON`.
  4. In PostgreSQL, verify deployment of disk-level full volume encryption (LUKS / dm-crypt) or cluster-level encryption extensions.
  5. In MongoDB, inspect `security.enableEncryption: true` and `security.kmip` in configuration.
- **Expected Result:** Database engine encrypts all data files, transaction logs, and temporary tablespaces using AES-256 or AES-128.
- **Evidence:** Query outputs from database metadata views and configuration file excerpts showing active encryption.
- **Remediation:** Enable native TDE or storage encryption according to vendor documentation: in MSSQL create a Database Encryption Key
  (DEK) and execute `ALTER DATABASE db_name SET ENCRYPTION ON`; in MySQL enable InnoDB tablespace and redo/undo log encryption.
- **References:** NIST SP 800-53 Rev. 5, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V11.2.3, V11.3.2, V14.2.4 — <https://asvs.owasp.org/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>

### DB-ENCREST-002 Tablespace and Storage Volume-Level Encryption Enforcement

- **Requirement:** Where database engines lack native file-level TDE, or as defense-in-depth, database hosts and cloud database
  instances MUST enforce operating system volume encryption or cloud block storage volume encryption (e.g., Linux LUKS, Windows BitLocker,
  AWS EBS encryption, Azure Managed Disk encryption, GCP Persistent Disk encryption). Storage volume encryption MUST cover data partitions,
  transaction log volumes, backup staging targets, and operating system swap partitions.
- **Security Objective:** Provide comprehensive storage protection at the block level, ensuring that compromised physical disks, retired
  storage arrays, or unattached cloud EBS volumes cannot expose database records.
- **Risk:** Storing database records or swap files on unencrypted block volumes enables data exfiltration via hypervisor disk cloning,
  snapshot sharing, or physical disk salvage.
- **Applicability:** All database server hosts and managed database service deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On Linux database hosts, run `lsblk -f` or `cryptsetup status <device>` to verify that file systems hosting database directories
     reside on LUKS-encrypted partitions.
  2. On Windows database hosts, execute `Get-BitLockerVolume` in PowerShell to confirm all drives hosting database files
     are fully encrypted.
  3. In cloud environments (AWS/Azure/GCP), inspect volume properties via CLI (e.g., `aws ec2 describe-volumes`) and confirm
     `"Encrypted": true`.
  4. Verify that swap partitions and paging files are either encrypted or disabled to prevent plaintext database buffers spilling to disk.
- **Expected Result:** All physical and virtual disk volumes hosting database files and swap space are encrypted.
- **Evidence:** Volume status outputs (`cryptsetup`, `Get-BitLockerVolume`, cloud volume metadata JSON).
- **Remediation:** Attach encrypted storage volumes, migrate database data directories to encrypted mount points, and configure OS swap
  encryption via `crypttab`.
- **References:** NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-ENCREST-003 Cryptographic Key Hierarchy and Master Key Management

- **Requirement:** Database systems MUST implement a multi-tiered cryptographic key architecture separating Data Encryption Keys (DEKs)
  from Key Encryption Keys (KEKs / Master Keys). DEKs MUST be stored encrypted at rest and decrypted strictly into protected database
  kernel memory. Master Keys MUST be protected by strong passwords, key derivation functions, or external key stores, and MUST NOT be
  stored on the same physical or virtual storage volume as the database data files.
- **Security Objective:** Prevent compromise of the storage filesystem from exposing the cryptographic master keys needed to decrypt
  database contents.
- **Risk:** Storing master keys or unencrypted wallet files alongside database data allows an attacker who steals the storage volume to
  immediately decrypt and expose all sensitive records.
- **Applicability:** All databases utilizing native TDE or envelope encryption.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the database key hierarchy documentation and configuration files.
  2. Confirm that the Master Key or wallet is stored on a dedicated, separate volume, network key share, or external key manager.
  3. Verify that the keystore or wallet file (e.g., Oracle `ewallet.p12`, MSSQL Certificate/Asymmetric Key) requires separate
     authentication or auto-login binding restricted to the database service identity.
  4. Inspect operating system file permissions on keystore files; ensure only the database service user has read access (`0600` / `0400`).
- **Expected Result:** Key hierarchy is strictly separated; master keys reside outside database data volumes with restrictive permissions.
- **Evidence:** File path listings, filesystem mount tables, and access control list audits on keystore locations.
- **Remediation:** Relocate database keystores or wallets to separate protected storage volumes or integrate with external KMS, and
  restrict OS permissions to the database service account.
- **References:** NIST SP 800-57 Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-ENCREST-004 Envelope Encryption and External Key Management Service (KMS) Integration

- **Requirement:** Production database master keys SHOULD be managed via external enterprise key management systems (EKM), cloud Key
  Management Services (such as AWS KMS, Azure Key Vault, Google Cloud KMS, or HashiCorp Vault), or hardware security modules (HSM)
  compliant with FIPS 140-2/140-3 Level 2 or higher. Access to the external KMS MUST be governed by granular IAM policies, and KMS
  cryptographic operations (e.g., `Decrypt`, `GenerateDataKey`) MUST generate tamper-evident audit log events.
- **Security Objective:** Decouple key governance from database administration, preventing DBAs from exporting root master keys and
  enabling centralized revocation and auditing.
- **Risk:** Internal database wallets without external KMS governance allow rogue administrators to clone keys undetected or leave keys
  vulnerable during host compromise.
- **Applicability:** High-assurance, enterprise, and cloud-hosted database environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database configuration for external KMS / EKM provider integration (e.g., AWS RDS KMS key ID, Azure SQL TDE with Customer
     Managed Keys, MSSQL Extensible Key Management).
  2. Verify that the KMS key is a Customer Managed Key (CMK) with an independent key administrator role distinct from the database admin.
  3. Review KMS key access policies; confirm that the database service principal possesses only cryptographic use permissions
     (`kms:Decrypt`, `kms:GenerateDataKey`), without key deletion or policy modification rights.
  4. Check KMS access logs (AWS CloudTrail, Azure Activity Log) to verify successful and failed key access attempts are audited.
- **Expected Result:** Database master keys reside in external FIPS-compliant KMS/HSM with least-privilege IAM policies and full auditing.
- **Evidence:** KMS key configuration manifests, IAM policy JSON exports, and KMS audit trail log excerpts.
- **Remediation:** Configure database EKM integration with cloud KMS or HashiCorp Vault using Customer Managed Keys (CMKs) and restrict
  database service role permissions.
- **References:** NIST SP 800-57 Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-ENCREST-005 Application and Column-Level Cryptographic Protection for Sensitive Fields

- **Requirement:** For exceptionally sensitive data elements (such as credit card primary account numbers, government identifiers,
  health records, and master encryption secrets), organizations SHOULD enforce client-side application-level encryption (for
  example SQL Server Always Encrypted or equivalent client-side envelope encryption) so that the database server only ever
  stores ciphertext. Cryptographic keys for column-level encryption MUST remain inaccessible to database server memory and
  database administrative accounts. In-database-only mechanisms (PostgreSQL `pgcrypto`, Oracle column encryption) decrypt
  inside the server, so keys and plaintext are accessible to the server and its DBAs — they do not satisfy this control's
  key-inaccessibility requirement and must not be recorded as compliant examples of it.
- **Security Objective:** Protect highly sensitive data against memory inspection, SQL injection data dumping, and untrusted database
  administrators by ensuring only client applications hold the decryption keys.
- **Risk:** Standard TDE decrypts data into database shared memory (buffer pool); privileged DBAs, SQL injection attacks, or memory-scraping
  malware can view plaintext sensitive columns even when TDE is active.
- **Applicability:** Critical data classifications governed by PCI-DSS, HIPAA, or strict privacy regulations.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query database schema to identify columns storing sensitive categories (e.g., card numbers, tax IDs).
  2. Inspect table definitions: in MSSQL check for `ENCRYPTED WITH (COLUMN_ENCRYPTION_KEY = ...)`; in PostgreSQL verify data is stored
     in ciphertext format via `pgcrypto` or application client libraries.
  3. Connect to the database with a privileged administrative account and execute a `SELECT` statement on the sensitive column.
  4. Confirm that the query result displays ciphertext binary or hex strings, rather than plaintext values.
  5. Verify that client-side encryption drivers (e.g., Always Encrypted client driver) hold the Column Master Key (CMK)
     outside the database.
- **Expected Result:** Privileged database queries return ciphertext for sensitive columns; decryption occurs strictly on
  authorized clients.
- **Evidence:** DDL table definitions, database query output demonstrating ciphertext results, and client key provider configurations.
- **Remediation:** Implement client-side envelope encryption or Always Encrypted with client-side key storage in Windows Certificate Store
  or Azure Key Vault.
- **References:** NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.2.3, V14.1.1 — <https://asvs.owasp.org/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>

### DB-ENCREST-006 Zero-Downtime Key Rotation and Keystore Lifecycle

- **Requirement:** Organizations MUST maintain a documented cryptographic key management policy specifying regular rotation intervals
  for database Key Encryption Keys (at least annually) and emergency re-key procedures upon key compromise. Key rotation MUST support
  zero-downtime execution without requiring database offline maintenance. Keystore wallets, certificates, and key metadata MUST be backed
  up to secure, off-site, access-controlled repositories with tested restoration procedures.
- **Security Objective:** Limit the cryptoperiod of database master keys, comply with regulatory rotation mandates, and guarantee disaster
  recovery readiness without service interruption.
- **Risk:** Failure to rotate keys increases the blast radius of long-term key exposure; lack of keystore backups leads to catastrophic,
  unrecoverable data loss in the event of storage failure.
- **Applicability:** All production databases utilizing encryption at rest.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect KMS or database keystore metadata to verify the date of the last master key rotation.
  2. Confirm that automatic annual rotation is enabled in KMS (e.g., AWS KMS `EnableKeyRotation`).
  3. In self-managed keystores, review the runbook for rotating the database master key
     (e.g., `ALTER DATABASE ENCRYPTION KEY REGENERATE WITH ALGORITHM = AES_256` or
   `... ENCRYPTION BY SERVER CERTIFICATE <name>` in MSSQL, or `ADMINISTER KEY MANAGEMENT SET KEY`
     in Oracle).
  4. Verify that backups of the database master key and keystore certificate exist in an isolated, encrypted backup vault.
  5. Review disaster recovery exercise records demonstrating successful database restore from encrypted backup using the archived key.
- **Expected Result:** Keys are rotated annually or automatically; keystore backups are verified and isolated.
- **Evidence:** KMS rotation logs, keystore backup manifests, and documented rotation test transcripts.
- **Remediation:** Enable automatic key rotation in cloud KMS, schedule annual manual rotation for self-managed wallets, and establish
  automated, encrypted backups of keystore files.
- **References:** NIST SP 800-57 Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-ENCREST-007 Database Backup and Snapshot Encryption Enforcement

- **Requirement:** All database backup files, transaction log archives, differential dumps, and storage snapshots MUST be encrypted at
  rest using approved cryptographic ciphers (AES-256) prior to or during backup creation. Backup encryption keys MUST be managed
  independently from operational database storage volume keys. Unencrypted database backups MUST NOT be written to staging disks, network
  shares, or cloud object storage buckets.
- **Security Objective:** Guarantee that stolen, misrouted, or leaked database backups and snapshots cannot be restored or inspected by
  unauthorized parties.
- **Risk:** Database backup files dumped without encryption represent the most common vector for catastrophic data breach, bypassing all
  firewall, access control, and runtime database security controls.
- **Applicability:** All database backup, export, and disaster recovery processes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database backup job scripts and scheduled tasks (e.g., `pg_dump`, `mysqldump`, MSSQL `BACKUP DATABASE`, Oracle RMAN).
  2. In MSSQL, verify that backup commands specify `ENCRYPTION (ALGORITHM = AES_256, SERVER ENCRYPTOR = ...)`.
  3. In Oracle RMAN, check `CONFIGURE ENCRYPTION FOR DATABASE ON;` and `CONFIGURE ENCRYPTION ALGORITHM 'AES256';`.
  4. Inspect target backup storage (e.g., AWS S3 bucket, Azure Blob, NFS share) and verify default server-side encryption (SSE-KMS) and
     bucket policies denying unencrypted uploads (`s3:x-amz-server-side-encryption`).
  5. Attempt to restore or inspect a sample backup file without providing the encryption key; verify that extraction fails completely.
- **Expected Result:** All database backups and snapshots are encrypted with AES-256; unencrypted backup generation is prohibited.
- **Evidence:** Backup configuration scripts, RMAN/MSSQL backup commands, and cloud storage bucket encryption policy exports.
- **Remediation:** Modify backup routines to mandate native AES-256 encryption, configure cloud backup storage buckets with default KMS
  encryption, and enforce access restrictions on backup decryptors.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-ENCREST-001 | Transparent Data Encryption (TDE) for Database Storage | Required | NOT-TESTED | | | | |
| DB-ENCREST-002 | Tablespace and Storage Volume-Level Encryption Enforcement | Required | NOT-TESTED | | | | |
| DB-ENCREST-003 | Cryptographic Key Hierarchy and Master Key Management | Required | NOT-TESTED | | | | |
| DB-ENCREST-004 | Envelope Encryption and External Key Management Service (KMS) Integration | Recommended | NOT-TESTED | | | | |
| DB-ENCREST-005 | Application and Column-Level Cryptographic Protection for Sensitive Fields | Recommended | NOT-TESTED | | | | |
| DB-ENCREST-006 | Zero-Downtime Key Rotation and Keystore Lifecycle | Required | NOT-TESTED | | | | |
| DB-ENCREST-007 | Database Backup and Snapshot Encryption Enforcement | Required | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial
- NIST SP 800-57 Key Management — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft SQL Server Security Documentation (2022) —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/> — Microsoft Documentation License

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-authentication.md](database-authentication.md) (`DB-AUTH`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [database-network-exposure.md](database-network-exposure.md) (`DB-NETWORK`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
