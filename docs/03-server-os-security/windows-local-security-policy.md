# Windows Local Security Policy

## Metadata

- **Checklist ID:** WND-LSP
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations, domain-joined and standalone
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The local security policy of a Windows host is the statement of who may do what on that
host: which accounts hold privileged rights, which security options govern authentication and
network behaviour, what is audited, and how credentials are protected. These settings are
defined once in the policy and then enforced by the operating system on every logon and
every access decision.

A host whose local security policy is left at the default is a host whose most powerful
rights are granted to broad groups, whose audit trail is empty, and whose credential
protection is minimal. This checklist states the requirements for the local security policy
of a Windows host, implemented through Group Policy or the local security policy editor.

## 2. Scope

**In scope**

- The assignment of user rights
- The security options that govern authentication, network and interactive behaviour
- The audit policy that records security-relevant events
- The password policy for local accounts
- The account lockout policy
- The restricted groups that control membership of privileged groups
- The protection of the local security authority

**Out of scope**

- The identity that logs in — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The host firewall — see
  [Windows Firewall Security](windows-firewall-security.md)
- The remote administration protocol — see
  [Server Remote Administration](server-remote-administration.md) and
  [Windows RDP Security](windows-rdp-security.md)
- PowerShell security — see
  [Windows PowerShell Security](windows-powershell-security.md)

## 3. Applicability

Every control applies to every Windows host in the environment, including servers, domain
controllers and workstations. A host that is a member of a domain receives its policy
through Group Policy; a standalone host receives it through the local security policy. The
effective settings are read from the host, and the source of the setting is recorded so
that a setting applied by a higher-precedence policy is not mistaken for one applied
locally.

## 4. Prerequisites

- **Access required:** the effective local security policy, the Group Policy objects that
  apply to the host, the audit policy configuration, and the account database.
- **Permissions:** administrative privilege on every in-scope host.
- **Preparation:** record the operating system version of each host and the Group Policy
  scope that applies to it.
- **Authorisation:** all verification procedures are passive. No control changes a policy
  value.

### Verification safety

All controls are passive. No control changes a configuration value or restarts a service.

## 5. Security Checklist

### WND-LSP-001 User Rights Are Assigned to the Minimum Required Accounts

- **Requirement:** User rights, including the rights to log on locally, log on as a
  service, log on as a batch job, act as part of the operating system, and debug
  programs, are assigned only to the accounts that require them, and no right is granted
  to a broad group such as Everyone or Authenticated Users.
- **Security Objective:** The ability to perform privileged actions is limited to the
  accounts that need it.
- **Risk:** A right granted to a broad group is a right granted to every account on the
  host, including accounts that are compromised. The right to log on as a service or to
  debug programs is, in effect, the right to execute arbitrary code with the privilege
  of the account that holds it.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Open the local security policy or the effective Group Policy result, and review the
     user rights assignment section.
  2. Confirm that each right is assigned only to the accounts and groups that require it,
     and that no right is assigned to Everyone, Authenticated Users or Users.
  3. Confirm that the rights to act as part of the operating system, debug programs and
     take ownership of files are held by no account other than the system.
  4. Record the assignment for each right, and the justification for any account that
     holds a right that is not in the baseline.
- **Expected Result:** Every user right is assigned to the minimum required accounts, and
  no right is granted to a broad group.
- **Evidence:** The user rights assignment listing and the justification record.
- **Remediation:** Remove the right from the accounts and groups that do not require it,
  and apply the change through Group Policy or the local security policy. Apply the change
  with a tested rollback, because removing a right that a service depends on will stop
  the service.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, User Rights Assignment — <https://www.cisecurity.org/cis-benchmarks>

### WND-LSP-002 Security Options Reflect the Organisation's Hardening Baseline

- **Requirement:** The security options, including the policies that govern the display of
  the last logged-on user, the storage of LAN Manager hash values, the restriction of
  anonymous enumeration, the configuration of the secure channel, and the strength of
  the session key, are set to the values defined in the organisation's hardening
  baseline.
- **Security Objective:** The interactive and network behaviour of the host does not
  expose information or weaken authentication.
- **Risk:** A default security option often favours usability over security: the last
  logged-on user is displayed, anonymous enumeration is permitted, and the LAN Manager
  hash is stored, which is a weak hash that can be cracked offline. Each of these is a
  small exposure that is only visible in combination.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective security options from the local security policy or the Group
     Policy result.
  2. Compare each option against the organisation's hardening baseline.
  3. Confirm that the LAN Manager hash is not stored, that anonymous enumeration is
     restricted, and that the last logged-on user is not displayed.
  4. Record the result of the comparison, including the options that differ from the
     baseline.
