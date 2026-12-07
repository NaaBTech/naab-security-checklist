# Multi-Factor Authentication Checklist

## Metadata

- **Checklist ID:** IAM-MFA
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise identity providers, cloud portals, VPN/ZTNA gateways, and web applications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Multi-Factor Authentication (MFA) requires a claimant to prove possession or control of at least two independent
authentication factors—knowledge, possession, or inherence—before an interactive session is established. Relying on
passwords alone leaves accounts vulnerable to credential stuffing, phishing, and keylogging, while relying on weak
factors such as SMS or unmitigated push notifications exposes organizations to SIM swapping, MFA fatigue, and
adversary-in-the-middle (AiTM) proxy attacks.

This checklist specifies verifiable MFA controls grounded in NIST SP 800-63B-4, W3C WebAuthn Level 3, FIDO2/CTAP2, and
OWASP ASVS v5.0.0. It separates factor count from phishing resistance so high-risk administrative and sensitive paths
enforce cryptographically verifier-bound authenticators.

## 2. Scope

**In scope**

- Universal Multi-Factor Authentication Enforcement for Interactive Accounts (`IAM-MFA-001`)
- Phishing-Resistant FIDO2 WebAuthn Hardware Authenticators for High-Risk Access (`IAM-MFA-002`)
- Prohibition of Email and Unvalidated PSTN SMS Fallbacks as MFA Factors (`IAM-MFA-003`)
- Push Notification Bombing Defenses and Number Matching Enforcement (`IAM-MFA-004`)
- Cryptographic Seed Entropy, Single-Use OTP Replay Protection, and Lifetime Bounds (`IAM-MFA-005`)
- Compromised Authenticator Revocation and Biometric Factor Pairing Controls (`IAM-MFA-006`)

**Out of scope**

- Core directory consolidation and rate limiting (see
  [Identity and Access Management](identity-and-access-management.md))
