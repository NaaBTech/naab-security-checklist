# API Inventory and Exposure Management Security Checklist

## Metadata

- **Checklist ID:** API-INVENTORY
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

As organizations scale their digital architectures and embrace microservices, the volume and diversity of application programming
interfaces expand rapidly. Without centralized visibility and rigorous exposure governance, organizations suffer from severe visibility
blind spots: uncataloged "shadow" APIs deployed outside standard governance, abandoned "zombie" APIs remaining online after deprecation,
and improperly exposed non-production endpoints operating with lax security controls. These unmonitored endpoints represent prime targets
for malicious reconnaissance and breach attempts, as categorized under OWASP API Security Top 10 (2023) API9:2023 (Improper Inventory
Management).

Effective API inventory and exposure management establishes continuous visibility and control across the entire API attack surface.
By maintaining machine-readable API catalogs (OpenAPI 3.x), deploying automated network and gateway discovery tools to detect shadow
services, strictly isolating non-production environments from public networks, restricting public access to interactive documentation
and debug endpoints, and actively detecting contract drift, organizations ensure that every exposed endpoint is accounted for and
hardened.

This checklist establishes mandatory and recommended controls for identifying, cataloging, governing, and restricting the exposure of
API endpoints across public, partner, and internal network domains. It aligns with OWASP API Security Top 10 (2023) API9:2023,
OWASP ASVS v5.0.0, and NIST SP 800-53 Rev. 5 asset management controls.

## 2. Scope

**In scope**

- Establishing and maintaining a centralized, machine-readable API asset inventory (OpenAPI 3.x).
- Automated discovery and detection of unmanaged shadow and rogue API endpoints.
- Continuous tracking of endpoint invocation traffic to identify and decommission zombie APIs.
- Strict network and data segregation between non-production and production API environments.
- Access control, authentication, and suppression of interactive API documentation (Swagger UI) and debug endpoints.
- Automated schema drift auditing comparing live production traffic against registered contracts.

**Out of scope**

- Deprecation signaling headers (RFC 8594, RFC 9745) are covered in
- [`api-versioning-deprecation.md`](api-versioning-deprecation.md). Network perimeter firewall rules are governed in Domain 02
- (`NET-FW`).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

API exposure management relies on continuous discovery, contract alignment, and boundary enforcement:

1. **Authoritative API Catalog:** Every API must have an owner, a documented business purpose, and an authoritative OpenAPI 3.x contract
   defining endpoints, authentication schemes, and data classification levels.
2. **Shadow API Discovery:** Active and passive telemetry—including API gateway access logs, DNS query logging, cloud infrastructure
   scans, and eBPF kernel network monitoring—detects endpoints that receive live traffic without being registered in the central catalog.
3. **Zombie API Lifecycle:** Endpoints with zero or declining traffic, or belonging to abandoned microservices, are flagged for
   systematic decommissioning, preventing unpatched legacy code from remaining exposed.
4. **Environment Isolation:** Development, staging, and UAT endpoints must never run on public IP addresses or share database infrastructure
   with production systems.
5. **Debug and Administrative Exposure:** Diagnostic routes (e.g., `/actuator`, `/debug`, `/metrics`, Swagger UI consoles) expose
   actionable reconnaissance data and must be restricted to internal management networks.

## 4. Prerequisites

- **Access required:** Read access to API gateway definitions, service configuration,
  authentication/validation middleware, and OpenAPI/GraphQL schemas.
- **Permissions:** Read-only access to staging or test API endpoints and configuration repositories.
- **Preparation:** Confirm endpoint inventory and coordinate test traffic windows with API service
  owners.
- **Authorisation:** Verification must be executed by, or with written authorization of, the API and
  platform owners within agreed scope.

Evaluating API inventory and exposure controls combines passive catalog verification and active attack surface scanning:

- **Catalog Completeness Audit:** Cross-reference registered OpenAPI contracts against live DNS records, reverse proxy routing rules,
  and gateway ingress configurations to identify unregistered routes.
- **External Attack Surface Reconnaissance:** Execute automated discovery scans (e.g., directory brute forcing, subdomain enumeration,
  historical certificate transparency logs) to identify exposed staging or development APIs on public IP ranges.
