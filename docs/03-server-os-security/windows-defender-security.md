# Windows Defender Security

## Metadata

- **Checklist ID:** WND-DEF
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations running Windows Defender Antivirus
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Windows Defender Antivirus is the built-in antimalware platform on modern Windows
systems, and it is the platform that most organisations rely on by default. Its
effectiveness depends almost entirely on configuration: real-time protection,
cloud-delivered protection, tamper protection, Attack Surface Reduction rules,
network protection and controlled folder access are all features that must be
explicitly enabled, tuned and monitored, and a default installation enables only
a subset of them.

This checklist states the requirements for a Windows host on which Defender is
the antimalware platform. The platform-specific implementation of each
requirement is held in the Windows security documentation, so that the
requirement exists once and the implementation is documented once.

## 2. Scope

**In scope**

- Real-time protection and its exclusions
- Cloud-delivered protection and automatic sample submission
- Tamper protection
- Attack Surface Reduction (ASR) rules
- Network protection
- Controlled folder access
- Monitoring of Defender health, detections and updates

**Out of scope**

- The host firewall — see Windows Firewall Security
- Windows event logging — see Windows Event Logging
- The SIEM that receives the detections — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- Third-party antimalware products that replace Defender

## 3. Applicability

Every control applies to every Windows host on which Microsoft Defender
Antivirus is the antimalware platform. A host that runs a third-party
antimalware product that disables Defender records the controls that Defender
cannot satisfy as not applicable with a written justification, and the residual
risk is recorded. A host that is a single-purpose appliance records the controls
its platform cannot satisfy in the same way.

## 4. Prerequisites

- **Access required:** the Defender configuration of each host, the ASR rule
  state, the tamper protection state, the Defender update status, and the
  detection history.
- **Permissions:** administrative privilege on every in-scope host, because the
  verification reads protected configuration and the remediation changes it.
- **Preparation:** record the operating system version and build of each host,
  and confirm that the Defender platform and engine are current.
- **Authorisation:** all verification procedures are passive. Remediation that
  changes the running configuration of a production host requires a change
  window and a tested rollback.

### Verification safety

All controls are read-only. No control restarts a service, changes a
configuration value, or reboots a host. Remediation that changes the running
configuration of a production host requires a change window and a tested
rollback.

## 5. Security Checklist

### WND-DEF-001 Real-Time Protection Is Enabled and Its Exclusions Are Justified

- **Requirement:** Microsoft Defender real-time protection is enabled on every
  in-scope host, and every exclusion from real-time protection is recorded with
  its justification and reviewed at a defined interval.
- **Security Objective:** Malware is detected and blocked as it executes or
  arrives on the host.
- **Risk:** Real-time protection that is disabled leaves the host without
  on-access scanning, and malware that lands on the host is not detected until
  the next scheduled scan, if one runs at all. An exclusion that is not
  justified is a path that malware can use to reside undetected.
- **Applicability:** Applies to every Windows host on which Defender is the
  antimalware platform.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that real-time protection is enabled. `Get-MpPreference` reports
     `DisableRealtimeMonitoring` and requires administrative privilege; the
     value must be false.
  2. Confirm that behaviour monitoring is enabled, and record the setting.
  3. List the exclusions with `Get-MpPreference`, and confirm that each exclusion
     has a recorded justification and a review date.
  4. Confirm that the number of exclusions is minimised and that no exclusion
     covers a path that a user or an application can write to without
     administrative privilege.
- **Expected Result:** Real-time protection is enabled, and every exclusion has
  a recorded justification and a review date.
- **Evidence:** The output of `Get-MpPreference`, the exclusion register, and
  the review record.
- **Remediation:** Enable real-time protection and behaviour monitoring, and
  remove or justify every exclusion. Where an exclusion is required for
  performance, scope it to the specific path and re-test.
- **References:** SRC-NIST-SP800-53, SI-3, Malicious Code Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-DEF-002 Cloud-Delivered Protection and Automatic Sample Submission Are Enabled

- **Requirement:** Cloud-delivered protection is enabled on every in-scope host,
  and automatic sample submission is configured in accordance with the
  organisation's data handling policy, and the Defender definitions and engine
  are current.
- **Security Objective:** The host benefits from the latest threat intelligence
  and from cloud-based detection that is faster than signature updates alone.
- **Risk:** A host without cloud-delivered protection detects only what its
  local signatures know, and a new threat is detected only after the signature
  is published and downloaded. A host whose definitions are out of date detects
  nothing that post-dates the last update.
