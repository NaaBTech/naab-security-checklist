# Google Cloud Platform Security Hardening Profile

## Metadata

- **Checklist ID:** CLD-GCP
- **Domain:** 07 · Cloud Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-21
- **Last Reviewed:** 2026-11-21
- **Review Frequency:** Annual
- **Applicable Environments:** Google Cloud Platform (GCP) organizations, folders, and projects
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and operational implementation procedures for Google Cloud
Platform (GCP) enterprise environments. Google Cloud provides high-performance global network infrastructure, container-optimized compute,
and enterprise analytics engines. However, securing Google Cloud requires establishing a robust Resource Manager hierarchy, eliminating
static service account key files via Workload Identity Federation, enforcing centralized preventive guardrails through Organization
Policies, and implementing cryptographic isolation and zero-trust perimeters with VPC Service Controls (VPC-SC).

This profile codifies Google Cloud-specific hardening controls, detailing concrete assessment commands via the Google Cloud CLI (`gcloud`),
centralized threat detection through Security Command Center (SCC) Enterprise, identity-aware administrative access via Identity-Aware
Proxy (IAP), and cryptographic protection using Cloud Key Management Service (Cloud KMS) customer-managed encryption keys (CMEK).

## 2. Scope

**In scope**

- Google Cloud Resource Manager hierarchy, including Organization, Folders, and Project partitioning.
- Identity and Access Management (IAM) governance, Workload Identity Federation, and service account key elimination.
- Organization-wide preventive guardrails enforced via Google Cloud Organization Policy constraints.
- Centralized threat detection, asset discovery, and posture governance through Security Command Center (SCC).
- Zero-exposure administrative connectivity to Compute Engine VMs via Identity-Aware Proxy (IAP) and Private Service Connect.
- Cryptographic key management using Cloud KMS Customer-Managed Encryption Keys (CMEK) and automated rotation.
- Perimeter security and data exfiltration defense using Google Cloud Next-Generation Firewall (Cloud NGFW) and VPC Service Controls.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Service Classification (Source Verified: 2026-11-21)

| Google Cloud Capability | Target Service | Core Functionality | Security Mandate |
|---|---|---|---|
| Hierarchy | Resource Manager | Organization, Folder & Project structure | Mandatory folder environment segregation |
| Identity | Cloud IAM & Workload Identity | Short-lived tokens & federation | Disable service account JSON keys |
| Policy | Organization Policy Service | Centralized constraint enforcement | Enforce key, public IP & location guardrails |
| Threat Detection | Security Command Center (SCC) | Premium CSPM, CWPP & threat detection | Org-tier SCC Premium (Enterprise EOL 2027) |
| Administration | Identity-Aware Proxy (IAP) | Context-aware proxy without public IPs | Block public SSH/RDP; enforce IAP |
| Cryptography | Cloud KMS & CMEK | Customer-managed envelope encryption | Enforce CMEK on storage, disks & BigQuery |
| Perimeter | VPC Service Controls & Cloud NGFW | API security perimeters & firewalls | Enforce VPC-SC on sensitive Google APIs |

*Out of Scope:* Universal cloud security requirements are detailed in `cloud-architecture-security.md` and `cloud-iam.md`.
Operating system host hardening within Google Compute Engine virtual machines is covered in `03 · Server & OS Security`.

Securing Google Cloud estates requires implementing Google Cloud Architecture Framework security foundational patterns:

1. **Resource Manager Hierarchy:** In Google Cloud, all resources belong to Projects, which reside within Folders under a single root
   Organization node. IAM permissions and Organization Policies inherit down the hierarchy, enabling global security governance from
   the organization root.
2. **Workload Identity and Short-Lived Credentials:** Downloaded JSON service account keys represent severe security liabilities. Google
   Cloud Workload Identity Federation enables external workloads (e.g. GitHub Actions, AWS, on-prem) to authenticate using short-lived
   OIDC tokens, eliminating long-term credential storage.
