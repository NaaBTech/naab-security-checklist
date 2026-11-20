# OpenID Connect Security

## Metadata

- **Checklist ID:** API-OIDC
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API, service, and relying party using OpenID Connect for federated user authentication
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

OpenID Connect (OIDC) 1.0 is an identity layer built on top of the OAuth 2.0 protocol. It enables relying parties (RPs) to verify
the identity of the end user based on the authentication performed by an OpenID Provider (OP), as well as to obtain basic profile
information about the end user in an interoperable, REST-like manner. Because OIDC carries user identity assertions inside digitally
signed ID Tokens and provides discovery and user information endpoints, flaws in token verification, claims validation, replay
mitigation, or metadata retrieval can lead to full identity spoofing, account takeover, or session desynchronization. This checklist
establishes requirements based on OpenID Connect Core 1.0, Discovery 1.0, logout specifications, and OWASP ASVS v5.0.0.

## 2. Scope

**In scope**

- Cryptographic ID Token digital signature verification and algorithm allowlisting
- Strict validation of issuer (`iss`), audience (`aud`), and authorized party (`azp`) claims
- Temporal validity validation (`exp`, `nbf`, `iat`) and clock skew bounds
- Flow-dependent `nonce` verification and replay attack mitigation
- OpenID Provider configuration discovery integrity and automated JWKS key rotation
- UserInfo endpoint transport security, access token usage, and subject identifier (`sub`) consistency
- Federated logout implementation security (RP-Initiated, Front-Channel, or Back-Channel)

**Out of scope**

- Core OAuth 2.0 authorization framework and grant type mechanics — covered in [OAuth 2.0 Security](oauth2-security.md)
- Generic JWT structure, header parsing, and serialization specifics — covered in [JWT Security](jwt-security.md)
- Application session management after identity establishment — covered in Web Session Management
- Multi-factor authentication mechanisms at the identity provider — covered in Web Multi-Factor Authentication

## 3. Applicability

This checklist applies to all relying parties (clients consuming OIDC identity assertions) and OpenID Providers (identity servers
issuing ID Tokens and publishing OIDC metadata) across production and staging environments.

## 4. Prerequisites

- **Access required:** OpenID Provider configuration (`.well-known/openid-configuration`), JWKS endpoints, RP client implementation
  source code, and staging test accounts.
- **Permissions:** Read access to RP authentication middleware and OP discovery settings, with permission to execute test logins.
- **Preparation:** Obtain OP discovery metadata URL, registered client IDs, and valid test identity credentials.
- **Authorisation:** Testing must be performed with authorized test accounts in staging or dedicated test environments.

### Verification safety

- Passive metadata and source code reviews carry zero operational risk.
- Active token tampering and manipulated claim tests must be executed only against test clients to prevent session invalidation.

## 5. Security Checklist

### API-OIDC-001 Cryptographic ID Token Signature Verification

- **Requirement:** Relying parties (RPs) MUST cryptographically verify the digital signature of every received ID Token using public
  keys retrieved from the OpenID Provider's (OP) published JSON Web Key Set (JWKS). The RP MUST enforce an explicit allowlist of
  approved asymmetric algorithms (e.g., `RS256`, `ES256`, `EdDSA`) and MUST reject unsigned tokens (`alg: none`). In asymmetric
  signing configurations, the RP MUST reject any token signed with symmetric algorithms (`HS256`/`HS384`/`HS512`) to prevent
  algorithm confusion attacks.
- **Security Objective:** Guarantee that ID Tokens originate authentically from the trusted OpenID Provider and have not been forged
  or tampered with in transit.
- **Risk:** Failing to verify ID Token signatures allows an attacker to modify user identity claims (such as `sub` or `email`)
  to impersonate any user or administrator on the relying party application.
- **Applicability:** All relying parties accepting ID Tokens from an OpenID Provider.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the RP authentication middleware or token verification library configuration.
  2. Verify that signature verification is enabled and cannot be bypassed.
  3. Attempt an authentication callback presenting an ID Token signed with `alg: none`.
  4. Verify that the RP rejects the token and aborts authentication.
  5. Attempt an authentication callback presenting an ID Token with an invalid or tampered signature.
  6. Verify that the RP rejects the tampered token.
- **Expected Result:** ID Tokens with invalid, missing, or disallowed algorithm signatures are rejected.
- **Evidence:** Test execution logs demonstrating rejection of unsigned and tampered ID Tokens.
- **Remediation:** Configure the OIDC client library to strictly enforce signature verification against the OP's JWKS, disallowing
  the `none` algorithm and restricting valid signing algorithms to approved asymmetric ciphers.
- **References:** OpenID Connect Core 1.0, Section 3.1.3.7 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  OWASP ASVS v5.0.0, V10.5.1, V9.1.1, V9.1.2 — <https://asvs.owasp.org/>

