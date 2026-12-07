# Service Accounts Checklist

## Metadata

- **Checklist ID:** IAM-SERVICE
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise directories, PAM vaults, batch jobs, integration connectors, and database services
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Service accounts are non-interactive accounts owned and operated by engineering or operations teams for legacy
integrations, scheduled batch automation, database connectors, or vendor appliances that cannot yet authenticate via
federated workload identities. Unlike ephemeral machine identities, service accounts frequently possess long-lived
credentials and broad functional access, making them prime targets for credential harvesting and lateral movement when
uninventoried, shared interactively, or over-privileged.

This checklist specifies controls for authoritative ownership, interactive logon prohibition, secret vaulting and
rotation, least-privilege and network scoping, segregated behavioral auditing, and periodic revalidation aligned with
NIST SP 800-53 Rev. 5, OWASP ASVS v5.0.0, OWASP Cheat Sheet Series, and CIS Controls v8.1.

## 2. Scope

**In scope**

- Named Team Ownership and Authoritative Inventory for Service Accounts (`IAM-SERVICE-001`)
- Prohibition of Interactive Console Logon for Service Accounts (`IAM-SERVICE-002`)
- Automated Credential Vaulting and Scheduled Secret Rotation for Service Accounts (`IAM-SERVICE-003`)
- Least-Privilege Permission Scoping and Network Origin Restrictions (`IAM-SERVICE-004`)
- Segregated Behavioral Auditing and Anomaly Detection for Service Accounts (`IAM-SERVICE-005`)
- Periodic Service Account Revalidation and Decommissioning Workflow (`IAM-SERVICE-006`)

**Out of scope**

- Ephemeral workload credentials, OIDC federation, and SPIFFE/mTLS machine identities (see
  [Machine Identities](machine-identities.md))
- Human interactive administrative elevation and break-glass accounts (see
  [Privileged Access Management](privileged-access-management.md))
