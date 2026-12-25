# Web Cookie Security

## Metadata

- **Checklist ID:** WEB-COOKIE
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

Cookies carry session identifiers and other sensitive data. A cookie without the
Secure attribute is sent over plaintext. A cookie without HttpOnly is readable by
JavaScript. A cookie without SameSite is sent on cross-site requests. This checklist
states the requirements for cookie security.

## 2. Scope

**In scope**

- Secure attribute
- HttpOnly attribute
- SameSite attribute
- Cookie scope
- Cookie expiration
- Cookie prefixes
- Cookie integrity

**Out of scope**

- Session management — see
  [Web Session Management](web-session-management.md)
- CSRF protection — see
  [Web CSRF Protection](web-csrf-protection.md)

## 3. Applicability

Every control applies to every web application that uses cookies.

## 4. Prerequisites

- **Access required:** the application's cookie configuration and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the cookies in use.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-COOKIE-001 Cookies Have the Secure Attribute

- **Requirement:** Every cookie that carries sensitive data has the Secure
  attribute, so it is sent only over HTTPS.
- **Security Objective:** Sensitive cookies are not sent over plaintext.
- **Risk:** A cookie without the Secure attribute is sent over HTTP. An attacker on
  the network captures it.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. Confirm that every sensitive cookie has the Secure attribute.
  3. Confirm that the attribute is set server-side.
- **Expected Result:** All sensitive cookies have the Secure attribute.
- **Evidence:** The Set-Cookie headers.
- **Remediation:** Set the `Secure` attribute on every session, auth, and sensitive
  cookie globally in framework session settings and edge proxy rules so browsers never
  transmit them over plaintext HTTP; assert the attribute in CI response checks.
- **References:** NIST SP 800-53 Rev. 5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.1 — <https://asvs.owasp.org/>

### WEB-COOKIE-002 Cookies Have the HttpOnly Attribute

- **Requirement:** Every cookie that carries a session identifier or other
  sensitive data has the HttpOnly attribute, so it cannot be read by JavaScript.
- **Security Objective:** A stolen XSS payload cannot steal the session cookie.
- **Risk:** A cookie without HttpOnly is readable by any JavaScript on the page. An
  XSS vulnerability becomes a session theft.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. Confirm that every sensitive cookie has the HttpOnly attribute.
  3. Confirm that the attribute is set server-side.
- **Expected Result:** All sensitive cookies have the HttpOnly attribute.
- **Evidence:** The Set-Cookie headers.
- **Remediation:** Set the `HttpOnly` attribute on all session and authentication cookies
  so client-side JavaScript (`document.cookie`) cannot read or exfiltrate them during an
  XSS condition, and keep CSRF tokens separate when script access is needed.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.4 — <https://asvs.owasp.org/>

### WEB-COOKIE-003 Cookies Have the SameSite Attribute

- **Requirement:** Every cookie that carries a session identifier or other
  sensitive data has the SameSite attribute set to Lax or Strict.
- **Security Objective:** Sensitive cookies are withheld from cross-site requests
  (Strict always; Lax except on top-level GET navigations, by design).
- **Risk:** A cookie without SameSite is sent on every request to the domain,
  including cross-site requests. This is the basis of CSRF.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. Confirm that every sensitive cookie has the SameSite attribute.
  3. Confirm that the value is Lax or Strict.
- **Expected Result:** All sensitive cookies have SameSite set to Lax or Strict.
- **Evidence:** The Set-Cookie headers.
- **Remediation:** Set `SameSite=Lax` (or `SameSite=Strict` for high-sensitivity apps
  and admin portals) on session and auth cookies; only use `SameSite=None; Secure` for
  documented cross-site flows paired with full CSRF token defenses.
- **References:** NIST SP 800-53 Rev. 5, SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.2 — <https://asvs.owasp.org/>

### WEB-COOKIE-004 Cookie Scope Is Minimal

- **Requirement:** The cookie's Domain and Path attributes are set to the narrowest
  scope that the application requires.
- **Security Objective:** A cookie is sent only to the paths and domains that need
  it.
- **Risk:** A cookie with a broad Domain or Path is sent to more of the
  application than necessary. The broader the scope, the larger the attack
  surface.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. Confirm that the Domain and Path attributes are set.
  3. Confirm that they are the narrowest scope required.
- **Expected Result:** Sensitive cookies omit overly broad `Domain` attributes and specify the
  narrowest required `Path`.
- **Evidence:** The Set-Cookie headers.
- **Remediation:** Omit the `Domain` attribute so cookies bind strictly to the issuing
  host (avoiding broad parent-domain exposure across subdomains), and set `Path` to the
  narrowest subpath required by the application.
