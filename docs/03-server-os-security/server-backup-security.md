# Server Backup Security

## Metadata

- **Checklist ID:** SRV-BACKUP
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every server in the environment, regardless of operating system or role
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A backup is the recovery path for every other control. When every other control fails,
the backup is what remains. It is also the control that is most often assumed to work
and least often tested, and the one whose failure is discovered only when it is needed.

This checklist states the universal requirements. The platform-specific implementation
— the backup tool, the encryption mechanism, the schedule — is held in the technology
profiles.

## 2. Scope

**In scope**

- The encryption of backups and the protection of the keys
- The isolation of the backup from the host it protects
- The verification that backups can be restored
- The integrity of the backup
- The protection of credentials stored in backups
- The access control on the backup store
- The monitoring of the backup capability

**Out of scope**

- The network path to the backup store — see
  [02 · Network Security](../02-network-security/index.md)
- The host firewall — see
  Linux Firewall Security and
  Windows Firewall Security
- The full disaster recovery process — see
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md)

## 3. Applicability

Every control applies to every server. A server whose data is backed up only as part of a
platform-level backup — a virtual machine snapshot, a cloud-native backup — records the
controls its platform cannot satisfy as not applicable with a written justification, and
the residual risk is recorded.

## 4. Prerequisites

- **Access required:** the backup configuration, the encryption configuration, the
  restore test records, and the access control on the backup store.
- **Permissions:** administrative privilege on every in-scope server and on the
  backup store.
- **Preparation:** record the backup tool, the schedule, the retention period, and the
  destination for each server.
- **Authorisation:** all verification procedures are passive. A restore test is an
  **active** check that requires written authorisation, a maintenance window and a
  named owner.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| SRV-BACKUP-001 … SRV-BACKUP-007 | Passive configuration and record review | No |
| (restore test) | Active | Yes — requires a maintenance window |

No control in this checklist performs a restore or modifies a backup. The restore test,
where it is required, is performed as a separate operational activity with its own
authorisation.

## 5. Security Checklist

### SRV-BACKUP-001 Backups Are Encrypted

- **Requirement:** Every backup is encrypted with a key that is not stored on the host
  that is backed up, and the encryption is verified to be in effect by inspecting the
  backup rather than by trusting the configuration.
- **Security Objective:** A backup that is stolen does not yield the data it contains.
- **Risk:** A backup is a copy of the data, and it is usually stored somewhere less
  protected than the original. An unencrypted backup on a network share, a removable
  drive or a cloud bucket is a data breach waiting for the first person who finds it.
- **Applicability:** Applies to every server. A server whose backups are encrypted by
  the platform's own mechanism records the equivalent mechanism.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the encryption configuration of the backup tool, and that the key is
     stored outside the host being backed up.
  2. Confirm that the key is not recoverable from the host, from the backup tool's
     configuration, or from the backup itself.
  3. Verify the encryption by inspecting the backup. A backup that is encrypted is
     not readable as plaintext; the inspection is performed on the backup file or
     object rather than on the configuration.
  4. Confirm that the encryption algorithm is current, and that the key rotation
     interval is defined.
- **Expected Result:** Every backup is encrypted with a key held outside the host, and
  the encryption is verified by inspection.
- **Evidence:** The backup tool configuration, the key storage configuration, and the
  inspection result.
- **Remediation:** Enable encryption on the backup tool, move the key to a store
  outside the host, and verify by inspection. Rotating the key requires that the
  existing backups can still be restored with the previous key, so plan the rotation
  as a change with a rollback.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-57 Part 1 Rev. 5,
  Recommendation for Key Management: Part 1 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### SRV-BACKUP-002 The Backup Is Isolated From the Host It Protects

- **Requirement:** The backup store is not reachable from the host through the same
  credential, the same account or the same network path that the host uses for its own
  operation, and a compromise of the host does not yield the ability to read, modify or
  delete the backups.
