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
- **Evidence:** Session-creation handler source code showing CSPRNG token generation strictly
  post-authentication, plus unit test verifying anonymous sessions lack auth state.
- **Remediation:** Issue session tokens exclusively after server-side authentication
  succeeds (avoiding anonymous authenticated-equivalent state), generated using the
  platform CSPRNG (e.g., `secrets.token_urlsafe(32)`, `crypto.randomBytes(32)`).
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
- **Remediation:** Replace predictable, sequential, timestamp-based, or custom session
  IDs with at least 128 bits (256 bits recommended) of cryptographic randomness from an
  OS/framework CSPRNG, storing only opaque identifiers.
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
- **Evidence:** Before/after HTTP login traces demonstrating the session identifier value changes
  upon authentication and the pre-login identifier is rejected.
- **Remediation:** Call the framework's session regeneration API immediately upon login,
  MFA completion, and privilege elevation, deleting the pre-authentication session record
  server-side so any attacker-seeded ID becomes invalid.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.2.4 — <https://asvs.owasp.org/>

### WEB-SESS-004 Session Hijacking Is Prevented

- **Requirement:** A stolen session identifier is made difficult to replay: the
  cookie is Secure and HttpOnly, the identifier is regenerated on authentication,
  and idle and absolute session lifetimes are enforced. Client binding (device,
  TLS channel, or network attributes) may be used as a risk signal where the user
  population's network behaviour is stable, but a hard binding to IP address
  alone MUST NOT be required — it breaks legitimate use behind NAT, VPN egress,
  and mobile roaming, and is not a substitute for the protections above.
- **Security Objective:** A stolen session identifier is difficult to replay and
  its usable lifetime is short.
- **Risk:** A session identifier that can be replayed freely can be stolen (for
  example through script access or a related leak) and used from anywhere until
  it expires. Cookie attributes, regeneration, and bounded lifetimes limit that
  window; rigid IP binding instead locks out legitimate users on changing
  networks without stopping theft from the same network path.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain a session identifier and attempt to use it from a different client
     (for example a second browser profile or test host).
  2. Confirm that cookie protections, regeneration on authentication, and
     enforced idle/absolute lifetimes are in place.
  3. Where client binding is claimed as a control, confirm it is enforced as a
     risk signal with a documented user-impact assessment — not as a hard IP
     match — and that replay from a different client is detected, challenged,
     or re-authenticated.
- **Expected Result:** Session replay is impeded by cookie protections,
  regeneration, and bounded lifetimes, with any binding applied proportionately.
- **Evidence:** The test result and the session configuration.
- **Remediation:** Apply Secure/HttpOnly cookie attributes, regenerate the
  identifier on authentication, enforce idle and absolute lifetimes, and treat
  client attributes as risk signals rather than hard IP bindings.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.1, V3.3.4, V7.2.1 — <https://asvs.owasp.org/>

### WEB-SESS-005 Session Storage Is Secure

- **Requirement:** Session state is protected from client tampering by one of two
  accepted designs: (a) server-side storage, where the client holds only an
  opaque identifier and the server-side store is itself protected; or
  (b) self-contained tokens that are signed or encrypted so tampering is
  detected, carry no sensitive data, and have a defined revocation or expiry
  strategy. A client-side token that is neither integrity-protected nor
  encrypted does not satisfy this control.
- **Security Objective:** Session data cannot be tampered with by the client.
- **Risk:** A client-side session — a cookie containing unauthenticated session
  data — can be tampered with by the client to alter privileges or identity. An
  unprotected server-side store is likewise exposed to tampering and theft.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the session storage mechanism (server-side store or self-contained
     token).
  2. If server-side: confirm the client holds only the identifier and the store
     is protected (access control, encryption at rest where appropriate).
  3. If self-contained: confirm the token is signed or encrypted, carries no
     sensitive data beyond the session token itself, and has a defined expiry
     and revocation strategy.
- **Expected Result:** Session state is integrity-protected, either server-side
  or by signed/encrypted self-contained tokens.
- **Evidence:** The source code and the configuration.
- **Remediation:** Move to a protected server-side store, or adopt signed or
  encrypted self-contained tokens with expiry and revocation.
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
- **Evidence:** Framework configuration disabling URL session rewriting, access-log audit output,
  and crawl/test results confirming zero session tokens in URLs or query strings.
- **Remediation:** Disable URL-rewriting session tracking globally, transmit session IDs
  strictly via `Secure; HttpOnly; SameSite` cookies (or `Authorization` headers), and set
  `Referrer-Policy` to prevent leakage of any legacy tokens in URLs or logs.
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
- **Remediation:** Add automated CI tests checking session entropy, cookie flags,
  fixation regeneration on login, idle/absolute timeouts, logout revocation, and absence of
  session IDs in URLs/logs, failing the build on any regression.
- **References:** NIST SP 800-53 Rev. 5, SA-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> (ASVS 5.0.0 defines session
  behaviours, not a session-testing requirement.)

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
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
