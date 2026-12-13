# Network Device Security

## Metadata

- **Checklist ID:** NET-DEV
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that operate routers, switches or other network infrastructure devices
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Network infrastructure devices hold the configuration that enforces every boundary in the
environment, and their own management plane is frequently the least protected part of the
network. A router whose management interface is reachable from the user network, whose
SNMP community strings are default, or whose routing protocols accept unauthenticated
neighbours, is a more valuable target than most of the servers it protects.

This checklist verifies the configuration of network devices themselves: management
access, routing protocol authentication, control-plane protections, device hardening,
software currency, configuration management and Layer 2 switching security.

The Layer 2 controls are part of this checklist because the switch is where the
environment's broadcast domains are created. A boundary that exists only in the routing
table can be bypassed by a device that remains inside a broadcast domain, so the
Layer 2 configuration — VLANs, trunks, the native VLAN, spanning tree protection,
unused ports, port security and intra-VLAN isolation — is assessed here.

Each Layer 2 control states the requirement in platform-neutral terms. The
platform-specific configuration that implements each requirement is held in the
[technology profiles](../profiles/index.md), so that the requirement exists once and
the implementation is documented once.

## 2. Scope

**In scope**

- Management access to routers, switches and similar devices
- Routing protocol authentication and control-plane protection
- Device services that are not required, and their removal
- Software and image currency
- Configuration backup and integrity
- Physical and logical console access
- Layer 2 switching: VLAN definition, trunk configuration, the native VLAN,
  spanning tree protection, unused port handling, port security and intra-VLAN
  isolation

**Out of scope**

- Firewall policy and segmentation — see
  [Firewall Security](firewall-security.md) and
  [Network Segmentation and Isolation](network-segmentation.md)
- VPN tunnels — see [VPN Security](vpn-security.md)
- Wireless configuration — see [Wireless Network Security](wireless-network-security.md)
- Management of the devices' own operating system hardening beyond the network function
  — see [03 · Server & OS Security](../03-server-os-security/index.md)
- The platform-specific configuration that implements the Layer 2 requirements,
  which is held in the [technology profiles](../profiles/index.md)

## 3. Applicability

Every control applies to any managed network device. The **Applicability** field
identifies where the control applies to all devices, to edge devices, to devices
participating in a specific routing protocol, or — for the Layer 2 controls — to a
specific port class.

The Layer 2 controls distinguish three port classes, because a protection that is
correct on a host-facing port is wrong on a link that must carry bridge protocol data
units, and wrong again on a port that must carry several MAC addresses:

| Port class | Description | Protections that apply |
|---|---|---|
| Host-facing | Connects to an end device the organisation controls | Edge classification, bridge protection, port security, shut down when unused |
| Inter-switch | Connects to another switch inside the spanning tree domain | Loop protection; **not** bridge protection, because the port must receive BPDUs |
| External-facing | Connects to a device outside the organisation's spanning tree domain | Root bridge protection; **not** bridge protection on the port that receives BPDUs |

Each Layer 2 control states where the protection applies and where it could disrupt
legitimate operation.

## 4. Prerequisites

- **Access required:** the network device inventory, read access to the device
  configuration, and the firmware currency record.
- **Permissions:** read access in a network-operations role for `show` commands.
  Commands that display the full running configuration, including encrypted or plaintext
  secrets such as SNMP community strings, require administrative privilege and must be
  handled under the organisation's secret-handling procedure.
- **Preparation:** record the device model, software version and role for each in-scope
  device, because the available hardening features are platform and version specific.
  For a Layer 2 assessment, record the port classification — host-facing,
  inter-switch or external-facing — for every port, because the classification decides
  which protections apply and which must be left off.
- **Authorisation:** all procedures are passive. No control requires traffic generation
  or a configuration change.

### Verification safety

All controls are read-only. Where a control's remediation would interrupt the device's
control plane, the procedure notes the required maintenance window and the rollback
precondition.

## 5. Security Checklist

### NET-DEV-001 Network Devices Are Managed Over an Encrypted Protocol From Named Sources

- **Requirement:** Administrative access to network devices is permitted only over SSH or
  HTTPS with public-key or certificate authentication, only from the designated
  administrative source addresses, and never over a plaintext protocol.
- **Security Objective:** Administrative credentials and sessions cannot be intercepted,
  and the set of hosts able to administer the network is small and known.
- **Risk:** Telnet or HTTP management exposes device credentials in cleartext to anyone
  with network position. Permitting management from the user network gives a single
  compromised workstation the ability to reconfigure the entire environment.
- **Applicability:** Applies to every managed network device in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the remote access configuration. On Cisco IOS, `show running-config | include
     ^line` and the `transport input` and `access-class` directives under `line vty` show
     the permitted protocols and sources; on Juniper Junos, `show configuration system
     services` and `show configuration system login` do the same. Read access in an
     operational role is sufficient.
  2. Confirm that Telnet and HTTP management are not permitted.
  3. Confirm that the permitted source list contains only the designated administrative
     hosts.
  4. Confirm that at least one protocol-specific access class or equivalent restriction
     is applied to the virtual access lines.
- **Expected Result:** Only encrypted, source-restricted administrative access is
  accepted.
- **Evidence:** The remote access configuration for each device class.
- **Remediation:** Restrict the permitted protocols to SSH or HTTPS, apply the access
  class, and remove the plain-text alternatives. Confirm that a second administrator can
  still reach the device before removing the previous method, to avoid losing
  administrative access.
- **References:** IETF RFC 4253, The Secure Shell (SSH) Transport Layer Protocol —
  <https://www.rfc-editor.org/info/rfc4253>
  IETF RFC 6242, Using the NETCONF Protocol over
  Secure Shell (SSH) — <https://www.rfc-editor.org/info/rfc6242>

### NET-DEV-002 Network Device Administrative Access Uses Individually Attributable Accounts

- **Requirement:** Each network device has an individual named administrative account
  for each administrator who needs access, with no shared or generic account, and the
  device logs the individual account name for each session.
- **Security Objective:** Configuration changes to the network can be attributed to an
  individual, and one compromised credential does not confer shared control of the estate.
- **Risk:** A shared account on infrastructure devices makes every change unattributable
  and provides a single credential that, once captured, opens the entire network's
  control plane.
- **Applicability:** Applies to every managed network device in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the accounts and their privilege levels. On Cisco IOS, `show running-config |
     include username` lists the accounts; on Juniper Junos, `show configuration system
     login` lists them. Read access in an operational role is sufficient.
  2. Confirm each account corresponds to a named administrator in the roster.
  3. Confirm no generic account exists, and that accounts that exist only for automated
     collection are clearly marked as such and are not interactive.
  4. Confirm the logging configuration records the individual account name.
