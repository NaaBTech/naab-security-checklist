# Public API Service — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to publicly consumed, documented APIs — REST, GraphQL, gRPC, and
webhook-producing or webhook-consuming services — exposed over the internet to
external developers, partner integrations, mobile clients, or third-party apps.

This profile does **not** cover:

- Browser-rendered web pages, cookies, and CSRF flows, covered by
  [Internet-Facing Web Application](internet-facing-web-application.md).
- Multi-tenant SaaS data partitioning across customer workspaces, covered by
  [SaaS Multi-Tenant Platform](saas-multi-tenant-platform.md).
- Underlying Linux/Windows host OS hardening or container orchestration,
  covered by [03 · Server & OS Security](../03-server-os-security/index.md) and
  [Kubernetes Cluster](kubernetes-cluster.md).
- Database engine hardening, covered by
  [06 · Database Security](../06-database-security/index.md).
- Enterprise governance and third-party vendor risk management in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) (planned), whose
  controls are not yet authored (data privacy classification, URL/field sensitivity, and
  schema minimization controls are drawn from
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)).

The authoritative requirement, verification procedure, evidence, and remediation
for each control live in its defining checklist. **This profile never restates
control text.** It maps which controls apply to a public API service, how edge
gateways and authorization layers interact, and in what order to verify them.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| [02 · Network Security](../02-network-security/index.md) | Authored | Controlled edge termination and application-layer resource bounding (`NET-EXPOSE`, `NET-DDOS`). |
| [05 · API & Web Services Security](../05-api-web-services-security/index.md) | Authored | API inventory, gateway enforcement, BOLA/BFLA, schema validation, OAuth 2.0/JWT, rate limiting, and lifecycle (`API-*`). |
| [09 · DevSecOps & Application Security](../09-devsecops-security/index.md) | Authored | Correlation of dynamic API scanning with static and dependency findings (`DEV-DAST`). |
| [10 · Identity & Access Management](../10-identity-access-security/index.md) | Authored | Sender-constrained tokens and multi-hop subject propagation (`IAM-SSO`, `IAM-ABAC`). |
| [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) | Authored | TLS protocol baseline and Encrypted Client Hello adoption (`CRY-TLS`). |
| [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Authored | Credential/token redaction in logs and alert enrichment (`LOG-SECURITY`, `LOG-ALERTS`). |
| [15 · Incident Response](../15-incident-response/index.md) | Authored | Automated SOAR containment playbooks with human approval gates (`IR-CONTAINMENT`). |
| [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md) | Authored | Public DNSSEC signing, subdomain takeover prevention, and Certificate Transparency monitoring (`EDM-*`). |
| [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) | Authored | API URL query sensitivity prohibition, DTO field masking, and schema-level data minimization. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Planned | API governance, third-party consumer agreements, and risk acceptance (controls not yet authored). |

## Required baseline controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`NET-EXPOSE-003`](../02-network-security/network-exposure-management.md) | Terminate internet-facing services at a controlled edge | Expose public APIs solely through a hardened API gateway or edge proxy. |
| [`NET-DDOS-003`](../02-network-security/ddos-protection.md) | Bound application-layer resource consumption | Enforce request timeouts, payload caps, and query complexity limits at the edge. |
| [`API-INVENTORY-001`](../05-api-web-services-security/api-inventory-exposure.md) | Maintain a centralized machine-readable API catalog | Publish authoritative OpenAPI, GraphQL, or Protobuf specs for every exposed route. |
| [`API-GATEWAY-001`](../05-api-web-services-security/api-gateway-security.md) | Enforce centralized gateway policy and ingress routing | Validate auth, schema, rate limits, and routing rules before reaching backends. |
| [`API-GATEWAY-002`](../05-api-web-services-security/api-gateway-security.md) | Isolate backend networks to prevent gateway bypass | Restrict backend service ingress to mTLS or private VPC links from the gateway. |
| [`API-AUTH-001`](../05-api-web-services-security/api-authentication.md) | Require authentication on all non-public endpoints | Fail closed on missing or invalid bearer tokens and API keys. |
| [`API-BOLA-001`](../05-api-web-services-security/broken-object-level-authorization.md) | Enforce object-level authorization on every data access | Verify caller ownership or tenant scope for every object ID in path, query, or body. |
| [`API-BFLA-001`](../05-api-web-services-security/broken-function-level-authorization.md) | Segregate and restrict administrative API endpoints | Separate internal/admin operations from public routes and enforce role checks. |
| [`API-INPUT-001`](../05-api-web-services-security/input-validation.md) | Enforce schema-first contract validation | Reject unknown properties, invalid types, and malformed payloads at ingress. |
| [`API-OUTPUT-001`](../05-api-web-services-security/output-filtering.md) | Serialize responses through explicit DTOs | Strip internal database fields, stack traces, and unrequested attributes. |
| [`API-RATELIMIT-001`](../05-api-web-services-security/rate-limiting-throttling.md) | Enforce tiered multi-dimensional rate limiting | Quota by API client, token subject, IP, and endpoint cost to block abuse. |
| [`API-JWT-001`](../05-api-web-services-security/jwt-security.md) | Allowlist JWT algorithms and reject `none` | Pin asymmetric signing algorithms (`ES256`/`RS256`) and verify JWKS key IDs safely. |
| [`API-OAUTH2-001`](../05-api-web-services-security/oauth2-security.md) | Enforce PKCE for OAuth 2.0 Authorization Code flows | Reject authorization code requests from public/mobile clients lacking `S256` PKCE. |
| [`API-VERSION-001`](../05-api-web-services-security/api-versioning-deprecation.md) | Maintain an explicit immutable API versioning strategy | Version endpoints cleanly and retire deprecated versions to prevent zombie APIs. |
| [`CRY-TLS-001`](../12-cryptography-secrets/tls-configuration.md) | Enforce the organizational TLS baseline | Require TLS 1.2/1.3 across public listeners and disable plaintext HTTP APIs. |
| [`DPB-SENSITIVE-002`](../11-data-privacy-security/sensitive-data-protection.md) | Prohibit sensitive data in URLs and query strings | Require bearer tokens, API keys, and PII to travel in headers or request bodies rather than query strings. |
| [`DPB-MASKING-001`](../11-data-privacy-security/data-masking.md) | Mask and minimize sensitive fields in API responses | Enforce explicit response DTO schemas that omit or mask sensitive fields not required by the caller. |
| [`DPB-DESIGN-002`](../11-data-privacy-security/privacy-by-design.md) | Minimize personal data across schemas and telemetry | Strip unnecessary personal attributes at API schema and telemetry layers before storage or forwarding. |
| [`EDM-DNSSEC-001`](../16-email-dns-domain-security/dnssec-security.md) | Sign public API domains with DNSSEC | Protect public API DNS answers from forgery or cache poisoning. |
| [`EDM-HIJACK-003`](../16-email-dns-domain-security/domain-hijacking-protection.md) | Eliminate dangling API subdomains and endpoints | Sweep unused CNAME/A targets pointing to decommissioned cloud API gateways or apps. |
| [`EDM-CT-001`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) | Monitor CT logs continuously for API domains | Alert promptly on unrecognized precertificates targeting API hostnames. |
| [`LOG-SECURITY-005`](../13-logging-monitoring/security-logging.md) | Redact credentials and tokens from logs | Scrub `Authorization` headers, API keys, and PII before central log shipping. |

## Recommended additional controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`API-AUTH-003`](../05-api-web-services-security/api-authentication.md) | Use mutual TLS for high-privilege integrations | Require client certificates for B2B partner APIs and privileged service callers. |
| [`API-KEYS-005`](../05-api-web-services-security/api-key-management.md) | Manage API key lifecycle and graceful rotation | Support overlapping active keys with expiration windows for external consumers. |
| [`API-OAUTH2-006`](../05-api-web-services-security/oauth2-security.md) | Adopt sender-constrained access tokens (DPoP or mTLS) | Prevent stolen bearer token replay across third-party API consumers. |
| [`API-RATELIMIT-004`](../05-api-web-services-security/rate-limiting-throttling.md) | Expose transparent rate-limit telemetry headers | Return `RateLimit` and `Retry-After` headers so legitimate clients back off cleanly. |
| [`API-INVENTORY-006`](../05-api-web-services-security/api-inventory-exposure.md) | Audit schema and contract drift automatically | Compare live traffic and deployed routes against the OpenAPI/GraphQL catalog. |
| [`API-THIRDPARTY-006`](../05-api-web-services-security/third-party-api-integration.md) | Monitor upstream API risk and maintain playbooks | Prepare circuit-breaker and failover plans for external APIs your service consumes. |
| [`DEV-DAST-007`](../09-devsecops-security/dynamic-application-security-testing.md) | Correlate DAST API findings with SAST and SCA | Link runtime OpenAPI fuzzing results to source code and dependency fixes in CI/CD. |
| [`LOG-ALERTS-003`](../13-logging-monitoring/alert-management.md) | Enrich and deduplicate security alerts | Group burst 401/403/429 spikes by client ID and IP before paging responders. |

## Advanced controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`IAM-SSO-005`](../10-identity-access-security/single-sign-on.md) | Enforce sender-constrained tokens and asymmetric client auth | Mandate `private_key_jwt` and DPoP/mTLS binding for high-risk public APIs. |
| [`IAM-ABAC-006`](../10-identity-access-security/attribute-based-access-control.md) | Preserve originating subject identity across multi-hop calls | Propagate verified caller context (token exchange) rather than trusting broad service creds. |
| [`CRY-TLS-006`](../12-cryptography-secrets/tls-configuration.md) | Adopt Encrypted Client Hello for SNI metadata protection | Protect API hostname privacy on public edges where client stacks support ECH. |
| [`IR-CONTAINMENT-006`](../15-incident-response/incident-containment.md) | Automate SOAR containment with human approval gates | Trigger rapid API client/token revocation workflows on confirmed BOLA scraping. |

## Implementation notes

### Gateway-to-service trust and contract enforcement

An API gateway only secures public endpoints if direct paths to backend
microservices are closed (`API-GATEWAY-002`). Enforce schema-first request
validation (`API-INPUT-001`) against an authoritative catalog
(`API-INVENTORY-001`) at the gateway, and strip untrusted forwarding headers so
backends rely solely on gateway-verified identity metadata.

### Authorization beyond authentication

Valid JWT or OAuth 2.0 tokens (`API-JWT-001`, `API-OAUTH2-001`) prove caller
identity, not resource entitlement. Public APIs frequently fail on Broken Object
Level Authorization (`API-BOLA-001`) and Broken Function Level Authorization
(`API-BFLA-001`), which must be enforced inside backend service logic on every
request using explicit object ownership checks and response DTO filtering
(`API-OUTPUT-001`).

### Protocol-specific additions

Where the public API exposes GraphQL or gRPC rather than REST alone, pair the
baseline above with the dedicated protocol checklists — `API-GRAPHQL` (query
depth, cost analysis, introspection disablement) or `API-GRPC` (protobuf
constraints, reflection disablement, mTLS) — and `API-WEBHOOK` if delivering
outbound event callbacks.

## Important dependencies

- **Depends on:** `API-INVENTORY-001` — schema validation (`API-INPUT-001`),
  drift detection (`API-INVENTORY-006`), and versioning retirement
  (`API-VERSION-001`) cannot operate reliably without a machine-readable catalog
  of every live endpoint.
- **Depends on:** `API-GATEWAY-002` — gateway authentication (`API-AUTH-001`)
  and tiered rate limiting (`API-RATELIMIT-001`) are ineffective if callers can
  connect directly to backend service ports or unmapped load balancers.
- **Apply in order:** `CRY-TLS-001` → `API-GATEWAY-001` → `API-GATEWAY-002` →
  `API-AUTH-001` → `API-JWT-001` → `API-BOLA-001` → `API-OUTPUT-001`. Transport
  and gateway isolation precede token verification, which in turn feeds verified
  subject claims into object-level authorization and DTO output filtering.
- **Operational interplay:** `LOG-SECURITY-005` and `API-RATELIMIT-001` operate
  together under credential stuffing or scraping attacks: rate limiting bounds
  extraction volume while redacted security logs retain client IDs and request
  outcomes for `LOG-ALERTS-003` and `IR-CONTAINMENT-006` without leaking bearer
  tokens into the SIEM.

## Control references

- [`NET-EXPOSE`](../02-network-security/network-exposure-management.md) — edge
  exposure inventory and controlled perimeter termination.
- [`NET-DDOS`](../02-network-security/ddos-protection.md) — application-layer
  resource bounding and DDoS mitigation.
- [`API-INVENTORY`](../05-api-web-services-security/api-inventory-exposure.md)
  — machine-readable API catalogs and shadow/zombie API discovery.
- [`API-GATEWAY`](../05-api-web-services-security/api-gateway-security.md) —
  gateway routing, backend isolation, and header sanitization.
- [`API-AUTH`](../05-api-web-services-security/api-authentication.md) — endpoint
  authentication and mTLS integration.
- [`API-BOLA`](../05-api-web-services-security/broken-object-level-authorization.md)
  — object-level authorization enforcement.
- [`API-BFLA`](../05-api-web-services-security/broken-function-level-authorization.md)
  — function-level and administrative endpoint authorization.
- [`API-INPUT`](../05-api-web-services-security/input-validation.md) —
  schema-first validation and payload limits.
- [`API-OUTPUT`](../05-api-web-services-security/output-filtering.md) — DTO
  serialization and error sanitization.
- [`API-RATELIMIT`](../05-api-web-services-security/rate-limiting-throttling.md)
  — tiered rate limiting and telemetry headers.
- [`API-JWT`](../05-api-web-services-security/jwt-security.md) — JWT algorithm
  allowlisting and key lifecycle.
- [`API-OAUTH2`](../05-api-web-services-security/oauth2-security.md) — OAuth
  2.0 PKCE, client auth, and sender-constrained tokens.
- [`API-KEYS`](../05-api-web-services-security/api-key-management.md) — API
  key generation, hashing, and rotation.
- [`API-VERSION`](../05-api-web-services-security/api-versioning-deprecation.md)
  — API versioning, deprecation, and retirement.
- [`API-THIRDPARTY`](../05-api-web-services-security/third-party-api-integration.md)
  — upstream third-party API consumption controls.
- [`DEV-DAST`](../09-devsecops-security/dynamic-application-security-testing.md)
  — schema-driven dynamic API testing in CI/CD.
- [`IAM-SSO`](../10-identity-access-security/single-sign-on.md) — sender
  constraints and confidential client authentication.
- [`IAM-ABAC`](../10-identity-access-security/attribute-based-access-control.md)
  — multi-hop subject identity preservation.
- [`DPB-SENSITIVE`](../11-data-privacy-security/sensitive-data-protection.md) — URL and
  query-string sensitive data prohibition.
- [`DPB-MASKING`](../11-data-privacy-security/data-masking.md) — API response masking
  and field minimization.
- [`DPB-DESIGN`](../11-data-privacy-security/privacy-by-design.md) — schema and API
  contract data minimization.
- [`CRY-TLS`](../12-cryptography-secrets/tls-configuration.md) — organizational
  TLS baseline and ECH adoption.
- [`LOG-SECURITY`](../13-logging-monitoring/security-logging.md) — structured
  logging and token redaction.
- [`LOG-ALERTS`](../13-logging-monitoring/alert-management.md) — alert
  enrichment and deduplication.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) —
  automated containment playbooks.
