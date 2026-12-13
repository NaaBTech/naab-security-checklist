# Network Access Control

## Metadata

- **Checklist ID:** NET-NAC
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments in which devices are admitted onto the network by policy rather than by presence
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Network access control is the mechanism that turns a physical or radio connection into
a decision. It answers two separate questions that are frequently conflated: _is this
device permitted to be here at all_, and _given that it is here, what may it do_.

This checklist verifies the properties of the admission decision itself: what the
admission criterion is, what happens to a device that fails it, how the decision is
authenticated between the network and the system that makes it, what the device's own
credentials are protected by, what happens when the posture check cannot be reached,
what the device is permitted to do once admitted, and how the whole mechanism is
monitored.

The controls also treat the exception path as a first-class concern. Networks in
practice contain printers, cameras, building systems, laboratory equipment and
personal devices that cannot be admitted. The question is not whether exceptions exist
but whether they are decided, scoped and monitored, or whether they are simply
accommodated by disabling the control.

## 2. Scope

**In scope**

- The admission criterion and its enforcement
- The remediation path for devices that fail admission
- The authentication protocol used between the network and the policy backend, and the
  separation of the device credential from the backend credential
- The protection of the supplicant's configuration and the device's own credential
- The posture evaluation and its failure behaviour
- The authorisation assigned at admission
- The monitoring of admission events, failures and unadmitted devices
- The handling of devices that cannot be admitted

**Out of scope**

- The firewall and segmentation that constrain what an admitted device can reach — see
  [Network Segmentation and Isolation](network-segmentation.md) and
  [Firewall Security](firewall-security.md)
- The wireless security mode and the radio environment — see
  [Wireless Network Security](wireless-network-security.md)
- The identity lifecycle and the factors themselves — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Endpoint hardening of the admitted device — see
  [17 · Endpoint Security](../17-endpoint-security/index.md)

## 3. Applicability

Every control applies to any environment that admits devices by policy. An
environment in which devices are admitted by presence alone — a small office network
with no admission mechanism — records each control as not applicable with a written
justification, and the residual risk is recorded.

Two controls bind only in particular circumstances: the posture-evaluation control
where the environment performs no posture check, and the exception-path control where
the environment admits every device.

## 4. Prerequisites

- **Access required:** the network access controller configuration, the authentication
  and authorisation policy, the backend server configuration, the admission event log
  and the exception register.
- **Permissions:** read access to the network access controller and to the backend.
  The backend's shared secret is not read during this assessment; the control is
  verified from the configuration and the key management records.
- **Preparation:** record the platform and software version of the network access
  controller and of the backend, and list the device classes the environment admits
  and the classes it does not.
- **Authorisation:** all procedures are passive. No control requires a device to
  associate, authenticate or be moved to a remediation path, and no control
  re-authenticates a device.

### Verification safety

All controls are read-only. In particular, no control attempts an association from a
test device, no control tests a credential, and no control moves a device between
networks. The verification of the remediation path is by inspection of the
configuration rather than by moving a device into it.

## 5. Security Checklist

### NET-NAC-001 The Admission Criterion Is Defined and Applied to Every Device

- **Requirement:** The environment states what admission requires — device identity,
  certificate, posture assessment, or a combination — and every device that connects
  to a controlled segment is subject to that criterion, with the exceptions identified
  individually and recorded.
- **Security Objective:** Membership of the network is a decision, not a consequence of
  being plugged in.
- **Risk:** A network in which admission is not enforced provides the appearance of
  control without the substance. An attacker with physical access to a wall socket or
  a copy of a configuration file obtains the same access as an authorised device.
- **Applicability:** Applies to every controlled segment in the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the admission criterion is documented, including which device classes are
     subject to it and which are not.
  2. Confirm that the criterion is enforced at the access layer. On a Cisco Catalyst
     switch, `show authentication sessions interface <port> details` displays the
     session/method state for the port (and configuration via
     `show running-config interface <port>`); on an Aruba controller,
     `show dot1x authentication` displays the port-level configuration; read access
     in an operational role is sufficient.
  3. Confirm that the ports serving the controlled segments have the criterion
     applied, and record the ports where it is not.
  4. Confirm that the exceptions are recorded individually with the device, the reason,
     the compensating controls and the review date.
