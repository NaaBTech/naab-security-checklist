# Windows RDP Security

## Metadata

- **Checklist ID:** WND-RDP
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations where RDP is used
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Remote Desktop Protocol is the most common remote administration channel on Windows, and
it is also the most commonly attacked. A host that offers RDP without network-level
authentication, without encryption, or without session limits is a host that can be
reached by anyone who can reach the port, and that retains an open session after the
administrator has left.

This checklist states the requirements for securing RDP, from the authentication that
precedes the session, through the encryption that protects it, to the monitoring that
detects its misuse.

## 2. Scope

**In scope**

- The network-level authentication requirement
- The TLS configuration
- The port configuration
- The session limits
- The RDP gateway
- The multi-factor authentication
- The monitoring of RDP
- The RDP hardening

**Out of scope**

- The identity that logs in — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The host firewall — see
  [Windows Firewall Security](windows-firewall-security.md)
- The local security policy — see
  [Windows Local Security Policy](windows-local-security-policy.md)
- The remote administration protocol in general — see
  [Server Remote Administration](server-remote-administration.md)

## 3. Applicability

Every control applies to every Windows host in the environment where RDP is used. The
controls are implemented through Group Policy, the local security policy and the RDP
configuration. The effective settings are read from the host.

## 4. Prerequisites

- **Access required:** the RDP configuration, the Group Policy objects that apply to the
  host, the RDP gateway configuration, and the event logs.
- **Permissions:** administrative privilege on every in-scope host.
- **Preparation:** record the operating system version and the RDP configuration of each
  host.
- **Authorisation:** all verification procedures are passive. Where a control requires a
  test session, it is marked active and requires written authorisation.

### Verification safety

All controls are passive. No control changes a configuration value or restarts a service.

## 5. Security Checklist

### WND-RDP-001 Network Level Authentication Is Required

- **Requirement:** Network Level Authentication is required for every RDP connection, and
  the host does not accept a connection that does not present credentials before the
  session is established.
- **Security Objective:** Credentials are validated before a session is created.
- **Risk:** A host that accepts a connection without network-level authentication
  creates a session for any client that reaches the port, and the session consumes
  resources and presents an attack surface before the credential is checked. Network
  Level Authentication is the control that moves the credential check ahead of the
  session.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective RDP configuration from the local security policy or the Group
     Policy result.
  2. Confirm that Network Level Authentication is required.
  3. Confirm that the setting is enforced through Group Policy, and that the local
     preference does not override it.
  4. Record the effective value and the source of the policy.
- **Expected Result:** Network Level Authentication is required on every RDP connection.
- **Evidence:** The RDP configuration and the Group Policy result.
- **Remediation:** Enable Network Level Authentication through Group Policy, and record
  the change.
- **References:** NIST SP 800-53 Rev. 5, AC-17, Remote Access —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Remote Desktop Services — <https://www.cisecurity.org/cis-benchmarks>

### WND-RDP-002 RDP Uses TLS for Encryption

- **Requirement:** RDP is configured to use TLS for the encryption of the session, and
  the security layer is set to TLS, and the certificate used is valid and trusted.
- **Security Objective:** The RDP session cannot be intercepted or modified.
- **Risk:** An RDP session that is not encrypted with TLS is a session whose content,
  including the keystrokes and the screen, can be intercepted by anyone with network
  position. A session that uses a self-signed or expired certificate presents the
  appearance of encryption without the verification.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective RDP security layer setting from the local security policy or the
     Group Policy result.
  2. Confirm that the security layer is set to TLS.
  3. Confirm that the certificate used is valid, trusted and not expired, and that the
     certificate's subject matches the host.
  4. Confirm that TLS 1.0 and TLS 1.1 are not permitted.
  5. Record the effective setting and the certificate.
- **Expected Result:** RDP uses TLS with a valid, trusted certificate.
- **Evidence:** The RDP security layer setting and the certificate.
- **Remediation:** Set the security layer to TLS through Group Policy, and install a
  valid certificate. Apply the change with a tested rollback.
- **References:** NIST SP 800-52 Rev. 2 (under review), Guidelines for the Selection, Configuration,
  and Use of Transport Layer Security (TLS) Implementations —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>; NIST SP 800-53 Rev. 5, SC-8,
  Transmission Confidentiality and Integrity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-RDP-003 The RDP Port Is Reviewed and Restricted

