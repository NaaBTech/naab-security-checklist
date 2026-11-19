# Tenant Isolation

## Metadata

- **Checklist ID:** WEB-TENANTISO
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-18
- **Last Reviewed:** 2026-11-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A multi-tenant application that serves more than one tenant from a single running
instance is one defect away from a cross-tenant data exposure. Tenant isolation is
not a single control: it is a property that must hold at every layer at which
tenant data is resolved, validated, authorised, stored, cached and observed. A
tenant context that is resolved from a client-supplied value and never validated,
a query that omits the tenant predicate, a cache key that does not include the
tenant, or a session that survives a tenant switch, each breaks isolation on its
own.

This checklist states the verifiable requirements for tenant isolation across the
application: how the tenant is resolved and validated, how cross-tenant access is
prevented, how authorisation is made tenant-aware, how data is isolated at the
database level, how sessions and caches are isolated per tenant, and how
isolation is tested and monitored. Each control is independently testable against
a running application.

## 2. Scope

**In scope**

- Resolution of the tenant context from the request
- Validation of the tenant context against the authenticated consumer
- Prevention of cross-tenant access to objects and functions
- Tenant-aware authorisation decisions
- Database-level isolation of tenant data
- Isolation of sessions between tenants
- Isolation of caches between tenants
- Testing of tenant isolation
- Monitoring and alerting for tenant isolation violations

**Out of scope**

- Object-level and function-level authorisation within a single tenant — see
  [Object-Level and Function-Level Authorization](web-object-function-authorization.md)
- Authentication of the consumer — see Web Authentication Security (WEB-AUTH)
- Session token handling and lifecycle — see Web Session Management (WEB-SESS)
- Database engine hardening — see
  [06 · Database Security](../06-database-security/index.md)

## 3. Applicability

Every control applies to every multi-tenant web application in scope, including
applications that share a database, a cache, a session store or a process between
tenants. A single-tenant application records these controls as `N/A` with a
written justification. A control that cannot be satisfied for a specific
endpoint is recorded as `N/A` with a written justification.

## 4. Prerequisites

- **Access required:** at least two tenant accounts with distinct data, an
  authenticated test account in each tenant, and the ability to intercept and
  modify HTTP requests; and access to the application's database, cache and
  session store for verification where the procedure requires it.
- **Permissions:** written authorisation from the system owner before any active
  testing, including cross-tenant probing.
- **Preparation:** a test data set in which each tenant owns distinct objects, so
  that cross-tenant access can be verified without contaminating production data.
- **Authorisation:** all verification procedures that send modified requests or
  query tenant data stores are active checks and require written authorisation and
  a defined scope. Passive checks read configuration and documentation only.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-TENANTISO-001 .. WEB-TENANTISO-009 | Active tenant-isolation probing against a test instance, plus passive configuration and log review | No disruption to production if run against a non-production instance; database and cache inspection requires read access only and must not be run against production without authorisation |

No control in this checklist modifies application configuration or data. All
probing is performed against a non-production instance with synthetic data unless
a production authorisation is on file.

## 5. Security Checklist

### WEB-TENANTISO-001 Tenant Context Resolution

- **Requirement:** The tenant context for every request is resolved on the server
  from a trusted source — the authenticated session, a verified token claim, or a
  server-side mapping — and never from a client-supplied identifier that the
  consumer can set or alter, and the resolved tenant is recorded for the request.
- **Security Objective:** The tenant that owns the request is determined by the
  server, not by the consumer.
- **Risk:** When the tenant is resolved from a client-supplied value — a header
  such as `X-Tenant-ID`, a query parameter, or a path segment that is not
  verified — a consumer can name another tenant and operate inside it. This is
  the most direct form of cross-tenant access, and it is invisible to
  functional testing because the application behaves correctly for the tenant it
  was told to use.
