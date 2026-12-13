# Network Segmentation and Isolation

## Metadata

- **Checklist ID:** NET-SEG
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that connect more than one trust zone, or host systems of differing sensitivity
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Segmentation is the control that limits how far a compromise travels. It exists to make
the blast radius of a single compromised host, account or application a defined and small
set of reachable systems, rather than everything the network can route to.

This checklist verifies that segmentation is **implemented and effective**, not merely
designed. It distinguishes between:

- **Documented segmentation** — the zones and the permitted flows between them.
- **Configured segmentation** — the enforcement points that implement those flows.
- **Effective segmentation** — the flows that actually occur when traffic is generated.

A control set that only verifies documentation or configuration will pass in an environment
where the enforcement point does not actually block the traffic. Several controls here
therefore require an active path test.

## 2. Scope

**In scope**

- Zone definition and the default policy between zones
- Enforcement of the permitted flows between zones
- Host- and workload-level isolation within a zone
- Separation of production, development, test and guest environments
- Flat-network exceptions and their justification
- Verification that configured segmentation is effective

**Out of scope**

- The firewall rule syntax itself — see [Firewall Security](firewall-security.md)
- Network device configuration hardening — see
  [Network Device Security](network-device-security.md)
- Host hardening, which is assessed in
  [03 · Server & OS Security](../03-server-os-security/index.md)
- Virtualisation-layer isolation such as hypervisor and container namespace boundaries,
  which are assessed in
  [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md)

## 3. Applicability

Segmentation applies to every environment with more than one trust zone. The controls
distinguish between environments where the zones are enforced by network infrastructure and
environments where they are enforced by a host firewall, a hypervisor or a container
platform. Where the enforcement point is host-based, the _Verification Procedure_ states
that the host firewall or platform policy must be inspected on the host as well as the
network device, because a misconfigured host firewall silently removes the segment.

## 4. Prerequisites

- **Access required:** the zone and flow documentation, the rule bases of the enforcement
  points, and read access to the enforcement devices. For path testing, the ability to
  originate traffic from an authorised host.
- **Permissions:** read-only access in an operational or network-operations role for rule
  base review; administrative privilege on the _target_ host is **not** required. Path
  testing requires a source host in the zone under test and a destination address that
  the assessor is authorised to probe.
- **Preparation:** agree the test matrix in advance — source zone, destination zone,
  destination address, port and expected outcome — and confirm with the system owner
  that no production dependency would be disrupted.
- **Authorisation:** the **active** path tests in this checklist require written
  authorisation naming the source zones, the destination addresses and the ports to be
  probed, and a defined test window. Do not run them without it.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-SEG-001 … NET-SEG-005 | Passive configuration and documentation review | No |
| NET-SEG-006, NET-SEG-007 | Active path test | No, but generates traffic and may trigger IDS/IPS alerts |
| NET-SEG-008, NET-SEG-009 | Passive | No |

An active path test is a single permitted or denied connection attempt. It does not
establish a session on success, does not authenticate, and does not modify state. It may
generate an intrusion detection alert; notify the monitoring team before the test window
so the alert is attributed rather than escalated.

## 5. Security Checklist

### NET-SEG-001 Segmentation Is Defined by Documented Zones and Permitted Flows

- **Requirement:** Every inter-zone flow permitted by the environment is documented with
  its source zone, destination zone, protocol, port, direction and business
  justification, and every rule in every enforcement point either corresponds to a
  documented flow or is recorded as an exception with a named approver and a review date.
- **Security Objective:** The implemented policy can be compared against an explicit
  statement of intent, so both divergence and unjustified excess are detectable.
- **Risk:** Rule bases accumulate entries faster than they are justified, and the
  accumulated entries define a segment boundary that no one intended. A reviewer cannot
  distinguish a deliberate exception from a forgotten rule.
- **Applicability:** Applies to every environment with more than one trust zone.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the zone and flow documentation for the environment.
  2. Export the rule base of each enforcement point. On Cisco IOS and IOS-XE, `show
     running-config | include ip access-list` and `show access-lists` display the
     configured lists; on Juniper Junos, `show firewall` and `show configuration
     security` do the same. These commands require read access in an operational role.
  3. For each rule, confirm a corresponding documented flow exists, or that the rule is
     recorded as an exception with an approver and a review date.
  4. Count the rules with no documented flow and no exception record, and record the
     count as the finding detail.
