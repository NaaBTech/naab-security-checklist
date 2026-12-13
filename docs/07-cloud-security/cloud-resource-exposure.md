# Cloud Resource Exposure and Attack Surface Management Checklist

## Metadata

- **Checklist ID:** CLD-EXPOSURE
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

In dynamic cloud environments, resources can be provisioned and exposed to the public internet within seconds via APIs, automated
Infrastructure as Code (IaC) runs, or developer experimentation. Unintended public exposure—including unattached Elastic IP addresses,
dangling DNS records vulnerable to subdomain takeover, publicly accessible database listeners, unauthenticated object storage buckets,
and publicly shared machine snapshots—represents the primary catalyst for external cloud intrusions and massive data harvesting.
Adversaries continuously scan IPv4/IPv6 address spaces and cloud DNS zones using automated discovery engines, frequently discovering
and compromising exposed assets within minutes of creation.
This checklist provides verifiable technical security requirements and assessment procedures for continuous external attack surface
management (EASM) and exposure prevention across AWS, Azure, and Google Cloud Platform. It covers continuous asset discovery, dangling
DNS and subdomain takeover prevention, strict public IP governance, continuous public bucket detection, administrative port shielding,
machine image sharing restrictions, and automated rapid quarantine SLAs.

## 2. Scope

**In scope**

- External attack surface management (EASM) and continuous asset discovery across AWS, Azure, and GCP.
- Cloud DNS zone governance (Route 53, Azure DNS, Cloud DNS) and dangling CNAME / subdomain takeover remediation.
- Direct public IPv4 and IPv6 address allocation governance on compute instances, load balancers, and network interfaces.
- Unauthenticated cloud storage buckets, blob containers, and public access policy drift.
- Internet-accessible management listeners (SSH 22, RDP 3389, Kubernetes API, Elasticsearch, Redis, MongoDB).
- Public sharing configurations for virtual machine images (AMIs), compute snapshots, and database manual backups.
- Automated exposure detection, event-driven policy enforcement, and Security Operations Center (SOC) triage SLAs.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Cloud attack surface management enforces zero unauthorized public exposure across four operational dimensions:

1. **Continuous External Asset Discovery:** Security operations maintains continuous external discovery scanning cloud CIDRs and DNS
   zones to identify newly created public IPs, exposed ports, and shadow assets before adversaries locate them.
2. **Elimination of Dangling DNS Records:** DNS alias and CNAME records pointing to de-provisioned cloud resources (e.g., deleted S3
   buckets, released Elastic IPs, de-allocated Azure App Services) are purged immediately, preventing hostile subdomain takeover.
3. **No Direct Public Compute IPs:** Compute instances never possess direct public IP addresses. All inbound internet traffic must
   terminate at a hardened Layer 7 Application Load Balancer or Web Application Firewall, with compute residing in private subnets.
4. **Account-Level Snapshot Sharing Blocks:** Organization-level policy guardrails prohibit sharing machine snapshots or private AMIs
   publicly, eliminating inadvertent leaks of proprietary software, hardcoded keys, and embedded database records.
5. **Event-Driven Auto-Quarantine:** The creation of an unauthorized public ingress rule or public bucket triggers automated serverless
   remediation that immediately reverts the change and dispatches a high-priority incident alert to the SOC.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud resource exposure MUST:

1. **Scan for Direct Public Compute IPs:** Query virtual machine fleets to verify that zero production compute instances possess public
   IP addresses (`PublicIpAddress: null`).
2. **Audit Cloud DNS Records for Dangling Targets:** Programmatically inspect all CNAME and alias records in enterprise DNS zones,
   testing target resolution to detect orphaned endpoints.
3. **Audit Snapshot and Image Sharing Permissions:** Inspect all owned AMIs, EBS snapshots, and Azure/GCP disk images to confirm that
   zero images have public sharing flags (`isPublic: true` or `allUsers`).
4. **Scan for Open Management Ports:** Perform automated port scans against all allocated enterprise public IPs to verify that ports
   22, 3389, 445, 1433, 3306, 5432, 6379, and 9200 are completely blocked.
5. **Verify Public Access Block Guardrails:** Verify that account-level S3 Block Public Access and Azure Storage public blob blocks
   are enforced and cannot be overridden by local admins.
