# Mobile Authentication Checklist

## Metadata

- **Checklist ID:** MOB-AUTH
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native and hybrid Android and iOS applications implementing user
  authentication, local biometric unlock, session management, or OAuth 2.0/OIDC sign-in
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mobile apps are public OAuth 2.0 clients that cannot safely embed static client secrets and execute
on devices the organization does not fully control. Common failures include performing OAuth flows
in embedded WebViews, omitting PKCE, wiring biometrics as a boolean client-side gate rather than a
cryptographic Keystore/Keychain operation, and leaving refresh tokens valid indefinitely after
logout or device loss.

This checklist specifies verifiable mobile authentication controls aligned with OWASP MASVS v2.1.0
(`MASVS-AUTH-1` through `MASVS-AUTH-3`), IETF RFC 8252 (OAuth 2.0 for Native Apps), RFC 7636
(PKCE), RFC 9700, NIST SP 800-63-4 / SP 800-63B-4, and W3C WebAuthn.

## 2. Scope

**In scope**

- OAuth 2.0 native app flow with external user-agents and PKCE (`MOB-AUTH-001`)
- Backend-enforced authentication and zero client-only trust (`MOB-AUTH-002`)
- Cryptographically bound local biometric authentication (`MOB-AUTH-003`)
- Step-up authentication for sensitive operations (`MOB-AUTH-004`)
- Secure session lifecycle, token rotation, and remote revocation (`MOB-AUTH-005`)
- Device-bound passkeys and phishing-resistant mobile MFA (`MOB-AUTH-006`)

**Out of scope**

- Enterprise IdP architecture, SSO governance, and directory federation — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Low-level token storage vaults on disk — see
  [Mobile Data Storage](mobile-data-storage.md) (`MOB-STORAGE`)
- Verified deep-link/App Link claiming — see
  [Secure Inter-Process Communication](secure-ipc.md) (`MOB-IPC`)

## 3. Applicability

- Controls `MOB-AUTH-001` through `MOB-AUTH-005` apply to all mobile applications authenticating
  users or maintaining authenticated backend sessions.
- Control `MOB-AUTH-006` applies as a `Recommended` upgrade for customer and enterprise apps
  modernizing beyond password/SMS authentication.

## 4. Prerequisites

- **Access required:** Read-only access to mobile auth/session code, OAuth client registration
  settings, authorization server policies, and test accounts on staging environments.
- **Permissions:** Auditor access to inspect OAuth redirect URIs, PKCE parameters, biometric prompt
  API calls, and backend token revocation behavior.
- **Preparation:** Identify all authentication methods (password, OIDC, passkey, magic link,
  biometrics), session lifetimes, and high-value step-up transactions.
- **Authorisation:** Token replay, expired-session, and biometric bypass testing require written
  owner approval and isolated test accounts.

### Verification safety

- Never test credential stuffing, brute-force, or lockout triggers against production IdPs.
- Use dedicated QA accounts and staging authorization servers for token lifecycle tests.

## 5. Security Checklist

### MOB-AUTH-001 OAuth 2.0 Native App Flow with External User-Agent & PKCE

- **Requirement:** Mobile applications using OAuth 2.0 or OpenID Connect must execute authorization
  requests exclusively in an external user-agent (`Chrome Custom Tabs` on Android;
  `ASWebAuthenticationSession` on iOS 12+, never embedded WebViews), use the Authorization Code
  grant with mandatory `S256` PKCE (`RFC 7636`, `RFC 8252`, `RFC 9700`), verify the `state`
  parameter (and `nonce`/`iss` per `RFC 9207` where applicable), and never embed confidential
  client secrets in the app binary.
- **Security Objective:** Prevent credential capture by the host app or malicious WebViews, block
  authorization code interception attacks, and eliminate static OAuth secrets.
- **Risk:** Embedded WebViews expose user passwords to the app and lose SSO/passkey support, while
  omitting PKCE allows rogue apps sharing a redirect URI to exchange intercepted codes.
