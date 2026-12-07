# Privileged Access Management Checklist

## Metadata

- **Checklist ID:** IAM-PAM
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise identity providers, cloud control planes, bastion tiers, PAM vaults, and Tier-0 systems
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Privileged Access Management (PAM) governs administrative identities capable of altering security policies, provisioning
accounts, modifying production infrastructure, or accessing sensitive repositories. Standing administrative privileges
attached to everyday user accounts turn routine endpoint phishing or browser compromise into full-domain takeover.

This checklist establishes verifiable controls for account separation, Just-in-Time (JIT) privilege elevation, hardened
administrative planes, session brokering and recording, break-glass vaulting, and dual-control approvals aligned with
NIST SP 800-53 Rev. 5, NIST SP 800-207, OWASP ASVS v5.0.0, and CIS Controls v8.1.

## 2. Scope

**In scope**

- Separation of Dedicated Administrative Accounts from Standard Daily Identities (`IAM-PAM-001`)
- Just-in-Time Privilege Elevation and Zero Standing Administrative Access (`IAM-PAM-002`)
- Privileged Access Workstation Hardening and Administrative Plane Isolation (`IAM-PAM-003`)
- Privileged Session Proxying, Recording, and Ephemeral Credential Brokering (`IAM-PAM-004`)
- Break-Glass Emergency Account Vaulting and Immediate Alerting Controls (`IAM-PAM-005`)
- Dual-Control Approval Workflows for High-Impact Privileged Actions (`IAM-PAM-006`)

**Out of scope**

- Phishing-resistant MFA enrollment mechanics (see
  [Multi-Factor Authentication](multi-factor-authentication.md))
