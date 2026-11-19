# API Gateway Security

## Metadata

- **Checklist ID:** API-GATEWAY
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every API gateway, reverse proxy, and ingress controller in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

API Gateways serve as the primary entry point and perimeter boundary for modern microservice
architectures, single-page applications, and partner integrations. As the centralized Policy
Enforcement Point (PEP), the gateway is responsible for terminating transport encryption,
routing requests, sanitizing headers, and preventing direct exposure of internal services.
This checklist specifies security requirements for gateway policy enforcement, backend network
isolation, proxy header trust boundaries, path normalization, and edge telemetry.

## 2. Scope

**In scope**

- Centralized policy enforcement and ingress routing
- Upstream backend network isolation and bypass prevention
- Untrusted forwarding header sanitization (`X-Forwarded-*`) and trusted metadata propagation
- Centralized TLS termination and cipher suite hardening
- Path normalization and routing discrepancy mitigation
- Edge rate limiting and connection flooding protection
- Centralized security logging and audit telemetry

**Out of scope**

- Specific application-level rate limiting algorithms — covered in Rate Limiting and Throttling
- Application-level business logic authorization — covered in API Authorization
- Web Application Firewall (WAF) core rule sets — covered in Network Security

## 3. Applicability

This checklist applies to all API gateways, reverse proxies (Envoy, NGINX, HAProxy, Kong, Apigee,
Tyk, AWS API Gateway, Azure API Management), and Kubernetes ingress controllers handling external
or cross-tenant API traffic.

## 4. Prerequisites

- **Access required:** API Gateway configuration files, ingress controller routing definitions,
  network security group rules, and TLS certificate bindings.
- **Permissions:** Read access to gateway configurations and network access to testing endpoints.
- **Preparation:** Obtain current routing tables, upstream target addresses, and proxy header policies.
- **Authorisation:** Active testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Passive configuration reviews carry zero operational risk.
- Active verification involving proxy header injection or path traversal probes is non-disruptive when
  conducted in test environments.

## 5. Security Checklist

### API-GATEWAY-001 Centralized Policy Enforcement and Ingress Routing Are Enforced

- **Requirement:** The API Gateway MUST act as the centralized Policy Enforcement Point (PEP) conforming to
  NIST SP 800-207 Zero Trust Architecture. All incoming traffic from untrusted networks MUST pass through the
  gateway, where TLS termination, perimeter coarse-grained authentication, request logging, and routing rules
  are enforced before traffic is forwarded to upstream internal services. The gateway's perimeter enforcement
  MUST NOT be treated as a substitute for resource-level authorization; upstream backend services retain full
  responsibility for verifying fine-grained object- and function-level access controls.
- **Security Objective:** Provide a hardened, uniform perimeter where baseline security controls are guaranteed
  across all published routes, while maintaining defense-in-depth through downstream authorization enforcement.
- **Risk:** If microservices handle internet traffic directly without gateway mediation, security policies become
  fragmented, increasing the risk of unpatched vulnerabilities, missing authentication, and inconsistent logging.
  Conversely, treating gateway authentication as sufficient without backend object-level authorization leads to
  catastrophic horizontal privilege escalation.
- **Applicability:** All external and partner-facing API services.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect enterprise network routing and DNS configurations to confirm that all public API hostnames resolve
     exclusively to API Gateway ingress IP addresses.
  2. Verify that the gateway enforces centralized policies (authentication, logging, TLS) prior to routing to upstream targets.
  3. Confirm that backend services continue to enforce individual user-, tenant-, and object-level authorization on
     forwarded requests.
  4. Confirm that no direct public DNS records or public IP addresses point directly to backend microservice instances.
- **Expected Result:** All external ingress traffic routes through the API gateway, and downstream services maintain
  resource-level authorization enforcement.
- **Evidence:** Network topology diagrams, DNS record audits, and gateway route configuration manifests.
- **Remediation:** Reroute public traffic through the API Gateway, rebind backend services to internal-only subnets,
  and verify backend controller authorization decorators.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GATEWAY-002 Backend Network Isolation and Gateway Bypass Prevention Are Enforced