- **Expected Result:** Every security option matches the hardening baseline.
- **Evidence:** The security options listing and the comparison result.
- **Remediation:** Set the options to the baseline values through Group Policy or the
  local security policy, and record the change. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Security Options — <https://www.cisecurity.org/cis-benchmarks>

### WND-LSP-003 The Audit Policy Records Security-Relevant Events

- **Requirement:** The audit policy records at least logon events, account management,
  policy change, privilege use, object access, process tracking, system events and
  directory service access, and the events are recorded for both success and failure
  where the policy requires it.
- **Security Objective:** Security-relevant activity on the host produces a record that
  can be reviewed.
- **Risk:** An audit policy that is not configured produces no record, and an incident
  on a host with no record cannot be investigated. A policy that records only success
  misses the failed attempts that are the precursor to a compromise.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective audit policy from the local security policy or the Group Policy
     result.
  2. Confirm that each required category is enabled, and that success and failure are
     recorded as required.
  3. Confirm that the audit log size and retention are sufficient for the organisation's
     investigation period.
  4. Confirm that the audit settings are not overridden by a more specific policy, and
     that the effective settings are recorded.
- **Expected Result:** The audit policy records all required categories for success and
  failure, and the log is retained for the investigation period.
- **Evidence:** The audit policy listing and the log configuration.
- **Remediation:** Enable the missing categories and adjust the retention, and apply the
  change through Group Policy or the local security policy.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-LSP-004 The Password Policy Enforces Strong Credentials

- **Requirement:** The password policy for local accounts enforces a minimum length
  meeting the organisation's credential standard (see `IAM-PASSWORD-001`), a password
  history, and screening of new passwords against known breached passwords and a
  context-specific blocklist (see `IAM-PASSWORD-002`). It does **not** enforce a
  character-composition (complexity) quota — _Password must meet complexity
  requirements_ is disabled / not required — and it does **not** impose periodic
  expiration: _Maximum password age_ is `0` days (passwords never expire on a schedule),
  with change required only on confirmed or suspected compromise or user-initiated
  change (see `IAM-PASSWORD-003`). Any minimum password age that is set must not
  prevent a compromise-driven password change.
- **Security Objective:** Local account passwords resist guessing and reuse.
- **Risk:** A password policy that is not enforced allows short passwords that can be
  guessed or cracked offline, and a policy with no history allows a password to be
  changed and immediately changed back. Conversely, composition quotas and periodic
  expiration drive predictable patterns (such as incrementing a trailing digit),
  written-down passwords and reuse, degrading net security without removing breached
  passwords from use.
- **Applicability:** Applies to every Windows host, including domain controllers where
  the policy is set in the default domain policy.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective password policy from the local security policy or the Group
     Policy result.
  2. Confirm that the minimum length and password history meet or exceed the
     organisation's credential standard, and that breached-password screening is active
     in enforce mode (for example Entra Password Protection or an equivalent filter).
  3. Confirm that _Password must meet complexity requirements_ is disabled / not
     required and that _Maximum password age_ is `0` days (never expires on a
     schedule), so no composition quota or periodic expiration is imposed; confirm
     forced change is bound to compromise signals instead.
  4. Confirm that the reversible encryption option is disabled.
  5. Record the effective values and the source of the policy.
- **Expected Result:** Minimum length, history and breached-password screening meet the
  credential standard; complexity is disabled / not required; maximum password age is
  `0` (no periodic expiration, change on compromise only); and reversible encryption
  is disabled.
- **Evidence:** The password policy listing, the breached-password screening
  configuration, and the credential standard.
- **Remediation:** Set the policy values through Group Policy or the local security
  policy — raise minimum length and history, enable breached-password screening,
  disable the complexity requirement, and set maximum password age to `0` once
  screening and MFA are active — and record the change.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Password Policy — <https://www.cisecurity.org/cis-benchmarks>

### WND-LSP-005 The Account Lockout Policy Limits Brute Force

- **Requirement:** The account lockout policy locks an account after a defined number of
  failed attempts, for a defined duration, and the counter resets after a defined
  interval, and the values meet or exceed the organisation's credential standard.
- **Security Objective:** An attacker cannot guess a password without the account being
  locked.
