# Cloud Architecture Security Checklist

## Metadata

- **Checklist ID:** CLD-ARCH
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

Cloud security architecture defines the structural foundation upon which all enterprise cloud services, data stores, and applications
operate. Deploying workloads into unstructured, flat cloud accounts lacking organizational hierarchy, guardrails, and segmentation
inevitably leads to lateral privilege escalation, uncontrolled network exposure, and catastrophic failure blast radiuses.
This checklist establishes technical security requirements for enterprise cloud architecture. It covers multi-account isolation,
hierarchical policy guardrails, Infrastructure as Code (IaC) landing zones, high-availability zone distribution, centralized transit
network topologies, continuous architecture posture validation, and vetted cloud service catalog governance.

## 2. Scope

**In scope**

- Enterprise cloud architectural blueprints across AWS (Organizations, Control Tower), Azure (Management Groups, Landing Zones),
  and GCP (Resource Manager, Organization Hierarchy).
- Account, subscription, and project boundary segregation across lifecycle stages (production, development, shared services).
- Declarative top-down guardrail enforcement via Service Control Policies (SCPs), Azure Policies, and GCP Organization Policies.
- Landing zone automation using Infrastructure as Code (Terraform, OpenTofu, Bicep, CloudFormation).
- High availability resilience across multiple Availability Zones (AZs) and disaster recovery regional replication.
- Hub-and-spoke transit networking architectures and centralized egress inspection hubs.
- Alignment with authoritative cloud architectural frameworks
  (AWS Well-Architected, Microsoft Cloud Security Benchmark, GCP Architecture Framework).
- Enterprise cloud service whitelisting and service enablement governance.

**Out of scope**