- **Expected Result:** Every administrative account is individually attributable, and
  automated accounts are non-interactive and clearly identified.
- **Evidence:** The account listing, the account-to-roster mapping, and the logging
  configuration.
- **Remediation:** Create individual accounts with the privilege each administrator
  requires, migrate activity off the shared account, and then remove it. Restrict
  automated accounts to read-only with an explicit access class so that they cannot
  change device configuration.
- **References:** NIST SP 800-207, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>
  NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-DEV-003 Network Devices Are Managed Only From the Management Network

- **Requirement:** The administrative source addresses permitted for network devices are
  located on the dedicated management network, and the management network is not
  reachable from user, server or guest segments.
- **Security Objective:** Compromise of a production or user host does not yield a path
  to the management plane of the network infrastructure.
- **Risk:** When device administration is permitted from the user network, a
  credential-harvesting attack against a single workstation yields control of the
  routers and switches that enforce the environment's boundaries.
- **Applicability:** Applies to every managed network device in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the addresses listed in the device's permitted-source configuration resolve
     to hosts on the management network. On Cisco IOS, `show running-config | include
     access-class` shows the applied access class; on Juniper Junos, `show configuration
     system services` shows the login class.
  2. Confirm the management network's own segmentation denies access from user, server
     and guest segments, using the enforcement point's policy.
  3. Confirm that no address in the permitted list is in a range assigned to a user,
     server or guest segment.
- **Expected Result:** Every permitted administrative source is on the management
  network, and the management network is not reachable from other segments.
- **Evidence:** The access class configuration, the address plan, and the
  management network's policy.
- **Remediation:** Move the administrative sources to the management network, or place
  a jump host on the management network and permit only that host. Apply the change with
  a confirmed second path, because narrowing the permitted sources while the
  administrator is connected from a non-management address will lock the administrator
  out.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
  NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-DEV-004 Unused Network Services Are Disabled

- **Requirement:** Network services that are not required for the device's role are
  disabled, including unused routing protocols, unused service modules, unused address
  resolution and name service features, and unnecessary legacy protocol support.
- **Security Objective:** The attack surface of the device is limited to the services it
  actually provides.
- **Risk:** Services left enabled — a routing protocol the device no longer needs, a name
  server, a legacy protocol handler — each provide an additional path to the device's
  control plane, and each is a potential weakness that receives no security attention.
- **Applicability:** Applies to every managed network device in scope. The specific
  services to disable are platform and role dependent and must be determined from the
  device's documented role, not assumed.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Determine the device's documented role from the inventory.
  2. List the enabled services and features. On Cisco IOS, `show running-config` shows
     the service configuration; on Juniper Junos, `show configuration system services`
     and `show configuration protocols` show the equivalent.
  3. For each enabled service, confirm it is required for the documented role and record
     the justification.
  4. Confirm that unused interface and user-defined network services are removed.
- **Expected Result:** Every enabled service is required for the device's documented role,
  and the justification is recorded.
- **Evidence:** The service configuration listing and the role-to-service mapping.
- **Remediation:** Disable the services that the role does not require. Disable one
  service at a time in a maintenance window with a rollback, because a service assumed to
  be unused may be used by an undocumented monitoring or management system.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
  NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-DEV-005 Dynamic Routing Protocols Authenticate Their Neighbours

- **Requirement:** Every dynamic routing adjacency is authenticated using the
  protocol's cryptographic authentication mechanism, the authentication keys are unique per
  adjacency and are not the vendor default, and unauthenticated neighbours are rejected.
- **Security Objective:** Only routers that can prove their identity are permitted to
  form a routing adjacency and influence the forwarding table.
- **Risk:** An unauthenticated routing adjacency allows an attacker on the connected
  segment to inject routes, black-hole traffic, intercept it, or create a routing loop
  that exhausts device resources.
- **Applicability:** Applies to every device that forms a dynamic routing adjacency.
  Static routing environments record this control as N/A with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every routing protocol in use and the adjacencies it forms.
  2. Confirm authentication is configured. For OSPFv2, confirm the interface or area
     configuration includes an `ip ospf authentication` or `ip ospf message-digest-key`
     directive; on Cisco IOS, `show running-config | include ospf` displays it, and
     `show ip ospf neighbor` shows whether the adjacency is established. Read access in
     an operational role is sufficient.
  3. Confirm that the authentication key is not the vendor default, and that the same
     key is not shared across unrelated adjacencies.
  4. Confirm that plain-text authentication is not the only mechanism in use.
- **Expected Result:** Every dynamic routing adjacency is cryptographically
  authenticated with a unique, non-default key.
- **Evidence:** The routing protocol configuration, the key configuration, and the
  neighbour listing.
- **Remediation:** Configure cryptographic authentication — OSPFv2 HMAC-SHA authentication
  for OSPF, and equivalent mechanisms for other protocols — with a key generated per
  adjacency. Apply the change to one adjacency at a time in a maintenance window: a
  mismatch during the change causes the adjacency to drop, so both ends must be
  prepared.
- **References:** IETF RFC 5709, OSPFv2 HMAC-SHA Cryptographic Authentication —
  <https://www.rfc-editor.org/info/rfc5709>
  IETF RFC 2328, OSPF Version 2 —
  <https://www.rfc-editor.org/info/rfc2328>

### NET-DEV-006 External Border Gateway Protocol Sessions Are Protected

- **Requirement:** Every BGP session established with an external or transit provider is
  protected with a session authentication mechanism, and the routes accepted from that
  provider are filtered by an explicit prefix list that rejects the default route, the
  local prefixes and any prefix more specific than the allocation received.
- **Security Objective:** A route hijack against the environment's peering session is
  detected and rejected, and the session itself cannot be intercepted or impersonated.
- **Risk:** Without session authentication, an attacker who can reach the peering point
  can inject routes. Without prefix filtering, a misconfigured or malicious provider can
  announce the environment's own prefixes or a default route and attract traffic.
- **Applicability:** Applies to every external or transit BGP session.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm a session authentication mechanism is configured for each external session.
     For TCP MD5, confirm `show running-config | include neighbor .* password` or the
     equivalent key configuration exists for each neighbour; read access in an
     operational role is sufficient.
  2. Confirm that the routes received from each neighbour are filtered by an explicit
     prefix list or filter list.
  3. Confirm the filter rejects the default route, any prefix at or below the
     environment's own allocation, and any prefix longer than the allocation received.
  4. Confirm the maximum prefix limit is set on the session so that a route leak or
     misconfiguration cannot exhaust the device's resources.
