# JSON Web Token Security

## Metadata

- **Checklist ID:** API-JWT
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API, service, and token validation library handling JSON Web Tokens (JWT)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

JSON Web Tokens (JWT, RFC 7519) are compact, URL-safe data structures commonly used for passing cryptographically signed claims
between identity providers, API gateways, and microservices. Because JWTs are self-contained, receiving resource servers frequently
verify signatures and evaluate claims locally without querying a central database. However, implementation errors—such as accepting
unsigned tokens (`alg: none`), algorithm confusion between symmetric HMAC and asymmetric RSA/ECDSA keys, unsafe header processing
(`kid`, `jku`), and lax claim verification—frequently create severe vulnerabilities leading to signature bypass and token forgery.
This checklist establishes requirements based on IETF RFC 8725 (JWT Best Current Practices, BCP 225), RFC 9068 (JWT Profile for OAuth 2.0
Access Tokens), and OWASP ASVS v5.0.0.

## 2. Scope

**In scope**

- Explicit cryptographic algorithm allowlisting and rejection of `alg: none`
- Cryptographic key and algorithm confusion prevention (HMAC vs. asymmetric public keys)
- Profile-specific mandatory claim validation (RFC 9068 access tokens vs. custom JWTs)
- Explicit token typing (`typ` header) and cross-JWT substitution defenses
- Secure processing of key selection headers (`kid`, `jku`, `x5u`)
- Payload confidentiality, selective encryption using JWE, and PBES2 iteration limits
- Signing key lifecycle, JWKS endpoint security, and key rollover management

**Out of scope**

- OAuth 2.0 protocol flows and client authorization grants — covered in [OAuth 2.0 Security](oauth2-security.md)
- OpenID Connect ID Token semantic validation — covered in [OpenID Connect Security](openid-connect-security.md)
- Transport Layer Security cipher configuration — covered in TLS Configuration
- Microservice internal transport encryption — covered in Secure Network Protocols

## 3. Applicability

This checklist applies to all token issuers (authorization servers, identity providers) that generate signed or encrypted JWTs and all
token verifiers (API gateways, backend services, microservices) that parse and validate JWTs across production and staging environments.

## 4. Prerequisites

- **Access required:** JWT parsing and validation library code, API gateway token verification policies, and sample issued tokens.
- **Permissions:** Read access to authentication service configuration and gateway routing rules.
- **Preparation:** Obtain current JWKS endpoints, sample test tokens, and documented token profiles (e.g., RFC 9068).
- **Authorisation:** Testing must be performed against staging services using dedicated synthetic signing keys and test claims.

### Verification safety

- Passive configuration reviews carry zero operational risk.
- Active token tampering and signature forgery tests must be executed strictly against non-production endpoints.

## 5. Security Checklist

### API-JWT-001 Explicit Cryptographic Algorithm Allowlisting and 'none' Rejection

- **Requirement:** JWT validation engines MUST enforce an explicit allowlist of approved cryptographic algorithms (e.g., `RS256`,
  `ES256`, `EdDSA` for asymmetric signatures, or `HS256`/`HS384`/`HS512` where symmetric MACs are specifically approved). Unsigned
  tokens (`alg: none`) MUST be rejected unconditionally across all production authentication and authorization contexts. The verifier
  MUST determine the verification algorithm strictly from configuration or key metadata, rather than trusting the `alg` header supplied
  in the incoming token without validation against the allowlist.
- **Security Objective:** Prevent token signature bypass attacks where an attacker submits unsigned tokens or forces the verifier to
  utilize insecure or deprecated algorithms.
- **Risk:** If a verifier accepts tokens with `alg: none`, an attacker can strip the signature from a legitimate token, modify claims
  (such as username, role, or tenant ID), and achieve unauthorized access as any user.
- **Applicability:** All services, libraries, and gateways validating JWT signatures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the JWT verification library configuration to verify that an explicit algorithm allowlist is defined.
  2. Craft a test JWT with the `alg` header set to `none` and an empty signature segment.
  3. Submit the unsigned token to the API endpoint or verification service.
  4. Verify that the verifier rejects the token with HTTP `401 Unauthorized` and an algorithm error.
  5. Craft a test JWT specifying an unapproved algorithm (e.g., deprecated or weak cipher) and verify rejection.
