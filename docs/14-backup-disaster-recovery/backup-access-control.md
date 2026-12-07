# Backup Access Control Checklist

## Metadata

- **Checklist ID:** BDR-ACCESS
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Backup consoles, IAM/IdP realms, cloud backup vaults, PAM systems, and backup agent credentials
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

When backup platforms share authentication directories or administrative privileges with the production systems they protect, any domain
admin compromise simultaneously compromises the entire backup estate. Modern ransomware and insider attacks explicitly target backup
consoles first, using stolen production credentials to delete snapshots, shorten retention policies, or disable agents before
encrypting primary hosts.

This checklist establishes verifiable access control requirements for the backup plane: identity separation from production directories,
phishing-resistant MFA, least-privilege role separation, dual-authorization quorum for destructive actions, Just-in-Time elevation, and
least-privilege service account rotation.

## 2. Scope

**In scope**

- Identity plane separation for backup administrators (`BDR-ACCESS-001`)
- Phishing-resistant multi-factor authentication for backup consoles (`BDR-ACCESS-002`)
- Least-privilege separation of backup and workload roles (`BDR-ACCESS-003`)
- Dual-authorization quorum for destructive backup operations (`BDR-ACCESS-004`)
- Just-in-time privileged elevation for backup maintenance (`BDR-ACCESS-005`)
- Service account credential rotation and scope restriction (`BDR-ACCESS-006`)

**Out of scope**

- Network segmentation and OS hardening of backup appliances (see [Backup Security](backup-security.md)).
- WORM compliance locking and air-gapped vault mechanics (see [Immutable and Offline Backups](immutable-and-offline-backups.md)).
- Enterprise-wide workforce IAM architecture (see [10 · Identity & Access Management](../10-identity-access-security/index.md)).

## 3. Applicability

This checklist applies to every backup software console, cloud backup vault, snapshot management API, storage appliance UI, and backup
automation service account protecting production systems.

## 4. Prerequisites

- **Access required:** Read-only access to backup platform RBAC configs, IdP/directory authentication bindings, PAM workflows, cloud IAM
  policies, and service account inventories.
- **Permissions:** Security auditor or IAM reader permissions without ability to modify roles, MFA policies, or backup vault locks.
- **Preparation:** Obtain the list of all backup administrative accounts, service principals, and designated quorum approvers prior to
  testing.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the security and platform owners, and must
  not extend beyond the agreed scope.

### Verification safety

- Auditing IAM policies, directory bindings, MFA enforcement settings, PAM elevation logs, and service account scopes is passive and safe.
- Negative privilege tests (verifying workload admins cannot delete recovery points or bypass quorum approval) MUST be executed only with
  non-destructive test calls or in staging environments.

## 5. Security Checklist

### BDR-ACCESS-001 Identity Plane Separation for Backup Administrators

- **Requirement:** Backup management consoles, storage appliances, and recovery cloud accounts MUST authenticate administrative users via
  an isolated identity plane or dedicated administrative directory rather than trusting the primary production Active Directory or workload
  SSO realm.
- **Security Objective:** Prevent compromise of a production domain administrator or corporate SSO tenant from granting immediate
  administrative access to backup infrastructure.
- **Risk:** Domain-joining backup servers or federating backup vaults with production AD allows attackers who compromise a single Tier-0
  production account to authenticate directly to backup consoles and wipe recovery points.
- **Applicability:** All backup management servers, SAN/NAS backup targets, and cloud recovery accounts.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect authentication provider configurations on backup orchestrators, storage appliances, and recovery cloud accounts.
  2. Verify that backup servers are not domain-joined to the primary corporate Active Directory forest and do not accept standard
     production SSO assertions for admin roles.
  3. Confirm local or dedicated-IdP administrative accounts use unique credentials never reused in production environments.
- **Expected Result:** Backup control planes authenticate administrators exclusively against an isolated identity realm or dedicated local
  directory independent of production domains.
- **Evidence:** Authentication configuration exports, domain-membership checks (`realm list` or Windows `SystemInfo`), and recovery account
  IdP trust policies.
- **Remediation:** Unjoin backup appliances from production Active Directory, deploy an isolated backup identity realm or local PAM-managed
  accounts, and enforce separate credentials.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.AA-01 — <https://www.nist.gov/cyberframework>

### BDR-ACCESS-002 Phishing-Resistant Multi-Factor Authentication for Backup Consoles

