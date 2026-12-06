# Windows Remote Management

## Metadata

- **Checklist ID:** WND-WRM
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations that are administered remotely
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Windows Remote Management (WinRM) and PowerShell Remoting (PSRemoting) are the
standard channels through which a Windows host is administered remotely, and they
are the most direct route from a compromised credential to a compromised host.
The protocol that carries them, the credential that authenticates them, the
session that they create and the record that they leave are each a separate
control, and a failure in any one of them exposes the host.

This checklist states the requirements for securing Windows remote management.
The platform-specific implementation — the Group Policy, the WinRM listener
configuration, the JEA endpoint definitions — is held in the technology profile
for the Windows version in use.

## 2. Scope

**In scope**

- The WinRM service configuration
- The restrictions applied to PSRemoting
- The delegation of credentials
- Just Enough Administration (JEA)
- The monitoring of remote management
- The hardening of WinRM
- The access control applied to remote management

**Out of scope**

- The network path to the host — see
  [02 · Network Security](../02-network-security/index.md)
- The identity lifecycle — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The host firewall — see Windows Firewall Security
- The remote administration protocol selection — see
  [Server Remote Administration](server-remote-administration.md)

## 3. Applicability

Every control applies to every Windows host that is administered remotely. A
host that is administered only from its console records the controls as not
applicable with a justification.

## 4. Prerequisites

- **Access required:** the WinRM configuration, the PSRemoting configuration, the
  credential delegation configuration, the JEA endpoint definitions, the session
  recording configuration, and the audit records.
- **Permissions:** administrative privilege on every in-scope host.
- **Preparation:** record the Windows version of each host and the remote
  management protocol in use, and the endpoints that are enabled.
- **Authorisation:** all verification procedures are passive. Where a control
  requires a test session, it is marked active and requires written
  authorisation.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WND-WRM-001 … WND-WRM-007 | Passive configuration and record review | No |

No control in this checklist changes a configuration value, restarts a service or
reboots a host. Remediation that changes the running configuration of a
production host requires a change window and a tested rollback.

## 5. Security Checklist

### WND-WRM-001 WinRM Is Configured to a Defined Listener

- **Requirement:** The WinRM service is enabled only where remote management is
  required, and where it is enabled it is configured with a defined listener that
  records the transport, the port and the certificate, and the default listener is
  not used.
- **Security Objective:** The remote management endpoint is known and controlled.
- **Risk:** A WinRM service that is enabled by default, or that uses a default
  listener, is a service whose configuration is whatever the vendor shipped. A
  listener that is not deliberately configured may accept connections that the
  administrator did not intend to permit.
- **Applicability:** Applies to every Windows host that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether WinRM is enabled on each host. On Windows,
     `Get-Service WinRM` reports the service state; the command requires no
     administrative privilege.
  2. Where WinRM is enabled, confirm the listener configuration. On Windows,
     `winrm get winrm/config/listener` reports the listeners; the command
     requires administrative privilege.
  3. Confirm that the listener records the transport, the port and the
     certificate, and that the default listener is not used.
  4. Confirm that WinRM is disabled on hosts that are not administered
     remotely.
  5. Confirm that the listener configuration is recorded in the baseline.
- **Expected Result:** WinRM is enabled only where required, with a defined
  listener, and disabled elsewhere.
- **Evidence:** The service state, the listener configuration, and the baseline
  record.
- **Remediation:** Disable WinRM on hosts that do not need it, and configure a
  defined listener on those that do. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-17, Remote Access —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-WRM-002 PSRemoting Is Restricted to the Management Network

- **Requirement:** PowerShell Remoting is reachable only from the designated
  administrative sources, and the restriction is enforced on the host rather than
  only at the network layer.
- **Security Objective:** A compromised host on the user or server network cannot
  reach the PSRemoting endpoint.
- **Risk:** A PSRemoting endpoint that is reachable from the segments it serves
  is reachable from any compromised device on those segments. PSRemoting runs
  with the privilege of the connecting account, so a reachable endpoint is a
  path to the host's full authority.
