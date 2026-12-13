# Cloud Storage Security Checklist

## Metadata

- **Checklist ID:** CLD-STORAGE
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

Cloud object storage (AWS S3, Azure Blob Storage, Google Cloud Storage) forms the primary repository for enterprise data lakes, database
backups, application media, sensitive customer records, and analytical data stores. Because cloud storage architectures are globally
addressable via public REST APIs, misconfigured access controls or inadvertently disabled public access blocks represent the single
most catastrophic cause of massive enterprise data breaches. A single exposed storage bucket can leak millions of confidential records
to automated scanners within minutes.
This checklist provides verifiable technical security requirements and assessment procedures for securing cloud storage across AWS,
Azure, and Google Cloud Platform. It covers account-level public access blocking, server-side encryption with Customer Managed Keys
(CMEK), fine-grained bucket and IAM policies, immutable WORM object locks, comprehensive data access event logging, automated sensitive
data discovery (DLP), and automated lifecycle retirement.

## 2. Scope

**In scope**

- Cloud object storage systems: Amazon Simple Storage Service (AWS S3), Azure Blob Storage, and Google Cloud Storage (GCS).
- Preventative public access blocking guardrails enforced at account, subscription, project, and bucket/container levels.
- Cryptographic server-side encryption with Customer Managed Keys (CMEK) and mandatory TLS enforcement in bucket policies.
- Resource-based access policies (Bucket Policies, Azure Shared Access Signatures, GCS Uniform Bucket-Level Access).
- Object versioning, Multi-Factor Authentication (MFA) delete, and Write Once Read Many (WORM) immutable compliance locks.
- Forensic data event logging (AWS CloudTrail S3 data events, Azure Storage diagnostic logs, GCP Cloud Storage data access logs).
- Automated discovery and classification of sensitive data (PII, PCI, secrets) via native cloud DLP services.
- Automated lifecycle management policies, tier transitions, and cryptographic data sanitization.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing cloud object storage requires four synchronized layers of control:

1. **Non-Bypassable Public Access Blocking:** Account-level and organization-level guardrails (AWS S3 Block Public Access, Azure Policy
   `allowBlobPublicAccess: false`, GCP Public Access Prevention) override individual bucket settings, ensuring that accidental or
   malicious attempts to expose buckets to `AllUsers` or `AuthenticatedUsers` are denied by platform policy.
2. **Envelope Encryption with Customer-Managed Keys:** Data is encrypted at rest using envelope encryption where object plaintext is
   encrypted with a unique data encryption key (DEK) protected by a Customer Managed Key (CMEK) in cloud KMS. Bucket policies deny
   `s3:PutObject` requests that do not specify the approved KMS key.
3. **Immutability and Ransomware Defense:** S3 Object Lock, Azure Immutable Blob Storage, and GCS Bucket Lock enforce compliance-mode
   WORM retention, preventing objects from being overwritten, deleted, or encrypted by ransomware during the mandatory retention window.
4. **Data Event Telemetry and Continuous Classification:** All object reads, writes, and deletes generate high-fidelity audit records
   streamed to security analytics. Automated scanners (AWS Macie, Microsoft Purview, GCP Sensitive Data Protection) continuously audit
   buckets to detect unencrypted PII or exposed credentials.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud storage security MUST:

1. **Audit Account-Level Public Access Blocks:** Verify that account-level Block Public Access is active across all cloud accounts
   and that organization guardrails prevent disabling these protections.
2. **Inspect Individual Bucket Configurations:** Verify that individual storage buckets enforce public access blocks, disable legacy
   Access Control Lists (ACLs), and mandate Uniform Bucket-Level Access.
3. **Verify CMEK Encryption and Policy Denials:** Test that bucket policies explicitly reject unencrypted object uploads and enforce
   KMS customer-managed keys.
4. **Audit Transport Encryption Rules:** Confirm that bucket policies contain explicit `Deny` statements for requests where
   `aws:SecureTransport` is `false` or where TLS version is below 1.2.
5. **Inspect Versioning and Object Locks:** Validate that critical data and backup buckets have object versioning enabled and enforce
   immutable Object Lock retention in Compliance mode.
6. **Audit Data Event Logging Pipelines:** Verify that S3/Blob/GCS data events are actively recorded and delivered to central SIEM
   storage with automated alerting on bulk exfiltration attempts.