### API-OIDC-002 Strict Issuer and Audience Validation

- **Requirement:** RPs MUST validate that the `iss` (issuer) claim in the ID Token character-for-character matches the OP's canonical
  issuer identifier obtained via configuration or discovery. RPs MUST validate that the `aud` (audience) claim contains the RP's
  registered `client_id`. If multiple audiences are present in the `aud` array, an `azp` (authorized party) claim MUST be present in
  the ID Token, and its value MUST match the RP's `client_id`. Any token containing an unlisted issuer, foreign audience, or mismatched
  `azp` MUST be rejected immediately.
- **Security Objective:** Prevent cross-client token reuse and impersonation attacks where a token issued for a different client
  application is replayed against the RP.
- **Risk:** Without strict audience and issuer validation, a malicious or compromised application registered with the same OpenID
  Provider can present its own legitimate ID Tokens to the target RP, achieving unauthorized access to user accounts.
- **Applicability:** All relying parties parsing and validating ID Tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the RP validation code to verify explicit checks for `iss` and `aud`.
  2. Send an ID Token with a mismatched `iss` claim (e.g., modified domain or scheme) to the RP callback.
  3. Verify that the RP rejects the token.
  4. Send an ID Token issued for a different client ID in the `aud` claim to the RP callback.
  5. Verify that the RP rejects the token.
  6. Send a multi-audience ID Token lacking a valid `azp` claim matching the client ID and verify rejection.
- **Expected Result:** ID Tokens are accepted only when `iss` exactly matches the configured OP and `aud`/`azp` match the RP client ID.
- **Evidence:** Unit and integration test logs confirming rejection of mismatched issuer and audience claims.
- **Remediation:** Enforce strict string equality checks on `iss` against the trusted OP issuer URL, and verify that the RP's client ID
  is present in `aud` (and matches `azp` when multiple audiences are present).
- **References:** OpenID Connect Core 1.0, Section 3.1.3.7 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  OWASP ASVS v5.0.0, V10.5.3, V10.5.4, V9.2.3 — <https://asvs.owasp.org/>

### API-OIDC-003 Temporal Validity and Time-Claim Verification

- **Requirement:** RPs MUST validate the temporal claims of the ID Token against current UTC time: the current time MUST NOT exceed
  the `exp` (expiration) timestamp, with an allowable clock skew tolerance of no more than 60 seconds. If an `nbf` (not before) claim
  is present, the current time MUST NOT be earlier than `nbf`. RPs MUST verify that the `iat` (issued at) claim is present and represents
  a sensible past or current time, rejecting tokens issued unreasonably far in the past relative to the RP's maximum session lifetime.
- **Security Objective:** Ensure expired, replayed, or premature ID Tokens cannot be utilized to establish user sessions.
- **Risk:** Ignoring token expiration enables attackers who capture an ID Token to replay it indefinitely, maintaining persistent
  unauthorized access long after the user's provider session has ended.
- **Applicability:** All relying parties evaluating ID Tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Generate an expired ID Token (`exp` set in the past beyond the allowable clock skew window).
  2. Present the expired token to the RP authentication callback.
  3. Verify that the RP rejects the token with a token expiration error.
  4. Generate an ID Token with an `nbf` claim set in the future and verify rejection.
  5. Confirm that the configured clock skew tolerance in the RP client library does not exceed 60 seconds.
- **Expected Result:** ID Tokens with expired `exp` or future `nbf` timestamps are rejected.
- **Evidence:** Test execution logs demonstrating rejection of temporally invalid tokens.
- **Remediation:** Configure the OIDC library to strictly validate `exp`, `nbf`, and `iat` claims, capping clock skew allowance at
  60 seconds.
- **References:** OpenID Connect Core 1.0, Section 3.1.3.7 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  OWASP ASVS v5.0.0, V9.2.1 — <https://asvs.owasp.org/>

### API-OIDC-004 Flow-Dependent Nonce Verification and Replay Mitigation

- **Requirement:** Relying parties MUST generate and verify the `nonce` parameter in compliance with applicable authentication flow
  requirements and relying party security policies. For the Implicit and Hybrid flows, the inclusion of `nonce` in the authentication
  request and its verification in the ID Token is MANDATORY under OpenID Connect Core 1.0 to cryptographically bind the ID Token to the
  client browser session. For the Authorization Code Flow, while PKCE provides state and code interception protection, RPs SHOULD include
  and verify `nonce` when mandated by application security profiles or when interacting with legacy providers. Upon receiving an ID Token
  in any flow where a nonce was dispatched, the RP MUST verify that the `nonce` claim in the ID Token matches the expected session value.
- **Security Objective:** Bind identity assertions to the specific client session that initiated the authentication request and prevent
  token injection and replay attacks.
