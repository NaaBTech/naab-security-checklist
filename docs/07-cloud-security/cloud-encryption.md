# Cloud Encryption and Key Management Security Checklist

## Metadata

- **Checklist ID:** CLD-ENCRYPTION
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

Cryptography serves as the ultimate protective barrier ensuring data confidentiality and integrity across public cloud platforms. In
multi-tenant cloud architectures where physical storage media and network backbones are shared, encryption guarantees that data remains
inaccessible to unauthorized cloud provider personnel, hypervisor compromises, and co-located tenants. However, encrypting data using
default provider-managed keys leaves the cryptographic keys under the complete custody of the Cloud Service Provider (CSP), failing to
satisfy regulatory mandates for cryptographic control and preventing customers from revoking access during security incidents.
This checklist establishes verifiable technical security requirements and assessment procedures for cloud encryption and key management
across AWS (KMS, CloudHSM), Azure (Key Vault, Managed HSM), and Google Cloud Platform (Cloud KMS, Cloud HSM). It covers Customer
Managed Keys (CMEK/BYOK) governance, automated key rotation, FIPS 140-2/3 Level 3 HSM hardware backing, envelope encryption patterns,
mandatory TLS 1.3/1.2 transport encryption, cross-account key boundary security, and cryptographically verified data erasure.

## 2. Scope

**In scope**

- Cloud Key Management Services: AWS KMS, Azure Key Vault, Google Cloud Key Management Service (Cloud KMS).
- Hardware Security Modules (HSM): AWS CloudHSM / KMS Custom Key Stores, Azure Dedicated/Managed HSM, GCP Cloud HSM.
- Envelope encryption mechanisms, Data Encryption Key (DEK) generation, and Key Encryption Key (KEK) custody.
- Cryptographic key policies, separation of administrative and cryptographic usage duties, and identity-based access grants.
- Automated annual key rotation, cryptographic version deprecation, and compromised key revocation workflows.
- Mandatory transport-layer encryption (TLS 1.2+ and TLS 1.3) across public endpoints, internal transit, and service integrations.
- Cross-account and cross-tenant key sharing boundaries, external trust restrictions, and condition key guardrails.
- Cryptographic sanitization (crypto-shredding) and secure key destruction procedures.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Enterprise cloud encryption enforces cryptographic custody across data at rest, data in transit, and data in use:

1. **Customer Managed Keys (CMEK / BYOK):** Workloads encrypt all data using customer-created, customer-owned KMS keys where the
   organization retains absolute control over key policies, access grants, rotation schedules, and immediate revocation.
2. **Envelope Encryption Pattern:** To balance performance and security, applications do not send raw data payloads to the KMS.
   Instead, the KMS generates an ephemeral Data Encryption Key (DEK) via `GenerateDataKey`. The application encrypts data locally with
   the DEK, stores the encrypted DEK alongside the ciphertext, and immediately purges the plaintext DEK from memory.
3. **FIPS 140-2/3 Level 3 Hardware Security:** High-value cryptographic keys (root CAs, financial signing keys, regulated data keys)
   are anchored in dedicated, hardware-isolated Cloud HSM modules certified to FIPS 140-2 or 140-3 Level 3 with physical tamper resistance.
4. **Separation of Duties in Key Policies:** Key policies strictly separate Key Administrators (who manage policies and rotation but
   cannot decrypt data) from Key Users (workload service roles that can call `kms:Decrypt` but cannot modify key policies or grants).
5. **Cryptographic Erasure (Crypto-Shredding):** When decommissioning cloud datasets or offboarding tenants, permanently deleting or
   disabling the specific KMS key renders all associated ciphertexts mathematically unrecoverable across all storage tiers and backups.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud encryption MUST:

1. **Audit Key Ownership:** Verify that 100% of production data stores, disks, databases, and buckets use Customer Managed Keys rather
   than default platform keys (`aws/s3`, `Microsoft.Storage`, `Google-managed`).
2. **Inspect Key Rotation Status:** Confirm that automated annual key rotation is enabled across all active KMS customer master keys.
3. **Audit Key Policies for Least Privilege:** Inspect key policy statements to ensure no wildcard principals (`"Principal": "*"`)
   exist without strict conditions, and verify separation of administrative and decryption roles.
4. **Verify Transport Encryption:** Scan load balancers, API gateways, and storage endpoints to confirm that TLS 1.0 and 1.1 are
   completely disabled and that TLS 1.2 or 1.3 is strictly enforced with secure cipher suites.
