# API Key Management

## Metadata

- **Checklist ID:** API-KEYS
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API and web service using API keys for authentication or client identification
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

API keys are persistent cryptographic tokens used primarily for machine-to-machine authentication, client identification, and
usage metering across programmatic APIs. Unlike interactive user credentials or short-lived session tokens, API keys are often
embedded into server configurations, automated background jobs, and developer integrations. If compromised, an API key can provide
unrestricted, long-term unauthorized access to sensitive APIs and data. This checklist establishes technical requirements for
high-entropy key generation, secure storage using cryptographic hashing, least-privilege scoping, standardized HTTP header transport,
graceful rotation, immediate revocation, and telemetry redaction.

## 2. Scope

**In scope**

- High-entropy cryptographic API key generation and structured prefixes
- Secure key storage using one-way cryptographic hashing and constant-time verification
- Granular permission scoping, role binding, and network/environment constraints
- Standardized HTTP request header transport and URI query string prohibition
- Lifecycle management, expiration monitoring, and graceful dual-key rotation
- Rapid key revocation propagation across distributed gateways and authentication caches
- Telemetry redaction, masking in logging pipelines, and repository secret scanning

**Out of scope**

- Interactive user session credentials and multi-factor authentication — covered in [API Authentication](api-authentication.md)
- OAuth 2.0 grant types and access token exchange — covered in OAuth 2.0 Security
- JWT signature structures and claims validation — covered in JWT Security
- Centralized RBAC and policy engine architecture — covered in [API Authorization](api-authorization.md)

## 3. Applicability

This checklist applies to all APIs, services, and developer portals that issue, accept, or validate API keys for client
authentication, programmatic integrations, or rate-limiting quota enforcement across production and staging environments.

## 4. Prerequisites

- **Access required:** API key issuance source code, key database schemas, API gateway authentication configuration, and logging pipelines.
- **Permissions:** Read access to key management service source code, gateway routing policies, and audit logs.
- **Preparation:** Obtain current documentation on API key generation formats, hashing implementations, and rotation procedures.
- **Authorisation:** Active testing must be executed against dedicated non-production environments with test-scoped API keys.

### Verification safety

- Passive configuration and source code audits carry no operational risk.
- Revocation propagation testing must use dedicated synthetic test keys to avoid disrupting live third-party integrations.

## 5. Security Checklist

### API-KEYS-001 High-Entropy Cryptographic Key Generation

- **Requirement:** API keys MUST be generated using an approved Cryptographically Secure Pseudo-Random Number Generator (CSPRNG)
  providing at least 128 bits of cryptographic entropy (e.g., 256 bits generated via `secrets.token_urlsafe(32)` or `/dev/urandom`).
  Generated API keys MUST follow a structured format comprising an identifiable public prefix (e.g., `sk_live_`, `sk_test_`, or
  an organizational prefix) followed by the high-entropy random secret string. The public prefix MUST enable automated secret
  detection tools and repository scanners to reliably identify exposed keys.
- **Security Objective:** Ensure API keys cannot be guessed, brute-forced, or derived by attackers, while providing clear structural
  markers for automated secret leakage detection.
- **Risk:** Insufficiently random API keys (e.g., generated with non-cryptographic pseudo-random number generators or based on
  timestamps, sequential IDs, or predictable hashes) allow attackers to guess valid keys through offline or online brute-force attacks.
- **Applicability:** All API key generation services and developer portal credential issuance endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the source code of the key generation service or library to identify the random number generator used.
  2. Verify that a CSPRNG (e.g., Python `secrets`, Node.js `crypto.randomBytes`, Java `SecureRandom`) is used exclusively.
  3. Verify that the random token portion provides at least 128 bits of entropy (minimum 16 bytes, recommended 32 bytes).
  4. Generate a sample batch of 100 API keys and confirm that each key adheres to the structured prefix convention.
- **Expected Result:** All API keys are generated using CSPRNG with >= 128 bits of entropy and contain identifiable structured prefixes.
- **Evidence:** Source code excerpts of the key generator and sample generated key formats demonstrating compliance.
- **Remediation:** Replace non-cryptographic random generators (e.g., `Math.random()`, `rand()`, timestamp concatenations) with
  system CSPRNG implementations generating at least 256 bits of URL-safe random characters prefixed with an identifier.