- **Documentation and Debug Endpoint Probing:** Scan production hostnames for common debug paths (`/swagger-ui`, `/swagger.json`,
  `/openapi.json`, `/actuator/env`, `/graphiql`, `/_debug`) to verify access is blocked with HTTP 401, 403, or 404.
- **Traffic Drift Auditing:** Analyze sample production gateway request logs against registered schema models to detect uncataloged
  parameters or undocumented endpoint paths.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### API-INVENTORY-001 Centralized Machine-Readable API Catalog

- **Requirement:** Organizations MUST maintain a centralized, authoritative, and continuously updated inventory catalog of all API
  services and endpoints in a standardized machine-readable format (e.g., OpenAPI 3.x). The inventory MUST document every endpoint's
  URL path, supported HTTP methods, required authentication and authorization mechanisms, data sensitivity classifications (e.g.,
  public, internal, confidential, PII), rate-limiting tier, owning engineering team, and associated source repository.
- **Security Objective:** Provide complete visibility over the organizational API attack surface, ensuring all exposed endpoints
  are subjected to security governance, monitoring, and compliance reviews.
- **Risk:** Without an authoritative API catalog, security teams cannot evaluate compliance, monitor vulnerabilities, or respond
  effectively to incidents across unknown or unmonitored endpoints.
- **Applicability:** All software engineering teams and API services across the enterprise.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Access the enterprise developer portal or centralized API catalog repository.
  2. Select a representative sample of production microservices and verify that corresponding OpenAPI contracts exist.
  3. Validate that each contract includes mandatory metadata: owning team, auth type, and data classification tags.
  4. Compare the catalog against API gateway routing tables to ensure 100% coverage of routed paths.
- **Expected Result:** A machine-readable API catalog exists, covering all active endpoints with complete governance metadata.
- **Evidence:** Centralized API registry repository links, sample OpenAPI 3.x contracts, and gateway route synchronization logs.
- **Remediation:** Implement an automated catalog pipeline where CI/CD workflows publish OpenAPI definitions to a centralized developer
  portal (e.g., Backstage or API gateway registry) on every production release.
- **References:** OWASP API Security Top 10 (2023), API9:2023 — <https://api-security.owasp.org/>; NIST SP
  800-53 Rev. 5, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-INVENTORY-002 Continuous Shadow and Rogue API Discovery

- **Requirement:** Organizations MUST deploy automated discovery mechanisms—including API gateway traffic analysis, DNS query logging,
  cloud network flow logs, and continuous external attack surface management (EASM) scanners—to identify uncataloged, rogue, or "shadow"
  API endpoints. Discovered endpoints operating outside the authoritative API catalog MUST automatically trigger security alerts,
  quarantine procedures, and onboarding or decommissioning workflows within a defined SLA.
- **Security Objective:** Rapidly detect and neutralize unauthorized or undocumented API services deployed without proper security
  oversight or architectural governance.
- **Risk:** Shadow APIs frequently lack authentication, encryption, rate limiting, and vulnerability patching, creating easy backdoors
  for external attackers to exfiltrate database records or compromise backend infrastructure.
- **Applicability:** All cloud environments, network perimeters, and gateway infrastructures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review configurations of external attack surface scanners and gateway discovery tools.
  2. Deploy a synthetic, uncataloged test endpoint within a staging or pre-production environment.
  3. Verify that network discovery tools identify the uncataloged service and generate an alert.
  4. Verify that security alerts assign a priority and initiate an operational remediation ticket.
  5. Audit external IP ranges to confirm no uncataloged API listeners are reachable from the public Internet.
- **Expected Result:** Automated scanners continuously detect uncataloged API endpoints and trigger security review workflows.
- **Evidence:** Shadow API discovery tool dashboard reports, alert notifications, and remediation ticket histories.
- **Remediation:** Deploy API security posture management (APISPM) or network flow analysis tools (e.g., eBPF or cloud flow logs)
  that continuously compare active traffic against the registered API catalog.
- **References:** OWASP API Security Top 10 (2023), API9:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, CA-7, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-INVENTORY-003 Identification and Decommissioning of Zombie APIs

