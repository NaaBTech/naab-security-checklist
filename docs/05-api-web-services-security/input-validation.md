# API Input Validation Security Checklist

## Metadata

- **Checklist ID:** API-INPUT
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

Input validation is the foundational security defense for application programming interfaces, ensuring that all data received across
untrusted network boundaries conforms strictly to expected syntactic, structural, and semantic requirements before application business
logic processes it. Modern APIs consume complex structured data formats—principally JSON, XML, Protocol Buffers, and multipart
form data—which introduce rich attack surfaces when parsers and application layers process malformed, deeply nested, oversized, or
type-mismatched input.

A defense-in-depth API input validation architecture implements contract-first, schema-driven validation at the API boundary,
enforcing explicit constraints on media types, character encodings, payload sizes, object recursion depth, array lengths, and data
types. By rejecting non-conforming requests at the ingress gateway or framework middleware layer, organizations prevent memory
exhaustion, algorithmic denial-of-service, buffer manipulation, parser confusion, and downstream injection flaws.

This checklist defines mandatory and recommended security controls for validating, parsing, and constraining incoming API request
data. It maps directly to OWASP API Security Top 10 (2023) API4:2023 (Unrestricted Resource Consumption) and API8:2023 (Security
Misconfiguration), as well as OWASP ASVS v5.0.0 and OpenAPI Initiative specifications.

## 2. Scope

**In scope**

- Machine-readable contract enforcement using OpenAPI 3.x and JSON Schema specifications.
- Content-Type and character set whitelisting and HTTP 415 rejection.
- Request payload and header size limits (`Content-Length` enforcement) to prevent memory exhaustion.
- Explicit property data typing, numerical range boundaries, string lengths, and regex constraints.
- Canonicalization, Unicode normalization, and single-pass decoding.
- Structural recursion depth bounds and array collection size limits.
- Secure deserialization parser hardening against injection and resource depletion.

**Out of scope**

- Broken Object Property Level Authorization (BOPLA / Mass Assignment) and response output filtering are owned exclusively
- by [`output-filtering.md`](output-filtering.md). Injection mitigations for SQL, OS commands, and server-side templates are covered in
- Domain 04 (`WEB-SQLI`, `WEB-CMDTEMPL`).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

API input validation requires a systematic, multi-stage inspection pipeline:

1. **Transport and Header Gatekeeping:** The API gateway or reverse proxy inspects the HTTP request envelope, verifying that
   `Content-Type` strictly matches accepted MIME types (e.g., `application/json`), `Content-Length` falls within allowable thresholds,
   and headers do not exceed buffer boundaries.
2. **Canonicalization:** Raw bytes and encoded characters are decoded and normalized (e.g., Unicode NFC/NFKC) exactly once into a
   canonical representation before syntactic inspection occurs.
3. **Contract and Schema Validation:** The normalized payload is validated against an authoritative machine-readable contract (e.g.,
   OpenAPI 3.1 or JSON Schema). Requests with extra unrecognized properties, missing required fields, or type deviations are rejected.
4. **Boundary and Structural Constraints:** Parsers enforce upper bounds on JSON/XML nesting depth and array item counts to mitigate
   stack exhaustion and quadratic parsing attacks.
5. **Safe Deserialization:** Object deserializers are restricted to safe types, disabling dynamic polymorphic class instantiation and
   external entity resolution.

## 4. Prerequisites

- **Access required:** Read access to API gateway definitions, service configuration,
  authentication/validation middleware, and OpenAPI/GraphQL schemas.
- **Permissions:** Read-only access to staging or test API endpoints and configuration repositories.
- **Preparation:** Confirm endpoint inventory and coordinate test traffic windows with API service
  owners.
- **Authorisation:** Verification must be executed by, or with written authorization of, the API and
  platform owners within agreed scope.

Assessing API input validation requires automated fuzzing, contract auditing, and negative payload injection:

- **Schema Conformance Testing:** Replay valid API requests with modified fields (negative integers, oversized strings, invalid types,
  missing required keys) to confirm immediate boundary rejection with HTTP `400 Bad Request`.
- **Media Type Probing:** Submit requests with altered, unsupported, or empty `Content-Type` headers to verify consistent HTTP `415`
  rejection across all endpoints.