- **Expected Result:** Every controlled port enforces the documented criterion, and the
  exceptions are individually recorded.
- **Evidence:** The admission policy, the port-level configuration listing, and the
  exception register.
- **Remediation:** Apply the criterion to the ports where it is missing, starting with
  those in the most exposed locations. Where a device genuinely cannot be admitted,
  record it as an exception with the compensating controls rather than leaving the port
  unenforced and unrecorded.
- **References:** NIST SP 800-153, Guidelines for Securing Wireless Local Area
  Networks, Section 4 — <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-207,
  Zero Trust Architecture, Section 3 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-NAC-002 Devices That Fail Admission Are Confined to a Remediation Path

- **Requirement:** A device that does not satisfy the admission criterion is assigned
  to a network that provides only the services needed to bring it into compliance, and
  from which it cannot reach the internal environment, and the assignment is enforced by
  the network rather than by the device.
- **Security Objective:** A device that fails admission is present but harmless.
- **Risk:** When a failing device is simply disconnected, the user reconnects it to a
  different port, plugs it into a port that is not controlled, or the failure is
  bypassed by an operator who enables the port. A remediation path that still has a
  route to the internal network converts a failed admission into an admitted device
  with extra steps.
- **Applicability:** Applies to every controlled segment where admission can fail.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the remediation path exists and is assigned by the network. On a Cisco
     Catalyst switch, `show authentication sessions interface <port> details` and the
     authentication host-mode configuration display the fallback assignment; read
     access in an operational role is sufficient.
  2. Confirm the enforcement point policy for the remediation network denies traffic to
     the internal segments, and that the remediation network is not permitted to reach
     the management plane.
  3. Confirm that the remediation path provides only the services it needs — update
     services, a management page, certificate enrolment — and record which services
     those are.
  4. Confirm that a device can reach the remediation path from a controlled port and
     that the assignment is made by the switch rather than by the device's own
     configuration.
- **Expected Result:** A failing device is assigned to a network that cannot reach the
  internal environment, and the assignment is enforced by the network.
- **Evidence:** The fallback configuration, the remediation network's policy, the
  service list, and the enforcement point at the port.
- **Remediation:** Configure the fallback assignment on the controlled ports and
  restrict the remediation network at the enforcement point. Confirm that the
  remediation network's own address range is not routable to the internal segments.
- **References:** NIST SP 800-207, Section 3 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-NAC-003 Admission Uses a Backend Protocol With Separate Device and Backend Credentials

- **Requirement:** The network access controller authenticates devices to a
  centralisation server using RADIUS or TACACS+, the credential the controller uses to
  reach that server is not the credential the device presents, the credential is
  transmitted over a protected channel, and the backend's own administrative access is
  restricted and individually attributable.
- **Security Objective:** The trust between the network and the policy backend rests on
  a credential that the devices cannot obtain.
- **Risk:** Where the device credential and the backend credential are the same secret,
  or where the controller's traffic to the backend is unprotected, a device that
  learns the shared secret can impersonate the controller to the backend and have its
  own admission decided by itself.
- **Applicability:** Applies to every controlled segment where admission is
  centralised. A segment where the decision is made locally by the network device
  records the equivalent mechanism.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the backend protocol in use and that it is a modern one. On a Cisco
     Catalyst switch, `show run | include radius` and `show run | include tacacs`
     display the configured servers and the shared secret references; read access in
     an operational role is sufficient.
  2. Confirm that the traffic to the backend is protected. RADIUS over TLS, as defined
     by the radsec specification, and TACACS+ over TLS both protect the credential in
     transit; confirm the transport configuration.
  3. Confirm that the backend credential is distinct from the device credential, and
     that it is stored in the network device's protected credential store rather than
     in the configuration as plaintext. On Cisco IOS the secret is written inline in
     the RADIUS server definition — `radius server <name>` then `key {0|6|7} <secret>`;
     there is no key-name indirection. A type-0 secret is plaintext and **is**
     displayed by `show running-config` (flag it on sight); types 6/7 are stored
     encrypted and do not expose the plaintext.
  4. Confirm that the backend's shared secrets are unique per client device, are not
     the vendor default, and are rotated at a defined interval.
  5. Confirm that the backend's administrative access is restricted to the
     administrative sources and uses individual accounts.
