# Server Remote Administration

## Metadata

- **Checklist ID:** SRV-REMOTE
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every server that is administered remotely
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Every server is administered remotely, and remote administration is the most direct
route from a compromised credential to a compromised host. The protocol that carries
it, the account that uses it, the session it creates and the record it leaves are
each a separate control.

This checklist states the universal requirements. The platform-specific
implementation — the daemon, the Group Policy, the firewall rule — is held in the
technology profiles.

## 2. Scope

**In scope**

- The protocol used for remote administration
- The authentication of the administrator
- The authorisation of the administrative session
- The restriction of the source addresses
- The termination of idle sessions
- The recording and review of administrative activity
- The monitoring of the remote administration capability

**Out of scope**

- The network path to the host — see
  [02 · Network Security](../02-network-security/index.md)
- The identity lifecycle — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The host firewall — see
  Linux Firewall Security and
  Windows Firewall Security

## 3. Applicability

Every control applies to every server that is administered remotely. A server that is
administered only from its console records the controls as not applicable with a
justification.

## 4. Prerequisites

- **Access required:** the remote administration configuration, the identity provider
  integration, the session recording configuration, and the audit records.
- **Permissions:** administrative privilege on every in-scope server.
- **Preparation:** record the remote administration protocol in use on each server and
  its version.
- **Authorisation:** all verification procedures are passive. Where a control requires
  a test session, it is marked active and requires written authorisation.

### Verification safety

All controls are passive except where noted. No control changes a configuration
value or restarts a service.

## 5. Security Checklist

### SRV-REMOTE-001 Remote Administration Uses an Encrypted Protocol

- **Requirement:** Remote administration is performed only over an encrypted protocol,
  and the plaintext alternatives are not offered.
- **Security Objective:** Administrative credentials and sessions cannot be intercepted.
- **Risk:** A plaintext protocol exposes the credential to anyone with network
  position, and the session content — including the commands issued — is exposed
  equally.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the protocol in use. On Linux, `sshd -T | grep -E
     'port|protocol|passwordauthentication'` reports the effective SSH
     configuration; the command requires read access to the SSH configuration. On
     Windows, `Get-WinRMService` and the WinRM listener configuration report the
     protocol; the command requires administrative privilege.
  2. Confirm that the plaintext alternatives are not offered. On Linux, the SSH daemon
     is the only remote administration protocol; Telnet must not be installed or
     enabled. On Windows, WinRM is the protocol; RDP is separate and is assessed in
     Windows RDP Security.
  3. Confirm that the protocol version is current and that deprecated versions are
     not offered.
- **Expected Result:** Remote administration uses only an encrypted protocol.
- **Evidence:** The protocol configuration and the verification output.
- **Remediation:** Disable the plaintext protocol and enable the encrypted one. Apply
  the change with a tested rollback, because disabling the protocol in use locks the
  administrator out.
- **References:** IETF RFC 4253, The Secure Shell (SSH) Transport Layer Protocol —
  <https://www.rfc-editor.org/info/rfc4253>; NIST SP 800-53 Rev. 5, AC-17, Remote
  Access — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-REMOTE-002 Each Remote Administrator Is Individually Identified

- **Requirement:** Remote administration is performed by individual accounts, each
  mapping to a named person, and no shared or generic account is used.
- **Security Objective:** Every administrative session is attributable to a person.
- **Risk:** A shared account destroys attribution. A session cannot be tied to the
  person who used it, and a compromised credential gives access to every system the
  account can reach.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the accounts permitted to administer the host remotely, and confirm that
     each maps to a named person in the identity provider.
  2. Confirm that no generic account such as `admin`, `root` or `operator` is used
     for remote administration.
  3. Confirm that the account is individually authenticated and that the
     authentication is auditable.
  4. Confirm that the account's privilege is the minimum required for the
     administrative tasks it performs.
- **Expected Result:** Every remote administrative account is individually identified
  and minimally privileged.
- **Evidence:** The account listing, the mapping to the identity provider, and the
  privilege assignment.
- **Remediation:** Create individual accounts with the appropriate privilege, migrate
  activity off the shared account, and remove it once migration is complete.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, AC-6,
  Least Privilege — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-REMOTE-003 Remote Administration Requires Multi-Factor Authentication

- **Requirement:** Remote administration requires a second authentication factor in
  addition to the account credential, and the factor is enforced for all
  administrators without a time-bounded exception.
- **Security Objective:** Possession of a password is not sufficient to administer
  the host.
