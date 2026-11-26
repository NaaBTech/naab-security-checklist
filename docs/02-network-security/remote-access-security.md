# Remote Access Security

## Metadata

- **Checklist ID:** NET-REMOTE
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that grant remote administrative or user access to internal resources
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Remote access is the mechanism by which people and systems reach internal resources from
outside the environment. It is also the most direct route for an attacker who has obtained
someone's credentials or a foothold on someone else's device.

This checklist covers remote access as a **distinct access path** rather than as a feature
of the VPN or of any particular remote administration product. It covers what the remote
path must not reach, how the remote principal is authenticated and authorised, how the
remote session is monitored, and how the endpoint that initiates the session is treated.

It deliberately excludes the VPN tunnel itself, which is covered in
[VPN Security](vpn-security.md). The separation matters because a tunnel can be
configured correctly and still be unsafe if the _path_ it creates is too broad, or if the
client device is untrusted.

## 2. Scope

**In scope**

- The reach of a remote access path and the principle of least reach
- Authentication of the remote principal, including for administrative access
- Authorisation of remote access to specific systems and functions
- The trust treatment of the remote endpoint
- Monitoring, recording and review of remote administrative activity
- The handling of vendor, supplier and contractor remote access
- Session termination and the timeout of idle remote sessions

**Out of scope**

- VPN tunnel configuration and cryptography — see [VPN Security](vpn-security.md)
- The security of the target application — see
  [04 · Web Application Security](../04-web-application-security/index.md)
- Endpoint hardening of the client device, except where it is a precondition for remote
  access — see [17 · Endpoint Security](../17-endpoint-security/index.md)
- Zero Trust policy design — see
  [Zero Trust Network Architecture](zero-trust-network-architecture.md)

## 3. Applicability

Every control applies wherever remote access exists. Controls that depend on the type of
remote access — workforce user, administrator, vendor, or automated service — state that
dependency, because the correct authorisation and monitoring differ substantially between
them.

## 4. Prerequisites

- **Access required:** the remote access inventory, the authentication and authorisation
  configuration of the remote access service, the session recording and log
  configuration, and the remote endpoint management state.
- **Permissions:** read access to the remote access service configuration. Reading session
  recordings may require access to the recording store and the audit trail for access to it.
- **Preparation:** list the remote access paths in scope and classify each by principal
  type, because this classification determines which controls apply.
- **Authorisation:** all procedures are passive. Where a control requires a test session,
  it is marked as active and requires written authorisation.

### Verification safety

All controls are passive configuration and record review. NET-REMOTE-007 requires
establishing a test remote session and is therefore an **active** check: it requires
written authorisation naming the test account and the target system, and it generates
authentication and session log entries that should be agreed in advance with the monitoring
team.

## 5. Security Checklist

### NET-REMOTE-001 Remote Access Reach Is Defined as a Named Set of Systems and Functions

- **Requirement:** Each remote access path is documented with the systems it reaches, the
  functions it permits on each system, the principal type it serves and its business
  owner, and no remote access path grants reachability of the internal network as a
  whole.
- **Security Objective:** The reach of remote access is a deliberate, bounded design
  decision rather than an emergent property of routing.
- **Risk:** Remote access is commonly implemented by routing the internal network into the
  remote session, because that is the simplest configuration. A single compromised remote
  session then has the same reach as a workstation inside the environment.
- **Applicability:** Applies to every remote access path in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the remote access inventory and the documentation for each path.
  2. For each path, record the destinations and the permitted functions, and the
     principal type it serves.
  3. Confirm that no path grants a route or address range covering the whole internal
     address space.
  4. Confirm that each path has a named business owner who can confirm the requirement
     still exists.
- **Expected Result:** Every remote access path has a documented, bounded reach and a
  named owner.
- **Evidence:** The remote access inventory, the per-path documentation, and the owner
  mapping.