- **Requirement:** Upstream backend services MUST NOT be directly accessible from untrusted external networks.
  Network security groups, firewalls, and service mesh mutual TLS (mTLS) MUST restrict ingress on backend service
  ports exclusively to authorized API Gateway IP addresses or service identities.
- **Security Objective:** Prevent attackers from bypassing API Gateway security controls (rate limiting, WAF rules,
  authentication) by establishing direct connections to backend microservices.
- **Risk:** If backend services are reachable directly over internal or public networks, attackers can bypass all
  gateway defenses and exploit unprotected internal API endpoints.
- **Applicability:** All backend microservices and origin servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review firewall rules, Kubernetes NetworkPolicies, and Cloud Security Groups protecting backend services.
  2. Attempt to connect directly to a backend service port from an external or non-gateway IP address.
  3. Verify that the connection is blocked, dropped, or refused by network boundary controls.
  4. Verify that mutual TLS (mTLS) is enforced between the gateway and upstream targets with certificate verification.
- **Expected Result:** Direct connections bypassing the gateway are blocked at the network or transport layer.
- **Evidence:** Firewall rule audits, NetworkPolicy manifests, and port scan reports demonstrating blocked direct access.
- **Remediation:** Update network access control lists (ACLs) and security groups to allow inbound traffic only from
  gateway subnet allocations.
- **References:** NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.2.1 — <https://asvs.owasp.org/>

### API-GATEWAY-003 Forwarding Header Sanitization and Trusted Metadata Propagation Are Enforced

- **Requirement:** The API Gateway MUST sanitize incoming client headers by stripping, rewriting, or strictly
  validating untrusted client-supplied forwarding headers (`X-Forwarded-For`, `X-Forwarded-Host`, `X-Forwarded-Proto`,
  and `Forwarded`). The gateway MUST overwrite or safely append the client's true socket IP to `X-Forwarded-For`.
  Internal identity headers (such as `X-User-Id` or `X-Tenant-Id`) MUST be stripped from incoming external requests
  and generated solely by the gateway after successful authentication.
- **Security Objective:** Prevent IP address spoofing, host header injection, and internal identity injection attacks
  against backend microservices.
- **Risk:** If the gateway blindly passes client-supplied forwarding headers, attackers can spoof their client IP to
  bypass IP allowlists, poison cache keys, or inject arbitrary user IDs to impersonate administrative accounts.
- **Applicability:** All API gateways and reverse proxies receiving untrusted external traffic.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an HTTP request with client-supplied headers: `X-Forwarded-For: 127.0.0.1` and `X-User-Id: admin-999`.
  2. Capture the HTTP request received by the upstream backend service in a staging environment.
  3. Verify that the backend receives the actual client IP in `X-Forwarded-For` (or a trusted appended chain) rather
     than trusting the client's spoofed value.
  4. Confirm that the incoming `X-User-Id` was stripped and replaced by the gateway's verified authentication identity.
- **Expected Result:** Untrusted client headers are stripped or sanitized; internal identity headers are created exclusively by the gateway.
- **Evidence:** Intercepted upstream request headers from integration testing and gateway header transformation policies.
- **Remediation:** Configure reverse proxy directives (e.g., `proxy_set_header X-Forwarded-For $remote_addr;` in NGINX,
  or `use_remote_address: true` in Envoy) to overwrite untrusted headers and strip internal assertion headers on ingress.
- **References:** OWASP ASVS v5.0.0, V15.3.4 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API8:2023 — <https://api-security.owasp.org/>

### API-GATEWAY-004 Centralized TLS Termination and Cipher Suite Hardening Are Enforced

