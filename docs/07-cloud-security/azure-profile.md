# Microsoft Azure Cloud Security Hardening Profile

**Status:** Draft / Authoring Complete
**Version:** 1.0.0
**Domain:** 07 — Cloud Security
**Review State:** Technical Review
**Owner:** Security Engineering
**Checklist ID:** CLD-AZURE
**Last Reviewed:** 2026-11-21

---

## 1. Introduction and Purpose

This profile provides concrete, verifiable technical security requirements and operational implementation procedures for Microsoft Azure
cloud environments. Azure provides hyperscale cloud infrastructure, platform-as-a-service (PaaS) capabilities, and deep enterprise identity
integration through Microsoft Entra ID. However, hardening Azure environments requires establishing an Enterprise-Scale Landing Zone
management group hierarchy, eliminating standing privileged access through Privileged Identity Management (PIM), enforcing declarative
preventive governance via Azure Policy initiatives, and securing network perimeters using Azure Virtual WAN and Azure Firewall Premium.

This profile codifies Azure-specific hardening controls, detailing concrete assessment commands via the Azure Command-Line Interface
(Azure CLI), centralized posture and threat management using Microsoft Defender for Cloud and Microsoft Sentinel, private connectivity
isolation via Azure Bastion and Private Endpoints, and cryptographic protection using Azure Key Vault customer-managed keys (CMK).

## 2. Scope and Applicability

The scope of this profile encompasses:

- Azure Management Group hierarchy and subscription partitioning based on the Azure Landing Zone architecture.
- Identity and access governance via Microsoft Entra ID Conditional Access and Privileged Identity Management (PIM).
- Declarative governance and compliance guardrails enforced through Azure Policy initiatives at management group scope.
- Centralized cloud security posture management (CSPM) and threat detection using Microsoft Defender for Cloud and Microsoft Sentinel.
- Zero-exposure administrative connectivity to Azure Virtual Machines via Azure Bastion and private PaaS isolation via Azure Private Link.
- Cryptographic key management using Azure Key Vault with Customer-Managed Keys (CMK) and Disk Encryption Sets.
- Centralized network topology and traffic inspection utilizing Azure Virtual WAN Secure Hubs and Azure Firewall Premium.

### Service Classification (Source Verified: 2026-11-21)

| Azure Capability | Target Service | Core Functionality | Security Mandate |
|---|---|---|---|
| Governance | Azure Management Groups & Subs | Organization partitioning | Enforce root, platform, landing zone MGs |
| Identity | Entra ID PIM & Conditional Access | JIT access & context-aware auth | Eliminate standing admin; enforce MFA |
| Policy | Azure Policy Initiatives | Continuous declarative guardrails | Assign MCSB with Deny effects |
| Threat Detection | Defender for Cloud & Sentinel | Unified CSPM, CWPP & SIEM analytics | Enable Defender plans & Sentinel |
| Administration | Azure Bastion & Private Link | Browser administration & private PaaS | Eliminate public IPs; use Private Link |
| Cryptography | Azure Key Vault & Disk Encryption | HSM protection & Customer-Managed Keys | Purge protection & Customer-Managed Keys |
| Network Perimeter | Azure Virtual WAN & Firewall | Stateful inspection & egress filtering | Central Secure Hub routing egress |

*Out of Scope:* Universal cloud security requirements are detailed in `cloud-architecture-security.md` and `cloud-iam.md`.
Operating system host hardening within Azure Virtual Machines is covered in `03 · Server & OS Security`.

## 3. Key Concepts and Architecture

Securing Azure environments requires implementing Microsoft Azure Landing Zone (Enterprise-Scale) foundational patterns:

1. **Management Group Structure:** Management groups provide a governance scope above subscriptions. Policies and RBAC role assignments
   applied at the intermediate root or landing zone management groups inherit downward to all child subscriptions and resource groups,
   preventing administrative evasion.
2. **Just-In-Time (JIT) Privileged Access:** Static membership in privileged Entra ID or Azure RBAC roles (such as Global Administrator,
   User Access Administrator, or Contributor) represents critical risk. Entra ID PIM enforces time-bound role activations requiring MFA,
   business justification, and automated approval workflows.
3. **Private PaaS and Zero Public IPs:** Azure Platform services (Storage Accounts, SQL Databases, Key Vaults) default to public Internet
   endpoints. Restricting PaaS access to Azure Private Endpoints using Private Link ensures traffic traverses the Azure backbone network
   exclusively, completely isolating backend resources from the public Internet.

## 4. Assessment Prerequisites and Methodology