- **Expected Result:** Every external session is authenticated and the routes it may
  announce are explicitly constrained.
- **Evidence:** The neighbour and filter configuration, the maximum prefix setting, and
  the received-route counts.
- **Remediation:** Configure session authentication and a prefix filter for each
  neighbour. Apply the filter in a maintenance window, because an over-restrictive
  filter applied first can black-hole traffic; verify the session state afterwards.
- **References:** IETF RFC 5925, The TCP Authentication Option (TCP-AO) —
  <https://www.rfc-editor.org/info/rfc5925> (obsoletes RFC 2385; TCP MD5 remains
  widely deployed in practice but must not be presented as the current mechanism)
  IETF RFC 7454, BGP Operations and
  Security — <https://www.rfc-editor.org/info/rfc7454>

### NET-DEV-007 Control-Plane Services Are Rate Limited

- **Requirement:** Network devices rate limit or disable the handling of control-plane
  and management-plane traffic that is not required to be processed at line rate, including
  gratuitous packets, malformed packets, and management protocols arriving on user-facing
  interfaces.
- **Security Objective:** The device's control plane cannot be exhausted by traffic it
  does not need to process, so the device continues to enforce policy under load.
- **Risk:** Without control-plane policing, a traffic flood that the data plane forwards
  normally can still consume the device's CPU and memory by generating the control-plane
  work that each packet triggers. The device stops enforcing policy while the network
  still appears to be up.
- **Applicability:** Applies to devices that process traffic from user-facing or
  untrusted interfaces, including provider edge routers and campus distribution
  devices.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm control-plane policing or an equivalent protection is configured. On Cisco
     IOS, `show running-config | include control-plane` and `show policy-map control-plane`
     display the configured policy and its counters; read access in an operational role is
     sufficient.
  2. Confirm that management protocols are permitted on user-facing interfaces only where
     a documented requirement exists.
  3. Confirm that the control-plane policer has a defined maximum rate for the
     protocol that is most exposed, and that the counter shows the policer is engaging.
  4. Record the observed control-plane utilisation under normal and peak conditions.
- **Expected Result:** Control-plane traffic is policed, the most exposed management
  protocol is not processed at line rate, and the policer is engaging.
- **Evidence:** The control-plane policy configuration and counters, and the management
  protocol binding configuration.
- **Remediation:** Apply the platform's control-plane protection with a defined maximum
  rate, and bind management protocols to the management interface. Apply in a maintenance
  window and verify with a sustained load test before relying on the setting.
- **References:** IETF RFC 4732, Internet Denial-of-Service Considerations —
  <https://www.rfc-editor.org/info/rfc4732>
  NIST SP 800-41 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-DEV-008 Network Device Software Is Current and Supported

- **Requirement:** Each network device runs a software release that the vendor still
  supports, and that has the security fixes for all publicly disclosed vulnerabilities
  affecting the features the device enables.
- **Security Objective:** The device is not exposed through a vulnerability that the
  vendor has already fixed.
- **Risk:** Network devices are frequently left on an initial image because an upgrade
  is perceived as disruptive. They are exposed to the internet, they parse untrusted
  protocol traffic, and they are usually the last device in an estate to be updated.
- **Applicability:** Applies to every managed network device in scope. The acceptable
  version depends on the device's role, its exposure and the vendor's support policy.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the running software version of each device. On Cisco IOS, `show version`
     displays it; on Juniper Junos, `show version` does the same. Read access in an
     operational role is sufficient.
  2. Confirm the version is within the vendor's supported range for the platform, and
     record the support status.
  3. For each device exposed to an untrusted network, confirm the version includes the
     fix for any publicly disclosed vulnerability in the features that device enables.
  4. Confirm the environment has a defined maintenance window in which version upgrades
     are performed.
- **Expected Result:** Every device runs a supported release with the relevant security
  fixes applied.
- **Evidence:** The version inventory with the support status, and the upgrade schedule.
- **Remediation:** Schedule the upgrade with the rollback image retained, and confirm the
  rollback path before upgrading. Where a device cannot be upgraded immediately, apply
  compensating controls — restricting its exposure, filtering the affected protocol at the
  perimeter — and record the residual risk with a review date.
- **References:** NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>
  NIST SP 800-131A Rev. 2, Transitioning
  Cryptographic Technologies — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>

### NET-DEV-009 Device Configurations Are Backed Up and Their Integrity Is Checked

- **Requirement:** The running configuration of each network device is captured to a
  backup that is stored off the device, the backups are protected from modification by the
  device's administrators, and the captured configuration is compared with the running
  configuration at a defined interval so that unauthorised changes are detected.
- **Security Objective:** A device that has been tampered with can be detected, and a
  known-good configuration can be restored.
- **Risk:** Without an off-device configuration copy, a device that has been altered by
  an attacker cannot be restored quickly, and the alteration leaves no trace if the
  device's own logs are also under the attacker's control.
- **Applicability:** Applies to every managed network device in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm configuration backups are being written to a store outside the device. On
     Cisco IOS, `show archive config` and `show running-config | section archive`
     display the archive configuration and its retention; read access in an
     operational role is sufficient. (A bare `| archive` pipe matches only lines
     containing the word, which proves nothing about the archive section.)
  2. Confirm the backup store's access control does not grant the device administrators
     write access without an independent record.
  3. Confirm a configuration comparison runs at a defined interval and reports
     differences.
  4. Confirm the most recent comparison result and its outcome.
- **Expected Result:** Off-device configuration backups exist, are protected
  independently of the device administrators, and are compared against the running
  configuration at a defined interval.
- **Evidence:** The backup configuration, the store's access control, and the comparison
  report.
- **Remediation:** Enable configuration archiving to an off-device store with separate
  administrative credentials, and schedule a configuration comparison. Investigate any
  difference that has no corresponding change record before restoring, because restoring
  over the change may remove the attacker's persistence.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
  NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-DEV-010 Device Console Access Is Physically Controlled

- **Requirement:** Physical console access to network devices is restricted to
  authorised personnel, console servers are themselves placed in the protected
  environment, and console sessions are logged.
- **Security Objective:** Physical possession of a device does not yield privileged
  access to the network's control plane.
- **Risk:** A console port bypasses every network access control. An attacker who can
  reach the device physically can reset it, load a new image and obtain full control
  without any credential, leaving only physical logs.