- **Expected Result:** Unsigned tokens and tokens using unapproved algorithms are rejected across all endpoints.
- **Evidence:** Test execution logs demonstrating rejection of `alg: none` and unapproved algorithm tokens.
- **Remediation:** Configure the JWT verification library to require an explicit list of accepted algorithms
  (e.g., `algorithms: {"RS256"}`), ensuring `none` is excluded from accepted algorithms.
- **References:** IETF RFC 8725, Section 3.1 — <https://www.rfc-editor.org/info/rfc8725>; IETF RFC 7519 —
  <https://www.rfc-editor.org/info/rfc7519>; OWASP ASVS v5.0.0, V9.1.2 — <https://asvs.owasp.org/>

### API-JWT-002 Cryptographic Key and Algorithm Confusion Prevention

- **Requirement:** JWT validation implementations MUST bind cryptographic keys to their designated algorithm family and key type.
  Asymmetric public verification keys (such as RSA or ECDSA public keys) MUST NOT be accepted or utilized as symmetric shared secrets
  to verify HMAC tokens (`HS256`, `HS384`, `HS512`). Verifiers MUST explicitly verify that the algorithm family declared in the token
  header matches the expected key type (e.g., asymmetric public key for `RS*`/`ES*`/`Ed*`, symmetric secret for `HS*`) before invoking
  signature verification.
- **Security Objective:** Eliminate the algorithm confusion vulnerability where an attacker signs an HMAC token using a publicly
  accessible RSA/EC public key and passes it to an asymmetric verifier.
- **Risk:** In an algorithm confusion attack, if a verifier expects an RSA key but allows HMAC verification using the public key as the
  HMAC secret, an attacker can obtain the server's public key (from JWKS) and forge valid signatures for arbitrary tokens.
- **Applicability:** All token verification engines supporting multiple algorithm families or consuming public key pairs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Obtain the public signing key (PEM or JWK format) published by the token issuer.
  2. Craft a forged JWT setting `alg: HS256` in the header and signing the token using the server's public key as the HMAC secret.
  3. Submit the HMAC-signed token to the API verification endpoint.
  4. Verify that the verifier rejects the token and refuses to verify HMAC tokens against asymmetric public keys.
  5. Inspect verification source code to confirm explicit checks binding the key to the expected algorithm family.
- **Expected Result:** The verifier rejects tokens whose algorithm family does not match the configured verification key type.
- **Evidence:** Automated security test logs demonstrating rejection of HMAC-forged public key tokens.
- **Remediation:** Ensure verification libraries strictly enforce key-to-algorithm binding (e.g., pass the expected algorithm as a
  mandatory parameter and disallow automatic algorithm switching based on token headers).
- **References:** IETF RFC 8725, Section 3.2 — <https://www.rfc-editor.org/info/rfc8725>; OWASP ASVS v5.0.0,
  V9.1.2, V9.1.3 — <https://asvs.owasp.org/>

### API-JWT-003 Profile-Specific Mandatory Claim Validation

- **Requirement:** JWT consumers and resource servers MUST validate mandatory claims according to the specific JWT profile governing
  the token. For OAuth 2.0 Access Tokens conforming to RFC 9068, the token MUST contain and the verifier MUST validate the following
  mandatory claims: `iss` (issuer), `exp` (expiration), `aud` (audience), `sub` (subject), `client_id`, `iat` (issued at), and `jti`
  (JWT ID). Verifiers MUST verify that `exp` is in the future (allowing for a maximum clock skew of 60 seconds) and that `aud` matches
  the resource server's identifier. If present, the `nbf` (not before) claim MUST be validated, but MUST NOT be treated as universally
  mandatory across all JWT profiles.
- **Security Objective:** Prevent token reuse across different services, ensure token freshness, and enforce strict adherence to
  standardized token profiles.
- **Risk:** Failing to validate audience allows tokens issued for one service to be replayed against another. Failing to enforce
  expiration enables stolen tokens to be used indefinitely.
- **Applicability:** All resource servers and APIs consuming and validating JWT access tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the token validation configuration to confirm profile-specific mandatory claim checks
     (`iss`, `exp`, `aud`, `sub`, `client_id`).
  2. Send a valid token omitting the `exp` claim and verify rejection.
  3. Send an expired token (past `exp` beyond 60s clock skew) and verify rejection.
  4. Send a token with an untrusted or mismatched `iss` claim and verify rejection.
  5. Send a token with an untrusted or mismatched `aud` claim and verify rejection.
  6. Send a token with an `nbf` claim in the future and verify rejection.
