# API Output Filtering and BOPLA Security Checklist

## Metadata

- **Checklist ID:** API-OUTPUT
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Public, partner, and internal APIs and web services
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

API output filtering and property-level authorization constitute a critical defensive barrier against unauthorized data exposure
and unauthorized state manipulation. In modern microservice and single-page application architectures, backends frequently rely on
Object-Relational Mapping (ORM) frameworks that automatically convert internal database records directly into JSON representations.
When developers return full internal database objects, sensitive attributes—such as password hashes, internal status flags, personal
identifiable information (PII), and billing details—are exposed across network boundaries, relying dangerously on frontend code to
filter data before user display.

Conversely, when frameworks automatically map untrusted incoming JSON payloads directly into backend data models without explicit
whitelisting (Mass Assignment), attackers can append unauthorized properties (e.g., `role`, `is_admin`, `verified`, `account_balance`)
to elevate privileges or alter sensitive application state. Together, these two flaws comprise Broken Object Property Level
Authorization (BOPLA), categorized as OWASP API Security Top 10 (2023) API3:2023.

This checklist provides verifiable technical requirements to prevent Broken Object Property Level Authorization (BOPLA) in both
directions: unauthorized property disclosure in API responses (excessive data exposure) and unauthorized property modification in
incoming API requests (mass assignment). It also establishes controls for error sanitization, sensitive data masking, and transport
anti-caching headers.

## 2. Scope

**In scope**

- Exclusive ownership of Broken Object Property Level Authorization (BOPLA / OWASP API3:2023).
- Strict separation between persistence models and public APIs using Data Transfer Objects (DTOs).
- Whitelist-based request parameter binding to eliminate Mass Assignment vulnerabilities.
- Authorization verification for dynamic field projection queries (`?fields=`, `?select=`).
- Field-level masking, truncation, and tokenization of sensitive PII and financial records.
- Standardized error response sanitization eliminating stack traces and internal schema disclosure.
- Anti-caching HTTP response header management for sensitive API endpoints.
- Automated CI/CD scanning for response schema drift and secret leakage.

**Out of scope**

- Syntactic and structural request schema validation is addressed in [`input-validation.md`](input-validation.md).
- Object-level authorization (BOLA / IDOR) is covered in [`broken-object-level-authorization.md`](broken-object-level-authorization.md).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

Enforcing property-level security requires strict architectural decoupling between internal domain models and external API schemas:

1. **Explicit Data Transfer Objects (DTOs):** Backend services must never serialize raw ORM entities directly. Dedicated DTO classes
   define the precise set of properties returned to the client, ensuring internal attributes cannot leak by default.
2. **Defensive Request Binding:** When updating or creating resources, web frameworks must bind incoming JSON properties exclusively
   to authorized input DTOs. Sensitive fields—such as tenant IDs, role assignments, or account balances—are set programmatically from
   verified authorization contexts, never from client payloads.
3. **Property-Level Authorization:** In multi-role systems where certain resource properties are visible only to privileged actors (e.g.,
   SSN visible to HR administrators but hidden from managers), authorization logic must evaluate property-level permissions before
   serializing data.
4. **Data Sanitization and Masking:** Sensitive data required in partial form (e.g., credit card last 4 digits) is masked at the
   application layer before serialization, preventing raw identifiers from traversing networks.

## 4. Prerequisites

- **Access required:** Read access to API gateway definitions, service configuration,
  authentication/validation middleware, and OpenAPI/GraphQL schemas.
- **Permissions:** Read-only access to staging or test API endpoints and configuration repositories.
- **Preparation:** Confirm endpoint inventory and coordinate test traffic windows with API service
  owners.
- **Authorisation:** Verification must be executed by, or with written authorization of, the API and
  platform owners within agreed scope.

Auditing property-level authorization vulnerabilities combines source code review, response analysis, and active parameter tampering:

- **Excessive Exposure Audit:** Call API endpoints across all user roles and inspect raw JSON response bodies using proxy interceptors.
  Compare returned properties against user interface requirements to detect hidden fields (e.g., internal IDs, password hashes).
