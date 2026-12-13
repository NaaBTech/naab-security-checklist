# Cloud Backup and Disaster Recovery Security Checklist

## Metadata

- **Checklist ID:** CLD-BACKUP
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

Cloud backup and disaster recovery architectures provide the ultimate operational safety net against catastrophic ransomware attacks,
data corruption, malicious administrative sabotage, and regional cloud infrastructure outages. In cloud environments, backups are
frequently created within the same cloud account and region as the primary workloads. Under this anti-pattern, an attacker who obtains
root or administrative credentials can delete or encrypt all backups simultaneously with the primary infrastructure, causing permanent,
unrecoverable enterprise failure.
This checklist provides verifiable technical security requirements and assessment procedures for architecting and operating resilient
cloud backup and disaster recovery across AWS, Azure, and Google Cloud Platform. It covers centralized backup policy governance,
isolated cross-account and cross-region backup vaults, Write Once Read Many (WORM) immutability, cryptographic key separation, automated
non-disruptive restore validation, multi-party access approval (M-of-N), and Infrastructure as Code (IaC) failover orchestration.

## 2. Scope

**In scope**

- Centralized cloud backup services: AWS Backup, Azure Backup, Google Cloud Backup and DR Service.
- Protected data sources: Virtual machine block storage, relational databases (RDS, SQL Database, Cloud SQL), object storage,
  and cloud filesystems.
- Cross-account air-gapped backup replication and secondary region disaster recovery vaults.
- Immutable backup vaults (AWS Backup Vault Lock, Azure Immutable Vault, GCP Locked Backups) operating in Compliance mode.
- Cryptographic key management for backup archives using distinct, isolated Customer Managed Keys (CMEK).
- Automated backup verification, integrity checking, and scheduled sandbox recovery testing (measuring RTO and RPO).
- Privileged access governance, separation of backup administrative duties, and multi-person authorization workflows.
- Disaster recovery failover automation, pilot light / warm standby topologies, and declarative IaC environment reconstruction.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Enterprise cloud backup resilience requires four defense-in-depth isolation boundaries:

1. **Logical and Account Air-Gapping:** Backups are replicated automatically to an isolated, dedicated Disaster Recovery account.
   Workload account credentials possess zero permissions to access, view, or delete backup vaults in the recovery account.
2. **Geographical Separation:** Backup copies are replicated to a geographically distinct secondary cloud region (at least 250 miles
   distant), protecting against catastrophic regional cloud outages or natural disasters.
3. **Immutable Compliance-Mode Locking (WORM):** Backup vaults enforce Write Once Read Many (WORM) retention locks in Compliance mode.
   During the retention window, recovery points cannot be deleted, altered, or shortened by any identity, including the cloud root account.
4. **Cryptographic Key Segregation:** Cross-account backup copies are re-encrypted at the destination using an independent KMS Customer
   Managed Key whose management policy is controlled solely by dedicated recovery administrators.
5. **Continuous Restore Drills:** Backups that are not validated cannot be relied upon. Automated CI/CD pipelines restore production
   snapshots into isolated sandbox environments periodically, verifying data integrity and verifying recovery time objectives (RTO).

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud backup and disaster recovery MUST:

1. **Verify Backup Plan Coverage:** Audit cloud backup plans to verify that 100% of production compute instances, databases, and
   storage volumes are assigned to automated daily backup schedules.
2. **Inspect Cross-Account Vault Replications:** Verify that backup policies automatically copy recovery points to an isolated
   secondary account and secondary geographic region.
3. **Audit Vault Lock Immutability:** Verify that backup vaults enforce compliance-mode locking and that early deletion requests are
   strictly denied by the cloud platform.
4. **Verify Independent KMS Encryption:** Confirm that cross-account backup copies are encrypted with a dedicated KMS CMEK located in
   the destination recovery account.
5. **Inspect Restore Testing Execution:** Review historical restore testing execution logs to verify that non-disruptive sandbox
   restorations occur at least quarterly and meet target RTO and RPO metrics.
6. **Audit Backup Deletion Permissions:** Confirm that primary workload administrators hold zero permissions for
   `backup:DeleteRecoveryPoint` or `backup:DeleteBackupVault`.