- **Risk:** Remote administration is the highest-value target for a credential
  compromise. A password alone is phishable, is reused across services, and is
  frequently present in breach data.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the authentication configuration of the remote administration service,
     and that a second factor is required.
  2. Confirm that the second factor is phishing-resistant where the platform
     supports it — a hardware token or a passkey with origin binding.
  3. Confirm that no administrator is exempt, and that any exception is recorded with
     an approver and a review date.
  4. Confirm that the authentication event is audited.
- **Expected Result:** Every remote administrative session requires a second factor,
  and no administrator is exempt without a recorded, time-bounded exception.
- **Evidence:** The authentication configuration, the factor requirement, and the
  exception register.
- **Remediation:** Enforce multi-factor authentication on the remote administration
  service, and remove any exemption that is not recorded and time-bounded. Apply the
  change with a rollback, because administrators who have not enrolled a second
  factor will be locked out.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST
  SP 800-63B-4, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### SRV-REMOTE-004 Remote Administration Is Restricted to the Management Network

- **Requirement:** The remote administration service is reachable only from the
  designated administrative sources, and the management network has no route to the
  segments the host serves.
- **Security Objective:** A compromised host on the user or server network cannot
  reach the administration interface.
- **Risk:** A service that is reachable from the segments it serves is reachable from
  any compromised device on those segments. The administration interface is the
  highest-value target on the host.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the access control applied to the remote administration service. On
     Linux, the `AllowUsers` and `AllowGroups` directives in `sshd_config` and the
     firewall rule both restrict access; on Windows, the WinRM listener and the
     Windows Firewall rule both restrict access.
  2. Confirm that the permitted source addresses are on the management network, and
     that no user or server segment is permitted.
  3. Confirm that the management network has no route to the segments the host
     serves, and that the host's firewall enforces the restriction.
  4. Confirm that the access control is enforced on the host rather than only at
     the network layer.
- **Expected Result:** The remote administration service is reachable only from the
  designated administrative sources on the management network.
- **Evidence:** The access control configuration, the management network routing, and
  the host firewall rule.
- **Remediation:** Restrict the access control to the designated sources, and ensure
  the restriction is enforced on the host. Apply the change with a rollback, because
  restricting the source list while the administrator is connected from a non-listed
  address will terminate the session.
- **References:** NIST SP 800-53 Rev. 5, AC-17, Remote Access —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1,
  Section 4 — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### SRV-REMOTE-005 Idle and Long-Lived Sessions Are Terminated

- **Requirement:** Remote administrative sessions are terminated after a defined
  period of inactivity and have a maximum lifetime, and the termination is enforced
  by the host rather than by the client.
- **Security Objective:** An unattended session does not remain available.
- **Risk:** A session left open on a workstation is a session that anyone with
  physical access to that workstation can use. The session token is the credential,
  and it is present on the device.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the idle timeout and the maximum session lifetime. On Linux, the
     `ClientAliveInterval` and `ClientAliveCountMax` directives in `sshd_config`
     set the idle timeout, and the `MaxSessions` directive limits concurrency; on
     Windows, the WinRM idle timeout and the RDP session timeout are set in Group
     Policy. Both require administrative privilege to read.
  2. Confirm that the timeout is enforced by the host and that the client cannot
     extend it.
  3. Confirm that the timeout applies to administrative sessions and not only to
     user sessions.
  4. Confirm that the configured values match the organisation's session policy.
- **Expected Result:** The host enforces an idle timeout and a maximum session
  lifetime for administrative sessions.
- **Evidence:** The timeout configuration and the organisation's session policy.
- **Remediation:** Set the timeout on the host, and align it with the
  organisation's session policy. Record the policy reference so the value can be
  re-derived when the policy changes.
- **References:** NIST SP 800-53 Rev. 5, AC-12, Session Termination —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  SC-10, Network Disconnect — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-REMOTE-006 Remote Administrative Sessions Are Recorded

- **Requirement:** Remote administrative sessions are recorded with the operator's
  identity, the commands issued, and the session timestamps, and the recording is
  stored on a system the host's administrator cannot alter without leaving an
  independent trace.
- **Security Objective:** Remote administrative activity is attributable and
  reviewable.
- **Risk:** Without recording, a compromised administrative credential leaves only
  the host's own logs, which the same compromise may suppress. The recording is the
  evidence that survives the compromise.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that session recording is enabled. On Linux, the audit rules record
     the commands issued in a session; on Windows, session recording is enabled by
     Group Policy or by the remote administration tool.
  2. Confirm that the recording captures the operator's identity, the commands and
     the timestamps.
  3. Confirm that the recording is stored on a system the host's administrator
     cannot alter, and that access to the store is logged.
  4. Confirm that the recording is retained for the organisation's investigation
     period.