- **Mass Assignment Probing:** Replay API creation and update requests (POST, PUT, PATCH), appending high-privilege properties (e.g.,
  `{"role": "admin"}`, `{"is_verified": true}`, `{"balance": 99999}`) to test whether the backend blindly binds untrusted fields.
- **Dynamic Projection Tampering:** Query endpoints supporting dynamic field selection with restricted property names (e.g.,
  `?fields=salary,password_hash`) to verify that the server refuses unauthorized projections.
- **Error Response Inspection:** Trigger intentional application faults (e.g., invalid types, foreign key violations) to verify that
  responses return generic sanitized errors without revealing database schemas or stack traces.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### API-OUTPUT-001 Response Data Transfer Object (DTO) Serialization

- **Requirement:** API endpoints MUST use dedicated, explicit Data Transfer Objects (DTOs) or strict output schema serialization models
  rather than serializing raw database entities, ORM models, or internal system objects directly. Output serializers MUST implement an
  allowlist approach, serializing only those properties specifically intended for public consumption and authorized for the caller's role.
  Default serializers that serialize all internal object properties automatically MUST NOT be used in production API endpoints.
- **Security Objective:** Prevent excessive data exposure and unintentional information disclosure by ensuring internal model attributes
  cannot leak across network boundaries.
- **Risk:** Directly serializing database records exposes sensitive internal columns (such as password hashes, reset tokens, internal
  audit notes, soft-delete flags, or PII) to any client inspecting raw HTTP response payloads, even when frontend UIs hide those values.
- **Applicability:** All API endpoints that return structured response data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API source code to confirm that responses use explicit DTO classes or view models rather than raw ORM entities.
  2. Send authenticated requests to resource endpoints (e.g., `/users/{id}`, `/orders/{id}`) across various role tiers.
  3. Inspect raw JSON responses to ensure they do not contain sensitive internal fields (e.g., `password_hash`, `salt`, `is_admin`).
  4. Compare returned properties against the published API specification to confirm 100% adherence to defined contracts.
- **Expected Result:** API responses contain only properties explicitly defined in public DTOs; internal model attributes are excluded.
- **Evidence:** Automated contract test reports, DTO class definitions, and raw HTTP response transcripts.
- **Remediation:** Refactor API controllers to map database entities to specific response DTO classes (e.g., using AutoMapper, MapStruct,
  or custom transformation functions) before returning data.
- **References:** OWASP API Security Top 10 (2023), API3:2023 — <https://api-security.owasp.org/>; OWASP
  ASVS v5.0.0, V14.2.6, V15.3.1 — <https://asvs.owasp.org/>

### API-OUTPUT-002 Request Mass Assignment Prevention and Property Whitelisting

- **Requirement:** When processing resource creation (POST) or update (PUT, PATCH) requests, API frameworks and controllers MUST bind
  incoming parameters exclusively to strictly whitelisted input DTO properties. Framework features that automatically bind JSON
  payloads directly to internal database models or ORM entities (Mass Assignment) MUST be disabled. Privileged or security-sensitive
  properties (such as `role`, `is_admin`, `is_verified`, `tenant_id`, `created_at`, or `balance`) MUST NOT be bindable from client
  input and MUST be populated exclusively through server-side business logic and authenticated session context.
- **Security Objective:** Prevent attackers from escalating privileges, modifying foreign tenants, or altering critical application
  state by injecting unauthorized properties into API update payloads.
- **Risk:** Without strict input binding whitelists, an attacker can append `{"role": "admin"}` or `{"account_id": "victim"}` to a
  standard profile update request, allowing unauthorized privilege escalation or cross-tenant data tampering.
- **Applicability:** All API endpoints that accept data modification or creation payloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify API endpoints that perform entity creation or update operations (POST, PUT, PATCH).
  2. Send a valid update request appending additional privileged properties (e.g., `is_admin: true`, `role: "superuser"`).
  3. Inspect the response and database state to confirm that the privileged property was ignored or the request was rejected with HTTP 400.
  4. Verify that the privileged property was not persisted to the database.
  5. Audit source code to confirm that controllers bind incoming data to specific request DTOs without direct entity mapping.