6. **Evaluate Exposure Remediation SLAs:** Review incident tickets for simulated exposure events to verify that automated remediation
   and SOC triage occur within documented time objectives (< 15 minutes).

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-EXPOSURE-001 Continuous Internet-Facing Asset Discovery and External Attack Surface Management (EASM)

- **Requirement:** Organizations MUST deploy continuous, automated External Attack Surface Management (EASM) tools (e.g., AWS Security
  Hub, Microsoft Defender EASM, Google Cloud Security Command Center, or approved third-party EASM platform) across 100% of cloud estates.
  The EASM engine MUST: (1) continuously inventory all allocated public IPv4 and IPv6 addresses across all active and inactive cloud
  regions; (2) map active listening ports, protocols, and SSL/TLS certificates; (3) detect shadow IT and unmanaged cloud assets created
  outside approved landing zones; and (4) correlate discovered assets against organizational configuration management databases (CMDB).
- **Security Objective:** Maintain an authoritative, real-time census of all internet-facing cloud assets to eliminate unmanaged shadow
  infrastructure and identify accidental exposures before adversaries.
- **Risk:** Unmonitored cloud accounts and forgotten test environments frequently host exposed assets that bypass security scanning,
  providing attackers with unmonitored entry points into the enterprise network.
- **Applicability:** All public IP addresses, load balancers, DNS zones, and internet-facing cloud endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query all allocated public IP addresses using Network Manager or EC2:
     `aws ec2 describe-addresses`.
  2. In Azure, query public IP addresses across all subscriptions:
     `az network public-ip list`.
  3. In GCP, list all external IP addresses across projects:
     `gcloud compute addresses list --filter="addressType=EXTERNAL"`.
  4. Compare discovered public IP addresses against the approved enterprise CMDB asset inventory.
  5. Verify that 100% of discovered public IPs are mapped to an approved business justification and security owner.
- **Expected Result:** EASM continuously catalogs all public IPs; zero unapproved or shadow public endpoints exist.
- **Evidence:** EASM asset inventory exports, public IP reconciliation reports, and CMDB ownership records.
- **Remediation:** Immediately de-allocate unapproved public IP addresses; bring shadow cloud accounts under central organization
  governance; automate EASM scanning in landing zone pipelines.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-8, RA-5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-EXPOSURE-002 Prevention of Subdomain Takeover and Dangling Cloud DNS Records

- **Requirement:** Organizations MUST implement automated lifecycle synchronization between cloud DNS records (AWS Route 53, Azure DNS,
  Google Cloud DNS) and targeted cloud services. When an alias target or CNAME destination (e.g., S3 website bucket, CloudFront
  distribution, Azure App Service, GitHub Pages, elastic beanstalk environment) is de-provisioned, the associated DNS record MUST be
  automatically deleted simultaneously. CI/CD de-provisioning pipelines and automated DNS hygiene scanners MUST execute daily checks
  to detect dangling DNS records pointing to non-existent cloud endpoints and delete orphaned records immediately.
- **Security Objective:** Eliminate dangling DNS pointers, completely preventing adversaries from claiming abandoned cloud service
  names and hijacking corporate subdomains for phishing or credential theft.
- **Risk:** Dangling CNAME records allow attackers to register the abandoned target resource (e.g., an unclaimed S3 bucket name or Azure
  App Service URL) and host malicious content on legitimate corporate subdomains.
- **Applicability:** All public hosted zones, subdomains, and DNS alias records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export all CNAME and alias records across enterprise hosted zones: `aws route53 list-resource-record-sets --hosted-zone-id <id>`.
  2. Execute an automated dangling DNS scanner (e.g., Can-I-Take-Over-XYZ or dnstwist) resolving all record destinations.
  3. Verify that zero CNAME records return `NXDOMAIN` or point to unclaimed cloud service domains.
  4. In Azure, verify Azure DNS alias record sets bound to active resources: `az network dns record-set list`.
  5. In GCP, verify Cloud DNS managed zones: `gcloud dns record-sets list --zone=<zone>`.
