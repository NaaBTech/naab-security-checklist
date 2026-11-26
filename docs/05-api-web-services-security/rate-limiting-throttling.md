# Rate Limiting and Throttling Security Checklist

## Metadata

- **Checklist ID:** API-RATELIMIT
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

Rate limiting and traffic throttling are fundamental security defenses designed to preserve the availability, performance, and
economic viability of API platforms. Application programming interfaces are prime targets for automated abuse, including distributed
denial-of-service (DDoS) floods, credential stuffing, brute-force attacks, scraping of intellectual property, and denial-of-wallet
resource exhaustion. Rate limiting controls establish upper bounds on client request rates and transaction volumes, ensuring equitable
resource sharing and graceful degradation during traffic surges.

A robust rate-limiting framework operates at multiple layers—from perimeter load balancers and API gateways down to service-level
middleware—employing mathematical throttling algorithms such as token buckets, leaky buckets, and sliding window counters. Furthermore,
standardized HTTP signaling using status code 429 and response headers ensures transparent feedback to legitimate API consumers,
enabling clients to self-regulate request dispatching without triggering security blocks.

This checklist establishes mandatory and recommended security controls for rate limiting, throttling, and traffic quota management
across all public, partner, and internal web services. It addresses threat vectors outlined in OWASP API Security Top 10 (2023)
API4:2023 (Unrestricted Resource Consumption) and aligns with OWASP ASVS v5.0.0 and IETF RFC standards.

## 2. Scope

**In scope**

- Multi-dimensional client identification and quota enforcement across IPs, users, API keys, and tenants.
- Selection, tuning, and deployment of mathematical throttling algorithms (token bucket, sliding window).
- Standardized HTTP 429 response handling and `Retry-After` signaling per RFC 6585 and RFC 9110.
- Provisioning of standard rate-limit telemetry headers for transparent client consumption.
- Distributed synchronization of rate-limiting state across horizontally scaled gateway nodes.
- Sensitive endpoint tiering and cost-aware computation throttling.
- Gateway connection limits, circuit breaking, and concurrency quotas.

**Out of scope**

- GraphQL query complexity and depth analysis are covered separately in [`graphql-security.md`](graphql-security.md).
- Network-layer DDoS mitigation (Layer 3/4 SYN floods) is addressed in Domain 02 (`NET-DDOS`).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

Effective API rate limiting relies on four key operational pillars:

1. **Client Identity Resolution:** Unauthenticated traffic is typically throttled by client IP address or network prefix, while
   authenticated traffic is throttled by verified credentials (API key, user subject identifier, OAuth client ID, or tenant ID).
2. **Throttling Algorithm:** Algorithms dictate how request bursts and sustained traffic are evaluated:
   - *Token Bucket:* Permits short bursts up to bucket capacity while refilling tokens at a constant rate.
   - *Leaky Bucket:* Smooths incoming bursts into an unvarying, fixed output rate.
   - *Sliding Window Counter:* Calculates rolling request rates over elapsed time windows, eliminating boundary burst anomalies.
3. **Distributed State Synchronization:** In clustered architectures, local memory caches cannot prevent bypass when requests alternate
   across nodes. High-performance central datastores (e.g., Redis cluster) using atomic operations maintain authoritative global state.
4. **Standardized HTTP Signaling:** Rejections are communicated using HTTP `429 Too Many Requests`, accompanied by the `Retry-After`
   header and rate-limiting telemetry headers (`RateLimit-Limit`, `RateLimit-Remaining`, `RateLimit-Reset`).

## 4. Prerequisites

- **Access required:** Read access to API gateway definitions, service configuration,
  authentication/validation middleware, and OpenAPI/GraphQL schemas.
- **Permissions:** Read-only access to staging or test API endpoints and configuration repositories.
- **Preparation:** Confirm endpoint inventory and coordinate test traffic windows with API service
  owners.
- **Authorisation:** Verification must be executed by, or with written authorization of, the API and
  platform owners within agreed scope.

Security assessments of rate-limiting implementations combine automated boundary testing and architecture review:

- **Automated Load Probes:** Inject synthetic request bursts at escalating velocities to verify that HTTP 429 is returned at the exact
  configured threshold.
- **Header Verification:** Confirm presence, formatting, and mathematical accuracy of `Retry-After` and telemetry headers.
- **Distributed Evasion Probes:** Route concurrent requests across disparate gateway nodes or cluster instances to ensure limits cannot
  be bypassed by distributed spraying.
- **Identity Isolation Testing:** Verify that rate limiting an abusive IP or tenant does not inadvertently starve neighboring tenants or
  authenticated users on shared NAT gateways.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### API-RATELIMIT-001 Tiered Multi-Dimensional Rate Limiting and Quota Enforcement