- Federated OIDC/SAML assertion verification (see [Single Sign-On](single-sign-on.md))
- Account recovery and MFA reset proofing workflows (see
  [Account Recovery Security](account-recovery-security.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-MFA-001, IAM-MFA-003, IAM-MFA-005:** Apply universally to all interactive human accounts and MFA-capable
  services across workforce, contractor, and customer-facing platforms.
- **IAM-MFA-002:** Applies universally to privileged administrative roles, security consoles, source-code repositories,
  and AAL3/ASVS L3 assurance boundaries, and is strongly recommended for all enterprise workforce users.
- **IAM-MFA-004:** Applies wherever push-based mobile authenticators are permitted for non-privileged interactive access.
- **IAM-MFA-006:** Applies to all organizations issuing hardware tokens, platform passkeys, or biometric-backed factors.

## 4. Prerequisites

- **Access required:** Read-only access to IdP authentication method policies, Conditional Access rules, FIDO2/WebAuthn
  relying-party configuration, and MFA enrollment coverage reports.
- **Permissions:** Security Reader, Authentication Policy Administrator (read), or application security auditor access.
- **Preparation:** Identify all interactive user populations, privileged role groups, and any documented break-glass
  accounts excluded from routine Conditional Access rules.
- **Authorisation:** Verification must be conducted with written authorization of the identity platform owner and within
  the agreed assessment scope.

### Verification safety

- Policy inspection, authentication strength queries, and enrollment reporting are passive read-only checks.
- Testing OTP replay rejection, rate limits, or WebAuthn origin binding MUST be performed against dedicated test
  accounts in staging or an approved verification window.

## 5. Security Checklist

### IAM-MFA-001 Universal Multi-Factor Authentication Enforcement for Interactive Accounts

- **Requirement:** Multi-Factor Authentication requiring at least two distinct authentication factor categories MUST be
  enforced on 100% of interactive human accounts across enterprise IdPs, cloud consoles, remote access (VPN/ZTNA),
  version control, and critical business applications. Exceptions MUST be limited to formally documented break-glass
  accounts protected by compensating hardware controls.
- **Security Objective:** Ensure compromised passwords alone are insufficient to authenticate as any human principal.
- **Risk:** A single user or contractor account without MFA provides attackers an immediate entry point via credential
  stuffing, password spraying, or breached password reuse.
- **Applicability:** All interactive human accounts across internal, cloud, remote, and external access paths.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the enterprise IdP for user MFA registration and enforcement status across all active enabled accounts:

     ```powershell
     Get-MgReportAuthenticationMethodUserRegistrationDetail -All |
       Where-Object { -not $_.IsMfaCapable } |
       Select-Object UserPrincipalName,IsMfaRegistered,IsMfaCapable
     ```

  2. Inspect Conditional Access and sign-in policies to confirm MFA is required globally for all cloud apps and remote
     access gateways without unapproved group exclusions.
  3. Audit non-federated SaaS or infrastructure portals to verify MFA enforcement is mandatory for every active account.
- **Expected Result:** Every enabled human account is MFA-capable and bound to enforced MFA sign-in policies; zero
  unapproved bypass groups or unprotected interactive portals exist.
- **Evidence:** IdP MFA registration detail report, Conditional Access policy JSON export, and SaaS MFA audit summary.
- **Remediation:** Enforce Conditional Access policies requiring MFA for all users and applications, remediate excluded
  accounts, and complete enrollment campaigns prior to blocking non-MFA access.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  NIST SP 800-53 Rev. 5, IA-2(1), IA-2(2) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V6.3.3 — <https://asvs.owasp.org/>;
  CIS Controls v8.1, Safeguards 6.3, 6.4, 6.5 — <https://www.cisecurity.org/controls>

### IAM-MFA-002 Phishing-Resistant FIDO2 WebAuthn Hardware Authenticators for High-Risk Access

- **Requirement:** Privileged administrative access, security tooling, production cloud consoles, and high-assurance
  (AAL3 / ASVS L3) workflows MUST enforce phishing-resistant MFA compliant with FIDO2/CTAP2 and W3C WebAuthn Level 3.
  Phishing-resistant authenticators MUST cryptographically bind assertions to the relying-party origin (`rpId`) and
  require explicit user verification and intent (physical touch or local biometric unlock).
- **Security Objective:** Defeat adversary-in-the-middle (AiTM) reverse-proxy phishing kits and credential replay
  attacks targeting high-value identities.
- **Risk:** Reverse-proxy phishing toolkits transparently capture passwords, TOTP codes, and session cookies in real
  time, bypassing non-phishing-resistant MFA methods to compromise privileged accounts.
- **Applicability:** Privileged administrative roles, security operators, engineering production access, and L3 systems.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IdP Authentication Strength policies to confirm a phishing-resistant strength (FIDO2 security keys or
     certificate-based authentication) is assigned to all administrative and Tier-0 Conditional Access policies:

     ```powershell
     Get-MgPolicyAuthenticationStrengthPolicy |
       Select-Object DisplayName,AllowedCombinations
     ```

  2. Verify WebAuthn Relying Party configuration enforces exact `rpId` domain matching, `userVerification: "required"`,
     and `challenge` length of at least 64 bits generated per request.
  3. Confirm legacy TOTP, SMS, and push methods are disallowed when accessing privileged portals.
- **Expected Result:** High-risk and administrative authentication flows accept only verifier-bound FIDO2/WebAuthn (or
  equivalent hardware PKI) factors enforcing user verification and strict `rpId` binding.
- **Evidence:** Authentication Strength policy export, WebAuthn relying-party configuration, and admin enrollment report.
- **Remediation:** Issue at least two FIDO2 hardware security keys per privileged operator, configure phishing-resistant
  Authentication Strength policies, and block weaker MFA methods on administrative Conditional Access rules.
- **References:** W3C WebAuthn Level 3 — <https://www.w3.org/TR/webauthn-3/>;
  FIDO Alliance Specifications and CTAP2 — <https://fidoalliance.org/specifications/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP ASVS v5.0.0-V6.3.3, v5.0.0-V6.7.2 — <https://asvs.owasp.org/>

### IAM-MFA-003 Prohibition of Email and Unvalidated PSTN SMS Fallbacks as MFA Factors

- **Requirement:** Email MUST NOT be accepted as either a primary or secondary authentication factor. Public Switched
  Telephone Network (PSTN) SMS and voice OTPs MUST be disabled for privileged access and AAL3/L3 systems, and MAY only
  be offered elsewhere when the phone number has been pre-validated, stronger factors (WebAuthn or TOTP) are available,
  and users receive clear risk disclosures.
- **Security Objective:** Eliminate authentication channels susceptible to mailbox compromise, SS7 interception, and
  carrier SIM-swapping attacks.
- **Risk:** Relying on email OTPs creates circular compromise if the user's inbox is breached, while SMS/voice OTPs are
  routinely intercepted via SIM swap or social engineering against telecom providers.
- **Applicability:** All interactive authentication policies across enterprise IdPs and customer-facing applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the IdP authentication methods policy to verify email OTP is disabled as an MFA method and SMS/voice is
     disabled globally or excluded from workforce and privileged groups:

     ```powershell
     Get-MgPolicyAuthenticationMethodPolicyAuthenticationMethodConfiguration |
       Select-Object Id,State
     ```

  2. Inspect application authentication code and configuration to verify email-based magic links or email OTPs are not
     counted as an MFA factor.
  3. Where SMS remains enabled for consumer accounts, confirm pre-validation of phone numbers, availability of TOTP or
     passkeys, and presence of user risk notices.
- **Expected Result:** Email is never accepted as an authentication factor; SMS and voice OTPs are blocked for all
  privileged and workforce access and restricted appropriately if retained for consumer fallback.
- **Evidence:** IdP authentication method configuration dump and application authentication configuration review.
- **Remediation:** Disable Email OTP and SMS/Voice authentication methods in the IdP policy, migrate remaining users to
  FIDO2 passkeys or authenticator apps, and remove email-factor logic from custom apps.
- **References:** OWASP ASVS v5.0.0-V6.3.6, v5.0.0-V6.6.1 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-MFA-004 Push Notification Bombing Defenses and Number Matching Enforcement

- **Requirement:** Where mobile push notifications are used for MFA, systems MUST enforce number matching (requiring
  the user to enter or select a challenge number displayed at sign-in), display application name and geographic login
  context on the authenticator prompt, and enforce strict rate limiting to defeat push-bombing (MFA fatigue) attacks.
- **Security Objective:** Ensure push approvals reflect conscious user intent for the exact sign-in request rather than
  reflexive approval under alert fatigue.
- **Risk:** Simple one-tap approve/deny push prompts allow attackers possessing stolen passwords to flood users with
  repeated requests until a fatigued user taps Approve.
- **Applicability:** All enterprise IdPs and applications permitting push-based MFA authenticators.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the IdP push authenticator configuration (e.g., Microsoft Authenticator or Okta Verify policy) to confirm
     number matching and context display (application and location) are enforced:

     ```powershell
     Get-MgPolicyAuthenticationMethodPolicyAuthenticationMethodConfiguration `
       -AuthenticationMethodConfigurationId "MicrosoftAuthenticator" |
       ConvertTo-Json -Depth 6
     ```

  2. Verify push challenge rate limiting and lockout thresholds cap consecutive unanswered or denied push prompts.
  3. Trigger a test sign-in in staging to observe the mobile prompt and verify number matching and context metadata
     appear before approval succeeds.
- **Expected Result:** Push MFA prompts enforce number matching, render application and location context, and throttle
  repeated push attempts.
- **Evidence:** Authenticator method JSON configuration export and staging authenticator prompt verification record.
- **Remediation:** Enable mandatory number matching and geographic/application context in the IdP authenticator policy,
  and configure push rate limiting or migrate affected users to FIDO2 passkeys.
- **References:** OWASP ASVS v5.0.0-V6.6.3, v5.0.0-V6.6.4 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-MFA-005 Cryptographic Seed Entropy, Single-Use OTP Replay Protection, and Lifetime Bounds

- **Requirement:** Time-based One-Time Passwords (TOTPs), out-of-band (OOB) verification codes, and lookup secrets MUST
  be generated using a Cryptographically Secure Pseudorandom Number Generator (CSPRNG) with >=20 bits of entropy for
  OTPs and >=64 bits for cryptographic challenges. TOTP codes MUST enforce a maximum 30-second step, verify against a
  trusted server clock, and be usable only once; OOB requests MUST expire within 10 minutes and bind to the originating
  authentication session.
- **Security Objective:** Prevent prediction, brute-force guessing, time-skew abuse, and intra-window replay of MFA codes.
- **Risk:** Reusable TOTP codes within a 30-second window, untrusted clock comparisons, or unbound OOB codes permit
  replay attacks or cross-session factor substitution.
- **Applicability:** All custom MFA implementations, IAM servers, and OTP verification services.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IdP or custom MFA codebase configuration for OTP/TOTP generation and verify CSPRNG usage (`secrets`,
     `crypto.randomBytes`, or HSM-backed RNG) and seed length >=128 bits.
  2. Verify TOTP validation enforces a 30-second step, strict skew window (at most +/- 1 step), server-side NTP-synced
     time source, and stateful replay cache rejecting a previously accepted TOTP code.
  3. In staging, submit the same valid TOTP code twice within 30 seconds and verify the second attempt is rejected;
     verify OOB codes expire at <=10 minutes and reject replay across different auth requests.
- **Expected Result:** Seeds and challenges meet entropy minimums, server time governs TOTP validation, OTPs expire
  within bounds, and duplicate submissions are rejected.
- **Evidence:** MFA service configuration excerpt, source code RNG inspection note, and staging replay-rejection logs.
- **Remediation:** Replace non-CSPRNG generators, tighten TOTP drift windows to 30-second steps, implement a distributed
  single-use OTP replay cache, and bind OOB challenges to transaction identifiers.
- **References:** OWASP ASVS v5.0.0-V6.5.1, v5.0.0-V6.5.3, v5.0.0-V6.5.5, v5.0.0-V6.5.8, v5.0.0-V6.6.2 —
  <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-MFA-006 Compromised Authenticator Revocation and Biometric Factor Pairing Controls

- **Requirement:** Any enrolled authentication factor—including hardware security keys, synced passkeys, and mobile
  authenticator registrations—MUST support immediate administrative and self-service revocation upon loss, theft, or
  suspected compromise. Biometric mechanisms MUST only operate as a secondary local unlock paired with a possession or
  knowledge factor and MUST NOT be transmitted as raw biometric templates to authentication servers.
- **Security Objective:** Enable rapid containment of stolen physical authenticators and protect immutable biometric
  characteristics from server-side exposure.
- **Risk:** Inability to revoke a lost token or unbind a compromised device allows continued attacker sign-in, while
  centralized biometric templates create catastrophic, non-revocable identity compromise if breached.
- **Applicability:** All MFA platforms supporting hardware tokens, passkeys, mobile authenticators, or biometrics.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IdP administrative controls and self-service security pages to confirm individual MFA devices and FIDO2 keys
     can be selectively revoked without deleting the user account:

     ```powershell
     Get-MgUserAuthenticationFido2Method -UserId <test-user-id>
     ```

  2. Review support runbooks to confirm lost-device revocation SLAs and immediate session revocation triggers upon
     factor removal.
  3. Verify biometric authentication workflows (Touch ID, Windows Hello, Face ID) perform local verification on device
     hardware (FIDO2 UV / TPM) rather than transmitting raw biometric data to backend servers.
- **Expected Result:** Individual authenticators can be revoked immediately with concurrent session termination, and
  biometrics execute strictly as local device unlock paired with cryptographic possession keys.
- **Evidence:** Authenticator revocation procedure output, FIDO2 method deletion test record, and architecture review of
  local biometric binding.
- **Remediation:** Enable per-device factor revocation in the IdP, link factor removal to session token revocation, and
  eliminate any server-side raw biometric matching in favor of FIDO2/WebAuthn local user verification.
- **References:** OWASP ASVS v5.0.0-V6.5.6, v5.0.0-V6.5.7 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-MFA-001 | Universal Multi-Factor Authentication Enforcement for Interactive Accounts | Required | `NOT-TESTED` | | | | |
| IAM-MFA-002 | Phishing-Resistant FIDO2 WebAuthn Hardware Authenticators for High-Risk Access | Required | `NOT-TESTED` | | | | |
| IAM-MFA-003 | Prohibition of Email and Unvalidated PSTN SMS Fallbacks as MFA Factors | Required | `NOT-TESTED` | | | | |
| IAM-MFA-004 | Push Notification Bombing Defenses and Number Matching Enforcement | Recommended | `NOT-TESTED` | | | | |
| IAM-MFA-005 | Cryptographic Seed Entropy, Single-Use OTP Replay Protection, and Lifetime Bounds | Required | `NOT-TESTED` | | | | |
| IAM-MFA-006 | Compromised Authenticator Revocation and Biometric Factor Pairing Controls | Recommended | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-63B-4 Authentication and Authenticator Management (4) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- W3C Web Authentication (WebAuthn) Level 3 — <https://www.w3.org/TR/webauthn-3/> — W3C Document License
- FIDO Alliance Specifications and CTAP2 — <https://fidoalliance.org/specifications/> — FIDO Alliance
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
