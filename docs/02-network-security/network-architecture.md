# Network Architecture Security

## Metadata

- **Checklist ID:** NET-ARCH
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise, data centre, cloud and campus networks, and any
  environment where traffic crosses a trust boundary
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Most network security failures are not firewall rule failures. They are architecture
failures: a device that must be reachable from the internet is placed in a zone with no
path back, a management plane shares a segment with production traffic, a third-party
connection lands in the same trust zone as internal services, or two sites whose address
spaces overlap are joined without translation.

This checklist verifies the properties of the network design itself — trust boundaries,
management separation, path diversity, address planning and exposure — rather than the
configuration of individual devices. It is deliberately architectural: a control here that
cannot be satisfied by configuring a device is a control that requires a design change,
and that is a legitimate and sometimes necessary finding.

The checklist applies _before_ a network is built and is re-applied whenever the
architecture changes materially. It complements the configuration-level checklists in this
domain: [Firewall Security](firewall-security.md), [Network Segmentation and Isolation](network-segmentation.md),
[VPN Security](vpn-security.md) and [Network Exposure Management](network-exposure-management.md).

## 2. Scope

**In scope**

- Trust zone definition, hierarchy and enforcement assumptions
- Management plane separation and out-of-band access
- Address space allocation and overlap avoidance
- Path diversity, redundancy and availability assumptions
- Design-time exposure review for new services and new connections
- Third-party, carrier and partner interconnect architecture

**Out of scope**

- Rule-level firewall, router and switch configuration — see
  [Firewall Security](firewall-security.md) and
  [Network Device Security](network-device-security.md)
- Host-level segmentation enforcement, which depends on the hypervisor, operating system
  or container runtime — see [03 · Server & OS Security](../03-server-os-security/index.md)
- Cloud provider-specific constructs, which are covered by
  [07 · Cloud Security](../07-cloud-security/index.md) and the provider profiles

## 3. Applicability

Every control in this checklist applies to any environment that routes traffic between
trust zones. Controls marked **Required** apply to all such environments. Controls marked
**Recommended** apply where the environment has more than one trust zone, is
business-critical, or is subject to a regulatory or contractual availability requirement.

The **Applicability** field of each control states the precise conditions under which it
binds, because several controls depend on the environment's size, criticality or exposure.

## 4. Prerequisites

- **Access required:** network architecture documentation, the network device inventory,
  and the address management records. Configuration access is required only for controls
  that verify implementation against the design.
- **Permissions:** read access to design documents and to the device inventory. Controls
  marked **Automated** require read-only device access with an account in the appropriate
  read-only role.
- **Preparation:** confirm with the network owner which environments are in scope, and
  obtain the current authoritative network diagram. Diagrams that have not been reviewed
  within the last review interval should be treated as unverified.
- **Authorisation:** architecture review is a passive, read-only activity and requires no
  change authorisation. Where a control verifies a live path by generating traffic, it is
  an **active** check and requires written authorisation and a defined scope.

### Verification safety

All controls in this checklist are passive, with one exception: NET-ARCH-008 verifies
address overlap by attempting to resolve or reach a name, which is a low-impact active
check and is marked as such. No control in this checklist changes device state, and no
control requires a maintenance window.

## 5. Security Checklist

### NET-ARCH-001 Network Architecture Is Documented and Approved

- **Requirement:** The environment has a current network architecture diagram and a
  supporting document that identifies every trust zone, the traffic flows permitted
  between zones, and the enforcement points for each flow, and that document has been
  reviewed and approved by the accountable network owner within the organisation's review
  interval.
- **Security Objective:** Security controls cannot be verified against an implicit
  design, and the accountability for each control cannot be assigned.
- **Risk:** Security configuration drifts from the intended design, undocumented
  inter-zone paths persist, and no one is accountable for closing them. A real exposure
  introduced by a later change remains invisible until it is exploited.
