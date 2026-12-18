# Public and Authoritative DNS Security Checklist

## Metadata

- **Checklist ID:** EDM-DNS
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Authoritative public DNS zones, managed cloud DNS providers,
  external nameservers, and Protective DNS (PDNS) architectures
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Public authoritative DNS translates every customer-facing domain, TLS endpoint, and email MX
target across the internet. Single-provider outages, Response Rate Limiting omissions on self-
managed nameservers, stale parent glue mismatches, leaked internal RFC 1918 addresses via split-
horizon misconfigurations, plaintext recursive resolution paths, or bypassed Protective DNS
controls undermine service availability, confidentiality, and Zero Trust enforcement.

This checklist specifies verifiable requirements for authoritative DNS architectural redundancy,
public-zone dangling record prevention, authoritative amplification resistance, encrypted recursive
transport (`DoT`/`DoH`/`DoQ`) with QNAME minimization (`RFC 9156`), Protective DNS (PDNS)
integration, and glue/split-horizon hygiene aligned with NIST SP 800-81 Rev. 3 (March 2026).

## 2. Scope

**In scope**

- Authoritative DNS provider redundancy, diversity, and anycast resilience (`EDM-DNS-001`)
- Public authoritative zone hygiene and ephemeral cloud endpoint cleanup (`EDM-DNS-002`)
- Authoritative query minimization, `ANY`/Chaos mitigation, and RRL (`EDM-DNS-003`)
- Encrypted resolver transport (`DoT`/`DoH`/`DoQ`) and QNAME minimization (`EDM-DNS-004`)
- Protective DNS (PDNS) filtering and Zero Trust resolution enforcement (`EDM-DNS-005`)
- Parent glue consistency and external split-horizon leakage prevention (`EDM-DNS-006`)

**Out of scope**

- Internal resolver vs. authoritative process separation, TSIG/AXFR ACLs, and resolver query
  logging — see [DNS Security](../02-network-security/dns-security.md) (`NET-DNS`)
- Authoritative DNSSEC signing, algorithm selection, and rollover — see
  [DNSSEC Security](dnssec-security.md) (`EDM-DNSSEC`)
- Registrar transfer locks and subdomain takeover incident response — see
  [Domain Hijacking Protection](domain-hijacking-protection.md) (`EDM-HIJACK`)

## 3. Applicability

- Controls `EDM-DNS-001`, `EDM-DNS-002`, and `EDM-DNS-006` bind to every authoritative public DNS
  zone controlled by the organization (managed cloud DNS or self-hosted nameservers).
- Control `EDM-DNS-003` binds directly to self-managed authoritative DNS daemons (BIND, PowerDNS,
  Knot, NSD).
- Controls `EDM-DNS-004` and `EDM-DNS-005` bind to enterprise recursive DNS egress paths, cloud
  VPC resolvers, and remote/endpoint ZTNA resolution architectures (`NIST SP 800-81r3`).

## 4. Prerequisites

- **Access required:** Read-only access to public DNS zone manifests/IaC repos, managed DNS
  provider dashboards, self-hosted `named.conf`/nameserver configs, Protective DNS policies, and
  egress firewall port-53 rules.
- **Permissions:** Security auditor read access across DNS management planes and network firewall
  egress rules.
- **Preparation:** Inventory all authoritative public zones, registrar NS delegations, and cloud
  DNS providers in use.
- **Authorisation:** Passive DNS queries (`dig`, external resolver queries) and zone export audits
  require written system owner authorisation; do not perform high-rate flood tests against live
  nameservers outside approved maintenance windows.

### Verification safety

- Public `NS`, `SOA`, `TXT`, and glue queries (`dig`) and reviewing zone manifests are passive and
  safe in production.
- Testing Response Rate Limiting thresholds actively must use controlled staging zones or
  explicitly throttled test targets approved by network operations.

## 5. Security Checklist

### EDM-DNS-001 Authoritative DNS Provider Redundancy, Diversity & Anycast Resilience

- **Requirement:** Public authoritative DNS zones must deploy resilient multi-network nameserver
  redundancy across diverse anycast edge networks, autonomous systems (ASNs), or dual independent
  DNS providers (`NIST SP 800-81r3`), maintaining synchronized zone serial numbers and automated
  DNSSEC synchronization when primary-secondary or multi-provider architectures are active.
- **Security Objective:** Eliminate single-provider control-plane or BGP outages taking down web,
  API, email (`MX`), and authentication resolution simultaneously.