- **Requirement:** The API Gateway MUST terminate external TLS connections enforcing TLS 1.3 per IETF RFC 9846
  or approved forward-secret configurations of TLS 1.2 per NIST SP 800-52 Rev. 2 (under review). Deprecated protocols
  (TLS 1.0, TLS 1.1, SSLv3) and insecure cipher suites (RC4, 3DES, CBC-mode ciphers, static RSA key exchange) MUST be
  disabled. Secure renegotiation MUST be enforced, and HTTP Strict Transport Security (HSTS) MUST be enabled.
- **Security Objective:** Ensure robust cryptographic protection for all transit traffic and prevent protocol downgrade
  or cryptographic interception attacks.
- **Risk:** Weak TLS configurations permit man-in-the-middle attackers to downgrade connections, decrypt sensitive
  API payloads, or extract credentials in transit.
- **Applicability:** All edge API gateway listeners.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan the API Gateway endpoint using an automated TLS auditing tool.
  2. Verify that attempts to connect using TLS 1.0 or TLS 1.1 are refused.
  3. Verify that only forward-secret cipher suites (ECDHE-ECDSA or ECDHE-RSA with AEAD ciphers) are accepted.
  4. Confirm that HSTS headers are returned with a `max-age` of at least 31536000 seconds.
- **Expected Result:** Ingress listeners accept only strong TLS 1.2/1.3 cipher suites and enforce HSTS.
- **Evidence:** Automated TLS scanner reports (e.g., testssl.sh or SSL Labs audit output) and gateway SSL configuration files.
- **Remediation:** Update gateway SSL/TLS configuration profiles to permit only modern cipher suites and enforce TLS 1.2 minimum.
- **References:** IETF RFC 9846 — <https://www.rfc-editor.org/info/rfc9846>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GATEWAY-005 Path Normalization and Route Discrepancy Prevention Are Enforced

- **Requirement:** The API Gateway MUST normalize request URI paths before evaluating access control policies,
  rate limits, or routing rules. Normalization MUST resolve dot-segments (`../` and `./`), decode percent-encoded
  characters, collapse consecutive slashes (`//`), and resolve case sensitivity according to target system semantics.
- **Security Objective:** Prevent path traversal bypasses and routing confusion where an attacker bypasses gateway
  access rules by submitting unnormalized URLs that the backend resolves differently.
- **Risk:** If a gateway blocks `/api/admin` but fails to normalize paths, an attacker can access the resource via
  `/api/v1/../admin` or `/api/%61dmin`, bypassing gateway perimeter checks while executing on the origin.
- **Applicability:** All API Gateway routing engines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify a protected route (e.g., `/api/admin/users`).
  2. Send requests using path variations: `/api/v1/../admin/users`, `/api//admin/users`, and `/api/%61dmin/users`.
  3. Verify that the gateway normalizes the path prior to policy evaluation and applies the same access restrictions
     as the canonical path.
  4. Confirm that the normalized path is passed to upstream targets.
- **Expected Result:** Path variations are normalized prior to policy evaluation, preventing routing bypasses.
- **Evidence:** Automated test suite logs submitting unnormalized path variants against protected routes.
- **Remediation:** Enable URI path normalization features in the gateway engine (e.g., `normalize_path: true` in Envoy
  or `merge_slashes on;` in NGINX).
- **References:** IETF RFC 9110, Section 4.2 — <https://www.rfc-editor.org/info/rfc9110>;
  OWASP API Security Top 10:2023, API8:2023 — <https://api-security.owasp.org/>

### API-GATEWAY-006 Edge Rate Limiting and Connection Throttling Are Enforced

- **Requirement:** The API Gateway MUST enforce perimeter connection limits and request rate limits to protect
  downstream microservices from volumetric flooding, slowloris attacks, and automated brute-force attempts. Rate limits
  MUST be applied per client IP address for unauthenticated requests and per client identifier/API key for authenticated
  traffic. When limits are exceeded, the gateway MUST return HTTP `429 Too Many Requests`.
- **Security Objective:** Protect backend infrastructure availability and absorb denial-of-service traffic at the perimeter.
- **Risk:** Without edge rate limiting, a single abusive client or automated botnet can saturate backend application
  threads and database connection pools, causing service-wide outages.