- **Expected Result:** Injected privileged properties are ignored or rejected, and cannot alter internal entity attributes.
- **Evidence:** Automated test transcripts attempting mass assignment injection, and controller source code demonstrating DTO binding.
- **Remediation:** Define dedicated input DTOs containing only client-editable fields, and prohibit direct ORM binding (e.g., in Spring
  use `@RequestBody UpdateUserDto`, in Rails use strong parameters, in ASP.NET use view models).
- **References:** OWASP ASVS v5.0.0, V15.3.3 — <https://asvs.owasp.org/>; OWASP API Security
  Top 10 (2023), API3:2023 — <https://api-security.owasp.org/>

### API-OUTPUT-003 Dynamic Field Projection and Property-Level Authorization

- **Requirement:** Where APIs provide dynamic field selection mechanisms (such as `?fields=`, `?select=`, or GraphQL property selection
  sets) allowing clients to specify returned properties, the backend MUST evaluate property-level authorization before returning data.
  If a client requests properties for which they lack appropriate permissions (e.g., an unprivileged user requesting `salary` or
  `social_security_number`), the server MUST either omit the restricted field or reject the request with HTTP `403 Forbidden`.
- **Security Objective:** Ensure that dynamic projection features do not bypass property-level authorization checks to expose sensitive
  or confidential data.
- **Risk:** Dynamic projection parameters often map directly to database queries, enabling attackers to query and retrieve confidential
  properties that the standard default API view would normally suppress.
- **Applicability:** All APIs supporting client-controlled field projection, sparse fieldsets, or GraphQL queries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify endpoints supporting dynamic property projection parameters (e.g., `/employees?fields=name,salary`).
  2. Send a request as an unprivileged user requesting restricted or sensitive fields.
  3. Verify that the API rejects the request (HTTP 403) or returns only the properties authorized for that caller.
  4. Send a request requesting non-existent or internal database column names and verify safe handling without SQL errors.
- **Expected Result:** Dynamic field projection enforces property-level authorization rules; unauthorized fields are never disclosed.
- **Evidence:** HTTP request and response transcripts demonstrating rejection or suppression of restricted projection fields.
- **Remediation:** Implement server-side projection allowlists that filter requested field names against the caller's role before
  executing database queries or serializing responses.
- **References:** OWASP API Security Top 10 (2023), API3:2023 — <https://api-security.owasp.org/>; OWASP
  ASVS v5.0.0, V8.2.3, V15.3.1 — <https://asvs.owasp.org/>

### API-OUTPUT-004 Sensitive Data Masking, Truncation, and Redaction

- **Requirement:** Sensitive personal data, payment card numbers (PANs), bank account numbers, national identity identifiers, and
  credentials MUST be masked, truncated, or tokenized before being returned in API responses. Full sensitive values MUST NOT be returned
  unless explicitly authorized by role-based permissions and documented business necessity. Masking MUST retain only the minimal
  characters necessary for user verification (e.g., displaying only the last 4 digits of a payment card: `****-****-****-1234`).
- **Security Objective:** Minimize the exposure of sensitive PII and financial records in API responses and transit logs, complying
  with privacy regulations (GDPR, PCI DSS).
- **Risk:** Returning full credit card numbers or national identification numbers exposes customers to identity theft, fraud, and
  severe regulatory penalties if network traffic or client devices are compromised.
- **Applicability:** All API endpoints processing or presenting personal, financial, or confidential data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify API endpoints returning payment instrument, banking, or national identity information.
  2. Send requests to retrieve account profile or payment method details.
  3. Inspect response bodies to confirm that credit card numbers, bank accounts, and national IDs are properly masked or truncated.
  4. Verify that secrets that must never be returned (CVVs/CVCs and equivalent verification values) are never returned
     under any circumstances, and that full PANs or other sensitive values appear only where the requirement's
     documented authorization exception applies — masked or truncated everywhere else.
  5. Confirm that backend databases store masked representations or tokenize values before reaching presentation layers.