- **Applicability:** Applies to every device with a physical console in scope.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the physical location of each device and of any console server, and confirm
     the location's access control.
  2. Confirm console access is through a console server that records sessions, rather
     than through an unmonitored direct connection.
  3. Confirm console server sessions are logged with the operator identity and the
     timestamp.
  4. Confirm unused console ports on devices are physically disabled where the platform
     supports it.
- **Expected Result:** Console access requires physical entry to a controlled area, and
  console sessions are logged.
- **Evidence:** The device and console server location record, the session logs, and the
  physical access control policy.
- **Remediation:** Move console servers into the protected environment with access
  logging, disable unused console ports, and record the devices whose location does not
  meet the physical access requirement.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
  NIST SP 800-41 Rev. 1, Section 6 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-DEV-011 Layer 2 VLANs Are Defined Explicitly and Unused VLANs Are Removed

- **Requirement:** Every VLAN that carries traffic is defined explicitly in the
  configuration of the switch, with a stated purpose and an owner, and no VLAN that
  is not in use is left defined on the device.
- **Security Objective:** The set of broadcast domains the switch can create is known,
  bounded and intentional.
- **Risk:** A VLAN that exists on the device but is not in use is a broadcast domain
  that any attached device can join, and it is commonly the residue of a decommissioned
  service. VLANs that are created dynamically by a registration protocol are worse,
  because the set of VLANs is then determined by whoever can send the registration
  message.
- **Applicability:** Applies to every switch in the environment. A device that does not
  support VLANs records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the VLAN list from the device. On Cisco IOS and IOS-XE, `show vlan brief`
     displays each VLAN, its ports and its state; on Juniper Junos, `show vlans` does
     the same. Both commands require read access in an operational role.
  2. For each VLAN, record its purpose, its owner and whether it is in use. A VLAN with
     no recorded purpose is a finding.
  3. Confirm that every VLAN in use actually participates in a spanning tree. In MSTP,
     VLANs beyond the instance count map onto shared instances and remain protected;
     in PVST+ the instance limit is per-VLAN, so instance exhaustion prevents new VLANs
     from running STP at all. Verify participation per VLAN (for example
     `show spanning-tree vlan <id>`) rather than inferring it from counts.
  4. Confirm that the VLANs in use match the VLANs documented in the network
     architecture. A VLAN present on the device but absent from the design is
     unexplained.
  5. Confirm that no VLAN is created or advertised dynamically unless the mechanism is
     explicitly required, authenticated and restricted to the switches that need it.
- **Expected Result:** Every defined VLAN has a recorded purpose and owner, no unused
  VLAN remains defined, and no VLAN is created dynamically without an explicit,
  authenticated and restricted mechanism.
- **Evidence:** The VLAN listing, the VLAN-to-purpose record, the spanning tree
  instance allocation, and the dynamic VLAN registration configuration.
- **Remediation:** Remove the VLANs that are not in use, after confirming that no port
  or device still references them, and record the purpose and owner of the remainder.
  Disable the dynamic VLAN registration protocol where it is not required. Removing a
  VLAN is disruptive to the ports that belong to it, so apply it in a maintenance
  window with the previous configuration retained and confirm that the affected ports
  return to service.
- **References:** IEEE Std 802.1Q, Bridges and Bridged Networks, Clause 6 —
  <https://www.iso.org/standard/86733.html>
  NIST SP 800-53 Rev. 5, CM-7, Least
  Functionality — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  Cisco Catalyst
  9300 VLAN Configuration Guide, Configuring VLANs, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_vlans.html>

### NET-DEV-012 Trunk Ports Carry an Explicit Allow List and Do Not Negotiate Dynamically

- **Requirement:** Every trunk port carries an explicit list of the VLANs it is
  permitted to forward, the list is narrower than the full VLAN range wherever the
  requirement allows it, and the trunk's operating mode is statically configured rather
  than left to negotiate with the peer.
- **Security Objective:** A trunk forwards only the VLANs its owner intended, and a
  device connected to one end cannot add a VLAN to it.
- **Risk:** A trunk permits every VLAN on the switch by default, so a VLAN created
  later — including one created by a rogue device — is carried automatically. A trunk
  left in a negotiating mode can be converted into a trunk by the device at the other
  end, which places an access port into a position where it carries multiple VLANs.
  Where the two ends of a trunk disagree about the native VLAN, frames can be delivered
  to the wrong VLAN, and where the native VLAN carries user traffic, a device can send
  untagged frames into a VLAN it should not reach.
- **Applicability:** Applies to every trunk port. A network with no VLANs and no trunks
  records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the trunk configuration. On Cisco IOS and IOS-XE, `show interfaces
     <interface> switchport` displays the trunking mode, the native VLAN and the
     enabled VLANs; on Juniper Junos, `show interfaces <interface> extensive` displays
     the `interface-mode` and the member VLANs. Read access in an operational role is
     sufficient.
  2. Confirm that the mode is `trunk` rather than a dynamic or desirable mode, and
     confirm that the dynamic trunking protocol is disabled on the port or on the device
     where it is not required.
  3. Confirm that the enabled VLAN list is an explicit list and not the full range, and
     record the VLANs the port carries.
  4. Confirm that the list matches the design for that trunk, and that no VLAN is
     carried for operational convenience alone.
- **Expected Result:** Every trunk is statically configured and carries only the VLANs
  its requirement names.
- **Evidence:** The per-interface trunk configuration listing, the dynamic trunking
  protocol state, and the trunk-to-design comparison.
- **Remediation:** Set the trunk mode to a static trunk, and set the enabled VLAN list to
  the specific VLANs the link requires. Narrowing the list changes what the link carries,
  so apply it in a maintenance window with the previous list retained, and confirm that
  each required VLAN still forwards after the change.
- **References:** IEEE Std 802.1Q, Bridges and Bridged Networks, Clause 6 —
  <https://www.iso.org/standard/86733.html>
  Cisco Catalyst 9300 VLAN Configuration
  Guide, Configuring VLAN Trunks, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_vlan_trunks.html>

### NET-DEV-013 The Native VLAN Carries No User Traffic and Is Consistent Across a Trunk

- **Requirement:** The native VLAN of every trunk is a VLAN that carries no user or
  management traffic, the native VLAN identifier is identical at both ends of every
  trunk, and no access port is assigned to the native VLAN of a trunk it is connected
  to.
