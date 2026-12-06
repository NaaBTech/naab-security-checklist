# Server Time Synchronisation

## Metadata

- **Checklist ID:** SRV-TIME
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Semiannual
- **Applicable Environments:** Every server in the environment, regardless of operating system or role
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A server's clock is the timestamp on every record it produces, and the timestamp is
what makes those records usable as evidence. A log entry that cannot be correlated with
the events it records, a certificate whose validity window has shifted, a Kerberos
ticket whose lifetime is wrong, and an audit trail whose order is ambiguous all have
the same cause: a clock that is not trustworthy.

This checklist states the universal requirements. The platform-specific implementation
of each requirement — the time daemon, the configuration and the verification command
— is held in the technology profiles.

## 2. Scope

**In scope**

- The source the server synchronises to, and how that source is chosen
- The authentication of the time source where the protocol supports it
- The monitoring of the server's offset from its source
- The protection of the time infrastructure from the hosts it serves
- The consistency of the server's clock with the identity and certificate lifetimes
  it enforces
- The integrity of the timestamps in the audit record

**Out of scope**

- The network path to the time source — see
  [02 · Network Security](../02-network-security/index.md)
- The protocol-level security of NTP and NTS — see
  [Secure Network Protocols](../02-network-security/secure-network-protocols.md)
- The host firewall configuration — see
  Linux Firewall Security and
  Windows Firewall Security

## 3. Applicability

Every control applies to every server. A server that does not maintain a clock — an
appliance whose time is derived from a network service — records the controls it
cannot satisfy as not applicable with a written justification.

## 4. Prerequisites

- **Access required:** the time synchronisation configuration, the list of time sources,
  the clock offset records, and the time infrastructure inventory.
- **Permissions:** administrative privilege on every in-scope server.
- **Preparation:** record the time daemon in use on each server and its version, because
  the configuration commands are daemon specific.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control changes the time daemon's configuration or
restarts the service.

## 5. Security Checklist

### SRV-TIME-001 Time Sources Are Explicit and Authorised

- **Requirement:** The server synchronises to sources that are explicitly configured by
  the administrator, and the sources are the organisation's designated time sources,
  and no other source — including one that announces itself on the network — can set
  the server's clock.
- **Security Objective:** The server's clock is set only by sources the organisation
  trusts.
- **Risk:** A time daemon that accepts a source from the network at large can be
  told any time by anyone who can reach it. The clock becomes an attacker's input to
  every certificate check, every ticket lifetime and every audit record.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the configured time sources. On Linux, `timedatectl show` reports the
     current time source and the synchronisation state, and the configuration is in
     `/etc/chrony/chrony.conf` for chrony or `/etc/systemd/timesyncd.conf` for
     systemd-timesyncd; both commands require no administrative privilege. On
     Windows, `w32tm /query /source` reports the source and `w32tm /query /status`
     reports the stratum and the last synchronisation time; both require
     administrative privilege.
  2. Confirm that no source is configured by discovery or broadcast, and that the
     daemon does not accept a source that merely announces itself.
  3. Confirm that the sources are the organisation's designated time sources, and
     record them.
  4. Confirm that the sources are reachable only over the permitted path, and that
     the management network is the path where one exists.
- **Expected Result:** The sources are explicitly configured, designated and
  authorised, and no other source can set the clock.
- **Evidence:** The time daemon configuration, the source listing, and the
  designated-source record.
- **Remediation:** Configure the designated sources explicitly, and disable broadcast
  and discovery. Apply the change in a maintenance window, because a misconfigured
  source list stops synchronisation for every host that uses it.
- **References:** NIST SP 800-53 Rev. 5, AU-8, Time Stamps —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; IETF RFC 5905, Network Time
  Protocol Version 4, Section 6 —
  <https://www.rfc-editor.org/info/rfc5905>

### SRV-TIME-002 Time Sources Are Authenticated Where the Protocol Supports It

- **Requirement:** Where the time protocol supports authentication — the Network Time
  Security extension — it is used for the sources on which the organisation depends
  for the accuracy of its timestamps, and the authentication is verified to be
  operating rather than merely configured.
- **Security Objective:** A source that cannot be authenticated cannot move the
  server's clock.
- **Risk:** The common time protocol provides no authentication in its default
  configuration, so a source that announces itself as a time server is accepted.
  An attacker on the path can move the clock by a few seconds and invalidate the
  certificate and ticket checks that depend on it.
