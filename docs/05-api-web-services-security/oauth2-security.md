# OAuth 2.0 Security

## Metadata

- **Checklist ID:** API-OAUTH2
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API and web service using OAuth 2.0 for delegation, authorization, or token issuance
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

OAuth 2.0 is the industry-standard delegated authorization framework for securing web APIs, mobile applications, and
machine-to-machine integrations. Its security model relies on the separation of roles between resource owners, clients, authorization
servers, and resource servers. Implementations frequently fall victim to protocol confusion, token leakage, authorization code
interception, redirect URI tampering, and token replay. This checklist establishes technical requirements for authorization servers,
clients, and resource servers based on IETF RFC 9700 (OAuth 2.0 Security Best Current Practice), RFC 6749, and OWASP ASVS v5.0.0.

## 2. Scope

**In scope**

- Proof Key for Code Exchange (PKCE) enforcement across authorization code flows
- Deprecation of implicit grant and insecure grant types
- Strict redirect URI validation and native client integration security
- Mix-up attack prevention and authorization server issuer identification
- Confidential client authentication and asymmetric credential preferences
- Sender-constrained access tokens using DPoP and mutual TLS
- Scope restriction, least privilege, and resource server audience binding
- Refresh token rotation, replay detection, and token revocation endpoints

**Out of scope**

- OpenID Connect identity assertion validation and UserInfo flows — covered in [OpenID Connect Security](openid-connect-security.md)
- JWT cryptographic claim and signature validation particulars — covered in [JWT Security](jwt-security.md)
- Static client API key lifecycle management — covered in [API Key Management](api-key-management.md)
- Generic API endpoint authentication defaults — covered in [API Authentication](api-authentication.md)

## 3. Applicability

This checklist applies to all authorization servers (OAuth identity providers), client applications (public and confidential),
and resource servers (protected APIs) participating in OAuth 2.0 delegation flows across production and staging environments.

## 4. Prerequisites

- **Access required:** OAuth authorization server configuration, client registration records, token endpoint routes, and test clients.
- **Permissions:** Read access to OAuth server configuration and permission to execute test authorization flows in staging.
- **Preparation:** Obtain client metadata, redirect URI registers, and current token issuance specifications.
- **Authorisation:** Testing must be executed against non-production environments with synthetic test accounts and registered test clients.

### Verification safety

- Passive configuration reviews carry zero operational risk.
- Active token tampering, code interception, and replay tests must be confined to test environments to avoid invalidating live sessions.

## 5. Security Checklist

### API-OAUTH2-001 Mandatory PKCE Enforcement for Authorization Code Flow

- **Requirement:** Authorization servers MUST support Proof Key for Code Exchange (PKCE, RFC 7636) and MUST require PKCE for all
  public clients (such as Single Page Applications and mobile applications) using the authorization code flow. Authorization servers
  SHOULD also enforce PKCE for confidential clients to defend against authorization code injection and interception. The authorization
  server MUST reject authorization requests using the `plain` code challenge method and MUST require `code_challenge_method=S256`.
- **Security Objective:** Prevent authorization code injection, eavesdropping, and interception attacks across public and confidential
  OAuth clients.
- **Risk:** Without PKCE, an attacker who intercepts an authorization code (via custom URI schemes, malicious apps, or log leakage)
  can exchange the stolen code for valid access and refresh tokens.
- **Applicability:** All OAuth 2.0 authorization servers and clients implementing the Authorization Code grant flow.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an authorization request for a registered public client omitting the `code_challenge` parameter.
  2. Verify that the authorization server rejects the request with an `invalid_request` error.
  3. Send an authorization request supplying `code_challenge_method=plain`.
  4. Verify that the authorization server rejects the request and enforces `S256`.
  5. Complete an authorization flow with a valid `code_challenge` (S256), then attempt token exchange with an invalid `code_verifier`.
  6. Verify that the token endpoint rejects the exchange with HTTP `400 Bad Request` and `invalid_grant`.
- **Expected Result:** Authorization code requests without SHA-256 PKCE challenges are rejected, and code exchanges enforce verification.
- **Evidence:** Authorization server configuration excerpts, automated test logs demonstrating rejection of non-PKCE requests.
- **Remediation:** Configure the OAuth authorization server to mandate PKCE with `code_challenge_method=S256` globally across all
  client registrations, rejecting flows without valid code challenges.