- **Expected Result:** The admission decision rests on a backend credential distinct
  from the device credential, protected in transit and in storage.
- **Evidence:** The controller's backend configuration, the transport configuration, the
  backend's shared secret inventory with its rotation dates, and the backend's
  administrative access configuration.
- **Remediation:** Replace any shared or default backend credential with a unique
  secret, move the transport to a protected channel, and separate the device
  credential from the backend credential. Rotating the backend credential requires
  coordination with the backend, so plan it as a change with a rollback.
- **References:** IETF RFC 8907, The Terminal Access Controller Access-Control System
  Plus (TACACS+) Protocol, Section 3 —
  <https://www.rfc-editor.org/info/rfc8907>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-NAC-004 The Supplicant Configuration and the Device's Own Credential Are Protected

- **Requirement:** The credential the device presents is held in protected storage on the
  device, the supplicant configuration on the device cannot be changed without an
  administrative action, and the device's credential is not a shared value across
  devices.
- **Security Objective:** Possession of a device does not yield a credential that can
  be used from another device, and a local user cannot reconfigure the device to
  associate to a different network.
- **Risk:** Where the supplicant configuration can be edited by a local user, the
  device can be pointed at an attacker-controlled network and the credential it holds
  can be captured. Where the credential is shared across devices, one stolen device
  yields the credential for all of them.
- **Applicability:** Applies to every device the organisation manages and admits by
  certificate or by machine credential.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the credential storage. On Windows, `netsh lan show profiles` lists the
     wired profiles (optionally `interface="<name>"` to scope by interface). The LAN
     context has no per-profile detail command equivalent to `netsh wlan show
     profile name=...` — detail beyond the listing comes from the exported profile
     XML or Group Policy; the credential itself is not returned by these commands
     and they require no administrative privilege to confirm that the profile does
     not expose it.
  2. Confirm that the supplicant configuration is protected against local
     modification — that the device's local users cannot add or alter a network
     profile without administrative rights, and that the configuration is managed
     centrally.
  3. Confirm that the credential is unique to the device. A certificate issued per
     device satisfies this; a shared account, a shared machine password or a shared
     pre-shared key does not, unless it is confined to a documented exception.
  4. Confirm that a lost or retired device's credential is revoked, and record the
     observed revocation time.
- **Expected Result:** The credential is unique per device, held in protected storage,
  and the supplicant configuration cannot be altered by a local user.
- **Evidence:** The profile configuration, the management state of the device, the
  credential issuance record, and the revocation record with its propagation time.
- **Remediation:** Issue a unique credential per device, protect the supplicant
  configuration through central management, and ensure revocation is automated
  through the identity lifecycle rather than dependent on a manual list.
- **References:** NIST SP 800-153, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-63B-4, Section 2 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-NAC-005 Posture Evaluation Fails Closed, and Its Failure Behaviour Is Defined

- **Requirement:** Where the environment performs a posture or compliance check as part
  of admission, the check is performed before the device is admitted, and when the
  posture service cannot be reached, or returns an error, or returns a result that
  cannot be interpreted, the device is not admitted to the internal network and the
  behaviour is defined and recorded.
- **Security Objective:** The admission decision is never made on the basis of a
  check that did not succeed.
- **Risk:** A posture check that fails open is worse than no posture check at all,
  because it creates the appearance of a control. A check that fails closed during a
  service outage admits nobody, which converts a monitoring outage into a network
  outage for every device on the segment.
- **Applicability:** Applies where a posture evaluation is part of the admission
  decision. An environment that admits on identity alone records this control as not
  applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the posture service's role in the decision and whether the result is
     required for admission. On a Cisco Catalyst switch, `show authentication status`
     displays the current host state and the reason for the last state change; read
     access in an operational role is sufficient.
  2. Confirm the configured behaviour when the posture service is unreachable. On a
     Cisco Catalyst switch, the `authen event server dead action` and `authen
     server dead action` settings determine whether the port is put in a restricted or
     unauthorised state; confirm the configured values and that they match the
     recorded decision.
  3. Confirm that a timeout is set on the posture request, so that an unresponsive
     service cannot hold the port in an indeterminate state indefinitely.
  4. Confirm that the recorded decision states what happens to the device in each of
     the cases: the service is unreachable, the service returns an error, the service
     returns an indeterminate result, and the service is slow.
  5. Confirm that the failure behaviour has been exercised, so that it is a known
     behaviour rather than an assumption.