- **Applicability:** Applies to every environment with more than one trust zone or any
  inter-zone traffic flow. Environments consisting of a single flat subnet with no
  segmentation do not require a zone model.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Request the current network architecture diagram and the accompanying security
     design document for the environment in scope.
  2. Confirm that the document enumerates every trust zone, including zones for
     internet-facing, user, server, management, guest, partner and third-party
     connectivity.
  3. Confirm that for each documented flow between zones, the enforcement point is
     named (firewall, router access control list, gateway, or host-based control), and
     that the enforcement point appears in the device inventory.
  4. Compare the diagram's date and version against the most recent change to any
     network device in the inventory.
  5. Confirm a recorded approval naming the accountable owner and the approval date.
- **Expected Result:** A current, version-controlled architecture document exists that
  enumerates all trust zones and flows with a named enforcement point for each, and
  carries a dated approval from the accountable owner.
- **Evidence:** The architecture document with its version identifier and approval record,
  and the date of the most recent network change, retained with the assessment record.
- **Remediation:** Reconstruct the design from the device inventory, the rule bases of the
  enforcement points and the host addressing records. Publish the reconstructed document
  for owner review and record the approval. Treat any inter-zone flow that cannot be
  attributed to a documented business requirement as a finding in
  [Network Segmentation and Isolation](network-segmentation.md) and remediate it there.
- **References:** NIST SP 800-30 Rev. 1, Section 3 (Risk Assessment Process) —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final>; NIST SP 800-41 Rev. 1, Section 3.2
  (Firewall Policy) — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-ARCH-002 Trust Zones Are Defined with a Documented Trust Hierarchy

- **Requirement:** Every environment is decomposed into named trust zones, and each zone
  is assigned an explicit trust level that states which zones may initiate connections to
  it and which may only be reached from it, with no zone implicitly trusted by virtue of
  its physical location or network adjacency.
- **Security Objective:** Traffic authorisation is decided by an explicit policy model
  rather than by the accident of addressing or cable position.
- **Risk:** A device placed in a zone that is implicitly trusted inherits every permission
  that zone grants, so a compromise of a low-value host in a high-trust zone yields high-
  value access. Lateral movement then proceeds without any control failing.
- **Applicability:** Applies to every environment with more than one trust zone. The
  trust hierarchy is a design artefact; the enforcement of it is assessed in
  [Network Segmentation and Isolation](network-segmentation.md).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. From the architecture document, list each named trust zone and the trust level
     assigned to it.
  2. Confirm that each zone declares its permitted inbound peers and its permitted
     outbound peers.
  3. For the zone containing the assessed environment's critical systems, confirm that
     the list of permitted inbound peers excludes zones that carry no business
     requirement to reach it.
  4. Confirm that no zone is described only by its network location, such as "same
     VLAN" or "inside the firewall", without a stated trust level.
- **Expected Result:** Every zone has a named trust level with explicit permitted
  inbound and outbound peers, and the critical systems' zone does not admit inbound
  connections from zones with no business requirement.
- **Evidence:** The zone and trust-level table from the architecture document, with the
  relevant rows quoted in the assessment record.
- **Remediation:** Define the zones and assign trust levels as part of the architecture
  work in NET-ARCH-001. Where a zone's permitted inbound set is broader than
  business requirements justify, record each removed flow as a candidate rule removal for
  [Firewall Security](firewall-security.md) and apply the change under a change window
  with a tested rollback.
- **References:** NIST SP 800-207, Section 2 (Zero Trust Basics and Terminology) —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 3.2
  (Firewall Policy) — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-ARCH-003 The Management Plane Is Architecturally Separated From Production Traffic

- **Requirement:** Network infrastructure management traffic — configuration, monitoring,
  authentication, logging and firmware distribution — traverses a dedicated management
  network that is distinct from the user and server data paths, and that management
  network is reachable only from explicitly authorised administrative sources.
- **Security Objective:** Compromise of a production host does not yield a path to the
  control plane of the network infrastructure.
- **Risk:** An attacker who compromises a server on the user data path inherits the
  ability to reach network devices, read their configurations and credentials, and
  reconfigure the perimeter to maintain persistence. This converts a single host
  compromise into a network-wide compromise.