- **Requirement:** The API platform MUST enforce rate limits across multiple independent dimensions: client IP address for
  unauthenticated requests, authenticated user ID, API key identifier, and tenant or organization account for multi-tenant systems.
  Limits MUST be structured in distinct tiers (e.g., anonymous tier, standard tier, premium tier). Throttling policies MUST ensure that
  exhausting an unauthenticated IP limit does not starve authenticated users sharing that network gateway (NAT), and an abusive tenant
  MUST NOT impact neighboring tenants.
- **Security Objective:** Prevent automated denial-of-service, scraping, and brute-force attacks while preserving service availability
  and tenant isolation across diverse consumer categories.
- **Risk:** Relying solely on client IP addresses allows attackers with botnets or rotating proxies to bypass limits effortlessly,
  while also causing false-positive lockouts for legitimate users sharing corporate NAT gateways or mobile carrier proxies.
- **Applicability:** All public, partner, and multi-tenant API gateways and edge reverse proxies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send unauthenticated requests from a test IP until the anonymous rate-limiting threshold is triggered (HTTP 429).
  2. Send authenticated requests using valid credentials from the same test IP and verify that authenticated calls succeed unaffected.
  3. Send requests exceeding an individual user quota within Tenant A and verify that Tenant A requests are throttled.
  4. Concurrently send valid requests from Tenant B and confirm that Tenant B operates normally without throttling interference.
- **Expected Result:** Throttling policies enforce independent limits across IPs, credentials, and tenants without cross-talk.
- **Evidence:** Automated test scripts and gateway configuration files demonstrating multi-dimensional quota rules.
- **Remediation:** Configure API gateway rate-limiting policies to evaluate composite keys (e.g., combining IP, API key, and tenant ID)
  rather than evaluating isolated IP addresses alone.
- **References:** OWASP ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10 (2023),
  API4:2023 — <https://api-security.owasp.org/>; NIST SP 800-53 Rev. 5, SC-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-RATELIMIT-002 Algorithm Selection and Burst Traffic Management

- **Requirement:** API rate-limiting middleware MUST implement mathematically proven throttling algorithms (such as Token Bucket,
  Leaky Bucket, or Sliding Window Counter). Implementations MUST permit controlled, bounded bursts to accommodate legitimate user
  interactions while strictly enforcing sustained throughput limits over time windows. Fixed-window algorithms prone to boundary-burst
  doubling (where a client exhausts double the quota across the window boundary) MUST NOT be used for critical security controls.
- **Security Objective:** Defend against traffic spikes and burst-flooding attacks while ensuring predictable, smooth throughput.
- **Risk:** Fixed-window counters allow clients to send 100% of their quota at the end of window 1 and another 100% at the start of
  window 2, creating a 200% burst that can crash backend databases or application services.
- **Applicability:** All API rate-limiting middleware and traffic controllers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review rate-limiting configuration to confirm selection of token bucket or sliding window algorithms.
  2. Execute an automated test sending requests at 1.5x sustained capacity within a short burst window.
  3. Verify that the configured burst capacity absorbs initial requests before excess calls are throttled.
  4. Send bursts straddling fixed-window boundaries and measure request counts to confirm no burst doubling occurs.
- **Expected Result:** Throttling algorithms absorb valid bursts within bounded limits and prevent boundary-burst doubling.
- **Evidence:** Throttling algorithm configuration excerpts and burst-testing benchmark charts.
- **Remediation:** Upgrade rate-limiting plugins or middleware to employ sliding window logs, sliding window counters, or token
  bucket algorithms with explicitly defined burst capacities.
- **References:** OWASP ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-RATELIMIT-003 Standardized HTTP 429 Status and Retry-After Signaling

- **Requirement:** When a client exceeds its permitted rate limit or quota, the API MUST reject the request with HTTP status code
  `429 Too Many Requests` (RFC 6585). The rejection response MUST include a valid `Retry-After` HTTP header (RFC 9110) indicating the
  number of seconds (or HTTP-date) the client MUST wait before retrying. The response body MUST provide a structured, machine-readable
  error message (e.g., RFC 9457 Problem Details) explaining that the rate limit was exceeded.
- **Security Objective:** Provide unambiguous, standardized throttling feedback allowing client applications to pause request
  dispatching and implement graceful exponential backoff.
- **Risk:** Returning generic HTTP 403, 500, or 503 errors obscures the throttling cause, inducing clients to retry aggressively,
  worsening backend congestion, and breaking automated client retry logic.
- **Applicability:** All API endpoints and gateway error-handling layers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Trigger rate limiting by sending requests exceeding the configured threshold.
  2. Inspect the HTTP response status code to confirm it is exactly `429 Too Many Requests`.
  3. Verify that the response contains a valid `Retry-After` header with a positive non-zero integer or valid HTTP-date.
  4. Confirm that the response body conforms to a standard error format and contains no sensitive stack traces.
  5. Wait for the indicated `Retry-After` duration and verify that subsequent requests are accepted.
