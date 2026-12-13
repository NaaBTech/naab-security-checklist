# Cloud Configuration Management and Posture Governance Checklist

## Metadata

- **Checklist ID:** CLD-CONFIG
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

Cloud configuration management and posture governance provide the continuous mechanisms required to ensure that cloud resources
remain within an approved, hardened, and compliant operational baseline throughout their entire lifecycle. Unlike traditional static
data centers, cloud infrastructure is dynamically defined via software APIs, making it susceptible to rapid, silent, and widespread
misconfiguration. An unmonitored security group rule change or an unintentionally exposed storage bucket can compromise an entire
enterprise within minutes of deployment.
This checklist provides verifiable technical security requirements and assessment procedures for cloud configuration management,
Infrastructure as Code (IaC) governance, automated drift detection, mandatory resource tagging, event-driven automated remediation,
golden machine image pipelines, cryptographic secrets management, and Cloud Security Posture Management (CSPM).

## 2. Scope

**In scope**

- Continuous configuration recording, resource inventory, and state tracking across AWS, Azure, and Google Cloud environments.
- Declarative Infrastructure as Code (IaC) lifecycle management, automated drift detection, and elimination of manual console changes.
- Mandatory enterprise metadata tagging and labeling governance for attribution, access control (ABAC), and lifecycle enforcement.
- Automated, event-driven self-healing infrastructure and preventative policy guardrails.
- Golden machine image generation (AMIs, Azure Images, GCP Compute Images, container base images) and vulnerability hardening.
- Enterprise secrets management integration, automated credential rotation, and prohibition of plaintext credentials.
- Multi-cloud posture governance, continuous compliance auditing, and centralized Cloud Security Posture Management (CSPM).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Effective cloud configuration governance rests upon six core architectural pillars:

1. **Continuous Resource Recording:** Native cloud configuration services (AWS Config, Azure Resource Graph, GCP Cloud Asset Inventory)
   record every resource creation, modification, and deletion event, establishing a historical timeline for auditing and forensics.
2. **Infrastructure as Code (IaC) Baseline:** All infrastructure is authored in version-controlled, peer-reviewed declarative code.
   Direct modifications in management consoles ('clickOps') are prohibited, and deviations are flagged as configuration drift.
3. **Preventative and Detective Policy Guardrails:** Policies enforce rules before resources are created (preventative guardrails via
   AWS Service Control Policies, Azure Policy Deny effects, GCP Organization Policies) and audit existing assets against baselines.
4. **Event-Driven Automated Remediation:** High-risk security misconfigurations trigger automated serverless handlers (AWS Systems
   Manager / Lambda, Azure Automation, GCP Cloud Functions) to immediately revert or isolate non-compliant resources.
5. **Hardened Machine Image Pipelines:** Automated pipelines (e.g., HashiCorp Packer, AWS EC2 Image Builder) produce immutable, CIS-
   hardened, pre-scanned golden images, eliminating configuration drift at the operating system tier.
6. **Centralized Posture Management (CSPM):** Centralized platforms (AWS Security Hub, Microsoft Defender for Cloud, GCP Security
   Command Center) aggregate configuration telemetry, measure compliance against CIS Benchmarks, and prioritize risk remediation.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud configuration governance MUST:

1. **Inspect Recording Coverage:** Verify that configuration recording is enabled in 100% of active and inactive cloud regions across
   all accounts and subscriptions.
2. **Evaluate IaC Pipeline Integrity:** Inspect CI/CD deployment pipelines, verify peer-review branch protection rules, and execute
   scheduled drift detection jobs.
3. **Verify Tagging Governance:** Audit resource inventories against enterprise tagging schemas using automated queries and policy
   compliance evaluation reports.
4. **Test Automated Self-Healing:** Trigger simulated misconfigurations in isolated sandbox environments to verify that automated
   remediations revert non-compliant states within documented recovery time objectives.
5. **Inspect Golden Image Build Workflows:** Review build logs, vulnerability scanning gates, image signing keys, and instance fleet
   age distributions.
6. **Audit Secrets Management Stores:** Verify that application credentials reside in dedicated secret stores, utilize customer-managed
   encryption keys, and enforce automated rotation policies.
