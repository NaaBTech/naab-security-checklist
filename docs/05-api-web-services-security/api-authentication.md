# API Authentication

## Metadata

- **Checklist ID:** API-AUTH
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

Authentication is the mechanism that verifies the identity of an API consumer, whether a human
user, an external client application, or an internal microservice. Machine-to-machine API
authentication differs fundamentally from browser-based session authentication: it relies on
cryptographic credentials, bearer tokens, mutual TLS, and API keys rather than interactive login
forms and ambient cookies. This checklist establishes requirements for baseline API authentication,
credential transport, mTLS enforcement, token validity, and brute-force defenses.

## 2. Scope

**In scope**

- Default-deny authentication enforcement across all non-public endpoints
- Credential transport security and header standardization
- Mutual TLS (mTLS) for high-privilege service integrations
- Authentication failure handling and credential enumeration defense
- Token expiration enforcement and lifetime boundaries
- Token signature validation and revocation checking
- Step-up authentication for high-impact operations
- Authentication event telemetry and logging

**Out of scope**

- OAuth 2.0 grant flows and client registration — covered in OAuth 2.0 Security
- JWT signature algorithms and claim formatting — covered in JWT Security
- Static API key entropy and generation specifics — covered in API Key Management
- Authorization and access control logic — covered in API Authorization

## 3. Applicability

This checklist applies to all machine-to-machine, mobile backend, and partner integration API
endpoints across production and staging environments.

## 4. Prerequisites

- **Access required:** API route tables, authentication middleware configurations, identity provider
  settings, and non-production testing endpoints.
- **Permissions:** Read access to source code and network access to testing environments.
- **Preparation:** Obtain current inventory of public versus authenticated API endpoints.
- **Authorisation:** Testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Passive configuration reviews carry zero operational risk.
- Active credential spraying or token tampering tests must be executed only against staging
  environments to prevent account lockouts or false security alerts.

## 5. Security Checklist

### API-AUTH-001 Mandatory Authentication on Non-Public Endpoints

- **Requirement:** Every API endpoint MUST require valid authentication by default. Endpoints intended for
  unauthenticated public access (e.g., health checks, public documentation, login endpoints) MUST be explicitly
  declared on a strict, version-controlled public allowlist. Any request to a non-public endpoint lacking valid
  credentials MUST be rejected immediately with HTTP status code `401 Unauthorized` and include a `WWW-Authenticate`
  header indicating the supported authentication scheme.
- **Security Objective:** Guarantee a default-deny security baseline so that newly developed or modified routes are
  never inadvertently exposed without authentication.
- **Risk:** Without default-deny authentication, newly deployed endpoints or routes with developer misconfigurations
  remain publicly accessible, allowing unauthenticated attackers to query private data or trigger backend actions.
- **Applicability:** All API routes across all services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect routing configuration and authentication middleware chains to verify that authentication is enforced globally.
  2. Query the published API route catalog and identify all endpoints not explicitly declared on the public allowlist.
  3. Send an unauthenticated HTTP request to each protected endpoint.
  4. Verify that the API immediately rejects the request with HTTP `401 Unauthorized` and returns a valid `WWW-Authenticate` header.
- **Expected Result:** Unauthenticated requests to non-allowlisted endpoints receive HTTP 401 without executing business logic.
- **Evidence:** Automated API test logs demonstrating 401 responses across all non-public routes.
- **Remediation:** Enforce authentication middleware globally at the framework or gateway level, requiring explicit `@Public`
  annotations only for reviewed public endpoints.
- **References:** OWASP ASVS v5.0.0, V6.1.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API2:2023 — <https://api-security.owasp.org/>

### API-AUTH-002 Secure Credential Transport in HTTP Headers

- **Requirement:** Authentication credentials (bearer tokens, API keys, client certificates) MUST be transmitted
  exclusively via standard HTTP request headers (e.g., `Authorization: Bearer <token>`) over secure TLS connections.
  Credentials MUST NOT be accepted in URL query parameters, URI path segments, or within the body of `GET` requests.
