# Broken Object Level Authorization (BOLA)

## Metadata

- **Checklist ID:** API-BOLA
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

Broken Object Level Authorization (BOLA), also historically known as Insecure Direct Object
Reference (IDOR), is consistently ranked as the most severe and prevalent vulnerability in API
security (OWASP API1:2023). APIs inherently expose object identifiers (such as database IDs,
UUIDs, or account numbers) in URL paths, query parameters, and JSON payloads. If an endpoint
fails to validate that the currently authenticated consumer has legitimate ownership or access
rights to the requested object, any user can access or manipulate records belonging to any other
tenant or user. This checklist specifies requirements for object-level validation, data-tier
scoping, composite key verification, and automated regression testing.

## 2. Scope

**In scope**

- Object-level ownership and access validation on every request
- Data-tier tenant and user scoping in queries
- Use of unguessable random identifiers (UUIDv4) as defense-in-depth
- Nested resource hierarchy and composite key relationship checks
- Object modification and lifecycle state authorization
- Object enumeration detection and alerting
- Automated horizontal privilege testing in CI/CD pipelines

**Out of scope**

- Functional and administrative role enforcement — covered in [BFLA](broken-function-level-authorization.md)
- Property-level data exposure and mass assignment — covered in Output Filtering
- Baseline authentication mechanisms — covered in [API Authentication](api-authentication.md)
- Role and scope definitions — covered in [API Authorization](api-authorization.md)

## 3. Applicability

This checklist applies to all API endpoints that accept an object identifier as an input parameter
(via URL path, query string, request header, or body payload) to read, update, delete, or transition
a resource.

## 4. Prerequisites

- **Access required:** Source code repositories (ORM models, query repositories, controller handlers),
  API documentation, and a non-production test environment with at least two isolated user/tenant accounts.
- **Permissions:** Read access to application code and query access to test databases.
- **Preparation:** Provision two distinct test users (User A and User B) possessing identical functional
  roles but owning distinct data records.
- **Authorisation:** Cross-account testing must be executed with written authorization and strictly
  isolated to dedicated testing environments.

### Verification safety

