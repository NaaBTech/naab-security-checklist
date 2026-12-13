# Cloud Compute Security Checklist

## Metadata

- **Checklist ID:** CLD-COMPUTE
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

Cloud compute infrastructure represents the dynamic execution environment hosting enterprise applications, background microservices,
data pipelines, and serverless logic. Whether provisioned as virtual machine instances (AWS EC2, Azure VMs, GCP Compute Engine),
serverless runtimes (AWS Lambda, Azure Functions, GCP Cloud Functions), or batch containers, compute resources frequently hold broad
workload identity permissions and process sensitive data in memory. Weak compute configurations—such as enabling legacy Instance
Metadata Service (IMDSv1), exposing direct SSH/RDP ports, running unpatched operating system packages, or failing to isolate
serverless execution roles—create high-value targets for attackers seeking initial footholds and lateral privilege escalation.
This checklist establishes verifiable technical security requirements and assessment procedures for hardening cloud compute across
AWS, Azure, and Google Cloud Platform. It covers IMDSv2 enforcement, continuous vulnerability scanning, serverless runtime hardening,
Confidential Computing memory encryption, tunnel-free administrative access (SSM/Bastion/IAP), ephemeral instance rotation, and
cryptographic host storage sanitization.

## 2. Scope

**In scope**

- Virtual machine instances across AWS (EC2), Microsoft Azure (Virtual Machines), and Google Cloud Platform (Compute Engine).
- Instance Metadata Service (IMDS) configuration, token-based session enforcement, and network hop limit restriction.
- Continuous operating system package, runtime library, and kernel vulnerability scanning across virtual machine fleets.
- Serverless function architectures (AWS Lambda, Azure Functions, GCP Cloud Functions) and ephemeral execution boundaries.
- Hardware-enforced Confidential Computing (AMD SEV-SNP, Intel SGX/TDX) and virtual TPM (vTPM) measured boot attestation.
- Secure, agent-based administrative session management eliminating internet-exposed bastion hosts and static SSH keys.
- Stateless, ephemeral compute auto-scaling patterns and automated periodic instance cycling.
- Host-level root and ephemeral volume encryption, swap space protection, and cryptographic data sanitization.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Hardening cloud compute requires defense-in-depth across the hypervisor, operating system, and runtime execution boundaries:

1. **IMDSv2 Defense Against SSRF:** The cloud Instance Metadata Service provides temporary IAM credentials to compute instances.
   Enforcing IMDSv2 (session-oriented, requiring `PUT` requests with `X-aws-ec2-metadata-token` and hop limit of 1) neutralizes
   Server-Side Request Forgery (SSRF) vulnerabilities from exfiltrating instance credentials across reverse proxies.
2. **Ephemeral and Immutable Lifecycles:** Compute instances are treated as stateless 'cattle', built from automated golden images and
   cycled on a schedule (e.g., maximum lifetime <= 14 days). In-place patching and manual configuration changes are strictly avoided.
3. **Tunnel-Free Administrative Access:** Interactive administrative protocols (SSH 22, RDP 3389) are eliminated from network perimeters.
   Access is brokered entirely through authenticated, identity-aware systems management channels (AWS Systems Manager Session Manager,
   Azure Bastion, GCP Identity-Aware Proxy) with complete keystroke session logging.
4. **Confidential Computing Memory Encryption:** High-security workloads leverage hardware memory encryption extensions (AMD SEV-SNP,
   Intel TDX) to encrypt data in-use, ensuring that cloud provider hypervisors and co-located tenants cannot inspect memory contents.
5. **Least-Privilege Serverless Isolation:** Serverless functions execute within isolated micro-VM sandboxes, utilize dedicated IAM
   roles per function, operate with read-only root filesystems, and communicate through private VPC attachments.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud compute security MUST:

1. **Verify IMDSv2 Enforcement:** Audit all running virtual machine instances and launch templates to confirm that IMDSv1 is disabled,
   tokens are required, and the HTTP response hop limit is set to 1.
2. **Inspect Vulnerability Scanning Coverage:** Verify that agentless or agent-based compute vulnerability scanners actively monitor
   100% of compute instances and alert on unpatched CVEs.
3. **Audit Serverless Security Postures:** Review function IAM execution roles, environment variable encryption (KMS CMEK), read-only
   root filesystem enforcement, and ephemeral storage limits.
