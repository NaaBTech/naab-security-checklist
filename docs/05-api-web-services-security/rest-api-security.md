# REST API Security

## Metadata

- **Checklist ID:** API-REST
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every REST API in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

REST APIs are the foundational integration mechanism for web, mobile, and microservice
architectures. Unlike traditional web applications, REST services are consumed programmatically
and expose direct data operations over HTTP. This checklist specifies security requirements
for HTTP verb semantics, content negotiation, URI design, error handling, caching, and CORS
policies to prevent data leakage and operational compromise.

## 2. Scope

**In scope**

- HTTP verb semantics and idempotency enforcement
- Content-Type negotiation and strict request deserialization
- URI structure and sensitive parameter protection
- HTTP status code semantics and error sanitization
- API-level Cross-Origin Resource Sharing (CORS) configuration
- API security headers and MIME-sniffing protection
- Response caching directives for sensitive data

**Out of scope**

- API Gateway routing and reverse proxy topology — see [API Gateway Security](api-gateway-security.md)
- Request payload schema validation and size limits — covered in API Input Validation
- Object-level authorization checks — covered in Broken Object Level Authorization (BOLA)
- Token and credential mechanics — covered in API Authentication and OAuth 2.0 Security

## 3. Applicability

This checklist applies to all HTTP/RESTful application programming interfaces deployed across
production, staging, and internal environments. Public-facing endpoints and internal service-to-service
endpoints must satisfy all Required controls.

## 4. Prerequisites

- **Access required:** API specification documentation (OpenAPI/Swagger), API gateway configuration,
  source code routing controllers, and non-production testing endpoints.
- **Permissions:** Read access to API source repositories and network-level query access to API endpoints.
- **Preparation:** Obtain current API route inventory and active API schemas.
- **Authorisation:** Active testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Passive checks (configuration and code reviews) carry zero operational risk.
- Active verification involves sending malformed headers, unexpected HTTP verbs, and OPTIONS preflight
  requests; these are non-disruptive when conducted against authorized testing environments.

## 5. Security Checklist

### API-REST-001 Standard HTTP Method Semantics Are Enforced

- **Requirement:** The API strictly enforces standard HTTP method semantics per RFC 9110: `GET`, `HEAD`,
  and `OPTIONS` requests MUST be safe and idempotent, producing no side effects or state modifications on the
  server. Modification operations MUST require state-changing methods (`POST`, `PUT`, `PATCH`, or `DELETE`).
  The diagnostic method `TRACE` MUST be disabled server-wide to prevent Cross-Site Tracing (XST).
  Recognized HTTP methods not permitted on a specific route MUST be rejected with HTTP `405 Method Not Allowed`
  accompanied by an `Allow` header listing permitted verbs. Unrecognized or unimplemented HTTP methods MUST be
  rejected with HTTP `501 Not Implemented`.
- **Security Objective:** Prevent state manipulation via pre-fetching, browser caching, or search engine
  crawlers, prevent Cross-Site Tracing credential theft, and prevent unhandled method execution.
- **Risk:** If state modification is permitted on `GET` requests, attackers can trigger unauthorized state changes
  via simple image tags or links. Enabling `TRACE` allows attackers to reflect sensitive authentication headers
  and cookies via cross-site scripting.
- **Applicability:** Every REST API route in the estate.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect routing configurations and controller annotations across all API endpoints.
  2. Send a `GET` request to endpoints responsible for creation, update, or deletion operations and verify that no
     state change occurs.
  3. Send a `TRACE` request to representative endpoints and verify that the server rejects the request with HTTP
     `405 Method Not Allowed` or `501 Not Implemented`.
  4. Send a recognized but disallowed verb (e.g., `DELETE` on a read-only collection) and verify that the response
     is HTTP `405 Method Not Allowed` with an `Allow` header listing valid verbs.
  5. Send an arbitrary or unrecognized verb (e.g., `CUSTOMMETHOD`) and verify that the server returns HTTP `501 Not Implemented`
     or HTTP `405 Method Not Allowed`.
- **Expected Result:** Safe methods never modify server state, `TRACE` is disabled, disallowed methods return HTTP 405 with
  an `Allow` header, and unimplemented verbs return HTTP 501.
- **Evidence:** Routing source definitions and automated HTTP test execution logs showing 405 and 501 responses.
- **Remediation:** Configure API routers and web servers to disable the `TRACE` verb, map endpoints strictly to intended
  verbs, emit HTTP 405 with `Allow` for unsupported route verbs, and return HTTP 501 for unrecognized methods.
- **References:** IETF RFC 9110, Section 9 and Section 15 — <https://www.rfc-editor.org/info/rfc9110>;
  OWASP ASVS v5.0.0, V4.1.4 — <https://asvs.owasp.org/>

