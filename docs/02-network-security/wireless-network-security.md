# Wireless Network Security

## Metadata

- **Checklist ID:** NET-WIRELESS
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that operate wireless LAN or wireless WAN connectivity
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The wireless medium is shared with anyone in radio range. It differs from every other
network segment in the environment in three ways that matter: the boundary is
permeable, the traffic is visible to others, and the client's own behaviour determines
how much of the protection actually applies.

This checklist verifies that the wireless network is configured to a contemporary
security baseline, that it authenticates individual users or devices rather than a
shared secret, that the management and guest functions are separated from the data
function, that unauthorised access points are detected, and that the client side of the
relationship is treated as an untrusted component of the design.

The controls state explicitly where a requirement depends on the client device rather
than on the network. A wireless control that assumes the client cooperates is not a
control, and the distinction is drawn rather than glossed over.

## 2. Scope

**In scope**

- The wireless security mode in use and the ciphers it permits
- The authentication model — enterprise per-user or per-device, or a personal pre-shared
  key — and the distribution of credentials
- The management frame and the guest network
- The detection of unauthorised access points
- The coverage of the radio environment and the physical assessment
- The treatment of the wireless segment as an untrusted transport
- The protection of the wireless credentials on the client
- The currency of the wireless hardware and firmware

**Out of scope**

- The general segmentation model, which is assessed in
  [Network Segmentation and Isolation](network-segmentation.md)
- The admission of devices onto the network by policy, which is assessed in
  [Network Access Control](network-access-control.md)
- The full hardening of the client endpoint, which is assessed in
  [17 · Endpoint Security](../17-endpoint-security/index.md)
- The organisation's use of radio spectrum and the regulatory requirements, which are
  outside the scope of this repository

## 3. Applicability

Every control applies to any environment that operates wireless connectivity. Controls
that depend on the client device state that dependency, because a requirement that the
network can enforce and a requirement that the client must honour have different
failure behaviour: a network-side control holds even when the client is compromised,
while a client-side control holds only while the client is honest.

## 4. Prerequisites

- **Access required:** the wireless controller configuration, the access point
  inventory, the SSID and security configuration, the client distribution record, and
  the access point detection records.
- **Permissions:** read access to the controller configuration. Reading the client's
  stored credential requires access to the client device and is not part of this
  assessment; the control is verified from the distribution mechanism instead.
- **Preparation:** record the wireless controller platform and software version, and
  for each SSID the security mode, the authentication method and the key source,
  because the verification steps are version specific.
- **Authorisation:** all procedures are passive. The access point detection check in
  NET-WIRELESS-005 reads the controller's own records and, where a survey is used, a
  passive scan of the radio environment; a passive survey observes radio transmissions
  and does not associate with any network.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-WIRELESS-001 … NET-WIRELESS-004 | Passive configuration review | No |
| NET-WIRELESS-005 | Passive record review; optional passive radio survey | No |
| NET-WIRELESS-006 | Passive configuration review; optional passive radio survey | No |
| NET-WIRELESS-007, NET-WIRELESS-008 | Passive configuration and record review | No |
| NET-WIRELESS-009 | Passive configuration and record review | No |

No control changes the wireless configuration, disassociates a client, rotates a key
or resets an access point. A radio survey, where one is used, is passive and does not
associate with any access point.

## 5. Security Checklist

### NET-WIRELESS-001 The Wireless Network Offers Only WPA3 or WPA2-Enterprise With a Strong Cipher

- **Requirement:** Every access point that the organisation operates offers only WPA3
  — in Personal mode with SAE, or in Enterprise mode — or WPA2-Enterprise with
  AES-CCMP, and no access point offers open authentication, WEP, WPA1, WPA2-Personal
  with a TKIP cipher, or any vendor legacy mode.
- **Security Objective:** The wireless link is protected by a contemporary mechanism
  with no publicly known weakness in its key derivation or record protection.
- **Risk:** Open authentication provides no protection at all and allows an attacker on
  the same radio range to observe the traffic and to change it. WEP is broken and can
  be cracked in minutes. WPA2-Personal with TKIP is subject to the same weaknesses as
  WPA1 that motivated WPA2's introduction, and the credentials are shared by every
  user of the network.
