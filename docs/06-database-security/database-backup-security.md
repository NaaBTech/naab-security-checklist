# Database Backup Security Checklist

## Metadata

- **Checklist ID:** DB-BACKUP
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

Database backups represent a complete, portable copy of an organization's most critical digital assets. If left unencrypted or weakly
secured, backup archives become a primary target for data theft, completely bypassing database firewalls, access controls, and runtime
monitoring. Furthermore, modern ransomware campaigns specifically target database backups, attempting to delete or overwrite backup
snapshots before detonating file-encrypting malware across production systems.
This checklist provides concrete, verifiable technical requirements for securing database backup creation, transmission, storage, and
restoration lifecycles. It mandates strong encryption at rest, immutable write-once storage, separation of backup governance duties,
automated restore drills, cryptographic integrity checks, and isolated cross-account replication.

## 2. Scope

**In scope**

- Mandatory cryptographic encryption (AES-256) of full, differential, incremental, and transaction log backups.
- Immutable, write-once-read-many (WORM) storage enforcement for database backup repositories.
- Segregation of duties preventing database administrators (DBAs) and compromised database instances from deleting historical backups.
- Automated checksum verification and cryptographic signature validation of backup archives.
- Regular, automated restoration validation drills ensuring Recovery Time Objective (RTO) and Recovery Point Objective (RPO) compliance.
- Point-in-Time Recovery (PITR) write-ahead log (WAL) and binary log archive protection.
- Isolated, air-gapped, or cross-account replication of backup archives for disaster recovery resilience.

**Out of scope**

- Host-level backup hardening is covered in Domain 03 (`SRV-BACKUP`), and enterprise-wide disaster recovery planning is
  covered in Domain 14 (`BDR`).
- Database-side runtime encryption at rest (TDE) is detailed in `encryption-at-rest.md`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing database backup architectures requires end-to-end cryptographic and access isolation:

1. **Native vs. Storage-Level Backup Encryption:** While underlying storage volume encryption protects disk hardware, backup files
   themselves must be encrypted natively by the backup utility (e.g., Oracle RMAN `ENCRYPTION ALGORITHM 'AES256'`, MSSQL `BACKUP ... WITH
   ENCRYPTION`, or client-side encrypted S3 upload) before leaving the database host memory.
2. **Immutability and Ransomware Defense:** Backups must be written to immutable storage targets (e.g., AWS S3 Object Lock in Compliance
   Mode, Azure Immutable Blob Storage, or hardened Linux WORM repositories). Storage immutability prevents any user—including root,
   compromised IAM roles, or malware—from deleting or altering backup files during the retention period.
3. **Privilege Separation (Backup Operator Role):** The operational database service account needs write access strictly to push new
   backup objects, but must possess zero permissions to overwrite, modify, or delete existing backup archives.
4. **Validation via Automated Restores:** A backup is unverified until it is restored. Automated CI/CD pipelines or scheduled worker
   nodes must pull backup snapshots, restore them into an isolated sandbox, execute integrity checks (`DBCC CHECKDB`, `pg_amcheck`),
   and measure total restore elapsed time.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on database systems and access to backup scheduling jobs.
- Cloud storage or backup repository administrative console access (AWS S3, Azure Storage, Cohesity, Rubrik).
- IAM access policy documents governing backup bucket read, write, and delete permissions.
- Test backup files and transaction log archives to verify encryption metadata and checksums.
- Execution logs from scheduled automated backup restoration test suites.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-BACKUP-001 Mandatory Native Encryption of All Database Backup Archives

- **Requirement:** All database backup files—including full database snapshots, differential backups, incremental dumps, and transaction
  write-ahead logs (WAL/redo logs/binlogs)—MUST be encrypted at rest using strong symmetric ciphers (AES-256). Backup encryption MUST be
  performed natively by the database engine or backup utility prior to writing data to staging disks, network shares, or object storage.
  Encryption keys used for backups MUST be managed independently from operational database storage volume keys.
- **Security Objective:** Ensure that intercepted, stolen, or misplaced backup archives cannot be extracted, read, or restored without
  explicit authorization from the central Key Management Service (KMS).
- **Risk:** Unencrypted backup files represent the single most common source of massive data breaches; an attacker gaining read access
  to a backup file gains complete access to all database tables and rows without generating database query logs.