7. **Review CSPM Compliance Dashboards:** Examine posture scores, unresolved high-severity findings, and integration with incident
   response ticket queues.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-CONFIG-001 Continuous Configuration Recording and State Tracking

- **Requirement:** Organizations MUST enable continuous configuration recording, resource relationship tracking, and configuration
  history capture across 100% of cloud accounts, subscriptions, and active/inactive regions. The configuration management service
  (AWS Config, Azure Resource Graph change history, GCP Cloud Asset Inventory real-time feeds) MUST record all supported resource types,
  capture state transitions, and deliver configuration snapshots and change notifications to a centralized, tamper-resistant,
  encrypted security storage bucket.
- **Security Objective:** Maintain a complete, auditable, point-in-time historical inventory of all cloud resource configurations to
  support incident forensics, compliance verification, and change auditing.
- **Risk:** Disabling or omitting configuration recording creates unmonitored blind spots, preventing forensic reconstruction of
  unauthorized changes and leaving misconfigurations undetected until exploited.
- **Applicability:** All cloud accounts, subscriptions, projects, and geographic regions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query configuration recorder status across all regions:
     `aws configservice describe-configuration-recorder-status`.
  2. Verify that `recording` is `true`, `lastStatus` is `SUCCESS`, and all supported resource types are included.
  3. Verify that configuration history is delivered to the central logging S3 bucket with Object Lock enabled.
  4. In Azure, verify change tracking and history retention separately from policy compliance:
     `az policy state summarize` shows _compliance state_, not change history — for history use Azure Resource
     Graph change tracking / Activity Log retention settings, and confirm the retention period meets policy.
  5. In GCP, verify real-time Cloud Asset Inventory feeds and export sinks:
     `gcloud asset feeds list --organization=<org-id>`.
- **Expected Result:** Configuration recording is active in all regions; resource state changes are continuously captured and archived.
- **Evidence:** AWS Config recorder status JSON, Azure Policy compliance state reports, and GCP Cloud Asset feed configurations.
- **Remediation:** Deploy organization-wide landing zone templates (e.g., AWS Control Tower or Terraform modules) to automatically
  enable and lock configuration recording in all accounts and regions.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-2, CM-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-CONFIG-002 Automated Drift Detection and Immutable Infrastructure Governance

- **Requirement:** Organizations MUST provision and manage all production cloud infrastructure exclusively through declarative
  Infrastructure as Code (IaC) frameworks (e.g., Terraform, OpenTofu, AWS CloudFormation, Azure Bicep, Google Cloud
  Infrastructure Manager). Google Cloud Deployment Manager MUST NOT be selected for new provisioning: Google
  discontinued its support on 1 April 2026 (service turndown after 30 June 2027). Direct manual configuration changes
  ('clickOps') in production management consoles or through unauthenticated API calls
  MUST be strictly prohibited by policy. Automated CI/CD pipelines MUST execute periodic scheduled drift detection scans to identify
  discrepancies between deployed cloud state and version-controlled IaC code bases.
- **Security Objective:** Guarantee that production environments remain in an auditable, peer-reviewed, and repeatable baseline state,
  preventing untracked manual configuration drift.
- **Risk:** Manual, un-versioned infrastructure modifications bypass security code scanning, break disaster recovery automation, and
  frequently introduce critical vulnerabilities that cannot be audited.
- **Applicability:** All production, staging, and shared services cloud environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IaC code repositories for version control branch protection and mandatory peer review policies.
  2. Execute a Terraform drift check: `terraform plan -detailed-exitcode -refresh-only` and verify zero unplanned changes.
  3. In AWS CloudFormation, check stack drift status: `aws cloudformation detect-stack-drift --stack-name <stack-name>` and
     `aws cloudformation describe-stack-drift-detection-status --stack-drift-detection-id <drift-id>`.
  4. Inspect CloudTrail / Azure Activity Log / GCP Audit Logs for console-driven create, update, or delete API calls originating
     from human user identities in production accounts.
- **Expected Result:** Zero unapproved drift between deployed infrastructure and code repositories; manual console write actions are
  blocked or generate immediate security alerts.