- **Applicability:** Applies to every access point the organisation operates. An
  access point that is permanently disabled and monitored is assessed under
  NET-WIRELESS-005 rather than here.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the security mode of every SSID. On a Cisco Catalyst controller, `show
     wlan summary` lists each SSID with its security mode and the cipher in use; on
     ArubaOS, `show wlan security` displays the same; read access in an operational
     role is sufficient.
  2. Confirm that no SSID offers open authentication or WEP, and that no WPA2-Personal
     SSID uses TKIP.
  3. Confirm the cipher on each WPA2-Enterprise SSID is AES-CCMP and not TKIP.
  4. Confirm that any access point that is not an organisation-operated device is
     detected and handled under NET-WIRELESS-005.
- **Expected Result:** Every SSID offered by the organisation uses WPA3 or
  WPA2-Enterprise with AES-CCMP, and no legacy mode is offered.
- **Evidence:** The SSID and security mode listing for every access point, and the
  access point inventory.
- **Remediation:** Reconfigure the access points to the approved mode. Apply the
  change in a maintenance window with the previous configuration retained, because a
  client that cannot negotiate the new mode loses connectivity, and the affected
  clients are identified in the window rather than in production.
- **References:** NIST SP 800-153, Guidelines for Securing Wireless Local Area
  Networks, Section 3 — <https://csrc.nist.gov/pubs/sp/800/153/final>; IETF RFC 8996,
  Deprecating TLS 1.0 and TLS 1.1 —
  <https://www.rfc-editor.org/info/rfc8996>

### NET-WIRELESS-002 Wireless Authentication Is Per User or Per Device, and No Pre-Shared Key Is Shared Across the Estate

- **Requirement:** Wireless networks that carry organisational traffic use enterprise
  authentication in which each user or device presents its own credential, the
  credential is issued and revoked through the identity lifecycle, and where a
  pre-shared key is used for a limited purpose — a guest network, a device that
  cannot support enterprise authentication — the key is unique to that purpose, is
  changed at a defined interval, and is not the same key on any other network.
- **Security Objective:** Possession of one device's credential does not yield access
  to the wireless network, and a user's departure removes that user's wireless access.
- **Risk:** A shared pre-shared key is a single secret for the entire population of the
  network. It cannot be revoked for one person without changing it for everyone, it
  is distributed over out-of-band channels that cannot be authenticated, and one user
  who writes it down or shares it with a guest exposes the entire network.
- **Applicability:** Applies to every SSID the organisation operates that carries
  organisational traffic.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the SSID carrying organisational traffic uses enterprise
     authentication, and that the controller is configured with the enterprise
     authentication mode rather than with a locally administered pre-shared key.
  2. Confirm that the enterprise credentials are issued through the identity
     provider and that a user's deprovisioning removes their wireless access. Confirm
     the propagation time observed between the identity change and the loss of access.
  3. For every pre-shared key in use, record the networks it serves, the length of
     time it has been in use, and the interval at which it is changed, and confirm that
     no key is shared between networks or between sites.
  4. Confirm that the pre-shared key is not stored in a location that exposes it — in
     a shared document, in a configuration file on a shared server, or in a printed
     sheet left at a reception desk.
- **Expected Result:** Organisational traffic is carried over per-user or per-device
  enterprise authentication, and every pre-shared key is purpose-unique, rotated and
  stored so that it is not disclosed.
- **Evidence:** The SSID security configuration, the credential issuance path, the
  deprovisioning propagation time, and the pre-shared key register with its rotation
  dates.
- **Remediation:** Move the organisational SSID to enterprise authentication, and
  register every pre-shared key with its purpose, its rotation interval and its
  custodian. Rotate any key that is shared or whose storage is not controlled.
- **References:** NIST SP 800-153, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-63B-4, Digital Identity
  Guidelines, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-WIRELESS-003 The Management Frame Is Not Used to Carry User Traffic and Is Protected

