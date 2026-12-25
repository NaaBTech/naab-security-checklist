# Enterprise Network — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to enterprise internal networks spanning campus, branch, data-center and WAN
interconnects — including routing and switching fabrics, perimeter and internal firewalls,
802.1X network access control, enterprise wireless, DNS/DHCP infrastructure, IDS/IPS sensors
and remote-access VPNs.

This profile does **not** cover:

- Vendor-specific switch CLI implementation for Catalyst IOS XE, which is covered in
  [Cisco Catalyst Switching](cisco-catalyst-switching.md).
- Public cloud virtual networking and transit gateways, covered in
  [Cloud Environment](cloud-environment.md).
- Server operating system hardening, covered in [Production Server](production-server.md),
  [Linux Production Server](linux-production-server.md) and
  [Windows Production Server](windows-production-server.md).
- Organisational governance, covered separately in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md), and physical security
  of IDF/MDF wiring closets, jacks and data centres, covered in
  [19 · Physical Security](../19-physical-security/index.md) (managed endpoint firewall and
  device posture integration controls are drawn from
  [17 · Endpoint Security](../17-endpoint-security/index.md)).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
coordinates network, identity, cryptographic, logging and containment controls across the
network estate.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 02 · Network Security | Authored | Architecture, segmentation, firewalls, NAC, wireless, DNS/DHCP, IDS/IPS, VPN and ZTNA. |
| 10 · Identity & Access Management | Authored | Phishing-resistant MFA for network administrators and VPN/NAC backends. |
| 12 · Cryptography & Secrets | Authored | Internal PKI root isolation and encrypted transport baselines. |
| 13 · Logging, Monitoring & SIEM | Authored | Cross-source network/identity correlation and threat-intel enrichment. |
| 15 · Incident Response | Authored | Pre-authorised segment quarantine, threat hunting and automated SOAR containment. |
| 16 · Email, DNS & Domain Security | Authored | Public authoritative DNS resilience, Protective DNS, public DNSSEC signing, and registrar locks. |
| 17 · Endpoint Security | Authored | Default-deny host firewall lateral isolation and MDM/EDR posture telemetry consumed by 802.1X/ZTNA policy engines. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Architecture exceptions and risk acceptances (`GRC-POL-005`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | Locked closets, cages, and physical port access controls (`PHY-SERVERROOM`, `PHY-ACS`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-ARCH-003`](../02-network-security/network-architecture.md) | 02 · `NET-ARCH` | Separate management plane from production traffic | Place switch, router, firewall and sensor management interfaces in a dedicated VRF or VLAN. |
| [`NET-SEG-001`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Define trust zones and permitted traffic flows | Map user, server, DMZ, OT/IoT and guest zones with explicit matrix rules before enforcing ACLs. |
| [`NET-SEG-003`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Separate production, non-production and guest networks | Prevent lateral routing between development, staging, corporate user and production zones. |
| [`NET-FW-001`](../02-network-security/firewall-security.md) | 02 · `NET-FW` | Deny traffic by default at firewalls | Enforce implicit deny-all rules at every perimeter and inter-zone firewall policy base. |
| [`NET-DEV-003`](../02-network-security/network-device-security.md) | 02 · `NET-DEV` | Restrict network device management to management network | Allow SSH, NETCONF and SNMPv3 polling solely from bastion or NMS hosts in the management zone. |
| [`NET-NAC-001`](../02-network-security/network-access-control.md) | 02 · `NET-NAC` | Define and enforce admission criteria for every device | Authenticate wired and wireless endpoints via 802.1X before assigning production VLANs. |
| [`NET-WIRELESS-001`](../02-network-security/wireless-network-security.md) | 02 · `NET-WIRELESS` | Offer only WPA3 or WPA2-Enterprise with strong ciphers | Disable legacy WEP, TKIP and shared enterprise PSKs across all corporate SSIDs. |
| [`NET-DNS-001`](../02-network-security/dns-security.md) | 02 · `NET-DNS` | Separate authoritative and recursive DNS roles | Disable open recursion on authoritative servers and restrict internal resolvers to internal clients. |
| [`NET-DHCP-003`](../02-network-security/dhcp-security.md) | 02 · `NET-DHCP` | Detect and reject rogue DHCP and Router Advertisements | Enable DHCP snooping and RA Guard on access switches so rogue hosts cannot hijack gateways. |
| [`NET-IDSIPS-002`](../02-network-security/ids-ips-security.md) | 02 · `NET-IDSIPS` | Place IDS/IPS sensors to observe intended traffic | Position sensors at north-south borders and critical east-west chokepoints with full visibility. |
| [`NET-VPN-001`](../02-network-security/vpn-security.md) | 02 · `NET-VPN` | Authenticate remote VPN users with MFA | Require multi-factor authentication on every client VPN connection before tunnel establishment. |
| [`NET-PROTO-006`](../02-network-security/secure-network-protocols.md) | 02 · `NET-PROTO` | Protect RADIUS/TACACS+ secrets and transport | Use RadSec (RADIUS over TLS) or IPsec-protected TACACS+ with unique per-device shared secrets. |
| [`IAM-MFA-002`](../10-identity-access-security/multi-factor-authentication.md) | 10 · `IAM-MFA` | Require FIDO2/WebAuthn MFA for high-risk access | Mandate phishing-resistant hardware MFA for firewall, core router, NAC and VPN administrators. |
| [`CRY-PKI-001`](../12-cryptography-secrets/public-key-infrastructure.md) | 12 · `CRY-PKI` | Isolate offline root Certificate Authority | Keep the enterprise root CA air-gapped while issuing device and 802.1X certs from intermediates. |
| [`LOG-CORRELATION-001`](../13-logging-monitoring/security-event-correlation.md) | 13 · `LOG-CORRELATION` | Correlate identity and network session events | Join DHCP, NAC/RADIUS, VPN and firewall logs in the SIEM to attribute traffic to identities. |
| [`EDM-DNS-001`](../16-email-dns-domain-security/dns-configuration-security.md) | 16 · `EDM-DNS` | Deploy authoritative DNS anycast and ASN diversity | Eliminate single-provider/subnet DNS outages across public nameservers. |
| [`EDM-DNSSEC-001`](../16-email-dns-domain-security/dnssec-security.md) | 16 · `EDM-DNSSEC` | Sign public zones with DNSSEC and match parent DS | Authenticate public organizational domains end-to-end from the root trust anchor. |
| [`EDM-HIJACK-001`](../16-email-dns-domain-security/domain-hijacking-protection.md) | 16 · `EDM-HIJACK` | Enforce EPP client and TLD server Registry Locks | Prevent unauthorized registrar transfers and NS/DS re-delegation on critical domains. |
| [`END-FIREWALL-002`](../17-endpoint-security/endpoint-firewall.md) | 17 · `END-FIREWALL` | Enforce default-deny inbound host firewall policy | Block peer-to-peer workstation SMB/RDP/WinRM lateral movement inside user VLANs. |
| [`END-COMPLIANCE-005`](../17-endpoint-security/device-compliance.md) | 17 · `END-COMPLIANCE` | Synchronize compliance signals with NAC and ZTNA | Quarantine endpoints dynamically via RADIUS CoA or ZTNA blocks when EDR/MDM risk rises. |
| [`IR-CONTAINMENT-001`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Maintain pre-authorised segment quarantine procedures | Pre-stage tested ACLs, BGP blackholes and NAC CoA disconnect playbooks for rapid isolation. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-ARCH-004`](../02-network-security/network-architecture.md) | 02 · `NET-ARCH` | Provide out-of-band management for critical devices | Maintain isolated console servers or cellular OOB links so containment ACLs never lock out admins. |
| [`NET-FW-011`](../02-network-security/firewall-security.md) | 02 · `NET-FW` | Preserve security posture across firewall failover | Verify HA peers replicate active ACLs, NAT state and inspection policies without fail-open gaps. |
| [`NET-DNS-004`](../02-network-security/dns-security.md) | 02 · `NET-DNS` | Enable DNSSEC validation on resolvers | Validate DNSSEC responses at enterprise recursive resolvers to mitigate cache poisoning. |
| [`NET-MON-006`](../02-network-security/network-traffic-monitoring.md) | 02 · `NET-MON` | Feed flow/packet telemetry into detection engineering | Use NetFlow/IPFIX baselines to detect beaconing, DNS tunnelling and lateral east-west scans. |
| [`NET-ZTNA-005`](../02-network-security/zero-trust-network-architecture.md) | 02 · `NET-ZTNA` | Continuously re-evaluate session context on change | Trigger RADIUS CoA or ZTNA session revocation when endpoint posture degrades mid-session. |
| [`NET-WIRELESS-006`](../02-network-security/wireless-network-security.md) | 02 · `NET-WIRELESS` | Limit radio coverage and assess physical boundary | Tune AP transmit power to curb signal bleed outside controlled corporate perimeter walls. |
| [`EDM-DNS-005`](../16-email-dns-domain-security/dns-configuration-security.md) | 16 · `EDM-DNS` | Enforce Protective DNS and block port-53 bypass | Filter corporate/VPN egress resolution for C2/DGA domains and deny direct external port 53. |
| [`LOG-MONITORING-005`](../13-logging-monitoring/security-monitoring.md) | 13 · `LOG-MONITORING` | Enrich telemetry ingestion with threat intelligence | Match firewall, DNS query and proxy logs against vetted IOC feeds in near real time. |
| [`IR-DETECTION-005`](../15-incident-response/incident-detection.md) | 15 · `IR-DETECTION` | Automate alert routing, enrichment and deduplication | Enrich network alerts with IPAM owner, switch port and MAC/802.1X identity before triage. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-VPN-007`](../02-network-security/vpn-security.md) | 02 · `NET-VPN` | Disable or explicitly justify VPN split tunnelling | Force enterprise client traffic through central inspection unless scoped and justified per group. |
| [`CRY-TLS-006`](../12-cryptography-secrets/tls-configuration.md) | 12 · `CRY-TLS` | Adopt Encrypted Client Hello and SNI protection | Plan edge proxy and resolver compatibility as ECH adoption reduces passive SNI visibility. |
| [`IR-DETECTION-006`](../15-incident-response/incident-detection.md) | 15 · `IR-DETECTION` | Perform threat intelligence matching and anomaly hunting | Hunt across historical NetFlow and DNS logs for low-and-slow C2 and living-off-the-edge traffic. |
| [`IR-CONTAINMENT-006`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Deploy SOAR containment playbooks with approval gates | Automate NAC quarantine or firewall block pushes with human-in-the-loop verification. |

## Implementation notes

### Separating the management plane and OOB recovery (`NET-ARCH-003`, `NET-DEV-003`, `NET-ARCH-004`)

In-band management paths collapse alongside production links during congestion, DDoS or
containment actions. Isolating management interfaces into a dedicated VRF/VLAN
(`NET-ARCH-003`) backed by an out-of-band console path (`NET-ARCH-004`) ensures network
engineers retain control even when `IR-CONTAINMENT-001` severs compromised user segments.

### Identity-driven admission and Zero Trust convergence (`NET-NAC-001`, `CRY-PKI-001`, `NET-ZTNA-005`)

Enterprise network admission should move away from static MAC allowlists toward
certificate-based 802.1X (`NET-NAC-001`) backed by an enterprise PKI (`CRY-PKI-001`) and
encrypted RadSec (`NET-PROTO-006`). Pairing NAC admission with continuous context checks
(`NET-ZTNA-005`) bridges perimeter switching and Zero Trust resource enforcement.

### DNS, DHCP and visibility as foundational controls (`NET-DNS-001`, `NET-DHCP-003`, `LOG-CORRELATION-001`)

Rogue DHCP (`NET-DHCP-003`) or unmonitored DNS egress allows attackers to bypass firewall
segmentation. Correlating DHCP lease assignments, RADIUS sessions and firewall logs
(`LOG-CORRELATION-001`) turns raw IP addresses into attributable user and device actions.

## Important dependencies

- **Depends on:** `CRY-PKI-001` — the enterprise PKI hierarchy must be operational before
  EAP-TLS 802.1X (`NET-NAC-001`), WPA3-Enterprise (`NET-WIRELESS-001`) and RadSec
  (`NET-PROTO-006`) can authenticate devices without shared passwords.
- **Depends on:** `NET-ARCH-003` — management-plane isolation must be architected before
  device management restrictions (`NET-DEV-003`) and out-of-band recovery
  (`NET-ARCH-004`) can operate reliably.
- **Apply in order:** `NET-ARCH-003` → `NET-SEG-001` → `NET-FW-001` → `NET-DEV-003` →
  `NET-DHCP-003` → `NET-NAC-001`. Network topology, zones and Layer 2/3 hygiene must be
  settled before enforcing 802.1X admission across edge ports.
- **Operational interplay:** `NET-IDSIPS-002` and `CRY-TLS-006` represent an architectural
  trade-off: wider Encrypted Client Hello adoption limits passive TLS SNI inspection on
  wire sensors, shifting visibility emphasis toward endpoint proxies, DNS resolver logs
  (`NET-DNS-004`) and NetFlow metadata (`NET-MON-006`).

## Control references

- [`NET-ARCH`](../02-network-security/network-architecture.md) — management plane
  isolation and out-of-band access.
- [`NET-SEG`](../02-network-security/network-segmentation.md) — trust zones and
  environment separation.
- [`NET-FW`](../02-network-security/firewall-security.md) — default-deny firewalls and
  failover parity.
- [`NET-DEV`](../02-network-security/network-device-security.md) — device management
  plane restrictions.
- [`NET-NAC`](../02-network-security/network-access-control.md) — 802.1X admission
  controls.
- [`NET-WIRELESS`](../02-network-security/wireless-network-security.md) — WPA3/WPA2
  enterprise wireless and RF boundary controls.
- [`NET-DNS`](../02-network-security/dns-security.md) — DNS role separation and DNSSEC
  validation.
- [`NET-DHCP`](../02-network-security/dhcp-security.md) — DHCP snooping and RA Guard.
- [`NET-IDSIPS`](../02-network-security/ids-ips-security.md) — sensor placement and
  visibility.
- [`NET-MON`](../02-network-security/network-traffic-monitoring.md) — flow and packet
  detection pipelines.
- [`NET-VPN`](../02-network-security/vpn-security.md) — MFA enforcement and split-tunnel
  governance.
- [`NET-PROTO`](../02-network-security/secure-network-protocols.md) — RadSec, TACACS+
  and management protocol security.
- [`NET-ZTNA`](../02-network-security/zero-trust-network-architecture.md) — continuous
  session context evaluation.
- [`IAM-MFA`](../10-identity-access-security/multi-factor-authentication.md) —
  phishing-resistant FIDO2/WebAuthn MFA.
- [`CRY-PKI`](../12-cryptography-secrets/public-key-infrastructure.md) — offline root CA
  and enterprise PKI.
- [`CRY-TLS`](../12-cryptography-secrets/tls-configuration.md) — Encrypted Client Hello
  and SNI privacy.
- [`LOG-CORRELATION`](../13-logging-monitoring/security-event-correlation.md) — network
  and identity log correlation.
- [`LOG-MONITORING`](../13-logging-monitoring/security-monitoring.md) — threat-intel
  feed enrichment.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) — segment
  quarantine and SOAR playbooks.
- [`IR-DETECTION`](../15-incident-response/incident-detection.md) — alert enrichment and
  threat hunting.
- [`EDM-DNS`](../16-email-dns-domain-security/dns-configuration-security.md) — authoritative DNS
  anycast diversity and Protective DNS filtering.
- [`EDM-DNSSEC`](../16-email-dns-domain-security/dnssec-security.md) — authoritative DNSSEC
  signing and delegation verification.
- [`EDM-HIJACK`](../16-email-dns-domain-security/domain-hijacking-protection.md) — EPP
  Registry Locks preventing NS/DS hijacking.
- [`END-FIREWALL`](../17-endpoint-security/endpoint-firewall.md) — default-deny inbound
  host firewall isolation on user subnets.
- [`END-COMPLIANCE`](../17-endpoint-security/device-compliance.md) — MDM/EDR posture
  synchronization with 802.1X NAC and ZTNA engines.

## Sources

- NIST SP 800-207, Zero Trust Architecture —
  <https://csrc.nist.gov/pubs/sp/800/207/final>
- NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>
- NIST SP 800-81-2, Secure Domain Name System (DNS) Deployment Guide —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final>
- NIST SP 800-153, Guidelines for Securing Wireless Local Area Networks —
  <https://csrc.nist.gov/pubs/sp/800/153/final>
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and
  Organizations —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- IEEE Std 802.1X-2020, Port-Based Network Access Control —
  <https://standards.ieee.org/ieee/802.1X/6044/>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
