# Server Logging and Auditing

## Metadata

- **Checklist ID:** SRV-AUDIT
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

A server that is not audited is a server that cannot be investigated. The audit log is
the record of who did what, when, and with what result, and it is the evidence that
survives when the server itself is compromised.

This checklist states the universal requirements — the ones that apply to every server
regardless of platform. The platform-specific implementation of each requirement is
held in the technology profiles, so that the requirement exists once and the
implementation is documented once.

## 2. Scope

**In scope**

- The enabling of the operating system's audit facility
- The retention of the audit records and the protection of the log store
- The forwarding of audit records to a central store
- The auditing of privilege use, object access and account management
- The review of the audit records and the actions that follow

**Out of scope**

- The network path to the log store — see
  [02 · Network Security](../02-network-security/index.md)
- Linux-specific audit implementation — see
  Linux System Services and
  Linux Kernel Security
- Windows-specific event logging — see
  Windows Event Logging
- The SIEM that receives the records — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)

## 3. Applicability

Every control applies to every server. A server that is a single-purpose appliance
records the controls its platform cannot satisfy as not applicable with a written
justification.

## 4. Prerequisites

- **Access required:** the operating system audit configuration, the log retention
  settings, the log forwarding configuration, and the audit review records.
- **Permissions:** administrative privilege on every in-scope server.
- **Preparation:** record the operating system and version of each server, because the
  audit commands are platform specific.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control restarts a service or changes a
configuration value.

## 5. Security Checklist

### SRV-AUDIT-001 The Operating System's Audit Facility Is Enabled

- **Requirement:** The operating system's audit facility is enabled and records the
  security-relevant events of the host: authentication, authorisation, privilege use,
  object access, account management and policy changes.
- **Security Objective:** The host records what happens on it.
- **Risk:** A host without an audit log produces no evidence of what was done to it.
  An attacker who compromises such a host can act without leaving a trace that the
  organisation can find.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the audit facility is enabled. On Linux, `auditctl -s` reports the
     audit state and the enabled flag; the command requires administrative privilege.
     On Windows, `auditpol /get /category:*` reports the audit policy for every
     category; the command requires administrative privilege.
  2. Confirm that the security-relevant categories are audited, and record which
     categories are audited and which are not.
  3. Confirm that the audit facility starts automatically when the host boots.
  4. Confirm that the audit facility cannot be disabled by an unprivileged user.
- **Expected Result:** The audit facility is enabled, the security-relevant categories
  are audited, and the facility starts on boot and cannot be disabled unprivileged.
- **Evidence:** The audit state, the audit policy, the service configuration, and the
  boot-time configuration.
- **Remediation:** Enable the audit facility and the required categories, and ensure
  that the facility starts on boot. Apply the change in a maintenance window, because
  enabling auditing on a host that has never audited before produces a sudden volume
  of records.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-AUDIT-002 Audit Records Are Retained for the Defined Period

- **Requirement:** The audit records are retained on the host for at least the period
  the organisation's investigation and contractual requirements demand, and the
  retention period is recorded.
- **Security Objective:** The record of what happened on the host survives long enough
  to be used.
- **Risk:** An audit log that is overwritten within hours is an audit log that cannot
  support an investigation. The retention period is usually set by the size of the
  log partition rather than by the investigation requirement, and the partition is
  usually set by the default image.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the retention setting. On Linux, the `max_log_file_action` and
     `max_log_file` settings of the audit daemon's configuration, in
     `/etc/audit/auditd.conf`, determine the retention; read access to the
     configuration is required. On Windows, the maximum log size and the retention
     policy of each event log are displayed by `wevtutil gl <logname>` and require
     administrative privilege.
  2. Compare the retention setting against the organisation's investigation
     requirement, and record the requirement.
  3. Confirm that the log store is sized for the retention period, and that the store
     does not fill before the retention period has elapsed.
  4. Confirm that the retention period is recorded and reviewed at a defined interval.
- **Expected Result:** The audit records are retained for at least the required period,
  and the retention period and the storage sizing are recorded.
- **Evidence:** The audit configuration, the storage sizing, and the investigation
  requirement.
- **Remediation:** Increase the log partition or reduce the retention requirement
  honestly, and record the decision. Where the host cannot retain the records for the
  required period, forward them to the central store and retain them there.
- **References:** NIST SP 800-53 Rev. 5, AU-11, Audit Record Retention —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-AUDIT-003 Audit Records Are Forwarded to a Central Store

- **Requirement:** The audit records are forwarded to a central log store over an
  authenticated and encrypted channel, using an account that has no administrative
  privilege on the host, and the forwarding is verified to be operating.
- **Security Objective:** The record of what happened on the host survives the
  compromise of the host.
