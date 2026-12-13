# Windows Event Logging

## Metadata

- **Checklist ID:** WND-EVT
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The Windows event log is the record of what happened on the host — authentication,
privilege use, account management, object access, policy changes and service
activity — and it is the evidence that survives when the host itself is
compromised. A default Windows installation enables only a minimal audit
policy, sets small log sizes, and does not forward anything anywhere, so the
record is incomplete, short-lived and local.

This checklist states the requirements for Windows event logging on a host. The
platform-specific implementation of each requirement is held in the Windows
security documentation, so that the requirement exists once and the
implementation is documented once.

## 2. Scope

**In scope**

- The audit policy and the events it captures
- Log size, retention and the protection of the log store
- Centralised forwarding of event logs
- The auditing of critical events
- Log review and the actions that follow
- Monitoring of the event log service

**Out of scope**

- The SIEM that receives the records — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- Windows Defender detections — see Windows Defender Security
- Network transport to the log store — see
  [02 · Network Security](../02-network-security/index.md)

## 3. Applicability

Every control applies to every Windows host in the environment. A host that is
a single-purpose appliance records the controls its platform cannot satisfy as
not applicable with a written justification.

## 4. Prerequisites

- **Access required:** the audit policy, the event log configuration, the log
  forwarding configuration, and the log review records of each host.
- **Permissions:** administrative privilege on every in-scope host.
- **Preparation:** record the operating system version and build of each host,
  because the audit commands are version specific.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control restarts a service or changes a
configuration value.

## 5. Security Checklist

### WND-EVT-001 The Audit Policy Captures the Security-Relevant Events

- **Requirement:** The Windows audit policy is configured to capture the
  security-relevant events of the host — account logon, account management, logon
  events, object access, policy change, privilege use, process tracking and
  system events — and the policy is applied by Group Policy rather than set
  locally.
- **Security Objective:** The host records what happens on it.
- **Risk:** An audit policy that captures only the default events produces an
  incomplete record, and the events that are not captured cannot be
  investigated. A policy set locally can be changed by anyone with
  administrative privilege on the host.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the effective audit policy with `auditpol /get /category:*`, which
     requires administrative privilege, and record the categories that are
     audited.
  2. Confirm that the organisation's required categories are audited, and that
     both success and failure are audited where applicable.
  3. Confirm that the policy is applied by Group Policy, by checking
     `gpresult /r` and the Group Policy results.
  4. Confirm that a change to the audit policy is itself audited.
- **Expected Result:** The required categories are audited for success and
  failure, the policy is applied by Group Policy, and changes to the policy are
  audited.
- **Evidence:** The output of `auditpol`, the Group Policy results, and the
  audit policy document.
- **Remediation:** Configure the audit policy through Group Policy, enable the
  required categories, and verify the effective policy. Apply the change in a
  maintenance window, because enabling auditing produces a sudden volume of
  records.
- **References:** SRC-NIST-SP800-53, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-EVT-002 Log Size and Retention Are Sized for the Investigation Requirement

- **Requirement:** The maximum size and retention policy of each security-relevant
  event log are set so that the records are retained for at least the period
  the organisation's investigation and contractual requirements demand, and
  the retention period and the storage sizing are recorded.
- **Security Objective:** The record of what happened on the host survives long
  enough to be used.
- **Risk:** An event log that is overwritten within hours cannot support an
  investigation. The retention period is usually set by the default log size
  rather than by the investigation requirement, and the default is small.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the log configuration for each security-relevant log with
     `wevtutil gl <logname>`, which requires administrative privilege, and
     record the maximum size and the retention policy.
  2. Compare the retention setting against the organisation's investigation
     requirement, and record the requirement.
  3. Confirm that the log store is sized for the retention period, and that
     the store does not fill before the retention period has elapsed.
  4. Confirm that the retention period is recorded and reviewed at a defined
     interval.
- **Expected Result:** The event logs are retained for at least the required
  period, and the retention period and storage sizing are recorded.
