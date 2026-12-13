# Amazon Web Services Cloud Security Hardening Profile

## Metadata

- **Checklist ID:** CLD-AWS
- **Domain:** 07 · Cloud Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-21
- **Last Reviewed:** 2026-11-21
- **Review Frequency:** Annual
- **Applicable Environments:** Amazon Web Services (AWS) cloud environments
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and operational implementation procedures for Amazon Web
Services (AWS) enterprise cloud environments. AWS delivers hyperscale multi-tenant infrastructure, serverless compute, managed data stores,
and global networking primitives. However, securing AWS environments requires establishing a rigorous multi-account foundation, delegating
identity through centralized federated single sign-on, enforcing preventive guardrails via Service Control Policies (SCPs), and eliminating
public exposure through private networking and zero-bastion architecture.

This profile codifies AWS-specific hardening controls, detailing concrete assessment commands via the AWS Command Line Interface (AWS CLI),
centralized threat detection architectures using Amazon GuardDuty and AWS Security Hub, centralized network egress filtering via AWS
Network Firewall, and zero-standing privilege access via AWS Systems Manager Session Manager.

## 2. Scope

**In scope**

- AWS Organizations, AWS Control Tower, and multi-account landing zone governance.
- Centralized workforce identity federation using AWS IAM Identity Center and IAM permission boundaries.
- Organization-wide preventive guardrails enforced through Service Control Policies (SCPs).
- Enterprise threat detection, security posture management, and event routing via AWS Security Hub and Amazon GuardDuty.
- Secure administrative access to Amazon EC2 compute instances eliminating direct SSH/RDP ingress via AWS Systems Manager Session Manager.
- Cryptographic key management using AWS Key Management Service (AWS KMS) customer managed keys (CMKs) and default EBS volume encryption.
- Perimeter and egress network security using AWS Network Firewall, AWS Transit Gateway, and VPC route table architectures.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Service Classification (Source Verified: 2026-11-21)

| AWS Capability | Target Service | Core Functionality | Security Mandate |
|---|---|---|---|
| Governance | AWS Organizations & Control Tower | Landing zone management & SCPs | Core account isolation and SCP deny rules |
| Identity | AWS IAM Identity Center | Centralized SSO & workforce auth | Eliminate static IAM keys; enforce MFA |
| Threat Detection | GuardDuty & Security Hub | Continuous threat intelligence & CSPM | Centralized delegated security account |
| Administration | SSM Session Manager | Interactive shell administration | Block port 22/3389; log to CloudWatch |
| Cryptography | AWS KMS & Amazon EBS | Envelope encryption & volume protection | Default account EBS encryption with CMKs |
| Network Perimeter | AWS Network Firewall & TGW | Stateful packet inspection & egress | Central inspection VPC routing egress |

*Out of Scope:* Universal cloud security requirements are detailed in `cloud-architecture-security.md` and `cloud-iam.md`.
Operating system host hardening within Amazon EC2 virtual machines is covered in `03 · Server & OS Security`.

Securing AWS estates requires implementing foundational architectural patterns designed for multi-account scalability:

1. **Multi-Account Landing Zone Strategy:** AWS accounts represent the fundamental security isolation boundary. Deploying workloads across
   distinct accounts (separated into Core Platform, Security, Log Archive, Shared Services, and Workload Organizational Units) prevents
   blast radius propagation and limits the impact of credential compromise.
2. **Preventive Guardrails vs. Detective Controls:** Service Control Policies (SCPs) act as impenetrable boundary filters that override
   all local account permissions, including the root user. Detective controls (GuardDuty, AWS Config, Security Hub) identify drift and
   active compromises across accounts.
3. **Zero Inbound Management Ports:** Traditional bastion hosts expose attack surface to port scanning and automated brute-force attacks.
   AWS Systems Manager Session Manager communicates over outbound HTTPS via AWS Systems Manager endpoints, eliminating inbound firewall
   rules entirely.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target AWS Organizations
  management, delegated administrator, and member accounts (`aws sts get-caller-identity`).
- **Permissions:** AWS IAM read-only posture roles (`SecurityAudit` / `ReadOnlyAccess`) across
  target accounts and regions.
- **Preparation:** Confirm target account IDs, delegated administrator accounts, and active
  security standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and
  scoped to designated accounts and regions.

Assessments must be conducted by an authorized security auditor equipped with read-only administrative credentials across the AWS
Organization or the delegated administrator security account:

1. **Authentication Configuration:** Configure the AWS CLI using federated credentials or a designated cross-account audit role:
   `aws sts get-caller-identity`