- **Applicability:** Applies to every Windows host that uses PSRemoting.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the PSRemoting configuration. On Windows,
     `Get-PSSessionConfiguration` reports the endpoints; the command requires
     administrative privilege.
  2. Confirm the access control applied to the PSRemoting endpoint, including
     the permitted source addresses.
  3. Confirm that the permitted sources are on the management network and that
     no user or server segment is permitted.
  4. Confirm that the restriction is enforced on the host, through the endpoint
     configuration or the host firewall.
  5. Confirm that the management network has no route to the segments the host
     serves.
- **Expected Result:** PSRemoting is reachable only from the designated
  administrative sources on the management network.
- **Evidence:** The PSRemoting configuration, the access control, and the host
  firewall rule.
- **Remediation:** Restrict the permitted sources to the management network, and
  enforce the restriction on the host. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-17 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1,
  Section 4 — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### WND-WRM-003 Credential Delegation Is Minimised and Controlled

- **Requirement:** Credential delegation is disabled by default, and where it is
  required it is enabled only for the specific hosts and protocols that need it,
  and the delegation is recorded and reviewed.
- **Security Objective:** An administrative credential is not forwarded beyond
  the host it was used to reach.
- **Risk:** Delegation allows a credential to be used on a second host without
  the user re-authenticating, and an unrestricted delegation configuration
  allows any host to act on behalf of the user. A compromised host that can
  delegate can reach every other host the user can reach.
- **Applicability:** Applies to every Windows host that uses PSRemoting or
  WinRM.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the credential delegation configuration. On Windows, the
     `CredSSP` configuration and the Group Policy settings report the
     delegation rules; the commands require administrative privilege.
  2. Confirm that delegation is disabled by default.
  3. Where delegation is enabled, confirm that it is restricted to specific
     hosts and protocols, and that the list is recorded.
  4. Confirm that the delegation configuration is reviewed at a defined
     interval.
  5. Confirm that an unrestricted delegation rule is not present.
- **Expected Result:** Credential delegation is disabled by default, and any
  enabled delegation is restricted and recorded.
- **Evidence:** The delegation configuration, the restricted host list, and the
  review record.
- **Remediation:** Disable delegation where it is not required, and restrict it
  to the specific hosts and protocols where it is. Apply the change with a tested
  rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-4, Information Flow Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-WRM-004 Just Enough Administration Is Used for Privileged Tasks

- **Requirement:** Privileged remote management tasks are performed through Just
  Enough Administration (JEA) endpoints that expose only the commands the task
  requires, and each JEA endpoint is defined, versioned and assigned to a
  specific role.
- **Security Objective:** An administrator who connects remotely receives only
  the authority the task requires.
- **Risk:** A full administrative session exposes every command the account can
  run, and a compromised session or a mistaken command has the full authority of
  the account. JEA limits the session to the commands the role needs, and the
  limitation is enforced by the host.
- **Applicability:** Applies to every Windows host that is administered
  remotely with a privileged account.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the JEA endpoint definitions. On Windows, the
     `Get-PSSessionConfiguration` output and the endpoint registration files
     report the defined endpoints; the commands require administrative
     privilege.
  2. Confirm that each privileged task has a corresponding JEA endpoint, and
     that the endpoint exposes only the commands the task requires.
  3. Confirm that each endpoint is assigned to a specific role and that the
     assignment is recorded.
  4. Confirm that the endpoint definitions are versioned and reviewed.
  5. Confirm that privileged tasks are not performed through a full
     administrative session where a JEA endpoint exists.
- **Expected Result:** Privileged remote tasks use JEA endpoints that expose
  only the required commands.
- **Evidence:** The endpoint definitions, the role assignments, and the review
  record.
- **Remediation:** Define JEA endpoints for each privileged task, assign them to
  roles, and migrate privileged activity off full sessions. Apply the change with
  a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-WRM-005 Remote Management Is Monitored

- **Requirement:** Remote management activity is monitored for anomalous
  behaviour, including authentication from unfamiliar sources, authentication
  failures, sessions at unusual times and sessions of unusual duration, and the
  monitoring produces an alert.
- **Security Objective:** Misuse of remote management is detected.
- **Risk:** A remote management capability that is monitored only by its own
  logs is monitored by the same party that is being monitored. The monitoring
  is what converts the record into a detection.