Assessments must be conducted by an authorized security auditor with Reader or Security Reader permissions across the root Management
Group:

1. **Authentication Configuration:** Configure the Azure CLI using authenticated federated credentials or a managed identity:
   `az account show`
2. **Management Group Scope:** To verify enterprise governance, commands must query at the management group scope using the
   `--management-group-name` flag where applicable.
3. **Execution Safety:** All verification commands in this profile are non-destructive read-only queries (`show`, `list`).

## 5. Security Controls

### CLD-AZURE-001 Azure Management Group Hierarchy and Subscription Segmentation

- **Requirement:** Azure environments MUST implement a structured Management Group hierarchy aligning with the Azure Landing Zone
  architecture. Subscriptions MUST be partitioned into dedicated Management Groups separating Platform services (Management, Connectivity,
  and Identity) from Application Landing Zones (Corp and Online) and Sandboxes. All production subscriptions MUST reside within structured
  management groups inheriting organizational policies. Direct placement of subscriptions in the Root Management Group (`Tenant Root Group`)
  MUST be prohibited.
- **Security Objective:** Provide unified governance, administrative blast radius containment, and consistent policy inheritance across
  all Azure subscriptions.
- **Risk:** Unstructured or flat subscription architectures lead to inconsistent security guardrails, lack of centralized oversight, and
  lateral movement across unrelated application workloads.
- **Applicability:** All Azure tenants, management groups, and subscriptions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the management group hierarchy:
     `az account management-group list`
     `az account management-group show --name <root-group-name> --expand`
  2. Verify that child management groups exist for Platform (Identity, Connectivity, Management) and Landing Zones.
  3. Verify that zero active application subscriptions reside directly under the Tenant Root Group.
  4. Inspect subscription assignments:
     `az account list --all --output json`
- **Expected Result:** Management group hierarchy implements Platform and Landing Zone branches; no workload subscriptions reside in Root.
- **Evidence:** Azure CLI JSON output from `az account management-group show --expand`.
- **Remediation:** Deploy the Azure Landing Zone management group hierarchy. Move unmanaged subscriptions into their respective Platform
  or Landing Zone management groups.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

### CLD-AZURE-002 Microsoft Entra ID Conditional Access and Privileged Identity Management (PIM)

- **Requirement:** All administrative access to Microsoft Azure resources and Entra ID tenant configurations MUST be governed through
  Microsoft Entra Privileged Identity Management (PIM). Standing assignments to privileged roles (including Global Administrator, Privileged
  Role Administrator, Subscription Owner, and Contributor) MUST be prohibited. Eligible role assignments MUST require just-in-time (JIT)
  activation with mandatory phishing-resistant MFA, business justification, and a maximum activation duration not exceeding 8 hours.
  Entra ID Conditional Access policies MUST enforce MFA, trusted compliant managed devices, and risk-based sign-in blocks for all users.
- **Security Objective:** Prevent credential compromise and privilege abuse by enforcing zero standing privileges and context-aware,
  phishing-resistant authentication.
- **Risk:** Compromise of user accounts with permanent administrative roles results in immediate, undetectable tenant-wide takeover.
- **Applicability:** All administrative users, Entra ID directory roles, and Azure RBAC assignments; requires Microsoft Entra ID P2 or
  Microsoft 365 E5 licensing.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect permanent role assignments for high-privilege directory roles using the Azure CLI:
     `az rest --method get --uri "/v1.0/roleManagement/directory/roleAssignments"`
  2. Verify that zero permanent active assignments exist for privileged administrator roles.
  3. Inspect PIM eligible role assignment policies:
     `az rest --method get --uri "/v1.0/roleManagement/directory/roleAssignmentScheduleRequests"`
  4. Verify that activation rules mandate MFA and maximum duration under 8 hours.
  5. Inspect Conditional Access policies:
     `az rest --method get --uri "/v1.0/identity/conditionalAccess/policies"`
  6. Confirm policies enforce MFA and block legacy authentication.
- **Expected Result:** High-privilege roles use eligible PIM assignments exclusively; Conditional Access enforces MFA and
  blocks legacy authentication.
- **Evidence:** JSON responses from Microsoft Graph API via Azure CLI `az rest`.
- **Remediation:** Remove permanent role assignments for administrative users. Configure Entra ID PIM eligible assignments with mandatory
  MFA and justification. Enable baseline Conditional Access policies.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-6, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### CLD-AZURE-003 Azure Policy Initiatives and Management Group Scope Enforcement

