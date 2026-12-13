# Cisco Catalyst Switching — Technology Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to switches running Cisco IOS XE — Catalyst 9000 series, Catalyst 9200
series and Catalyst 9300 series — in the roles the organisation uses them: access,
distribution and core.

This profile does **not** cover:

- Cisco Nexus switches running NX-OS. The equivalent settings are described in the
  footnote to each section, but the commands differ and must be taken from the NX-OS
  documentation.
- Cisco routers running IOS XE outside the switching role, which are covered by the
  router configuration guidance in the same documentation set.
- Juniper or other vendors' switches. Their settings are documented in their own
  profiles.
- Wireless configuration, which is covered by
  [Wireless Network Security](../02-network-security/wireless-network-security.md).
- Routing protocol authentication, which is covered by
  [Network Device Security](../02-network-security/network-device-security.md).

The requirements themselves live in
[Network Device Security](../02-network-security/network-device-security.md) under the
`NET-DEV` checklist. **This profile does not restate them.** It records which
controls apply to this platform, and how each one is implemented and verified on it.

## Applicable domains

| Domain | Contribution |
|---|---|
| 02 · Network Security | The `NET-DEV` controls, of which the Layer 2 controls are the platform-specific part. |
| 10 · Identity & Access Management | The authentication backend that 802.1X and RADIUS use. |
| 13 · Logging, Monitoring & SIEM | The platform's syslog, SNMP and streaming telemetry output. |

## Port classification

Every Layer 2 control in `NET-DEV` depends on the port classification, and the
classification — not the port's current configuration — decides which protections
apply. Record it before assessing anything else.

| Class | Description | Protections that apply | Protections that must not be applied |
|---|---|---|---|
| **Host-facing** | Connects to an end device the organisation controls | Edge classification, BPDU protection, port security, shut down when unused | — |
| **Inter-switch** | Connects to another switch inside the spanning tree domain | Loop protection | BPDU protection, port security |
| **External-facing** | Connects to a device outside the organisation's spanning tree domain | Root bridge protection | BPDU protection on the port that must receive BPDUs |
| **Service** | Connects to infrastructure such as a hypervisor, a storage array or a wireless controller | The class agreed with the service owner | Port security, unless the service owner requires it |

A protection applied to the wrong class is a defect, not a hardening. BPDU
protection on a trunk that must receive BPDUs error-disables the port and removes the
spanning tree's own operation from the link.

## Required baseline controls

| Control | Requirement in one line | Platform note |
|---|---|---|
| [`NET-DEV-001`](../02-network-security/network-device-security.md) | Management access over an encrypted protocol from named sources | `transport input ssh` with `access-class` applied to the virtual lines. |
| [`NET-DEV-002`](../02-network-security/network-device-security.md) | Individual administrative accounts | `username <name> privilege <level>`. |
| [`NET-DEV-003`](../02-network-security/network-device-security.md) | Management only from the management network | Bind `snmp-server host` and the SSH line to the management interface; use a management VRF where the platform supports one. |
| [`NET-DEV-005`](../02-network-security/network-device-security.md) | Routing protocol authentication | `ip ospf message-digest-key`; never `ip ospf authentication-key`. |
| [`NET-DEV-006`](../02-network-security/network-device-security.md) | BGP session protection and prefix filtering | `neighbor <ip> password` and `neighbor <ip> prefix-list <list> in`. |
| [`NET-DEV-008`](../02-network-security/network-device-security.md) | Supported software release | `show version`. |
| [`NET-DEV-009`](../02-network-security/network-device-security.md) | Configuration backup and integrity comparison | `show archive config differences`. |
| [`NET-DEV-011`](../02-network-security/network-device-security.md) | VLANs defined explicitly, unused VLANs removed | `show vlan brief`; `show vlan`. |
| [`NET-DEV-012`](../02-network-security/network-device-security.md) | Trunks carry an explicit allow list and do not negotiate | `switchport mode trunk` and `switchport trunk allowed vlan <list>`; disable DTP. |
| [`NET-DEV-013`](../02-network-security/network-device-security.md) | The native VLAN carries no user traffic and matches at both ends | `switchport trunk native vlan <id>`; `show interfaces <if> switchport`. |
| [`NET-DEV-014`](../02-network-security/network-device-security.md) | Spanning tree protected against rogue bridges and loops | `spanning-tree portfast bpduguard default`; `spanning-tree guard root`; `spanning-tree loopguard default`. |
| [`NET-DEV-016`](../02-network-security/network-device-security.md) | Unused ports shut and placed in a non-routed VLAN | `shutdown`; `switchport access vlan <unused-vlan>`. |
| [`NET-DEV-019`](../02-network-security/network-device-security.md) | Management plane separated from the forwarding plane | Management VRF, or a management interface on the management VLAN with no route from the forwarding plane. |
| [`NET-DEV-020`](../02-network-security/network-device-security.md) | SNMP restricted to the management interface, SNMPv3 only | `snmp-server group` and `snmp-server user` with an address list; no `snmp-server community`. |