- **Expected Result:** Zero dangling DNS records exist across enterprise hosted zones; orphaned pointers are automatically purged.
- **Evidence:** DNS zone export manifests, automated subdomain takeover scan logs, and DNS deletion audit trails.
- **Remediation:** Purge dangling DNS records immediately; modify infrastructure de-provisioning IaC scripts to delete associated DNS
  records atomically prior to destroying target cloud resources.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, SC-20, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-EXPOSURE-003 Public IP Address Governance and Elastic IP Elimination

- **Requirement:** Organizations MUST prohibit allocating direct public IPv4 or IPv6 addresses to individual virtual machine instances,
  container nodes, or backend database servers. Compute workloads MUST reside exclusively within private subnets possessing zero direct
  internet gateways. All inbound internet traffic MUST terminate at a dedicated public Application Load Balancer (ALB) or Web Application
  Firewall (WAF) tier. Outbound internet traffic MUST route through managed NAT Gateways or centralized Next-Generation Firewalls.
  Organization-level policies (AWS SCPs, Azure Policy Deny effects) MUST block associating public IPs with EC2/VM network interfaces.
- **Security Objective:** Eliminate host-level public attack surfaces and ensure all inbound and outbound internet traffic traverses
  managed, inspected security intermediaries.
- **Risk:** Direct public IPs on compute instances bypass centralized perimeter inspection, allowing misconfigured instance firewalls
  to expose administrative services directly to internet scanners.
- **Applicability:** All virtual machine instances, autoscaling launch templates, and network interfaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, scan for EC2 instances with public IPs:
     `aws ec2 describe-instances --filters Name=network-interface.association.public-ip,Values='*'`.
  2. Verify that the query returns zero running instances in production VPCs.
  3. Inspect launch templates: `aws ec2 describe-launch-template-versions`; confirm `AssociatePublicIpAddress` is explicitly `false`.
  4. In Azure, query VMs with public IP attachments: `az vm list-ip-addresses` and verify zero production VMs possess public IPs.
  5. In GCP, query Compute Engine instances: `gcloud compute instances list --filter="networkInterfaces[0].accessConfigs[0].natIP:*"`
     and confirm no unauthorized external IPs.
  6. Confirm that organization guardrails deny `ec2:AssociateAddress` and `ec2:RunInstances` when public IP allocation is requested.
- **Expected Result:** 100% of production compute instances reside in private subnets with zero direct public IP addresses.
- **Evidence:** Compute instance network property exports, launch template manifests, and organization guardrail policy documents.
- **Remediation:** Remove public IPs from compute instances; migrate workloads to private subnets; deploy Application Load Balancers
  for public ingress and NAT Gateways for outbound egress.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-EXPOSURE-004 Unauthenticated Object Storage and Public Bucket Discovery

- **Requirement:** Organizations MUST maintain continuous automated scanning to detect and quarantine unauthenticated, publicly readable
  or publicly writeable cloud storage buckets (AWS S3, Azure Blob, Google Cloud Storage). Automated posture rules (AWS Config rule
  `s3-bucket-public-read-prohibited`, Azure Policy `Storage accounts should disable public network access`, GCP Security Health Analytics)
  MUST: (1) evaluate bucket ACLs and policies continuously; (2) detect any bucket permitting access to `AllUsers`, `AuthenticatedUsers`,
  or unauthenticated anonymous clients; (3) automatically apply bucket-level public access blocks; and (4) alert the SOC within 60 seconds.
- **Security Objective:** Eliminate the risk of inadvertent public data leakage by immediately and automatically severing public access
  to exposed storage buckets.
- **Risk:** Publicly accessible storage buckets allow adversaries to harvest massive volumes of sensitive customer records, proprietary
  code, or database backups without needing valid cloud credentials.
- **Applicability:** All cloud storage buckets, blob containers, and access point configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query AWS Config rule compliance:
     `aws configservice get-compliance-details-by-config-rule --config-rule-name s3-bucket-public-read-prohibited`.
  2. Verify that 100% of S3 buckets are marked `COMPLIANT`.
  3. In Azure, verify compliance for storage account public access policies: `az policy state summarize`.
  4. In GCP, query Security Command Center findings:
     `gcloud scc findings list --organization=<org-id> --filter='category="PUBLIC_BUCKET_ACL"'`.
  5. Perform an authorized sandbox test: create a test bucket with public read ACL; confirm automated remediation applies Block Public
     Access within 60 seconds.