- **Requirement:** Every interactive session to backup management consoles, storage appliance web UIs, CLI interfaces, and recovery cloud
  accounts MUST enforce phishing-resistant MFA (such as FIDO2/WebAuthn hardware tokens or smart cards), disallowing SMS or legacy one-time
  fallback bypasses.
- **Security Objective:** Block credential stuffing, password spraying, and adversary-in-the-middle phishing against high-value backup
  administrative accounts.
- **Risk:** Password-only or phishable MFA on backup consoles enables attackers using stolen credentials or session-hijacking proxies to
  take control of backup retention and deletion settings.
- **Applicability:** All human administrative and operator accounts accessing backup consoles or storage control planes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IdP Conditional Access or local MFA settings enforced on backup management UIs, SSH endpoints, and recovery cloud consoles.
  2. Verify that phishing-resistant methods (FIDO2/WebAuthn or certificate-based MFA) are mandatory with zero exemption groups for
     break-glass or legacy operators.
  3. Attempt an unauthenticated or password-only login test in a non-production session or check recent sign-in logs to confirm MFA
     enforcement on 100% of administrative sessions.
- **Expected Result:** Phishing-resistant MFA is enforced on every administrative login path to backup systems with zero unauthenticated or
  MFA-exempt sessions recorded.
- **Evidence:** IdP conditional access policy exports, backup appliance MFA settings, and recent sign-in audit logs showing FIDO2/WebAuthn
  factors.
- **Remediation:** Require hardware-backed FIDO2/WebAuthn MFA across all backup consoles and cloud recovery accounts and disable SMS,
  voice, and legacy protocol logins.
- **References:** NIST SP 800-53 Rev. 5, IA-2(1), IA-2(6), CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.5 — <https://www.cisecurity.org/controls>

### BDR-ACCESS-003 Least-Privilege Separation of Backup and Workload Roles

- **Requirement:** Primary system administrators, database administrators, and cloud workload engineers MUST NOT possess permissions to
  delete recovery points, purge backup repositories, shorten retention schedules, or disable backup vault locks.
- **Security Objective:** Enforce separation of duties so neither compromised workload credentials nor a single rogue operator can erase
  backups of systems they administer.
- **Risk:** Granting workload owners standing permissions to delete their own backups allows compromised app servers or cloud roles to
  destroy both live systems and their safety net.
- **Applicability:** All cloud IAM roles, local backup RBAC assignments, and storage appliance permissions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Dump IAM policies and RBAC role assignments covering backup vaults and repositories:

     ```bash
     aws iam get-account-authorization-details --filter Role Policy
     ```

  2. Search role permissions for destructive actions (`backup:DeleteRecoveryPoint`, `backup:DeleteBackupVault`, `s3:DeleteObjectVersion`,
     or appliance delete roles) assigned to workload admin groups.
  3. Confirm explicit deny statements or organizational SCPs prevent workload roles from modifying retention or deleting snapshots.
- **Expected Result:** Zero workload or application admin roles hold backup deletion or retention-reduction privileges; explicit deny
  guardrails block self-deletion.
- **Evidence:** IAM policy dumps, Service Control Policy (SCP) or Azure Policy exports, and backup console RBAC role matrices.
- **Remediation:** Remove backup deletion permissions from workload admin roles, enforce explicit organizational deny policies on backup
  vault modification, and split backup governance into a dedicated role.
- **References:** NIST SP 800-53 Rev. 5, AC-5, AC-6, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.AA-05 — <https://www.nist.gov/cyberframework>

### BDR-ACCESS-004 Dual-Authorization Quorum for Destructive Backup Operations

- **Requirement:** Critical and destructive backup operations—including manual recovery point deletion, retention policy shortening, vault
  unlocking, and encryption key destruction—MUST require multi-party quorum approval (at least two independent authorized principals).
- **Security Objective:** Ensure no single compromised administrator or malicious insider can unilaterally destroy backup assets or weaken
  retention protections.
- **Risk:** Without multi-party authorization, a single stolen backup administrator credential can wipe years of recovery points or
  schedule key destruction in minutes.
- **Applicability:** All enterprise backup consoles, cloud backup resource guards, and HSM/KMS key governance planes.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect platform dual-authorization settings (such as Azure Backup Resource Guard Multi-User Authorization, four-eyes approval in
     enterprise backup consoles, or KMS key deletion approval gates).
  2. Verify the list of authorized second-party approvers is distinct from the requesting operator population.
  3. Review audit logs of recent retention edits or deletions to confirm dual-person approval records exist for every executed action.