- **Applicability:** Applies wherever network devices are managed. Where devices are
  unmanaged, the requirement is trivially not applicable and must be recorded as N/A with
  a justification.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. From the architecture document and the interface configuration of the devices,
     identify the interface or VLAN used for management traffic on each in-scope
     device.
  2. Confirm that the management interface is not dual-homed onto the production user or
     server VLANs. On Cisco IOS, `show ip interface brief` lists the interface addresses
     and states; on Juniper Junos, `show interfaces terse` does the same. These commands
     require read access in an operational or network-operations role, not
     administrative privilege.
  3. Confirm that the management network's access control permits administrative
     sources only, and that no server VLAN is permitted to initiate connections to the
     management network.
  4. If out-of-band access exists, confirm it is a physically or logically distinct path
     from the production path.
- **Expected Result:** Management traffic reaches devices over a network distinct from the
  production data path, and the access control for that network admits administrative
  sources only.
- **Evidence:** Interface listings showing management addresses, the access control
  entries for the management network, and the management network diagram.
- **Remediation:** Move the management interface of each device onto the management
  network, or place the management VLAN behind its own enforcement point that permits
  only the administrative sources. Where devices cannot be changed immediately, restrict
  the in-band management access control so that production segments cannot reach the
  device management addresses, and schedule the interface move.
- **References:** NIST SP 800-41 Rev. 1, Section 4 (Firewall Security) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3
  (Logical Components and Deployment) — <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-ARCH-004 An Out-of-Band Management Path Exists for Critical Network Devices

- **Requirement:** Environment-critical network devices — the devices whose failure or
  compromise would disable segmentation, or whose loss would remove the organisation's
  ability to manage the network — are reachable through an out-of-band management path
  that is independent of the production network path and is tested at a defined interval.
- **Security Objective:** The network can be recovered when the production path is
  compromised, unavailable or misconfigured.
- **Risk:** A misconfiguration or compromise on the production path can render the
  perimeter devices unreachable or attacker-controlled, with no independent means of
  recovery. The response depends on physical site access or on the very path that failed.
- **Applicability:** Applies where network devices implement a security boundary and
  their loss would disable that boundary. Does not apply to a small unmanaged network with
  no boundary function.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the devices that enforce the environment's security boundaries.
  2. Confirm that each such device has an alternative management path: a serial console
     server on a dedicated out-of-band network, a dedicated out-of-band router, or a
     provider-managed out-of-band service.
  3. Confirm that the out-of-band path does not traverse the production network and
     that its access control admits the administrative sources only.
  4. Confirm the date of the most recent out-of-band connectivity test recorded in the
     operational log.
- **Expected Result:** Every boundary-enforcing device has a tested management path that
  does not depend on the production network, and the last test date is within the
  organisation's defined interval.
- **Evidence:** The out-of-band connectivity test record, the console server or
  out-of-band device inventory, and the diagram showing the independent path.
- **Remediation:** Deploy a console server or out-of-band router with its own access
  control and an independent uplink, and schedule a recurring connectivity test with a
  named owner. Where the device supports no console server, document an alternative
  recovery procedure with the physical site access steps it requires.
- **References:** NIST SP 800-41 Rev. 1, Section 6 (Firewall Recovery) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-34 Rev. 1, Section 3
  (Contingency Planning) — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### NET-ARCH-005 Address Space Planning Prevents Overlap Between Connected Networks

- **Requirement:** The environment uses a documented address plan that assigns
  non-overlapping address space to every zone and to every connected site, partner or
  carrier network, and the plan records which address ranges are in use by adjacent
  organisations that the environment connects to.
- **Security Objective:** Routing between connected networks is deterministic and a
  connection to a partner cannot silently black-hole or hijack internal traffic.
- **Risk:** Overlapping address space between two connected networks causes routing
  ambiguity, traffic black holes, and unexpected exposure of internal destinations to
  the partner network. It also prevents a consistent, deny-by-default segmentation
  policy, because the enforcement points cannot determine whether a destination is
  internal.
