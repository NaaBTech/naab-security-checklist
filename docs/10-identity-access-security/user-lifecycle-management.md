# User Lifecycle Management Checklist

## Metadata

- **Checklist ID:** IAM-LIFECYCLE
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** HRIS/IGA platforms, enterprise directories, SCIM-integrated SaaS apps, and contractor portals
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

User Lifecycle Management (Joiner-Mover-Leaver, or JML) ensures digital identities and entitlements track actual
organizational status from pre-hire onboarding through internal role transfers to termination. Manual ticketing,
disconnected SaaS apps, unmonitored guest accounts, and role-transfer privilege accumulation leave departed personnel,
former contractors, and dormant identities holding active access to sensitive corporate systems.

This checklist specifies automated JML provisioning, timely offboarding and session revocation, dormant account
suspension, external guest governance, mover entitlement cleanup, and SCIM reconciliation controls aligned with NIST SP
800-53 Rev. 5, NIST SP 800-63-4, OWASP ASVS v5.0.0, and CIS Controls v8.1.

## 2. Scope

**In scope**

- Joiner-Mover-Leaver Automation Integrated with HR Authoritative Sources (`IAM-LIFECYCLE-001`)
- Same-Day Account Disabling and Active Session Termination on Offboarding (`IAM-LIFECYCLE-002`)
- Automated Dormant Account Detection and Stale Identity Suspension (`IAM-LIFECYCLE-003`)
- Identity Proofing and Entitlement Scoping for External Contractors and Guests (`IAM-LIFECYCLE-004`)
- Role Transfer Entitlement Cleanup to Prevent Privilege Accumulation (`IAM-LIFECYCLE-005`)
- Standardized SCIM Provisioning and Reconciliation Drift Detection (`IAM-LIFECYCLE-006`)

**Out of scope**