- RBAC role matrix design and SoD modeling (see [Role-Based Access Control](role-based-access-control.md))
- Non-interactive team-owned service accounts (see [Service Accounts](service-accounts.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-PAM-001, IAM-PAM-002, IAM-PAM-005:** Mandatory across all enterprise IdPs, cloud control planes, domain
  controllers, and production infrastructure management planes.
- **IAM-PAM-003, IAM-PAM-004:** Apply to Tier-0 identity/cloud administrators, database administrators, and production
  infrastructure operators accessing sensitive consoles or shells.
- **IAM-PAM-006:** Applies to high-impact Tier-0 operations (root key custody, IdP federation trust edits, production
  destruction, and security policy overrides).

## 4. Prerequisites

- **Access required:** Read-only access to IdP Privileged Identity Management (PIM) schedules, PAM vault configurations,
  Conditional Access device policies, and break-glass alert rules.
- **Permissions:** Security Reader, Privileged Role Reader, or PAM auditor read-only role.
- **Preparation:** Obtain the Tier-0/Tier-1 administrative role inventory, PAM vault architecture diagram, and
  emergency break-glass standard operating procedure.
- **Authorisation:** Verification must be conducted with written authorization of the identity and platform owners and
  must not modify active privileged assignments or trigger emergency lockouts.

### Verification safety

- Role assignment queries, PIM schedule inspections, and PAM policy exports are passive read-only operations.
- Testing JIT approval rejection or break-glass alerting MUST be scheduled in a coordinated window or staging tenant
  so incident responders do not mistake tests for an active Tier-0 breach.

## 5. Security Checklist

### IAM-PAM-001 Separation of Dedicated Administrative Accounts from Standard Daily Identities

- **Requirement:** Administrative personnel MUST use dedicated, distinct privileged accounts for system administration
  and MUST NOT hold standing or activatable administrative privileges on the standard user accounts used for daily
  email, messaging, and general web browsing. Dedicated administrative accounts MUST be blocked from receiving external
  email and general productivity tooling.
- **Security Objective:** Isolate high-privilege credentials from common phishing, malicious attachments, and
  browser-based attack surfaces.
- **Risk:** Compromising a single daily-driver workstation or email session grants attackers immediate administrative
  control over identity directories and production cloud tenants.
- **Applicability:** All Tier-0, Tier-1, cloud, network, and application administrators.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query IdP directory role assignments and eligible PIM roles, cross-referencing assigned principals against active
     mailboxes and productivity licenses:

     ```powershell
     Get-MgRoleManagementDirectoryRoleAssignment -All |
       ForEach-Object {
         $u = Get-MgUser -UserId $_.PrincipalId -ErrorAction SilentlyContinue `
           -Property UserPrincipalName,AssignedLicenses
         if ($u) { [pscustomobject]@{ UPN = $u.UserPrincipalName; RoleId = $_.RoleDefinitionId; Licenses = $u.AssignedLicenses.Count } }
       }
     ```

  2. Verify dedicated admin accounts follow explicit naming/OU boundaries and have email/Exchange mailboxes disabled.
  3. Confirm zero standard user accounts with active email licenses hold Tier-0 or cloud administrator roles.
- **Expected Result:** Administrative privileges reside solely on dedicated, non-mail-enabled admin accounts; standard
  daily user accounts possess zero administrative assignments.
- **Evidence:** Directory role-to-license cross-reference report and Conditional Access / mailbox restriction policy
  export.
- **Remediation:** Provision dedicated administrative accounts without productivity licenses, migrate all privileged
  role memberships away from daily accounts, and disable email routing for admin identities.
- **References:** NIST SP 800-53 Rev. 5, AC-5, AC-6(2) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 5.4 — <https://www.cisecurity.org/controls>;
  OWASP ASVS v5.0.0-V8.4.2 — <https://asvs.owasp.org/>

### IAM-PAM-002 Just-in-Time Privilege Elevation and Zero Standing Administrative Access

- **Requirement:** Standing permanent assignments to privileged roles (such as Global Administrator, Domain Admin,
  AWS AdministratorAccess, or Kubernetes `cluster-admin`) MUST be eliminated in favor of Just-in-Time (JIT) elevation.
  Privilege activation MUST enforce time-bounded maximum durations (<=8 hours, <=2 hours for Tier-0), mandatory business
  justification or ticket reference, MFA re-verification, and explicit peer/manager approval for high-impact roles.
- **Security Objective:** Shrink the window of active privileged exposure and enforce accountable per-task elevation.
- **Risk:** Standing privileges give malware or stolen session tokens continuous, unmonitored administrative reach
  24 hours a day without triggering elevation workflows or approval checks.
- **Applicability:** All cloud IAM roles, IdP directory roles, Kubernetes cluster roles, and production database admins.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query IdP Privileged Identity Management (PIM) and cloud IAM role assignments to identify any permanent `Active`
     privileged assignments outside documented break-glass accounts:

     ```powershell
     Get-MgRoleManagementDirectoryRoleAssignmentScheduleInstance -All |
       Select-Object PrincipalId,RoleDefinitionId,AssignmentType,EndDateTime
     ```

  2. Inspect PIM role policy settings to confirm maximum activation duration, MFA enforcement, ticket/justification
     requirement, and peer approval settings for Tier-0 roles.
  3. In AWS or GCP, inspect IAM Identity Center / PAM entitlement policies to confirm administrative permission sets
     require explicit time-bound elevation rather than standing attachment.
- **Expected Result:** Zero non-break-glass accounts hold standing permanent administrative assignments; all elevations
  are time-bound, MFA-gated, justified, and logged.
- **Evidence:** PIM assignment schedule export, role elevation policy settings, and sample elevation approval logs.
- **Remediation:** Convert all active privileged assignments to PIM/PAM eligible bindings, configure time limits and
  approval gates per tier, and remove standing administrative group memberships.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6(1), AC-6(5) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>

### IAM-PAM-003 Privileged Access Workstation Hardening and Administrative Plane Isolation

- **Requirement:** Tier-0 identity, cloud, and security-plane administration MUST occur exclusively from hardened
  Privileged Access Workstations (PAWs) or isolated administrative jump environments. Administrative interfaces MUST
  enforce device compliance, Endpoint Detection and Response (EDR) health, hardware-backed device identity, and
  isolation from internet browsing and untrusted networks rather than relying on IP allowlists alone.
- **Security Objective:** Prevent credential theft, token extraction, and session hijacking from compromised general-use
  developer or corporate laptops.
- **Risk:** Performing Tier-0 administration from standard workstations exposes active admin tokens to infostealers,
  browser extensions, and lateral movement from general corporate networks.
- **Applicability:** Tier-0 identity administrators, cloud organization admins, security platform admins, and Tier-0 ops.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect Conditional Access policies guarding administrative portals (`Microsoft Azure Management`, IdP admin
     consoles, PAM portals) to verify device-compliance and PAW/compliant-device filters are enforced:

     ```powershell
     Get-MgIdentityConditionalAccessPolicy -All |
       Where-Object { $_.Conditions.Applications.IncludeApplications -match '797f4846|admin' } |
       Select-Object DisplayName,State,GrantControls,Conditions
     ```

  2. Verify PAW device configuration baselines (no local admin rights for daily use, strict application allowlisting,
     outbound internet restricted to management endpoints, disk encryption, and active EDR).
  3. Confirm network-layer IP allowlists are paired with device and identity posture verification rather than acting as
     the sole authorization check.
- **Expected Result:** Tier-0 administrative portals reject sign-ins from unmanaged or non-PAW endpoints; PAWs enforce
  application allowlisting and network isolation.
- **Evidence:** Conditional Access device-filter policy export, PAW hardening baseline report, and negative test log from
  an unmanaged device.
- **Remediation:** Deploy dedicated PAWs or locked-down VDI admin enclaves, bind administrative Conditional Access
  policies to compliant PAW device attributes, and block direct admin portal access from standard endpoints.
- **References:** OWASP ASVS v5.0.0-V8.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-6, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### IAM-PAM-004 Privileged Session Proxying, Recording, and Ephemeral Credential Brokering

- **Requirement:** Administrative access to production servers, databases, and network appliances SHOULD be brokered
  through a PAM session proxy that injects ephemeral or vaulted credentials without exposing raw secrets to the
  operator. Full session telemetry—including shell commands, SSH/RDP transcripts, and target system attribution—MUST be
  recorded to immutable, tamper-evident storage.
- **Security Objective:** Eliminate static credential exposure to human operators and provide complete forensic
  traceability for privileged sessions.
- **Risk:** Allowing administrators to retrieve plaintext root/DB passwords or connect directly without session capture
  enables undetected credential copying and leaves blind spots during incident investigation.
- **Applicability:** Production SSH/RDP bastions, database admin consoles, network device management, and PAM vaults.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review PAM vault and bastion configurations to verify credential check-out / injection operates transparently
     without displaying plaintext secrets for routine Tier-1/Tier-2 operations.
  2. Inspect PAM session-recording policies and verify active capture of SSH keystrokes, database queries, and RDP
     visual recordings exported to write-once/append-only SIEM or archive storage.
  3. Verify operators cannot SSH/RDP directly to production hosts bypassing the PAM proxy or bastion security group.
- **Expected Result:** Privileged server and database sessions traverse the PAM proxy with ephemeral or hidden
  credentials and complete tamper-evident session recordings.
- **Evidence:** PAM proxy/recording policy configuration, sample sanitized session transcript metadata, and firewall
  rule blocking direct admin ports.
- **Remediation:** Route all administrative SSH/RDP/DB protocols through a PAM session broker, disable plaintext secret
  reveal for standard operators, and restrict host firewall rules to accept admin traffic solely from PAM proxies.
- **References:** NIST SP 800-53 Rev. 5, AC-6(9), AU-2, AU-12, IA-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 8.5 — <https://www.cisecurity.org/controls>

### IAM-PAM-005 Break-Glass Emergency Account Vaulting and Immediate Alerting Controls

- **Requirement:** Organizations MUST maintain at least two dedicated emergency break-glass accounts in the IdP and
  root cloud accounts that are excluded from normal federation, Conditional Access, and MFA-service dependencies so
  administrators can recover from IdP or network outages. Break-glass accounts MUST use cloud-native usernames, long
  random passphrases paired with FIDO2 hardware keys split across physical safes under dual custody, and trigger
  real-time P1 security alerts upon any sign-in or modification attempt.
- **Security Objective:** Preserve emergency recovery capability during catastrophic IdP outages while detecting any
  unauthorized or unscheduled break-glass activation within minutes.
- **Risk:** Over-broad Conditional Access rules can lock all admins out during a federation outage, whereas unmonitored
  break-glass accounts excluded from MFA become stealthy attacker backdoors.
- **Applicability:** Enterprise IdPs, cloud organization root accounts, and critical standalone infrastructure.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Identify all documented break-glass accounts and verify they use non-federated cloud-native domains, are excluded
     from automated lifecycle suspension, and are registered with dedicated FIDO2 hardware keys:

     ```powershell
     Get-MgUserAuthenticationFido2Method -UserId <break-glass-user-id>
     ```

  2. Inspect SIEM and IdP monitoring rules to confirm high-priority alerting fires on any login attempt (success or
     failure) or credential change for break-glass principal IDs.
  3. Review physical custody logs and quarterly/semiannual break-glass test records verifying controlled validation
     without leaving stale sessions active.
- **Expected Result:** Break-glass accounts are protected by FIDO2 hardware keys under dual physical custody, exempt
  from federation lockouts, and monitored by immediate real-time P1 alerts.
- **Evidence:** Break-glass account FIDO2 method export, SIEM P1 alert rule definition, and latest controlled test log.
- **Remediation:** Provision two cloud-native break-glass accounts with split FIDO2 key custody in physical safes, wire
  immediate SIEM/pager alerts to any activity, and institute scheduled non-destructive testing.
- **References:** NIST SP 800-53 Rev. 5, AC-2(2), IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.4, 6.5 — <https://www.cisecurity.org/controls>

### IAM-PAM-006 Dual-Control Approval Workflows for High-Impact Privileged Actions

- **Requirement:** Destructive or irreversible Tier-0 operations—including modifying IdP federation trusts, deleting
  production databases or backups, rotating root KMS/CA keys, or disabling security controls—SHOULD enforce technical
  dual-control (two-person / M-of-N) authorization requiring independent verification before execution completes.
- **Security Objective:** Prevent single-point human error, rogue insider sabotage, or single compromised admin session
  impact across Tier-0 assets.
- **Risk:** A single compromised Tier-0 admin session or accidental command can wipe cloud accounts, alter SAML signing
  certificates, or delete immutable backups unilaterally.
- **Applicability:** Tier-0 identity infrastructure, production cloud organizations, KMS root operations, and backup
  vaults.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory Tier-0 destructive actions across cloud, IdP, KMS, and backup systems (e.g., AWS SCP edits, Azure
     resource locks/MFA delete, KMS key deletion, PAM vault policy edits).
  2. Verify technical multi-party approval gates (such as Multi-Party Authorization, quorum approvals, or GitOps
     protected-branch 2-approver rules with re-authentication) block unilateral execution.
  3. Review recent change logs for Tier-0 actions to confirm requester and approver identities were distinct.
- **Expected Result:** High-impact Tier-0 operations technically require independent second-party approval with fresh
  authentication before taking effect.
- **Evidence:** Multi-party approval policy configuration, protected environment approval logs, and separation-check
  sample.
- **Remediation:** Enable platform multi-party authorization and protected deployment environments requiring two distinct
  approvers, and prohibit self-approval across all Tier-0 workflows.
- **References:** NIST SP 800-53 Rev. 5, AC-5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V7.5.3 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-PAM-001 | Separation of Dedicated Administrative Accounts from Standard Daily Identities | Required | `NOT-TESTED` | | | | |
| IAM-PAM-002 | Just-in-Time Privilege Elevation and Zero Standing Administrative Access | Required | `NOT-TESTED` | | | | |
| IAM-PAM-003 | Privileged Access Workstation Hardening and Administrative Plane Isolation | Recommended | `NOT-TESTED` | | | | |
| IAM-PAM-004 | Privileged Session Proxying, Recording, and Ephemeral Credential Brokering | Recommended | `NOT-TESTED` | | | | |
| IAM-PAM-005 | Break-Glass Emergency Account Vaulting and Immediate Alerting Controls | Required | `NOT-TESTED` | | | | |
| IAM-PAM-006 | Dual-Control Approval Workflows for High-Impact Privileged Actions | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-207 Zero Trust Architecture — <https://csrc.nist.gov/pubs/sp/800/207/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