- **Applicability:** All Android and iOS apps authenticating via OAuth 2.0 / OIDC.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect mobile OAuth SDK configuration and intercept a staging sign-in verifying external
     system browser tabs are launched, `code_challenge_method=S256` is sent, and no `client_secret`
     appears in the token request or compiled binary.
  2. Attempt authorization code replay without the matching `code_verifier` or with mismatched
     `state`, confirming rejection by the authorization server.
- **Expected Result:** Sign-in uses an external user-agent with `S256` PKCE, zero embedded secrets,
  and strict server-side `code_verifier`/`state` validation.
- **Evidence:** Redacted staging OAuth trace, binary secret scan result, and negative replay log.
- **Remediation:** Replace embedded WebView login with `AppAuth` / `ASWebAuthenticationSession` /
  Custom Tabs, enable mandatory `S256` PKCE on the IdP, and remove any embedded client secret.
- **References:** IETF RFC 8252 — <https://www.rfc-editor.org/info/rfc8252>; IETF RFC 7636 —
  <https://www.rfc-editor.org/info/rfc7636>; IETF RFC 9700 —
  <https://www.rfc-editor.org/info/rfc9700>; OWASP MASVS v2.1.0 (`MASVS-AUTH-1`) —
  <https://mas.owasp.org/>

### MOB-AUTH-002 Backend-Enforced Authentication & Zero Client-Only Trust

- **Requirement:** Every non-public operation, resource query, and privilege check initiated by a
  mobile application must be independently authenticated and authorized on the backend server using
  verifiable credentials or short-lived access tokens (`MASVS-AUTH-1`). Client-side login flags,
  local role strings, cached UI gates, or device-submitted user IDs must never be trusted as proof
  of authentication or authorization.
- **Security Objective:** Prevent authentication bypass by attackers who instrument, decompile, or
  call backend APIs directly outside the official mobile UI.
- **Risk:** Relying on client-side checks lets attackers invoke privileged endpoints directly with
  `curl` or Frida hooks regardless of the mobile app's screen flow.
- **Applicability:** All client-server mobile applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Replay representative mobile API requests against staging with missing, expired, tampered, or
     lower-privilege bearer tokens, verifying consistent HTTP `401`/`403` enforcement.
  2. Toggle local role/authenticated flags on a test device via debugger or proxy response edits,
     verifying backend APIs still deny unauthorized data retrieval and mutations.
- **Expected Result:** Backend servers enforce authentication and object/function authorization on
  every request independently of client UI state.
- **Evidence:** Negative API authorization test matrix and redacted response logs.
- **Remediation:** Remove trust in client-supplied identity/role claims, derive identity strictly
  from verified server-side token signatures/sessions, and enforce default-deny API checks.
- **References:** OWASP MASVS v2.1.0 (`MASVS-AUTH-1`) — <https://mas.owasp.org/>; OWASP Mobile Top
  10 (2024, `M3`) — <https://owasp.org/www-project-mobile-top-10/>; NIST SP 800-63B-4 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### MOB-AUTH-003 Cryptographically Bound Local Biometric Authentication

- **Requirement:** Local biometric authentication (`BiometricPrompt` on Android; `LocalAuthentication`
  on iOS) used to unlock sensitive local data or signing keys must bind the biometric prompt to a
  hardware-protected cryptographic object (`CryptoObject` / Android Keystore with
  `BIOMETRIC_STRONG` and `setInvalidatedByBiometricEnrollment(true)`; iOS Keychain `SecAccessControl`
  with `.biometryCurrentSet`) rather than relying solely on a boolean callback result
  (`MASVS-AUTH-2`).
- **Security Objective:** Prevent trivial runtime hooking of biometric UI callbacks (e.g., forcing
  `onAuthenticationSucceeded` in Frida) from unlocking credentials or secrets.
- **Risk:** Event-bound (boolean) biometric gates can be bypassed in seconds on a compromised device
  without unlocking any cryptographic material.