- **Payload Bounding Verification:** Transmit requests with artificially large bodies exceeding configured limits to confirm that the
  gateway terminates the connection with HTTP `413 Content Too Large` without buffering the entire stream.
- **Deep Nesting and DoS Probing:** Transmit payloads with 50+ levels of nested objects or million-item arrays to confirm that parser
  depth limits abort processing without CPU or memory spikes.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### API-INPUT-001 Machine-Readable Contract and Schema-First Validation

- **Requirement:** Every API endpoint MUST validate all incoming request parameters (path parameters, query parameters, headers, and
  request bodies) against an authoritative, machine-readable schema contract (e.g., OpenAPI 3.x or JSON Schema). Validation MUST be
  enforced at the API gateway or framework middleware layer before request execution reaching application business logic. Any request
  violating the schema structure, missing mandatory fields, or supplying data of an incorrect type MUST be rejected immediately with
  HTTP `400 Bad Request` and a standardized error description.
- **Security Objective:** Guarantee that only syntactically and structurally conforming data reaches application logic, eliminating
  unhandled exceptions and input-driven attack vectors.
- **Risk:** Without automated schema validation, undocumented or malformed parameters bypass basic checks, reaching backend controllers
  where they cause runtime crashes, unexpected logic branches, or type-confusion vulnerabilities.
- **Applicability:** All public, partner, and internal RESTful and HTTP APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API deployment architecture to confirm automated schema validation middleware is enabled.
  2. Send a valid request and verify that HTTP 200/201 is returned.
  3. Send a request with a required schema field omitted and confirm rejection with HTTP `400 Bad Request`.
  4. Send a request supplying an array where a string is defined, or an invalid enum value, and confirm HTTP 400 rejection.
  5. Verify that the response error payload identifies the validation failure without exposing internal system details.
- **Expected Result:** Requests with schema deviations are rejected at the gateway or middleware layer with HTTP 400.
- **Evidence:** Automated contract testing logs and gateway schema validation policy configurations.
- **Remediation:** Integrate schema validation middleware (e.g., express-openapi-validator, fastify schema, or gateway plugins) that
  validates live requests against published OpenAPI specifications.
- **References:** OpenAPI Specification v3.1.0 — <https://spec.openapis.org/oas/v3.1.0>; JSON Schema
  Specification — <https://json-schema.org/>; OWASP ASVS v5.0.0, V2.1.1, V2.2.2 — <https://asvs.owasp.org/>

### API-INPUT-002 Strict Content-Type and Encoding Validation

- **Requirement:** API endpoints MUST validate the `Content-Type` request header against an explicit, strict allowlist of accepted
  MIME types (e.g., `application/json` or `application/problem+json`). Requests with missing, unrecognized, or unsupported media types
  MUST be rejected immediately with HTTP `415 Unsupported Media Type`. APIs MUST require character encoding to be UTF-8 and MUST
  reject requests specifying unsupported, legacy, or ambiguous character encodings (e.g., UTF-7, ISO-8859-1) prone to encoding evasion.
- **Security Objective:** Prevent parser confusion, content-sniffing exploits, and cross-site request forgery bypasses enabled by
  accepting arbitrary or ambiguous media types.
- **Risk:** If an API endpoint parses request bodies without verifying `Content-Type`, attackers can submit `text/plain` or
  `application/x-www-form-urlencoded` payloads that bypass CORS preflight checks while tricking parsers into processing malformed data.
- **Applicability:** All HTTP API endpoints that consume a request message body.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an API request containing a valid JSON body but with `Content-Type: application/xml` or `text/plain`.
  2. Verify that the endpoint returns HTTP `415 Unsupported Media Type` and does not process the request body.
  3. Send an API request omitting the `Content-Type` header entirely and verify rejection with HTTP 415.
  4. Send a request specifying `Content-Type: application/json; charset=utf-7` and verify rejection.
  5. Send a valid request with `Content-Type: application/json; charset=utf-8` and confirm successful processing.
