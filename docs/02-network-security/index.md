---
title: 02 Network Security
---

# 02 · Network Security

**Status:** Draft

## Scope

This domain covers the controls that govern communication between systems: how traffic is
segmented, filtered, inspected, encrypted and monitored across the network, from the local
switch port to the internet edge.

It includes network architecture and exposure management (what is reachable from where), the
security configuration of infrastructure devices (firewalls, routers, switches, VPNs), name and
address services (DNS, DHCP), the configuration of the management and support protocols those
devices and services depend on, and the monitoring and intrusion-detection capability that
provides visibility into the traffic those controls admit.

It does **not** cover the hosts behind the network. Host firewall configuration, service
hardening and patch levels belong in
[03 · Server & OS Security](../03-server-os-security/index.md); the encryption of application
data in transit is specified in [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md),
and the transport configuration of application endpoints is specified here, in
[TLS Configuration](tls-configuration.md).

## Planned Checklists

Seventeen checklists cover this domain. The table below is the domain's checklist
register: it lists every checklist planned for this domain together with its current
status, and each entry links to the document. Every published control carries all eleven
required fields, and every control identifier is registered in the append-only
[control registry](../references/control-registry.csv).

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|
| Network Architecture Security | `NET-ARCH` | Draft | Authoring Complete | 9 | [network-architecture.md](network-architecture.md) |
| Network Segmentation and Isolation | `NET-SEG` | Draft | Authoring Complete | 9 | [network-segmentation.md](network-segmentation.md) |
| Firewall Security | `NET-FW` | Draft | Authoring Complete | 12 | [firewall-security.md](firewall-security.md) |
| Router and Switch Security | `NET-DEV` | Draft | Authoring Complete | 20 | [network-device-security.md](network-device-security.md) |
| VPN Security | `NET-VPN` | Draft | Authoring Complete | 10 | [vpn-security.md](vpn-security.md) |
| Remote Access Security | `NET-REMOTE` | Draft | Authoring Complete | 8 | [remote-access-security.md](remote-access-security.md) |
| Wireless Network Security | `NET-WIRELESS` | Draft | Authoring Complete | 9 | [wireless-network-security.md](wireless-network-security.md) |
| DNS Security | `NET-DNS` | Draft | Authoring Complete | 9 | [dns-security.md](dns-security.md) |
| DHCP Security | `NET-DHCP` | Draft | Authoring Complete | 8 | [dhcp-security.md](dhcp-security.md) |
| Network Access Control | `NET-NAC` | Draft | Authoring Complete | 8 | [network-access-control.md](network-access-control.md) |
| IDS/IPS Security | `NET-IDSIPS` | Draft | Authoring Complete | 9 | [ids-ips-security.md](ids-ips-security.md) |
| DDoS Protection | `NET-DDOS` | Draft | Authoring Complete | 8 | [ddos-protection.md](ddos-protection.md) |
| Network Traffic Monitoring | `NET-MON` | Draft | Authoring Complete | 9 | [network-traffic-monitoring.md](network-traffic-monitoring.md) |
| Secure Network Protocols | `NET-PROTO` | Draft | Authoring Complete | 10 | [secure-network-protocols.md](secure-network-protocols.md) |
| TLS Configuration | `NET-TLS` | Draft | Authoring Complete | 9 | [tls-configuration.md](tls-configuration.md) |
| Zero Trust Network Architecture | `NET-ZTNA` | Draft | Authoring Complete | 8 | [zero-trust-network-architecture.md](zero-trust-network-architecture.md) |
| Network Exposure Management | `NET-EXPOSE` | Draft | Authoring Complete | 8 | [network-exposure-management.md](network-exposure-management.md) |
| **Total** | | | | **163** | |

### Status meaning

| Field | Value | Meaning |
|---|---|---|
| `Status` | `Draft` | The document is not released. |
| `Review State` | `Authoring Complete` | The content is complete and passes every automated gate; it awaits independent technical review. |
| `Review State` | `Technical Review` | The document is with a reviewer; findings may be open. |
| `Review State` | `Published` | The independent technical review is complete, its findings are closed, and the document is released. |

The checklists in this domain are at `Draft` / `Authoring Complete`. They are complete
in structure — all eleven fields on every control, an exact verification procedure for
each, and an authoritative reference for each — and they pass every automated gate.
They are not yet at `Published`, because publication requires the independent technical
review described in [contributing-checklist.md](../00-overview/contributing-checklist.md),
and that review has not happened yet. Passing the automated validation does not promote
a checklist.

The 163 controls of this domain are registered in the
[control registry](../references/control-registry.csv) with the state `Draft`, which
records that the control is written but has not been independently reviewed. No identifier
currently remains `Reserved` anywhere in the repository (the advance allocation
`IAM-MFA-001` was promoted when Domain 10 was authored), and none has been reused.

### Amendment to the planned topic list