5. **Inspect Cross-Account Key Grants:** Audit key grants and cross-account statements to verify that keys are only shared with
   explicit, authorized external account IDs and enforce source VPC/network conditions.
6. **Audit HSM Verification Certificates:** For regulated workloads, verify FIPS 140-2/3 Level 3 attestation certificates from cloud
   HSM providers.
7. **Test Cryptographic Revocation:** Perform an authorized key disablement drill in a staging environment to confirm that disabling
   the KMS key immediately halts read access to associated data stores within 60 seconds.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-ENCRYPTION-001 Customer Managed Keys (CMEK/BYOK) Governance and Policy Enforcement

- **Requirement:** Organizations MUST mandate Customer Managed Keys (AWS KMS CMEK, Azure Key Vault Managed Keys, GCP Cloud KMS CMEK)
  for 100% of production cloud services, including virtual machine disks, object storage buckets, managed databases, secrets stores,
  and container registries. Cloud service configurations MUST NOT use default provider-managed keys (e.g., `aws/s3`, `aws/ebs`). Key
  policies MUST strictly enforce separation of duties, isolating Key Administrators (permissions restricted to `kms:Create*`,
  `kms:Put*`, `kms:Update*`) from Key Users (permissions restricted to `kms:Decrypt`, `kms:GenerateDataKey*`), prohibiting any single
  identity from holding both rights.
- **Security Objective:** Guarantee complete customer custody over cryptographic keys, ensuring access cannot be granted by the cloud
  provider without customer authorization and enabling cryptographic revocation during incidents.
- **Risk:** Using provider-managed default keys allows cloud provider personnel or compromised hypervisor infrastructure to decrypt
  data without customer visibility, and prevents customers from revoking access during containment.
- **Applicability:** All cloud data stores, databases, disks, queues, and encryption key management services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query active KMS keys: `aws kms list-keys` and inspect key metadata: `aws kms describe-key --key-id <key-id>`.
  2. Verify that `KeyManager` is `CUSTOMER` (not `AWS`) for all keys protecting production workloads.
  3. Inspect key policy JSON: `aws kms get-key-policy --key-id <key-id> --policy-name default`.
  4. Verify that administrative actions (`kms:ScheduleKeyDeletion`, `kms:PutKeyPolicy`) are separated from usage (`kms:Decrypt`).
  5. In Azure, verify Key Vault key properties: `az keyvault key list --vault-name <vault>`.
  6. In GCP, verify Cloud KMS key rings and crypto-keys: `gcloud kms keys list --keyring=<ring> --location=<loc>`.
- **Expected Result:** All production resources utilize Customer Managed Keys; key policies strictly enforce separation of duties.
- **Evidence:** KMS key inventory exports, key policy JSON documents, and resource encryption property listings.
- **Remediation:** Provision dedicated KMS customer managed keys per workload domain; update resource encryption to reference CMEK
  ARNs; update key policies to separate administrative and cryptographic usage roles.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ENCRYPTION-002 Automated Cryptographic Key Rotation and Lifecycle Governance

- **Requirement:** Organizations MUST enable automated annual key rotation across 100% of Customer Managed Keys in cloud KMS. Automated
  rotation MUST generate a new cryptographic key material version every 365 days while preserving previous key versions to ensure
  transparent decryption of historically encrypted ciphertexts. Manual key rotation workflows (e.g., creating a new key and re-encrypting
  data) MUST be tracked via automated ticketing, with old keys transitioned to `Disabled` or `Compromised` status after a mandatory
  data re-encryption grace period not exceeding 90 days.
- **Security Objective:** Limit the volume of data protected by a single cryptographic key version, mitigating the blast radius of
  potential key material compromise.
- **Risk:** Failing to rotate keys allows a compromised key version to be used indefinitely to decrypt years of historical backups,
  snapshots, and archived records.
- **Applicability:** All KMS Customer Managed Keys, asymmetric keys, and cryptographic secret stores.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query key rotation status for all customer keys: `aws kms get-key-rotation-status --key-id <key-id>`.
  2. Verify that `KeyRotationEnabled` is `true` for 100% of symmetric encryption keys.
  3. In Azure, verify Key Vault key rotation policy:
     `az keyvault key rotation-policy show --vault-name <vault> --name <key>`.
  4. Verify that rotation lifetime actions specify a maximum rotation period of 1 year (`P1Y`).
  5. In GCP, verify Cloud KMS rotation schedule: `gcloud kms keys describe <key> --keyring=<ring> --location=<loc>`.
  6. Confirm that `rotationPeriod` is set to `31536000s` (365 days) and `nextRotationTime` is scheduled.
