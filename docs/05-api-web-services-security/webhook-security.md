# Webhook Security

## Metadata

- **Checklist ID:** API-WEBHOOK
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API and service sending (dispatching) or receiving inbound webhook HTTP event notifications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Webhooks enable asynchronous, event-driven communication between decoupled systems by dispatching HTTP POST requests containing event
payloads from a publisher to a subscriber endpoint. Because webhooks traverse public networks and trigger automated business actions
without direct human intervention, both publisher and subscriber face critical security risks. Inbound subscribers must defend against
forged events, replay attacks, and duplicate side effects. Outbound publishers must defend against Server-Side Request Forgery (SSRF),
DNS rebinding attacks, credential leakage, and denial-of-service from abusive subscriber destinations. This checklist establishes
technical requirements for inbound signature verification, timestamping, idempotency, outbound SSRF prevention, transport security,
and bounded delivery retries based on IETF standards, NIST SP 800-53 Rev. 5, and OWASP ASVS v5.0.0.

## 2. Scope

**In scope**

- Inbound webhook cryptographic signature verification using HMAC and per-subscriber secrets
- Dispatch timestamp validation, tolerance windows, and replay attack defenses
- Event delivery identification and idempotent consumer processing
- Outbound webhook Server-Side Request Forgery (SSRF) and DNS rebinding protections
- Destination IP address validation (IPv4 and IPv6) and cloud metadata endpoint blocking
- Default-deny internal network access policies with documented authorization exceptions
- Transport Layer Security (TLS), optional Mutual TLS (mTLS), and HTTP redirect handling
- Bounded retry delivery policies with exponential backoff and telemetry log redaction

**Out of scope**

- Asymmetric token verification mechanics — covered in [JWT Security](jwt-security.md)
- OAuth 2.0 authorization grants and token issuance — covered in [OAuth 2.0 Security](oauth2-security.md)
- API gateway rate-limiting architectures — covered in [API Gateway Security](api-gateway-security.md)
- Application business logic flow controls — covered in Sensitive Business Operation Protection

## 3. Applicability

This checklist applies to all services, microservices, and applications that either publish (dispatch) outbound webhook notifications
or consume (receive) inbound webhook event payloads across production and staging environments.

## 4. Prerequisites

- **Access required:** Webhook subscription configuration, dispatcher egress networking configuration, receiving handler source code,
  and staging webhook endpoints.
- **Permissions:** Read access to webhook delivery engine source code and network routing policies.
- **Preparation:** Obtain current list of webhook events, signature header specifications, and destination IP firewall configurations.
- **Authorisation:** Testing must be executed against dedicated test webhook receivers with synthetic event notifications.

### Verification safety

- Passive code and configuration audits carry zero operational risk.
- Active SSRF testing and replay probes must be targeted exclusively at dedicated non-production synthetic subscriber endpoints.

## 5. Security Checklist

### API-WEBHOOK-001 Inbound Webhook HMAC Cryptographic Signature Verification

- **Requirement:** Inbound webhook receiving endpoints MUST verify the cryptographic signature of every incoming event notification
  using a pre-shared secret unique to each subscriber or webhook publisher. Signatures MUST be computed using an approved message
  authentication code (e.g., HMAC-SHA256 per RFC 2104) over a structured signature base string that cryptographically binds both the
  dispatch timestamp and the raw, unparsed request payload body (e.g., `${timestamp}.${raw_body}`, and optionally the delivery identifier
  `Webhook-Id`). Verifiers MUST employ constant-time comparison algorithms (e.g., `crypto.timingSafeEqual` or `hmac.compare_digest`)
  to prevent timing side-channel attacks. The platform MUST support zero-downtime secret rotation by allowing dual active verification
  secrets during a designated transition window.
- **Security Objective:** Guarantee the authenticity and integrity of incoming event notifications and bound metadata, ensuring
  malicious actors cannot forge arbitrary webhook events or tamper with dispatch timestamps.
- **Risk:** Without signature verification, an attacker can send forged HTTP requests directly to the webhook receiver, triggering
  unauthorized business actions (such as fulfilling orders, creating users, or modifying records) without payment or authorization.
- **Applicability:** All endpoints receiving inbound webhook notifications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the inbound webhook receiver source code to verify that signature validation occurs before parsing payload data.
  2. Send a valid webhook request signed with the correct subscriber HMAC secret and confirm that the request is accepted (HTTP 200/204).
  3. Send a webhook request with a tampered body or modified claim while preserving the original signature.
  4. Verify that the receiver rejects the tampered request with HTTP `401 Unauthorized` or `400 Bad Request`.
  5. Send a webhook request signed with an invalid secret or missing signature header and verify rejection.
  6. Inspect verification logic to confirm constant-time comparison is used to evaluate the HMAC digest.