7. **Review DLP Finding Reports:** Inspect automated data classification dashboards to verify that sensitive data stores are cataloged
   and that discovered credentials or unmasked PII trigger immediate remediation.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-STORAGE-001 Public Access Prevention and Account-Level Storage Block Guardrails

- **Requirement:** Organizations MUST enforce centralized public access blocking across 100% of cloud storage accounts and buckets.
  On AWS, S3 Block Public Access MUST be enabled at the account level (`BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`,
  `RestrictPublicBuckets`) and enforced via Organization Service Control Policies. On Azure, storage accounts MUST enforce
  `allowBlobPublicAccess: false`. On Google Cloud Platform, all Cloud Storage buckets MUST enforce Public Access Prevention
  (`publicAccessPrevention: "enforced"`) and Uniform Bucket-Level Access (`uniformBucketLevelAccess.enabled: true`).
- **Security Objective:** Guarantee that cloud storage buckets cannot be made accessible to the public internet, regardless of individual
  bucket policy misconfigurations or permissive object ACLs.
- **Risk:** Omitting account-level public access blocks allows developers or automated scripts to create publicly readable buckets,
  exposing corporate secrets, customer records, and internal backups to immediate internet harvesting.
- **Applicability:** All cloud accounts, storage accounts, and object storage buckets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query account-level S3 Block Public Access:
     `aws s3control get-public-access-block --account-id <account-id>`.
  2. Verify that all four settings (`BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`, `RestrictPublicBuckets`) are `true`.
  3. In Azure, verify public access configuration on all storage accounts:
     `az storage account list` and verify `allowBlobPublicAccess` is `false`.
  4. In GCP, verify organization public access prevention constraint:
     `gcloud resource-manager org-policies describe constraints/storage.publicAccessPrevention --organization=<org-id>`.
  5. Confirm that organization guardrails deny any API attempt to disable public access block settings.
- **Expected Result:** Account-level and bucket-level public access blocks are enabled across 100% of cloud accounts and storage assets.
- **Evidence:** S3 Public Access Block configuration JSON, Azure storage account property exports, and GCP org-policy manifests.
- **Remediation:** Enable S3 Block Public Access at the account level immediately; set `allowBlobPublicAccess: false` on Azure storage
  accounts; enforce GCP `storage.publicAccessPrevention` organization policy.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-STORAGE-002 Object Storage Server-Side Encryption with Customer-Managed Keys (CMEK/BYOK)

- **Requirement:** All cloud storage buckets and individual objects MUST enforce server-side encryption at rest using Customer Managed
  Keys (AWS KMS CMEK, Azure Key Vault Customer-Managed Keys, GCP Cloud KMS CMEK). Storage bucket policies MUST: (1) mandate server-side
  encryption on all object write operations; (2) deny `PutObject` / write operations that specify default provider-managed keys (e.g.,
  `AES256` / `aws:kms` default key) instead of the designated organizational CMEK; and (3) enforce annual automatic key rotation on
  the underlying KMS key.
- **Security Objective:** Maintain complete cryptographic ownership and custody over stored data, ensuring that access can be revoked
  cryptographically and that data is protected against physical media compromise.
- **Risk:** Relying on default platform-managed encryption keys leaves data vulnerable to cross-tenant hypervisor access, fails regulatory
  key custody mandates, and prevents cryptographic revocation upon incident containment.
- **Applicability:** All cloud storage buckets, blob containers, and object repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect bucket encryption configuration:
     `aws s3api get-bucket-encryption --bucket <bucket-name>`.
  2. Verify that `SSEAlgorithm` is `aws:kms` and `KMSMasterKeyID` references an active customer-managed KMS key ARN.
  3. In Azure, verify storage account encryption key source:
     `az storage account show --name <account> --resource-group <rg>` and confirm key source is `Microsoft.Keyvault`.
  4. In GCP, verify bucket default KMS key:
     `gcloud storage buckets describe gs://<bucket-name>` and confirm `defaultKmsKeyName` references a Cloud KMS key.
  5. Verify that the underlying KMS key has automatic rotation enabled.
