# Broken Function Level Authorization (BFLA)

## Metadata

- **Checklist ID:** API-BFLA
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API and web service in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Broken Function Level Authorization (BFLA), ranked as OWASP API5:2023, occurs when an API fails
to enforce appropriate vertical authorization checks, allowing a user with standard privileges
to execute administrative, sensitive, or privileged operations. Modern APIs frequently expose
complex functional hierarchies through structured endpoints, microservice routes, and administrative
controllers. Because clients interact directly via HTTP requests rather than restricted UI forms,
attackers can easily guess or discover administrative routes (e.g., changing `/api/users/me` to
`/api/admin/users`) and execute privileged actions. This checklist specifies requirements for
administrative route segregation, verb-level access matrices, parameter privilege defense, and
automated vertical privilege testing.

## 2. Scope

**In scope**

- Administrative endpoint segregation and access control
- HTTP method matrix authorization enforcement
- Parameter-based privilege escalation defenses
- Multi-step workflow state and execution authorization
- Administrative interface network segregation
- Automated vertical privilege escalation testing in CI/CD
- Security telemetry and alerting on privilege elevation attempts

**Out of scope**

- Object-level ownership and tenant authorization — covered in [BOLA](broken-object-level-authorization.md)
- Generic RBAC/ABAC policy engine design — covered in [API Authorization](api-authorization.md)
- Basic user authentication mechanisms — covered in [API Authentication](api-authentication.md)
- Reverse proxy edge routing — covered in [API Gateway Security](api-gateway-security.md)

## 3. Applicability

This checklist applies to all API services that implement multi-tiered user roles, administrative
functions, system maintenance interfaces, or sensitive business state transitions.

## 4. Prerequisites

- **Access required:** Access control matrices, administrative route catalogs, controller code,
  and non-production testing accounts provisioned with standard and administrative roles.
- **Permissions:** Read access to source code and ability to issue API requests from test accounts.
- **Preparation:** Compile a complete matrix mapping all API endpoints and HTTP methods to their
  minimum required user roles and permissions.
- **Authorisation:** Testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Passive code and routing inspections carry zero operational risk.
- Active vertical privilege testing (sending administrative calls from non-admin accounts) is non-disruptive
  when executed in test environments.

## 5. Security Checklist

### API-BFLA-001 Administrative Endpoint Segregation and Access Restrictions

- **Requirement:** Administrative, maintenance, and privileged API endpoints (e.g., routes under `/api/admin/*`,
  `/api/internal/*`, or endpoints tagged with administrative metadata) MUST be strictly segregated and require
  explicit administrative role authorization. Standard user credentials attempting to invoke administrative
  endpoints MUST be rejected immediately with HTTP status code `403 Forbidden`.
- **Security Objective:** Prevent vertical privilege escalation by ensuring that administrative operations cannot
  be executed by non-administrative users.
- **Risk:** Without strict functional authorization, standard users can invoke administrative endpoints to delete
  accounts, alter system settings, export database dumps, or promote their own accounts to superuser status.
- **Applicability:** All administrative, management, and operational API endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify all administrative and internal endpoints across the API route inventory.
  2. Authenticate as a standard, non-privileged user and obtain a valid access token.
  3. Send requests targeting each administrative endpoint using the standard user token.
  4. Verify that the server rejects every request with HTTP `403 Forbidden` and executes zero backend operations.
- **Expected Result:** Standard users are denied access to all administrative endpoints with HTTP 403.
- **Evidence:** Automated test logs demonstrating 403 responses across all administrative routes for non-admin accounts.
- **Remediation:** Apply administrative role guard decorators (e.g., `@Roles('ADMIN')` or `@RequirePermission('admin:write')`)
  to all administrative controllers and ensure the gateway blocks unprivileged access.
- **References:** OWASP API Security Top 10:2023, API5:2023 — <https://api-security.owasp.org/>;
  OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BFLA-002 HTTP Method Matrix and Verb-Level Privilege Alignment

- **Requirement:** Authorization policies MUST evaluate the specific HTTP method in conjunction with the URI path.
  Read-only methods (`GET`, `HEAD`) MUST NOT share the same authorization rules as destructive or modification
  methods (`POST`, `PUT`, `PATCH`, `DELETE`) on the same resource path. Regular users permitted to view resources
  MUST NOT be permitted to modify or delete those resources unless explicitly authorized.
- **Security Objective:** Prevent attackers from escalating privileges by manipulating the HTTP verb on routes
  where authorization was only implemented or tested on read operations.
- **Risk:** Developers frequently place authorization checks on a general route path or assume that if a user can
  view a list of resources (`GET /api/users`), the framework handles write restrictions, leaving `DELETE /api/users/{id}`
  unprotected against non-admin users.
