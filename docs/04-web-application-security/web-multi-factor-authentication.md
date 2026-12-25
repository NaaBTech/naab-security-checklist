# Web Multi-Factor Authentication

## Metadata

- **Checklist ID:** WEB-MFA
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

A password is a single factor. A stolen password is a compromised account. Multi-factor
authentication adds a second factor that an attacker must also possess, and the
second factor must be one that cannot be phished or replayed. This checklist states
the requirements for MFA in a web application.

## 2. Scope

**In scope**

- MFA availability
- MFA enforcement for sensitive operations
- Phishing-resistant factors
- MFA bypass prevention
- MFA recovery
- MFA enrollment security
- MFA step-up

**Out of scope**

- General authentication — see
  [Web Authentication Security](web-authentication-security.md)
- Password policy — see
  [Web Password Security](web-password-security.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's MFA configuration and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the MFA factors in use.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-MFA-001 MFA Is Available to All Users

- **Requirement:** The application offers MFA to all users, and the MFA option is
  presented during registration and in the account settings.
- **Security Objective:** Every user can protect their account with MFA.
- **Risk:** An application that offers MFA only to some users leaves the others
  unprotected. The unprotected accounts are the ones that are compromised.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that MFA is offered during registration.
  2. Confirm that MFA is offered in the account settings.
  3. Confirm that all users can enroll.
  4. Confirm that the MFA option is not hidden or hard to find.
- **Expected Result:** MFA is available to all users.
- **Evidence:** The registration flow and the account settings.
- **Remediation:** Enable standards-based MFA enrollment (TOTP RFC 6238 and/or
  WebAuthn/FIDO2 passkeys) during account onboarding and in account security settings,
  with clear enrollment prompts and hashed recovery codes.
- **References:** OWASP ASVS v5.0.0, V6.3.3 — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-MFA-002 MFA Is Enforced for Sensitive Operations

- **Requirement:** The application requires MFA for sensitive operations — password
  change, email change, payment, and administrative actions — even when the user
  has not enrolled MFA for login.
- **Security Objective:** Sensitive operations cannot be performed with a single
  factor.
- **Risk:** An account that is compromised through a single factor can perform
  sensitive operations if MFA is not required for them. The operation is where the
  damage is done.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the sensitive operations.
  2. For each, confirm that MFA is required.
  3. Confirm that the requirement is enforced server-side.
  4. Test by performing the operation without MFA.
- **Expected Result:** Sensitive operations require MFA.
- **Evidence:** The source code and the test result.
- **Remediation:** Gate password changes, email updates, payout/payment actions, API-key
  creation, and administrative operations behind server-side MFA verification (prompting
  enrollment first if the user has not yet enabled MFA).
- **References:** OWASP ASVS v5.0.0, V6.3.3 — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-MFA-003 Phishing-Resistant Factors Are Supported

- **Requirement:** The application supports at least one phishing-resistant factor
  — a hardware token, a passkey, or an equivalent — and recommends it.
- **Security Objective:** MFA cannot be bypassed by phishing.
- **Risk:** SMS and TOTP codes are phishable. An attacker who phishes the code can
  complete the MFA challenge. A phishing-resistant factor binds the authentication
  to the origin.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a phishing-resistant factor is supported.
  2. Confirm that it is recommended to users.
  3. Confirm that the factor is bound to the origin.
- **Expected Result:** A phishing-resistant factor is supported and recommended.
- **Evidence:** The MFA configuration and the user interface.
- **Remediation:** Implement WebAuthn/FIDO2 passkey or security-key authentication
  bound to the exact origin/RP ID as a supported primary or second factor, promote it over
  SMS/voice OTP, and require it for privileged accounts.
- **References:** OWASP ASVS v5.0.0, V6.3.3 (Level 3 hardware-based phishing-resistant
  factor) — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-MFA-004 MFA Bypass Is Prevented

- **Requirement:** The application prevents MFA bypass — including by skipping the
  MFA step, by replaying a code, and by using a recovery code without
  verification.
- **Security Objective:** MFA cannot be skipped.
- **Risk:** An MFA bypass allows an attacker who has the password to skip the
  second factor. The bypass is usually a logic flaw.
- **Applicability:** Applies to every web application that offers MFA.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to skip the MFA step.
  2. Attempt to replay a used code.
  3. Attempt to use a recovery code without verification.
  4. Confirm that all attempts are rejected.
- **Expected Result:** Protected endpoints cannot be reached without completing server-side MFA
  verification and rejecting replayed codes.
- **Evidence:** Automated negative-test output covering skipped MFA steps, code replay, and invalid
  recovery codes, paired with server-side session state checks.
- **Remediation:** Enforce MFA completion in server-side session state before issuing
  an authenticated session token, rate-limit OTP attempts, prevent code replay by marking
  used codes/time-steps consumed, and add automated bypass regression tests.
- **References:** OWASP ASVS v5.0.0, V6.5.4 — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-MFA-005 MFA Recovery Is Secure

- **Requirement:** The application provides a secure MFA recovery process — using
  backup codes or a verified recovery email — and the recovery is logged and
  monitored.
- **Security Objective:** A lost factor does not permanently lock the user out,
  and does not weaken security.
- **Risk:** A recovery process that is weaker than the MFA itself is the path an
  attacker uses to bypass MFA. The recovery must be as strong as the factor.
- **Applicability:** Applies to every web application that offers MFA.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a recovery process exists.
  2. Confirm that it uses backup codes or a verified recovery email.
  3. Confirm that the recovery is logged.
  4. Confirm that the recovery is monitored.
- **Expected Result:** MFA recovery is secure and logged.
- **Evidence:** The recovery process and the log entries.
- **Remediation:** Issue high-entropy, single-use, hashed backup codes during enrollment
  plus verified out-of-band recovery flows with identity proofing; revoke existing factors
  and sessions on recovery, notify the user, and log all recovery events to the SIEM.
- **References:** OWASP ASVS v5.0.0, V6.5.5 — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 3 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-MFA-006 MFA Enrollment Is Secure

- **Requirement:** MFA enrollment requires re-authentication, and the enrollment
  process cannot be performed by an attacker who has session access.
- **Security Objective:** MFA cannot be enrolled by an attacker.
- **Risk:** An attacker who has session access — through a stolen session or a
  CSRF — can enroll their own MFA factor and lock the legitimate user out.
- **Applicability:** Applies to every web application that offers MFA.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to enroll MFA without re-authenticating.
  2. Confirm that it is rejected.
  3. Attempt to enroll MFA through a CSRF.
  4. Confirm that it is rejected.
- **Expected Result:** MFA enrollment requires re-authentication.
- **Evidence:** The enrollment flow and the test result.
- **Remediation:** Require fresh re-authentication (and existing MFA challenge when
  already enrolled) before adding, replacing, or removing any MFA factor; send an
  immediate out-of-band notification on factor changes.
- **References:** OWASP ASVS v5.0.0, V6.5.6 — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 3 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-MFA-007 MFA Step-Up Is Used for Sensitive Operations

- **Requirement:** The application requires MFA step-up for sensitive operations,
  even when the user is already authenticated.
- **Security Objective:** A stolen session cannot perform sensitive operations.
- **Risk:** A stolen session can perform any operation the user can. Step-up MFA
  ensures that sensitive operations require a fresh authentication.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the sensitive operations.
  2. For each, confirm that MFA step-up is required.
  3. Confirm that the step-up is enforced server-side.
  4. Test by performing the operation without step-up.
- **Expected Result:** Sensitive operations require MFA step-up.
- **Evidence:** The source code and the test result.
- **Remediation:** Validate a recent server-side MFA assurance timestamp (`amr`/`acr`)
  directly inside high-risk endpoint handlers, prompting a fresh MFA challenge when older
  than the risk-policy window even inside an active session.
- **References:** OWASP ASVS v5.0.0, V8.1.4 (documented contextual authentication
  decisions) — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-MFA-001 | MFA Is Available to All Users | Required | NOT-TESTED | | | | |
| WEB-MFA-002 | MFA Is Enforced for Sensitive Operations | Required | NOT-TESTED | | | | |
| WEB-MFA-003 | Phishing-Resistant Factors Are Supported | Required | NOT-TESTED | | | | |
| WEB-MFA-004 | MFA Bypass Is Prevented | Required | NOT-TESTED | | | | |
| WEB-MFA-005 | MFA Recovery Is Secure | Required | NOT-TESTED | | | | |
| WEB-MFA-006 | MFA Enrollment Is Secure | Required | NOT-TESTED | | | | |
| WEB-MFA-007 | MFA Step-Up Is Used for Sensitive Operations | Required | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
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