- **Security Objective:** Prevent credential leakage through web server access logs, intermediate proxies, browser histories,
  and HTTP `Referer` headers.
- **Risk:** Credentials placed in URL query strings are written to access logs across CDNs, load balancers, and monitoring tools,
  exposing them to anyone with read access to log analytics.
- **Applicability:** All authenticated API endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API route handlers and authentication filters to ensure credentials are read exclusively from HTTP headers.
  2. Send a request with credentials in the query string (e.g., `?token=<valid_token>`) while omitting the `Authorization` header.
  3. Verify that the server rejects the request with HTTP `401 Unauthorized`.
  4. Inspect edge proxy and gateway access logs to confirm that no credentials appear in logged URL paths.
- **Expected Result:** Requests passing credentials via URL parameters are rejected; credentials are accepted only in headers.
- **Evidence:** Source code inspection of header parsing and test output rejecting query-based credentials.
- **Remediation:** Remove query-parameter credential extraction logic from authentication filters and reject requests attempting it.
- **References:** IETF RFC 9110, Section 11 — <https://www.rfc-editor.org/info/rfc9110>;
  OWASP ASVS v5.0.0, V14.2.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTH-003 Mutual TLS (mTLS) for High-Privilege System Integrations

- **Requirement:** High-value, inter-service, and business-to-business API integrations MUST enforce Mutual TLS (mTLS)
  in accordance with NIST SP 800-52 Rev. 2 (under review) and RFC 8705. The server MUST validate the client's X.509 certificate
  against a designated, trusted Certificate Authority (CA) and bind the authenticated client identity to the certificate's
  distinguished name or subject alternative name.
- **Security Objective:** Provide cryptographic client authentication and prevent unauthorized systems from initiating connections,
  even if application-layer bearer tokens are compromised.
- **Risk:** Bearer tokens used without sender constraints can be intercepted and replayed by unauthorized network intermediaries.
- **Applicability:** Partner integrations, payment gateways, and sensitive internal service-to-service interfaces.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Attempt to connect to the mTLS-enabled endpoint without presenting a client certificate; verify connection termination.
  2. Connect using an untrusted or self-signed client certificate; verify TLS handshake failure.
  3. Connect using a valid client certificate issued by the approved CA; verify successful handshake and identity resolution.
- **Expected Result:** Connections without a valid, CA-approved client certificate fail at the TLS handshake phase.
- **Evidence:** Gateway and server TLS configuration manifests and test logs demonstrating handshake rejection.
- **Remediation:** Configure reverse proxies and API gateways to enforce `ssl_verify_client on;` with trusted CA bundles.
- **References:** IETF RFC 8705 — <https://www.rfc-editor.org/info/rfc8705>;
  NIST SP 800-52 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTH-004 Generic Authentication Failure and Brute-Force Defense

- **Requirement:** The API MUST return uniform, generic error responses for all authentication failures, without revealing
  whether the client identifier, API key ID, or secret was invalid. Authentication endpoints (such as token issuance or
  credential validation) MUST enforce rate limiting, exponential backoff, or temporary lockout to mitigate automated brute-force
  and credential-stuffing attacks.
- **Security Objective:** Prevent attackers from enumerating valid client IDs or accounts through differential error messages
  or timing discrepancies, and protect authentication endpoints from automated dictionary attacks.
- **Risk:** Detailed error messages (e.g., "Invalid secret for client_id X" vs "Client ID does not exist") allow attackers
  to discover valid client accounts before launching targeted password guessing or key-recovery attacks.
- **Applicability:** All endpoints validating credentials or issuing tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Submit authentication requests with an invalid client identifier.
  2. Submit authentication requests with a valid client identifier but an incorrect credential.
  3. Compare the HTTP status codes, error payload schemas, and response times; verify that both scenarios return identical responses.
  4. Submit rapid successive failed requests from the same client and verify that the server throttles requests with HTTP 429.