- **Security Objective:** A compromised host cannot destroy the recovery path.
- **Risk:** A backup that is stored on a share the host can write to, or that is
  managed by an account whose credential is on the host, is a backup that the
  attacker can delete. Ransomware's first action is to delete the backups; a backup
  that is reachable from the host is a backup that is deleted.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the credential used to write the backup, and confirm that it is not an
     account that exists on the host or that shares a credential with the host.
  2. Confirm that the host cannot read, modify or delete the backups, and that the
     account that manages the backups is not an account on the host.
  3. Confirm that the network path to the backup store is separate from the path the
     host uses for its operation, and that the store is not reachable from the host's
     own segment.
  4. Confirm that the backup store's access control restricts write access to the
     backup service and read access to the restore service, and that the two are
     separate.
- **Expected Result:** The host cannot read, modify or delete its own backups, and the
  store is reachable only by the backup service.
- **Evidence:** The credential configuration, the network path, and the access
  control on the store.
- **Remediation:** Move the backup to a store that the host cannot reach, and use a
  dedicated account for the backup service that does not exist on the host. Apply the
  change with a rollback, because the backup will fail until the new credential and
  path are in place.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  CP-9, System Backup — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-BACKUP-003 Backups Are Tested by Restore

- **Requirement:** Every backup is tested by a restore at a defined interval, and the
  restore test is performed by a person who did not take the backup, and the result
  is recorded.
- **Security Objective:** The backup is known to be restorable.
- **Risk:** A backup that has never been restored is a backup whose restorability is
  an assumption. The failure modes — a corrupt backup, a missing key, a changed
  format, a dependency that no longer exists — are invisible until the restore is
  attempted.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a restore test is performed at a defined interval, and that the
     interval is recorded.
  2. Confirm that the test is performed by a person who did not take the backup.
  3. Confirm that the test restores to a different host or a different location, so
     that the test does not overwrite the production data.
  4. Confirm that the result is recorded, with the date, the tester and the outcome.
  5. Confirm that a test that fails is treated as a finding and is not repeated
     until it passes.
- **Expected Result:** The backup is tested by restore on a defined cycle, by an
  independent person, and the result is recorded.
- **Evidence:** The restore test procedure, the test records, and the identity of the
  tester.
- **Remediation:** Schedule the restore test with a named owner and a defined
  interval, and require a recorded result. Where a restore test is impractical
  because of the size of the data, perform a partial restore of a representative
  subset and record the scope.
- **References:** NIST SP 800-53 Rev. 5, CP-4, Contingency Plan Testing —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, CP-9,
  System Backup — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-BACKUP-004 The Integrity of the Backup Is Verified

- **Requirement:** The integrity of the backup is verified after it is taken, by a
  mechanism that detects modification or corruption, and the integrity check is
  recorded.
- **Security Objective:** A backup that has been altered is detected.
- **Risk:** A backup that is not integrity-checked is a backup whose corruption is
  discovered only when the restore fails. A backup that is modified by an attacker
  and then restored is the attack's delivery mechanism.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the integrity mechanism of the backup tool — a hash, a checksum, or a
     cryptographic signature — and that it is recorded in the backup metadata.
  2. Confirm that the integrity check runs automatically after the backup is taken,
     and that the result is recorded.
  3. Confirm that a failed integrity check produces an alert and is treated as a
     finding.
  4. Confirm that the integrity check is verified independently, by recomputing the
     hash on a different host where the backup tool supports it.
- **Expected Result:** The integrity of every backup is verified and recorded, and a
  failure is alerted.
- **Evidence:** The integrity configuration, the integrity records, and the alert
  configuration.
- **Remediation:** Enable the integrity check on the backup tool, and ensure that the
  result is recorded and that a failure alerts. Where the tool does not support
  integrity checking, add a separate step that computes and stores a hash.
- **References:** NIST SP 800-53 Rev. 5, AU-9, Protection of Audit Information —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, SI-7,
  Software, Firmware, and Information Integrity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-BACKUP-005 Credentials Stored in Backups Are Protected

- **Requirement:** The credentials stored in a backup are protected by the same
  controls as the credentials on the live system, and the backup does not expose a
  credential that the live system protects.
- **Security Objective:** A backup does not weaken the credential protection of the
  system it protects.