- **Applicability:** Applies to every Windows host that is administered
  remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the monitoring rules exist for the behaviours listed in the
     requirement, and record their names and thresholds.
  2. Confirm that the alerts reach a named destination, and review the alert
     records for the period.
  3. Confirm that the time source for the host is synchronised.
  4. Confirm that the monitoring covers every remote management protocol in
     use.
  5. Confirm that a protocol that is added triggers a review of the monitoring
     coverage.
- **Expected Result:** Remote management is monitored with alerts that are
  triaged.
- **Evidence:** The monitoring rule list, the alert records, and the time
  synchronisation status.
- **Remediation:** Implement the missing monitoring rules, and add a review of
  the monitoring coverage to the change procedure for the remote management
  protocol.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3,
  Incident Response Recommendations and Considerations for Cybersecurity Risk
  Management — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### WND-WRM-006 WinRM Is Hardened

- **Requirement:** The WinRM service is hardened so that unencrypted traffic is
  not permitted, basic authentication is disabled, and the service is configured
  with a defined idle timeout and a maximum number of concurrent shells.
- **Security Objective:** The remote management channel does not expose
  credentials or accept unlimited sessions.
- **Risk:** A WinRM service that permits unencrypted traffic exposes the
  credential and the session content to anyone with network position. Basic
  authentication transmits the credential in a recoverable form. An unlimited
  number of concurrent shells allows a single account to exhaust the host's
  resources.
- **Applicability:** Applies to every Windows host that uses WinRM.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the WinRM service configuration. On Windows,
     `winrm get winrm/config` reports the service settings; the command
     requires administrative privilege.
  2. Confirm that unencrypted traffic is not permitted, and that the
     `AllowUnencrypted` setting is false.
  3. Confirm that basic authentication is disabled.
  4. Confirm that an idle timeout and a maximum number of concurrent shells are
     defined.
  5. Confirm that the configuration matches the organisation's baseline.
- **Expected Result:** WinRM is hardened with no unencrypted traffic, no basic
  authentication, and defined session limits.
- **Evidence:** The WinRM configuration and the baseline record.
- **Remediation:** Disable unencrypted traffic and basic authentication, and set
  the session limits. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SC-8, Transmission Confidentiality and
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST
  SP 800-53 Rev. 5, AC-10, Concurrent Session Control —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-WRM-007 Remote Management Access Is Controlled by Role

- **Requirement:** Remote management access is granted by role, each role maps to
  a named group in the identity provider, and the access is reviewed at a defined
  interval, and a person who no longer needs access has it removed.
- **Security Objective:** Remote management authority is limited to those who
  need it and is removed when the need ends.
- **Risk:** Remote management access that is granted permanently and never
  reviewed accumulates. An account that retains remote management access after
  its need ends is an account that can be used to administer the host without
  the organisation knowing.
- **Applicability:** Applies to every Windows host that is administered
  remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the list of accounts and groups permitted to manage each host
     remotely.
  2. Confirm that each maps to a role and a named group in the identity
     provider.
  3. Confirm that the access is reviewed at a defined interval, and review the
     review records for the period.
  4. Confirm that access is removed when the need ends, and review the removal
     records.
  5. Count the accounts with remote management access that are not in a defined
     role, and record them.
- **Expected Result:** Remote management access is granted by role, reviewed on
  a defined cycle, and removed when the need ends.
- **Evidence:** The access list, the role mapping, and the review and removal
  records.
- **Remediation:** Move access under role-based groups, schedule the review, and
  remove access that is not justified. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-WRM-001 | WinRM Is Configured to a Defined Listener | Required | NOT-TESTED | | | | |
| WND-WRM-002 | PSRemoting Is Restricted to the Management Network | Required | NOT-TESTED | | | | |
| WND-WRM-003 | Credential Delegation Is Minimised and Controlled | Required | NOT-TESTED | | | | |
| WND-WRM-004 | Just Enough Administration Is Used for Privileged Tasks | Required | NOT-TESTED | | | | |
| WND-WRM-005 | Remote Management Is Monitored | Required | NOT-TESTED | | | | |
| WND-WRM-006 | WinRM Is Hardened | Required | NOT-TESTED | | | | |
| WND-WRM-007 | Remote Management Access Is Controlled by Role | Required | NOT-TESTED | | | | |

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

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary
- CIS Controls v8.1 — <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