- **Requirement:** Azure environments MUST enforce compliance and preventive guardrails using Azure Policy initiatives assigned at the
  Management Group scope. Assignments MUST include the Microsoft Cloud Security Benchmark (MCSB) initiative or an enterprise custom
  security baseline. Critical policy rules MUST enforce `Deny` effects to prevent non-compliant resource deployments, including: (1) denying
  public IP addresses on virtual machines and PaaS services, (2) requiring minimum TLS 1.2 for all storage accounts and app services,
  (3) restricting allowed deployment regions, and (4) enforcing managed identity usage. Automated remediation policies (`DeployIfNotExists`)
  MUST be configured for security agent and diagnostic logging enablement.
- **Security Objective:** Ensure continuous, automated compliance with enterprise security baselines and prevent insecure cloud resource
  configurations at deployment time.
- **Risk:** Without declarative policy guardrails, development teams deploy unencrypted, publicly exposed, or non-compliant cloud
  resources, creating immediate security vulnerabilities.
- **Applicability:** All Azure subscriptions, management groups, and resource providers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. List policy initiative assignments at the management group level:
     `az policy assignment list --scope "/providers/Microsoft.Management/managementGroups/<management-group-name>"`
  2. Verify that the Microsoft Cloud Security Benchmark or custom enterprise initiative is assigned.
  3. Inspect policy definitions to confirm `Deny` effects for public IPs and insecure TLS:
     `az policy assignment show --name <assignment-name> --scope <scope>`
  4. Query policy compliance states across the estate:
     `az policy state summarize --management-group <management-group-name>`
  5. Verify that compliance percentage meets the organizational target (>95%).
- **Expected Result:** Security initiatives are assigned at management group scope; critical rules enforce Deny; compliance state is active.
- **Evidence:** Azure CLI JSON output from `az policy assignment list` and `az policy state summarize`.
- **Remediation:** Assign the Microsoft Cloud Security Benchmark initiative at the Root/Landing Zone Management Group with parameters set
  to Deny for public network exposure and weak TLS.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

### CLD-AZURE-004 Microsoft Defender for Cloud and Microsoft Sentinel Centralized Ingestion

- **Requirement:** Microsoft Defender for Cloud MUST be enabled across all subscriptions, with enhanced Cloud Security Posture Management
  (Defender CSPM) and Cloud Workload Protection (CWPP) plans activated for Servers, Containers, Storage, Key Vault, and Databases. Security
  alerts, resource health states, and audit diagnostic logs MUST stream to a central Log Analytics workspace integrated with Microsoft
  Sentinel. Continuous regulatory compliance monitoring MUST be enabled, and high-severity security incidents MUST trigger automated
  incident response workflows.
- **Security Objective:** Provide centralized cloud threat detection, security posture visibility, automated vulnerability assessment,
  and SIEM analytics across all Azure workloads.
- **Risk:** Failing to enable advanced threat protection leaves cloud workloads vulnerable to undetected cryptomining, container escapes,
  data exfiltration, and storage tampering.
- **Applicability:** All Azure subscriptions and workloads; requires Microsoft Defender for Cloud enhanced plans (CSPM and CWPP per
  resource tier) and Microsoft Sentinel workspace.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Defender for Cloud pricing tiers across subscriptions:
     `az security pricing list`
  2. Confirm that plans for `VirtualMachines`, `KeyVaults`, `StorageAccounts`, and `Containers` are set to `Standard` (Defender enabled).
  3. Verify workspace diagnostic settings and central Log Analytics integration:
     `az monitor diagnostic-settings list --resource <resource-id>`
  4. Inspect active high-severity security alerts in Defender:
     `az security alert list --query "status=Active"`
  5. Verify Microsoft Sentinel workspace onboarded status:
     `az sentinel alert-rule list --resource-group <rg-name> --workspace-name <workspace-name>`
- **Expected Result:** Defender plans are active across all core resource types; logs stream to central Sentinel workspace;
  alerts are actively monitored.
- **Evidence:** Azure CLI output from `az security pricing list` and `az sentinel alert-rule list`.
- **Remediation:** Upgrade Defender for Cloud plans to Standard across all subscriptions via policy or ARM templates, and link subscriptions
  to the central Microsoft Sentinel Log Analytics workspace.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-6, CA-7, IR-4, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### CLD-AZURE-005 Azure Bastion and Private Endpoints for Host and PaaS Isolation

