# API Authorization

## Metadata

- **Checklist ID:** API-AUTHZ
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

Authorization determines whether an authenticated consumer has permission to perform a requested
operation. While authentication establishes identity, authorization enforces access policies
across system resources. Modern APIs present unique authorization challenges because requests
arrive directly from programmatic clients rather than controlled user interfaces, requiring
every endpoint to evaluate role, scope, and attribute permissions independently. This checklist
specifies requirements for fail-closed authorization, RBAC/ABAC models, token scope verification,
and method override defenses.

## 2. Scope

**In scope**

- Fail-closed default access control policies
- Role-Based (RBAC) and Attribute-Based (ABAC) access control models
- Centralized, declarative policy enforcement architectures
- Token scope and permission claim verification
- Immediate enforcement of authorization state changes
- Contextual and environmental access policies
- Defense against HTTP method override authorization bypasses
- Authorization failure auditing and security telemetry

**Out of scope**

- Object-level ownership and tenant authorization — covered in [BOLA](broken-object-level-authorization.md)
- Administrative function restrictions — covered in [BFLA](broken-function-level-authorization.md)
- OAuth 2.0 authorization server grant flows — covered in OAuth 2.0 Security
- Client identity verification — covered in [API Authentication](api-authentication.md)

## 3. Applicability

This checklist applies to all API endpoints, controllers, and microservice handlers across
internal, partner, and public-facing environments.

## 4. Prerequisites

- **Access required:** Access control policy definitions, authorization middleware code, API route
  declarations, and non-production testing accounts with varying privilege levels.
- **Permissions:** Read access to authorization source code and access to multi-role test users.
- **Preparation:** Document the role hierarchy, permission matrices, and token scopes required per route.
- **Authorisation:** Active testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Passive policy inspections carry zero operational risk.
- Active authorization testing (submitting requests across different privilege tiers) is non-disruptive
  when conducted in test environments.

## 5. Security Checklist

### API-AUTHZ-001 Fail-Closed Default Authorization Policy

- **Requirement:** API authorization logic MUST adhere to a fail-closed default policy. Every API route
  MUST require explicit permission evaluation before executing business logic. Any authorization failure,
  missing role mapping, unhandled exception, or route configuration ambiguity MUST result in access denial
  with HTTP status code `403 Forbidden`.
- **Security Objective:** Ensure that unmapped, newly created, or erroneously configured endpoints default
  to being inaccessible rather than permissive.
- **Risk:** In a fail-open system, unexpected runtime exceptions or missing authorization annotations allow
  callers to access protected resources without passing permission checks.
- **Applicability:** All API routing engines and controllers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect authorization middleware to verify that default route behavior denies access.
  2. Send requests with an authenticated user who possesses no assigned roles or permissions to protected routes.
  3. Verify that the server consistently rejects requests with HTTP `403 Forbidden`.
  4. Trigger a simulated database error in the permission lookup service; verify that the system fails closed
     with an error and does not grant access.
- **Expected Result:** Requests lacking explicit permission grants receive HTTP 403; errors fail closed.
- **Evidence:** Authorization middleware code and automated test output confirming default denial.
- **Remediation:** Configure global route guards that deny access unless an explicit permission or role
  annotation is evaluated and satisfied.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTHZ-002 Explicit Role-Based and Attribute-Based Access Control

- **Requirement:** The API MUST enforce explicit Role-Based Access Control (RBAC) or Attribute-Based Access
  Control (ABAC) policies. Authorization checks MUST be derived from the verified identity and attributes of
  the authenticated caller. Endpoints MUST NOT infer permissions from client-provided request parameters
  (e.g., `role=admin` in body or headers).
- **Security Objective:** Ensure that permissions are bound securely to the authenticated subject and cannot
  be influenced or manipulated by client inputs.
- **Risk:** Inferring roles or permissions from untrusted request headers or query parameters allows attackers
  to escalate their privileges simply by modifying outgoing HTTP request payloads.
- **Applicability:** All authenticated API endpoints.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review controller source code to ensure user roles and attributes are retrieved exclusively from the
     cryptographically verified authentication context.
  2. Send a request from a low-privilege account attempting to inject role headers (e.g., `X-Role: Admin`).
  3. Verify that the server ignores client-supplied role parameters and denies access based on the verified context.
- **Expected Result:** Permissions are strictly derived from verified session or token context; client parameters are ignored.
- **Evidence:** Source code excerpts demonstrating extraction of roles from verified context and test logs.
- **Remediation:** Remove any logic that reads user roles or permissions from request headers, query strings, or body fields.
- **References:** NIST SP 800-53 Rev. 5, AC-2 and AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>

### API-AUTHZ-003 Centralized and Declarative Policy Enforcement