4. **Inspect Administrative Access Architecture:** Verify that zero compute instances possess public IP addresses or open ingress on
   ports 22/3389, and confirm that all administrative sessions route through managed identity brokers.
5. **Evaluate Fleet Age and Replacement:** Query running instance launch timestamps to verify that auto-scaling instances are regularly
   recycled from updated golden images and do not exceed the enterprise age threshold.
6. **Audit Host Storage and Volume Encryption:** Verify that all attached block storage volumes (EBS, Managed Disks, Persistent Disks)
   are encrypted with customer-managed keys and that ephemeral swap space is cryptographically wiped.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-COMPUTE-001 Virtual Machine Instance Metadata Service (IMDSv2) Enforcement

- **Requirement:** Organizations MUST enforce Instance Metadata Service Version 2 (IMDSv2) on 100% of virtual machine instances (AWS
  EC2, Azure VM IMDS, GCP Compute Engine metadata). On AWS EC2 instances, configurations MUST mandate token-oriented requests
  (`HttpTokens: required`), restrict the HTTP response hop limit to 1 (`HttpPutResponseHopLimit: 1`) to block metadata traversal
  across container bridges, and prohibit IMDSv1 — that is, permit the endpoint only with tokens required
  (`HttpTokens: required`); the endpoint itself MUST remain enabled for IMDSv2, so do not "fix" IMDSv1 by disabling
  `HttpEndpoint`. Launch templates, autoscaling groups,
  and organization-level policy guardrails (AWS SCPs) MUST prevent launching instances configured with IMDSv1.
- **Security Objective:** Neutralize Server-Side Request Forgery (SSRF) vulnerabilities in web applications, preventing adversaries from
  exfiltrating temporary IAM role credentials from the instance metadata endpoint.
- **Risk:** Permitting legacy IMDSv1 allows attackers exploiting application SSRF vulnerabilities to issue simple HTTP GET requests to
  `169.254.169.254` and steal short-term cloud administrative credentials, leading to immediate account takeover.
- **Applicability:** All virtual machine instances, launch templates, and container hosts across all cloud environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query instance metadata options across all running EC2 instances:
     `aws ec2 describe-instances --query "Reservations[*].Instances[*].MetadataOptions"`.
  2. Verify that for every instance: `HttpTokens` is `required` and `HttpPutResponseHopLimit` is `1`.
  3. Inspect launch templates: `aws ec2 describe-launch-template-versions` and verify `HttpTokens: required` is set.
  4. In Azure, verify that IMDS endpoints require secret headers and that managed identities use Azure RBAC least privilege.
  5. In GCP, verify that compute instance metadata requires `Metadata-Flavor: Google` custom header on all requests.
  6. Confirm that organization guardrails (SCPs or Azure Policy) deny `ec2:RunInstances` when `HttpTokens` is not `required`.
- **Expected Result:** 100% of running virtual machines and launch templates enforce IMDSv2; IMDSv1 is completely disabled.
- **Evidence:** EC2 instance metadata configuration dumps, launch template manifests, and organization guardrail policy JSON documents.
- **Remediation:** Modify running instances: `aws ec2 modify-instance-metadata-options --instance-id <id> --http-tokens required
  --http-put-response-hop-limit 1`; update all launch templates; attach SCP denying non-compliant instance creation.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-COMPUTE-002 Agentless and Agent-Based Compute Vulnerability Assessment

- **Requirement:** Organizations MUST maintain continuous vulnerability scanning across 100% of cloud virtual machine instances and
  underlying host operating systems. The vulnerability management platform (AWS Inspector, Microsoft Defender for Servers, Google Cloud
  VM Manager / Security Command Center, or approved third-party CWPP) MUST: (1) continuously inventory installed OS packages and runtime
  libraries; (2) detect Common Vulnerabilities and Exposures (CVEs) in near real-time; (3) perform agentless snapshot scanning of stopped
  or ephemeral disks; and (4) report critical and high-severity CVEs to central security telemetry for automated ticketing and remediation.
- **Security Objective:** Provide comprehensive, automated visibility into known software vulnerabilities across all cloud compute
  assets and enforce remediation SLAs before vulnerabilities can be weaponized.
- **Risk:** Unmonitored compute instances running outdated OS packages or vulnerable third-party dependencies expose internal networks
  to automated exploits, remote code execution (RCE), and privilege escalation.