- **Requirement:** The RDP listening port is reviewed, and where the organisation's
  policy requires it, the default port is changed, and the port is restricted to the
  designated administrative sources.
- **Security Objective:** RDP is not reachable from the segments that the host serves.
- **Risk:** RDP on the default port is scanned continuously by automated tools, and a
  host that exposes it to the entire network is a host that is being probed. The
  restriction of the source is the control that limits the exposure, regardless of the
  port.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the RDP listening port from the registry or the Group Policy result.
  2. Confirm that the port is restricted to the designated administrative sources
     through the host firewall.
  3. Confirm that the host firewall enforces the restriction, and that no user or
     server segment is permitted.
  4. Record the port and the restriction.
- **Expected Result:** The RDP port is reviewed and restricted to the designated
  sources.
- **Evidence:** The port configuration and the firewall rule.
- **Remediation:** Restrict the port through the host firewall, and change the port
  where the policy requires it. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SC-7, Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1,
  Guidelines on Firewalls and Firewall Policy —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### WND-RDP-004 Session Limits Are Enforced

- **Requirement:** RDP sessions are subject to an idle timeout, a maximum session
  duration, and a limit on the number of concurrent sessions, and the limits are
  enforced by the host.
- **Security Objective:** An RDP session does not remain open indefinitely and does not
  exceed the permitted concurrency.
- **Risk:** A session that is not terminated remains open after the administrator has
  left, and the session token is the credential. A host that permits an unlimited
  number of concurrent sessions can be exhausted by connections, which is a denial of
  service.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective session limit settings from the local security policy or the
     Group Policy result.
  2. Confirm that the idle timeout, the maximum session duration and the concurrent
     session limit are set and meet the organisation's session policy.
  3. Confirm that the limits are enforced by the host and cannot be extended by the
     client.
  4. Record the effective values and the source of the policy.
- **Expected Result:** Session limits are configured and enforced by the host.
- **Evidence:** The session limit configuration and the organisation's session policy.
- **Remediation:** Configure idle, disconnected, and maximum session timeouts under Group
  Policy `Computer Configuration → Administrative Templates → Windows Components → Remote
  Desktop Services → Remote Desktop Session Host → Session Time Limits`, restrict concurrent
  sessions under `Connections → Limit number of connections`, run `gpupdate /force`, and
  record the change.
- **References:** NIST SP 800-53 Rev. 5, AC-12, Session Termination —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5, SC-10,
  Network Disconnect — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-RDP-005 RDP Gateway Is Used for External Access

- **Requirement:** RDP access from outside the management network is provided only
  through an RDP gateway that authenticates the user and authorises the connection, and
  the direct RDP port is not reachable from outside.
- **Security Objective:** External RDP access is mediated and audited.
- **Risk:** A host that is reachable on the RDP port from outside the management
  network is a host that is reachable by anyone who can reach the port. An RDP gateway
  is the control that authenticates the user, authorises the connection and records
  the session, which is the difference between a reachable host and a managed one.
- **Applicability:** Applies to every Windows host where RDP is used from outside the
  management network.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether RDP is used from outside the management network, and record the
     justification if it is not.
  2. Confirm that an RDP gateway is configured, and that the gateway authenticates the
     user and authorises the connection.
  3. Confirm that the direct RDP port is not reachable from outside the management
     network, and that the gateway is the only path.
  4. Confirm that the gateway records the sessions and that the records are reviewed.
- **Expected Result:** External RDP access uses an RDP gateway, and the direct port is
  not reachable.
- **Evidence:** The gateway configuration and the reachability test.
- **Remediation:** Configure an RDP gateway and restrict the direct port to the
  management network. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-17, Remote Access —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security
  Documentation, Remote Desktop Gateway —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-RDP-006 Multi-Factor Authentication Is Required for RDP

- **Requirement:** RDP access requires a second authentication factor in addition to the
  account credential, and the factor is enforced for all users without a time-bounded
  exception.
- **Security Objective:** Possession of a password is not sufficient to establish an
  RDP session.
