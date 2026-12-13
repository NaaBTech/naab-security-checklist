# GraphQL Security

## Metadata

- **Checklist ID:** API-GRAPHQL
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every GraphQL service in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

GraphQL provides flexible, client-driven querying across complex data graphs over a single
endpoint. This flexibility introduces distinct attack vectors not present in traditional REST
services: nested circular query denial-of-service, query complexity amplification, batching
brute-force attacks, and complete schema extraction via introspection. This checklist specifies
defensive controls for query depth, complexity analysis, resolver authorization, and error masking.

## 2. Scope

**In scope**

- Query depth limiting and circular query mitigation
- Query complexity analysis and computational cost limits
- Schema introspection control and playground protection
- Query batching and multiplexed request limits
- Field-level resolver authorization enforcement
- Field alias abuse prevention
- GraphQL execution error masking and telemetry

**Out of scope**

- Transport-layer TLS configuration — see [API Gateway Security](api-gateway-security.md)
- REST HTTP status code handling — see [REST API Security](rest-api-security.md)
- Machine-to-machine authentication tokens — covered in API Authentication

## 3. Applicability

This checklist applies to all GraphQL servers, federated GraphQL gateways (Apollo Federation,
Schema Stitching), and GraphQL-enabled backends deployed across production and pre-production
environments.

## 4. Prerequisites

- **Access required:** GraphQL schema definitions (SDL), server configuration files, resolver
  implementations, and gateway query validation rules.
- **Permissions:** Read access to source code and network query access to non-production GraphQL endpoints.
- **Preparation:** Obtain current schema files and identify all external and internal GraphQL endpoints.
- **Authorisation:** Active testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Passive checks (schema review, configuration review) carry zero operational risk.
- Active depth and complexity testing sends computationally intensive queries and must never be run
  against production instances without an approved maintenance window.

## 5. Security Checklist

### API-GRAPHQL-001 Query Depth Limiting Is Enforced

- **Requirement:** The GraphQL server MUST enforce a maximum query depth limit (typically between 5 and 7 levels)
  that terminates AST validation before query execution if the nesting depth exceeds the configured threshold.
- **Security Objective:** Prevent recursive relationship traversals from triggering resource exhaustion, thread
  starvation, or database crash conditions.
- **Risk:** Without depth limiting, an attacker can submit an exponentially nested query
  (e.g., `user { friends { friends { friends ... } } }`) that forces the server to generate millions of nested database queries,
  resulting in denial of service.
- **Applicability:** All GraphQL endpoints across all environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the GraphQL server configuration for active depth-limiting middleware (e.g., `graphql-depth-limit`).
  2. Send a query structured with nesting depth exceeding the configured policy threshold (e.g., 10 levels deep).
  3. Verify that the GraphQL engine rejects the query during the validation phase with an error indicating depth violation
     and executes zero backend resolvers.
- **Expected Result:** Deeply nested queries are rejected during validation before resolver execution.
- **Evidence:** Server middleware configuration and automated test output confirming rejection of deep queries.
- **Remediation:** Implement a query depth-limiting rule within the GraphQL validation pipeline before the execution phase.
- **References:** OWASP ASVS v5.0.0, V4.3.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API4:2023 — <https://api-security.owasp.org/>

### API-GRAPHQL-002 Query Complexity and Cost Analysis Are Enforced

- **Requirement:** The GraphQL server MUST analyze the computational cost of each incoming query prior to execution.
  Cost calculation algorithms MUST assign weights to individual fields, list types, and pagination arguments (e.g.,
  `first` or `limit`). Queries exceeding a defined maximum cost threshold MUST be rejected with a descriptive client error.
- **Security Objective:** Prevent resource exhaustion caused by wide, un-nested queries or massive pagination requests.
- **Risk:** Attackers can craft broad, multi-field queries requesting large collections of expensive fields simultaneously,
  saturating database connection pools without violating simple depth limits.
- **Applicability:** All GraphQL endpoints handling dynamic queries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review cost-analysis configuration files for field complexity weighting and pagination multipliers.
  2. Send a query requesting multiple high-cost fields or unbounded collection sizes that exceed the maximum cost ceiling.
  3. Verify that the server rejects the request during validation with an error indicating complexity threshold exceeded.
  4. Confirm that backend databases receive zero query load from the rejected request.
- **Expected Result:** Queries exceeding computational complexity limits are rejected before execution.
- **Evidence:** Complexity analysis middleware rules and test logs capturing complexity rejection errors.
- **Remediation:** Integrate complexity validation middleware (e.g., `graphql-cost-analysis` or `graphql-query-complexity`)
  and assign appropriate weights based on backend database query cost.