3. **VPC Service Controls (VPC-SC):** Traditional network firewalls cannot inspect or block multi-tenant API calls to services like Cloud
   Storage or BigQuery. VPC Service Controls establishes security perimeters around Google-managed service APIs, preventing data theft even
   if an attacker obtains valid IAM credentials.

## 4. Prerequisites

- **Access required:** Read-only Organization Viewer / Security Reviewer role across target GCP
  organization, folders, and projects (`gcloud auth list`).
- **Permissions:** GCP IAM read-only posture roles (e.g., `roles/iam.securityReviewer`,
  `roles/browser`, `roles/orgpolicy.policyViewer`).
- **Preparation:** Confirm target organization ID, folder hierarchy, and project scope before
  querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and
  scoped to designated organizations and projects.

Assessments must be conducted by an authorized security auditor with Organization Viewer or Security Reviewer roles at the root:

1. **Authentication Configuration:** Configure the Google Cloud CLI with authorized administrative credentials:
   `gcloud auth list`
2. **Organization Scope:** To inspect organization-wide policies and posture, commands must pass the `--organization=<org-id>` flag.

### Verification safety

- All verification commands in this profile are non-destructive read-only queries (`describe`, `list`).
- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as policy enforcement or access-rejection probes) MUST run exclusively
  in staging or non-production projects.

## 5. Security Checklist

### CLD-GCP-001 Google Cloud Resource Manager Organization, Folders, and Project Hierarchy

- **Requirement:** Google Cloud estates MUST be organized under a single root Organization node linked to verified Google Workspace or
  Cloud Identity domains. Resources MUST be partitioned into a structured Folder hierarchy reflecting functional segregation (such as
  Core Shared Services, Security Operations, and Environment Folders for Production, Staging, and Development). All compute, storage, and
  data resources MUST reside within dedicated Projects isolated by environment. Direct creation of unmanaged projects under the root
  Organization node MUST be restricted to Cloud Foundation automation service accounts.
- **Security Objective:** Establish strict isolation boundaries, prevent cross-environment blast radius propagation, and ensure unified
  policy inheritance across all Google Cloud workloads.
- **Risk:** Flat project structures or unorganized resource distribution allow privilege spillover, prevent consistent policy enforcement,
  and expose production workloads to non-production security compromises.
- **Applicability:** All Google Cloud Organizations, Folders, and Projects.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the root organization node:
     `gcloud organizations list`
  2. Query the folder hierarchy under the organization:
     `gcloud resource-manager folders list --organization=<org-id>`
  3. Verify that environment-specific folders (Production, Non-Production) exist:
     `gcloud resource-manager folders list --folder=<folder-id>`
  4. List projects and confirm that all projects belong to designated folders:
     `gcloud projects list --filter="parent.type=folder"`
  5. Confirm that zero active workload projects reside directly under the organization root without folder encapsulation.
- **Expected Result:** Organization node is active; folder hierarchy enforces environment separation; projects belong to designated folders.
- **Evidence:** Output from `gcloud resource-manager folders list` and project hierarchy listings.
- **Remediation:** Create a structured Folder hierarchy using Terraform or the Google Cloud Console. Move standalone projects into their
  corresponding lifecycle and environment folders.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

### CLD-GCP-002 Google Cloud IAM Workload Identity Federation and Service Account Hardening

- **Requirement:** Google Cloud environments MUST prohibit generating and using downloadable service account JSON keys. Authentication
  for external applications, CI/CD runners, and multi-cloud systems MUST utilize Workload Identity Federation exchanging short-lived OpenID
  Connect (OIDC) or AWS STS tokens for ephemeral Google Cloud credentials. Workloads running on Google Kubernetes Engine (GKE) MUST utilize
  GKE Workload Identity. All service accounts MUST adhere to least privilege, avoiding basic primitive roles (`Owner`, `Editor`), and MUST
  enforce IAM conditions restricting access by caller identity, IP range, or time window.
- **Security Objective:** Eliminate permanent static credential storage, mitigate token leakage risks, and enforce ephemeral identity
  issuance for all automated workloads.