2. **Delegated Administrator Scope:** Security assessments must evaluate configuration from the designated Security Operations account
   to verify organization-wide coverage for Security Hub, GuardDuty, and Organizations SCPs.

### Verification safety

- All verification commands in this profile are non-destructive read-only queries (`get`, `describe`,
  `list`).
- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as policy enforcement or access-rejection probes) MUST run exclusively
  in staging or non-production accounts.

## 5. Security Checklist

### CLD-AWS-001 AWS Control Tower and Organization Multi-Account Governance

- **Requirement:** AWS environments MUST be governed under an AWS Organization utilizing AWS Control Tower or an automated landing zone
  framework. Workloads MUST be partitioned into dedicated Organizational Units (OUs) reflecting lifecycle stages (such as Core Platform,
  Security Tooling, Log Archive, Infrastructure, Workloads Production, and Workloads Non-Production). Dedicated core accounts MUST be
  established for centralized security auditing and immutable log aggregation. All accounts in the organization MUST have full features
  enabled, and standalone unmanaged AWS accounts MUST be prohibited from connecting to organizational networks.
- **Security Objective:** Establish strict account-level blast radius containment, centralized billing and compliance governance, and
  dedicated security administrative isolation across the cloud estate.
- **Risk:** Operating workloads in unmanaged, standalone, or flat single-account AWS environments exposes the entire infrastructure to
  complete administrative takeover if a single IAM principal or application is compromised.
- **Applicability:** All enterprise AWS deployments and accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the AWS Organization status:
     `aws organizations describe-organization`
  2. Confirm that `FeatureSet` is set to `ALL`.
  3. List organizational units and accounts to verify multi-account separation:
     `aws organizations list-roots`
     `aws organizations list-organizational-units-for-parent --parent-id <root-id>`
     `aws organizations list-accounts`
  4. Verify the existence of dedicated Log Archive and Security/Audit accounts separate from the Organization Management account.
- **Expected Result:** AWS Organizations is active with all features enabled; core security and logging accounts exist; accounts are
  organized into segregated OUs.
- **Evidence:** AWS CLI JSON output from `describe-organization`, `list-roots`, and `list-organizational-units-for-parent`.
- **Remediation:** Deploy AWS Control Tower or enable AWS Organizations with `FeatureSet: ALL`. Provision dedicated Log Archive and
  Security accounts, and migrate standalone accounts into structured Organizational Units.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

### CLD-AWS-002 AWS IAM Identity Center and Permission Boundary Scoping

- **Requirement:** Workforce identities accessing the AWS Management Console and command-line interfaces MUST authenticate through AWS IAM
  Identity Center (formerly AWS SSO) federated with the enterprise Identity Provider (IdP) via SAML 2.0 or OIDC. Phishing-resistant
  multi-factor authentication (MFA) MUST be enforced at the IdP or IAM Identity Center layer. Creation of long-term IAM users and static
  access keys in member accounts MUST be prohibited. All delegated IAM role creation by developers or automated CI/CD pipelines MUST
  enforce an IAM Permission Boundary that restricts privilege escalation to authorized administrative boundaries.
- **Security Objective:** Eliminate long-term static credential sprawl across member accounts and prevent privilege escalation through
  delegated IAM administration.
- **Risk:** Compromise of hardcoded, static IAM user access keys provides permanent, unmonitored persistence and privilege escalation
  within AWS accounts.
- **Applicability:** All IAM identities, workforce roles, and member accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Check for legacy IAM users and active access keys in member accounts:
     `aws iam list-users`
     `aws iam list-access-keys --user-name <username>`
  2. Verify that IAM Identity Center is configured and active:
     `aws sso-admin list-instances`
  3. Inspect permission boundaries on delegated administrator and application roles:
     `aws iam get-role --role-name <role-name>`
  4. Confirm that the `PermissionsBoundary` field is populated with the mandatory organizational boundary policy ARN.
- **Expected Result:** Zero static IAM user access keys exist for human workforce operators; IAM Identity Center manages console/CLI
  access; delegated IAM roles possess mandatory permission boundaries.
- **Evidence:** AWS CLI output showing empty user access key lists and active SSO instances with applied permission boundaries.
- **Remediation:** Migrate human users to AWS IAM Identity Center with mandatory MFA. Delete existing IAM access keys and users. Enforce
  SCP guardrails that mandate permission boundaries during role creation.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-6, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### CLD-AWS-003 AWS Organizations Service Control Policies (SCPs) Guardrails

