# Web Session Control

## Metadata

- **Checklist ID:** WEB-SESSCTRL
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

A session that never expires, that cannot be revoked, or that survives a password
change is a session that can be stolen and used indefinitely. This checklist states
the requirements for controlling the session lifecycle after it is created.

## 2. Scope

**In scope**

- Idle timeout
- Absolute timeout
- Session revocation on logout
- Concurrent session limits
- Secure logout
- Session invalidation on password change
- Session invalidation on privilege change
- Session management after authentication changes
- Session monitoring

**Out of scope**

- Session creation and identifiers — see
  [Web Session Management](web-session-management.md)
- Cookie attributes — see
  [Web Cookie Security](web-cookie-security.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's session configuration and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the session mechanism in use.
- **Authorisation:** mostly passive configuration/source review; the active tests
  noted in individual controls (access attempts, tampering, invalid submissions)
  require written authorisation and test accounts.

### Verification safety

Configuration and source review is read-only. Active tests named in individual
controls (for example attempting access with a lower-privileged or unauthorised
test account, tampering with identifiers, submitting invalid input) MUST be
performed only with authorisation, against test accounts, and in a test/staging
environment where the application supports one.

## 5. Security Checklist

### WEB-SESSCTRL-001 Idle Timeout Is Configured

- **Requirement:** The application terminates a session after a defined period of
  inactivity, and the timeout is appropriate for the application's risk level.
- **Security Objective:** An unattended session does not remain available.
- **Risk:** A session that never times out is a session that is available to
  anyone who gains access to the device.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in and remain inactive.
  2. Confirm that the session is terminated after the timeout.
  3. Confirm that the timeout is enforced server-side.
  4. Confirm that the timeout is appropriate for the risk level.
- **Expected Result:** Idle timeout is configured and enforced.
- **Evidence:** The configuration and the test result.
- **Remediation:** Configure a server-side idle timeout aligned with application risk
  (e.g., 15–30 minutes for sensitive/admin apps), resetting only on authenticated user
  activity (not background health/polling calls) and enforcing expiry server-side.
- **References:** OWASP ASVS v5.0.0, V7.3.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SESSCTRL-002 Absolute Timeout Is Configured

- **Requirement:** The application terminates a session after a defined absolute
  duration, regardless of activity.
- **Security Objective:** A session cannot persist indefinitely.
- **Risk:** An idle timeout alone allows a session to persist indefinitely if the
  user keeps it active. An absolute timeout ensures that every session ends.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in and remain active.
  2. Confirm that the session is terminated after the absolute duration.
  3. Confirm that the duration is enforced server-side.
- **Expected Result:** Absolute timeout is configured and enforced.
- **Evidence:** The configuration and the test result.
- **Remediation:** Enforce a hard server-side maximum session lifetime regardless of
  activity (e.g., 8–12 hours for standard business apps, shorter for privileged sessions),
  requiring full re-authentication once reached.
- **References:** OWASP ASVS v5.0.0, V7.3.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SESSCTRL-003 Session Revocation on Logout Is Enforced

- **Requirement:** When a user logs out, the session is revoked server-side, and
  the session identifier is invalidated.
- **Security Objective:** A logged-out session cannot be reused.
- **Risk:** A logout that only clears the client-side cookie leaves the session
  valid on the server. An attacker who captured the identifier can still use it.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in and capture the session identifier.
  2. Log out.
  3. Attempt to use the captured identifier.
  4. Confirm that it is rejected.
- **Expected Result:** Logout revokes the session server-side.
- **Evidence:** HTTP test output confirming the revoked session cookie/token returns `401`
  immediately after logout, plus server-side session-store invalidation code.
- **Remediation:** Delete or mark the session record revoked inside the server-side
  session store on logout (and revoke refresh tokens/short-lived JWT sessions via blocklist
  or token version), verifying the old token immediately returns `401`.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.4.1 — <https://asvs.owasp.org/>

### WEB-SESSCTRL-004 Concurrent Sessions Are Limited

- **Requirement:** The application limits the number of concurrent sessions per
  user, and the limit is appropriate for the application's risk level.
- **Security Objective:** A stolen credential cannot be used from many places at
  once.
- **Risk:** An application that allows unlimited concurrent sessions cannot detect
  a stolen credential. The limit is the detection mechanism.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in from multiple clients.
  2. Confirm that the limit is enforced.
  3. Confirm that the documented behaviour when the limit is exceeded is enforced
     (for example the new session is rejected, or the oldest session is revoked —
     either is acceptable if documented per ASVS V7.1.2; the procedure must match
     the documented behaviour, not assume oldest-first revocation).
- **Expected Result:** Concurrent sessions are limited.
- **Evidence:** The configuration and the test result.
- **Remediation:** Enforce a configurable per-account concurrent session cap in the
  server-side session store aligned with risk, revoking the oldest session (or denying the
  new one) when exceeded and notifying the user of session termination.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.1.2 — <https://asvs.owasp.org/>

### WEB-SESSCTRL-005 Logout Is Secure

- **Requirement:** Logout clears the session on the client and the server, and
  clears any cached data.
- **Security Objective:** No session data remains after logout.
- **Risk:** A logout that leaves session data in the browser cache allows a
  subsequent user to see the previous user's data.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in and access sensitive data.
  2. Log out.
  3. Confirm that the session is cleared on the client.
  4. Confirm that the session is cleared on the server.
  5. Confirm that cached data is cleared.
- **Expected Result:** Logout clears all session data.
- **Evidence:** Captured logout HTTP headers (`Set-Cookie` expiry, `Cache-Control: no-store`) and
  browser storage/session-store verification showing all state cleared.
- **Remediation:** Revoke the session server-side, expire session cookies with matching
  `Path`/`Domain`/`Secure` attributes (`Max-Age=0`), clear client-side storage
  (`localStorage`/`sessionStorage`), and emit `Cache-Control: no-store` on authenticated
  pages.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.4.1, V7.4.4 — <https://asvs.owasp.org/>

### WEB-SESSCTRL-006 Session Is Invalidated on Password Change

- **Requirement:** When a user changes their password, the application terminates
  all other active sessions (the session performing the change may continue, or
  may be required to re-authenticate — either is acceptable if documented). ASVS
  V7.4.3 requires that the user is given the option to terminate all other active
  sessions; automatic termination of all other sessions is the stronger default
  this control requires.
- **Security Objective:** A stolen session cannot persist after a password change.
- **Risk:** A session that persists after a password change allows an attacker who
  stole the session to keep using it. The session must be invalidated.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in from two clients.
  2. Change the password on one client.
  3. Confirm that the other client's session is invalidated.
- **Expected Result:** Password change invalidates all sessions.
- **Evidence:** Integration test output proving concurrent sessions and refresh tokens issued before
  a password change are rejected with `401` afterward.
- **Remediation:** On password change, revoke all other active sessions, remember-me
  grants, and refresh tokens server-side, rotate the active session ID if retained, and
  send an out-of-band notification to the user's verified email address.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.4.3 — <https://asvs.owasp.org/>

### WEB-SESSCTRL-007 Session Is Invalidated on Privilege Change

- **Requirement:** When a user's privileges change, all existing sessions are
  invalidated and re-authentication is required.
- **Security Objective:** A session that was established with lower privileges does
  not persist with higher privileges.
- **Risk:** A session that persists after a privilege change allows a user to
  continue with their old privileges, or to use a stolen session with new
  privileges.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Change a user's privileges.
  2. Confirm that existing sessions are invalidated.
  3. Confirm that re-authentication is required.
- **Expected Result:** Privilege change invalidates sessions.
- **Evidence:** Integration test output proving sessions active prior to a role/privilege change are
  revoked and require re-authentication.
- **Remediation:** Trigger immediate server-side session revocation (or force token
  re-validation via a monotonically increasing security stamp/version claim) whenever a
  user's role, group membership, or privileges are modified.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.4, V8.3.2 — <https://asvs.owasp.org/>

### WEB-SESSCTRL-008 Session Is Monitored

- **Requirement:** Session activity is monitored for anomalies — unusual locations,
  unusual times, and concurrent sessions from different locations — and alerts
  are raised.
- **Security Objective:** Session theft is detected.
- **Risk:** A stolen session that is not monitored is used until it expires. The
  monitoring is the detection mechanism.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that session monitoring exists.
  2. Confirm that alerts are raised for anomalies.
  3. Confirm that the alerts reach a named destination.
  4. Review the alert records.
- **Expected Result:** Session activity is monitored with alerts.
- **Evidence:** The monitoring configuration and the alert records.
- **Remediation:** Log session creation, refresh, revocation, and timeout events with
  user ID, IP, ASN, and user agent; configure SIEM alerts for simultaneous sessions from
  distant locations, impossible travel, or unusual access hours.
- **References:** NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V16.3.1, V16.3.3 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SESSCTRL-001 | Idle Timeout Is Configured | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-002 | Absolute Timeout Is Configured | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-003 | Session Revocation on Logout Is Enforced | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-004 | Concurrent Sessions Are Limited | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-005 | Logout Is Secure | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-006 | Session Is Invalidated on Password Change | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-007 | Session Is Invalidated on Privilege Change | Required | NOT-TESTED | | | | |
| WEB-SESSCTRL-008 | Session Is Monitored | Recommended | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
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
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