- **Risk:** Without nonce verification in applicable flows, an attacker who intercepts an ID Token can inject it into a different
  browser session, associating the victim's authenticated identity with the attacker's browser session.
- **Applicability:** Relying parties executing Implicit, Hybrid, or high-assurance Authorization Code authentication flows.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the RP authentication request generator to verify that a cryptographically secure random `nonce` is stored in the session.
  2. Complete an authentication flow and confirm that the returned ID Token contains the matching `nonce` claim.
  3. Execute a callback request tampering with the `nonce` claim in the ID Token.
  4. Verify that the RP detects the mismatch and aborts authentication.
  5. Attempt to reuse a previously validated ID Token with the same `nonce` in a new session and verify rejection.
- **Expected Result:** RPs verify `nonce` claims against initiating session state and reject mismatched or replayed nonces.
- **Evidence:** Source code excerpts of nonce generation and session verification, and test execution transcripts.
- **Remediation:** Implement cryptographically random, session-bound nonce generation in authentication requests and enforce strict
  equality validation against the `nonce` claim in received ID Tokens.
- **References:** OpenID Connect Core 1.0, Section 3.1.3.7 & 3.2.2.11 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  OWASP ASVS v5.0.0, V10.5.1 — <https://asvs.owasp.org/>

### API-OIDC-005 Discovery Document Integrity and Key Rotation

- **Requirement:** When dynamic OpenID Provider discovery is utilized, RPs MUST retrieve provider metadata exclusively over TLS (HTTPS)
  from the standardized well-known endpoint (`/.well-known/openid-configuration`). The `issuer` value declared in the discovery document
  MUST match the configured provider URL character-for-character. All declared endpoint URLs (`authorization_endpoint`,
  `token_endpoint`, `jwks_uri`, `userinfo_endpoint`) MUST use the HTTPS scheme. RPs MUST implement automated JWKS key rotation, caching
  provider public keys according to HTTP cache headers while dynamically refreshing keys when encountering an unlisted `kid` to handle
  provider key rollovers without downtime.
- **Security Objective:** Prevent man-in-the-middle metadata tampering and ensure uninterrupted identity verification during provider
  cryptographic key rotations.
- **Risk:** Insecure discovery retrieval allows network attackers to alter endpoint URLs (directing tokens to malicious servers).
  Lacking automated JWKS key rotation causes authentication outages or forces developers to hardcode static public keys.
- **Applicability:** All relying parties utilizing dynamic OpenID Provider discovery and JWKS endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect RP configuration to confirm that the discovery URL enforces HTTPS.
  2. Verify that the RP validates that `issuer` in `.well-known/openid-configuration` matches the expected base URL.
  3. Inspect JWKS fetching logic to verify that public keys are cached respecting `Cache-Control` headers.
  4. Present an ID Token signed with a newly rotated key whose `kid` is not in the local cache; verify that the RP refreshes the JWKS.
  5. Verify that the RP enforces a reasonable rate limit on JWKS refreshes to prevent cache-busting denial-of-service attacks.
- **Expected Result:** Metadata is fetched securely over HTTPS, and JWKS public keys are dynamically refreshed and cached safely.
- **Evidence:** Discovery configuration files, network request logs, and automated key rollover test transcripts.
- **Remediation:** Enforce HTTPS on discovery endpoints, validate issuer consistency, and utilize standard OIDC client libraries that
  support automatic JWKS refreshing with rate-limited lookup protection.
- **References:** OpenID Connect Discovery 1.0, Section 4 — <https://openid.net/specs/openid-connect-discovery-1_0.html>;
  OWASP ASVS v5.0.0, V9.1.3 — <https://asvs.owasp.org/>

### API-OIDC-006 Secure UserInfo Access and Subject Consistency

- **Requirement:** Relying parties requesting identity attributes from the OP's UserInfo endpoint MUST transmit the access token via the
  standard HTTP `Authorization: Bearer` header over TLS. Upon receiving the UserInfo response, the RP MUST verify that the `sub` (subject
  identifier) claim in the UserInfo response matches the `sub` claim established in the validated ID Token character-for-character.
  Identity claims MUST be requested and released following the principle of data minimization, requesting only scopes strictly necessary
  for application functionality.
- **Security Objective:** Prevent identity substitution, account hijacking, and excessive personal data disclosure during UserInfo
  retrieval.
- **Risk:** Failing to compare the UserInfo `sub` claim with the ID Token `sub` claim allows an attacker who can influence the access
  token or UserInfo response to substitute a different user's profile, leading to unauthorized account takeover.
- **Applicability:** Relying parties consuming the OpenID Provider UserInfo endpoint.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect UserInfo client implementation code to verify that the access token is sent in the `Authorization: Bearer` header.
  2. Verify that the RP compares the `sub` claim from the UserInfo response with the `sub` claim from the previously validated ID Token.
  3. Simulate a response from UserInfo where the `sub` claim differs from the ID Token `sub`.
  4. Verify that the RP detects the discrepancy, rejects the profile data, and aborts the session.
  5. Inspect the requested OIDC scopes to verify that unnecessary personal scopes (e.g., address, phone) are not requested by default.