- **Requirement:** AWS Organizations MUST implement preventive guardrails utilizing Service Control Policies (SCPs) applied at the root
  and organizational unit levels. SCPs MUST explicitly deny: (1) actions by the account root user principal, (2) disabling or modifying
  security tooling (such as AWS CloudTrail, Amazon GuardDuty, AWS Security Hub, and AWS Config), (3) deployment of resources into
  unauthorized AWS regions, (4) unencrypted object storage creation, and (5) deletion of KMS customer managed keys.
- **Security Objective:** Enforce non-bypassable organizational security baselines that prevent administrative tampering, regional resource
  sprawl, and disabling of audit trails across all member accounts.
- **Risk:** Compromised account-level administrator credentials can disable logging, delete cryptographic keys, and launch unmonitored
  resources in unmanaged AWS regions to evade detection.
- **Applicability:** All member accounts and organizational units across the AWS Organization.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. List all active Service Control Policies in the organization:
     `aws organizations list-policies --filter SERVICE_CONTROL_POLICY`
  2. Inspect the policy content of attached SCPs:
     `aws organizations describe-policy --policy-id <policy-id>`
  3. Verify that attached SCPs contain deny statements for root user actions (`aws:PrincipalArn` matching root).
  4. Verify explicit deny rules restricting API actions for `cloudtrail:StopLogging`, `guardduty:DeleteDetector`, and unauthorized regions
     via `aws:RequestedRegion` condition keys.
  5. Confirm SCP attachment to root and all active workload OUs:
     `aws organizations list-targets-for-policy --policy-id <policy-id>`
- **Expected Result:** Mandatory SCPs are attached at root or OU levels containing explicit deny rules for security tool tampering,
  region evasion, and root user usage.
- **Evidence:** JSON policy documents from `describe-policy` and attachment reports from `list-targets-for-policy`.
- **Remediation:** Author and attach comprehensive guardrail SCPs in the AWS Organizations management account, targeting the organization
  root and all member OUs.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

### CLD-AWS-004 Amazon GuardDuty and Security Hub Centralized Threat Detection

- **Requirement:** Amazon GuardDuty and AWS Security Hub MUST be enabled across all active regions and across all member accounts in the
  AWS Organization. Centralized administration MUST be delegated to the designated security operations account. GuardDuty protection plans
  (including S3 Protection, EKS Protection, RDS Protection, Lambda Protection, and Runtime Monitoring) MUST be fully enabled. AWS Security
  Hub MUST be configured with automated compliance standard evaluations (CIS AWS Foundations Benchmark and AWS Foundational Security Best
  Practices), and high-severity findings MUST automatically route to enterprise SIEM and incident response channels.
- **Security Objective:** Provide centralized, continuous security posture assessment, real-time anomaly detection, and automated threat
  alerting across the entire multi-account cloud estate.
- **Risk:** Operating without centralized threat detection leaves malicious API activities, compromised credentials, crypto-mining malware,
  and data exfiltration undetected across decentralized accounts.
- **Applicability:** All AWS accounts and workloads; requires enabling GuardDuty and Security Hub across each active AWS region (or
  multi-region aggregator) with appropriate service plan licensing.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In the delegated security account, verify GuardDuty detector status and protection plans:
     `aws guardduty list-detectors`
     `aws guardduty get-detector --detector-id <detector-id>`
  2. Confirm organization-wide automatic member enablement:
     `aws guardduty describe-organization-configuration --detector-id <detector-id>`
  3. Verify AWS Security Hub enablement and standards subscriptions:
     `aws securityhub describe-hub`
     `aws securityhub get-enabled-standards`
  4. Query for critical unresolved findings across the estate using a JSON filter matching `SeverityLabel`
     (`Value`: `CRITICAL`, `Comparison`: `EQUALS`):
     `aws securityhub get-findings --filters file://critical-findings-filter.json`
- **Expected Result:** GuardDuty and Security Hub are enabled across 100% of member accounts and regions; organization auto-enablement is
  true; threat protection plans are active.
- **Evidence:** AWS CLI output from `get-detector`, `describe-organization-configuration`, and `get-enabled-standards`.
- **Remediation:** Enable GuardDuty and Security Hub organization-wide via the management account, designate the Security account as the
  delegated administrator, and enable auto-enrollment for all current and future accounts.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>; CIS Benchmarks:
  Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5, AU-6, CA-7, IR-4,
  SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CLD-AWS-005 AWS Systems Manager Session Manager for Zero-Bastion Host Management