- **Expected Result:** Destructive backup actions cannot execute without explicit independent approval from a second designated authority.
- **Evidence:** Multi-user authorization configuration exports, approver roster separation matrix, and sample dual-approval audit logs.
- **Remediation:** Enable Multi-User Authorization / four-eyes approval workflows on backup platforms and require two-person sign-off in
  separate approval vaults for destructive changes.
- **References:** NIST SP 800-53 Rev. 5, AC-5, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-ACCESS-005 Just-in-Time Privileged Elevation for Backup Maintenance

- **Requirement:** Standing administrative privileges on backup consoles and recovery cloud accounts MUST be eliminated in favor of
  time-bound Just-in-Time (JIT) elevation gated by ticket justification, automatic expiration, and session recording.
- **Security Objective:** Shrink the temporal attack window of privileged backup credentials and establish full attribution for every
  administrative change.
- **Risk:** Always-on administrative access allows dormant sessions, workstation malware, or long-lived tokens to execute unauthorized
  backup modifications at any time.
- **Applicability:** All human backup engineering, storage administration, and recovery operations accounts.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect PAM vault or cloud PIM configurations (Entra ID PIM, AWS IAM Identity Center session rules, or CyberArk/Teleport) for
     backup admin roles.
  2. Verify that zero non-break-glass human accounts hold permanent active admin assignments on backup infrastructure.
  3. Review recent PAM session logs to confirm elevation durations are bounded (for example, 1 to 4 hours), tied to change tickets, and
     recorded.
- **Expected Result:** Backup administrators operate with zero standing privilege, elevating only via audited, time-limited PAM workflows.
- **Evidence:** PAM/PIM role assignment exports showing eligible-only status, elevation policy settings, and session recording logs.
- **Remediation:** Convert permanent backup admin assignments to PAM-eligible roles requiring ticket justification and short session
  timeouts, routed through recorded bastion sessions.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6(5), CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

### BDR-ACCESS-006 Service Account Credential Rotation and Scope Restriction

- **Requirement:** Automated backup agents, snapshot pipelines, and replication service accounts MUST be restricted to minimal append-only
  or read-only scopes on designated targets and rotate static secrets at least every 90 days (or use short-lived workload identity tokens).
- **Security Objective:** Prevent compromised workload hosts or CI/CD runners from using agent credentials to overwrite, read other hosts'
  backups, or delete stored archives.
- **Risk:** Over-privileged static backup credentials stored on application servers allow an attacker who breaches one host to download or
  corrupt backups across the entire environment.
- **Applicability:** All backup agents, storage bucket access keys, API tokens, and automated replication principals.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inventory all service accounts, IAM roles, and storage access keys used by backup agents and replication jobs.
  2. Verify repository ACLs restrict each agent principal to writing only its own host or tenant prefix without delete or list-all
     permissions across unrelated systems.
  3. Check credential age and token lifetimes via CLI or vault logs:

     ```bash
     aws iam list-access-keys --user-name backup-agent-svc
     ```

- **Expected Result:** Backup service principals hold scoped append-only/per-host permissions with no global delete rights, and use
  short-lived tokens or secrets rotated within 90 days.
- **Evidence:** Service account permission policies, key age audit output, and secret rotation logs.
- **Remediation:** Migrate static backup agent keys to short-lived workload identities or automated secret rotation and scope storage
  policies to per-host append-only prefixes.
- **References:** NIST SP 800-53 Rev. 5, AC-6, IA-5, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.AA-02 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-ACCESS-001 | Identity Plane Separation for Backup Administrators | Required | `NOT-TESTED` | | | | |
| BDR-ACCESS-002 | Phishing-Resistant Multi-Factor Authentication for Backup Consoles | Required | `NOT-TESTED` | | | | |
| BDR-ACCESS-003 | Least-Privilege Separation of Backup and Workload Roles | Required | `NOT-TESTED` | | | | |
| BDR-ACCESS-004 | Dual-Authorization Quorum for Destructive Backup Operations | Required | `NOT-TESTED` | | | | |
| BDR-ACCESS-005 | Just-in-Time Privileged Elevation for Backup Maintenance | Recommended | `NOT-TESTED` | | | | |
| BDR-ACCESS-006 | Service Account Credential Rotation and Scope Restriction | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0), AC-2, AC-5, AC-6, CP-9, IA-2, IA-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