- **Expected Result:** Every rule in every enforcement point maps to a documented flow or
  to a recorded, approved exception.
- **Evidence:** The rule base exports, the flow documentation, and the exception
  register.
- **Remediation:** For each unmapped rule, determine its origin before removing it — some
  are load-bearing for an undocumented business function. Where a business function
  exists, document the flow and add it to the design. Where none exists, remove the rule
  under change control, having first confirmed in a maintenance window that no legitimate
  traffic depends on it.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 (Firewall Policy) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-SEG-002 The Default Policy Between Zones Denies Traffic

- **Requirement:** Every enforcement point applies a default-deny policy to traffic
  between zones, so that only explicitly permitted flows are admitted and any flow not
  covered by a permit rule is refused.
- **Security Objective:** The segment boundary fails closed. A rule that is missing,
  truncated or not yet synchronised results in refusal rather than in access.
- **Risk:** An implicit-allow policy means the effective segment boundary is the set of
  flows nobody thought to block. Every new service, newly installed host and newly
  created rule enlarges the reachable set automatically.
- **Applicability:** Applies to every enforcement point that governs traffic between
  zones.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On Cisco IOS, `show ip access-lists` lists each list with its implicit deny; on
     Juniper Junos, `show firewall` displays the default action per policy. On a
     host-based firewall, inspect the default action of the applicable profile. These
     commands require read access in an operational role.
  2. Confirm that the last rule of each inter-zone policy is an explicit deny, or that
     the policy's default action is deny.
  3. Confirm that no permit rule appears after the terminating deny, since a rule placed
     after a terminating deny has no effect and indicates a maintenance error.
- **Expected Result:** Each inter-zone policy terminates in a deny, no rule follows it, and
  the default action is deny where the platform exposes one.
- **Evidence:** The policy listings showing the terminating rule and the default action.
- **Remediation:** Append an explicit deny to each affected policy, or set the default
  action to deny. Apply under change control with a tested rollback; on platforms where
  the default action is already deny, record that and take no action.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.3 (Default Posture) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-SEG-003 Production, Non-Production and Guest Environments Are Separated

- **Requirement:** Production, development, test, staging and guest network segments are
  distinct segments, and the enforcement points between them deny traffic by default in
  both directions unless a specific, documented and approved flow exists.
- **Security Objective:** A host in a lower-trust environment cannot reach production
  services, and a host in a non-production environment cannot be used as a pivot into
  production.
- **Risk:** Non-production environments hold weaker credentials, are built by a wider
  range of staff and contractors, and commonly run vulnerable software. A shared segment
  with production gives a compromise of that environment direct access to production data
  and management interfaces.
- **Applicability:** Applies wherever an environment operates a non-production network.
  A single-environment organisation records the control as N/A with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the segment or virtual network that serves each environment and confirm
     they are distinct.
  2. Inspect the enforcement points between them and confirm that traffic is denied by
     default and that each permit rule has a documented flow.
  3. Confirm that management interfaces and administrative access to production are not
     reachable from any non-production segment.
  4. Record each permit flow from a non-production segment into production as a finding
     unless it is documented and justified.
- **Expected Result:** Each environment occupies a distinct segment, and no unapproved
  flow connects a non-production segment to production in either direction.
- **Evidence:** The segment-to-environment mapping, the inter-segment policies, and the
  flow documentation for any permitted exception.
- **Remediation:** Move the environment to its own segment or virtual network and remove
  the permit rules that are not justified. Where a development system genuinely requires
  production data, provision a sanitised copy or a dedicated, time-limited path under
  change control rather than leaving a standing rule.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-123, Guide to General
  Server Security, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### NET-SEG-004 Guest, BYOD and Untrusted Devices Are Isolated From Internal Networks

- **Requirement:** Guest, personal-device and other untrusted device segments have no
  permitted flow to any internal segment, and reach only the services that are explicitly
  published for guest use, through a designated enforcement point.
- **Security Objective:** A device the organisation does not control cannot reach
  internal services or the internal name space.
- **Risk:** Guest or personal devices frequently run outdated, unpatched and
  unreviewed software. A permitted path from such a segment to internal networks or to
  internal name resolution provides a ready-made entry point that requires no exploit.