- **Requirement:** The management frame is configured to carry only management traffic,
  it is protected with its own authentication and cipher, and it is not used to carry
  user data, and any frame that a client associates to for the purpose of management is
  authenticated separately from the data networks.
- **Security Objective:** A device that compromises the management plane does not
  thereby gain the ability to observe or modify user traffic.
- **Risk:** The management frame carries the configuration of every access point, the
  keys for the SSIDs and the credentials the controller uses to reach the rest of the
  network. Where user traffic is permitted on it, the compromise of one client yields
  the ability to observe and alter other users' traffic.
- **Applicability:** Applies to every environment that operates a managed wireless
  controller.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the management frame's configuration. On a Cisco Catalyst controller,
     `show wlan summary` lists the management frame as a separate interface and
     `show interface | include Management` shows its state; on ArubaOS, the management
     interface is shown by `show interface` and its VLAN by `show vlan`; read access in
     an operational role is sufficient.
  2. Confirm that the management frame's own security mode satisfies the requirements
     of NET-WIRELESS-001 and that no SSID on it carries user traffic.
  3. Confirm that the controller's administrative access is restricted to the
     management network and that it uses encrypted administration with individual
     accounts.
  4. Confirm that the configuration backup and the credential store for the
     controller are protected as described in
     [Network Device Security](network-device-security.md).
- **Expected Result:** The management frame carries only management traffic, is
  protected to the same standard as the data networks, and its controller is
  administered only from the management network.
- **Evidence:** The management frame configuration, its security mode, the controller
  administrative access configuration, and the configuration backup location.
- **Remediation:** Move any user traffic off the management frame, apply the approved
  security mode to the frame, and restrict the controller's administrative access to
  the management network. Apply the change in a maintenance window because the
  controller and the access points lose management connectivity while the setting is
  applied.
- **References:** NIST SP 800-153, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-WIRELESS-004 Guest Wireless Access Is Isolated From Internal Networks and Its Own Traffic

- **Requirement:** The guest wireless network is a separate network from the
  organisation's internal wireless and wired networks, it reaches only the services
  the organisation publishes for guests, and clients on it cannot reach internal
  addresses, internal name servers or the management frame, and clients on it cannot
  reach each other unless the guest use case requires it.
- **Security Objective:** A device the organisation does not control has no path into
  the organisation's networks.
- **Risk:** Guests frequently arrive with devices that have not been patched, that run
  software the organisation cannot inspect, and that are used by people who are not
  bound by the organisation's policies. Where the guest network shares an address
  space, a name resolution path or a routing table with the internal network, the
  guest device has a direct route to every internal service that the internal
  network can reach.
- **Applicability:** Applies to every environment that offers guest wireless access.
  An environment that offers none records this control as not applicable with a
  justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the guest SSID is mapped to a separate network and a separate
     address pool from the internal wireless networks. On a Cisco Catalyst controller,
     `show wlan id <id>` shows the SSID's interface and the interface's address;
     read access in an operational role is sufficient.
  2. Confirm the enforcement point policy for the guest network and confirm that it
     denies the traffic to the internal address space, the internal name servers and the
     management frame.
  3. Confirm the client isolation setting for the guest SSID and record whether it is
     enabled; where it is disabled, confirm the documented reason.
  4. Confirm the name servers supplied to the guest network do not resolve the
     organisation's internal names.
  5. From an authorised host on the guest network, confirm that an internal address is
     not reachable. On Linux, `nc -vz -w 5 <destination> <port>` returns a failure; on
     Windows, `Test-NetConnection -ComputerName <destination> -Port <port>` returns
     `TcpTestSucceeded : False`. Neither command requires administrative privilege.
- **Expected Result:** The guest network is separate in address space, in routing and
  in name resolution, and reaches only published guest services.
- **Evidence:** The guest SSID configuration, the enforcement point policy, the client
  isolation setting, and the connection test result.
- **Remediation:** Move the guest SSID to a separate network with its own address pool
  and its own enforcement policy, remove the internal name servers from the guest
  configuration, and enable client isolation unless a documented requirement prevents
  it.
- **References:** NIST SP 800-153, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-WIRELESS-005 Unauthorised and Rogue Access Points Are Detected and Treated as a Finding