- **Risk:** An audit log that exists only on the host is deleted by the same
  compromise that makes the log worth reading. A forwarding path that uses an
  administrative account on the host can be disabled by anyone who compromises the
  host.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the forwarding configuration. On Linux, the forwarding is configured in
     the audit daemon's configuration or in the syslog daemon's configuration; on
     Windows, the event log forwarding subscription is configured in Event Viewer or
     by Group Policy.
  2. Confirm that the transport is authenticated and encrypted, and that the
     forwarding account has no administrative privilege on the host.
  3. Confirm that the forwarding is verified to be operating, by checking that records
     from the host appear in the central store.
  4. Confirm that the forwarding covers the categories that are audited, and that no
     category is audited but not forwarded.
- **Expected Result:** The audit records are forwarded over an authenticated and
  encrypted channel, the forwarding account is non-administrative, and the forwarding
  is verified operating.
- **Evidence:** The forwarding configuration, the account's privilege, and a sample
  record received by the central store.
- **Remediation:** Configure the forwarding with a dedicated non-administrative
  account and a protected transport, and verify it by correlating a test event in the
  central store. Apply the change with a rollback, because a misconfigured forwarder
  stops the records from being delivered.
- **References:** NIST SP 800-53 Rev. 5, AU-4, Audit Storage Capacity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-AUDIT-004 Privilege Use Is Audited

- **Requirement:** The use of elevated privilege is audited on the host, and the audit
  record identifies the user, the privilege, the command or action, and the outcome.
- **Security Objective:** Every use of elevated privilege on the host is attributable.
- **Risk:** Privilege use that is not audited cannot be investigated. An attacker
  who obtains elevated privilege on the host can act without leaving a trace that
  identifies them, and the organisation cannot establish after the fact what was done.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that privilege use is audited. On Linux, the audit rules include the
     `execve` syscall with the `euid=0` condition, and the rule is visible in
     `/etc/audit/rules.d/` or by `auditctl -l`; the commands require administrative
     privilege. On Windows, the audit policy category for privilege use is enabled,
     and `auditpol /get /category:"Privilege Use"` reports it.
  2. Confirm that the audit record identifies the user, the privilege, the command or
     action, and the outcome.
  3. Confirm that the audit covers both successful and failed uses of privilege.
  4. Confirm that the audit covers the use of the privilege escalation mechanisms
     specific to the platform — sudo on Linux, User Account Control elevation on
     Windows.
- **Expected Result:** Every use of elevated privilege is audited with the user, the
  privilege, the action and the outcome.
- **Evidence:** The audit rules, the audit policy, and a sample audit record.
- **Remediation:** Add the audit rule or category, and confirm that the record
  contains the required fields. Where the audit produces an unacceptable volume of
  records, tune the scope rather than disabling the audit.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, AC-6,
  Least Privilege — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-AUDIT-005 Object Access Is Audited

- **Requirement:** Access to security-relevant objects on the host — files, directories,
  registry keys, and the objects the platform protects — is audited, and the audit
  covers both successful and failed access.
- **Security Objective:** Access to the host's protected objects is attributable.
- **Risk:** A host that does not audit object access cannot answer the question of
  who read or modified a sensitive file, which is the question that an investigation
  most often asks.
- **Applicability:** Applies to every server. The objects to audit are platform and
  role specific, and are stated in the baseline.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the objects to be audited are defined in the security baseline, and
     that the list includes the system's protected files, directories and registry
     keys.
  2. Confirm that access to those objects is audited. On Linux, the audit rules include
     the file and directory watches, and the rules are visible in
     `/etc/audit/rules.d/`; on Windows, the system access control list on the object
     records the audit, and `Get-Acl <path> | Format-List` displays it. Both
     commands require administrative privilege.
  3. Confirm that the audit covers both successful and failed access.
  4. Confirm that the audit is applied to the objects that are added by the
     organisation, and that the baseline's object list is reviewed when the host's
     role changes.
- **Expected Result:** Access to the security-relevant objects is audited, for both
  success and failure, and the object list is reviewed.
- **Evidence:** The baseline's object list, the audit rules or system access control
  lists, and a sample audit record.
- **Remediation:** Add the audit to the objects that require it, and review the
  object list when the host's role changes. Where the audit produces an unacceptable
  volume, tune the scope to the most sensitive objects rather than disabling it.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, AC-3,
  Access Enforcement — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-AUDIT-006 Account Management Events Are Audited

- **Requirement:** The creation, modification and deletion of accounts and groups, and
  the changes to their privileges and attributes, are audited on the host.