- **Applicability:** All virtual machine instances, base images, and underlying host infrastructure across all cloud accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify AWS Inspector coverage: `aws inspector2 list-coverage` and confirm all active accounts and instances are covered.
  2. Query active Inspector findings: `aws inspector2 list-findings` and inspect critical findings.
  3. In Azure, verify Microsoft Defender for Servers enrollment and vulnerability assessment status:
     `az security assessment list`.
  4. In GCP, verify VM Manager OS Config agent status and vulnerability reports: `gcloud compute os-config vulnerability-reports list`.
  5. Verify that critical CVEs older than the organization remediation SLA (e.g., 7 days) are escalated to engineering teams.
- **Expected Result:** Vulnerability scanning is active on 100% of compute instances; zero unmanaged critical CVEs exceed remediation SLAs.
- **Evidence:** Vulnerability scan coverage reports, active finding summaries, and SLA remediation tracking tickets.
- **Remediation:** Enable organization-wide automated vulnerability scanning via landing zone policies; trigger automated golden image
  rebuilds and instance cycling to patch vulnerable packages.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, RA-5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-COMPUTE-003 Serverless Function Runtime Hardening and Ephemeral Execution Security

- **Requirement:** Cloud serverless functions (AWS Lambda, Azure Functions, Google Cloud Functions) MUST be hardened across execution,
  identity, and networking boundaries. Serverless configurations MUST: (1) assign dedicated, least-privilege IAM execution roles per
  function (prohibiting shared roles across functions); (2) enforce read-only root filesystems; (3) restrict ephemeral scratch space
  (`/tmp`) allocation to required minimums; (4) configure execution timeouts to the lowest operationally feasible duration; (5) attach
  functions to private VPC subnets without public internet ingress; and (6) encrypt function environment variables using Customer
  Managed Keys (CMEK).
- **Security Objective:** Confine serverless function execution to an isolated, temporary, and least-privileged environment, preventing
  compromised function code from persisting, writing malicious binaries, or accessing unauthorized backend resources.
- **Risk:** Over-privileged serverless functions sharing administrative roles or possessing write access to storage can be exploited via
  injection attacks to read arbitrary database tables or pivot across internal cloud networks.
- **Applicability:** All serverless functions, microservices, and event-driven computing tasks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Lambda function configuration: `aws lambda get-function-configuration --function-name <name>`.
  2. Verify that `KmsKeyArn` references a customer-managed KMS key and environment variables are encrypted.
  3. Verify that `VpcConfig` attaches the function to private subnets with dedicated security groups.
  4. Inspect IAM execution role policy; verify absence of wildcard actions (`"Action": "*"`) and absence of shared role assignments.
  5. In Azure, verify Function App settings: `az functionapp config show --name <app> --resource-group <rg>`.
  6. In GCP, verify Cloud Functions ingress and egress settings: `gcloud functions describe <name>`.
- **Expected Result:** Serverless functions operate under dedicated least-privilege IAM roles, use CMEK encryption, and run in VPCs.
- **Evidence:** Serverless function configuration exports, IAM execution role policies, and VPC attachment manifests.
- **Remediation:** Refactor serverless deployment templates to generate unique IAM roles per function; enable KMS CMEK encryption on
  environment variables; associate functions with private VPC subnets.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-COMPUTE-004 Cryptographic Attestation and Confidential Computing VM Isolation

- **Requirement:** Workloads processing highly sensitive data (e.g., cryptographic key material, regulated personal data, financial
  transactions) MUST utilize Confidential Computing virtual machine instances featuring hardware-enforced memory encryption (e.g.,
  AMD SEV-SNP, Intel SGX/TDX) and virtual Trusted Platform Module (vTPM) measured boot attestation. Virtual machines MUST: (1) enable
  UEFI Secure Boot and vTPM attestation; (2) encrypt instance memory in hardware using CPU-managed ephemeral keys inaccessible to the
  host hypervisor; and (3) cryptographically verify host integrity attestations prior to releasing decryption keys from the KMS.
- **Security Objective:** Protect sensitive data in-use against hypervisor-level inspection, cloud provider administrative intrusion,
  and cross-tenant memory snooping.
- **Risk:** Standard virtual machines expose plaintext memory contents to the underlying cloud hypervisor, allowing physical host
  compromise or privileged hypervisor access to read unencrypted database credentials and cryptographic keys.