- **Requirement:** The environment monitors for access points that are not
  organisation-operated, an unauthorised access point detected on an internal network
  is investigated as a security event rather than only as a coverage issue, and the
  detection is capable of distinguishing an unauthorised access point that bridges the
  network from one that is merely adjacent.
- **Security Objective:** A rogue access point cannot be used to intercept or inject
  traffic on the organisation's wireless network.
- **Risk:** An attacker who installs an access point within radio range can position a
  client to associate to the attacker's network instead of the organisation's, and
  capture the credentials the client sends. Where the rogue access point bridges the
  wired network, the attacker has a path in that does not traverse the network's own
  controls at all.
- **Applicability:** Applies to every environment that operates wireless connectivity.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the controller performs detection of neighbouring access points and
     that the detections are recorded. On a Cisco Catalyst controller, `show wlan
     client` shows the associated clients and the controller's neighbour report is
     available through the controller's radio scan interface; read access in an
     operational role is sufficient.
  2. Confirm the review process: how detections are triaged, by whom, and how an
     access point that is authorised but unknown to the inventory is distinguished from
     one that is unauthorised.
  3. Confirm that a rogue access point connected to the organisation's wired network is
     detected as such. This requires the monitoring to correlate the radio detections
     with the switch's port and address tables, and that correlation is confirmed to
     exist.
  4. Review the detections for the period and confirm the ones inside the
     organisation's premises were investigated.
- **Expected Result:** Unauthorised access points are detected, and those connected to
  the organisation's network are identified as a security event.
- **Evidence:** The detection configuration, the correlation configuration with the
  switch records, the triage procedure, and the detection records for the period.
- **Remediation:** Enable or configure the neighbour detection and the correlation
  with the switch port records, and record the triage procedure. Treat an unauthorised
  access point found to be connected to the internal network as a suspected
  compromise and follow the incident response procedure, rather than as a coverage
  issue.
- **References:** NIST SP 800-153, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-115, Technical Guide to
  Information Security Testing and Assessment —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-61 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### NET-WIRELESS-006 The Radio Coverage Is Limited and the Physical Environment Is Assessed

- **Requirement:** The transmitted power of each access point is set to the level the
  coverage design requires rather than to its maximum, the physical locations of the
  access points are recorded, and the organisation has assessed whether the signal
  extends beyond the controlled perimeter or into a neighbouring premises.
- **Security Objective:** The wireless network is reachable only from within the
  physical area the organisation controls.
- **Risk:** A strong signal that reaches beyond the building allows an attacker in a
  car park or an adjacent office to attempt association, and to observe the traffic
  that the client sends before it is protected at a higher layer. Because the
  attacker chooses the moment and the location, the attack is available at a time the
  organisation's users are not in the building.
- **Applicability:** Applies to every environment that operates wireless connectivity.
  The required coverage is context dependent and is a design decision rather than a
  universal value.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the recorded access point locations and the transmit power configured for
     each. On a Cisco Catalyst controller, `show config wlan` and the access point's
     configuration in `show run` show the transmit power setting; read access in an
     operational role is sufficient.
  2. Confirm that the power is set to the coverage design's value rather than to the
     maximum, and that the design states the intended coverage area.
  3. Confirm that a survey has assessed whether the signal is receivable beyond the
     controlled perimeter, and record the result and the date.
  4. Where the survey found the signal receivable outside the perimeter, confirm that
     the power was reduced or that the physical requirement — an attenuating wall, a
     shielded room — was implemented.
- **Expected Result:** Transmit power matches the coverage design, and the signal does
  not extend beyond the controlled perimeter.
- **Evidence:** The access point location and power record, the coverage design, and
  the survey result with its date.
- **Remediation:** Reduce the transmit power to the level the design specifies and
  repeat the survey. Where the requirement cannot be met by power alone, apply a
  physical measure and record it.
- **References:** NIST SP 800-153, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-WIRELESS-007 The Wireless Segment Is Treated as an Untrusted Transport and Client Traffic Is Constrained

