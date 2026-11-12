# 04 · Web Application Security

**Status:** In Progress

## Scope

This domain covers the security of the application as it is presented to the browser: how it
authenticates users, authorises their actions, maintains session state, handles untrusted
input and output, exposes files, sets security headers and cookies, manages configuration and
reports errors.

It is written against **OWASP ASVS v5.0.0** as the primary source of verifiable requirements,
with **OWASP WSTG v4.2** supplying the testing methodology for the verification procedures, and
**OWASP Top 10:2025** used as a risk-awareness lens. The Top 10 is deliberately *not* the
backbone: it is a short list of awareness categories, and several of its 2025 categories —
notably A03 Software Supply Chain Failures and A10 Mishandling of Exceptional Conditions —
do not map cleanly onto a single web-application control. The complete requirement set comes
from ASVS, which is written to be verifiable.

This domain does **not** cover the API-only surface; see
[05 · API & Web Services Security](../05-api-web-services-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Web Application Architecture Security | `WEB-ARCH` | Planned |
| Authentication Security | `WEB-AUTH` | Planned |
| Authorization and Access Control | `WEB-AUTHZ` | Planned |
| Session Management | `WEB-SESS` | Planned |
| Input Validation | `WEB-INPUT` | Planned |
| Output Encoding | `WEB-OUTPUT` | Planned |
| SQL Injection Prevention | `WEB-SQLI` | Planned |
| Cross-Site Scripting (XSS) | `WEB-XSS` | Planned |
| Cross-Site Request Forgery (CSRF) | `WEB-CSRF` | Planned |
| Server-Side Request Forgery (SSRF) | `WEB-SSRF` | Planned |
| File Upload Security | `WEB-UPLOAD` | Planned |
| File Download Security | `WEB-DOWNLOAD` | Planned |
| Path Traversal | `WEB-PATH` | Planned |
| Security Headers | `WEB-HEADERS` | Planned |
| CORS Configuration | `WEB-CORS` | Planned |
| Cookie Security | `WEB-COOKIE` | Planned |
| Cryptographic Security | `WEB-CRYPTO` | Planned |
| Error Handling | `WEB-ERRORS` | Planned |
| Business Logic Security | `WEB-BIZLOGIC` | Planned |
| Multi-Tenant Application Security | `WEB-MULTITENANT` | Planned |
| Web Application Configuration | `WEB-CONFIG` | Planned |
| Web Application Security Testing | `WEB-TESTING` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| OWASP ASVS | v5.0.0 | Primary source of verifiable requirements. Relevant chapters: V1 Encoding and Sanitization, V2 Validation and Business Logic, V3 Web Frontend Security, V5 File Handling, V6 Authentication, V7 Session Management, V8 Authorization, V9 Self-contained Tokens, V10 OAuth and OIDC, V11 Cryptography, V12 Secure Communication, V13 Configuration, V14 Data Protection, V15 Secure Coding and Architecture, V16 Security Logging and Error Handling. |
| OWASP Web Security Testing Guide | v4.2 | Testing methodology behind each verification procedure. Cite as `WSTG-v42-<category>-<number>`. |
| OWASP Top 10 | 2025 | Risk-awareness reference only: A01 Broken Access Control, A02 Security Misconfiguration, A04 Cryptographic Failures, A05 Injection, A06 Insecure Design, A07 Authentication Failures, A08 Software or Data Integrity Failures, A09 Security Logging and Alerting Failures, A10 Mishandling of Exceptional Conditions. |
| OWASP Cheat Sheet Series | — | Authentication, session management, CSRF, XSS prevention, SQL injection prevention, file upload, REST security and input validation cheat sheets. |
| IETF RFC 9846 | Jul 2026 | TLS 1.3 — transport security for the application edge. |
| IETF RFC 9525 | Nov 2023 | Certificate identity validation for TLS. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | Supporting control families for programmes that audit against a control catalogue. |
| NIST SP 800-218 (SSDF) | 1.1 | Secure development practices that produce the application these checklists assess. |

## Development Notes

- **ASVS citations are mechanically verified.** Every requirement identifier cited in this
  domain is checked against the vendored ASVS 5.0.0 requirement list by the validator. An
  identifier that does not exist fails the build.
- **Level-aware framing.** ASVS v5.0.0 replaced the Level 1/2/3 concept with a single
  requirement set plus a verification-level expectation per requirement. Where a control's
  verification effort depends on the applicable level, the dependency is stated explicitly
  rather than assumed.
- **Framework neutrality.** The requirements state the security property. Language- and
  framework-specific implementation (how to set a cookie attribute in a given stack) is
  avoided in the control body and lives in the technology profiles.
- **Testing safety.** Procedures are classified as passive or active. Active procedures — for
  example, stored XSS proof-of-concept injection — state the authorisation requirement and
  the cleanup step.

## Related Domains

- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — API
  authentication, object-level authorisation and token formats.
- [06 · Database Security](../06-database-security/index.md) — the data layer reached through
  the injection and access controls specified here.
- [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md) — how
  the application in this domain is built and tested.
- [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md) — transport
  security and DNS controls that underpin the application's reachability.