- **Requirement:** Authorization rules MUST be enforced declaratively using centralized middleware, framework
  guards (e.g., `@PreAuthorize`, `@RolesAllowed`), or dedicated policy engines (e.g., Open Policy Agent) rather
  than dispersed imperative `if/else` checks within individual business logic handlers.
- **Security Objective:** Provide auditable, consistent, and maintainable access control policies across all endpoints.
- **Risk:** Dispersed imperative authorization checks are prone to omissions during code maintenance, leading to
  intermittent authorization bypasses across legacy or refactored routes.
- **Applicability:** All application service codebases.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the codebase architecture to verify that authorization is handled centrally via decorators, interceptors, or policy engines.
  2. Confirm that business logic controllers do not implement custom, manual permission branching.
  3. Audit policy files or annotations against the formal access control matrix.
- **Expected Result:** Authorization is declared centrally and applied consistently across all route definitions.
- **Evidence:** Architectural guidelines and source code samples showing declarative policy annotations.
- **Remediation:** Refactor inline permission checks into reusable framework decorators or centralized policy middleware.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTHZ-004 Token Scope and Permission Claim Validation

- **Requirement:** When access tokens (OAuth 2.0 or JWT) are used, API endpoints MUST verify that the token
  contains the specific scopes or permission claims required for the requested operation. Read-only endpoints
  MUST require read scopes (e.g., `read:reports`), and modification endpoints MUST require write scopes (e.g.,
  `write:reports`). Tokens lacking the required scope MUST be rejected with HTTP `403 Forbidden`.
- **Security Objective:** Limit client privileges to the minimum necessary permissions granted by the resource owner.
- **Risk:** If APIs validate token signatures but fail to inspect scopes, a third-party application granted read-only
  access can execute destructive write operations.
- **Applicability:** All APIs utilizing OAuth 2.0 or scoped token credentials.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Generate a valid access token possessing read-only scopes (e.g., `scope: "read:data"`).
  2. Send a `POST` or `DELETE` request to a modification endpoint using the read-only token.
  3. Verify that the API rejects the operation with HTTP `403 Forbidden`.
  4. Submit a token containing the required write scope and verify that the request is permitted.
- **Expected Result:** Operations requiring write permissions reject tokens lacking the corresponding write scope.
- **Evidence:** Automated integration test logs validating scope enforcement across diverse operations.
- **Remediation:** Add scope validation middleware to route definitions ensuring required scopes are checked against the `scope` claim.
- **References:** OWASP ASVS v5.0.0, V10.3.2 — <https://asvs.owasp.org/>;
  IETF RFC 6749, Section 3.3 — <https://www.rfc-editor.org/info/rfc6749>

### API-AUTHZ-005 Immediate Enforcement of Authorization State Changes

- **Requirement:** When an API user's permissions, roles, or group memberships are modified, or when an account
  is suspended, the API authorization layer MUST reflect the change within a strictly bounded time window (not
  exceeding 300 seconds for cached policies, or immediately for revoked accounts). Cached authorization decisions
  MUST be invalidated upon privilege modifications.
- **Security Objective:** Prevent de-provisioned or downgraded users from continuing to execute privileged operations
  using cached authorization tokens.
- **Risk:** Long cache durations for authorization decisions allow terminated employees or downgraded service accounts
  to retain unauthorized access hours after administrative revocation.
- **Applicability:** All systems maintaining cached authorization sessions or permission caches.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Authenticate as a user and verify that an administrative operation succeeds.
  2. Demote the user's role or suspend the user account via administrative interface.
  3. Immediately repeat the privileged API operation with the original session or token.
  4. Verify that within 300 seconds (or immediately), the server rejects the request with HTTP `403 Forbidden`.
- **Expected Result:** Privilege reductions and account suspensions take effect across API endpoints within bounded thresholds.
- **Evidence:** Cache invalidation configuration and automated test results demonstrating rapid permission revocation.
- **Remediation:** Implement event-driven cache invalidation (e.g., Redis pub/sub) to purge cached user permissions
  upon administrative updates.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTHZ-006 Contextual and Environmental Authorization Checks

- **Requirement:** High-risk API operations (such as bulk data exports, system reconfiguration, or cryptographic key
  management) SHOULD evaluate contextual and environmental attributes — including source IP network location,
  client device compliance posture, time of day, and anomaly indicators — before granting authorization.
- **Security Objective:** Provide adaptive, context-aware access control aligning with Zero Trust principles.
- **Risk:** Relying solely on static credentials allows stolen credentials to be used from unauthorized foreign networks
  or untrusted devices without triggering access control defenses.