- **References:** OWASP ASVS v5.0.0, V4.3.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API4:2023 — <https://api-security.owasp.org/>

### API-GRAPHQL-003 Schema Introspection Is Restricted Based on Context

- **Requirement:** Schema introspection queries (targeting `__schema` and `__type` meta-fields) MUST be disabled
  in production environments for internal, private, and first-party application backends. For public developer-facing
  APIs where introspection is intentionally permitted for tooling and documentation, introspection access MUST be
  explicitly documented and monitored. Interactive development interfaces (such as GraphiQL, Apollo Studio Sandbox, or
  GraphQL Playground) MUST NOT be accessible in production without administrative authentication. Disabling introspection
  is an anti-reconnaissance defense and MUST NOT be treated as a substitute for field-level authentication or authorization.
- **Security Objective:** Minimize reconnaissance attack surfaces by preventing automated extraction of internal schema
  graphs, unreleased mutations, and deprecated data types, while ensuring access control is never dependent on schema obscurity.
- **Risk:** Unrestricted introspection allows automated tooling to map an entire data graph instantly, revealing internal
  administrative operations, undocumented relationships, and sensitive entity types. Treating disabled introspection as
  security-by-obscurity leaves unprotected backend resolvers vulnerable to direct targeted queries.
- **Applicability:** All GraphQL endpoints across production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Determine the documented classification of the GraphQL endpoint (internal/private backend vs public developer platform).
  2. For internal or first-party backends: send an introspection query (`{ __schema { types { name } } }`) and verify that
     the engine rejects the query with an introspection-disabled validation error.
  3. For public developer APIs where introspection is allowed: verify that all sensitive and administrative fields enforce
     independent resolver authorization regardless of schema visibility.
  4. Attempt to access interactive playground interfaces (`/graphql`, `/graphiql`, `/playground`) without credentials and
     verify that unauthenticated access is denied.
- **Expected Result:** Introspection is disabled for private/internal backends, interactive playgrounds are disabled in production,
  and field authorization operates independently of schema visibility.
- **Evidence:** Automated test results showing introspection rejection (or justified public API policy) and playground response captures.
- **Remediation:** Configure server initialization options to disable introspection in production (e.g., `introspection: false`
  in Apollo Server or GraphQL Yoga) and enforce field-level authorization resolvers globally.
- **References:** OWASP ASVS v5.0.0, V4.3.2 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API9:2023 — <https://api-security.owasp.org/>

### API-GRAPHQL-004 Query Batching Abuse and Rate Limiting Are Enforced

- **Requirement:** The GraphQL server MUST either disable array-based HTTP batching or enforce strict limits on the
  maximum number of batched queries allowed in a single HTTP request (e.g., maximum 5 queries) — amount limiting applied
  at the operation level. When batching is enabled, each sub-query MUST be counted individually against the client's
  rate-limiting quota and query-cost budget.
- **Security Objective:** Prevent batching attacks used to bypass perimeter rate limits, perform parallel brute-force
  guessing, or execute Denial of Service attacks.
- **Risk:** Attackers can send a single HTTP POST request containing an array of hundreds of identical login or token-validation
  mutations, bypassing standard IP-based HTTP rate limits that only track individual HTTP requests.
- **Applicability:** All GraphQL HTTP endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect server configuration to determine whether HTTP request batching is permitted.
  2. Send an HTTP request containing a JSON array of 50 query objects to the GraphQL endpoint.
  3. Verify that the server either rejects the batched request entirely or enforces a strict batch size limit.
  4. Verify that each operation in a permitted batch decrements the client's rate-limiting bucket.
- **Expected Result:** Batched queries exceeding limits are rejected, and permitted batches decrement rate limits proportionally.
- **Evidence:** Server configuration files and automated security testing logs.
- **Remediation:** Disable HTTP batching middleware unless explicitly required by mobile clients; if required, enforce a
  strict batch cap and integrate batch unwinding into the rate limiter.
- **References:** OWASP ASVS v5.0.0, V4.3.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API4:2023 — <https://api-security.owasp.org/>

### API-GRAPHQL-005 Field-Level and Directive-Based Authorization Are Enforced

- **Requirement:** Authorization checks MUST be enforced at the resolver level for individual fields or via declarative
  schema directives (e.g., `@auth(requires: ROLE)`). Access control decisions MUST NOT rely solely on the top-level
  query or mutation name.
- **Security Objective:** Prevent unauthorized access to sensitive fields accessed via nested relationships or alternative
  graph paths.