- **Remediation:** Restrict each path to the specific destinations required. Where a path
  is a broad route, replace it with a policy-restricted tunnel or a jump host. Record the
  change and the owner, and confirm that the owner still requires the access.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-REMOTE-002 Remote Administrative Access Is Restricted to Named Privileged Accounts

- **Requirement:** Remote administrative access is available only to individually
  identified accounts that hold an administrative role in the identity provider, and no
  general-purpose user account is granted administrative reach, with exceptions recorded
  individually.
- **Security Objective:** Remote administration is bounded by the privileged identity
  model rather than by the characteristics of the connection.
- **Risk:** A general user account permitted to administer production systems collapses
  the separation of duties and means that a compromised ordinary account yields
  administrative control of the environment from anywhere.
- **Applicability:** Applies to every remote administrative access path in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the remote access authorisation policy and the identity provider's
     privileged role assignment.
  2. Confirm that each account permitted remote administrative access maps to a named
     individual in a privileged role, and that each named individual has a recorded
     business need for remote administration.
  3. Confirm that no account whose role is not privileged appears in the administrative
     access list.
  4. Confirm that every exception is named with an approver and a review date.
- **Expected Result:** Remote administrative access is limited to named privileged
  accounts, with individually recorded exceptions.
- **Evidence:** The authorisation policy, the privileged role list and the exception
  register.
- **Remediation:** Remove non-privileged accounts from the remote administrative list and
  route remote administration through the privileged access path. Where a user genuinely
  requires administrative reach, assign the privileged role in the identity provider
  rather than widening the remote access policy.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-63B-4 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-REMOTE-003 Remote Access Requires Multi-Factor Authentication and a Managed Endpoint

- **Requirement:** Every remote access session requires a second authentication factor,
  and the device from which the session originates is either managed by the organisation
  with a documented, enforced posture, or the session is treated as untrusted and is
  confined to a remediation environment.
- **Security Objective:** The remote path does not become a way to bypass the controls
  applied to the organisation's own devices.
- **Risk:** An unmanaged personal device used for remote access is an attacker-controlled
  endpoint with the user's credentials. Because it is outside the estate's controls, it
  bypasses disk encryption, endpoint protection, patching and monitoring, while the
  session appears legitimate.
- **Applicability:** Applies to every remote access path in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the remote access authentication policy and confirm a second factor is
     required for every path.
  2. Obtain the endpoint management state for the devices permitted to originate remote
     sessions, and confirm each is enrolled, encrypted, patched and protected by
     endpoint detection and response.
  3. Confirm that unmanaged devices are either excluded from the remote access path or
     are confined to a remediation environment that cannot reach production.
  4. Confirm the client configuration enforces the expected settings, so that the user
     cannot weaken them.
- **Expected Result:** Every remote session requires a second factor and originates from
  a managed, compliant endpoint, or is confined to a remediation environment.
- **Evidence:** The authentication policy, the endpoint compliance report for permitted
  devices, and the client configuration.
- **Remediation:** Enforce multi-factor authentication on every remote path, and either
  enrol the permitted devices or remove unmanaged devices from the path. Where a business
  requirement permits personal devices, confine them to a remediation environment and
  require a managed device for any access to production.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-63B-4 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-REMOTE-004 Vendor and Contractor Remote Access Is Time-Bounded and Session-Recorded

- **Requirement:** Remote access provided to a vendor, supplier or contractor is
  associated with a named individual at the supplier, has a defined start and end date,
  is enabled only for the duration of the work, and every session is recorded with the
  actions performed.
- **Security Objective:** Supplier access does not persist beyond the engagement, and
  every action a supplier performs is attributable.
- **Risk:** Supplier remote access is granted to a shared account or a shared device,
  remains enabled after the engagement ends, and is not recorded. It is therefore both an
  unbounded standing path and an unattributable one.
