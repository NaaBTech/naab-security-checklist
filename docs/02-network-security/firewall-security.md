# Firewall Security

## Metadata

- **Checklist ID:** NET-FW
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that enforce a trust boundary with a packet filter or an equivalent control
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The firewall is the primary point at which a network trust boundary is enforced. This
checklist verifies that the firewall is configured to a defensible standard: that it
denies by default, that its management plane is protected, that it cannot be bypassed,
that it is actually logging what it decides, and that its configuration is kept under
control.

The controls distinguish **secure default configuration** — settings that should be in
place everywhere, regardless of environment — from **context-dependent configuration** —
settings whose correct value depends on the environment's role and exposure, and from
**optional hardening** — measures that reduce risk but are not universally required.

## 2. Scope

**In scope**

- Rule base hygiene, ordering and default posture
- Management plane access to the firewall itself
- Administrative access method and privilege
- Logging, synchronisation and integrity of firewall state
- Failure behaviour, high availability and bypass prevention
- Firewall placement relative to the assets it protects

**Out of scope**

- The segmentation design the firewall implements — see
  [Network Segmentation and Isolation](network-segmentation.md)
- Router and switch configuration — see
  [Network Device Security](network-device-security.md)
- Traffic filtering inside a host or workload — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- Web application-layer protection, which is a different control plane — see
  [04 · Web Application Security](../04-web-application-security/index.md)

## 3. Applicability

Every control here applies wherever a firewall enforces a boundary. Controls that depend
on the firewall's role state that dependency explicitly: an edge firewall, a
data-centre firewall and a host-based firewall have different exposure and therefore
different management-plane requirements.

## 4. Prerequisites

- **Access required:** read access to the firewall configuration and the rule base,
  access to the management logs, and the firewall inventory.
- **Permissions:** read access in a network-operations role for `show` commands.
  Commands that read the full configuration including secrets — such as
  `show running-config` on a platform that renders pre-shared keys — require
  administrative privilege and must be handled under the organisation's secret-handling
  procedure.
- **Preparation:** identify whether each firewall is edge, internal, data-centre or
  host-based, and whether it is stateful, and record the answer before assessing.
- **Authorisation:** all procedures in this checklist are passive. No control requires
  traffic generation or a configuration change.

### Verification safety

All controls are read-only. NET-FW-010 requires that a configuration change be tested in
a maintenance window before it is applied to a production firewall; that is a
precaution on the remediation, not on the verification.

## 5. Security Checklist

### NET-FW-001 The Firewall Denies Traffic by Default

- **Requirement:** Every firewall policy that governs a trust boundary terminates in a
  deny, or the platform's default action is deny, so that traffic not explicitly
  permitted is refused.
- **Security Objective:** The boundary fails closed, so a missing or mis-ordered rule
  results in refusal rather than in access.
- **Risk:** With an implicit-allow posture the effective boundary is the set of flows
  nobody thought to block, and every new host or service enlarges it silently.
- **Applicability:** Applies to every firewall policy in scope.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On Cisco IOS and IOS-XE, `show ip access-lists` shows each list with its implicit
     deny; on Juniper Junos, `show firewall` and `show configuration security` show the
     default action per policy. On a stateful next-generation firewall, the equivalent is
     the default action of the security policy. Read access in an operational role is
     sufficient.
  2. Confirm the terminating deny and record its position.
  3. Confirm no rule appears after the terminating deny, which would indicate a
     maintenance error, since such a rule has no effect.
- **Expected Result:** Every inter-zone policy ends in a deny, and no rule follows the
  terminating deny.
- **Evidence:** The policy listings showing the terminating rule and the default action.
- **Remediation:** Add the terminating deny, or set the default action to deny. Apply
  under change control with a rollback, because the change alters the effective policy
  for every flow not explicitly matched.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.3 (Default Posture) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-FW-002 Rule Base Entries Are Specific and Justified

- **Requirement:** Every rule in the firewall policy specifies an explicit source
  address or range, an explicit destination address or range, a protocol, a port or port
  range, an action, and a recorded business justification, and no rule relies on the
  implicit any source or any destination.
