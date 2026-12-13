---
title: 18 Mobile Security
---

# 18 · Mobile Security

**Status:** Planned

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

| Checklist | Checklist ID | Status |
|---|---|---|
| Android Security | `MOB-ANDROID` | Planned |
| iOS Security | `MOB-IOS` | Planned |
| Mobile Application Security | `MOB-APP` | Planned |
| Mobile Authentication | `MOB-AUTH` | Planned |
| Mobile Data Storage | `MOB-STORAGE` | Planned |
| Secure Inter-Process Communication | `MOB-IPC` | Planned |
| Mobile Network Communication | `MOB-NETWORK` | Planned |
| Mobile Cryptography | `MOB-CRYPTO` | Planned |
| Mobile Runtime Protection | `MOB-RUNTIME` | Planned |
| Mobile Application Testing | `MOB-TESTING` | Planned |
| Mobile Device Management | `MOB-MDM` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| OWASP MASVS | v2.1.0 | Primary source. MASVS-STORAGE, MASVS-CRYPTO, MASVS-AUTH, MASVS-NETWORK, MASVS-PLATFORM, MASVS-CODE, MASVS-RESILIENCE, MASVS-PRIVACY. |
| OWASP MASTG | version confirmed at authoring time | Mobile application security testing methodology. |
| OWASP MASWE | version confirmed at authoring time | Mobile weakness enumeration. |
| OWASP Mobile Top 10 | current | Risk-awareness reference. |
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
