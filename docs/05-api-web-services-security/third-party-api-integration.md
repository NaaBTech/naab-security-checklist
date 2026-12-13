# Third-Party API Integration Security Checklist

## Metadata

- **Checklist ID:** API-THIRDPARTY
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

Modern enterprise applications depend heavily on external third-party software-as-a-service (SaaS) APIs for essential capabilities,
including payment processing, identity verification, geospatial mapping, transactional messaging, and AI model inference. While these
integrations accelerate development, they inherently extend the organization's trust boundary into external vendor environments. When
developers assume that data returned by external commercial APIs is inherently trustworthy, or fail to isolate outbound communication
channels, severe vulnerabilities emerge.

OWASP API Security Top 10 (2023) API10:2023 (Unsafe Consumption of APIs) highlights the risks of blindly processing third-party data,
which can introduce SQL injection, Cross-Site Scripting (XSS), Server-Side Request Forgery (SSRF), and remote code execution if external
providers are compromised or malicious payloads traverse the integration. Furthermore, third-party vendor downtime can cascade into
internal service outages unless outbound calls are safeguarded by strict timeouts, circuit breakers, egress filtering, and isolated
credential management.

This checklist establishes technical and operational security controls for designing, managing, and securing outbound integrations with
third-party APIs. It addresses threat vectors defined in OWASP API Security Top 10 (2023) API10:2023, OWASP ASVS v5.0.0, and
NIST SP 800-161 (Cybersecurity Supply Chain Risk Management).

## 2. Scope

**In scope**

- Secure storage, lifecycle management, and isolation of third-party integration credentials.
- Outbound network egress filtering and destination domain allowlisting.
- Validation, decoding, and sanitization of incoming third-party response payloads (Unsafe Consumption).
- Application resiliency, bounded connection/read timeouts, and circuit-breaker patterns.
- Strict outbound TLS transport security, certificate chain validation, and cipher suite enforcement.
- Vendor risk monitoring, SLA tracking, and incident response playbooks for third-party breaches.

**Out of scope**

- Inbound webhook receiver verification for external dispatchers is covered in
- [`webhook-security.md`](webhook-security.md). Supply chain dependency vulnerability scanning (SCA/SBOM) is addressed in Domain 09
- (`DEV-SBOM`).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

Securing third-party integrations requires treating all external APIs as untrusted external boundaries:

1. **Zero-Trust Egress:** Workloads initiating external API requests must route through egress gateways or forward proxies that restrict
   outbound connections strictly to whitelisted external hostnames on authorized ports.
2. **Credential Isolation:** Third-party API keys and OAuth secrets are provisioned from dedicated secrets vaults (e.g., HashiCorp Vault),
   never hardcoded in application repositories, and segregated between staging and production tiers.
3. **Unsafe Consumption Defenses:** Responses returned by third-party APIs must be subjected to the same rigorous schema validation,
   sanitization, and output encoding applied to untrusted user input before being stored in databases or reflected in user interfaces.
4. **Resiliency and Fault Tolerance:** Outbound HTTP clients must enforce explicit timeouts and circuit breakers, ensuring external vendor
   latency spikes do not exhaust internal connection pools or crash dependent microservices.

## 4. Prerequisites

- **Access required:** Read access to API gateway definitions, service configuration,
  authentication/validation middleware, and OpenAPI/GraphQL schemas.
- **Permissions:** Read-only access to staging or test API endpoints and configuration repositories.
- **Preparation:** Confirm endpoint inventory and coordinate test traffic windows with API service
  owners.
- **Authorisation:** Verification must be executed by, or with written authorization of, the API and
  platform owners within agreed scope.

Auditing third-party API integration security combines source code review, egress traffic analysis, and fault injection:

- **Credential Storage Audit:** Inspect application source code, configuration files, and CI/CD pipelines to ensure no external API keys
  are hardcoded or checked into repositories.
- **Egress Firewall Testing:** Attempt to initiate outbound HTTP/HTTPS connections from application containers to unauthorized external
  domains to confirm that egress controls drop unauthorized traffic.
- **Payload Fuzzing (Unsafe Consumption):** Mock third-party responses containing malicious injection strings (SQLi, XSS, XXE, oversized
  strings) to verify that internal services validate and sanitize third-party data before persistence.
- **Fault and Latency Injection:** Inject artificial network delays and timeouts into outbound third-party calls to confirm that clients
  fail fast, trip circuit breakers, and degrade gracefully without cascading failures.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### API-THIRDPARTY-001 External Credential Isolation and Secret Storage