- **Requirement:** Traffic from wireless clients is treated as traffic from an
  untrusted network, the enforcement point between the wireless segment and the
  internal segments denies traffic by default, the traffic permitted from the wireless
  segment is limited to the services the client role requires, and the segmentation is
  verified rather than inferred from the configuration.
- **Security Objective:** A compromised wireless client does not obtain the reach of a
  wired internal client.
- **Risk:** The wireless network is frequently excluded from the segmentation model
  because the addressing is DHCP-assigned or because the client appears to be an
  internal user. The result is that the wireless segment has a broad route into the
  internal network, and every client that joins it — including a guest, a contractor or
  a device that has been brought in from outside — inherits that reach.
- **Applicability:** Applies to every environment that operates wireless connectivity.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the wireless segment appears in the zone and flow documentation and
     that the enforcement point policy for it terminates in a deny.
  2. Confirm the permitted flows from the wireless segment and that each maps to a
     documented business requirement for that client role.
  3. Verify the segmentation by test. From an authorised host associated to the
     wireless segment, attempt a connection to an internal address that the policy
     should deny. On Linux, `nc -vz -w 5 <destination> <port>` returns a failure; on
     Windows, `Test-NetConnection -ComputerName <destination> -Port <port>` returns
     `TcpTestSucceeded : False`. Neither command requires administrative privilege on
     the client.
  4. Confirm that the address assigned to the wireless client is not the
     organisation's internal addressing range, and that the wireless client does not
     receive an internal default gateway that bypasses the enforcement point.
  5. Repeat the test from a guest SSID and confirm that the guest reaches only the
     published guest services.
- **Expected Result:** The wireless segment is segmented, the denied flows are
  confirmed denied, and the guest SSID reaches only published services.
- **Evidence:** The zone and flow documentation, the enforcement point policy, the
  test matrix with results, and the address plan for the wireless segment.
- **Remediation:** Apply the same segmentation model to the wireless segment as to any
  other untrusted segment. Where a denied flow proved reachable, check for a route
  that bypasses the enforcement point, a permitted flow that is broader than intended,
  and a client isolation setting that is not in effect.
- **References:** NIST SP 800-153, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Zero Trust
  Architecture, Section 3 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-WIRELESS-008 The Credentials Used for Wireless Enterprise Authentication Are Protected on the Client

- **Requirement:** The credential the client presents to the wireless network is held
  in protected storage, is not readable by other processes on the device, is not
  exported by the device's configuration or backup, and the device is protected so that
  the credential cannot be extracted from memory.
- **Security Objective:** Possession of the device does not yield the wireless
  credential, and the credential cannot be captured in transit.
- **Risk:** Where the credential is stored in a readable file, is embedded in a
  configuration export, or is sent in the clear during association, an attacker who
  obtains the device or intercepts the handshake obtains a credential that can be used
  from anywhere, not only from that device.
- **Applicability:** This control depends on the client device rather than on the
  network. It applies where the environment issues enterprise wireless credentials to
  devices it manages. Where the environment operates a personal pre-shared key, the
  requirement is satisfied instead by NET-WIRELESS-002's rotation control.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the client stores the credential in the platform's protected
     credential store rather than in a configuration file. On Windows, the credential
     is held by the supplicant and is not exposed by `netsh wlan show profiles` without
     the matching administrative rights; on macOS, the keychain holds it and
     `security find-generic-password -s <SSID>` requires the appropriate access to
     read. Both commands are read-only and require no administrative privilege to
     confirm that the credential is not exposed without one.
  2. Confirm that the device's disk is encrypted, so that the credential store cannot
     be read from a powered-off or stolen device.
  3. Confirm that the organisation's configuration management or backup process does
     not export the credential. A configuration export that contains the credential
     places it in the backup store and in every system that holds a copy of the
     export.
  4. Confirm that the device is protected by the endpoint controls that prevent
     credential extraction from memory, and that these controls are enabled.
  5. For the personal pre-shared key case, confirm the rotation interval is met and
     that the key is not present in any stored configuration or shared document.
- **Expected Result:** The wireless credential is held in protected storage, is not
  exported by configuration or backup, and the device is protected against credential
  extraction.