- Host-level operating system configuration is detailed in Domain 03 (`SRV`).
- Container cluster architecture (Kubernetes) is governed in Domain 08 (`CTR`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Architecting secure cloud environments relies on foundational separation-of-concerns paradigms:

1. **Multi-Account Landing Zones:** The account or project boundary represents the only true cryptographic, billing, and administrative
   boundary in public cloud. Combining production and non-production workloads inside the same account or VPC allows single-credential
   compromises to affect critical business systems.
2. **Preventative vs. Detective Guardrails:** Preventative guardrails (e.g., AWS SCPs, Azure Deny Policies, GCP Org Policies) operate at
   the organization root, overriding local cloud administrators and preventing security violations before resources are created.
   Detective guardrails (e.g., AWS Config, Azure Policy Audit) identify and alert on configuration drift.
3. **Hub-and-Spoke Transit Routing:** Centralizing internet egress and on-premises interconnectivity through dedicated network hubs
   allows organizations to enforce uniform Next-Generation Firewall (NGFW) inspection, intrusion prevention, and TLS decryption.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditing cloud architecture security requires evaluating organizational hierarchies and declarative baselines:

1. **Hierarchy Inspection:** Query organization root configurations via CLI to inspect accounts, subscriptions, and folder structures.
2. **Policy Guardrail Audit:** Retrieve and evaluate all applied Service Control Policies, Azure Policy assignments, and GCP Org Policies.
3. **Infrastructure as Code Review:** Review landing zone automation pipelines and repository commit histories for security controls.
4. **Network Topology Verification:** Map transit gateway route tables and peering connections to verify absence of flat peering.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-ARCH-001 Multi-Account and Multi-Subscription Segmentation Architecture

- **Requirement:** Organizations MUST deploy all cloud workloads within a formalized multi-account (AWS Organizations), multi-subscription
  (Azure Management Groups), or multi-project (GCP Resource Manager) landing zone architecture. Production workloads, non-production
  environments (development, testing, staging), and shared infrastructure services (centralized logging, network security hubs, identity
  management) MUST be deployed into dedicated, isolated cloud accounts. Direct cross-account resource sharing between production and
  non-production environments is strictly prohibited.
- **Security Objective:** Restrict security blast radiuses, prevent credential compromise in non-production environments from impacting
  production assets, and enforce distinct administrative boundaries.
- **Risk:** Deploying production and test workloads within a single shared cloud account allows compromised development credentials to
  query, tamper with, or delete production databases and compute instances.
- **Applicability:** All enterprise cloud estates across all cloud providers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query organizational units (OUs) and active accounts:
     `aws organizations list-roots` and `aws organizations list-organizational-units-for-parent --parent-id <root-id>`.
  2. Verify that separate OUs exist for `Production`, `Non-Production`, and `Core-Security`.
  3. In Azure, query management group hierarchies:
     `az account management-group entities list` and verify management group hierarchy structure.
  4. In GCP, inspect organization folder structures:
     `gcloud resource-manager folders list --organization=<org-id>`.
  5. Verify that production projects/accounts contain zero development or staging resources.
- **Expected Result:** A formal multi-account hierarchy exists; production environments are strictly isolated in dedicated accounts.
- **Evidence:** Organization tree hierarchy query outputs and resource inventory listings across accounts.
- **Remediation:** Implement an automated landing zone (e.g., AWS Control Tower, Azure Landing Zones, GCP Enterprise Foundations);
  migrate development and production workloads into segregated member accounts.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ARCH-002 Centralized Service Control Policies and Guardrail Enforcement

- **Requirement:** Cloud platform administrators MUST enforce non-bypassable preventative guardrails at the organization root level using
  Service Control Policies (AWS SCPs), Azure Policy Deny effects, or GCP Organization Policy Constraints. Guardrails MUST prohibit critical
  security antipatterns across all member accounts, including: (1) disabling cloud audit logging; (2) creating unencrypted storage volumes
  or buckets; (3) modifying centralized security tooling and cross-account IAM roles; (4) leaving unrestricted ingress from `0.0.0.0/0` on
  administrative ports; and (5) deploying resources outside approved geographical regions.
- **Security Objective:** Enforce mandatory organizational security invariants that local account administrators cannot disable, alter,
  or override.
- **Risk:** Without organization-level guardrails, rogue or compromised account administrators can disable logging, expose storage
  buckets publicly, or deploy vulnerable services in foreign regions undetected.
- **Applicability:** All cloud organization roots, management groups, and folder hierarchies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect applied SCPs at the organization root and OU levels:
     `aws organizations list-policies-for-target --target-id <root-or-ou-id> --filter SERVICE_CONTROL_POLICY`.
  2. Retrieve policy documents: `aws organizations describe-policy --policy-id <policy-id>`; verify explicit `Deny` rules for
     `cloudtrail:StopLogging`, `cloudtrail:DeleteTrail`, and regional restrictions (`aws:RequestedRegion`).
  3. In Azure, verify policy assignments at management group scope:
     `az policy assignment list --scope /providers/Microsoft.Management/managementGroups/<mg-id>`.
  4. In GCP, inspect active organization policies:
     `gcloud org-policies list --organization=<org-id>`.
  5. Confirm that policies restricting resource location (`gcp.resourceLocations`) and audit log tamper prevention are active.
- **Expected Result:** Organization-level preventative policies are active, blocking audit log deletion and regional non-compliance.
- **Evidence:** Active SCP, Azure Policy, or GCP Organization Policy JSON documents and evaluation test logs.
- **Remediation:** Author and attach mandatory preventative guardrails to organizational units; test policy enforcement in a sandbox
  account before applying to production OUs.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ARCH-003 Secure Landing Zone and Infrastructure as Code Baseline

- **Requirement:** All enterprise cloud accounts, virtual networks, and baseline security services MUST be provisioned exclusively
  through version-controlled Infrastructure as Code (IaC) templates (Terraform, OpenTofu, Bicep, or CloudFormation). Manual creation
  deployment. IaC pipelines MUST integrate automated static security analysis tools (such as Trivy — which supersedes legacy tfsec —
  Checkov, or KICS) to scan configurations for compliance violations prior to deployment. Landing zones MUST enforce standardized
  default security baselines across IAM, network, and logging before application workloads are deployed.
- **Security Objective:** Eliminate configuration drift, guarantee reproducible and audited infrastructure changes, and enforce automated
  security validation prior to cloud resource provisioning.
- **Risk:** Manual console provisioning leads to undocumented configurations, permissive default firewall rules, missing audit logging,
  and unreviewed architectural deviations that bypass security controls.
- **Applicability:** All enterprise cloud environments and provisioning pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud deployment pipelines and source code repositories for IaC landing zone configurations.
  2. Check CI/CD pipeline definitions (GitHub Actions, GitLab CI, Azure Pipelines) for integrated IaC static security scanning steps.
  3. Attempt to trigger a deployment with an intentionally non-compliant IaC template (e.g., S3 bucket with public read access);
     confirm pipeline failure and build rejection.
  4. In the cloud console, attempt to modify a production resource directly; confirm that change management processes or CSPM alerts
     detect out-of-band console modifications.
- **Expected Result:** Infrastructure is managed strictly via version-controlled IaC; automated pipelines block non-compliant code.
- **Evidence:** CI/CD pipeline logs showing static IaC security scans and Git repository commit histories.
- **Remediation:** Codify all manual infrastructure into Terraform or Bicep modules, enforce branch protection and required pull request
  reviews, and restrict console write access via IAM policies.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP
  800-53 Rev. 5, CM-2, CM-3, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CLD-ARCH-004 Multi-Region and Multi-Zone High Availability Architecture

- **Requirement:** Critical and high-availability enterprise cloud workloads MUST be architecturally distributed across a minimum of three
  independent Availability Zones (AZs) within the primary cloud region. Workload components—including load balancers, container pods,
  compute instances, and managed database clusters—MUST enforce multi-AZ redundancy. Critical persistent data stores MUST configure
  cross-region asynchronous backup or active-passive replication to a secondary geographic region with documented Recovery Point Objectives
  (RPO <= 15 minutes) and Recovery Time Objectives (RTO <= 2 hours).
- **Security Objective:** Guarantee operational resilience and business continuity against physical data center outages, power failures,
  natural disasters, and localized regional cloud disruptions.
- **Risk:** Deploying systems in a single availability zone creates an architectural single point of failure; an outage in one physical
  facility can take down all application services and cause catastrophic data loss.
- **Applicability:** All mission-critical, revenue-generating, and tier-1 enterprise cloud workloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect compute instance distribution across AZs:
     `aws ec2 describe-instances` and verify `Placement.AvailabilityZone` across running instances.
  2. Verify that instances in an Auto Scaling Group span at least three distinct Availability Zones.
  3. Query database multi-AZ status:
     `aws rds describe-db-instances` and confirm `MultiAZ` is `true`.
  4. In Azure, verify that virtual machine scale sets utilize Availability Zones:
     `az vmss show --resource-group <rg> --name <vmss> --query "zones"`.
  5. In GCP, verify regional load balancers and regional managed instance groups (`gcloud compute instance-groups managed describe <mig>`).
- **Expected Result:** Workloads are distributed across multiple AZs; managed databases and storage enforce automated multi-AZ replication.
- **Evidence:** Compute and database configuration query outputs demonstrating multi-AZ and regional distribution.
- **Remediation:** Update Auto Scaling Groups and VM scale sets to balance across multiple AZs;
  enable Multi-AZ replication on database instances.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CP-6, CP-9, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ARCH-005 Centralized Transit Networking and Hub-and-Spoke Topology

- **Requirement:** Multi-VPC and multi-vnet enterprise cloud architectures MUST enforce a Hub-and-Spoke or Transit Gateway topology
  (e.g., AWS Transit Gateway, Azure Virtual WAN, GCP Network Connectivity Center). Flat, unmonitored VPC peering meshes between unrelated
  application spokes MUST be prohibited. All inter-VPC traffic, on-premises hybrid connections (Direct Connect, ExpressRoute,
  Cloud Interconnect), and outbound internet egress MUST be routed through centralized network inspection hubs equipped with
  Next-Generation Firewalls (NGFW) and Intrusion Prevention Systems (IPS).
- **Security Objective:** Eliminate uninspected lateral network movement between cloud workloads, enforce centralized security filtering,
  and maintain complete visibility over outbound cloud egress traffic.
- **Risk:** Flat VPC peering meshes allow an attacker compromising a single non-critical workload to traverse internal network boundaries
  unhindered, bypassing egress filtering and exfiltrating data directly to the internet.
- **Applicability:** All enterprise cloud networks comprising two or more virtual networks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Transit Gateway attachments and route tables:
     `aws ec2 describe-transit-gateways` and `aws ec2 describe-transit-gateway-route-tables`.
  2. Inspect VPC route tables: verify that default outbound routes (`0.0.0.0/0`) route to the Transit Gateway or Central Inspection Hub,
     not directly to local Internet Gateways (`igw-*`).
  3. Query active VPC peering connections: `aws ec2 describe-vpc-peering-connections`; confirm zero unapproved cross-spoke peering.
  4. In Azure, inspect Virtual WAN hub connections and firewall routing intent:
     `az network vwan show --resource-group <rg> --name <vwan>`.
  5. In GCP, verify Shared VPC and Cloud Router configurations (`gcloud compute shared-vpc get-host-project`).
- **Expected Result:** Transit traffic routes through centralized inspection hubs; individual spoke VPCs have no direct Internet Gateways.
- **Evidence:** Transit Gateway route tables, network architecture diagrams, and firewall traffic logs.
- **Remediation:** Remove local Internet Gateways from spoke VPCs, attach spoke networks to the central Transit Gateway, and route
  all egress and inter-spoke traffic through the inspection firewall appliance.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ARCH-006 Automated Architecture Posture Assessment and Well-Architected Framework

- **Requirement:** Organizations MUST integrate continuous, automated Cloud Security Posture Management (CSPM) and conduct periodic
  architectural evaluations against authoritative industry frameworks (AWS Well-Architected Security Pillar, Microsoft Cloud Security
  Benchmark, Google Cloud Architecture Framework: Security). The CSPM platform MUST continuously monitor cloud resource configurations,
  identity entitlements, and network exposures across all accounts, flagging high-risk architectural drift (e.g., disabled MFA, public
  storage buckets, overly permissive IAM roles) with automated ticketing and remediation workflows.
- **Security Objective:** Maintain continuous compliance and visibility across dynamic cloud environments, preventing configuration drift
  from degrading architectural security postures.
- **Risk:** Manual architectural reviews become stale as DevOps teams rapidly deploy new resources; undetected configuration drift
  exposes infrastructure to automated external exploitation.
- **Applicability:** All enterprise cloud accounts, subscriptions, and projects.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify active enrollment in CSP native posture tooling (AWS Security Hub, Microsoft Defender for Cloud, GCP Security Command Center).
  2. In AWS, query Security Hub standards and active findings:
     `aws securityhub get-enabled-standards` and `aws securityhub get-findings`.
  3. In Azure, verify Microsoft Cloud Security Benchmark status:
     `az security regulatory-compliance-standards list`.
  4. In GCP, query Security Command Center findings:
     `gcloud scc findings list --organization=<org-id> --filter='state="ACTIVE" AND severity="HIGH"'`.
  5. Confirm that all critical findings have automated alerting or integration with Jira/ServiceNow ticketing.
- **Expected Result:** CSPM tooling actively scans 100% of cloud accounts; critical findings are alerted and assigned within SLA.
- **Evidence:** Security Hub / Defender for Cloud / SCC compliance score dashboards and active ticketing integration records.
- **Remediation:** Enable AWS Security Hub, Azure Defender for Cloud, or GCP Security Command Center across the organization root,
  and configure automated finding routing to security engineering teams.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST CSF 2.0 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5, CA-2, CA-7, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-ARCH-007 Cloud Service Catalog and Whitelisted Services Governance

- **Requirement:** Organizations MUST maintain a formalized, reviewed Cloud Service Whitelist and Service Catalog governing which CSP
  services, APIs, and features are approved for production use. Cloud accounts MUST enforce administrative technical restrictions
  (such as AWS Service Control Policies, Azure Resource Provider restrictions, or GCP Service Usage constraints) to prevent development
  teams from enabling or deploying unvetted, preview, or high-risk cloud services that have not undergone architecture and
  compliance review.
- **Security Objective:** Prevent shadow IT, unauthorized data leakage vectors, and security risks introduced by experimental or unapproved
  cloud provider services and regional preview features.
- **Risk:** Cloud providers release hundreds of new features and preview services annually; unvetted services may lack required enterprise
  controls (e.g., customer-managed keys, audit logging, private endpoints), creating compliance violations and data exposure risks.
- **Applicability:** All enterprise cloud accounts and subscriptions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the approved Cloud Service Catalog in enterprise architecture documentation.
  2. In AWS, verify SCP policies restricting service enablement:
     `aws organizations describe-policy --policy-id <policy-id>` and confirm explicit action deny lists or service whitelists
     (e.g., permitting strictly `ec2:*`, `s3:*`, `rds:*` while denying unapproved AI/ML or blockchain services).
  3. In Azure, query resource provider registrations:
     `az provider list` and confirm registered namespaces match approved services.
  4. In GCP, inspect enabled APIs:
     `gcloud services list --enabled --format="value(config.name)"`.
  5. Confirm that unapproved services cannot be enabled by project-level administrators.
- **Expected Result:** Only formally approved cloud services can be enabled or provisioned; unvetted services are blocked by root policy.
- **Evidence:** Organization policy configuration files and failed service enablement attempt transcripts.
- **Remediation:** Author and apply organization-level policy restrictions permitting only reviewed services from the corporate catalog.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-7, SA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-ARCH-001 | Multi-Account and Multi-Subscription Segmentation Architecture | Required | NOT-TESTED | | | | |
| CLD-ARCH-002 | Centralized Service Control Policies and Guardrail Enforcement | Required | NOT-TESTED | | | | |
| CLD-ARCH-003 | Secure Landing Zone and Infrastructure as Code Baseline | Required | NOT-TESTED | | | | |
| CLD-ARCH-004 | Multi-Region and Multi-Zone High Availability Architecture | Required | NOT-TESTED | | | | |
| CLD-ARCH-005 | Centralized Transit Networking and Hub-and-Spoke Topology | Required | NOT-TESTED | | | | |
| CLD-ARCH-006 | Automated Architecture Posture Assessment and Well-Architected Framework | Required | NOT-TESTED | | | | |
| CLD-ARCH-007 | Cloud Service Catalog and Whitelisted Services Governance | Required | NOT-TESTED | | | | |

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
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
