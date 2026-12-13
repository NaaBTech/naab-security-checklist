# DHCP Security

## Metadata

- **Checklist ID:** NET-DHCP
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that assign addresses dynamically, over IPv4 or IPv6
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Address assignment is the point at which a device is told which identity to use on the
network. It is therefore a security function as much as a convenience function: a device
that is permitted to obtain an address by itself can place traffic into a segment, and a
device that is assigned an address it does not own can occupy an identity that other
devices trust.

The dominant risk is the unauthorised DHCP server. It is easy to run, requires no
privilege on the target network beyond physical or wireless access, and it grants the
attacker control of the name resolution, the default gateway and the address of every
client that connects.

This checklist verifies that address assignment is restricted to authorised servers and
segments, that the assignment is bound to the port or segment on which the client
connected, that IPv6's equivalent mechanisms are covered, and that the assignment
activity is visible enough to reconcile the addresses in use against the hosts
expected to hold them.

## 2. Scope

**In scope**

- Which devices may operate a DHCP server and which segments may reach one
- The binding of a client's address to the port or segment on which it connected
- The detection and rejection of rogue DHCP servers
- The DHCP options the environment supplies and the information they disclose
- Address pool, lease duration and reservation management
- The IPv6 equivalents: DHCPv6, stateless address autoconfiguration and router
  advertisements
- The logging of address assignment and the reconciliation of leases to hosts

**Out of scope**

- Name resolution, which is assessed in [DNS Security](dns-security.md)
- The firewall and access control that determine which segments may reach a DHCP
  server, which are assessed in
  [Network Segmentation and Isolation](network-segmentation.md) and
  [Firewall Security](firewall-security.md)
- Switch port security and the physical layer, which are assessed in
  [Network Device Security](network-device-security.md)