The Phase 1 plan listed **Router Security** (`NET-ROUTER`) and **Switch Security**
(`NET-SWITCH`) as separate checklists. They are published here as a single checklist,
**Router and Switch Security** (`NET-DEV`), which matches the Phase 2 scope statement
that names "Router and Switch Security" as one topic. The two planned identifiers are
therefore not used; no identifier has been reused, and none has been retired, because
neither was ever published.

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 17 security documents · 163 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 130 · `Recommended`: 32 · `Advanced`: 1 |
| **Verification types** | `Automated`: 7 · `Hybrid`: 7 · `Manual`: 149 |
| **Related environment profiles** | [`enterprise-network.md`](../profiles/enterprise-network.md), [`cisco-catalyst-switching.md`](../profiles/cisco-catalyst-switching.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv), [`owasp-asvs.csv`](../mappings/owasp-asvs.csv), [`owasp-top10.csv`](../mappings/owasp-top10.csv), [`owasp-wstg.csv`](../mappings/owasp-wstg.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-41 Rev. 1 | Sep 2009 | Firewall policy, rule bases, default posture and recovery — the basis of the firewall, segmentation and device checklists. |
| NIST SP 800-207 | Aug 2020 | Zero Trust Architecture — the basis for the segmentation, policy enforcement point and per-request authorisation controls. |
| NIST SP 800-52 Rev. 2 | Aug 2019 | TLS implementation guidance for transport security. **Status: under review** at the verification date. |
| NIST SP 800-81-2 | Sep 2021 | Secure DNS deployment guide — the basis of the DNS checklist. |
| NIST SP 800-119 | Sep 2011 | Secure IPv6 deployment — dual-stack segmentation, filtering and autoconfiguration. |
| NIST SP 800-153 | Sep 2012 | Wireless LAN security — authentication models, rogue access points and the management frame. |
| NIST SP 800-115 | Oct 2008 | Security testing and assessment methodology — the basis of the active verification procedures. |
| NIST SP 800-92 | Sep 2006 | Log management — the basis of the logging, forwarding and retention controls. |
| IETF RFC 9846 | Jul 2026 | TLS 1.3 — the current protocol specification; obsoletes RFC 8446. |
| IETF RFC 8996 | Mar 2021 | Deprecation of TLS 1.0 and TLS 1.1. |
| IETF RFC 9525 | Nov 2023 | Service identity in TLS — certificate name validation rules. |
| IETF RFC 4033 / RFC 4034 / RFC 4035 | 2005 | DNSSEC protocol and resource records. |
| IETF RFC 7671 | Sep 2015 | DANE — DNS-based authentication of named entities. |
| IETF RFC 4253 / RFC 8332 | 2006 / 2018 | SSH transport layer and the `rsa-sha2` algorithm family. |
| IETF RFC 3414 / RFC 7860 | 2002 / 2015 | SNMPv3 user-based security model and its current authentication protocols. |
| IETF RFC 3415 | Dec 2002 | SNMPv3 view-based access control. |
| IETF RFC 4301 / RFC 4303 | Dec 2005 | IPsec architecture and the Encapsulating Security Payload, including anti-replay. |
| IETF RFC 5905 / RFC 8915 | 2010 / 2020 | NTP version 4 and authenticated time synchronisation. |
| IETF RFC 8907 | Aug 2020 | TACACS+ — centralised authentication and authorisation for network access. |
| IETF RFC 6614 | May 2012 | RADIUS over TLS. |
| IETF RFC 4120 | Jul 2006 | Kerberos version 5. |
| IETF RFC 5424 / RFC 5425 | Mar 2009 | Syslog protocol and its TLS transport mapping. |
| IETF RFC 4732 | Jan 2007 | Internet denial-of-service considerations. |
| IETF RFC 4890 | Apr 2007 | Filtering of ICMPv6 messages in firewalls. |
| IETF RFC 6980 | Jul 2013 | IPv6 fragmentation and neighbour discovery. |
| IETF RFC 2131 / RFC 8415 | 1997 / 2018 | DHCP version 4 and DHCPv6. |
| IETF RFC 2328 / RFC 5709 | 1998 / 2009 | OSPFv2 and its HMAC-SHA authentication. |
| IETF RFC 7454 / RFC 2385 | 2015 / 1998 | BGP operations and security, and TCP MD5 session authentication. |
| OWASP Cheat Sheet Series | — | Network, TLS, DNS, REST and GraphQL cheat sheets used as supporting guidance. |
| CIS Controls | v8.1 | Network infrastructure management, network service configuration management, network boundary protection safeguards. |

Every source cited by a control in this domain is recorded in the
[source registry](../references/source-registry.csv) with its version, publication date,
canonical URL, licence and verification date.

## Development Notes

- **Verification is mostly passive.** Firewall rule review, switch configuration review and
  DNS record inspection are read-only operations. Where a control can only be confirmed by
  generating traffic (for example, proving that segmentation actually blocks a path), the
  check is explicitly marked as active, requires written authorisation, and names a safe
  alternative.
- **Device-specific guidance is separated.** Generic requirements are stated once. Cisco,
  Juniper, Fortinet, pfSense, Windows and Linux implementations belong in the
  [technology profiles](../profiles/index.md), not duplicated per checklist.
- **Zero Trust is treated as an architectural property.** The `NET-ZTNA` checklist verifies
  the tenets of NIST SP 800-207 — continuous verification, least privilege, per-session
  authorisation, and the elimination of implicit trust based on network location — rather than
  restating a specific vendor product.
- **The external exposure is managed as a subject in its own right.** The `NET-EXPOSE`
  checklist treats the organisation's internet-facing surface as an inventory that must be
  reconciled against observed reality, not as a by-product of the firewall configuration.
- **Controls are counted by requirement, not by target.** The number of controls in each
  checklist is determined by the security requirements of the subject; no checklist was
  shortened to reach a target, and none was padded to reach one.

## Related Domains

- [03 · Server & OS Security](../03-server-os-security/index.md) — host firewall and
  service hardening.
- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — TLS and
  API gateway controls at the application edge.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — network monitoring
  feeds the correlation and detection capability.
- [07 · Cloud Security](../07-cloud-security/index.md) — cloud network constructs (security
  groups, VPC peering, private endpoints) implement the same segmentation intent.
- [10 · Identity & Access Management](../10-identity-access-security/index.md) — the
  identity lifecycle that the authentication and authorisation controls depend on.