- **Requirement:** Administrative access to Amazon EC2 virtual machine instances MUST be conducted exclusively using AWS Systems Manager
  (SSM) Session Manager. Direct inbound network administrative access (specifically TCP port 22 for SSH and TCP port 3389 for RDP) MUST
  be prohibited across all Security Groups and Network Access Control Lists (NACLs). Session Manager access MUST be authenticated via IAM
  and IAM Identity Center with MFA. All interactive session data MUST be encrypted in transit using an AWS KMS Customer Managed Key, and
  full session transcripts MUST be streamed immutably to encrypted Amazon CloudWatch Log groups and Amazon S3 audit buckets.
- **Security Objective:** Eliminate the external attack surface of bastion hosts and open administrative ports, enforce centralized IAM
  authorization for host access, and maintain non-repudiable audit logs of administrative actions.
- **Risk:** Publicly accessible SSH/RDP ports are subjected to continuous brute-force attacks and vulnerability exploitation; static SSH
  keys on bastion hosts are prone to compromise and unauthorized sharing.
- **Applicability:** All Amazon EC2 compute instances and administrative access workflows.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Security Groups for open inbound ports 22 or 3389:
     `aws ec2 describe-security-groups --filters Name=ip-permission.from-port,Values=22,3389`
  2. Verify that zero security groups allow inbound 22/3389 from `0.0.0.0/0` or broad corporate CIDRs.
  3. Inspect SSM Session Manager organization preferences:
     `aws ssm get-document --name SSM-SessionManagerRunShell`
  4. Verify that session logging to CloudWatch Logs and S3 is enabled with KMS encryption.
  5. Verify that EC2 instances possess an IAM instance profile with `AmazonSSMManagedInstanceCore` policy attached:
     `aws ec2 describe-instances --query 'Reservations[*].Instances[*].IamInstanceProfile'`, then
     `aws iam get-instance-profile --instance-profile-name <name>` and
     `aws iam list-attached-role-policies --role-name <role>`. (`aws ssm describe-instance-information` reports agent
     registration and platform data; it does not show instance profiles or attached policies.)
- **Expected Result:** Zero inbound SSH/RDP rules exist; Session Manager is the exclusive administrative path; session logging and KMS
  encryption are enforced.
- **Evidence:** Security group inspection JSON outputs showing empty port 22/3389 ingress and SSM document configuration settings.
- **Remediation:** Remove all inbound SSH/RDP ingress rules from security groups. Attach the `AmazonSSMManagedInstanceCore` role to EC2
  instances, configure Session Manager preferences with CloudWatch/S3 logging, and terminate legacy bastion hosts.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-17, AC-18, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### CLD-AWS-006 AWS KMS Customer Managed Keys and Default Account-Level EBS Encryption

- **Requirement:** AWS accounts MUST enforce default account-level Amazon Elastic Block Store (EBS) volume encryption across all active
  AWS regions. All encrypted storage volumes, Amazon S3 buckets, Amazon Relational Database Service (RDS) instances, and Amazon DynamoDB
  tables storing sensitive or production data MUST utilize AWS Key Management Service (AWS KMS) Customer Managed Keys (CMKs) rather than
  default AWS-managed keys. All Customer Managed Keys MUST have annual automatic cryptographic key rotation enabled. Key policies MUST
  enforce strict separation of duties, ensuring key administrators cannot decrypt data and decrypting roles cannot modify key permissions.
- **Security Objective:** Protect data at rest against unauthorized physical storage access and cross-account access, ensure cryptographic
  erasure capability, and enforce segregation of duties in key administration.
- **Risk:** Unencrypted EBS volumes or reliance on AWS-managed keys limits cryptographic isolation, lacks granular key audit logging in
  CloudTrail, and prevents cryptographic access revocation during multi-tenant data disposal.
- **Applicability:** All AWS storage services, EBS volumes, and KMS key rings across all accounts and regions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Check if default EBS encryption is enabled in each active region:
     `aws ec2 get-ebs-encryption-by-default`
  2. Inspect the default KMS key configured for EBS encryption:
     `aws ec2 get-ebs-default-kms-key-id`
  3. List Customer Managed Keys and verify annual key rotation:
     `aws kms list-keys`
     `aws kms get-key-rotation-status --key-id <key-id>`
  4. Inspect KMS key policies to confirm separation of administrative (`kms:PutKeyPolicy`) and usage (`kms:Decrypt`) principals:
     `aws kms get-key-policy --key-id <key-id> --policy-name default`
- **Expected Result:** `get-ebs-encryption-by-default` returns true; Customer Managed Keys are configured for encryption; key rotation is
  enabled (`KeyRotationEnabled: true`).