- **Expected Result:** Only strictly whitelisted media types with UTF-8 character encoding are accepted; all others receive HTTP 415.
- **Evidence:** HTTP transcripts demonstrating consistent 415 responses for invalid, missing, and non-UTF-8 Content-Type headers.
- **Remediation:** Configure API routing middleware to enforce strict Content-Type checking before body parsing, returning HTTP 415
  when the header does not match approved types.
- **References:** OWASP ASVS v5.0.0, V4.1.1, V1.1.1 — <https://asvs.owasp.org/>; IETF RFC 9110,
  Section 15.5.16 — <https://www.rfc-editor.org/info/rfc9110>

### API-INPUT-003 Request Payload Size and Header Bounding

- **Requirement:** API gateways and web servers MUST enforce strict upper bounds on maximum request body size (`Content-Length`) and
  individual HTTP header lengths. The body size limit MUST be tuned to the minimum required for normal business operations (e.g.,
  maximum 100 KB for standard JSON payloads, with distinct, isolated limits for dedicated file upload routes). Requests exceeding the
  maximum allowed size MUST be terminated immediately with HTTP `413 Content Too Large` (or `431 Request Header Fields Too Large` for
  excessive headers) without reading or buffering the entire stream into application memory.
- **Security Objective:** Prevent memory exhaustion, denial-of-service, and resource depletion caused by oversized incoming payloads
  and header flooding attacks.
- **Risk:** Without payload limits, an attacker can transmit multi-gigabyte JSON files or endless HTTP headers, causing API server
  workers to allocate excessive RAM, triggering out-of-memory (OOM) crashes and service outages.
- **Applicability:** All API gateways, reverse proxies, and backend web application servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send a request with a payload size slightly below the configured threshold and confirm successful processing.
  2. Send a request with a payload size exceeding the threshold by 1 KB.
  3. Verify that the gateway terminates the connection immediately with HTTP `413 Content Too Large`.
  4. Verify that server memory usage remains flat during the rejection of oversized payloads.
  5. Send a request with an oversized header (e.g., 64 KB cookie) and confirm rejection with HTTP `431`.
- **Expected Result:** Oversized payloads and headers are rejected early at the perimeter with HTTP 413 or 431 before memory allocation.
- **Evidence:** Automated test logs showing HTTP 413/431 responses and web server configuration files (e.g., `client_max_body_size`).
- **Remediation:** Configure reverse proxies (e.g., NGINX `client_max_body_size 1m`) and framework body parsers (e.g., Express
  `express.json({ limit: '100kb' })`) with restrictive maximum size limits.
- **References:** OWASP ASVS v5.0.0, V4.2.2, V5.2.4 — <https://asvs.owasp.org/>; IETF RFC 9110,
  Section 15.5.14 — <https://www.rfc-editor.org/info/rfc9110>; IETF RFC 6585, Section 5 —
  <https://www.rfc-editor.org/info/rfc6585>

### API-INPUT-004 Data Type, Range, Format, and Regex Constraints

- **Requirement:** Schema contracts and validation logic MUST define explicit constraints for every incoming property, including
  exact primitive types (string, integer, number, boolean), allowed value enums, minimum and maximum numerical boundaries, string
  length limits (min/max characters), and restrictive regular expressions for structured data (e.g., UUIDs, ISO 8601 timestamps,
  email addresses, telephone numbers). Free-form, unbounded strings and unbounded integer values MUST NOT be accepted.
- **Security Objective:** Ensure incoming parameters adhere to strict mathematical and syntactic boundaries, preventing buffer issues,
  integer overflow, format-string anomalies, and arbitrary string injection.
- **Risk:** Accepting unconstrained string fields enables Cross-Site Scripting (XSS), SQL injection, and database column truncation
  flaws. Unbounded integers can cause integer overflow, underflow, or arithmetic wrap-around errors in financial calculations.
- **Applicability:** All API schema models and data validation controllers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect OpenAPI contract definitions for every endpoint to verify that all properties specify explicit types, lengths, and formats.
  2. Send an API request containing a negative integer for a quantity field expecting a positive value and confirm rejection.
  3. Send an API request containing an integer exceeding 64-bit maximum values and confirm rejection.
  4. Send an API request containing a 5,000-character string in a name field constrained to 50 characters and confirm HTTP 400 rejection.
  5. Send malformed UUIDs or invalid date strings to constrained fields and verify rejection.