## Recommended additional controls

| Control | Requirement in one line | Platform note |
|---|---|---|
| [`NET-DEV-004`](../02-network-security/network-device-security.md) | Unused services disabled | `no service tcp-small-servers`, `no service pad`, `no ip http-server`, `no ip domain-lookup`. |
| [`NET-DEV-007`](../02-network-security/network-device-security.md) | Control-plane services rate limited | `control-plane` policy map with a defined maximum rate for the management protocol. |
| [`NET-DEV-010`](../02-network-security/network-device-security.md) | Console access physically controlled | Console server on the management network with session recording. |
| [`NET-DEV-015`](../02-network-security/network-device-security.md) | Host-facing ports are edge ports | `spanning-tree portfast` on host-facing ports only. |
| [`NET-DEV-017`](../02-network-security/network-device-security.md) | Port security limits the addresses a port may present | `switchport port-security maximum <n>` with `switchport port-security violation restrict` or `shutdown`. |
| [`NET-DEV-018`](../02-network-security/network-device-security.md) | Layer 2 segments isolated within a broadcast domain | `switchport mode private-vlan host` / `switchport mode private-vlan promiscuous`. |

## Implementation notes

### Spanning tree protection (NET-DEV-014, NET-DEV-015)

Catalyst IOS XE implements three distinct protections, and they are not
interchangeable:

| Mechanism | Command | Applies to | What it prevents |
|---|---|---|---|
| BPDU Guard | `spanning-tree bpduguard enable` | Host-facing ports | A device that sends BPDUs from a host port becoming part of the topology |
| Root Guard | `spanning-tree guard root` | Ports facing a device outside the spanning tree domain | A superior BPDU moving the port out of the designated role and forcing a topology change |
| Loop Guard | `spanning-tree loopguard default` | Non-designated ports in a topology with redundancy | A blocking port transitioning to forwarding when BPDUs stop, which opens a loop |

Enabling BPDU Guard globally applies it to every port that is an operational edge
port. That is the correct behaviour for a network whose edge ports are all
host-facing, and it is wrong for a network with an edge port that must receive BPDUs.

The Cisco configuration guide states the caution directly: configure PortFast only on
ports that connect to end stations, because an accidental topology loop on a port
without it can disrupt the network.

**BPDU filtering is a different mechanism and is not a substitute.** `spanning-tree
portfast bpdufilter default` discards BPDUs without error-disabling the port. Applied
to a trunk that must receive BPDUs, it silently removes the spanning tree from that
link. It is not enabled by this profile.

### Port security (NET-DEV-017)

Port security restricts the number of MAC addresses a port may present and defines
what happens when the limit is exceeded. Cisco documents three violation actions:

| Action | Behaviour | Use |
|---|---|---|
| `protect` | Drops the unknown traffic and raises no notification | Not acceptable as the only measure; the unauthorised device is present and unremarked |
| `restrict` | Drops the traffic, logs the violation and increments the counter | Acceptable where the port must stay up |
| `shutdown` | Error-disables the port | The default expectation for an access port |

Cisco's own documentation records three restrictions that the profile must respect:

- Port security is **not supported on EtherChannel interfaces**.
- Port security is **not supported on private VLAN ports**.
- Cisco **recommends not enabling port security on an 802.1X authenticator
  interface**. Disabling port security on a port removes the 802.1X sessions on that
  port unless the aging timer and inactivity type are removed as well.

The last point is the reason the exception path in `NET-DEV-017` records the reason
rather than silently omitting the port.

### Trunks and the native VLAN (NET-DEV-012, NET-DEV-013)

Two defaults are relevant and both are changed by this profile:

