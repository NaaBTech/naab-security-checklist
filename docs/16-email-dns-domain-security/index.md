---
title: 16 Email, DNS and Domain Security
---

# 16 · Email, DNS & Domain Security

**Status:** Draft

## Scope

This domain covers the security of internet-facing naming, registrar custody, public PKI issuance
visibility, and mail infrastructure across a shared trust path: DNS resolves names, Certificate
Transparency records issued WebPKI certificates, registrars anchor domain authority, and mail
authentication determines which senders are authorized. All 13 checklists are authored at
`Draft / Authoring Complete` pending independent technical review.

Specifically, Domain 16 covers:

- Mail server plane isolation, encrypted submission (`RFC 8314`), and audit logging (`EDM-SERVER`)
- SPF record validity, lookup limits, fail enforcement, and parked-domain defense (`EDM-SPF`)
- DKIM cryptography (`RFC 8301`, `RFC 8463`), oversigning, selector custody, and rotation (`EDM-DKIM`)
- DMARCbis (`RFC 9989`/`9990`/`9991`) policy enforcement, `sp=`/`np=`, and reporting (`EDM-DMARC`)
- Inter-MTA SMTP relay denial, `STARTTLS`, `MTA-STS`, `TLSRPT`, and `DANE` (`EDM-SMTP`)
- Secure Email Gateway filtering, attachment/URL sandboxing, `ARC`, and fail-closed health (`EDM-GATEWAY`)
- Unified sender inventory, cross-protocol alignment, `ARC`, `Authentication-Results`, and `BIMI` (`EDM-AUTH`)
- Executive/VIP impersonation, IDN homographs, cousin monitoring, clawback, and S/MIME (`EDM-PHISHING`)
- Authoritative public DNS anycast, RRL, QNAME minimization, DoT/DoH/DoQ, and PDNS (`EDM-DNS`)
- Public DNSSEC zone signing, modern algorithms (`RFC 9905`), rollovers, and `RFC 9276` `NSEC3` (`EDM-DNSSEC`)
- Domain portfolio governance, registrar FIDO2 MFA, out-of-band recovery, and retirement (`EDM-DOMAIN`)
- EPP Registry Locks, `AuthInfo` custody, subdomain takeover defense, and DNS IaC control (`EDM-HIJACK`)
- Certificate Transparency (`RFC 9162`) precertificate monitoring, SCTs, and mis-issuance IR (`EDM-CT`)

It does **not** cover phishing awareness training (`01`), base TLS cipher suites (`12`), or
internal enterprise resolver isolation and DHCP DNSSEC options (`NET-DNS` in Domain `02`).

## Planned Checklists

| ID | Topic | Status | Review State | Controls | Checklist |
|---|---|---|---|---:|---|
| `EDM-SERVER` | Email Server Security | Draft | Authoring Complete | 6 | [View](email-server-security.md) |
| `EDM-SPF` | SPF Security | Draft | Authoring Complete | 6 | [View](spf-security.md) |
| `EDM-DKIM` | DKIM Security | Draft | Authoring Complete | 6 | [View](dkim-security.md) |
| `EDM-DMARC` | DMARC Security | Draft | Authoring Complete | 6 | [View](dmarc-security.md) |
| `EDM-SMTP` | SMTP Security | Draft | Authoring Complete | 6 | [View](smtp-security.md) |
| `EDM-GATEWAY` | Mail Gateway Security | Draft | Authoring Complete | 6 | [View](mail-gateway-security.md) |
| `EDM-AUTH` | Email Authentication Architecture | Draft | Authoring Complete | 6 | [View](email-authentication.md) |
| `EDM-PHISHING` | Phishing Protection | Draft | Authoring Complete | 6 | [View](phishing-protection.md) |
| `EDM-DNS` | Public & Authoritative DNS Security | Draft | Authoring Complete | 6 | [View](dns-configuration-security.md) |
| `EDM-DNSSEC` | DNSSEC Security | Draft | Authoring Complete | 6 | [View](dnssec-security.md) |
| `EDM-DOMAIN` | Domain Registration Security | Draft | Authoring Complete | 6 | [View](domain-registration-security.md) |
| `EDM-HIJACK` | Domain Hijacking Protection | Draft | Authoring Complete | 6 | [View](domain-hijacking-protection.md) |
| `EDM-CT` | Certificate Transparency Monitoring | Draft | Authoring Complete | 5 | [View](certificate-transparency-monitoring.md) |