- **Risk:** Hosting all authoritative `NS` records on a single subnet, single ASN, or single-region
  provider allows a localized DDoS or provider outage to render all organizational domains
  unresolvable worldwide.
- **Applicability:** All production public authoritative DNS zones.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Query `dig NS <domain>` and check BGP ASN/network diversity across every authoritative NS
     target confirming geographic anycast distribution or dual-provider secondary architecture.
  2. Query `SOA` serial numbers across every listed authoritative NS (`dig @<ns> <domain> SOA`)
     confirming identical synchronized serial numbers and healthy zone transfer/pipeline cadence.
- **Expected Result:** Authoritative nameservers span diverse anycast PoPs or independent ASNs, and
  every listed nameserver serves identical current `SOA` serials.
- **Evidence:** Authoritative `NS` ASN/topology summary and `SOA` consistency output across all NS.
- **Remediation:** Migrate single-instance authoritative DNS to multi-POP anycast DNS or add an
  authenticated TSIG secondary provider synchronized with DNS IaC.
- **References:** NIST SP 800-81 Rev. 3, *Secure Domain Name System (DNS) Deployment Guide*
  (2026) — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; IETF RFC 9499, *DNS Terminology* —
  <https://www.rfc-editor.org/info/rfc9499>

### EDM-DNS-002 Public Authoritative Zone Hygiene & Dangling Record Elimination

- **Requirement:** Public authoritative zones must undergo automated reconciliation at least weekly
  against live cloud/CDN/PaaS asset inventories (supplementing internal reviews in `NET-DNS-009`)
  to identify and purge stale `A`/`AAAA` records pointing to released ephemeral cloud IPs and stale
  `CNAME`/`ALIAS`/`NS` targets pointing to unprovisioned external services before reallocation.
- **Security Objective:** Eliminate external DNS exposure from stale records pointing to cloud
  resources no longer controlled by the organization.
- **Risk:** Releasing a cloud load balancer IP or PaaS tenant while leaving its public DNS `A` or
  `CNAME` record live hands immediate traffic interception and TLS certificate issuance to whoever
  claims that target (`EDM-HIJACK-003`).
- **Applicability:** All public authoritative DNS zones.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export public zone manifests across all providers and execute automated checks verifying all
     `A`/`AAAA` endpoints still belong to owned IP allocations and all `CNAME` targets resolve to
     actively claimed resources (`EDM-HIJACK-003`).
  2. Verify automated CI/CD or deprovisioning hooks delete DNS records in tandem with cloud resource
     teardown.
- **Expected Result:** Zero orphaned public `A`, `AAAA`, `CNAME`, or delegated `NS` targets point to
  unowned cloud IPs or unclaimed PaaS endpoints.
- **Evidence:** Automated zone-vs-inventory reconciliation report and IaC teardown workflow checks.
- **Remediation:** Remove unowned/orphaned public records immediately and tie DNS record removal
  into Terraform/cloud deprovisioning workflows.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; OWASP
  Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>

### EDM-DNS-003 Authoritative Query Minimization, ANY / Chaos Mitigation & Response Rate Limiting

- **Requirement:** Self-managed authoritative DNS servers must enable Response Rate Limiting (`RRL`)
  to throttle spoofed UDP amplification floods, return minimal responses or `RFC 8482` HINFO/subset
  answers for `ANY` queries rather than full-zone amplification payloads, disable `version.bind` /
  `hostname.bind` Chaos TXT disclosure, and enforce strict `minimal-responses` behavior.
- **Security Objective:** Prevent organizational authoritative nameservers from being weaponized as
  amplification reflectors and hide server software version fingerprints.
- **Risk:** Unrestricted UDP `ANY` and unthrottled NXDOMAIN/referral responses enable attackers to
  saturate external targets using corporate nameservers as 50x–100x DNS DDoS amplifiers.
- **Applicability:** All self-hosted authoritative DNS servers (managed cloud providers enforce
  provider-level RRL natively).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect self-hosted nameserver configs (`rate-limit { responses-per-second ... }`, `version none`,
     `minimal-responses yes`) verifying RRL and Chaos suppression are enabled.
  2. Run `dig @<auth-ns> CH TXT version.bind` and `dig @<auth-ns> <domain> ANY` confirming zero
     daemon software versions disclose and `ANY` queries return minimal `RFC 8482` or refused
     answers.
- **Expected Result:** Self-hosted nameservers conceal version strings, constrain `ANY` amplification,
  and enforce active Response Rate Limiting thresholds.
