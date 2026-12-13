# SaaS Security and Third-Party Cloud Integration Checklist

## Metadata

- **Checklist ID:** CLD-SAAS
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

Software as a Service (SaaS) platforms (e.g., Microsoft 365, Google Workspace, Salesforce, GitHub, Slack, ServiceNow) host critical
business communications, sensitive intellectual property, customer CRM data, and software source code repositories. Unlike IaaS and
PaaS where network perimeters and operating systems can be configured directly, SaaS security relies almost exclusively on identity
federation, OAuth consent boundaries, granular data sharing controls, and API-based posture management (SSPM). Employees frequently
adopt unvetted third-party SaaS applications ('Shadow IT') or grant broad OAuth API tokens (e.g., full mailbox access, drive read/write)
to untrusted third-party integrations, creating invisible conduits for data harvesting and persistent account takeover.
This checklist establishes verifiable technical security requirements and assessment procedures for governing enterprise SaaS
security across cloud providers and identity platforms. It covers SaaS asset discovery (CASB), enterprise Single Sign-On (SSO)
federation, OAuth consent governance, data loss prevention (DLP) for external sharing, account takeover (ATO) detection, centralized
SaaS audit log streaming, and automated employee offboarding (SCIM).

## 2. Scope

**In scope**

- Enterprise SaaS application discovery and Shadow IT governance via Cloud Access Security Brokers (CASBs) and identity logs.
- Centralized identity federation (SAML 2.0 / OpenID Connect) and elimination of unmanaged local SaaS credentials.
- Third-party SaaS OAuth application integrations, user consent policies, and API permission scoping.
- SaaS Data Loss Prevention (DLP), anonymous file sharing link prohibition, and tenant boundary governance.
- Cross-SaaS behavioral threat detection, impossible travel analysis, and Account Takeover (ATO) protection.
- SaaS audit log ingestion (M365 Unified Audit Log, Google Workspace Reports API, Salesforce Event Monitoring) into enterprise SIEM.
- Vendor risk assessment attestation (SOC 2 Type II, ISO 27001) and automated user lifecycle de-provisioning via SCIM.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Enterprise SaaS security operationalizes governance through five strategic control layers:

1. **Centralized Identity and Conditional Access:** All SaaS applications authenticate exclusively via enterprise Single Sign-On (SSO)
   backed by phishing-resistant MFA (FIDO2) and device compliance checks. Standalone local user accounts and passwords are prohibited.
2. **Strict OAuth Consent Governance:** End-users are blocked from self-consenting to third-party OAuth applications requesting sensitive
   API scopes (e.g., `Mail.ReadWrite`, `Files.ReadWrite.All`). All third-party integrations require formal security admin review.
3. **Automated User Lifecycle Deprovisioning (SCIM):** System for Cross-domain Identity Management (SCIM 2.0) protocols automatically
   provision, update, and de-provision user accounts in SaaS apps upon status changes in the central IdP, preventing orphaned accounts.
4. **Data Sharing Boundaries and DLP:** SaaS file-sharing policies prohibit public, anonymous link creation (`Anyone with the link`).
   DLP engines inspect uploaded files, quarantining or masking sensitive PII, financial data, and credentials.
5. **Centralized Audit Telemetry:** High-fidelity SaaS activity logs stream to enterprise SIEM to enable detection of anomalous
   download spikes, suspicious OAuth token grants, and cross-platform credential abuse.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating SaaS security MUST:

1. **Audit IdP Application Registrations:** Query the enterprise IdP (Microsoft Entra ID, Okta, Google Workspace) to confirm that 100%
   of corporate SaaS apps enforce SSO with conditional access policies.
2. **Inspect Third-Party OAuth App Consents:** Review registered OAuth enterprise applications to verify that user consent is disabled
   for sensitive scopes and that admin consent workflows are active.
3. **Verify File Sharing Policies:** Audit tenant sharing configurations in OneDrive, SharePoint, Google Drive, and Box to verify that
   anonymous external sharing links are disabled.
4. **Inspect Automated SCIM Deprovisioning:** Test automated de-provisioning flows to confirm that disabling an identity in the IdP
   immediately revokes active sessions and deletes/suspends accounts in connected SaaS apps within 60 seconds.