- **References:** OWASP ASVS v5.0.0, V11.5.1 — <https://asvs.owasp.org/>; NIST SP 800-57 Part 1 Rev. 5, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### API-KEYS-002 Secure Hashing and Storage at Rest

- **Requirement:** Plaintext API key secret values MUST never be stored in persistent databases, caches, backups, or search indexes.
  The server MUST store only a one-way cryptographic hash of the key along with non-sensitive metadata (key ID, prefix, owner,
  scopes, creation date). Key verification during API requests MUST use a constant-time comparison algorithm (e.g.,
  `crypto.timingSafeEqual` or `hmac.compare_digest`) to prevent timing side-channel attacks. For high-entropy keys (>128 bits of
  cryptographic randomness), standard cryptographic hash functions such as SHA-256 or SHA-512 are acceptable because offline
  precomputation and brute-force dictionary attacks are computationally infeasible; if keys contain low-entropy or user-chosen
  elements, a memory-hard password hashing function (e.g., Argon2id) MUST be employed.
- **Security Objective:** Prevent compromise of all client API credentials in the event of database dumps, unauthorized database
  read access, or storage backup leaks, and eliminate timing oracle vulnerabilities during verification.
- **Risk:** Storing plaintext API keys allows any attacker or insider with read access to the database or backups to impersonate all
  API consumers. Non-constant-time key comparison allows remote attackers to infer key bytes via response latency analysis.
- **Applicability:** All persistence stores, databases, and authentication verification services handling API keys.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the database schema and query records in the API keys table to verify that key secrets are hashed.
  2. Review the hashing implementation to confirm that an approved hash function (e.g., SHA-256 for high-entropy keys) is used.
  3. Verify that the original plaintext secret key is displayed to the API consumer exactly once upon initial creation.
  4. Inspect the authentication verification code to verify that key comparison is performed using a constant-time comparison function.
- **Expected Result:** Database stores only one-way cryptographic hashes, and verification uses constant-time string comparison.
- **Evidence:** Database schema definition, query results demonstrating hashed key values, and verification code snippets.
- **Remediation:** Refactor API key storage to compute and store a SHA-256 hash of the incoming key upon registration, display the
  full key only once at generation time, and compare hashes using `crypto.timingSafeEqual()`.
- **References:** OWASP ASVS v5.0.0, V11.2.4, V11.4.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-KEYS-003 Granular Scope and Least-Privilege Binding

- **Requirement:** Every API key MUST be explicitly bound to a granular, least-privilege permission set defining the specific
  endpoints, HTTP methods, and resource scopes it is authorized to access. API keys MUST NOT be granted global administrative,
  superuser, or unrestricted wildcard (`*`) permissions across the entire API estate. Where supported by the infrastructure, API keys
  MUST allow customers to configure network source restrictions (e.g., client IP address allowlisting or CIDR ranges) and strict
  environment bindings (e.g., test keys cannot be used against production endpoints).
- **Security Objective:** Minimize the blast radius and potential damage resulting from the theft or accidental exposure of an API key.
- **Risk:** Over-privileged API keys with broad read/write access allow an attacker who compromises an integration key to access
  unrelated services, exfiltrate entire databases, or perform destructive administrative operations.
- **Applicability:** All API key provisioning portals, authorization middleware, and API gateway routing layers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the API key creation interface in the developer portal to verify that scope selection is required or
     defaulted to least privilege.
  2. Verify that administrative or sensitive operations (e.g., user deletion, billing changes, key creation) cannot be invoked using
     standard data-access API keys.
  3. Attempt to invoke an unauthorized endpoint using an API key scoped exclusively for a different resource.
  4. Verify that the API immediately rejects the request with HTTP `403 Forbidden`.
  5. Check whether IP allowlisting or environment restrictions can be attached to generated API keys.
- **Expected Result:** API keys enforce granular permissions and requests outside assigned scopes receive HTTP 403 Forbidden.
- **Evidence:** Authorization test transcripts demonstrating 403 responses on out-of-scope requests, and developer portal UI screenshots.
- **Remediation:** Implement role-based or scope-based authorization checks that evaluate API key scopes against the requested route,
  prohibiting wildcard permissions for integration credentials.
- **References:** OWASP ASVS v5.0.0, V8.2.1, V8.2.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, AC-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-KEYS-004 Standardized HTTP Header Transport