- **Evidence:** Nameserver config excerpts alongside `version.bind` and `ANY` query outputs.
- **Remediation:** Enable RRL policies, set `version none` (or equivalent), configure `minimal-
  responses` / `RFC 8482` handling on self-hosted authoritative servers, and verify telemetry.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; IETF
  RFC 9499 — <https://www.rfc-editor.org/info/rfc9499>

### EDM-DNS-004 Encrypted Recursive Transport (DoT / DoH / DoQ) & QNAME Minimization

- **Requirement:** Enterprise recursive resolvers and cloud-forwarding resolvers SHOULD deploy QNAME
  minimization (`RFC 9156`) when querying upstream authoritative servers to limit data leakage across
  delegation hops, and SHOULD provide authenticated encrypted client-to-resolver transport (`DoT`
  `RFC 7858`, `DoH` `RFC 8484`, or `DoQ` `RFC 9250`) while preventing unmanaged third-party browser/OS
  DoH bypass around corporate Protective DNS (`EDM-DNS-005`).
- **Security Objective:** Protect DNS query privacy across untrusted transit networks without losing
  enterprise security visibility or PDNS policy control.
- **Risk:** Plaintext stub/upstream DNS exposes every queried internal service and user browsing target
  on public paths, whereas unmanaged consumer DoH/DoQ inside browsers silently bypasses enterprise
  C2 filtering.
- **Applicability:** Enterprise recursive resolvers, SASE/ZTNA gateways, and managed endpoints.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Check resolver config (`qname-minimisation strict` / `enabled`) and test against a QNAME-
     minimization verifier confirming only minimum referral labels travel to root/TLD servers.
  2. Verify corporate DoT (`853/tcp`), DoH (`443/tcp`), or DoQ (`853/udp` per `RFC 9250`)
     certificate/TLS posture (`EDM-SMTP` / `CRY-TLS`) and confirm endpoint policies prohibit bypass
     to unauthorized public DoH endpoints.
- **Expected Result:** Recursive resolvers enforce QNAME minimization, offer authenticated encrypted
  transport where deployed, and prevent unmanaged external DoH/DoQ bypass.
- **Evidence:** Resolver config excerpts (`qname-minimisation`, DoT/DoH/DoQ listeners) and QNAME
  minimization test output.
- **Remediation:** Enable QNAME minimization (`RFC 9156`) on resolvers, provision corporate DoT/DoH/
  DoQ endpoints, and restrict unmanaged browser DoH fallbacks via MDM/firewall policy.
- **References:** IETF RFC 9156, *DNS Query Name Minimisation to Improve Privacy* —
  <https://www.rfc-editor.org/info/rfc9156>; IETF RFC 7858 —
  <https://www.rfc-editor.org/info/rfc7858>; IETF RFC 8484 —
  <https://www.rfc-editor.org/info/rfc8484>; IETF RFC 9250 —
  <https://www.rfc-editor.org/info/rfc9250>

### EDM-DNS-005 Protective DNS (PDNS) Filtering & Zero Trust Resolution Enforcement

- **Requirement:** Corporate networks, remote VPN/ZTNA users, and workload VPCs should enforce
  Protective DNS (`PDNS`) resolving through threat-intelligence-backed resolvers blocking known malware
  command-and-control (C2), Domain Generation Algorithms (DGAs), phishing domains, and high-risk
  newly observed domains (`NIST SP 800-81r3`), paired with egress firewall rules blocking direct
  unauthorized UDP/TCP port 53 traffic bypassing designated PDNS resolvers.
- **Security Objective:** Disrupt malware staging, phishing click-throughs, and DNS tunneling at
  name resolution time while supplying resolution signals to Zero Trust policy evaluation.
- **Risk:** Permitting workloads or endpoints to talk directly to external `53/udp` resolvers lets
  compromised hosts exfiltrate data via DNS tunnels and resolve blocked C2 domains effortlessly.
- **Applicability:** Enterprise campus, cloud VPC/VNet egress, and ZTNA-connected endpoints.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm all enterprise DHCP/VPC/ZTNA DNS settings route solely through approved PDNS services
     enforcing malware/C2/phishing block policies (`NET-DNS-002`) and exporting block alerts to SIEM.
  2. Inspect egress firewall rules confirming unauthorized direct outbound UDP/TCP port 53 (and known
     public DoT `853`) to unapproved external resolvers is blocked by default (`NET-DNS-003`).
- **Expected Result:** Egress resolution flows strictly through PDNS resolvers blocking malicious/DGA
  categories with SIEM logging and perimeter port-53 bypass blocking active.