- **Applicability:** Applies to every supplier, vendor and contractor remote access path
  in scope. An organisation with no third-party remote access records this control as N/A
  with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the third-party remote access register and reconcile it against the current
     supplier engagements.
  2. Confirm each entry names an individual at the supplier, not a shared or generic
     account, and has a start and end date.
  3. Confirm the account is disabled at the end date, and verify this from the
     authentication log rather than by attempting a login.
  4. Confirm session recording is enabled for the third-party path, and that the
     recording store retains the sessions for the defined period.
- **Expected Result:** Every third-party remote access is individually attributable,
  time-bounded and recorded.
- **Evidence:** The third-party register, the reconciliation against engagements, the
  authentication log showing the disabled account, and sample session recordings.
- **Remediation:** Issue named, individually authenticated accounts with an expiry date,
  and automate the expiry through the identity provider rather than relying on a manual
  removal task. Enable session recording for the third-party path, and disable accounts
  whose engagement has ended — treat an expired-but-enabled account as a finding in its
  own right.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-REMOTE-005 Remote Sessions Are Restricted to the Functions Required

- **Requirement:** For each remote access path, the operations a remote principal may
  perform are restricted to the functions the business requirement needs, and where the
  target system supports it, administrative operations are limited to the specific
  administrative functions required rather than to full administrative access.
- **Security Objective:** A remote session can perform the task it was granted and
  nothing else.
- **Risk:** Administrative access that is not constrained by function is equivalent to
  full access, even when the session is recorded, because the recording is discovered
  after the fact.
- **Applicability:** Applies to every remote access path that can perform privileged
  operations.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each remote path, record the operations the policy permits on the target
     systems.
  2. Confirm the permitted operation set matches the documented requirement and is not a
     superset of it.
  3. Where the target system supports delegated or just-in-time administrative roles,
     confirm the path uses them rather than a full administrative role.
  4. Record any path where the only available option is full administrative access, with
     the compensating control applied.
- **Expected Result:** Each remote path permits only the required functions, and
  just-in-time or delegated roles are used where the target system supports them.
- **Evidence:** The per-path authorisation configuration and the operation-to-requirement
  mapping.
- **Remediation:** Narrow the operation set to what the requirement states. Where full
  access is the only option, compensate with session recording, step-up authentication for
  privileged operations, and a short idle timeout.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-REMOTE-006 Idle and Long-Lived Remote Sessions Are Terminated

- **Requirement:** Remote sessions are terminated after a defined period of inactivity
  and have a maximum lifetime, and the idle timeout and the maximum lifetime are enforced
  by the remote access service rather than by the client.
- **Security Objective:** An unattended remote session does not remain an available
  credential on a reachable device.
- **Risk:** A session left open on a shared or unattended workstation remains
  authenticated. Anyone with physical access to that workstation inherits the session,
  including the session token.
- **Applicability:** Applies to every remote access path.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the remote access service's idle timeout and maximum session lifetime
     settings, and confirm they are enforced server-side.
  2. Confirm the client configuration cannot extend the timeout beyond the server's
     setting.
  3. Confirm the timeout values apply to administrative sessions as well as ordinary
     user sessions, and are at least as strict as the organisation's policy requires.
  4. Record the configured values and the policy requirement they implement.
- **Expected Result:** Server-enforced idle timeout and maximum lifetime apply to all
  remote sessions, including administrative ones.
- **Evidence:** The timeout configuration and the corresponding policy requirement.
- **Remediation:** Set the timeouts on the remote access service, not on the client, and
  align them with the organisation's session policy. Record the policy reference so the
  values can be re-derived when the policy changes.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-63B-4 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-REMOTE-007 Remote Administrative Sessions Are Recorded and Reviewed

- **Requirement:** Remote administrative sessions are recorded with the operator
  identity, the target systems, the commands or actions performed and the session
  timestamps, the recording store is access-controlled and its access is itself audited,
  and the recordings are reviewed on a defined interval.
