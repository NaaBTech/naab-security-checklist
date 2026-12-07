# Log Integrity Checklist

## Metadata

- **Checklist ID:** LOG-INTEGRITY
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Central log archives, SIEM storage tiers, cloud audit buckets, and forensic evidence stores
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Centralized log availability alone does not guarantee forensic trustworthiness: if an attacker, rogue administrator, or malfunctioning
process can rewrite, truncate, or selectively delete stored records, the logs cannot support incident investigation or legal proceedings.
Protecting log integrity requires immutability at rest, cryptographic verification of sequence and content, separation of administrative
duties, and immediate alerting on tampering attempts.

This checklist specifies controls for write-once append-only log storage, cryptographic chaining and digest signing, sequence gap detection,
administrative separation, tamper alerting, and offline forensic verification. It aligns with NIST SP 800-53 Rev. 5 AU-9 and AU-9(3), OWASP
ASVS v5.0.0 V16.4.2, and NIST SP 800-92.

## 2. Scope

**In scope**

- Immutable Append-Only Log Storage Enforcement (`LOG-INTEGRITY-001`)
- Cryptographic Log Chaining and Periodic Hash Signing (`LOG-INTEGRITY-002`)
- Sequence Numbering and Missing Log Gap Detection (`LOG-INTEGRITY-003`)
- Separation of Log Production from Storage Administration (`LOG-INTEGRITY-004`)
- Log Tampering and Audit Service Stop Alerting (`LOG-INTEGRITY-005`)
- Offline Integrity Verification for Forensic Log Exports (`LOG-INTEGRITY-006`)

**Out of scope**