- **Evidence:** PDNS block policy configs, egress firewall port-53 rules, and SIEM test block log.
- **Remediation:** Route all subnet/VPC/ZTNA clients through managed PDNS, enable C2/DGA/phishing
  feeds, and deny unauthorized outbound port 53/853 at egress firewalls.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; NIST
  SP 800-207, *Zero Trust Architecture* — <https://csrc.nist.gov/pubs/sp/800/207/final>

### EDM-DNS-006 Glue Record Consistency & External Split-Horizon Leakage Prevention

- **Requirement:** Parent-zone registrar glue records (`A`/`AAAA` for in-bailiwick nameservers) MUST
  match the authoritative child-zone apex `NS` and address records identically to prevent lame
  delegations and silent resolution hijacking, and external public DNS zones MUST NOT disclose
  private RFC 1918/RFC 6598/RFC 4193 internal addresses, internal AD hosts, or private service SRVs.
- **Security Objective:** Eliminate resolution inconsistencies caused by stale parent glue and prevent
  public zone leakage of internal enterprise network topology.
- **Risk:** Stale parent glue pointing to decommissioned or re-allocated third-party IPs allows an
  attacker who claims the orphaned IP to become authoritative for the domain; leaked internal host
  records aid targeted reconnaissance.
- **Applicability:** All public authoritative DNS zones and in-bailiwick nameserver delegations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Compare parent TLD referral glue records (`dig @<tld-ns> <domain> NS`) against child-zone
     authoritative `NS` and `A`/`AAAA` answers confirming 100% IP/hostname parity.
  2. Scan every public authoritative zone for private/internal IP ranges (`10.0.0.0/8`, `172.16/12`,
     `192.168/16`, `100.64/10`, `fc00::/7`) or internal `.local`/`.corp` targets (`NET-DNS-009`).
- **Expected Result:** Parent glue matches child NS/IP records strictly with zero lame delegations,
  and external zones disclose zero private RFC 1918/6598/ULA addresses.
- **Evidence:** Parent-vs-child referral comparison output and public-zone private-IP scan report.
- **Remediation:** Synchronize registrar glue entries with current authoritative nameserver IPs and
  purge or segregate leaked internal hostnames into internal-only split-horizon views.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; IETF
  RFC 9499 — <https://www.rfc-editor.org/info/rfc9499>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-DNS-001 | Authoritative DNS Provider Redundancy, Diversity & Anycast Resilience | Required | `NOT-TESTED` | | | | |
| EDM-DNS-002 | Public Authoritative Zone Hygiene & Dangling Record Elimination | Required | `NOT-TESTED` | | | | |
| EDM-DNS-003 | Authoritative Query Minimization, ANY / Chaos Mitigation & Response Rate Limiting | Required | `NOT-TESTED` | | | | |
| EDM-DNS-004 | Encrypted Recursive Transport (DoT / DoH / DoQ) & QNAME Minimization | Recommended | `NOT-TESTED` | | | | |
| EDM-DNS-005 | Protective DNS (PDNS) Filtering & Zero Trust Resolution Enforcement | Recommended | `NOT-TESTED` | | | | |
| EDM-DNS-006 | Glue Record Consistency & External Split-Horizon Leakage Prevention | Required | `NOT-TESTED` | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the public authoritative zones,
DNS providers, nameservers, and PDNS egress controls actually in scope, and those excluded.

## 7. References

- NIST SP 800-81 Rev. 3, *Secure Domain Name System (DNS) Deployment Guide* (2026) —
  <https://csrc.nist.gov/pubs/sp/800/81/r3/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 9499, *DNS Terminology* (2024) —
  <https://www.rfc-editor.org/info/rfc9499> — IETF-TRUST-LEGAL
- IETF RFC 9156, *DNS Query Name Minimisation to Improve Privacy* (2021) —
  <https://www.rfc-editor.org/info/rfc9156> — IETF-TRUST-LEGAL
- IETF RFC 7858, *Specification for DNS over TLS (DoT)* (2016) —
  <https://www.rfc-editor.org/info/rfc7858> — IETF-TRUST-LEGAL
- IETF RFC 8484, *DNS Queries over HTTPS (DoH)* (2018) —
  <https://www.rfc-editor.org/info/rfc8484> — IETF-TRUST-LEGAL
- IETF RFC 9250, *DNS over Dedicated QUIC Connections (DoQ)* (2022) —
  <https://www.rfc-editor.org/info/rfc9250> — IETF-TRUST-LEGAL
- NIST SP 800-207, *Zero Trust Architecture* (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Cheat Sheet Series —
  <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