- **Security Objective:** Untagged frames cannot be delivered into a VLAN that carries
  user traffic, and a frame cannot be re-tagged into a different VLAN by the mismatch
  that a native VLAN disagreement creates.
- **Risk:** The native VLAN is the VLAN in which frames sent without a tag travel. It is
  the default VLAN on most platforms and it is frequently where management traffic is
  left. Where it carries user traffic, an untagged frame from an access port reaches
  that VLAN directly. Where the two ends of a trunk disagree about the native VLAN,
  frames can cross between the two VLANs, which is the mechanism behind the
  double-tagging form of VLAN hopping.
- **Applicability:** Applies to every trunk. An environment that does not use 802.1Q
  trunks records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the native VLAN of every trunk. On Cisco IOS and IOS-XE, `show interfaces
     <interface> switchport` displays it in the _Trunking Native Mode VLAN_ field; on
     Juniper Junos, `show interfaces <interface> extensive` displays the
     `untagged-vlan` member. Read access in an operational role is sufficient.
  2. Confirm that the native VLAN matches at both ends of every trunk, using the
     configuration of the peer device.
  3. Confirm that the native VLAN carries no user traffic and no management traffic,
     by checking which ports are members of it and what it is used for.
  4. Confirm that no access port is assigned to the native VLAN of a trunk to which it
     is connected.
  5. The requirement admits no management-traffic exception: if the native VLAN is
     claimed to serve a control-plane purpose, record it as a deviation with its
     justification, approvals, and compensating controls, and confirm it is not
     reachable from any access port. An undocumented management use is a finding.
- **Expected Result:** The native VLAN carries no user traffic, is consistent at both
  ends of every trunk, and is not assigned to an access port on a trunk.
- **Evidence:** The per-interface native VLAN listing, the peer configuration, the
  membership of the native VLAN, and the recorded purpose.
- **Remediation:** Assign a dedicated VLAN as the native VLAN on both ends of the
  trunk, remove the user and management traffic from it, and move any access port that
  is assigned to it. Changing the native VLAN on one end of a trunk before the other
  misroutes untagged traffic, so change both ends in the same maintenance window.
- **References:** IEEE Std 802.1Q, Bridges and Bridged Networks, Clause 6 —
  <https://www.iso.org/standard/86733.html>
  Cisco Catalyst 9300 VLAN Configuration
  Guide, Configuring VLAN Trunks, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_vlan_trunks.html>

### NET-DEV-014 Spanning Tree Is Protected Against Rogue Bridges and Loop Formation

- **Requirement:** Ports that connect to end devices are protected so that they cannot
  participate in the spanning tree, ports that connect to switches outside the
  organisation's spanning tree domain are protected so that they cannot become a root
  bridge, and the protection mechanism is one that the platform provides and that the
  organisation has verified to be in effect on the correct ports.
- **Security Objective:** A device connected to an access port cannot become part of
  the spanning tree, take root bridge priority, or open a loop in the topology.
- **Risk:** A rogue switch attached to an access port can claim root bridge priority
  and force a topology change across the whole Layer 2 domain, which black-holes
  traffic. A loop introduced without protection floods the broadcast domain until the
  switches' resources are exhausted. A bridge protection mechanism that is enabled
  globally but overridden per interface, or that is applied to a port that legitimately
  carries BPDUs, has the opposite effect: it removes the spanning tree's own operation
  from the link.
- **Applicability:** Applies to every Layer 2 switch. The protection of the root bridge
  applies to the ports that face a device outside the organisation's spanning tree
  domain. On a network that runs no spanning tree at all — a flat network with no
  redundant links — the root bridge and loop protection elements do not apply, and the
  control is recorded as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Classify each port as a host-facing port or a network-facing port. The
     classification is the input to every other step in this control, and it must come
     from the network design rather than from the port's current configuration.
  2. Confirm that the protection against unauthorised bridges is enabled on the
     host-facing ports. On Cisco IOS and IOS-XE, `show spanning-tree summary` reports
     whether the protection is enabled by default and `show spanning-tree interface
     <interface> detail` reports the per-interface state; on Juniper Junos, `show
     spanning-tree interface` and the `bpdu-block` configuration under
     `protocols layer2-control` report the state. Read access in an operational
     role is sufficient.
  3. Confirm that the protection against root bridge takeover is enabled on the ports
     that face a device outside the spanning tree domain, and record which ports these
     are.
  4. Confirm that the loop protection mechanism is enabled on the non-designated
     ports of a topology with redundant links.
  5. Confirm the counter and log state for each protection, so that an activation is
     distinguishable from a configuration that is present but has never been tested.
  6. Confirm that the protection that suppresses BPDUs is **not** applied to a port
     that must receive BPDUs from a switch. A filter that discards BPDUs on a
     legitimate trunk removes the spanning tree's own operation from that link.
- **Expected Result:** Host-facing ports cannot participate in the spanning tree,
  ports facing external devices cannot become root bridge, loop protection is enabled
  where redundancy requires it, and no legitimate link is prevented from receiving
  BPDUs.
- **Evidence:** The port classification record, the spanning tree summary and
  per-interface state, the protection counters and log entries, and the record of the
  ports excluded from BPDU suppression.
- **Remediation:** Enable the protection on the host-facing ports and the root bridge
  protection on the external-facing ports, and review the per-interface overrides that
  disable them. Enabling the protection on a port that carries BPDUs causes the port to
  be error-disabled and can interrupt the link, so apply it in a maintenance window,
  starting with a single port and confirming that the spanning tree reconverges
  normally before applying it further.
- **References:** IEEE Std 802.1Q, Bridges and Bridged Networks, Clause 7 —
  <https://www.iso.org/standard/86733.html>
  Cisco Catalyst 9300 Layer 2 Configuration
  Guide, Configuring Optional Spanning-Tree Features, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/lyr2/b_1712_lyr2_9300_cg/configuring_optional_spanning_tree_features.html>
  Cisco Nexus 9000 Series NX-OS Layer 2 Switching Configuration Guide, Configuring STP Extensions, Release 10.6(x) —
  <https://www.cisco.com/c/en/us/td/docs/dcn/nx-os/nexus9000/106x/configuration/layer-2-switching/cisco-nexus-9000-series-nx-os-layer-2-switching-configuration-guide-106x/m-configuring-stp-extensions.html>

### NET-DEV-015 Host-Facing Ports Are Configured as Spanning Tree Edge Ports

- **Requirement:** Every port that connects to an end device is configured as a
  spanning tree edge port, and no port is classified as an edge port unless the device
  at the other end is an end device that cannot generate bridge protocol data units.
