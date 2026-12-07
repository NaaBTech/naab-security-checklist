# Backup Integrity Verification Checklist

## Metadata

- **Checklist ID:** BDR-INTEGRITY
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Backup repositories, archive streams, databases, incremental backup chains, and malware inspection zones
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A backup job returning exit code zero does not guarantee the stored payload is readable, logically consistent, free of silent bit rot,
or uninfected by dormant malware. Undetected corruption in incremental backup chains, truncated database dumps, or poisoned recovery
points routinely turns an anticipated recovery into permanent data loss or rapid re-infection.

This checklist defines requirements for cryptographic checksum verification, manifest signing, automated storage scrubbing, database
logical consistency validation, incremental chain completeness checks, and out-of-band malware inspection of backup snapshots.

## 2. Scope

**In scope**

- Cryptographic checksum generation and verification (`BDR-INTEGRITY-001`)
- Digital signature verification of backup manifests (`BDR-INTEGRITY-002`)
- Periodic automated bit-rot and storage scrubbing (`BDR-INTEGRITY-003`)
- Database logical consistency validation post-backup (`BDR-INTEGRITY-004`)
- Incremental chain and synthetic full completeness checks (`BDR-INTEGRITY-005`)
- Malware and anomaly inspection of backup snapshots (`BDR-INTEGRITY-006`)

**Out of scope**

- End-to-end live restore drills and sandbox teardown (see [Restore Testing](restore-testing.md)).
- Encryption at rest and key management (see [Backup Encryption](backup-encryption.md)).
- Clean-room eradication workflows during active incidents (see [Ransomware Recovery](ransomware-recovery.md)).

## 3. Applicability

This checklist applies to all backup archives, storage pools, database backups, incremental snapshot chains, and recovery catalogs across
on-premises and cloud environments.

## 4. Prerequisites

- **Access required:** Read-only access to backup verification job histories, storage scrubbing logs, database consistency test outputs,
  and out-of-band malware scanner reports.
- **Permissions:** Security auditor or backup verification viewer permissions without ability to bypass integrity checks or alter
  manifests.
- **Preparation:** Identify backup repository formats, incremental chain policies, database platforms, and malware scanning pipelines
  prior to inspection.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the infrastructure and data owners, and must
  not extend beyond the agreed scope.

### Verification safety

- Reviewing checksum verification reports, storage scrub logs, synthetic full logs, and malware scan summaries is passive and safe.
- Executing ad-hoc repository scrubs or database consistency checks (`DBCC CHECKDB`, `pg_verifybackup`) MUST run against backup copies in
  an isolated verification host, never against live production storage I/O during peak windows.

## 5. Security Checklist

### BDR-INTEGRITY-001 Cryptographic Checksum Generation and Verification

- **Requirement:** Backup pipelines MUST compute cryptographic hashes (SHA-256 or stronger, or authenticated encryption tags) at backup
  creation time and verify archive and block-level digests automatically after offsite transfer and immediately prior to restoration.
- **Security Objective:** Detect bit-level corruption, partial writes, or network truncation before corrupted archives replace healthy
  older backups.
- **Risk:** Without end-to-end cryptographic checksums, silent transfer truncation or storage media corruption goes unnoticed until
  restoration fails during an outage.
- **Applicability:** All backup jobs, archive transfers, and cloud/offsite replication pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup tool configurations (such as Restic, Borg, Veeam SureBackup/health checks, or S3 checksum settings) to confirm
     SHA-256 or BLAKE2/BLAKE3 checksum generation and post-transfer verification are enabled.
  2. Query recent repository integrity check logs to confirm automated verification runs after replication:

     ```bash
     restic check --read-data-subset=10%
     ```

  3. Confirm checksum mismatches trigger immediate operational alerts and automatic quarantine or re-replication of affected chunks.
- **Expected Result:** Cryptographic digests are generated at backup creation, verified after replication, and alert immediately on any
  checksum mismatch.
- **Evidence:** Backup integrity check logs, repository configuration files, and alerting rule definitions for checksum failures.
- **Remediation:** Enable SHA-256 checksum generation and automated post-transfer verification across all backup jobs and alert on any
  hash mismatch.