- **Expected Result:** Unsigned, tampered, or incorrectly signed webhook requests are rejected using constant-time comparison.
- **Evidence:** Automated test transcripts verifying rejection of forged signatures and source code snippets of HMAC verification.
- **Remediation:** Implement HMAC-SHA256 signature verification over a structured signature base (binding timestamp and raw body bytes)
  using constant-time equality comparison before executing application business logic.
- **References:** IETF RFC 2104 — <https://www.rfc-editor.org/info/rfc2104>; OWASP ASVS v5.0.0,
  V11.2.4, V11.4.3 — <https://asvs.owasp.org/>

### API-WEBHOOK-002 Timestamp Header Validation and Replay Attack Mitigation

- **Requirement:** Webhook event deliveries MUST include an explicit dispatch timestamp header (e.g., `Webhook-Timestamp` or a combined
  signature header attribute, such as `t=...,v1=...`) that is cryptographically authenticated within the signature base string.
  Inbound webhook receivers MUST validate that the authenticated timestamp falls within a bounded tolerance window (recommended
  <= 5 minutes) relative to the receiver's current UTC clock time. Timestamps transmitted in unauthenticated headers MUST NOT be trusted
  for freshness or replay verification. Requests with timestamps older than the tolerance window, or future-dated beyond reasonable
  clock skew, MUST be rejected immediately to defend against replay attacks.
- **Security Objective:** Prevent attackers from capturing valid signed webhook requests from network traffic or logs and replaying them
  at a later time to re-trigger business actions.
- **Risk:** Without timestamp validation bound to the cryptographic signature, an attacker who intercepts a single legitimate signed
  request can replay it repeatedly, causing duplicated transactions, state desynchronization, or unauthorized resource consumption.
- **Applicability:** All webhook dispatchers and receiving endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect webhook headers to confirm that dispatch timestamps are generated in UTC Unix epoch format.
  2. Send a validly signed webhook request where the timestamp is set 10 minutes in the past (exceeding tolerance).
  3. Verify that the receiving endpoint rejects the request with HTTP `400 Bad Request` or `401 Unauthorized`.
  4. Send a validly signed request where the timestamp is set 10 minutes in the future and verify rejection.
  5. Verify that modifying the timestamp header while keeping the original body signature causes immediate signature failure.
  6. Send a validly signed request with a current timestamp and verify successful processing.
- **Expected Result:** Webhook requests with timestamps outside the allowable tolerance window (<= 5 minutes) or with unauthenticated
  timestamp modifications are rejected.
- **Evidence:** Automated test logs demonstrating rejection of expired and future-dated webhook timestamps.
- **Remediation:** Bind the dispatch timestamp directly into the signed HMAC signature base string and configure receivers to enforce
  a 5-minute maximum timestamp variance against the receiver's clock.
- **References:** IETF RFC 9110 — <https://www.rfc-editor.org/info/rfc9110>; OWASP ASVS v5.0.0, V4.1.5 —
  <https://asvs.owasp.org/>

### API-WEBHOOK-003 Delivery Identification and Idempotency Processing

- **Requirement:** Every webhook event notification MUST include a globally unique delivery identifier (e.g., `Webhook-Id` or `X-Event-ID`).
  Receiving applications MUST implement idempotent event processing by recording processed delivery identifiers in persistent storage or
  distributed cache for a retention duration that exceeds the dispatcher's maximum retry window. Upon receiving a duplicate event with
  an already-processed delivery identifier, the receiving endpoint MUST acknowledge the delivery with HTTP `200 OK` or `204 No Content`
  without re-executing business logic or creating duplicate side-effects.
- **Security Objective:** Ensure reliable, safe processing of retried webhook notifications without generating duplicate financial
  charges, duplicated database records, or corrupting workflow states.
- **Risk:** Network transient failures often cause dispatchers to retry delivery even after the receiver successfully handled the event.
  Without idempotency checks, every retry causes repeated business actions (e.g., duplicate billing or shipping).
- **Applicability:** All webhook processing endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the webhook payload and headers to verify presence of a unique event delivery identifier.
  2. Send a valid webhook notification and confirm that the receiving application processes the event successfully (HTTP 200/204).
  3. Immediately send an exact duplicate of the same webhook request with the identical delivery identifier.
  4. Verify that the receiver returns HTTP `200 OK` or `204 No Content`.
  5. Check database and application state to confirm that the business logic was executed exactly once and not duplicated.