- **Requirement:** All authentication credentials utilized to authenticate with third-party APIs (including API keys, OAuth client
  secrets, bearer tokens, and private mTLS certificates) MUST be stored in dedicated enterprise secrets management platforms (e.g.,
  HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager). Third-party credentials MUST NOT be hardcoded in source
  code, committed to version control repositories, or embedded in container images. Production third-party credentials MUST be strictly
  isolated from non-production environments, with each environment utilizing distinct, independent vendor accounts and credentials.
- **Security Objective:** Prevent third-party credentials from leaking through source repositories, configuration files, or compromised
  staging environments, protecting organizational vendor accounts from unauthorized access.
- **Risk:** Hardcoded vendor credentials committed to repositories allow unauthorized actors to hijack commercial vendor accounts,
  triggering data theft, fraudulent transactions, and catastrophic financial exhaustion.
- **Applicability:** All applications and microservices that consume external commercial or partner APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute automated secret detection scans (e.g., git-secrets, truffleHog) across application source repositories.
  2. Verify that no third-party API keys or secrets are stored in plaintext configuration files or environment files.
  3. Inspect deployment configurations to confirm that secrets are dynamically injected from secret vaults at runtime.
  4. Compare credentials used in staging against production to verify complete cryptographic independence.
- **Expected Result:** Third-party credentials are securely retrieved from vaults, completely absent from code, and segregated across tiers.
- **Evidence:** Automated secret-scanning audit reports, secrets vault integration code snippets, and credential rotation logs.
- **Remediation:** Remove all hardcoded vendor keys, migrate credentials to an enterprise secret manager, and inject them as runtime
  environment variables or short-lived vault tokens.
- **References:** OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-THIRDPARTY-002 Outbound Network Egress Filtering and Domain Allowlisting

- **Requirement:** Application servers, microservice containers, and serverless functions that consume third-party APIs MUST be
  restricted by network egress firewalls, cloud security groups, or forward egress proxies to an explicit allowlist of authorized
  destination domain names and ports (typically port 443). Outbound network traffic to unauthorized external IP addresses, domains, or
  ports MUST be dropped by default. Egress proxy logs MUST record all outbound connection attempts with timestamps, destination hostnames,
  and source workload identifiers.
- **Security Objective:** Prevent compromised application workloads from establishing command-and-control (C2) connections, exfiltrating
  data to attacker servers, or participating in external port scanning.
- **Risk:** Without egress controls, an attacker who achieves remote code execution or SSRF on an internal microservice can freely
  exfiltrate databases to arbitrary external IP addresses or download malicious second-stage tooling.
- **Applicability:** All network environments hosting applications that initiate outbound API connections.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect network firewall rules, cloud security groups, or egress proxy configurations for application subnets.
  2. Attempt to initiate an outbound HTTPS request from an application container to an unauthorized external domain.
  3. Verify that the egress firewall or proxy drops the unauthorized connection.
  4. Initiate an outbound request to an authorized third-party vendor domain and verify successful connectivity.
  5. Inspect egress proxy audit logs to verify that outbound connections are logged with full contextual metadata.
- **Expected Result:** Outbound network connections are restricted strictly to whitelisted third-party destinations; all others are dropped.
- **Evidence:** Network firewall configuration exports, egress testing logs, and proxy access log excerpts.
- **Remediation:** Configure egress network security policies (e.g., Kubernetes Cilium NetworkPolicy, cloud egress firewalls, or Squid
  forward proxies) with a default-deny rule, allowing traffic only to verified third-party vendor hostnames.
- **References:** NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>

### API-THIRDPARTY-003 Third-Party Response Validation and Sanitization (Unsafe Consumption)

- **Requirement:** Data returned by third-party APIs MUST be treated as untrusted input. Applications MUST validate the schema, data
  types, field lengths, and character encodings of all third-party response payloads before processing, storing, or reflecting that data.
  Where third-party data is persisted to relational or NoSQL databases, parameterized queries MUST be enforced to prevent indirect SQL
  injection. Where third-party text is presented in web or mobile user interfaces, context-aware output encoding MUST be applied to
  prevent Cross-Site Scripting (XSS).
- **Security Objective:** Protect internal systems and end users from compromise when consuming data from third-party APIs, eliminating
  vulnerabilities arising from compromised or rogue vendor data (OWASP API10:2023).
- **Risk:** If a third-party vendor is compromised, or if a third-party API allows user-supplied content without sanitization, malicious
  payloads injected into the vendor service will execute within internal applications upon consumption.
