# Source Registry

**This file is generated from [`source-registry.csv`](source-registry.csv), which is the single source of truth.** Regenerate it with:

```text
py -3 scripts/build-registry.py --sources
```

Every standard referenced by a checklist control is recorded here with its current version,
publication date, the date it was last verified against the publisher, its lifecycle status, its
canonical URL and its license.

## Lifecycle status

| Status | Meaning |
|---|---|
| `stable` | The current published version. Safe to cite as normative. |
| `draft` | A draft or initial public draft. Cite with the draft status stated. |
| `archived` | Superseded but retained by the publisher. Do not cite as current. |
| `deprecated` | Explicitly deprecated by the publisher. Cite only to explain history. |
| `obsolete` | Obsoleted by a successor. Historical reference only. |
| `under-review` | Currently under revision by the publisher. Cite, but state the status. |

## OWASP Foundation

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [OWASP Application Security Verification Standard](https://asvs.owasp.org/) | 5.0.0 | 2025-05-30 | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Top 10](https://top10.owasp.org/) | 2025 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP API Security Top 10](https://api-security.owasp.org/) | 2023 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Web Security Testing Guide](https://wstg.owasp.org/) | v4.2 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Mobile Application Security Verification Standard](https://mas.owasp.org/) | 2.1.0 | 2024-01-18 | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Mobile Application Security Testing Guide](https://mas.owasp.org/MASTG/) | 2.0.0 | — | 2026-12-20 | `stable` | CC-BY-SA-4.0 |
| [OWASP Mobile Application Security Weakness Enumeration](https://mas.owasp.org/MASWE/) | — | — | 2026-12-20 | `stable` | CC-BY-SA-4.0 |
| [OWASP Mobile Top 10](https://owasp.org/www-project-mobile-top-10/) | 2024 | — | 2026-12-20 | `stable` | CC-BY-SA-4.0 |
| [OWASP Top 10 for LLM and GenAI Applications](https://genai.owasp.org/llm-top-10/) | 2025 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP GenAI Security Project](https://genai.owasp.org/) | — | — | 2026-12-23 | `stable` | CC-BY-SA-4.0 |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | — | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Top 10 Proactive Controls](https://owasp.org/www-project-proactive-controls/) | 2018 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Top 10 CI/CD Security Risks](https://owasp.org/www-project-top-10-ci-cd-security-risks/) | 2022 | 2022 | 2026-11-22 | `stable` | CC-BY-SA-4.0 |

## NIST

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework) | 2.0 | 2024-02-26 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-53 Security and Privacy Controls](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | 5.2.0 | 2025-08-27 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-53A Assessing Security and Privacy Controls](https://csrc.nist.gov/pubs/sp/800/53/a/r5/final) | Rev. 5 | — | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-61 Incident Response Recommendations](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | 3 | 2025-04 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-218 Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final) | 1.1 | 2022-02 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-218A Secure Software Development Practices for Cyber-AI](https://csrc.nist.gov/pubs/sp/800/218/a/final) | 1 | — | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-207 Zero Trust Architecture](https://csrc.nist.gov/pubs/sp/800/207/final) | — | 2020-08 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-52 Guidelines for TLS Implementations](https://csrc.nist.gov/pubs/sp/800/52/r2/final) | 2 | 2019-08 | 2026-11-12 | `under-review` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-57 Key Management](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) | — | 2020-05 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-56A Key Establishment Schemes](https://csrc.nist.gov/pubs/sp/800/56/a/r3/final) | 3 | 2018-04 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-63 Digital Identity Guidelines](https://csrc.nist.gov/pubs/sp/800/63/3/final) | 3 | 2020-06 | 2026-11-19 | `obsolete` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-63-4 Digital Identity Guidelines](https://csrc.nist.gov/pubs/sp/800/63/4/final) | 4 | 2025-07 | 2026-11-19 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-63B-4 Authentication and Authenticator Management](https://csrc.nist.gov/pubs/sp/800/63/b/4/final) | 4 | 2025-07 | 2026-11-19 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-63C-4 Federation and Assertions](https://csrc.nist.gov/pubs/sp/800/63/c/4/final) | 4 | 2025-07 | 2026-11-19 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-131A Transitioning Cryptographic Technologies](https://csrc.nist.gov/pubs/sp/800/131/a/r2/final) | 2 | 2018-11 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | 1.0 | 2023-01-26 | 2026-11-12 | `under-review` | US-GOV-PUBLIC-DOMAIN |
| [NIST AI RMF Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | 1 | 2024-07-26 | 2026-12-25 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [Systems Security and Privacy Engineering](https://csrc.nist.gov/pubs/sp/800/160/v1/r1/final) | Vol. 1 Rev. 1 | 2022-11 | 2026-12-25 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [Cybersecurity Supply Chain Risk Management Practices](https://csrc.nist.gov/pubs/sp/800/161/final) | 1 | — | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-41 Guidelines on Firewalls and Firewall Policy](https://csrc.nist.gov/pubs/sp/800/41/r1/final) | Rev. 1 | 2009-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-81-2 Secure Domain Name System (DNS) Deployment Guide](https://csrc.nist.gov/pubs/sp/800/81/2/final) | Rev. 2 | 2021-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-81 Rev. 3 Secure Domain Name System (DNS) Deployment Guide](https://csrc.nist.gov/pubs/sp/800/81/r3/final) | Rev. 3 | 2026-03 | 2026-12-18 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-177 Rev. 1 Trustworthy Email](https://csrc.nist.gov/pubs/sp/800/177/r1/final) | Rev. 1 | 2019-02 | 2026-12-18 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-119 Guidelines for the Secure Deployment of IPv6](https://csrc.nist.gov/pubs/sp/800/119/final) | — | 2011-09 | 2026-12-25 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-153 Guidelines for Securing Wireless Local Area Networks](https://csrc.nist.gov/pubs/sp/800/153/final) | — | 2012-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-115 Technical Guide to Information Security Testing and Assessment](https://csrc.nist.gov/pubs/sp/800/115/final) | — | 2008-10 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-30 Guide for Conducting Risk Assessments](https://csrc.nist.gov/pubs/sp/800/30/r1/final) | Rev. 1 | 2012-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-37 Rev. 2 Risk Management Framework for Information Systems and Organizations](https://csrc.nist.gov/pubs/sp/800/37/r2/final) | Rev. 2 | 2018-12 | 2026-12-25 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-39 Managing Information Security Risk](https://csrc.nist.gov/pubs/sp/800/39/final) | — | 2011-03 | 2026-12-25 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-123 Guide to General Server Security](https://csrc.nist.gov/pubs/sp/800/123/final) | — | 2008-07 | 2026-12-06 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-34 Contingency Planning Guide for Federal Information Systems](https://csrc.nist.gov/pubs/sp/800/34/r1/final) | Rev. 1 | 2010-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-40 Guide to Enterprise Patch Management Planning](https://csrc.nist.gov/pubs/sp/800/40/r4/final) | Rev. 4 | 2022-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-92 Guide to Computer Security Log Management](https://csrc.nist.gov/pubs/sp/800/92/final) | — | 2006-09 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-145 The NIST Definition of Cloud Computing](https://csrc.nist.gov/pubs/sp/800/145/final) | Final | 2011 | 2026-11-20 | `stable` | Public Domain |
| [NIST SP 800-190 Application Container Security Guide](https://csrc.nist.gov/pubs/sp/800/190/final) | 1 | 2017-09 | 2026-11-22 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-77 Guide to IPsec VPNs](https://csrc.nist.gov/pubs/sp/800/77/r1/final) | Rev. 1 | 2020-06 | 2026-12-06 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [FIPS 140-3 Security Requirements for Cryptographic Modules](https://csrc.nist.gov/pubs/fips/140-3/final) | 140-3 | 2019-03 | 2026-12-07 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-57 Part 2 Best Practices for Key Management Organizations](https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final) | Rev. 1 | 2019-05 | 2026-12-07 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-90A Recommendation for Random Number Generation Using Deterministic Random Bit Generators](https://csrc.nist.gov/pubs/sp/800/90/a/r1/final) | Rev. 1 | 2015-06 | 2026-11-26 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-132 Recommendation for Password-Based Key Derivation](https://csrc.nist.gov/pubs/sp/800/132/final) | 1 | 2010-12 | 2026-11-26 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-88 Guidelines for Media Sanitization](https://csrc.nist.gov/pubs/sp/800/88/r2/final) | Rev. 2 | 2025-09 | 2026-12-07 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-86 Guide to Integrating Forensic Techniques into Incident Response](https://csrc.nist.gov/pubs/sp/800/86/final) | — | 2006-08 | 2026-12-07 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-101 Guidelines on Mobile Device Forensics](https://csrc.nist.gov/pubs/sp/800/101/r1/final) | Rev. 1 | 2014-05 | 2026-12-07 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST Privacy Framework](https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final) | 1.1 | 2026-12-08 | 2026-12-13 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-122 Guide to Protecting the Confidentiality of Personally Identifiable Information (PII)](https://csrc.nist.gov/pubs/sp/800/122/final) | — | 2010-04 | 2026-12-13 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NISTIR 8062 An Introduction to Privacy Engineering and Risk Management in Federal Systems](https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf) | — | 2017-01 | 2026-12-25 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-226 Guidelines for Evaluating Differential Privacy Guarantees](https://csrc.nist.gov/pubs/sp/800/226/final) | — | 2025-03 | 2026-12-13 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-111 Guide to Storage Encryption Technologies for End User Devices](https://csrc.nist.gov/pubs/sp/800/111/final) | — | 2007-11 | 2026-12-20 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-124 Rev. 2 Guidelines for Managing the Security of Mobile Devices in the Enterprise](https://csrc.nist.gov/pubs/sp/800/124/r2/final) | Rev. 2 | 2023-05 | 2026-12-20 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-167 Guide to Application Whitelisting](https://csrc.nist.gov/pubs/sp/800/167/final) | — | 2015-10 | 2026-12-20 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-83 Rev. 1 Guide to Malware Incident Prevention and Handling for Desktops and Laptops](https://csrc.nist.gov/pubs/sp/800/83/r1/final) | Rev. 1 | 2013-07 | 2026-12-20 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-193 Platform Firmware Resiliency Guidelines](https://csrc.nist.gov/pubs/sp/800/193/final) | — | 2018-05 | 2026-12-20 | `stable` | US-GOV-PUBLIC-DOMAIN |

## Center for Internet Security (CIS)

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [CIS Critical Security Controls](https://www.cisecurity.org/controls) | v8.1 | — | 2026-11-12 | `stable` | PROPRIETARY-MEMBER-GATED |
| [CIS Benchmarks](https://www.cisecurity.org/cis-benchmarks) | — | — | 2026-11-12 | `stable` | PROPRIETARY-MEMBER-GATED |

## IETF

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [IETF TLS 1.3 (RFC 9846)](https://www.rfc-editor.org/info/rfc9846) | — | 2026-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Service Identity in TLS (RFC 9525)](https://www.rfc-editor.org/info/rfc9525) | — | 2023-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Deprecating TLS 1.0 and TLS 1.1 (RFC 8996)](https://www.rfc-editor.org/info/rfc8996) | — | 2021-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF OAuth 2.0 Security BCP (RFC 9700)](https://www.rfc-editor.org/info/rfc9700) | — | 2025-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF OAuth 2.0 Framework (RFC 6749)](https://www.rfc-editor.org/info/rfc6749) | — | 2012-10 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF PKCE (RFC 7636)](https://www.rfc-editor.org/info/rfc7636) | — | 2015-09 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF mTLS for OAuth 2.0 (RFC 8705)](https://www.rfc-editor.org/info/rfc8705) | — | 2020-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DPoP (RFC 9449)](https://www.rfc-editor.org/info/rfc9449) | — | 2024-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Authorization Server Issuer Identification (RFC 9207)](https://www.rfc-editor.org/info/rfc9207) | — | 2022-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF OAuth 2.0 Authorization Server Metadata (RFC 8414)](https://www.rfc-editor.org/info/rfc8414) | — | 2018-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF OAuth 2.0 for Native Apps (RFC 8252)](https://www.rfc-editor.org/info/rfc8252) | — | 2017-10 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF JWT Best Current Practices (RFC 8725)](https://www.rfc-editor.org/info/rfc8725) | — | 2020-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF JSON Web Token (RFC 7519)](https://www.rfc-editor.org/info/rfc7519) | — | 2015-05 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF JWT Access Token Profile (RFC 9068)](https://www.rfc-editor.org/info/rfc9068) | — | 2021-10 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Rich Authorization Requests (RFC 9396)](https://www.rfc-editor.org/info/rfc9396) | — | 2022-10 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Resource Indicators (RFC 8707)](https://www.rfc-editor.org/info/rfc8707) | — | 2020-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF HTTP/3 (RFC 9114)](https://www.rfc-editor.org/info/rfc9114) | — | 2022-06 | 2026-12-06 | `stable` | IETF-TRUST-LEGAL |
| [IETF HTTP Semantics (RFC 9110)](https://www.rfc-editor.org/info/rfc9110) | — | 2022-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF The Sunset HTTP Header Field (RFC 8594)](https://www.rfc-editor.org/info/rfc8594) | RFC 8594 | 2019-05 | 2026-11-19 | `stable` | IETF-TRUST-LEGAL |
| [IETF The Deprecation HTTP Response Header Field (RFC 9745)](https://www.rfc-editor.org/info/rfc9745) | RFC 9745 | 2025-02 | 2026-11-19 | `stable` | IETF-TRUST-LEGAL |
| [IETF Certificate Transparency (RFC 6962)](https://www.rfc-editor.org/info/rfc6962) | — | 2013-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DNSSEC Protocol (RFC 4033)](https://www.rfc-editor.org/info/rfc4033) | — | 2005-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DNSSEC Resource Records (RFC 4034)](https://www.rfc-editor.org/info/rfc4034) | — | 2005-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4035 Protocol Modifications for the DNS Security Extensions](https://www.rfc-editor.org/info/rfc4035) | — | 2005-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8499 DNS Terminology](https://www.rfc-editor.org/info/rfc8499) | — | 2018-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7858 Specification for DNS over Transport Layer Security (TLS)](https://www.rfc-editor.org/info/rfc7858) | — | 2016-05 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8484 DNS Queries over HTTPS (DoH)](https://www.rfc-editor.org/info/rfc8484) | — | 2018-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8659 DNS Certification Authority Authorization (CAA) Resource Record](https://www.rfc-editor.org/info/rfc8659) | — | 2019-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6376 DomainKeys Identified Mail (DKIM) Signatures](https://www.rfc-editor.org/info/rfc6376) | — | 2011-09 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DMARC (RFC 7489)](https://www.rfc-editor.org/info/rfc7489) | — | 2015-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7208 Sender Policy Framework (SPF) for Authorizing Use of Domains in Email, Version 1](https://www.rfc-editor.org/info/rfc7208) | — | 2014-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7671 The DNS-Based Authentication of Named Entities (DANE) Protocol: Updates and Operational Guidance](https://www.rfc-editor.org/info/rfc7671) | — | 2015-09 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8945 Secret Key Transaction Authentication for DNS (TSIG)](https://www.rfc-editor.org/info/rfc8945) | — | 2021-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF URI Generic Syntax (RFC 3986)](https://www.rfc-editor.org/info/rfc3986) | — | 2005-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Key words for use in RFCs (RFC 2119)](https://www.rfc-editor.org/info/rfc2119) | — | 1997-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF TLS 1.3 (RFC 8446)](https://www.rfc-editor.org/info/rfc8446) | — | 2018-08 | 2026-11-12 | `obsolete` | IETF-TRUST-LEGAL |
| [IETF OAuth 2.0 Token Revocation (RFC 7009)](https://www.rfc-editor.org/info/rfc7009) | RFC 7009 | 2013-08 | 2026-11-19 | `stable` | IETF Trust Legal Provisions |
| [IETF JSON Web Signature (RFC 7515)](https://www.rfc-editor.org/info/rfc7515) | RFC 7515 | 2015-05 | 2026-11-19 | `stable` | IETF Trust Legal Provisions |
| [IETF JSON Web Encryption (RFC 7516)](https://www.rfc-editor.org/info/rfc7516) | RFC 7516 | 2015-05 | 2026-11-19 | `stable` | IETF Trust Legal Provisions |
| [IETF JSON Web Key (RFC 7517)](https://www.rfc-editor.org/info/rfc7517) | RFC 7517 | 2015-05 | 2026-11-19 | `stable` | IETF Trust Legal Provisions |
| [IETF RFC 2104 HMAC: Keyed-Hashing for Message Authentication](https://www.rfc-editor.org/info/rfc2104) | RFC 2104 | 1997-02 | 2026-11-19 | `stable` | IETF Trust Legal Provisions |
| [IETF JSON Web Algorithms (RFC 7518)](https://www.rfc-editor.org/info/rfc7518) | RFC 7518 | 2015-05 | 2026-11-20 | `stable` | IETF Trust Legal Provisions |
| [IETF Additional HTTP Status Codes (RFC 6585)](https://www.rfc-editor.org/info/rfc6585) | RFC 6585 | 2012-04 | 2026-11-20 | `stable` | IETF Trust Legal Provisions |
| [IETF RFC 9116 A File Format to Aid in Security Vulnerability Disclosure](https://www.rfc-editor.org/info/rfc9116) | RFC 9116 | 2022-04 | 2026-11-22 | `stable` | IETF Trust Legal Provisions |
| [IETF RFC 1918 Address Allocation for Private Internets](https://www.rfc-editor.org/info/rfc1918) | — | 1996-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6598 IANA-Reserved IPv4 Prefix for Shared Address Space](https://www.rfc-editor.org/info/rfc6598) | — | 2012-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4291 IP Version 6 Addressing Architecture](https://www.rfc-editor.org/info/rfc4291) | — | 2006-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4632 Classless Inter-domain Routing (CIDR): The Internet Address Assignment and Aggregation Plan](https://www.rfc-editor.org/info/rfc4632) | — | 2006-10 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5735 Special Use IPv4 Addresses](https://www.rfc-editor.org/info/rfc5735) | — | 2010-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6888 Common Requirements for Carrier-Grade NATs (CGNs)](https://www.rfc-editor.org/info/rfc6888) | — | 2013-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4890 Recommendations for Filtering ICMPv6 Messages in Firewalls](https://www.rfc-editor.org/info/rfc4890) | — | 2007-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6980 Security Implications of IPv6 Fragmentation with IPv6 Neighbor Discovery](https://www.rfc-editor.org/info/rfc6980) | — | 2013-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7126 Recommendations on Filtering of IPv4 Packets Containing IPv4 Options](https://www.rfc-editor.org/info/rfc7126) | — | 2014-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3041 Privacy Extensions for Stateless Address Autoconfiguration in IPv6](https://www.rfc-editor.org/info/rfc3041) | — | 2002-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8981 Temporary Address Extensions for Stateless Address Autoconfiguration in IPv6](https://www.rfc-editor.org/info/rfc8981) | — | 2021-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8201 Path MTU Discovery for IP version 6](https://www.rfc-editor.org/info/rfc8201) | — | 2017-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4443 Internet Control Message Protocol (ICMPv6) for the Internet Protocol Version 6 (IPv6) Specification](https://www.rfc-editor.org/info/rfc4443) | — | 2006-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 826 An Ethernet Address Resolution Protocol (ARP)](https://www.rfc-editor.org/info/rfc826) | — | 1982-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5227 IPv4 Address Conflict Detection](https://www.rfc-editor.org/info/rfc5227) | — | 2008-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 2131 Dynamic Host Configuration Protocol](https://www.rfc-editor.org/info/rfc2131) | — | 1997-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8415 Dynamic Host Configuration Protocol for IPv6 (DHCPv6)](https://www.rfc-editor.org/info/rfc8415) | — | 2018-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3225 Indicating Resolver Support of DNSSEC](https://www.rfc-editor.org/info/rfc3225) | — | 2002-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5905 Network Time Protocol Version 4: Protocol and Algorithms Specification](https://www.rfc-editor.org/info/rfc5905) | — | 2010-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8915 Network Time Security for the Network Time Protocol](https://www.rfc-editor.org/info/rfc8915) | — | 2020-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9325 Recommendations for Secure Use of Transport Layer Security (TLS) and Datagram Transport Layer Security (DTLS)](https://www.rfc-editor.org/info/rfc9325) | — | 2022-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7457 Summarizing Known Attacks on Transport Layer Security (TLS) and Datagram TLS (DTLS)](https://www.rfc-editor.org/info/rfc7457) | — | 2015-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4732 Internet Denial-of-Service Considerations](https://www.rfc-editor.org/info/rfc4732) | — | 2007-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8782 Distributed Denial-of-Service Open Threat Signaling (DOTS) Signal Channel Specification](https://www.rfc-editor.org/info/rfc8782) | — | 2020-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 2328 OSPF Version 2](https://www.rfc-editor.org/info/rfc2328) | — | 1998-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5709 OSPFv2 HMAC-SHA Cryptographic Authentication](https://www.rfc-editor.org/info/rfc5709) | — | 2009-10 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 2385 Protection of BGP Sessions via the TCP MD5 Signature Option](https://www.rfc-editor.org/info/rfc2385) | — | 1998-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7454 BGP Operations and Security](https://www.rfc-editor.org/info/rfc7454) | — | 2015-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 2453 RIP Version 2](https://www.rfc-editor.org/info/rfc2453) | — | 1998-11 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4253 The Secure Shell (SSH) Transport Layer Protocol](https://www.rfc-editor.org/info/rfc4253) | — | 2006-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4252 The Secure Shell (SSH) Authentication Protocol](https://www.rfc-editor.org/info/rfc4252) | — | 2006-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4254 The Secure Shell (SSH) Connection Protocol](https://www.rfc-editor.org/info/rfc4254) | — | 2006-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8332 Use of RSA Keys with SHA-256 and SHA-512 in the Secure Shell (SSH) Protocol](https://www.rfc-editor.org/info/rfc8332) | — | 2018-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6242 Using the NETCONF Protocol over Secure Shell (SSH)](https://www.rfc-editor.org/info/rfc6242) | — | 2011-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3411 An Architecture for Describing Simple Network Management Protocol (SNMP) Management Frameworks](https://www.rfc-editor.org/info/rfc3411) | — | 2002-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3414 User-based Security Model (USM) for version 3 of the Simple Network Management Protocol (SNMPv3)](https://www.rfc-editor.org/info/rfc3414) | — | 2002-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3415 View-based Access Control Model (VACM) for the Simple Network Management Protocol (SNMP)](https://www.rfc-editor.org/info/rfc3415) | — | 2002-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7860 HMAC-SHA-2 Authentication Protocols in User-Based Security Model (USM) for SNMPv3](https://www.rfc-editor.org/info/rfc7860) | — | 2015-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8907 The Terminal Access Controller Access-Control System Plus (TACACS+) Protocol](https://www.rfc-editor.org/info/rfc8907) | — | 2020-08 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 2865 Remote Authentication Dial-In User Service (RADIUS)](https://www.rfc-editor.org/info/rfc2865) | — | 2000-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 2866 RADIUS Accounting](https://www.rfc-editor.org/info/rfc2866) | — | 2000-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5176 Dynamic Authorization Extensions to Remote Authentication Dial In User Service (RADIUS)](https://www.rfc-editor.org/info/rfc5176) | — | 2008-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6614 Transport Layer Security (TLS) Encryption for RADIUS](https://www.rfc-editor.org/info/rfc6614) | — | 2012-05 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3162 RADIUS and IPv6](https://www.rfc-editor.org/info/rfc3162) | — | 2000-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4120 The Kerberos Network Authentication Service (V5)](https://www.rfc-editor.org/info/rfc4120) | — | 2006-07 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4511 Lightweight Directory Access Protocol (LDAP): The Protocol](https://www.rfc-editor.org/info/rfc4511) | — | 2006-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4301 Security Architecture for the Internet Protocol](https://www.rfc-editor.org/info/rfc4301) | — | 2005-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4302 IP Authentication Header](https://www.rfc-editor.org/info/rfc4302) | — | 2005-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4303 IP Encapsulating Security Payload (ESP)](https://www.rfc-editor.org/info/rfc4303) | — | 2005-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4868 Using HMAC-SHA-256, HMAC-SHA-384, and HMAC-SHA-512 with IPsec](https://www.rfc-editor.org/info/rfc4868) | — | 2007-12 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7634 ChaCha20, Poly1305, and Their Use in the Internet Key Exchange Protocol (IKE) and IPsec](https://www.rfc-editor.org/info/rfc7634) | — | 2015-09 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8702 Use of the SHAKE One-Way Hash Functions in the Cryptographic Message Syntax (CMS)](https://www.rfc-editor.org/info/rfc8702) | — | 2020-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8555 Automatic Certificate Management Environment (ACME)](https://www.rfc-editor.org/info/rfc8555) | — | 2019-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5424 The Syslog Protocol](https://www.rfc-editor.org/info/rfc5424) | — | 2009-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5425 Transport Layer Security (TLS) Transport Mapping for Syslog](https://www.rfc-editor.org/info/rfc5425) | — | 2009-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 4086 Randomness Requirements for Security](https://www.rfc-editor.org/info/rfc4086) | — | 2005-06 | 2026-12-07 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5280 Internet X.509 Public Key Infrastructure Certificate and CRL Profile](https://www.rfc-editor.org/info/rfc5280) | — | 2008-05 | 2026-12-07 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5321 Simple Mail Transfer Protocol](https://www.rfc-editor.org/info/rfc5321) | — | 2008-10 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 3207 SMTP Service Extension for Secure SMTP over Transport Layer Security](https://www.rfc-editor.org/info/rfc3207) | — | 2002-02 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 6409 Message Submission for Mail](https://www.rfc-editor.org/info/rfc6409) | — | 2011-11 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8314 Cleartext Considered Obsolete: Use of Transport Layer Security (TLS) for Email Submission and Access](https://www.rfc-editor.org/info/rfc8314) | — | 2018-01 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8301 Cryptographic Algorithm and Key Usage Update to DomainKeys Identified Mail (DKIM)](https://www.rfc-editor.org/info/rfc8301) | — | 2018-01 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8463 A New Cryptographic Signature Method for DomainKeys Identified Mail (DKIM)](https://www.rfc-editor.org/info/rfc8463) | — | 2018-09 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9989 Domain-Based Message Authentication, Reporting, and Conformance (DMARC)](https://www.rfc-editor.org/info/rfc9989) | — | 2026-05 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9990 Domain-Based Message Authentication, Reporting, and Conformance (DMARC) Aggregate Reporting](https://www.rfc-editor.org/info/rfc9990) | — | 2026-05 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9991 Domain-Based Message Authentication, Reporting, and Conformance (DMARC) Failure Reporting](https://www.rfc-editor.org/info/rfc9991) | — | 2026-05 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8461 SMTP MTA Strict Transport Security (MTA-STS)](https://www.rfc-editor.org/info/rfc8461) | — | 2018-09 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8460 SMTP TLS Reporting](https://www.rfc-editor.org/info/rfc8460) | — | 2018-09 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7672 SMTP Security via Opportunistic DNS-Based Authentication of Named Entities (DANE) Transport Layer Security (TLS)](https://www.rfc-editor.org/info/rfc7672) | — | 2015-10 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8617 The Authenticated Received Chain (ARC) Protocol](https://www.rfc-editor.org/info/rfc8617) | — | 2019-07 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8601 Message Header Field for Indicating Message Authentication Status](https://www.rfc-editor.org/info/rfc8601) | — | 2019-05 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9499 DNS Terminology](https://www.rfc-editor.org/info/rfc9499) | — | 2024-03 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9156 DNS Query Name Minimisation to Improve Privacy](https://www.rfc-editor.org/info/rfc9156) | — | 2021-11 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9250 DNS over Dedicated QUIC Connections](https://www.rfc-editor.org/info/rfc9250) | — | 2022-05 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9364 DNS Security Extensions (DNSSEC)](https://www.rfc-editor.org/info/rfc9364) | — | 2023-02 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 8624 Algorithm Implementation Requirements and Usage Guidance for DNSSEC](https://www.rfc-editor.org/info/rfc8624) | — | 2019-06 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9904 DNSSEC Cryptographic Algorithm Recommendation Update Process](https://www.rfc-editor.org/info/rfc9904) | — | 2025-11 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9905 Deprecating the Use of SHA-1 in DNSSEC Signature Algorithms](https://www.rfc-editor.org/info/rfc9905) | — | 2025-11 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5155 DNS Security (DNSSEC) Hashed Authenticated Denial of Existence](https://www.rfc-editor.org/info/rfc5155) | — | 2008-03 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9276 Guidance for NSEC3 Parameter Settings](https://www.rfc-editor.org/info/rfc9276) | — | 2022-08 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 7344 Automating DNSSEC Delegation Trust Maintenance](https://www.rfc-editor.org/info/rfc7344) | — | 2014-09 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 9162 Certificate Transparency Version 2.0](https://www.rfc-editor.org/info/rfc9162) | — | 2021-12 | 2026-12-18 | `stable` | IETF-TRUST-LEGAL |

## IEEE, OASIS, OpenID, and Open Standards

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [ISO/IEC/IEEE 8802-1Q:2024 Bridges and Bridged Networks (adoption of IEEE Std 802.1Q-2022)](https://www.iso.org/standard/86733.html) | 2024 | 2024-11 | 2026-11-16 | `stable` | IEEE-STANDARDS-REFERENCE-ONLY |
| [IEEE 802.1 Working Group 802.1Q-2022 Revision](https://1.ieee802.org/maintenance/802-1q-2022-rev/) | P802.1Q-2022-Rev | — | 2026-11-16 | `stable` | IEEE-STANDARDS-REFERENCE-ONLY |
| [IEEE Std 802.1X Port-Based Network Access Control](https://standards.ieee.org/ieee/802.1X/6044/) | 802.1X-2020 | 2020-02 | 2026-11-16 | `stable` | IEEE-STANDARDS-REFERENCE-ONLY |
| [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) | 1.0 | 2014-11-08 | 2026-11-19 | `stable` | OpenID Foundation IPR Policy |
| [OpenID Connect Discovery 1.0](https://openid.net/specs/openid-connect-discovery-1_0.html) | 1.0 | 2014-11-08 | 2026-11-19 | `stable` | OpenID Foundation IPR Policy |
| [OpenID Connect RP-Initiated Logout 1.0](https://openid.net/specs/openid-connect-rpinitiated-1_0.html) | 1.0 | 2022-09-12 | 2026-11-19 | `stable` | OpenID Foundation IPR Policy |
| [OpenID Connect Front-Channel Logout 1.0](https://openid.net/specs/openid-connect-frontchannel-1_0.html) | 1.0 | 2022-09-12 | 2026-11-20 | `stable` | OpenID Foundation IPR Policy |
| [OpenID Connect Back-Channel Logout 1.0](https://openid.net/specs/openid-connect-backchannel-1_0.html) | 1.0 | 2022-09-12 | 2026-11-20 | `stable` | OpenID Foundation IPR Policy |
| [OpenAPI Specification](https://spec.openapis.org/oas/v3.1.0) | 3.1.0 | 2021-02-15 | 2026-11-20 | `stable` | Apache-2.0 |
| [JSON Schema Specification](https://json-schema.org/) | 2020-12 | 2020-12 | 2026-11-20 | `stable` | BSD-style |
| [OASIS Static Analysis Results Interchange Format (SARIF)](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html) | 2.1.0 | 2020-03 | 2026-11-22 | `stable` | OASIS IPR Policy |
| [System Package Data Exchange (SPDX) Specification](https://spdx.github.io/spdx-spec/v2.3/) | 2.3 | 2022-11 | 2026-11-22 | `stable` | CC-BY-3.0 |
| [CycloneDX Specification](https://cyclonedx.org/specification/overview/) | 1.6 | 2024-04 | 2026-11-22 | `stable` | Apache-2.0 |
| [W3C Web Authentication (WebAuthn)](https://www.w3.org/TR/webauthn-3/) | Level 3 | — | 2026-12-07 | `stable` | W3C-DOCUMENT-LICENSE |
| [FIDO Alliance Specifications and CTAP2](https://fidoalliance.org/specifications/) | CTAP 2 | — | 2026-12-07 | `stable` | FIDO-ALLIANCE |

## Supply Chain, Runtime, and Toolchain Frameworks

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [Supply-chain Levels for Software Artifacts (SLSA)](https://slsa.dev/spec/v1.0/) | v1.0 | 2023-04 | 2026-11-22 | `stable` | CC-BY-4.0 |
| [Sigstore Documentation](https://docs.sigstore.dev/) | — | — | 2026-11-22 | `stable` | APACHE-2.0 |
| [in-toto Supply Chain Security Framework](https://in-toto.io/) | 1.0 | 2021-08 | 2026-11-22 | `stable` | Apache-2.0 |
| [OpenSSF Scorecard](https://securityscorecards.dev/) | v5.0 | 2024 | 2026-11-22 | `stable` | Apache-2.0 |
| [Falco Documentation](https://falco.org/docs/) | — | — | 2026-11-22 | `stable` | APACHE-2.0 |
| [MITRE ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems)](https://atlas.mitre.org/) | — | — | 2026-12-23 | `stable` | APACHE-2.0 |
| [Git Documentation](https://git-scm.com/doc) | — | — | 2026-11-22 | `stable` | GPLv2 |
| [GitHub Documentation](https://docs.github.com/) | — | — | 2026-11-22 | `stable` | CC-BY-4.0 |

## Operating System, Container, and Cloud Vendors

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [Kernel.org and Linux Distribution Security Documentation](https://www.kernel.org/doc/html/latest/) | — | — | 2026-11-12 | `stable` | VARIOUS-VENDOR |
| [Microsoft Windows Security Documentation](https://learn.microsoft.com/en-us/windows/security/) | — | — | 2026-11-12 | `stable` | MICROSOFT-PROPRIETARY |
| [Apple Platform Security Guide](https://support.apple.com/guide/security/welcome/web) | — | — | 2026-12-20 | `stable` | APPLE-PROPRIETARY |
| [Apple DeviceCheck — Establishing Your App's Integrity](https://developer.apple.com/documentation/DeviceCheck/establishing-your-app-s-integrity) | — | — | 2026-12-20 | `stable` | APPLE-PROPRIETARY |
| [Apple DeviceCheck — Validating Apps That Connect to Your Server](https://developer.apple.com/documentation/DeviceCheck/validating-apps-that-connect-to-your-server) | — | — | 2026-12-20 | `stable` | APPLE-PROPRIETARY |
| [Android Developers Security and Privacy Documentation](https://developer.android.com/security) | — | — | 2026-12-25 | `stable` | ANDROID-PROPRIETARY |
| [Android Open Source Project Platform Security Documentation](https://source.android.com/docs/security) | — | — | 2026-12-20 | `stable` | ANDROID-PROPRIETARY |
| [Google Play Integrity API Documentation](https://developer.android.com/google/play/integrity) | — | — | 2026-12-20 | `stable` | ANDROID-PROPRIETARY |
| [Docker Documentation](https://docs.docker.com/) | — | — | 2026-11-12 | `stable` | APACHE-2.0 |
| [Kubernetes Documentation](https://kubernetes.io/docs/home/) | — | — | 2026-11-12 | `stable` | CC-BY-4.0 |
| [AWS Security Documentation](https://docs.aws.amazon.com/security/) | — | — | 2026-11-12 | `stable` | PROPRIETARY |
| [Microsoft Azure Security Documentation](https://learn.microsoft.com/en-us/azure/security/) | — | — | 2026-11-12 | `stable` | MICROSOFT-PROPRIETARY |
| [Google Cloud Security Documentation](https://cloud.google.com/security/best-practices) | — | — | 2026-12-10 | `stable` | PROPRIETARY |

## Database Vendors

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [PostgreSQL Documentation](https://www.postgresql.org/docs/) | 16 / 17 | 2024 | 2026-11-20 | `stable` | PostgreSQL License |
| [MySQL Reference Manual](https://dev.mysql.com/doc/refman/8.4/en/) | 8.4 LTS | 2024 | 2026-11-20 | `stable` | GPLv2 / Commercial |
| [MariaDB Documentation](https://mariadb.com/kb/en/documentation/) | 11.4 LTS | 2024 | 2026-11-20 | `stable` | GPLv2 / CC BY-SA 3.0 |
| [Microsoft SQL Server Security Documentation](https://learn.microsoft.com/en-us/sql/relational-databases/security/) | 2022 | 2022 | 2026-11-20 | `stable` | Microsoft Documentation License |
| [Oracle Database Security Guide](https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/) | 26ai | 2026 | 2026-12-10 | `stable` | Oracle License |
| [MongoDB Security Documentation](https://www.mongodb.com/docs/manual/security/) | 8.0 | 2024 | 2026-11-20 | `stable` | SSPL / CC BY-NC-SA 3.0 |

## Network Equipment Vendors

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [Cisco Catalyst 9300 VLAN Configuration Guide, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9300 Layer 2 Configuration Guide, Configuring Optional Spanning-Tree Features, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/lyr2/b_1712_lyr2_9300_cg/configuring_optional_spanning_tree_features.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9300 Interface and Hardware Components Configuration Guide, Configuring Interface Characteristics, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/int_hw/b_1712_int_and_hw_9300_cg/configuring_interface_characteristics.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9300 Security Configuration Guide, Port Security, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/sec/b_1712_sec_9300_cg/port_security.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Nexus 9000 Series NX-OS Layer 2 Switching Configuration Guide, Configuring STP Extensions, Release 10.6(x)](https://www.cisco.com/c/en/us/td/docs/dcn/nx-os/nexus9000/106x/configuration/layer-2-switching/cisco-nexus-9000-series-nx-os-layer-2-switching-configuration-guide-106x/m-configuring-stp-extensions.html) | 10.6(x) | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Understand Spanning Tree PortFast and BPDU Guard Features](https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/10586-65.html) | — | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9000 Series Switches Deployment Guide](https://www.cisco.com/c/en/us/products/collateral/switches/catalyst-9300-series-switches/guide-c07-744813.pdf) | — | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Juniper interface (BPDU Blocking) — Junos OS CLI reference](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/interface-edit-protocols-layer2-control-bpdu-block.html) | — | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Juniper Understanding BPDU Protection for STP, RSTP, and MSTP on EX Series Switches](https://www.juniper.net/documentation/en_US/junos13.2/topics/concept/spanning-trees-bpdu-protection-understanding-ex-series.html) | — | 2015-04 | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Juniper Configuring RSTP — Junos OS](https://www.juniper.net/documentation/us/en/software/junos/stp-l2/topics/topic-map/spanning-tree-configuring-rstp.html) | — | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Juniper Switch Configuration Best Practices — Mist](https://www.juniper.net/documentation/us/en/software/mist/mist-wired/topics/concept/best-practices-wired-config.html) | — | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9300 VLAN Configuration Guide, Configuring VLANs, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_vlans.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9300 VLAN Configuration Guide, Configuring VLAN Trunks, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_vlan_trunks.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |
| [Cisco Catalyst 9300 VLAN Configuration Guide, Configuring Private VLANs, Cisco IOS XE Dublin 17.12.x](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-12/configuration_guide/vlan/b_1712_vlan_9300_cg/configuring_private_vlans.html) | 17.12.x | — | 2026-11-16 | `stable` | VENDOR-DOCUMENTATION |

## Domain Governance and Messaging Security Bodies

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [ICANN SSAC SAC044 A Registrant's Guide to Protecting Domain Name Registration Accounts](https://www.icann.org/en/system/files/files/sac-044-en.pdf) | — | 2010-11 | 2026-12-18 | `stable` | ICANN-PUBLIC |
| [M3AAWG Published Documents and Best Practices](https://m3aawg.org/published-documents) | — | — | 2026-12-18 | `stable` | M3AAWG-PUBLIC |

## Statutory and Regulatory Texts (Reference Only)

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [Regulation (EU) 2016/679 (General Data Protection Regulation)](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679) | — | 2016-05-04 | 2026-12-13 | `stable` | EUR-LEX-PUBLIC-TEXT |

## Other registered sources

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [Zensical — Migrate from MkDocs guide](https://zensical.org/docs/compatibility/mkdocs/migration/) | 0.1.6 | 2026-12-02 | 2026-12-11 | `stable` | MIT |
| [IETF RFC 6265 HTTP State Management Mechanism](https://www.rfc-editor.org/info/rfc6265) | — | 2011-04 | 2026-12-11 | `stable` | IETF-TRUST-LEGAL |
| [IETF RFC 5925 The TCP Authentication Option (TCP-AO)](https://www.rfc-editor.org/info/rfc5925) | — | 2010-07 | 2026-12-11 | `stable` | IETF-TRUST-LEGAL |

## Notes

- Sources are cited by identifier and version, never reproduced. The full third-party
  attribution record, including redistribution restrictions, is in `THIRD_PARTY_NOTICES.md` at
  the repository root.
- A source whose status is not `stable` may still be cited, but the control's reference line
  states the status. Citing a superseded source as though it were current is a finding.
- Each OWASP project was verified individually. OWASP resources do **not** all carry identical
  license terms, and the license recorded for each is the one verified at the source.
- CIS Benchmarks are product- and date-specific. No benchmark version number is asserted
  anywhere in this repository unless it was verified on the CIS site at authoring time.

*255 sources registered. Allowed status values: stable, draft, archived, deprecated, obsolete, under-review.*