- **Expected Result:** Duplicate webhook events are recognized via unique delivery ID, acknowledged safely, and not re-executed.
- **Evidence:** Database transaction logs and API request transcripts showing idempotency deduplication.
- **Remediation:** Store processed `webhook_id` values in an atomic datastore (e.g., Redis `SETNX` or database unique constraint table)
  with a TTL matching the maximum retry window, skipping processing on duplicate keys.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.3.3, V2.3.4 — <https://asvs.owasp.org/>

### API-WEBHOOK-004 Outbound SSRF, DNS Rebinding, and Destination IP Validation

- **Requirement:** Outbound webhook dispatchers MUST protect against Server-Side Request Forgery (SSRF) and DNS rebinding attacks.
  Dispatchers MUST resolve the destination domain name to IP addresses prior to connection and enforce a default-deny policy against
  non-routable, internal, and private address spaces: loopback (`127.0.0.0/8`, `::1`), private IPv4 (RFC 1918 `10.0.0.0/8`,
  `172.16.0.0/12`, `192.168.0.0/16`), carrier-grade NAT (RFC 6598 `100.64.0.0/10`), link-local/APIPA (`169.254.0.0/16`, `fe80::/10`),
  unique local IPv6 (RFC 4193 `fc00::/7`), and cloud instance metadata endpoints (e.g., `169.254.169.254`, `fd00:ec2::254`). Documented,
  explicitly authorized exceptions MAY be configured only when internal webhook integrations are strictly required. To eliminate
  DNS rebinding TOCTOU race conditions, the HTTP client MUST establish the socket connection directly to the verified resolved IP
  address while providing the original hostname in the HTTP `Host` header and TLS SNI extension.
- **Security Objective:** Prevent attackers from registering internal IP addresses or cloud metadata URLs as webhook destinations to
  probe internal networks or exfiltrate instance IAM credentials.
- **Risk:** Unrestricted outbound webhook dispatch allows malicious subscribers to target localhost or cloud metadata services
  (such as instance metadata endpoints), exfiltrating cloud instance credentials or attacking internal microservices behind firewalls.
- **Applicability:** All services, microservices, and background workers dispatching outbound webhooks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Attempt to register a webhook subscription with a loopback URL destination (e.g., host `127.0.0.1` or `localhost`).
  2. Verify that the subscription endpoint rejects the registration with a validation error.
  3. Attempt to register a webhook targeting a private RFC 1918 address (e.g., destination host `10.0.1.5`).
  4. Verify that the registration is rejected under the default-deny policy.
  5. Attempt to register a webhook targeting cloud metadata addresses (e.g., host `169.254.169.254` or IPv6 metadata).
  6. Verify that dispatch attempts to reserved and metadata addresses are blocked.
  7. Dispatch-time test (registration-time rejection does not prove the requirement): register a test domain that
     resolves to a public IP at registration time but to a private/metadata address at delivery time, trigger a
     dispatch, and verify the dispatcher re-validates the resolved addresses at connect time and refuses the connection
     (or connects only to the pre-validated IP with the original Host header and TLS SNI, verifying the certificate
     against the original hostname).
  8. Test rebinding with a domain resolving first to a public IP, then to `127.0.0.1`, and verify that the connection
     is pinned to the pre-validated IP.
- **Expected Result:** Outbound webhooks to private, loopback, link-local, and cloud metadata IPs are blocked by default,
  and DNS rebinding is mitigated.
- **Evidence:** Automated SSRF test execution logs and webhook subscription validation error transcripts.
- **Remediation:** Implement strict egress network filtering or use an SSRF-safe HTTP client library that resolves DNS, validates the IP
  against a denylist of private/metadata CIDRs, and connects directly to the validated IP with preserved SNI.
- **References:** OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API7:2023 — <https://api-security.owasp.org/>

### API-WEBHOOK-005 Transport Security, Redirection Control, and Mutual TLS

- **Requirement:** All webhook deliveries MUST be transmitted exclusively over TLS (HTTPS). Outbound dispatchers MUST NOT automatically
  follow HTTP redirect responses (`301`, `302`, `307`, `308`); if redirection is permitted by policy, the redirected destination URL
  MUST undergo complete SSRF destination validation, IP re-verification, and remain on HTTPS before initiating the redirect connection.
  For enterprise, B2B, or high-assurance integrations, dispatchers and receivers SHOULD support Mutual TLS (mTLS) client certificate
  authentication to verify dispatcher identity at the transport layer.
- **Security Objective:** Protect webhook payload confidentiality in transit and prevent redirection-based SSRF and credential leaks.
- **Risk:** Following unvalidated HTTP redirects allows a subscriber to redirect the webhook dispatcher to an internal service or
  unprotected protocol, bypassing initial URL validation. Cleartext HTTP allows network eavesdropping on sensitive event data.