- **Risk:** A policy with no lockout allows an unlimited number of attempts, and the
  cost of a guess is only the cost of the attempt. A policy with no reset interval
  locks an account permanently after a single burst of failures.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective account lockout policy from the local security policy or the
     Group Policy result.
  2. Confirm that the lockout threshold, the lockout duration and the reset counter
     interval are set and meet the credential standard.
  3. Confirm that the policy applies to the accounts in scope, and that an exemption is
     recorded with a justification.
  4. Record the effective values and the source of the policy.
- **Expected Result:** The account lockout policy is configured and meets the credential
  standard.
- **Evidence:** The account lockout policy listing and the credential standard.
- **Remediation:** Set the lockout values through Group Policy or the local security
  policy, and record the change. Apply the change with a tested rollback, because a
  threshold that is too low will lock out legitimate users.
- **References:** NIST SP 800-53 Rev. 5, AC-7, Unsuccessful Logon Attempts —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Account Lockout Policy — <https://www.cisecurity.org/cis-benchmarks>

### WND-LSP-006 Restricted Groups Control Membership of Privileged Groups

- **Requirement:** The membership of the privileged groups, including the local
  Administrators group, is controlled by a restricted groups policy that defines the
  members and the member groups, and an unauthorised member is removed.
- **Security Objective:** Membership of a privileged group is a stated and enforced
  condition, not an accumulated one.
- **Risk:** A group whose membership is managed by hand accumulates members over time,
  and the accumulation is invisible. A restricted groups policy that is not enforced
  allows any member of a group that is already a member to add further members.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the restricted groups policy from the local security policy or the Group
     Policy result.
  2. Compare the defined members of each privileged group against the actual membership
     of the group on the host.
  3. Confirm that every actual member is defined in the policy, and that no member is
     present that is not defined.
  4. Record the comparison result and the members that are not defined.
- **Expected Result:** The actual membership of every privileged group matches the
  restricted groups policy.
- **Evidence:** The restricted groups policy and the group membership listing.
- **Remediation:** Add the missing members to the policy or remove them from the group,
  and apply the change through Group Policy. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Restricted Groups — <https://www.cisecurity.org/cis-benchmarks>

### WND-LSP-007 The Local Security Authority Is Protected

- **Requirement:** The local security authority is protected against credential dumping
  and unauthorised access, by enabling the protected users group for privileged
  accounts, restricting the storage of credentials in memory, and enabling the
  credential guard where the hardware supports it.
- **Security Objective:** Credentials held by the local security authority cannot be
  extracted by a process running on the host.
- **Risk:** The local security authority holds the credentials of every logged-on user.
  A host on which these credentials can be read by an arbitrary process allows a single
  compromise to yield every credential that has been used on it, which is the
  mechanism by which a single host compromise becomes a domain compromise.
- **Applicability:** Applies to every Windows host. Credential guard requires
  compatible hardware and firmware and is recorded as not applicable with a
  justification where it cannot be enabled.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that privileged accounts are members of the protected users group where
     the environment supports it.
  2. Confirm that the storage of credentials in memory is restricted, and that the
     WDigest authentication protocol is disabled.
  3. Confirm that credential guard is enabled where the hardware supports it, and that
     the enablement is recorded.
  4. Confirm that the local security authority runs as a protected process.
- **Expected Result:** The local security authority is protected, and the protection
  is recorded.
- **Evidence:** The group membership, the WDigest configuration, the credential guard
  status, and the process protection status.
- **Remediation:** Enable the protections through Group Policy, and record the
  hardware dependency for credential guard where it cannot be enabled.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security
  Documentation, Credential Guard —
  <https://learn.microsoft.com/en-us/windows/security/identity-protection/credential-guard/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-LSP-001 | User Rights Are Assigned to the Minimum Required Accounts | Required | NOT-TESTED | | | | |
| WND-LSP-002 | Security Options Reflect the Organisation's Hardening Baseline | Required | NOT-TESTED | | | | |
| WND-LSP-003 | The Audit Policy Records Security-Relevant Events | Required | NOT-TESTED | | | | |
| WND-LSP-004 | The Password Policy Enforces Strong Credentials | Required | NOT-TESTED | | | | |
| WND-LSP-005 | The Account Lockout Policy Limits Brute Force | Required | NOT-TESTED | | | | |
| WND-LSP-006 | Restricted Groups Control Membership of Privileged Groups | Required | NOT-TESTED | | | | |
| WND-LSP-007 | The Local Security Authority Is Protected | Required | NOT-TESTED | | | | |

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
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-63B-4, _Authentication and Authenticator Management_ (4) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- CIS Benchmarks, _Microsoft Windows Server_ —
  <https://www.cisecurity.org/cis-benchmarks> — proprietary member-gated
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
