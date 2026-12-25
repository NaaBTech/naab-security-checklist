# Cloud Environment — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to public cloud IaaS and PaaS landing zones and production cloud workloads across
Amazon Web Services (AWS), Microsoft Azure and Google Cloud Platform (GCP) — covering
account/subscription hierarchy, federated IAM, VPC/VNet segmentation, compute metadata
protection, storage guardrails, CMEK encryption, IaC governance, control-plane logging
and cloud incident containment.

This profile does **not** cover:

- Provider-specific service names, CLI flags and console checks, which are documented in
  [AWS Profile](../07-cloud-security/aws-profile.md),
  [Azure Profile](../07-cloud-security/azure-profile.md) and
  [GCP Profile](../07-cloud-security/gcp-profile.md).
- Guest operating system internals, covered in [Production Server](production-server.md),
  [Linux Production Server](linux-production-server.md) and
  [Windows Production Server](windows-production-server.md).
- Kubernetes cluster and container runtime orchestration internals (`08`), or database
  engine controls (`production-database.md`).
- Organisational risk governance, covered separately in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md), and cloud provider
  physical datacentre facilities (owned by the CSP under the shared responsibility model),
  covered in [19 · Physical Security](../19-physical-security/index.md) (legal compliance
  interpretation under privacy laws sits outside this technical profile, while privacy
  engineering controls are drawn from Domain `11`).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