- **Security Objective:** An end device cannot influence the spanning tree topology by
  generating a bridge protocol data unit.
- **Risk:** Without the edge classification, a host port takes the listening and
  learning states before it forwards, which delays traffic on a newly connected device
  and produces a topology change each time it connects. More importantly, the
  protection in NET-DEV-014 is normally applied to edge ports, so a host port that is
  not classified as an edge does not receive it.
- **Applicability:** Applies to every Layer 2 switch. A network that runs no spanning
  tree records this control as not applicable with a justification.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the edge classification of every host-facing port. On Cisco IOS and IOS-XE,
     `show spanning-tree interface <interface> detail` reports the port's edge status;
     `show spanning-tree portfast` reports the ports with the edge classification
     applied. On Juniper Junos, `show spanning-tree interface` reports the interface
     role, and an edge interface is configured under `protocols rstp interface
     <interface> ... edge`. Read access in an operational role is sufficient.
  2. Confirm that no uplink or inter-switch port is classified as an edge port, because
     such a port must receive bridge protocol data units.
  3. Confirm that the classification is recorded against the port's role in the design,
     so that a port which changes use is re-examined.
  4. Confirm that the ports on which the protection in NET-DEV-014 is enabled are the
     same ports that are classified as edge ports, since the protection is normally
     applied to edge ports.
- **Expected Result:** Every host-facing port is an edge port, and no inter-switch port
  is.
- **Evidence:** The port classification record and the per-interface spanning tree
  state.
- **Remediation:** Classify the host-facing ports as edge ports, and remove the edge
  classification from any inter-switch port. The change alters the port's spanning tree
  state immediately, so apply it in a maintenance window and confirm that the port
  forwards normally afterwards.
- **References:** IEEE Std 802.1Q, Bridges and Bridged Networks, Clause 7 —
  <https://www.iso.org/standard/86733.html>
  Cisco Catalyst 9300 Layer 2 Configuration
  Guide, Configuring Optional Spanning-Tree Features, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/lyr2/b_1712_lyr2_9300_cg/configuring_optional_spanning_tree_features.html>
  Juniper Configuring RSTP, Junos OS —
  <https://www.juniper.net/documentation/us/en/software/junos/stp-l2/topics/topic-map/spanning-tree-configuring-rstp.html>

### NET-DEV-016 Unused Switch Ports Are Administratively Shut and Placed in a Non-Routed VLAN

- **Requirement:** Every switch port that is not in use is administratively shut down,
  and the ports that are in use but have no assigned role are placed in a designated
  VLAN that has no route to any other segment.
- **Security Objective:** An unassigned physical connection cannot be used to reach
  any service.
- **Risk:** A port that is enabled but unassigned is a wired connection into the
  environment for anyone who can reach the wall socket. It is also a port that the
  monitoring inventory does not describe, so the device that appears on it is invisible.
- **Applicability:** Applies to every switch in the environment. A switch whose ports
  are all in use records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare the switch's port list against the assignment record. On Cisco IOS and
     IOS-XE, `show interfaces status` lists every port with its administrative and
     operational state; on Juniper Junos, `show interfaces terse` does the same. Read
     access in an operational role is sufficient.
  2. For each port that is not in use, confirm that it is administratively shut down.
  3. Confirm that no port is left enabled with the default VLAN and no assigned role.
  4. Confirm that the VLAN used for unassigned but enabled ports has no route to any
     other segment, and record it.
  5. Confirm that the assignment record and the port list agree, and that any port
     found enabled but absent from the record is investigated rather than added to the
     record by default.
- **Expected Result:** No port is enabled without a role, and the ports with no role
  are shut down or confined to a non-routed VLAN.
- **Evidence:** The port status listing, the assignment record, and the comparison
  between them.
- **Remediation:** Shut the unused ports down, and move any port whose role is
  undecided into the designated VLAN. Shutting a port is reversible and carries no
  traffic, but confirm the port's physical assignment first, because a port that is in
  use but unrecorded will take the service it carries offline.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  Cisco Catalyst 9300 Interface
  and Hardware Components Configuration Guide, Configuring Interface Characteristics,
  IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/int_hw/b_1712_int_and_hw_9300_cg/configuring_interface_characteristics.html>

### NET-DEV-017 Port Security Limits the MAC Addresses a Port May Present

- **Requirement:** Where a port is used for a single endpoint that the organisation
  controls, the number of MAC addresses the port may present is limited to the number
  the requirement needs, and the action taken on a violation is one that is recorded
  rather than one that only drops the offending traffic.
- **Security Objective:** A port cannot be used by an unbounded number of devices, and
  a device that presents an unexpected address is detected.
- **Risk:** A switch learns MAC addresses dynamically, so a single port can be occupied
  by any number of devices over time. In a shared office or a public port this permits
  an attacker to share the port's bandwidth, to intercept traffic addressed to the
  legitimate host, and to move laterally by presenting addresses on many ports. The
  weakest violation mode only drops the unknown traffic and raises no alarm, so the
  unauthorised device is present and unremarked.
- **Applicability:** Applies to access ports where the endpoint count is known and
  stable. It does not apply to a port that legitimately carries a phone, a docking
  station or a virtual machine that presents several addresses, and it is not
  recommended on a port that performs 802.1X authentication, because the two features
  manage the port's address table in conflicting ways.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the access ports in scope and the number of addresses each requires.
  2. Confirm the configured maximum and the violation action. On Cisco IOS and IOS-XE,
     `show port-security interface <interface>` displays the maximum number of secure
     addresses, the addresses currently learned, the violation mode and the violation
     counter; on Juniper Junos, `show interface ethernet <interface> extensive`
     displays the `mac-limit` and the violation action. Read access in an operational
     role is sufficient.
  3. Confirm that the violation action raises a log entry and an alert, and that the
     counter is monitored. A violation mode that only drops the traffic is not
     sufficient on its own.
  4. Confirm that the feature is not enabled on a port that performs 802.1X
     authentication, on an EtherChannel interface, or on a private VLAN port, and that
     the reason is recorded where it has been deliberately disabled.
  5. Confirm the counter and log for the period, and record every violation and the
     action taken in response to it.
- **Expected Result:** Each applicable access port limits the addresses it may
  present, the violation action is recorded and alerted, and the feature is not applied
  where the platform documents that it conflicts with another function.
- **Evidence:** The per-interface port security configuration, the violation counters
  and log entries, and the record of the ports on which the feature is deliberately not
  enabled.