- **Applicability:** All REST API resources supporting multiple HTTP methods.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify resources supporting both read and write operations (e.g., `/api/roles`, `/api/catalogs`).
  2. Authenticate as a user who holds only read permissions for the resource.
  3. Send `POST`, `PUT`, `PATCH`, and `DELETE` requests to the resource.
  4. Verify that all write requests are rejected with HTTP `403 Forbidden`.
  5. Confirm that read operations (`GET`) continue to succeed for the authorized reader.
- **Expected Result:** Write and delete operations on shared resource paths reject callers lacking explicit write privileges.
- **Evidence:** Automated integration test logs executing verb-matrix checks across all shared resource endpoints.
- **Remediation:** Configure framework route guards to bind permissions explicitly to individual HTTP methods rather
  than attaching broad permissions at the controller class level.
- **References:** OWASP API Security Top 10:2023, API5:2023 — <https://api-security.owasp.org/>;
  OWASP ASVS v5.0.0, V4.1.4 and V8.3.2 — <https://asvs.owasp.org/>

### API-BFLA-003 Functional Parameter Manipulation and Privilege Escalation Defense

- **Requirement:** API endpoints that accept user creation, user update, or profile modification requests MUST NOT
  permit non-administrative callers to modify functional privilege fields (such as `role`, `is_admin`, `permissions`,
  `account_type`, or `credit_limit`). Modifying functional privilege fields MUST be restricted to dedicated administrative
  endpoints requiring elevated privileges.
- **Security Objective:** Prevent privilege escalation through parameter manipulation or mass assignment of privilege
  attributes during standard profile updates.
- **Risk:** An attacker updating their profile via `PATCH /api/users/me` can inject `{"role": "admin", "is_superuser": true}`
  into the request body, escalating themselves to administrator if the controller binds request bodies directly to user models.
- **Applicability:** All API endpoints performing create or update operations on user, account, or tenancy records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify user update endpoints (e.g., `PATCH /api/users/me` or `PUT /api/profiles/{id}`).
  2. Authenticate as a standard user and submit an update payload containing injected privilege fields: `{"role": "admin"}`.
  3. Verify that the server either rejects the request with HTTP `400 Bad Request` / `403 Forbidden` or completely ignores
     the privilege field without updating the database.
  4. Refresh the user's profile and confirm that their role remains unchanged.
- **Expected Result:** Standard users cannot modify privilege attributes through profile update endpoints.
- **Evidence:** Automated test logs attempting privilege escalation via request payloads and database state checks.
- **Remediation:** Use Data Transfer Objects (DTOs) with strict allowlists for profile updates, completely omitting
  privilege fields from regular user DTO schemas.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BFLA-004 Multi-Step Workflow State and Execution Authorization

- **Requirement:** For multi-step business processes (such as payment processing, account approval, order checkout,
  or password reset), the API MUST enforce functional authorization and prerequisite state checks at every step of
  the workflow. The server MUST verify that previous mandatory steps have been completed and approved before executing
  subsequent steps. Endpoints MUST NOT permit callers to invoke intermediate or finalization endpoints directly out of order.
- **Security Objective:** Prevent workflow bypass attacks where an attacker skips approval, validation, or payment steps
  to execute high-privilege final actions directly.
- **Risk:** If an API implements a multi-step checkout (`/checkout/step1_cart`, `/checkout/step2_pay`, `/checkout/step3_complete`),
  an attacker who calls `/checkout/step3_complete` directly without executing payment can obtain goods or privileges for free.
- **Applicability:** All APIs managing multi-step transactions, approvals, or lifecycle processes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify a multi-step business workflow in the API documentation.
  2. Authenticate as a standard user and attempt to call the finalization endpoint directly, skipping prerequisite steps.
  3. Verify that the server rejects the call with HTTP `400 Bad Request`, `403 Forbidden`, or `409 Conflict`.
  4. Complete step 1, skip step 2, and attempt step 3; verify rejection until all prerequisites are validated on the server.
- **Expected Result:** Out-of-order workflow execution is rejected; prerequisites are verified on the server.
- **Evidence:** Automated test execution reports attempting out-of-order workflow calls.
- **Remediation:** Implement server-side state machines tracking workflow tokens and progress, verifying prerequisite
  completion before executing subsequent workflow actions.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BFLA-005 Administrative Interface Network Segregation

- **Requirement:** Administrative and system management API endpoints SHOULD be restricted to internal corporate
  networks, dedicated management subnets, or secure administrative VPNs. Administrative routes SHOULD NOT be exposed
  directly on the same public API gateway ingress listeners used for consumer or public mobile traffic.
- **Security Objective:** Reduce the attack surface for administrative interfaces through defense-in-depth network boundary isolation.
- **Risk:** Publicly exposing administrative API endpoints increases exposure to credential stuffing, zero-day vulnerabilities,
  and targeted attacks from the internet.