coordinates multi-domain cloud governance, workload identity, telemetry and containment.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 07 · Cloud Security | Authored | Landing zones, SCPs, federated cloud IAM, VPC/VNet isolation, IMDSv2, storage, CMEK and logging. |
| 09 · DevSecOps Security | Authored | Static IaC scanning, drift detection and policy-as-code guardrails. |
| 10 · Identity & Access Management | Authored | Workload identity federation and sender-constrained OAuth/OIDC tokens. |
| 11 · Data Protection & Privacy | Authored | Formal data classification, cryptographic cloud volume erasure, and tenant decommissioning sanitization. |
| 12 · Cryptography & Secrets | Authored | Dual-control split knowledge for root KMS/master key ceremonies. |
| 13 · Logging, Monitoring & SIEM | Authored | Threat intelligence enrichment across ingested cloud telemetry. |
| 14 · Backup & Disaster Recovery | Authored | Logically air-gapped vaults and multi-provider/multi-region vault diversity. |
| 15 · Incident Response | Authored | Cloud control-plane lockdown and cross-domain incident linking. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Cloud exception governance and vendor risk acceptance (`GRC-POL-005`, `GRC-TP`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | CSP physical facility attestation consumed via shared responsibility reviews (`PHY-DATACENTER-005`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`CLD-SHARED-001`](../07-cloud-security/cloud-shared-responsibility-model.md) | 07 · `CLD-SHARED` | Define service-model responsibility matrix | Document customer vs CSP ownership across every IaaS, PaaS and managed service in use. |
| [`CLD-ARCH-001`](../07-cloud-security/cloud-architecture-security.md) | 07 · `CLD-ARCH` | Segment environments via accounts or subscriptions | Isolate production, non-production, security-logging and shared-services accounts/projects. |
| [`CLD-ARCH-002`](../07-cloud-security/cloud-architecture-security.md) | 07 · `CLD-ARCH` | Enforce centralised Service Control Policies | Apply org-wide SCPs, Azure Policies or Org Policies blocking unapproved regions and root actions. |
| [`CLD-IAM-001`](../07-cloud-security/cloud-iam.md) | 07 · `CLD-IAM` | Centralise identity federation and eliminate static users | Federate human access from the corporate IdP; prohibit long-lived IAM user passwords and keys. |
| [`CLD-IAM-003`](../07-cloud-security/cloud-iam.md) | 07 · `CLD-IAM` | Use workload identity federation for services | Replace static cloud access keys with OIDC/workload identity roles bound to compute/CI runners. |
| [`CLD-NETWORK-001`](../07-cloud-security/cloud-network-security.md) | 07 · `CLD-NETWORK` | Enforce VPC/VNet segmentation and microsegmentation | Separate ingress, app and data subnets with explicit route tables and zero public DB routing. |
| [`CLD-NETWORK-004`](../07-cloud-security/cloud-network-security.md) | 07 · `CLD-NETWORK` | Route cloud services through private endpoints | Keep storage, KMS and PaaS traffic on private virtual network endpoints off the public internet. |
| [`CLD-COMPUTE-001`](../07-cloud-security/cloud-compute-security.md) | 07 · `CLD-COMPUTE` | Enforce hardened instance metadata service (IMDSv2) | Require session-oriented IMDSv2 / metadata headers and hop limits to block SSRF token theft. |
| [`CLD-STORAGE-001`](../07-cloud-security/cloud-storage-security.md) | 07 · `CLD-STORAGE` | Enforce account-level object storage public access block | Lock down public bucket/blob ACLs at the account/organisation level by default. |
| [`CLD-ENCRYPTION-001`](../07-cloud-security/cloud-encryption.md) | 07 · `CLD-ENCRYPTION` | Enforce Customer Managed Keys (CMEK/BYOK) governance | Encrypt production storage, queues and snapshots with CMKs whose key policies restrict decryption. |
| [`CLD-LOGGING-001`](../07-cloud-security/cloud-logging-monitoring.md) | 07 · `CLD-LOGGING` | Enable multi-region control-plane audit logging | Capture CloudTrail, Azure Activity Logs or Cloud Audit Logs across all regions into an isolated account. |
| [`CLD-EXPOSURE-004`](../07-cloud-security/cloud-resource-exposure.md) | 07 · `CLD-EXPOSURE` | Continuously detect unauthenticated public storage | Monitor CSPM and asset inventories for public buckets, snapshots or unauthenticated endpoints. |
| [`DEV-IAC-001`](../09-devsecops-security/infrastructure-as-code-security.md) | 09 · `DEV-IAC` | Run static security scanning on IaC templates | Gate Terraform, Bicep or CloudFormation merges on policy checks before `apply` reaches the cloud. |
| [`IAM-MACHINE-001`](../10-identity-access-security/machine-identities.md) | 10 · `IAM-MACHINE` | Eliminate static machine secrets via federation | Bind CI/CD pipelines and cross-cloud workloads via short-lived OIDC tokens instead of stored keys. |
| [`DPB-CLASS-001`](../11-data-privacy-security/data-classification.md) | 11 · `DPB-CLASS` | Establish formal data classification taxonomy and handling matrix | Classify cloud storage buckets, volumes, and PII datasets into sensitivity tiers enforcing handling rules. |
| [`DPB-DISPOSAL-002`](../11-data-privacy-security/secure-data-disposal.md) | 11 · `DPB-DISPOSAL` | Verify cryptographic erasure for cloud volumes and managed DBs | Confirm KMS key destruction and snapshot purging eliminate recovery paths when cloud storage retires. |
| [`BDR-IMMUTABLE-002`](../14-backup-disaster-recovery/immutable-and-offline-backups.md) | 14 · `BDR-IMMUTABLE` | Isolate backup vaults in logically air-gapped accounts | Store cloud snapshots and object backups in a separate vault account with WORM locks. |
| [`IR-CONTAINMENT-004`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Lock down cloud control plane and quarantine keys | Pre-stage IAM deny-all quarantine policies, session revocation and KMS key disable runbooks. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`CLD-COMPUTE-004`](../07-cloud-security/cloud-compute-security.md) | 07 · `CLD-COMPUTE` | Use confidential computing VM isolation where needed | Isolate sensitive compute workloads with hardware-encrypted VM memory and attestation. |
| [`CLD-CONFIG-004`](../07-cloud-security/cloud-configuration-management.md) | 07 · `CLD-CONFIG` | Automate policy remediation and self-healing guardrails | Auto-remediate high-confidence misconfigurations such as public buckets or unencrypted volumes. |
| [`CLD-ENCRYPTION-003`](../07-cloud-security/cloud-encryption.md) | 07 · `CLD-ENCRYPTION` | Back sensitive keys with FIPS 140-2/3 Level 3 HSMs | Store root or regulated CMEKs in dedicated cloud HSM partitions rather than shared multi-tenant KMS. |
| [`CLD-WORKLOAD-006`](../07-cloud-security/cloud-workload-protection.md) | 07 · `CLD-WORKLOAD` | Automate threat remediation and workload quarantine | Connect CWPP findings to security-group quarantine tags and forensic snapshot workflows. |
| [`CLD-BACKUP-007`](../07-cloud-security/cloud-backup-recovery.md) | 07 · `CLD-BACKUP` | Automate DR orchestration and IaC failover | Codify multi-region VPC, DNS and backup restore steps to meet recovery objectives reproducibly. |
| [`DEV-IAC-004`](../09-devsecops-security/infrastructure-as-code-security.md) | 09 · `DEV-IAC` | Run automated IaC drift detection | Reconcile live cloud state against Git IaC state continuously to catch console hotfixes. |
| [`DEV-IAC-005`](../09-devsecops-security/infrastructure-as-code-security.md) | 09 · `DEV-IAC` | Enforce Policy as Code across cloud deployments | Validate OPA/Sentinel/Checkov policies on deployment plans before provisioning resources. |
| [`DPB-DISPOSAL-005`](../11-data-privacy-security/secure-data-disposal.md) | 11 · `DPB-DISPOSAL` | Verify processor and cloud tenant decommissioning sanitization | Obtain contractual and technical sanitization verification when retiring SaaS or cloud sub-tenants. |
| [`LOG-MONITORING-005`](../13-logging-monitoring/security-monitoring.md) | 13 · `LOG-MONITORING` | Enrich cloud telemetry with threat intelligence | Correlate VPC Flow Logs, DNS logs and IAM API calls against known malicious ASNs and IOCs. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`IAM-SSO-005`](../10-identity-access-security/single-sign-on.md) | 10 · `IAM-SSO` | Enforce sender-constrained tokens and client certs | Require mTLS or DPoP where supported for high-privilege cloud APIs and federation brokers. |
| [`CRY-KM-005`](../12-cryptography-secrets/encryption-key-management.md) | 12 · `CRY-KM` | Require dual-control split knowledge for master keys | Protect BYOK wrapping ceremonies and external key store master secrets with quorum approval. |
| [`BDR-IMMUTABLE-006`](../14-backup-disaster-recovery/immutable-and-offline-backups.md) | 14 · `BDR-IMMUTABLE` | Maintain multi-provider or multi-region vault diversity | Replicate tier-zero recovery artifacts across isolated regions or providers to survive tenant lockout. |
| [`IR-CLASSIFICATION-006`](../15-incident-response/incident-classification.md) | 15 · `IR-CLASSIFICATION` | Link multi-vector incidents across cloud and on-prem | Correlate IdP token theft, CI/CD runner abuse and cloud control-plane API calls as one campaign. |