- **Applicability:** APIs handling high-impact financial, administrative, or compliance-restricted functions.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review policy definitions for high-risk operations to identify contextual constraints (e.g., corporate IP allowlists).
  2. Attempt to execute the high-risk operation with valid credentials but from a non-allowlisted IP network.
  3. Verify that the API rejects the request with HTTP `403 Forbidden` and logs a contextual policy violation.
- **Expected Result:** High-risk endpoints deny access when contextual constraints are not satisfied.
- **Evidence:** Policy rule configurations and contextual access rejection test logs.
- **Remediation:** Integrate contextual attribute evaluation into the API gateway or application authorization policy engine.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTHZ-007 Method Override Authorization Bypass Prevention

- **Requirement:** API authorization filters MUST evaluate the effective HTTP method that the backend will actually execute.
  If an API framework supports HTTP method override mechanisms (such as `X-HTTP-Method-Override`, `X-Method-Override`,
  or `_method` parameters), the authorization filter MUST resolve and authorize the override method rather than the
  outer HTTP method. If method overriding is not required by clients, it MUST be disabled server-wide.
- **Security Objective:** Prevent attackers from bypassing method-specific authorization rules (e.g., rules restricting `DELETE`
  or `PUT`) by wrapping the request inside a permitted `GET` or `POST` request with an override header.
- **Risk:** If a reverse proxy or gateway authorizes an incoming `POST` request because it only restricts `DELETE`, but the
  backend executes a `DELETE` due to an override header, perimeter authorization is completely bypassed.
- **Applicability:** All REST API services and gateways.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify an endpoint where `DELETE` is restricted to administrators but `POST` is accessible to regular users.
  2. Send a `POST` request with `X-HTTP-Method-Override: DELETE` as a regular user.
  3. Verify that the server either rejects the request due to disabled method overriding or applies `DELETE` authorization rules,
     returning HTTP `403 Forbidden`.
  4. Confirm that regular users cannot trigger unauthorized deletions via method override headers.
- **Expected Result:** Method overrides are either disabled or evaluated prior to authorization policy execution.
- **Evidence:** Test execution logs attempting method override bypasses and gateway configuration files.
- **Remediation:** Disable HTTP method override features in web frameworks unless strictly necessary, or ensure authorization
  filters execute after method resolution.
- **References:** OWASP ASVS v5.0.0, V4.1.4 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API5:2023 — <https://api-security.owasp.org/>

### API-AUTHZ-008 Authorization Event Auditing and Alerting

- **Requirement:** All authorization rejections (HTTP `403 Forbidden` events) MUST be recorded in structured audit logs.
  Log entries MUST capture: timestamp, authenticated user/client ID, requested URI path, HTTP method, client IP address,
  and the specific missing permission or failed policy rule. Sustained or burst spikes in authorization rejections MUST
  trigger real-time security alerts.
- **Security Objective:** Provide forensic visibility into privilege escalation attempts and detect ongoing compromise.
- **Risk:** Without audit logging of authorization denials, brute-force access attempts and lateral movement within the API
  remain undetected by security operations teams.
- **Applicability:** All API authorization middleware and gateway components.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute a series of unauthorized requests to trigger HTTP 403 responses.
  2. Inspect the central logging aggregation system (SIEM) for the generated audit records.
  3. Verify that all required contextual fields (user ID, endpoint, method, failed rule) are accurately recorded.
  4. Verify that threshold alerts fire in response to bursts of authorization rejections.
- **Expected Result:** Authorization failures generate complete audit records and trigger alerting on anomalous volume.
- **Evidence:** SIEM log query results and alert notification configurations.
- **Remediation:** Configure authorization middleware to emit structured security events upon every access rejection.
- **References:** NIST SP 800-53 Rev. 5, AU-2 and AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-AUTHZ-001 | Fail-Closed Default Authorization Policy | Required | NOT-TESTED | | | | |
| API-AUTHZ-002 | Explicit Role-Based and Attribute-Based Access Control | Required | NOT-TESTED | | | | |
| API-AUTHZ-003 | Centralized and Declarative Policy Enforcement | Required | NOT-TESTED | | | | |
| API-AUTHZ-004 | Token Scope and Permission Claim Validation | Required | NOT-TESTED | | | | |
| API-AUTHZ-005 | Immediate Enforcement of Authorization State Changes | Required | NOT-TESTED | | | | |
| API-AUTHZ-006 | Contextual and Environmental Authorization Checks | Recommended | NOT-TESTED | | | | |
| API-AUTHZ-007 | Method Override Authorization Bypass Prevention | Required | NOT-TESTED | | | | |
| API-AUTHZ-008 | Authorization Event Auditing and Alerting | Required | NOT-TESTED | | | | |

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

- IETF RFC 6749, _The OAuth 2.0 Authorization Framework_ (October 2012) —
  <https://www.rfc-editor.org/info/rfc6749> — IETF Trust Legal Provisions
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
