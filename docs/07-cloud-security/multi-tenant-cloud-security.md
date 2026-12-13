# Multi-Tenant Cloud Architecture Security Checklist

## Metadata

- **Checklist ID:** CLD-MULTITENANT
- **Domain:** 07 · Cloud Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-21
- **Last Reviewed:** 2026-11-21
- **Review Frequency:** Annual
- **Applicable Environments:** Public, private, and hybrid cloud environments (AWS, Azure, GCP, and SaaS)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Multi-tenant cloud architectures—where physical and logical infrastructure, computing clusters, databases, and microservices are
shared across multiple distinct customer organizations (tenants)—represent the foundational operational model for Software as a
Service (SaaS) and enterprise cloud platforms. While multi-tenancy delivers immense operational efficiency and scalability, it
introduces severe cross-tenant security risks. In a multi-tenant system, a single logical authorization defect, flawed database query,
or hypervisor breakout vulnerability can expose the private data of thousands of corporate tenants to a malicious co-tenant.
This checklist provides verifiable technical security requirements and assessment procedures for architecting, validating, and
operating secure multi-tenant cloud platforms across AWS, Azure, and Google Cloud Platform. It covers tenant isolation boundary
models (pool vs. silo), tenant-aware contextual identity propagation, database-tier isolation (Row-Level Security / RLS), compute
sandboxing, per-tenant cryptographic separation (CMEK), 'noisy neighbor' resource quota throttling, and cryptographically verified
tenant offboarding and data destruction.

## 2. Scope

**In scope**

- Multi-tenant cloud architectures across pooled, siloed, and hybrid SaaS deployment models.
- Contextual identity propagation, tenant ID claim binding in JWT tokens, and Attribute-Based Access Control (ABAC).
- Database multi-tenancy: Row-Level Security (RLS), schema-per-tenant, database-per-tenant, and partition key validation.
- Compute and container runtime sandboxing (Kubernetes namespaces, node affinity, gVisor, Kata Containers, Firecracker micro-VMs).
- Cryptographic tenant segregation using per-tenant Customer Managed Keys (KMS CMEK) and tenant-specific data encryption keys.
- Tenant resource governance, noisy neighbor mitigation, and per-tenant rate limiting and concurrency throttling.
- Tenant lifecycle de-provisioning, automated data purging, cryptographic erasure (crypto-shredding), and compliance attestation.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Secure multi-tenant cloud architecture enforces isolation across five concentric technical boundaries:

1. **Explicit Isolation Models:** Platforms implement either a Silo model (dedicated resources per tenant, providing maximum isolation
   for enterprise tiers) or a Pool model (shared infrastructure with logical isolation), maintaining a formal boundary specification.
2. **Contextual Tenant Identity:** All API requests and internal microservice RPC calls carry an authenticated, cryptographically signed
   tenant context token (`tenant_id`). Access control layers strictly validate that the calling identity is authorized for the requested
   tenant context before executing any database or compute operation.
3. **Database-Tier Defense in Depth:** In pooled databases, tenant isolation does not rely solely on application-level `WHERE tenant_id = ?`
   clauses. The database engine enforces native Row-Level Security (RLS) or session-level tenant filtering, ensuring queries cannot
   return cross-tenant records even if application code contains SQL injection or logic bugs.
4. **Per-Tenant Cryptographic Separation:** Sensitive tenant data stores and objects are encrypted with tenant-specific KMS keys.
   Access to the KMS key requires identity authorization for that specific tenant, providing non-bypassable cryptographic isolation.
5. **Fair-Share Resource Governance:** Strict rate limiting, compute quotas, and database connection pooling prevent any single tenant
   from monopolizing shared resources ('noisy neighbor' effect) or causing Denial of Service for co-tenants.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating multi-tenant cloud security MUST:

1. **Verify Contextual Identity Binding:** Inspect API gateways and authorization filters to verify that `tenant_id` claims in JWT tokens
   are cryptographically validated and cannot be spoofed or overridden by request parameters.
2. **Test Database Row-Level Security:** Execute direct database queries simulating application connections without tenant context,
   confirming that RLS policies return zero records or raise access exceptions.
3. **Audit Compute and Container Isolation:** In shared Kubernetes clusters, verify that tenant workloads are partitioned using dedicated
   namespaces, network policies, and runtime sandboxes (e.g., gVisor, Firecracker).
4. **Inspect Per-Tenant Key Architectures:** Verify that enterprise tenant data is encrypted with dedicated per-tenant KMS keys and
   that KMS key policies enforce tenant boundary conditions.