- **Requirement:** Organizations MUST continuously monitor endpoint invocation metrics to identify obsolete, unmaintained, or orphaned
  ("zombie") APIs. Any endpoint receiving zero legitimate business traffic over a defined review period (e.g., 90 days), or associated
  with decommissioned features, legacy software versions, or abandoned projects, MUST be flagged for review. Verified zombie endpoints
  MUST be formally decommissioned, removed from API gateways, and uninstalled from backend infrastructure.
- **Security Objective:** Eliminate the attack surface of obsolete and unmaintained API endpoints that are no longer monitored or
  updated with security patches.
- **Risk:** Zombie APIs remain running on legacy codebases with known vulnerabilities (such as unpatched libraries or outdated auth
  mechanisms). Because they are forgotten, attacks against them frequently evade operational monitoring.
- **Applicability:** All production API gateways and routing configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query API gateway traffic analytics to extract endpoint invocation frequencies over the preceding 90 days.
  2. Identify endpoints with zero or near-zero invocations.
  3. Review identified endpoints with respective engineering teams to confirm operational status.
  4. Verify that identified zombie endpoints follow a formal decommissioning workflow (returning HTTP 410, followed by route removal).
  5. Confirm that backend services and dependencies supporting decommissioned endpoints are decommissioned.
- **Expected Result:** Inactive and obsolete endpoints are systematically detected, reviewed, and permanently removed from gateways.
- **Evidence:** API gateway traffic analytics reports, zombie endpoint identification lists, and route removal change tickets.
- **Remediation:** Automate monthly gateway analytics reporting to identify low-traffic routes and schedule automated decommissioning
  reviews with service owners.
- **References:** OWASP API Security Top 10 (2023), API9:2023 — <https://api-security.owasp.org/>; NIST SP
  800-53 Rev. 5, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-INVENTORY-004 Strict Environment Segregation and Traffic Isolation

- **Requirement:** Non-production API environments (including development, testing, QA, staging, and UAT) MUST be strictly segregated
  at the network and identity layers from production systems. Non-production APIs MUST NOT be accessible from the public Internet
  without corporate VPN/bastion access. Non-production APIs MUST NOT connect to production databases, MUST NOT utilize production secrets
  or production API keys, and MUST NOT process live customer personal data (PII) or financial records. Synthetic or sanitized data
  MUST be used exclusively in non-production environments.
- **Security Objective:** Prevent attackers from exploiting relaxed security controls, debug flags, or lower patch levels in
  non-production environments to compromise production customer data or pivot into production networks.
- **Risk:** Non-production environments often have weaker passwords, relaxed rate limits, and debug features enabled. If they connect
  to live databases or public networks, attackers exploit them to exfiltrate production records.
- **Applicability:** All development, testing, staging, and production network environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Perform external port and DNS scans against non-production domain names (e.g., `staging-api.example.com`, `dev-api.example.com`).
  2. Verify that non-production hostnames are either unresolvable publicly or blocked by firewall rules from external connections.
  3. Inspect database connection strings and configuration in non-production environments to confirm they point to isolated test datastores.
  4. Verify that secrets management policies enforce distinct, non-overlapping credential vaults between staging and production.
  5. Audit non-production database records to confirm absence of unmasked production customer PII.
- **Expected Result:** Non-production environments are network-isolated from the Internet and completely decoupled from production data.
- **Evidence:** External port scan results, network architecture diagrams, and secrets configuration audit transcripts.
- **Remediation:** Place non-production environments inside private VPCs accessible only via Zero Trust Network Access (ZTNA) or corporate
  VPN, and implement data masking scripts for non-production database seeding.
- **References:** OWASP ASVS v5.0.0, V14.1.2, V15.3.4 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-INVENTORY-005 Interactive Documentation and Debug Endpoint Protection

- **Requirement:** Interactive API documentation interfaces (such as Swagger UI, ReDoc, and GraphQL Playgrounds), raw schema files
  (`swagger.json`, `openapi.json`), and diagnostic/debug endpoints (e.g., Spring Boot Actuator, health checks disclosing environment
  variables, metrics endpoints, heap dump routes) MUST NOT be exposed publicly on production APIs without strong authentication and
  role-based authorization. In production environments, diagnostic and administrative endpoints MUST either be disabled entirely or
  restricted strictly to internal management networks.