### API-REST-002 Content-Type and Media Negotiation Are Strictly Enforced

- **Requirement:** The API strictly verifies incoming request `Content-Type` headers and client `Accept` negotiation
  headers. Requests containing a payload with an unexpected or unhandled media type MUST be rejected with HTTP status code
  `415 Unsupported Media Type`. For requests expecting JSON, the server MUST require `application/json` (or vendor JSON
  media types). Conversely, if the client request specifies an `Accept` header that cannot be fulfilled by the server,
  the API MUST reject the request with HTTP status code `406 Not Acceptable`. Every API response containing a body MUST
  explicitly declare a `Content-Type` header specifying the exact MIME type and character encoding.
- **Security Objective:** Prevent content-confusion attacks, unexpected parser execution, CSRF bypasses via simple form
  types, and content mismatch disclosures.
- **Risk:** Accepting arbitrary `Content-Type` headers permits attackers to submit `application/x-www-form-urlencoded`
  or `text/plain` requests from standard web browsers without triggering CORS preflights. Failing to enforce `Accept`
  negotiation can result in unexpected data formats or unescaped representations being returned.
- **Applicability:** All API endpoints accepting or returning body payloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an HTTP request with a JSON body but omitting the `Content-Type` header to a write endpoint.
  2. Send an HTTP request with `Content-Type: application/x-www-form-urlencoded` containing JSON to the endpoint.
  3. Verify that the server rejects both requests with HTTP `415 Unsupported Media Type`.
  4. Send an HTTP `GET` request specifying an unsupported representation in the `Accept` header (e.g., `Accept: application/xml`
     on a JSON-only endpoint).
  5. Verify that the server rejects the request with HTTP `406 Not Acceptable` or defaults strictly to the canonical format.
  6. Send a valid request and inspect the response headers to ensure `Content-Type` is explicitly set with an accurate
     MIME type and charset.
- **Expected Result:** Unsupported request payload formats return HTTP 415, unfulfillable `Accept` headers return HTTP 406,
  and all valid responses declare explicit `Content-Type`.
- **Evidence:** Test harness output showing 415 and 406 responses for content negotiation failures and response header captures.
- **Remediation:** Implement framework middleware that inspects `Content-Type` on write requests (returning 415 on mismatch),
  validates `Accept` headers (returning 406 on unfulfillable requests), and sets default response content-type headers globally.
- **References:** IETF RFC 9110, Section 8.3 and Section 12.5 — <https://www.rfc-editor.org/info/rfc9110>;
  OWASP ASVS v5.0.0, V4.1.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API8:2023 — <https://api-security.owasp.org/>

### API-REST-003 Sensitive Data Is Excluded from URI Paths and Query Parameters

- **Requirement:** Sensitive data — including authentication tokens, API keys, passwords, session identifiers,
  personally identifiable information (PII), payment card details, and personal health data — MUST NOT be passed
  in URI paths or query parameters. Sensitive parameters MUST be transmitted in HTTP request headers or within
  the encrypted request body.
- **Security Objective:** Prevent the exposure of sensitive data and credentials across server access logs, proxy
  caches, browser history, network monitoring systems, and Referer headers.
- **Risk:** URLs and query strings are recorded by default in web server logs, load balancer telemetry, CDN analytics,
  and intermediate proxy caches. Passing credentials or PII in URIs results in persistent, plaintext credential exposure.
- **Applicability:** All REST API endpoints across the estate.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review OpenAPI/Swagger specifications and route mappings for parameters classified as sensitive.
  2. Verify that credentials (bearer tokens, API keys, shared secrets) are accepted exclusively in HTTP headers (e.g., `Authorization`)
     or request bodies.
  3. Inspect access log samples from edge proxies and API gateways to confirm that no sensitive tokens or PII appear
     in logged URI query strings.
- **Expected Result:** No credentials, tokens, or sensitive user data appear in URL paths or query strings.
- **Evidence:** OpenAPI route definitions, code inspection reports, and representative gateway access log samples.
- **Remediation:** Refactor API endpoints to accept credentials in standard `Authorization` headers and sensitive parameters
  within JSON request bodies; configure web servers and logging pipelines to redact query string tokens if legacy routes exist.
- **References:** IETF RFC 9110, Section 4.1 — <https://www.rfc-editor.org/info/rfc9110>; OWASP ASVS v5.0.0,
  V14.2.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-REST-004 HTTP Response Status Codes Follow Standard Semantic Conventions

- **Requirement:** API responses MUST return semantically accurate HTTP status codes conforming to RFC 9110. Successful
  operations MUST return `2xx` codes (`200 OK`, `201 Created`, `204 No Content`). Client errors MUST return `4xx` codes:
  `400 Bad Request` for malformed input, `401 Unauthorized` for missing/invalid authentication, `403 Forbidden` for
  insufficient permissions, `404 Not Found` for nonexistent resources, and `429 Too Many Requests` for rate limits.
  The API MUST NOT return HTTP `200 OK` for responses that represent application errors.