- **Expected Result:** All authentication failures return identical generic errors, and repeated failures trigger throttling.
- **Evidence:** Automated test scripts verifying response uniformity and rate-limiting responses for repeated failures.
- **Remediation:** Standardize authentication error responses to a generic "Invalid credentials" error and implement IP/client-based
  rate limiting on authentication routes.
- **References:** OWASP ASVS v5.0.0, V6.1.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTH-005 Bounded Token Lifetimes and Expiration Enforcement

- **Requirement:** API access tokens MUST be time-bounded with short lifetimes (recommended maximum 1 hour for access tokens).
  Token validation logic MUST strictly enforce expiration (`exp` claim) with zero or minimal clock skew tolerance (maximum 60 seconds).
  Tokens lacking expiration timestamps or with expired timestamps MUST be rejected immediately with HTTP `401 Unauthorized`.
- **Security Objective:** Limit the exposure window of stolen or leaked bearer tokens.
- **Risk:** Long-lived or perpetual access tokens allow attackers who steal a token to maintain unauthorized access indefinitely,
  even after client machines are decommissioned or employee permissions are revoked.
- **Applicability:** All token-based authentication mechanisms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect token generation policies to confirm maximum validity durations are configured to 1 hour or less.
  2. Submit an API request using an expired token (timestamp in the past).
  3. Verify that the server rejects the request with HTTP `401 Unauthorized`.
  4. Submit a token with an expiration timestamp manipulated to omit the `exp` field; verify immediate rejection.
- **Expected Result:** Expired tokens and tokens lacking valid expiration metadata are rejected with HTTP 401.
- **Evidence:** Token validation configuration and automated test output confirming rejection of expired tokens.
- **Remediation:** Configure token issuers to enforce short token lifetimes and ensure validation middleware requires
  valid, non-expired `exp` claims on every request.
- **References:** OWASP ASVS v5.0.0, V9.2.1 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### API-AUTH-006 Centralized Token Signature Validation and Revocation Verification

- **Requirement:** Resource servers MUST cryptographically validate token signatures and verify that the token was issued
  by a trusted authority (`iss` claim) and is intended for this API (`aud` claim). Furthermore, the API MUST implement a mechanism
  to check active revocation status (via token introspection, revocation lists, or cached revocation IDs) for high-impact tokens.
- **Security Objective:** Prevent token forgery, issuer confusion, and unauthorized use of revoked credentials.
- **Risk:** Without signature validation and revocation checks, attackers can forge arbitrary token claims or continue using
  credentials that have been revoked due to compromise or employee departure.
- **Applicability:** All API services consuming bearer tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send a request with a modified token payload without resigning; verify that the server rejects it with HTTP 401.
  2. Send a request with a token signed by an unauthorized key or untrusted issuer; verify rejection.
  3. Send a token with an incorrect `aud` (audience) claim; verify rejection.
  4. Revoke a test token and immediately submit a request; verify that the API detects revocation and denies access.
- **Expected Result:** Unsigned, tampered, wrong-audience, and revoked tokens are rejected with HTTP 401.
- **Evidence:** Automated integration test logs validating signature and revocation enforcement.
- **Remediation:** Configure resource servers with cryptographic public keys or JWKS endpoints, enforce `iss` and `aud` checks,
  and connect to a fast revocation store (e.g., Redis).
- **References:** OWASP ASVS v5.0.0, V9.1.1 and V10.3.1 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTH-007 Step-Up Authentication for High-Impact Operations

- **Requirement:** API endpoints executing irreversible, high-value, or security-critical actions (e.g., changing primary credentials,
  modifying payment routing details, executing large financial transfers, or altering tenant configurations) MUST require
  step-up authentication or recent re-authentication rather than relying on ambient, long-lived API session privileges.