5. **Test Noisy Neighbor Rate Limiting:** Simulate high-volume request bursts against a single tenant endpoint; verify that the tenant
   is throttled with HTTP 429 without degrading API performance or availability for adjacent co-tenants.
6. **Verify Tenant Offboarding Crypto-Shredding:** Test tenant deletion automation in a staging environment; confirm that disabling
   or destroying the tenant's KMS key renders all corresponding historical data permanently unrecoverable within 60 seconds.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-MULTITENANT-001 Tenant Boundary Isolation Models and Data Partitioning Architecture

- **Requirement:** Multi-tenant cloud platforms MUST formalize and enforce a documented Tenant Isolation Model across all tiers.
  Platforms MUST implement either: (1) a Silo Model (dedicated VPCs, compute nodes, and database instances per tenant for regulated
  enterprise tiers); (2) a Pool Model (shared infrastructure with mathematically verified logical isolation); or (3) a hybrid model.
  System architecture documentation MUST delineate tenant boundary enforcement points across network routing, compute runtimes, message
  queues, caching layers, and persistent storage. Direct cross-tenant data access paths in the infrastructure architecture are prohibited.
- **Security Objective:** Guarantee that infrastructure and data structures enforce unambiguous, non-bypassable isolation boundaries
  between tenants, preventing architectural data leakage.
- **Risk:** Unstructured multi-tenant architectures lacking formal boundary enforcement inevitably suffer from architectural logic bugs,
  allowing one tenant to query, modify, or delete another tenant's data.
- **Applicability:** All multi-tenant SaaS applications, microservices, and shared cloud platform infrastructures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the enterprise Multi-Tenant Architecture Specification and data flow diagrams.
  2. Inspect cloud resource naming and tagging conventions; confirm that every resource explicitly reflects tenant allocation metadata.
  3. In Silo environments, verify network segmentation: confirm separate VPCs or subnets exist per tenant with zero cross-VPC routing.
  4. In Pool environments, verify that shared data stores enforce programmatic tenant boundary validation before query execution.
  5. Execute automated boundary scanning: attempt an API request supplying Tenant A authentication credentials to query Tenant B resources.
  6. Confirm that the platform returns HTTP 403 Forbidden and emits a security alert for cross-tenant boundary violation.
- **Expected Result:** Tenant boundary model is documented; cross-tenant access attempts are rejected with HTTP 403 and logged.
- **Evidence:** Multi-tenant architecture design documents, automated boundary test transcripts, and security violation audit logs.
- **Remediation:** Refactor shared infrastructure to implement strict tenant boundary enforcement points; deploy automated boundary
  testing suites in CI/CD pipelines.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-MULTITENANT-002 Tenant-Aware Identity and Dynamic Contextual Access Tokens

- **Requirement:** All multi-tenant application requests MUST bind identity and authorization decisions to a cryptographically validated
  tenant context. Authentication tokens (OAuth 2.0 / JWT) MUST: (1) embed the authorized `tenant_id` within signed token claims; (2) be
  validated cryptographically at the API gateway layer prior to routing; and (3) inject the validated tenant context into downstream
  microservice requests via immutable request headers or secure context bags. Microservices MUST NOT trust tenant identifiers supplied
  via mutable client parameters (e.g., URL query parameters, HTTP request bodies) without verifying matching claims in the token.
- **Security Objective:** Prevent Broken Object Level Authorization (BOLA) and parameter tampering attacks where an authenticated user
  attempts to access co-tenant records by manipulating client-side tenant identifiers.
- **Risk:** Relying on client-supplied tenant IDs in request parameters allows authenticated users to access or modify records belonging
  to other tenants simply by changing the ID in the request payload.
- **Applicability:** All multi-tenant API gateways, authentication services, and microservice communication fabrics.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API gateway authorization code (e.g., Kong, Envoy, AWS API Gateway Lambda Authorizer); verify JWT claim inspection.
  2. Confirm that authorizers extract `tenant_id` directly from cryptographically signed JWT claims and reject unsigned tokens.
  3. Perform an authorized tampering test: issue an API call with valid JWT for Tenant A,
     but alter the URL parameter to `tenant_id=tenant_b`.
  4. Verify that the request is immediately rejected with HTTP 403 Forbidden due to tenant context mismatch.
  5. Confirm that internal microservice calls propagate the verified tenant context using authenticated mutual TLS (mTLS).
