# 02 · Network Security

**Status:** In Progress

## Scope

This domain covers the controls that govern communication between systems: how traffic is
segmented, filtered, inspected, encrypted and monitored across the network, from the local
switch port to the internet edge.

It includes network architecture and exposure management (what is reachable from where), the
security configuration of infrastructure devices (firewalls, routers, switches, VPNs), name and
address services (DNS, DHCP), and the monitoring and intrusion-detection capability that
provides visibility into the traffic those controls admit.

It does **not** cover the hosts behind the network. Host firewall configuration, service
hardening and patch levels belong in
[03 · Server & OS Security](../03-server-os-security/index.md); the encryption of application
data in transit is specified in
[12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) and, for
TLS specifically, in [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Network Architecture Security | `NET-ARCH` | Planned |
| Network Segmentation and Isolation | `NET-SEG` | Planned |
| Firewall Security | `NET-FW` | Planned |
| Router Security | `NET-ROUTER` | Planned |
| Switch Security | `NET-SWITCH` | Planned |
| VPN Security | `NET-VPN` | Planned |
| Remote Access Security | `NET-REMOTE` | Planned |
| Wireless Network Security | `NET-WIRELESS` | Planned |
| DNS Security | `NET-DNS` | Planned |
| DHCP Security | `NET-DHCP` | Planned |
| Network Access Control (NAC) | `NET-NAC` | Planned |
| IDS/IPS Security | `NET-IDSIPS` | Planned |
| DDoS Protection | `NET-DDOS` | Planned |
| Network Traffic Monitoring | `NET-MON` | Planned |
| Network Protocol Security | `NET-PROTO` | Planned |
| TLS and Secure Communications | `NET-TLS` | Planned |
| Zero Trust Network Architecture | `NET-ZTNA` | Planned |
| Network Exposure Management | `NET-EXPOSE` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-207 | Aug 2020 | Zero Trust Architecture — the basis for the segmentation, policy enforcement point and per-request authorisation controls. |
| NIST SP 800-52 Rev. 2 | Aug 2019 | TLS implementation guidance for transport security. **Status: under review** at the verification date. |
| IETF RFC 9846 | Jul 2026 | TLS 1.3 — the current protocol specification; obsoletes RFC 8446. |
| IETF RFC 8996 | Mar 2021 | Deprecation of TLS 1.0 and TLS 1.1. |
| IETF RFC 9525 | Nov 2023 | Service identity in TLS — certificate name validation rules. |
| IETF RFC 4033 / RFC 4034 | 2005 | DNSSEC protocol and resource records. |
| IETF RFC 7208 | 2014 | DANE — DNSSEC-based authentication of named entities. |
| OWASP Cheat Sheet Series | — | Network, TLS, DNS, REST and GraphQL cheat sheets used as supporting guidance. |
| CIS Controls | v8.1 | Network infrastructure management, network service configuration management, network boundary protection safeguards. |

## Development Notes

- **Verification is mostly passive.** Firewall rule review, switch configuration review and
  DNS record inspection are read-only operations. Where a control can only be confirmed by
  generating traffic (for example, proving that segmentation actually blocks a path), the
  check is explicitly marked as active, requires authorisation, and names a safe alternative.
- **Device-specific guidance is separated.** Generic requirements are stated once. Cisco,
  Juniper, Fortinet, pfSense, Windows and Linux implementations belong in the
  [technology profiles](../profiles/index.md), not duplicated per checklist.
- **Zero Trust is treated as an architectural property.** The `NET-ZTNA` checklist verifies
  the tenets of NIST SP 800-207 — continuous verification, least privilege, per-session
  authorisation, and the elimination of implicit trust based on network location — rather than
  restating a specific vendor product.

## Related Domains

- [03 · Server & OS Security](../03-server-os-security/index.md) — host firewall and
  service hardening.
- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — TLS and
  API gateway controls at the application edge.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — network monitoring
  feeds the correlation and detection capability.
- [07 · Cloud Security](../07-cloud-security/index.md) — cloud network constructs (security
  groups, VPC peering, private endpoints) implement the same segmentation intent.