- **Applicability:** Applies wherever the environment connects to another organisation's
  network, or where a second environment shares an address plan.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the address plan for the environment and for every connected network.
  2. Compare the assigned ranges pairwise and confirm no two overlapping ranges are
     assigned to networks that are routed together.
  3. Confirm that ranges are drawn from the designated private address space —
     10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16 per RFC 1918 — and that any use of
     the shared address space 100.64.0.0/10 per RFC 6598 is declared, since that space
     is intended for carrier-grade NAT and is not globally unique.
  4. Confirm that any overlap with a connected network is handled by an explicit and
     documented translation mechanism rather than by chance.
- **Expected Result:** Every pair of routed networks has non-overlapping address space,
  or has a documented and implemented translation mechanism.
- **Evidence:** The address plan, the pairwise comparison, and the translation
  configuration where an overlap exists.
- **Remediation:** Renumber the conflicting range, or deploy the translation mechanism
  that the plan requires — network address translation between the two networks, or
  routing that keeps the overlapping ranges apart. Because renumbering is disruptive,
  plan it as a change with a rollback and a coordination window with the peer.
- **References:** IETF RFC 1918, Address Allocation for Private Internets —
  <https://www.rfc-editor.org/info/rfc1918>; IETF RFC 6598, IANA-Reserved IPv4 Prefix for
  Shared Address Space — <https://www.rfc-editor.org/info/rfc6598>; IETF RFC 5735, Special
  Use IPv4 Addresses — <https://www.rfc-editor.org/info/rfc5735>

### NET-ARCH-006 Third-Party and Carrier Connections Are Architected With Explicit Security Controls

- **Requirement:** Every connection to a third party, cloud provider, carrier or partner
  is designed with a documented specification that states the traffic permitted in each
  direction, the trust level assigned to the peer, the authentication method used, the
  encryption requirement, the addressing and routing treatment, and the monitoring applied
  to the link.
- **Security Objective:** A third-party connection is an intentional, bounded and
  monitored extension of the internal network rather than an unmanaged conduit.
- **Risk:** Third-party connections are commonly added to satisfy a business need without
  a security specification, resulting in broad routing into internal zones, no
  authentication of the peer, and no visibility of the traffic crossing the boundary.
- **Applicability:** Applies to every external connection that carries traffic into or out
  of the environment, including site-to-site VPNs, cloud provider interconnects, carrier
  links, and supplier access links.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List every external connection from the device and circuit inventory.
  2. For each connection, confirm a written specification exists stating the permitted
     flows, peer authentication method, encryption, addressing treatment and monitoring.
  3. Confirm that the peer is placed in a zone whose trust level and permitted flows
     match the specification.
  4. Confirm that traffic on each link is recorded in the flow-monitoring system and
     that the recorded flows match the specification.
- **Expected Result:** Every external connection has a specification, its implementation
  matches the specification, and its traffic is monitored.
- **Evidence:** The connection specifications, the device and circuit inventory, and the
  flow records for each link.
- **Remediation:** Write the specification for each undocumented connection, then
  reconcile the implementation against it. Where the implementation admits flows the
  specification does not permit, treat this as a segmentation finding in
  [Network Segmentation and Isolation](network-segmentation.md) and remove the flows
  under change control.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 (Firewall Policy) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-ARCH-007 Critical Paths Have Redundant Links With Diverse Failure Modes

- **Requirement:** Where the environment has a stated availability requirement, each
  critical network path is served by at least two independent links whose failure modes do
  not share a common cause — different carriers, different physical routes, different
  power feeds, or different termination points — and the redundancy is verified by a
  documented failover test.
- **Security Objective:** A single infrastructure failure, or a single compromised
  component on one path, does not remove connectivity or expose the environment.
- **Risk:** Two links that share a carrier, a conduit or a power feed provide
  availability without providing diversity; a fault or a compromise at the shared element
  disables both. The environment then either becomes unavailable or is forced onto
  a single remaining path whose compromise cannot be tolerated.