- **Applicability:** Applies wherever guest, visitor, personal-device or contractor devices
  connect to the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the guest and untrusted device segments and the enforcement points that
     border them.
  2. Confirm that no permit rule allows traffic from these segments to an internal
     segment, and that the default action is deny.
  3. Confirm that name resolution served to these segments does not resolve internal
     names, and that any published guest services are reached through the designated
     enforcement point rather than by direct routing.
  4. Confirm that the guest segment cannot reach internal management interfaces.
- **Expected Result:** The guest and untrusted device segments have no permitted path to
  any internal segment and receive only the published guest services.
- **Evidence:** The guest segment policies, the resolver configuration for the guest
  segment, and the guest service list.
- **Remediation:** Move guest devices into a dedicated segment with an explicit deny to
  internal space, terminate published guest services at the enforcement point rather than
  routing to them, and restrict the resolvers serving the guest segment to external names.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-153, Guidelines for
  Securing Wireless Local Area Networks, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>

### NET-SEG-005 Segmentation Is Enforced at More Than One Point for Critical Boundaries

- **Requirement:** Where a boundary protects a critical asset, the enforcement is applied
  at two independent points — for example a network firewall and a host firewall, or two
  firewalls in a series — and neither point alone is relied upon.
- **Security Objective:** A single misconfiguration, a single compromised enforcement
  device or a single accidental rule change does not remove the boundary.
- **Risk:** Single-point enforcement turns any error in the rule base — a stale entry, an
  ordering mistake, an unintended broad permit — directly into a boundary breach. A
  later audit finding that one rule is wrong becomes a full path to production.
- **Applicability:** Applies to boundaries protecting production, payment, health,
  credential or management assets. Records the rationale when only one enforcement point
  exists.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the boundaries protecting critical assets and the enforcement points at each.
  2. Confirm at least two independent points enforce the boundary, and confirm they are
     administered separately — for example one at the network edge and one at the host.
  3. For host-based enforcement, confirm the host firewall configuration is present and
     enabled on the critical asset, not only in the design.
  4. Record any single-point boundary with the compensating control or accepted risk
     reference.
- **Expected Result:** Critical boundaries are enforced by two independent points, and any
  boundary with a single enforcement point carries a recorded justification.
- **Evidence:** The boundary-to-enforcement-point map and, for host-based enforcement, the
  host firewall configuration of the critical asset.
- **Remediation:** Deploy the second enforcement point. Where the second point is a host
  firewall, apply the organisation's baseline host firewall policy and confirm it is
  effective on the asset; where it is a second network device, place it in the path and
  replicate the permitted flows.
- **References:** NIST SP 800-207, Section 3 (Logical Components) —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-SEG-006 Traffic Between Zones That Should Be Denied Is Confirmed to Be Denied

- **Requirement:** For each boundary where the permitted flows are known, a test confirms
  that a connection which is not permitted is refused by the enforcement point, and that a
  connection which is permitted succeeds, so that the configured segmentation is
  demonstrated to be effective rather than only present.
- **Security Objective:** The segment boundary is proven to block the paths it claims to
  block, and the test result is recorded as evidence.
- **Risk:** Configuration review cannot detect an enforcement point that is present,
  correct on paper, and not in the path — for example a firewall whose interface is
  administratively down, a security group whose rule is shadowed by an earlier rule, or a
  route that bypasses the intended enforcement point entirely.
- **Applicability:** Applies to every inter-zone boundary in scope. This is an **active**
  check.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Build the test matrix before testing: source zone, destination zone, destination
     address, port, protocol, expected outcome.
  2. From an authorised host in the source zone, attempt the denied connection. On Linux,
     `nc -vz -w 5 <destination> <port>` returns a non-zero exit status and a
     "timed out" or "connection refused" message when the connection is blocked; on
     Windows, `Test-NetConnection -ComputerName <destination> -Port <port>` returns
     `TcpTestSucceeded : False`. The commands require no administrative privilege on the
     source host, only the ability to open an outbound connection.
  3. Attempt one permitted flow using the same method and confirm it succeeds.
  4. Repeat from at least one further source zone for the same boundary.
  5. Record the exact commands, timestamps and outcomes.
- **Expected Result:** Every denied flow in the matrix is refused, and every permitted
  flow in the matrix succeeds.
- **Evidence:** The test matrix, the command output with timestamps, and the authorisation
  reference for the test window.