- **Evidence:** Scheduled drift scan CI/CD pipeline logs, CloudFormation drift reports, and IAM deployment role policy definitions.
- **Remediation:** Reconcile drifted infrastructure into IaC code bases; revoke interactive write permissions for human users; enforce
  deployments through automated CI/CD service principals.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-3, CM-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-CONFIG-003 Cloud Resource Tagging, Ownership Metadata, and Allocation Enforcement

- **Requirement:** Organizations MUST define, document, and programmatically enforce a mandatory resource tagging and labeling taxonomy
  across all deployable cloud assets. Mandatory metadata tags MUST include at minimum: (1) `Environment` (e.g., `Production`, `Staging`,
  `Development`); (2) `Owner` (valid team distribution list or engineering lead email); (3) `DataClassification` (e.g., `Public`,
  `Internal`, `Confidential`, `Restricted`); (4) `CostCenter` / `BillingCode`; and (5) `ApplicationID`. Cloud governance policies (AWS
  Tag Policies, Azure Policy require-tag-and-value definitions, GCP Resource Manager Tag Bindings) MUST prevent creation of untagged
  resources or audit non-compliant assets for remediation.
- **Security Objective:** Provide indispensable contextual metadata for Attribute-Based Access Control (ABAC), incident response triage,
  data governance, and automated lifecycle de-provisioning.
- **Risk:** Untagged or unattributed cloud resources cannot be associated with security owners during incidents, impede data discovery,
  and lead to orphaned, unpatched infrastructure.
- **Applicability:** All taggable and labelable cloud resources across all cloud providers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query untagged resources using the Resource Groups Tagging API:
     `aws resourcegroupstaggingapi get-resources --tag-filters Key=Environment Key=Owner Key=DataClassification`.
  2. Inspect AWS Organizations Tag Policies: `aws organizations list-policies --filter TAG_POLICY`.
  3. In Azure, verify policy assignments requiring resource tags:
     `az policy assignment list` and verify active policy assignments requiring resource tags.
  4. In GCP, query tag keys and bindings: `gcloud resource-manager tags keys list --parent=organizations/<org-id>`.
  5. Calculate tag compliance percentage across all resources; confirm compliance exceeds organizational threshold (minimum 98%).
- **Expected Result:** All deployed resources possess mandatory tags; policy guardrails block creation of untagged resources.
- **Evidence:** Tag policy assignment documents, resource tagging audit reports, and compliance evaluation metrics.
- **Remediation:** Attach preventative tag enforcement policies in organization landing zones; execute automated remediation scripts
  to apply baseline tags to legacy untagged resources.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-8, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-CONFIG-004 Automated Policy Remediations and Self-Healing Infrastructure

- **Requirement:** Cloud security platforms MUST implement event-driven automated remediation handlers for critical, high-risk security
  misconfigurations. Upon detection of critical violations—including storage buckets or objects exposed to the public internet, security
  groups permitting unrestricted ingress (`0.0.0.0/0`) on administrative ports (SSH 22, RDP 3389), unencrypted database volumes, or
  disabled audit logging—automated serverless functions or native remediation rules MUST immediately revert the resource to a compliant
  state and dispatch an alert to the Security Operations Center (SOC).
- **Security Objective:** Minimize the Mean Time to Remediate (MTTR) critical cloud misconfigurations to seconds, eliminating exposure
  windows before adversary automation can discover and exploit vulnerable resources.
- **Risk:** Relying solely on manual triage of misconfiguration alerts results in significant dwell time, enabling automated internet
  scanners to compromise exposed storage or compute instances within minutes.
- **Applicability:** All production and internet-connected cloud environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify automated remediation configurations in AWS Config:
     `aws configservice describe-remediation-configurations`.
  2. In Azure, inspect Azure Policy remediation tasks and DeployIfNotExists / Modify definitions:
     `az policy remediation list`.
  3. In GCP, inspect Security Command Center event notifications and Cloud Functions auto-remediation bindings.
  4. Perform an authorized sandbox test: deploy a test security group permitting ingress from `0.0.0.0/0` on port 22.
  5. Verify that the automated remediation handler revokes the insecure ingress rule within 60 seconds and emits a SOC incident alert.