## Implementation notes

### Landing zone guardrails before workload deployment (`CLD-ARCH-001`, `CLD-ARCH-002`, `CLD-LOGGING-001`)

Cloud security fails when teams provision ad-hoc accounts without organisational guardrails.
Establish the account/subscription hierarchy (`CLD-ARCH-001`), preventive SCP/Org Policies
(`CLD-ARCH-002`) and centralised, isolated control-plane logging (`CLD-LOGGING-001`) in
the landing zone before onboarding any application workload.

### Eliminating static credentials (`CLD-IAM-001`, `CLD-IAM-003`, `IAM-MACHINE-001`, `CLD-COMPUTE-001`)

Static cloud API keys in CI variables or developer workstations are the leading cause of
cloud account compromise. Enforce corporate IdP federation (`CLD-IAM-001`), OIDC workload
identity (`CLD-IAM-003`, `IAM-MACHINE-001`) and IMDSv2 (`CLD-COMPUTE-001`) together so
stolen SSRF responses or leaked repos yield no long-lived credentials.

### Blast-radius separation for logs, KMS and backups (`CLD-ENCRYPTION-001`, `BDR-IMMUTABLE-002`, `IR-CONTAINMENT-004`)

Never store backups or audit logs inside the same account or under the same IAM admins as
the production workload. Isolating backup vaults (`BDR-IMMUTABLE-002`) and audit sinks
(`CLD-LOGGING-001`) in separate governance accounts guarantees forensic trails and clean
snapshots survive a compromised workload account.

## Important dependencies

- **Depends on:** `CLD-SHARED-001` — service-model boundaries must be mapped per cloud
  service before assigning responsibility for patching, network controls and log capture.
- **Depends on:** `CLD-ARCH-001` and `CLD-ARCH-002` — dedicated security, logging and
  backup accounts plus SCP guardrails must exist before `CLD-LOGGING-001` and
  `BDR-IMMUTABLE-002` can enforce cross-account isolation.
