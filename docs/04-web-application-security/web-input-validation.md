# Web Input Validation

## Metadata

- **Checklist ID:** WEB-INPUT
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

Input validation is the first line of defence against injection. An application that
validates input at the boundary and re-validates it on the server rejects the
malformed input before it reaches the database, the shell, or the browser. This
checklist states the requirements.

## 2. Scope

**In scope**

- Input validation architecture
- Allowlist validation
- Canonicalization
- Server-side enforcement
- Input length limits
- Input type validation
- Input encoding validation
- Validation error handling

**Out of scope**

- Injection prevention — see
  [Web SQL Injection Prevention](web-sql-injection-prevention.md) and
  [Web Command and Template Injection](web-command-template-injection.md)
- Output encoding — see
  [Web Output Encoding and XSS](web-output-encoding-xss.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's validation configuration and the source
  code.
- **Permissions:** read access to the source code.
- **Preparation:** record the validation framework in use.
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

### WEB-INPUT-001 Input Validation Is Architectured

- **Requirement:** The application has a defined input validation strategy —
  allowlist-based, at the boundary, and enforced by the framework.
- **Security Objective:** Input validation is consistent and complete.
- **Risk:** An application without a validation strategy validates ad hoc. Some
  inputs are validated and others are not, and the gaps are invisible.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a validation strategy is documented.
  2. Confirm that it is allowlist-based.
  3. Confirm that it is enforced at the boundary.
  4. Confirm that it is enforced by the framework.
- **Expected Result:** Input validation is architectured.
- **Evidence:** The strategy document and the source code.
- **Remediation:** Adopt a documented schema-based input validation strategy enforced at
  every server trust boundary using strict allowlists, centralized framework validators,
  and explicit rejection rules; document exceptions and review new entry points in PRs.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.1, V2.1.1 — <https://asvs.owasp.org/>

### WEB-INPUT-002 Allowlist Validation Is Used

- **Requirement:** The application validates input against an allowlist of permitted
  values, characters, or patterns, rather than a blocklist of forbidden ones.
- **Security Objective:** Only known-good input is accepted.
- **Risk:** A blocklist is always incomplete. An attacker finds the character or
  pattern that the blocklist missed. An allowlist is complete by construction.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the validation rules.
  2. Confirm that they use allowlists.
  3. Confirm that blocklists are not used.
  4. Test with input that is not in the allowlist.
- **Expected Result:** Allowlist validation is used.
- **Evidence:** The source code and the test result.
- **Remediation:** Replace character/keyword blocklists with strict allowlist schemas
  (enums, exact regexes anchored with `\A`/`\z`, numeric bounds, or format parsers)
  defining permitted values, character sets, and structures; reject everything else.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.2.1 — <https://asvs.owasp.org/>

### WEB-INPUT-003 Input Is Canonicalized Before Validation

- **Requirement:** Input is decoded and canonicalized into a single form before
  validation, and validation is not performed on encoded or escaped input.
- **Security Objective:** Validation sees the input as the application sees it.
- **Risk:** An application that validates encoded input and then decodes it
  validates a different string than the one it processes. The gap is the
  injection.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that input is canonicalized before validation.
  2. Confirm that validation is not performed on encoded input.
  3. Test with double-encoded input.
  4. Confirm that the double-encoded input is rejected.
- **Expected Result:** Input is canonicalized before validation.
- **Evidence:** The source code and the test result.
- **Remediation:** Normalize and decode inputs once (UTF-8 normalization, URL/HTML
  decoding) into canonical form before running validation, rejecting double-encoded or
  mixed-encoding payloads, and pass the canonical value downstream unchanged.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/>

### WEB-INPUT-004 Validation Is Enforced Server-Side

- **Requirement:** Input validation is enforced on the server, and client-side
  validation is used only for usability.
- **Security Objective:** Validation cannot be bypassed by disabling client-side
  checks.
- **Risk:** An application that relies on client-side validation is an application
  that can be bypassed by sending a request directly to the server.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Disable client-side validation.
  2. Submit invalid input.
  3. Confirm that the server rejects it.
- **Expected Result:** Validation is enforced server-side.
- **Evidence:** Direct HTTP/API test output (bypassing the UI) demonstrating server-side rejection
  of invalid payloads with `400`/`422`, plus controller/validator code.
- **Remediation:** Enforce the full validation schema inside server-side API controllers
  or domain services for every request, treating browser/mobile validation strictly as UX
  convenience; add negative tests sending invalid payloads directly via HTTP clients.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.2.2 — <https://asvs.owasp.org/>

### WEB-INPUT-005 Input Length Limits Are Enforced

- **Requirement:** The application enforces maximum length limits on all input
  fields, and the limits are appropriate for the field's purpose.
- **Security Objective:** An attacker cannot send arbitrarily large input.
- **Risk:** Input without a length limit can cause denial of service, buffer
  overflow, or storage exhaustion.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the input fields.
  2. For each, confirm that a maximum length is enforced.
  3. Test by sending input that exceeds the limit.
  4. Confirm that it is rejected.
- **Expected Result:** Length limits are enforced.
- **Evidence:** The source code and the test result.
- **Remediation:** Set explicit minimum and maximum length/size constraints on every
  input field, array, JSON payload, and request body (aligned with database column and
  protocol limits), returning `400`/`413` when exceeded before downstream processing.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.3.3 — <https://asvs.owasp.org/>

### WEB-INPUT-006 Input Type Is Validated

- **Requirement:** The application validates that input matches the expected type
  — string, number, date, email, and so on — and rejects input of the wrong
  type.
- **Security Objective:** Type confusion is prevented.
- **Risk:** An application that does not validate types can be confused by input
  that is interpreted as a different type. The confusion is the path to injection.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the input fields and their expected types.
  2. For each, send input of the wrong type.
  3. Confirm that it is rejected.
- **Expected Result:** All server-side input parsers enforce expected data types and reject
  type-mismatched payloads.
- **Evidence:** Schema/DTO definitions and integration test output confirming wrong-type inputs
  (e.g., objects/arrays for strings) are rejected.
- **Remediation:** Enforce strict runtime type checking and parsing (integers, booleans,
  UUIDs, ISO-8601 dates, emails) using typed DTOs/schemas (e.g., Pydantic, Zod, Bean
  Validation), disabling unsafe implicit type coercion and rejecting mismatched types.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.2.1, V15.3.5 — <https://asvs.owasp.org/>

### WEB-INPUT-007 Input Encoding Is Validated

- **Requirement:** The application validates the encoding of input — UTF-8, ASCII,
  and so on — and rejects input in an unexpected encoding.
- **Security Objective:** Encoding-based attacks are prevented.
- **Risk:** An application that does not validate encoding can be confused by
  input in an unexpected encoding. The confusion is the path to injection.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the expected encoding.
  2. Send input in a different encoding.
  3. Confirm that it is rejected.
- **Expected Result:** Input encoding is validated.
- **Evidence:** HTTP parser/middleware configuration specifying strict UTF-8 handling and test
  output confirming rejection of invalid byte sequences or unexpected charsets.
- **Remediation:** Require explicit character encoding (UTF-8) on HTTP requests, parsers,
  and storage layers; reject invalid byte sequences, null bytes, and unexpected charset
  headers rather than silently substituting replacement characters.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/>

### WEB-INPUT-008 Validation Errors Are Handled Securely

- **Requirement:** Validation errors return a generic message without revealing the
  validation logic, and are logged for review.
- **Security Objective:** An attacker cannot learn the validation rules.
- **Risk:** An error message that reveals the validation logic — "invalid
  character: <" — tells the attacker which characters are forbidden. The message
  is the bypass.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit invalid input.
  2. Confirm that the error message is generic.
  3. Confirm that the error is logged.
- **Expected Result:** Validation errors are generic and logged.
- **Evidence:** The test result and the log entries.
- **Remediation:** Return structured, non-sensitive validation errors describing only
  permitted contract constraints (never stack traces, regex internals, or SQL/parser
  details), and log repeated/anomalous validation failures with request context.
- **References:** NIST SP 800-53 Rev. 5, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V16.5.1, V16.5.3 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-INPUT-001 | Input Validation Is Architectured | Required | NOT-TESTED | | | | |
| WEB-INPUT-002 | Allowlist Validation Is Used | Required | NOT-TESTED | | | | |
| WEB-INPUT-003 | Input Is Canonicalized Before Validation | Required | NOT-TESTED | | | | |
| WEB-INPUT-004 | Validation Is Enforced Server-Side | Required | NOT-TESTED | | | | |
| WEB-INPUT-005 | Input Length Limits Are Enforced | Required | NOT-TESTED | | | | |
| WEB-INPUT-006 | Input Type Is Validated | Required | NOT-TESTED | | | | |
| WEB-INPUT-007 | Input Encoding Is Validated | Required | NOT-TESTED | | | | |
| WEB-INPUT-008 | Validation Errors Are Handled Securely | Required | NOT-TESTED | | | | |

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