7. **Evaluate Disaster Recovery Runbooks:** Test automated Infrastructure as Code (IaC) failover scripts to verify that secondary
   regions can be provisioned rapidly from cold or warm standby states.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-BACKUP-001 Centralized Cloud Backup Governance and Policy Automation

- **Requirement:** Organizations MUST govern cloud backups through a centralized, policy-driven cloud backup platform (AWS Backup,
  Azure Backup, Google Cloud Backup and DR Service) deployed at the organizational root level. Backup plans MUST: (1) automatically
  discover and assign production resources using mandatory resource tags (e.g., `BackupPlan: Gold`); (2) enforce daily backup snapshot
  frequency with continuous point-in-time recovery (PITR) enabled for transactional databases; (3) enforce defined retention schedules
  aligned with business continuity requirements; and (4) generate automated alerts for any failed backup job within 30 minutes.
- **Security Objective:** Guarantee that all production data stores are automatically identified, protected by consistent organizational
  backup policies, and monitored for backup execution failures.
- **Risk:** Decentralized or manual backup configurations result in orphaned databases or newly deployed storage volumes escaping
  backup coverage, causing unrecoverable data loss during an outage.
- **Applicability:** All cloud compute instances, block storage volumes, databases, and object stores.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query backup plans across the organization: `aws backup list-backup-plans`.
  2. Inspect backup plan rules: `aws backup get-backup-plan --backup-plan-id <plan-id>`; verify schedule, lifecycle, and target vaults.
  3. Query backup resource selections: `aws backup list-backup-selections --backup-plan-id <plan-id>`.
  4. In Azure, verify Backup Vault policies: `az backup policy list --resource-group <rg> --vault-name <vault>`.
  5. In GCP, inspect Backup and DR backup plans: `gcloud backup-dr backup-plans list --location=<loc>`.
  6. Query recent backup jobs; verify that 100% of jobs over the past 7 days show status `COMPLETED` with zero unaddressed failures.
- **Expected Result:** Centralized backup plans cover 100% of tagged production resources; failed jobs trigger immediate alerts.
- **Evidence:** Backup plan configuration exports, resource assignment manifests, and backup job success/failure metrics.
- **Remediation:** Deploy organization-wide backup policies via landing zone IaC templates; configure tag-based automated resource
  enrollment; set up CloudWatch / EventBridge alerts for failed backup jobs.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CP-9, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-BACKUP-002 Cross-Account and Cross-Region Backup Vault Isolation

- **Requirement:** Organizations MUST configure automated cross-account and cross-region replication for all production backup archives.
  Backup policies MUST automatically copy recovery points to a dedicated, logically isolated Disaster Recovery (DR) cloud account
  located in a secondary geographic region (minimum 250 miles distant). The secondary DR account MUST be protected by distinct
  administrative credentials, separate IAM Identity Center groups, and restricted network access. Workload account administrators
  MUST NOT possess read, modify, or delete permissions in the secondary DR account or its backup vaults.
- **Security Objective:** Provide an air-gapped, disaster-resilient copy of enterprise data that survives complete primary account
  compromise or regional cloud provider data center failure.
- **Risk:** Storing backups in the same account and region as production allows attackers who obtain administrative access to delete
  both primary systems and backups simultaneously, causing total enterprise destruction.
- **Applicability:** All production databases, virtual machine disks, and critical object storage repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect backup plan copy actions: `aws backup get-backup-plan --backup-plan-id <plan-id>`.
  2. Verify that copy actions specify a destination vault ARN located in a separate DR account and secondary region.
  3. In Azure, verify cross-region and cross-subscription restore settings in Recovery Services vaults.
  4. In GCP, verify cross-region backup replication in Backup and DR service configurations.
  5. Audit IAM permissions in the primary account; verify zero permissions targeting the secondary DR backup vaults.
  6. Verify that network routing between primary and DR accounts is restricted solely to the cloud provider backup service endpoints.
- **Expected Result:** Backups replicate automatically to an isolated DR account in a secondary region; primary credentials
  cannot delete them.