- **Requirement:** Administrative access to Azure Virtual Machines MUST be conducted exclusively through Azure Bastion or Azure Virtual
  Network gateways. Virtual Machine network interfaces MUST NOT be assigned public IP addresses. Direct inbound management
  ports (TCP port 22 and TCP port 3389) MUST be prohibited in all Network Security Groups (NSGs). Furthermore, all Azure
  Platform-as-a-Service (PaaS) resources (such as Azure Storage Accounts, Azure SQL Databases, and Azure Key Vaults) MUST disable public
  network access and utilize Azure Private Endpoints (Azure Private Link) with private DNS zone resolution.
- **Security Objective:** Completely eliminate the public internet attack surface for compute administration and PaaS data stores by
  enforcing private network encapsulation.
- **Risk:** Public IP addresses on VMs expose administrative interfaces to brute-force attacks and zero-day exploits; publicly accessible
  PaaS firewalls are susceptible to credential-stuffing and misconfiguration.
- **Applicability:** All Azure Virtual Machines, Virtual Networks, Subnets, and PaaS resources.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Check for public IP addresses associated with VM network interfaces:
     `az network nic list --query "ipConfigurations[].publicIpAddress"`
  2. Verify that zero VM NICs possess public IP addresses.
  3. Inspect Network Security Groups for open port 22/3389 inbound rules:
     `az network nsg rule list --nsg-name <nsg-name> --resource-group <rg-name>`
  4. Verify Azure Bastion deployment status:
     `az network bastion list`
  5. Check public network access settings on Azure Storage Accounts and Key Vaults:
     `az storage account list --query "publicNetworkAccess"`
     `az keyvault list --query "properties.publicNetworkAccess"`
  6. Confirm that public network access is disabled and private endpoints are attached.
- **Expected Result:** Zero VMs have public IPs; Bastion is deployed; PaaS public network access is disabled; Private Endpoints are active.
- **Evidence:** Azure CLI JSON outputs showing empty public IP allocations and disabled PaaS public network access.
- **Remediation:** Remove public IPs from VM NICs and deploy Azure Bastion. Disable `publicNetworkAccess` on Storage Accounts and Key
  Vaults, and provision Azure Private Endpoints linked to internal subnets.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-17, CM-7, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### CLD-AZURE-006 Azure Key Vault Customer-Managed Keys (BYOK) and Disk Encryption Sets

- **Requirement:** Azure Key Vaults MUST be configured with Soft-Delete and Purge Protection enabled to prevent accidental or malicious
  cryptographic key destruction. Access to Key Vault data plane operations MUST use Azure Role-Based Access Control (Azure RBAC) rather than
  legacy Key Vault access policies. Virtual machine OS and data disks MUST be encrypted at rest using Customer-Managed Keys (CMK) via Disk
  Encryption Sets. Production Storage Accounts and SQL databases MUST utilize Customer-Managed Keys stored in Azure Key Vault with automated
  cryptographic key rotation configured.
- **Security Objective:** Provide cryptographic data sovereignty, prevent ransomware key destruction through purge protection, and ensure
  full auditability and lifecycle control over encryption keys.
- **Risk:** Reliance on platform-managed keys limits tenant cryptographic control; Key Vaults without purge protection can be emptied by
  compromised administrators, causing irrecoverable data loss.
- **Applicability:** All Azure Key Vault instances, Disk Encryption Sets, Storage Accounts, and database services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Key Vault security properties for soft-delete, purge protection, and RBAC authorization:
     `az keyvault show --name <vault-name> --query "properties.enablePurgeProtection"`
     `az keyvault show --name <vault-name> --query "properties.enableRbacAuthorization"`
  2. Verify that `enablePurgeProtection` and `enableRbacAuth` are both true.
  3. Inspect Disk Encryption Sets across subscriptions:
     `az disk-encryption-set list`
  4. Verify that VM OS and data disks reference an active Disk Encryption Set:
     `az disk list --query "encryption.diskEncryptionSetId"`
  5. Check key rotation policies on keys within Key Vault:
     `az keyvault key show --vault-name <vault-name> --name <key-name> --query "rotationPolicy"`
- **Expected Result:** Key Vaults have purge protection and RBAC enabled; VM disks use Disk Encryption Sets; key rotation
  policies are configured.
- **Evidence:** Azure CLI JSON output from `az keyvault show` and `az disk-encryption-set list`.
- **Remediation:** Enable purge protection on all Key Vaults (`az keyvault update --name <vault-name> --enable-purge-protection true`).
  Deploy Disk Encryption Sets referencing Key Vault CMKs, and migrate VM disks to use customer-managed encryption.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### CLD-AZURE-007 Azure Virtual WAN Hub and Azure Firewall Premium Egress Inspection