- **Security Objective:** Provide unambiguous programmatic error signaling and prevent client-side security mechanisms
  or upstream intermediaries from treating error states as valid data.
- **Risk:** Returning HTTP `200 OK` with embedded error objects (`{"status": "error", "message": "unauthorized"}`) prevents
  reverse proxies, WAFs, and client SDKs from recognizing security failures, often leading to broken access control handling
  and failure to trigger defensive rate-limiting or alerting rules.
- **Applicability:** All REST API responses.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Trigger deliberate client errors: submit unauthenticated requests, unauthorized requests, and invalid payloads.
  2. Inspect the HTTP status code returned by the server for each scenario.
  3. Verify that unauthenticated requests receive `401`, forbidden requests receive `403`, and malformed payloads receive `400` or `422`.
  4. Confirm that no response body indicating an error is returned with an HTTP `200 OK` status.
- **Expected Result:** All error responses map to appropriate `4xx` or `5xx` status codes; HTTP 200 is never returned for error states.
- **Evidence:** Automated integration test logs validating status codes against error response scenarios.
- **Remediation:** Refactor controller error handlers to emit standard HTTP status codes instead of wrapping failures in HTTP 200 payloads.
- **References:** IETF RFC 9110, Section 15 — <https://www.rfc-editor.org/info/rfc9110>; OWASP API Security Top 10:2023,
  API8:2023 — <https://api-security.owasp.org/>

### API-REST-005 API-Level Cross-Origin Resource Sharing (CORS) Restricts Origins

- **Requirement:** Cross-Origin Resource Sharing (CORS) headers for API endpoints MUST restrict access to explicitly
  allowlisted trusted origins. The `Access-Control-Allow-Origin` header MUST NOT be configured with a wildcard (`*`)
  on endpoints that accept credentials or require authentication. The server MUST NOT dynamically reflect the incoming
  `Origin` request header without validating it against a strict allowlist. When credentials are supported,
  `Access-Control-Allow-Credentials: true` MUST only be paired with specific, validated origin domains.
- **Security Objective:** Prevent malicious third-party websites from making authenticated cross-origin requests to API
  endpoints and reading sensitive response data via the user's browser.
- **Risk:** Wildcard or dynamically reflected CORS configurations permit attackers to host malicious web pages that execute
  authenticated cross-origin requests against APIs, stealing sensitive personal or financial information.
- **Applicability:** All APIs accessible to browser-based web applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an `OPTIONS` preflight request with an unauthorized `Origin` header (e.g., an untrusted third-party domain) and
     `Access-Control-Request-Method: GET` to the API.
  2. Inspect the response headers: verify that `Access-Control-Allow-Origin` does not return the attacker origin and
     does not return `*` with `Access-Control-Allow-Credentials: true`.
  3. Send an `OPTIONS` request with an authorized origin from the production allowlist and verify that
     `Access-Control-Allow-Origin` returns only that exact authorized origin.
  4. Confirm that preflight responses include `Access-Control-Max-Age` with a bounded caching duration (e.g., 300 to 86400 seconds).
- **Expected Result:** CORS headers strictly allowlist approved origins and reject untrusted origin reflections.
- **Evidence:** HTTP preflight response captures and CORS configuration files from the API gateway or application framework.
- **Remediation:** Configure CORS middleware with an explicit array of approved origin hostnames and disable automatic origin reflection.
- **References:** OWASP ASVS v5.0.0, V3.5.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API8:2023 — <https://api-security.owasp.org/>

### API-REST-006 Security Headers for API Responses Are Enforced

- **Requirement:** All API responses MUST include standard defensive HTTP headers:
  `X-Content-Type-Options: nosniff` to instruct clients and browsers not to override the declared `Content-Type`,
  and `Strict-Transport-Security: max-age=31536000; includeSubDomains` (HSTS) on all HTTPS endpoints. If the API returns
  HTML-compatible responses or is accessible in browser contexts, it MUST include `Content-Security-Policy: default-src 'none'`
  and `X-Frame-Options: DENY`.
- **Security Objective:** Ensure browsers and API clients handle responses strictly according to defined security policies
  and prevent MIME-sniffing and clickjacking.
- **Risk:** Without `X-Content-Type-Options: nosniff`, certain client runtimes and browsers inspect the response body and
  may execute JSON or text responses as executable HTML/JavaScript if malicious content is embedded.
- **Applicability:** Every HTTP response generated by the API.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send standard requests to representative endpoints across all service controllers.
  2. Inspect the response headers for the presence of `X-Content-Type-Options: nosniff`.
  3. Verify that `Strict-Transport-Security` is present with a `max-age` of at least 31536000 (1 year).
  4. Verify that default browser-protection headers (`X-Frame-Options` or equivalent CSP) are returned.
