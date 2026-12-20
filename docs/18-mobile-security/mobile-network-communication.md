# Mobile Network Communication Checklist

## Metadata

- **Checklist ID:** MOB-NETWORK
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native, hybrid, and cross-platform Android and iOS applications
  communicating over cellular, Wi-Fi, VPN, or local networks with backend APIs and third-party SDKs
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mobile devices frequently traverse untrusted public Wi-Fi, captive portals, carrier proxies, and
user-installed enterprise/interception certificates. Any cleartext HTTP fallback, bypassed X.509
trust manager, overly broad App Transport Security (ATS) or Network Security Configuration
exception, or fragile hardcoded pin can cause credential interception or permanent app outages.

This checklist specifies verifiable mobile network communication controls aligned with OWASP
MASVS v2.1.0 (`MASVS-NETWORK-1`, `MASVS-NETWORK-2`), IETF RFC 9846 (TLS 1.3), RFC 9525, RFC 8996,
RFC 8705, and RFC 9449.

## 2. Scope

**In scope**

- Mandatory TLS 1.2+/1.3 and cleartext traffic prohibition (`MOB-NETWORK-001`)
- Strict X.509 certificate and hostname verification (`MOB-NETWORK-002`)
- Certificate/public-key pinning with safe rotation strategy (`MOB-NETWORK-003`)
- Platform trust-store isolation and debug proxy exclusion in release (`MOB-NETWORK-004`)
- Secure API endpoint scoping, header hardening, and error handling (`MOB-NETWORK-005`)
- Mutual TLS and sender-constrained tokens for high-sensitivity APIs (`MOB-NETWORK-006`)

**Out of scope**

- Enterprise TLS gateway/server cipher configuration — see
  [TLS Configuration](../12-cryptography-secrets/tls-configuration.md) (`CRY-TLS`)
  and [02 · Network Security](../02-network-security/index.md)
- OAuth 2.0 flow/PKCE authentication rules — see
  [Mobile Authentication](mobile-authentication.md) (`MOB-AUTH`)

## 3. Applicability

- Controls `MOB-NETWORK-001`, `MOB-NETWORK-002`, `MOB-NETWORK-004`, and `MOB-NETWORK-005` apply to
  all production Android and iOS applications making network calls.
- Control `MOB-NETWORK-003` is `Recommended` for high-sensitivity apps controlling their own backend
  endpoints where operational pin rotation is engineered and tested.
- Control `MOB-NETWORK-006` applies as `Advanced` for regulated financial, healthcare, or
  high-assurance enterprise B2E mobile APIs.

## 4. Prerequisites

- **Access required:** Read-only access to Android `network_security_config.xml`, iOS `Info.plist`
  (`NSAppTransportSecurity`), networking client code (`OkHttp`, `URLSession`, `Dio`, `fetch`),
  and staging API endpoints.
- **Permissions:** Auditor access to inspect TLS configs, release artifacts, and perform authorized
  man-in-the-middle test-CA validation on isolated QA devices.
- **Preparation:** Inventory all backend domains, CDN hosts, WebSocket (`wss://`) endpoints, and
  third-party SDK endpoints accessed by the app.
- **Authorisation:** Interception proxy testing on staging devices requires written owner approval.

### Verification safety

- Conduct proxy interception and invalid-certificate tests strictly against staging hosts using
  isolated test devices and QA accounts.

## 5. Security Checklist

### MOB-NETWORK-001 Mandatory TLS 1.2+/1.3 & Cleartext Traffic Prohibition

- **Requirement:** All mobile app network traffic — REST/GraphQL/gRPC APIs, WebSockets (`wss://`),
  media fetches, and third-party SDK calls — must enforce TLS 1.2 or TLS 1.3 (`RFC 9846`, deprecating
  SSLv3/TLS 1.0/1.1 per `RFC 8996`), disabling cleartext HTTP globally via Android Network Security
  Configuration (`cleartextTrafficPermitted="false"`, default since API 28) and iOS App Transport
  Security (`NSAllowsArbitraryLoads` absent or `false`), allowing exceptions only for documented
  scoped hosts with explicit risk acceptance (`MASVS-NETWORK-1`).
- **Security Objective:** Prevent passive eavesdropping, credential theft, and payload tampering on
  untrusted Wi-Fi and cellular networks.
- **Risk:** Permitting arbitrary cleartext loads allows trivial downgrade attacks and exposes
  session tokens, PII, and API payloads to anyone on the local network path.