- **Security Objective:** Each permitted flow is narrow enough to be reviewed and
  attributable, so the rule base does not contain flows that are broader than intended.
- **Risk:** A rule with an any-any subject permits far more than the business
  requirement and is typically left behind long after the requirement ends. Broad rules
  also defeat source-based segmentation and make the effective boundary unmeasurable.
- **Applicability:** Applies to every rule in scope. Rules that exist for a documented
  protocol requirement, such as a return path for a stateful protocol, are permitted
  where the requirement is recorded.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export the policy. On Cisco IOS, `show running-config | include access-list` shows
     the configured lists; on Juniper Junos, `show configuration security` shows the
     policies. Read access in an operational role is sufficient.
  2. For each rule, record whether the source, the destination or the port is unspecified
     or expressed as "any".
  3. Confirm each rule carries a business justification in the rule base metadata or in
     the flow documentation the firewall references.
  4. Count the rules with an unspecified element and without a justification.
- **Expected Result:** Every rule specifies source, destination, protocol and port, and
  every rule has a recorded justification.
- **Evidence:** The policy export, the rule count by specificity, and the justification
  reference for each broad rule.
- **Remediation:** Narrow each broad rule to the addresses and ports the requirement
  actually needs. Where a rule must remain broad — a return path for a stateful protocol
  — record the protocol, the peer and the justification in the rule metadata so a
  reviewer can distinguish it from an unexplained any-any rule.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.2 (Firewall Rule Sets) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-FW-003 The Rule Base Follows a Consistent Ordering

- **Requirement:** The firewall policy applies its rules in a deterministic and
  documented order, such as deny-before-allow or a documented administrative order, and
  no broad rule precedes a narrower rule for the same traffic.
- **Security Objective:** The behaviour of the policy is predictable, so a reviewer can
  determine what a given packet will be permitted to do without tracing every rule.
- **Risk:** A broad permit rule placed above a narrow deny rule silently overrides it.
  This is a common cause of a boundary appearing configured correctly while not being
  effective.
- **Applicability:** Applies to every firewall in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the policy with rule sequence numbers. On Cisco IOS, `show ip access-lists`
     shows the sequence of each entry; on Juniper Junos, `show firewall` shows the
     evaluation order within each term.
  2. Identify the ordering convention the environment uses and confirm it is applied
     consistently.
  3. For each permit rule, check whether a broader permit rule with a lower sequence
     number could match the same traffic.
  4. Record each pair where a broad rule shadows a narrow one.
- **Expected Result:** A single documented ordering convention applies, and no broad rule
  precedes a narrower rule that restricts the same traffic.
- **Evidence:** The ordered policy listing and the list of any shadowing rule pairs.
- **Remediation:** Reorder the affected rules so that the most restrictive applicable rule
  is evaluated first, and confirm the effective behaviour with the rule counter before and
  after. Apply in a maintenance window with a rollback, because reordering changes which
  rule matches existing traffic.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-FW-004 Unused Rules Are Removed

- **Requirement:** The firewall policy contains no rule that has produced no traffic in
  the review period, and any rule retained despite producing no traffic has a recorded
  justification and an expiry date.
- **Security Objective:** The rule base reflects current requirements, so the permitted
  surface does not accumulate dead permissions.
- **Risk:** Rules for decommissioned services persist for years. Each is a standing
  permitted path into the protected zone, and the aggregate is usually unknown to
  anyone reviewing the policy.
- **Applicability:** Applies to every firewall with a traffic counter per rule.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the per-rule hit counters for the review period. On Cisco IOS, `show ip
     access-lists` displays the match count per entry; on Juniper Junos, `show firewall`
     displays per-rule counters. Read access in an operational role is sufficient.
  2. List every rule whose counter is zero for the whole period.
  3. Confirm each zero-hit rule either has a recorded justification with an expiry date,
     or is scheduled for removal.