5. **Verify SaaS SIEM Ingestion:** Confirm that SaaS management and data audit streams are actively ingested into the SIEM and that
   anomalous user behavior alerts are operational.
6. **Review Vendor SOC 2 Attestations:** Inspect third-party vendor SOC 2 Type II compliance reports and ISO 27001 certificates for
   all critical SaaS providers.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-SAAS-001 SaaS Application Inventory, Discovery, and Shadow IT Governance

- **Requirement:** Organizations MUST deploy continuous SaaS discovery and Cloud Access Security Broker (CASB) tooling (e.g., Microsoft
  Defender for Cloud Apps, Netskope, Cloudflare Zero Trust, Google Cloud Access Context Manager) integrated with endpoint DNS/proxy
  telemetry and identity logs. The discovery engine MUST: (1) continuously inventory all cloud SaaS applications accessed by corporate
  endpoints and identities; (2) score SaaS applications against standardized risk indices (data residency, SOC 2 status, encryption);
  (3) classify applications into `Sanctioned`, `Monitored`, or `Unsanctioned` categories; and (4) automatically block network traffic
  and credential entry to unsanctioned high-risk SaaS platforms.
- **Security Objective:** Eliminate unmanaged Shadow IT, identify unauthorized cloud storage and collaboration tools, and enforce
  enterprise data boundary governance across all endpoint SaaS access.
- **Risk:** Unmonitored Shadow IT allows employees to upload proprietary company code, customer PII, and financial reports to unvetted
  consumer SaaS platforms that lack enterprise data protection guarantees.
- **Applicability:** All enterprise managed endpoints, corporate identity accounts, and cloud egress proxies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Microsoft Defender for Cloud Apps or CASB console, inspect the Cloud Discovery dashboard.
  2. Verify that endpoint log collectors and identity logs continuously populate discovered SaaS application inventories.
  3. Verify that discovered applications are categorized and scored against organizational risk metrics.
  4. In Microsoft Entra ID or Google Workspace, inspect connected applications:
     `az ad sp list --all` and inspect enterprise application service principals or admin console app lists.
  5. Verify that unsanctioned cloud storage applications (e.g., unauthorized personal drives) are enforced as blocked via endpoint agents.
- **Expected Result:** CASB catalogs 100% of discovered SaaS apps; high-risk unsanctioned applications are blocked from corporate access.
- **Evidence:** Cloud Discovery application risk reports, CASB policy manifests, and unsanctioned application blocking audit logs.
- **Remediation:** Deploy CASB endpoint integration; configure automatic blocking of unsanctioned SaaS domains via secure web gateway;
  establish formal application vetting and onboarding processes.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, CM-8, AC-2, SA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SAAS-002 Enterprise Single Sign-On (SSO) and Centralized Identity Federation

- **Requirement:** All SaaS applications containing enterprise data, source code, or business communications MUST authenticate users
  exclusively via centralized enterprise Single Sign-On (SSO) federated through SAML 2.0 or OpenID Connect (OIDC). SaaS configurations
  MUST: (1) disable direct username/password authentication in the SaaS application ('bypass login'); (2) mandate phishing-resistant
  Multi-Factor Authentication (FIDO2 / WebAuthn) enforced by the enterprise IdP; (3) apply Conditional Access policies evaluating
  device compliance, user risk, and trusted IP boundaries; and (4) prohibit shared or un-federated local administrator accounts.
- **Security Objective:** Centralize authentication, credential management, and MFA enforcement, ensuring that revoked corporate
  identities immediately lose access across all connected SaaS applications.
- **Risk:** Permitting standalone local credentials in SaaS platforms allows departed employees to retain backdoor access, bypasses
  MFA enforcement, and leaves accounts vulnerable to password spray and credential stuffing.
- **Applicability:** All corporate SaaS platforms, productivity suites, CRM tools, and cloud developer platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect enterprise IdP application portal (Entra ID, Okta, Google Workspace); verify that all corporate SaaS apps use SAML/OIDC.
  2. In Entra ID, query enterprise applications: `az ad sp list` and verify SAML signing certificate status.
  3. Inspect Conditional Access policies; confirm that all SaaS applications require MFA and compliant device posture.
  4. Attempt direct login to SaaS platforms (e.g., Salesforce, Slack, GitHub) using an email and password; verify direct login is
     disabled and redirects to enterprise IdP.
  5. Audit local user directories within target SaaS applications; confirm zero local non-federated active accounts.
