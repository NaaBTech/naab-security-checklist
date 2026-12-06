# Windows PowerShell Security

## Metadata

- **Checklist ID:** WND-PS
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations where PowerShell is used
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

PowerShell is the administrative shell and automation engine of Windows, and it is the
tool through which most post-exploitation activity is performed. Its power — access to
the full .NET framework, the ability to download and execute code, and its presence on
every host — makes it the preferred tool of both administrators and attackers.

This checklist states the requirements for securing PowerShell, from the policy that
governs what may run, through the logging that records what did run, to the controls
that restrict what PowerShell can do and where it can run.

## 2. Scope

**In scope**

- The execution policy
- The constrained language mode
- The script block logging
- The module logging
- The transcription
- The Antimalware Scan Interface integration
- The just enough administration configuration
- The remoting restrictions

**Out of scope**

- The identity that logs in — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The host firewall — see
  [Windows Firewall Security](windows-firewall-security.md)
- The local security policy — see
  [Windows Local Security Policy](windows-local-security-policy.md)
- The remote administration protocol — see
  [Server Remote Administration](server-remote-administration.md)

## 3. Applicability

Every control applies to every Windows host in the environment where PowerShell is used.
The controls are implemented through Group Policy, the local security policy and the
PowerShell configuration. The effective settings are read from the host.

## 4. Prerequisites

- **Access required:** the PowerShell configuration, the Group Policy objects that apply
  to the host, the event logs, and the remoting configuration.
- **Permissions:** administrative privilege on every in-scope host.
- **Preparation:** record the PowerShell version and the operating system version of
  each host.
- **Authorisation:** all verification procedures are passive. No control changes a
  configuration value.

### Verification safety

All controls are passive. No control changes a configuration value or restarts a service.

## 5. Security Checklist

### WND-PS-001 The Execution Policy Prevents Unsigned Script Execution

- **Requirement:** The PowerShell execution policy is set to a value that prevents the
  execution of unsigned scripts, and the policy is enforced through Group Policy rather
  than through the local preference.
- **Security Objective:** PowerShell does not execute scripts that have not been
  authorised.
- **Risk:** An execution policy of Unrestricted or Bypass allows any script to run,
  including one delivered by an attacker. The execution policy is not a security
  boundary on its own, but it is the first control that an attacker must bypass, and it
  is the control that the organisation's own scripts depend on.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective execution policy using `Get-ExecutionPolicy -List`, which
     requires no administrative privilege.
  2. Confirm that the machine policy and the user policy are set to RemoteSigned,
     AllSigned or Restricted, and that the effective policy is not Unrestricted or
     Bypass.
  3. Confirm that the policy is set through Group Policy, and that the local preference
     does not override it.
  4. Record the effective policy and the source of each scope.
- **Expected Result:** The execution policy prevents unsigned script execution and is
  enforced through Group Policy.
- **Evidence:** The execution policy listing and the Group Policy result.
- **Remediation:** Set the execution policy through Group Policy, and record the
  change. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, PowerShell — <https://www.cisecurity.org/cis-benchmarks>

### WND-PS-002 Constrained Language Mode Is Enabled

- **Requirement:** PowerShell runs in constrained language mode, and the mode is
  enforced through the __PSLockdownPolicy environment variable or through Group Policy,
  so that the full language is not available to scripts.
- **Security Objective:** PowerShell cannot execute the .NET and COM operations that
  are used in post-exploitation.
- **Risk:** Full language mode gives a script access to the entire .NET framework, the
  ability to invoke arbitrary methods, and the ability to load assemblies. Constrained
  language mode restricts the language to a subset that prevents these operations,
  which is the single most effective control against PowerShell-based attacks.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Check the language mode using `$ExecutionContext.SessionState.LanguageMode`,
     which requires no administrative privilege.
  2. Confirm that the mode is ConstrainedLanguage.
  3. Confirm that the mode is enforced through the environment variable or Group
     Policy, and that a user cannot change it.
  4. Record the effective mode and the enforcement mechanism.
- **Expected Result:** PowerShell runs in constrained language mode, enforced by
  policy.