- **Applicability:** All administrative, tenant management, and system infrastructure APIs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review API gateway ingress route mappings for administrative endpoints (`/admin/*`, `/management/*`).
  2. Attempt to resolve and query administrative endpoints from an external, untrusted internet connection.
  3. Verify that the public gateway returns HTTP `404 Not Found` or terminates connection, and that administrative
     endpoints are accessible only through the designated internal management gateway or VPN.
- **Expected Result:** Administrative APIs are inaccessible from public ingress listeners and isolated to management networks.
- **Evidence:** Gateway routing rules, network architecture manifests, and external access probe results.
- **Remediation:** Move administrative routes to an internal-only gateway listener bound to private subnets and corporate VPNs.
- **References:** NIST SP 800-53 Rev. 5, SC-7 and AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### API-BFLA-006 Automated Vertical Privilege Escalation Testing in CI/CD

- **Requirement:** Automated test suites integrated into continuous integration (CI/CD) pipelines MUST include negative
  test cases for vertical privilege escalation. Every administrative and privileged endpoint MUST have automated tests
  asserting that non-administrative user tokens are denied access with HTTP `403 Forbidden`.
- **Security Objective:** Ensure that newly committed code, refactored endpoints, or new routes cannot accidentally omit
  administrative authorization decorators.
- **Risk:** Without automated CI/CD vertical authorization tests, developer omissions or merge conflicts can silently expose
  administrative endpoints to regular users without detection until exploited.
- **Applicability:** All continuous integration test pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the source repository CI/CD pipeline configuration and integration test files.
  2. Confirm the presence of test suites running role-matrix tests across all administrative endpoints.
  3. Execute the automated test suite and verify that all vertical privilege tests pass.
  4. Confirm that CI build configurations treat any failure in vertical authorization tests as a build-breaking failure.
- **Expected Result:** Automated CI/CD pipelines enforce negative vertical privilege testing across all administrative endpoints.
- **Evidence:** CI test configuration files and test execution logs confirming vertical authorization coverage.
- **Remediation:** Add automated vertical privilege test cases into standard integration test suites and enforce 100% pass rates.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  CA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BFLA-007 Privilege Elevation and Functional Anomaly Telemetry

- **Requirement:** Any attempt by a non-administrative user or client identity to invoke an administrative or privileged
  endpoint MUST be logged as a high-severity security event. The log record MUST capture: timestamp, authenticated user ID,
  source IP address, HTTP method, target administrative route, and request headers. Sustained or burst unauthorized
  attempts MUST trigger real-time alerts in the Security Information and Event Management (SIEM) system.
- **Security Objective:** Provide immediate detection of reconnaissance, privilege escalation scanning, and compromised accounts.
- **Risk:** Attackers attempting vertical escalation typically probe multiple administrative endpoints. Failing to log
  and alert on these attempts leaves security teams blind to active attacks.
- **Applicability:** All API gateways, authorization filters, and application audit systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an unauthorized request targeting an administrative endpoint using a regular user token.
  2. Inspect the central security logging system (SIEM) for the generated audit record.
  3. Verify that the event is tagged with an elevated severity level (e.g., `WARN` or `SECURITY_ALERT`).
  4. Send multiple unauthorized administrative requests in rapid succession; verify that a real-time SIEM alert triggers.
- **Expected Result:** Vertical privilege access attempts generate high-severity audit logs and trigger real-time alerts.
- **Evidence:** Sample SIEM log records and alert notification rule configurations.
- **Remediation:** Configure authorization middleware to emit a dedicated security alert event whenever an authenticated
  user without admin roles requests an administrative route.
- **References:** NIST SP 800-53 Rev. 5, AU-2 and SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-BFLA-001 | Administrative Endpoint Segregation and Access Restrictions | Required | NOT-TESTED | | | | |
| API-BFLA-002 | HTTP Method Matrix and Verb-Level Privilege Alignment | Required | NOT-TESTED | | | | |
| API-BFLA-003 | Functional Parameter Manipulation and Privilege Escalation Defense | Required | NOT-TESTED | | | | |
| API-BFLA-004 | Multi-Step Workflow State and Execution Authorization | Required | NOT-TESTED | | | | |
| API-BFLA-005 | Administrative Interface Network Segregation | Recommended | NOT-TESTED | | | | |
| API-BFLA-006 | Automated Vertical Privilege Escalation Testing in CI/CD | Required | NOT-TESTED | | | | |
| API-BFLA-007 | Privilege Elevation and Functional Anomaly Telemetry | Required | NOT-TESTED | | | | |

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
- NIST SP 800-207, _Zero Trust Architecture_ (August 2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