- **Expected Result:** Tokens missing mandatory claims, with mismatched issuer/audience, or failing temporal checks are rejected.
- **Evidence:** Test execution logs confirming rejection of tokens failing mandatory claim validations.
- **Remediation:** Configure JWT validation middleware to validate all mandatory RFC 9068 claims (`iss`, `exp`, `aud`, `sub`, `client_id`,
  `iat`, `jti`), enforcing strict string matching for issuer and audience.
- **References:** IETF RFC 9068, Section 2.2 — <https://www.rfc-editor.org/info/rfc9068>; IETF RFC 8725, Section 3.9 & 3.10 —
  <https://www.rfc-editor.org/info/rfc8725>; IETF RFC 7519, Section 4.1 — <https://www.rfc-editor.org/info/rfc7519>;
  OWASP ASVS v5.0.0, V9.2.1, V9.2.3, V10.3.1 — <https://asvs.owasp.org/>

### API-JWT-004 Explicit Token Typing and Cross-JWT Confusion Prevention

- **Requirement:** To defend against cross-JWT confusion attacks (such as substituting an ID token for an access token or replaying
  a token in a different protocol context), token issuers SHOULD specify the explicit token profile type using the `typ` header parameter
  (e.g., `at+jwt` or `application/at+jwt` for RFC 9068 access tokens). Verifiers MUST validate that the `typ` header matches the expected
  token type for that endpoint. In architectures where legacy tokens omit the `typ` header, verifiers MUST enforce strict discrimination
  through unique issuer URLs, audience scopes, and mandatory profile claim requirements.
- **Security Objective:** Prevent cross-context token reuse where a token issued for one purpose is accepted in a different context
  with different security semantics.
- **Risk:** If an API accepts an ID Token as an Access Token, an attacker can obtain an ID Token (which often has broader client visibility
  or different scope semantics) and use it to access protected API resources.
- **Applicability:** All token issuers generating JWTs and resource servers accepting them.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the header of issued access tokens to confirm presence of explicit token typing (e.g., `typ: at+jwt`).
  2. Submit an ID Token (or token with mismatched `typ`) to an API endpoint expecting an RFC 9068 access token.
  3. Verify that the resource server rejects the token due to an invalid token type or missing access token claims.
  4. Inspect verification code to confirm that `typ` header validation is enforced where explicit typing is configured.
- **Expected Result:** Endpoints expecting specific token types reject tokens with invalid, foreign, or mismatched `typ` headers.
- **Evidence:** Sample token headers demonstrating `typ` specification and API test logs confirming rejection of mismatched types.
- **Remediation:** Configure token issuers to set `typ: at+jwt` on access tokens per RFC 9068, and configure resource servers to require
  and validate the `typ` header.
- **References:** IETF RFC 8725, Section 3.11 — <https://www.rfc-editor.org/info/rfc8725>; IETF RFC 9068, Section 2.1 —
  <https://www.rfc-editor.org/info/rfc9068>; OWASP ASVS v5.0.0, V9.2.2 — <https://asvs.owasp.org/>

### API-JWT-005 Safe Header Parameter Processing (`kid`, `jku`, `x5u`)

- **Requirement:** JWT verifiers MUST sanitize and strictly validate all header parameters utilized for key selection: the `kid`
  (Key ID) parameter MUST be processed using parameterized lookups, safe key map indexing, or static in-memory tables to prevent
  SQL injection, LDAP injection, path traversal, or command injection flaws. Verifiers MUST NOT retrieve verification keys from
  untrusted or unvalidated remote URLs supplied in `jku` (JWK Set URL) or `x5u` (X.509 URL) headers; if remote key URLs are supported,
  they MUST be matched against a strict, pre-configured allowlist of trusted HTTPS hosts.
- **Security Objective:** Prevent injection attacks and server-side request forgery (SSRF) vulnerabilities stemming from malicious
  JWT header parameters.
- **Risk:** An attacker can manipulate `kid` with SQL injection payloads or directory traversal (`../../dev/null`) to trigger signature
  bypass, or point `jku` to an attacker-controlled server to force the verifier to validate the signature using the attacker's public key.