- **Expected Result:** Out-of-range, oversized, or malformed data values are rejected with HTTP 400.
- **Evidence:** OpenAPI specification files demonstrating property constraints and test execution transcripts.
- **Remediation:** Enhance OpenAPI/JSON Schema contracts by adding `minLength`, `maxLength`, `minimum`, `maximum`, `pattern`, and
  `enum` constraints to all schema properties.
- **References:** OpenAPI Specification v3.1.0 — <https://spec.openapis.org/oas/v3.1.0>; OWASP ASVS v5.0.0,
  V2.2.1, V1.4.2 — <https://asvs.owasp.org/>

### API-INPUT-005 Canonicalization and Unicode Normalization

- **Requirement:** All incoming textual input MUST be decoded, unescaped, and normalized into a canonical representation (e.g., Unicode
  Normalization Form C (NFC) or NFKC) exactly once at the entry boundary before input validation and authorization checks are performed.
  Applications MUST NOT perform double-decoding or multiple unescaping passes. If input contains malformed Unicode byte sequences,
  overlong UTF-8 encodings, or illegal control characters (e.g., null bytes `%00`), the request MUST be rejected immediately with HTTP 400.
- **Security Objective:** Eliminate filter evasion, signature bypass, and directory traversal vulnerabilities caused by encoding
  discrepancies, overlong encodings, and Unicode homoglyphs.
- **Risk:** If validation occurs before decoding, or if an application decodes input multiple times, an attacker can submit double-encoded
  traversal sequences (e.g., `%252e%252e%252f`) or overlong UTF-8 sequences that bypass validation rules and execute malicious paths.
- **Applicability:** All API input processing pipelines handling string and URI parameters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an API request containing double-URL-encoded characters (e.g., `%252e%252e%252f`) in path or query parameters.
  2. Verify that the application does not decode the sequence into raw `../` path traversal tokens.
  3. Send requests containing embedded null bytes (`%00` or `\u0000`) and verify rejection with HTTP 400.
  4. Send strings with diverse Unicode representations (e.g., full-width characters) and verify that normalization occurs before checks.
- **Expected Result:** Input is canonicalized once, illegal sequences and null bytes are rejected, and double-decoding is prevented.
- **Evidence:** Automated fuzzing test transcripts testing overlong UTF-8, null byte, and double-encoding patterns.
- **Remediation:** Configure web framework decoders to parse input in a single pass, apply standard Unicode normalization libraries
  (e.g., Python `unicodedata.normalize('NFC', text)`), and explicitly reject null characters.
- **References:** OWASP ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/>; IETF RFC 3986 —
  <https://www.rfc-editor.org/info/rfc3986>

### API-INPUT-006 Structural Recursion Depth and Collection Limits

- **Requirement:** JSON and XML parsers utilized by the API platform MUST enforce strict upper bounds on structural recursion depth
  (e.g., maximum object nesting depth of 10) and array collection element counts (e.g., maximum 100 items per array). Incoming requests
  exceeding these structural boundaries MUST be aborted during parsing and rejected with HTTP `400 Bad Request` prior to object mapping.
- **Security Objective:** Protect API parsers against algorithmic complexity attacks, stack overflow crashes, and memory exhaustion
  triggered by maliciously deep or excessively broad data structures.
- **Risk:** An attacker can craft a minuscule payload (under 10 KB) consisting of 5,000 deeply nested open brackets (`{"a":{"a":...}}`),
  causing recursive parsers to exhaust thread call stacks, resulting in stack overflow crashes and server process termination.
- **Applicability:** All API parsers processing hierarchical data formats (JSON, XML, YAML).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send a syntactically valid JSON payload containing 50 levels of nested objects to a target API endpoint.
  2. Verify that the parser rejects the request with HTTP `400 Bad Request` due to excessive nesting depth.
  3. Verify that the server process does not experience a stack overflow crash or thread abort.
  4. Send a payload containing an array with 10,000 items to an endpoint expecting a small list.
  5. Verify that the request is rejected with HTTP 400 based on array length limits.