- **Security Objective:** Ensure that elevated actions require explicit, fresh authorization, preventing compromised ambient tokens
  from executing destructive modifications.
- **Risk:** If an access token with broad scopes is stolen, an attacker can execute critical account takeovers or fund transfers
  without the legitimate user's knowledge if step-up verification is absent.
- **Applicability:** All API endpoints performing sensitive business operations.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify high-impact endpoints in the API route inventory.
  2. Send a request to a sensitive endpoint using an ordinary access token without step-up proof.
  3. Verify that the server rejects the request with HTTP `403 Forbidden` or `401 Unauthorized` requiring additional authentication
     (e.g., an `auth_time` claim within the last 5 minutes, or a secondary verification token).
  4. Provide the required step-up verification token and confirm that the operation succeeds.
- **Expected Result:** Sensitive operations require recent re-authentication or secondary step-up confirmation.
- **Evidence:** Endpoint policy definitions and test logs confirming step-up rejection on standard tokens.
- **Remediation:** Add middleware checks on sensitive routes verifying recent `auth_time` or requiring a dedicated short-lived
  step-up token.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  NIST SP 800-53 Rev. 5, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-AUTH-008 Authentication Telemetry and Audit Logging

- **Requirement:** All authentication events — including successful authentications, failed attempts, token rejections,
  and revocations — MUST be recorded in structured security audit logs. Log entries MUST capture: timestamp, source IP address,
  user agent, client identifier, authentication method, target endpoint, and failure reason. Raw credentials, bearer token
  signatures, and API secrets MUST be redacted before logging.
- **Security Objective:** Provide forensic records and real-time observability for detecting brute-force campaigns, credential
  stuffing, and compromised machine tokens.
- **Risk:** Without centralized authentication audit trails, security teams cannot detect ongoing credential attacks or investigate
  the scope of breached accounts after an incident.
- **Applicability:** All API authentication handlers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute a series of valid and invalid authentication attempts against API endpoints.
  2. Inspect the generated audit log records in the centralized log analytics system.
  3. Verify that all required contextual fields (timestamp, IP, client ID, status, failure code) are logged.
  4. Confirm that no plaintext passwords, bearer tokens, or private secrets appear in the log body or headers.
- **Expected Result:** Structured audit records are created for all authentication events with credentials redacted.
- **Evidence:** Sample audit log outputs and logging filter source code.
- **Remediation:** Implement an authentication logging interceptor that emits structured events to the security SIEM
  while applying regex masking to sensitive credential fields.
- **References:** NIST SP 800-53 Rev. 5, AU-2 and AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-AUTH-001 | Mandatory Authentication on Non-Public Endpoints | Required | NOT-TESTED | | | | |
| API-AUTH-002 | Secure Credential Transport in HTTP Headers | Required | NOT-TESTED | | | | |
| API-AUTH-003 | Mutual TLS (mTLS) for High-Privilege System Integrations | Recommended | NOT-TESTED | | | | |
| API-AUTH-004 | Generic Authentication Failure and Brute-Force Defense | Required | NOT-TESTED | | | | |
| API-AUTH-005 | Bounded Token Lifetimes and Expiration Enforcement | Required | NOT-TESTED | | | | |
| API-AUTH-006 | Centralized Token Signature Validation and Revocation Verification | Required | NOT-TESTED | | | | |
| API-AUTH-007 | Step-Up Authentication for High-Impact Operations | Recommended | NOT-TESTED | | | | |
| API-AUTH-008 | Authentication Telemetry and Audit Logging | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 8705, _OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens_ (February 2020) —
  <https://www.rfc-editor.org/info/rfc8705> — IETF Trust Legal Provisions
- IETF RFC 9110, _HTTP Semantics_ (June 2022) —
  <https://www.rfc-editor.org/info/rfc9110> — IETF Trust Legal Provisions
- NIST SP 800-52 Rev. 2, _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security (TLS) Implementations_ (August 2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
