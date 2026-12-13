# Cloud Shared Responsibility Model Security Checklist

## Metadata

- **Checklist ID:** CLD-SHARED
- **Domain:** 07 · Cloud Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Public, private, and hybrid cloud environments (AWS, Azure, GCP, and SaaS)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The cloud shared responsibility model dictates how security obligations are partitioned between Cloud Service Providers (CSPs) and
their enterprise customers. Misunderstanding this division—specifically assuming that a cloud provider automatically secures, backs up,
patches, or encrypts customer workloads—represents the primary root cause of major enterprise cloud breaches.
This checklist provides verifiable technical security requirements and assessment procedures for operationalizing the shared
responsibility model across Infrastructure as a Service (IaaS), Platform as a Service (PaaS), and Software as a Service (SaaS). It
establishes rigorous verification criteria for customer control implementation, compliance attestation review, incident escalation
interfaces, cryptographic key custody, and secure decommissioning.

## 2. Scope

**In scope**

- Enterprise cloud workloads deployed across public cloud environments, including Amazon Web Services (AWS), Microsoft Azure,
  and Google Cloud Platform (GCP).
- Formal service model responsibility matrix definition across IaaS, PaaS, and SaaS consumption tiers.
- Independent verification of CSP third-party compliance attestations (SOC 1/2 Type II, ISO 27001, FedRAMP, PCI-DSS AoC).
- Customer Control Responsibilities (CCR) in managed services, including customer-managed keys (CMEK) and logging pipelines.
- Hardware and virtualization tenancy isolation: dedicated hosts, bare metal, and confidential virtual machine computing.
- CSP incident response escalation pathways, status notification hooks, and joint security investigation procedures.
- Cryptographic key custody and customer-controlled Key Management Service (KMS) governance.
- Cloud resource decommissioning, snapshot sanitization, and cryptographic data erasure.

**Out of scope**