- **Expected Result:** Every zero-hit rule is either justified with an expiry date or
  scheduled for removal.
- **Evidence:** The counter export, the list of zero-hit rules, and the removal schedule.
- **Remediation:** Remove the zero-hit rules in a maintenance window. Before removal,
  confirm the counter is measuring the intended direction and that logging is enabled for
  the rule, because a rule with logging disabled or an asymmetric return path can show
  zero hits while still being required. Keep a record of the removal for audit.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-FW-005 The Management Interface of the Firewall Is Restricted

- **Requirement:** The firewall's administrative management interface is bound to a
  dedicated management interface or management VLAN, is reachable only from the
  designated administrative sources, and is not reachable from any user, server or guest
  network.
- **Security Objective:** A compromise of a production host cannot yield access to the
  firewall's management plane.
- **Risk:** The firewall's management interface is the most privileged interface on the
  device. Exposed to a server network, it becomes the shortest path from a single
  compromised host to total control of the boundary.
- **Applicability:** Applies to every firewall in scope. Firewalls whose management is
  only possible through a console on a serial server are assessed under NET-FW-006.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the management interface and its address on each firewall. On Cisco IOS,
     `show ip interface brief` lists the interface addresses; on Juniper Junos, `show
     interfaces terse` does the same.
  2. Confirm the management interface is on the management network and not on a user,
     server or guest network.
  3. Inspect the access control for the management network and confirm that only the
     designated administrative sources are permitted.
  4. Confirm that no access control entry permits the management interface from a
     non-management zone.
- **Expected Result:** The management interface is on the management network, and only
  the designated administrative sources can reach it.
- **Evidence:** The interface listings and the management-network access control.
- **Remediation:** Move the management interface to the management network and restrict
  the management network's access control. Where the device cannot be moved, apply an
  access control list on the management VLAN's switch port or a dedicated firewall
  interface. Apply in a maintenance window with a rollback, because moving the interface
  disconnects the administrator if the management network path is not confirmed first.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-FW-006 Administrative Access to the Firewall Is Cryptographically Protected and Audited

- **Requirement:** Administrative access to the firewall is performed over an encrypted
  channel using SSH with public-key authentication or a certificate-based method, password
  authentication over the network is disabled, and every successful and failed
  administrative authentication is logged with the source address, the account and the
  outcome.
- **Security Objective:** Administrative credentials cannot be intercepted or brute-forced
  in transit, and administrative activity is attributable.
- **Risk:** Plaintext administrative protocols expose credentials to any attacker with
  network position, and unlogged administration means configuration changes cannot be
  attributed or reconstructed.
- **Applicability:** Applies to every firewall in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the permitted administrative protocols and methods. On Cisco IOS, `show
     running-config | include transport input` and the `line vty` configuration show the
     enforced methods; on Juniper Junos, `show configuration system` shows the
     `login` and `ssh` configuration. Read access in an operational role is sufficient for
     the protocol list; the `ssh-rsa`/`ssh-ed25519` key list requires administrative
     privilege and must be handled as a secret.
  2. Confirm that only public-key or certificate authentication is accepted, and that
     password authentication over the network is not offered.
  3. Confirm that authentication attempts, successes and configuration changes are
     logged with the source address, the account and the outcome.
  4. Confirm that the logs are retained off the device, in line with
     [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md).
- **Expected Result:** Only encrypted, public-key or certificate-based administrative
  access is accepted, and all administrative authentication events are logged with
  sufficient attribution.
- **Evidence:** The management protocol configuration, the authentication method
  configuration, and sample log entries showing success and failure.
- **Remediation:** Disable network password authentication and permit only SSH or HTTPS
  with public-key or certificate authentication. Confirm that a second administrator can
  still log in before removing password access, to avoid losing administrative access
  entirely.
- **References:** IETF RFC 6242, Using the NETCONF Protocol over Secure Shell (SSH) —
  <https://www.rfc-editor.org/info/rfc6242>; IETF RFC 4253, The Secure Shell (SSH)
  Transport Layer Protocol — <https://www.rfc-editor.org/info/rfc4253>; NIST SP 800-41
  Rev. 1, Section 4 — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-FW-007 Administrative Accounts Are Individually Attributable and Minimally Privileged