- **Expected Result:** 100% of storage buckets enforce server-side encryption with Customer Managed Keys and automated rotation.
- **Evidence:** Bucket encryption configuration JSON, KMS key policy manifests, and rotation status reports.
- **Remediation:** Configure bucket default encryption with organizational KMS CMEK; author bucket policy denying object writes
  lacking KMS CMEK headers; backfill encryption on existing unencrypted objects.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-STORAGE-003 Fine-Grained Object-Level Access Control and Bucket Policies

- **Requirement:** Organizations MUST secure storage bucket access using declarative resource-based policies enforcing least privilege.
  Bucket policies MUST: (1) deny all requests transmitted over insecure plaintext HTTP via explicit `Deny` where
  `aws:SecureTransport` is `false` (this HTTPS-mandating condition distinguishes HTTP from HTTPS only; where a minimum TLS
  version is required, enforce it separately, for example with the `aws:TlsVersion` condition key at TLSv1.2 or higher);
  (2) disable legacy Access Control Lists (ACLs) by enforcing AWS S3 Object Ownership
  `BucketOwnerEnforced` or GCP Uniform Bucket-Level Access; (3) restrict access strictly to authorized VPC Endpoints via condition keys
  (e.g., `aws:sourceVpce`); and (4) prohibit broad principal wildcards (`"Principal": "*"`) unless accompanied by strict condition blocks.
- **Security Objective:** Restrict storage access strictly to authenticated, TLS-encrypted connections originating from approved private
  virtual network endpoints, eliminating legacy ACL bypass risks.
- **Risk:** Missing transport encryption allows network eavesdropping on sensitive objects in transit, while legacy object ACLs allow
  cross-account object writers to retain ownership and bypass central bucket security controls.
- **Applicability:** All cloud storage buckets and access point configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect bucket policy: `aws s3api get-bucket-policy --bucket <bucket-name>`.
  2. Verify explicit `Deny` statement for `"Condition": {"Bool": {"aws:SecureTransport": "false"}}`; where a minimum TLS
     version is mandated, also verify an `aws:TlsVersion` condition (for example `TlsVersion` >= `TLSv1.2`), since
     `aws:SecureTransport` alone does not constrain the TLS version.
  3. Verify S3 Object Ownership: `aws s3api get-bucket-ownership-controls --bucket <bucket-name>` confirms `BucketOwnerEnforced`.
  4. In Azure, verify minimum TLS version: `az storage account show --name <account>` confirms `minimumTlsVersion` is `TLS1_2`.
  5. In GCP, verify Uniform Bucket-Level Access:
     `gcloud storage buckets describe gs://<bucket-name>` confirms `uniformBucketLevelAccess: true`.
- **Expected Result:** Bucket policies mandate TLS, disable legacy ACLs, and restrict access to authorized VPC endpoints.
- **Evidence:** Bucket policy JSON documents, Object Ownership configuration records, and transport encryption audit logs.
- **Remediation:** Apply standardized security bucket policy denying non-HTTPS traffic and enforcing `BucketOwnerEnforced`; restrict
  IP/VPC endpoint access in policy conditions.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-STORAGE-004 Object Versioning, Immutability, and Write Once Read Many (WORM) Retention

- **Requirement:** Storage buckets containing critical enterprise records, audit logs, compliance evidence, or database backups MUST
  enable Object Versioning and Write Once Read Many (WORM) immutable retention (AWS S3 Object Lock, Azure Immutable Blob Storage, GCP
  Bucket Lock). Critical retention buckets MUST: (1) operate in `Compliance` mode (prohibiting premature object deletion or retention
  reduction even by cloud root administrators); (2) enforce default retention periods meeting regulatory mandates; (3) require MFA
  Delete on versioned buckets where Object Lock is not supported; and (4) prohibit bucket deletion while unexpired objects exist.
- **Security Objective:** Protect critical business records and backup archives against ransomware encryption, malicious insider
  deletion, and accidental administrative destruction.
- **Risk:** Without immutable object locking and versioning, ransomware or a compromised administrator credential can permanently
  delete or encrypt all secondary backup copies, resulting in total business devastation.
