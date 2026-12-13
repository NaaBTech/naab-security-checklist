# Cloud Identity and Access Management Security Checklist

## Metadata

- **Checklist ID:** CLD-IAM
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

In public cloud environments, Identity and Access Management (IAM) serves as the primary security perimeter. Traditional network
boundaries are insufficient to protect cloud APIs, managed object storage, and serverless functions where access decisions are
evaluated entirely via cryptographically signed API authorization tokens. Weak IAM architectures—including static credentials, standing
administrative rights, un-federated local users, and overly permissive policy assignments—represent the single largest attack vector in
modern cloud intrusions.
This checklist provides concrete, verifiable technical security requirements and assessment procedures for hardening cloud IAM. It
covers enterprise identity federation, phishing-resistant MFA, Workload Identity Federation for machine processes, least-privilege
RBAC scoping, Just-in-Time (JIT) privilege elevation, inactive credential decommissioning, and cross-account trust boundaries.

## 2. Scope

**In scope**

- Cloud identity governance across AWS (IAM, IAM Identity Center), Microsoft Azure (Microsoft Entra ID, Azure RBAC), and Google
  Cloud Platform (Cloud IAM, Workforce / Workload Identity Federation).
- Centralized enterprise Single Sign-On (SSO) federation and retirement of long-term static IAM users.
- Phishing-resistant multi-factor authentication (FIDO2 / WebAuthn) for console and CLI management sessions.
- Workload identity federation eliminating long-lived API keys for CI/CD pipelines, containers, and services.
- Granular, condition-bound least-privilege role policies and elimination of wildcard administrative grants.
- Just-in-Time (JIT) access workflows and Privileged Identity Management (PIM) approval automation.
- Automated dormant credential detection, key rotation, and account lifecycle management.
- External tenant and third-party SaaS cross-account role trust policy hardening.

**Out of scope**