- **Requirement:** The firewall has no shared administrative account, each administrator
  authenticates with an individual credential, and each administrative account holds only
  the privilege required for the tasks that administrator performs.
- **Security Objective:** Administrative actions are attributable to a person, and the
  compromise of one administrator's credential does not yield full control of the device.
- **Risk:** A shared account makes every configuration change unattributable and allows a
  single set of credentials to control the entire boundary. Broad privilege removes the
  separation of duties that limits the impact of a single compromised administrator.
- **Applicability:** Applies to every firewall in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the administrative accounts and their privilege levels. On Cisco IOS, `show
     running-config | include username` lists the accounts; on Juniper Junos, `show
     configuration system login` lists them. Read access in an operational role is
     sufficient.
  2. Confirm each account maps to an individual named administrator and that no
     generic account such as "admin" or "netops" is shared.
  3. Confirm the privilege level assigned to each account matches the tasks that
     administrator is expected to perform.
  4. Confirm that the audit log records the individual account and not a shared identity.
- **Expected Result:** Every administrative account is individually attributable and
  minimally privileged.
- **Evidence:** The account and privilege listing, mapped to the administrator roster.
- **Remediation:** Create individual accounts with the appropriate privilege level and
  remove the shared account once every administrator has migrated. Where a task genuinely
  requires shared access, use a jump host with session recording instead of a shared
  credential.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-FW-008 The Firewall Rejects Traffic That Spoofs Internal Sources

- **Requirement:** The firewall rejects packets arriving on an external or less-trusted
  interface whose source address belongs to an internal or more-trusted zone, and
  similarly rejects packets arriving on an internal interface whose source address is a
  shared address space or a link-local address.
- **Security Objective:** An attacker outside the environment cannot claim the source
  address of an internal host and thereby satisfy a source-based permit rule.
- **Risk:** Without anti-spoofing validation at the perimeter, source-address-based rules
  become decorative. An external attacker who can send a packet with an internal source
  address reaches any service permitted for that source range.
- **Applicability:** Applies to every firewall interface that accepts traffic from a
  less-trusted zone.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm anti-spoofing validation is enabled on the external interfaces. On Cisco
     IOS and IOS-XE, `show running-config interface <interface>` shows
     `ip verify unicast source reachable-via-rx` under the interface; on Juniper Junos,
     `show configuration interfaces` shows the `forwarding-options packet-check` setting.
     Read access in an operational role is sufficient.
  2. Confirm that the shared address space 100.64.0.0/10 and the link-local range are
     not accepted as legitimate sources on internal interfaces unless a documented
     exception applies.
  3. Confirm that any exception is restricted to a specific protocol and destination.
- **Expected Result:** Anti-spoofing validation is enabled on every interface that
  accepts traffic from a less-trusted zone, with only narrow documented exceptions.
- **Evidence:** The interface configuration for each external interface and the exception
  register.
- **Remediation:** Enable source validation on the affected interfaces. Where a service
  relies on a fixed source address, add a narrowly scoped exception and record it.
  Test in a maintenance window because the change can break traffic that was relying on
  the absence of validation.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; IETF RFC 6598, IANA-Reserved IPv4
  Prefix for Shared Address Space — <https://www.rfc-editor.org/info/rfc6598>

### NET-FW-009 Firewall Configuration and Management Sessions Are Logged and Retained Off-Device

- **Requirement:** The firewall records administrative logins, configuration changes,
  policy changes, link-state changes and rule-match counters, and forwards those records to
  a log store that the firewall's own administrator cannot alter without leaving an
  independent trace.
- **Security Objective:** Configuration tampering and misuse of the boundary are
  detectable, and the evidence survives the compromise of the firewall itself.
- **Risk:** Logs stored only on the firewall are deleted by the same compromise that
  makes the change worth investigating. Logs that record rule changes without recording
  the traffic counters do not show what the change enabled.