- **Expected Result:** 100% of SaaS applications authenticate via enterprise IdP SSO; direct local password authentication is blocked.
- **Evidence:** Enterprise application federation configurations, Conditional Access policy export manifests, and SSO redirection tests.
- **Remediation:** Enforce SAML/OIDC SSO across all SaaS platforms; configure 'Strict SSO' disabling local passwords; enforce MFA via
  enterprise IdP Conditional Access policies.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SAAS-003 Third-Party SaaS OAuth App Permissions and API Token Scoping

- **Requirement:** Organizations MUST enforce strict governance over third-party OAuth applications, service principals, and API tokens
  integrated with cloud tenants and SaaS suites. Tenant configurations MUST: (1) disable end-user consent for third-party OAuth apps
  requesting data access; (2) implement an automated admin consent workflow requiring security review prior to granting API permissions;
  (3) strictly prohibit high-risk API scopes (e.g., `Mail.ReadWrite`, `Files.ReadWrite.All`, `offline_access`) unless accompanied by
  executive security approval; and (4) conduct quarterly audits to revoke inactive or unneeded OAuth app permissions.
- **Security Objective:** Prevent malicious or over-privileged third-party OAuth applications from harvesting sensitive emails, documents,
  and directory data through illicit consent grant attacks.
- **Risk:** Illicit OAuth consent grants allow malicious actors to maintain persistent API access to user mailboxes and cloud files
  even after password resets and MFA resets, completely evading traditional perimeter controls.
- **Applicability:** All Microsoft 365, Google Workspace, Slack, GitHub, and Salesforce tenant OAuth configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Microsoft Entra ID, inspect user consent settings via Microsoft Graph PowerShell:
     `Get-MgPolicyAuthorizationPolicy`.
  2. Verify that `permissionGrantPolicyIdsAssignedToDefaultUserRole` blocks user consent for third-party apps.
  3. Verify that Admin Consent Request workflow is enabled: `az ad sp list` and check pending consent requests.
  4. In Google Workspace, verify API controls: inspect `App Access Control` and confirm third-party app access is restricted.
  5. Query active OAuth app grants across the tenant; identify any app possessing full read/write directory, email, or drive permissions.
  6. Confirm that all authorized third-party applications have documented business justification and annual review approvals.
- **Expected Result:** End-user consent is disabled; admin consent workflow is active; high-risk OAuth grants are audited and restricted.
- **Evidence:** IdP authorization policy exports, OAuth app permission inventory reports, and admin consent approval logs.
- **Remediation:** Disable user consent immediately; revoke permissions for unused or suspicious third-party OAuth applications;
  establish an admin consent review board for requested integrations.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, SA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SAAS-004 SaaS Data Loss Prevention (DLP) and File Sharing Governance

- **Requirement:** Organizations MUST enforce Data Loss Prevention (DLP) policies and external sharing restrictions across all enterprise
  SaaS file storage, collaboration, and email platforms (e.g., SharePoint, OneDrive, Google Drive, Box, Slack, Exchange Online). SaaS
  sharing configurations MUST: (1) prohibit anonymous or unauthenticated public sharing links (`Anyone with the link` / public web links);
  (2) require authentication and time-bound expiration (maximum 30 days) on external guest sharing links; (3) restrict external sharing
  to an approved domain allowlist; and (4) deploy automated DLP scanners inspecting documents for sensitive PII, PCI, and source code,
  blocking unencrypted external transmission.
- **Security Objective:** Prevent unintentional or unauthorized leakage of confidential enterprise data, customer records, and source
  code via permissive SaaS sharing links.
- **Risk:** Enabling anonymous public sharing links allows confidential documents to be accessed, indexed by search engines, or forwarded
  indefinitely without auditability or access revocation.
- **Applicability:** All cloud collaboration suites, file storage repositories, and enterprise messaging systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Microsoft 365, inspect SharePoint and OneDrive sharing settings:
     `Get-SPOTenant` and verify `SharingCapability` is `ExternalUserSharingOnly` (prohibiting `Anyone`).
  2. Verify that `DefaultSharingLinkType` is `Internal` and external guest link expiration is enforced (<= 30 days).
  3. In Google Workspace, inspect Drive sharing settings: confirm external sharing requires recipient login and public links are disabled.
  4. In Slack, verify shared channels and Slack Connect settings; confirm external channels require administrative approval.
  5. Inspect active DLP policies in Microsoft Purview or Google Workspace DLP;
     confirm rules block external transmission of PII and credentials.