- **Remediation:** Set the maximum to the number the requirement needs and set a
  violation action that alerts. Applying the feature to a port that already
  authenticates by 802.1X removes the authenticator's sessions from that port, so
  correct the port classification before enabling it, and test on a single port before
  applying it further.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  Cisco Catalyst 9300 Security
  Configuration Guide, Port Security, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/sec/b_1712_sec_9300_cg/port_security.html>
  Juniper Switch Configuration Best Practices, Mist —
  <https://www.juniper.net/documentation/us/en/software/mist/mist-wired/topics/concept/best-practices-wired-config.html>

### NET-DEV-018 Layer 2 Segments Are Isolated From One Another Within a Broadcast Domain

- **Requirement:** Where two systems in the same VLAN must not be able to reach one
  other at Layer 2, the switch enforces that isolation through a private VLAN or an
  equivalent platform mechanism, and the isolation is applied to the ports that need
  it rather than to the whole VLAN.
- **Security Objective:** Two systems that share a broadcast domain cannot communicate
  directly with one another unless the requirement permits it.
- **Risk:** A shared VLAN is a shared broadcast domain. A compromised system in it can
  address any other system in it directly at Layer 2, bypassing the routing and
  firewall controls that assume inter-VLAN traffic is filtered. The risk is highest
  where a VLAN carries systems with different sensitivity — a guest, a contractor's
  device and a production server on the same segment.
- **Applicability:** Applies where two systems in the same VLAN must not reach one
  another. A VLAN whose members are all at the same trust level records this control
  as not applicable with a justification. Note that some platforms do not support
  port security and private VLANs on the same port.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the VLANs whose members are not all at the same trust level, and confirm
     whether the isolation requirement is enforced at Layer 2 or is delegated to the
     routing and firewall layer.
  2. Confirm that where Layer 2 isolation is required, the switch enforces it. On
     Cisco IOS and IOS-XE, `show vlan private-vlan` displays the primary and secondary
     VLANs and the port roles; on Juniper Junos, `show vlans private-vlan` does the
     same. Read access in an operational role is sufficient.
  3. Confirm the port roles: that the ports requiring isolation are assigned to the
     appropriate secondary VLAN and that the port allowed to reach the others is
     assigned to the primary VLAN.
  4. Confirm that the mechanism is not applied in a way that conflicts with another
     feature on the same port, and that the ports affected by the isolation are
     recorded.
  5. Where Layer 2 isolation is delegated to the routing or firewall layer, confirm
     that the delegation is recorded and that the segmentation controls in
     [Network Segmentation and Isolation](network-segmentation.md) cover the flows that
     the Layer 2 design leaves open.
- **Expected Result:** Systems that must not reach one another at Layer 2 are separated
  by the switch, or the delegation to the routing and firewall layer is recorded.
- **Evidence:** The private VLAN configuration, the port role listing, and the
  recorded design decision for each affected VLAN.
- **Remediation:** Configure the private VLAN and the port roles for the VLANs that
  need Layer 2 isolation, or record the delegation to the routing and firewall layer.
  Moving a port into a secondary VLAN changes its reachability immediately, so apply
  it in a maintenance window and confirm the permitted flows still work.
- **References:** IEEE Std 802.1Q, Bridges and Bridged Networks, Clause 6 —
  <https://www.iso.org/standard/86733.html>
  NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
  Cisco Catalyst 9300 VLAN
  Configuration Guide, Configuring Private VLANs, IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_private_vlans.html>

### NET-DEV-019 The Switch's Management Plane Is Separated From the Forwarding Plane

- **Requirement:** The switch's management interface is bound to a management
  network or a management virtual routing and forwarding instance, the management
  network has no route to the forwarding plane's segments, and administrative access to
  the device is permitted only from the designated administrative sources.
- **Security Objective:** A host on a user or server segment cannot reach the switch's
  management plane, and traffic that floods the forwarding plane cannot displace the
  management traffic.
- **Risk:** A management interface that is reachable from the forwarding plane gives
  anyone on a user segment a route to the device's configuration and its credentials.
  Where the management plane shares the forwarding plane's resources, the denial-of-
  service protections of the forwarding plane protect the management traffic too.
- **Applicability:** Applies to every switch in the environment. A switch with a single
  interface that serves both functions records this control as not applicable with a
  justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the management interface and confirm that it is bound to the management
     network. On Cisco IOS and IOS-XE, `show ip interface brief` lists the interface
     addresses and states; on Juniper Junos, `show interfaces terse` does the same. Read
     access in an operational role is sufficient.
  2. Confirm that the management interface is in a management virtual routing and
     forwarding instance, or on a management network whose only permitted peers are the
     administrative sources. On Cisco IOS and IOS-XE, `show ip vrf` and the management
     VRF configuration show the separation.
  3. Confirm that the management network has no route to the forwarding plane's
     segments, and that the forwarding plane has no route to the management network
     beyond the administrative sources.
  4. Confirm that the management traffic is protected against exhaustion. The
     control-plane rate limiting in NET-DEV-007 must apply to the management protocol
     the platform uses for its own management, and the protection of the routing engine
     must be enabled where the platform provides it.
- **Expected Result:** The management interface is on a separate management path, the
  management network has no route to the forwarding plane, and the management traffic
  is protected against exhaustion.
- **Evidence:** The interface listing, the management VRF or network configuration, the
  routing table for the management network, and the control-plane protection
  configuration.
- **Remediation:** Move the management interface into the management VRF or onto the
  management network, and remove the route that allows the forwarding plane to reach
  it. Applying the change while the administrator is connected through the forwarding
  plane will terminate the session, so make the change from a management-network
  session with a rollback available.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
  NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>
  Cisco Catalyst 9300 Interface and
  Hardware Components Configuration Guide, Configuring Interface Characteristics, IOS
  XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/int_hw/b_1712_int_and_hw_9300_cg/configuring_interface_characteristics.html>

### NET-DEV-020 The Switch's SNMP Service Is Restricted to the Management Interface

- **Requirement:** The switch's SNMP agent answers only on the management interface, no
  community string is configured on the device, the SNMP user or group is restricted to
  the management network by the device's own access control, and the SNMP service is not
  reachable from any forwarding-plane interface.
- **Security Objective:** The device's management information is available only to the
  authorised management path, and the unauthenticated protocol variant is not present on
  the device at all.
- **Risk:** An SNMP community string is a shared secret in cleartext, and the version 1
  and 2c protocols provide no notion of a user, so a single string grants access to the
  whole management information base. Where the agent answers on a user-facing interface,
  anyone on that segment can attempt to authenticate, and where the access is not
  restricted, a string disclosed on one device yields the configuration — including the
  remaining community strings and the address plan — of every device that shares it.