- **Expected Result:** Security headers are uniformly present across all API responses.
- **Evidence:** Automated header compliance scan reports and gateway configuration policies.
- **Remediation:** Enforce security headers globally at the API Gateway or edge reverse proxy layer.
- **References:** OWASP API Security Top 10:2023, API8:2023 — <https://api-security.owasp.org/>; OWASP ASVS
  v5.0.0, V3.4.3, V3.4.4 — <https://asvs.owasp.org/>

### API-REST-007 Sensitive API Responses Enforce Restrictive Cache Directives

- **Requirement:** Endpoints that return authenticated data, personal information, financial data, or security tokens
  MUST include restrictive caching headers: `Cache-Control: no-store, private` and `Pragma: no-cache`. Shared caching
  headers (such as `public` or long `s-maxage` durations) MUST NOT be applied to authenticated or user-specific endpoints.
- **Security Objective:** Prevent intermediate proxies, shared network caches, CDN edge nodes, and local browser disks
  from storing sensitive API responses.
- **Risk:** Responses cached by shared network caches or public CDNs can be served to subsequent unauthorized users,
  causing catastrophic data leakage of private tenant records and personal identity data.
- **Applicability:** All endpoints returning authenticated or sensitive information.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute authenticated requests against endpoints returning user profiles, credentials, or business data.
  2. Inspect the `Cache-Control` response header for the presence of `no-store` and `private`.
  3. Confirm that no `ETag` or caching directive allows public intermediate proxy caching of sensitive user data.
- **Expected Result:** Sensitive API responses return `Cache-Control: no-store, private`.
- **Evidence:** HTTP response header captures from authenticated test requests.
- **Remediation:** Implement a global security filter that applies `Cache-Control: no-store, private` to all authenticated
  routes by default, requiring explicit override only for genuinely public, immutable static data.
- **References:** IETF RFC 9110, Section 12.5.2 — <https://www.rfc-editor.org/info/rfc9110>; OWASP ASVS v5.0.0,
  V14.2.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-REST-008 Error Responses Are Sanitized and Structured

- **Requirement:** API error responses MUST return a uniform, sanitized error payload that provides necessary diagnostic
  information to the client without disclosing implementation details. Stack traces, database query strings, ORM model
  definitions, framework exception traces, and internal network IP addresses MUST NOT appear in API error bodies.
- **Security Objective:** Prevent information leakage that facilitates targeted exploitation of internal system components.
- **Risk:** Detailed stack traces and SQL exception messages expose software dependencies, database schemas, internal file
  paths, and version numbers, allowing attackers to construct precise, customized exploit payloads.
- **Applicability:** All error handlers and middleware across the API.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send malformed requests (e.g., malformed JSON syntax, invalid data types, non-existent endpoints, out-of-range parameters).
  2. Trigger intentional database constraint errors or internal exceptions in a staging environment.
  3. Inspect the response payload to verify that it conforms to a structured schema (e.g., RFC 9457 problem details or standard
     `error` / `message` object).
  4. Confirm the complete absence of stack traces, internal file paths, framework names, and database error messages.
- **Expected Result:** Error responses contain clean, generic error codes and user-safe messages without technical stack traces.
- **Evidence:** Automated security test execution logs covering negative input scenarios.
- **Remediation:** Implement a global exception handler in the application framework to catch all unhandled exceptions, log
  the full technical trace to a secure internal logging system, and return a sanitized error object with a correlation ID.
- **References:** OWASP ASVS v5.0.0, V16.5.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-REST-001 | Standard HTTP Method Semantics Are Enforced | Required | NOT-TESTED | | | | |
| API-REST-002 | Content-Type and Media Negotiation Are Strictly Enforced | Required | NOT-TESTED | | | | |
| API-REST-003 | Sensitive Data Is Excluded from URI Paths and Query Parameters | Required | NOT-TESTED | | | | |
| API-REST-004 | HTTP Response Status Codes Follow Standard Semantic Conventions | Recommended | NOT-TESTED | | | | |
| API-REST-005 | API-Level Cross-Origin Resource Sharing (CORS) Restricts Origins | Required | NOT-TESTED | | | | |
| API-REST-006 | Security Headers for API Responses Are Enforced | Required | NOT-TESTED | | | | |
| API-REST-007 | Sensitive API Responses Enforce Restrictive Cache Directives | Required | NOT-TESTED | | | | |
| API-REST-008 | Error Responses Are Sanitized and Structured | Required | NOT-TESTED | | | | |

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

- IETF RFC 9110, _HTTP Semantics_ (June 2022) —
  <https://www.rfc-editor.org/info/rfc9110> — IETF Trust Legal Provisions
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