- **Applicability:** Applies to every request in a multi-tenant application,
  including browser navigation, XHR/fetch, WebSocket messages and server-rendered
  forms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify how the application resolves the tenant: inspect the request path,
     headers, query parameters, cookies and the authenticated session or token.
  2. Issue a request as consumer A of tenant T_A, and alter the client-supplied
     tenant identifier (header, query parameter or path segment) to name tenant
     T_B.
  3. Confirm that the application either ignores the altered value and continues
     to serve T_A's data, or rejects the request, and never returns T_B's data.
  4. Confirm that the resolved tenant is recorded in the application log or
     tracing context for the request.
  5. Repeat with a tenant identifier that does not exist, and confirm the
     response does not distinguish "unknown tenant" from "not authorised".
- **Expected Result:** No client-supplied tenant identifier changes the tenant
  the request is served under, and the resolved tenant is recorded.
- **Evidence:** The captured request and response for each altered-identifier
  attempt, and the log or trace excerpt showing the resolved tenant.
- **Remediation:** Resolve the tenant from the authenticated session or a
  verified token claim, and ignore or reject any client-supplied tenant
  identifier. Record the resolved tenant in the request context and propagate it
  to every downstream call. Never accept a tenant identifier from the request
  body, query string or an unverified header.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V8.3.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-002 Tenant Context Validation

- **Requirement:** The resolved tenant context is validated on the server against
  the authenticated consumer's membership in that tenant before any data is read
  or written, and a consumer who is not a member of the resolved tenant is
  denied with a uniform authorisation failure.
- **Security Objective:** A consumer can act only within a tenant they belong to.
- **Risk:** Resolving the tenant correctly is not sufficient if the consumer's
  membership is not checked. A consumer with an account in tenant T_A who can
  name tenant T_B and have the request processed against T_B's data has crossed
  the tenant boundary, even when the tenant was resolved from a trusted source,
  because the membership link was never verified.
- **Applicability:** Applies to every request in a multi-tenant application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as consumer A, a member of tenant T_A only.
  2. Resolve the tenant context for a request to T_B (by whatever trusted
     mechanism the application uses) and issue the request.
  3. Confirm that the application denies the request with an authorisation
     failure (HTTP 403 or 404) and returns no data belonging to T_B.
  4. Confirm that the denial is returned before any read or write occurs, by
     checking the application log or data state.
  5. Confirm that the failure response is uniform and does not leak whether T_B
     exists.
- **Expected Result:** A consumer who is not a member of the resolved tenant is
  denied before any data is accessed.
- **Evidence:** The captured request and response, and the log or data-state
  excerpt showing no access.
- **Remediation:** Validate the consumer's membership in the resolved tenant in
  the trusted service layer before any read or write, and deny by default. Cache
  the membership check per request, not per consumer, so that a revoked
  membership takes effect on the next request.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V8.2.2 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-003 Cross-Tenant Access Prevention

- **Requirement:** A consumer of one tenant cannot read, modify, delete or
  enumerate any object, function or resource belonging to another tenant, by
  altering an identifier, a parameter, a path, a method or a header, and every
  such attempt is denied on the server.
- **Security Objective:** Objects and functions are isolated between tenants for
  every request, regardless of how the request is constructed.
- **Risk:** Cross-tenant access is the failure that multi-tenancy exists to
  prevent, and it is the failure most often found in production, because
  functional tests exercise only the tenant the test account belongs to. A
  single missing tenant predicate in a query, or a single endpoint that does not
  check tenant membership, exposes every tenant's data to every other tenant.
- **Applicability:** Applies to every endpoint and operation of every
  multi-tenant application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Create test accounts in two distinct tenants, T_A and T_B, each owning
     distinct objects.
  2. As a consumer of T_A, attempt to read, update and delete each object
     belonging to T_B, by substituting the object identifier and any tenant
     identifier.
  3. As a consumer of T_A, attempt to invoke each function and administrative
     operation of T_B.
  4. As a consumer of T_A, attempt to enumerate objects by sequential or
     predictable identifiers, and confirm that no object belonging to T_B is
     returned.
  5. Confirm that every attempt is denied with an authorisation failure (HTTP 403
     or 404) and produces no side effect, and that the response does not leak
     whether the object or function exists.