- **Applicability:** All production Android and iOS applications (including WebViews and SDKs).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect merged Android `AndroidManifest.xml` (`usesCleartextTraffic`) and
     `network_security_config.xml`, and iOS `Info.plist` `NSAppTransportSecurity` dictionary for
     global cleartext allowances or weak `NSExceptionMinimumTLSVersion` settings.
  2. Scan captured staging network traffic confirming zero plaintext `http://` or `ws://` requests
     leave the app during startup, auth, and core user journeys.
- **Expected Result:** Cleartext traffic is blocked globally at the platform policy level, TLS
  1.2+/1.3 is negotiated across all connections, and no unapproved domain exceptions exist.
- **Evidence:** Parsed `network_security_config.xml` / ATS plist review and staging capture summary.
- **Remediation:** Remove `usesCleartextTraffic="true"` and `NSAllowsArbitraryLoads`, enforce
  `cleartextTrafficPermitted="false"`, upgrade endpoints to TLS 1.3/1.2, and document any narrow
  legacy host exceptions with expiry dates.
- **References:** OWASP MASVS v2.1.0 (`MASVS-NETWORK-1`) — <https://mas.owasp.org/>; IETF RFC 9846
  — <https://www.rfc-editor.org/info/rfc9846>; IETF RFC 8996 —
  <https://www.rfc-editor.org/info/rfc8996>

### MOB-NETWORK-002 Strict X.509 Certificate & Hostname Verification

- **Requirement:** Mobile HTTP, WebSocket, and custom TLS clients must perform complete X.509
  certificate chain validation against trusted CAs, check certificate validity dates, and verify
  service identity strictly via `subjectAltName` (`RFC 9525`). Release code must never install
  permissive `X509TrustManager` implementations, `HostnameVerifier` callbacks returning `true`,
  `onReceivedSslError` calling `handler.proceed()`, or iOS `URLSession` challenges blindly
  accepting untrusted `SecTrust` objects.
- **Security Objective:** Defeat active man-in-the-middle impersonation and spoofed TLS endpoints.
- **Risk:** Disabled trust or hostname verification makes TLS completely ineffective, allowing any
  attacker with a self-signed certificate to intercept and modify all encrypted mobile traffic.
- **Applicability:** All Android, iOS, and cross-platform mobile networking layers and WebViews.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run static analysis rules scanning for custom `TrustManager`, `ALLOW_ALL_HOSTNAME_VERIFIER`,
     `proceed()`, `badCertificateCallback`, `rejectUnauthorized: false`, and permissive
     `URLSessionDelegate` trust overrides in release source trees.
  2. Test a staging build against an invalid/expired/mismatched-hostname test certificate,
     verifying the app aborts the connection immediately without proceeding or silently retrying.
- **Expected Result:** Release builds contain zero certificate/hostname validation bypasses and
  reject invalid, expired, self-signed, or wrong-host certificates consistently.
- **Evidence:** SAST bypass scan report and negative TLS validation test log.
- **Remediation:** Delete custom trust-all handlers, rely on OS platform TLS validation stacks, and
  enforce CI build gates failing on TLS bypass patterns.
- **References:** OWASP MASVS v2.1.0 (`MASVS-NETWORK-1`) — <https://mas.owasp.org/>; IETF RFC 9525
  — <https://www.rfc-editor.org/info/rfc9525>; OWASP Mobile Top 10 (2024, `M5`) —
  <https://owasp.org/www-project-mobile-top-10/>

### MOB-NETWORK-003 Certificate/Public-Key Pinning with Safe Rotation Strategy

- **Requirement:** High-sensitivity mobile apps connecting to remote endpoints under the
  organization's direct control should implement identity pinning (`MASVS-NETWORK-2`) — pinning
  **Subject Public Key Info (SPKI) hashes** (not short-lived leaf certificates alone) with at least
  one backup pin, explicit pin expiration dates, and tested out-of-band rotation/rollback plans so
  CA renewal does not brick deployed clients (using Android `<pin-set>` or iOS `NSPinnedDomains` /
  native TrustKit/URLSession pinning, avoiding pins on third-party domains you do not control).
- **Security Objective:** Protect sensitive traffic from compromised public CAs or rogue
  user-installed root certificates on unmanaged devices without creating availability outages.
- **Risk:** Omitting pinning exposes high-value traffic to rogue root CAs; conversely, pinning
  single leaf certs without backup pins or rotation triggers mass client outages on renewal.
