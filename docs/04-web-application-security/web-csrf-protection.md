# Web CSRF Protection

## Metadata

- **Checklist ID:** WEB-CSRF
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

Cross-site request forgery forces a victim's browser to make a request to an
application where the victim is authenticated. The request carries the victim's
session cookie, and the application cannot distinguish it from a legitimate
request. This checklist states the requirements for CSRF protection.

## 2. Scope

**In scope**

- CSRF token architecture
- CSRF token validation
- SameSite cookie configuration
- Origin and referer validation
- CSRF protection for sensitive operations
- Login CSRF
- CSRF testing
- Double-submit cookie
- Custom header validation

**Out of scope**

- Cookie attributes — see
  [Web Cookie Security](web-cookie-security.md)
- Session management — see
  [Web Session Management](web-session-management.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's CSRF configuration and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the CSRF mechanism in use.
- **Authorisation:** most verification is passive (configuration and source
  review), but several procedures submit forged, invalid-token, or missing-token
  requests. Those active tests require authorisation and test accounts.

### Verification safety

Configuration review is read-only. Forgery tests (submitting requests with a
missing, invalid, or foreign-session token) MUST be performed only against test
accounts in a test or staging environment, with the written authorisation of the
application owner, so that no production state change can result.

## 5. Security Checklist

### WEB-CSRF-001 CSRF Tokens Are Used

- **Requirement:** The application uses CSRF tokens for all state-changing
  requests, and the tokens are included in the request and validated on the
  server.
- **Security Objective:** A cross-site request cannot be forged.
- **Risk:** An application without CSRF tokens allows an attacker to forge
  requests that the victim's browser will make with the victim's session.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the state-changing requests.
  2. Confirm that each includes a CSRF token.
  3. Confirm that the token is validated on the server.
  4. Test by submitting a request without the token.
- **Expected Result:** CSRF tokens are used and validated.
- **Evidence:** The source code and the test result.
- **Remediation:** Generate cryptographically random, per-session or per-request CSRF
  tokens, embed them in every state-changing HTML form or custom request header, and
  enforce token presence and validation via framework CSRF middleware (never via GET).
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1 — <https://asvs.owasp.org/>

### WEB-CSRF-002 CSRF Tokens Are Validated Correctly

- **Requirement:** The application validates the CSRF token correctly — comparing
  it to the value stored in the session, and rejecting requests with an invalid
  or missing token.
- **Security Objective:** A forged token is rejected.
- **Risk:** An application that validates the token incorrectly — by checking
  only that it is present, or by comparing it to a predictable value — does not
  prevent CSRF.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a request with an invalid token.
  2. Submit a request with a missing token.
  3. Submit a request with a valid token from another session.
  4. Confirm that all are rejected.
- **Expected Result:** CSRF tokens are validated correctly.
- **Evidence:** Automated integration test output demonstrating `403` rejection on missing, empty,
  invalid, and cross-session CSRF tokens, plus validation middleware code.
- **Remediation:** Validate submitted CSRF tokens server-side against the session-bound
  expected value using a constant-time comparison, fail closed with `403` on missing,
  empty, or mismatched tokens, and rotate tokens upon authentication/privilege change.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1 — <https://asvs.owasp.org/>

### WEB-CSRF-003 SameSite Cookies Are Configured

- **Requirement:** The application sets the SameSite attribute on session cookies
  to Lax or Strict. Strict cookies are never sent on cross-site requests; Lax
  cookies are withheld cross-site except on top-level GET navigations, which is
  Lax's documented trade-off and does not weaken protection for state-changing
  requests because cross-site requests that change state are not top-level GETs.
- **Security Objective:** Session cookies are withheld from cross-site requests.
- **Risk:** A cookie without SameSite is sent on every request to the domain,
  including cross-site requests. This is the basis of CSRF.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. Confirm that the SameSite attribute is set to Lax or Strict.
  3. Confirm that the attribute is set server-side.
- **Expected Result:** Session and authentication cookies emit `SameSite=Lax` or `SameSite=Strict`
  unless a documented cross-site exception applies.
- **Evidence:** The Set-Cookie headers.
- **Remediation:** Configure session cookies with `SameSite=Lax` (or `Strict` for
  sensitive/admin sessions) in server cookie settings as defense-in-depth alongside
  synchronizer CSRF tokens, noting `SameSite` does not replace token checks on legacy
  browsers or same-site subdomains.
- **References:** NIST SP 800-53 Rev. 5, SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.2 — <https://asvs.owasp.org/>

### WEB-CSRF-004 Origin and Referer Are Validated

- **Requirement:** The application validates the Origin or Referer header on
  state-changing requests, and rejects requests from unexpected origins.
- **Security Objective:** Cross-site requests are rejected.
- **Risk:** An application that does not validate the origin cannot distinguish a
  legitimate request from a forged one.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Send a state-changing request with an unexpected Origin.
  2. Confirm that it is rejected.
  3. Send a request with a missing Origin.
  4. Confirm that it is rejected or handled safely.
- **Expected Result:** Origin and referer are validated.
- **Evidence:** Captured HTTP responses rejecting mismatched/unexpected `Origin` and `Referer`
  headers on state-changing requests, plus proxy/middleware configuration.
- **Remediation:** Validate the `Origin` header (falling back to `Referer` origin only
  when `Origin` is absent) on state-changing requests against an exact allowlist of
  trusted origins, rejecting missing or mismatched cross-origin requests with `403`.
- **References:** NIST SP 800-53 Rev. 5, SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1, V3.5.2, V3.5.3 — <https://asvs.owasp.org/>

### WEB-CSRF-005 Sensitive Operations Have CSRF Protection

- **Requirement:** All sensitive operations — password change, email change,
  payment, and deletion — have CSRF protection, even if other operations do not.
- **Security Objective:** Sensitive operations cannot be forged.
- **Risk:** An application that protects only some operations leaves the sensitive
  ones exposed.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the sensitive operations.
  2. For each, confirm that CSRF protection is in place.
  3. Test by submitting without a token.
  4. Confirm that the request is rejected.
- **Expected Result:** Sensitive operations have CSRF protection.
- **Evidence:** Test results showing password change, email change, payment, and deletion requests
  fail without valid CSRF tokens, alongside route middleware mappings.
- **Remediation:** Explicitly require CSRF token validation (plus re-authentication where
  appropriate) on password change, email/MFA change, payment, API-key creation, and
  deletion routes, auditing middleware exclusions to prevent accidental opt-outs.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1, V3.5.3 — <https://asvs.owasp.org/>

### WEB-CSRF-006 Login CSRF Is Prevented

- **Requirement:** The application prevents login CSRF — an attacker cannot force
  a victim to log in to an account controlled by the attacker.
- **Security Objective:** A victim cannot be logged in without their consent.
- **Risk:** Login CSRF allows an attacker to associate the victim's activity with
  an account the attacker controls, and then recover the data.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to forge a login request.
  2. Confirm that it is rejected or requires a token.
  3. Confirm that the login form has CSRF protection.
- **Expected Result:** Login and OAuth callback flows reject cross-site forged submissions and
  regenerate sessions on sign-in.
- **Evidence:** Captured HTTP test output demonstrating login rejection when pre-auth CSRF/`state`
  token is missing or mismatched, plus post-login session ID rotation logs.
- **Remediation:** Issue a pre-authentication CSRF token bound to an anonymous session
  cookie, require and verify it on login and OAuth callback endpoints (plus OAuth `state`
  parameter), and regenerate the session ID immediately after successful sign-in.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1, V7.6.2 — <https://asvs.owasp.org/>

### WEB-CSRF-007 CSRF Is Tested

- **Requirement:** The application is tested for CSRF — including token validation,
  SameSite, and origin checks — and the tests are automated and run in the
  pipeline.
- **Security Objective:** CSRF weaknesses are found before production.
- **Risk:** CSRF that is not tested is assumed to be prevented.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that CSRF tests exist.
  2. Confirm that they cover token validation, SameSite, and origin.
  3. Confirm that they run in the pipeline.
  4. Confirm that a failure blocks the build.
- **Expected Result:** CSRF is tested in the pipeline.
- **Evidence:** The test suite and the pipeline configuration.
- **Remediation:** Add automated CI integration tests submitting state-changing requests
  with missing, tampered, cross-session, and cross-origin CSRF tokens and headers, failing
  the pipeline if any unprotected mutation returns a success status.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1 — <https://asvs.owasp.org/>

### WEB-CSRF-008 Double-Submit Cookie Is Used Where Appropriate

- **Requirement:** Where a CSRF token cannot be stored server-side, the
  double-submit cookie pattern is used, and the token is compared between the
  cookie and the request body or header.
- **Security Objective:** CSRF protection works without server-side state.
- **Risk:** A double-submit cookie that is not compared correctly does not prevent
  CSRF.
- **Applicability:** Applies to every web application that uses the double-submit
  pattern.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the double-submit pattern is used.
  2. Confirm that the token is compared between cookie and request.
  3. Confirm that the comparison is secure.
- **Expected Result:** Double-submit cookie is used correctly.
- **Evidence:** Double-submit middleware source code showing HMAC/cryptographic binding to the
  session, constant-time comparison, and negative test results.
- **Remediation:** Where stateless APIs cannot store tokens server-side, implement a
  signed double-submit cookie binding the HMAC-authenticated token to the user/session
  context, comparing the cookie value to the request header/body in constant time.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1 — <https://asvs.owasp.org/>

### WEB-CSRF-009 Custom Header Validation Is Used

- **Requirement:** The application validates a custom header — such as
  X-Requested-With — on state-changing requests, as an additional CSRF defence.
- **Security Objective:** Cross-site requests are rejected.
- **Risk:** A custom header that is not validated does not prevent CSRF. The
  validation is the defence.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a custom header is validated.
  2. Confirm that the validation is enforced server-side.
  3. Test by submitting without the header.
- **Expected Result:** Custom header validation is used.
- **Evidence:** The source code and the test result.
- **Remediation:** For AJAX/SPA state-changing JSON endpoints, require and verify a
  custom non-simple header (paired with strict CORS allowlists and CSRF tokens) so simple
  cross-origin form submissions cannot bypass browser preflight checks.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.5.1, V3.5.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-CSRF-001 | CSRF Tokens Are Used | Required | NOT-TESTED | | | | |
| WEB-CSRF-002 | CSRF Tokens Are Validated Correctly | Required | NOT-TESTED | | | | |
| WEB-CSRF-003 | SameSite Cookies Are Configured | Required | NOT-TESTED | | | | |
| WEB-CSRF-004 | Origin and Referer Are Validated | Required | NOT-TESTED | | | | |
| WEB-CSRF-005 | Sensitive Operations Have CSRF Protection | Required | NOT-TESTED | | | | |
| WEB-CSRF-006 | Login CSRF Is Prevented | Required | NOT-TESTED | | | | |
| WEB-CSRF-007 | CSRF Is Tested | Required | NOT-TESTED | | | | |
| WEB-CSRF-008 | Double-Submit Cookie Is Used Where Appropriate | Recommended | NOT-TESTED | | | | |
| WEB-CSRF-009 | Custom Header Validation Is Used | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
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
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