- [`EDM-DNSSEC`](../16-email-dns-domain-security/dnssec-security.md) — DNSSEC zone signing
  for API domains.
- [`EDM-HIJACK`](../16-email-dns-domain-security/domain-hijacking-protection.md) —
  dangling API subdomain takeover prevention.
- [`EDM-CT`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) — CT log
  monitoring across API trees.

## Sources

- OWASP API Security Top 10:2023 —
  <https://api-security.owasp.org/>
- OWASP Application Security Verification Standard (ASVS) 5.0.0 —
  <https://asvs.owasp.org/>
- NIST SP 800-53 Rev. 5 (Release 5.2.0), Security and Privacy Controls —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- IETF RFC 9700, Best Current Practice for OAuth 2.0 Security —
  <https://www.rfc-editor.org/info/rfc9700>
- IETF RFC 8725, JSON Web Token Best Current Practices —
  <https://www.rfc-editor.org/info/rfc8725>
- IETF RFC 9449, OAuth 2.0 Demonstrating Proof of Possession (DPoP) —
  <https://www.rfc-editor.org/info/rfc9449>
- IETF RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3 —
  <https://www.rfc-editor.org/info/rfc9846>
- OpenAPI Specification 3.1.0 —
  <https://spec.openapis.org/oas/v3.1.0>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