- **Applicability:** Regulated, banking, fintech, and high-security mobile apps controlling their
  own backend TLS termination (`Recommended`; assess enterprise proxy compatibility before rollout).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect pinning configuration (`network_security_config.xml` `<pin-set>`, `NSPinnedDomains`,
     or `OkHttp` `CertificatePinner`) confirming SPKI pins, >= 1 backup pin, expiration date, and
     exclusion of third-party CDN/SaaS hosts not owned by the organization.
  2. Test against a staging endpoint presenting an untrusted test CA trusted by the device OS store,
     confirming pinning rejects the connection, and review the CA-rotation runbook.
- **Expected Result:** Owned high-risk API endpoints enforce SPKI pinning with backup pins,
  expiration, and documented rotation procedures; enterprise MDM compatibility is noted if needed.
- **Evidence:** Pinning configuration excerpt, staging rogue-CA rejection log, and rotation runbook.
- **Remediation:** Pin intermediate/SPKI keys with a hot-standby backup key, document CA rotation
  timelines >= 60 days ahead of renewal, and monitor pin-failure telemetry server-side.
- **References:** OWASP MASVS v2.1.0 (`MASVS-NETWORK-2`) — <https://mas.owasp.org/>; Android
  Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-NETWORK-004 Platform Trust Store Isolation & Debug Proxy Exclusion in Release

- **Requirement:** Production Android release builds must trust only the `system` certificate store
  by default (Android 7.0/API 24+ default behavior; do not add `<certificates src="user"/>` to
  `<base-config>` unless explicitly justified for managed enterprise TLS inspection), strip all
  `<debug-overrides>` trust exceptions from release artifacts, and ensure custom proxy/MITM
  environment flags are never enabled in production builds.
- **Security Objective:** Prevent user-installed interception certificates or leftover QA proxy
  settings from silently weakening production transport security.
- **Risk:** Trusting user-added CAs globally lets rogue profiles, ad-blockers, or malware decrypt
  every HTTPS API call on devices where a root certificate is installed.