- **Applicability:** Applies where the environment has a documented availability
  requirement, such as a payment, healthcare, telecoms or public-service function.
  Records the availability requirement source in the assessment record.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the critical paths from the architecture document.
  2. For each critical path, confirm at least two links exist and record for each the
     carrier, physical route, termination point and power feed.
  3. Confirm that the two links share no single element that would defeat both, or that
     the shared element is itself protected and monitored.
  4. Confirm the date and outcome of the most recent failover test recorded in the
     operational log.
- **Expected Result:** Every critical path has at least two links with no shared
  single point of failure, and the last failover test succeeded within the defined
  interval.
- **Evidence:** The path and link inventory showing carrier, route and power feed, and
  the failover test record.
- **Remediation:** Add a second link with a genuinely diverse failure mode to paths that
  lack one, and schedule recurring failover tests with a named owner. Where a shared
  element is unavoidable, protect that element as a critical asset and monitor its
  availability explicitly.
- **References:** NIST SP 800-34 Rev. 1, Section 3 (Contingency Planning) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>; IETF RFC 4732, Internet
  Denial-of-Service Considerations, Section 3 —
  <https://www.rfc-editor.org/info/rfc4732>

### NET-ARCH-008 The Architecture Prevents Name Resolution From Reaching Unintended Destinations

- **Requirement:** The environment's name resolution architecture states which resolvers
  serve which zones, whether those resolvers validate DNSSEC, whether any resolver
  forwards queries for internal names to an external resolver, and how split-horizon
  names are served, and no zone's resolution path permits a public name to resolve to a
  private address or a private name to resolve to a public address — except where a
  public name is intentionally resolved to a private address by documented split-horizon
  design, recorded as an exception whose segmentation policy accounts for it (see
  Remediation).
- **Security Objective:** Name resolution cannot be used to move traffic across a trust
  boundary that the routing policy would otherwise block.
- **Risk:** A resolver that answers internal names from an external source, or a public
  name that resolves to an internal address, creates a path that bypasses segmentation and
  enables a DNS rebinding or cache-poisoning attack to reach a host that the firewall
  policy intended to keep unreachable.
- **Applicability:** Applies to any environment that resolves names and enforces
  segmentation. The specific check of public-to-private resolution is an **active** check.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. From the architecture document, identify the resolvers serving each zone and
     whether each resolver is a validating resolver.
  2. Confirm that the forwarders used by internal zones are internal, and that no
     internal zone's resolver forwards queries for internal naming zones to an external
     resolver.
  3. Active check, only with written authorisation and outside business hours:
     query the zone's resolver from an authorised host for a name in an internal naming
     zone and for a name that is known to be external, and confirm the responses come
     from the expected resolver and have the expected answer. The check is a read-only
     DNS query; it does not modify state and does not generate load.
  4. Confirm that the results are consistent with the split-horizon design in the
     architecture document.
- **Expected Result:** Internal naming is served only by internal resolvers, external
  names resolve as the architecture intends, and no name resolves across a trust
  boundary unintentionally.
- **Evidence:** The resolver inventory, the forwarding configuration of each resolver,
  and the captured query results with their timestamps.
- **Remediation:** Configure internal resolvers to answer only for the zones they serve
  and to forward all other queries to the approved upstream resolver; remove any
  forwarding path that leaks internal names. If a public name is intended to resolve to an
  internal address, document it explicitly as an exception in the architecture and
  ensure the segmentation policy accounts for it.
- **References:** NIST SP 800-81-2, Secure Domain Name System (DNS) Deployment Guide,
  Section 4 — <https://csrc.nist.gov/pubs/sp/800/81/2/final>; IETF RFC 8499, DNS
  Terminology — <https://www.rfc-editor.org/info/rfc8499>

### NET-ARCH-009 The Design Records the Security Assumptions It Relies On