- **Expected Result:** Token-level tenant claims dictate access context; client-supplied parameter overrides are strictly rejected.
- **Evidence:** API gateway authorizer source code, JWT validation test execution logs, and authorization failure audit records.
- **Remediation:** Implement gateway-level JWT tenant context extraction; rewrite application endpoints to ignore client-supplied
  tenant IDs in favor of authenticated context tokens.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-MULTITENANT-003 Database-Tier Multi-Tenant Isolation and Row-Level Security (RLS)

- **Requirement:** When multi-tenant applications utilize shared, pooled relational or document databases, data isolation MUST be
  enforced natively at the database engine tier. Relational databases (e.g., PostgreSQL, SQL Server, MySQL) MUST implement Row-Level
  Security (RLS) policies or schema-level separation. RLS policies MUST: (1) enforce mandatory tenant predicate filters (e.g.,
  `tenant_id = current_setting('app.current_tenant_id')`) on all `SELECT`, `UPDATE`, and `DELETE` operations; (2) execute under non-
  superuser database credentials where RLS bypass is disabled; and (3) set the active tenant session variable dynamically upon connection
  checkout from the connection pool.
- **Security Objective:** Provide defense-in-depth isolation at the storage tier, ensuring that cross-tenant data exposure is impossible
  even if application code contains SQL injection or missing `WHERE` clauses.
- **Risk:** Relying solely on application-tier developers to include `WHERE tenant_id = ?` in every database query inevitably results
  in human error, leading to catastrophic full-database cross-tenant data leakage.
- **Applicability:** All shared, pooled multi-tenant relational and document databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query active Row-Level Security policies:
     `SELECT tablename, policyname, qual FROM pg_policies;`.
  2. Verify that RLS is enabled (`relrowsecurity = true`) and enforced (`relforcerowsecurity = true`) on all multi-tenant tables.
  3. Connect to the database using the application service user role; execute a raw query: `SELECT * FROM customer_data;` without setting
     the tenant session context variable.
  4. Verify that the query returns zero rows.
  5. Set the session context to Tenant A: `SET app.current_tenant_id = 'tenant_a'`; verify that only Tenant A records are returned.
  6. Attempt to query or update Tenant B records; confirm that zero Tenant B rows are accessible or modified.
- **Expected Result:** Database engine enforces RLS natively; queries without valid tenant session context return zero records.
- **Evidence:** Database RLS policy schema dumps, application connection pool configuration manifests, and RLS test query logs.
- **Remediation:** Enable Row-Level Security across all multi-tenant database tables; configure connection pool middleware to set
  session context variables dynamically on transaction checkout.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-28, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-MULTITENANT-004 Compute and Container Runtime Tenant Sandboxing

- **Requirement:** Multi-tenant compute runtimes executing untrusted tenant code, tenant-submitted containers, or background worker jobs
  MUST enforce hardened isolation boundaries at the container and hypervisor layers. Runtimes MUST: (1) partition tenant workloads into
  dedicated Kubernetes namespaces with strict NetworkPolicies; (2) utilize hardware-assisted micro-VMs (e.g., AWS Firecracker, Kata
  Containers) or kernel sandboxing runtimes (e.g., gVisor) for executing tenant code; (3) enforce node affinity / taints and tolerations
  preventing co-locating untrusted workloads with core platform services; and (4) restrict Linux capabilities, seccomp profiles, and cgroup
  resource limits.
- **Security Objective:** Prevent container breakout vulnerabilities, kernel exploits, and side-channel attacks from allowing malicious
  tenant workloads to compromise the host kernel or access co-located tenant memory.
- **Risk:** Running untrusted multi-tenant code in standard shared Linux containers allows attackers to exploit kernel vulnerabilities
  (Dirty COW, CVE-2024-1086), escaping the container to access adjacent tenant memory and host credentials.
- **Applicability:** All multi-tenant container platforms, serverless compute engines, and background worker clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect container runtime configuration in Kubernetes: `kubectl get runtimeclasses`.
  2. Verify that tenant-facing execution pods specify a sandboxed RuntimeClass (e.g., `gvisor` / `runsc` or `kata`).
  3. Verify that Kubernetes namespaces enforce the Restricted Pod Security Standard and default-deny NetworkPolicies.
  4. Inspect node taints and tolerations: `kubectl get nodes -o json`; confirm that worker nodes executing tenant code are isolated
     from core management nodes.
  5. Attempt an unauthorized network connection from a tenant pod to the Kubernetes API server or metadata endpoint; verify it is blocked.