- **Evidence:** Backup copy rule configurations, destination vault ARNs, and IAM privilege boundary audit reports.
- **Remediation:** Provision a dedicated DR account in landing zone hierarchy; update backup plans to include cross-account and
  cross-region copy rules; isolate DR account access.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CP-6, CP-9, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-BACKUP-003 Immutable Backups and WORM Protection Against Ransomware

- **Requirement:** Cloud backup vaults containing production recovery points MUST enforce immutable Write Once Read Many (WORM) retention
  locks (AWS Backup Vault Lock, Azure Backup Vault Immutability, GCP Locked Backups). Backup vault locks MUST: (1) operate in `Compliance`
  mode (prohibiting premature recovery point deletion, retention period reduction, or vault lock removal even by cloud root credentials);
  (2) define minimum and maximum retention bounds enforcing organizational retention mandates; (3) enforce a mandatory cooling-off
  grace period prior to lock finalization; and (4) log all attempted deletion actions to the centralized SIEM.
- **Security Objective:** Defend backup archives against deliberate destruction or encryption by ransomware actors, rogue administrators,
  or compromised root credentials.
- **Risk:** Without immutable compliance-mode locking, ransomware operators who obtain cloud administrative credentials delete all
  recovery points before deploying encryptors, eliminating any possibility of recovery without paying ransoms.
- **Applicability:** All cloud backup vaults, recovery services vaults, and long-term compliance archives.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Backup Vault Lock configuration: `aws backup describe-backup-vault --backup-vault-name <vault-name>`.
  2. Verify that `Locked` is `true`, `MinRetentionDays` and `MaxRetentionDays` are configured, and lock is in Compliance mode.
  3. In Azure, verify Recovery Services vault immutability state:
     `az backup vault show --name <vault> --resource-group <rg>`.
  4. In GCP, verify Backup and DR vault lock status: `gcloud backup-dr backup-vaults describe <vault> --location=<loc>`.
  5. Attempt an authorized test deletion of an existing recovery point; confirm that the API rejects the deletion with an
     immutable lock error.
- **Expected Result:** Backup vaults enforce compliance-mode immutable locking; recovery points cannot be deleted prior to expiration.
- **Evidence:** Backup vault lock property exports, vault configuration JSON manifests, and test deletion refusal audit logs.
- **Remediation:** Apply AWS Backup Vault Lock in Compliance mode across all backup vaults; configure immutable vault settings in
  Azure and GCP; automate lock deployment via landing zone IaC templates.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CP-9, SI-12, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-BACKUP-004 Cryptographic Protection of Backup Archives Using Customer Managed Keys

- **Requirement:** All cloud backup archives and snapshots MUST be encrypted at rest using Customer Managed Keys (AWS KMS CMEK, Azure
  Key Vault Keys, GCP Cloud KMS CMEK). When backups are copied cross-account to the secondary Disaster Recovery account, the backup
  service MUST automatically re-encrypt the recovery points using an independent KMS key generated and managed within the destination
  DR account. The destination KMS key policy MUST restrict decryption permissions exclusively to authorized restore service roles,
  ensuring that a compromise of primary account KMS keys does not compromise the confidentiality of secondary backup archives.
- **Security Objective:** Maintain independent cryptographic custody over secondary backup archives, preventing cross-environment
  cryptographic compromise and enforcing least-privilege decryption rights.
- **Risk:** Using a shared KMS key across primary and backup accounts allows an attacker who compromises the primary key policy to
  decrypt secondary backup copies or compromise both environments simultaneously.
- **Applicability:** All backup vaults, replicated snapshots, and disaster recovery key stores.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect the KMS key configuration of primary backup vaults:
     `aws backup describe-backup-vault --backup-vault-name <vault-name>`.
  2. Verify that `EncryptionKeyArn` references a customer managed KMS key ARN (not the default `aws/backup` key).
  3. Inspect destination vaults in the secondary DR account; verify that `EncryptionKeyArn` references an independent KMS key
     in that account.
  4. In Azure, verify that Backup Vault uses customer-managed keys for encryption: `az backup vault show`.
  5. In GCP, verify Cloud KMS CMEK configuration on backup repositories: `gcloud backup-dr backup-vaults describe <vault>`.
  6. Confirm that annual automated key rotation is enabled on all backup encryption keys.
