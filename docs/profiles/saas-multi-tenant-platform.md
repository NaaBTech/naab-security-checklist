# SaaS Multi-Tenant Platform — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to multi-tenant Software-as-a-Service (SaaS) platforms that host
multiple customer organizations ("tenants") on shared compute, API, cache,
storage, and database infrastructure while maintaining strict tenant isolation.

This profile does **not** cover:

- Single-tenant enterprise deployments or dedicated on-premises appliances.
- Base internet-facing browser and public API edge mechanics, covered by
  [Internet-Facing Web Application](internet-facing-web-application.md) and
  [Public API Service](public-api-service.md).
- Underlying Kubernetes cluster hardening, covered by
  [Kubernetes Cluster](kubernetes-cluster.md).
- Legal statutory privacy determinations sit outside this technical profile, while
  formal data classification, retention scheduling, erasure propagation, and tenant
  sanitization controls come from
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md); enterprise risk
  governance in [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)
  (planned) remains to be authored.

The authoritative requirement, verification procedure, evidence, and remediation
for each control live in its defining checklist. **This profile never restates
control text.** It maps which controls isolate tenants across application, API,
database, cloud, IAM, cryptography, backup, and incident response layers.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| [04 · Web Application Security](../04-web-application-security/index.md) | Authored | Authoritative tenant context resolution, isolation, authorization, leak prevention, and resource quotas (`WEB-MTARCH`, `WEB-TENANT*`). |
| [05 · API & Web Services Security](../05-api-web-services-security/index.md) | Authored | Data-tier tenancy scoping in APIs and per-tenant rate limiting (`API-BOLA`, `API-RATELIMIT`). |
| [06 · Database Security](../06-database-security/index.md) | Authored | Row-level and column-level database enforcement for tenant records (`DB-DATA`, `DB-ACCESS`). |
| [07 · Cloud Security](../07-cloud-security/index.md) | Authored | Multi-tenant cloud partitioning, per-tenant KMS keys, offboarding, and external trust boundaries (`CLD-MULTITENANT`, `CLD-IAM`). |
| [10 · Identity & Access Management](../10-identity-access-security/index.md) | Authored | Cross-tenant RBAC boundaries, federated SSO verification, SCIM provisioning, and multi-hop identity (`IAM-*`). |
| [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) | Authored | Single-purpose key separation, zero-downtime key rotation, and dual-control master keys (`CRY-KM`, `CRY-ROTATION`). |
| [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Authored | Unrepudiated actor attribution and field-level PII/tenant segregation in logs (`LOG-AUDIT`, `LOG-ACCESS`). |
| [14 · Backup & Disaster Recovery](../14-backup-disaster-recovery/index.md) | Authored | Sensitive data minimization in restores and cryptographic erasure verification (`BDR-SECURITY`, `BDR-ENCRYPTION`). |
| [15 · Incident Response](../15-incident-response/index.md) | Authored | Cross-domain incident linking across impacted tenants and services (`IR-CLASSIFICATION`). |
| [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md) | Authored | Domain DMARC `p=reject` enforcement, Registry Locks, tenant custom-domain takeover prevention, and CT alerting (`EDM-*`). |
| [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) | Authored | Data classification, statutory retention enforcement, erasure propagation, and tenant decommissioning sanitization. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Planned | Enterprise risk acceptance, customer SLA governance, and compliance audits (controls not yet authored). |

## Required baseline controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`WEB-MTARCH-001`](../04-web-application-security/web-multi-tenant-architecture.md) | Establish and propagate tenant context early | Resolve tenant ID from authenticated server claims, never from mutable client input. |
| [`WEB-TENANTISO-003`](../04-web-application-security/web-tenant-isolation.md) | Prevent cross-tenant access across tiers | Enforce tenant isolation boundaries consistently across app, queue, and storage tiers. |
| [`WEB-TENANTAUTHZ-001`](../04-web-application-security/web-tenant-authorization.md) | Include tenant context in all authorization decisions | Bind every role and permission check to the active verified tenant identifier. |
| [`WEB-TENANTLEAK-003`](../04-web-application-security/web-tenant-data-leakage.md) | Enforce cross-tenant cache isolation | Prefix or partition Redis, CDN, and search index keys with the authoritative tenant ID. |
| [`WEB-TENANTRES-001`](../04-web-application-security/web-tenant-resource-isolation.md) | Enforce tenant resource quotas | Cap storage, queue depth, background jobs, and compute usage per tenant. |
| [`API-BOLA-002`](../05-api-web-services-security/broken-object-level-authorization.md) | Enforce data-tier tenancy scoping and query partitioning | Apply tenant predicates inside data-access layers as defense in depth. |
| [`API-RATELIMIT-001`](../05-api-web-services-security/rate-limiting-throttling.md) | Enforce tiered multi-dimensional rate limiting | Isolate noisy-neighbor API spikes with per-tenant rate quotas. |
| [`DB-DATA-006`](../06-database-security/sensitive-data-protection.md) | Enforce Row-Level and Column-Level Security | Enable database-native RLS policies keyed to session tenant variables. |
| [`CLD-MULTITENANT-001`](../07-cloud-security/multi-tenant-cloud-security.md) | Define tenant boundary isolation and data partitioning | Document silo, bridge, or pool isolation choices per workload sensitivity tier. |
| [`CLD-MULTITENANT-003`](../07-cloud-security/multi-tenant-cloud-security.md) | Enforce database-tier multi-tenant isolation and RLS | Ensure connection pools reset or re-bind tenant session context between requests. |
| [`CLD-MULTITENANT-007`](../07-cloud-security/multi-tenant-cloud-security.md) | Govern tenant offboarding and cryptographic destruction | Purge tenant databases, object prefixes, search indices, and tenant keys on churn. |
| [`CLD-IAM-007`](../07-cloud-security/cloud-iam.md) | Enforce cross-account and external tenant trust boundaries | Require external IDs and strict principal conditions on customer-assumed cloud roles. |
| [`IAM-RBAC-005`](../10-identity-access-security/role-based-access-control.md) | Enforce cross-tenant isolation boundaries in role assignments | Prevent platform support or tenant admin roles from traversing tenant boundaries. |
| [`IAM-SSO-002`](../10-identity-access-security/single-sign-on.md) | Verify assertion signatures, algorithms, and issuers | Bind each enterprise tenant's IdP issuer strictly to that tenant's domain and ID. |
| [`CRY-KM-002`](../12-cryptography-secrets/encryption-key-management.md) | Enforce single-purpose cryptographic key separation | Separate tenant data encryption keys from platform signing and backup keys. |
| [`DPB-CLASS-001`](../11-data-privacy-security/data-classification.md) | Define formal data classification taxonomy and matrix | Classify tenant datasets, exports, and logs by sensitivity tier before onboarding customers. |
| [`DPB-PRIVACY-005`](../11-data-privacy-security/personal-data-protection.md) | Propagate verified erasure and rectification across stores | Ensure tenant deletion or subject erasure requests purge primary stores, search indices, and caches. |
| [`DPB-RETENTION-002`](../11-data-privacy-security/data-retention.md) | Enforce automated lifecycle expiration across stores | Purge expired tenant data per contractual and statutory retention schedules automatically. |
| [`EDM-DMARC-002`](../16-email-dns-domain-security/dmarc-security.md) | Enforce DMARC progression toward p=reject | Protect transactional platform mail and multi-tenant sender domains against direct spoofing. |
| [`EDM-HIJACK-001`](../16-email-dns-domain-security/domain-hijacking-protection.md) | Enforce EPP client and TLD server Registry Locks | Lock shared SaaS platform domains against unauthorized transfers or NS changes. |
| [`EDM-HIJACK-003`](../16-email-dns-domain-security/domain-hijacking-protection.md) | Eliminate dangling subdomains and takeover paths | Audit wildcards and decommissioned tenant CNAME targets continuously for takeover risk. |
| [`EDM-CT-003`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) | Triage unauthorized SAN and wildcard certs in CT logs | Detect unauthorized CA/ACME issuance across platform and custom-domain trees promptly. |
| [`LOG-AUDIT-004`](../13-logging-monitoring/audit-trails.md) | Record complete, unrepudiated actor attribution | Log both the acting user/support principal and the target tenant ID on every action. |

## Recommended additional controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`WEB-TENANTAUTHZ-008`](../04-web-application-security/web-tenant-authorization.md) | Monitor authorization decisions for cross-tenant probing | Alert on repeated authorization denials across distinct tenant IDs by one principal. |
| [`WEB-TENANTLEAK-009`](../04-web-application-security/web-tenant-data-leakage.md) | Monitor for tenant leakage anomalies | Track cache key collisions, export jobs, and search queries crossing tenant boundaries. |
| [`DB-ACCESS-007`](../06-database-security/database-access-control.md) | Apply row-level and column-level security for multi-tenant data | Extend RLS and CLS to read replicas, analytics warehouses, and reporting views. |
| [`CLD-MULTITENANT-005`](../07-cloud-security/multi-tenant-cloud-security.md) | Provision per-tenant KMS keys for high-sensitivity tiers | Support BYOK/CMEK per enterprise tenant to enable cryptographic tenant revocation. |
| [`IAM-LIFECYCLE-006`](../10-identity-access-security/user-lifecycle-management.md) | Automate SCIM provisioning and drift reconciliation | Synchronize customer IdP departures directly into tenant user status. |
| [`CRY-ROTATION-003`](../12-cryptography-secrets/key-rotation.md) | Support zero-downtime dual-version key overlap | Rotate tenant and token signing keys without breaking active tenant sessions. |
| [`LOG-ACCESS-005`](../13-logging-monitoring/log-access-control.md) | Mask fields and segregate PII in log indices | Prevent customer-accessible audit views or support logs from exposing other tenants. |
| [`DPB-DISPOSAL-005`](../11-data-privacy-security/secure-data-disposal.md) | Verify processor and tenant decommissioning sanitization | Verify cryptographic key destruction and residual dataset purging when a tenant offboards. |
| [`BDR-SECURITY-006`](../14-backup-disaster-recovery/backup-security.md) | Minimize sensitive data in non-production restores | Never restore multi-tenant production snapshots unmasked into staging environments. |

## Advanced controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`IAM-ABAC-006`](../10-identity-access-security/attribute-based-access-control.md) | Preserve originating subject identity across multi-hop calls | Carry verified user and tenant context through async workers, queues, and microservices. |
| [`CRY-KM-005`](../12-cryptography-secrets/encryption-key-management.md) | Enforce dual-control split knowledge for master keys | Require multi-party quorum for root tenant-wrapping KMS key administration. |
| [`BDR-ENCRYPTION-006`](../14-backup-disaster-recovery/backup-encryption.md) | Verify cryptographic erasure for expired backups | Confirm offboarded tenant key destruction renders legacy archives unreadable. |
| [`IR-CLASSIFICATION-006`](../15-incident-response/incident-classification.md) | Link cross-domain incidents for multi-vector campaigns | Correlate shared-platform alerts to determine whether compromise is single- or multi-tenant. |

## Implementation notes

### Authoritative tenant context and connection pooling

Multi-tenant breaches frequently arise from client-supplied tenant headers or
stale state in shared connection pools. Resolve tenant identity from verified
session or SSO tokens (`WEB-MTARCH-001`, `IAM-SSO-002`), propagate it across
service hops (`IAM-ABAC-006`), and reset database session variables on every
connection checkout before executing RLS-protected queries
(`CLD-MULTITENANT-003`, `DB-DATA-006`).

### Shared caches, search indices, and background workers

Database isolation alone does not prevent cross-tenant leakage if shared Redis
caches, CDN edge caches, full-text search indices, or asynchronous job queues
lack tenant-scoped keys and authorization checks (`WEB-TENANTLEAK-003`,
`WEB-TENANTISO-003`). Background exports and webhooks must re-verify tenant
entitlement at execution time rather than trusting queued payloads.

### Tenant offboarding and cryptographic erasure

Because multi-tenant backups and immutable logs often span multiple customers,
per-tenant key isolation (`CLD-MULTITENANT-005`, `CRY-KM-002`) enables clean
cryptographic erasure during tenant offboarding (`CLD-MULTITENANT-007`) and
simplifies verifiable backup expiry (`BDR-ENCRYPTION-006`).

## Important dependencies

- **Depends on:** `IAM-SSO-002` and `WEB-MTARCH-001` — cross-tenant role checks
  (`IAM-RBAC-005`), API scoping (`API-BOLA-002`), and database RLS (`DB-DATA-006`)
  all depend on an unforgeable, server-resolved tenant identifier bound to the
  authenticated issuer.
- **Depends on:** `CRY-KM-002` and `CLD-MULTITENANT-005` — cryptographic tenant
  offboarding (`CLD-MULTITENANT-007`) and backup erasure verification
  (`BDR-ENCRYPTION-006`) only hold if keys are strictly separated per tenant
  and purpose.
- **Apply in order:** `IAM-SSO-002` → `WEB-MTARCH-001` → `IAM-RBAC-005` →
  `API-BOLA-002` → `DB-DATA-006` → `WEB-TENANTLEAK-003`. Authoritative identity
  binding precedes application authorization, data-tier RLS, and cache isolation.
- **Operational interplay:** `WEB-TENANTRES-001` and `API-RATELIMIT-001` protect
  platform availability across tenants, while `LOG-AUDIT-004` and
  `WEB-TENANTAUTHZ-008` ensure support impersonation and cross-tenant boundary
  probes remain attributable without exposing sibling tenant records
  (`LOG-ACCESS-005`).

## Control references

- [`WEB-MTARCH`](../04-web-application-security/web-multi-tenant-architecture.md)
  — tenant context resolution and architecture isolation.
- [`WEB-TENANTISO`](../04-web-application-security/web-tenant-isolation.md) —
  cross-tier tenant isolation and testing.
- [`WEB-TENANTAUTHZ`](../04-web-application-security/web-tenant-authorization.md)
  — tenant-scoped authorization and monitoring.
- [`WEB-TENANTLEAK`](../04-web-application-security/web-tenant-data-leakage.md)
  — cache, search, export, and reporting isolation.
- [`WEB-TENANTRES`](../04-web-application-security/web-tenant-resource-isolation.md)
  — tenant quotas and configuration isolation.
- [`API-BOLA`](../05-api-web-services-security/broken-object-level-authorization.md)
  — data-tier tenancy scoping in APIs.
- [`API-RATELIMIT`](../05-api-web-services-security/rate-limiting-throttling.md)
  — per-tenant rate limiting and noisy-neighbor control.
- [`DB-DATA`](../06-database-security/sensitive-data-protection.md) — database
  row-level and column-level security.
- [`DB-ACCESS`](../06-database-security/database-access-control.md) — database
  access control and multi-tenant isolation.
- [`CLD-MULTITENANT`](../07-cloud-security/multi-tenant-cloud-security.md) —
  cloud tenant partitioning, per-tenant KMS, and offboarding.
- [`CLD-IAM`](../07-cloud-security/cloud-iam.md) — external tenant role trust
  boundaries.
- [`IAM-RBAC`](../10-identity-access-security/role-based-access-control.md) —
  cross-tenant RBAC boundaries.
- [`IAM-SSO`](../10-identity-access-security/single-sign-on.md) — enterprise
  federation validation.
- [`IAM-LIFECYCLE`](../10-identity-access-security/user-lifecycle-management.md)
  — SCIM provisioning and lifecycle synchronization.
- [`IAM-ABAC`](../10-identity-access-security/attribute-based-access-control.md)
  — multi-hop subject and tenant context preservation.
- [`DPB-CLASS`](../11-data-privacy-security/data-classification.md) — data
  classification taxonomy and handling matrix.
- [`DPB-PRIVACY`](../11-data-privacy-security/personal-data-protection.md) — verified
  erasure and rectification propagation across downstream stores.
- [`DPB-RETENTION`](../11-data-privacy-security/data-retention.md) — automated lifecycle
  expiration across multi-tenant stores.
- [`DPB-DISPOSAL`](../11-data-privacy-security/secure-data-disposal.md) — tenant
  decommissioning sanitization verification.
- [`CRY-KM`](../12-cryptography-secrets/encryption-key-management.md) — key
  separation and master key dual control.
- [`CRY-ROTATION`](../12-cryptography-secrets/key-rotation.md) — dual-version
  key overlap and rotation.
- [`LOG-AUDIT`](../13-logging-monitoring/audit-trails.md) — unrepudiated actor
  attribution in audit trails.
- [`LOG-ACCESS`](../13-logging-monitoring/log-access-control.md) — field-level
  masking and PII segregation in logs.
- [`BDR-SECURITY`](../14-backup-disaster-recovery/backup-security.md) — restore
  sanitization for non-production environments.
- [`BDR-ENCRYPTION`](../14-backup-disaster-recovery/backup-encryption.md) —
  cryptographic erasure verification for backups.
- [`IR-CLASSIFICATION`](../15-incident-response/incident-classification.md) —
  cross-domain multi-tenant incident linking.
- [`EDM-DMARC`](../16-email-dns-domain-security/dmarc-security.md) — enforced platform and
  sender-domain DMARC policies.
- [`EDM-HIJACK`](../16-email-dns-domain-security/domain-hijacking-protection.md) — Registry
  Locks and dangling tenant subdomain takeover prevention.
- [`EDM-CT`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) — CT log
  monitoring for unauthorized SAN/wildcard issuance.

## Sources

- OWASP Application Security Verification Standard (ASVS) 5.0.0 —
  <https://asvs.owasp.org/>
- OWASP Top 10:2025 —
  <https://top10.owasp.org/>
- OWASP API Security Top 10:2023 —
  <https://api-security.owasp.org/>
- NIST SP 800-53 Rev. 5 (Release 5.2.0), Security and Privacy Controls —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-145, The NIST Definition of Cloud Computing —
  <https://csrc.nist.gov/pubs/sp/800/145/final>
- NIST SP 800-57 Part 1 Rev. 5, Recommendation for Key Management —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>
- IETF RFC 9700, Best Current Practice for OAuth 2.0 Security —
  <https://www.rfc-editor.org/info/rfc9700>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