- **Expected Result:** Remote administrative sessions are recorded with identity,
  commands and timestamps, and the recording is independently stored and retained.
- **Evidence:** The recording configuration, the access control on the store, and a
  sample recording.
- **Remediation:** Enable recording for the remote administration protocol, and
  store the recordings on a system the host's administrator cannot alter. Where
  recording is not available on the protocol, record the command-level audit on the
  host and store it off the host.
- **References:** NIST SP 800-53 Rev. 5, AU-14, Session Audit —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-REMOTE-007 Administrative Activity Is Reviewed

- **Requirement:** The remote administrative activity of each server is reviewed at a
  defined interval, the review produces a recorded outcome, and the review covers at
  least the authentication events, the commands issued and the session durations.
- **Security Objective:** Remote administration is read, not only performed.
- **Risk:** A remote administration capability that is never reviewed is one that
  nobody is watching. The review is what converts the record into a detection.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a review is performed at a defined interval, and that the interval
     is recorded.
  2. Confirm that the review produces a recorded outcome, and review the outcome
     records for the period.
  3. Confirm that the review covers the authentication events, the commands issued
     and the session durations.
  4. Confirm that a finding from the review is followed up, and that the follow-up
     is recorded.
- **Expected Result:** Remote administrative activity is reviewed on a defined cycle,
  the review produces a recorded outcome, and findings are followed up.
- **Evidence:** The review procedure, the review records, and the follow-up records.
- **Remediation:** Schedule the review with a named owner and a defined interval, and
  require a recorded outcome. Where the volume of records makes manual review
  impractical, apply a filter and record the filter.
- **References:** NIST SP 800-53 Rev. 5, AU-6, Audit Review, Analysis, and Reporting
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 4
  — <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-REMOTE-008 Remote Administration Is Monitored for Anomalous Behaviour

- **Requirement:** The remote administration capability is monitored for anomalous
  behaviour, including authentication from unfamiliar sources, authentication
  failures, sessions at unusual times, and sessions of unusual duration, and the
  monitoring produces an alert.
- **Security Objective:** Misuse of remote administration is detected.
- **Risk:** A remote administration capability that is monitored only by its own
  logs is one that is monitored by the same party that is being monitored.
- **Applicability:** Applies to every server that is administered remotely.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the monitoring rules exist for the behaviours listed in the
     requirement, and record their names and thresholds.
  2. Confirm that the alerts reach a named destination, and review the alert records
     for the period.
  3. Confirm that the time source for the host is synchronised, so that the
     monitoring is meaningful.
  4. Confirm that the monitoring covers every remote administration protocol in use,
     and that a protocol that is added triggers a review of the monitoring coverage.
- **Expected Result:** The remote administration capability is monitored with alerts
  that are triaged.
- **Evidence:** The monitoring rule list, the alert records, and the time
  synchronisation status.
- **Remediation:** Implement the missing monitoring rules, and add a review of the
  monitoring coverage to the change procedure for the remote administration protocol.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3,
  Incident Response Recommendations and Considerations for Cybersecurity Risk
  Management — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| SRV-REMOTE-001 | Remote Administration Uses an Encrypted Protocol | Required | NOT-TESTED | | | | |
| SRV-REMOTE-002 | Each Remote Administrator Is Individually Identified | Required | NOT-TESTED | | | | |
| SRV-REMOTE-003 | Remote Administration Requires Multi-Factor Authentication | Required | NOT-TESTED | | | | |
| SRV-REMOTE-004 | Remote Administration Is Restricted to the Management Network | Required | NOT-TESTED | | | | |
| SRV-REMOTE-005 | Idle and Long-Lived Sessions Are Terminated | Required | NOT-TESTED | | | | |
| SRV-REMOTE-006 | Remote Administrative Sessions Are Recorded | Required | NOT-TESTED | | | | |
| SRV-REMOTE-007 | Administrative Activity Is Reviewed | Required | NOT-TESTED | | | | |
| SRV-REMOTE-008 | Remote Administration Is Monitored for Anomalous Behaviour | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- IETF RFC 4253, _The Secure Shell (SSH) Transport Layer Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4253> — IETF Trust legal provisions
- IETF RFC 6242, _Using the NETCONF Protocol over Secure Shell (SSH)_ (2011) —
  <https://www.rfc-editor.org/info/rfc6242> — IETF Trust legal provisions
- IETF RFC 8907, _The Terminal Access Controller Access-Control System Plus (TACACS+)
  Protocol_ (2020) — <https://www.rfc-editor.org/info/rfc8907> — IETF Trust legal
  provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