- **Risk:** Compromised service account JSON keys allow unauthenticated attackers to execute unauthorized API actions indefinitely from any
  external network without MFA or expiration.
- **Applicability:** All Google Cloud service accounts, IAM bindings, and workload identities.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query active service accounts and inspect user-managed keys:
     `gcloud iam service-accounts list --project=<project-id>`
     `gcloud iam service-accounts keys list --iam-account=<sa-email>`
  2. Verify that zero user-managed keys (`keyType: USER_MANAGED`) exist for production service accounts.
  3. Inspect Workload Identity Federation pools:
     `gcloud iam workload-identity-pools list --location=global --project=<project-id>`
  4. Verify that GKE clusters have Workload Identity enabled:
     `gcloud container clusters list --format="value(name,workloadIdentityConfig.workloadPool)"`
  5. Verify that IAM policy bindings avoid primitive `roles/editor` or `roles/owner` roles:
     `gcloud projects get-iam-policy <project-id>`
- **Expected Result:** Zero user-managed service account keys exist; Workload Identity is configured; least privilege roles are enforced.
- **Evidence:** Command output from `gcloud iam service-accounts keys list` and `gcloud iam workload-identity-pools list`.
- **Remediation:** Delete user-managed service account keys (`gcloud iam service-accounts keys delete`). Configure Workload Identity
  Federation for external pipelines and enable GKE Workload Identity on container clusters.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-6, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### CLD-GCP-003 Google Cloud Organization Policy Constraints and Preventative Guardrails

- **Requirement:** Google Cloud Organizations MUST implement preventive guardrails using Organization Policy constraints enforced at the
  organization root node. Mandatory constraints MUST include: (1) `constraints/iam.disableServiceAccountKeyCreation` to block user-managed
  key creation, (2) `constraints/compute.vmExternalIpAccess` to deny external IP addresses on Compute Engine VM instances, (3)
  `constraints/storage.uniformBucketLevelAccess` to enforce IAM-only storage access, (4) `constraints/compute.requireOsLogin` to mandate
  centralized SSH access, and (5) `constraints/gcp.resourceLocations` to limit data deployment to authorized geographic regions.
- **Security Objective:** Provide automated, non-bypassable guardrails preventing developers and administrators from creating insecure
  configurations across all projects in the organization.
- **Risk:** Without organization policy constraints, individual project owners can deploy publicly exposed virtual machines, create static
  credentials, and store regulated data in unauthorized jurisdictions.
- **Applicability:** All projects, folders, and resources across the Google Cloud Organization.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect organization policy constraints at the organization root:
     `gcloud resource-manager org-policies describe constraints/iam.disableServiceAccountKeyCreation --organization=<org-id>`
     `gcloud resource-manager org-policies describe constraints/compute.vmExternalIpAccess --organization=<org-id>`
     `gcloud resource-manager org-policies describe constraints/storage.uniformBucketLevelAccess --organization=<org-id>`
     `gcloud resource-manager org-policies describe constraints/compute.requireOsLogin --organization=<org-id>`
     `gcloud resource-manager org-policies describe constraints/gcp.resourceLocations --organization=<org-id>`
  2. Verify that boolean constraints specify `enforce: true` and list constraints (`vmExternalIpAccess`, `resourceLocations`) specify a
     restrictive `deniedValues` (`allValues: DENY`) or `allowedValues` policy.
  3. Confirm that child folders and projects inherit these constraints without unauthorized exemption policies.
- **Expected Result:** Organization policy constraints for key creation, VM external IPs, uniform bucket access, OS Login, and resource
  locations are enforced at the root node.
- **Evidence:** JSON output from `gcloud resource-manager org-policies describe` for all mandatory constraints.
- **Remediation:** Enforce mandatory boolean constraints at the organization root using
  `gcloud resource-manager org-policies enable-enforce --organization=<org-id> <constraint-name>`, and apply list policies for
  `constraints/compute.vmExternalIpAccess` and `constraints/gcp.resourceLocations` via `gcloud org-policies set-policy`.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