- **Expected Result:** Zero publicly accessible buckets exist; automated remediation immediately blocks public access upon detection.
- **Evidence:** AWS Config / Azure Policy compliance reports, SCC finding query results, and automated remediation execution transcripts.
- **Remediation:** Enable S3 Block Public Access organization-wide; remove broad public read/write grants from bucket policies; configure
  automated Lambda/EventBridge auto-remediation handlers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-EXPOSURE-005 Management Interface Exposure and Administrative Port Shielding

- **Requirement:** Organizations MUST prohibit exposing management interfaces, database listeners, cluster control planes, and
  caching layers to the public internet (`0.0.0.0/0` or `::/0`). Exposed administrative endpoints strictly prohibited from public
  exposure include: SSH (22), RDP (3389), SMB (445), Kubernetes API servers (6443), Microsoft SQL Server (1433), MySQL (3306),
  PostgreSQL (5432), Oracle (1521), MongoDB (27017), Redis (6379), and Elasticsearch (9200). Kubernetes API endpoints MUST enforce
  private cluster endpoints or strictly restricted authorized IP ranges.
- **Security Objective:** Protect administrative and data storage listening ports from automated internet-wide credential brute-force
  attacks, unauthenticated remote access, and zero-day exploitation.
- **Risk:** Publicly exposing database listeners or Kubernetes API servers allows attackers to execute brute-force attacks, exploit
  unauthenticated default configurations, and achieve instantaneous remote code execution.
- **Applicability:** All virtual machine security groups, network security groups, database subnet groups, and Kubernetes clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query security groups allowing ingress from `0.0.0.0/0` on sensitive ports:
     `aws ec2 describe-security-groups --filters Name=ip-permission.cidr,Values='0.0.0.0/0'`.
  2. Verify that ports 22, 3389, 1433, 3306, 5432, 6379, 9200, 27017 are never open to `0.0.0.0/0`.
  3. In AWS EKS, verify cluster endpoint access: `aws eks describe-cluster --name <cluster>` confirms `endpointPrivateAccess: true`
     and `endpointPublicAccess: false` (or public access restricted to corporate CIDRs).
  4. In Azure, verify AKS authorized IP ranges: `az aks show --name <cluster> --resource-group <rg>`.
  5. In GCP, verify GKE private cluster configuration: `gcloud container clusters describe <cluster>`.
- **Expected Result:** Zero administrative or database ports are exposed to the public internet; Kubernetes API servers are private.
- **Evidence:** Security group audit query outputs, EKS/AKS/GKE cluster endpoint manifests, and external port scan validation logs.
- **Remediation:** Remove public ingress rules on sensitive ports immediately; enable private endpoints for Kubernetes clusters;
  enforce administrative access via SSM Session Manager, Azure Bastion, or GCP IAP.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-EXPOSURE-006 Cloud Snapshot and Machine Image Exposure Prevention

- **Requirement:** Organizations MUST enforce non-bypassable guardrails preventing the public sharing of virtual machine images
  (AWS AMIs, Azure Compute Gallery Images, GCP Compute Images), storage volume snapshots (EBS snapshots, Managed Disk snapshots), and
  database snapshots (RDS, Azure SQL, Cloud SQL). Cloud accounts MUST enable account-level public snapshot sharing blocking (e.g., AWS
  EBS Block Public Access for Snapshots `BlockPublicAccess: enabled`). Organization guardrails (SCPs or Azure Policy) MUST explicitly
  deny API operations that modify image or snapshot launch permissions to include public (`all` or `AllUsers`) principals.
- **Security Objective:** Prevent accidental or malicious public exposure of machine images and storage snapshots containing proprietary
  source code, configuration secrets, private keys, and production data dumps.
- **Risk:** Publicly shared snapshots and AMIs are harvested immediately by automated adversary bots, exposing hardcoded database
  credentials, cryptographic keys, and entire corporate databases to the public.