- **Expected Result:** UserInfo requests enforce bearer header transport, verify exact `sub` claim consistency, and minimize scopes.
- **Evidence:** Code review transcripts of UserInfo parsing and integration test logs demonstrating subject consistency checks.
- **Remediation:** Add an explicit assertion verifying `userInfo.sub === idToken.sub` before binding profile attributes to the user
  account, and trim requested OIDC scopes to the minimum necessary set.
- **References:** OpenID Connect Core 1.0, Section 5.3 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  OWASP ASVS v5.0.0, V10.5.2, V10.1.1 — <https://asvs.owasp.org/>

### API-OIDC-007 Single Logout and Session Synchronization Handling

- **Requirement:** Where distributed session synchronization is implemented across RPs and OPs, systems MUST implement standardized
  logout profiles appropriate to their architectural model, such as OpenID Connect RP-Initiated Logout 1.0, Front-Channel Logout 1.0, or
  Back-Channel Logout 1.0. RPs and OPs are not required to support every logout specification, but where a mechanism is enabled, its
  security requirements MUST be strictly enforced: back-channel logout tokens MUST be verified as valid signed JWTs containing `sub` or
  `sid` claims, and logout endpoints MUST be protected against unauthenticated denial-of-service or forced logout triggers.
- **Security Objective:** Ensure user sessions are cleanly terminated across relying parties and providers when users log out,
  preventing zombie sessions on unattended terminals.
- **Risk:** Incomplete or unauthenticated logout implementations leave active sessions running on relying parties after a user logs
  out at the identity provider, allowing subsequent users of a shared device to access the previous user's account.
- **Applicability:** Relying parties and OpenID Providers implementing distributed single logout capabilities.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review application logout workflows and identify supported OIDC logout mechanisms (RP-Initiated, Front-Channel, or Back-Channel).
  2. For RP-Initiated Logout, verify that `id_token_hint` or `post_logout_redirect_uri` validation is enforced by the OP.
  3. For Back-Channel Logout, verify that the RP validates the digital signature, issuer, audience, and `events` claim of the logout token.
  4. Verify that the RP invalidates local user session state upon receiving a valid logout token.
  5. Test sending an unauthenticated or invalid logout token and verify that the session is not terminated prematurely.
- **Expected Result:** Supported logout mechanisms terminate sessions cleanly and validate logout token signatures and session identifiers.
- **Evidence:** Logout sequence diagrams, test logs confirming session termination, and logout token validation code snippets.
- **Remediation:** Implement standardized OpenID Connect RP-Initiated or Back-Channel Logout, ensuring logout tokens are cryptographically
  verified before session destruction.
- **References:** OpenID Connect RP-Initiated Logout 1.0 — <https://openid.net/specs/openid-connect-rpinitiated-1_0.html>;
  OpenID Connect Front-Channel Logout 1.0 — <https://openid.net/specs/openid-connect-frontchannel-1_0.html>;
  OpenID Connect Back-Channel Logout 1.0 — <https://openid.net/specs/openid-connect-backchannel-1_0.html>;
  OWASP ASVS v5.0.0, V10.5.5, V10.6.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-OIDC-001 | Cryptographic ID Token Signature Verification | Required | NOT-TESTED | | | | |
| API-OIDC-002 | Strict Issuer and Audience Validation | Required | NOT-TESTED | | | | |
| API-OIDC-003 | Temporal Validity and Time-Claim Verification | Required | NOT-TESTED | | | | |
| API-OIDC-004 | Flow-Dependent Nonce Verification and Replay Mitigation | Required | NOT-TESTED | | | | |
| API-OIDC-005 | Discovery Document Integrity and Key Rotation | Required | NOT-TESTED | | | | |
| API-OIDC-006 | Secure UserInfo Access and Subject Consistency | Required | NOT-TESTED | | | | |
| API-OIDC-007 | Single Logout and Session Synchronization Handling | Recommended | NOT-TESTED | | | | |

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

- OpenID Connect Core 1.0 incorporating errata set 2 (November 2014) —
  <https://openid.net/specs/openid-connect-core-1_0.html> — OpenID Foundation IPR Policy
- OpenID Connect Discovery 1.0 incorporating errata set 2 (November 2014) —
  <https://openid.net/specs/openid-connect-discovery-1_0.html> — OpenID Foundation IPR Policy
- OpenID Connect RP-Initiated Logout 1.0 (September 2022) —
  <https://openid.net/specs/openid-connect-rpinitiated-1_0.html> — OpenID Foundation IPR Policy
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