- **Expected Result:** Deeply nested payloads and massive arrays are intercepted by parser depth limits and rejected with HTTP 400.
- **Evidence:** Automated parser stress-test logs demonstrating safe rejection of deep structures without memory or thread degradation.
- **Remediation:** Configure parser options with strict depth limits (e.g., Jackson `StreamReadConstraints.builder().maxNestingDepth(10)`
  or custom JSON parsing middleware with depth constraints).
- **References:** OWASP API Security Top 10 (2023), API4:2023 — <https://api-security.owasp.org/>; OWASP
  ASVS v5.0.0, V15.1.3, V15.2.2 — <https://asvs.owasp.org/>

### API-INPUT-007 Safe Deserialization and Parser Hardening

- **Requirement:** API frameworks and microservices MUST configure all serialization and deserialization libraries to use safe, hardened
  operating modes. The use of native language object serialization mechanisms (such as Python `pickle`, Java native object serialization,
  or PHP `unserialize`) across API boundaries MUST be strictly prohibited. For JSON and XML processing, polymorphic type deserialization
  (e.g., Jackson default typing or `@JsonTypeInfo` without strict whitelisting) MUST be disabled, and XML parsers MUST disable external
  entity (XXE) and external DTD processing entirely.
- **Security Objective:** Eliminate Remote Code Execution (RCE), arbitrary class instantiation, and Server-Side Request Forgery (SSRF)
  flaws stemming from unsafe object deserialization.
- **Risk:** Unsafe deserializers instantiate arbitrary classes based on metadata embedded in payloads (e.g., gadget chains in Java or
  Python), allowing attackers to achieve remote code execution on the underlying server.
- **Applicability:** All API backend services parsing structured objects.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Perform static code analysis on API backend source repositories to audit serialization libraries and parser configuration settings.
  2. Verify that native serialization functions (e.g., `pickle.loads`, `readObject`) are completely absent from API controllers.
  3. Send an XML payload containing an inline DTD and `<!ENTITY>` external reference to XML-accepting endpoints.
  4. Verify that the XML parser rejects external entities and does not perform outbound network requests.
  5. Verify that JSON deserializers do not resolve arbitrary class names from payload properties (e.g., `@class` or `type`).
- **Expected Result:** Deserialization is strictly typed; native serialization, polymorphic class resolution, and XXE are disabled.
- **Evidence:** Static code analysis reports, parser configuration code snippets, and automated XXE test transcripts.
- **Remediation:** Disable polymorphic typing in JSON parsers, configure XML parsers with `FEATURE_SECURE_PROCESSING`, and use safe,
  data-only serialization formats like standard JSON, Protocol Buffers, or Avro.
- **References:** OWASP ASVS v5.0.0, V1.5.1, V1.5.2, V1.5.3 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-INPUT-001 | Machine-Readable Contract and Schema-First Validation | Required | NOT-TESTED | | | | |
| API-INPUT-002 | Strict Content-Type and Encoding Validation | Required | NOT-TESTED | | | | |
| API-INPUT-003 | Request Payload Size and Header Bounding | Required | NOT-TESTED | | | | |
| API-INPUT-004 | Data Type, Range, Format, and Regex Constraints | Required | NOT-TESTED | | | | |
| API-INPUT-005 | Canonicalization and Unicode Normalization | Required | NOT-TESTED | | | | |
| API-INPUT-006 | Structural Recursion Depth and Collection Limits | Required | NOT-TESTED | | | | |
| API-INPUT-007 | Safe Deserialization and Parser Hardening | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- OpenAPI Specification (3.1.0) — <https://spec.openapis.org/oas/v3.1.0> — Apache-2.0
- JSON Schema Specification (2020-12) — <https://json-schema.org/> — BSD-style
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- IETF HTTP Semantics (RFC 9110) — <https://www.rfc-editor.org/info/rfc9110> — IETF-TRUST-LEGAL
- IETF Additional HTTP Status Codes (RFC 6585) (RFC 6585) — <https://www.rfc-editor.org/info/rfc6585> — IETF
  Trust Legal Provisions
- IETF URI Generic Syntax (RFC 3986) — <https://www.rfc-editor.org/info/rfc3986> — IETF-TRUST-LEGAL
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