- Cryptographic secret storage mechanics (see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-SERVICE-001 through IAM-SERVICE-006:** Apply across all enterprise directories (Active Directory, Entra ID,
  Okta), databases, SaaS integration accounts, and automation platforms maintaining team-owned service accounts.
- Where workloads have migrated completely to federated workload identities (IRSA, Managed Identity, SPIFFE), legacy
  service account controls still govern any residual non-federated accounts.

## 4. Prerequisites

- **Access required:** Read-only access to the service account registry/CMDB, Active Directory/IdP service account OUs,
  PAM vault secret policies, and SIEM service-account log streams.
- **Permissions:** Security Reader, Directory Reader, and PAM Auditor read-only access.
- **Preparation:** Obtain the authoritative service account inventory and list of scheduled automation or vendor
  integrations relying on static credentials.
- **Authorisation:** Verification must be performed with written authorization of the identity and service owners
  without disclosing raw secret values or interrupting live automation jobs.

### Verification safety

- Directory queries, GPO inspection, vault rotation policy checks, and SIEM log reviews are passive read-only tasks.
- Do NOT trigger unscheduled live credential rotation or disable active service accounts during business hours without
  a coordinated change window; test interactive logon denial against dedicated staging service accounts.

## 5. Security Checklist

### IAM-SERVICE-001 Named Team Ownership and Authoritative Inventory for Service Accounts

- **Requirement:** Every non-interactive service account across directories, cloud tenants, databases, and SaaS
  platforms MUST be recorded in an authoritative inventory linked to a named owning team, an accountable technical
  custodian (primary and backup), a documented business purpose, and an explicit deprecation or review date. Unowned or
  undocumented service accounts MUST be quarantined and investigated.
- **Security Objective:** Maintain complete lifecycle accountability so no unmonitored or abandoned service credential
  persists after team reorganizations or system retirements.
- **Risk:** Unowned service accounts survive for years with elevated permissions because operators fear disabling an
  unknown account, creating permanent stealth backdoors for attackers.
- **Applicability:** All Active Directory, cloud IdP, database, and SaaS service accounts.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query directory service account Organizational Units (OUs), group-managed service accounts (gMSA), and service
     principal directories to enumerate all non-human accounts:

     ```powershell
     Get-ADServiceAccount -Filter * -Properties Description,ManagedBy |
       Select-Object Name,Enabled,ManagedBy,Description
     ```

  2. Cross-reference enumerated accounts against the CMDB/IGA service account registry to verify each entry has an
     active owning team, valid custodian (active employee), and documented purpose.
  3. Identify any service accounts whose listed owner has left the organization or lacks a valid registry entry.
- **Expected Result:** 100% of active service accounts map to an authoritative registry record with active owning team
  and accountable custodian metadata.
- **Evidence:** Directory service account export, CMDB ownership cross-reference report, and orphaned-owner check
  output.
- **Remediation:** Assign active team ownership and backup custodians to every valid service account, migrate registry
  metadata into IGA ownership tracking, and quarantine unowned dormant service accounts.
- **References:** NIST SP 800-53 Rev. 5, AC-2, IA-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.1, 5.5 — <https://www.cisecurity.org/controls>

### IAM-SERVICE-002 Prohibition of Interactive Console Logon for Service Accounts

- **Requirement:** Service accounts MUST be technically blocked from interactive human login pathways—including console
  logon, interactive SSH, RDP, web SSO portals, and mailbox access. Human operators MUST authenticate with personal
  accounts or PAM elevation rather than logging in interactively as a service account.
- **Security Objective:** Prevent service accounts from functioning as unattributable shared human logins or bypassing
  human MFA requirements.
- **Risk:** Allowing interactive console or SSH login with service account credentials bypasses individual accountability
  and exposes systems to credential theft when operators share passwords.
- **Applicability:** All enterprise service accounts across AD, Linux/Windows hosts, cloud consoles, and SaaS apps.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Windows Group Policy Objects (`SeDenyInteractiveLogonRight`, `SeDenyRemoteInteractiveLogonRight`), PAM
     policies, and IdP Conditional Access rules targeting service account groups:

     ```powershell
     Get-MgIdentityConditionalAccessPolicy -All |
       Where-Object { $_.DisplayName -match 'Service' -and $_.GrantControls.BuiltInControls -contains 'block' } |
       Select-Object DisplayName,State
     ```

  2. Inspect Linux `/etc/passwd` and SSH configurations on production hosts to confirm non-human service accounts use
     `/usr/sbin/nologin` or `/bin/false` and are excluded from `AllowUsers`/`AllowGroups`.
  3. Query SIEM authentication logs over the past 30 days for any interactive logon types (`LogonType 2` or `10`, SSH
     TTY, or web portal sign-in) involving service accounts.
- **Expected Result:** Interactive logon rights are technically denied for all service accounts, and SIEM telemetry
  confirms zero interactive human sessions under service principals.
- **Evidence:** GPO/Conditional Access block policy exports, host shell/SSH configuration audit, and 30-day SIEM query
  result.
- **Remediation:** Apply `Deny log on locally` and `Deny log on through Remote Desktop Services` GPOs, set non-login
  shells on POSIX hosts, block interactive SSO via Conditional Access, and migrate operators to personal PAM logins.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 5.5 — <https://www.cisecurity.org/controls>

### IAM-SERVICE-003 Automated Credential Vaulting and Scheduled Secret Rotation for Service Accounts

- **Requirement:** Service account passwords, API keys, and tokens MUST be stored exclusively in an enterprise secret
  manager or PAM vault (never hardcoded in source code, scripts, or plaintext config files) and MUST undergo automated
  rotation on a defined cadence (<=90 days, or <=30 days for privileged service accounts) using dual-secret overlap or
  gMSA-style automatic management.
- **Security Objective:** Eliminate static credential exposure and limit the lifetime of any potentially leaked service
  account secret.
- **Risk:** Long-lived unrotated service account passwords embedded in config files or repositories remain exploitable
  indefinitely after a single backup leak or developer offboarding.
- **Applicability:** All service accounts requiring static secrets, passwords, or long-lived API keys.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query PAM vault and directory credential-age attributes (`PasswordLastSet`, secret rotation metadata) to identify
     any active service account credentials exceeding rotation thresholds:

     ```powershell
     $cutoff = (Get-Date).AddDays(-90)
     Get-ADUser -Filter "ServicePrincipalName -like '*' -and Enabled -eq $true" `
       -Properties PasswordLastSet |
       Where-Object { $_.PasswordLastSet -lt $cutoff } |
       Select-Object SamAccountName,PasswordLastSet
     ```

  2. Verify automated vault rotation jobs (or AD gMSA 30-day automatic password management) run successfully without
     manual password copying.
  3. Inspect application deployment pipelines and secrets-scanning logs to verify service secrets are fetched at runtime
     from the vault rather than committed to repositories.
- **Expected Result:** All active service account secrets are vaulted, automated rotation succeeds within policy age
  limits, and zero static credentials appear in code or configuration repositories.
- **Evidence:** Credential age audit output, PAM vault rotation job status logs, and secret-scanner compliance report.
- **Remediation:** Onboard unvaulted service accounts into enterprise PAM/vault automated rotation, convert Windows
  service accounts to gMSA, and migrate legacy integrations toward short-lived federated machine identities.
- **References:** NIST SP 800-53 Rev. 5, IA-5, IA-5(1) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>;
  CIS Controls v8.1, Safeguard 5.5 — <https://www.cisecurity.org/controls>

### IAM-SERVICE-004 Least-Privilege Permission Scoping and Network Origin Restrictions

- **Requirement:** Service accounts MUST be granted only the minimum API, database, and directory permissions required
  for their specific integration function (never broad Domain Admin, subscription Owner, or database superuser roles).
  Authentication MUST be restricted by source IP, VPC/subnet, or designated host allowlists wherever supported.
- **Security Objective:** Bound the blast radius of a compromised service credential to its specific application scope
  and approved host network.
- **Risk:** Over-privileged service accounts running with domain-wide or unrestricted network access allow attackers
  extracting one application secret to pivot freely from any internet host.
- **Applicability:** All service accounts across directories, databases, APIs, and third-party SaaS integrations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit role and group memberships of all active service accounts to confirm zero membership in Tier-0 admin groups
     (e.g., Domain Admins, Global Administrator, `sysadmin`) unless strictly required and approved by PAM exception.
  2. Inspect Conditional Access location/IP restrictions, database `pg_hba.conf`/host bindings, or SaaS API token IP
     allowlists to verify service accounts authenticate only from approved server CIDRs or private endpoints.
  3. Sample three service account permission sets and confirm entitlements align narrowly with documented APIs or tables.
- **Expected Result:** Service accounts possess strictly minimal task-scoped entitlements and reject authentication
  originating outside authorized host networks or private endpoints.
- **Evidence:** Service account privilege-audit report, network/IP restriction policy exports, and sampled scope review.
- **Remediation:** Strip excessive administrative roles from service accounts, split shared multi-purpose service
  accounts into single-function accounts, and enforce strict source-network allowlists.
- **References:** NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V8.2.1 — <https://asvs.owasp.org/>

### IAM-SERVICE-005 Segregated Behavioral Auditing and Anomaly Detection for Service Accounts

- **Requirement:** Authentication and privilege-use events for service accounts MUST be logged separately from human
  user dashboards with baselines defining expected source hosts, target systems, and execution windows. Security
  monitoring MUST alert immediately on anomalous behavior such as logins from unexpected IP addresses, interactive
  attempts, or privilege changes.
- **Security Objective:** Enable rapid detection of stolen service account credentials being abused outside legitimate
  automation workflows.
- **Risk:** High-volume legitimate automation noise hides malicious usage when service account logs are unmonitored or
  blended indiscriminately with human traffic.
- **Applicability:** All production SIEM detection pipelines and directory/cloud service account telemetry streams.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify SIEM log ingestion covers service account sign-ins, Kerberos TGS/AS requests, API key usage, and vault
     secret retrievals.
  2. Inspect active SIEM correlation rules to confirm dedicated behavioral rules detect off-host service account logins,
     new source-IP anomalies, interactive logon attempts, and credential-modification events.
  3. Review recent alert test records or incident queue samples to confirm service-account anomaly alerts route to SOC
     triage with owning-team escalation metadata.
- **Expected Result:** Service account telemetry is captured completely, baselined per account, and wired to automated
  anomaly detections in the SIEM.
- **Evidence:** SIEM correlation rule definitions, service-account baseline inventory, and recent alert verification log.
- **Remediation:** Deploy dedicated SIEM analytics for non-human service account behavioral anomalies, tag service
  accounts in SIEM identity lookup tables, and alert on unexpected host or interactive activity.
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 8.2, 8.5 — <https://www.cisecurity.org/controls>

### IAM-SERVICE-006 Periodic Service Account Revalidation and Decommissioning Workflow

- **Requirement:** Owning teams MUST revalidate the ongoing business necessity, permissions, and custodian assignment of
  each service account at least semiannually (quarterly for privileged service accounts). Service accounts linked to
  retired systems or failing revalidation MUST be disabled and decommissioned following a staged disable-then-delete
  grace period.
- **Security Objective:** Continuously prune obsolete service accounts before they become forgotten technical debt and
  security liabilities.
- **Risk:** Unreviewed legacy service accounts persist indefinitely after application migrations, accumulating exposure
  without active maintenance or security oversight.
- **Applicability:** All enterprise service account governance workflows and owning engineering/operations teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect IGA service-account revalidation campaign records from the preceding 6–12 months to verify 100% coverage of
     active service accounts.
  2. Verify custodian sign-off records confirm both continued necessity and appropriateness of assigned permissions and
     network restrictions.
  3. Trace at least two service accounts marked as unneeded or unused during recent campaigns to confirm staged
     disablement and eventual deletion occurred within SLA.
- **Expected Result:** Periodic revalidation campaigns execute on schedule with attributable custodian sign-offs, and
  unneeded accounts are systematically disabled and removed.
- **Evidence:** Service account recertification campaign completion export and decommissioning ticket trail.
- **Remediation:** Establish quarterly/semiannual service account certification campaigns in the IGA platform and enforce
  automated staging-disablement workflows for uncertified or retired accounts.
- **References:** NIST SP 800-53 Rev. 5, AC-2(3), AC-2(7) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.3, 5.5 — <https://www.cisecurity.org/controls>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-SERVICE-001 | Named Team Ownership and Authoritative Inventory for Service Accounts | Required | `NOT-TESTED` | | | | |
| IAM-SERVICE-002 | Prohibition of Interactive Console Logon for Service Accounts | Required | `NOT-TESTED` | | | | |
| IAM-SERVICE-003 | Automated Credential Vaulting and Scheduled Secret Rotation for Service Accounts | Required | `NOT-TESTED` | | | | |
| IAM-SERVICE-004 | Least-Privilege Permission Scoping and Network Origin Restrictions | Required | `NOT-TESTED` | | | | |
| IAM-SERVICE-005 | Segregated Behavioral Auditing and Anomaly Detection for Service Accounts | Recommended | `NOT-TESTED` | | | | |
| IAM-SERVICE-006 | Periodic Service Account Revalidation and Decommissioning Workflow | Recommended | `NOT-TESTED` | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