- **Apply in order:** `CLD-SHARED-001` → `CLD-ARCH-001` → `CLD-ARCH-002` → `CLD-IAM-001`
  → `CLD-LOGGING-001` → `CLD-NETWORK-001` → `DEV-IAC-001`. Securing identity, org
  guardrails and logging ahead of VPC provisioning ensures every IaC deployment is
  attributable and constrained from day one.
- **Operational interplay:** `CLD-ENCRYPTION-001` interacts directly with
  `BDR-IMMUTABLE-002` and `IR-CONTAINMENT-004`: revoking or disabling a CMK immediately
  renders encrypted production volumes and backups unreadable, so backup vaults must hold
  independently authorised recovery keys or cross-account re-encrypted copies.

## Control references

- [`CLD-SHARED`](../07-cloud-security/cloud-shared-responsibility-model.md) — shared
  responsibility matrices.
- [`CLD-ARCH`](../07-cloud-security/cloud-architecture-security.md) — multi-account
  landing zones and SCP guardrails.
- [`CLD-IAM`](../07-cloud-security/cloud-iam.md) — IdP federation and workload identity.
- [`CLD-NETWORK`](../07-cloud-security/cloud-network-security.md) — VPC/VNet
  segmentation and private endpoints.
- [`CLD-COMPUTE`](../07-cloud-security/cloud-compute-security.md) — IMDSv2 enforcement
  and confidential computing.
- [`CLD-STORAGE`](../07-cloud-security/cloud-storage-security.md) — account-level public
  access blocks.
- [`CLD-ENCRYPTION`](../07-cloud-security/cloud-encryption.md) — CMEK/BYOK and HSM-backed
  keys.
- [`CLD-LOGGING`](../07-cloud-security/cloud-logging-monitoring.md) — multi-region
  control-plane logging.
- [`CLD-EXPOSURE`](../07-cloud-security/cloud-resource-exposure.md) — public bucket and
  snapshot exposure detection.
- [`CLD-CONFIG`](../07-cloud-security/cloud-configuration-management.md) — automated
  policy remediation.
- [`CLD-WORKLOAD`](../07-cloud-security/cloud-workload-protection.md) — automated
  workload quarantine.
- [`CLD-BACKUP`](../07-cloud-security/cloud-backup-recovery.md) — IaC-driven DR
  failover automation.
- [`DEV-IAC`](../09-devsecops-security/infrastructure-as-code-security.md) — IaC scanning,
  drift detection and Policy as Code.
- [`IAM-MACHINE`](../10-identity-access-security/machine-identities.md) — federated
  workload identities.
- [`IAM-SSO`](../10-identity-access-security/single-sign-on.md) — sender-constrained
  tokens.
- [`DPB-CLASS`](../11-data-privacy-security/data-classification.md) — formal data
  classification taxonomy and handling matrix.
- [`DPB-DISPOSAL`](../11-data-privacy-security/secure-data-disposal.md) — cloud volume
  cryptographic erasure and tenant decommissioning verification.
- [`CRY-KM`](../12-cryptography-secrets/encryption-key-management.md) — split-knowledge
  master key governance.
- [`LOG-MONITORING`](../13-logging-monitoring/security-monitoring.md) — threat-intel
  telemetry enrichment.
- [`BDR-IMMUTABLE`](../14-backup-disaster-recovery/immutable-and-offline-backups.md) —
  air-gapped WORM vaults and multi-provider diversity.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) — cloud
  control-plane lockdown.
- [`IR-CLASSIFICATION`](../15-incident-response/incident-classification.md) —
  cross-domain campaign linking.

## Sources

- NIST SP 800-145, The NIST Definition of Cloud Computing —
  <https://csrc.nist.gov/pubs/sp/800/145/final>
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and
  Organizations —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-207, Zero Trust Architecture —
  <https://csrc.nist.gov/pubs/sp/800/207/final>
- AWS Security Documentation —
  <https://docs.aws.amazon.com/security/>
- Microsoft Azure Security Documentation —
  <https://learn.microsoft.com/en-us/azure/security/>
- Google Cloud Security Documentation —
  <https://cloud.google.com/security/best-practices>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
