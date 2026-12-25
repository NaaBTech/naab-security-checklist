# Web Authorization Security

## Metadata

- **Checklist ID:** WEB-AUTHZ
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

Authorisation is the control that determines what an authenticated user may do. A
broken authorisation control is the most common vulnerability in web applications,
and it is the one that gives an attacker access to data they should not see. This
checklist states the requirements for authorisation in a web application.

## 2. Scope

**In scope**

- Authorization architecture
- Default-deny policy
- Role definition and assignment
- Role hierarchy
- Permission granularity
- Attribute-based access control
- Authorization decision point
- Authorization enforcement point
- Authorization audit logging

**Out of scope**

- Object-level and function-level authorization — see
  [Web Object and Function Authorization](web-object-function-authorization.md)
- Tenant-level authorization — see
  [Web Tenant Authorization](web-tenant-authorization.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's authorization configuration and the source
  code.
- **Permissions:** read access to the source code.
- **Preparation:** record the authorization model in use.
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

### WEB-AUTHZ-001 The Authorization Model Is Defined and Documented

- **Requirement:** The application defines its authorization model — the roles, the
  permissions, the resources, and the rules — and the model is documented.
- **Security Objective:** The authorization policy is explicit.
- **Risk:** An application without a defined authorization model implements
  authorization ad hoc. The gaps are invisible until they are exploited.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the authorization model documentation.
  2. Confirm that the roles, permissions, resources, and rules are defined.
  3. Confirm that the model is reviewed and updated.
  4. Confirm that the implementation matches the model.
- **Expected Result:** The authorization model is defined and documented.
- **Evidence:** The model documentation and the implementation.
- **Remediation:** Document the authorization matrix enumerating every role, permission,
  resource type, action, and tenant/ownership constraint; store it under version control
  and review changes alongside feature PRs and threat models.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTHZ-002 Default-Deny Is Enforced

- **Requirement:** The application denies access by default, and a permission must
  be explicitly granted before it is allowed.
- **Security Objective:** An unconfigured resource is inaccessible.
- **Risk:** An application that allows by default is one that is accessible
  whenever a configuration step is missed. The missed step is the common case.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify a resource that has no explicit permission.
  2. Attempt to access it.
  3. Confirm that access is denied.
  4. Confirm that the denial is enforced server-side.
- **Expected Result:** Access is denied by default.
- **Evidence:** Automated negative-test output confirming unmapped and unpermitted routes return
  `403`, paired with default-deny middleware configuration.
- **Remediation:** Configure authorization middleware and policy engines to deny all
  requests unless an explicit allow rule matches the authenticated principal, resource, and
  action; remove implicit fallback allows and verify unmapped routes return `403`.
- **References:** NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V8.2.1, V8.3.1 — <https://asvs.owasp.org/>

### WEB-AUTHZ-003 Roles Are Defined and Assigned

- **Requirement:** The application defines its roles, and each role is assigned the
  minimum permissions it needs, and roles are assigned to users through a defined
  process.
- **Security Objective:** Users have only the permissions their role requires.
- **Risk:** Roles that are over-privileged give users access they do not need. Roles
  that are assigned without a process cannot be audited.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the role definitions.
  2. Confirm that each role has the minimum permissions.
  3. Confirm that roles are assigned through a defined process.
  4. Confirm that the assignment is auditable.
- **Expected Result:** Roles are defined, minimal, and assigned through a process.
- **Evidence:** The role definitions and the assignment process.
- **Remediation:** Define roles with minimum permissions and a defined assignment
  process.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTHZ-004 Role Hierarchy Is Enforced

- **Requirement:** Where roles are hierarchical, the hierarchy is enforced — a
  higher role inherits the permissions of lower roles, and a lower role cannot
  access higher-role resources.
- **Security Objective:** Role inheritance does not create unintended access.
- **Risk:** A role hierarchy that is not enforced can grant a lower role access to
  higher-role resources, or can fail to grant a higher role the permissions it
  needs.
- **Applicability:** Applies to every web application that uses role hierarchies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the role hierarchy.
  2. Confirm that inheritance is enforced.
  3. Confirm that a lower role cannot access higher-role resources.
  4. Test with accounts at different role levels.
- **Expected Result:** Role hierarchy is enforced.
- **Evidence:** The source code and the test result.
- **Remediation:** Enforce role inheritance server-side inside the central policy layer,
  remove duplicate client-side role checks, and add automated negative tests verifying
  lower-privilege roles receive `403` on every higher-tier route and action.
- **References:** NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>

### WEB-AUTHZ-005 Permissions Are Granular

- **Requirement:** Permissions are granular — defined at the level of the resource and
  the action — rather than coarse-grained roles that bundle unrelated permissions.
- **Security Objective:** A user receives only the permissions they need.
- **Risk:** Coarse-grained roles bundle permissions that are not needed together.
  A user who needs one permission receives all of them.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the permission definitions.
  2. Confirm that permissions are defined at the resource and action level.
  3. Confirm that roles are composed of permissions rather than the reverse.
  4. Confirm that no role bundles unrelated permissions.
- **Expected Result:** Permissions are granular.
- **Evidence:** The permission definitions.
- **Remediation:** Decompose coarse-grained roles (such as monolithic admin/user flags)
  into explicit `<resource>:<action>` permissions, bind each endpoint to the narrowest
  required permission, and audit existing assignments for least privilege.
- **References:** NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V8.2.1, V8.2.2, V8.2.3 — <https://asvs.owasp.org/>

### WEB-AUTHZ-006 Attribute-Based Access Control Is Used Where Appropriate

- **Requirement:** Where role-based access control is insufficient — because access
  depends on attributes of the user, the resource, or the environment —
  attribute-based access control is used.
- **Security Objective:** Access decisions consider all relevant attributes.
- **Risk:** An application that uses only roles cannot express policies that depend
  on context — time of day, location, or resource ownership. The policy is then
  implemented ad hoc, and the gaps are invisible.
- **Applicability:** Applies to every web application with context-dependent
  access.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the access policies that depend on context.
  2. Confirm that ABAC or an equivalent is used for them.
  3. Confirm that the attributes are evaluated at the decision point.
  4. Confirm that the attributes are trustworthy.
- **Expected Result:** ABAC is used where RBAC is insufficient.
- **Evidence:** The source code and the policy definitions.
- **Remediation:** Implement policy-as-code ABAC rules (for example, OPA/Rego or Cedar)
  evaluating user, resource, ownership, and environmental attributes for context-sensitive
  access decisions, backed by unit tests for edge cases and fail-closed defaults.
- **References:** OWASP ASVS v5.0.0, V8.2.4 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTHZ-007 The Authorization Decision Point Is Centralised

- **Requirement:** The application has a single authorization decision point, and
  all access decisions pass through it.
- **Security Objective:** Access decisions are consistent.
- **Risk:** Access decisions that are made in multiple places are made inconsistently.
  One code path checks authorization and another does not.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the authorization decision point.
  2. Confirm that all access decisions pass through it.
  3. Confirm that no code path makes an access decision independently.
  4. Confirm that the decision point is tested.
- **Expected Result:** A single authorization decision point is used.
- **Evidence:** Policy Decision Point (PDP) module/service source code, route-middleware integration
  references, and architecture diagram confirming no scattered bypass checks.
- **Remediation:** Consolidate scattered `if/else` authorization checks across controllers
  and services into a single shared Policy Decision Point (PDP) library or service so
  policy logic is evaluated consistently for web, API, and background entry points.
- **References:** OWASP ASVS v5.0.0, V8.3.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-AUTHZ-008 The Authorization Enforcement Point Is Separate

- **Requirement:** The authorization enforcement point — the component that blocks
  unauthorized access — is separate from the decision point, and cannot be bypassed.
- **Security Objective:** An authorization decision cannot be ignored.
- **Risk:** An enforcement point that is combined with the decision point can be
  bypassed by calling the underlying resource directly. The separation ensures that
  enforcement always happens.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the enforcement point.
  2. Confirm that it is separate from the decision point.
  3. Confirm that it cannot be bypassed.
  4. Test by attempting to access a resource without passing through the
     enforcement point.
- **Expected Result:** Enforcement is separate and cannot be bypassed.
- **Evidence:** The source code and the test result.
- **Remediation:** Place a non-bypassable Policy Enforcement Point (PEP) at the API
  gateway, framework middleware, or data-access layer that queries the PDP on every
  request and blocks execution before handler logic runs on deny or PDP error.
- **References:** NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V8.3.1 — <https://asvs.owasp.org/>

### WEB-AUTHZ-009 Authorization Decisions Are Logged

- **Requirement:** Every authorization decision — allow and deny — is logged with the
  user, the resource, the action, and the outcome.
- **Security Objective:** Authorization activity is auditable.
- **Risk:** An application that does not log authorization decisions cannot
  investigate a data breach or detect an authorization bypass.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that authorization decisions are logged.
  2. Confirm that the log entry includes the user, the resource, the action, and
     the outcome.
  3. Confirm that the log is forwarded to the central store.
  4. Confirm that the log is reviewed.
- **Expected Result:** Authorization decisions are logged and reviewed.
- **Evidence:** The logging configuration and the log entries.
- **Remediation:** Log all allow and deny decisions (especially privileged and denied
  attempts) with timestamp, subject ID, target resource, action, policy rule, decision, and
  correlation ID; forward to the SIEM and alert on repeated authorization denials.
- **References:** NIST SP 800-53 Rev. 5, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V16.3.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-AUTHZ-001 | The Authorization Model Is Defined and Documented | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-002 | Default-Deny Is Enforced | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-003 | Roles Are Defined and Assigned | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-004 | Role Hierarchy Is Enforced | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-005 | Permissions Are Granular | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-006 | Attribute-Based Access Control Is Used Where Appropriate | Recommended | NOT-TESTED | | | | |
| WEB-AUTHZ-007 | The Authorization Decision Point Is Centralised | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-008 | The Authorization Enforcement Point Is Separate | Required | NOT-TESTED | | | | |
| WEB-AUTHZ-009 | Authorization Decisions Are Logged | Required | NOT-TESTED | | | | |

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