- **Applicability:** Critical workloads, key management sidecars, and regulated data processing environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify Nitro Enclaves and Confidential Computing instances:
     `aws ec2 describe-instances` and verify `EnclaveOptions.Enabled: true` or confidential instance type attributes.
  2. In Azure, verify Confidential VM settings: `az vm show --resource-group <rg> --name <vm>` and verify `securityProfile.securityType`
     is `ConfidentialVM` and `uefiSettings.secureBootEnabled` is `true`.
  3. In GCP, verify Confidential VM status: `gcloud compute instances describe <instance>`
     and verify `confidentialInstanceConfig.enableConfidentialCompute: true`.
  4. Verify that the workload performs cryptographic attestation verification before receiving secrets from cloud vaults.
- **Expected Result:** High-security workloads enforce Confidential Computing with hardware memory encryption and vTPM attestation.
- **Evidence:** Virtual machine security profile exports and cryptographic attestation handshake logs.
- **Remediation:** Migrate sensitive workloads to Confidential VM instance families; enable vTPM and UEFI Secure Boot in launch profiles;
  integrate KMS key release with attestation tokens.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-13, SC-28, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-COMPUTE-005 Secure Administrative Access and Elimination of Bastion Hosts

- **Requirement:** Organizations MUST eliminate internet-facing administrative entry points (SSH port 22, RDP port 3389) and eliminate
  traditional public bastion jump hosts. Interactive administrative access to compute instances MUST be brokered exclusively through
  managed, identity-aware systems management channels (AWS Systems Manager Session Manager, Azure Bastion / Azure Arc SSH, Google Cloud
  Identity-Aware Proxy TCP forwarding). Administrative access channels MUST: (1) enforce phishing-resistant MFA; (2) authenticate users
  via centralized enterprise IdP identity rather than local SSH keys; (3) operate without requiring public IP addresses on managed
  instances; and (4) log all session commands, keystrokes, and outputs to encrypted, tamper-resistant audit logs.
- **Security Objective:** Eliminate administrative port attack surfaces from the public internet and provide centralized, audited,
  and identity-governed administrative access.
- **Risk:** Publicly accessible SSH and RDP endpoints are subject to continuous credential stuffing, brute force attacks, and zero-day
  vulnerability exploitation, while unmanaged SSH keys bypass organizational identity governance.
- **Applicability:** All virtual machine instances across all cloud accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify that instances run SSM Agent and connect to Session Manager: `aws ssm describe-instance-information`.
  2. Query security groups: `aws ec2 describe-security-groups`; confirm zero inbound rules permit port 22 or 3389 from `0.0.0.0/0`.
  3. Verify that Session Manager session logging is enabled and encrypted: `aws ssm get-document --name "SSM-SessionManagerRunShell"`.
  4. In Azure, verify that instances lack public IP addresses and use Azure Bastion or Azure Arc for management:
     `az vm list-ip-addresses`.
  5. In GCP, verify that administrative connections utilize IAP TCP forwarding: `gcloud compute instances describe <instance>`.
- **Expected Result:** Zero instances have public SSH/RDP ports open; administrative access is brokered via identity-aware proxies.
- **Evidence:** SSM / Azure Bastion / IAP configuration exports, security group rule audit reports, and session audit logs.
- **Remediation:** Remove public IP addresses and security group rules permitting ports 22/3389; install SSM Agent / Azure Arc; enforce
  Session Manager / Bastion access via organizational IAM policies.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-3, AC-17, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-COMPUTE-006 Ephemeral Infrastructure and Automated Auto-Scaling Instance Replacement

- **Requirement:** Compute architectures for stateless workloads MUST be implemented as ephemeral, disposable infrastructure using
  Auto Scaling Groups (AWS ASGs), Azure Virtual Machine Scale Sets (VMSS), or GCP Managed Instance Groups (MIGs). Workload instances
  MUST NOT be modified in-place; all configuration updates, security patches, and application deployments MUST occur via automated
  replacement of the entire instance fleet from freshly built golden images. The maximum operational lifetime of any compute instance
  MUST NOT exceed 14 days, with automated scheduled instance cycling enforcing fleet freshness.
- **Security Objective:** Minimize attacker dwell time, prevent configuration drift, and ensure that security patches are uniformly
  deployed across the entire compute fleet without manual intervention.
- **Risk:** Long-lived static instances accumulate un-versioned configuration drift, unpatched vulnerabilities, and persistent adversary
  backdoors that evade point-in-time security inspections.