- **Risk:** A backup taken before a credential was rotated contains the old
  credential. A backup that includes the credential store in a readable form exposes
  it to anyone who can read the backup. The backup becomes the weakest point in the
  credential lifecycle.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the credential inventory for the host, and that the inventory includes
     the credentials stored in the backups.
  2. Confirm that the backup's encryption protects the credentials, and that the
     key is held outside the host.
  3. Confirm that the backup does not expose a credential in a readable form — for
     example, a database dump that includes the credential table in plaintext.
  4. Confirm that the rotation of a credential is followed by a new backup, so that
     the old credential is not retained in the backup store.
- **Expected Result:** The credentials in the backup are protected by the same
  controls as the live system, and a rotated credential is followed by a new backup.
- **Evidence:** The credential inventory, the backup encryption configuration, and
  the backup schedule relative to the rotation schedule.
- **Remediation:** Enable encryption on the backup, protect the credential table in
  the backup, and schedule a backup after every credential rotation. Where a
  credential cannot be protected in the backup, exclude it from the backup and
  record the exclusion.
- **References:** NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-57 Part 1 Rev. 5,
  Recommendation for Key Management: Part 1 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### SRV-BACKUP-006 Access to the Backup Store Is Restricted and Audited

- **Requirement:** Access to the backup store is restricted to the backup service and
  the restore service, each access is audited, and the access control is enforced by
  the store rather than by convention.
- **Security Objective:** The backup store is not a shared resource.
- **Risk:** A backup store that any administrator can read or write to is a store
  that any compromised administrator's credential can read or write to. The store
  holds the most complete copy of the organisation's data, and its access control is
  the control that matters most.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the access control on the backup store, and that it restricts access
     to the backup service and the restore service.
  2. Confirm that access to the store is audited, and that the audit record
     identifies the account, the operation and the outcome.
  3. Confirm that the access control is enforced by the store rather than by the
     host, so that a compromised host cannot alter it.
  4. Confirm that the backup store is not reachable from the segments the host
     serves.
- **Expected Result:** Access to the backup store is restricted to the backup and
  restore services, is audited, and is enforced by the store.
- **Evidence:** The access control on the store, the audit configuration, and the
  network path to the store.
- **Remediation:** Restrict the access control on the store, enable auditing, and
  ensure that the store is not reachable from the host's segments. Apply the change
  with a rollback, because the backup will fail until the new access control is in
  place.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AU-2, Event Logging — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-BACKUP-007 The Backup Capability Is Monitored

- **Requirement:** The backup capability is monitored for failure, for a missed
  backup, for a backup that is smaller than expected, and for a restore test that
  fails, and the monitoring produces an alert.
- **Security Objective:** A backup that is not running is detected.
- **Risk:** A backup that fails silently is a backup that is assumed to be running.
  The failure is usually discovered when the restore is attempted, which is the
  worst moment.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the monitoring rules for the backup capability, and that they cover
     failure, a missed backup, an undersized backup, and a failed restore test.
  2. Confirm that the alerts reach a named destination, and review the alert records
     for the period.
  3. Confirm that the backup store's capacity is monitored, and that the alert
     thresholds are set before the store fills.
  4. Confirm that the monitoring covers every server, and that a server that is added
     triggers a review of the monitoring coverage.
- **Expected Result:** The backup capability is monitored with alerts that are
  triaged.
- **Evidence:** The monitoring rule list, the alert records, and the capacity
  monitoring configuration.
- **Remediation:** Implement the missing monitoring rules, and add a review of the
  monitoring coverage to the change procedure for the backup.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3,
  Incident Response Recommendations and Considerations for Cybersecurity Risk
  Management — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| SRV-BACKUP-001 | Backups Are Encrypted | Required | NOT-TESTED | | | | |
| SRV-BACKUP-002 | The Backup Is Isolated From the Host It Protects | Required | NOT-TESTED | | | | |
| SRV-BACKUP-003 | Backups Are Tested by Restore | Required | NOT-TESTED | | | | |
| SRV-BACKUP-004 | The Integrity of the Backup Is Verified | Required | NOT-TESTED | | | | |
| SRV-BACKUP-005 | Credentials Stored in Backups Are Protected | Required | NOT-TESTED | | | | |
| SRV-BACKUP-006 | Access to the Backup Store Is Restricted and Audited | Required | NOT-TESTED | | | | |
| SRV-BACKUP-007 | The Backup Capability Is Monitored | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-40 Rev. 4, _Guide to Enterprise Patch Management Planning_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