- **Applicability:** Applies to every Windows host on which Defender is the
  antimalware platform, subject to the organisation's data handling policy for
  sample submission.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that cloud-delivered protection is enabled. `Get-MpPreference`
     reports `MAPSReporting` and requires administrative privilege; the value
     must be at least basic.
  2. Confirm the automatic sample submission setting, and record the
     organisation's policy decision on submission.
  3. Confirm that the Defender definitions and engine are current, by checking
     the signature version and the last update time in `Get-MpComputerStatus`.
  4. Confirm that the update source is the organisation's approved source, and
     that updates are not disabled.
- **Expected Result:** Cloud-delivered protection is enabled, sample submission
  follows policy, and the definitions and engine are current.
- **Evidence:** The output of `Get-MpPreference` and `Get-MpComputerStatus`, and
  the data handling policy reference.
- **Remediation:** Enable cloud-delivered protection and configure sample
  submission per policy, and update the definitions and engine from the approved
  source. Investigate any host whose definitions are more than one cycle old.
- **References:** SRC-NIST-SP800-53, SI-3, Malicious Code Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-DEF-003 Tamper Protection Is Enabled

- **Requirement:** Tamper protection is enabled on every in-scope host, so that
  Defender settings and components cannot be disabled or modified by an
  unprivileged user or by malware.
- **Security Objective:** An attacker who gains a foothold on the host cannot
  disable the antimalware platform.
- **Risk:** Tamper protection that is disabled allows any process with
  administrative privilege, including malware running as an administrator, to
  turn off real-time protection, exclusions and other settings, and the host
  is left undefended without generating an alert.
- **Applicability:** Applies to every Windows host on which Defender is the
  antimalware platform.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the tamper protection state. `Get-MpComputerStatus` reports
     `IsTamperProtected` and requires administrative privilege; the value must
     be true.
  2. Confirm that tamper protection is managed by policy rather than set locally,
     and record the management mechanism.
  3. Confirm that a change to the tamper protection state is itself audited.
- **Expected Result:** Tamper protection is enabled and managed by policy on
  every host.
- **Evidence:** The output of `Get-MpComputerStatus`, the policy record, and the
  audit record of the change.
- **Remediation:** Enable tamper protection through policy, and confirm that it
  cannot be disabled locally. Where a third-party tool requires disabling
  tamper protection, record the justification and the compensating control.
- **References:** SRC-NIST-SP800-53, SI-3, Malicious Code Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-DEF-004 Attack Surface Reduction Rules Are Enabled and in Block Mode

- **Requirement:** The organisation's selected Attack Surface Reduction (ASR)
  rules are enabled in block mode on every in-scope host, and the rules that are
  enabled, their mode and any exclusions are recorded and reviewed at a defined
  interval.
- **Security Objective:** Common attack techniques are blocked before they can
  be used.
- **Risk:** ASR rules that are not enabled leave common attack techniques —
  Office macro execution, script-based attacks, credential theft and ransomware
  behaviours — unblocked. Rules that are left in audit mode indefinitely never
  block anything.
- **Applicability:** Applies to every Windows host on which Defender is the
  antimalware platform.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the ASR rule state with `Get-MpPreference`, which reports
     `AttackSurfaceReductionRules_Ids` and `AttackSurfaceReductionRules_Actions`,
     and requires administrative privilege.
  2. Confirm that the organisation's selected rules are present and set to block
     mode, and that no rule is left in audit mode without a documented reason.
  3. List the ASR exclusions and confirm that each has a recorded justification.
  4. Confirm that the rule set and the exclusion register are reviewed at a
     defined interval.
- **Expected Result:** The selected ASR rules are enabled in block mode, and the
  rule set and exclusions are reviewed on a defined cycle.
- **Evidence:** The output of `Get-MpPreference`, the rule register, the
  exclusion register, and the review record.
- **Remediation:** Enable the selected rules in block mode, and remove or
  justify every exclusion. Where a rule causes a business impact, record the
  impact and the compensating control rather than leaving the rule in audit
  mode.
- **References:** SRC-NIST-SP800-53, SI-3, Malicious Code Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-CONTROLS,
  CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>; SRC-VENDOR-WINDOWS, Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-DEF-005 Network Protection Is Enabled

- **Requirement:** Network protection is enabled on every in-scope host, so that
  connections to malicious domains and IP addresses are blocked.
- **Security Objective:** The host does not reach known malicious network
  destinations.
- **Risk:** Network protection that is disabled allows a process on the host to
  connect to a malicious domain or IP address, and the connection is not
  blocked or reported. This is the control that stops command and control
  traffic and phishing callbacks at the host.