- Code reviews and ORM query inspections carry zero operational risk.
- Active verification requires executing horizontal access attempts (User A requesting User B's record)
  in non-production environments to avoid altering live customer records.

## 5. Security Checklist

### API-BOLA-001 Object-Level Authorization Checks Are Enforced on Every Data Access

- **Requirement:** Every API endpoint that retrieves, updates, deletes, or performs actions on an object identified
  by an external parameter MUST verify that the currently authenticated user or tenant has explicit permission
  to access that specific object instance. Authorization MUST be verified on every single request, independently of
  any previous session state or frontend navigation context.
- **Security Objective:** Guarantee that knowledge of a valid object identifier does not confer access to that object
  without explicit authorization.
- **Risk:** Without object-level authorization, an authenticated attacker can change an ID parameter in an API call
  (e.g., from `/api/documents/1001` to `/api/documents/1002`) to view, modify, or delete sensitive data belonging to
  any other user or corporate tenant.
- **Applicability:** All API endpoints receiving object identifiers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify an endpoint accepting an object identifier (e.g., `GET /api/orders/{id}`).
  2. Create a test record belonging to User A (e.g., Order `1001`) and a test record belonging to User B (e.g., Order `1002`).
  3. Authenticate as User A and send a request targeting User B's record (`GET /api/orders/1002`).
  4. Verify that the server denies access, returning HTTP status code `403 Forbidden` or `404 Not Found`.
  5. Attempt modification operations (`PUT`, `PATCH`, `DELETE`) with User A targeting User B's record; verify rejection.
- **Expected Result:** Cross-user object requests are blocked with HTTP 403 or 404; zero unauthorized data is returned.
- **Evidence:** Automated integration test logs executing cross-tenant and cross-user object access attempts.
- **Remediation:** Implement authorization checks in the data access layer or business controllers that validate
  `object.owner_id == current_user.id` or check explicit access control lists before completing operations.
- **References:** OWASP API Security Top 10:2023, API1:2023 — <https://api-security.owasp.org/>;
  OWASP ASVS v5.0.0, V8.3.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BOLA-002 Data-Tier Tenancy Scoping and Query Partitioning Are Enforced

- **Requirement:** Database queries and ORM repository calls MUST bind object lookups directly to the authenticated
  user's tenant or account identifier within the query itself (e.g., `SELECT * FROM orders WHERE id = :id AND tenant_id = :tenant_id`).
  Applications MUST NOT load objects solely by primary key and rely exclusively on in-memory application checks.
- **Security Objective:** Enforce object isolation at the persistence tier, preventing memory-leak bugs or omitted
  controller checks from exposing records.
- **Risk:** Loading objects by primary key alone increases the risk of authorization bypass if a developer forgets to
  invoke an in-memory check or if an uncaught exception returns partially mapped entity data.
- **Applicability:** All database queries handling multi-tenant or user-owned entities.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect data repository and ORM query methods (e.g., SQL queries, Prisma/Hibernate finders).
  2. Verify that queries for user-owned records include tenancy and ownership predicates in the `WHERE` clause.
  3. Confirm that multi-tenant architectures utilize database-level row-level security (RLS) or repository-level
     scoping filters that automatically append tenant boundaries.
- **Expected Result:** Database queries enforce ownership constraints directly within SQL/database queries.
- **Evidence:** Source code repository inspection reports and database query log captures.
- **Remediation:** Refactor repository methods to require the authenticated tenant/user ID as a mandatory parameter
  in all finder queries, or enable Row-Level Security (RLS) on PostgreSQL/database tables.
- **References:** OWASP ASVS v5.0.0, V8.3.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BOLA-003 Unguessable and Cryptographically Random Identifiers Are Used

- **Requirement:** Object identifiers exposed to external clients SHOULD use cryptographically strong, non-sequential,
  unguessable identifiers (such as UUIDv4 or 128-bit random tokens) rather than sequential auto-incrementing integers.
  The use of unguessable identifiers is a defense-in-depth measure and MUST NOT be treated as a substitute for explicit
  object-level authorization checks.
- **Security Objective:** Prevent attackers from enumerating valid object IDs through simple sequential incrementation,
  reducing the attack surface for automated scraping and unauthorized access.
- **Risk:** Sequential integer IDs (e.g., `/api/invoices/1`, `/api/invoices/2`) allow attackers to rapidly discover valid
  records, estimate business volume, and automate BOLA exploitation across entire customer bases.
- **Applicability:** All public and partner-facing API resources.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API route signatures and database schema definitions for exposed primary/public keys.
  2. Confirm that public resource endpoints expose UUIDv4 or high-entropy random string tokens.
  3. Verify that sequential database primary keys (e.g., auto-increment integers) are restricted to internal database
     joins and never exposed directly in API paths or JSON responses.
- **Expected Result:** External APIs expose random UUIDs or slug tokens rather than sequential integers.
- **Evidence:** OpenAPI schemas and captured API responses displaying resource identifier formats.
- **Remediation:** Introduce a public UUID/hashid column on resource tables and configure API serializers to route
  external requests using public UUIDs.
- **References:** OWASP API Security Top 10:2023, API1:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BOLA-004 Nested Resource Hierarchy and Composite Relationship Validation

- **Requirement:** For endpoints accessing nested sub-resources (e.g., `/api/organizations/{orgId}/projects/{projId}/tasks/{taskId}`),
  the API MUST validate the entire hierarchical ownership chain. The server MUST verify that `taskId` genuinely belongs to
  `projId`, that `projId` belongs to `orgId`, and that the authenticated caller has permission for `orgId`.
- **Security Objective:** Prevent relationship confusion attacks where an attacker substitutes a valid parent ID they own
  with a child ID owned by another organization to access unauthorized sub-records.
- **Risk:** If an API checks that User A owns `orgId` but queries `taskId` directly without verifying that `taskId` belongs
  to `orgId`, User A can read or modify any task in the entire system by supplying arbitrary task IDs.
- **Applicability:** All APIs exposing nested or relational path hierarchies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify an API endpoint with a nested path hierarchy.
  2. Create an organization and project owned by User A.
  3. Create a task belonging to User B in a different project.
  4. Send a request as User A: `GET /api/organizations/{UserA_orgId}/projects/{UserA_projId}/tasks/{UserB_taskId}`.
  5. Verify that the server rejects the request with HTTP `404 Not Found` or `403 Forbidden`.
- **Expected Result:** Sub-resource requests that mismatch the parent relationship are rejected.
- **Evidence:** Automated integration test logs executing cross-parent sub-resource access tests.
- **Remediation:** Structure database queries to join parent and child entities in a single scoped query ensuring
  parent-child relationship integrity.
- **References:** OWASP API Security Top 10:2023, API1:2023 — <https://api-security.owasp.org/>;
  OWASP ASVS v5.0.0, V8.3.3 — <https://asvs.owasp.org/>

### API-BOLA-005 Object Lifecycle State and Modification Authorization

- **Requirement:** Authorization checks on object modification (`PUT`, `PATCH`, `DELETE`) MUST verify that the caller
  is authorized to transition the object from its current state to the requested state. Endpoints MUST prevent unauthorized
  state transitions (e.g., unapproved deletion of finalized invoices or re-opening of locked audits).
- **Security Objective:** Enforce fine-grained business logic authorization on object modifications based on current lifecycle state.
- **Risk:** An authorized user with edit privileges on draft records might bypass lifecycle controls to modify or delete
  approved, immutable, or archived records, violating audit integrity and business rules.
- **Applicability:** All API endpoints performing state modifications on persistent objects.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review state machine definitions and transition authorization rules for sensitive entities.
  2. Authenticate as a standard editor and attempt to execute a `DELETE` or `PATCH` on a record in an "Approved" or "Locked" state.
  3. Verify that the server rejects the request with HTTP `403 Forbidden` or `409 Conflict`.
- **Expected Result:** Modifications that violate object lifecycle authorization rules are rejected.
- **Evidence:** Test execution logs attempting invalid lifecycle modifications.
- **Remediation:** Implement state-machine validation in service handlers that checks current entity state against caller permissions.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BOLA-006 Object Enumeration and Brute-Force Monitoring

- **Requirement:** The API monitoring infrastructure MUST track and alert on anomalous patterns of object access failures
  (HTTP `403 Forbidden` and `404 Not Found` responses). Repeated access denials on varying object IDs from a single user
  or IP address within a short window MUST trigger automated rate-limiting, temporary IP blocking, and security alerting.
- **Security Objective:** Detect and mitigate automated BOLA discovery and ID enumeration scanning before substantial data
  exfiltration occurs.
- **Risk:** Attackers exploit BOLA by running automated tools (e.g., Burp Intruder or custom scripts) cycling through thousands
  of object IDs. Without alerting on failure spikes, systematic enumeration proceeds undetected.
- **Applicability:** All API gateways and centralized logging pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Generate an automated burst of 50 requests with non-existent or foreign object IDs from a single client account.
  2. Inspect SIEM security alerts and gateway telemetry.
  3. Verify that an anomaly alert triggers and that the gateway throttles subsequent requests from the client.
- **Expected Result:** Repeated object access failures trigger automated threshold alerts and rate throttling.
- **Evidence:** Gateway alerting rule configurations and SIEM alert execution records.
- **Remediation:** Configure SIEM detection rules tracking spikes in 403/404 errors per client and deploy automated WAF/gateway
  rate-limiting policies for abusive clients.
- **References:** OWASP API Security Top 10:2023, API1:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-BOLA-007 Automated Horizontal Authorization Regression Testing in CI/CD

- **Requirement:** Automated test suites integrated into CI/CD build pipelines MUST include negative test cases for
  horizontal authorization across all endpoints accepting object identifiers. Every new or modified endpoint MUST be tested
  with a multi-user test matrix verifying that User A cannot read, update, or delete User B's records.
- **Security Objective:** Prevent authorization regressions from entering production by making horizontal access verification
  a mandatory quality gate.
- **Risk:** BOLA vulnerabilities are frequently introduced during rapid feature additions or refactoring when developers
  forget to copy authorization checks to new sub-routes.
- **Applicability:** All continuous integration test pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the automated test suite in the source code repository.
  2. Verify the existence of multi-tenant integration tests that execute cross-user queries against all resource routes.
  3. Run the test suite (`npm test`, `pytest`, or equivalent) and confirm that horizontal authorization tests pass.
  4. Verify that CI pipeline configurations require 100% pass rates on authorization tests prior to deployment.
- **Expected Result:** CI/CD pipelines automatically execute and enforce passing horizontal authorization test cases.
- **Evidence:** CI test configuration files and test execution logs confirming multi-user authorization coverage.
- **Remediation:** Add automated BOLA test fixtures into standard API integration test suites and enforce pass requirements in CI.
- **References:** OWASP ASVS v5.0.0, V8.3.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  CA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-BOLA-001 | Object-Level Authorization Checks Are Enforced on Every Data Access | Required | NOT-TESTED | | | | |
| API-BOLA-002 | Data-Tier Tenancy Scoping and Query Partitioning Are Enforced | Required | NOT-TESTED | | | | |
| API-BOLA-003 | Unguessable and Cryptographically Random Identifiers Are Used | Recommended | NOT-TESTED | | | | |
| API-BOLA-004 | Nested Resource Hierarchy and Composite Relationship Validation | Required | NOT-TESTED | | | | |
| API-BOLA-005 | Object Lifecycle State and Modification Authorization | Required | NOT-TESTED | | | | |
| API-BOLA-006 | Object Enumeration and Brute-Force Monitoring | Required | NOT-TESTED | | | | |
| API-BOLA-007 | Automated Horizontal Authorization Regression Testing in CI/CD | Required | NOT-TESTED | | | | |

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
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