- **References:** IETF RFC 9700, Section 2.1 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 7636 —
  <https://www.rfc-editor.org/info/rfc7636>; OWASP ASVS v5.0.0, V10.2.1, V10.4.6 — <https://asvs.owasp.org/>

### API-OAUTH2-002 Deprecation of Implicit and Insecure Grant Types

- **Requirement:** In accordance with RFC 9700 (OAuth 2.0 Security BCP), the Resource Owner Password Credentials (ROPC) grant type
  MUST NOT be used. The Implicit Grant flow (`response_type=token`) and other response types issuing access tokens in the authorization
  response SHOULD NOT be used, unless strictly constrained by the specific architectural mitigations described in RFC 9700 Section 2.1.2.
  All user-delegated authorization flows (for web applications, single-page applications, and native mobile clients) MUST use the
  Authorization Code grant with PKCE. Machine-to-machine (autonomous service-to-service) integrations MUST use the Client Credentials
  grant, maintaining strict architectural separation between user-delegated authorization and client authentication.
- **Security Objective:** Eliminate token exposure in browser histories, URLs, and referer headers, prevent client handling of raw
  user credentials, and enforce separation between user delegation and machine authentication.
- **Risk:** The Implicit Grant returns access tokens in the URL fragment, where they are vulnerable to leakage via browser history,
  scripts, and access logs. ROPC exposes plaintext user passwords directly to client applications, violating credential separation.
- **Applicability:** All OAuth authorization server grant configurations and client applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the authorization server client registry and supported grant types.
  2. Send an authorization request to the authorization endpoint with `response_type=token`.
  3. Verify that the authorization server rejects the request with `unsupported_response_type` or `unauthorized_client`.
  4. Send a token request to the token endpoint with `grant_type=password`.
  5. Verify that the authorization server rejects the request with `unsupported_grant_type`.
- **Expected Result:** Implicit and ROPC grant types are disabled; user-delegated flows are restricted to Authorization Code with PKCE,
  and machine-to-machine flows are restricted to Client Credentials.
- **Evidence:** Server supported grants configuration and HTTP response transcripts confirming rejection of disabled grant types.
- **Remediation:** Disable `response_type=token` and `grant_type=password` on the authorization server. Migrate user-delegated clients
  to Authorization Code with PKCE (`S256`), and configure autonomous service workloads to authenticate using Client Credentials.
- **References:** IETF RFC 9700, Section 2.1.2 & 2.1.4 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 6749,
  Section 4.3 & 4.4 — <https://www.rfc-editor.org/info/rfc6749>; OWASP ASVS v5.0.0, V10.2.2, V10.3.1 — <https://asvs.owasp.org/>

### API-OAUTH2-003 Exact Redirect URI Matching and Validation

- **Requirement:** Authorization servers MUST validate redirect URIs against pre-registered client redirect URIs using exact string
  matching. The authorization server MUST NOT perform partial matching, domain-only matching, regex matching, or wildcard matching.
  Redirect URIs MUST be absolute URIs over HTTPS, except for local loopback development endpoints (`127.0.0.1` or `::1`) or private-use
  URI schemes conforming to RFC 8252 for native applications. The server MUST reject any request containing path traversal segments
  (e.g., `/../`) or unencoded special characters in redirect URIs.
- **Security Objective:** Prevent authorization code leakage and redirection to attacker-controlled origins via open redirects or
  path traversal flaws.
- **Risk:** Permitting wildcards, domain-level matching, or path traversal allows an attacker to manipulate the `redirect_uri` parameter
  to point to an open redirector on the client domain, stealing authorization codes.
- **Applicability:** All OAuth authorization servers validating authorization requests.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review client registration records to verify that complete, exact redirect URIs are registered without wildcards (`*`).
  2. Send authorization requests modifying the registered redirect URI with subdomains, query parameter variations, and path traversals.
  3. Verify that the authorization server rejects all modified redirect URIs with an `invalid_request` or `redirect_uri_mismatch` error.
  4. Confirm that the error response does not redirect the browser to the unvalidated URI.
- **Expected Result:** Only redirect URIs matching the registered URI character-for-character are accepted.
- **Evidence:** Test transcripts verifying rejection of unauthorized redirect URI variations.
- **Remediation:** Enforce strict byte-by-byte exact string comparison for registered redirect URIs in authorization server routing logic.
- **References:** IETF RFC 9700, Section 2.2 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 8252 —
  <https://www.rfc-editor.org/info/rfc8252>; OWASP ASVS v5.0.0, V10.4.1 — <https://asvs.owasp.org/>