- **Requirement:** The architecture document records, for each inter-zone flow, the
  enforcement mechanism, the authentication and encryption applied, the monitoring
  applied, and the assumptions the design makes — including which systems are assumed
  trustworthy, which flows are assumed not to be inspected, and which dependencies are
  assumed to be available.
- **Security Objective:** The security properties of the environment can be reasoned
  about and audited, and a change that invalidates an assumption is detectable.
- **Risk:** An undocumented assumption becomes an invisible dependency. When a
  compensating control is removed or an upstream provider changes behaviour, the
  environment continues to believe it is protected.
- **Applicability:** Applies to every environment. The depth of the assumption record
  scales with the environment's criticality.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the architecture document's security assumptions section.
  2. Confirm that for each inter-zone flow it names the enforcement mechanism, the
     authentication applied, the encryption applied and the monitoring applied.
  3. Confirm that the document identifies at least the trusted-system assumption, the
     inspection assumption and the third-party dependency assumption.
  4. Cross-check the assumptions against the implemented controls and record any
     assumption that the implementation does not satisfy.
- **Expected Result:** Each documented flow has a stated enforcement, authentication,
  encryption and monitoring treatment, and the assumptions the design relies on are
  explicitly recorded and consistent with the implementation.
- **Evidence:** The security assumptions section of the architecture document, with any
  assumption found to be unmet by the implementation recorded as a finding.
- **Remediation:** Add the missing assumption statements to the architecture document,
  and raise a finding for any assumption that the implementation does not satisfy. Where
  the assumption is deliberately not met, either implement a compensating control or
  record an accepted risk using the risk acceptance template in
  `templates/risk-acceptance-template.md`.
- **References:** NIST SP 800-30 Rev. 1, Section 3 (Risk Assessment Process) —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final>; NIST SP 800-207, Section 2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-ARCH-001 | Network Architecture Is Documented and Approved | Required | NOT-TESTED | | | | |
| NET-ARCH-002 | Trust Zones Are Defined with a Documented Trust Hierarchy | Required | NOT-TESTED | | | | |
| NET-ARCH-003 | The Management Plane Is Architecturally Separated From Production Traffic | Required | NOT-TESTED | | | | |
| NET-ARCH-004 | An Out-of-Band Management Path Exists for Critical Network Devices | Recommended | NOT-TESTED | | | | |
| NET-ARCH-005 | Address Space Planning Prevents Overlap Between Connected Networks | Required | NOT-TESTED | | | | |
| NET-ARCH-006 | Third-Party and Carrier Connections Are Architected With Explicit Security Controls | Required | NOT-TESTED | | | | |
| NET-ARCH-007 | Critical Paths Have Redundant Links With Diverse Failure Modes | Recommended | NOT-TESTED | | | | |
| NET-ARCH-008 | The Architecture Prevents Name Resolution From Reaching Unintended Destinations | Required | NOT-TESTED | | | | |
| NET-ARCH-009 | The Design Records the Security Assumptions It Relies On | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-30 Rev. 1, _Guide for Conducting Risk Assessments_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final> — US Government public domain
- NIST SP 800-34 Rev. 1, _Contingency Planning Guide for Federal Information Systems_ —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-81-2, _Secure Domain Name System (DNS) Deployment Guide_ (2021) —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 1918, _Address Allocation for Private Internets_ (1996) —
  <https://www.rfc-editor.org/info/rfc1918> — IETF Trust legal provisions
- IETF RFC 6598, _IANA-Reserved IPv4 Prefix for Shared Address Space_ (2012) —
  <https://www.rfc-editor.org/info/rfc6598> — IETF Trust legal provisions
- IETF RFC 5735, _Special Use IPv4 Addresses_ (2010) —
  <https://www.rfc-editor.org/info/rfc5735> — IETF Trust legal provisions
- IETF RFC 4732, _Internet Denial-of-Service Considerations_ (2007) —
  <https://www.rfc-editor.org/info/rfc4732> — IETF Trust legal provisions
- IETF RFC 8499, _DNS Terminology_ (2018) —
  <https://www.rfc-editor.org/info/rfc8499> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