- **Applicability:** All JWT parsing and key selection logic across applications and gateways.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the key lookup logic to verify how `kid` is evaluated against available keys.
  2. Send a JWT with a malicious `kid` containing path traversal sequences (e.g., `../../etc/hosts`) or SQL characters (`' OR 1=1--`).
  3. Verify that the verifier safely treats the input as an unmapped key ID and rejects the token with HTTP 401.
  4. Send a JWT containing an external `jku` pointing to an unauthorized URL.
  5. Verify that the verifier rejects the token and does not attempt outbound network requests to the untrusted host.
- **Expected Result:** Key selection headers are safely sanitized, SQL/path injection in `kid` fails, and untrusted `jku` URLs are ignored.
- **Evidence:** Automated test transcripts testing malicious `kid` and `jku` injection attempts.
- **Remediation:** Disallow dynamic URL resolution from `jku`/`x5u` headers, and use direct dictionary lookups (`keys.get(kid)`)
  for `kid` resolution rather than database queries or filesystem paths.
- **References:** IETF RFC 8725, Section 3.5 & 3.6 — <https://www.rfc-editor.org/info/rfc8725>; OWASP ASVS v5.0.0,
  V9.1.3 — <https://asvs.owasp.org/>

### API-JWT-006 Payload Confidentiality, Selective Encryption (JWE), and PBES2 Protection

- **Requirement:** Standard JWTs (JWS) provide cryptographic integrity and authenticity, but no confidentiality; sensitive personal
  data (PII), confidential business attributes, or credentials MUST NOT be stored in unencrypted JWT payloads. Where confidentiality
  is required by the threat model or applicable token profile, payloads MUST be protected using JSON Web Encryption (JWE, RFC 7516)
  alongside digital signatures (nested JWT). In architectures utilizing password-based encryption (PBES2, RFC 7518), implementations
  MUST enforce a context-dependent iteration count policy for the `p2c` (PBES2 count) parameter that balances offline brute-force
  resistance with real-time API latency. RFC 7518 Section 4.8.1.2 RECOMMENDS a minimum of 1,000 iterations; that is a protocol floor from
  2015, not a current security target — where the PBES2 password is a human passphrase, use the iteration counts required for
  password-based key derivation in CRY-HASHING-006. Verifiers MUST enforce a policy-configured upper bound on accepted `p2c` values,
  set with headroom above the configured count, to prevent algorithmic denial-of-service (CPU exhaustion) attacks via maliciously
  crafted tokens.
- **Security Objective:** Protect sensitive data from disclosure to unauthorized parties inspecting base64url-encoded token payloads,
  and defend token decryptors against algorithmic CPU exhaustion attacks.
- **Risk:** Because standard JWS tokens are merely base64url-encoded, any client, proxy, or log aggregator that observes the token
  can inspect the claims in plaintext, exposing sensitive user data or credentials. Unbounded PBES2 iterations allow attackers to cause DoS.
- **Applicability:** All token architectures handling confidential data or implementing JSON Web Encryption.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Decode and inspect sample production and staging JWT payloads across all token types.
  2. Verify that no passwords, API keys, unencrypted national identifiers, or sensitive health data appear in plaintext claims.
  3. Where tokens carry sensitive business attributes, verify that JWE encryption (RFC 7516) is implemented.
  4. If PBES2 algorithms are used, verify that PBKDF2 iteration counts (`p2c`) meet the documented policy — at least the RFC 7518
     Section 4.8.1.2 recommended minimum of 1,000, and the CRY-HASHING-006 counts where the password is a human passphrase — and
     satisfy documented operational latency and brute-force resistance policies.
  5. Verify that token parsing middleware enforces a policy-configured upper bound on accepted `p2c` values (with headroom above the
     configured count) to prevent CPU exhaustion.
- **Expected Result:** Plaintext JWTs contain only non-confidential claims, sensitive claims are encrypted using JWE, PBES2 iterations
  are bounded within safe operational limits, and excessive `p2c` values are rejected.
- **Evidence:** Decoded token analysis reports and encryption algorithm configuration settings.
- **Remediation:** Remove sensitive data from token claims (replacing with opaque reference IDs), or encrypt the token using JWE
  with approved asymmetric or authenticated symmetric encryption algorithms. Bounded iteration policies must be enforced in PBES2.
- **References:** IETF RFC 8725, Section 3.4 & 3.12 — <https://www.rfc-editor.org/info/rfc8725>; IETF RFC 7516 —
  <https://www.rfc-editor.org/info/rfc7516>; IETF RFC 7518, Section 4.8.1.2 — <https://www.rfc-editor.org/info/rfc7518>;
  OWASP ASVS v5.0.0, V14.2.1 — <https://asvs.owasp.org/>