- **Expected Result:** Throttled requests receive HTTP 429 with an accurate `Retry-After` header and machine-readable error payload.
- **Evidence:** HTTP request and response transcripts for throttled requests demonstrating 429 status and header formatting.
- **Remediation:** Configure API gateway and framework error handlers to emit HTTP 429 with `Retry-After` calculated dynamically from
  the rate-limiting bucket reset time.
- **References:** IETF RFC 6585, Section 4 — <https://www.rfc-editor.org/info/rfc6585>; IETF RFC 9110,
  Section 10.2.2 & 15.5.30 — <https://www.rfc-editor.org/info/rfc9110>; OWASP ASVS v5.0.0,
  V2.4.1 — <https://asvs.owasp.org/>

### API-RATELIMIT-004 Transparent Rate-Limit Telemetry Headers

- **Requirement:** API responses SHOULD provide standardized rate-limit usage telemetry headers conforming to current industry
  standards (such as `RateLimit-Limit`, `RateLimit-Remaining`, and `RateLimit-Reset`). These headers MUST accurately communicate the
  client's maximum allowed quota, the remaining requests in the active window, and the time remaining until quota renewal. Telemetry
  headers MUST NOT expose internal infrastructure details, backend server IDs, or cluster topology.
- **Security Objective:** Provide real-time visibility into quota consumption, enabling client applications to self-throttle and
  prevent unexpected service interruptions.
- **Risk:** In the absence of telemetry headers, well-behaved API consumers cannot gauge their quota consumption, leading to sudden
  throttling events that disrupt client business processes.
- **Applicability:** All public and partner APIs with established rate-limiting policies.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an authenticated API request within normal operational limits.
  2. Inspect the HTTP response headers to confirm presence of `RateLimit-Limit`, `RateLimit-Remaining`, and `RateLimit-Reset`.
  3. Verify that the `RateLimit-Remaining` integer decrements sequentially with each successive request.
  4. Verify that the `RateLimit-Reset` value represents an accurate window interval or epoch timestamp.
- **Expected Result:** API responses contain accurate rate-limiting telemetry headers reflecting real-time quota state.
- **Evidence:** HTTP response header captures for successive API requests displaying decrementing quota counters.
- **Remediation:** Enable standard rate-limit telemetry headers in API gateway policies or framework rate-limiting middleware.
- **References:** IETF RFC 9110 — <https://www.rfc-editor.org/info/rfc9110>

### API-RATELIMIT-005 Distributed Rate-Limiting State Synchronization

- **Requirement:** For horizontally scaled API gateways and load-balanced microservices, rate-limiting counters and quota states MUST
  be synchronized across all instances using high-performance, centralized in-memory datastores (e.g., Redis cluster) or distributed
  consensus protocols. Rate-limiting counter operations MUST execute atomically (e.g., via Redis Lua scripts or atomic increments) to
  prevent race conditions. In the event of datastore connectivity loss, the system MUST fail gracefully according to a documented policy.
- **Security Objective:** Guarantee consistent rate-limit enforcement across distributed infrastructure, eliminating bypass via
  round-robin request distribution.
- **Risk:** Storing rate-limit state in local node memory allows an attacker targeting an N-node cluster to consume N-times their
  allocated quota simply by spreading requests across different gateway instances.
- **Applicability:** All clustered, load-balanced, or multi-instance API deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify the number of active gateway nodes behind the load balancer.
  2. Dispatch concurrent requests distributed across all gateway nodes using multiple connections.
  3. Calculate the aggregate number of accepted requests before HTTP 429 is returned.
  4. Verify that aggregate accepted requests do not exceed the single configured quota plus allowable burst tolerance.
  5. Inspect gateway source code or configuration to confirm atomic distributed state operations.
- **Expected Result:** Rate-limiting quota is strictly enforced globally across all cluster nodes through shared atomic state.
- **Evidence:** Distributed benchmark test logs proving global quota enforcement and architectural configuration showing Redis clustering.
- **Remediation:** Migrate gateway rate-limiting state from local in-memory storage to a shared Redis cluster utilizing atomic Lua
  evaluation scripts to manage sliding window counters.
- **References:** OWASP ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-RATELIMIT-006 Endpoint-Specific and Cost-Sensitive Throttling

- **Requirement:** The API platform MUST enforce specialized, stringent rate limits on computationally expensive, sensitive, or
  security-critical endpoints, independent of general API quotas. Endpoints requiring tailored rate limits include authentication
  endpoints (login, password reset, MFA token submission), cryptographic operations, bulk data exports, full-text searches, and PDF
  generation. Limits MUST be tuned to prevent resource exhaustion and brute-force exploration of sensitive routines.