- **References:** NIST SP 800-53 Rev. 5, SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  (ASVS 5.0.0 has no Domain/Path scoping requirement; V3.3.3 governs the `__Host-`
  prefix, covered by WEB-COOKIE-006.)

### WEB-COOKIE-005 Cookie Expiration Is Limited

- **Requirement:** Persistent cookies that carry sensitive data have a defined,
  bounded expiration. Session cookies — which correctly carry no Expires or
  Max-Age attribute — are acceptable only when the server-side session they
  reference has enforced inactivity and absolute lifetimes.
- **Security Objective:** A stolen cookie has a limited lifetime.
- **Risk:** A persistent cookie with no expiration is a credential that never
  expires. The theft of such a cookie is a permanent compromise.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. For every persistent sensitive cookie, confirm that Expires or Max-Age is
     set and is not excessive.
  3. For every session cookie without Expires/Max-Age, confirm that the
     referenced server-side session enforces inactivity and absolute timeouts
     (see the session-control checklist), so the credential still expires.
- **Expected Result:** Cookie expiration is limited, directly for persistent
  cookies and through server-side session lifetimes for session cookies.
- **Evidence:** The Set-Cookie headers and the session timeout configuration.
- **Remediation:** Bound persistent-cookie expiration; bound session lifetimes
  server-side.
- **References:** NIST SP 800-53 Rev. 5, AC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V7.3.1, V7.3.2 — <https://asvs.owasp.org/>

### WEB-COOKIE-006 Cookie Prefixes Are Used

- **Requirement:** Cookies that carry sensitive data use the `__Secure-` or `__Host-`
  prefix, so the browser enforces the Secure attribute and the scope.
- **Security Objective:** The browser enforces cookie security.
- **Risk:** A cookie without a prefix relies on the application to set the
  attributes correctly. A prefix makes the browser enforce them.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Set-Cookie headers.
  2. Confirm that sensitive cookies use the `__Secure-` or `__Host-` prefix.
  3. Confirm that the prefix requirements are met.
- **Expected Result:** Sensitive cookies use a prefix.
- **Evidence:** The Set-Cookie headers.
- **Remediation:** Rename sensitive cookies with the `__Host-` prefix (requiring
  `Secure`, `Path=/`, and no `Domain`) or `__Secure-` prefix when subdomain scoping is
  strictly required, so browsers reject downgrade or cookie-tossing overrides.
- **References:** NIST SP 800-53 Rev. 5, SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.3.1, V3.3.3 — <https://asvs.owasp.org/>

### WEB-COOKIE-007 Cookie Integrity Is Protected

- **Requirement:** Cookies that carry sensitive data are protected against
  tampering — by a signature, by encryption, or by server-side storage.
- **Security Objective:** A tampered cookie is detected and rejected.
- **Risk:** A cookie that is not integrity-protected can be modified by the client.
  The modification is the path to privilege escalation.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the cookie integrity mechanism.
  2. Confirm that it uses a signature, encryption, or server-side storage.
  3. Attempt to tamper with a cookie.
  4. Confirm that the tampered cookie is rejected.
- **Expected Result:** Cookie integrity is protected.
- **Evidence:** The source code and the test result.
- **Remediation:** Keep sensitive state in opaque server-side sessions referenced by a
  CSPRNG ID; if client-side cookie payloads are unavoidable, protect them with
  authenticated encryption (AEAD) or HMAC-SHA256 using rotated server-side keys.
- **References:** NIST SP 800-53 Rev. 5, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V9.1.1, V11.3.3 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-COOKIE-001 | Cookies Have the Secure Attribute | Required | NOT-TESTED | | | | |
| WEB-COOKIE-002 | Cookies Have the HttpOnly Attribute | Required | NOT-TESTED | | | | |
| WEB-COOKIE-003 | Cookies Have the SameSite Attribute | Required | NOT-TESTED | | | | |
| WEB-COOKIE-004 | Cookie Scope Is Minimal | Required | NOT-TESTED | | | | |
| WEB-COOKIE-005 | Cookie Expiration Is Limited | Required | NOT-TESTED | | | | |
| WEB-COOKIE-006 | Cookie Prefixes Are Used | Recommended | NOT-TESTED | | | | |
| WEB-COOKIE-007 | Cookie Integrity Is Protected | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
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
- IETF RFC 6265 — <https://www.rfc-editor.org/info/rfc6265> — IETF Trust legal
  provisions
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