- **Applicability:** All backup buckets, audit log archives, compliance data stores, and legal evidence repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify S3 bucket versioning: `aws s3api get-bucket-versioning --bucket <bucket-name>` confirms status is `Enabled`.
  2. Inspect Object Lock configuration: `aws s3api get-object-lock-configuration --bucket <bucket-name>`.
  3. Verify that `ObjectLockEnabled` is `Enabled` and `DefaultRetention` operates in `COMPLIANCE` mode with an approved retention period.
  4. In Azure, verify immutability policy:
     `az storage container immutability-policy show --container-name <container> --account-name <account>`.
  5. In GCP, verify bucket retention policy: `gcloud storage buckets describe gs://<bucket-name>` and confirm retention policy is locked.
- **Expected Result:** Versioning is enabled; critical archives enforce compliance-mode WORM immutability.
- **Evidence:** Object Lock configuration JSON, container immutability policy outputs, and test deletion refusal audit logs.
- **Remediation:** Enable S3 Object Lock at bucket creation; configure default compliance retention; migrate critical backup archives
  to immutable storage repositories.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SI-12, MP-6, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-STORAGE-005 Object Access Logging and Data Event Telemetry

- **Requirement:** Organizations MUST enable granular data-plane access logging across all cloud storage buckets containing sensitive,
  confidential, or regulated data. Access logging MUST capture all object-level API operations—including `GetObject`, `PutObject`,
  `DeleteObject`, `CopyObject`, and access denial events. Telemetry (AWS CloudTrail S3 Data Events, Azure Storage Diagnostic Settings,
  GCP Cloud Storage Data Access Audit Logs) MUST be exported continuously to a centralized, tamper-resistant security data lake with
  automated behavioral analytics alerting on mass download or deletion anomalies.
- **Security Objective:** Provide comprehensive forensic visibility into every interaction with enterprise data objects, enabling rapid
  detection of unauthorized data access, mass scraping, or data staging for exfiltration.
- **Risk:** Omitting object-level data event logging creates complete blind spots during security investigations, leaving organizations
  unable to determine which specific customer records or files were exfiltrated during a breach.
- **Applicability:** All cloud storage buckets containing production data, backups, or intellectual property.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect CloudTrail event selectors: `aws cloudtrail get-event-selectors --trail-name <trail-name>`.
  2. Verify that Data Resources include `AWS::S3::Object` with `ReadWriteType: All` covering sensitive bucket ARNs.
  3. In Azure, verify diagnostic settings: `az monitor diagnostic-settings list --resource <storage-account-id>` and confirm
     `StorageRead`, `StorageWrite`, and `StorageDelete` logs are streamed to Log Analytics.
  4. In GCP, inspect IAM audit config: `gcloud projects get-iam-policy <project-id>`
     confirms `DATA_READ` and `DATA_WRITE` are active for GCS.
  5. Verify SIEM detection rules alert on anomalous spike in object download volume or cross-account access.
- **Expected Result:** 100% of sensitive storage buckets have data event logging active and integrated with SIEM threat detection.
- **Evidence:** CloudTrail data event configuration exports, Azure diagnostic setting manifests, and SIEM data ingestion metrics.
- **Remediation:** Configure CloudTrail S3 Data Events across all production accounts via landing zone automation; route storage logs
  to central SIEM storage.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-STORAGE-006 Automated Data Discovery, Classification, and Sensitive Data Scanning

- **Requirement:** Organizations MUST deploy automated data security posture management (DSPM) and data loss prevention (DLP) tools
  (AWS Macie, Microsoft Purview / Defender for Storage, Google Cloud Sensitive Data Protection) to continuously scan cloud storage
  repositories. The discovery engine MUST: (1) inspect object contents for Personally Identifiable Information (PII), Protected Health
  Information (PHI), Payment Card Industry (PCI) data, credentials, and API keys; (2) automatically assign data classification tags
  based on findings; (3) detect unencrypted or improperly shared sensitive objects; and (4) generate high-priority security alerts.
- **Security Objective:** Eliminate shadow data repositories, maintain an accurate real-time inventory of sensitive data assets, and
  prevent unauthorized storage of regulated records in unapproved locations.
- **Risk:** Unmonitored cloud buckets frequently accumulate forgotten dumps of sensitive customer PII, database backups, and plaintext
  credentials created by developers, creating massive hidden exposure risks.