- **Expected Result:** Anonymous public sharing links are disabled tenant-wide; DLP actively blocks unauthorized sensitive data sharing.
- **Evidence:** Tenant sharing configuration property exports, DLP policy rule definitions, and blocked sharing attempt incident logs.
- **Remediation:** Disable anonymous sharing across all SaaS suites; enforce authentication on external guest links; activate DLP
  inspection policies with automated block and user notification actions.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SAAS-005 Cross-SaaS Threat Detection and Account Takeover (ATO) Protection

- **Requirement:** Security operations MUST monitor SaaS identity and behavioral telemetry for signs of account compromise, credential
  theft, and insider threat activity across all corporate SaaS platforms. Behavioral analytics engines (e.g., Microsoft Defender for Cloud
  Apps, Entra ID Protection, Okta ThreatInsight) MUST: (1) detect anomalous sign-in events—including impossible travel, anonymous IP/VPN
  access, unfamiliar sign-in properties, and password spray patterns; (2) detect post-compromise activity, including suspicious email
  inbox forwarding rules, mass file downloads, and bulk OAuth consents; and (3) enforce automated risk-based remediation, terminating
  active sessions and requiring password resets upon detection of High user risk.
- **Security Objective:** Rapidly detect and contain Account Takeover (ATO) attacks across the enterprise SaaS footprint before adversaries
  can exfiltrate sensitive mailboxes or documents.
- **Risk:** Attackers obtaining compromised SaaS credentials establish hidden inbox forwarding rules to snoop on executive correspondence
  and execute Business Email Compromise (BEC) wire fraud undetected for months.
- **Applicability:** All corporate identity accounts, email tenants, and cloud SaaS collaboration platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Microsoft Entra ID Protection, inspect risk detections via Microsoft Graph PowerShell:
     `Get-MgRiskDetection -Filter "RiskLevel eq 'high'"`.
  2. Verify that User Risk and Sign-in Risk conditional access policies enforce MFA or session revocation on Medium and High risk.
  3. In Microsoft 365 Exchange Online, audit mailbox forwarding rules:
     `Get-Mailbox | Get-InboxRule` and flag any rule forwarding emails to external domains.
  4. In Google Workspace, inspect suspicious login and alert rules in the Admin Console Security Center.
  5. Verify that high-risk user detection alerts route directly to the 24/7 SOC with automated incident ticket generation.
- **Expected Result:** Behavioral analytics detects anomalous sign-ins; automated remediation revokes sessions upon high risk; external
  inbox forwarding is blocked.
- **Evidence:** Risk detection configuration manifests, inbox forwarding audit reports, and SOC alert integration transcripts.
- **Remediation:** Deploy risk-based Conditional Access policies; disable auto-forwarding to external domains tenant-wide; configure
  automated user session revocation handlers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SI-4, IR-4, AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SAAS-006 SaaS Audit Log Ingestion and Centralized SIEM Forwarding

- **Requirement:** Organizations MUST continuously ingest audit logs and administrative telemetry from all mission-critical SaaS platforms
  (e.g., Microsoft 365 Unified Audit Log, Google Workspace Reports API, Salesforce Event Monitoring, GitHub Enterprise Audit Log, Slack
  Discovery API) into the enterprise SIEM. Ingested log streams MUST: (1) capture administrative changes, user authentication events,
  privilege escalations, document access/sharing events, and API key generations; (2) be transmitted over encrypted API pipelines with
  dedicated service principal credentials; (3) be retained in immutable security storage for at least 365 days; and (4) be correlated
  against endpoint and IaaS cloud telemetry.
- **Security Objective:** Provide unified cross-platform forensic visibility, allowing security analysts to trace attacker activity
  transitioning between SaaS collaboration suites, endpoint machines, and cloud infrastructure.
- **Risk:** Isolating SaaS audit logs within vendor administrative portals creates forensic blind spots, preventing investigators from
  correlating a phishing email in M365 with credential abuse in AWS or Azure.