### CLD-GCP-004 Google Cloud Security Command Center (SCC) Premium and Event Threat Detection

- **Requirement:** Google Cloud estates MUST enable Google Cloud Security Command Center (SCC) Premium tier organization-wide across all
  folders and projects as the primary forward-looking baseline for centralized threat detection. Note: The legacy SCC Enterprise tier is
  deprecated by Google and scheduled for shutdown on May 21, 2027; existing Enterprise deployments MUST plan migration to SCC Premium or
  native integrations before this deadline. Core threat detection services (including Event Threat Detection, Container Threat Detection,
  Virtual Machine Threat Detection, and Web Security Scanner) MUST be activated. SCC findings and compliance posture evaluations against
  the CIS Google Cloud Computing Platform Benchmark MUST be monitored continuously. High and critical findings MUST export in real time
  via Cloud Pub/Sub sinks to enterprise SIEM platforms (such as Google Chronicle or Splunk).
- **Security Objective:** Provide centralized cloud posture management, automated vulnerability assessment, and real-time behavioral
  anomaly detection across all Google Cloud assets using supported, forward-looking security service tiers.
- **Risk:** Operating without active SCC Premium threat detection leaves compromised service accounts, container escapes, cryptomining
  malware, and storage permissions drift undetected. Unplanned reliance on the deprecated Enterprise tier risks service disruption upon
  its May 21, 2027 shutdown.
- **Applicability:** All Google Cloud projects and assets; requires Security Command Center Premium tier licensing (note: legacy
  Enterprise tier is deprecated with shutdown on May 21, 2027).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Security Command Center managed services at the organization level:
     `gcloud scc manage services list --organization=<org-id>`
  2. Verify that the active tier is `PREMIUM` (for legacy `ENTERPRISE` deployments, verify a documented migration roadmap to
     SCC Premium prior to the May 21, 2027 Enterprise shutdown).
  3. Verify that Event Threat Detection and VM Threat Detection services are enabled:
     `gcloud scc manage services describe event-threat-detection --organization=<org-id>`
     `gcloud scc manage services describe virtual-machine-threat-detection --organization=<org-id>`
  4. Query for active high and critical findings:
     `gcloud scc findings list --organization=<org-id> --filter='state="ACTIVE" AND severity="CRITICAL"'`
  5. Verify export notification sinks:
     `gcloud scc notification-configs list --organization=<org-id>`
- **Expected Result:** SCC Premium is enabled organization-wide (or migration plan documented for legacy Enterprise); all core threat
  detection modules are active; Pub/Sub export is configured.
- **Evidence:** Output from `gcloud scc manage services list` / `describe` and active notification config listings.
- **Remediation:** Activate Security Command Center Premium at the organization root, enable all core threat detection services, and
  configure a Cloud Pub/Sub notification sink for real-time SIEM alerting. If currently on Enterprise, execute migration to Premium
  ahead of May 21, 2027.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>; CIS
  Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5, AU-6,
  CA-7, IR-4, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CLD-GCP-005 Google Cloud Identity-Aware Proxy (IAP) and Private Service Connect Integration

- **Requirement:** Administrative access (SSH and RDP) to Compute Engine virtual machine instances MUST be conducted exclusively through
  Identity-Aware Proxy (IAP) TCP forwarding. External (public) IP addresses MUST NOT be allocated to Compute Engine instances. Firewall
  rules MUST restrict SSH (TCP port 22) and RDP (TCP port 3389) ingress exclusively to the Google IAP proxy CIDR range (`35.235.240.0/20`).
  All administrative sessions MUST require Cloud Identity authentication with context-aware access policies and MFA. Internal communication
  with Google APIs and managed third-party services MUST utilize Private Google Access and Private Service Connect (PSC) endpoints.
- **Security Objective:** Eliminate public exposure of virtual machine administrative listeners, enforce zero-trust identity verification
  for host access, and maintain private communications for managed cloud services.