- **Expected Result:** Untrusted tenant code executes within sandboxed micro-VMs or gVisor runtimes on dedicated worker nodes.
- **Evidence:** Kubernetes RuntimeClass manifests, node affinity configurations, and network isolation test execution logs.
- **Remediation:** Deploy gVisor or Kata Containers in Kubernetes worker node pools; enforce sandboxed runtime classes in pod specs;
  isolate tenant execution nodes via taints and tolerations.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, SC-28, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-MULTITENANT-005 Cryptographic Tenant Data Separation and Per-Tenant KMS Keys

- **Requirement:** Multi-tenant platforms storing sensitive enterprise tenant records MUST provide cryptographic data separation using
  dedicated, per-tenant Customer Managed Keys (AWS KMS, Azure Key Vault, Google Cloud KMS). Cloud storage buckets, database tables, or
  individual document records for enterprise-tier tenants MUST: (1) be encrypted using a unique KMS key dedicated to that specific tenant;
  (2) enforce KMS key policies that grant decryption only to the tenant's own service principals (per-tenant principal
  authorization — encryption context is caller-supplied data, **not** authenticated identity, and matching
  `kms:EncryptionContext:tenant_id` conditions must never be treated as tenant authentication); and (3) support
  Bring Your Own Key (BYOK) architectures allowing enterprise tenants to retain control over their key material and revoke access
  unilaterally.
- **Security Objective:** Provide cryptographic proof of data separation, ensuring that even a total database dump is useless without
  per-tenant KMS keys and allowing tenants to cryptographically verify data isolation.
- **Risk:** Encrypting all tenant records under a single platform-wide KMS key means that any authorized platform decryption service
  can decrypt all tenant records simultaneously, failing enterprise compliance and tenant custody expectations.
- **Applicability:** Enterprise-tier multi-tenant data stores, object storage repositories, and customer-facing SaaS databases.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the cryptographic key management architecture in the multi-tenant application.
  2. In AWS KMS / Azure Key Vault / GCP KMS, verify that dedicated key aliases exist per enterprise tenant (e.g., `alias/tenant-12345`).
  3. Inspect the key policy; confirm that `kms:Decrypt` (or the equivalent) is granted only to Tenant A's own service
     principals. (Encryption-context conditions such as `kms:EncryptionContext:tenant_id` may additionally bind
     ciphertext to its context as defense in depth, but any principal holding Decrypt on the key can supply any context
     value — context matching is not tenant authentication and must not be the isolation mechanism.)
  4. Perform an authorized cross-tenant cryptographic test: attempt to decrypt Tenant A's ciphertext using Tenant B's
     credentials and key access.
  5. Verify that KMS denies the request with an AccessDeniedException because Tenant B's principals have no Decrypt
     permission on Tenant A's key.
- **Expected Result:** Enterprise tenants have dedicated KMS keys; decryption is authorized per-tenant by principal
  policy, not by caller-supplied context matching.
- **Evidence:** KMS key inventory manifests, per-tenant key policy JSON documents, and cross-tenant decryption failure test logs.
- **Remediation:** Implement per-tenant envelope encryption in application storage layers; select the tenant's dedicated
  KMS key for every encrypt/decrypt operation and authorize only that tenant's service principals on it (encryption
  context may additionally bind ciphertext to its tenant context as defense in depth, never as the isolation mechanism).
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-MULTITENANT-006 Noisy Neighbor Prevention and Per-Tenant Rate Limiting

- **Requirement:** Multi-tenant cloud architectures MUST enforce granular resource quotas, concurrency limits, and API rate limiting
  at the tenant boundary layer. Ingress API gateways (e.g., AWS API Gateway, Azure API Management, Cloudflare) and message processing
  workers MUST: (1) enforce per-tenant token bucket or sliding window rate limits (e.g., max 500 requests/second per tenant); (2) enforce
  database connection pool limits preventing a single tenant from exhausting shared database connections; (3) implement fair-share
  concurrency queues for asynchronous background processing; and (4) return HTTP 429 Too Many Requests with standardized `Retry-After`
  headers when tenant quotas are exceeded.
- **Security Objective:** Prevent resource exhaustion attacks and 'noisy neighbor' phenomena where aggressive, flawed, or malicious
  tenant traffic degrades performance or causes Denial of Service (DoS) for co-tenants.
- **Risk:** Without per-tenant rate limiting and resource quotas, a single tenant experiencing an operational bug or launching high-
  volume load tests consumes all shared database connections, crashing the platform for all co-tenants.