- **Security Objective:** A change to the host's account base is attributable.
- **Risk:** An account that is created without an audit record cannot be attributed
  to a person, and the organisation cannot establish when the account was created or
  by whom. This is the control that makes the account lifecycle auditable.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that account management events are audited. On Linux, the audit rules
     include the account management syscalls, and the rules are visible in
     `/etc/audit/rules.d/`; on Windows, the audit policy category for account
     management is enabled, and `auditpol /get /category:"Account Management"`
     reports it.
  2. Confirm that the audit covers creation, modification and deletion of accounts
     and groups, and changes to their privileges.
  3. Confirm that the audit record identifies the actor, the account affected, the
     change made and the outcome.
  4. Confirm that failed account management attempts are audited.
- **Expected Result:** Every account management event is audited with the actor, the
  account, the change and the outcome.
- **Evidence:** The audit rules or policy, and a sample audit record.
- **Remediation:** Add the audit rule or category, and confirm that the record
  contains the required fields. Where the audit produces an unacceptable volume,
  review the scope before reducing it.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, AC-2,
  Account Management — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-AUDIT-007 The Audit Records Are Protected From Tampering

- **Requirement:** The audit records on the host are protected from modification and
  deletion by any account other than the audit administrator, and the protection is
  enforced by the operating system rather than by convention.
- **Security Objective:** The audit record is trustworthy.
- **Risk:** An audit log that can be modified by the same account that is being
  audited is not evidence. An attacker who compromises the host can remove the record
  of their own activity, and the organisation cannot establish whether the log is
  complete.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the file ownership and permissions of the audit log. On Linux, the audit
     log is at `/var/log/audit/audit.log` and is owned by the audit daemon's user and
     group, with permissions that do not grant write to any other account; `stat -c
     '%a %U %G' /var/log/audit/audit.log` reports the mode and owner. On Windows, the
     security event log is protected by the operating system and is not modifiable by
     any user, including an administrator.
  2. Confirm that the audit log is written to a location that is not writable by the
     service accounts that run on the host.
  3. Confirm that the audit log is forwarded to the central store, so that a host that
     is compromised does not take its audit log with it.
  4. Confirm that the audit daemon's configuration is not modifiable by an
     unprivileged user, and that a change to the audit configuration is itself audited.
- **Expected Result:** The audit records are protected from tampering, are forwarded
  off the host, and changes to the audit configuration are themselves audited.
- **Evidence:** The file ownership and permissions, the forwarding configuration, and
  the audit rule that covers audit configuration changes.
- **Remediation:** Correct the ownership and permissions of the audit log, and ensure
  that the audit configuration is not modifiable by an unprivileged user. Where the
  host cannot protect its own log, forward it to the central store and treat the
  host-local copy as a cache rather than as evidence.
- **References:** NIST SP 800-53 Rev. 5, AU-9, Protection of Audit Information —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-AUDIT-008 The Audit Records Are Reviewed

- **Requirement:** The audit records of each server are reviewed at a defined interval,
  the review produces a recorded outcome, and the review covers at least the
  authentication, privilege use and account management events.
- **Security Objective:** The audit record is read, not only written.
- **Risk:** An audit log that is written and never read is a waste of storage. The
  review is what converts the log into a detection, and the absence of a review is
  the absence of the detection.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a review is performed at a defined interval, and that the interval
     is recorded.
  2. Confirm that the review produces a recorded outcome, and review the outcome
     records for the period.
  3. Confirm that the review covers at least the authentication, privilege use and
     account management events.
  4. Confirm that a finding from the review is followed up, and that the follow-up is
     recorded.
- **Expected Result:** The audit records are reviewed on a defined cycle, the review
  produces a recorded outcome, and findings are followed up.
- **Evidence:** The review procedure, the review records, and the follow-up records.
- **Remediation:** Schedule the review with a named owner and a defined interval, and
  require a recorded outcome for each review. Where the volume of records makes manual
  review impractical, apply a filter or a correlation rule and record the filter.
- **References:** NIST SP 800-53 Rev. 5, AU-6, Audit Review, Analysis, and Reporting
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 4
  — <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| SRV-AUDIT-001 | The Operating System's Audit Facility Is Enabled | Required | NOT-TESTED | | | | |
| SRV-AUDIT-002 | Audit Records Are Retained for the Defined Period | Required | NOT-TESTED | | | | |
| SRV-AUDIT-003 | Audit Records Are Forwarded to a Central Store | Required | NOT-TESTED | | | | |
| SRV-AUDIT-004 | Privilege Use Is Audited | Required | NOT-TESTED | | | | |
| SRV-AUDIT-005 | Object Access Is Audited | Required | NOT-TESTED | | | | |
| SRV-AUDIT-006 | Account Management Events Are Audited | Required | NOT-TESTED | | | | |
| SRV-AUDIT-007 | The Audit Records Are Protected From Tampering | Required | NOT-TESTED | | | | |
| SRV-AUDIT-008 | The Audit Records Are Reviewed | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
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
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
