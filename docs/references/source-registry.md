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
| [OWASP Mobile Application Security Testing Guide](https://mas.owasp.org/MASTG/) | — | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Mobile Application Security Weakness Enumeration](https://mas.owasp.org/MASWE/) | — | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Top 10 for LLM and GenAI Applications](https://genai.owasp.org/llm-top-10/) | 2025 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | — | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |
| [OWASP Top 10 Proactive Controls](https://owasp.org/www-project-proactive-controls/) | 2018 | — | 2026-11-12 | `stable` | CC-BY-SA-4.0 |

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
| [NIST SP 800-63 Digital Identity Guidelines](https://csrc.nist.gov/pubs/sp/800/63/3/final) | 3 | 2020-06 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST SP 800-131A Transitioning Cryptographic Technologies](https://csrc.nist.gov/pubs/sp/800/131/a/r2/final) | 2 | 2018-11 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) | 1.0 | 2023-01-26 | 2026-11-12 | `under-review` | US-GOV-PUBLIC-DOMAIN |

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
| [IETF HTTP/3 (RFC 9101)](https://www.rfc-editor.org/info/rfc9101) | — | 2022-02 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF HTTP Semantics (RFC 9110)](https://www.rfc-editor.org/info/rfc9110) | — | 2022-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Certificate Transparency (RFC 6962)](https://www.rfc-editor.org/info/rfc6962) | — | 2013-06 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DNSSEC Protocol (RFC 4033)](https://www.rfc-editor.org/info/rfc4033) | — | 2005-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DNSSEC Resource Records (RFC 4034)](https://www.rfc-editor.org/info/rfc4034) | — | 2005-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF SPF (RFC 6376)](https://www.rfc-editor.org/info/rfc6376) | — | 2011-09 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DMARC (RFC 7489)](https://www.rfc-editor.org/info/rfc7489) | — | 2015-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF DANE (RFC 7208)](https://www.rfc-editor.org/info/rfc7208) | — | 2014-04 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF URI Generic Syntax (RFC 3986)](https://www.rfc-editor.org/info/rfc3986) | — | 2005-01 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF Key words for use in RFCs (RFC 2119)](https://www.rfc-editor.org/info/rfc2119) | — | 1997-03 | 2026-11-12 | `stable` | IETF-TRUST-LEGAL |
| [IETF TLS 1.3 (RFC 8446)](https://www.rfc-editor.org/info/rfc8446) | — | 2018-08 | 2026-11-12 | `obsolete` | IETF-TRUST-LEGAL |

## Vendor documentation

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [Kernel.org and Linux Distribution Security Documentation](https://www.kernel.org/doc/html/latest/) | — | — | 2026-11-12 | `stable` | VARIOUS-VENDOR |
| [Microsoft Windows Security Documentation](https://learn.microsoft.com/en-us/windows/security/) | — | — | 2026-11-12 | `stable` | MICROSOFT-PROPRIETARY |
| [Docker Documentation](https://docs.docker.com/) | — | — | 2026-11-12 | `stable` | APACHE-2.0 |
| [Kubernetes Documentation](https://kubernetes.io/docs/home/) | — | — | 2026-11-12 | `stable` | CC-BY-4.0 |
| [AWS Security Documentation](https://docs.aws.amazon.com/security/) | — | — | 2026-11-12 | `stable` | PROPRIETARY |
| [Microsoft Azure Security Documentation](https://learn.microsoft.com/en-us/azure/security/) | — | — | 2026-11-12 | `stable` | MICROSOFT-PROPRIETARY |
| [Google Cloud Security Documentation](https://cloud.google.com/security/docs) | — | — | 2026-11-12 | `stable` | PROPRIETARY |

## Other registered sources

| Source | Version | Published | Verified | Status | Licence |
|---|---|---|---|---|---|
| [NIST AI RMF Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | 1 | 2024-07-26 | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |
| [Systems Security and Privacy Engineering](https://csrc.nist.gov/pubs/sp/800/160/final) | 1 | — | 2026-11-12 | `draft` | US-GOV-PUBLIC-DOMAIN |
| [Cybersecurity Supply Chain Risk Management Practices](https://csrc.nist.gov/pubs/sp/800/161/final) | 1 | — | 2026-11-12 | `stable` | US-GOV-PUBLIC-DOMAIN |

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

*62 sources registered. Allowed status values: stable, draft, archived, deprecated, obsolete, under-review.*
