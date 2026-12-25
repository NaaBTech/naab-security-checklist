# Web Authentication Recovery

## Metadata

- **Checklist ID:** WEB-AUTHRECOVERY
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Account recovery is the path an attacker takes when they cannot guess the password.
A recovery flow that is weaker than the login is the path of every account takeover.
This checklist states the requirements for secure account recovery.

## 2. Scope

**In scope**

- Password reset flow security
- Reset token generation and validation
- Account recovery verification
- Remember-me token security
- Persistent login
- Reauthentication for sensitive operations
- Step-up authentication
- Session re-validation
- Recovery audit logging

**Out of scope**

- General authentication — see
  [Web Authentication Security](web-authentication-security.md)
- Password policy — see
  [Web Password Security](web-password-security.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's recovery configuration and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the recovery mechanisms in use.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-AUTHRECOVERY-001 Password Reset Uses a Secure Token

- **Requirement:** The password reset flow uses a single-use, time-limited token
  generated with a cryptographically secure random number generator, delivered to
  the registered email address.
- **Security Objective:** Only the account owner can reset the password.
- **Risk:** A reset token that is predictable, reusable, or long-lived allows an
  attacker to reset another user's password.
- **Applicability:** Applies to every web application that allows password reset.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Request a password reset.
  2. Confirm that a token is sent to the registered email.
  3. Confirm that the token is single-use.
  4. Confirm that the token expires within a short period.
  5. Confirm that the token is generated with a CSPRNG.
- **Expected Result:** Password reset uses a secure, single-use, time-limited token.
- **Evidence:** The reset flow and the token.
- **Remediation:** Generate password-reset tokens with at least 128 bits of entropy from a
  CSPRNG, store only a cryptographic hash server-side, enforce a short expiration window (such
  as 15–60 minutes), bind the token to the requesting account, and deliver it exclusively
  over a verified out-of-band channel with generic UI feedback.
- **References:** NIST SP 800-63B-4, Section 4.2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.4.1, V6.4.3 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-002 Reset Tokens Are Invalidated After Use

- **Requirement:** The reset token is invalidated immediately after use, and
  cannot be reused.
- **Security Objective:** A used token cannot be replayed.
- **Risk:** A token that remains valid after use can be replayed by an attacker who
  intercepts it.
- **Applicability:** Applies to every web application that allows password reset.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Request a reset and use the token.
  2. Attempt to use the same token again.
  3. Confirm that it is rejected.
- **Expected Result:** Used tokens are invalidated.
- **Evidence:** Password-reset integration test output demonstrating rejection of a replayed reset
  token and database token-state snapshot showing atomic invalidation.
- **Remediation:** Mark reset tokens consumed atomically inside the same database
  transaction that updates the password (preventing race-condition reuse), invalidate all
  other outstanding reset tokens for the account, and verify replay attempts return an error.
- **References:** NIST SP 800-63B-4, Section 4.2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.4.1, V6.4.3 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-003 Account Recovery Verifies Identity

- **Requirement:** Account recovery verifies the user's identity through a
  registered email or phone, and does not rely on security questions.
- **Security Objective:** Recovery cannot be performed by an attacker.
- **Risk:** Security questions are guessable and are often publicly available.
  Recovery must use a verified channel.
- **Applicability:** Applies to every web application that allows account recovery.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that recovery uses a registered email or phone.
  2. Confirm that security questions are not used.
  3. Confirm that the recovery channel is verified.
- **Expected Result:** Recovery verifies identity through a registered channel.
- **Evidence:** Account-recovery workflow specification, screenshots/API traces confirming verified
  out-of-band channel checks, and confirmation that security questions are absent.
- **Remediation:** Remove knowledge-based security questions and replace them with verified
  recovery channels (confirmed email/SMS fallback with strong risk checks, pre-issued
  single-use recovery codes, or identity-verified helpdesk workflows).
- **References:** NIST SP 800-63B-4, Section 4.2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.4.2, V6.4.4 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-004 Remember-Me Tokens Are Secure

- **Requirement:** Remember-me tokens are generated with a CSPRNG, are stored
  hashed, and are bound to the device or session.
- **Security Objective:** A stolen remember-me token cannot be used from another
  device.
- **Risk:** A remember-me token that is predictable or stored in plaintext can be
  stolen and used to impersonate the user.
- **Applicability:** Applies to every web application that offers remember-me.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that remember-me tokens are generated with a CSPRNG.
  2. Confirm that they are stored hashed.
  3. Confirm that they are bound to the device or session.
  4. Confirm that they can be revoked.
- **Expected Result:** Remember-me tokens are secure and revocable.
- **Evidence:** The source code and the configuration.
- **Remediation:** Generate remember-me tokens with a CSPRNG (separate from session IDs),
  store only SHA-256/HMAC hashes server-side using a split selector/validator design, rotate
  the validator on every use, set `Secure`, `HttpOnly`, and `SameSite` flags, and revoke
  tokens if a reused validator signals theft.
- **References:** NIST SP 800-63B-4, Section 5 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V7.2.2, V7.2.3 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-005 Persistent Login Is Limited

- **Requirement:** Persistent login — remember-me — has a defined maximum duration,
  and the duration is not excessive.
- **Security Objective:** A stolen token has a limited lifetime.
- **Risk:** A persistent login that never expires is a credential that never
  expires. The theft of such a token is a permanent compromise.
- **Applicability:** Applies to every web application that offers remember-me.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the maximum duration of persistent login.
  2. Confirm that it is not excessive — typically 30 days or less.
  3. Confirm that the duration is documented.
- **Expected Result:** Persistent login has a limited duration.
- **Evidence:** The configuration and the documentation.
- **Remediation:** Enforce a documented maximum lifetime on persistent login tokens
  (aligned with application risk rather than indefinite persistence), expire them server-side
  regardless of cookie expiration, and require fresh authentication once elapsed.
- **References:** NIST SP 800-63B-4, Section 5 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V7.3.1, V7.3.2 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-006 Reauthentication Is Required for Sensitive Operations

- **Requirement:** The application requires re-authentication before sensitive
  operations — password change, email change, payment, and deletion.
- **Security Objective:** A stolen session cannot perform sensitive operations.
- **Risk:** A stolen session can perform any operation the user can. Re-authentication
  ensures that sensitive operations require a fresh authentication.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the sensitive operations.
  2. For each, attempt the operation without re-authenticating.
  3. Confirm that it is rejected.
  4. Confirm that re-authentication is enforced server-side.
- **Expected Result:** Sensitive operations require re-authentication.
- **Evidence:** The source code and the test result.
- **Remediation:** Require fresh server-side re-authentication (and MFA where enabled)
  before password changes, email/phone updates, MFA modifications, payment actions, and
  account deletion, rejecting stale sessions that predate the configured re-auth window.
- **References:** NIST SP 800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V7.5.1, V7.5.3 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-007 Step-Up Authentication Is Used

- **Requirement:** The application uses step-up authentication — a higher
  assurance factor — for high-risk operations, and the step-up is enforced
  server-side.
- **Security Objective:** High-risk operations require higher assurance.
- **Risk:** An application that uses the same factor for all operations cannot
  distinguish between low-risk and high-risk. Step-up ensures that high-risk
  operations require more.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the high-risk operations.
  2. For each, confirm that step-up is required.
  3. Confirm that the step-up is enforced server-side.
  4. Test by performing the operation without step-up.
- **Expected Result:** High-risk operations require step-up.
- **Evidence:** The source code and the test result.
- **Remediation:** Enforce server-side step-up checks that verify recent higher-assurance
  authentication (`acr`/`amr` or session flag) directly inside each high-risk endpoint
  handler before executing state changes; never rely on client-side prompts alone.
- **References:** NIST SP 800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V7.5.3 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-008 Session Is Re-Validated After Authentication Changes

- **Requirement:** The session is re-validated — and where appropriate, invalidated
  and re-issued — after an authentication change, such as a password change or an
  MFA enrollment.
- **Security Objective:** A session that was established before a security change
  does not persist after it.
- **Risk:** A session that persists after a password change allows an attacker who
  stole the session to keep using it. The session must be invalidated.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Change the password.
  2. Confirm that existing sessions are invalidated.
  3. Enroll MFA.
  4. Confirm that existing sessions are invalidated.
- **Expected Result:** Sessions are invalidated after authentication changes.
- **Evidence:** Test output proving previously issued session IDs/tokens return `401` after password
  change or MFA update, alongside the session-invalidation handler code.
- **Remediation:** Rotate the current session identifier and revoke all other active
  sessions, API tokens, and remember-me grants whenever a password changes, MFA is enrolled
  or reset, or account email changes; notify the user on the previously verified channel.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.4, V7.4.3 — <https://asvs.owasp.org/>

### WEB-AUTHRECOVERY-009 Recovery Events Are Logged

- **Requirement:** Every recovery event — password reset, account recovery, MFA
  recovery — is logged with the user, the channel, the timestamp, and the outcome.
- **Security Objective:** Recovery activity is auditable.
- **Risk:** Recovery that is not logged cannot be investigated. An attacker who
  uses the recovery flow leaves no trace.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Perform a recovery action.
  2. Confirm that it is logged.
  3. Confirm that the log entry includes the user, the channel, the timestamp, and
     the outcome.
  4. Confirm that the log is forwarded to the central store.
- **Expected Result:** Recovery events are logged.
- **Evidence:** Sample structured SIEM log entries for password reset, account recovery, and MFA
  reset events (redacted of any secrets) plus logging configuration.
- **Remediation:** Emit structured, tamper-evident audit logs for every password reset,
  account recovery, MFA reset, and recovery-code use containing user ID, channel, source IP,
  timestamp, and outcome (never logging plaintext tokens or codes), and forward them to the
  central SIEM.
- **References:** OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-AUTHRECOVERY-001 | Password Reset Uses a Secure Token | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-002 | Reset Tokens Are Invalidated After Use | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-003 | Account Recovery Verifies Identity | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-004 | Remember-Me Tokens Are Secure | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-005 | Persistent Login Is Limited | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-006 | Reauthentication Is Required for Sensitive Operations | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-007 | Step-Up Authentication Is Used | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-008 | Session Is Re-Validated After Authentication Changes | Required | NOT-TESTED | | | | |
| WEB-AUTHRECOVERY-009 | Recovery Events Are Logged | Required | NOT-TESTED | | | | |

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
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