- **Risk:** A client authorized to query a top-level `User` entity may traverse into nested fields
  (e.g., `user { paymentMethods { cardNumber } }`) that should require elevated privileges, resulting in privilege escalation
  if authorization is only checked at the root.
- **Applicability:** All GraphQL types and fields exposing restricted or sensitive data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify schema fields classified as sensitive or requiring specific privileges.
  2. Inspect resolver implementations and schema directives to verify that authorization logic executes on the field resolver.
  3. Execute a query with an authenticated low-privilege user requesting restricted fields nested under permitted types.
  4. Verify that the server returns `null` for the unauthorized field (with an error in the `errors` array) while resolving
     authorized fields.
- **Expected Result:** Unauthorized fields return `null` and an error; access control is enforced consistently at every field level.
- **Evidence:** Schema definitions showing directive declarations and resolver source code verifying authorization checks.
- **Remediation:** Implement field-level authorization middleware (such as `graphql-shield`) or schema directives to enforce
  access rules on every protected field.
- **References:** OWASP ASVS v5.0.0, V8.3.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GRAPHQL-006 Query Alias and Circular Reference Mitigation Are Enforced

- **Requirement:** The GraphQL server MUST restrict the maximum number of field aliases permitted within a single query
  (e.g., maximum 20 aliases per query) to prevent alias-based resource exhaustion and amplification attacks.
- **Security Objective:** Prevent attackers from bypassing query complexity and rate limits by duplicating the same expensive
  field hundreds of times using distinct alias names in a single query.
- **Risk:** A query that repeats an expensive operation 500 times using different aliases (`a1: expensiveQuery, a2: expensiveQuery ...`)
  can overwhelm backend databases while presenting a low apparent query depth.
- **Applicability:** All GraphQL endpoints handling dynamic queries.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect query validation rules for alias count limits.
  2. Send a query containing 50 aliases of a field in a single operation.
  3. Verify that the GraphQL engine rejects the query during validation due to excessive alias count.
- **Expected Result:** Queries with alias counts exceeding the configured limit are rejected during validation.
- **Evidence:** Automated test logs capturing rejection of high-alias queries and validator configuration.
- **Remediation:** Add an alias validation rule to the GraphQL AST validation pipeline that counts `Alias` nodes and rejects
  queries exceeding the threshold.
- **References:** OWASP ASVS v5.0.0, V4.3.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API4:2023 — <https://api-security.owasp.org/>

### API-GRAPHQL-007 GraphQL Execution Errors Are Masked in Production

- **Requirement:** In production environments, the `errors` array returned by the GraphQL server MUST provide sanitized,
  generic error messages and codes. Database exceptions, internal ORM traces, internal microservice hostnames, and stack
  traces MUST NOT be returned in the `extensions` or `message` fields of the error payload.
- **Security Objective:** Prevent technical information disclosure that aids reconnaissance and vulnerability exploitation.
- **Risk:** Detailed resolver error messages disclose database connection strings, table structures, internal network
  topologies, and third-party library versions to potential attackers.
- **Applicability:** All production GraphQL error handling configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Submit invalid inputs designed to trigger database constraint errors or resolver runtime exceptions.
  2. Inspect the response payload: review the `errors` array structure and the `extensions` dictionary.
  3. Verify that only a high-level error code (e.g., `INTERNAL_SERVER_ERROR`) is returned, without stack traces or SQL details.
  4. Confirm that detailed error information is recorded in internal server log files with a correlation ID.
- **Expected Result:** Client responses contain sanitized error messages; technical details are restricted to internal logs.
- **Evidence:** HTTP response captures from error testing and server logging configurations.
- **Remediation:** Configure the `formatError` hook in the GraphQL server to mask internal exception messages in production.
- **References:** OWASP ASVS v5.0.0, V16.5.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-GRAPHQL-001 | Query Depth Limiting Is Enforced | Required | NOT-TESTED | | | | |
| API-GRAPHQL-002 | Query Complexity and Cost Analysis Are Enforced | Required | NOT-TESTED | | | | |
| API-GRAPHQL-003 | Schema Introspection Is Restricted Based on Context | Required | NOT-TESTED | | | | |
| API-GRAPHQL-004 | Query Batching Abuse and Rate Limiting Are Enforced | Required | NOT-TESTED | | | | |
| API-GRAPHQL-005 | Field-Level and Directive-Based Authorization Are Enforced | Required | NOT-TESTED | | | | |
| API-GRAPHQL-006 | Query Alias and Circular Reference Mitigation Are Enforced | Recommended | NOT-TESTED | | | | |
| API-GRAPHQL-007 | GraphQL Execution Errors Are Masked in Production | Required | NOT-TESTED | | | | |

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