- **Expected Result:** Automated annual rotation is enabled and active on 100% of customer managed KMS keys.
- **Evidence:** KMS key rotation query outputs, Azure rotation policy manifests, and GCP key schedule configurations.
- **Remediation:** Enable automated key rotation immediately: `aws kms enable-key-rotation --key-id <key-id>`; set 1-year rotation
  policies in Azure Key Vault and GCP Cloud KMS.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ENCRYPTION-003 Hardware Security Module (HSM) FIPS 140-2/3 Level 3 Dedicated Key Storage

- **Requirement:** Cryptographic keys protecting highly sensitive, regulated, or top-tier enterprise data (e.g., payment card PIN blocks,
  identity provider signing keys, root certificate authorities) MUST be generated and stored within dedicated Hardware Security Modules
  (AWS CloudHSM / KMS Custom Key Store, Azure Dedicated HSM / Managed HSM, Google Cloud HSM) certified to FIPS 140-2 or FIPS 140-3
  Level 3. HSM configurations MUST: (1) guarantee that plaintext key material never leaves the physical HSM boundary;
  (2) require M-of-N multi-party quorum authorization for sensitive administrative actions; and (3) maintain tamper-evident audit logs.
- **Security Objective:** Provide physical and cryptographic tamper resistance against sophisticated nation-state actors and
  hypervisor-level key extraction attacks.
- **Risk:** Multi-tenant software-backed key stores are theoretically vulnerable to side-channel attacks or hypervisor compromise,
  violating strict financial (PCI DSS) and government cryptographic assurance mandates.
- **Applicability:** Critical cryptographic signing keys, payment processing workloads, and top-secret data repositories.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect KMS Custom Key Stores: `aws kms describe-custom-key-stores`.
  2. Verify that `CustomKeyStoreType` is `AWS_CLOUDHSM` and connection state is `CONNECTED`.
  3. In Azure, verify Managed HSM status: `az keyvault show --hsm-name <name>` and confirm FIPS 140-2/3 Level 3 certification status.
  4. In GCP, verify Cloud HSM key protection level: `gcloud kms keys describe <key> --keyring=<ring> --location=<loc>`.
  5. Confirm that `protectionLevel` is `HSM`.
  6. Inspect M-of-N quorum policy settings; confirm that key destruction requires approval from at least two authorized security officers.
- **Expected Result:** Sensitive keys reside in dedicated FIPS 140 Level 3 HSMs; administrative actions enforce multi-party quorum.
- **Evidence:** CloudHSM / Managed HSM cluster configuration outputs, FIPS validation certificates, and quorum configuration records.
- **Remediation:** Deploy CloudHSM / Azure Managed HSM clusters; migrate high-security keys to HSM-backed key rings; enforce M-of-N quorum.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, IA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ENCRYPTION-004 Envelope Encryption Architecture and Data Encryption Key (DEK) Management

- **Requirement:** Application architectures and cloud services encrypting high-volume datasets MUST utilize envelope encryption.
  Applications MUST: (1) request a unique plaintext Data Encryption Key (DEK) and ciphertext DEK from cloud KMS via `kms:GenerateDataKey`
  using approved algorithms (minimum AES-256-GCM); (2) encrypt the plaintext data locally using the plaintext DEK; (3) store the
  ciphertext DEK alongside the encrypted data; and (4) immediately zeroize and purge the plaintext DEK from volatile application memory
  using secure memory clearing routines (e.g., `memset_s`, `SecureZeroMemory`, or cryptographic zeroize traits). Plaintext DEKs MUST
  never be written to persistent disk, swap space, or log files.
- **Security Objective:** Enable high-throughput, performant cryptographic operations without transmitting raw data payloads over KMS
  APIs while preventing plaintext key remnants from lingering in application memory.
- **Risk:** Failing to zeroize plaintext DEKs in memory allows memory scraping tools or core dumps to extract decryption keys, while
  reusing a single DEK across millions of records violates cryptographic uniqueness and limits.
- **Applicability:** All application-level encryption services, client-side encryption SDKs, and data ingestion pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application encryption libraries (e.g., AWS Encryption SDK, Google Tink, Azure Key Vault SDK).
  2. Verify that code implements `GenerateDataKey` calls requesting 256-bit AES keys.
  3. Review source code to confirm that plaintext DEK byte arrays are enclosed in try-finally / RAII blocks with explicit memory zeroing.
  4. Inspect application log files and crash dump storage; confirm that zero plaintext DEKs are exposed in debug telemetry.
  5. Audit KMS API call metrics; confirm that `GenerateDataKey` calls align with object upload volumes and `Encrypt` calls are not used
     for large payloads.