- **Applicability:** All production Android applications (`API 24+`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Parse `network_security_config.xml` inside the compiled release APK/AAB confirming
     `<base-config>` trusts only `system` CAs and contains no `<certificates src="user"/>` or
     active debug trust overrides (`android:debuggable="false"` disables `<debug-overrides>`).
  2. Install a benign QA CA into the Android user store on a test device and confirm the release
     build refuses to intercept production-mode API traffic.
- **Expected Result:** Release builds trust only system CAs (unless narrowly scoped for documented
  enterprise MDM domains) and disable all debug proxy overrides.
- **Evidence:** Release `network_security_config.xml` audit and user-CA rejection test log.
- **Remediation:** Remove `<certificates src="user"/>` from `<base-config>`, isolate QA CAs
  exclusively inside `<debug-overrides>` or debug build flavors, and verify release packaging.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-NETWORK-1`) —
  <https://mas.owasp.org/>

### MOB-NETWORK-005 Secure API Endpoint Scoping, Header Hardening & Error Handling

- **Requirement:** Mobile builds must connect strictly to approved production environment endpoints
  (no leftover staging/dev/localhost URLs in release artifacts), avoid transmitting sensitive tokens
  or PII in URL query strings (use headers or request bodies), enforce HTTPS on embedded WebSocket/
  GraphQL/file-download links, and surface generic user-facing errors on network/TLS failures
  without exposing raw stack traces, internal hosts, or server headers.
- **Security Objective:** Prevent environment mix-ups, secret leakage in proxy/access logs, and
  verbose error disclosure across mobile API communications.
- **Risk:** Sending tokens in query strings leaks them into server access logs and proxy histories,
  while residual staging endpoints in production binaries often run weaker authentication controls.
- **Applicability:** All production Android and iOS applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Extract URL strings from the compiled release binary and inspect API client definitions to
     verify no staging, dev, debug, or plaintext URLs remain active.
  2. Review intercepted staging API calls confirming tokens/PII travel in headers/bodies (never
     query parameters) and forced offline/500 responses display sanitized error UI.
- **Expected Result:** Release builds reference only approved HTTPS production hosts, keep secrets
  out of URLs, and handle network failures safely without leaking internals.
- **Evidence:** Release binary URL scan report and sample request/error inspection output.
- **Remediation:** Externalize environment endpoints via CI build flavors, move credentials out of
  query parameters into `Authorization` headers, and sanitize client error rendering.
- **References:** OWASP MASVS v2.1.0 (`MASVS-NETWORK-1`, `MASVS-STORAGE-2`) —
  <https://mas.owasp.org/>; OWASP Mobile Top 10 (2024, `M5`, `M8`) —
  <https://owasp.org/www-project-mobile-top-10/>

### MOB-NETWORK-006 Mutual TLS & Sender-Constrained Tokens for High-Sensitivity APIs

- **Requirement:** High-assurance mobile applications (banking, regulated B2E, critical admin
  apps) should bind OAuth access tokens to device-specific, hardware-backed private keys using
  **DPoP** (`RFC 9449`) or **mTLS** client certificates (`RFC 8705`) provisioned securely via
  per-device enrollment (e.g., SCEP/ACME/MDM or hardware attestation), never embedding a shared
  static client certificate across all app installations.
- **Security Objective:** Ensure stolen bearer tokens cannot be replayed from an attacker's machine
  without possessing the non-exportable hardware key inside the enrolled mobile device.
- **Risk:** Bearer tokens stolen via XSS, malware, or proxy logs remain immediately replayable from
  anywhere unless sender-constrained to a hardware-backed device key.
- **Applicability:** High-assurance financial, healthcare, and enterprise zero-trust mobile APIs.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect client key provisioning and token requests verifying keys are uniquely generated per
     device inside Android Keystore / iOS Secure Enclave (never bundled in app assets).
  2. Replay a captured staging access token from a separate host lacking the corresponding private
     key/DPoP proof, confirming immediate rejection (`401`) by the resource server.
- **Expected Result:** Tokens are cryptographically sender-constrained to unique hardware-backed
  device keys and cannot be replayed externally.
- **Evidence:** Per-device key provisioning design review and negative off-device replay log.
- **Remediation:** Implement DPoP (`RFC 9449`) or MDM-provisioned mTLS (`RFC 8705`) using
  non-exportable platform keys and enforce server-side proof validation.
- **References:** IETF RFC 9449 — <https://www.rfc-editor.org/info/rfc9449>; IETF RFC 8705 —
  <https://www.rfc-editor.org/info/rfc8705>; OWASP MASVS v2.1.0 (`MASVS-AUTH-1`, `MASVS-CRYPTO-2`)
  — <https://mas.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-NETWORK-001 | Mandatory TLS 1.2+/1.3 & Cleartext Traffic Prohibition | Required | `NOT-TESTED` | | | | |
| MOB-NETWORK-002 | Strict X.509 Certificate & Hostname Verification | Required | `NOT-TESTED` | | | | |
| MOB-NETWORK-003 | Certificate/Public-Key Pinning with Safe Rotation Strategy | Recommended | `NOT-TESTED` | | | | |
| MOB-NETWORK-004 | Platform Trust Store Isolation & Debug Proxy Exclusion in Release | Required | `NOT-TESTED` | | | | |
| MOB-NETWORK-005 | Secure API Endpoint Scoping, Header Hardening & Error Handling | Required | `NOT-TESTED` | | | | |
| MOB-NETWORK-006 | Mutual TLS & Sender-Constrained Tokens for High-Sensitivity APIs | Advanced | `NOT-TESTED` | | | | |

**Status definitions**

| Status | Meaning |
|---|---|
| `PASS` | Requirement is implemented and was verified. |
| `FAIL` | Requirement is not satisfied. |
| `PARTIAL` | Requirement is partially satisfied. |
| `NOT-TESTED` | Requirement has not been assessed. |
| `N/A` | Requirement does not apply. **A written justification is mandatory.** |

**Summary**

| Metric | Count |
|---|---|
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the mobile API endpoints, TLS
policies, pinning sets, and SDK hosts actually in scope, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- IETF RFC 9846 — <https://www.rfc-editor.org/info/rfc9846> — IETF-TRUST-LEGAL
- IETF RFC 9525 — <https://www.rfc-editor.org/info/rfc9525> — IETF-TRUST-LEGAL
- IETF RFC 8996 — <https://www.rfc-editor.org/info/rfc8996> — IETF-TRUST-LEGAL
- IETF RFC 9449 — <https://www.rfc-editor.org/info/rfc9449> — IETF-TRUST-LEGAL
- IETF RFC 8705 — <https://www.rfc-editor.org/info/rfc8705> — IETF-TRUST-LEGAL
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY
- Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web> —
  APPLE-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
