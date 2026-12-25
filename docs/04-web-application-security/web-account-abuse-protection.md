# Web Account Abuse Protection

## Metadata

- **Checklist ID:** WEB-ACCTABUSE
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

Account enumeration tells an attacker which accounts exist. Account lockout tells an
attacker that a password was wrong. Rate limiting is the only control that slows a
brute-force attack. This checklist states the requirements for protecting
authentication endpoints from abuse.

## 2. Scope

**In scope**

- Account enumeration prevention
- Error message uniformity
- Timing attack prevention
- Account lockout policy
- Progressive delays
- Rate limiting on authentication endpoints
- CAPTCHA and bot protection
- IP-based throttling
- Distributed attack protection

**Out of scope**

- General authentication — see
  [Web Authentication Security](web-authentication-security.md)
- Password policy — see
  [Web Password Security](web-password-security.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's authentication configuration and the source
  code.
- **Permissions:** read access to the source code.
- **Preparation:** record the authentication endpoints.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-ACCTABUSE-001 Username Enumeration Is Prevented

- **Requirement:** The application does not reveal whether a username exists — in
  error messages, in response times, or in any other observable behaviour.
- **Security Objective:** An attacker cannot determine which accounts exist.
- **Risk:** Account enumeration allows an attacker to build a list of valid
  usernames, which is the first step of a targeted attack.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a login with a valid username and an invalid password.
  2. Submit a login with an invalid username and any password.
  3. Confirm that the responses are identical in content, status code, and timing.
  4. Repeat for registration, password reset, and account recovery.
- **Expected Result:** No observable difference between valid and invalid usernames.
- **Evidence:** Captured HTTP responses (status codes, bodies, headers, and timing measurements)
  comparing valid vs. unknown accounts across login, registration, and password-reset endpoints.
- **Remediation:** Return identical HTTP status codes, response bodies, headers, and
  normalized timing across login, registration, password reset, and recovery flows whether
  or not an account exists; avoid redirecting to distinct error URLs for unknown users.
- **References:** NIST SP 800-53 Rev. 5, AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.3.8 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-002 Error Messages Are Uniform

- **Requirement:** Authentication error messages are identical regardless of whether
  the username or the password is wrong.
- **Security Objective:** An attacker cannot distinguish between a wrong username
  and a wrong password.
- **Risk:** An error message that says "user not found" reveals that the username
  does not exist. An error message that says "wrong password" reveals that it
  does.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a login with a valid username and an invalid password.
  2. Submit a login with an invalid username and any password.
  3. Confirm that the error messages are identical.
- **Expected Result:** Error messages are identical.
- **Evidence:** Captured HTTP login failure responses comparing invalid-username and
  invalid-password requests, plus the relevant error-handling source code.
- **Remediation:** Replace account-specific failure strings (such as "user not found" or
  "wrong password") with a single generic message (for example, "Invalid credentials"),
  keeping specific failure reasons solely in protected server-side audit logs.
- **References:** NIST SP 800-53 Rev. 5, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.3.8 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-003 Timing Attacks Are Prevented

- **Requirement:** The application's response time does not vary based on whether the
  username exists or the password is correct.
- **Security Objective:** An attacker cannot enumerate accounts by timing.
- **Risk:** An application that checks the username first and returns quickly when
  it does not exist leaks the information through timing, even when the error
  message is uniform.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Measure the response time for a valid username with an invalid password.
  2. Measure the response time for an invalid username.
  3. Confirm that the times are within a few milliseconds of each other.
  4. Repeat for registration and password reset.
- **Expected Result:** Response times are consistent.
- **Evidence:** The timing measurements.
- **Remediation:** Perform a full dummy password-hash verification (using the same
  memory-hard algorithm and cost factor) whenever a submitted username does not exist, and
  use constant-time comparisons for secret/token checks so latency does not leak account
  existence.
- **References:** NIST SP 800-53 Rev. 5, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.3.8 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-004 Account Lockout Policy Is Configured

- **Requirement:** The application locks an account after a defined number of failed
  authentication attempts, and the lockout is temporary with a defined duration.
- **Security Objective:** Brute-force attacks are slowed.
- **Risk:** An account that is never locked can be brute-forced indefinitely.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to log in with an invalid password repeatedly.
  2. Confirm that the account is locked after the threshold.
  3. Confirm that the lockout is temporary.
  4. Confirm that the threshold and duration are documented.
- **Expected Result:** Account lockout is configured and enforced.
- **Evidence:** The lockout policy and the test result.
- **Remediation:** Configure temporary, automatically expiring account lockouts (or
  per-account throttling backed by out-of-band unlock/reset) after a documented failure
  threshold, log every lockout event, and alert operators on spikes to avoid denial-of-service
  abuse against valid accounts.
- **References:** NIST SP 800-53 Rev. 5, AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.1.1, V6.3.1 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-005 Progressive Delays Are Applied

- **Requirement:** The application applies progressive delays to failed
  authentication attempts, increasing the delay with each failure.
- **Security Objective:** Brute-force attacks are slowed without locking
  legitimate users out.
- **Risk:** A fixed lockout can be used to deny service to a legitimate user. A
  progressive delay slows the attacker without locking the user out.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to log in with an invalid password repeatedly.
  2. Measure the response time for each attempt.
  3. Confirm that the delay increases with each failure.
  4. Confirm that the delay resets on a successful login.
- **Expected Result:** Progressive delays are applied.
- **Evidence:** The timing measurements.
- **Remediation:** Enforce escalating server-side backoff delays (for example, exponential
  delays capped at a safe upper bound) after consecutive failed attempts per account and
  source, storing counters in shared server-side state so restarts or horizontal scaling
  cannot reset them.
- **References:** NIST SP 800-53 Rev. 5, AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.3.1 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-006 Rate Limiting Is Applied to Authentication Endpoints

- **Requirement:** The application rate-limits authentication endpoints — login,
  registration, password reset, and MFA verification — by IP address and by
  account.
- **Security Objective:** Brute-force attacks are slowed.
- **Risk:** An endpoint that is not rate-limited can be called thousands of times
  per second. The attacker's only limit is their bandwidth.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Send repeated requests to the login endpoint.
  2. Confirm that the rate limit is triggered.
  3. Confirm that the limit is applied by IP and by account.
  4. Confirm that the limit is enforced server-side.
- **Expected Result:** Rate limiting is applied and enforced.
- **Evidence:** The test result and the configuration.
- **Remediation:** Apply sliding-window or token-bucket rate limits at the gateway and
  application layers across login, registration, password-reset, and MFA-verification
  endpoints, keyed on both source IP and normalized account identifier; return `429 Too Many
  Requests` with `Retry-After` and log limit breaches.
- **References:** NIST SP 800-53 Rev. 5, AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V6.1.1, V6.3.1 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-007 CAPTCHA or Bot Protection Is Used

- **Requirement:** The application uses CAPTCHA or an equivalent bot protection
  mechanism on authentication endpoints, triggered by suspicious behaviour.
- **Security Objective:** Automated attacks are detected and blocked.
- **Risk:** An attacker who can automate login attempts can try millions of
  passwords. Bot protection forces the attacker to solve a challenge that is
  expensive to automate.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that CAPTCHA or bot protection is configured.
  2. Confirm that it is triggered by suspicious behaviour.
  3. Confirm that it is not triggered for legitimate users.
  4. Confirm that the protection is enforced server-side.
- **Expected Result:** Bot protection is configured and triggered appropriately.
- **Evidence:** The configuration and the test result.
- **Remediation:** Integrate adaptive bot-management or CAPTCHA challenges (server-side
  token verification with replay rejection) on authentication endpoints when risk signals
  such as elevated failure rates, suspicious user agents, or automated velocity appear.
- **References:** NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-008 IP-Based Throttling Is Configured

- **Requirement:** The application throttles requests by IP address, and the
  throttling is configured to handle distributed attacks.
- **Security Objective:** A single IP cannot overwhelm the authentication
  endpoint.
- **Risk:** An attacker with a single IP can be throttled, but an attacker with
  many IPs cannot. The throttling must be designed for distributed attacks.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that IP-based throttling is configured.
  2. Confirm that the throttling handles distributed attacks — by account, by
     device fingerprint, or by other signals.
  3. Confirm that the throttling is enforced server-side.
- **Expected Result:** IP-based throttling is configured for distributed attacks.
- **Evidence:** The configuration and the test result.
- **Remediation:** Configure per-IP throttling in the WAF, reverse proxy, or API gateway
  with allow/deny lists calibrated for shared NATs and CDNs (trusting forwarded IP headers
  only from verified proxies), and combine with account-level limits to curb distributed
  traffic.
- **References:** NIST SP 800-53 Rev. 5, AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.4.1, V6.3.1 — <https://asvs.owasp.org/>

### WEB-ACCTABUSE-009 Distributed Attack Protection Is Implemented

- **Requirement:** The application implements protection against distributed
  attacks — credential stuffing, password spraying, and distributed brute-force —
  using signals beyond IP address.
- **Security Objective:** Distributed attacks are detected and blocked.
- **Risk:** A distributed attack uses many IPs, each making a few requests. IP-based
  throttling does not catch it. Detection requires other signals — device
  fingerprint, behavioural analysis, or threat intelligence.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that distributed attack protection exists.
  2. Confirm that it uses signals beyond IP address.
  3. Confirm that it detects credential stuffing, password spraying, and
     distributed brute-force.
  4. Confirm that it is monitored and alerted.
- **Expected Result:** Distributed attack protection is implemented.
- **Evidence:** The configuration and the monitoring.
- **Remediation:** Deploy multi-signal abuse defenses combining breached-credential
  checks, device/client fingerprinting, ASN/velocity reputation, behavioral anomaly scoring,
  and step-up MFA challenges so distributed credential stuffing and password spraying are
  blocked without relying solely on source IP.
- **References:** NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.4.1, V6.3.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-ACCTABUSE-001 | Username Enumeration Is Prevented | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-002 | Error Messages Are Uniform | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-003 | Timing Attacks Are Prevented | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-004 | Account Lockout Policy Is Configured | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-005 | Progressive Delays Are Applied | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-006 | Rate Limiting Is Applied to Authentication Endpoints | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-007 | CAPTCHA or Bot Protection Is Used | Recommended | NOT-TESTED | | | | |
| WEB-ACCTABUSE-008 | IP-Based Throttling Is Configured | Required | NOT-TESTED | | | | |
| WEB-ACCTABUSE-009 | Distributed Attack Protection Is Implemented | Required | NOT-TESTED | | | | |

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
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