- **Expected Result:** No cross-tenant read, write, delete, invocation or
  enumeration succeeds.
- **Evidence:** The test account and tenant identifiers, the object and function
  identifiers, and the captured request and response for each attempt.
- **Remediation:** Enforce tenant scoping in the trusted service layer for every
  query and every operation, and deny by default. Review every new endpoint and
  query for the tenant predicate. Do not rely on the UI to hide cross-tenant
  links.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V8.2.2 — <https://asvs.owasp.org/> OWASP Top 10:2025, A01
  Broken Access Control — <https://top10.owasp.org/2025/> NIST SP 800-53 Rev. 5,
  AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-004 Tenant-Aware Authorization

- **Requirement:** Every authorisation decision — function-level, object-level and
  field-level — is evaluated within the resolved tenant context, and a
  permission granted in one tenant is not honoured in another, and the
  authorisation policy is documented per tenant.
- **Security Objective:** Authorisation is scoped to the tenant, so that a
  permission in one tenant has no effect in another.
- **Risk:** An authorisation model that is global rather than tenant-scoped honours
  a consumer's role in tenant T_A when they act in tenant T_B. A super-admin
  role granted in one tenant that is not constrained to that tenant is a
  cross-tenant privilege escalation. The failure is common when roles and
  permissions are stored in a single table without a tenant key.
- **Applicability:** Applies to every multi-tenant application with role-based or
  attribute-based authorisation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the authorisation documentation (V8.1.1) defines the
     tenant-scoped rules for function-level, data-specific and field-level
     access.
  2. Grant consumer A a privileged role in tenant T_A only.
  3. Authenticate as consumer A and attempt the privileged function in tenant
     T_B.
  4. Confirm that the request is denied with an authorisation failure and
     produces no side effect.
  5. Confirm that the permission store carries the tenant key on every role and
     permission record, by inspecting the schema or configuration.
- **Expected Result:** A permission granted in one tenant has no effect in
  another, and the authorisation rules are documented per tenant.
- **Evidence:** The authorisation documentation, the captured request and
  response, and the schema or configuration excerpt showing the tenant key.
- **Remediation:** Add the tenant key to every role and permission record, and
  evaluate authorisation within the resolved tenant context. Document the
  tenant-scoped rules, and review them whenever a role or permission is added.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V8.2.1 —
  <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-005 Tenant Data Isolation (Database Level)

- **Requirement:** Every query that reads or writes tenant data includes the
  tenant predicate, and the database enforces isolation through row-level
  security, schema separation or a separate database per tenant, and a query
  that omits the tenant predicate cannot return another tenant's data.
- **Security Objective:** Tenant data is isolated at the database level, so that
  an application defect cannot expose another tenant's data.
- **Risk:** Application-level tenant scoping is a single point of failure: one
  missing `WHERE tenant_id = ?` exposes every tenant. Database-level isolation
  provides defence in depth, so that even a defective query returns only the
  current tenant's rows. Without it, a single bug is a cross-tenant breach.