- **Applicability:** All relational and NoSQL database backup routines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup job definition scripts and scheduled commands (e.g., cron jobs, SQL Agent jobs, RMAN scripts, cloud backup plans).
  2. In SQL Server, verify backup commands specify `WITH ENCRYPTION(ALGORITHM = AES_256, SERVER CERTIFICATE = ...)`.
  3. In Oracle, check RMAN configuration: `SHOW ENCRYPTION ALGORITHM;` and verify `AES256`.
  4. In PostgreSQL / MySQL dumps, verify that output streams are piped directly through client-side encryption utilities (e.g., `gpg`,
     `openssl enc -aes-256-gcm`) or uploaded to object storage with mandatory SSE-KMS headers (`x-amz-server-side-encryption: aws:kms`).
  5. Attempt to read or inspect the header of an exported backup file using `head -c 100 <file> | strings`; confirm only high-entropy
     ciphertext binary is present.
- **Expected Result:** All backup archives are encrypted natively with AES-256 before storage; unencrypted dumps are rejected.
- **Evidence:** Backup command configurations, RMAN/MSSQL script parameters, and binary file inspection transcripts.
- **Remediation:** Update backup automation to enforce native AES-256 encryption and configure cloud storage buckets with default KMS
  encryption policies.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-BACKUP-002 Immutable and Write-Once (WORM) Storage Enforcement

- **Requirement:** Database backup repositories and cloud object storage targets MUST enforce Write-Once-Read-Many (WORM) immutability
  policies (e.g., AWS S3 Object Lock in Compliance mode, Azure Immutable Blob Storage, GCP Bucket Lock). Immutability retention periods
  MUST match or exceed organizational regulatory retention mandates (minimum 30 days). Neither database administrative accounts, host
  operating system root users, nor cloud administrator roles MUST possess permissions to delete or shorten the lock duration.
- **Security Objective:** Protect database backup archives against deletion, encryption, or modification by ransomware, compromised
  privileged credentials, or malicious internal actors.
- **Risk:** If backup storage is mutable, ransomware operators who obtain root or administrative access delete all existing backups
  prior to encrypting active databases, rendering disaster recovery impossible without paying a ransom.
- **Applicability:** All primary and secondary database backup storage targets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the cloud backup bucket or repository configuration via CLI (e.g., `aws s3api get-object-lock-configuration --bucket <name>`).
  2. Verify that Object Lock is `Enabled` and configured in `COMPLIANCE` mode with a retention duration meeting policy requirements.
  3. Negative test on a disposable dummy object only — never on a real backup: place a throwaway object in the test
     bucket under the same lifecycle/retention regime, then attempt its deletion using an administrative role
     (e.g., `aws s3 rm s3://<test-bucket>/deletion-test-object`).
  4. Verify that the storage service rejects the delete request with an `AccessDenied` / object locked error, and that
     the dummy object remains until its retention expires (then clean it up through the approved retention path).
- **Expected Result:** Backup storage enforces compliance-mode immutability; deletion attempts by privileged users are blocked.
- **Evidence:** Cloud storage bucket lock configuration JSON exports and rejected delete test command transcripts.
- **Remediation:** Create a dedicated backup bucket with Object Lock enabled at creation time, configure default compliance retention,
  and apply SCPs (Service Control Policies) preventing bucket modification.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SC-28, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-BACKUP-003 Separation of Duties for Backup Governance and Storage Access

- **Requirement:** Access to database backup repositories, lifecycle rules, and retention settings MUST be strictly separated from
  database operational and administrative accounts. Database service accounts and database administrators (DBAs) MUST possess permissions
  strictly to write new backup objects (`PutObject`), but MUST NOT possess permissions to delete (`DeleteObject`, `DeleteObjectVersion`),
  overwrite, or modify retention policies. Backup repository administration MUST be restricted to an independent backup governance team.
- **Security Objective:** Enforce the principle of least privilege and dual control, preventing a compromised database server or rogue
  DBA from destroying the organization's recovery capability.
- **Risk:** Granting database instances full write/delete permissions on backup buckets allows an attacker who achieves command
  execution on the database host to wipe all historical backups using the instance's attached IAM role.
- **Applicability:** All cloud IAM roles, service principals, and operating system accounts interacting with backup storage.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IAM policies and role definitions attached to database instances and DBA credentials.
  2. Verify that permissions granted to database instances are limited strictly to `s3:PutObject` (and `s3:AbortMultipartUpload`).
  3. Confirm that `s3:DeleteObject`, `s3:DeleteObjectVersion`, `s3:PutLifecycleConfiguration`, and `s3:PutBucketPolicy` are explicitly
     denied or absent from the database role.
  4. Attempt to execute an object delete command from the database host using the attached instance profile; verify rejection.