- **Evidence:** The credential storage configuration, the disk encryption state, the
  backup configuration and a sample export checked for the credential, and the endpoint
  protection state.
- **Remediation:** Move the credential into the platform's protected store, enable
  full-disk encryption on the devices that hold it, and exclude the credential from
  the configuration and backup export. Where a credential has already been exported,
  rotate it and remove it from the stored exports.
- **References:** NIST SP 800-153, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/153/final>; NIST SP 800-63B-4, Section 2 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-WIRELESS-009 Wireless Hardware and Firmware Are Current and Their Support Status Is Recorded

- **Requirement:** Every access point and wireless controller runs a firmware release
  that the vendor still supports, the image in use has the security fixes for the
  publicly disclosed vulnerabilities affecting it, and the environment records the
  vendor's end-of-support date for each device model.
- **Security Objective:** The wireless device is not exposed through a weakness the
  vendor has already fixed, and the organisation knows when a device must be
  replaced.
- **Risk:** Wireless devices are frequently the least updated systems in the estate,
  because an access point replacement requires a physical visit and the devices are
  out of sight. They parse untrusted frames from anyone in radio range, and a
  management-plane vulnerability in the device is reachable from the network the device
  bridges.
- **Applicability:** Applies to every access point and controller in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the firmware version of each device. On a Cisco Catalyst controller,
     `show wlan summary` and the access point's entry in `show ap summary` display
     the software version; read access in an operational role is sufficient.
  2. Confirm that the version is within the vendor's supported range and record the
     support status and the end-of-support date for the model.
  3. For devices exposed to any untrusted radio range, confirm the version includes
     the fix for publicly disclosed vulnerabilities affecting the features the device
     enables.
  4. Confirm the environment has a defined maintenance window in which access point
     firmware is updated, and that the update procedure preserves the configuration
     and the credential store.
- **Expected Result:** Every wireless device runs a supported firmware release with the
  relevant security fixes, and the support end dates are recorded.
- **Evidence:** The firmware version inventory with support status, the end-of-support
  register, and the upgrade schedule.
- **Remediation:** Schedule the firmware upgrade with the configuration and credential
  store retained and the rollback image available, and record the end-of-support date
  for each model so that a device approaching it is replaced deliberately rather than
  at the point of failure.
- **References:** NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management
  Planning — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-153, Section 6
  — <https://csrc.nist.gov/pubs/sp/800/153/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-WIRELESS-001 | The Wireless Network Offers Only WPA3 or WPA2-Enterprise With a Strong Cipher | Required | NOT-TESTED | | | | |
| NET-WIRELESS-002 | Wireless Authentication Is Per User or Per Device, and No Pre-Shared Key Is Shared Across the Estate | Required | NOT-TESTED | | | | |
| NET-WIRELESS-003 | The Management Frame Is Not Used to Carry User Traffic and Is Protected | Required | NOT-TESTED | | | | |
| NET-WIRELESS-004 | Guest Wireless Access Is Isolated From Internal Networks and Its Own Traffic | Required | NOT-TESTED | | | | |
| NET-WIRELESS-005 | Unauthorised and Rogue Access Points Are Detected and Treated as a Finding | Required | NOT-TESTED | | | | |
| NET-WIRELESS-006 | The Radio Coverage Is Limited and the Physical Environment Is Assessed | Recommended | NOT-TESTED | | | | |
| NET-WIRELESS-007 | The Wireless Segment Is Treated as an Untrusted Transport and Client Traffic Is Constrained | Required | NOT-TESTED | | | | |
| NET-WIRELESS-008 | The Credentials Used for Wireless Enterprise Authentication Are Protected on the Client | Recommended | NOT-TESTED | | | | |
| NET-WIRELESS-009 | Wireless Hardware and Firmware Are Current and Their Support Status Is Recorded | Required | NOT-TESTED | | | | |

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
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-153, _Guidelines for Securing Wireless Local Area Networks_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/153/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 8996, _Deprecating TLS 1.0 and TLS 1.1_ (2021) —
  <https://www.rfc-editor.org/info/rfc8996> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