- The host's own configuration once an address has been assigned, which is assessed in
  [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Every control applies to any environment that assigns addresses dynamically. The IPv6
controls bind only where IPv6 is in use, and are recorded as not applicable with a
written justification where it is not.

Two controls are explicitly IPv4-specific in their implementation but bind in both
families: the port-binding control, which is implemented as DHCP snooping for IPv4 and
as a router-advertisement and DHCPv6 guard mechanism for IPv6, and the rogue-server
control, whose IPv6 form is a router advertisement rather than a DHCP offer.

## 4. Prerequisites

- **Access required:** the DHCP server inventory, the network and switch port
  configuration, the server lease and reservation records, and the DHCP and router
  advertisement logs.
- **Permissions:** read access to the DHCP server configuration and to the switch
  configuration. Reading the lease database requires access to the server's
  administrative files.
- **Preparation:** record, for each subnet, which DHCP server is authoritative, which
  switches serve it, and whether the segment is trusted, guest or untrusted. The
  controls differ for a trusted server segment and a user segment.
- **Authorisation:** all procedures are passive. The rogue-server detection check in
  NET-DHCP-003 involves observing the segment's DHCP traffic, which is read-only, and
  the anti-spoofing checks in NET-DHCP-002 involve sending traffic that a DHCP client
  would send; both are marked and require the same authorisation as any traffic
  generation on the assessed segment.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-DHCP-001 | Passive configuration review | No |
| NET-DHCP-002 | Passive configuration review | No |
| NET-DHCP-003 | Passive observation of DHCP traffic on the segment | No |
| NET-DHCP-004 | Passive configuration review | No |
| NET-DHCP-005 | Passive record review | No |
| NET-DHCP-006 | Passive configuration review | No |
| NET-DHCP-007 | Passive record review | No |
| NET-DHCP-008 | Passive configuration review | No |

No control in this checklist restarts a DHCP service, forces a lease renewal, changes a
scope, or alters a switch port. The observation in NET-DHCP-003 reads a copy of the
segment's DHCP traffic and does not interfere with address assignment.

## 5. Security Checklist

### NET-DHCP-001 DHCP Servers Are Restricted to the Segments That Require Them

- **Requirement:** Only designated hosts may operate a DHCP server, the enforcement
  point permits DHCP traffic only from the segments that are intended to use the
  environment's servers, and a segment that does not require dynamic assignment — such
  as a server segment with statically assigned addresses — has no path to a DHCP server
  at all.
- **Security Objective:** An attacker cannot place a DHCP server on a segment and have
  its offers accepted by the clients on that segment.
- **Risk:** DHCP offers are accepted by the client without any authentication in the
  common case, and the client will apply the offered address, gateway and name server
  indiscriminately. A rogue server on a segment therefore redirects the segment's
  traffic through the attacker and enables traffic interception or denial of service
  without needing any exploit.
- **Applicability:** Applies to every environment that uses dynamic address assignment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the enforcement point policy for the DHCP ports. DHCPv4 uses UDP 67 for
     the server and UDP 68 for the client; DHCPv6 uses UDP 547 for the server and
     UDP 546 for the client; the relay agent uses UDP 67 to the server. On Cisco IOS,
     `show ip access-lists` displays the applied lists and read access in an
     operational role is sufficient.
  2. Confirm that the DHCP ports are permitted only from the segments that use the
     environment's servers, and that any segment with statically assigned addressing
     has no path to a DHCP server.
  3. Confirm the DHCP relay configuration. On Cisco IOS, `show running-config | section
     interface` shows the `ip helper-address` directive on the client-facing
     interface; the relay forwards the client's broadcast request to the server, so a
     relay pointing at an unintended server is itself a route to a rogue server.
  4. Confirm that the DHCP server binds to the network interface that serves the
     intended clients and does not listen on interfaces that serve other segments. On
     an ISC DHCP server, the `interfaces` declaration in `/etc/dhcp/dhcpd.conf` names
     the interfaces the server answers on; `systemctl status isc-dhcp-server` shows the
     running instance and requires read access to the service status.
- **Expected Result:** DHCP traffic reaches only the designated servers, and only from
  the segments intended to use them.
- **Evidence:** The enforcement point policies for the DHCP ports, the relay
  configuration, and the server's interface bindings.
- **Remediation:** Restrict the DHCP ports at the enforcement point to the intended
  source segments, correct the relay configuration, and bind the server to the
  intended interface. Apply the enforcement-point change with a rollback, because
  excluding the wrong segment stops address assignment for every client on it.
- **References:** IETF RFC 2131, Dynamic Host Configuration Protocol, Section 3 —
  <https://www.rfc-editor.org/info/rfc2131>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-DHCP-002 Clients Are Bound to the Port or Segment on Which They Connected

- **Requirement:** The access network switches enforce that a DHCP request arriving on a
  port is answered only by the authorised server for that port, and that the address
  learned for that client is used only on that port, so that a client cannot obtain a
  lease for a different segment's scope and cannot use another client's address.
- **Security Objective:** A client cannot move to another segment by obtaining an
  address, and cannot impersonate a client on another port.
- **Risk:** Without this binding, a client that connects to a server-facing port, or
  that sends a request with a forged client identifier, obtains a lease from the wrong
  scope. A client that obtains an address belonging to another segment bypasses the
  segmentation policy entirely, because the address is what the enforcement points
  evaluate.
- **Applicability:** Applies to every switched segment that uses dynamic address
  assignment. A segment with no switching, or a wireless segment whose binding is
  enforced by the wireless controller, records the equivalent mechanism.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that DHCP snooping or the platform's equivalent is enabled on the
     access switches. On Cisco IOS, `show ip dhcp snooping` displays the enabled state,
     the DHCP server address the switch trusts, and the port list; read access in an
     operational role is sufficient.
  2. Confirm that the trusted DHCP server address is the environment's server and that
     no untrusted address is configured. On Cisco IOS, `show ip dhcp snooping binding`
     lists the learned client-to-port bindings with the lease time.
  3. Confirm that the address resolution binding — dynamic ARP inspection, IP source
     guard, or the platform equivalent — is enabled on the client-facing ports, and
     that a port with no valid binding cannot use an address it did not learn.
  4. Confirm that the anti-spoofing and binding controls are applied on the ports that
     serve guest, untrusted and contractor devices, which are the ports most likely to
     be physically accessed by an outsider.
  5. Confirm that the snooping database's lifetime exceeds the address lease time, so
     that the binding is not discarded while the lease is still valid.
- **Expected Result:** Each client is bound to the port on which it requested its
  address, and the binding's lifetime is at least the lease duration.
- **Evidence:** The snooping configuration and binding table, the address resolution
  binding configuration on the client-facing ports, and the lease and binding
  lifetimes.
- **Remediation:** Enable DHCP snooping and the address resolution binding on the
  access switches, configure the correct trusted server address, and align the binding
  lifetime with the lease duration. Apply per uplink or per stack rather than per port
  where the platform supports it, because enabling the feature on a port already
  carrying traffic can briefly disrupt a client that is mid-lease.
- **References:** IETF RFC 2131, Section 3 —
  <https://www.rfc-editor.org/info/rfc2131>; NIST SP 800-41 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-119, Guidelines for the
  Secure Deployment of IPv6 — <https://csrc.nist.gov/pubs/sp/800/119/final>

### NET-DHCP-003 Rogue DHCP Servers and Unauthorised Router Advertisements Are Detected and Rejected

- **Requirement:** The environment detects a DHCP server or a router advertisement
  appearing on a segment that is not supposed to have one, and the segment's clients
  do not accept its offers or advertisements.
- **Security Objective:** An unauthorised server cannot obtain the trust of the clients
  on a segment.
- **Risk:** The rogue server is the classic first step of a man-in-the-middle on a
  local segment. Because the client accepts the first valid offer it receives and the
  protocol provides no server authentication in the common case, the attacker's server
  wins by being first rather than by being correct. Detection without rejection is
  insufficient, because the client has already applied the attacker's configuration.
- **Applicability:** Applies to every segment that uses dynamic address assignment or
  that receives router advertisements.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the detection mechanism is enabled and that it identifies the source
     of each offer or advertisement. On Cisco IOS, `show ip dhcp snooping` displays the
     detected rogue servers alongside the trusted one, and `show ip dhcp snooping
     statistics` counts the packets dropped as untrusted; read access in an
     operational role is sufficient.
  2. Observe the segment's DHCP traffic to confirm that only the authorised server
     offers addresses. On a monitoring host with a capture interface, `tcpdump -i
     <interface> -n -c 50 'udp port 67 or udp port 68'` displays the offers and
     requests; the command requires root or the `cap_net_raw` capability and does not
     interfere with address assignment.
  3. Confirm that the unauthorised server's packets are rejected rather than merely
     logged — the statistics must show the drops, and the segment's clients must
     continue to receive their addresses from the authorised server.
  4. For IPv6 segments, confirm that router advertisements are filtered to the
     authorised routers. On Cisco IOS, `show ipv6 nd` displays the neighbour cache
     (neighbours learned from router advertisements) and `show ipv6 routers` displays
     the default-router list; read access in an operational role is sufficient.
- **Expected Result:** An unauthorised server's offers and advertisements are rejected
  at the segment, and the clients continue to receive their configuration from the
  authorised source.
- **Evidence:** The snooping and guard configuration, the detected-rogue output, the
  capture excerpt, and the drop statistics.
- **Remediation:** Enable the detection and rejection mechanism on the access switches
  and configure the correct authorised server and router list. Where the mechanism
  already runs but the authorised source is wrong, correct the trust configuration
  first, because enabling rejection with an incorrect trusted source removes address
  assignment from the segment entirely.
- **References:** IETF RFC 2131, Section 4.1 —
  <https://www.rfc-editor.org/info/rfc2131>; NIST SP 800-115, Technical Guide to
  Information Security Testing and Assessment —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-119, Section 6 —
  <https://csrc.nist.gov/pubs/sp/800/119/final>

### NET-DHCP-004 Supplied DHCP Options Are Controlled and Their Disclosure Is Assessed

- **Requirement:** The DHCP options the environment supplies are limited to the ones the
  clients require, and the options that disclose internal information — the domain
  name, the name server, the domain search list, and the network or vendor class
  identifiers — are reviewed against the information the organisation is prepared to
  disclose to any device that connects.
- **Security Objective:** A device joining the network learns no more about the
  environment's internal structure than the requirement justifies.
- **Risk:** The domain name and the domain search list disclose the organisation's
  internal naming to every device that connects, including an untrusted one. The
  search list is a convenience that removes the need to qualify host names, and it also
  reveals the internal namespace to a guest. Vendor and class identifiers are used by
  the server to allocate a policy to a device class, so an unset or spoofable class
  identifier can change the policy applied.
- **Applicability:** Applies to every scope the environment operates.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the options configured for each scope. On an ISC DHCP server, the
     `option domain-name`, `option domain-name-servers` and `option
     domain-search` statements in `/etc/dhcp/dhcpd.conf` set the corresponding
     options; read access to the configuration directory is required.
  2. Confirm that the options the clients do not need are not supplied, and that each
     supplied option is justified by a client requirement.
  3. Confirm that the domain search list does not disclose internal naming to segments
     that are not permitted to know it — the guest and untrusted segments in particular.
  4. Confirm that the vendor class and user class options used to select a scope or a
     policy are not trivially settable by an arbitrary device, and that the scope
     selection that depends on them has a safe default.
  5. Confirm, from an authorised host, that a client receives only the intended
     options. `dhclient -T` prints the options a lease request carries on some
     platforms; on Windows, `ipconfig /all` lists the options received from the server
     and requires no administrative privilege.
- **Expected Result:** Only the options the clients require are supplied, and the
  information they disclose is appropriate to the segment that receives them.
- **Evidence:** The scope configuration, the option-to-requirement mapping, and the
  client-side option listing.
- **Remediation:** Remove the options that no client requirement justifies, and supply
  the domain search list only to the segments permitted to know the internal namespace.
  Where a policy is selected by class identifier, ensure the default scope applies when
  the identifier is absent or unrecognised.
- **References:** IETF RFC 2131, Section 3.5 —
  <https://www.rfc-editor.org/info/rfc2131>; NIST SP 800-81-2 —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final>

### NET-DHCP-005 Pools, Lease Durations and Reservations Are Managed So That Assignment Cannot Be Exhausted or Misassigned

- **Requirement:** Address pools are sized so that legitimate demand does not exhaust
  them, lease durations are short enough that a released address is returned promptly
  but long enough that a normal client does not churn, and reserved addresses are
  recorded with the host that holds them and are reconciled against the asset
  inventory.
- **Security Objective:** Address assignment remains available, and an address is not
  handed to a second device while the first still believes it holds it.
- **Risk:** An exhausted pool prevents legitimate clients from connecting, which is a
  denial of service that requires no exploit. A reservation that is not reconciled
  leaves a host permanently without an address or an address permanently assigned to a
  host that no longer exists, and the stale mapping can be used by an attacker who
  registers the freed address.
- **Applicability:** Applies to every scope the environment operates.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare the pool size with the observed demand. On an ISC DHCP server, the lease
     file records the current bindings and `grep -c 'lease ' /var/lib/dhcp/dhcpd.leases`
     counts them; the command requires read access to the lease database. Record the
     peak occupancy across the review period, not only the current occupancy.
  2. Confirm that the lease duration is shorter than the interval at which the pool
     would exhaust at peak demand, and record the configured duration and the
     organisation's requirement for it.
  3. Confirm that the reserved addresses are recorded with the host they belong to.
     On an ISC DHCP server, the `host` declarations in `/etc/dhcp/dhcpd.conf` record
     the reserved address and the identifier that claims it.
  4. Reconcile the reservations against the asset inventory and confirm that every
     reserved address maps to a host that still exists.
- **Expected Result:** The pool has recorded headroom at peak demand, the lease
  duration is stated and justified, and every reservation maps to an existing host.
- **Evidence:** The peak pool occupancy, the configured lease duration, the
  reservation declarations, and the reconciliation against the asset inventory.
- **Remediation:** Increase the pool size or shorten the lease duration where
  headroom is insufficient, and remove the reservations for hosts that no longer
  exist. Where a short lease duration would cause excessive broadcast traffic, size
  the pool instead.
- **References:** IETF RFC 2131, Section 3.2 —
  <https://www.rfc-editor.org/info/rfc2131>; NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-DHCP-006 IPv6 Address Configuration Is Governed by the Equivalent Controls

- **Requirement:** Where IPv6 is in use, the environment's control over which devices
  may configure an address and which router advertisements are accepted is equivalent
  to its control over DHCPv4, and the IPv6 mechanisms — DHCPv6, stateless address
  autoconfiguration and router advertisements — are identified explicitly rather than
  being assumed to be covered by the IPv4 controls.
- **Security Objective:** IPv6 does not become an uncontrolled path for address
  assignment and for the redirection of a client's traffic.
- **Risk:** An environment that has implemented DHCP snooping for IPv4 commonly has no
  equivalent for IPv6, because the IPv6 mechanisms are different: a router advertisement
  assigns a default route without any DHCP transaction at all, and a client with
  autoconfiguration enabled will obtain an address and a default gateway from any
  router advertisement it receives. The IPv4 controls therefore protect only half the
  estate, and the half that a dual-stack client will prefer.
- **Applicability:** Applies wherever IPv6 is enabled on a segment, including where the
  environment believes IPv6 is unused. An environment with IPv6 disabled at every
  interface records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether IPv6 is enabled on the segment's interfaces and on the clients.
     On Linux, `sysctl net.ipv6.conf.all.disable_ipv6` shows whether IPv6 is disabled
     system-wide, and `ip -6 address show` lists the addresses on each interface; both
     require no administrative privilege. On Windows, `Get-NetIPAddress -AddressFamily
     IPv6` lists the assigned addresses and requires no administrative privilege.
  2. Identify which IPv6 mechanism supplies the client's address and default route in
     each segment — DHCPv6, stateless autoconfiguration, or a combination — and
     confirm that the corresponding control is applied.
  3. Confirm that router advertisements are filtered to the authorised routers, and
     that the accepted routers are identified. On Cisco IOS, `show ipv6 nd` lists the
     neighbours learned and `show running-config | section interface` shows the
     `ipv6 nd` and `ipv6 router advertisement` configuration; read access in an
     operational role is sufficient.
  4. Confirm that DHCPv6 is protected by the equivalent of the DHCPv4 snooping
     control, and that the DHCPv6 ports are restricted at the enforcement point in the
     same way as the DHCPv4 ports.
  5. Confirm that the IPv6 privacy extension behaviour is consistent with the
     organisation's requirement — clients that use temporary addresses change their
     source address over time, which affects logging and access control based on the
     source address.
- **Expected Result:** Each IPv6 address assignment mechanism in use is identified and
  governed by a control equivalent to the IPv4 one.
- **Evidence:** The IPv6 interface and address listing, the router advertisement
  configuration and neighbour table, the DHCPv6 enforcement-point policy, and the
  recorded IPv6 privacy decision.
- **Remediation:** Apply the IPv6 equivalent of the IPv4 control to the segments that
  are missing it, starting with the segments that carry organisational traffic. Where
  IPv6 is not required, disable it at the interface and at the enforcement point, and
  confirm that no client depends on it before doing so.
- **References:** IETF RFC 8415, Dynamic Host Configuration Protocol for IPv6 (DHCPv6) —
  <https://www.rfc-editor.org/info/rfc8415>; IETF RFC 4291, IP Version 6 Addressing
  Architecture, Section 4 —
  <https://www.rfc-editor.org/info/rfc4291>; IETF RFC 8981, Temporary Address Extensions
  for Stateless Address Autoconfiguration in IPv6 —
  <https://www.rfc-editor.org/info/rfc8981>; NIST SP 800-119, Section 6 —
  <https://csrc.nist.gov/pubs/sp/800/119/final>

### NET-DHCP-007 Address Assignment Is Logged and Can Be Reconciled to Hosts

- **Requirement:** The DHCP servers and the network devices that enforce DHCP
  snooping log address assignments and lease events with the identifying information
  needed to attribute an address to a host, the logs are forwarded to the central log
  store, and a reconciliation of the addresses in use against the asset inventory is
  performed at a defined interval.
- **Security Objective:** The addresses actually in use on the network are known, and an
  address used by an unexpected device is identified.
- **Risk:** The DHCP lease database is the most direct record of which device is
  present on the network. It is also the record that shows a device operating on the
  network that the asset inventory does not know about, which is frequently the first
  evidence of an unauthorised device.
- **Applicability:** Applies to every environment that assigns addresses dynamically.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the DHCP server logs the lease assignments, and that the log includes
     the client identifier, the assigned address, the client hardware address and the
     time. On an ISC DHCP server, the lease file `/var/lib/dhcp/dhcpd.leases` contains
     these fields and the journal records the events; read access to the lease database
     is required.
  2. Confirm that the switch DHCP snooping binding table is also collected, so that
     the address can be associated with the port it was used on.
  3. Confirm that the logs are forwarded to the central store with a retention period
     matched to the investigation requirement.
  4. Confirm that a reconciliation against the asset inventory is performed at a
     defined interval, and review the most recent reconciliation output for addresses
     that are in use but not expected.
- **Expected Result:** Assignment records are complete, retained and centrally held, and
  the reconciliation output is reviewed.
- **Evidence:** The lease and snooping log configuration, a sample of assignment
  records, the retention setting, and the most recent reconciliation output.
- **Remediation:** Enable the missing log fields, forward the records to the central
  store, and schedule the reconciliation. Treat an address in use that is not in the
  asset inventory as a finding and investigate it as a potential unauthorised device
  rather than as a routine discrepancy.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; IETF RFC 2131, Section 3.1 —
  <https://www.rfc-editor.org/info/rfc2131>; NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-DHCP-008 Untrusted Segments Receive Addressing That Cannot Reach Internal Resources

- **Requirement:** Segments holding guest, personal-device, contractor or other
  untrusted devices receive their addressing and their configuration from a source that
  cannot supply a route, a name server or a lease from an internal scope, and the
  enforcement point between the untrusted segment and the rest of the environment
  denies the traffic that a trusted segment would receive.
- **Security Objective:** A device the organisation does not control cannot obtain a
  position inside the trusted network by obtaining an address.
- **Risk:** A guest segment that receives its addressing from the same server and scope
  as the internal network receives a lease with an internal default gateway and an
  internal name server, and the segment then has a route into the environment that the
  enforcement point must catch. Where it does not catch it, the guest device has a
  direct path to internal services.
- **Applicability:** Applies to every segment that holds devices the organisation does
  not manage.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the untrusted segment uses a separate scope or pool from the trusted
     segments, and that the addresses it receives are from a range the internal
     segments do not use.
  2. Confirm the default gateway, the name servers and the domain search list supplied
     to the untrusted segment, and confirm that none of them is an internal address.
  3. Confirm that the enforcement point between the untrusted segment and the internal
     segments denies the traffic by default, and that no permit rule allows the
     untrusted segment to initiate a connection to an internal service other than the
     published guest services.
  4. Confirm that the name servers supplied to the untrusted segment are not the
     internal resolvers, or that the internal resolvers do not answer internal names
     for that segment.
  5. From an authorised test host on the untrusted segment, confirm that a connection
     to an internal address is refused. On Linux, `nc -vz -w 5 <destination> <port>`
     returns a failure; on Windows, `Test-NetConnection -ComputerName <destination>
     -Port <port>` returns `TcpTestSucceeded : False`. Neither command requires
     administrative privilege.
- **Expected Result:** The untrusted segment receives a non-internal configuration and
  has no permitted path to the internal environment.
- **Evidence:** The scope and pool configuration for the untrusted segment, the
  supplied options, the enforcement point policy, and the connection test result.
- **Remediation:** Move the untrusted segment onto a separate scope whose gateway and
  name servers are outside the internal address space, and remove any permit rule that
  grants the segment access to an internal service other than a published guest
  service.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-153, Guidelines for
  Securing Wireless Local Area Networks, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; IETF RFC 2131, Section 3 —
  <https://www.rfc-editor.org/info/rfc2131>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-DHCP-001 | DHCP Servers Are Restricted to the Segments That Require Them | Required | NOT-TESTED | | | | |
| NET-DHCP-002 | Clients Are Bound to the Port or Segment on Which They Connected | Required | NOT-TESTED | | | | |
| NET-DHCP-003 | Rogue DHCP Servers and Unauthorised Router Advertisements Are Detected and Rejected | Required | NOT-TESTED | | | | |
| NET-DHCP-004 | Supplied DHCP Options Are Controlled and Their Disclosure Is Assessed | Recommended | NOT-TESTED | | | | |
| NET-DHCP-005 | Pools, Lease Durations and Reservations Are Managed So That Assignment Cannot Be Exhausted or Misassigned | Recommended | NOT-TESTED | | | | |
| NET-DHCP-006 | IPv6 Address Configuration Is Governed by the Equivalent Controls | Required | NOT-TESTED | | | | |
| NET-DHCP-007 | Address Assignment Is Logged and Can Be Reconciled to Hosts | Recommended | NOT-TESTED | | | | |
| NET-DHCP-008 | Untrusted Segments Receive Addressing That Cannot Reach Internal Resources | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-119, _Guidelines for the Secure Deployment of IPv6_ (2011) —
  <https://csrc.nist.gov/pubs/sp/800/119/final> — US Government public domain
- NIST SP 800-153, _Guidelines for Securing Wireless Local Area Networks_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/153/final> — US Government public domain
- NIST SP 800-81-2, _Secure Domain Name System (DNS) Deployment Guide_ (2021) —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- IETF RFC 2131, _Dynamic Host Configuration Protocol_ (1997) —
  <https://www.rfc-editor.org/info/rfc2131> — IETF Trust legal provisions
- IETF RFC 4291, _IP Version 6 Addressing Architecture_ (2006) —
  <https://www.rfc-editor.org/info/rfc4291> — IETF Trust legal provisions
- IETF RFC 8415, _Dynamic Host Configuration Protocol for IPv6 (DHCPv6)_ (2018) —
  <https://www.rfc-editor.org/info/rfc8415> — IETF Trust legal provisions
- IETF RFC 8981, _Temporary Address Extensions for Stateless Address
  Autoconfiguration in IPv6_ (2021) —
  <https://www.rfc-editor.org/info/rfc8981> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