- **Risk:** RDP is the highest-value target for a credential compromise, and a
  password alone is phishable and is frequently present in breach data. A second
  factor is the control that prevents a compromised password from becoming a
  compromised host.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the authentication configuration of the RDP service, and that a second
     factor is required.
  2. Confirm that the second factor is enforced through the RDP gateway or through the
     host, and that the enforcement is recorded.
  3. Confirm that no user is exempt, and that any exception is recorded with an
     approver and a review date.
  4. Confirm that the authentication event is audited.
- **Expected Result:** Every RDP session requires a second factor, and no user is exempt
  without a recorded, time-bounded exception.
- **Evidence:** The authentication configuration and the exception register.
- **Remediation:** Enforce multi-factor authentication on RDP, and remove any
  exemption that is not recorded and time-bounded.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST
  SP 800-63B-4, Digital Identity Guidelines —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WND-RDP-007 RDP Activity Is Monitored

- **Requirement:** RDP activity, including logon events, session durations, and
  authentication failures, is monitored, and the monitoring produces an alert that
  reaches a named destination.
- **Security Objective:** Misuse of RDP is detected.
- **Risk:** An RDP capability that is monitored only by its own logs is one that is
  monitored by the same party that is being monitored. The monitoring is what converts
  the record into a detection.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that monitoring exists for RDP logon events, session durations and
     authentication failures, and record the rule names and thresholds.
  2. Confirm that the alerts reach a named destination, and review the alert records
     for the period.
  3. Confirm that the time source for the host is synchronised.
  4. Confirm that the monitoring covers every RDP endpoint in use.
- **Expected Result:** RDP activity is monitored with alerts that are triaged.
- **Evidence:** The monitoring rule list, the alert records, and the time
  synchronisation status.
- **Remediation:** Implement the missing monitoring rules, and add a review of the
  monitoring coverage to the change procedure for RDP.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3, Incident
  Response Recommendations and Considerations for Cybersecurity Risk Management —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### WND-RDP-008 RDP Is Hardened Against Known Attack Paths

- **Requirement:** RDP is hardened against the known attack paths, including disabling
  the storage of credentials in the client, restricting the drives and devices that
  can be redirected, and disabling the clipboard and printer redirection where the
  organisation's policy requires it.
- **Security Objective:** An RDP session does not become a channel for data exfiltration
  or credential theft.
- **Risk:** An RDP session that permits drive redirection, clipboard redirection and
  the storage of credentials in the client is a session through which data can be
  exfiltrated and credentials can be stolen. Each redirection is a channel that an
  attacker can use to move data or to plant a file on the client.
- **Applicability:** Applies to every Windows host where RDP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective RDP hardening settings from the local security policy or the
     Group Policy result.
  2. Confirm that the storage of credentials in the client is disabled.
  3. Confirm that drive redirection is restricted, and that clipboard and printer
     redirection are disabled where the policy requires it.
  4. Confirm that the settings are enforced through Group Policy.
  5. Record the effective settings and the source of the policy.
- **Expected Result:** RDP is hardened against the known attack paths.
- **Evidence:** The RDP hardening configuration.
- **Remediation:** Set the hardening values through Group Policy, and record the
  change. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Remote Desktop Services — <https://www.cisecurity.org/cis-benchmarks>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-RDP-001 | Network Level Authentication Is Required | Required | NOT-TESTED | | | | |
| WND-RDP-002 | RDP Uses TLS for Encryption | Required | NOT-TESTED | | | | |
| WND-RDP-003 | The RDP Port Is Reviewed and Restricted | Required | NOT-TESTED | | | | |
| WND-RDP-004 | Session Limits Are Enforced | Required | NOT-TESTED | | | | |
| WND-RDP-005 | RDP Gateway Is Used for External Access | Required | NOT-TESTED | | | | |
| WND-RDP-006 | Multi-Factor Authentication Is Required for RDP | Required | NOT-TESTED | | | | |
| WND-RDP-007 | RDP Activity Is Monitored | Recommended | NOT-TESTED | | | | |
| WND-RDP-008 | RDP Is Hardened Against Known Attack Paths | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-52 Rev. 2 (under review), _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security (TLS) Implementations_ (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- CIS Benchmarks, _Microsoft Windows Server_ —
  <https://www.cisecurity.org/cis-benchmarks> — proprietary member-gated
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
