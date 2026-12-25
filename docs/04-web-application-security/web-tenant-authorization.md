# Web Tenant Authorization

## Metadata

- **Checklist ID:** WEB-TENANTAUTHZ
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every multi-tenant web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Tenant-level authorization is the control that prevents one tenant from accessing
another tenant's data or functions. It is the most important authorization control
in a multi-tenant application, and it is the one that is most often implemented
only in the database. This checklist states the requirements.

## 2. Scope

**In scope**

- Tenant context in authorization
- Cross-tenant access prevention
- Tenant-scoped queries
- Privilege escalation prevention
- Role escalation prevention
- Administrative privilege separation
- Least privilege enforcement
- Authorization monitoring

**Out of scope**

- Tenant architecture — see
  Web Multi-Tenant Application Architecture
- Object-level authorization — see
  [Web Object and Function Authorization](web-object-function-authorization.md)

## 3. Applicability

Every control applies to every multi-tenant web application.

## 4. Prerequisites

- **Access required:** the application's authorization configuration and the source
  code.
- **Permissions:** read access to the source code.
- **Preparation:** record the tenancy model and the authorization model.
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

### WEB-TENANTAUTHZ-001 Tenant Context Is Included in Authorization Decisions

- **Requirement:** Every authorization decision includes the tenant context, and
  the decision is made within the tenant's scope.
- **Security Objective:** Authorization is tenant-aware.
- **Risk:** An authorization decision that does not include the tenant context can
  grant access to resources in another tenant.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the authorization decision point.
  2. Confirm that the tenant context is an input to the decision.
  3. Confirm that the decision is scoped to the tenant.
  4. Test by attempting cross-tenant access.
- **Expected Result:** Authorization decisions are tenant-aware.
- **Evidence:** The source code and the test result.
- **Remediation:** Bind the verified `tenant_id` (derived strictly from server-side
  session/JWT claims, never client parameters) into every authorization evaluation,
  rejecting any request missing tenant context before policy checks execute.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-002 Cross-Tenant Access Is Prevented

- **Requirement:** The application prevents cross-tenant access — a user in one
  tenant cannot access data or functions in another tenant.
- **Security Objective:** Tenants are isolated.
- **Risk:** Cross-tenant access is the most serious vulnerability in a
  multi-tenant application. It exposes one customer's data to another.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Create accounts in two tenants.
  2. As user A in tenant 1, attempt to access tenant 2's data.
  3. Confirm that access is denied.
  4. Repeat for read, write, and delete operations.
- **Expected Result:** Cross-tenant access is denied.
- **Evidence:** Cross-tenant integration test suite output and HTTP captures confirming Tenant A
  receives `403`/`404` on reads, writes, and deletes targeting Tenant B resources.
- **Remediation:** Enforce tenant isolation at both the application authorization layer
  and the data store (scoped repositories, PostgreSQL RLS, or separate schemas/keys), and
  run automated cross-tenant negative tests for every resource endpoint.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-003 Queries Are Tenant-Scoped

- **Requirement:** Every database query is scoped to the tenant, and the scoping is
  enforced by the data access layer.
- **Security Objective:** A query cannot return another tenant's data.
- **Risk:** A query that is not tenant-scoped returns data from all tenants. The
  missing filter is the cross-tenant leak.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the data access layer.
  2. Confirm that every query is tenant-scoped.
  3. Confirm that the scoping is enforced by the data access layer.
  4. Test by attempting to access another tenant's data.
- **Expected Result:** Queries are tenant-scoped.
- **Evidence:** The source code and the test result.
- **Remediation:** Refactor raw data-access calls to go through tenant-aware repository
  helpers or ORM global query scopes (plus database Row-Level Security) so every query,
  cache key, and bulk job automatically enforces `tenant_id`.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-004 Privilege Escalation Is Prevented

- **Requirement:** The application prevents privilege escalation — a user cannot
  gain higher privileges through parameter tampering, forced browsing, or logic
  flaws.
- **Security Objective:** A user's privileges cannot be increased by the user.
- **Risk:** Privilege escalation allows a regular user to become an administrator.
  The escalation is usually a logic flaw.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to escalate privileges through parameter tampering.
  2. Attempt to escalate through forced browsing.
  3. Confirm that all attempts are rejected.
  4. Confirm that the denial is enforced server-side.
