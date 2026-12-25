# Web Output Encoding and XSS

## Metadata

- **Checklist ID:** WEB-OUTENC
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

Cross-site scripting is the injection of untrusted data into a web page that is then
executed by the browser. Context-aware output encoding is the control that prevents
it: the data is encoded for the context in which it is rendered — HTML, attribute,
JavaScript, URL, or CSS. This checklist states the requirements.

## 2. Scope

**In scope**

- Context-aware output encoding
- Cross-site scripting prevention
- DOM-based XSS prevention
- HTML injection prevention
- JavaScript context security
- Template auto-escaping
- Encoding verification
- XSS testing

**Out of scope**

- Content Security Policy — see
  [Web Browser Security](web-browser-security.md)
- Input validation — see
  [Web Input Validation](web-input-validation.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the template engine and output encoding in use.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. Active tests require authorisation.

## 5. Security Checklist

### WEB-OUTENC-001 Output Encoding Is Context-Aware

- **Requirement:** The application encodes output for the context in which it is
  rendered — HTML, attribute, JavaScript, URL, or CSS — using the appropriate
  encoding for each context.
- **Security Objective:** Untrusted data is never interpreted as code.
- **Risk:** An application that uses a single encoding for all contexts leaves gaps.
  HTML encoding does not protect a JavaScript context.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the output contexts in the application.
  2. Confirm that each uses the appropriate encoding.
  3. Confirm that encoding is applied at the point of output.
- **Expected Result:** Output encoding is context-aware.
- **Evidence:** View/template source code and SAST output demonstrating context-appropriate encoding
  helpers for HTML, attribute, JavaScript, URL, and CSS sinks.
- **Remediation:** Apply strict context-specific encoding libraries matching the exact
  sink (HTML body, HTML attribute, JS string, URL component, CSS) at render time; never
  hand-roll string replacement filters or rely on input validation alone.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.2, V1.2.1 — <https://asvs.owasp.org/>

### WEB-OUTENC-002 Cross-Site Scripting Is Prevented

- **Requirement:** The application prevents cross-site scripting — reflected,
  stored, and DOM-based — by encoding output and validating input.
- **Security Objective:** Untrusted data cannot execute as script.
- **Risk:** XSS allows an attacker to execute script in the victim's browser. The
  script runs with the victim's privileges.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the output points.
  2. Confirm that output is encoded.
  3. Test with script payloads.
  4. Confirm that the payload is not executed.
- **Expected Result:** Reflected, stored, and DOM-based XSS payloads are encoded or sanitized and do
  not execute in the browser.
- **Evidence:** The source code and the test result.
- **Remediation:** Combine strict server-side input validation, auto-escaping output
  encoding, strict CSP (`nonce`/hash-based), and HTML sanitization (e.g. DOMPurify) where
  rich HTML is explicitly permitted to block reflected, stored, and DOM-based XSS.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.2, V1.2.1, V3.2.2 — <https://asvs.owasp.org/>

### WEB-OUTENC-003 DOM-Based XSS Is Prevented

- **Requirement:** The application prevents DOM-based XSS — client-side script
  that uses untrusted data without encoding.
- **Security Objective:** Client-side code does not interpret untrusted data as
  script.
- **Risk:** DOM-based XSS occurs when client-side JavaScript uses untrusted data
  from the URL or the DOM without encoding. The server never sees the payload.
- **Applicability:** Applies to every web application with client-side JavaScript.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the client-side JavaScript.
  2. Identify uses of untrusted data — location.hash, document.referrer, and so
     on.
  3. Confirm that the data is encoded before use.
  4. Test with script payloads in the URL.
- **Expected Result:** DOM-based XSS is prevented.
- **Evidence:** The source code and the test result.
- **Remediation:** Replace dangerous DOM sinks (`innerHTML`, `outerHTML`,
  `document.write`) with safe APIs (`textContent`, `createElement`); where HTML must be
  rendered, sanitize untrusted data through a vetted library such as DOMPurify with
  strict defaults.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V3.2.2, V3.2.3 — <https://asvs.owasp.org/>

### WEB-OUTENC-004 HTML Injection Is Prevented

- **Requirement:** The application prevents HTML injection — user input that
  contains HTML is encoded, not rendered.
- **Security Objective:** User input cannot alter the page structure.
- **Risk:** HTML injection allows an attacker to inject HTML into the page. The
  injected HTML can be used for phishing or content spoofing.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Test with HTML in user input.
  2. Confirm that the HTML is encoded, not rendered.
  3. Confirm that the encoding is applied consistently.
- **Expected Result:** HTML injection is prevented.
- **Evidence:** HTTP response captures and browser test screenshots confirming injected HTML tags
  render as literal encoded text rather than active DOM markup.
- **Remediation:** HTML-encode all untrusted values before embedding in markup and use
  safe templating defaults; if rich markup is required, parse and sanitize against a
  strict tag/attribute allowlist, stripping scripts, event handlers, and `javascript:` URLs.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.1, V1.3.1 — <https://asvs.owasp.org/>

### WEB-OUTENC-005 JavaScript Context Security Is Enforced

- **Requirement:** The application enforces security in JavaScript contexts —
  untrusted data is not evaluated, and JSON is parsed safely.
- **Security Objective:** Untrusted data cannot execute as JavaScript.
- **Risk:** An application that evaluates untrusted data as JavaScript — using
  eval, setTimeout with a string, or similar — allows an attacker to execute
  arbitrary code.
- **Applicability:** Applies to every web application with JavaScript.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the source code for eval and similar functions.
  2. Confirm that none take user input.
  3. Confirm that JSON is parsed with JSON.parse, not eval.
- **Expected Result:** JavaScript context is secure.
- **Evidence:** Frontend source code and linter/SAST results confirming absence of `eval()`/`new
  Function()` and safe JSON serialization/parsing.
- **Remediation:** Eliminate `eval()`, `new Function()`, and string arguments to
  `setTimeout()`/`setInterval()`; serialize server data via safe JSON encoding (escaping
  `<`, `>`, `&`, and line separators) and parse with `JSON.parse()` or safe framework
  bindings.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.3 — <https://asvs.owasp.org/>

### WEB-OUTENC-006 Template Auto-Escaping Is Enabled

- **Requirement:** The template engine's auto-escaping is enabled, and output is
  encoded by default.
- **Security Objective:** Output is encoded unless explicitly disabled.
- **Risk:** A template engine with auto-escaping disabled requires every developer
  to remember to encode. The one who forgets introduces an XSS.
- **Applicability:** Applies to every web application that uses templates.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the template engine.
  2. Confirm that auto-escaping is enabled.
  3. Confirm that disabling it requires an explicit action.
- **Expected Result:** Template auto-escaping is enabled.
- **Evidence:** The template configuration.
- **Remediation:** Enable template-engine auto-escaping globally across all templates,
  audit and minimize raw/unescaped escape hatches (`|safe`, `dangerouslySetInnerHTML`,
  `v-html`), and lint templates in CI to block unreviewed overrides.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.2, V1.3.7 — <https://asvs.owasp.org/>

### WEB-OUTENC-007 Encoding Is Verified

- **Requirement:** Output encoding is verified — by automated tests, by code
  review, or by a scanner — and the verification is repeated.
- **Security Objective:** Encoding gaps are found before production.
- **Risk:** Encoding that is not verified is encoding that is assumed to be
  present. The assumption is tested in production, by an attacker.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that encoding is verified.
  2. Confirm that the verification is automated or reviewed.
  3. Confirm that the verification is repeated.
- **Expected Result:** Output encoding is verified repeatedly through automated tests, SAST rules,
  or documented peer review.
- **Evidence:** The verification records.
- **Remediation:** Enforce automated SAST rules for unsafe sinks, template-lint checks,
  and targeted code review verifying encoding context matches the rendering sink; re-run
  verification on every release touching view/template code.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.2, V1.2.1 — <https://asvs.owasp.org/>

### WEB-OUTENC-008 XSS Is Tested

- **Requirement:** The application is tested for XSS — reflected, stored, and
  DOM-based — and the tests are automated and run in the pipeline.
- **Security Objective:** XSS weaknesses are found before production.
- **Risk:** XSS that is not tested is XSS that is assumed to be absent.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that XSS tests exist.
  2. Confirm that they cover reflected, stored, and DOM-based.
  3. Confirm that they run in the pipeline.
  4. Confirm that a failure blocks the build.
- **Expected Result:** XSS is tested in the pipeline.
- **Evidence:** The test suite and the pipeline configuration.
- **Remediation:** Add automated CI XSS regression tests (unit/browser tests plus DAST
  scanning covering reflected, stored, and DOM-based sinks across key contexts), and fail
  builds on unescaped script execution findings.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.2, V1.2.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-OUTENC-001 | Output Encoding Is Context-Aware | Required | NOT-TESTED | | | | |
| WEB-OUTENC-002 | Cross-Site Scripting Is Prevented | Required | NOT-TESTED | | | | |
| WEB-OUTENC-003 | DOM-Based XSS Is Prevented | Required | NOT-TESTED | | | | |
| WEB-OUTENC-004 | HTML Injection Is Prevented | Required | NOT-TESTED | | | | |
| WEB-OUTENC-005 | JavaScript Context Security Is Enforced | Required | NOT-TESTED | | | | |
| WEB-OUTENC-006 | Template Auto-Escaping Is Enabled | Required | NOT-TESTED | | | | |
| WEB-OUTENC-007 | Encoding Is Verified | Required | NOT-TESTED | | | | |
| WEB-OUTENC-008 | XSS Is Tested | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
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