- **Applicability:** Applies to every firewall in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the firewall is configured to forward logs to the central log store, and
     confirm the transport is authenticated and encrypted.
  2. Confirm that the local log buffer on the firewall cannot be silently cleared —
     inspect the logging configuration for the buffer size and the behaviour when the
     buffer is full.
  3. Confirm the remote account used for log forwarding is not an administrative account
     and cannot change the firewall's policy.
  4. Confirm that rule hit counters are recorded, so that a later policy change can be
     related to the traffic it affects.
- **Expected Result:** Administrative and policy events are forwarded off the device to a
  store the firewall administrator cannot silently modify, and rule counters are retained.
- **Evidence:** The logging configuration, the forwarding account's privilege, and sample
  events received by the central store.
- **Remediation:** Configure remote log forwarding over an authenticated, encrypted
  channel using a dedicated account with no administrative privilege on the firewall, and
  confirm the retention setting matches the organisation's log retention policy.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-92, Guide to Computer
  Security Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-FW-010 Firewall Configuration Changes Are Version Controlled and Reviewed

- **Requirement:** Every change to the firewall configuration is made from a
  version-controlled source, is reviewed by a second authorised administrator before
  deployment, and can be rolled back to the previous known-good configuration.
- **Security Objective:** Configuration changes are attributable, reviewable and
  reversible.
- **Risk:** Direct manual changes on a production firewall bypass review, leave no
  history that can be reconstructed, and cannot be reversed quickly during an incident.
- **Applicability:** Applies to every firewall in scope. Small organisations that change
  configuration directly must record the equivalent controls and are assessed under
  this control with the review step replaced by a named peer check.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a version-control repository holds the firewall configuration, or that
     an equivalent configuration history exists.
  2. Select three changes from the review period and confirm each has an author, a
     reviewer and a deployment record.
  3. Confirm that a rollback procedure exists and that the previous configuration is
     retrievable.
  4. Confirm that the deployed configuration matches the version-controlled source, for
     example by comparing the running configuration with the repository's current
     version.
- **Expected Result:** All configuration changes are version controlled, reviewed and
  reversible, and the deployed state matches the recorded source.
- **Evidence:** The configuration repository history for three sampled changes, the
  rollback procedure, and a configuration comparison for one device.
- **Remediation:** Move firewall configuration under version control and require review
  before deployment. Where changes must be made during an incident, record them
  retrospectively with the reason and the approver, and reconcile them into the
  repository immediately afterwards.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-FW-011 Firewall Failover Preserves the Security Posture

- **Requirement:** Where the environment operates a firewall pair or a firewall cluster,
  the standby unit is configured with the same policy, the same logging and the same
  management restrictions as the active unit, and the failover is verified by a recurring
  test that confirms the policy is enforced after failover.
- **Security Objective:** A failover event does not silently remove the security
  boundary or the visibility into it.
- **Risk:** A standby unit that is not synchronised, or that is synchronised with the
  policy but not with the logging configuration, restores connectivity without restoring
  protection. The most common instance is a standby that comes up with a permissive
  default policy or with logging disabled.
- **Applicability:** Applies wherever a firewall pair or cluster is deployed.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the configuration synchronisation mechanism and which configuration
     elements it covers.
  2. Confirm that the elements it does not cover — typically logging destinations and
     SNMP or management settings — are configured identically on both units.
  3. Confirm the date and outcome of the most recent failover test.
  4. For the next scheduled failover test, add a step that confirms the enforced policy
     is the expected one after failover, by attempting a denied flow from the test
     matrix in [Network Segmentation and Isolation](network-segmentation.md).
- **Expected Result:** The standby unit carries the same policy, logging and management
  restrictions as the active unit, and the failover test confirms the boundary still
  enforces the expected result.
- **Evidence:** The synchronisation configuration, the configuration comparison between
  units, and the failover test record.