- **References:** NIST SP 800-53 Rev. 5, SI-7, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.DS-02 — <https://www.nist.gov/cyberframework>

### BDR-INTEGRITY-002 Digital Signature Verification of Backup Manifests

- **Requirement:** Backup manifests, recovery catalogs, and critical system configuration bundles MUST be digitally signed or
  HMAC-authenticated using protected keys so unauthorized modifications to recovery metadata are detected prior to restore.
- **Security Objective:** Prevent attackers from tampering with backup manifests to omit critical files, swap malicious payloads, or
  misdirect restoration paths.
- **Risk:** If an adversary alters an unsigned backup manifest or catalog index, automated restores can silently restore tampered binaries
  or skip critical datasets.
- **Applicability:** Automated infrastructure backups, configuration archives, and manifest-driven backup platforms.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup manifest generation and verification scripts or enterprise backup metadata integrity settings.
  2. Verify that manifest signing keys are stored separately from the target backup repository (HSM, KMS, or isolated signing key store).
  3. Confirm restore workflows validate manifest signatures and abort restoration upon signature verification failure.
- **Expected Result:** Backup manifests carry valid cryptographic signatures or MACs verified against separated keys before restoration
  proceeds.
- **Evidence:** Manifest signing configurations, sample verified signature outputs, and restore pre-flight failure tests.
- **Remediation:** Implement detached signature or KMS-backed HMAC verification on backup manifests and enforce fail-closed verification
  during restores.
- **References:** NIST SP 800-53 Rev. 5, SI-7, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V11.3.3 — <https://asvs.owasp.org/>

### BDR-INTEGRITY-003 Periodic Automated Bit-Rot and Storage Scrubbing

- **Requirement:** Backup storage pools and repositories MUST run scheduled background scrubbing and block-level verification (such as
  ZFS scrub, RAID patrol reads, or repository `check` sweeps) at least monthly to detect latent sector errors and silent data corruption.
- **Security Objective:** Identify and heal silent media degradation early while redundant parity or offsite replicas are still healthy.
- **Risk:** Latent disk corruption or bit rot in archival storage can silently render historical recovery points unreadable months after
  creation.
- **Applicability:** All on-premises NAS/SAN backup repositories, ZFS/Btrfs pools, tape libraries, and object backup caches.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect storage pool and backup repository maintenance schedules for recurring scrub or repository-check jobs.
  2. Query the latest scrub status and error counters on backup storage appliances:

     ```bash
     zpool status -x
     ```

  3. Verify that scrub completion events and any repaired or uncorrectable block errors are logged and alerted.
- **Expected Result:** Scheduled storage scrubbing runs at least monthly with zero unaddressed checksum or read errors reported.
- **Evidence:** Storage scrub schedule configurations, `zpool status` or RAID patrol logs, and scrub completion history.
- **Remediation:** Schedule automated monthly storage scrubs and repository integrity sweeps, replace degraded drives immediately, and
  re-seed damaged blocks from healthy replicas.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-INTEGRITY-004 Database Logical Consistency Validation Post-Backup

- **Requirement:** Backups of relational and NoSQL databases MUST undergo automated logical consistency verification (such as
  `pg_verifybackup`, `DBCC CHECKDB` on restored staging copies, or `innochecksum`) on a scheduled cadence to verify structural and
  transactional integrity.
- **Security Objective:** Detect logical database corruption, index damage, or missing write-ahead log segments before backup retention
  ages out healthy predecessors.
- **Risk:** A database dump or snapshot can copy corrupt B-tree pages cleanly at the block level, resulting in a backup that mounts but
  fails queries or crashes upon recovery.
- **Applicability:** All production relational and NoSQL database backups.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review automated verification pipelines for production database engines (PostgreSQL, SQL Server, MySQL, Oracle, MongoDB).
  2. Inspect recent execution logs of native backup verification tools run against backed-up copies:

     ```bash
     pg_verifybackup /var/backups/postgres/latest-basebackup
     ```

  3. Verify zero unaddressed consistency errors and confirm failures trigger immediate backup team alerts.
- **Expected Result:** Scheduled post-backup consistency checks execute against restored or staged database backups and confirm zero
  structural or WAL chain errors.