- **Security Objective:** Prevent public disclosure of complete API attack surface blueprints, internal environment variables,
  infrastructure secrets, and server telemetry.
- **Risk:** Publicly exposed Swagger UI and Actuator endpoints allow attackers to enumerate every available endpoint, parameter, and
  vulnerability instantly, and frequently expose environment variables containing database passwords and API keys.
- **Applicability:** All production web services, frameworks, and API gateways.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send unauthenticated HTTP GET requests to common documentation paths (`/swagger-ui.html`, `/swagger/v1/swagger.json`, `/openapi.json`).
  2. Send unauthenticated requests to diagnostic paths (`/actuator`, `/actuator/env`, `/actuator/heapdump`, `/_debug`, `/metrics`).
  3. Verify that requests receive HTTP `401 Unauthorized`, `403 Forbidden`, or `404 Not Found`.
  4. If documentation is intentionally public for developer ecosystems, confirm that internal-only endpoints and debug routes are omitted.
  5. Verify that health check endpoints return simple binary status (`{"status": "UP"}`) without environment or infrastructure dumps.
- **Expected Result:** Documentation and debug endpoints are suppressed, access-controlled, or restricted to internal management networks.
- **Evidence:** HTTP response transcripts confirming rejection of unauthenticated access to documentation and diagnostic endpoints.
- **Remediation:** Disable Swagger UI in production builds (e.g., conditional Spring profiles or middleware flags), and configure reverse
  proxies to block external traffic to `/actuator/*` and debug paths.
- **References:** OWASP ASVS v5.0.0, V4.1.2, V13.1.3 — <https://asvs.owasp.org/>; OWASP API Security
  Top 10 (2023), API9:2023 — <https://api-security.owasp.org/>; NIST SP 800-53 Rev. 5,
  CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-INVENTORY-006 Automated Schema Drift and Contract Drift Auditing

- **Requirement:** Organizations SHOULD implement automated schema drift detection tools that continuously monitor live API traffic
  at the gateway or proxy layer and compare observed transactions against registered OpenAPI contracts. Any discrepancy—including
  unregistered query parameters, undocumented headers, uncataloged HTTP methods, new response properties, or unexpected data types—MUST
  trigger an automated audit finding for engineering review.
- **Security Objective:** Maintain perfect synchronization between published security contracts and live production implementations,
  preventing undocumented changes from slipping into production unnoticed.
- **Risk:** Developers often introduce new endpoints or parameters during emergency updates without updating documentation. These
  undocumented changes bypass security reviews and remain unmonitored.
- **Applicability:** All production API gateways and continuous security monitoring systems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review API gateway traffic auditing configuration for contract comparison capabilities.
  2. Transmit an authenticated API request containing an undocumented query parameter to a monitored endpoint.
  3. Verify that the drift detection system records the anomaly and flags it in the security dashboard.
  4. Verify that schema drift alerts are integrated into engineering ticket workflows for resolution.
- **Expected Result:** Live traffic discrepancies against OpenAPI contracts are automatically flagged and reported.
- **Evidence:** Schema drift detection reports, anomaly alert logs, and contract audit records.
- **Remediation:** Deploy API traffic inspection plugins (e.g., Akita, Traceable, or Kong plugins) that analyze live traffic payloads
  against registered OpenAPI definitions and generate alerts on contract violations.
- **References:** NIST SP 800-53 Rev. 5, CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-INVENTORY-001 | Centralized Machine-Readable API Catalog | Required | NOT-TESTED | | | | |
| API-INVENTORY-002 | Continuous Shadow and Rogue API Discovery | Required | NOT-TESTED | | | | |
| API-INVENTORY-003 | Identification and Decommissioning of Zombie APIs | Required | NOT-TESTED | | | | |
| API-INVENTORY-004 | Strict Environment Segregation and Traffic Isolation | Required | NOT-TESTED | | | | |
| API-INVENTORY-005 | Interactive Documentation and Debug Endpoint Protection | Required | NOT-TESTED | | | | |
| API-INVENTORY-006 | Automated Schema Drift and Contract Drift Auditing | Recommended | NOT-TESTED | | | | |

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
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
