# Web Authentication Security

## Metadata

- **Checklist ID:** WEB-AUTH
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

Authentication is the control that establishes who the user is. Every other control in
this domain depends on it: authorisation, session management, and audit logging all
assume that the identity is correct. This checklist states the requirements for
authentication in a web application.

## 2. Scope

**In scope**

- Authentication requirements definition
- Credential storage
- Authentication factor selection
- Authentication event logging
- Authentication bypass prevention
- Authentication state management
- Authentication error handling
- Authentication testing
- Authentication monitoring

**Out of scope**

- Password policy and hashing — see
  [Web Password Security](web-password-security.md)
- Multi-factor authentication — see
  [Web Multi-Factor Authentication](web-multi-factor-authentication.md)
- Account enumeration and lockout — see
  [Web Account Abuse Protection](web-account-abuse-protection.md)
- Authentication recovery — see
  [Web Authentication Recovery](web-authentication-recovery.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's authentication configuration, the source
  code repository, and the identity provider configuration.
- **Permissions:** read access to the source code.
- **Preparation:** record the application's authentication method and identity
  provider.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-AUTH-001 Authentication Requirements Are Defined

- **Requirement:** The application defines its authentication requirements — the
  factors required, the credential policy, the session policy, and the recovery
  policy — and the requirements are documented.
- **Security Objective:** The authentication policy is explicit.
- **Risk:** An application without defined authentication requirements is one that
  implements authentication ad hoc. The gaps are invisible until they are exploited.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the authentication requirements document.
  2. Confirm that the factors, the credential policy, the session policy, and the
     recovery policy are defined.
  3. Confirm that the requirements are reviewed and updated.
  4. Confirm that the implementation matches the requirements.
- **Expected Result:** Authentication requirements are defined and documented.
- **Evidence:** The requirements document and the implementation.
- **Remediation:** Publish and review an authentication design specification covering
  permitted factors per risk tier, credential storage/complexity rules, session lifetimes,
  lockout/rate-limit thresholds, and recovery workflows; track deviations via documented
  risk acceptance.
- **References:** OWASP ASVS v5.0.0, V6.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### WEB-AUTH-002 Credentials Are Stored Securely

- **Requirement:** The application stores credentials using a mechanism that is
  appropriate for the credential type — passwords hashed with a memory-hard
  function, tokens encrypted at rest, and API keys stored in a secrets manager.
- **Security Objective:** A stored credential cannot be recovered by an attacker
  who gains access to the storage.
- **Risk:** Credentials stored in plaintext or with a weak hash are recovered by
  anyone who can read the storage. The storage is the target of every database
  breach.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the credential storage mechanism.
  2. Confirm that passwords are hashed with a memory-hard function — Argon2id,
     bcrypt, or scrypt.
  3. Confirm that tokens and API keys are encrypted at rest or stored in a
     secrets manager.
  4. Confirm that no credential is stored in plaintext.
- **Expected Result:** Credentials are stored securely.
- **Evidence:** The storage configuration and the source code.
- **Remediation:** Migrate password storage to a memory-hard hash (Argon2id preferred, or
  scrypt/bcrypt with OWASP-aligned cost parameters and unique per-user salts), encrypt
  reversible tokens/secrets at rest using KMS-managed keys, and never store plaintext
  credentials or API keys in source code or databases.
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### WEB-AUTH-003 Authentication Factors Are Selected Appropriately

- **Requirement:** The application selects authentication factors that match the
  risk of the operation — single factor for low-risk operations, multi-factor for
  high-risk operations — and the selection is documented.
- **Security Objective:** The authentication strength matches the operation's risk.
- **Risk:** An application that uses a single factor for a high-risk operation is
  one that can be compromised by a single stolen credential. The factor must match
  the risk.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the operations and their risk levels.
  2. Confirm that the authentication factor matches the risk level.
  3. Confirm that the selection is documented.
  4. Confirm that a change in risk level triggers a review of the factor.
- **Expected Result:** Authentication factors match operation risk.
- **Evidence:** The requirements document and the implementation.
- **Remediation:** Define a risk-tiered factor matrix requiring phishing-resistant MFA
  (WebAuthn/FIDO2) or strong MFA for administrative, privileged, and high-value actions,
  enforce it server-side at each protected route, and remove weak single-factor bypasses.
- **References:** NIST SP 800-63B-4, Section 2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.3.3, V6.3.6 — <https://asvs.owasp.org/>

### WEB-AUTH-004 Authentication Events Are Logged

- **Requirement:** Every authentication event — successful login, failed login,
  logout, and account lockout — is logged with the user, the source, the timestamp,
  and the outcome.
- **Security Objective:** Authentication activity is auditable.
- **Risk:** An application that does not log authentication events cannot detect a
  brute-force attack, cannot investigate a compromised account, and cannot prove
  that a login happened.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that authentication events are logged.
  2. Confirm that the log entry includes the user, the source, the timestamp, and
     the outcome.
  3. Confirm that the log is forwarded to the central store.
  4. Confirm that the log is reviewed.
- **Expected Result:** Authentication events are logged and reviewed.
- **Evidence:** The logging configuration and the log entries.
- **Remediation:** Instrument authentication handlers to emit structured events for
  successful logins, failed attempts, logouts, lockouts, and MFA outcomes with timestamp,
  user identifier, source IP, user agent, and reason code (excluding secrets), and forward
  them to centralized log retention.
- **References:** OWASP ASVS v5.0.0, V16.3.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTH-005 Authentication Bypass Is Prevented

- **Requirement:** The application prevents authentication bypass — including
  parameter tampering, forced browsing, and logic flaws that skip the
  authentication check.
- **Security Objective:** Every protected resource requires authentication.
- **Risk:** An authentication bypass allows an attacker to access protected
  resources without authenticating. The bypass is usually a logic flaw, not a
  missing check.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the protected resources.
  2. For each, confirm that authentication is required and enforced.
  3. Test by accessing the resource without authentication.
  4. Test by tampering with parameters that control authentication state.
- **Expected Result:** No protected resource is accessible without authentication.
- **Evidence:** The source code and the test result.
- **Remediation:** Enforce centralized, default-deny authentication middleware on every
  protected route and API handler, eliminate client-trusted identity parameters or hidden
  endpoints, derive user identity solely from verified server-side session/token state, and
  add negative regression tests for each bypass path.
- **References:** NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.3.1, V6.3.4 — <https://asvs.owasp.org/>

### WEB-AUTH-006 Authentication State Is Managed Securely

- **Requirement:** The application's authentication state — the session, the token,
  the cookie — is managed securely, with appropriate expiration, rotation, and
  invalidation.
- **Security Objective:** Authentication state cannot be stolen or reused.
- **Risk:** Authentication state that is long-lived, not rotated, or not invalidated
  on logout is state that can be stolen and reused.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the authentication state mechanism.
  2. Confirm that it expires, rotates, and is invalidated on logout.
  3. Confirm that the state is protected in transit and at rest.
  4. Confirm that the state is not exposed in URLs or logs.
- **Expected Result:** Authentication state is managed securely.
- **Evidence:** The source code and the configuration.
- **Remediation:** Enforce bounded idle and absolute timeouts on server-side sessions and
  tokens, rotate identifiers on login and privilege changes, invalidate state server-side on
  logout, set `Secure`/`HttpOnly`/`SameSite` cookie flags, and exclude tokens from URLs,
  referrers, and logs.
- **References:** OWASP ASVS v5.0.0, V7.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTH-007 Authentication Errors Are Handled Securely

- **Requirement:** Authentication errors do not reveal whether the username exists,
  and do not reveal the authentication mechanism, and are logged for review.
- **Security Objective:** An attacker cannot enumerate accounts or learn the
  authentication mechanism.
- **Risk:** Error messages that distinguish between a wrong username and a wrong
  password allow account enumeration. Error messages that reveal the mechanism allow
  targeted attacks.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Test with a valid username and an invalid password.
  2. Test with an invalid username and any password.
  3. Confirm that the error messages are identical.
  4. Confirm that the errors are logged.
- **Expected Result:** Authentication errors are uniform and logged.
- **Evidence:** The test result and the log entries.
- **Remediation:** Return identical generic error messages and HTTP status codes for
  unknown usernames, wrong passwords, and locked accounts without exposing auth-backend
  internals; record detailed failure codes only in centralized server-side audit logs.
- **References:** NIST SP 800-53 Rev. 5, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.3.8 — <https://asvs.owasp.org/>

### WEB-AUTH-008 Authentication Is Tested

- **Requirement:** The application's authentication is tested — including bypass
  attempts, brute-force attempts, and credential stuffing — and the tests are
  automated and run in the pipeline.
- **Security Objective:** Authentication weaknesses are found before production.
- **Risk:** Authentication that is not tested is authentication that is assumed to
  work. The assumption is tested in production, by an attacker.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that authentication tests exist.
  2. Confirm that they cover bypass, brute-force, and credential stuffing.
  3. Confirm that they run in the pipeline.
  4. Confirm that a failure blocks the build.
- **Expected Result:** Authentication is tested in the pipeline.
- **Evidence:** The test suite and the pipeline configuration.
- **Remediation:** Add automated CI integration and security tests exercising unauthenticated
  access, parameter tampering, forced browsing, brute-force throttling, and credential
  stuffing defenses; configure the pipeline to fail builds on regression.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTH-009 Authentication Is Monitored

- **Requirement:** The application monitors authentication activity for anomalies —
  failed logins, locked accounts, unusual sources — and alerts on suspicious
  patterns.
- **Security Objective:** Authentication attacks are detected.
- **Risk:** Authentication that is not monitored is authentication that is attacked
  without detection.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that monitoring exists for authentication anomalies.
  2. Confirm that alerts are raised.
  3. Confirm that the alerts reach a named destination.
  4. Review the alert records.
- **Expected Result:** Authentication is monitored with alerts.
- **Evidence:** The monitoring configuration and the alert records.
- **Remediation:** Configure SIEM alerts and dashboards for anomalous failed-login spikes,
  account lockouts, credential-stuffing bursts, impossible travel, and unusual source ASNs,
  paired with documented SOC triage and containment runbooks.
- **References:** OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-AUTH-001 | Authentication Requirements Are Defined | Required | NOT-TESTED | | | | |
| WEB-AUTH-002 | Credentials Are Stored Securely | Required | NOT-TESTED | | | | |
| WEB-AUTH-003 | Authentication Factors Are Selected Appropriately | Required | NOT-TESTED | | | | |
| WEB-AUTH-004 | Authentication Events Are Logged | Required | NOT-TESTED | | | | |
| WEB-AUTH-005 | Authentication Bypass Is Prevented | Required | NOT-TESTED | | | | |
| WEB-AUTH-006 | Authentication State Is Managed Securely | Required | NOT-TESTED | | | | |
| WEB-AUTH-007 | Authentication Errors Are Handled Securely | Required | NOT-TESTED | | | | |
| WEB-AUTH-008 | Authentication Is Tested | Required | NOT-TESTED | | | | |
| WEB-AUTH-009 | Authentication Is Monitored | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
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