- **Risk:** Public IP addresses on virtual machines expose administrative ports to continuous external attack; legacy SSH keys lack
  centralized authentication and revocation controls.
- **Applicability:** All Google Compute Engine instances, VPC networks, and administrative access paths.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Compute Engine instances for public (external) IP addresses:
     `gcloud compute instances list --format="table(name,zone,networkInterfaces[].accessConfigs[].natIP)"`
  2. Confirm that zero instances have external NAT IP addresses assigned.
  3. Inspect VPC firewall rules for administrative ingress:
     `gcloud compute firewall-rules list --filter="allowed.ports:22 OR allowed.ports:3389"`
  4. Verify that SSH/RDP ingress rules restrict source ranges strictly to `35.235.240.0/20` (Google IAP range).
  5. Verify that OS Login is enabled across project metadata:
     `gcloud compute project-info describe --format="value(commonInstanceMetadata.items.enable-oslogin)"`
  6. Inspect Private Service Connect endpoints:
     `gcloud compute forwarding-rules list --filter="loadBalancingScheme=INTERNAL"`
- **Expected Result:** Zero instances possess external IPs; firewall rules restrict SSH/RDP to IAP (`35.235.240.0/20`); OS Login is true.
- **Evidence:** CLI outputs from `gcloud compute instances list` and firewall rule listings confirming IAP source filtering.
- **Remediation:** Remove external IP access configs from Compute Engine instances. Create an ingress firewall rule allowing port 22/3389
  strictly from `35.235.240.0/20`, and enable OS Login organization-wide.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-17, CM-7, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### CLD-GCP-006 Google Cloud KMS Customer Managed Encryption Keys (CMEK) and Key Rings

- **Requirement:** Google Cloud storage, persistent compute disks, and data analytics services (including Cloud Storage, Compute Engine
  Disks, BigQuery, and Pub/Sub) storing sensitive or regulated data MUST enforce encryption at rest utilizing Cloud Key Management Service
  (Cloud KMS) Customer-Managed Encryption Keys (CMEK). Key rings and cryptographic keys MUST be configured with automated cryptographic key
  rotation schedules not exceeding 90 days. Strict separation of duties MUST be enforced via IAM, ensuring Cloud KMS administrative roles
  (`roles/cloudkms.admin`) cannot decrypt data, and encrypter/decrypter roles (`roles/cloudkms.cryptoKeyEncrypterDecrypter`) cannot manage
  key configurations.
- **Security Objective:** Provide cryptographic data sovereignty, ensure verifiable lifecycle rotation, and enable immediate cryptographic
  access revocation across all managed storage services.
- **Risk:** Relying on default Google-managed keys prevents customer revocation of data access, lacks dedicated KMS audit trail visibility
  in Cloud Logging, and prevents independent verification of cryptographic destruction.
- **Applicability:** All Google Cloud storage buckets, persistent disks, BigQuery datasets, and Cloud KMS key rings.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. List Cloud KMS key rings and crypto keys:
     `gcloud kms keyrings list --location=global`
     `gcloud kms keys list --keyring=<keyring-name> --location=global`
  2. Inspect key rotation schedules and algorithm parameters:
     `gcloud kms keys describe <key-name> --keyring=<keyring-name> --location=global`
  3. Verify that `rotationPeriod` is set to 90 days or less and `nextRotationTime` is scheduled.
  4. Inspect Cloud Storage bucket encryption configurations:
     `gcloud storage buckets describe gs://<bucket-name> --format="value(encryption.defaultKmsKeyName)"`
  5. Verify that persistent compute disks reference CMEK:
     `gcloud compute disks list --format="table(name,zone,diskEncryptionKey.kmsKeyName)"`
- **Expected Result:** Cloud KMS keys have rotation periods <= 90 days; Cloud Storage and persistent disks use CMEK;
  IAM roles are segregated.