- **Applicability:** Applies to every server. Where the organisation's time sources
  cannot support authenticated time, the control is recorded as not applicable with
  a written justification, and the residual risk is recorded.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the time daemon's support for authenticated time, and whether it is
     enabled.
  2. Confirm that the designated sources are configured for authenticated time, and
     that the authentication is verified to be operating — the daemon's status
     reports the source as authenticated, not merely as configured.
  3. Confirm that the authentication keys are managed through the organisation's
     key management procedure.
  4. Where a source cannot support authenticated time, record the source, the
     reason, and the compensating control.
- **Expected Result:** Authenticated time is used for the sources on which the
  organisation depends, and the authentication is verified to be operating.
- **Evidence:** The time daemon configuration, the source status, and the key
  management record.
- **Remediation:** Enable authenticated time on the sources and on the daemons, and
  verify the authentication before relying on it. Where a source cannot support it,
  restrict it to the management network and record the residual risk.
- **References:** IETF RFC 8915, Network Time Security for the Network Time Protocol,
  Section 3 — <https://www.rfc-editor.org/info/rfc8915>; NIST SP 800-53 Rev. 5,
  SC-23, Session Authenticity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-TIME-003 Clock Drift Is Monitored and Alerted

- **Requirement:** The server's offset from its time source is monitored, and an alert
  is raised when the offset exceeds the threshold at which the server's timestamps
  can no longer be relied upon, and the threshold is recorded.
- **Security Objective:** A clock that has drifted is detected.
- **Risk:** A server whose clock drifts produces records whose timestamps are wrong
  in a way that is not visible. The drift is usually discovered when an
  investigation depends on the timestamp, which is the worst moment to discover it.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the offset monitoring. On Linux, `timedatectl show` reports the offset
     and the synchronisation state; on Windows, `w32tm /query /status` reports the
     phase offset and the stratum. Both commands require no administrative
     privilege beyond read access.
  2. Confirm the threshold at which an alert is raised, and that it is recorded.
  3. Confirm that the alert reaches a named destination, and review the alert
     records for the period.
  4. Confirm that the threshold is set from the investigation requirement rather
     than from the daemon's default, because the default is usually too loose.
- **Expected Result:** The offset is monitored, the threshold is recorded, and an
  alert is raised and triaged when it is exceeded.
- **Evidence:** The offset monitoring configuration, the threshold, the alert
  configuration, and the alert records.
- **Remediation:** Implement the offset monitoring and the alert, and set the
  threshold from the investigation requirement. Where the daemon's own reporting is
  insufficient, use a monitoring tool that polls the offset.
- **References:** NIST SP 800-53 Rev. 5, AU-8, Time Stamps —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-TIME-004 The Time Infrastructure Is Protected From the Hosts It Serves

- **Requirement:** The time server is managed from a separate network path from the
  one it serves, its administrative access is restricted to the designated
  administrative sources, and the hosts it serves cannot alter its configuration or
  its clock.
- **Security Objective:** A host that depends on the time server cannot move it.
- **Risk:** A time server that is reachable from the hosts it serves, and that
  accepts configuration changes from them, is a server whose clock is set by the
  hosts. The time infrastructure is then no more trustworthy than the hosts.
- **Applicability:** Applies to every environment that operates a time server. Where
  the time is obtained from an external source and no internal server is operated,
  the control is recorded as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the time server's management interface is on the management network,
     and that the network it serves is not a path to it.
  2. Confirm that administrative access to the time server is restricted to the
     designated administrative sources, and that it uses encrypted administration
     with individual accounts.
  3. Confirm that the hosts the server serves cannot alter its configuration or its
     clock, and that the access is restricted at the device rather than only at the
     network layer.
  4. Confirm that the time server's own logs are collected and forwarded to the
     central store.
- **Expected Result:** The time server is managed from a separate path, its
  administrative access is restricted, and the hosts it serves cannot alter it.
- **Evidence:** The time server's interface listing, its management access
  configuration, and its log forwarding configuration.
- **Remediation:** Move the time server's management onto the management network,
  restrict its administrative access, and ensure that the hosts it serves cannot
  alter its configuration. Apply the change with a rollback, because moving the
  management path while the administrator is connected through it will terminate the
  session.
- **References:** NIST SP 800-53 Rev. 5, SC-44, Alternate Processing Site —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 3
  — <https://csrc.nist.gov/pubs/sp/800/92/final>

