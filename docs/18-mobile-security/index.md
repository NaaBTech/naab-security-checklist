---
title: 18 Mobile Security
---

# 18 · Mobile Security

**Status:** Draft

*Draft / Authoring Complete — 11 checklists, 66 verifiable controls (awaiting independent technical
review). Last updated: 2026-12-20.*

## Scope

This domain covers the security of mobile applications and the devices they run on:
Android platform security, iOS platform security, mobile application security as a whole,
mobile authentication, mobile data storage, secure inter-process communication, mobile
network communication, mobile cryptography, mobile runtime protection, mobile application
testing, and mobile device management.

It is written against **OWASP MASVS v2.1.0** as the primary source of verifiable
requirements, with **MASTG** supplying the testing methodology, **MASWE** supplying the
weakness taxonomy, and the official Android and Apple platform documentation supplying the
implementation detail.

MASVS v2 introduced a structural change from v1: the requirements are now organised into
eight categories — MASVS-STORAGE, MASVS-CRYPTO, MASVS-AUTH, MASVS-NETWORK, MASVS-PLATFORM,
MASVS-CODE, MASVS-RESILIENCE and MASVS-PRIVACY — with MASVS-PRIVACY added in v2.1.0.
Control identifiers in this domain therefore reference the category requirement IDs directly.

Mobile security has genuine differences from server and web security that justify a separate
domain: the device is shared, the operating system is typically not under the organisation's
control, the application sandbox boundary is weaker than a server's, the device frequently
holds a rich set of sensors and personal data, and the platform update model is outside the
developer's direct control.

## Planned Checklists

| Checklist | Checklist ID | Controls | Status |
|---|---|---:|---|
| [Android Security](android-security.md) | `MOB-ANDROID` | 6 | Draft / Authoring Complete |
| [iOS Security](ios-security.md) | `MOB-IOS` | 6 | Draft / Authoring Complete |
| [Mobile Application Security](mobile-application-security.md) | `MOB-APP` | 6 | Draft / Authoring Complete |
| [Mobile Authentication](mobile-authentication.md) | `MOB-AUTH` | 6 | Draft / Authoring Complete |
| [Mobile Data Storage](mobile-data-storage.md) | `MOB-STORAGE` | 6 | Draft / Authoring Complete |
| [Secure Inter-Process Communication](secure-ipc.md) | `MOB-IPC` | 6 | Draft / Authoring Complete |
| [Mobile Network Communication](mobile-network-communication.md) | `MOB-NETWORK` | 6 | Draft / Authoring Complete |
| [Mobile Cryptography](mobile-cryptography.md) | `MOB-CRYPTO` | 6 | Draft / Authoring Complete |
| [Mobile Runtime Protection](mobile-runtime-protection.md) | `MOB-RUNTIME` | 6 | Draft / Authoring Complete |
| [Mobile Application Testing](mobile-application-testing.md) | `MOB-TESTING` | 6 | Draft / Authoring Complete |
| [Mobile Device Management](mobile-device-management.md) | `MOB-MDM` | 6 | Draft / Authoring Complete |

### Summary & Quick Navigation

- **Totals:** 11 checklists · 66 controls (`Required`: 51 · `Recommended`: 13 · `Advanced`: 2)
- **Verification types:** `Automated`: 29 · `Hybrid`: 19 · `Manual`: 18
- **Standards mapping:** [`../mappings/owasp-masvs.csv`](../mappings/owasp-masvs.csv) (43 rows across
  all 24 MASVS v2.1.0 controls), plus representative Domain 18 rows in `nist-csf.csv` and
  `nist-sp-800-53.csv`.
- **Quick start:** Start with `MOB-ANDROID` / `MOB-IOS` for OS platform floors, `MOB-APP` /
  `MOB-AUTH` / `MOB-STORAGE` / `MOB-NETWORK` / `MOB-CRYPTO` / `MOB-IPC` for core app security,
  `MOB-RUNTIME` for resilience, `MOB-TESTING` for MASTG v2.0.0 verification, and `MOB-MDM` for
  enterprise device fleet governance.

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| OWASP MASVS | v2.1.0 | Primary source. MASVS-STORAGE, MASVS-CRYPTO, MASVS-AUTH, MASVS-NETWORK, MASVS-PLATFORM, MASVS-CODE, MASVS-RESILIENCE, MASVS-PRIVACY. |
| OWASP MASTG | v2.0.0 (verified 2026-12-20) | Mobile application security testing methodology (modular atomic tests `MASTG-TEST-XXXX`). |
| OWASP MASWE | continuously updated (verified 2026-12-20) | Mobile weakness enumeration (`MASWE-XXXX`). |
| OWASP Mobile Top 10 | 2024 (verified 2026-12-20) | Risk-awareness reference (`M1`–`M10`). |
| Android Security documentation | current API level | Android platform permissions, Keystore, network security configuration, Verified Boot, app signing. |
| Apple Platform Security | current OS version | iOS data protection classes, keychain, Secure Enclave, ATS, App Attest. |
| NIST SP 800-124 Rev. 2 | — | Enterprise mobile device management guidance. |
| NIST SP 800-63-4 / SP 800-63B-4 | Jul 2025 | Digital identity and authentication factor requirements applied to mobile authentication (supersedes Rev. 3). |
| IETF RFC 9846 | Jul 2026 | TLS 1.3 for mobile network communication. |

## Development Notes

- **Platform versions are stated.** Android permission model, background execution limits
  and network security configuration differ materially between API levels, and iOS data
  protection classes and privacy manifests differ between releases. Every control states the
  platform version it applies to, and where a behaviour differs by version, the differences
  are stated rather than averaged.
- **The device is not trusted by default.** Controls assume the device may be compromised,
  out of date, or shared with another user, and verification does not rely on client-side
  state alone for any authorisation decision.
- **Runtime protection is distinct from store trust.** MASVS-RESILIENCE addresses
  tampering, reverse engineering and runtime instrumentation. It is separated from the
  source and build controls, because a control that prevents instrumentation is satisfied
  differently from one that prevents a modified binary from being distributed.
- **Testing is separated from requirements.** The testing checklist covers how MASVS
  requirements are verified in practice — static analysis, dynamic analysis, network
  interception and device-level instrumentation — and the authorisation requirement for
  testing a production application.

## Related Domains

- [17 · Endpoint Security](../17-endpoint-security/index.md) — endpoint management
  principles that extend to mobile device management.
- [10 · Identity & Access Management](../10-identity-access-security/index.md) —
  authentication factors and account recovery.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) —
  cryptographic primitives and key management.
- [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) — privacy
  requirements, including MASVS-PRIVACY.