- **Applicability:** All applications that ingest and process response data from external APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect integration service code to verify that third-party responses are parsed into strictly validated DTO models.
  2. Mock a third-party response containing SQL injection strings (`' OR 1=1--`) and XSS payloads (`<script>alert(1)</script>`).
  3. Verify that internal database persistence uses parameterized queries and that SQL injection fails.
  4. Verify that data rendered on the frontend is safely HTML-encoded and does not execute script tags.
  5. Verify that oversized or malformed third-party payloads are rejected by schema validators with appropriate error handling.
- **Expected Result:** Third-party data is strictly validated and sanitized; malicious payloads cannot trigger injection or XSS flaws.
- **Evidence:** Automated integration test logs demonstrating safe handling of malicious third-party response fixtures.
- **Remediation:** Implement schema validation on all third-party client responses (e.g., using Zod, Pydantic, or Jackson DTOs) and
  ensure database and frontend layers enforce standard parameterized queries and output encoding.
- **References:** OWASP API Security Top 10 (2023), API10:2023 — <https://api-security.owasp.org/>;
  OWASP ASVS v5.0.0, V1.2.1, V1.2.4 — <https://asvs.owasp.org/>

### API-THIRDPARTY-004 Integration Resiliency, Timeouts, and Circuit Breakers

- **Requirement:** All outbound HTTP clients communicating with third-party APIs MUST enforce explicit, bounded timeouts
  calibrated per integration (connect and read timeouts sized to the operation — a short default such as connect ≤3s /
  read ≤10s suits interactive calls, while legitimately long operations need their own documented budget). Unlimited
  timeouts MUST NOT be permitted. Circuit breakers that fail fast under consecutive failures MUST protect integrations.
  Retries MUST be strictly limited and idempotency-aware: automatic exponential-backoff retries are permitted only for
  idempotent operations (or with idempotency keys), never unconditionally — retrying a non-idempotent POST after a
  timeout can duplicate charges and orders (cf. ASVS V13.1.3: short timeouts, and disable or strictly limit retries for
  synchronous HTTP calls).
- **Security Objective:** Prevent external third-party outages and latency spikes from cascading into internal microservice thread
  starvation, memory exhaustion, and complete application collapse.
- **Risk:** Without strict timeouts, an external vendor outage causes internal HTTP worker threads to hang indefinitely waiting for
  responses, quickly consuming all server thread pools and crashing the entire application.
- **Applicability:** All outbound HTTP, gRPC, and REST clients connecting to external services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect client library configurations across all outbound integration services.
  2. Verify that explicit connection and socket/read timeout values are configured on every client instance.
  3. Inject synthetic network delays (e.g., 30-second delay) on the third-party endpoint using an HTTP mock proxy.
  4. Verify that the client aborts the request within the configured timeout window (e.g., 10 seconds).
  5. Verify that repetitive failures trip the circuit breaker open, resulting in immediate fallback responses.
- **Expected Result:** Outbound calls fail fast on timeout thresholds, and circuit breakers prevent thread pool depletion.
- **Evidence:** HTTP client configuration excerpts and automated chaos testing logs showing timeout enforcement and circuit tripping.
- **Remediation:** Configure HTTP client connection pools with explicit connect and read timeouts (e.g., Axios `timeout`, OkHttp
  `connectTimeout`/`readTimeout`), and wrap calls in resilience libraries (e.g., Resilience4j, Polly).
- **References:** NIST SP 800-53 Rev. 5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V13.1.3, V16.5.2 — <https://asvs.owasp.org/>

### API-THIRDPARTY-005 Strict Outbound TLS Verification and Certificate Validation

- **Requirement:** All outbound connections to third-party APIs MUST enforce Transport Layer Security (TLS 1.2 or TLS 1.3) with strict
  certificate validation. Outbound HTTP clients MUST verify the remote server certificate against an authoritative system trust store,
  verify the certificate's identity by RFC 9525 hostname verification (matching the
  intended hostname against the certificate's SANs — sending SNI selects the virtual host
  but is not itself proof of identity), and ensure the certificate is within its validity
  period. Revocation checking (OCSP/CRL stapling) MUST be enforced where the platform
  client supports it for the integration's risk tier; it is not assumed of general-purpose
  clients by default. Disabling certificate validation
  (e.g., setting `rejectUnauthorized: false`, `verify=False`, or trusting all certificates) in production or non-production code MUST be
  strictly prohibited and enforced via automated static code analysis.
- **Security Objective:** Defend outbound third-party communications against adversary-in-the-middle (AITM) eavesdropping and traffic
  interception.