- **Expected Result:** Critical misconfigurations trigger immediate automated remediation; non-compliant rules are automatically reverted.
- **Evidence:** Automated remediation configuration listings, execution history logs, and simulated test incident tickets.
- **Remediation:** Configure AWS Config Conformance Packs with automated Systems Manager Automation Runbooks, deploy Azure Policy
  remediation tasks, or implement EventBridge/Eventarc automated serverless handlers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, IR-4, SI-4, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-CONFIG-005 Golden Image Pipeline and Secure Baseline Machine Images

- **Requirement:** Organizations MUST build, validate, and maintain all virtual machine images (AWS AMIs, Azure Compute Gallery Images,
  GCP Compute Engine Images) and base container images through an automated, centralized golden image pipeline. Golden images MUST: (1) be
  hardened in accordance with CIS Level 1 or Level 2 Benchmarks; (2) include all latest security patches at build time; (3) contain
  pre-configured enterprise security agents (EDR, vulnerability scanner, log shipper); (4) omit default accounts, credentials, and static
  SSH keys; and (5) be cryptographically signed. Running compute instances MUST be refreshed from updated golden images at least every
  30 days.
- **Security Objective:** Guarantee that all compute workloads launch from a verified, hardened, and vulnerability-free baseline,
  preventing deployment of stale or unvetted public operating system images.
- **Risk:** Launching compute workloads from unhardened or public marketplace images introduces known CVEs, misconfigurations, and
  potential malicious backdoors into the cloud perimeter.
- **Applicability:** All virtual machine instances, autoscaling groups, container images, and host templates.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the automated image build pipeline (e.g., HashiCorp Packer, AWS EC2 Image Builder, Azure Image Builder) configuration.
  2. Verify that image build workflows execute automated CIS benchmark hardening scripts and vulnerability scanning gates.
  3. Query active AMIs/images: `aws ec2 describe-images --owners self`, `az sig image-definition list`,
     `gcloud compute images list --no-standard-images`.
  4. Query running virtual machine instances and inspect their launch timestamps and source image IDs:
     `aws ec2 describe-instances` and verify instance launch timestamps and image IDs. Instance launch time is not
     image age: obtain the source image's creation date from the image record (for example the AMI `CreationDate`
     from `describe-images`, or the gallery image version creation time) and the instance-refresh configuration
     separately — neither launch timestamps nor image age alone evidence patch currency.
  5. Verify that zero running instances were launched from base images older than the enterprise maximum allowed
     threshold (e.g., 30-60 days by image creation date), and that instance refresh/replacement from current golden
     images is configured and operating.
- **Expected Result:** Compute instances run exclusively on approved, hardened, and signed golden images that are regularly rotated.
- **Evidence:** Golden image pipeline configuration files, image build scan attestations, and instance fleet inventory reports.
- **Remediation:** Establish an automated image builder pipeline; publish approved golden images to private organizational registries;
  enforce image restrictions via SCPs or Azure Policy.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-2, CM-6, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-CONFIG-006 Cryptographic Secrets Management and Cloud Secrets Store Integration

- **Requirement:** Organizations MUST prohibit embedding plaintext passwords, API keys, database credentials, or private cryptographic
  keys in source code, configuration files, environment variables, or container images. All application credentials MUST be stored in
  dedicated cloud secrets management services (AWS Secrets Manager, Azure Key Vault Secrets, GCP Secret Manager). Secrets stores MUST:
  (1) enforce envelope encryption using Customer Managed Keys (CMEK); (2) implement automated credential rotation for database and API
  keys; (3) restrict retrieval to authorized workload identities via least-privilege IAM policies; and (4) log every secret access
  request to centralized audit trails.
- **Security Objective:** Eliminate static credential exposure across code repositories and runtime containers while providing audited,
  automated credential rotation.
- **Risk:** Hardcoded credentials committed to source code or environment variables are easily exposed through source leakage, log files,
  or container inspection, leading to immediate lateral movement and infrastructure compromise.
- **Applicability:** All cloud workloads, microservices, container deployments, and serverless applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute automated secret scanning against source code repositories and CI/CD pipelines (e.g., TruffleHog, GitGuardian).
  2. In AWS, inspect secrets configuration and rotation status:
     `aws secretsmanager list-secrets` and verify secret rotation status and KMS key configuration.
  3. In Azure, verify Key Vault secret attributes and rotation policies:
     `az keyvault secret list --vault-name <vault-name>` and verify secret attributes and status.
  4. In GCP, inspect Secret Manager secrets and rotation schedules:
     `gcloud secrets list --format="table(name,rotation.nextRotationTime)"`.
  5. Verify that CloudTrail / Azure Activity Log / GCP Cloud Audit Logs record access to secrets without logging plaintext secret values.