### Summary & Quick Navigation

- **Domain coverage:** 13 security documents · 77 controls
- **Priority breakdown:** `Required`: 52 · `Recommended`: 22 · `Advanced`: 3
- **Verification breakdown:** `Manual`: 21 · `Automated`: 31 · `Hybrid`: 25
- **Profiles:** [Enterprise Network](../profiles/enterprise-network.md),
  [Internet-Facing Web App](../profiles/internet-facing-web-application.md),
  [Public API Service](../profiles/public-api-service.md),
  [SaaS Multi-Tenant](../profiles/saas-multi-tenant-platform.md)
- **Mappings:** [OWASP ASVS](../mappings/owasp-asvs.csv),
  [NIST SP 800-53](../mappings/nist-sp-800-53.csv),
  [NIST CSF 2.0](../mappings/nist-csf.csv)

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| IETF RFC 7208 | Apr 2014 | Sender Policy Framework (SPF) syntax, 10-lookup bound, evaluation. |
| IETF RFC 6376 / 8301 / 8463 | 2011 / 2018 | DKIM signing, SHA-1 deprecation, 2048-bit RSA & Ed25519 keys. |
| IETF RFC 9989 / 9990 / 9991 | May 2026 | DMARCbis Standards Track core, `rua`, and `ruf` (obsoletes RFC 7489). |
| IETF RFC 5321 / 3207 / 6409 / 8314 | 2002–2018 | SMTP, STARTTLS, submission, and mandatory TLS for MUAs. |
| IETF RFC 8461 / 8460 / 7672 | 2015–2018 | MTA-STS, SMTP TLS Reporting (TLSRPT), and DANE for SMTP. |
| IETF RFC 8617 / 8601 | May–Jul 2019 | ARC indirect forwarding custody and Authentication-Results stripping. |
| NIST SP 800-177 | Rev. 1 (Feb 2019) | Trustworthy Email architecture covering SPF, DKIM, DMARC, TLS, S/MIME. |
| NIST SP 800-81 | Rev. 3 (Mar 2026) | Secure DNS Deployment Guide (supersedes Rev. 2; PDNS, DoT/DoH/DoQ, ZTA). |
| IETF RFC 9364 / 9904 / 9905 / 9276 | 2022–2025 | DNSSEC BCP, SHA-1 deprecation (`RFC 9905`), `NSEC3` `RFC 9276` guidance. |
| IETF RFC 9162 / 8659 | 2019–2021 | Certificate Transparency v2.0 (Experimental; obsoletes 6962) and CAA. |
| ICANN SSAC SAC044 | Nov 2010 | Domain registration account security, Registry Locks, out-of-band recovery. |
| M3AAWG Published Documents | Current | Operational anti-phishing, sender alignment, and registrar abuse BCPs. |

## Development Notes

- DMARC guidance adopts `RFC 9989`/`9990`/`9991` (DMARCbis Standards Track, May 2026) while
  documenting legacy `RFC 7489` interoperability during organizational migration.
- DNS deployment and DNSSEC requirements follow `NIST SP 800-81 Rev. 3` (March 2026) and
  `RFC 9905` (deprecating SHA-1 DNSSEC signing algorithms).
- Authoritative vs. recursive resolver process separation (`NET-DNS`) and PKI/ACME key mechanics
  (`CRY-PKI`, `CRY-CERT`) live in Domains `02` and `12` to preserve a single source of truth.

## Related Domains

- [02 · Network Security](../02-network-security/index.md) — internal resolvers, TSIG, and query logging
- [07 · Cloud Security](../07-cloud-security/index.md) — managed cloud DNS zones and cloud email endpoints
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — PKI root CAs, ACME, and keys
- [15 · Incident Response](../15-incident-response/index.md) — phishing clawback and domain hijack IR playbooks
