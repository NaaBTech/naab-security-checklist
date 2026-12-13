---
title: 04 Web Application Security
---

# 04 · Web Application Security

**Status:** Draft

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

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Web Account Abuse Protection | WEB-ACCTABUSE | Draft | Authoring Complete | 9 | [web-account-abuse-protection.md](web-account-abuse-protection.md) |
| Web Application Architecture Security | WEB-ARCH | Draft | Authoring Complete | 9 | [web-application-architecture-security.md](web-application-architecture-security.md) |
| Web Application Security Monitoring | WEB-APPMON | Draft | Authoring Complete | 6 | [web-application-monitoring.md](web-application-monitoring.md) |
| Web Application Security Testing | WEB-TESTING | Draft | Authoring Complete | 7 | [web-application-security-testing.md](web-application-security-testing.md) |
| Web Authentication Recovery | WEB-AUTHRECOVERY | Draft | Authoring Complete | 9 | [web-authentication-recovery.md](web-authentication-recovery.md) |
| Web Authentication Security | WEB-AUTH | Draft | Authoring Complete | 9 | [web-authentication-security.md](web-authentication-security.md) |
| Web Authorization Security | WEB-AUTHZ | Draft | Authoring Complete | 9 | [web-authorization-security.md](web-authorization-security.md) |
| Web Browser Security | WEB-BROWSERSEC | Draft | Authoring Complete | 7 | [web-browser-security.md](web-browser-security.md) |
| Web Business Logic Security | WEB-BIZLOGIC | Draft | Authoring Complete | 9 | [web-business-logic-security.md](web-business-logic-security.md) |
| Web Command and Template Injection | WEB-CMDTEMPL | Draft | Authoring Complete | 8 | [web-command-template-injection.md](web-command-template-injection.md) |
| Web Cookie Security | WEB-COOKIE | Draft | Authoring Complete | 7 | [web-cookie-security.md](web-cookie-security.md) |
| CORS Security | WEB-CORS | Draft | Authoring Complete | 9 | [web-cors-security.md](web-cors-security.md) |
| Web Cryptographic Security | WEB-CRYPTO | Draft | Authoring Complete | 9 | [web-cryptographic-security.md](web-cryptographic-security.md) |
| Web CSRF Protection | WEB-CSRF | Draft | Authoring Complete | 9 | [web-csrf-protection.md](web-csrf-protection.md) |
| Error Handling | WEB-ERRLOG | Draft | Authoring Complete | 9 | [web-error-handling.md](web-error-handling.md) |
| File Storage, Download and Temporary File Security | WEB-FILESTORE | Draft | Authoring Complete | 9 | [web-file-storage-download.md](web-file-storage-download.md) |
| File Upload Security | WEB-FILEUPLOAD | Draft | Authoring Complete | 9 | [web-file-upload-security.md](web-file-upload-security.md) |
| Web Input Validation | WEB-INPUT | Draft | Authoring Complete | 8 | [web-input-validation.md](web-input-validation.md) |
| Web Multi-Factor Authentication | WEB-MFA | Draft | Authoring Complete | 7 | [web-multi-factor-authentication.md](web-multi-factor-authentication.md) |
| Multi-Tenant Application Architecture | WEB-MTARCH | Draft | Authoring Complete | 8 | [web-multi-tenant-architecture.md](web-multi-tenant-architecture.md) |
| Web Object and Function Authorization | WEB-OBJAUTHZ | Draft | Authoring Complete | 9 | [web-object-function-authorization.md](web-object-function-authorization.md) |
| Web Output Encoding and XSS | WEB-OUTENC | Draft | Authoring Complete | 8 | [web-output-encoding-xss.md](web-output-encoding-xss.md) |
| Web Password Security | WEB-PWD | Draft | Authoring Complete | 8 | [web-password-security.md](web-password-security.md) |
| Web Password Storage | WEB-PWDSTORE | Draft | Authoring Complete | 6 | [web-password-storage.md](web-password-storage.md) |
| Race Conditions and Concurrency Abuse | WEB-RACE | Draft | Authoring Complete | 7 | [web-race-conditions.md](web-race-conditions.md) |
| Web Security Boundaries and Trust Zones | WEB-BOUNDARY | Draft | Authoring Complete | 8 | [web-security-boundaries-trust-zones.md](web-security-boundaries-trust-zones.md) |
| Security Event Logging | WEB-SECEVTLOG | Draft | Authoring Complete | 9 | [web-security-event-logging.md](web-security-event-logging.md) |
| Sensitive Business Operation Protection | WEB-SENSBIZOP | Draft | Authoring Complete | 8 | [web-sensitive-business-operations.md](web-sensitive-business-operations.md) |
| Sensitive Data Exposure | WEB-SENSDATA | Draft | Authoring Complete | 9 | [web-sensitive-data-exposure.md](web-sensitive-data-exposure.md) |
| Web Session Control | WEB-SESSCTRL | Draft | Authoring Complete | 8 | [web-session-control.md](web-session-control.md) |
| Web Session Management | WEB-SESS | Draft | Authoring Complete | 7 | [web-session-management.md](web-session-management.md) |
| Web SQL Injection Prevention | WEB-SQLI | Draft | Authoring Complete | 9 | [web-sql-injection-prevention.md](web-sql-injection-prevention.md) |
| SSRF, Header Injection, Parameter Pollution and Path Traversal | WEB-SSRFHPP | Draft | Authoring Complete | 9 | [web-ssrf-header-pollution.md](web-ssrf-header-pollution.md) |
| Web Tenant Authorization | WEB-TENANTAUTHZ | Draft | Authoring Complete | 8 | [web-tenant-authorization.md](web-tenant-authorization.md) |
| Tenant Data Leakage Prevention | WEB-TENANTLEAK | Draft | Authoring Complete | 9 | [web-tenant-data-leakage.md](web-tenant-data-leakage.md) |
| Tenant Isolation | WEB-TENANTISO | Draft | Authoring Complete | 9 | [web-tenant-isolation.md](web-tenant-isolation.md) |
| Tenant Resource Isolation | WEB-TENANTRES | Draft | Authoring Complete | 8 | [web-tenant-resource-isolation.md](web-tenant-resource-isolation.md) |
| Web Threat Modeling | WEB-THREAT | Draft | Authoring Complete | 7 | [web-threat-modeling.md](web-threat-modeling.md) |
| **Total** | | | | **312** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 38 security documents · 312 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 288 · `Recommended`: 24 · `Advanced`: 0 |
| **Verification types** | `Automated`: 1 · `Hybrid`: 10 · `Manual`: 301 |
| **Related environment profiles** | [`internet-facing-web-application.md`](../profiles/internet-facing-web-application.md), [`saas-multi-tenant-platform.md`](../profiles/saas-multi-tenant-platform.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv), [`owasp-asvs.csv`](../mappings/owasp-asvs.csv), [`owasp-top10.csv`](../mappings/owasp-top10.csv), [`owasp-wstg.csv`](../mappings/owasp-wstg.csv) |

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
