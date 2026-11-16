# Network Device Security

## Metadata

- **Checklist ID:** NET-DEV
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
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
software currency and configuration management.

## 2. Scope

**In scope**

- Management access to routers, switches and similar devices
- Routing protocol authentication and control-plane protection
- Device services that are not required, and their removal
- Software and image currency
- Configuration backup and integrity
- Physical and logical console access

**Out of scope**

- Firewall policy and segmentation — see
  [Firewall Security](firewall-security.md) and
  [Network Segmentation and Isolation](network-segmentation.md)
- VPN tunnels — see [VPN Security](vpn-security.md)
- Wireless configuration — see [Wireless Network Security](wireless-network-security.md)
- Management of the devices' own operating system hardening beyond the network function
  — see [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Every control applies to any managed network device. The **Applicability** field
identifies where the control applies to all devices, to edge devices, or to devices
participating in a specific routing protocol.

## 4. Prerequisites

- **Access required:** the network device inventory, read access to the device
  configuration, and the firmware currency record.
- **Permissions:** read access in a network-operations role for `show` commands.
  Commands that display the full running configuration, including encrypted or plaintext
  secrets such as SNMP community strings, require administrative privilege and must be
  handled under the organisation's secret-handling procedure.
- **Preparation:** record the device model, software version and role for each in-scope
  device, because the available hardening features are platform and version specific.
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
  <https://www.rfc-editor.org/info/rfc4253>; IETF RFC 6242, Using the NETCONF Protocol over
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
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 4 —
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
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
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
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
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
  <https://www.rfc-editor.org/info/rfc5709>; IETF RFC 2328, OSPF Version 2 —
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
- **References:** IETF RFC 2385, Protection of BGP Sessions via the TCP MD5 Signature
  Option — <https://www.rfc-editor.org/info/rfc2385>; IETF RFC 7454, BGP Operations and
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
  <https://www.rfc-editor.org/info/rfc4732>; NIST SP 800-41 Rev. 1 —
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
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-131A Rev. 2, Transitioning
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
     Cisco IOS, `show archive config` and `show running-config | archive` display the
     archive configuration and its retention; read access in an operational role is
     sufficient.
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
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-115 —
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
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-41 Rev. 1, Section 6 —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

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
| Total controls | 10 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- IETF RFC 7454, _BGP Operations and Security_ (2015) —
  <https://www.rfc-editor.org/info/rfc7454> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
