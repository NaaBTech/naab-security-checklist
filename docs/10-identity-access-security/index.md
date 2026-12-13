---
title: 10 Identity and Access Management
---

# 10 · Identity & Access Management

**Status:** Draft

## Scope

This domain covers the full lifecycle of a digital identity: how it is created, what it
proves, what it may do, how it is reviewed, how it is recovered and how it is retired. It
includes multi-factor authentication, single sign-on, password policy, privileged access
management, role-based and attribute-based access control, the user lifecycle, service
accounts, machine identities, access reviews and account recovery.

Identity is the control plane for almost every other domain in this repository. A firewall
rule, a database grant and an API token all ultimately resolve to a subject and an
entitlement, so this domain is written to be usable on its own and referenced from the others
rather than duplicated.

It does **not** cover the host-level account and group management, which is
[03 · Server & OS Security](../03-server-os-security/index.md), nor the cryptographic
mechanisms themselves, which are
[12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md).

## Planned Checklists

All 12 planned checklists in this domain are authored at **Draft** status (`Authoring Complete`
review state; awaiting independent technical review before promotion to `Published`).

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Identity and Access Management | `IAM-CORE` | Draft | Authoring Complete | 6 | [View](identity-and-access-management.md) |
| Multi-Factor Authentication | `IAM-MFA` | Draft | Authoring Complete | 6 | [View](multi-factor-authentication.md) |
| Single Sign-On | `IAM-SSO` | Draft | Authoring Complete | 6 | [View](single-sign-on.md) |
| Password Policies | `IAM-PASSWORD` | Draft | Authoring Complete | 6 | [View](password-policies.md) |
| Privileged Access Management | `IAM-PAM` | Draft | Authoring Complete | 6 | [View](privileged-access-management.md) |
| Role-Based Access Control | `IAM-RBAC` | Draft | Authoring Complete | 6 | [View](role-based-access-control.md) |
| Attribute-Based Access Control | `IAM-ABAC` | Draft | Authoring Complete | 6 | [View](attribute-based-access-control.md) |
| User Lifecycle Management | `IAM-LIFECYCLE` | Draft | Authoring Complete | 6 | [View](user-lifecycle-management.md) |
| Service Accounts | `IAM-SERVICE` | Draft | Authoring Complete | 6 | [View](service-accounts.md) |
| Machine Identities | `IAM-MACHINE` | Draft | Authoring Complete | 6 | [View](machine-identities.md) |
| Access Reviews | `IAM-REVIEWS` | Draft | Authoring Complete | 6 | [View](access-reviews.md) |
| Account Recovery Security | `IAM-RECOVERY` | Draft | Authoring Complete | 6 | [View](account-recovery-security.md) |
| **Total** | | | | **72** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 12 security documents · 72 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 49 · `Recommended`: 19 · `Advanced`: 4 |
| **Verification types** | `Automated`: 34 · `Hybrid`: 34 · `Manual`: 4 |
| **Related environment profiles** | [`cloud-environment.md`](../profiles/cloud-environment.md), [`internet-facing-web-application.md`](../profiles/internet-facing-web-application.md) |
| **Standards mappings** | [`owasp-asvs.csv`](../mappings/owasp-asvs.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv), [`nist-csf.csv`](../mappings/nist-csf.csv), [`owasp-top10.csv`](../mappings/owasp-top10.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-63-4 | Jul 2025 | Digital identity guidelines: identity proofing, enrolment and authentication (supersedes Rev. 3). |
| NIST SP 800-63B-4 | Jul 2025 | Authenticator and authentication lifecycle requirements. |
| NIST SP 800-63C-4 | Jul 2025 | Federation protocols, assertions and token binding. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | AC and IA control families, including AC-6 Least Privilege, AC-2 Account Management, IA-2 Identification and Authentication. |
| NIST SP 800-207 | Aug 2020 | Zero Trust continuous verification and per-session authorisation. |
| OWASP ASVS | v5.0.0 | V6 Authentication, V7 Session Management, V8 Authorization, V9 Self-contained Tokens, V10 OAuth and OIDC. |
| OWASP Cheat Sheet Series | — | Authentication, Password Storage, Forgot Password and Session Management guidance. |
| IETF RFC 9700 (BCP 240) | Jan 2025 | OAuth 2.0 security requirements for federated and delegated access. |
| IETF RFC 8725 (BCP 225) | Feb 2020 | JWT validation requirements. |
| IETF RFC 8414 / RFC 9207 | 2018 / 2022 | OAuth authorisation server metadata and issuer identification. |
| OpenID Connect Core 1.0 | Nov 2014 | Core OIDC protocol behaviour, including `nonce`, `state` and ID token validation. |
| OpenID Connect Discovery / Back-Channel Logout 1.0 | 2014 / 2022 | Provider metadata discovery and coordinated server-to-server `logout+jwt` termination. |
| W3C WebAuthn Level 3 | Level 3 | Phishing-resistant public-key credential authentication API binding assertions to relying-party origin. |
| FIDO2 / CTAP2 | CTAP 2 | Hardware and roaming authenticator transport and attestation behaviour. |
| CIS Controls | v8.1 | Account management and access control safeguards (identifiers and alignment only). |

## Development Notes

- **Phishing resistance is separated from factor count.** Two factors of the same type
  (password plus SMS code) do not satisfy a phishing-resistant control. The MFA checklist
  (`IAM-MFA`) distinguishes possession, knowledge and inheritance factors and mandates
  W3C WebAuthn Level 3 / FIDO2 CTAP2 origin-bound authenticators for high-risk access.
- **Account recovery is treated as an authentication path.** Recovery mechanisms that bypass
  the normal factor policy are specified as controls in their own right (`IAM-RECOVERY`),
  because recovery is where strong authentication is most often undermined.
- **Machine identities are not service accounts.** The distinction matters operationally:
  machine identities are workload credentials (`IAM-MACHINE`); service accounts are
  human-operated, non-interactive accounts owned by a team (`IAM-SERVICE`).
- **Access review evidence.** The review checklist (`IAM-REVIEWS`) requires a dated,
  attributable record showing who approved which entitlement, not merely a report that a
  campaign ran.

## Related Domains

- [03 · Server & OS Security](../03-server-os-security/index.md) — local accounts, sudo and
  Windows privilege assignment.
- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — token
  issuance, scopes and audience.
- [07 · Cloud Security](../07-cloud-security/index.md) — cloud IAM is the largest identity
  estate in most organisations.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — segregation of
  duties and the roles that own these controls.