- **Risk:** Disabling TLS certificate validation allows attackers on the network path to intercept API credentials, tamper with
  financial transactions, and inject fraudulent data without detection.
- **Applicability:** All outbound HTTP clients communicating across external networks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Perform static code analysis across all application repositories to search for insecure TLS bypass flags (`verify=False`,
     `trustAllCerts`, `rejectUnauthorized: false`).
  2. Configure an intercepting proxy with a self-signed, untrusted certificate along the outbound network path.
  3. Attempt an outbound third-party API call through the untrusted proxy.
  4. Verify that the HTTP client aborts the TLS handshake immediately with a certificate validation error.
  5. Verify that outbound connections negotiate TLS 1.2 or TLS 1.3 with approved modern cipher suites.
- **Expected Result:** Outbound clients strictly enforce certificate validation and immediately reject invalid or self-signed certificates.
- **Evidence:** Static code analysis reports and automated test transcripts demonstrating TLS validation enforcement.
- **Remediation:** Remove all insecure TLS flags from client libraries, ensure applications consume system root CA stores, and block
  pull requests containing insecure TLS bypass code via CI/CD linting rules.
- **References:** IETF RFC 9846 — <https://www.rfc-editor.org/info/rfc9846>; IETF RFC 9525 —
  <https://www.rfc-editor.org/info/rfc9525>; OWASP ASVS v5.0.0, V12.1.1, V12.1.2 — <https://asvs.owasp.org/>

### API-THIRDPARTY-006 Third-Party Vendor Risk Monitoring and Incident Playbooks

- **Requirement:** Organizations MUST establish formal operational procedures and incident response runbooks for managing third-party
  API risks. Procedures MUST include continuous monitoring of vendor availability and security advisories, automated alerts for vendor
  SLA breaches, and documented emergency runbooks for revoking external credentials, failing over to alternative providers, or gracefully
  disabling affected third-party integrations in the event of an external vendor security breach.
- **Security Objective:** Ensure operational readiness to contain and mitigate security incidents originating from compromised third-party
  service providers.
- **Risk:** When a third-party vendor experiences a security breach, organizations without predefined incident runbooks suffer prolonged
  exposure, delayed credential revocation, and potential secondary compromises.
- **Applicability:** All security operations teams, site reliability engineering (SRE) teams, and vendor management personnel.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review organizational third-party incident response runbooks and vendor risk management documentation.
  2. Verify that procedures exist for immediately rotating or revoking vendor API credentials during security incidents.
  3. Check whether critical integrations have documented fallback providers or graceful degradation modes.
  4. Verify that vendor security advisory feeds or status pages are monitored by security operations.
  5. Confirm that a third-party incident response tabletop exercise has been conducted within the past 12 months.
- **Expected Result:** Documented incident playbooks exist for third-party breaches, enabling rapid containment and credential revocation.
- **Evidence:** Incident response runbooks, tabletop exercise after-action reports, and vendor monitoring configuration screenshots.
- **Remediation:** Author and publish a Third-Party API Incident Response Playbook detailing credential rotation workflows, feature-flag
  disablement switches, and vendor notification contact lists.
- **References:** NIST SP 800-161, IR-4 — <https://csrc.nist.gov/pubs/sp/800/161/final>;
  NIST SP 800-61 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-THIRDPARTY-001 | External Credential Isolation and Secret Storage | Required | NOT-TESTED | | | | |
| API-THIRDPARTY-002 | Outbound Network Egress Filtering and Domain Allowlisting | Required | NOT-TESTED | | | | |
| API-THIRDPARTY-003 | Third-Party Response Validation and Sanitization (Unsafe Consumption) | Required | NOT-TESTED | | | | |
| API-THIRDPARTY-004 | Integration Resiliency, Timeouts, and Circuit Breakers | Required | NOT-TESTED | | | | |
| API-THIRDPARTY-005 | Strict Outbound TLS Verification and Certificate Validation | Required | NOT-TESTED | | | | |
| API-THIRDPARTY-006 | Third-Party Vendor Risk Monitoring and Incident Playbooks | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- IETF TLS 1.3 (RFC 9846) — <https://www.rfc-editor.org/info/rfc9846> — IETF-TRUST-LEGAL
- IETF Service Identity in TLS (RFC 9525) — <https://www.rfc-editor.org/info/rfc9525> — IETF-TRUST-LEGAL
- Cybersecurity Supply Chain Risk Management Practices (1) — <https://csrc.nist.gov/pubs/sp/800/161/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> —
  US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