- **Applicability:** All mission-critical SaaS platforms and centralized SIEM data pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM data connectors (e.g., Microsoft Sentinel Data Connectors, Splunk Add-on for Microsoft Office 365).
  2. Verify that active data connectors exist for M365, Google Workspace, GitHub Enterprise, and Salesforce.
  3. In Microsoft 365, confirm Unified Audit Logging is enabled: `Get-AdminAuditLogConfig` confirms `UnifiedAuditLogIngestionEnabled: true`.
  4. Verify that log ingestion lag between SaaS API generation and SIEM indexing does not exceed 15 minutes.
  5. Query the central SIEM for recent SaaS administrative actions; confirm search results display user, source IP, and operation details.
- **Expected Result:** 100% of critical SaaS platforms stream audit logs to the central SIEM with verified continuous ingestion.
- **Evidence:** SIEM data connector status reports, API ingestion health metrics, and sample cross-platform query results.
- **Remediation:** Enable Unified Audit Logging in all SaaS tenants; deploy managed API connectors to forward SaaS events to the
  central SIEM; configure alerts for connector disconnects.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-6, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-SAAS-007 SaaS Vendor Security Assessment and Decommissioning Offboarding

- **Requirement:** Organizations MUST maintain a formal security review, continuous compliance monitoring, and automated offboarding
  lifecycle for all third-party SaaS vendors. SaaS governance MUST: (1) require annual inspection of independent third-party audit
  reports (SOC 2 Type II with zero material exceptions, ISO 27001 certificates); (2) verify data residency, sub-processor lists, and
  encryption key ownership; (3) implement automated user lifecycle de-provisioning using SCIM (System for Cross-domain Identity
  Management) or automated IdP API triggers; and (4) enforce contractual data deletion and sanitization verification upon SaaS contract
  termination or application decommissioning.
- **Security Objective:** Mitigate third-party supply chain risk and guarantee that departing personnel and terminated SaaS relationships
  result in complete, verified revocation of corporate data access.
- **Risk:** Failure to automate SaaS de-provisioning results in orphaned accounts retained by ex-employees, while neglecting vendor
  audits exposes enterprise data to compromised third-party SaaS infrastructure.
- **Applicability:** All enterprise SaaS procurement, vendor risk assessments, and identity lifecycle de-provisioning workflows.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the enterprise Vendor Risk Management (VRM) registry; confirm active SOC 2 Type II reports for all tier-1 SaaS providers.
  2. In the enterprise IdP, verify SCIM automated provisioning configurations:
     `az ad sp list` and check synchronization status for enterprise SaaS applications.
  3. Perform an authorized offboarding test: disable a test user account in the enterprise IdP.
  4. Verify that the test user's active session is terminated and account is suspended/deleted in all connected SaaS apps within 60 seconds.
  5. Review SaaS contract termination checklists; confirm documented attestation of cryptographic data sanitization from former vendors.
- **Expected Result:** All SaaS vendors undergo annual SOC 2 review; SCIM automatically de-provisions accounts within 60 seconds of exit.
- **Evidence:** Vendor SOC 2 evaluation reports, SCIM synchronization logs, and automated offboarding test verification records.
- **Remediation:** Configure SCIM provisioning on all supported SaaS enterprise apps; establish automated alerting for SCIM synchronization
  failures; require SOC 2 Type II attestation in vendor procurement contracts.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SA-9, PS-4, AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-SAAS-001 | SaaS Application Inventory, Discovery, and Shadow IT Governance | Required | NOT-TESTED | | | | |
| CLD-SAAS-002 | Enterprise Single Sign-On (SSO) and Centralized Identity Federation | Required | NOT-TESTED | | | | |
| CLD-SAAS-003 | Third-Party SaaS OAuth App Permissions and API Token Scoping | Required | NOT-TESTED | | | | |
| CLD-SAAS-004 | SaaS Data Loss Prevention (DLP) and File Sharing Governance | Required | NOT-TESTED | | | | |
| CLD-SAAS-005 | Cross-SaaS Threat Detection and Account Takeover (ATO) Protection | Required | NOT-TESTED | | | | |
| CLD-SAAS-006 | SaaS Audit Log Ingestion and Centralized SIEM Forwarding | Required | NOT-TESTED | | | | |
| CLD-SAAS-007 | SaaS Vendor Security Assessment and Decommissioning Offboarding | Required | NOT-TESTED | | | | |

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

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