- **Expected Result:** Database instance IAM roles permit object writes strictly; delete and policy modification permissions are absent.
- **Evidence:** IAM policy JSON definitions and terminal output demonstrating blocked deletion attempt from the database host.
- **Remediation:** Restrict database IAM roles to `PutObject` on backup prefix paths; remove all `Delete*` actions and enforce explicit
  bucket policy denies for instance roles.
- **References:** NIST SP 800-53 Rev. 5, AC-6, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-BACKUP-004 Cryptographic Checksum Verification and Archive Integrity

- **Requirement:** Database backup routines MUST calculate and record cryptographic hashes (SHA-256 or native database checksums)
  during backup generation. Backup integrity MUST be verified prior to promoting backup archives to permanent storage or replicating them
  off-site. In addition, backup operations MUST enable page-level checksum verification (e.g., SQL Server `CHECKSUM`, PostgreSQL
  `--check-checksums`, Oracle RMAN block checksums) to detect underlying storage corruption.
- **Security Objective:** Guarantee that backup archives are structurally complete, free from silent bit-rot or block corruption,
  and verified against tampering.
- **Risk:** Creating backups without checksums allows silent filesystem corruption or network transfer errors to produce unrecoverable,
  corrupted backup files that fail during emergency disaster recovery.
- **Applicability:** All database backup processes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup scripts to confirm checksum calculation flags: in SQL Server verify `BACKUP DATABASE ... WITH CHECKSUM`; in Oracle
     verify `SET COMPATIBILITY` and block checksums are active.
  2. For file-based dumps, verify that an accompanying `.sha256` checksum file is generated and stored with the archive.
  3. Execute a verification command on a completed backup (e.g., `RESTORE VERIFYONLY FROM DISK = ... WITH CHECKSUM` in SQL Server,
     or `sha256sum -c backup.tar.gz.sha256`).
  4. Verify that backup tools log successful verification status in backup catalog metadata before completing the job.
- **Expected Result:** Checksums are computed and verified for every backup archive; corrupted blocks trigger immediate job failure.
- **Evidence:** Backup execution logs showing checksum validation, `.sha256` manifest files, and verification command transcripts.
- **Remediation:** Add `WITH CHECKSUM` to all backup scripts, update custom backup wrappers to generate SHA-256 manifests, and configure
  alerting on checksum mismatch errors.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-BACKUP-005 Automated Scheduled Restoration Testing and RTO/RPO Drills

- **Requirement:** Organizations MUST implement automated, scheduled restoration testing pipelines that validate the recoverability of
  database backups into isolated staging or sandbox environments at least monthly. The automated drill MUST restore the latest full and
  transaction log backups, execute database consistency checks (`DBCC CHECKDB`, `VACUUM FULL`, `pg_amcheck`), measure total elapsed
  recovery time against documented RTO targets, and confirm zero data loss against documented RPO thresholds.
- **Security Objective:** Provide empirical proof that backup archives can be successfully restored within required business operational
  time limits.
- **Risk:** Untested backups frequently fail during real disaster recovery scenarios due to missing transaction log sequences, encryption
  key mismatches, insufficient target storage, or incompatibilities in target database patch levels.
- **Applicability:** All production database backup archives.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review automated restore testing pipeline configurations (e.g., Jenkins/GitHub Actions workflow, AWS Backup restore testing,
     custom scheduled restore workers).
  2. Inspect the latest automated restore execution report: confirm successful restoration of full and incremental backups within the last
     30 days.
  3. Verify that post-restore consistency verification commands executed cleanly with zero integrity errors reported.
  4. Verify that measured recovery time (RTO) and point of recovery (RPO) are logged and comply with organizational SLA targets.
- **Expected Result:** Automated restore drills execute regularly into sandbox environments with documented consistency verification.
- **Evidence:** Automated restore pipeline logs, database integrity check outputs, and RTO/RPO measurement metrics.
- **Remediation:** Implement an automated scheduled restore pipeline that downloads the latest snapshot, restores to an ephemeral
  database instance, runs consistency checks, and publishes results to engineering dashboards.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-9, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-BACKUP-006 Continuous Transaction Log Archiving and Point-in-Time Recovery (PITR)

- **Requirement:** Production databases processing transactional workloads MUST configure continuous transaction write-ahead log (WAL),
  binary log (binlog), or redo log archiving to support Point-in-Time Recovery (PITR). Log archiving frequency MUST be configured to
  satisfy documented Recovery Point Objectives (e.g., maximum 5 to 15 minutes of data loss). Archived log segments MUST be encrypted,
  checksummed, and streamed continuously to protected, immutable backup storage.