- **Evidence:** AWS CLI output showing EBS encryption default status and KMS key rotation status.
- **Remediation:** Execute `aws ec2 enable-ebs-encryption-by-default` in every active AWS region. Provision Customer Managed Keys with
  annual rotation enabled (`aws kms enable-key-rotation --key-id <key-id>`) and configure them as default keys.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>; CIS Benchmarks:
  Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5, SC-12, SC-13,
  SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CLD-AWS-007 AWS Network Firewall and Centralized Transit Gateway Inspection

- **Requirement:** Multi-VPC AWS network environments MUST implement a centralized egress and east-west traffic inspection architecture
  utilizing AWS Transit Gateway and a dedicated Central Inspection VPC running AWS Network Firewall (or approved third-party Next-Generation
  Firewall appliances). Direct Internet Gateway (IGW) attachments in workload VPCs MUST be prohibited. All outbound internet traffic from
  private subnets MUST route via Transit Gateway through the Inspection VPC for stateful deep packet inspection, domain name allowlisting,
  and intrusion prevention (IPS) rule evaluation prior to reaching NAT Gateways.
- **Security Objective:** Provide centralized, comprehensive egress perimeter filtering, prevent malware command-and-control (C2) callback
  channels, and prevent unauthorized data exfiltration across VPC workloads.
- **Risk:** Decentralized Internet Gateways in individual workload VPCs permit unmonitored outbound traffic, exposing instances to
  data exfiltration, reverse shells, and malicious C2 communications.
- **Applicability:** All AWS Virtual Private Clouds (VPCs), subnets, and routing topologies; requires multi-AZ AWS Network Firewall
  endpoints and Transit Gateway attachments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. List Internet Gateways attached to workload VPCs:
     `aws ec2 describe-internet-gateways`
  2. Verify that workload VPCs do not have direct Internet Gateway attachments (only the central edge/inspection VPC has an IGW).
  3. Inspect Transit Gateway route tables to verify traffic redirection to the Inspection VPC:
     `aws ec2 describe-transit-gateway-route-tables`
     `aws ec2 search-transit-gateway-routes --transit-gateway-route-table-id <rtb-id> --filters Name=state,Values=active`
  4. Inspect AWS Network Firewall firewall policies and rule groups:
     `aws network-firewall list-firewalls`
     `aws network-firewall describe-firewall --firewall-name <firewall-name>`
     `aws network-firewall describe-rule-group --rule-group-arn <rule-group-arn> --type STATEFUL`
  5. Verify that stateful rule groups enforce domain name filtering and Suricata-compatible IPS rules.
- **Expected Result:** Workload VPCs have zero direct IGWs; all egress default routes point to Transit Gateway; AWS Network Firewall
  inspects all outbound traffic.
- **Evidence:** Route table configurations, Transit Gateway route entries, and AWS Network Firewall policy definitions.
- **Remediation:** Remove direct IGWs from workload VPCs. Deploy an Inspection VPC with AWS Network Firewall, connect workload VPCs via
  Transit Gateway, and configure default routes (`0.0.0.0/0`) directing traffic through the inspection firewall endpoints.
- **References:** AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-4, CA-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-AWS-001 | AWS Control Tower and Organization Multi-Account Governance | Required | NOT-TESTED | | | | |
| CLD-AWS-002 | AWS IAM Identity Center and Permission Boundary Scoping | Required | NOT-TESTED | | | | |
| CLD-AWS-003 | AWS Organizations Service Control Policies (SCPs) Guardrails | Required | NOT-TESTED | | | | |
| CLD-AWS-004 | Amazon GuardDuty and Security Hub Centralized Threat Detection | Required | NOT-TESTED | | | | |
| CLD-AWS-005 | AWS Systems Manager Session Manager for Zero-Bastion Host Management | Required | NOT-TESTED | | | | |
| CLD-AWS-006 | AWS KMS Customer Managed Keys and Default Account-Level EBS Encryption | Required | NOT-TESTED | | | | |
| CLD-AWS-007 | AWS Network Firewall and Centralized Transit Gateway Inspection | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- AWS Security Documentation — <https://docs.aws.amazon.com/security/> — PROPRIETARY
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-207 Zero Trust Architecture — <https://csrc.nist.gov/pubs/sp/800/207/final> —
  US-GOV-PUBLIC-DOMAIN

**Related checklists**

- [cloud-architecture-security.md](cloud-architecture-security.md) (`CLD-ARCH`)
- [cloud-iam.md](cloud-iam.md) (`CLD-IAM`)
- [cloud-network-security.md](cloud-network-security.md) (`CLD-NETWORK`)
- [cloud-encryption.md](cloud-encryption.md) (`CLD-ENCRYPTION`)
- [cloud-logging-monitoring.md](cloud-logging-monitoring.md) (`CLD-LOGGING`)

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