- **Expected Result:** Applications enforce envelope encryption using approved SDKs; plaintext DEKs are zeroized immediately after use.
- **Evidence:** Source code cryptographic review reports, KMS API metrics graphs, and SDK configuration manifests.
- **Remediation:** Refactor custom encryption logic to utilize the AWS Encryption SDK or Google Tink; implement guaranteed memory
  zeroization in application cryptographic wrappers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ENCRYPTION-005 Mandatory Transport Encryption and TLS 1.3/1.2 Protocol Hardening

- **Requirement:** All cloud entry points, load balancers, API gateways, Content Delivery Networks (CDNs), and inter-service communications
  MUST enforce Transport Layer Security (TLS) using TLS 1.3 or TLS 1.2 with Forward Secrecy. Legacy, insecure protocols (SSLv2, SSLv3,
  TLS 1.0, TLS 1.1) and weak ciphers (RC4, 3DES, CBC-mode ciphers, non-PFS RSA key exchange) MUST be completely disabled. Cloud endpoints
  MUST enforce secure cipher suites prioritizing ECDHE-RSA-AES128-GCM-SHA256, ECDHE-RSA-AES256-GCM-SHA384, ECDHE-ECDSA-AES128-GCM-SHA256,
  and ChaCha20-Poly1305. HTTP Strict Transport Security (HSTS) with a minimum max-age of 31,536,000 seconds (1 year) and `includeSubDomains`
  MUST be enforced on all public web services.
- **Security Objective:** Protect all cloud data in transit against eavesdropping, session hijacking, and cryptographic downgrade
  attacks across both external and internal communication channels.
- **Risk:** Supporting legacy TLS 1.0/1.1 or weak CBC ciphers leaves data in transit vulnerable to cryptographic downgrade attacks
  (POODLE, BEAST, SWEET32), allowing attackers to decrypt sensitive traffic.
- **Applicability:** All public and internal load balancers, API gateways, CloudFront distributions, and web endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Application Load Balancer SSL policies: `aws elbv2 describe-listeners`.
  2. Verify that `SslPolicy` enforces `ELBSecurityPolicy-TLS13-1-2-2021-06` or stricter (confirming TLS 1.0/1.1 are disabled).
  3. In Azure, verify minimum TLS version on Front Door, App Gateway, and App Services:
     `az network front-door show` confirms `minimumTlsVersion` is `1.2`.
  4. In GCP, verify SSL policy on Cloud Load Balancing: `gcloud compute ssl-policies list` confirms `minTlsVersion` is `TLS_1_2`.
  5. Execute an external SSL/TLS scan (e.g., `testssl.sh` or Qualys SSL Labs) against public endpoints; confirm A+ rating and HSTS presence.
- **Expected Result:** 100% of endpoints enforce TLS 1.2+ with forward secrecy; TLS 1.0/1.1 and weak ciphers are disabled; HSTS is active.
- **Evidence:** ALB / Front Door / GCP SSL policy manifests and testssl.sh automated scan reports.
- **Remediation:** Update SSL policies across all load balancers to modern TLS 1.2/1.3 configurations; enable HSTS headers with
  `max-age=31536000; includeSubDomains; preload` in application web servers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ENCRYPTION-006 Cross-Account Cryptographic Key Sharing and Boundary Governance

- **Requirement:** When Customer Managed Keys (CMEK) are shared across cloud accounts (e.g., central backup account, security analysis
  account, external SaaS vendor), key policies MUST strictly enforce explicit trust boundaries. Key sharing configurations MUST: (1) grant
  usage permissions exclusively to specific external account IDs, prohibiting broad wildcards (`"Principal": {"AWS": "*"}`); (2) enforce
  cryptographic condition keys restricting usage to approved source services (e.g., `kms:ViaService: s3.amazonaws.com`) and source VPCs
  (`aws:sourceVpce`); (3) utilize KMS Grants with explicit retiring principals rather than permanent policy grants where possible; and
  (4) continuously audit cross-account key usage in CloudTrail logs.
- **Security Objective:** Prevent unauthorized external cloud accounts from abusing shared KMS keys to decrypt corporate data or encrypt
  unauthorized datasets.
- **Risk:** Overly permissive cross-account KMS key policies allow rogue external accounts to decrypt sensitive data or leverage the
  victim's key for cryptographic operations, bypassing access controls.