- **Evidence:** CLI output from `gcloud kms keys describe` and storage bucket encryption property listings.
- **Remediation:** Provision Cloud KMS keys with 90-day rotation schedules. Configure Cloud Storage default CMEK keys and specify CMEK
  during persistent disk and BigQuery dataset provisioning.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>; CIS
  Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5, SC-12,
  SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CLD-GCP-007 Google Cloud NGFW and VPC Service Controls (VPC-SC) Perimeter Security

- **Requirement:** High-value data environments in Google Cloud MUST implement defense-in-depth perimeter protection combining Google
  Cloud Next-Generation Firewall (Cloud NGFW) with VPC Service Controls (VPC-SC) security perimeters. VPC Service Controls perimeters
  MUST enclose sensitive projects and protect critical Google API services (specifically `storage.googleapis.com` and
  `bigquery.googleapis.com`). Ingress and egress rules on VPC-SC perimeters MUST restrict data transfers to authorized identities and
  approved external resources. Cloud NGFW Enterprise MUST enforce intrusion prevention system (IPS) inspection on all egress network paths,
  and hierarchical firewall policies MUST enforce universal baseline security rules across all VPC networks.
- **Security Objective:** Prevent data exfiltration to unauthorized external accounts, block command-and-control communication, and
  enforce cryptographic network perimeters around multi-tenant Google APIs.
- **Risk:** Compromised credentials or malicious insiders can copy sensitive database tables or storage objects directly to unauthorized
  external GCP projects if multi-tenant Google APIs are not restricted by VPC Service Controls.
- **Applicability:** All Google Cloud projects storing confidential data, VPC networks, and Google APIs; requires Cloud NGFW Enterprise
  tier for IPS inspection and Access Context Manager for VPC-SC.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Access Context Manager access policies:
     `gcloud access-context-manager policies list --organization=<org-id>`
  2. List VPC Service Controls service perimeters:
     `gcloud access-context-manager perimeters list --policy=<policy-id>`
  3. Inspect perimeter configuration:
     `gcloud access-context-manager perimeters describe <perimeter-name> --policy=<policy-id>`
  4. Verify that restricted services include `storage.googleapis.com` and `bigquery.googleapis.com`.
  5. Inspect hierarchical firewall policies applied at the organization or folder level:
     `gcloud compute firewall-policies list --organization=<org-id>`
  6. Confirm that hierarchical policies deny unauthorized egress and enforce Cloud NGFW IPS inspection endpoints.
- **Expected Result:** VPC-SC perimeters protect core data APIs; restricted services include storage and BigQuery; Cloud NGFW enforces IPS.
- **Evidence:** CLI output from `gcloud access-context-manager perimeters describe` and hierarchical firewall policy listings.
- **Remediation:** Configure an Access Context Manager policy, define a VPC Service Controls perimeter around sensitive projects protecting
  Storage and BigQuery APIs, and apply hierarchical firewall policies with Cloud NGFW IPS inspection across all folders.
- **References:** Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-4, CA-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-GCP-001 | Google Cloud Resource Manager Organization, Folders, and Project Hierarchy | Required | NOT-TESTED | | | | |
| CLD-GCP-002 | Google Cloud IAM Workload Identity Federation and Service Account Hardening | Required | NOT-TESTED | | | | |
| CLD-GCP-003 | Google Cloud Organization Policy Constraints and Preventative Guardrails | Required | NOT-TESTED | | | | |
| CLD-GCP-004 | Google Cloud Security Command Center (SCC) Premium and Event Threat Detection | Required | NOT-TESTED | | | | |
| CLD-GCP-005 | Google Cloud Identity-Aware Proxy (IAP) and Private Service Connect Integration | Required | NOT-TESTED | | | | |
| CLD-GCP-006 | Google Cloud KMS Customer Managed Encryption Keys (CMEK) and Key Rings | Required | NOT-TESTED | | | | |
| CLD-GCP-007 | Google Cloud NGFW and VPC Service Controls (VPC-SC) Perimeter Security | Required | NOT-TESTED | | | | |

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

- Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices> — PROPRIETARY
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