- Host-level operating system patching is governed in Domain 03 (`SRV`).
- Application software development security is governed in Domain 09 (`DEV`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Navigating cloud security boundaries requires understanding the fundamental tiers of the shared responsibility framework:

1. **Service Model Division of Responsibility (NIST SP 800-145):**
   - **IaaS:** CSP owns physical facilities, hardware, and hypervisor virtualization. Customer owns the OS, network configuration,
     firewalls, runtime platforms, IAM, applications, and all customer data.
   - **PaaS:** CSP owns infrastructure, hypervisor, OS, and runtime platform patching. Customer owns application logic, network
     access restrictions, authentication, secrets, and data classification.
   - **SaaS:** CSP owns physical infrastructure, operating systems, applications, and availability. Customer owns identity, access
     entitlements, data governance, client endpoints, and configuration posture.
2. **Customer Control Responsibilities (CCRs):** Even in fully managed services (e.g., AWS RDS, Azure SQL, GCP Cloud SQL), the CSP
   merely provides the security capability; the customer retains the obligation to enable TLS, mandate authentication, configure
   firewalls, and maintain point-in-time recovery configurations.
3. **Confidential Computing:** Modern cloud hypervisors support memory encryption technologies (e.g., AMD SEV-SNP, Intel TDX) that
   isolate running virtual machines and enclaves from the hypervisor and CSP administrators, establishing hardware-verified isolation.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Security assessments of shared responsibility governance must execute the following procedures:

1. **Matrix Verification:** Inspect enterprise cloud architecture documentation against provider-specific shared responsibility models.
2. **Attestation Auditing:** Access provider compliance portals (e.g., AWS Artifact, Azure Service Trust Portal, GCP Compliance Reports
   Manager) and verify current certification scope.
3. **Technical Configuration Scan:** Query cloud APIs via CLI tools (`aws`, `az`, `gcloud`) to ensure customer responsibilities are enabled.
4. **Key Custody Verification:** Audit KMS key policies to confirm customer administrative custody and absence of broad provider defaults.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-SHARED-001 Service Model Responsibility Matrix and Boundary Definition

- **Requirement:** Organizations MUST formalize, document, and maintain a Service Model Responsibility Matrix for every cloud service
  utilized across IaaS, PaaS, and SaaS environments. The matrix MUST delineate security boundaries between the CSP and the organization
  across physical security, hypervisor virtualization, OS patch management, network ingress/egress filtering, application runtime,
  database configuration, identity governance, and data classification. System documentation MUST explicitly state the
  defaults accurately: CSPs apply default encryption at rest with provider-managed keys on major services (for example
  S3/EBS, Azure Storage/SQL, GCP services) — that default does not satisfy customer key-custody requirements, and the
  customer retains responsibility for key choice (CMEK where required), access privileges, and application-tier backups.
- **Security Objective:** Eliminate erroneous assumptions regarding CSP security responsibilities and establish clear accountability
  for customer-owned security controls across all deployed cloud assets.
- **Risk:** Assuming that cloud providers automatically configure firewall rules, protect database ports, or back up application
  data leads to unpatched vulnerabilities, exposed administrative endpoints, and catastrophic unrecoverable data loss.
- **Applicability:** All enterprise cloud accounts, subscriptions, projects, and SaaS integrations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review enterprise cloud architecture documentation and workload inventories.
  2. Inspect the documented responsibility matrix for representative cloud services (e.g., AWS EC2 vs. AWS RDS vs. AWS Lambda; Azure
     VM vs. Azure App Service; GCP Compute Engine vs. Cloud Run).
  3. Verify that each service entry explicitly identifies whether operating system patching, runtime maintenance, network rules, and
     data protection are owned by the CSP or the customer.
  4. Confirm that workload system security plans (SSPs) acknowledge customer obligations for database encryption and access management.
- **Expected Result:** A comprehensive responsibility matrix exists, accurately reflecting provider-specific service models with zero
  unassigned security domains.
- **Evidence:** Enterprise Cloud Security Architecture Matrix and signed Workload Security Plans.
- **Remediation:** Draft and publish a standardized Cloud Shared Responsibility Matrix aligned with NIST SP 800-145 and CSP guidelines;
  distribute to all cloud engineering and DevOps teams.
- **References:** NIST SP 800-145 — <https://csrc.nist.gov/pubs/sp/800/145/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>;
  NIST SP 800-53 Rev. 5, SA-9, CA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CLD-SHARED-002 Verification of Cloud Service Provider Compliance and Attestation

- **Requirement:** Cloud compliance teams MUST annually obtain and inspect independent third-party audit attestations for all CSPs
  supporting enterprise workloads. Verification MUST encompass SOC 2 Type II reports, ISO/IEC 27001 certifications, FedRAMP authorizations
  (where applicable), and PCI-DSS Attestations of Compliance (AoC). The inspection MUST verify that: (1) the specific geographic regions
  used by the organization are included in the audit scope; (2) the specific cloud services deployed are certified; and (3) all
  Complementary User Entity Controls (CUECs) outlined in the SOC 2 report are implemented by the customer.
- **Security Objective:** Validate that cloud providers adhere to rigorous third-party verified operational, physical, and environmental
  controls, and ensure all customer-side prerequisite controls (CUECs) are operational.
- **Risk:** Relying on uncertified cloud services or failing to implement CUECs voids enterprise compliance, exposes systems to supply
  chain vulnerabilities, and leaves regulatory audit failures unaddressed.
- **Applicability:** All cloud service providers and third-party SaaS vendors handling sensitive data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Log in to provider compliance portals: AWS Artifact, Azure Service Trust Portal, or GCP Compliance Reports Manager.
  2. Download the most recent SOC 2 Type II and ISO 27001 certificates for each active cloud provider.
  3. Verify that the report issue date is within the preceding 12 months.
  4. Cross-reference the list of audited services and regions against the organization's active service catalog.
  5. Extract the section titled "Complementary User Entity Controls" (CUECs) and verify that internal controls address each customer
     obligation (e.g., IAM credential hygiene, customer KMS key rotation, secure API access).
- **Expected Result:** Current third-party audit reports are verified for all CSPs; all listed CUECs have documented internal mappings.
- **Evidence:** Downloaded SOC 2 Type II reports and documented CUEC internal control compliance matrix.
- **Remediation:** Obtain missing compliance reports via provider portals, retire uncertified cloud services from production environments,
  and implement any missing CUEC requirements within 30 days.
- **References:** NIST SP 800-53 Rev. 5, CA-2, SA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SHARED-003 Customer Control Responsibilities (CCR) Implementation in PaaS and SaaS

- **Requirement:** Organizations utilizing Platform as a Service (PaaS) and Software as a Service (SaaS) MUST identify, enable, and
  audit all configurable Customer Control Responsibilities (CCRs). Cloud administrators MUST NOT rely on default PaaS/SaaS security
  settings. At a minimum, customer-side configuration MUST enforce: (1) Customer-Managed Encryption Keys (CMEK); (2) private network
  endpoints or VPC service controls restricting public internet ingress; (3) real-time security log streaming to the enterprise SIEM;
  and (4) Single Sign-On (SSO) integration with enterprise identity providers enforcing multi-factor authentication (MFA).
- **Security Objective:** Guarantee that managed cloud services operate under hardened, organizationally governed security controls
  rather than permissive public cloud defaults.
- **Risk:** Unconfigured PaaS databases or SaaS applications default to public internet listeners, provider-managed key custody, and
  isolated log silos, leaving them vulnerable to external exploitation without audit visibility.
- **Applicability:** All PaaS database engines, serverless compute functions, API gateways, and enterprise SaaS platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query RDS instances for public exposure and KMS key configuration:
     `aws rds describe-db-instances`
     and verify `PubliclyAccessible` is `false` and `KmsKeyId` references a customer CMK.
  2. In Azure, query SQL Databases for transparent data encryption and private endpoints:
     `az sql db tde show --resource-group <rg> --server <server> --database <db> --query "status"`
     and verify TDE is active with customer key management.
  3. In GCP, verify Cloud SQL instances enforce private IP and SSL/TLS:
     `gcloud sql instances describe <instance> --format="json(settings.ipConfiguration, settings.dataDiskEncryptionConfiguration)"`.
  4. Confirm that public IP addresses are disabled by checking `settings.ipConfiguration.ipv4Enabled` is `false`
     (optionally with `privateNetwork` set) — an empty `authorizedNetworks` list does **not** disable the public IP
     when `ipv4Enabled` is true — and that customer-managed keys are active.
- **Expected Result:** PaaS and SaaS services have public endpoints disabled, use customer-managed encryption keys, and export audit logs.
- **Evidence:** CLI query outputs confirming private network binding, CMEK association, and SIEM logging ingestion.
- **Remediation:** Reconfigure PaaS resources to disable public endpoints, bind services to private VPC subnets via private endpoints,
  associate customer-managed KMS keys, and configure diagnostic log streaming.
- **References:** NIST SP 800-53 Rev. 5, AC-3, SC-7, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; AWS Security Documentation —
  <https://docs.aws.amazon.com/security/>; Microsoft Azure Security Documentation —
  <https://learn.microsoft.com/en-us/azure/security/>; Google Cloud Security Documentation —
  <https://cloud.google.com/security/best-practices>

### CLD-SHARED-004 Hypervisor and Physical Hardware Isolation Assurance in IaaS

- **Requirement:** Regulated and high-consequence workloads processing top-secret, classified, or sensitive financial data on IaaS
  MUST enforce physical hardware or cryptographic virtualization isolation. Security architects MUST evaluate multi-tenant virtualization
  risks and mandate Dedicated Hosts, Bare Metal instances, or Confidential Computing virtual machines utilizing hardware-based memory
  encryption (e.g., AMD SEV-SNP, Intel TDX). Dedicated tenancy and bare metal isolate tenants from each other but do **not**
  by themselves prevent CSP hypervisor inspection of memory; only confidential-computing memory encryption (SEV-SNP/TDX)
  provides that property, and mechanisms such as AWS Nitro Enclaves isolate workloads from the host OS rather than by
  memory encryption.
- **Security Objective:** Protect sensitive cryptographic keys and memory-resident data against cross-tenant side-channel attacks,
  hypervisor breakout vulnerabilities, and unauthorized physical host memory extraction.
- **Risk:** Multi-tenant cloud hypervisors share CPU caches and memory buses among untrusted tenants; theoretical microarchitectural
  flaws (e.g., Spectre, Meltdown, Rowhammer) could allow neighboring VMs to leak cryptographic keys or confidential records.
- **Applicability:** Critical workloads subject to strict isolation compliance (e.g., PCI-DSS PIN processing, HIPAA, defense secrets).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect EC2 instances running critical workloads:
     `aws ec2 describe-instances` and verify that `Placement.Tenancy` is `dedicated` or `host`,
     or that the instance type is a bare metal instance (`.metal`).
  2. Verify that tenant isolation requirements are validated in workload architecture designs.
  3. In Azure, verify Confidential Computing VM settings:
     `az vm show --resource-group <rg> --name <vm> --query "securityProfile"` and verify
     `securityProfile.securityType` is `ConfidentialVM` together with its `uefiSettings` (secure boot / vTPM) — a
     `secureBootEnabled` value alone does not establish confidential-computing type.
  4. In GCP, verify Confidential VM status:
     `gcloud compute instances describe <instance> --format="value(confidentialInstanceConfig.enableConfidentialCompute)"`
     and verify value is `TRUE`.
- **Expected Result:** High-consequence workloads enforce dedicated hardware tenancy or hardware-verified memory encryption.
- **Evidence:** Instance configuration outputs demonstrating dedicated tenancy or active Confidential Computing properties.
- **Remediation:** Re-deploy target workloads onto Dedicated Hosts or migrate VM instances to Confidential VM instance families
  with Secure Boot and hardware memory encryption enabled.
- **References:** NIST SP 800-53 Rev. 5, SC-39 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SHARED-005 Cloud Incident Response Interface and Mutual Notification Handshake

- **Requirement:** Enterprise incident response teams MUST establish, document, and test operational communication interfaces and
  escalation workflows with each CSP. Organizations MUST maintain enterprise-tier cloud support subscriptions that provide 24/7 security
  incident escalation with guaranteed initial response times (e.g., AWS Enterprise Support, Azure Rapid Response, GCP Mission Critical
  Services). Security teams MUST configure automated notification hooks (e.g., AWS Health Dashboard, Azure Service Health, GCP Service
  Health) to ingest provider security bulletins, maintenance notices, and compromised infrastructure alerts directly into the enterprise
  Security Operations Center (SOC).
- **Security Objective:** Guarantee rapid, coordinated communication and investigative support between the enterprise SOC and the CSP
  during active security incidents, distributed denial of service (DDoS) events, or infrastructure compromises.
- **Risk:** Lacking direct CSP escalation channels delays incident containment during critical cloud security events, potentially
  permitting widespread data exfiltration or operational paralysis.
- **Applicability:** All production cloud accounts and enterprise cloud tenants.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect enterprise cloud subscription agreements; verify that an active 24/7 technical security support tier is maintained.
  2. Verify designated security contacts in cloud account profiles:
     - In AWS: `aws account get-alternate-contact --alternate-contact-type SECURITY`.
     - In Azure: verify Security Contact in Microsoft Defender for Cloud settings.
     - In GCP: verify Essential Contacts under the `SECURITY` notification category.
  3. Review webhook or SNS/EventGrid integrations piping cloud health notifications to SOC alerting tools (e.g., PagerDuty, Slack, Jira).
  4. Perform an annual table-top exercise validating CSP emergency ticket escalation and joint forensics procedures.
- **Expected Result:** Cloud accounts designate verified security contacts; automated notification feeds are active;
  escalation paths are tested.
- **Evidence:** Query outputs of registered security contacts and SOC webhook integration architecture documentation.
- **Remediation:** Register active security distribution lists in cloud account profiles and configure automated cloud health event
  forwarding to the enterprise SOC.
- **References:** NIST SP 800-53 Rev. 5, IR-4, IR-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SHARED-006 Cryptographic Key Custody and KMS Boundary Separation

- **Requirement:** Cloud storage, compute volumes, and database services MUST enforce customer key custody through Customer Managed
  Keys (CMK / CMEK) in cloud Key Management Services. Default provider-managed keys (where the CSP fully controls the key lifecycle,
  rotation, and access policy without customer visibility) MUST NOT be utilized for sensitive or confidential datasets. Key policies
  MUST enforce strict separation of duties, restricting key administration permissions (`kms:*Key*`,
  `Microsoft.KeyVault/vaults/keys/write` in ARM or the Key Vault data-plane Keys Write role,
  `cloudkms.cryptoKeys.create`) to designated security architects while granting cryptographic operation rights
  (`kms:Decrypt`, `kms:GenerateDataKey`) strictly to authorized service identities.
- **Security Objective:** Decouple data confidentiality from cloud provider infrastructure access, ensuring that CSP staff and
  unauthorized cloud identities cannot access or decrypt customer data assets.
- **Risk:** Provider-managed keys allow any identity with broad storage read permissions to transparently read decrypted data without
  triggering independent KMS audit logs or policy evaluation barriers.
- **Applicability:** All cloud storage volumes, object buckets, managed databases, and serverless secrets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect KMS key policies:
     `aws kms get-key-policy --key-id <key-id> --policy-name default --output text`.
  2. Verify that the key policy enforces explicit separation between key administrators and key users, and that `EnableKeyRotation`
     is set to `true`: `aws kms get-key-rotation-status --key-id <key-id>`.
  3. In Azure, verify Key Vault access policies and automated rotation:
     `az keyvault key rotation-policy show --vault-name <vault> --name <key>`
     and confirm an active rotation policy (the `attributes` of `az keyvault key show` evidence key state, not rotation policy).
  4. In GCP, verify Cloud KMS key ring policies and crypto key versions:
     `gcloud kms keys describe <key> --keyring <ring> --location <loc> --format="json(rotationPeriod,nextRotationTime)"`.
- **Expected Result:** Storage and databases use customer-managed keys with automated annual rotation and strict IAM separation.
- **Evidence:** KMS key policy documents, CLI rotation status outputs, and storage volume encryption attributes.
- **Remediation:** Create dedicated customer-managed keys (CMKs), configure automated annual rotation, update resource encryption
  configurations to use the customer CMK, and revoke broad KMS administration rights from application roles.
- **References:** NIST SP 800-53 Rev. 5, SC-12, SC-13, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; AWS Security Documentation —
  <https://docs.aws.amazon.com/security/>; Microsoft Azure Security Documentation —
  <https://learn.microsoft.com/en-us/azure/security/>; Google Cloud Security Documentation —
  <https://cloud.google.com/security/best-practices>

### CLD-SHARED-007 Cloud Service Decommissioning and Cryptographic Data Sanitization

- **Requirement:** Organizations decommissioning cloud virtual machine disks, object storage buckets, database instances, or tenant
  subscriptions MUST enforce verified cryptographic data sanitization before releasing underlying storage blocks back to the CSP.
  Decommissioning procedures MUST: (1) permanently delete customer-managed encryption keys from the KMS, rendering all previously written
  ciphertext blocks unrecoverable; (2) purge all object versions, multipart uploads, and automated backup snapshots; and (3) verify that
  DNS records and service endpoints are deleted to prevent Cloud Subdomain Takeover attacks.
- **Security Objective:** Guarantee that retired cloud storage and database volumes cannot be recovered or reconstituted by subsequent
  tenants or malicious actors through storage media salvage or residual snapshot harvesting.
- **Risk:** Decommissioning a storage container without crypto-shredding keys or purging versions leaves sensitive customer records
  accessible in lingering snapshots, while orphaned DNS records lead to complete domain hijacking.
- **Applicability:** All cloud workloads undergoing retirement, migration, or teardown.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the decommissioning runbook for cloud storage and compute services.
  2. In AWS, verify that KMS key deletion has been scheduled or executed (`PendingDeletion` status):
     `aws kms describe-key --key-id <key-id> --query "KeyMetadata.KeyState"`.
  3. Verify that all automated snapshots associated with the decommissioned database or volume have been purged:
     `aws rds describe-db-snapshots --db-instance-identifier <db-id>`.
  4. Query public DNS records pointing to the decommissioned cloud resource (e.g., CNAME to `s3-website.amazonaws.com` or
     `trafficmanager.net`); confirm zero dangling DNS records remain.
- **Expected Result:** Encryption keys are crypto-shredded; all snapshots and storage versions are purged; dangling DNS records are removed.
- **Evidence:** KMS key state query outputs showing deletion, snapshot purge logs, and DNS query verification records.
- **Remediation:** Revoke and schedule deletion of associated KMS keys, execute automated cleanup scripts purging all lingering snapshots,
  and delete all orphaned Route53 / DNS zone records.
- **References:** NIST SP 800-53 Rev. 5, MP-6, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-SHARED-001 | Service Model Responsibility Matrix and Boundary Definition | Required | NOT-TESTED | | | | |
| CLD-SHARED-002 | Verification of Cloud Service Provider Compliance and Attestation | Required | NOT-TESTED | | | | |
| CLD-SHARED-003 | Customer Control Responsibilities (CCR) Implementation in PaaS and SaaS | Required | NOT-TESTED | | | | |
| CLD-SHARED-004 | Hypervisor and Physical Hardware Isolation Assurance in IaaS | Recommended | NOT-TESTED | | | | |
| CLD-SHARED-005 | Cloud Incident Response Interface and Mutual Notification Handshake | Required | NOT-TESTED | | | | |
| CLD-SHARED-006 | Cryptographic Key Custody and KMS Boundary Separation | Required | NOT-TESTED | | | | |
| CLD-SHARED-007 | Cloud Service Decommissioning and Cryptographic Data Sanitization | Required | NOT-TESTED | | | | |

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

- NIST SP 800-145 The NIST Definition of Cloud Computing (Final) —
  <https://csrc.nist.gov/pubs/sp/800/145/final> — Public Domain
- AWS Security Documentation — <https://docs.aws.amazon.com/security/> — PROPRIETARY
- Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/> —
  MICROSOFT-PROPRIETARY
- Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices> — PROPRIETARY
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