- **Expected Result:** Backup vaults use independent Customer Managed Keys in each account; destination archives are re-encrypted on copy.
- **Evidence:** Backup vault encryption properties, KMS key policies in primary and DR accounts, and key rotation status outputs.
- **Remediation:** Create dedicated KMS customer managed keys in primary and DR accounts; update backup vault configurations to reference
  the new CMEK ARNs; configure automatic re-encryption on cross-account copy rules.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-BACKUP-005 Automated Backup Verification and Periodic Non-Disruptive Restore Testing

- **Requirement:** Organizations MUST maintain automated, periodic restore testing pipelines that validate the recoverability and
  integrity of cloud backups without disrupting production operations. Automated testing pipelines (e.g., AWS Backup restore testing,
  automated CI/CD restore workflows) MUST: (1) execute at least monthly for mission-critical databases and quarterly for general
  workloads; (2) restore recovery points into an isolated, ephemeral sandbox VPC; (3) execute automated data integrity checks (e.g.,
  database consistency checks, checksum validation, synthetic application health checks); (4) measure actual Recovery Time Objective
  (RTO) and Recovery Point Objective (RPO) against documented business SLAs; and (5) automatically tear down restored sandbox resources.
- **Security Objective:** Guarantee that backup archives are valid, uncorrupted, and capable of restoring operational services within
  agreed recovery time and recovery point objectives.
- **Risk:** Discovering that backup archives are corrupted, unmountable, or missing critical configuration metadata during a real
  catastrophic incident leads to permanent data loss and extended business downtime.
- **Applicability:** All mission-critical databases, virtual machine images, and application state storage.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect restore testing plans: `aws backup list-restore-testing-plans`.
  2. Verify that restore testing plans target production database and compute resource types on a monthly or quarterly schedule.
  3. Query restore testing selections and review execution history: `aws backup list-restore-jobs`.
  4. In Azure, review automated restore validation runbooks in Azure Automation.
  5. In GCP, review Backup and DR test restore job logs.
  6. Verify that restore testing results record successful integrity checks, measured RTO/RPO metrics, and clean sandbox teardown logs.
- **Expected Result:** Automated restore tests execute on schedule; recovery points validate successfully; measured RTO/RPO meet SLAs.
- **Evidence:** Restore testing plan manifests, restore job execution history logs, and data integrity validation test reports.
- **Remediation:** Deploy AWS Backup Restore Testing plans or automated serverless restore pipelines; configure isolated test VPCs;
  schedule automated monthly database restore and validation tests.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-BACKUP-006 Backup Access Control, Separation of Duties, and Multi-Person Approval

- **Requirement:** Access to cloud backup platforms, vault policies, and recovery points MUST be governed by strict separation of duties
  and multi-person approval controls. Organizations MUST: (1) prohibit primary workload administrators from holding permissions to
  delete backup recovery points (`backup:DeleteRecoveryPoint`), modify vault access policies, or disable vault locks; (2) enforce
  Privileged Access Management (PAM) with Just-in-Time (JIT) elevation for backup administration; (3) require multi-party quorum
  approval (M-of-N authorization) for critical backup operations such as manual vault deletion or retention policy modification; and
  (4) alert the SOC immediately upon any attempt to access or modify backup infrastructure.
- **Security Objective:** Prevent a single compromised administrative identity or malicious insider from sabotaging enterprise backup
  infrastructure.
- **Risk:** Granting standing backup deletion privileges to operational administrators allows compromised credentials or disgruntled
  personnel to destroy all recovery points before committing sabotage.
- **Applicability:** All cloud backup administration roles, vault policies, and IAM permissions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IAM policies attached to workload administrators: `aws iam get-account-authorization-details`.
  2. Verify that workload policies explicitly deny `backup:DeleteRecoveryPoint`, `backup:DeleteBackupVault`, and
     `backup:PutBackupVaultLockConfiguration`.
  3. In Azure, verify that Azure Backup resource guard is enabled: `az backup vault show` and confirm multi-user authorization (MUA).
  4. In GCP, verify IAM roles on Backup and DR vaults; confirm absence of standing administrative deletion privileges.
  5. Verify that any administrative operation against backup vaults requires time-bound JIT elevation via Entra ID PIM or
     AWS IAM Identity Center.