- Host-level operating system user management is governed in Domain 03 (`SRV`).
- Application end-user authentication and session cookies are governed in Domain 04 (`WEB`) and Domain 05 (`API`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing cloud IAM requires mastering modern cloud identity primitives:

1. **Short-Lived Temporary Credentials:** Modern cloud security models eliminate static passwords and long-lived API secret keys.
   Instead, identities assume IAM roles via STS / OAuth / OIDC tokens that issue temporary session keys valid for minutes or hours,
   drastically limiting credential exposure windows.
2. **Workload Identity Federation:** Modern cloud platforms enable external workloads (e.g., GitHub Actions runners, Kubernetes pods)
   to exchange verifiable OIDC JSON Web Tokens for short-lived cloud credentials without ever storing cloud secrets on external servers.
3. **Preventative Trust Boundaries:** Confused Deputy attacks occur when a third-party service uses its own cloud credentials to access
   customer resources. Enforcing `ExternalId` parameters and organization-level conditions (`aws:PrincipalOrgID`) prevents cross-tenant
   impersonation.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Evaluating cloud IAM posture requires querying identity metadata and evaluating effective permissions:

1. **Static User Audit:** Query cloud APIs for IAM users with active passwords or access keys; verify count is zero in target accounts.
2. **MFA Verification:** Audit console login policies and verify enrollment in hardware security key MFA for privileged identities.
3. **Role Policy Analysis:** Inspect policy JSON documents for broad wildcards (`*`) and unconstrained `Resource: "*"` statements.
4. **Inactive Credential Review:** Scan credential report dates and last-used timestamps across all active IAM entities.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-IAM-001 Centralized Identity Federation and Elimination of Static IAM Users

- **Requirement:** Cloud environments MUST enforce centralized identity federation via SAML 2.0 or OpenID Connect (OIDC) integrated
  with the enterprise Identity Provider (IdP, e.g., Microsoft Entra ID, Okta). Local, long-term static IAM users with persistent console
  passwords or programmatic access key pairs MUST be prohibited in production and member cloud accounts. All human operators, developers,
  and administrators MUST authenticate through federated SSO sessions (e.g., AWS IAM Identity Center, Azure Entra ID, GCP Workforce
  Identity), receiving short-lived, temporary session credentials with a maximum session duration of 12 hours (default 1 hour).
- **Security Objective:** Centralize identity lifecycle governance, enforce immediate organizational account deprovisioning, and eliminate
  the risk of leaked static cloud credentials.
- **Risk:** Static IAM user access keys do not expire automatically; leaked keys stored in public code repositories, developer workstations,
  or build logs lead directly to catastrophic account compromise.
- **Applicability:** All human identities accessing cloud management consoles, CLIs, and APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, generate and retrieve the IAM credential report:
     `aws iam generate-credential-report` and `aws iam get-credential-report --output text --query "Content" | base64 -d`.
  2. Parse the report; verify that zero non-root IAM users exist with `password_enabled == true` or active `access_key_1_active == true`.
  3. Verify that human access routes exclusively through AWS IAM Identity Center (`aws sso`):
     `aws sso-admin list-instances`.
  4. In Azure, verify that all users are synchronized from Entra ID and no local guest accounts possess subscription owner rights.
  5. In GCP, verify Cloud Identity federation and confirm zero standalone service accounts or consumer Gmail addresses possess
     project roles.
- **Expected Result:** Zero static IAM users with active keys exist; all interactive human access utilizes enterprise federated SSO.
- **Evidence:** Credential report showing zero static users and IAM Identity Center directory integration status.
- **Remediation:** Disable and delete all static IAM user passwords and access keys; configure enterprise SSO federation using SAML 2.0
  or OIDC, and map corporate groups to permission sets.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP
  800-53 Rev. 5, AC-2, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; AWS Security
  Documentation — <https://docs.aws.amazon.com/security/>; Microsoft Azure Security Documentation —
  <https://learn.microsoft.com/en-us/azure/security/>; Google Cloud Security Documentation —
  <https://cloud.google.com/security/best-practices>

### CLD-IAM-002 Phishing-Resistant Multi-Factor Authentication (MFA) for Administrative Access

- **Requirement:** All interactive human access to cloud management consoles, CLIs, and API endpoints MUST mandate phishing-resistant
  Multi-Factor Authentication (FIDO2 / WebAuthn hardware security keys). Legacy, phishing-susceptible MFA methods (SMS, voice calls,
  unencrypted TOTP applications) SHOULD NOT be permitted for privileged administrative roles. Cloud root accounts (AWS Root Account,
  Azure Entra ID Global Administrator, GCP Organization Administrator) MUST enforce dedicated hardware security keys and be stored in
  an offline, physical break-glass security vault with dual-custody access procedures.
- **Security Objective:** Prevent credential compromise, session hijacking, and adversary-in-the-middle (AiTM) proxy phishing attacks
  against privileged cloud management interfaces.
- **Risk:** Adversaries utilizing reverse-proxy phishing kits (e.g., Evilginx) transparently capture passwords and session cookies from
  SMS or TOTP-based authentication, bypassing legacy MFA to take over cloud accounts.
- **Applicability:** All interactive human access, especially root and privileged cloud administrative identities.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Root account MFA status:
     `aws iam get-account-summary --query "SummaryMap.AccountMFAEnabled"` and verify value is `1`.
  2. Inspect virtual MFA devices on root: `aws iam list-virtual-mfa-devices`; confirm root uses a physical hardware device, not virtual.
  3. In AWS IAM Identity Center or Entra ID, verify Authentication Methods policy mandates FIDO2 / WebAuthn for administrative groups.
  4. In Azure, verify Conditional Access policies via Microsoft Graph PowerShell:
     `Get-MgIdentityConditionalAccessPolicy -All`
     and confirm policies enforce authentication strength requiring FIDO2 security keys for administrative portals.
  5. In GCP, verify 2-Step Verification policy in Google Workspace Admin Console; confirm enforcement is `Security Key only`.
- **Expected Result:** Root accounts and administrative roles mandate physical FIDO2/WebAuthn hardware security keys.
- **Evidence:** IAM account summary outputs, Conditional Access policy export, and break-glass safe access audit logs.
- **Remediation:** Enroll two physical FIDO2 security keys on the cloud root account, lock credentials in a secure safe, and enforce
  FIDO2 authentication strength in the enterprise IdP Conditional Access policy.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP
  800-53 Rev. 5, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; AWS Security Documentation —
  <https://docs.aws.amazon.com/security/>; Microsoft Azure Security Documentation —
  <https://learn.microsoft.com/en-us/azure/security/>; Google Cloud Security Documentation —
  <https://cloud.google.com/security/best-practices>

### CLD-IAM-003 Workload Identity Federation for Machine and Service Credentials

- **Requirement:** Machine workloads, microservices, containerized pods, and CI/CD automation pipelines accessing cloud APIs MUST
  authenticate using Workload Identity Federation (e.g., AWS IAM Roles for Service Accounts / IRSA, Azure Workload Identity, GCP Workload
  Identity Federation) or Cloud Managed Identities. Storing, embedding, or hardcoding long-lived cloud API credentials, access key IDs,
  or secret keys within application source code, configuration files, environment variables, or container images is strictly prohibited.
  External CI/CD systems (GitHub Actions, GitLab CI) MUST exchange short-lived OIDC tokens for temporary cloud session credentials.
- **Security Objective:** Eliminate static machine secrets across the software supply chain and establish cryptographically verified,
  ephemeral access tokens for automated workloads.
- **Risk:** Hardcoded API access keys embedded in application code or CI/CD pipelines are frequently leaked via repository commits, build
  logs, or compromised artifact registries, leading to catastrophic infrastructure takeovers.
- **Applicability:** All software workloads, serverless functions, container pods, and CI/CD pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect IAM role trust relationships for OpenID Connect providers:
     `aws iam list-open-id-connect-providers`.
  2. Inspect workload IAM roles: verify trust policies mandate `Federated` principal pointing to the OIDC provider (e.g., GitHub, EKS)
     with strict condition blocks matching `sub` (subject claim) and `aud` (audience).
  3. In Azure, query User-Assigned Managed Identities and Federated Identity Credentials:
     `az identity federated-credential list --resource-group <rg> --identity-name <name>`.
  4. In GCP, verify Workload Identity Pools and Providers:
     `gcloud iam workload-identity-pools list --location=global`.
  5. Scan application source code and CI/CD workflow YAMLs with static secret scanners (e.g., Gitleaks, TruffleHog);
     confirm zero static keys.
- **Expected Result:** Workloads use federated OIDC or managed identities; zero static API keys are detected in
  repositories or environments.
- **Evidence:** OIDC provider configuration listings, IAM role trust policy JSON files, and secret scanner clean execution reports.
- **Remediation:** Replace static access keys with OIDC workload identity federation in CI/CD pipelines, configure Managed Identities
  for VM/container workloads, and revoke all active static machine access keys.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP
  800-53 Rev. 5, AC-3, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; AWS Security
  Documentation — <https://docs.aws.amazon.com/security/>; Microsoft Azure Security Documentation —
  <https://learn.microsoft.com/en-us/azure/security/>; Google Cloud Security Documentation —
  <https://cloud.google.com/security/best-practices>

### CLD-IAM-004 Principle of Least Privilege and Role-Based Access Control (RBAC)

- **Requirement:** All cloud IAM roles, permission sets, and service identities MUST enforce the Principle of Least Privilege. Full
  administrative wildcard actions (`Action: "*"`) and unrestricted resource targets (`Resource: "*"`) MUST NOT be granted to application
  roles, service accounts, or regular development teams. IAM policies MUST define specific, necessary API actions (e.g., `s3:GetObject`),
  bind actions to explicit resource ARNs/URIs, and enforce contextual condition keys (e.g., `aws:PrincipalArn`, `aws:SourceVpc`,
  `aws:SecureTransport: true`, or IP subnet boundaries). Permissions boundary policies MUST be attached to developer roles to prevent
  privilege escalation.
- **Security Objective:** Restrict access rights to the absolute minimum necessary for legitimate workload operations, preventing
  lateral movement and unauthorized resource tampering upon credential compromise.
- **Risk:** Over-permissioned roles granting `*` permissions allow an attacker compromising a single web application or Lambda function
  to read all object storage buckets, create rogue administrator accounts, or wipe production databases.
- **Applicability:** All cloud IAM policies, permission sets, service accounts, and roles.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, scan attached IAM policies for wildcard actions and resources:
     `aws iam get-account-authorization-details --filter "Role"`.
  2. Parse role policy statements; flag any policy containing `"Action": "*"` or `"Resource": "*"` without strict condition blocks.
  3. Run AWS IAM Access Analyzer to identify unused permissions:
     `aws accessanalyzer list-analyzers`.
  4. In Azure, audit role assignments: `az role assignment list` and verify no unnecessary `Owner` assignments.
  5. In GCP, run IAM Recommender to identify over-privileged service accounts:
     `gcloud recommender recommendations list --recommender=google.iam.policy.Recommender --location=global`.
- **Expected Result:** Zero application or developer roles possess wildcard administrative privileges; IAM Access Analyzer
  flags no broad access.
- **Evidence:** IAM policy analysis reports, Access Analyzer findings, and role assignment audit transcripts.
- **Remediation:** Refactor broad wildcard policies into discrete, resource-scoped roles; attach IAM Permissions Boundaries restricting
  the maximum permissions developers can grant to new roles.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-IAM-005 Just-in-Time (JIT) Privilege Elevation and Privileged Access Management (PAM)

- **Requirement:** Permanent standing administrative privileges (e.g., billing, network routing changes, security policy modifications)
  MUST be prohibited for all human accounts. Organizations MUST enforce Just-in-Time (JIT) access elevation through Privileged Access
  Management (PAM) workflows (e.g., Microsoft Entra Privileged Identity Management / PIM, AWS IAM Identity Center temporary assignments,
  or GCP Privileged Access Manager). Elevated sessions MUST require: (1) documented business justification and change ticket reference;
  (2) multi-party peer approval for high-impact roles; (3) mandatory re-authentication via phishing-resistant MFA; and (4) automated session
  revocation with a maximum lifetime of 4 hours.
- **Security Objective:** Eliminate standing administrative privileges, ensuring that privileged access exists only during authorized,
  time-bound operational maintenance windows.
- **Risk:** Standing administrator rights provide permanent high-value targets for attackers; compromising a standing admin credential
  allows instant, unrestricted tenant compromise without triggering approval alarms.
- **Applicability:** All privileged cloud roles (e.g., cloud administrators, security leads, database administrators).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Azure, query Entra ID Privileged Identity Management (PIM) for active role assignments via Microsoft Graph PowerShell:
     `Get-MgRoleManagementDirectoryRoleAssignmentScheduleInstance -All`
  2. Verify that administrative roles (e.g., `Contributor`, `User Access Administrator`, `Global Administrator`) are configured as
     `Eligible` rather than `Active` (checking ARM `roleEligibilityScheduleInstances` for Azure RBAC and Graph
     `Get-MgRoleManagementDirectoryRoleEligibilityScheduleInstance` for Entra ID).
  3. In AWS IAM Identity Center, inspect permission set assignments; confirm that administrative access is assigned via
     time-bound JIT automation.
  4. In GCP, verify Privileged Access Manager entitlements:
     `gcloud pam entitlements list --folder=<folder-id> --location=global`.
  5. Review access request audit logs; confirm that elevation requests require explicit peer approval and automatically
     expire within 4 hours.
- **Expected Result:** Zero standing administrative permissions exist; all elevated roles are granted on an ephemeral JIT basis.
- **Evidence:** PIM / PAM configuration exports, elevation approval records, and role assignment query outputs.
- **Remediation:** Transition standing administrative assignments to eligible JIT assignments in Entra PIM, AWS Identity Center, or
  GCP PAM, mandating peer approval and 4-hour automatic expiration.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-IAM-006 Automated Inactive Credential Pruning and Access Key Lifecycle Management

- **Requirement:** Cloud platform security tooling MUST continuously inspect identity usage telemetry and automatically disable or prune
  dormant credentials. Any cloud account, IAM role, service account, or legacy access key that remains unused for 90 days MUST be
  automatically deactivated and scheduled for deletion after an additional 30 days of inactivity. Active machine credentials that cannot
  transition to workload identity federation MUST enforce automated cryptographic rotation every 90 days or less.
- **Security Objective:** Minimize the accumulation of orphaned and forgotten cloud access credentials, reducing the latent attack
  surface across enterprise cloud estates.
- **Risk:** Abandoned service accounts and dormant access keys retained from completed projects provide attackers with persistent,
  unmonitored backdoors that bypass modern authentication policies.
- **Applicability:** All cloud IAM users, roles, service accounts, and API access keys.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect access key last-used metadata from the credential report:
     `aws iam get-access-key-last-used --access-key-id <key-id>`.
  2. Query IAM roles: `aws iam get-role --role-name <name> --query "Role.RoleLastUsed"`; verify no active roles are unused > 90 days.
  3. In Azure, query Entra ID sign-in activity:
     `az ad user list` and filter by `signInActivity.lastSignInDateTime` exceeding 90 days.
  4. In GCP, inspect service account key creation and usage metrics:
     `gcloud iam service-accounts keys list --iam-account=<sa> --managed-by=user`.
  5. Confirm automated Lambda/EventBridge or Azure Function cleanup scripts deprovision accounts failing the 90-day threshold.
- **Expected Result:** Zero credentials or roles are active with > 90 days of inactivity; automated cleanup processes are operational.
- **Evidence:** Automated dormant identity audit reports and deactivation execution logs.
- **Remediation:** Deploy automated serverless cleanup functions (or native IAM analyzers) to deactivate identities dormant for > 90 days,
  and enforce 90-day key rotation schedules.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-IAM-007 Cross-Account and External Tenant Role Trust Boundary Enforcement

- **Requirement:** IAM role trust policies permitting cross-account or external third-party SaaS vendor access MUST enforce strict trust
  boundary conditions. Cross-account trust relationships MUST: (1) specify explicit, verified external account IDs (never wildcard
  `Principal: "*"`); (2) enforce an un-guessable, high-entropy `ExternalId` parameter (in AWS) to mitigate Confused Deputy attacks;
  (3) validate organization membership via `aws:PrincipalOrgID` or GCP organization resource constraints; and (4) require minimum
  privilege scoping on the assumed session. All cross-account roles MUST undergo semi-annual security re-certification.
- **Security Objective:** Prevent cross-tenant impersonation, unauthorized cross-account traversal, and exploitation of external SaaS
  integrations to breach customer cloud boundaries.
- **Risk:** Omitting `ExternalId` or using broad `Principal: "*"` in trust policies allows malicious third-party SaaS tenants to trick
  the vendor's service into accessing, exfiltrating, or modifying the organization's cloud resources.
- **Applicability:** All IAM roles with trust relationships extending outside the local cloud account.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query all IAM role trust policies:
     `aws iam get-account-authorization-details --filter "Role"`.
  2. Parse `AssumeRolePolicyDocument` across all roles; verify that any external account principal specifies `sts:ExternalId` in the
     `Condition` block.
  3. Verify that zero roles contain `"Principal": { "AWS": "*" }` without strict external conditions.
  4. In Azure, inspect Multi-Tenant Application registrations and Service Principal permissions:
     `az ad sp list --filter "appOwnerOrganizationId ne null"`.
  5. In GCP, inspect IAM policy bindings across projects; verify that external member identities belong exclusively
     to approved partner domains.
- **Expected Result:** All cross-account roles enforce explicit account scoping, `ExternalId` validation, and organizational conditions.
- **Evidence:** Role trust policy JSON documents demonstrating explicit `ExternalId` and `PrincipalOrgID` enforcement.
- **Remediation:** Update role trust policy documents to mandate `sts:ExternalId` for third-party integrations, restrict internal
  cross-account roles using `aws:PrincipalOrgID`, and remove all wildcard principal trusts.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-IAM-001 | Centralized Identity Federation and Elimination of Static IAM Users | Required | NOT-TESTED | | | | |
| CLD-IAM-002 | Phishing-Resistant Multi-Factor Authentication (MFA) for Administrative Access | Required | NOT-TESTED | | | | |
| CLD-IAM-003 | Workload Identity Federation for Machine and Service Credentials | Required | NOT-TESTED | | | | |
| CLD-IAM-004 | Principle of Least Privilege and Role-Based Access Control (RBAC) | Required | NOT-TESTED | | | | |
| CLD-IAM-005 | Just-in-Time (JIT) Privilege Elevation and Privileged Access Management (PAM) | Required | NOT-TESTED | | | | |
| CLD-IAM-006 | Automated Inactive Credential Pruning and Access Key Lifecycle Management | Required | NOT-TESTED | | | | |
| CLD-IAM-007 | Cross-Account and External Tenant Role Trust Boundary Enforcement | Required | NOT-TESTED | | | | |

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