- **Expected Result:** Zero plaintext credentials exist in code or container environments; managed secret stores enforce encryption
  and automated rotation.
- **Evidence:** Secret scanner reports, secrets manager configuration exports, and secret retrieval audit log records.
- **Remediation:** Extract hardcoded credentials and migrate to managed secret stores; configure automated rotation functions; grant
  workload identities fine-grained access using IAM roles.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, IA-5, SC-12, SC-13, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-CONFIG-007 Cloud Security Posture Management (CSPM) and Continuous Compliance Auditing

- **Requirement:** Organizations MUST deploy and maintain a centralized Cloud Security Posture Management (CSPM) platform (e.g., AWS
  Security Hub, Microsoft Defender for Cloud, Google Cloud Security Command Center Premium — noting the legacy SCC Enterprise tier is
  deprecated with scheduled shutdown on May 21, 2027 — or approved third-party multi-cloud CSPM) across 100% of cloud accounts,
  subscriptions, and active regions. The CSPM MUST: (1) continuously evaluate cloud resource configurations
  against established security benchmarks (CIS Cloud Benchmarks, NIST CSF, PCI DSS); (2) aggregate and correlate multi-cloud security
  findings into a unified dashboard; (3) calculate contextual risk scores prioritizing toxic combinations of misconfigurations; and (4)
  integrate with enterprise SIEM and ticketing systems for automated incident triage.
- **Security Objective:** Establish comprehensive, real-time visibility into cloud security posture, compliance drift, and exploitable
  misconfiguration risk across the multi-cloud estate.
- **Risk:** Without centralized CSPM monitoring, security teams lack visibility into newly introduced misconfigurations, shadow cloud
  assets, and compliance violations, resulting in prolonged threat exposure.
- **Applicability:** All cloud accounts, subscriptions, projects, and geographic regions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify Security Hub status and enabled security standards:
     `aws securityhub describe-hub` and `aws securityhub get-enabled-standards`.
  2. Verify that the CIS AWS Foundations Benchmark standard is enabled and reporting across all member accounts.
  3. In Azure, verify Microsoft Defender for Cloud coverage and secure score:
     `az security assessment list` and inspect unhealthy assessment findings.
  4. In GCP, verify Security Command Center Tier and finding sources:
     `gcloud scc sources list --organization=<org-id>`.
  5. Inspect integration pipelines forwarding CSPM findings to enterprise SIEM and ticketing systems (e.g., Jira, ServiceNow).
- **Expected Result:** Centralized CSPM is active across all cloud accounts; compliance scores and high-severity findings are actively
  monitored with automated ticket creation.
- **Evidence:** CSPM status reports, active standards subscription lists, SIEM finding integration logs, and posture score trends.
- **Remediation:** Enable AWS Security Hub, Microsoft Defender for Cloud, or GCP SCC organization-wide; automate onboarding for new
  accounts through landing zone infrastructure.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CA-2, CA-7, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-CONFIG-001 | Continuous Configuration Recording and State Tracking | Required | NOT-TESTED | | | | |
| CLD-CONFIG-002 | Automated Drift Detection and Immutable Infrastructure Governance | Required | NOT-TESTED | | | | |
| CLD-CONFIG-003 | Cloud Resource Tagging, Ownership Metadata, and Allocation Enforcement | Required | NOT-TESTED | | | | |
| CLD-CONFIG-004 | Automated Policy Remediations and Self-Healing Infrastructure | Recommended | NOT-TESTED | | | | |
| CLD-CONFIG-005 | Golden Image Pipeline and Secure Baseline Machine Images | Required | NOT-TESTED | | | | |
| CLD-CONFIG-006 | Cryptographic Secrets Management and Cloud Secrets Store Integration | Required | NOT-TESTED | | | | |
| CLD-CONFIG-007 | Cloud Security Posture Management (CSPM) and Continuous Compliance Auditing | Required | NOT-TESTED | | | | |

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