### API-OAUTH2-004 Mix-Up Attack Defense and Issuer Identification

- **Requirement:** Authorization servers MUST support and return the `iss` response parameter in authorization responses (RFC 9207)
  identifying the authorization server. Clients that interact with or support more than one authorization server MUST validate that the
  `iss` parameter in the authorization response matches the issuer URL to which the client dispatched the original authorization request
  before exchanging the authorization code, mitigating authorization server mix-up attacks.
- **Security Objective:** Prevent attackers operating a malicious authorization server from tricking clients into sending authorization
  codes or credentials obtained from a legitimate authorization server.
- **Risk:** In multi-provider environments, an attacker who compromises one authorization server can intercept authorization responses
  and trick the client into redeeming codes at the attacker's server, compromising user sessions.
- **Applicability:** All multi-tenant or multi-provider OAuth authorization servers and relying clients.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute a standard authorization request to the authorization server.
  2. Inspect the redirect response query parameters returned to the client redirect URI.
  3. Verify that the response includes the `iss` parameter matching the authorization server's canonical issuer URL.
  4. Inspect client implementation to verify that the client validates the returned `iss` before invoking the token endpoint.
- **Expected Result:** Authorization responses include the `iss` parameter, and clients verify issuer consistency before code exchange.
- **Evidence:** HTTP response headers containing `iss` parameter and client validation source code snippets.
- **Remediation:** Enable RFC 9207 issuer identification in the authorization server configuration and add issuer checks to client logic.
- **References:** IETF RFC 9700, Section 2.3 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 9207 —
  <https://www.rfc-editor.org/info/rfc9207>; OWASP ASVS v5.0.0, V10.2.2 — <https://asvs.owasp.org/>

### API-OAUTH2-005 Confidential Client Authentication and Asymmetric Credentials

- **Requirement:** Confidential clients MUST authenticate to the token endpoint using strong client authentication. Where supported
  and appropriate, asymmetric client authentication methods (such as `private_key_jwt` per RFC 7523 or mutual TLS client certificate
  authentication per RFC 8705) SHOULD be preferred over shared symmetric `client_secret` credentials. When symmetric client secrets
  are used, they MUST be generated using CSPRNG with at least 128 bits of entropy, stored securely using one-way cryptographic hashes,
  and transmitted strictly via the HTTP `Authorization: Basic` header or request body over TLS.
- **Security Objective:** Ensure robust authentication of confidential clients and protect client credentials from exposure and tampering.
- **Risk:** Weak or symmetric client secrets can be compromised through database leaks, configuration repository commits,
  or man-in-the-middle eavesdropping, allowing unauthorized entities to impersonate confidential clients.
- **Applicability:** All confidential OAuth clients and authorization server token endpoints.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect client registration settings on the authorization server to identify configured client authentication methods.
  2. Verify that public clients cannot register symmetric client secrets and that confidential clients enforce strong authentication.
  3. For confidential clients using private key JWT, confirm that the client signs authentication assertions with private keys
     (RS256/ES256).
  4. For clients using client secrets, verify that secret values meet minimum length and entropy requirements and are stored hashed.
  5. Attempt token exchange using an invalid client credential and verify that HTTP `401 Unauthorized` is returned.
- **Expected Result:** Confidential clients authenticate using asymmetric credentials or high-entropy hashed symmetric secrets.
- **Evidence:** Client registration database schema, token endpoint audit logs demonstrating authentication enforcement.
- **Remediation:** Configure authorization servers to support `private_key_jwt` authentication, deprecate plaintext client secrets, and
  require asymmetric key pairs for backend client registrations.
- **References:** IETF RFC 9700, Section 2.4 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 6749, Section 2.3 —
  <https://www.rfc-editor.org/info/rfc6749>; OWASP ASVS v5.0.0, V10.4.10, V10.4.16 — <https://asvs.owasp.org/>

### API-OAUTH2-006 Sender-Constrained Access Tokens (DPoP and mTLS)