- **Evidence:** The language mode output and the enforcement configuration.
- **Remediation:** Enable constrained language mode through Group Policy or the
  environment variable, and record the change. Apply the change with a tested rollback,
  because some legitimate scripts may not run in constrained language mode.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security
  Documentation, PowerShell Constrained Language Mode —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-PS-003 Script Block Logging Is Enabled

- **Requirement:** Script block logging is enabled, and the log captures the content of
  every script block that is executed, including the content of scripts that are
  invoked through the command line.
- **Security Objective:** Every PowerShell script that runs is recorded in full.
- **Risk:** A script block that is not logged is a script block that cannot be reviewed,
  and an attacker who runs a script through the command line leaves no record of what
  the script did. Script block logging is the control that makes the other logging
  meaningful, because it captures the content rather than only the fact of execution.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective script block logging configuration from the local security
     policy or the Group Policy result.
  2. Confirm that script block logging is enabled.
  3. Confirm that the log captures the content of script blocks, including those
     invoked through the command line.
  4. Confirm that the log is retained for the organisation's investigation period.
- **Expected Result:** Script block logging is enabled and captures the content of
  every script block.
- **Evidence:** The logging configuration and the event log.
- **Remediation:** Enable script block logging through Group Policy, and adjust the
  log retention.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-PS-004 Module Logging Is Enabled

- **Requirement:** Module logging is enabled for the modules that the baseline
  identifies, and the log captures the pipeline execution details for those modules.
- **Security Objective:** The use of PowerShell modules is recorded.
- **Risk:** A module that is loaded and used without logging is a module whose use
  cannot be reviewed. Module logging is the control that records the pipeline execution
  details, which are the evidence of what a module did rather than only that it was
  loaded.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective module logging configuration from the local security policy or
     the Group Policy result.
  2. Confirm that module logging is enabled.
  3. Confirm that the modules identified in the baseline are included.
  4. Confirm that the log is retained for the organisation's investigation period.
- **Expected Result:** Module logging is enabled for the required modules.
- **Evidence:** The module logging configuration and the event log.
- **Remediation:** Enable module logging through Group Policy, and add the modules
  identified in the baseline.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security
  Documentation, PowerShell Logging —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-PS-005 Transcription Is Enabled

- **Requirement:** PowerShell transcription is enabled, and the transcript is written to
  a location that the user running PowerShell cannot alter, and the transcript
  includes the input and output of every session.
- **Security Objective:** A complete record of every PowerShell session exists outside
  the host's own logs.
- **Risk:** A session that is not transcribed is a session whose content is lost when
  the window closes. Transcription is the control that produces a record that survives
  the host's own log rotation and that can be reviewed without the host's own tools.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective transcription configuration from the local security policy or
     the Group Policy result.
  2. Confirm that transcription is enabled.
  3. Confirm that the transcript output path is a location that the user running
     PowerShell cannot alter, and that the path is recorded.
  4. Confirm that the transcript includes the input and output of every session.
- **Expected Result:** Transcription is enabled and writes to a protected location.
- **Evidence:** The transcription configuration and a sample transcript.
- **Remediation:** Enable transcription through Group Policy, and set the output path to
  a protected location.
- **References:** NIST SP 800-53 Rev. 5, AU-14, Session Audit —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-PS-006 AMSI Is Enabled and Not Bypassed

- **Requirement:** The Antimalware Scan Interface is enabled, and PowerShell is
  configured to submit content to it, and the AMSI provider is not disabled or bypassed.
- **Security Objective:** Scripts are scanned by the antimalware engine before they
  execute.
- **Risk:** A host on which AMSI is disabled or bypassed allows a script to execute
  without being scanned, and the antimalware engine that the organisation has invested
  in is not applied to the most common vector of attack. AMSI is the control that
  brings the antimalware engine into the script execution path.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that AMSI is enabled on the host, and that the antimalware provider is
     registered and active.
  2. Confirm that PowerShell is configured to submit content to AMSI.
  3. Confirm that the AMSI provider has not been disabled, and that no bypass is
     present in the configuration.
  4. Confirm that the AMSI event log records the scan results.