- **Applicability:** All multi-tenant API gateways, microservices, connection pools, and asynchronous worker queues.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API gateway usage plans and throttling policies (e.g., AWS API Gateway Usage Plans, Azure APIM rate-limit-by-key policies).
  2. Verify that rate limiting is keyed on the authenticated `tenant_id` rather than client source IP addresses.
  3. Perform an authorized load simulation test: generate a burst of requests exceeding the rate limit for Tenant A.
  4. Verify that Tenant A receives HTTP 429 Too Many Requests responses with valid `Retry-After` headers.
  5. Concurrently execute standard API requests for Tenant B; verify that Tenant B experiences zero degradation in latency or availability.
- **Expected Result:** Per-tenant rate limits throttle excessive tenant traffic without impacting co-tenant latency or uptime.
- **Evidence:** API gateway usage plan configuration manifests, load test execution reports, and HTTP 429 telemetry logs.
- **Remediation:** Configure per-tenant rate-limit policies in API gateways; implement tenant-aware connection pool throttling; deploy
  separate processing queues for asynchronous tenant worker jobs.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-5, SC-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-MULTITENANT-007 Tenant Offboarding, Cryptographic Data Destruction, and Audit Attestation

- **Requirement:** Organizations MUST maintain automated, verifiable workflows for tenant de-provisioning and data destruction. Upon
  tenant contract termination or formal offboarding, the platform MUST: (1) immediately revoke tenant identity credentials and API keys;
  (2) execute cryptographic erasure (crypto-shredding) by permanently destroying or disabling the tenant's dedicated KMS encryption key,
  rendering all primary and backup data instantly unrecoverable; (3) execute automated soft-delete followed by permanent physical purge
  of all database records, file objects, and cache entries within 30 days; and (4) provide an automated, cryptographically signed
  Certificate of Data Destruction to the departing tenant.
- **Security Objective:** Guarantee complete, mathematically verifiable eradication of tenant records upon service termination,
  ensuring compliance with privacy regulations (GDPR, CCPA) and preventing residual data leaks.
- **Risk:** Incomplete tenant de-provisioning leaves residual customer records in secondary databases, backups, and analytical lakes,
  violating data privacy regulations and exposing historical tenant data to eventual compromise.
- **Applicability:** All tenant offboarding pipelines, data lifecycle services, and compliance verification frameworks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the enterprise Tenant Offboarding Standard Operating Procedure (SOP) and automated de-provisioning scripts.
  2. Perform an authorized offboarding test in a staging environment for a test tenant.
  3. Confirm that the test tenant's dedicated KMS key is scheduled for deletion or destroyed immediately.
  4. Attempt data retrieval operations on primary storage and backup vaults; verify all ciphertexts fail decryption with KMS errors.
  5. Verify that database purge routines delete all records matching the offboarded `tenant_id` across all relational and document stores.
  6. Confirm that the system automatically generates an offboarding audit trail and Certificate of Data Destruction.
- **Expected Result:** Tenant offboarding automated workflows execute crypto-shredding, purge database
  records, and generate audit certificates.
- **Evidence:** Tenant offboarding automation scripts, KMS key destruction audit records, and sample Certificates of Data Destruction.
- **Remediation:** Implement automated tenant offboarding orchestrators in serverless workflows; automate KMS key deletion scheduling
  for terminated tenants; implement automated database record deletion jobs.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, MP-6, AC-2, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-MULTITENANT-001 | Tenant Boundary Isolation Models and Data Partitioning Architecture | Required | NOT-TESTED | | | | |
| CLD-MULTITENANT-002 | Tenant-Aware Identity and Dynamic Contextual Access Tokens | Required | NOT-TESTED | | | | |
| CLD-MULTITENANT-003 | Database-Tier Multi-Tenant Isolation and Row-Level Security (RLS) | Required | NOT-TESTED | | | | |
| CLD-MULTITENANT-004 | Compute and Container Runtime Tenant Sandboxing | Required | NOT-TESTED | | | | |
| CLD-MULTITENANT-005 | Cryptographic Tenant Data Separation and Per-Tenant KMS Keys | Recommended | NOT-TESTED | | | | |
| CLD-MULTITENANT-006 | Noisy Neighbor Prevention and Per-Tenant Rate Limiting | Required | NOT-TESTED | | | | |
| CLD-MULTITENANT-007 | Tenant Offboarding, Cryptographic Data Destruction, and Audit Attestation | Required | NOT-TESTED | | | | |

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
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- AWS Security Documentation — <https://docs.aws.amazon.com/security/> — PROPRIETARY
- Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/> —
  MICROSOFT-PROPRIETARY
- Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices> — PROPRIETARY

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
