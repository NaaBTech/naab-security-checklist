# Web Session Management

## Metadata

- **Checklist ID:** WEB-SESS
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

A session is the container for an authenticated user's state. A session that is
predictable, fixable, hijackable, or never expires is a session that can be stolen.
This checklist states the requirements for session management in a web application.

## 2. Scope

**In scope**

- Session lifecycle
- Session identifier security
- Session fixation
- Session hijacking
- Session binding
- Session storage security
- Session ID in URL prevention
- Session testing

**Out of scope**

- Session expiration and revocation — see
  [Web Session Control](web-session-control.md)
- Cookie attributes — see
  [Web Cookie Security](web-cookie-security.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's session configuration and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the session mechanism in use.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-SESS-001 Session Creation Is Secure

- **Requirement:** A session is created only after successful authentication, and
  the session identifier is generated with a CSPRNG.
- **Security Objective:** A session cannot be predicted or forged.
- **Risk:** A session that is created before authentication, or whose identifier
  is predictable, can be guessed or fixed by an attacker.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a session is created only after successful authentication.
  2. Confirm that the session identifier is generated with a CSPRNG.
  3. Confirm that the identifier is at least 128 bits.
  4. Confirm that the identifier is not derived from user data.
- **Expected Result:** Sessions are created securely.
- **Evidence:** The source code.
- **Remediation:** Generate session identifiers with a CSPRNG after authentication.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.2, V7.2.4, V7.6.2 — <https://asvs.owasp.org/>

### WEB-SESS-002 Session Identifiers Have Sufficient Entropy

- **Requirement:** Session identifiers have at least 128 bits of entropy and are
  not sequential or predictable.
- **Security Objective:** A session identifier cannot be guessed.
- **Risk:** A session identifier with low entropy can be guessed. An attacker who
  guesses a valid identifier hijacks the session.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain several session identifiers.
  2. Confirm that they are not sequential.
  3. Confirm that they are not derived from user data.
  4. Confirm that they have at least 128 bits of entropy.
- **Expected Result:** Session identifiers have sufficient entropy.
- **Evidence:** The session identifiers.
- **Remediation:** Use a CSPRNG for session identifiers.
- **References:** NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.3 — <https://asvs.owasp.org/>

### WEB-SESS-003 Session Fixation Is Prevented

- **Requirement:** The session identifier is regenerated after authentication, so
  that a session identifier set before login cannot be used after login.
- **Security Objective:** An attacker cannot fix a session for a victim.
- **Risk:** An attacker who sets a session identifier on a victim's browser before
  login can use that identifier after the victim logs in. The fixated session is the
  attacker's.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain a session identifier before login.
  2. Log in.
  3. Confirm that the session identifier has changed.
  4. Confirm that the old identifier is invalid.
- **Expected Result:** Session identifier is regenerated on login.
- **Evidence:** The test result.
- **Remediation:** Regenerate the session identifier on authentication.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.4 — <https://asvs.owasp.org/>

### WEB-SESS-004 Session Hijacking Is Prevented

- **Requirement:** The session is bound to the client — by IP address, by device
  fingerprint, or by TLS channel — so that a stolen session identifier cannot be
  used from another client.
- **Security Objective:** A stolen session identifier is useless from another client.
- **Risk:** A session identifier that is not bound to the client can be stolen and
  used from anywhere. The binding is the defence.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain a session identifier.
  2. Attempt to use it from a different client.
  3. Confirm that the session is rejected or re-authenticated.
- **Expected Result:** Session hijacking is prevented.
- **Evidence:** The test result.
- **Remediation:** Bind the session to the client.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.1, V3.3.4, V7.2.1 — <https://asvs.owasp.org/>

### WEB-SESS-005 Session Storage Is Secure

- **Requirement:** The session is stored server-side, and the client holds only the
  session identifier, and the server-side store is protected.
- **Security Objective:** Session data cannot be tampered with by the client.
- **Risk:** A client-side session — a cookie containing the session data — can be
  tampered with by the client. The server-side store is the defence.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the session storage mechanism.
  2. Confirm that the session is stored server-side.
  3. Confirm that the client holds only the identifier.
  4. Confirm that the server-side store is protected.
- **Expected Result:** Session storage is server-side and protected.
- **Evidence:** The source code and the configuration.
- **Remediation:** Move session storage server-side.
- **References:** NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.4, V14.3.3 — <https://asvs.owasp.org/>

### WEB-SESS-006 Session Identifiers Are Not in URLs

- **Requirement:** Session identifiers are never included in URLs — query strings,
  path parameters, or referrers.
- **Security Objective:** Session identifiers are not leaked through URLs.
- **Risk:** A session identifier in a URL is leaked through the referrer header,
  through browser history, and through server logs.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the application's URLs.
  2. Confirm that no session identifier appears in any URL.
  3. Confirm that session identifiers are passed only in cookies or headers.
- **Expected Result:** Session identifiers are not in URLs.
- **Evidence:** The URL review.
- **Remediation:** Remove session identifiers from URLs.
- **References:** NIST SP 800-53 Rev. 5, SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V14.2.1 — <https://asvs.owasp.org/>

### WEB-SESS-007 Session Management Is Tested

- **Requirement:** The application's session management is tested — including
  fixation, hijacking, and expiration — and the tests are automated and run in the
  pipeline.
- **Security Objective:** Session weaknesses are found before production.
- **Risk:** Session management that is not tested is assumed to work. The
  assumption is tested in production, by an attacker.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that session management tests exist.
  2. Confirm that they cover fixation, hijacking, and expiration.
  3. Confirm that they run in the pipeline.
  4. Confirm that a failure blocks the build.
- **Expected Result:** Session management is tested in the pipeline.
- **Evidence:** The test suite and the pipeline configuration.
- **Remediation:** Add session management tests to the pipeline.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.1, V7.4.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SESS-001 | Session Creation Is Secure | Required | NOT-TESTED | | | | |
| WEB-SESS-002 | Session Identifiers Have Sufficient Entropy | Required | NOT-TESTED | | | | |
| WEB-SESS-003 | Session Fixation Is Prevented | Required | NOT-TESTED | | | | |
| WEB-SESS-004 | Session Hijacking Is Prevented | Required | NOT-TESTED | | | | |
| WEB-SESS-005 | Session Storage Is Secure | Required | NOT-TESTED | | | | |
| WEB-SESS-006 | Session Identifiers Are Not in URLs | Required | NOT-TESTED | | | | |
| WEB-SESS-007 | Session Management Is Tested | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