- **Remediation:** Extend the synchronisation scope or configure the non-synchronised
  elements identically on both units, and record the failover test with the policy
  verification step as standard. Schedule the test outside business hours.
- **References:** NIST SP 800-41 Rev. 1, Section 6 (Firewall Recovery) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-34 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### NET-FW-012 The Firewall Cannot Be Bypassed by an Alternative Path

- **Requirement:** Every route into the protected zone traverses the firewall, and the
  environment contains no unmanaged interface, direct physical connection, wireless
  bridge or virtual network attachment that reaches the protected zone without passing
  through the enforcement point.
- **Security Objective:** The boundary is the only path in, so the controls configured on
  it are the controls that apply.
- **Risk:** A single unmanaged path — a server with two interfaces, a virtual network
  attachment, a wireless bridge, a lab circuit — provides a route that no firewall rule
  applies to, and it is invisible in the firewall configuration.
- **Applicability:** Applies to every environment with a firewall-deployed boundary.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the enforcement points and the interfaces that terminate on them.
  2. For each host in the protected zone, confirm it has no interface that reaches the
     zone directly. On Linux, `ip -brief address` lists interfaces and addresses; on
     Windows, `Get-NetIPAddress` does the same. These commands require no
     administrative privilege.
  3. Confirm that virtual network attachments, hypervisor port groups and cloud
     secondary private networks are covered by the enforcement point's policy.
  4. Confirm that wireless bridges and out-of-band management paths that cross the
     boundary are documented and controlled.
- **Expected Result:** No unmanaged path reaches the protected zone, and every path
  traverses an enforcement point whose policy applies.
- **Evidence:** The interface inventory for hosts in the protected zone, the virtual
  network attachment inventory, and the path diagram.
- **Remediation:** Remove the unmanaged interface, attach the host to the enforcement
  point's segment, or extend the enforcement point's policy to cover the new path.
  Treat any path found to be uncovered as a boundary breach and verify the protected
  zone's exposure while the remediation is applied.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-FW-001 | The Firewall Denies Traffic by Default | Required | NOT-TESTED | | | | |
| NET-FW-002 | Rule Base Entries Are Specific and Justified | Required | NOT-TESTED | | | | |
| NET-FW-003 | The Rule Base Follows a Consistent Ordering | Required | NOT-TESTED | | | | |
| NET-FW-004 | Unused Rules Are Removed | Recommended | NOT-TESTED | | | | |
| NET-FW-005 | The Management Interface of the Firewall Is Restricted | Required | NOT-TESTED | | | | |
| NET-FW-006 | Administrative Access to the Firewall Is Cryptographically Protected and Audited | Required | NOT-TESTED | | | | |
| NET-FW-007 | Administrative Accounts Are Individually Attributable and Minimally Privileged | Required | NOT-TESTED | | | | |
| NET-FW-008 | The Firewall Rejects Traffic That Spoofs Internal Sources | Required | NOT-TESTED | | | | |
| NET-FW-009 | Firewall Configuration and Management Sessions Are Logged and Retained Off-Device | Required | NOT-TESTED | | | | |
| NET-FW-010 | Firewall Configuration Changes Are Version Controlled and Reviewed | Required | NOT-TESTED | | | | |
| NET-FW-011 | Firewall Failover Preserves the Security Posture | Recommended | NOT-TESTED | | | | |
| NET-FW-012 | The Firewall Cannot Be Bypassed by an Alternative Path | Required | NOT-TESTED | | | | |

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
| Total controls | 12 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 10 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-34 Rev. 1, _Contingency Planning Guide for Federal Information Systems_ —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 4253, _The Secure Shell (SSH) Transport Layer Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4253> — IETF Trust legal provisions
- IETF RFC 6242, _Using the NETCONF Protocol over Secure Shell (SSH)_ (2011) —
  <https://www.rfc-editor.org/info/rfc6242> — IETF Trust legal provisions
- IETF RFC 6598, _IANA-Reserved IPv4 Prefix for Shared Address Space_ (2012) —
  <https://www.rfc-editor.org/info/rfc6598> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