- **Expected Result:** Privilege escalation is prevented.
- **Evidence:** Negative test results covering parameter tampering, forced browsing, and privileged
  API routes confirming zero unauthorized privilege elevation.
- **Remediation:** Enforce server-side RBAC/ABAC checks on every privileged and
  cross-tenant endpoint, remove client-trusted privilege/tenant parameters, run automated
  escalation regression tests, and audit all admin/impersonation paths.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-005 Role Escalation Is Prevented

- **Requirement:** The application prevents role escalation — a user cannot assign
  themselves a higher role.
- **Security Objective:** A user's role cannot be changed by the user.
- **Risk:** An application that allows a user to set their own role allows any
  user to become an administrator.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to change the role through parameter tampering.
  2. Attempt to change the role through the API.
  3. Confirm that all attempts are rejected.
- **Expected Result:** Role escalation is prevented.
- **Evidence:** API test output confirming self-assignment of `role`/`is_admin`/`permissions` fields
  is rejected or ignored, plus server-side role-update handler code.
- **Remediation:** Strip `role`, `permissions`, and `is_admin` from user-editable DTOs,
  perform role assignments solely through authorized admin endpoints with server-side
  allowlists and hierarchy checks, and log every role change to the audit trail.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-006 Administrative Privilege Is Separated

- **Requirement:** Administrative privileges are separated from regular user
  privileges, and an administrator uses a separate account for administrative
  actions.
- **Security Objective:** Administrative actions are attributable and isolated.
- **Risk:** An administrator who uses the same account for daily work and
  administration cannot distinguish between the two. A compromised daily account
  compromises administration.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that administrative accounts are separate from regular accounts.
  2. Confirm that administrative actions require an administrative account.
  3. Confirm that the separation is enforced server-side.
- **Expected Result:** Administrative privilege is separated.
- **Evidence:** The account configuration and the source code.
- **Remediation:** Provision dedicated, phishing-resistant MFA-protected administrator
  accounts separate from standard user accounts, enforce just-in-time elevation where
  supported, and disallow routine browsing/email on privileged identities.
- **References:** OWASP ASVS v5.0.0, V8.4.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-007 Least Privilege Is Enforced

- **Requirement:** Every user and service account has the minimum permissions
  required for its function, and permissions are reviewed regularly.
- **Security Objective:** No account has more access than it needs.
- **Risk:** An account with more permissions than it needs is an account that can do
  more damage when compromised.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the permissions of each role and account.
  2. Confirm that each has the minimum required.
  3. Confirm that permissions are reviewed regularly.
  4. Confirm that the review is recorded.
- **Expected Result:** Least privilege is enforced.
- **Evidence:** The permission review records.
- **Remediation:** Audit user roles and service-account IAM policies against actual
  required actions, revoke unused/wildcard permissions, bind service accounts to narrow
  tenant/resource scopes, and schedule periodic access reviews.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTAUTHZ-008 Authorization Is Monitored

- **Requirement:** Authorization activity is monitored for anomalies — repeated
  denials, access to unusual resources, and privilege changes — and alerts are
  raised.
- **Security Objective:** Authorization attacks are detected.
- **Risk:** Authorization that is not monitored is authorization that is attacked
  without detection.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that authorization monitoring exists.
  2. Confirm that alerts are raised for anomalies.
  3. Confirm that the alerts reach a named destination.
  4. Review the alert records.
- **Expected Result:** Authorization is monitored with alerts.
- **Evidence:** The monitoring configuration and the alert records.
- **Remediation:** Forward tenant authorization denials, role changes, cross-tenant
  access attempts, and impersonation events to the SIEM with correlation IDs, alerting on
  repeated denials, privilege spikes, or anomalous tenant-switching patterns.
- **References:** OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-TENANTAUTHZ-001 | Tenant Context Is Included in Authorization Decisions | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-002 | Cross-Tenant Access Is Prevented | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-003 | Queries Are Tenant-Scoped | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-004 | Privilege Escalation Is Prevented | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-005 | Role Escalation Is Prevented | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-006 | Administrative Privilege Is Separated | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-007 | Least Privilege Is Enforced | Required | NOT-TESTED | | | | |
| WEB-TENANTAUTHZ-008 | Authorization Is Monitored | Recommended | NOT-TESTED | | | | |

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