- **Requirement:** Enterprise Azure networking MUST implement a centralized Secure Virtual Hub topology utilizing Azure Virtual WAN or a
  central hub virtual network. All outbound Internet traffic from spoke Virtual Networks MUST be forced through Azure Firewall Premium
  deployed within the secure hub using User Defined Routes (UDRs) specifying `0.0.0.0/0` with the firewall private IP as the next hop.
  Azure Firewall Premium MUST have Transport Layer Security (TLS) inspection and Intrusion Detection and Prevention System (IDPS) enabled in
  `Alert and Deny` mode. Spoke-to-Internet direct egress routes MUST be prohibited by policy.
- **Security Objective:** Provide centralized, high-throughput outbound traffic filtering, inspect encrypted egress communications for
  malicious activity, and prevent data exfiltration across all virtual networks.
- **Risk:** Unrestricted outbound egress from spoke VNets allows compromised workloads to download malware, communicate with external
  command-and-control servers, and exfiltrate proprietary data without inspection.
- **Applicability:** All Azure Virtual Networks, Route Tables, and Firewall instances; requires Azure Firewall Premium SKU for TLS
  inspection and IDPS capability.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Azure Firewall deployment and SKU:
     `az network firewall list --query "sku.{name:name,tier:tier}"`
  2. Confirm that firewall tier is `Premium`.
  3. Inspect Azure Firewall Policy for TLS inspection and IDPS mode:
     `az network firewall policy show --name <policy-name> --resource-group <rg-name> --query "properties.intrusionDetection.mode"`
  4. Verify that `idpsMode` is set to `Deny` and transport security (TLS inspection) is configured.
  5. Check route tables associated with spoke subnets:
     `az network route-table route list --route-table-name <rt-name> --resource-group <rg-name>`
  6. Confirm that route `0.0.0.0/0` points to VirtualAppliance with the Azure Firewall private IP address.
- **Expected Result:** Azure Firewall Premium is active with IDPS in Deny mode; spoke route tables route default traffic to the firewall.
- **Evidence:** Azure CLI JSON outputs showing firewall policy settings and route table definitions.
- **Remediation:** Deploy Azure Firewall Premium in the hub network or Azure Virtual WAN Secure Hub. Attach route tables to spoke subnets
  with default routes (`0.0.0.0/0`) directed to the Azure Firewall private IP address.
- **References:** Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-4, CA-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Cybersecurity Framework (CSF) 2.0 — <https://www.nist.gov/cyberframework>

---

## 6. Assessment Summary

| Control ID | Title | Priority | Status | Verification Type |
|---|---|---|---|---|
| `CLD-AZURE-001` | Azure Management Group Hierarchy and Subscription Segmentation | Required | Draft | Automated |
| `CLD-AZURE-002` | Microsoft Entra ID Conditional Access and Privileged Identity Management (PIM) | Required | Draft | Automated |
| `CLD-AZURE-003` | Azure Policy Initiatives and Management Group Scope Enforcement | Required | Draft | Automated |
| `CLD-AZURE-004` | Microsoft Defender for Cloud and Microsoft Sentinel Centralized Ingestion | Required | Draft | Automated |
| `CLD-AZURE-005` | Azure Bastion and Private Endpoints for Host and PaaS Isolation | Required | Draft | Automated |
| `CLD-AZURE-006` | Azure Key Vault Customer-Managed Keys (BYOK) and Disk Encryption Sets | Required | Draft | Automated |
| `CLD-AZURE-007` | Azure Virtual WAN Hub and Azure Firewall Premium Egress Inspection | Required | Draft | Automated |

---

## 7. Related Checklists and Standards

- `docs/07-cloud-security/cloud-architecture-security.md` (`CLD-ARCH`)
- `docs/07-cloud-security/cloud-iam.md` (`CLD-IAM`)
- `docs/07-cloud-security/cloud-network-security.md` (`CLD-NETWORK`)
- `docs/07-cloud-security/cloud-encryption.md` (`CLD-ENCRYPTION`)
- `docs/07-cloud-security/cloud-logging-monitoring.md` (`CLD-LOGGING`)
- Microsoft Azure Security Documentation: Security Guidance — <https://learn.microsoft.com/en-us/azure/security/>
- CIS Microsoft Azure Foundations Benchmark v2.1.0 — <https://www.cisecurity.org/cis-benchmarks/>
- NIST SP 800-53 Rev. 5: AC-2, AC-3, AC-6, AC-17, AU-6, CM-7, IR-4, SC-7, SC-12, SC-13, SI-4
- NIST SP 800-207: Zero Trust Architecture
- OWASP ASVS v5.0.0: Chapters V11, V12, V14