- Transport encryption between producers and collectors (see [Centralized Logging](centralized-logging.md)).
- User-facing query access controls and PII masking (see [Log Access Control](log-access-control.md)).
- Retention schedules and legal hold expiration rules (see [Log Retention](log-retention.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All centralized log archives, cloud object-storage audit buckets, and SIEM cold/warm storage tiers.
- High-assurance, regulated, and forensic-grade workloads requiring tamper-evident log chains and independent offline verification.
- All production systems whose audit logs must remain credible under insider threat or full administrative compromise scenarios.

## 4. Prerequisites

- **Access required:** Read-only access to archive storage configurations (object-lock policies, WORM settings), SIEM storage IAM policies,
  digest/signing service configs, and integrity alert rules.
- **Permissions:** Cloud/storage security auditor and SIEM read-only administrative permissions.
- **Preparation:** Identify all authoritative log storage buckets, SIEM indices, and cryptographic log-signing keys in scope.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting storage lock policies, IAM roles, digest files, and sequence reports is passive and safe in production.
- Negative deletion or overwrite tests against immutable buckets MUST only target dedicated non-production test objects or staging buckets
  that can expire safely, because production Compliance-mode locks cannot be removed early.

## 5. Security Checklist

### LOG-INTEGRITY-001 Immutable Append-Only Log Storage Enforcement

- **Requirement:** Authoritative log archives MUST enforce write-once-read-many (WORM) or append-only immutability controls (such as cloud
  object lock in Compliance or locked Governance mode, or hardware/storage-level append-only volumes) so stored records cannot be
  modified or
  deleted prior to retention expiry.
- **Security Objective:** Prevent post-incident alteration or deletion of archived security logs even by privileged storage operators.
- **Risk:** Mutable log buckets allow attackers or compromised cloud administrators to purge audit trails immediately after an intrusion,
  destroying forensic evidence.
- **Applicability:** All authoritative log archives, cloud audit trail buckets, and SIEM archive tiers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud bucket or storage volume immutability configuration (e.g., S3 Object Lock, Azure Immutable Blob Policy, GCS Bucket Lock).
  2. Verify the lock is active in Compliance mode (or locked retention policy) with a minimum lock duration matching policy.

     ```bash
     aws s3api get-object-lock-configuration --bucket org-security-logs-archive
     ```

  3. Confirm no bucket lifecycle rule or administrative policy permits early lock bypass.
- **Expected Result:** Authoritative log storage enforces active, locked WORM/append-only immutability across all archived log objects.
- **Evidence:** Cloud object-lock policy JSON output and storage volume immutability status records.
- **Remediation:** Enable Bucket/Object Lock on new or migrated log archive storage, attach default retention locks matching policy, and
  remove deletion permissions from operational roles.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-INTEGRITY-002 Cryptographic Log Chaining and Periodic Hash Signing

- **Requirement:** High-assurance audit stores and cloud audit trails MUST generate cryptographic hash chains or periodically signed digest
  manifests (using SHA-256 or stronger and asymmetric signatures or HMACs stored separately) so any single-record edit, insertion, or
  omission is mathematically detectable.
- **Security Objective:** Provide cryptographic tamper evidence across archived log batches independent of storage-layer permissions.
- **Risk:** Without cryptographic digests or chaining, subtle alterations to log files or replayed exports cannot be detected reliably
  during
  external audits or litigation.
- **Applicability:** Regulated workloads, cloud control-plane audit trails, and forensic-grade centralized log archives.
- **Priority:** Advanced
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify log-file integrity validation and digest generation are enabled on cloud audit trails and archive pipelines.
  2. Run the platform's cryptographic digest validation utility across a sampled 24-hour archive window.

     ```bash
     aws cloudtrail validate-logs --trail-arn arn:aws:cloudtrail:us-east-1:123456789012:trail/org-trail --start-time 2026-12-06T00:00:00Z
     ```

  3. Confirm signing keys are stored in a dedicated KMS/HSM separate from log writers.
- **Expected Result:** Cryptographic digest validation completes with zero invalid or missing digest files and verifies all sampled log
  batches.
- **Evidence:** Trail/archive validation configuration and CLI verification output showing 100% valid digest signatures.
- **Remediation:** Enable built-in log-file validation (e.g., CloudTrail log validation, systemd sealed logs, or periodic KMS-signed SHA-256
  manifest jobs) and segregate signing keys from log storage accounts.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9(3), AU-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>

### LOG-INTEGRITY-003 Sequence Numbering and Missing Log Gap Detection

- **Requirement:** Audit generators and ingestion pipelines MUST assign monotonically increasing sequence identifiers per producer
  stream and
  run automated continuity checks to detect missing sequence ranges, truncated files, or unexpected log gaps.
- **Security Objective:** Identify selective record suppression or mid-stream log dropping even when remaining logs appear syntactically
  valid.
- **Risk:** Attackers who intercept or suppress individual events between generation and archival leave no syntax errors; only sequence gap
  detection exposes deleted records.
- **Applicability:** All audit-generating hosts, security appliances, and central log ingestion pipelines.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect audit records from representative sources (e.g., Linux `auditd` `msg=audit(ts:serial)`, Windows `EventRecordID`, or application
     stream sequence IDs) to verify monotonic sequence fields exist.
  2. Review SIEM scheduled gap-detection queries checking for non-contiguous sequence IDs per host or stream.
  3. Inspect recent gap-detection job runs and confirm detected gaps (excluding normal reboots) generated investigation alerts.
- **Expected Result:** Monotonic sequence numbers are preserved end-to-end, and automated continuity checks alert on unexpected gaps.
- **Evidence:** Sample records containing sequence identifiers, scheduled gap-detection query logic, and recent job output.
- **Remediation:** Enable monotonic sequence tagging in log forwarders or application loggers and deploy scheduled SIEM continuity queries
  to flag unexpected gaps per stream.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-INTEGRITY-004 Separation of Log Production from Storage Administration

- **Requirement:** Log storage accounts, immutable archive vaults, and SIEM administrative planes MUST reside in dedicated security
  accounts or administrative domains separated from workload owners, developers, and general infrastructure administrators.
- **Security Objective:** Eliminate single-domain compromise paths where infrastructure administrators can disable logging and delete stored
  evidence simultaneously.
- **Risk:** Hosting log archives in the same cloud account or AD/IAM administrative boundary as application servers lets a compromised ops
  account erase both local and central logs.
- **Applicability:** All cloud, hybrid, and on-premises environments operating centralized log storage.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review cloud organization hierarchy, IAM role trust policies, and administrative group memberships for log archive accounts and SIEM
     infrastructure.
  2. Verify that production workload admins, developers, and root/OrgAdmin automation roles lack `DeleteObject`, `PutBucketPolicy`, or
     retention-override permissions on the log archive.
  3. Confirm cross-account log delivery uses a restricted write-only bucket policy or service role.
- **Expected Result:** Log archive administration is strictly isolated in a dedicated security domain, and workload admins cannot alter
  storage policies or delete archived logs.
- **Evidence:** Cloud organization account map, storage bucket IAM policy, and privileged group membership listings.
- **Remediation:** Provision a dedicated security log archive account/subscription, migrate authoritative log buckets into it, and enforce
  deny-delete service control policies across all accounts.
- **References:** OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9, AC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-INTEGRITY-005 Log Tampering and Audit Service Stop Alerting

- **Requirement:** Security monitoring MUST generate high-priority alerts immediately upon detecting audit service termination, log daemon
  reconfiguration, local log clearing (`wevtutil cl`, `rm /var/log/*`, CloudTrail `StopLogging`), or failed write attempts against
  immutable log archives.
- **Security Objective:** Detect anti-forensic defense evasion attempts in real time as intrusions unfold.
- **Risk:** Clearing local logs or stopping audit agents is a standard attacker post-exploitation technique; without immediate alerting,
  adversaries erase traces before analysts notice.
- **Applicability:** All monitored hosts, cloud control planes, and central log archive buckets.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SIEM detection catalog for rules covering OS audit clear/stop events (Windows Event IDs 1102/104, Linux `auditd` stop/rule
     changes) and cloud trail stop/delete API calls.
  2. Verify cloud storage access-denied or delete-attempt events on log buckets route to high-severity alerts.
  3. In staging, restart or modify a test host's audit daemon and verify the tamper/stop alert fires within the configured SLA.
- **Expected Result:** All log-clearing, service-stop, and archive-delete attempts generate high-severity alerts within minutes of
  occurrence.
- **Evidence:** SIEM tamper-detection rule definitions and staging alert firing records.
- **Remediation:** Author and deploy high-priority SIEM rules for audit service stops, local log-clearing commands, and storage delete
  denials, linked to immediate SOC escalation.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

### LOG-INTEGRITY-006 Offline Integrity Verification for Forensic Log Exports

- **Requirement:** Log exports extracted for incident response, legal discovery, or external audit MUST undergo documented integrity hashing
  at export time and support independent offline verification against archived cryptographic manifests or immutable storage checksums.
- **Security Objective:** Preserve chain of custody and evidentiary admissibility when logs leave the SIEM or archive platform.
- **Risk:** Unhashed forensic log exports can be challenged as altered during transit or analyst handling, undermining legal and regulatory
  proceedings.
- **Applicability:** All incident response teams, forensic investigators, and compliance export workflows.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the incident response and audit-export standard operating procedure for forensic log extraction.
  2. Inspect a recent forensic or compliance log export bundle to confirm SHA-256 checksums, export timestamps, and operator
     chain-of-custody
     records were recorded.
  3. Recompute the export bundle's SHA-256 hash offline and compare against the recorded manifest and original archive object ETag/checksum.

     ```bash
     sha256sum -c forensic-log-export-20261206.tar.zst.sha256
     ```

- **Expected Result:** Forensic log exports include verifiable SHA-256 manifests and chain-of-custody records matching authoritative archive
  checksums.
- **Evidence:** Forensic export SOP excerpt, chain-of-custody log, and offline `sha256sum` verification output.
- **Remediation:** Standardize forensic export scripts to compute and sign SHA-256 manifests automatically upon extraction and record
  exports
  in an immutable evidence log.
- **References:** NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-61 Rev. 3, RS.AN — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9, AU-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-INTEGRITY-001 | Immutable Append-Only Log Storage Enforcement | Required | `NOT-TESTED` | | | | |
| LOG-INTEGRITY-002 | Cryptographic Log Chaining and Periodic Hash Signing | Advanced | `NOT-TESTED` | | | | |
| LOG-INTEGRITY-003 | Sequence Numbering and Missing Log Gap Detection | Recommended | `NOT-TESTED` | | | | |
| LOG-INTEGRITY-004 | Separation of Log Production from Storage Administration | Required | `NOT-TESTED` | | | | |
| LOG-INTEGRITY-005 | Log Tampering and Audit Service Stop Alerting | Required | `NOT-TESTED` | | | | |
| LOG-INTEGRITY-006 | Offline Integrity Verification for Forensic Log Exports | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-9, AU-9(3), AU-10, AC-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 (2025), A09 Security Logging and Alerting Failures — <https://top10.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