- **Expected Result:** Sensitive identifiers are masked or truncated in all response bodies according to data protection standards.
- **Evidence:** HTTP response samples demonstrating consistent masking of payment card and identity data.
- **Remediation:** Apply data masking transformers or custom serializers in API response pipelines to format sensitive properties into
  masked representations prior to JSON serialization.
- **References:** OWASP ASVS v5.0.0, V14.2.6, V14.1.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  MP-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-OUTPUT-005 Standardized Error Response Sanitization

- **Requirement:** API error responses MUST return standardized, generic error representations (such as RFC 9457 Problem Details for
  HTTP APIs) that contain only high-level status messages and client-actionable guidance. Error responses MUST NOT disclose internal
  implementation details, database schema names, raw SQL query strings, filesystem paths, framework stack traces, or third-party
  service endpoint URLs. Detailed error telemetry, including full stack traces and debug contexts, MUST be recorded in internal secure
  audit logs, correlated with a non-predictable tracking identifier (e.g., `trace_id` or `correlation_id`) returned in the client response.
- **Security Objective:** Prevent information leakage that facilitates reconnaissance and vulnerability exploitation while maintaining
  supportability through correlation identifiers.
- **Risk:** Stack traces and database errors disclose database engine types, table and column names, library versions, and source code
  line numbers, providing attackers with the exact blueprints needed to execute targeted exploits.
- **Applicability:** All API endpoints and global error-handling filters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Trigger deliberate errors across API endpoints: send invalid JSON, trigger database constraint violations, and call missing routes.
  2. Inspect response bodies across all error conditions (4xx and 5xx).
  3. Verify that responses adhere to standard error formats (e.g., `{"type": "...", "title": "...", "status": 400, "trace_id": "..."}`).
  4. Verify that no database syntax, table names, stack traces, or framework version numbers appear in any response body or header.
  5. Verify that the returned `trace_id` can be used by authorized administrators to locate detailed debug logs internally.
- **Expected Result:** Error responses are sanitized, standardized, and free of internal implementation details.
- **Evidence:** Automated error-handling test transcripts and global exception filter code excerpts.
- **Remediation:** Implement global exception handling middleware that catches all unhandled exceptions, logs the details securely,
  and returns a sanitized RFC 9457 Problem Details object with a unique correlation ID.
- **References:** IETF RFC 9110, Section 15 — <https://www.rfc-editor.org/info/rfc9110>; OWASP ASVS v5.0.0,
  V16.5.1 — <https://asvs.owasp.org/>

### API-OUTPUT-006 Anti-Caching and Transport Privacy Controls

- **Requirement:** API endpoints that return authenticated, sensitive, personal, or confidential business data MUST include strict
  anti-caching HTTP response headers to prevent intermediate proxies, shared gateways, and client browsers from storing responses.
  Responses MUST include `Cache-Control: no-store, private`. (`Pragma: no-cache` is an HTTP/1.0 compatibility header
  deprecated by RFC 9111; include it only where HTTP/1.0 clients must be accommodated — `Cache-Control: no-store` is
  the operative directive.) APIs MUST NOT set permissive caching directives
  (e.g., `public`, `max-age` with high values) on endpoints that return user-specific or authenticated data.
- **Security Objective:** Prevent confidential data leakage through shared proxy caches, browser disk caches, and edge CDN storage.
- **Risk:** If sensitive responses are cached by shared intermediate proxies or web browsers, subsequent users of a shared terminal
  or other clients routing through that proxy can retrieve cached personal data and authenticated records.