- **Security Objective:** Remote administrative activity is attributable and subject to
  independent review.
- **Risk:** Without recording, a compromised administrative credential used remotely
  leaves only the target system's own logs, which the same compromise may suppress.
  Without review, recordings accumulate without ever being examined.
- **Applicability:** Applies to every remote administrative access path in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm session recording is enabled for the remote administrative path and that
     the recording captures the operator identity, the target and the actions.
  2. Confirm the recording store's access control restricts viewing to an authorised
     review group and that viewing is logged.
  3. Confirm the review interval and the review record for the period.
  4. Confirm the retention period of the recordings.
- **Expected Result:** Remote administrative sessions are recorded, the recording store is
  independently access-controlled and audited, and reviews occur on a defined interval.
- **Evidence:** The recording configuration, the access control and access log of the
  recording store, the review records, and the retention setting.
- **Remediation:** Enable recording for the remote administrative path, restrict and audit
  access to the recording store, and schedule the review. Where recording is not
  technically available on the path, substitute a command-level audit on the target
  system and record the limitation.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment — <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-92 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-REMOTE-008 Remote Access Events Feed Detection and the Coverage Is Reconciled

- **Requirement:** Remote authentication successes, failures, new-device registrations,
  privilege changes and session recordings are forwarded to the monitoring and detection
  capability, and the remote access paths in the inventory are reconciled against the
  monitored paths so that an unmonitored remote path is identified as a finding.
- **Security Objective:** Remote access is visible to the same detection capability as
  the rest of the environment, and the inventory and the monitoring coverage do not
  diverge.
- **Risk:** Remote access is frequently implemented through a service that the monitoring
  pipeline does not cover. The access path that is hardest to monitor is the one most
  likely to be used by an attacker, and it is the one nobody watches.
- **Applicability:** Applies to every remote access path in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the remote authentication and session events are forwarded to the central
     log store and are covered by at least one detection rule.
  2. Reconcile the remote access inventory against the sources of authentication events
     received by the monitoring capability.
  3. Identify any remote path for which no events are received.
  4. Confirm that a change to the remote access service — a new path, a new
     authentication method — triggers a review of the detection coverage.
- **Expected Result:** Every remote access path produces monitored events, and the
  inventory and the monitoring coverage are reconciled.
- **Evidence:** The forwarding configuration, the detection rule list, the reconciliation
  output and the change-triggered review record.
- **Remediation:** Forward the missing events, add detection rules for the uncovered
  path, and add the reconciliation to the periodic review so that a newly added remote path
  is checked within the review interval rather than at the next audit.
- **References:** NIST SP 800-61 Rev. 3, Incident Response Recommendations and
  Considerations for Cybersecurity Risk Management — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-92 — <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-REMOTE-001 | Remote Access Reach Is Defined as a Named Set of Systems and Functions | Required | NOT-TESTED | | | | |
| NET-REMOTE-002 | Remote Administrative Access Is Restricted to Named Privileged Accounts | Required | NOT-TESTED | | | | |
| NET-REMOTE-003 | Remote Access Requires Multi-Factor Authentication and a Managed Endpoint | Required | NOT-TESTED | | | | |
| NET-REMOTE-004 | Vendor and Contractor Remote Access Is Time-Bounded and Session-Recorded | Required | NOT-TESTED | | | | |
| NET-REMOTE-005 | Remote Sessions Are Restricted to the Functions Required | Recommended | NOT-TESTED | | | | |
| NET-REMOTE-006 | Idle and Long-Lived Remote Sessions Are Terminated | Recommended | NOT-TESTED | | | | |
| NET-REMOTE-007 | Remote Administrative Sessions Are Recorded and Reviewed | Required | NOT-TESTED | | | | |
| NET-REMOTE-008 | Remote Access Events Feed Detection and the Coverage Is Reconciled | Required | NOT-TESTED | | | | |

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
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