- **Requirement:** For high-assurance environments, financial APIs, or services handling sensitive operations, authorization servers
  and resource servers SHOULD issue and validate sender-constrained access tokens using Demonstrating Proof-of-Possession (DPoP, RFC 9449)
  or Mutual TLS (mTLS, RFC 8705). When sender-constrained tokens are configured, the resource server MUST cryptographically verify the
  client's proof-of-possession header (DPoP proof JWT) or TLS client certificate thumbprint, rejecting tokens presented without proof.
- **Security Objective:** Prevent stolen bearer tokens from being replayed or exploited by unauthorized third parties.
- **Risk:** Standard bearer tokens are vulnerable to replay if exfiltrated via network eavesdropping, application logging, memory dumps,
  or compromised intermediate proxies.
- **Applicability:** APIs and authorization servers supporting sender-constrained token profiles (e.g., FAPI, banking, health data).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify whether the authorization server supports DPoP (`dpop_signing_alg_values_supported`) or mTLS in its metadata.
  2. Issue a sender-constrained access token bound to a client DPoP key or client certificate.
  3. Send an API request to the protected resource server presenting the access token without the corresponding proof-of-possession.
  4. Verify that the resource server rejects the request with HTTP `401 Unauthorized` and an `invalid_dpop_proof` or `invalid_token` error.
  5. Send the request with a valid proof-of-possession and verify successful authorization.
- **Expected Result:** Resource servers enforce sender-constraint verification and reject bearer token replay without possession proof.
- **Evidence:** API gateway or resource server configuration logs and test transcripts demonstrating proof-of-possession enforcement.
- **Remediation:** Enable RFC 9449 DPoP verification on API gateways and resource servers, binding access tokens to client ephemeral
  key pairs.
- **References:** IETF RFC 9700, Section 2.5 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 9449 —
  <https://www.rfc-editor.org/info/rfc9449>; IETF RFC 8705 — <https://www.rfc-editor.org/info/rfc8705>; OWASP ASVS v5.0.0,
  V10.3.5, V10.4.14 — <https://asvs.owasp.org/>

### API-OAUTH2-007 Scope Restriction and Resource Audience Binding

- **Requirement:** Authorization servers MUST enforce scope restriction and the principle of least privilege: issued access tokens
  MUST contain only the scopes explicitly requested, approved, and authorized for the client and resource owner. Access tokens MUST be
  cryptographically or logically bound to specific resource server audience identifiers (`aud` claim or resource indicators per RFC 8707).
  Resource servers MUST inspect the audience claim of incoming access tokens and MUST reject any token whose `aud` value does not match
  the receiving resource server's identifier.
- **Security Objective:** Prevent token privilege escalation, cross-service privilege misuse, and unauthorized cross-API token replay.
- **Risk:** Broadly scoped or unbounded audience tokens issued for one service can be stolen by that service and maliciously replayed
  against a completely different resource server (confused deputy attack).
- **Applicability:** All OAuth authorization servers and protected resource servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Request an access token specifying a specific scope and target resource server audience.
  2. Inspect the issued token to verify that only authorized scopes and the requested `aud` claim are present.
  3. Present the access token to a different resource server with an unlisted audience identifier.
  4. Verify that the receiving resource server rejects the token with HTTP `401 Unauthorized` or `403 Forbidden`.
  5. Verify that attempting to access endpoints requiring higher scopes than granted in the token fails with HTTP `403 Forbidden`.
- **Expected Result:** Access tokens are restricted to minimum scopes and are rejected by resource servers outside their intended audience.
- **Evidence:** Decoded token payloads, resource server authorization middleware code, and test execution transcripts.
- **Remediation:** Configure authorization servers to enforce RFC 8707 resource indicators and require resource servers to validate
  audience identifiers before evaluating scopes.
- **References:** IETF RFC 9700, Section 2.6 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 8707 —
  <https://www.rfc-editor.org/info/rfc8707>; OWASP ASVS v5.0.0, V10.1.1, V10.2.3, V10.3.1, V10.4.11 — <https://asvs.owasp.org/>

### API-OAUTH2-008 Refresh Token Lifecycle, Rotation, and Revocation

- **Requirement:** Refresh tokens issued to public clients MUST be sender-constrained or MUST enforce refresh token rotation: upon
  every token refresh request, the existing refresh token MUST be invalidated and a new refresh token issued. If an invalidated refresh
  token is reused, the authorization server MUST detect the replay and immediately invalidate all active access and refresh tokens
  issued under that authorization grant. Authorization servers MUST provide an RFC 7009 token revocation endpoint allowing clients and
  resource owners to immediately revoke access and refresh tokens upon logout or incident containment.