- **Applicability:** All external API gateway listeners.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review gateway rate-limiting configuration policies for anonymous and authenticated traffic tiers.
  2. Send a rapid burst of requests exceeding the configured rate limit threshold from a test client.
  3. Verify that the gateway intercepts excess requests and returns HTTP status code `429 Too Many Requests`.
  4. Confirm that upstream backend services receive zero traffic from the throttled requests.
- **Expected Result:** Excess requests are intercepted at the gateway edge with HTTP 429 without loading backends.
- **Evidence:** Gateway rate-limiting rule definitions and automated load test execution logs.
- **Remediation:** Configure distributed rate limiting (e.g., using Redis-backed rate limiters in Envoy, Kong, or NGINX)
  at the gateway perimeter.
- **References:** OWASP API Security Top 10:2023, API4:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-GATEWAY-007 Centralized Security Telemetry and Audit Logging Are Enforced

- **Requirement:** The API Gateway MUST generate structured, tamper-resistant access logs for every request and response.
  Logs MUST record: timestamp, client IP, authenticated client identity/API key ID, HTTP method, URI path, HTTP status code,
  latency, bytes transferred, and upstream response time. The gateway MUST redact or omit sensitive parameters (such as
  authorization tokens, passwords, and credit card numbers) from log entries.
- **Security Objective:** Provide comprehensive security observability, incident investigation telemetry, and anomaly
  detection across the API perimeter.
- **Risk:** Inadequate or fragmented gateway logging prevents security operations teams from detecting brute-force attacks,
  identifying exploited vulnerabilities, or determining the scope of a security incident.
- **Applicability:** All API Gateways handling production traffic.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send a series of authorized and unauthorized test requests to the gateway.
  2. Inspect the generated access logs in the central logging aggregation system (SIEM/log analytics).
  3. Confirm that all required telemetry fields (timestamp, IP, identity, path, status, latency) are accurately populated.
  4. Verify that `Authorization` headers, sensitive cookies, and request body secrets are masked or excluded.
- **Expected Result:** Structured access logs are uniformly generated and forwarded to SIEM with sensitive fields redacted.
- **Evidence:** Log pipeline configuration files and representative sanitized log record excerpts.
- **Remediation:** Enable JSON structured access logging on the API gateway and configure redaction filters for
  sensitive header fields.
- **References:** NIST SP 800-53 Rev. 5, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-53 Rev. 5, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-GATEWAY-001 | Centralized Policy Enforcement and Ingress Routing Are Enforced | Required | NOT-TESTED | | | | |
| API-GATEWAY-002 | Backend Network Isolation and Gateway Bypass Prevention Are Enforced | Required | NOT-TESTED | | | | |
| API-GATEWAY-003 | Forwarding Header Sanitization and Trusted Metadata Propagation Are Enforced | Required | NOT-TESTED | | | | |
| API-GATEWAY-004 | Centralized TLS Termination and Cipher Suite Hardening Are Enforced | Required | NOT-TESTED | | | | |
| API-GATEWAY-005 | Path Normalization and Route Discrepancy Prevention Are Enforced | Required | NOT-TESTED | | | | |
| API-GATEWAY-006 | Edge Rate Limiting and Connection Throttling Are Enforced | Required | NOT-TESTED | | | | |
| API-GATEWAY-007 | Centralized Security Telemetry and Audit Logging Are Enforced | Required | NOT-TESTED | | | | |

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
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 9110, _HTTP Semantics_ (June 2022) —
  <https://www.rfc-editor.org/info/rfc9110> — IETF Trust Legal Provisions
- IETF RFC 9846, _The Transport Layer Security (TLS) Protocol Version 1.3_ (July 2026) —
  <https://www.rfc-editor.org/info/rfc9846> — IETF Trust Legal Provisions
- NIST SP 800-52 Rev. 2, _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security (TLS) Implementations_ (August 2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (August 2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