- **Expected Result:** AMSI is enabled and submits content to the antimalware engine.
- **Evidence:** The AMSI configuration and the event log.
- **Remediation:** Enable AMSI through Group Policy, and remove any bypass or
  disablement.
- **References:** NIST SP 800-53 Rev. 5, SI-3, Malicious Code Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security
  Documentation, AMSI —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-PS-007 Just Enough Administration Is Used for Delegated Administration

- **Requirement:** Delegated administration is performed through Just Enough
  Administration endpoints that expose only the commands and parameters that the
  delegate requires, and the endpoints are registered and audited.
- **Security Objective:** An administrator can perform only the tasks they are
  authorised for, and no more.
- **Risk:** An administrator who is granted full PowerShell access can perform any
  action on the host, including actions that are not part of their role. Just Enough
  Administration is the control that restricts the available commands to a defined set,
  which is the implementation of least privilege for PowerShell.
- **Applicability:** Applies to every Windows host where administration is delegated.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that JEA endpoints are registered on the host, and record their names and
     the roles that use them.
  2. Confirm that each endpoint exposes only the commands and parameters that the role
     requires.
  3. Confirm that the endpoints are audited, and that the audit records the commands
     issued.
  4. Confirm that the endpoints are registered through the session configuration, and
     that the configuration is protected.
- **Expected Result:** Delegated administration uses JEA endpoints that expose only the
  required commands, and the endpoints are audited.
- **Evidence:** The session configuration and the endpoint listing.
- **Remediation:** Create the JEA endpoints for the delegated roles, and register
  them through the session configuration. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security
  Documentation, Just Enough Administration —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-PS-008 PowerShell Remoting Is Restricted

- **Requirement:** PowerShell remoting is enabled only where it is required, and the
  remoting endpoints are restricted to the designated administrative sources, and
  the remoting configuration requires authentication and encryption.
- **Security Objective:** PowerShell remoting cannot be used as an uncontrolled
  channel into the host.
- **Risk:** PowerShell remoting that is enabled by default and unrestricted is a
  remote execution channel that is reachable from anywhere on the network. An attacker
  who compromises a credential can use it to execute commands on every host that
  permits remoting, which is the mechanism by which a single compromise becomes a
  fleet compromise.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether PowerShell remoting is enabled on the host, and record the
     justification if it is.
  2. Confirm that the remoting endpoints are restricted to the designated
     administrative sources.
  3. Confirm that the remoting configuration requires authentication and encryption,
     and that the authentication method is recorded.
  4. Confirm that the remoting activity is recorded in the event log.
- **Expected Result:** PowerShell remoting is enabled only where required, is
  restricted to designated sources, and requires authentication and encryption.
- **Evidence:** The remoting configuration and the event log.
- **Remediation:** Disable remoting where it is not required, and restrict the
  endpoints to the designated sources. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-17, Remote Access —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1,
  Guidelines on Firewalls and Firewall Policy —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-PS-001 | The Execution Policy Prevents Unsigned Script Execution | Required | NOT-TESTED | | | | |
| WND-PS-002 | Constrained Language Mode Is Enabled | Required | NOT-TESTED | | | | |
| WND-PS-003 | Script Block Logging Is Enabled | Required | NOT-TESTED | | | | |
| WND-PS-004 | Module Logging Is Enabled | Required | NOT-TESTED | | | | |
| WND-PS-005 | Transcription Is Enabled | Required | NOT-TESTED | | | | |
| WND-PS-006 | AMSI Is Enabled and Not Bypassed | Required | NOT-TESTED | | | | |
| WND-PS-007 | Just Enough Administration Is Used for Delegated Administration | Recommended | NOT-TESTED | | | | |
| WND-PS-008 | PowerShell Remoting Is Restricted | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-40 Rev. 4, _Guide to Enterprise Patch Management Planning_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US Government public domain
- CIS Benchmarks, _Microsoft Windows Server_ —
  <https://www.cisecurity.org/cis-benchmarks> — proprietary member-gated
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