- **Evidence:** The output of `wevtutil`, the storage sizing, and the
  investigation requirement.
- **Remediation:** Increase the log size or reduce the retention requirement
  honestly, and record the decision. Where the host cannot retain the records
  for the required period, forward them to the central store and retain them
  there.
- **References:** SRC-NIST-SP800-53, AU-11, Audit Record Retention —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-EVT-003 Event Logs Are Forwarded to a Central Store

- **Requirement:** The security-relevant event logs are forwarded to a central
  log store over an authenticated and encrypted channel, using an account that
  has no administrative privilege on the host, and the forwarding is verified
  to be operating.
- **Security Objective:** The record of what happened on the host survives the
  compromise of the host.
- **Risk:** An event log that exists only on the host is deleted by the same
  compromise that makes the log worth reading. A forwarding path that uses an
  administrative account on the host can be disabled by anyone who compromises
  the host.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the forwarding configuration — the Windows Event Collector
     subscription or the Group Policy forwarding setting — and record it.
  2. Confirm that the transport is authenticated and encrypted, and that the
     forwarding account has no administrative privilege on the host.
  3. Confirm that the forwarding is verified to be operating, by checking that
     records from the host appear in the central store.
  4. Confirm that the forwarding covers the categories that are audited, and
     that no category is audited but not forwarded.
- **Expected Result:** The event logs are forwarded over an authenticated and
  encrypted channel, the forwarding account is non-administrative, and the
  forwarding is verified operating.
- **Evidence:** The forwarding configuration, the account's privilege, and a
  sample record received by the central store.
- **Remediation:** Configure the forwarding with a dedicated
  non-administrative account and a protected transport, and verify it by
  correlating a test event in the central store. Apply the change with a
  rollback, because a misconfigured forwarder stops the records from being
  delivered.
- **References:** SRC-NIST-SP800-53, AU-4, Audit Storage Capacity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-EVT-004 The Event Logs Are Protected From Tampering

- **Requirement:** The security-relevant event logs on the host are protected
  from modification and deletion by any account other than the audit
  administrator, and the protection is enforced by the operating system rather
  than by convention.
- **Security Objective:** The event record is trustworthy.
- **Risk:** An event log that can be modified by the same account that is being
  audited is not evidence. An attacker who compromises the host can remove the
  record of their own activity, and the organisation cannot establish whether
  the log is complete.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the security event log is protected by the operating system
     and is not modifiable by any user, including an administrator.
  2. Confirm that the log files are stored in a location that is not writable
     by the service accounts that run on the host.
  3. Confirm that the logs are forwarded to the central store, so that a host
     that is compromised does not take its logs with it.
  4. Confirm that a change to the audit configuration is itself audited.
- **Expected Result:** The event logs are protected from tampering, are
  forwarded off the host, and changes to the audit configuration are themselves
  audited.
- **Evidence:** The log protection configuration, the forwarding configuration,
  and the audit rule that covers audit configuration changes.
- **Remediation:** Correct the protection of the log store, and ensure that the
  audit configuration is not modifiable by an unprivileged user. Where the host
  cannot protect its own log, forward it to the central store and treat the
  host-local copy as a cache rather than as evidence.
- **References:** SRC-NIST-SP800-53, AU-9, Protection of Audit Information —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-EVT-005 Critical Events Are Audited

- **Requirement:** The audit policy captures the critical events of the host —
  authentication failures, account lockouts, privilege escalation, service
  installation and change, process creation, PowerShell and script execution,
  and changes to security policy — and the events are forwarded to the central
  store.
- **Security Objective:** The events that matter most in an investigation are
  recorded.
- **Risk:** A host whose audit policy captures only routine events produces a
  log that cannot answer the questions an investigation asks: who logged in,
  who elevated privilege, what ran, and what changed.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the audit policy captures logon events, account management,
     privilege use, policy change and process tracking, with both success and
     failure.
  2. Confirm that process creation auditing is enabled, so that process
     creation events are recorded.
  3. Confirm that PowerShell script block logging and module logging are
     enabled, and that the events are recorded.
  4. Confirm that service installation and change events are captured.
  5. Confirm that all of these events are forwarded to the central store.