- **Applicability:** All outbound webhook dispatch engines and subscriber receiving endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Attempt to register a webhook endpoint specifying the unencrypted `http://` scheme.
  2. Verify that registration is rejected and HTTPS is strictly required.
  3. Configure a test subscriber endpoint that responds to webhook deliveries with an HTTP `302 Found` redirect to an internal IP.
  4. Trigger a webhook event and inspect dispatcher behavior.
  5. Verify that the dispatcher either refuses to follow redirects or validates the redirected URL against SSRF filters and blocks it.
  6. Where mTLS is supported, verify that client certificates are presented and validated during the TLS handshake.
- **Expected Result:** Webhooks require HTTPS, redirects to unvalidated destinations are blocked, and mTLS is supported where configured.
- **Evidence:** Dispatcher HTTP client configuration and test logs confirming rejection of cleartext and redirect SSRF attempts.
- **Remediation:** Configure HTTP client instances with `follow_redirects: false` (or strict redirect re-validation) and mandate HTTPS
  for all registered webhook destination URLs.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>; OWASP ASVS
  v5.0.0, V12.1.3, V12.3.5, V15.3.2 — <https://asvs.owasp.org/>

### API-WEBHOOK-006 Reliable Delivery, Bounded Exponential Backoff, and Telemetry Masking

- **Requirement:** Outbound webhook delivery platforms MUST implement bounded retry policies with exponential backoff and jitter
  when subscriber endpoints encounter transient failures (such as connection timeouts, HTTP `429 Too Many Requests`, or `5xx` errors).
  Retries MUST be bounded by a maximum retry count (e.g., 5 to 10 attempts) or total time horizon (e.g., 24 to 72 hours). Dispatchers
  MUST implement circuit breakers or automatic endpoint suspension for destinations experiencing prolonged, continuous failure to prevent
  resource exhaustion. All webhook dispatch and receipt telemetry MUST redact sensitive event payload data, authentication tokens, and
  webhook secrets from application and access logs.
- **Security Objective:** Guarantee delivery resilience for legitimate subscribers while preventing denial-of-service from unreachable
  endpoints and protecting sensitive payload contents from log exposure.
- **Risk:** Unbounded retries can overwhelm dispatcher queues and exhaustion resources, creating a self-inflicted denial-of-service.
  Logging full webhook bodies containing customer data or authentication headers exposes secrets to all log consumers.
- **Applicability:** All webhook dispatching pipelines, job queues, and logging infrastructure.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Configure a test webhook receiver to return HTTP `503 Service Unavailable`.
  2. Trigger a webhook dispatch and observe retry scheduling in the dispatch queue.
  3. Verify that retries follow an exponential backoff curve with jitter and do not exceed the configured maximum retry threshold.
  4. Inspect the webhook logging subsystem to verify that the raw payload body is sanitized or redacted according to data sensitivity.
  5. Verify that webhook HMAC secret keys are completely excluded or masked in logs.
- **Expected Result:** Retries use bounded exponential backoff, endpoints are suspended after sustained failures, and logs are redacted.
- **Evidence:** Dispatch queue retry metrics and sanitized log output samples.
- **Remediation:** Implement exponential backoff in message workers (e.g., Celery, Bull, SQS) capped at a maximum attempt count,
  and apply log sanitization filters to webhook request bodies and authorization headers.
- **References:** NIST SP 800-53 Rev. 5, SC-5, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.2.5 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-WEBHOOK-001 | Inbound Webhook HMAC Cryptographic Signature Verification | Required | NOT-TESTED | | | | |
| API-WEBHOOK-002 | Timestamp Header Validation and Replay Attack Mitigation | Required | NOT-TESTED | | | | |
| API-WEBHOOK-003 | Delivery Identification and Idempotency Processing | Required | NOT-TESTED | | | | |
| API-WEBHOOK-004 | Outbound SSRF, DNS Rebinding, and Destination IP Validation | Required | NOT-TESTED | | | | |
| API-WEBHOOK-005 | Transport Security, Redirection Control, and Mutual TLS | Required | NOT-TESTED | | | | |
| API-WEBHOOK-006 | Reliable Delivery, Bounded Exponential Backoff, and Telemetry Masking | Required | NOT-TESTED | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 2104, _HMAC: Keyed-Hashing for Message Authentication_ (February 1997) —
  <https://www.rfc-editor.org/info/rfc2104> — IETF Trust Legal Provisions
- IETF RFC 9110, _HTTP Semantics_ (June 2022) —
  <https://www.rfc-editor.org/info/rfc9110> — IETF Trust Legal Provisions
- NIST SP 800-52 Rev. 2 (under review), _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security (TLS) Implementations_ (August 2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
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