- **Applicability:** All Android and iOS apps offering Face ID, Touch ID, or fingerprint unlock.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect biometric integration code confirming `BiometricPrompt.authenticate(info, cryptoObject)`
     (Android) or Keychain/Secure Enclave `SecAccessControl` (iOS) gates actual decryption/signing
     material rather than merely hiding/showing a screen.
  2. Test enrolling a new fingerprint/face on a QA device confirming invalidated keys force full
     server re-authentication rather than silently accepting the newly added biometric.
- **Expected Result:** Biometric unlock is cryptographically bound to hardware keys that invalidate
  upon new biometric enrollment.
- **Evidence:** Code audit snippet and biometric-enrollment invalidation test record.
- **Remediation:** Refactor boolean biometric gates to wrap Keystore/Keychain operations with
  `BIOMETRIC_STRONG` / `.biometryCurrentSet` and fall back gracefully to full online sign-in.
- **References:** OWASP MASVS v2.1.0 (`MASVS-AUTH-2`) — <https://mas.owasp.org/>; Android
  Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-AUTH-004 Step-Up Authentication for Sensitive & High-Value Operations

- **Requirement:** High-risk mobile operations — such as funds transfers, credential/email/MFA
  changes, beneficiary additions, exporting sensitive data, or approving privileged requests — must
  enforce fresh, server-verified step-up authentication (`MASVS-AUTH-3`, e.g., fresh phishing-resistant
  factor, hardware-backed transaction signature, or time-bounded re-auth challenge) even inside an
  already active app session.
- **Security Objective:** Limit damage from hijacked unattended phones or stolen bearer tokens when
  attackers attempt irreversible or high-value actions.
- **Risk:** Long-lived ambient sessions allow someone grabbing an unlocked phone or extracting an
  access token to modify account recovery factors or execute unauthorized transfers.
- **Applicability:** Financial, healthcare, commerce, admin, and enterprise mobile apps executing
  sensitive state changes.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate sensitive state-changing actions and execute each in staging using an existing valid
     session token without completing the step-up prompt, verifying the backend rejects the call.
  2. Confirm step-up assertions bind directly to transaction parameters (dynamic linking / amount
     and recipient where applicable) and expire promptly after a single use.
- **Expected Result:** Backend servers mandate fresh, single-use, context-bound step-up verification
  before completing high-risk mutations.
- **Evidence:** Sensitive-action matrix and negative step-up bypass test logs.
- **Remediation:** Enforce server-issued short-lived step-up challenges verified via FIDO2/passkey
  or cryptographic user-presence signatures prior to committing sensitive operations.
- **References:** OWASP MASVS v2.1.0 (`MASVS-AUTH-3`) — <https://mas.owasp.org/>; NIST SP
  800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### MOB-AUTH-005 Secure Session Lifecycle, Token Rotation & Remote Revocation

- **Requirement:** Mobile sessions must use short-lived access tokens paired with rotating,
  single-use refresh tokens (with reuse detection) or server-side session revocation, purge all
  tokens locally and invoke the IdP revocation endpoint (`RFC 7009`) on logout, and invalidate all
  active device tokens immediately upon password reset, account lock, or lost-device wipe.
- **Security Objective:** Bound the exposure window of leaked mobile tokens and enable immediate
  centralized session termination when a device is lost or compromised.
- **Risk:** Non-rotating or non-revocable long-lived mobile tokens grant attackers persistent account
  access long after a user logs out or reports a stolen handset.
- **Applicability:** All mobile applications maintaining authenticated user sessions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect token lifetimes and execute a refresh flow in staging verifying the previous refresh
     token is invalidated and replaying it triggers revocation/security alerting.
  2. Log out from the mobile app and replay both the prior access token and refresh token directly
     against the backend/IdP confirming immediate rejection.
- **Expected Result:** Access tokens are short-lived, refresh tokens rotate with reuse detection,
  and logout/password-reset/wipe events revoke server-side sessions immediately.
- **Evidence:** Redacted token lifecycle configuration and replay-after-logout test logs.
- **Remediation:** Shorten access token TTLs, implement refresh-token rotation with family revocation
  on reuse, wire app logout to `RFC 7009` revocation, and expose per-device session management UI.