- **Applicability:** All cloud storage buckets and data lake repositories across all accounts.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify AWS Macie status: `aws macie2 get-macie-session` confirms status is `ENABLED`.
  2. Inspect automated sensitive data discovery configuration: `aws macie2 get-automated-discovery-configuration`.
  3. Query active sensitive data findings: `aws macie2 list-findings` and inspect high-severity finding records.
  4. In Azure, verify Microsoft Defender for Storage status: `az security assessment list`.
  5. In GCP, inspect Sensitive Data Protection discovery profiles: `gcloud dlp discovery-configs list --project=<project-id>`.
  6. Confirm that findings detailing exposed credentials or high-volume PII generate immediate incident tickets.
- **Expected Result:** Automated DLP scanning is active across all cloud storage; sensitive data findings are cataloged and remediated.
- **Evidence:** Macie / Purview / Cloud DLP session status JSON, sensitive data inventory reports, and incident remediation tickets.
- **Remediation:** Enable AWS Macie, Defender for Storage, or GCP Sensitive Data Protection organization-wide; remediate exposed data
  findings by isolating, encrypting, or purging misplaced sensitive objects.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, RA-5, SC-28, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-STORAGE-007 Storage Lifecycle Policies and Cryptographic Decommissioning

- **Requirement:** Organizations MUST configure automated lifecycle management rules on all storage buckets to enforce data retention
  schedules and automated decommissioning. Lifecycle configurations MUST: (1) transition aging objects to cold or archival tiers
  (AWS Glacier Flexible / Deep Archive, Azure Archive Storage, GCP Archive Storage) after defined operational periods; (2) permanently
  expire and sanitize non-current object versions and incomplete multipart uploads after approved retention windows; and (3) enforce
  cryptographic erasure of decommissioned data by revoking or disabling the associated Customer Managed KMS key.
- **Security Objective:** Prevent indefinite retention of obsolete sensitive data, minimize storage attack surfaces, and ensure verified
  cryptographic sanitization upon data end-of-life.
- **Risk:** Retaining data indefinitely without lifecycle policies increases legal discovery liabilities, inflates storage costs, and
  magnifies the impact of eventual compromise by exposing years of historical data.
- **Applicability:** All cloud storage buckets, archival tiers, and blob containers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect bucket lifecycle configuration: `aws s3api get-bucket-lifecycle-configuration --bucket <bucket-name>`.
  2. Verify that rules enforce `AbortIncompleteMultipartUpload` (maximum 7 days) and expire non-current versions.
  3. In Azure, verify lifecycle management rules:
     `az storage account management-policy show --account-name <account> --resource-group <rg>`.
  4. In GCP, verify bucket lifecycle rules: `gcloud storage buckets describe gs://<bucket-name>` and inspect `lifecycle` rules.
  5. Verify that for decommissioned datasets, the dedicated KMS key is scheduled for deletion, enforcing cryptographic erasure.
- **Expected Result:** Lifecycle rules are active on all buckets, cleaning incomplete uploads and expiring obsolete object versions.
- **Evidence:** Bucket lifecycle policy configuration exports and KMS key lifecycle decommission records.
- **Remediation:** Apply standardized lifecycle rules across all buckets via IaC landing zone templates; enforce automatic cleanup of
  incomplete uploads and stale non-current versions.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, MP-6, SI-12, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-STORAGE-001 | Public Access Prevention and Account-Level Storage Block Guardrails | Required | NOT-TESTED | | | | |
| CLD-STORAGE-002 | Object Storage Server-Side Encryption with Customer-Managed Keys (CMEK/BYOK) | Required | NOT-TESTED | | | | |
| CLD-STORAGE-003 | Fine-Grained Object-Level Access Control and Bucket Policies | Required | NOT-TESTED | | | | |
| CLD-STORAGE-004 | Object Versioning, Immutability, and Write Once Read Many (WORM) Retention | Required | NOT-TESTED | | | | |
| CLD-STORAGE-005 | Object Access Logging and Data Event Telemetry | Required | NOT-TESTED | | | | |
| CLD-STORAGE-006 | Automated Data Discovery, Classification, and Sensitive Data Scanning | Recommended | NOT-TESTED | | | | |
| CLD-STORAGE-007 | Storage Lifecycle Policies and Cryptographic Decommissioning | Required | NOT-TESTED | | | | |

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