- **Requirement:** API keys MUST be transmitted exclusively via standardized HTTP request headers, specifically the standard
  `Authorization: Bearer <key>` header or a designated custom header such as `X-API-Key: <key>`, over mandatory TLS connections.
  API gateways and application services MUST explicitly reject requests that transmit API keys in URL query parameters
  (e.g., `?api_key=...` or `?key=...`), URI path components, or the body of `GET` requests, returning HTTP status code `400 Bad Request`
  or `401 Unauthorized`.
- **Security Objective:** Prevent API key leakage into web server access logs, intermediate proxy logs, browser histories, referer headers,
  and application performance monitoring systems.
- **Risk:** API keys passed in URL query strings are automatically captured in plaintext in reverse proxy access logs, CDN request
  logs, browser caches, and outgoing `Referer` headers when external links are followed, resulting in credential leakage.
- **Applicability:** All API endpoints accepting API key authentication.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an authenticated API request with the API key supplied in the configured HTTP header (`Authorization` or `X-API-Key`).
  2. Verify that the request is successfully authenticated and processed.
  3. Send an API request omitting the header and supplying the API key in the URL query string (e.g., `?api_key=<key>`).
  4. Verify that the request is rejected with HTTP `400 Bad Request` or `401 Unauthorized` and that the key is not accepted.
  5. Check web server and proxy logging configurations to ensure query string parameters are not logged or are stripped.
- **Expected Result:** API keys are accepted only via HTTP headers; query parameter transmission is rejected across all endpoints.
- **Evidence:** HTTP request and response transcripts for header-based and query-based authentication attempts.
- **Remediation:** Remove query parameter parsing from the authentication middleware and configure the API gateway to strip or reject
  requests attempting credential transmission via URL parameters.
- **References:** OWASP ASVS v5.0.0, V14.2.1 — <https://asvs.owasp.org/>; IETF RFC 9110 — <https://www.rfc-editor.org/info/rfc9110>

### API-KEYS-005 Key Lifecycle Management and Graceful Rotation

- **Requirement:** The API platform MUST support structured key lifecycle management, including explicit expiration intervals,
  upcoming expiration notifications, and seamless dual-key rotation. Clients MUST be able to provision a secondary active key while
  the primary key remains valid, enabling automated client configuration updates and deployments without service downtime. Once the
  transition is complete, the obsolete key MUST be decommissioned. Unused or inactive keys MUST be identified and flagged for retirement.
- **Security Objective:** Enable routine and emergency key rotation without causing service outages, eliminating long-lived, immortal
  credentials across production systems.
- **Risk:** Without dual-key rotation mechanisms, rotating an API key requires instantaneous, coordinated updates across all client
  instances, leading development teams to avoid rotation and maintain immortal keys for years, heightening exposure risks.
- **Applicability:** All API platforms issuing programmatic integration keys.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review developer portal and API management documentation for key lifecycle and rotation workflows.
  2. Verify that clients can create a secondary active key without invalidating the existing primary key.
  3. Send API requests using both the primary and secondary keys simultaneously to confirm concurrent validity during rotation windows.
  4. Verify that expiration warnings or expiration dates are supported and visible to key owners.
  5. Confirm that an obsolete key can be retired independently after rotation.
- **Expected Result:** Key management system supports dual active keys per client integration and allows zero-downtime rotation.
- **Evidence:** Developer portal screenshots showing dual-key management interface, and API execution logs validating concurrent keys.
- **Remediation:** Implement dual-key slots per service client in the API management portal, allowing users to generate a replacement key,
  verify connectivity, and subsequently revoke the superseded key.
- **References:** OWASP ASVS v5.0.0, V13.3.4 — <https://asvs.owasp.org/>; NIST SP 800-57 Part 1 Rev. 5, Section 8 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### API-KEYS-006 Immediate Revocation and Cache Invalidation

- **Requirement:** The API platform MUST provide self-service and administrative capabilities to immediately revoke compromised,
  superseded, or obsolete API keys. Upon triggering revocation, the invalidation status MUST propagate across all edge API gateways,
  distributed authentication caches, and backend services within a defined, context-dependent target window (with a project-specific
  operational baseline, e.g., 60 seconds or less; this target represents an operational objective rather than a universal RFC or NIST
  mandate). All revocation actions MUST be logged with the initiating actor identity, timestamp, source IP, and revocation reason.