- **The allowed VLAN list defaults to every VLAN on the switch**, from 1 to 4094. A
  VLAN created later is carried automatically. Narrow the list to what the link needs.
- **The native VLAN defaults to VLAN 1**, and VLAN 1 is the default VLAN on every
  trunk. Cisco's VLAN configuration guide recommends disabling VLAN 1 on an individual
  trunk link to remove user traffic and spanning tree advertisements from it.

The guide also warns that the native VLAN must be the same at both ends of a trunk,
because a mismatch can result in spanning tree loops.

### Private VLANs (NET-DEV-018)

A private VLAN separates the hosts in one broadcast domain. The primary VLAN carries
the permitted traffic and the secondary VLANs carry the isolated hosts. On Catalyst
IOS XE the port roles are `switchport mode private-vlan host` for the isolated ports
and `switchport mode private-vlan promiscuous` for the port that is permitted to
reach them. Because private VLAN ports and port security are mutually exclusive on the
platform, a port uses one or the other.

### Management plane (NET-DEV-019, NET-DEV-020)

The management interface is bound with `management` in the interface configuration on
platforms that support it, and the SNMP agent's notification destination is set with
`snmp-server host <host> traps vrf <management-vrf>`. Where a management VRF is not
available, the management interface is placed on a management VLAN that has no route
to the forwarding plane, and the access control is applied there.

Cisco Catalyst IOS XE supports `snmp-server group` with an address list, which
restricts the sources that may poll the agent from the device itself. That restriction
is in addition to the network-layer restriction; the device-side restriction is what
survives a change to the network policy.

## Important dependencies

- **Depends on:** `NET-DEV-011` — the VLAN definition must be correct before the
  trunk allow list, the native VLAN and the private VLAN settings can be assessed.
  The allow list is expressed in terms of the VLANs that exist.
- **Depends on:** `NET-DEV-016` — the port classification must be settled before the
  spanning tree protections and port security can be applied, because the
  classification decides which ports receive them.
- **Apply in order**: `NET-DEV-011` → `NET-DEV-012` → `NET-DEV-013` → `NET-DEV-014`
  → `NET-DEV-015` → `NET-DEV-017`. The trunk configuration is set before the
  spanning tree protections, because changing a trunk's VLAN list after BPDU Guard is
  enabled can error-disable the port.
- **Conflicts**: `NET-DEV-017` and `NET-DEV-018` cannot both be applied to the same
  port. Where a port needs intra-VLAN isolation, port security is not enabled on it
  and the reason is recorded.

## Control references

- [`NET-DEV`](../02-network-security/network-device-security.md) — the defining
  checklist for every control referenced above.
- [`NET-NAC`](../02-network-security/network-access-control.md) — the admission
  controls that the 802.1X configuration serves.
- [`NET-PROTO`](../02-network-security/secure-network-protocols.md) — the protocol-level
  requirements for SNMPv3 and RADIUS.
- [`NET-DHCP`](../02-network-security/dhcp-security.md) — the DHCP snooping and
  address binding controls that depend on the switch's Layer 2 configuration.

## Sources

- Cisco Catalyst 9300 VLAN Configuration Guide, Cisco IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg.html>
- Cisco Catalyst 9300 Layer 2 Configuration Guide, Configuring Optional
  Spanning-Tree Features, Cisco IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/lyr2/b_1712_lyr2_9300_cg/configuring_optional_spanning_tree_features.html>
- Cisco Catalyst 9300 Interface and Hardware Components Configuration Guide,
  Configuring Interface Characteristics, Cisco IOS XE Dublin 17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/int_hw/b_1712_int_and_hw_9300_cg/configuring_interface_characteristics.html>
- Cisco Catalyst 9300 Security Configuration Guide, Port Security, Cisco IOS XE Dublin
  17.12.x —
  <https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/sec/b_1712_sec_9300_cg/port_security.html>
- Cisco Nexus 9000 Series NX-OS Layer 2 Switching Configuration Guide, Configuring
  STP Extensions, Release 10.6(x) —
  <https://www.cisco.com/c/en/us/td/docs/dcn/nx-os/nexus9000/106x/configuration/layer-2-switching/cisco-nexus-9000-series-nx-os-layer-2-switching-configuration-guide-106x/m-configuring-stp-extensions.html>
- Cisco Understand Spanning Tree PortFast and BPDU Guard Features —
  <https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/10586-65.html>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