- **Applicability:** All multi-account KMS key policies and cross-account grant configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect all KMS key policies: `aws kms get-key-policy --key-id <key-id> --policy-name default`.
  2. Parse key policy principals; identify any statement referencing external account ARNs.
  3. Verify that all cross-account statements contain condition blocks restricting access by `kms:ViaService` or `aws:sourceVpce`.
  4. Query active KMS grants: `aws kms list-grants --key-id <key-id>`.
  5. Verify that grants have designated retiring principals and do not grant wildcard administrative permissions.
  6. In Azure, verify Key Vault access policies and RBAC assignments for cross-tenant principals.
  7. In GCP, inspect KMS IAM bindings: `gcloud kms keys get-iam-policy <key> --keyring=<ring> --location=<loc>`.
- **Expected Result:** Cross-account key access is restricted to verified external accounts with mandatory condition keys.
- **Evidence:** KMS key policy documents, grant listing exports, and cross-account key access CloudTrail audit queries.
- **Remediation:** Remove wildcard principals from key policies; constrain cross-account statements using `kms:ViaService` and
  `aws:PrincipalOrgID` conditions; revoke obsolete cross-account grants.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-12, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ENCRYPTION-007 Cryptographic Erasure and Key Revocation Procedures

- **Requirement:** Organizations MUST maintain documented and automated procedures for cryptographic erasure (crypto-shredding) and
  emergency key revocation. When a cryptographic key is suspected of compromise, security engineers MUST be able to immediately disable
  the key (`kms:DisableKey`), halting all cryptographic operations organization-wide within 60 seconds. When permanently decommissioning
  a dataset, storage volume, or offboarded tenant, the associated KMS key MUST be scheduled for deletion (with an enforced 7 to 30 day
  waiting period), rendering all corresponding ciphertexts across primary storage, replicas, and backups permanently unrecoverable.
- **Security Objective:** Provide an instantaneous, non-recoverable mechanism for sanitizing large-scale cloud datasets and revoking
  compromised keys during high-severity security incidents.
- **Risk:** Inability to rapidly disable compromised keys allows adversaries to continue decrypting stolen datasets, while failure to
  crypto-shred decommissioned data leaves residual records exposed to forensic recovery.
- **Applicability:** All cloud KMS keys, decommissioned data repositories, and incident response playbooks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the enterprise Cryptographic Key Revocation and Decommissioning Standard Operating Procedure (SOP).
  2. Verify that security incident response playbooks contain automated scripts to disable KMS keys: `aws kms disable-key --key-id <id>`.
  3. Perform an authorized sandbox test: disable a test KMS key associated with a test S3 bucket;
     attempt `s3:GetObject` on an encrypted file.
  4. Confirm that the read operation fails immediately with `KMS.DisabledException` within 60 seconds.
  5. In Azure, verify key disablement: `az keyvault key set-attributes --vault-name <vault> --name <key> --enabled false`.
  6. In GCP, verify crypto-key version destroy:
     `gcloud kms keys versions destroy <version> --key=<key> --keyring=<ring> --location=<loc>`.
- **Expected Result:** Emergency key disablement immediately halts data decryption; key deletion schedules enforce mandatory grace periods.
- **Evidence:** Key revocation SOP documents, sandbox key disablement test logs, and key deletion audit records.
- **Remediation:** Automate emergency key revocation handlers in SOAR playbooks; implement automated key deletion scheduling for
  decommissioned tenant storage buckets.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, MP-6, SC-12, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-ENCRYPTION-001 | Customer Managed Keys (CMEK/BYOK) Governance and Policy Enforcement | Required | NOT-TESTED | | | | |
| CLD-ENCRYPTION-002 | Automated Cryptographic Key Rotation and Lifecycle Governance | Required | NOT-TESTED | | | | |
| CLD-ENCRYPTION-003 | Hardware Security Module (HSM) FIPS 140-2/3 Level 3 Dedicated Key Storage | Recommended | NOT-TESTED | | | | |
| CLD-ENCRYPTION-004 | Envelope Encryption Architecture and Data Encryption Key (DEK) Management | Required | NOT-TESTED | | | | |
| CLD-ENCRYPTION-005 | Mandatory Transport Encryption and TLS 1.3/1.2 Protocol Hardening | Required | NOT-TESTED | | | | |
| CLD-ENCRYPTION-006 | Cross-Account Cryptographic Key Sharing and Boundary Governance | Required | NOT-TESTED | | | | |
| CLD-ENCRYPTION-007 | Cryptographic Erasure and Key Revocation Procedures | Required | NOT-TESTED | | | | |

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