- **Applicability:** Applies to every multi-tenant application that stores tenant
  data in a database.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the isolation model in use: shared schema with a tenant column,
     separate schema per tenant, or separate database per tenant.
  2. Inspect the application's query layer and confirm that every query against
     tenant data includes the tenant predicate, or that the database enforces it
     through row-level security.
  3. Where row-level security is used, confirm the policy is enabled and
     enforced for the application's database role, and that the application
     sets the tenant context before querying.
  4. Attempt to execute a query that omits the tenant predicate (as the
     application's database role) and confirm that no other tenant's data is
     returned.
  5. Confirm that the database role used by the application does not have
     privileges that bypass row-level security.
- **Expected Result:** Every tenant-data query is tenant-scoped, and the database
  enforces isolation for the application's role.
- **Evidence:** The isolation model documentation, the query-layer review, the
  row-level security policy, and the captured query result.
- **Remediation:** Add the tenant predicate to every query against tenant data,
  or enable row-level security with a policy that filters by the session's
  tenant context. Ensure the application sets the tenant context before
  querying, and that the database role cannot bypass the policy. Prefer
  database-level enforcement as defence in depth over application-level scoping
  alone.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, SC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-006 Tenant Session Isolation

- **Requirement:** Sessions are bound to a single tenant, a session created in
  one tenant cannot be used to access another tenant, and switching tenants
  requires re-authentication or an explicit, authorised tenant switch that
  issues a new session.
- **Security Objective:** A session grants access to exactly one tenant.
- **Risk:** A session that carries no tenant binding, or that binds to a tenant
  only in the application layer, can be replayed against another tenant if the
  tenant identifier is changed in the request. A session that survives a tenant
  switch without re-authentication lets a consumer move between tenants without
  proving they belong to each.
- **Applicability:** Applies to every multi-tenant application that uses
  sessions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as consumer A of tenant T_A and capture the session token.
  2. Issue a request to tenant T_B using consumer A's session token, altering
     any tenant identifier in the request.
  3. Confirm that the request is denied with an authorisation failure and that
     no T_B data is returned.
  4. Where the application supports switching tenants, perform a switch from
     T_A to T_B and confirm that a new session is issued, or that
     re-authentication is required, and that the original session is no longer
     valid for T_A.
  5. Confirm that the session store records the tenant binding for each session.
- **Expected Result:** A session is valid for exactly one tenant, and switching
  tenants requires re-authentication or a new session.
- **Evidence:** The captured session token, the request and response for the
  cross-tenant replay, and the session store excerpt.
- **Remediation:** Bind the tenant to the session at authentication and include
  it in the session token or the server-side session record. Validate the
  tenant binding on every request, and issue a new session on an authorised
  tenant switch. Invalidate the previous session when a new one is issued.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  SC-23 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-007 Tenant Cache Isolation

- **Requirement:** Every cache key that stores tenant data includes the tenant
  identifier, cached tenant data is never shared between tenants, and a cache
  entry created in one tenant is not retrievable by a request in another.
- **Security Objective:** Cached data is isolated per tenant.
- **Risk:** A cache key that omits the tenant returns one tenant's cached
  response to another tenant's request. This is a high-impact, low-effort
  cross-tenant exposure: the application's own caching layer becomes the
  disclosure mechanism, and it persists beyond the request that created it. It
  is commonly introduced when a caching decorator or middleware is added without
  tenant awareness.
- **Applicability:** Applies to every multi-tenant application that caches
  responses or data, including in-memory, shared and distributed caches.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the caches in use (response cache, data cache, session cache) and
     their key schemes.
  2. Confirm that every cache key that stores tenant data includes the tenant
     identifier, by inspecting the key construction in code or configuration.
  3. As consumer A of tenant T_A, request a cacheable resource and confirm it is
     cached.
  4. As consumer B of tenant T_B, request the same resource and confirm that
     T_A's cached data is not returned.
  5. Confirm that cache invalidation is tenant-scoped, so that an update in
     T_A does not invalidate T_B's cache and vice versa.
- **Expected Result:** No cached entry from one tenant is returned to another,
  and cache keys carry the tenant identifier.
- **Evidence:** The cache configuration and key scheme, and the captured
  request and response for each tenant.
- **Remediation:** Include the tenant identifier in every cache key that stores
  tenant data. Scope invalidation to the tenant. Review the key scheme whenever
  caching is added or changed. Where a cache cannot be made tenant-aware, do
  not cache tenant data.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  Top 10:2025, A01 Broken Access Control — <https://top10.owasp.org/2025/> NIST
  SP 800-53 Rev. 5, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTISO-008 Tenant Isolation Testing

- **Requirement:** Tenant isolation is verified by a defined test suite that
  covers cross-tenant read, write, delete, enumeration, session replay and cache
  replay, runs per release, and any failure is remediated and re-tested.
- **Security Objective:** Isolation defects are found by the organisation before
  they are found by a consumer.
- **Risk:** An application that is never tested for tenant isolation retains
  defects that functional testing cannot see, because functional tests run
  within a single tenant. Cross-tenant defects are found in production by
  consumers, and they are the most damaging class of defect a multi-tenant
  application can ship.
- **Applicability:** Applies to every multi-tenant application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a tenant-isolation test plan exists, covering cross-tenant
     read, write, delete, enumeration, session replay and cache replay, and that
     it runs at least once per release.
  2. Confirm that the test plan uses at least two distinct tenants with
     distinct data.
  3. Review the results of the most recent execution, and confirm that every
     finding was remediated and re-tested.
  4. Confirm that the test plan is updated when new endpoints, roles or tenants
     are added.
  5. Confirm that the test suite is part of the release gate, and that a
     release cannot proceed with a failing isolation test.
- **Expected Result:** A tenant-isolation test suite exists, runs per release
  as a gate, and all findings are remediated and re-tested.
- **Evidence:** The test plan, the most recent execution report, the release
  gate configuration, and the remediation and re-test records.
- **Remediation:** Adopt a defined tenant-isolation testing methodology (such as
  the OWASP WSTG authorisation tests extended with a second tenant), integrate
  it into the release process, and require a clean result before release. Add
  the missing cases to the suite whenever a new endpoint or role is added.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/> OWASP
  WSTG v4.2, WSTG-ATHZ-01 —
  <https://wstg.owasp.org/> NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### WEB-TENANTISO-009 Tenant Isolation Monitoring

- **Requirement:** Tenant isolation violations are detected and alerted on in
  production, including cross-tenant access attempts, tenant-context anomalies
  and cross-tenant data access, and the alert includes enough context to
  investigate without exposing the protected data.
- **Security Objective:** A cross-tenant access attempt in production is detected
  and investigated before it becomes a breach.
- **Risk:** Without monitoring, a cross-tenant access attempt — whether
  malicious or a defect — produces no signal. The first indication of a
  cross-tenant breach is usually a consumer report, by which time the exposure
  has occurred. Monitoring converts an invisible failure into a detectable one.
- **Applicability:** Applies to every multi-tenant application in production.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the application logs every authorisation decision with the
     consumer identity, the resolved tenant, the requested resource and the
     outcome, and that the log is centralised and retained.
  2. Confirm that an alert exists for cross-tenant access attempts, defined as
     a request whose resolved tenant differs from the consumer's tenant
     membership, or whose object belongs to another tenant.
  3. Confirm that an alert exists for tenant-context anomalies, such as a
     request whose tenant identifier cannot be resolved, or whose tenant
     context changes mid-session.
  4. Confirm that the alert includes timestamp, consumer identity, resolved
     tenant, requested resource, outcome and a correlation identifier, and
     excludes the protected data.
  5. Confirm that the alert is delivered to a person who can act on it, and
     that the response procedure is documented.
- **Expected Result:** Cross-tenant access attempts and tenant-context anomalies
  are detected, alerted and investigated.
- **Evidence:** The logging configuration, the alert definitions, a sample
  alert, and the response procedure.
- **Remediation:** Centralise logging of authorisation decisions with the
  tenant context, define alerts for cross-tenant access and tenant-context
  anomalies, and route them to a responder. Ensure the alert payload excludes
  protected data. Review the alert definitions whenever a tenant or role is
  added.
- **References:** OWASP ASVS v5.0.0, V16.3.2 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AU-6
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-TENANTISO-001 | Tenant Context Resolution | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-002 | Tenant Context Validation | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-003 | Cross-Tenant Access Prevention | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-004 | Tenant-Aware Authorization | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-005 | Tenant Data Isolation (Database Level) | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-006 | Tenant Session Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-007 | Tenant Cache Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-008 | Tenant Isolation Testing | Required | NOT-TESTED | | | | |
| WEB-TENANTISO-009 | Tenant Isolation Monitoring | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025, _Broken Access Control_ —
  <https://top10.owasp.org/2025/> — CC BY-SA 4.0
- OWASP Web Security Testing Guide v4.2, _Authorization Testing_ —
  <https://wstg.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