- **Expected Result:** The posture result is required for admission, the failure
  behaviour is fail-closed for the internal network, and it has been exercised.
- **Evidence:** The posture integration configuration, the timeout setting, the
  recorded decision, and the exercise record.
- **Remediation:** Change the failure behaviour so that a failed check cannot admit a
  device to the internal network, set an explicit timeout, and exercise the failure
  path. Where fail-closed would make an outage of the posture service a network
  outage, apply the compromise of admitting to the remediation path only, and record
  the decision and its monitoring.
- **References:** NIST SP 800-207, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-153, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>

### NET-NAC-006 The Authorisation Assigned at Admission Is the One the Device Is Permitted to Use

- **Requirement:** The network, address and policy assigned to a device at admission
  correspond to a defined authorisation state for that device and that state is
  derived from the admission decision rather than being requested by the device, and
  the assignment is constrained by the enforcement point so that the device cannot use
  a more privileged assignment than it was given.
- **Security Objective:** A device receives only the reach its authorisation state
  permits.
- **Risk:** A device that is admitted but then assigned a broader network than its
  authorisation warrants — for example every authorised device receiving the address
  range of the user network — makes the authorisation decision cosmetic. Where the
  device can request or influence its own assignment, the assignment is no longer a
  control at all.
- **Applicability:** Applies to every controlled segment with more than one
  authorisation state.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the mapping from admission result to assigned network. On a Cisco
     Catalyst switch, `show authentication sessions interface <port> details`, the
     authentication host-mode configuration, and the downloadable ACL / VLAN
     assignment in the session details display the assignment rules; read access
     in an operational role is sufficient.
  2. Confirm that the assignment is derived from the admission result and from
     attributes the backend returns, and that the device cannot request a different
     assignment.
  3. Confirm that the enforcement point restricts each assigned network to what its
     authorisation state permits, and that the assigned networks are not distinguished
     only by the address range the device uses.
  4. Confirm that a device which is re-admitted with a different authorisation result
     is moved to the corresponding network rather than retaining its previous
     assignment.
- **Expected Result:** The assigned network corresponds to the admission decision, is
  derived from attributes the backend returns, and the enforcement point restricts
  what each assigned network can reach.
- **Evidence:** The assignment mapping, the enforcement point policy for each assigned
  network, and the re-admission behaviour.
- **Remediation:** Correct the mapping so that each authorisation result maps to the
  intended network, and apply the enforcement point restriction to each. Where a device
  retains a broader assignment after a change of authorisation result, treat it as a
  finding and correct the re-admission behaviour.
- **References:** NIST SP 800-207, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-NAC-007 Admission Events, Failures and Unadmitted Devices Are Monitored

- **Requirement:** The network access controller records the admission decision for
  each attempt with the device identity, the port, the outcome and the reason, and
  forwards those records to the central log store, and the monitoring detects a device
  that is present on a controlled segment without a corresponding admission record.
- **Security Objective:** The admission control is observable, and a device that
  bypassed it is detected.
- **Risk:** The admission log is the record that shows whether the control is
  operating. Without it, a port left open by a misconfiguration is indistinguishable
  from a port operating correctly. A device that appears on the segment with no
  admission record is the clearest available signal that admission was bypassed.
- **Applicability:** Applies to every environment that admits devices by policy.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the event types recorded by the controller and that they include the
     decision, the reason, the device identity and the port. On a Cisco Catalyst
     switch, `show authentication sessions` displays the current sessions with their
     state and method; the historical log is available through the platform's logging
     facility.
  2. Confirm that the records are forwarded to the central store, that the forwarding
     account has no administrative privilege on the controller, and that the
     retention matches the organisation's log retention policy.
  3. Confirm that a reconciliation exists between the devices present on the
     controlled segments and the devices with an admission record, and that it runs at
     a defined interval.
  4. Confirm that the reconciliation output for the review period was reviewed, and
     that any device present without an admission record was investigated.
  5. Confirm that the controller's clock is synchronised, so that the admission
     records correlate with the rest of the estate's records.
- **Expected Result:** Admission decisions are recorded, forwarded and retained, and
  the presence of an unadmitted device is detected and investigated.