- **Remediation:** Where a denied flow succeeded, treat it as a boundary breach and
  investigate immediately: check whether an enforcement point is bypassed by routing, whether
  a host firewall is disabled, and whether an earlier rule permits the traffic. Correct the
  routing or the rule, then repeat the test.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment, Section 4 — <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-41
  Rev. 1, Section 4 — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-SEG-007 Source Addresses Are Validated at the Perimeter

- **Requirement:** Network devices that accept traffic from an external or less-trusted
  zone validate that the source address is one that could legitimately originate from
  that zone, and drop packets whose source address belongs to a zone they should not be
  able to source from, with the exceptions for legitimately required spoofed sources
  documented.
- **Security Objective:** A host cannot be used to spoof the source address of a
  different zone, so the enforcement points' source-based rules cannot be bypassed by
  forging a source address.
- **Risk:** Source-address-based access rules are a common control. If the perimeter does
  not validate source addresses, an attacker on the internal network forges a source
  address in a permitted range and reaches a service that permits that range.
- **Applicability:** Applies to every enforcement point that accepts traffic from a zone
  less trusted than the protected zone.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the enforcement points that accept traffic from a less-trusted zone and
     that apply source-based rules.
  2. Confirm that source validation is enabled. On Cisco IOS and IOS-XE this is
     `ip verify unicast source reachable-via-rx` under `interface`; on Juniper Junos it is
     the `forwarding-options` `packet-check` configuration. The commands are
     `show running-config interface <interface>` and `show configuration interfaces`,
     which require read access in an operational role.
  3. Confirm that exceptions for legitimately spoofed sources — such as
     anti-spoofing for a specific protocol — are documented and restricted to the
     narrowest possible scope.
- **Expected Result:** Source validation is enabled on every enforcement point that
  accepts traffic from a less-trusted zone, and any exception is documented and narrow.
- **Evidence:** The interface configuration showing the source-validation setting and the
  exception register.
- **Remediation:** Enable source validation on the affected interfaces. Where enabling
  it breaks a legitimate service that legitimately uses a fixed source address, document
  that service and add a narrowly scoped exception rather than disabling the check
  globally. Test the change in a maintenance window because it can break traffic that
  was relying on the absence of the check.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; IETF RFC 7126, Recommendations on
  Filtering of IPv4 Packets Containing IPv4 Options —
  <https://www.rfc-editor.org/info/rfc7126>

### NET-SEG-008 IPv6 Segmentation Is Equivalent to IPv4 Segmentation

- **Requirement:** Where the environment operates IPv6, the IPv6 traffic between zones is
  filtered by enforcement points configured with an equivalent policy to the IPv4 policy,
  and the IPv6 filtering rules are verified to deny the flows that the IPv4 rules deny.
- **Security Objective:** A dual-stack environment does not provide an unfiltered path
  around the segmentation boundary.
- **Risk:** IPv6 is frequently enabled on interfaces, on servers and in cloud networks
  without the equivalent filtering rules being written. The IPv6 path then becomes an
  unmonitored, unfiltered route into the protected zone, and the perception of
  segmentation is false.
- **Applicability:** Applies wherever IPv6 is in use alongside IPv4, and wherever IPv6 is
  enabled on a network interface even if no IPv6 addresses are in use.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether IPv6 is enabled on the enforcement points and on the protected
     hosts. On Cisco IOS, `show ipv6 interface` and `show ipv6 access-lists` display the
     IPv6 interface state and the IPv6 filters; on Juniper Junos, `show firewall
     inet6` and `show configuration security` do the same. Read access in an operational
     role is sufficient.
  2. Compare the IPv6 policy with the IPv4 policy for the same boundary and confirm
     that every flow permitted for IPv4 is either permitted for IPv6 with the same
     justification, or is documented as intentionally different.
  3. Confirm that the minimum ICMPv6 message types required for neighbour discovery and
     path MTU discovery are permitted, and that other ICMPv6 types are filtered, in
     accordance with the recommendations for filtering ICMPv6 messages.
  4. Confirm that IPv6 extension headers are handled so that fragmentation cannot be used
     to bypass the policy.
- **Expected Result:** The IPv6 policy is equivalent to the IPv4 policy, the required
  ICMPv6 types are permitted, and extension-header handling prevents a policy bypass.