- Periodic access certification campaigns (see [Access Reviews](access-reviews.md))
- Non-interactive team-owned service account lifecycles (see [Service Accounts](service-accounts.md))
- Workload and machine credential lifecycles (see [Machine Identities](machine-identities.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-LIFECYCLE-001, IAM-LIFECYCLE-002, IAM-LIFECYCLE-003:** Mandatory across all enterprise workforce directories,
  HRIS-integrated IGA platforms, and corporate IdPs.
- **IAM-LIFECYCLE-004:** Applies wherever external contractors, vendors, partners, or B2B guests receive directory or
  application access.
- **IAM-LIFECYCLE-005, IAM-LIFECYCLE-006:** Apply across enterprise Identity Governance and Administration (IGA)
  pipelines and SaaS/internal applications supporting automated user provisioning.

## 4. Prerequisites

- **Access required:** Read-only access to IdP user directories, HRIS-to-IdP provisioning logs, SCIM application
  connectors, guest/B2B entitlement management policies, and recent offboarding ticket samples.
- **Permissions:** Security Reader, Identity Governance Reader, and HRIS/IGA connector audit read access.
- **Preparation:** Obtain a sanitized sample of Joiner, Mover, and Leaver events from the preceding 90 days alongside the
  SaaS application inventory.
- **Authorisation:** Verification must be performed with written authorization of the identity and HR-IT platform owners,
  respecting employee privacy controls over HR records.

### Verification safety

- Provisioning log inspections, directory staleness queries, and HR-to-IdP timestamp comparisons are passive read-only
  operations.
- Do NOT trigger live deprovisioning workflows against active employee accounts during testing; test JML pipeline
  mechanics only with synthetic staging identities.

## 5. Security Checklist

### IAM-LIFECYCLE-001 Joiner-Mover-Leaver Automation Integrated with HR Authoritative Sources

- **Requirement:** Workforce identity creation, attribute updates, and termination workflows MUST be driven
  automatically from an authoritative Human Resources Information System (HRIS) or vendor management system into the
  enterprise IdP. Manual ad-hoc account creation outside the authoritative source workflow MUST be prohibited for
  standard employees and contractors.
- **Security Objective:** Maintain an accurate, timely, single source of employment state governing every digital
  workforce identity.
- **Risk:** Disconnecting identity lifecycle events from HR records leads to premature account creation, delayed
  deprovisioning on termination, and phantom accounts with no active employment record.
- **Applicability:** All enterprise workforce directories, IGA workflows, and HR-connected IdPs.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect HR-driven inbound provisioning connectors (e.g., Workday/SuccessFactors to Entra ID or Okta) to verify
     automated sync schedules, active status, and error alerting.
  2. Query the IdP for active non-break-glass, non-service human accounts lacking an authoritative employee/worker ID
     attribute:

     ```powershell
     Get-MgUser -Filter "userType eq 'Member' and accountEnabled eq true" -Property UserPrincipalName,EmployeeId |
       Where-Object { -not $_.EmployeeId } | Select-Object UserPrincipalName
     ```

  3. Trace a sample of recent Joiner, Mover, and Leaver HR records to confirm corresponding IdP attribute and lifecycle
     transitions occurred automatically.
- **Expected Result:** HRIS provisioning runs continuously with zero unmonitored failures, and active workforce members
  map cleanly to authoritative HR worker records.
- **Evidence:** HRIS provisioning connector status export, orphaned-employeeId query output, and sanitized JML trace
  records.
- **Remediation:** Enable automated HRIS-to-IdP inbound provisioning, reconcile active accounts missing worker IDs, and
  enforce policy blocking manual creation of standard employee identities.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-2(3), PS-4, PS-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.3, 6.2 — <https://www.cisecurity.org/controls>

### IAM-LIFECYCLE-002 Same-Day Account Disabling and Active Session Termination on Offboarding

- **Requirement:** Upon employment or contract termination, the IdP account and downstream connected applications MUST be
  disabled automatically—immediately (<=1 hour) for involuntary terminations and no later than end of business day on
  the effective termination date for voluntary departures. Offboarding automation MUST simultaneously revoke all active
  SSO refresh tokens, session cookies, VPN access, and personal API tokens.
- **Security Objective:** Eliminate post-termination access windows before departed personnel can exfiltrate data or
  alter systems.
- **Risk:** Departed employees or disgruntled contractors retain active OAuth refresh tokens, cloud sessions, or SaaS
  access for days or weeks when offboarding relies on manual emails or leaves session tokens valid until expiry.
- **Applicability:** All employee, contractor, and vendor identities across the enterprise IdP and connected systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Cross-reference a sample of HR terminations from the past 90 days against IdP audit logs to compare HR effective
     termination timestamp with `Disable account` and `Revoke-MgUserSignInSession` event timestamps.
  2. Query the IdP for any enabled user accounts whose `EmployeeLeaveDateTime` has passed:

     ```powershell
     $now = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
     Get-MgUser -Filter "accountEnabled eq true" -Property UserPrincipalName,EmployeeLeaveDateTime |
       Where-Object { $_.EmployeeLeaveDateTime -and $_.EmployeeLeaveDateTime -lt $now }
     ```

  3. Verify offboarding workflows explicitly invoke token/session revocation, device wipe/quarantine, and SSH/PAT key
     invalidation across source-control and cloud platforms.
- **Expected Result:** Terminated accounts are disabled within policy SLAs with zero overdue active leaver accounts,
  and all active refresh tokens and sessions are revoked concurrently.
- **Evidence:** Leaver timestamp comparison sample, zero-overdue-leaver query output, and offboarding orchestration
  playbook showing session revocation steps.
- **Remediation:** Automate immediate offboarding triggers from HR termination events, add API calls revoking active
  sessions and PATs/SSH keys, and configure alerts for any overdue leaver state.
- **References:** OWASP ASVS v5.0.0-V7.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-2, PS-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.3, 6.2 — <https://www.cisecurity.org/controls>

### IAM-LIFECYCLE-003 Automated Dormant Account Detection and Stale Identity Suspension

- **Requirement:** Enterprise directories and applications MUST continuously track last interactive authentication
  timestamps and automatically disable or suspend dormant human accounts exceeding defined inactivity thresholds (e.g.,
  45–90 days for employees, 30–60 days for external guests), excluding approved leave-of-absence and break-glass
  accounts.
- **Security Objective:** Shrink the dormant identity attack surface available to password spraying, phishing, or legacy
  credential abuse.
- **Risk:** Unused accounts belonging to seasonal contractors, forgotten test users, or overlooked leavers often carry
  legacy entitlements and weaker enrollment posture, offering stealthy footholds for attackers.
- **Applicability:** All enterprise directories, cloud IAM accounts, VPN platforms, and standalone applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the IdP for enabled user accounts with `SignInActivity.LastSignInDateTime` older than the organization's
     dormancy threshold (e.g., 90 days) or never signed in after initial grace period:

     ```powershell
     $cutoff = (Get-Date).AddDays(-90).ToString("yyyy-MM-ddTHH:mm:ssZ")
     Get-MgUser -Filter "accountEnabled eq true" -Property UserPrincipalName,CreatedDateTime,SignInActivity |
       Where-Object { $_.SignInActivity.LastSignInDateTime -lt $cutoff } |
       Select-Object UserPrincipalName,@{N='LastSignIn';E={$_.SignInActivity.LastSignInDateTime}}
     ```

  2. Verify automated workflow policies notify managers and suspend dormant accounts upon threshold breach.
  3. Confirm documented exclusions exist solely for approved extended leave or monitored break-glass identities.
- **Expected Result:** Automated dormancy detection runs continuously, and zero unapproved enabled human accounts remain
  inactive beyond the policy threshold.
- **Evidence:** Dormant-account query report, automated suspension workflow configuration, and approved leave/break-glass
  exception list.
- **Remediation:** Deploy scheduled dormancy-sweeping automation to disable inactive accounts after advance owner
  notification, and purge orphaned identities after the retention window.
- **References:** NIST SP 800-53 Rev. 5, AC-2(3) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 5.3 — <https://www.cisecurity.org/controls>

### IAM-LIFECYCLE-004 Identity Proofing and Entitlement Scoping for External Contractors and Guests

- **Requirement:** External contractors, vendors, and B2B guest accounts MUST undergo identity proofing commensurate
  with access risk prior to activation, MUST be assigned an accountable internal business sponsor, MUST carry an
  explicit account expiration date (maximum 180–365 days subject to renewal), and MUST be excluded from broad
  "All Employees" default access groups.
- **Security Objective:** Maintain strict accountability, time boundaries, and minimal exposure for external identities
  outside direct HR employment control.
- **Risk:** External guests added casually to broad internal collaboration spaces or left active indefinitely after
  project completion create persistent third-party data exfiltration paths.
- **Applicability:** All B2B guest accounts, vendor portals, external contractor directories, and collaboration tenants.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query the IdP for all enabled guest or external accounts lacking an assigned internal sponsor or expiration
     lifecycle policy:

     ```powershell
     Get-MgUser -Filter "userType eq 'Guest' and accountEnabled eq true" `
       -Property UserPrincipalName,CreationType,ExternalUserState |
       Select-Object UserPrincipalName,CreationType,ExternalUserState
     ```

  2. Inspect IdP entitlement management / guest access packages to verify time-bound expiration, renewal approval, and
     isolation from internal-only groups (`All Users` vs `All Members`).
  3. Review onboarding documentation to confirm contractor identity proofing verification occurs before credential
     issuance.
- **Expected Result:** All external accounts have verified identity proofing, an active internal sponsor, automatic
  expiration, and strict isolation from internal default access groups.
- **Evidence:** Guest inventory export, entitlement expiration policy configuration, and contractor onboarding SOP.
- **Remediation:** Migrate guest invitations into time-bounded entitlement packages requiring internal sponsorship, audit
  dynamic groups to exclude `userType eq 'Guest'`, and enforce external guest access reviews.
- **References:** NIST SP 800-63-4 — <https://csrc.nist.gov/pubs/sp/800/63/4/final>;
  NIST SP 800-53 Rev. 5, AC-2, AC-20, PS-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.1, 6.1 — <https://www.cisecurity.org/controls>

### IAM-LIFECYCLE-005 Role Transfer Entitlement Cleanup to Prevent Privilege Accumulation

- **Requirement:** When a user transfers departments, teams, or job functions (Mover event), identity governance rules
  MUST automatically remove previous role-specific group memberships and application entitlements—or trigger an immediate
  micro-certification—so historical permissions do not accumulate across roles over time.
- **Security Objective:** Prevent longitudinal "privilege creep" as employees move between projects and business units.
- **Risk:** Employees who rotate across finance, engineering, and support roles accumulate cumulative entitlements
  violating least privilege and Segregation of Duties.
- **Applicability:** Enterprise IGA platforms, dynamic RBAC attribute-driven groups, and internal engineering teams.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IGA Mover rules and dynamic directory group membership queries (department/title/cost-center attributes) to
     confirm prior group memberships are dynamically revoked upon attribute change.
  2. Sample five employees who changed departments or roles within the last 6 months and audit their current group and
     application entitlements against their new role baseline.
  3. Verify non-dynamic role-transfer assignments trigger automated manager review or removal within SLA.
- **Expected Result:** Role transfers dynamically remove obsolete role entitlements or trigger immediate recertification,
  preventing cumulative privilege accumulation.
- **Evidence:** Dynamic group membership rules, IGA mover workflow definition, and five-user role-transfer audit sample.
- **Remediation:** Replace static group assignments with HR-attribute-driven dynamic groups or role-based birthright
  policies, and automate micro-certifications on HR department/manager changes.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6(7), PS-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>

### IAM-LIFECYCLE-006 Standardized SCIM Provisioning and Reconciliation Drift Detection

- **Requirement:** Enterprise SaaS and custom applications SHOULD automate user provisioning and deprovisioning via
  SCIM 2.0 (or equivalent signed directory sync) integrated with the enterprise IdP. Automated reconciliation jobs MUST
  run regularly to detect and alert on drift—such as active application accounts lacking a corresponding active IdP
  identity.
- **Security Objective:** Eliminate manual provisioning lag and ensure downstream application account state stays
  synchronized with the central IdP.
- **Risk:** Relying solely on JIT SSO creation without SCIM deprovisioning leaves downstream accounts, API tokens, and
  licenses active after a user is disabled in the central IdP.
- **Applicability:** Enterprise SaaS integrations, IGA connectors, and internal multi-app ecosystems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inventory Tier-1 and Tier-2 SaaS applications and verify SCIM 2.0 provisioning status and synchronization health:

     ```powershell
     Get-MgServicePrincipal -All | Where-Object { $_.Tags -contains 'WindowsAzureActiveDirectoryIntegratedApp' } |
       Select-Object DisplayName,AppId | Select-Object -First 25
     ```

  2. Inspect IGA reconciliation logs across connected applications to confirm scheduled drift detection compares
     application user rosters against active IdP principals.
  3. Verify orphaned application accounts flagged by reconciliation trigger automated disablement or tracked remediation
     tickets within SLA.
- **Expected Result:** Critical SaaS apps enforce SCIM 2.0 lifecycle sync, and scheduled reconciliation jobs detect and
  remediate orphaned downstream accounts.
- **Evidence:** SCIM provisioning health report, IGA reconciliation drift log sample, and SaaS integration matrix.
- **Remediation:** Enable SCIM 2.0 connectors for supported SaaS applications, implement scheduled API reconciliation
  scripts for legacy apps lacking SCIM, and disable unmatched downstream accounts.
- **References:** NIST SP 800-53 Rev. 5, AC-2(4), CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.1, 5.3 — <https://www.cisecurity.org/controls>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-LIFECYCLE-001 | Joiner-Mover-Leaver Automation Integrated with HR Authoritative Sources | Required | `NOT-TESTED` | | | | |
| IAM-LIFECYCLE-002 | Same-Day Account Disabling and Active Session Termination on Offboarding | Required | `NOT-TESTED` | | | | |
| IAM-LIFECYCLE-003 | Automated Dormant Account Detection and Stale Identity Suspension | Required | `NOT-TESTED` | | | | |
| IAM-LIFECYCLE-004 | Identity Proofing and Entitlement Scoping for External Contractors and Guests | Required | `NOT-TESTED` | | | | |
| IAM-LIFECYCLE-005 | Role Transfer Entitlement Cleanup to Prevent Privilege Accumulation | Recommended | `NOT-TESTED` | | | | |
| IAM-LIFECYCLE-006 | Standardized SCIM Provisioning and Reconciliation Drift Detection | Recommended | `NOT-TESTED` | | | | |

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
- NIST SP 800-63-4 Digital Identity Guidelines (4) — <https://csrc.nist.gov/pubs/sp/800/63/4/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
