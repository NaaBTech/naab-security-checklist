# 12 · Cryptography & Secrets Management

**Status:** Planned

## Scope

This domain covers the cryptographic primitives, key material and secret material that the
rest of the repository depends on: which algorithms are acceptable, how keys are generated,
stored, rotated and destroyed, how certificates are issued and revoked, how TLS is
configured, how a public key infrastructure is operated, how secrets are managed, how
passwords are hashed, how random numbers are generated and how cryptographic configuration is
audited.

It covers both **keys** (asymmetric key pairs, symmetric keys, certificate private keys) and
**secrets** (passwords, API tokens, connection strings, shared credentials). The distinction is
maintained throughout because their lifecycles, storage models and failure modes differ
substantially, and because conflating them is a common cause of key material ending up in
the wrong store.

It does **not** cover the algorithm-specific cryptography of a specific platform, such as the
TLS handshake in a web server, which is specified in
[02 · Network Security](../02-network-security/index.md) and here only at the policy level.

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Cryptographic Algorithms | `CRY-ALGO` | Planned |
| Encryption Key Management | `CRY-KM` | Planned |
| Certificate Management | `CRY-CERT` | Planned |
| TLS Configuration | `CRY-TLS` | Planned |
| Public Key Infrastructure (PKI) | `CRY-PKI` | Planned |
| Secrets Management | `CRY-SECRETS` | Planned |
| Key Rotation | `CRY-ROTATION` | Planned |
| Password Hashing | `CRY-HASHING` | Planned |
| Secure Random Number Generation | `CRY-RANDOM` | Planned |
| Cryptographic Configuration Auditing | `CRY-AUDIT` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-57 Part 1 | Rev. 5 | Key management: generation, storage, use, rotation and destruction; key protection levels. |
| NIST SP 800-57 Part 2 | current | Key origins, key agreement and key derivation. |
| NIST SP 800-131A | Rev. 2 | Cryptographic transition and deprecation — the source for algorithm and key-length acceptability. |
| NIST SP 800-52 | Rev. 2 | TLS implementation selection and configuration. **Status: under review.** |
| NIST SP 800-56A | Rev. 3 | Key establishment scheme validation, referenced by RFC 8725. |
| FIPS 140-3 | current | Cryptographic module validation for hardware and software cryptographic modules. |
| IETF RFC 9846 | Jul 2026 | TLS 1.3 — the current protocol specification. |
| IETF RFC 8996 | Mar 2021 | Deprecation of TLS 1.0 and TLS 1.1. |
| IETF RFC 9525 | Nov 2023 | Service identity in TLS — certificate name validation. |
| IETF RFC 8725 | Feb 2020 | JWT best current practices, including key entropy requirements. |
| IETF RFC 7515 / RFC 7516 / RFC 7518 | 2015 | JWS, JWE and JWA algorithms. |
| IETF RFC 4086 | 2005 | Random number generation requirements. |
| OWASP ASVS | v5.0.0 | V11 Cryptography (24 requirements), V12 Secure Communication. |
| OWASP Cheat Sheet Series | — | Cryptographic Storage, Password Storage, TLS, Key Management and Secrets Management cheat sheets. |

## Development Notes

- **Algorithm acceptability is version-stated.** A named algorithm is always accompanied by
  the standard that accepts it and the status of that standard, so that a deprecated
  algorithm cannot persist unnoticed through a citation.
- **Key separation is explicit.** Where a control requires a key to be used for exactly one
  purpose, the requirement states the separation and the verification procedure demonstrates
  it. Re-using a key across signing, encryption and authentication is treated as a finding.
- **Secrets are never written into documentation.** Verification procedures use placeholders
  such as `<secret-value>` and never contain a real credential, a live URL with a token, or
  a key.
- **Entropy and hashing parameters are stated with their basis.** Password hashing memory and
  iteration settings are given with the recommendation source and the hardware assumption
  they were calibrated for, and are expressed so an operator can compute the cost on their own
  hardware.

## Related Domains

- [02 · Network Security](../02-network-security/index.md) — transport security and network
  device key material.
- [06 · Database Security](../06-database-security/index.md) — database encryption keys.
- [07 · Cloud Security](../07-cloud-security/index.md) — cloud key management services.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — detection of
  cryptographic misuse and key compromise.