- **Security Objective:** Mitigate long-term credential abuse resulting from compromised refresh tokens and provide immediate revocation.
- **Risk:** Refresh tokens typically carry long lifespans (weeks or months). If a refresh token is stolen from a public client device,
  an attacker can maintain indefinite unauthorized access unless token rotation, replay detection, and revocation are enforced.
- **Applicability:** All authorization servers issuing refresh tokens to public or confidential clients.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Obtain a refresh token for a registered public client via authorization code flow.
  2. Use the refresh token at the token endpoint to obtain a new access token and a replacement refresh token.
  3. Attempt to use the original (now invalidated) refresh token again at the token endpoint.
  4. Verify that the authorization server rejects the request and revokes the replacement refresh token (replay revocation).
  5. Send a token revocation request to the revocation endpoint (`/oauth/revoke`) for an active token.
  6. Verify that the revoked token is immediately rejected across both token and resource endpoints.
- **Expected Result:** Refresh token rotation is enforced, replay triggers grant revocation, and the revocation endpoint revokes tokens.
- **Evidence:** Test execution logs demonstrating refresh token replay detection and token revocation confirmation.
- **Remediation:** Implement refresh token rotation with immediate grant invalidation upon replay detection, and deploy an RFC 7009
  revocation endpoint.
- **References:** IETF RFC 9700, Section 2.7 — <https://www.rfc-editor.org/info/rfc9700>; IETF RFC 7009 —
  <https://www.rfc-editor.org/info/rfc7009>; OWASP ASVS v5.0.0, V10.4.5, V10.4.8, V10.4.9 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-OAUTH2-001 | Mandatory PKCE Enforcement for Authorization Code Flow | Required | NOT-TESTED | | | | |
| API-OAUTH2-002 | Deprecation of Implicit and Insecure Grant Types | Required | NOT-TESTED | | | | |
| API-OAUTH2-003 | Exact Redirect URI Matching and Validation | Required | NOT-TESTED | | | | |
| API-OAUTH2-004 | Mix-Up Attack Defense and Issuer Identification | Required | NOT-TESTED | | | | |
| API-OAUTH2-005 | Confidential Client Authentication and Asymmetric Credentials | Required | NOT-TESTED | | | | |
| API-OAUTH2-006 | Sender-Constrained Access Tokens (DPoP and mTLS) | Recommended | NOT-TESTED | | | | |
| API-OAUTH2-007 | Scope Restriction and Resource Audience Binding | Required | NOT-TESTED | | | | |
| API-OAUTH2-008 | Refresh Token Lifecycle, Rotation, and Revocation | Required | NOT-TESTED | | | | |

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
- IETF RFC 7009, _OAuth 2.0 Token Revocation_ (August 2013) —
  <https://www.rfc-editor.org/info/rfc7009> — IETF Trust Legal Provisions
- IETF RFC 7636, _Proof Key for Code Exchange by OAuth Public Clients_ (September 2015) —
  <https://www.rfc-editor.org/info/rfc7636> — IETF Trust Legal Provisions
- IETF RFC 8252, _OAuth 2.0 for Native Apps_ (October 2017) —
  <https://www.rfc-editor.org/info/rfc8252> — IETF Trust Legal Provisions
- IETF RFC 8705, _OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens_ (February 2020) —
  <https://www.rfc-editor.org/info/rfc8705> — IETF Trust Legal Provisions
- IETF RFC 8707, _Resource Indicators for OAuth 2.0_ (February 2020) —
  <https://www.rfc-editor.org/info/rfc8707> — IETF Trust Legal Provisions
- IETF RFC 9207, _OAuth 2.0 Authorization Server Issuer Identification_ (February 2022) —
  <https://www.rfc-editor.org/info/rfc9207> — IETF Trust Legal Provisions
- IETF RFC 9449, _OAuth 2.0 Demonstrating Proof-of-Possession at the Application Layer (DPoP)_ (September 2023) —
  <https://www.rfc-editor.org/info/rfc9449> — IETF Trust Legal Provisions
- IETF RFC 9700, _OAuth 2.0 Security Best Current Practice_ (January 2025) —
  <https://www.rfc-editor.org/info/rfc9700> — IETF Trust Legal Provisions
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