### API-JWT-007 Secure Signing Key Lifecycle and JWKS Management

- **Requirement:** Cryptographic keys used to sign JWTs MUST be managed through a defined lifecycle, including secure key generation
  via CSPRNG with approved key lengths (minimum 2048-bit RSA, 256-bit ECDSA, or Ed25519), periodic rotation, and emergency revocation
  capabilities. JSON Web Key Sets (JWKS) publishing public verification keys MUST be served exclusively over TLS with appropriate
  `Cache-Control` directives. During key rotation, previous public keys MUST remain available in the JWKS for a transitional window
  until all tokens signed with those keys have expired.
- **Security Objective:** Prevent key compromise, enable routine and emergency key rollover, and maintain service continuity.
- **Risk:** Compromise of a signing private key allows complete forgery of valid tokens across the entire architecture. Lacking a
  graceful JWKS rollover process results in catastrophic service outages when keys are replaced.
- **Applicability:** All JWT signing authorities and published JWKS endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the JWKS endpoint configuration and verify that it is served over HTTPS.
  2. Query the JWKS and confirm that each key specifies a unique `kid`, approved `kty`, and appropriate `use: sig`.
  3. Verify that private key material is never exposed in the published JWKS.
  4. Review key rotation procedures to confirm that newly generated keys are published to the JWKS before being used for signing.
  5. Confirm that superseded public keys remain in the JWKS until token expiration windows elapse.
- **Expected Result:** JWKS publishes only public keys over TLS, supports multiple keys for rotation, and protects private keys.
- **Evidence:** JWKS HTTP response body, key management procedure documentation, and rotation test transcripts.
- **Remediation:** Implement automated key rotation that publishes new public keys to the JWKS prior to active signing and retains
  older keys until all issued tokens have naturally expired.
- **References:** IETF RFC 7517 — <https://www.rfc-editor.org/info/rfc7517>; IETF RFC 8725, Section 3.7 —
  <https://www.rfc-editor.org/info/rfc8725>; OWASP ASVS v5.0.0, V9.1.3, V13.3.4 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-JWT-001 | Explicit Cryptographic Algorithm Allowlisting and 'none' Rejection | Required | NOT-TESTED | | | | |
| API-JWT-002 | Cryptographic Key and Algorithm Confusion Prevention | Required | NOT-TESTED | | | | |
| API-JWT-003 | Profile-Specific Mandatory Claim Validation | Required | NOT-TESTED | | | | |
| API-JWT-004 | Explicit Token Typing and Cross-JWT Confusion Prevention | Required | NOT-TESTED | | | | |
| API-JWT-005 | Safe Header Parameter Processing (`kid`, `jku`, `x5u`) | Required | NOT-TESTED | | | | |
| API-JWT-006 | Payload Confidentiality, Selective Encryption (JWE), and PBES2 Protection | Recommended | NOT-TESTED | | | | |
| API-JWT-007 | Secure Signing Key Lifecycle and JWKS Management | Required | NOT-TESTED | | | | |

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

- IETF RFC 7515, _JSON Web Signature (JWS)_ (May 2015) —
  <https://www.rfc-editor.org/info/rfc7515> — IETF Trust Legal Provisions
- IETF RFC 7516, _JSON Web Encryption (JWE)_ (May 2015) —
  <https://www.rfc-editor.org/info/rfc7516> — IETF Trust Legal Provisions
- IETF RFC 7517, _JSON Web Key (JWK)_ (May 2015) —
  <https://www.rfc-editor.org/info/rfc7517> — IETF Trust Legal Provisions
- IETF RFC 7519, _JSON Web Token (JWT)_ (May 2015) —
  <https://www.rfc-editor.org/info/rfc7519> — IETF Trust Legal Provisions
- IETF RFC 8725, _JSON Web Token Best Current Practices_ (February 2020) —
  <https://www.rfc-editor.org/info/rfc8725> — IETF Trust Legal Provisions
- IETF RFC 9068, _JSON Web Token (JWT) Profile for OAuth 2.0 Access Tokens_ (October 2021) —
  <https://www.rfc-editor.org/info/rfc9068> — IETF Trust Legal Provisions
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