- **Security Objective:** Defend high-cost business operations and sensitive authentication endpoints against brute-force attacks and
  asymmetric resource exhaustion (denial-of-wallet).
- **Risk:** An attacker permitted 1,000 requests per minute on lightweight GET endpoints can trigger catastrophic database or CPU
  starvation if permitted that same velocity on a complex cryptographic signature or report generation endpoint.
- **Applicability:** All API endpoints performing heavy computation, database joins, or authentication operations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify resource-intensive and sensitive endpoints from the API catalog (e.g., `/auth/login`, `/reports/export`).
  2. Send requests to the sensitive endpoint exceeding its specific threshold (e.g., 5 attempts per minute).
  3. Verify that the sensitive endpoint returns HTTP 429 while general API endpoints remain operational.
  4. Verify that brute-force attempts on authentication endpoints trigger localized throttling before account lockout.
- **Expected Result:** Sensitive and high-cost endpoints enforce strict, specialized rate limits independent of general API limits.
- **Evidence:** Automated security test transcripts demonstrating localized throttling on high-cost endpoints.
- **Remediation:** Define route-specific rate-limiting rules in gateway configuration, applying lower velocity thresholds to expensive
  or security-critical paths.
- **References:** OWASP ASVS v5.0.0, V2.4.1, V6.6.3 — <https://asvs.owasp.org/>; OWASP API Security
  Top 10 (2023), API4:2023 — <https://api-security.owasp.org/>

### API-RATELIMIT-007 Gateway Concurrency Limiting and Circuit Breaking

- **Requirement:** API gateways and reverse proxies MUST enforce upper bounds on the maximum number of concurrent in-flight requests
  per client, per IP, and per backend service pool. When backend service latency spikes or thread saturation occurs, the gateway MUST
  shed excess connections rapidly rather than allowing thread queues to exhaust gateway memory. Where downstream microservices exhibit
  prolonged failure or saturation, circuit breakers MUST trip automatically, returning HTTP `503 Service Unavailable` with `Retry-After`.
- **Security Objective:** Prevent cascading service failures, gateway thread starvation, and complete cluster collapse under severe
  load or backend degradation.
- **Risk:** Without concurrency limits, a slow backend service causes incoming requests to accumulate in gateway memory, consuming all
  available connection sockets and thread workers, collapsing the entire gateway infrastructure.
- **Applicability:** All API reverse proxies, gateways, and service mesh sidecars.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Simulate backend latency (e.g., 5-second artificial delay) on a staging endpoint.
  2. Inject concurrent incoming requests up to the configured concurrency threshold.
  3. Verify that requests exceeding the concurrency limit are immediately rejected with HTTP 429 or 503 rather than queued indefinitely.
  4. Confirm that gateway CPU and memory usage remain stable during connection shedding.
  5. Verify that circuit breakers trip when failure ratios exceed documented limits.
- **Expected Result:** Gateway enforces active concurrency limits, sheds excess connections, and trips circuit breakers to prevent collapse.
- **Evidence:** Load test reports demonstrating concurrency shedding and circuit-breaker tripping logs.
- **Remediation:** Configure gateway connection limits (e.g., NGINX `limit_conn` or Envoy `max_connections`) and deploy circuit-breaker
  policies across all backend route definitions.
- **References:** NIST SP 800-53 Rev. 5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V13.1.2, V13.1.3, V16.5.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-RATELIMIT-001 | Tiered Multi-Dimensional Rate Limiting and Quota Enforcement | Required | NOT-TESTED | | | | |
| API-RATELIMIT-002 | Algorithm Selection and Burst Traffic Management | Required | NOT-TESTED | | | | |
| API-RATELIMIT-003 | Standardized HTTP 429 Status and Retry-After Signaling | Required | NOT-TESTED | | | | |
| API-RATELIMIT-004 | Transparent Rate-Limit Telemetry Headers | Recommended | NOT-TESTED | | | | |
| API-RATELIMIT-005 | Distributed Rate-Limiting State Synchronization | Required | NOT-TESTED | | | | |
| API-RATELIMIT-006 | Endpoint-Specific and Cost-Sensitive Throttling | Required | NOT-TESTED | | | | |
| API-RATELIMIT-007 | Gateway Concurrency Limiting and Circuit Breaking | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- IETF Additional HTTP Status Codes (RFC 6585) (RFC 6585) — <https://www.rfc-editor.org/info/rfc6585> — IETF
  Trust Legal Provisions
- IETF HTTP Semantics (RFC 9110) — <https://www.rfc-editor.org/info/rfc9110> — IETF-TRUST-LEGAL

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