- **Evidence:** The IPv6 interface listings and filter configuration for each boundary.
- **Remediation:** Write the IPv6 equivalent of the IPv4 policy on the affected
  enforcement points, or disable IPv6 on interfaces where it is not required. Where IPv6
  is required, permit only the ICMPv6 types that neighbour discovery and path MTU
  discovery need, and filter the remainder.
- **References:** NIST SP 800-119, Guidelines for the Secure Deployment of IPv6, Section
  4 — <https://csrc.nist.gov/pubs/sp/800/119/final>; IETF RFC 4890, Recommendations for
  Filtering ICMPv6 Messages in Firewalls —
  <https://www.rfc-editor.org/info/rfc4890>; IETF RFC 6980, Security Implications of IPv6
  Fragmentation with IPv6 Neighbor Discovery —
  <https://www.rfc-editor.org/info/rfc6980>

### NET-SEG-009 Segmentation Policy Is Reviewed on a Defined Cycle and After Change

- **Requirement:** The segmentation policy and its rule bases are reviewed at a defined
  interval and after every change that adds a zone, a permitted flow or an enforcement
  point, and each review produces a dated record identifying the reviewer, the changes
  reviewed and the outcome.
- **Security Objective:** Segmentation does not erode silently as the environment changes.
- **Risk:** Segmentation that is correct on the day it is designed degrades as services
  are added. Each new permit rule is individually justified and collectively the boundary
  is no longer the one that was designed.
- **Applicability:** Applies to every environment with enforced segmentation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the defined review interval from the organisation's policy or the
     environment's standard.
  2. Confirm a dated review record exists for each enforcement point within that interval.
  3. Confirm the review record identifies the rule base version reviewed and the reviewer.
  4. Confirm that a review was performed for each change in the period that added a zone,
     a permitted flow or an enforcement point.
- **Expected Result:** A dated, attributable review record exists within the defined
  interval for every enforcement point, and change-triggered reviews are evidenced.
- **Evidence:** The review records, with the change log for the period.
- **Remediation:** Schedule the review as a recurring operational task with a named
  owner, and add a change-triggered review as a required step in the change management
  procedure for network changes.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2.5 (Review of Firewall Policy) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-30 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-SEG-001 | Segmentation Is Defined by Documented Zones and Permitted Flows | Required | NOT-TESTED | | | | |
| NET-SEG-002 | The Default Policy Between Zones Denies Traffic | Required | NOT-TESTED | | | | |
| NET-SEG-003 | Production, Non-Production and Guest Environments Are Separated | Required | NOT-TESTED | | | | |
| NET-SEG-004 | Guest, BYOD and Untrusted Devices Are Isolated From Internal Networks | Required | NOT-TESTED | | | | |
| NET-SEG-005 | Segmentation Is Enforced at More Than One Point for Critical Boundaries | Recommended | NOT-TESTED | | | | |
| NET-SEG-006 | Traffic Between Zones That Should Be Denied Is Confirmed to Be Denied | Required | NOT-TESTED | | | | |
| NET-SEG-007 | Source Addresses Are Validated at the Perimeter | Required | NOT-TESTED | | | | |
| NET-SEG-008 | IPv6 Segmentation Is Equivalent to IPv4 Segmentation | Required | NOT-TESTED | | | | |
| NET-SEG-009 | Segmentation Policy Is Reviewed on a Defined Cycle and After Change | Required | NOT-TESTED | | | | |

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
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-30 Rev. 1, _Guide for Conducting Risk Assessments_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-119, _Guidelines for the Secure Deployment of IPv6_ (2011) —
  <https://csrc.nist.gov/pubs/sp/800/119/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- NIST SP 800-153, _Guidelines for Securing Wireless Local Area Networks_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/153/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 4890, _Recommendations for Filtering ICMPv6 Messages in Firewalls_ (2007) —
  <https://www.rfc-editor.org/info/rfc4890> — IETF Trust legal provisions
- IETF RFC 6980, _Security Implications of IPv6 Fragmentation with IPv6 Neighbor
  Discovery_ (2013) — <https://www.rfc-editor.org/info/rfc6980> — IETF Trust legal provisions
- IETF RFC 7126, _Recommendations on Filtering of IPv4 Packets Containing IPv4 Options_
  (2014) — <https://www.rfc-editor.org/info/rfc7126> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
