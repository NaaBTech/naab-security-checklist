# Web Browser Security

## Metadata

- **Checklist ID:** WEB-BROWSERSEC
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

The browser is the execution environment for the application's client-side code.
Security headers tell the browser how to behave — what scripts to run, what frames
to allow, what content types to trust. This checklist states the requirements for
browser security.

## 2. Scope

**In scope**

- Content Security Policy
- Clickjacking prevention
- MIME sniffing protection
- Referrer policy
- Browser security headers
- HTML injection prevention
- JavaScript context security
- Subresource integrity
- Browser feature policy

**Out of scope**

- Output encoding — see
  [Web Output Encoding and XSS](web-output-encoding-xss.md)
- CSRF protection — see
  [Web CSRF Protection](web-csrf-protection.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's response headers and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the headers in use.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-BROWSERSEC-001 Content Security Policy Is Configured

- **Requirement:** The application sets a Content Security Policy that restricts
  the sources of scripts, styles, images, and other resources.
- **Security Objective:** The browser refuses to execute untrusted scripts.
- **Risk:** An application without a CSP allows any script to execute. An XSS
  vulnerability becomes a full compromise.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the response headers.
  2. Confirm that a Content-Security-Policy header is present.
  3. Confirm that the policy restricts script-src and other directives.
  4. Confirm that unsafe-inline and unsafe-eval are not used.
- **Expected Result:** A CSP is configured and restrictive.
- **Evidence:** The response headers.
- **Remediation:** Deploy a strict, nonce- or hash-based `Content-Security-Policy`
  header (starting in `Report-Only` mode to catch breakage before enforcing) disallowing
  `'unsafe-inline'`, `'unsafe-eval'`, and wildcard script sources; include
  `object-src 'none'`, `base-uri 'self'`, and `frame-ancestors`.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.4.3, V3.4.7 — <https://asvs.owasp.org/>

### WEB-BROWSERSEC-002 Clickjacking Is Prevented

- **Requirement:** The application prevents clickjacking — every response sets
  the frame-ancestors CSP directive so the application cannot be embedded by
  default. X-Frame-Options may be set additionally as a legacy fallback, but
  because it is obsolete it does not by itself satisfy this control.
- **Security Objective:** The application cannot be framed by another site.
- **Risk:** An application that can be framed can be used in a clickjacking
  attack — the user clicks on a hidden element.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the response headers.
  2. Confirm that frame-ancestors is set on every response.
  3. Confirm that the value prevents framing by other sites (the frame-ancestors
     directive, not X-Frame-Options alone).
- **Expected Result:** Clickjacking is prevented.
- **Evidence:** The response headers.
- **Remediation:** Set frame-ancestors on every response; retain X-Frame-Options
  only as a legacy fallback where older clients must be supported.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.4.6 — <https://asvs.owasp.org/>

### WEB-BROWSERSEC-003 MIME Sniffing Is Prevented

- **Requirement:** The application sets X-Content-Type-Options: nosniff, so the
  browser does not sniff the content type.
- **Security Objective:** The browser trusts the declared content type.
- **Risk:** An application without nosniff allows the browser to guess the content
  type. A file uploaded as an image can be interpreted as HTML.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the response headers.
  2. Confirm that X-Content-Type-Options: nosniff is present.
- **Expected Result:** MIME sniffing is prevented.
- **Evidence:** The response headers.
- **Remediation:** Configure the reverse proxy or application framework to emit
  `X-Content-Type-Options: nosniff` on every HTTP response alongside explicit, accurate
  `Content-Type` headers, and add a CI header check to prevent regressions.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.4.4 — <https://asvs.owasp.org/>

### WEB-BROWSERSEC-004 Referrer Policy Is Configured

- **Requirement:** The application sets a Referrer-Policy header that limits the
  referrer information sent to other sites.
- **Security Objective:** Sensitive URLs are not leaked through the referrer.
- **Risk:** An application without a referrer policy sends the full URL —
  including parameters — as the referrer. The parameters may contain sensitive
  data.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the response headers.
  2. Confirm that a Referrer-Policy header is present.
  3. Confirm that the value is strict-origin-when-cross-origin or stricter.
- **Expected Result:** Referrer policy is configured.
- **Evidence:** The response headers.
- **Remediation:** Emit `Referrer-Policy: strict-origin-when-cross-origin` (or
  `no-referrer` for sensitive tokens/reset pages) globally from the edge or application
  middleware so full URLs and query parameters are not leaked cross-origin.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.4.5 — <https://asvs.owasp.org/>

### WEB-BROWSERSEC-005 Browser Security Headers Are Set

- **Requirement:** The application sets the browser security headers — HSTS,
  Permissions-Policy, and others — appropriate to its risk.
- **Security Objective:** The browser behaves securely by default.
- **Risk:** An application without security headers relies on the browser's
  defaults, which are permissive.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the response headers.
  2. Confirm that HSTS is set.
  3. Confirm that Permissions-Policy is set.
  4. Confirm that other relevant headers are set.
- **Expected Result:** Browser security headers are set.
- **Evidence:** The response headers.
- **Remediation:** Configure HSTS (`Strict-Transport-Security: max-age=31536000;
  includeSubDomains`), `X-Content-Type-Options: nosniff`, `Referrer-Policy`,
  `Permissions-Policy`, and `COOP`/`CORP` headers at the edge/framework layer, and verify
  them in automated integration tests.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.4.1, V3.4.4, V3.4.8 — <https://asvs.owasp.org/>

### WEB-BROWSERSEC-006 Subresource Integrity Is Used

- **Requirement:** External scripts and styles are loaded with subresource
  integrity, so the browser verifies their hash before executing them.
- **Security Objective:** A compromised CDN cannot inject code.
- **Risk:** An application that loads scripts from a CDN without integrity checks
  trusts the CDN. A compromised CDN injects code into every page.
- **Applicability:** Applies to every web application that uses external
  resources.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the external resources.
  2. Confirm that each has an integrity attribute.
  3. Confirm that the hash is correct.
- **Expected Result:** Subresource integrity is used.
- **Evidence:** Rendered HTML templates/responses and CI build check output showing `integrity`
  (SHA-256/SHA-384) and `crossorigin="anonymous"` on external scripts and stylesheets.
- **Remediation:** Pin SHA-384 (or SHA-256) `integrity` attributes and
  `crossorigin="anonymous"` on all third-party scripts and stylesheets loaded from CDNs,
  prefer self-hosting critical assets, and fail CI builds if external tags lack SRI hashes.
- **References:** NIST SP 800-53 Rev. 5, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.6.1 — <https://asvs.owasp.org/>

### WEB-BROWSERSEC-007 Browser Feature Policy Is Configured

- **Requirement:** The application configures the Permissions-Policy to disable
  browser features it does not use — camera, microphone, geolocation, and so on.
- **Security Objective:** Unused browser features are disabled.
- **Risk:** An application that does not disable unused features leaves them
  available to any script on the page. A compromised script can use them.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the browser features the application uses.
  2. Confirm that Permissions-Policy disables the rest.
  3. Confirm that the policy is enforced.
- **Expected Result:** Browser feature policy is configured.
- **Evidence:** The response headers.
- **Remediation:** Emit a restrictive `Permissions-Policy` header disabling unused
  browser capabilities (for example, `camera=(), microphone=(), geolocation=(), payment=()`)
  and explicitly allowlisting only origins that require specific APIs.
- **References:** NIST SP 800-53 Rev. 5, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  (ASVS 5.0.0 has no Permissions-Policy requirement; least-privilege configuration
  is the governing principle.)

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-BROWSERSEC-001 | Content Security Policy Is Configured | Required | NOT-TESTED | | | | |
| WEB-BROWSERSEC-002 | Clickjacking Is Prevented | Required | NOT-TESTED | | | | |
| WEB-BROWSERSEC-003 | MIME Sniffing Is Prevented | Required | NOT-TESTED | | | | |
| WEB-BROWSERSEC-004 | Referrer Policy Is Configured | Required | NOT-TESTED | | | | |
| WEB-BROWSERSEC-005 | Browser Security Headers Are Set | Required | NOT-TESTED | | | | |
| WEB-BROWSERSEC-006 | Subresource Integrity Is Used | Recommended | NOT-TESTED | | | | |
| WEB-BROWSERSEC-007 | Browser Feature Policy Is Configured | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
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
