# 10 · Identity & Access Management

**Status:** Planned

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

| Checklist | Checklist ID | Status |
|---|---|---|
| Identity and Access Management | `IAM-CORE` | Planned |
| Multi-Factor Authentication | `IAM-MFA` | Planned |
| Single Sign-On | `IAM-SSO` | Planned |
| Password Policies | `IAM-PASSWORD` | Planned |
| Privileged Access Management | `IAM-PAM` | Planned |
| Role-Based Access Control | `IAM-RBAC` | Planned |
| Attribute-Based Access Control | `IAM-ABAC` | Planned |
| User Lifecycle Management | `IAM-LIFECYCLE` | Planned |
| Service Accounts | `IAM-SERVICE` | Planned |
| Machine Identities | `IAM-MACHINE` | Planned |
| Access Reviews | `IAM-REVIEWS` | Planned |
| Account Recovery Security | `IAM-RECOVERY` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-63 | Rev. 3 | Digital identity guidelines: identity proofing, enrolment and authentication. **Confirm the current revision at authoring time** — SP 800-63-4 was published as a final revision. |
| NIST SP 800-63B | current revision | Authenticator and authentication lifecycle requirements. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | AC and IA control families, including AC-6 Least Privilege, AC-2 Account Management, IA-2 Identification and Authentication. |
| NIST SP 800-207 | Aug 2020 | Zero Trust continuous verification and per-session authorisation. |
| OWASP ASVS | v5.0.0 | V6 Authentication (47 requirements), V7 Session Management, V8 Authorization, V9 Self-contained Tokens. |
| IETF RFC 9700 (BCP 240) | Jan 2025 | OAuth 2.0 security requirements for federated and delegated access. |
| IETF RFC 8725 (BCP 225) | Feb 2020 | JWT validation requirements. |
| IETF RFC 9700 / RFC 8414 / RFC 9207 | 2025 / 2018 / 2022 | OAuth authorisation server metadata and issuer identification. |
| OpenID Connect Core 1.0 | Nov 2014 | Core OIDC protocol behaviour, including `nonce`, `state` and ID token validation. |
| WebAuthn Level 2 / Level 3 | current | Phishing-resistant authentication factor requirements. |
| FIDO2 / CTAP2 | current | Authenticator transport and attestation behaviour. |
| CIS Controls | v8.1 | Account management and access control safeguards. |

## Development Notes

- **Phishing resistance is separated from factor count.** Two factors of the same type
  (password plus SMS code) do not satisfy a phishing-resistant control. The MFA checklist
  distinguishes possession, knowledge and inheritance factors and their resistance to
  credential replay.
- **Account recovery is treated as an authentication path.** Recovery mechanisms that bypass
  the normal factor policy are specified as controls in their own right, because recovery is
  where strong authentication is most often undermined.
- **Machine identities are not service accounts.** The distinction matters operationally:
  machine identities are workload credentials and are addressed by the machine identity
  checklist; service accounts are human-operated, non-interactive accounts owned by a team.
- **Access review evidence.** The review checklist requires a dated, attributable record
  showing who approved which entitlement, not merely a report that a campaign ran.

## Related Domains

- [03 · Server & OS Security](../03-server-os-security/index.md) — local accounts, sudo and
  Windows privilege assignment.
- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — token
  issuance, scopes and audience.
- [07 · Cloud Security](../07-cloud-security/index.md) — cloud IAM is the largest identity
  estate in most organisations.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — segregation of
  duties and the roles that own these controls.