- **Expected Result:** Standing delete permissions are prohibited; Multi-User Authorization (MUA) protects critical vault operations.
- **Evidence:** IAM policy authorization dumps, Azure Resource Guard configuration exports, and PAM approval workflow audit logs.
- **Remediation:** Attach explicit `Deny` rules for backup deletion across all workload IAM policies; enable Azure Backup Resource
  Guard / multi-party authorization; enforce JIT elevation for backup engineers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-BACKUP-007 Disaster Recovery Orchestration and Infrastructure-as-Code Failover Automation

- **Requirement:** Organizations MUST maintain automated, declarative Disaster Recovery (DR) orchestration capable of recreating the
  entire application environment in a secondary cloud region or provider. All cloud infrastructure—including virtual networks, firewalls,
  load balancers, IAM roles, and compute templates—MUST be codified in version-controlled Infrastructure as Code (IaC) (Terraform,
  OpenTofu, CloudFormation, Bicep). DR automation MUST: (1) maintain tested automation scripts to deploy the secondary infrastructure
  from code; (2) attach secondary storage to restored backup recovery points; (3) execute automated health checks; and (4) automate DNS
  and traffic rerouting (e.g., Route 53 Application Recovery Controller, Azure Front Door, Cloudflare) within established RTO SLAs.
- **Security Objective:** Guarantee rapid, repeatable, and automated restoration of complete application systems in a secondary region
  following a total primary region infrastructure collapse.
- **Risk:** Relying on manual infrastructure re-creation during a disaster results in human error, configuration discrepancies, missed
  security controls, and catastrophic downtime extending into weeks.
- **Applicability:** All mission-critical cloud services, multi-tier applications, and disaster recovery environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the enterprise Disaster Recovery Plan (DRP) and codified IaC repositories (e.g., Terraform DR modules).
  2. Verify that IaC configurations for secondary regions are maintained and validated in CI/CD pipelines.
  3. In AWS, inspect Route 53 Application Recovery Controller routing controls:
     `aws route53-recovery-control-config list-routing-controls`.
  4. Verify that routing controls automate DNS failover to the secondary region upon primary health check failure.
  5. In Azure, verify Azure Site Recovery and Traffic Manager failover configurations.
  6. Review annual disaster recovery simulation audit reports; verify successful end-to-end failover execution within documented RTO.
- **Expected Result:** Complete secondary infrastructure is codified in IaC; automated traffic failover executes within RTO SLAs.
- **Evidence:** IaC disaster recovery repositories, Route 53 ARC configuration manifests, and DR exercise execution reports.
- **Remediation:** Codify all primary infrastructure into modular IaC templates; deploy warm standby or pilot light infrastructure in
  secondary region; implement automated DNS traffic failover routing.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CP-2, CP-7, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-BACKUP-001 | Centralized Cloud Backup Governance and Policy Automation | Required | NOT-TESTED | | | | |
| CLD-BACKUP-002 | Cross-Account and Cross-Region Backup Vault Isolation | Required | NOT-TESTED | | | | |
| CLD-BACKUP-003 | Immutable Backups and WORM Protection Against Ransomware | Required | NOT-TESTED | | | | |
| CLD-BACKUP-004 | Cryptographic Protection of Backup Archives Using Customer Managed Keys | Required | NOT-TESTED | | | | |
| CLD-BACKUP-005 | Automated Backup Verification and Periodic Non-Disruptive Restore Testing | Required | NOT-TESTED | | | | |
| CLD-BACKUP-006 | Backup Access Control, Separation of Duties, and Multi-Person Approval | Required | NOT-TESTED | | | | |
| CLD-BACKUP-007 | Disaster Recovery Orchestration and Infrastructure-as-Code Failover Automation | Recommended | NOT-TESTED | | | | |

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