- **References:** IETF RFC 9700 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 7009 —
  <https://www.rfc-editor.org/info/rfc7009>; OWASP MASVS v2.1.0 (`MASVS-AUTH-1`) —
  <https://mas.owasp.org/>

### MOB-AUTH-006 Device-Bound Passkeys & Phishing-Resistant Mobile MFA

- **Requirement:** Mobile apps should offer platform passkeys / WebAuthn (`Credential Manager` on
  Android 14/API 34+ with API 28+ support; `ASAuthorizationPlatformPublicKeyCredentialProvider` on
  iOS 16+) or FIDO2/CTAP2 roaming authenticators as a primary or step-up phishing-resistant factor,
  restricting SMS OTP fallbacks where higher assurance (`AAL2`/`AAL3`) is required.
- **Security Objective:** Eliminate password phishing, SIM-swap interception, and MFA-fatigue push
  bombing for mobile users.
- **Risk:** Password-plus-SMS flows remain vulnerable to real-time phishing proxies, telecom SIM
  swapping, and credential reuse attacks.
- **Applicability:** Consumer, enterprise, and financial mobile applications (`Recommended` baseline;
  effectively required for high-assurance `AAL2`/`AAL3` workloads per `NIST SP 800-63B-4`).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify passkey/WebAuthn enrollment and assertion flows validate RP ID, origin, challenge, and
     signature server-side, supporting platform-associated domains (`assetlinks.json` /
     `apple-app-site-association`).
  2. Confirm push MFA approvals (if retained) enforce number matching and display requester context
     rather than simple one-tap approve/deny prompts.
- **Expected Result:** Phishing-resistant passkey/FIDO2 sign-in functions across Android and iOS
  with verified RP domain binding and hardened fallback flows.
- **Evidence:** WebAuthn registration/assertion verification logs and domain-association JSON checks.
- **Remediation:** Integrate Android Credential Manager and iOS AuthenticationServices passkeys,
  publish verified domain association files, and phase out unencrypted SMS OTP where feasible.
- **References:** W3C WebAuthn Level 3 — <https://www.w3.org/TR/webauthn-3/>; FIDO Alliance
  Specifications and CTAP2 — <https://fidoalliance.org/specifications/>; NIST SP 800-63B-4 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-AUTH-001 | OAuth 2.0 Native App Flow with External User-Agent & PKCE | Required | `NOT-TESTED` | | | | |
| MOB-AUTH-002 | Backend-Enforced Authentication & Zero Client-Only Trust | Required | `NOT-TESTED` | | | | |
| MOB-AUTH-003 | Cryptographically Bound Local Biometric Authentication | Required | `NOT-TESTED` | | | | |
| MOB-AUTH-004 | Step-Up Authentication for Sensitive & High-Value Operations | Required | `NOT-TESTED` | | | | |
| MOB-AUTH-005 | Secure Session Lifecycle, Token Rotation & Remote Revocation | Required | `NOT-TESTED` | | | | |
| MOB-AUTH-006 | Device-Bound Passkeys & Phishing-Resistant Mobile MFA | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the mobile auth flows, OAuth
clients, passkey RP IDs, and step-up actions actually in scope, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- IETF RFC 8252 — <https://www.rfc-editor.org/info/rfc8252> — IETF-TRUST-LEGAL
- IETF RFC 7636 — <https://www.rfc-editor.org/info/rfc7636> — IETF-TRUST-LEGAL
- IETF RFC 9700 — <https://www.rfc-editor.org/info/rfc9700> — IETF-TRUST-LEGAL
- IETF RFC 7009 — <https://www.rfc-editor.org/info/rfc7009> — IETF-TRUST-LEGAL
- NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- W3C WebAuthn Level 3 — <https://www.w3.org/TR/webauthn-3/> — W3C-DOCUMENT-LICENSE
- FIDO Alliance Specifications and CTAP2 — <https://fidoalliance.org/specifications/> — FIDO-ALLIANCE

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