- **Security Objective:** Minimize data loss by enabling granular restoration of the database to any specific second prior to an
  incident, corruption event, or accidental data truncation.
- **Risk:** In the absence of continuous log archiving, restoring from daily full backups results in catastrophic loss of up to 24 hours
  of transactional business records.
- **Applicability:** All production transactional relational database systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, inspect `postgresql.conf` for `archive_mode = on`, `archive_command` (or `archive_library`), and `wal_level = replica`.
  2. In MySQL, verify `log_bin = ON` and `binlog_expire_logs_seconds` / retention policies.
  3. In SQL Server, verify that databases use the `FULL` recovery model (`SELECT recovery_model_desc FROM sys.databases;`) and log backups
     are scheduled every 5-15 minutes.
  4. Inspect the target log archive repository; confirm that log segments are arriving continuously with timestamps
     matching active workloads.
  5. Test a Point-in-Time restore to a specific timestamp 10 minutes prior; confirm database recovery succeeds up to that exact transaction.
- **Expected Result:** Continuous transaction log archiving is active and verified; databases support granular PITR.
- **Evidence:** Database recovery model catalog queries, archiving configuration files, and PITR test execution transcripts.
- **Remediation:** Enable WAL archiving in PostgreSQL (`archive_mode = on`), switch SQL Server databases to `FULL` recovery model and
  schedule frequent log backups, and configure automated log shipping.
- **References:** NIST SP 800-53 Rev. 5, CP-9, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-BACKUP-007 Isolated Cross-Account and Cross-Region Backup Replication

- **Requirement:** Production database backup archives MUST be automatically replicated to a secondary, geographically distinct cloud
  region or isolated secondary data center. In cloud environments, backups MUST be replicated to a dedicated, logically isolated cloud
  account (e.g., a dedicated AWS Backup / Security Vault account) governed by completely separate identity, access, and administrative
  credentials from the primary production account.
- **Security Objective:** Protect critical business data against catastrophic regional cloud outages, physical data center destruction,
  or total compromise of the primary production cloud account.
- **Risk:** Storing backups exclusively within the same cloud account or physical region leaves the organization vulnerable to total data
  loss if an attacker compromises the primary AWS Organization / Azure Tenant or if a major regional catastrophe strikes.
- **Applicability:** All business-critical and enterprise production databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup replication rules in cloud consoles or backup appliance manifests (e.g., AWS Backup cross-account/cross-region copy).
  2. Verify that the destination backup vault resides in a distinct cloud account and separate geographic region (e.g., primary in
     `us-east-1`, replica in `us-west-2` under Account B).
  3. Verify that the destination account enforces independent KMS keys, IAM policies, and root account controls.
  4. Inspect destination repository metrics to confirm successful, continuous receipt of replicated backup snapshots.
- **Expected Result:** Database backups are automatically copied to an isolated secondary account and distinct geographic region.
- **Evidence:** Cross-account backup replication rule manifests, destination bucket inventory listings, and replication audit logs.
- **Remediation:** Configure automated cross-account and cross-region backup replication using native cloud backup services (e.g.,
  AWS Backup Vault Sharing and Cross-Account Copy) with independent destination KMS keys.
- **References:** NIST SP 800-53 Rev. 5, CP-6, CP-7, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-BACKUP-001 | Mandatory Native Encryption of All Database Backup Archives | Required | NOT-TESTED | | | | |
| DB-BACKUP-002 | Immutable and Write-Once (WORM) Storage Enforcement | Required | NOT-TESTED | | | | |
| DB-BACKUP-003 | Separation of Duties for Backup Governance and Storage Access | Required | NOT-TESTED | | | | |
| DB-BACKUP-004 | Cryptographic Checksum Verification and Archive Integrity | Required | NOT-TESTED | | | | |
| DB-BACKUP-005 | Automated Scheduled Restoration Testing and RTO/RPO Drills | Required | NOT-TESTED | | | | |
| DB-BACKUP-006 | Continuous Transaction Log Archiving and Point-in-Time Recovery (PITR) | Required | NOT-TESTED | | | | |
| DB-BACKUP-007 | Isolated Cross-Account and Cross-Region Backup Replication | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [encryption-at-rest.md](encryption-at-rest.md) (`DB-ENCREST`)
- [`database-auditing.md`](database-auditing.md) (`DB-AUDIT`)
- [`database-availability-resilience.md`](database-availability-resilience.md) (`DB-AVAIL`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