- **Applicability:** All API endpoints returning private, authenticated, or sensitive information.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send authenticated requests to sensitive API endpoints (e.g., user profiles, financial summaries, order histories).
  2. Inspect the HTTP response headers to confirm the presence of `Cache-Control: no-store, private`.
  3. Confirm that no permissive caching directives (`public`, positive `max-age`/`Expires`) are served on the response.
     (An `ETag` validator is inert under `no-store` and is not itself a caching invitation; a `Vary` header such as
     `Vary: Authorization` is a legitimate shared-cache safeguard.)
  4. Review edge CDN and reverse proxy caching rules to ensure authenticated API routes are excluded from edge caching.
- **Expected Result:** Sensitive API endpoints consistently return `Cache-Control: no-store, private`, preventing caching.
- **Evidence:** HTTP response header captures across sensitive endpoints showing anti-caching directives.
- **Remediation:** Configure API gateway and application security headers middleware to inject `Cache-Control: no-store, private`
  globally on all authenticated routes by default.
- **References:** OWASP ASVS v5.0.0, V14.2.2, V14.3.2 — <https://asvs.owasp.org/>; IETF RFC 9110,
  Section 13 — <https://www.rfc-editor.org/info/rfc9110>

### API-OUTPUT-007 Automated Schema Leakage and Secret Scanning

- **Requirement:** Organizations MUST integrate automated contract verification and secret scanning tools into CI/CD pipelines and
  staging environments to continuously audit API responses against published OpenAPI specifications. Automated tests MUST assert that
  runtime response payloads contain no undocumented fields, extra properties, internal database identifiers, or patterns matching
  known credentials (e.g., API keys, private keys, JWT tokens, password hashes). Any response containing undeclared properties MUST
  fail automated build and deployment gates.
- **Security Objective:** Detect and prevent property-level data leakage, regression errors, and accidental credential disclosures
  before code is promoted to production.
- **Risk:** New database migrations or entity changes frequently expose new columns across APIs without developer awareness,
  reintroducing excessive data exposure vulnerabilities into previously secured endpoints.
- **Applicability:** All continuous integration pipelines and automated API testing suites.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review CI/CD pipeline definitions to verify automated contract verification steps (e.g., Prism, Dredd, or Spectral) are present.
  2. Trigger automated integration tests that replay API calls against staging environments.
  3. Verify that test runners compare live JSON response bodies against OpenAPI schemas with `additionalProperties: false`.
  4. Confirm that tests flag undeclared response properties as build failures.
  5. Inspect test logs to verify automated pattern-matching scans for credentials and secrets in response payloads.
- **Expected Result:** CI/CD pipelines automatically fail when API responses contain undeclared properties or leaked secrets.
- **Evidence:** CI/CD build execution logs showing automated contract schema validation and secret-scanning passes.
- **Remediation:** Integrate OpenAPI contract assertion libraries into automated end-to-end test suites, enforcing strict schema
  adherence and preventing deployment of endpoints with leaking fields.
- **References:** NIST SP 800-218, PW.7 — <https://csrc.nist.gov/pubs/sp/800/218/final>
  (contract/secret scanning gates are testing practice, not an ASVS requirement.)

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-OUTPUT-001 | Response Data Transfer Object (DTO) Serialization | Required | NOT-TESTED | | | | |
| API-OUTPUT-002 | Request Mass Assignment Prevention and Property Whitelisting | Required | NOT-TESTED | | | | |
| API-OUTPUT-003 | Dynamic Field Projection and Property-Level Authorization | Required | NOT-TESTED | | | | |
| API-OUTPUT-004 | Sensitive Data Masking, Truncation, and Redaction | Required | NOT-TESTED | | | | |
| API-OUTPUT-005 | Standardized Error Response Sanitization | Required | NOT-TESTED | | | | |
| API-OUTPUT-006 | Anti-Caching and Transport Privacy Controls | Required | NOT-TESTED | | | | |
| API-OUTPUT-007 | Automated Schema Leakage and Secret Scanning | Recommended | NOT-TESTED | | | | |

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
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- IETF HTTP Semantics (RFC 9110) — <https://www.rfc-editor.org/info/rfc9110> — IETF-TRUST-LEGAL
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
