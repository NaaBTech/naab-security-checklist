---
title: 16 Email, DNS and Domain Security
---

# 16 · Email, DNS & Domain Security

**Status:** Planned

## Scope

This domain covers the security of the internet-facing naming and mail infrastructure that
makes a service reachable and trustworthy: the mail server and its listeners, the sender,
domain and message authentication mechanisms — SPF, DKIM and DMARC — SMTP security and relay
control, mail gateway behaviour, phishing protection, DNS configuration and resolver
security, DNSSEC, domain registration and registrar security, domain hijacking prevention,
and certificate transparency monitoring.

These three technologies are grouped because they share a single trust path: DNS resolves the
name, the certificate proves the name, and the mail domain determines which senders are
authorised. A compromise at any link in that path lets an adversary impersonate the
organisation to its customers.

It does **not** cover phishing awareness training, which is
[01 · Governance, Risk & Compliance](../01-governance-risk/index.md), nor the full TLS
configuration surface, which is [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Email Server Security | `EDM-SERVER` | Planned |
| SPF | `EDM-SPF` | Planned |
| DKIM | `EDM-DKIM` | Planned |
| DMARC | `EDM-DMARC` | Planned |
| SMTP Security | `EDM-SMTP` | Planned |
| Mail Gateway Security | `EDM-GATEWAY` | Planned |
| Email Authentication | `EDM-AUTH` | Planned |
| Phishing Protection | `EDM-PHISHING` | Planned |
| DNS Configuration Security | `EDM-DNS` | Planned |
| DNSSEC | `EDM-DNSSEC` | Planned |
| Domain Registration Security | `EDM-DOMAIN` | Planned |
| Domain Hijacking Protection | `EDM-HIJACK` | Planned |
| Certificate Transparency Monitoring | `EDM-CT` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| IETF RFC 7208 | Apr 2014 | Sender Policy Framework (SPF) record syntax and evaluation. |
| IETF RFC 6376 / RFC 8301 | 2011 / 2018 | DomainKeys Identified Mail (DKIM) signatures and cryptographic algorithm/key usage update. |
| IETF RFC 7489 | Mar 2015 | DMARC record format and policy evaluation. **Confirm the successor RFC status at authoring time.** |
| IETF RFC 4033 / RFC 4034 | 2005 | DNSSEC protocol and resource records. |
| IETF RFC 4035 | 2005 | DNSSEC operational requirements, including the protocol and algorithm registries. |
| IETF RFC 7671 | Sep 2015 | DANE — DNSSEC-based authentication of named entities (updates RFC 6698). |
| IETF RFC 6962 | Jun 2013 | Certificate Transparency — the base for log monitoring and the SCT requirement. |
| IETF RFC 6962-bis / CT policy | current | Certificate Transparency evolution — **confirm the current status at authoring time**. |
| IETF RFC 5321 / RFC 5322 | 2008 / 2009 | SMTP and message format specifications. |
| IETF RFC 1034 / RFC 1035 | 1987 | DNS domain names concepts and implementation specifications. |
| OWASP ASVS | v5.0.0 | V12.2 HTTPS Communication with External Facing Services. |
| OWASP Cheat Sheet Series | — | DNS Security, Email Security, and Authentication cheat sheets. |
| M3AAWG | current | Messaging security best practices, where referenced. |

## Development Notes

- **The three mail authentication mechanisms are verified independently and then together.**
  SPF alone is forgeable through forwarding; DKIM alone does not stop a look-alike domain.
  DMARC alignment is what ties them together. The checklists verify the mechanism, the record
  syntax, the policy and the reporting, and the alignment requirement separately.
- **Record syntax is quoted from the RFC.** Where a DNS TXT record format is specified, it is
  taken from the defining RFC with the section cited, rather than paraphrased, because a
  paraphrase of a record syntax is a common source of deployment error.
- **DMARC policy progression is treated as a measured state, not a target.** The checklist
  records the current policy, the reporting aggregate period and the forensic reporting
  configuration, and requires evidence of the reports being acted on before a stronger
  policy is recommended.
- **DNSSEC is verified by chain of trust, not by record inspection.** The verification
  procedure validates the delegation chain to the trust anchor and confirms that the
  resolver performs validation.

## Related Domains

- [02 · Network Security](../02-network-security/index.md) — DNS resolution and the mail
  path across the network.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — DKIM
  signing keys and certificate management.
- [07 · Cloud Security](../07-cloud-security/index.md) — DNS and mail services delivered
  through cloud providers.