- **Security Objective:** Provide rapid incident response capabilities to immediately terminate compromised API key access before
  attackers can extract sensitive data or exploit API functionality.
- **Risk:** If revoked keys remain cached in distributed edge proxies or local service memories for hours or days, an attacker with a
  compromised key retains unauthorized access long after the breach has been identified and reported.
- **Applicability:** All API gateways, caching layers, and key management services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Issue a test API key and confirm successful authentication through the API gateway.
  2. Trigger key revocation via the management console or administrative API.
  3. Immediately send repetitive API requests using the revoked key across multiple gateway instances and regions.
  4. Measure the elapsed time until all gateway nodes consistently reject the revoked key with HTTP `401 Unauthorized`.
  5. Confirm that the elapsed propagation time meets the project operational baseline (e.g., within 60 seconds).
  6. Inspect the security audit log to confirm that the revocation event was recorded with full context.
- **Expected Result:** Revoked keys are universally rejected across all gateway nodes within the designated operational SLA
  (e.g., <= 60 seconds).
- **Evidence:** Automated test logs recording revocation timestamp, probe timestamps, and subsequent 401 response codes.
- **Remediation:** Implement distributed pub/sub cache invalidation (e.g., Redis pub/sub or gateway event bus) to broadcast revocation
  events instantly to all active gateway caches upon key status change.
- **References:** OWASP ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, IA-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-KEYS-007 Telemetry Redaction and Secret Leakage Prevention

- **Requirement:** API key secret values MUST be systematically redacted, masked, or excluded from all application logs, gateway
  access logs, reverse proxy telemetry, APM traces, error responses, and exception call stacks. Only non-sensitive key metadata, such
  as the key identifier, structured public prefix, or masked format (e.g., `sk_live_abc12...****`), MAY be logged for auditing and
  troubleshooting. Continuous automated secret scanning tools MUST be integrated into source code repositories and CI/CD deployment
  pipelines to detect and alert on accidentally committed API keys.
- **Security Objective:** Prevent API keys from leaking into monitoring stores, centralized log aggregators, developer consoles,
  or public code repositories.
- **Risk:** Unredacted API keys written to logs are accessible to all personnel and third-party SaaS tools with log viewing permissions.
  Accidentally committed keys in repositories allow automated crawlers to harvest credentials within seconds of exposure.
- **Applicability:** All logging pipelines, telemetry collectors, and development repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an authenticated API request containing an API key to the API endpoint.
  2. Inspect the resulting log records across web server logs, API gateway logs, and centralized log management systems.
  3. Verify that the `Authorization` or `X-API-Key` header is redacted, omitted, or masked to show only the non-sensitive key prefix.
  4. Force an application exception during request processing and verify that the exception trace does not reveal the key secret.
  5. Review CI/CD pipeline configuration to confirm that automated secret detection scanners are active and blocking commits with secrets.
- **Expected Result:** API key secrets are redacted across all logs, traces, and error outputs, and secret scanning is active in CI/CD.
- **Evidence:** Sample sanitized log outputs and CI/CD secret scanning scan report logs.
- **Remediation:** Configure gateway and framework log formatters to sanitize `Authorization` and `X-API-Key` headers, and integrate
  pre-commit hooks and repository scanning tools to block secret leakage.
- **References:** OWASP ASVS v5.0.0, V16.2.5 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, AU-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-KEYS-001 | High-Entropy Cryptographic Key Generation | Required | NOT-TESTED | | | | |
| API-KEYS-002 | Secure Hashing and Storage at Rest | Required | NOT-TESTED | | | | |
| API-KEYS-003 | Granular Scope and Least-Privilege Binding | Required | NOT-TESTED | | | | |
| API-KEYS-004 | Standardized HTTP Header Transport | Required | NOT-TESTED | | | | |
| API-KEYS-005 | Key Lifecycle Management and Graceful Rotation | Recommended | NOT-TESTED | | | | |
| API-KEYS-006 | Immediate Revocation and Cache Invalidation | Required | NOT-TESTED | | | | |
| API-KEYS-007 | Telemetry Redaction and Secret Leakage Prevention | Required | NOT-TESTED | | | | |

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

- IETF RFC 9110, _HTTP Semantics_ (June 2022) —
  <https://www.rfc-editor.org/info/rfc9110> — IETF Trust Legal Provisions
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1 – General_ (May 2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
