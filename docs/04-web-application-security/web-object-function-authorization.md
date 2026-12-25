# Web Object and Function Authorization

## Metadata

- **Checklist ID:** WEB-OBJAUTHZ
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

Object-level and function-level authorization are the controls that prevent one user
from accessing another user's data or invoking another user's functions. They are the
controls that OWASP Top 10:2025 calls Broken Access Control, and they are the most
common vulnerability in web applications. This checklist states the requirements.

## 2. Scope

**In scope**

- Object-level authorization check
- Function-level authorization check
- IDOR prevention
- Horizontal access control
- Vertical access control
- Parameter tampering prevention
- Forced browsing prevention
- Authorization bypass testing
- Authorization error handling

**Out of scope**

- Authorization architecture — see
  [Web Authorization Security](web-authorization-security.md)
- Tenant-level authorization — see
  [Web Tenant Authorization](web-tenant-authorization.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's authorization configuration and the source
  code.
- **Permissions:** read access to the source code.
- **Preparation:** record the authorization model in use.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. Active tests require authorisation.

## 5. Security Checklist

### WEB-OBJAUTHZ-001 Object-Level Authorization Is Checked

- **Requirement:** Every access to an object — read, write, delete — is checked
  against the authenticated user's authorization, and the check is performed
  server-side.
- **Security Objective:** A user can access only the objects they are authorized to
  access.
- **Risk:** An application that does not check object-level authorization allows
  any authenticated user to access any object whose identifier they know.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the objects the application manages.
  2. For each, confirm that access is checked against the user's authorization.
  3. Confirm that the check is performed server-side.
  4. Test by accessing an object owned by another user.
- **Expected Result:** Object-level authorization is enforced.
- **Evidence:** The source code and the test result.
- **Remediation:** Enforce server-side ownership/scope authorization checks on every
  object read, write, and delete inside the service or data-access layer (using the
  authenticated principal ID), failing closed with `403`/`404` when unauthorized.
- **References:** OWASP ASVS v5.0.0, V8.2.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-002 Function-Level Authorization Is Checked

- **Requirement:** Every function — administrative, privileged, or restricted — is
  checked against the authenticated user's authorization, and the check is
  performed server-side.
- **Security Objective:** A user can invoke only the functions they are authorized
  to invoke.
- **Risk:** An application that does not check function-level authorization allows
  any authenticated user to invoke administrative functions.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the functions the application exposes.
  2. For each, confirm that authorization is checked.
  3. Confirm that the check is performed server-side.
  4. Test by invoking a privileged function as an unprivileged user.
- **Expected Result:** Function-level authorization is enforced.
- **Evidence:** The source code and the test result.
- **Remediation:** Protect every administrative, privileged, and restricted endpoint with
  explicit server-side role/permission middleware (default-deny), and verify non-privileged
  users cannot invoke them even with direct HTTP requests or modified HTTP verbs.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-003 Insecure Direct Object Reference Is Prevented

- **Requirement:** The application does not expose internal object identifiers in a
  way that allows an attacker to access objects by manipulating the identifier.
- **Security Objective:** Object identifiers cannot be used to bypass authorization.
- **Risk:** An application that uses sequential or predictable identifiers in URLs
  allows an attacker to enumerate objects by incrementing the identifier.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the object identifiers used in URLs and parameters.
  2. Confirm that they are not sequential or predictable.
  3. Confirm that authorization is checked regardless of the identifier's
     predictability.
  4. Test by manipulating an identifier to access another object.
- **Expected Result:** Object lookups use unpredictable identifiers where practical and enforce
  server-side ownership checks on every request.
- **Evidence:** The source code and the test result.
- **Remediation:** Replace predictable sequential integers in external URLs/APIs with
  UUIDv4/opaque identifiers where practical, and always enforce server-side ownership and
  tenant authorization checks on every object lookup regardless of ID format.
- **References:** OWASP ASVS v5.0.0, V8.2.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-004 Horizontal Access Control Is Enforced

- **Requirement:** The application prevents horizontal access control violations —
  a user accessing another user's data at the same privilege level.
- **Security Objective:** Users cannot access each other's data.
- **Risk:** Horizontal access control violations are the most common authorization
  flaw. They occur when the application checks that the user is authenticated but
  not that the user owns the object.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Create two accounts at the same privilege level.
  2. As user A, attempt to access user B's data.
  3. Confirm that access is denied.
  4. Repeat for read, write, and delete operations.
- **Expected Result:** Horizontal access is denied.
- **Evidence:** Cross-account test matrix and HTTP response captures proving User A receives
  `403`/`404` on read, write, and delete attempts against User B's objects.
- **Remediation:** Scope every object query and mutation to the authenticated user's
  ownership or team membership (via query predicate or row-level security) and add
  automated cross-account negative tests verifying User A cannot access User B's records.
- **References:** OWASP ASVS v5.0.0, V8.2.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-005 Vertical Access Control Is Enforced

- **Requirement:** The application prevents vertical access control violations — a
  lower-privileged user accessing a higher-privileged function.
- **Security Objective:** Users cannot escalate their privileges.
- **Risk:** Vertical access control violations allow a regular user to perform
  administrative actions. They occur when the application checks authentication
  but not the user's role.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Create accounts at different privilege levels.
  2. As a lower-privileged user, attempt to access a higher-privileged function.
  3. Confirm that access is denied.
  4. Repeat for each privileged function.
- **Expected Result:** Vertical access is denied.
- **Evidence:** Role-matrix test output and HTTP captures confirming lower-privileged accounts
  receive `403` across all administrative and restricted endpoints.
- **Remediation:** Require explicit server-side role/permission verification on every
  higher-privilege route and background action, removing reliance on hidden UI links or
  client-side role flags; test every privileged endpoint with lower-tier accounts.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-006 Access-Control Parameter Tampering Is Prevented

- **Requirement:** The application does not trust parameters that control access —
  role, privilege, price, or quantity — when they are supplied by the client.
- **Security Objective:** A client cannot grant themselves additional access.
- **Risk:** An application that trusts a client-supplied role parameter allows a
  user to become an administrator by changing the parameter. The parameter is not
  a security control.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the parameters that control access.
  2. Attempt to modify them in the request.
  3. Confirm that the modification is rejected or ignored.
  4. Confirm that the server-side value is used.
- **Expected Result:** Parameter tampering is prevented.
- **Evidence:** Request-tampering test results confirming client-supplied `role`, `privilege`,
  `price`, or `quantity` overrides are rejected or ignored server-side.
- **Remediation:** Bind incoming DTOs strictly to allowlisted editable fields (preventing
  mass assignment) and derive roles, permissions, prices, discounts, and ownership IDs
  solely from authoritative server-side session and database records.
- **References:** OWASP ASVS v5.0.0, V8.2.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-007 Forced Browsing Is Prevented

- **Requirement:** The application prevents forced browsing — accessing resources
  by guessing URLs — and every URL is protected by authorization.
- **Security Objective:** A resource cannot be reached by guessing its URL.
- **Risk:** An application that protects only the links it displays leaves every
  other URL accessible. An attacker who guesses the URL reaches the resource.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the protected resources.
  2. Attempt to access each by its URL without authorization.
  3. Confirm that access is denied.
  4. Confirm that the denial is enforced server-side.
- **Expected Result:** Forced browsing is prevented.
- **Evidence:** Automated route-inventory test output confirming direct unauthenticated or
  unauthorized URL requests fail closed with `401`/`403`.
- **Remediation:** Apply centralized default-deny authentication and authorization
  middleware across every route (including static/report exports, admin panels, and legacy
  APIs), auditing the route table in CI so no unguarded endpoint is deployed.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-OBJAUTHZ-008 Authorization Bypass Is Tested

- **Requirement:** The application's authorization is tested — including bypass
  attempts, parameter tampering, and forced browsing — and the tests are automated
  and run in the pipeline.
- **Security Objective:** Authorization weaknesses are found before production.
- **Risk:** Authorization that is not tested is authorization that is assumed to
  work. The assumption is tested in production, by an attacker.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that authorization tests exist.
  2. Confirm that they cover bypass, tampering, and forced browsing.
  3. Confirm that they run in the pipeline.
  4. Confirm that a failure blocks the build.
- **Expected Result:** Authorization is tested in the pipeline.
- **Evidence:** The test suite and the pipeline configuration.
- **Remediation:** Add automated CI authorization regression tests covering horizontal
  IDOR, vertical privilege escalation, HTTP verb/parameter tampering, and forced browsing
  across role fixtures, blocking merges on any unauthorized `2xx` response.
- **References:** NIST SP 800-53 Rev. 5, SA-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> (ASVS 5.0.0 has no
  authorization-testing requirement.)

### WEB-OBJAUTHZ-009 Authorization Errors Are Handled Securely

- **Requirement:** Authorization errors return a generic denial without revealing
  whether the resource exists, and are logged for review.
- **Security Objective:** An attacker cannot enumerate resources through error
  messages.
- **Risk:** An error message that says "not found" reveals that the resource does
  not exist. An error message that says "forbidden" reveals that it does.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to access a resource that does not exist.
  2. Attempt to access a resource that exists but is not authorized.
  3. Confirm that the responses are identical.
  4. Confirm that the denials are logged.
- **Expected Result:** Authorization errors are uniform and logged.
- **Evidence:** The test result and the log entries.
- **Remediation:** Return uniform `403`/`404` responses without leaking internal IDs,
  ownership, or policy rules (prefer `404` where hiding object existence matters), and log
  denied attempts with principal, resource, action, and source IP to the SIEM.
- **References:** NIST SP 800-53 Rev. 5, SI-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> (ASVS 5.0.0 has no uniform
  authorization-error requirement.)

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-OBJAUTHZ-001 | Object-Level Authorization Is Checked | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-002 | Function-Level Authorization Is Checked | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-003 | Insecure Direct Object Reference Is Prevented | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-004 | Horizontal Access Control Is Enforced | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-005 | Vertical Access Control Is Enforced | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-006 | Access-Control Parameter Tampering Is Prevented | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-007 | Forced Browsing Is Prevented | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-008 | Authorization Bypass Is Tested | Required | NOT-TESTED | | | | |
| WEB-OBJAUTHZ-009 | Authorization Errors Are Handled Securely | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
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