- **Expected Result:** The critical events are audited and forwarded, including
  authentication, privilege use, process creation, script execution and service
  change.
- **Evidence:** The audit policy, the PowerShell logging configuration, the
  process creation setting, and the forwarding configuration.
- **Remediation:** Enable the missing audit categories and the PowerShell and
  process creation logging, and forward the events. Apply the change in a
  maintenance window, because the volume of records increases sharply.
- **References:** SRC-NIST-SP800-53, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-61,
  Computer Security Incident Handling Guide —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### WND-EVT-006 The Event Logs Are Reviewed

- **Requirement:** The event logs of each host are reviewed at a defined
  interval, the review produces a recorded outcome, and the review covers at
  least the authentication, privilege use and account management events.
- **Security Objective:** The event record is read, not only written.
- **Risk:** An event log that is written and never read is a waste of storage.
  The review is what converts the log into a detection, and the absence of a
  review is the absence of the detection.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a review is performed at a defined interval, and that the
     interval is recorded.
  2. Confirm that the review produces a recorded outcome, and review the outcome
     records for the period.
  3. Confirm that the review covers at least the authentication, privilege use
     and account management events.
  4. Confirm that a finding from the review is followed up, and that the
     follow-up is recorded.
- **Expected Result:** The event logs are reviewed on a defined cycle, the
  review produces a recorded outcome, and findings are followed up.
- **Evidence:** The review procedure, the review records, and the follow-up
  records.
- **Remediation:** Schedule the review with a named owner and a defined
  interval, and require a recorded outcome for each review. Where the volume of
  records makes manual review impractical, apply a filter or a correlation
  rule and record the filter.
- **References:** SRC-NIST-SP800-53, AU-6, Audit Review, Analysis, and
  Reporting — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SRC-NIST-SP800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-EVT-007 Event Log Monitoring Is Verified to Be Operating

- **Requirement:** The forwarding and monitoring of the event logs is verified
  to be operating on every in-scope host, by correlating a test event in the
  central store, and an alert is raised when the forwarding stops or the log
  service fails.
- **Security Objective:** A failure of the logging pipeline is detected before
  it is relied upon.
- **Risk:** A host whose forwarding has silently stopped produces no records,
  and the absence of records is indistinguishable from the absence of events.
  Monitoring that is not verified is monitoring that may not be operating.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the forwarding is verified to be operating by correlating a
     test event from the host in the central store.
  2. Confirm that an alert is raised when the forwarding stops or the event log
     service fails, and that the alert is delivered to a person who can act on
     it.
  3. Confirm that the delivery of the alert is tested.
  4. Confirm that the verification is repeated at a defined interval.
- **Expected Result:** The forwarding and monitoring are verified operating,
  alerts are delivered and tested, and the verification is repeated.
- **Evidence:** The test event record in the central store, the alert
  definitions, the delivery test record, and the verification record.
- **Remediation:** Configure the alert and test the delivery. Where the central
  store cannot receive the events, forward them through the available mechanism
  and record the limitation.
- **References:** SRC-NIST-SP800-53, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-EVT-001 | The Audit Policy Captures the Security-Relevant Events | Required | NOT-TESTED | | | | |
| WND-EVT-002 | Log Size and Retention Are Sized for the Investigation Requirement | Required | NOT-TESTED | | | | |
| WND-EVT-003 | Event Logs Are Forwarded to a Central Store | Required | NOT-TESTED | | | | |
| WND-EVT-004 | The Event Logs Are Protected From Tampering | Required | NOT-TESTED | | | | |
| WND-EVT-005 | Critical Events Are Audited | Required | NOT-TESTED | | | | |
| WND-EVT-006 | The Event Logs Are Reviewed | Required | NOT-TESTED | | | | |
| WND-EVT-007 | Event Log Monitoring Is Verified to Be Operating | Required | NOT-TESTED | | | | |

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
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations_ (2025-04) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