- **Evidence:** The logging configuration, the forwarding configuration, the
  reconciliation output for the review period, and the time synchronisation status.
- **Remediation:** Enable the missing event types, forward the records to the central
  store, and implement the reconciliation. Treat a device present without an
  admission record as a security event and investigate the port it is connected to.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-115, Technical Guide to
  Information Security Testing and Assessment —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; IETF RFC 3414, User-based Security
  Model (USM) for SNMPv3, Section 3 —
  <https://www.rfc-editor.org/info/rfc3414>

### NET-NAC-008 Devices That Cannot Be Admitted Are Handled by a Defined Exception Path

- **Requirement:** The environment defines the categories of device that cannot be
  admitted — printers, cameras, building systems, laboratory equipment, personal
  devices — and places each category on a defined network with a documented access
  policy, a named owner and a review date, and the count of such devices is
  reconciled against the asset inventory.
- **Security Objective:** The population of devices outside the admission control is
  known, bounded and governed, rather than an unquantified gap.
- **Risk:** The pragmatic response to a device that cannot authenticate is to place
  it on a general network or to leave its port uncontrolled. Both responses convert a
  technical limitation into an unbounded exposure, and both are invisible once the
  number of affected devices is unknown.
- **Applicability:** Applies to every environment that operates devices which cannot
  participate in the admission mechanism. An environment with no such devices records
  this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the device categories that cannot be admitted are enumerated and
     that each has a defined network and access policy.
  2. For each category, confirm the access policy is enforced at the enforcement
     point and that the policy states what the category may reach and what it may not.
  3. Confirm the inventory of devices in each category, its owner and its review date,
     and reconcile the count against the asset inventory.
  4. Confirm that no device that could participate in the admission mechanism has been
     placed on an exception network, and that any device moved to the exception
     network has been recorded with the reason it cannot be admitted.
  5. Confirm that the exception population is reviewed at a defined interval and that
     devices no longer required are removed.
- **Expected Result:** Every device that cannot be admitted is in a named category on
  a defined network with a bounded policy, an owner and a review date, and the
  population is reconciled against the asset inventory.
- **Evidence:** The device category register, the enforcement point policy per
  category, the reconciliation output, and the review record.
- **Remediation:** Move the devices into the defined category networks and apply the
  category policies. Where a device has been placed on an exception network without a
  reason, determine whether it can be admitted; if it can, admit it; if it cannot,
  record it.
- **References:** NIST SP 800-153, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-NAC-001 | The Admission Criterion Is Defined and Applied to Every Device | Required | NOT-TESTED | | | | |
| NET-NAC-002 | Devices That Fail Admission Are Confined to a Remediation Path | Required | NOT-TESTED | | | | |
| NET-NAC-003 | Admission Uses a Backend Protocol With Separate Device and Backend Credentials | Required | NOT-TESTED | | | | |
| NET-NAC-004 | The Supplicant Configuration and the Device's Own Credential Are Protected | Required | NOT-TESTED | | | | |
| NET-NAC-005 | Posture Evaluation Fails Closed, and Its Failure Behaviour Is Defined | Required | NOT-TESTED | | | | |
| NET-NAC-006 | The Authorisation Assigned at Admission Is the One the Device Is Permitted to Use | Required | NOT-TESTED | | | | |
| NET-NAC-007 | Admission Events, Failures and Unadmitted Devices Are Monitored | Required | NOT-TESTED | | | | |
| NET-NAC-008 | Devices That Cannot Be Admitted Are Handled by a Defined Exception Path | Required | NOT-TESTED | | | | |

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

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-153, _Guidelines for Securing Wireless Local Area Networks_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/153/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 3414, _User-based Security Model (USM) for version 3 of the Simple Network
  Management Protocol (SNMPv3)_ (2002) —
  <https://www.rfc-editor.org/info/rfc3414> — IETF Trust legal provisions
- IETF RFC 7860, _HMAC-SHA-2 Authentication Protocols in User-Based Security Model
  (USM) for SNMPv3_ (2015) —
  <https://www.rfc-editor.org/info/rfc7860> — IETF Trust legal provisions
- IETF RFC 8907, _The Terminal Access Controller Access-Control System Plus (TACACS+)
  Protocol_ (2020) — <https://www.rfc-editor.org/info/rfc8907> — IETF Trust legal
  provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