- **Applicability:** Applies to every switch in the environment. The protocol-level
  requirements — the security level, the authentication and privacy algorithms and the
  access control model — are assessed in
  [Secure Network Protocols](secure-network-protocols.md); this control is concerned
  with where the device's agent listens and with the absence of the unauthenticated
  protocol variants on the device.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the SNMP agent is bound to the management interface only. On Cisco
     IOS and IOS-XE, `show snmp` displays the engine ID and the notification and
     listening addresses, and `show ip interface brief` identifies the management
     interface; on Juniper Junos, `show snmp` displays the community list and the
     interfaces. Read access in an operational role is sufficient.
  2. Confirm that no community string is configured for any version. On Cisco IOS and
     IOS-XE, `show running-config | include snmp-server community` displays any
     community configured; the command requires administrative privilege because the
     running configuration may render secrets.
  3. Confirm that the SNMP user is restricted to the management network by the device's
     own access control, and that the restriction is enforced on the device rather than
     only at the network layer.
  4. Confirm from the device that the SNMP service is not bound to a forwarding-plane
     interface, and confirm the same for any secondary address on the management
     interface.
  5. Confirm that the SNMP poll and trap sources are the designated monitoring
     sources, and that the device's time source is synchronised so that the timestamps
     in the collected data are meaningful.
- **Expected Result:** The device's SNMP agent answers only on the management
  interface, no community string is configured, and the SNMP access is restricted to
  the designated management sources.
- **Evidence:** The SNMP configuration and listening addresses, the interface listing,
  the access control applied to the SNMP user, and the time synchronisation status.
- **Remediation:** Remove the community strings and configure SNMPv3 with an
  individual user, bind the agent to the management interface, and apply the access
  restriction on the device. Removing the community strings before the monitoring
  platform is migrated to SNMPv3 stops the monitoring, so sequence the change with the
  monitoring owner and keep the previous configuration available.
- **References:** IETF RFC 3414, User-based Security Model (USM) for SNMPv3, Section 5 —
  <https://www.rfc-editor.org/info/rfc3414>
  NIST SP 800-53 Rev. 5, CM-8, System
  Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-DEV-001 | Network Devices Are Managed Over an Encrypted Protocol From Named Sources | Required | NOT-TESTED | | | | |
| NET-DEV-002 | Network Device Administrative Access Uses Individually Attributable Accounts | Required | NOT-TESTED | | | | |
| NET-DEV-003 | Network Devices Are Managed Only From the Management Network | Required | NOT-TESTED | | | | |
| NET-DEV-004 | Unused Network Services Are Disabled | Recommended | NOT-TESTED | | | | |
| NET-DEV-005 | Dynamic Routing Protocols Authenticate Their Neighbours | Required | NOT-TESTED | | | | |
| NET-DEV-006 | External Border Gateway Protocol Sessions Are Protected | Required | NOT-TESTED | | | | |
| NET-DEV-007 | Control-Plane Services Are Rate Limited | Recommended | NOT-TESTED | | | | |
| NET-DEV-008 | Network Device Software Is Current and Supported | Required | NOT-TESTED | | | | |
| NET-DEV-009 | Device Configurations Are Backed Up and Their Integrity Is Checked | Required | NOT-TESTED | | | | |
| NET-DEV-010 | Device Console Access Is Physically Controlled | Recommended | NOT-TESTED | | | | |
| NET-DEV-011 | Layer 2 VLANs Are Defined Explicitly and Unused VLANs Are Removed | Required | NOT-TESTED | | | | |
| NET-DEV-012 | Trunk Ports Carry an Explicit Allow List and Do Not Negotiate Dynamically | Required | NOT-TESTED | | | | |
| NET-DEV-013 | The Native VLAN Carries No User Traffic and Is Consistent Across a Trunk | Required | NOT-TESTED | | | | |
| NET-DEV-014 | Spanning Tree Is Protected Against Rogue Bridges and Loop Formation | Required | NOT-TESTED | | | | |
| NET-DEV-015 | Host-Facing Ports Are Configured as Spanning Tree Edge Ports | Recommended | NOT-TESTED | | | | |
| NET-DEV-016 | Unused Switch Ports Are Administratively Shut and Placed in a Non-Routed VLAN | Required | NOT-TESTED | | | | |
| NET-DEV-017 | Port Security Limits the MAC Addresses a Port May Present | Recommended | NOT-TESTED | | | | |
| NET-DEV-018 | Layer 2 Segments Are Isolated From One Another Within a Broadcast Domain | Recommended | NOT-TESTED | | | | |
| NET-DEV-019 | The Switch's Management Plane Is Separated From the Forwarding Plane | Required | NOT-TESTED | | | | |
| NET-DEV-020 | The Switch's SNMP Service Is Restricted to the Management Interface | Required | NOT-TESTED | | | | |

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
| Total controls | 20 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 14 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-40 Rev. 4, _Guide to Enterprise Patch Management Planning_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-131A Rev. 2, _Transitioning Cryptographic Technologies_ (2018) —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 2328, _OSPF Version 2_ (1998) —
  <https://www.rfc-editor.org/info/rfc2328> — IETF Trust legal provisions
- IETF RFC 2385, _Protection of BGP Sessions via the TCP MD5 Signature Option_ (1998) —
  <https://www.rfc-editor.org/info/rfc2385> — IETF Trust legal provisions
- IETF RFC 4253, _The Secure Shell (SSH) Transport Layer Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4253> — IETF Trust legal provisions
- IETF RFC 4732, _Internet Denial-of-Service Considerations_ (2007) —
  <https://www.rfc-editor.org/info/rfc4732> — IETF Trust legal provisions
- IETF RFC 5709, _OSPFv2 HMAC-SHA Cryptographic Authentication_ (2009) —
  <https://www.rfc-editor.org/info/rfc5709> — IETF Trust legal provisions
- IETF RFC 6242, _Using the NETCONF Protocol over Secure Shell (SSH)_ (2011) —
  <https://www.rfc-editor.org/info/rfc6242> — IETF Trust legal provisions
- IETF RFC 5925, _The TCP Authentication Option (TCP-AO)_ (2010) —
  <https://www.rfc-editor.org/info/rfc5925> — IETF Trust legal provisions
- IETF RFC 7454, _BGP Operations and Security_ (2015) —
  <https://www.rfc-editor.org/info/rfc7454> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