- **Applicability:** All stateless web, API, batch, and microservice compute workloads.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query EC2 instances in Auto Scaling Groups and inspect their launch timestamps:
     `aws autoscaling describe-auto-scaling-groups`.
  2. Calculate the age of each running instance; verify that 100% of running instances were launched within the past 14 days.
  3. Verify that ASG launch configurations or launch templates specify the latest approved golden AMI.
  4. In Azure, inspect Virtual Machine Scale Set rolling update policies: `az vmss show --resource-group <rg> --name <vmss>`.
  5. In GCP, inspect Managed Instance Group rolling action policies: `gcloud compute instance-groups managed describe <mig>`.
- **Expected Result:** Stateless workloads utilize autoscaling groups with automated instance refresh; maximum instance age is <= 14 days.
- **Evidence:** Auto-scaling group configuration dumps, instance fleet age audit reports, and rolling deployment execution logs.
- **Remediation:** Configure automated instance refresh policies on Auto Scaling Groups (`aws autoscaling start-instance-refresh`);
  automate instance termination on a recurring 14-day schedule.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-2, CM-3, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-COMPUTE-007 Host-Level Storage Encryption and Ephemeral Swap/Scratch Sanitization

- **Requirement:** All block storage volumes (AWS EBS, Azure Managed Disks, GCP Persistent Disks) attached to compute instances MUST be
  encrypted at rest using Customer Managed Keys (CMEK) managed in cloud KMS. Default account-level encryption MUST be enabled across
  all active regions to ensure that newly created volumes are automatically encrypted. Ephemeral NVMe instance stores, swap partitions,
  and local scratch disks MUST: (1) be encrypted using transient hardware keys generated by the underlying secure cryptoprocessor; and
  (2) be cryptographically erased upon instance stop, termination, or hardware deallocation.
- **Security Objective:** Prevent data leakage from discarded or detached block storage volumes and protect sensitive temporary data
  written to disk swap space against physical or hypervisor exposure.
- **Risk:** Creating unencrypted block storage volumes exposes corporate data to unauthorized disk copying, snapshot theft, and data
  recovery following virtual machine de-provisioning.
- **Applicability:** All virtual machine block devices, root volumes, swap space, and ephemeral scratch storage.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify EBS encryption by default is enabled in all regions: `aws ec2 get-ebs-encryption-by-default`.
  2. Inspect all attached EBS volumes: `aws ec2 describe-volumes`; verify that `Encrypted` is `true` and `KmsKeyId` references a CMEK.
  3. In Azure, verify Managed Disk encryption settings: `az disk list` and confirm encryption type is `EncryptionAtRestWithCustomerKey`.
  4. In GCP, inspect Persistent Disk encryption: `gcloud compute disks list` and confirm disks use KMS customer-managed encryption keys.
  5. Verify that operating system swap space is either disabled or encrypted using an ephemeral key (`cryptsetup` or `swaplock`).
- **Expected Result:** Account-level block storage encryption is enabled; 100% of attached volumes and swap spaces are encrypted.
- **Evidence:** EBS encryption default status JSON, volume configuration manifests, and OS-level swap encryption verification outputs.
- **Remediation:** Enable account-level default volume encryption in all regions (`aws ec2 enable-ebs-encryption-by-default`); snapshot
  and recreate unencrypted legacy volumes with CMEK encryption; disable unencrypted swap space.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-13, SC-28, MP-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-COMPUTE-001 | Virtual Machine Instance Metadata Service (IMDSv2) Enforcement | Required | NOT-TESTED | | | | |
| CLD-COMPUTE-002 | Agentless and Agent-Based Compute Vulnerability Assessment | Required | NOT-TESTED | | | | |
| CLD-COMPUTE-003 | Serverless Function Runtime Hardening and Ephemeral Execution Security | Required | NOT-TESTED | | | | |
| CLD-COMPUTE-004 | Cryptographic Attestation and Confidential Computing VM Isolation | Recommended | NOT-TESTED | | | | |
| CLD-COMPUTE-005 | Secure Administrative Access and Elimination of Bastion Hosts | Required | NOT-TESTED | | | | |
| CLD-COMPUTE-006 | Ephemeral Infrastructure and Automated Auto-Scaling Instance Replacement | Recommended | NOT-TESTED | | | | |
| CLD-COMPUTE-007 | Host-Level Storage Encryption and Ephemeral Swap/Scratch Sanitization | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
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