- **Applicability:** All compute machine images, volume snapshots, and database backup snapshots across all accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify account-level EBS Block Public Access for Snapshots:
     `aws ec2 get-snapshot-block-public-access-state`.
  2. Verify that `State` is `block-all-sharing`.
  3. Query owned AMIs: `aws ec2 describe-images --owners self`; verify that `Public` is `false` for 100% of images.
  4. Query EBS snapshots: `aws ec2 describe-snapshots --owner-ids self`; verify zero snapshots have `CreateVolumePermission` set to `all`.
  5. In Azure, verify disk snapshot access policies: `az snapshot list` and confirm public access is disabled.
  6. In GCP, verify compute image IAM policies: `gcloud compute images list --no-standard-images`.
- **Expected Result:** Public sharing of snapshots and machine images is blocked at the account level;
  zero public images or snapshots exist.
- **Evidence:** EBS snapshot block public access status JSON, AMI launch permission query outputs, and snapshot property exports.
- **Remediation:** Enable EBS snapshot block public access (`aws ec2 enable-snapshot-block-public-access --state block-all-sharing`);
  revoke public launch permissions on exposed AMIs; attach SCP preventing public image sharing.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-EXPOSURE-007 Automated Public Exposure Notification and Rapid Triage SLA

- **Requirement:** Organizations MUST establish event-driven detection and automated triage workflows for newly exposed cloud resources.
  When a public IP is allocated, a security group ingress rule is opened to `0.0.0.0/0`, or a storage bucket is made public, security
  automation (AWS EventBridge, Azure Event Grid, GCP Eventarc) MUST: (1) trigger immediate automated notification to the Security
  Operations Center (SOC) via high-priority alert channels; (2) automatically evaluate the resource against approved exception lists;
  (3) execute automated remediation (e.g., revoking the security group rule or applying public access block) within 15 minutes if
  unauthorized; and (4) log the full incident timeline in the enterprise ticketing system.
- **Security Objective:** Minimize attacker opportunity windows by detecting and automatically neutralizing unintended public exposures
  within minutes of introduction.
- **Risk:** Manual discovery and ticket escalation processes take hours or days, allowing automated adversary scanning bots to find
  and compromise newly exposed services before human defenders intervene.
- **Applicability:** All cloud environments, network boundaries, and storage services.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automated exposure notification rules in AWS EventBridge / Azure Event Grid / GCP Eventarc.
  2. Verify that event patterns trigger on `AuthorizeSecurityGroupIngress`, `CreatePublicIpAddress`, and `PutBucketPolicy`.
  3. Review the automated remediation serverless function (e.g., Lambda or Azure Function); verify logic revokes unauthorized ingress.
  4. Perform an authorized sandbox test: deploy a security group rule opening port 8080 to `0.0.0.0/0` without prior authorization.
  5. Verify that the event is detected, alert dispatched to SOC, and insecure rule automatically revoked within 15 minutes.
- **Expected Result:** Event-driven detection triggers on public exposure; automated remediation neutralizes
  unauthorized rules within 15 minutes.
- **Evidence:** EventBridge rule definitions, remediation function execution logs, and sandbox test incident records.
- **Remediation:** Deploy event-driven exposure remediation playbooks; configure automated PagerDuty / Slack notifications for on-call
  engineers; establish strict 15-minute MTTR SLAs for public exposures.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, IR-4, SI-4, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-EXPOSURE-001 | Continuous Internet-Facing Asset Discovery and External Attack Surface Management (EASM) | Required | NOT-TESTED | | | | |
| CLD-EXPOSURE-002 | Prevention of Subdomain Takeover and Dangling Cloud DNS Records | Required | NOT-TESTED | | | | |
| CLD-EXPOSURE-003 | Public IP Address Governance and Elastic IP Elimination | Required | NOT-TESTED | | | | |
| CLD-EXPOSURE-004 | Unauthenticated Object Storage and Public Bucket Discovery | Required | NOT-TESTED | | | | |
| CLD-EXPOSURE-005 | Management Interface Exposure and Administrative Port Shielding | Required | NOT-TESTED | | | | |
| CLD-EXPOSURE-006 | Cloud Snapshot and Machine Image Exposure Prevention | Required | NOT-TESTED | | | | |
| CLD-EXPOSURE-007 | Automated Public Exposure Notification and Rapid Triage SLA | Recommended | NOT-TESTED | | | | |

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