### SRV-TIME-005 The Server's Clock Is Consistent With the Lifetimes It Enforces

- **Requirement:** The server's clock is accurate enough that the validity windows of
  the certificates it presents and the tickets it issues are not shifted into the
  past or the future by more than the tolerance the investigation and
  authentication requirements allow.
- **Security Objective:** A certificate or ticket that is valid is accepted, and one
  that is not valid is refused.
- **Risk:** A server whose clock is shifted by minutes can present a certificate
  that is not yet valid, or accept one that has expired, or issue a ticket whose
  lifetime extends beyond what the policy permits. The shift is usually discovered
  when a user cannot connect, which is the moment it becomes an incident.
- **Applicability:** Applies to every server that presents a certificate or issues a
  ticket.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the offset of the server's clock from its designated source, and
     compare it with the tolerance.
  2. Confirm the validity window of the certificate the server presents, and
     confirm that the server's clock is within it.
  3. Confirm the ticket lifetime and the renewal policy, and that the server's clock
     is consistent with both.
  4. Confirm that the tolerance is recorded and is consistent across the
     certificate and the ticket lifetimes.
- **Expected Result:** The server's clock is within the tolerance, the certificate
  is in date, and the ticket lifetime is consistent with the policy.
- **Evidence:** The clock offset, the certificate validity window, the ticket
  lifetime, and the recorded tolerance.
- **Remediation:** Correct the time source or the synchronisation configuration, and
  record the tolerance. Where the clock cannot be corrected immediately, record the
  residual risk and the review date.
- **References:** NIST SP 800-53 Rev. 5, SC-12, Cryptographic Key Establishment and
  Management — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; IETF RFC 5905,
  Section 4 — <https://www.rfc-editor.org/info/rfc5905>

### SRV-TIME-006 The Timestamps in the Audit Record Are Integrity-Protected

- **Requirement:** The timestamps in the audit record are generated by the host's own
  clock and are not modifiable by the accounts that the audit records, and the
  timestamp format is consistent across the estate so that records from different
  hosts can be correlated.
- **Security Objective:** The audit record's timestamps are trustworthy and
  comparable.
- **Risk:** An audit record whose timestamp can be altered by the account that is
  being audited is not evidence. A timestamp format that differs between hosts
  prevents correlation, and a correlation that is attempted anyway produces a
  conclusion that is confidently wrong.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the timestamp format used by the audit facility, and confirm that it is
     consistent across the estate.
  2. Confirm that the timestamp is generated by the audit facility and not by the
     process being audited.
  3. Confirm that the timestamp cannot be altered by the accounts that the audit
     records, and that the audit configuration is protected.
  4. Confirm that the timestamps in the audit record correlate with the timestamps
     in the central store, and that the correlation was verified.
- **Expected Result:** The timestamps are generated by the audit facility, are
  protected from alteration, use a consistent format, and correlate with the central
  store.
- **Evidence:** The audit configuration, the timestamp format, and the correlation
  verification.
- **Remediation:** Standardise the timestamp format across the estate, and ensure
  that the audit facility generates the timestamp. Where the audit facility cannot
  generate the timestamp, record the limitation and the compensating control.
- **References:** NIST SP 800-53 Rev. 5, AU-8, Time Stamps —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| SRV-TIME-001 | Time Sources Are Explicit and Authorised | Required | NOT-TESTED | | | | |
| SRV-TIME-002 | Time Sources Are Authenticated Where the Protocol Supports It | Required | NOT-TESTED | | | | |
| SRV-TIME-003 | Clock Drift Is Monitored and Alerted | Required | NOT-TESTED | | | | |
| SRV-TIME-004 | The Time Infrastructure Is Protected From the Hosts It Serves | Required | NOT-TESTED | | | | |
| SRV-TIME-005 | The Server's Clock Is Consistent With the Lifetimes It Enforces | Required | NOT-TESTED | | | | |
| SRV-TIME-006 | The Timestamps in the Audit Record Are Integrity-Protected | Required | NOT-TESTED | | | | |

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
- IETF RFC 5905, _Network Time Protocol Version 4: Protocol and Algorithms
  Specification_ (2010) — <https://www.rfc-editor.org/info/rfc5905> — IETF Trust legal
  provisions
- IETF RFC 8915, _Network Time Security for the Network Time Protocol_ (2020) —
  <https://www.rfc-editor.org/info/rfc8915> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