- **Applicability:** Applies to every Windows host on which Defender is the
  antimalware platform.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the network protection state. `Get-MpPreference` reports
     `EnableNetworkProtection` and requires administrative privilege; the value
     must be enabled or block mode.
  2. Confirm that network protection is in block mode rather than audit mode,
     and record the reason for any host that is in audit mode.
  3. Confirm that the network protection events are forwarded to the central
     log store.
- **Expected Result:** Network protection is enabled in block mode on every
  host, and its events are forwarded.
- **Evidence:** The output of `Get-MpPreference`, the configuration record, and
  the forwarding configuration.
- **Remediation:** Enable network protection in block mode, and forward its
  events. Where network protection causes a business impact, record the impact
  and the compensating control.
- **References:** SRC-NIST-SP800-53, SC-7, Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-DEF-006 Controlled Folder Access Is Enabled Where Applicable

- **Requirement:** Controlled folder access is enabled on hosts that hold
  business-critical data, and the protected folders and the allowed
  applications are recorded and reviewed at a defined interval.
- **Security Objective:** Ransomware and unauthorised processes cannot modify
  protected data folders.
- **Risk:** Controlled folder access that is not enabled leaves the host's data
  folders writable by any process, including ransomware, and the data is
  modified without restriction. This is the control that contains the impact of
  a compromise that has already occurred.
- **Applicability:** Applies to Windows hosts that hold business-critical data.
  Hosts that do not hold such data record the control as not applicable with a
  written justification.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the controlled folder access state. `Get-MpPreference` reports
     `EnableControlledFolderAccess` and requires administrative privilege.
  2. Confirm the list of protected folders and allowed applications, and record
     them.
  3. Confirm that the protected folders include the locations that hold
     business-critical data.
  4. Confirm that the list is reviewed at a defined interval.
- **Expected Result:** Controlled folder access is enabled on hosts that hold
  business-critical data, and the protected folders and allowed applications are
  recorded and reviewed.
- **Evidence:** The output of `Get-MpPreference`, the protected folder register,
  the allowed application register, and the review record.
- **Remediation:** Enable controlled folder access, add the folders that hold
  business-critical data to the protected list, and add the applications that
  require write access to the allowed list. Test the configuration before
  deploying it to production.
- **References:** SRC-NIST-SP800-53, SI-3, Malicious Code Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-DEF-007 Defender Health, Detections and Updates Are Monitored

- **Requirement:** Defender health, detections, ASR events and update status are
  monitored on every in-scope host, and an alert is raised when protection is
  disabled, a detection occurs, or the definitions are out of date, and the
  monitoring is verified to be operating.
- **Security Objective:** A failure of the antimalware platform is detected
  before it is relied upon.
- **Risk:** A host whose Defender has been disabled or whose definitions are
  out of date produces no detections, and the absence of detections is
  indistinguishable from the absence of threats. Monitoring that is not
  verified is monitoring that may not be operating.
- **Applicability:** Applies to every Windows host on which Defender is the
  antimalware platform.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that Defender health and detection events are forwarded to the
     central log store or SIEM, and record the forwarding mechanism.
  2. Confirm that an alert is raised when real-time protection is disabled,
     when a detection occurs, when an ASR rule fires, and when the definitions
     are out of date.
  3. Confirm that the alert is delivered to a person who can act on it, and that
     the delivery is tested.
  4. Confirm that the monitoring is verified to be operating by correlating a
     test detection in the central store.
- **Expected Result:** Defender health, detections and updates are monitored,
  alerts are delivered and tested, and the monitoring is verified operating.
- **Evidence:** The forwarding configuration, the alert definitions, the
  delivery test record, and a sample detection in the central store.
- **Remediation:** Configure the forwarding and the alerts, and test the
  delivery. Where the central store cannot receive Defender events, forward
  them through the available mechanism and record the limitation.
- **References:** SRC-NIST-SP800-53, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-DEF-001 | Real-Time Protection Is Enabled and Its Exclusions Are Justified | Required | NOT-TESTED | | | | |
| WND-DEF-002 | Cloud-Delivered Protection and Automatic Sample Submission Are Enabled | Required | NOT-TESTED | | | | |
| WND-DEF-003 | Tamper Protection Is Enabled | Required | NOT-TESTED | | | | |
| WND-DEF-004 | Attack Surface Reduction Rules Are Enabled and in Block Mode | Required | NOT-TESTED | | | | |
| WND-DEF-005 | Network Protection Is Enabled | Required | NOT-TESTED | | | | |
| WND-DEF-006 | Controlled Folder Access Is Enabled Where Applicable | Recommended | NOT-TESTED | | | | |
| WND-DEF-007 | Defender Health, Detections and Updates Are Monitored | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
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
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls> — proprietary, member-gated
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