- **Evidence:** Output logs from `pg_verifybackup`, `DBCC CHECKDB`, or equivalent engine-native verification tools.
- **Remediation:** Integrate automated database consistency checks into isolated post-backup verification jobs and configure alerts for
  any structural error.
- **References:** NIST SP 800-53 Rev. 5, CP-9(1), SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 11.5 — <https://www.cisecurity.org/controls>

### BDR-INTEGRITY-005 Incremental Chain and Synthetic Full Completeness Checks

- **Requirement:** Backup systems utilizing incremental or differential chains MUST continuously validate parent-child chain completeness,
  cap maximum incremental chain length, and generate periodic synthetic or active full backups to prevent single-link breakage.
- **Security Objective:** Ensure missing or corrupted incremental segments never invalidate an entire chain of subsequent recovery points.
- **Risk:** Unbounded incremental chains fail completely if a single intermediate incremental file is lost or corrupted, destroying weeks
  of recovery history.
- **Applicability:** All incremental, forever-incremental, and differential backup policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup job policies to verify maximum incremental chain lengths (for example, weekly or biweekly synthetic/active full
     consolidations).
  2. Query backup health check logs confirming parent-child dependency linkage and absence of orphaned or broken incremental points.
  3. Confirm automated alerts trigger if a scheduled full consolidation fails or is deferred.
- **Expected Result:** Incremental chains are bounded by regular full or synthetic full consolidations, and automated dependency checks
  confirm unbroken chains.
- **Evidence:** Backup chain policy definitions, synthetic full job logs, and dependency validation reports.
- **Remediation:** Enforce periodic full or synthetic full backups to cap chain depth and enable automated chain dependency verification.
- **References:** NIST SP 800-53 Rev. 5, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-INTEGRITY-006 Malware and Anomaly Inspection of Backup Snapshots

- **Requirement:** Critical backup snapshots MUST undergo out-of-band malware scanning and structural anomaly inspection (detecting
  unexpected file encryption rates, high-entropy bursts, or mass extension changes) inside an isolated inspection zone before being
  marked clean for recovery.
- **Security Objective:** Identify dormant malware, webshells, or early ransomware encryption inside backups so operators know which
  snapshots are clean prior to restoration.
- **Risk:** Restoring uninspected snapshots taken after initial compromise reintroduces adversary backdoors or partially encrypted files
  directly back into production.
- **Applicability:** Critical VM images, file servers, Kubernetes persistent volumes, and cloud snapshots.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup platform security analytics or out-of-band scanning pipelines (such as AWS GuardDuty Malware Protection for Backups
     or isolated mounted-snapshot AV/YARA scans).
  2. Verify that backup entropy/change-rate anomaly detection thresholds are active and forward detections to the SIEM/SOC.
  3. Confirm snapshots flagged with malware or suspicious encryption spikes are tagged as infected rather than promoted as clean
     restore candidates.
- **Expected Result:** Out-of-band malware and anomaly scanning runs on critical backup snapshots, tagging compromised recovery points and
  alerting security operations.
- **Evidence:** Backup malware scan logs, anomaly threshold configurations, and sample SIEM alert rules for suspicious backup entropy.
- **Remediation:** Deploy out-of-band snapshot malware scanning and change-rate anomaly monitoring integrated with SOC alerting and
  snapshot clean/infected tagging.
- **References:** NIST SP 800-53 Rev. 5, SI-3, SI-4, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.CM-09 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-INTEGRITY-001 | Cryptographic Checksum Generation and Verification | Required | `NOT-TESTED` | | | | |
| BDR-INTEGRITY-002 | Digital Signature Verification of Backup Manifests | Recommended | `NOT-TESTED` | | | | |
| BDR-INTEGRITY-003 | Periodic Automated Bit-Rot and Storage Scrubbing | Required | `NOT-TESTED` | | | | |
| BDR-INTEGRITY-004 | Database Logical Consistency Validation Post-Backup | Required | `NOT-TESTED` | | | | |
| BDR-INTEGRITY-005 | Incremental Chain and Synthetic Full Completeness Checks | Required | `NOT-TESTED` | | | | |
| BDR-INTEGRITY-006 | Malware and Anomaly Inspection of Backup Snapshots | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0), CP-9, SI-3, SI-4, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0), V11.3.3 — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
