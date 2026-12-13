# Linux User and Group Management

## Metadata

- **Checklist ID:** LNX-USERS
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Linux servers
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

User and group management is the control over who may hold an account on a Linux host,
what that account may do, and how the account is removed when it is no longer needed.
A host's accounts are the entry points through which every user, administrator and
service accesses it; an account that is shared, stale, or over-privileged is a
standing credential that no one is accountable for.

## 2. Scope

**In scope**

- Local user and group accounts and their lifecycle
- Password policy and account lockout
- Inactive and orphaned accounts
- System and service accounts
- Group membership and privilege-bearing groups
- Home directory and mailbox ownership and permissions

**Out of scope**

- The SSH daemon configuration that governs remote login — see
  [Linux SSH Security](linux-ssh-security.md)
- The sudo configuration that governs privilege elevation — see
  [Linux sudo Security](linux-sudo-security.md)
- The PAM configuration that enforces password policy — see
  Linux PAM Security
- Identity provider and directory integration — see the identity controls

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the
distribution state that dependency, because the configuration files, the PAM
modules and the account management utilities differ between distributions.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server.
- **Permissions:** read access to the account databases, the PAM configuration
  and the password ageing files.
- **Preparation:** record the distribution and version of each server, and the
  list of authorised accounts and groups for its role.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control creates, modifies or deletes an account
or a group.

## 5. Security Checklist

### LNX-USERS-001 Account Lifecycle Is Managed

- **Requirement:** Every account on the host is created through a documented
  request and approval process, is assigned a named owner, and is removed or
  disabled when the owner's need for it ends.
- **Security Objective:** No account exists without a current, authorised owner.
- **Risk:** An account that is created informally and never removed becomes a
  standing credential. When the owner leaves, the account remains usable, and no
  one is responsible for it.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the account register for the host's role: the accounts that are
     authorised to exist, each with its owner, its purpose and its review date.
  2. Compare the accounts in the register against the accounts on the host.
     `getent passwd` lists every local account and requires no administrative
     privilege.
  3. Confirm that every account on the host is in the register, and that every
     account in the register is present on the host.
  4. Confirm that each account has a named owner recorded in the register, and
     that the owner is current.
  5. Confirm that accounts that are no longer needed are disabled rather than
     deleted where deletion would break a service, and that the disabling is
     recorded.
- **Expected Result:** Every account is registered, owned and current, and no
  unregistered account exists.
- **Evidence:** The account register, the comparison result, and the disabling
  record.
- **Remediation:** Register every unregistered account or remove it, and
  establish the request and approval process for future accounts. Remove or
  disable accounts whose owners have left.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5, Account Management —
  <https://www.cisecurity.org/controls>

### LNX-USERS-002 Every User Has a Unique UID

- **Requirement:** Each human user has a unique UID, no two accounts share a UID,
  and no account other than root has UID 0.
- **Security Objective:** Accountability and privilege separation are preserved:
  actions are attributable to one account, and UID 0 is held only by root.
- **Risk:** Accounts that share a UID cannot be distinguished in the audit log,
  and an account with UID 0 has the full privileges of root regardless of its
  name. A non-root account with UID 0 is a hidden root account.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the accounts and their UIDs. `getent passwd` reports every account
     and its UID and requires no administrative privilege.
  2. Confirm that no UID appears more than once among the user accounts.
  3. Confirm that only the root account has UID 0, and that the root account's
     name is `root`.
  4. Confirm that the system accounts use the UIDs reserved for them by the
     distribution, and that no system account shares a UID with a user account.
  5. Confirm that the UID allocation is recorded and that a new UID is assigned
     from a defined range.
- **Expected Result:** UIDs are unique, UID 0 is held only by root, and
  allocation is controlled.
- **Evidence:** The account listing, the UID analysis, and the allocation record.
- **Remediation:** Remove or reassign the duplicate or unauthorised accounts,
  and renumber the accounts that share a UID. Reassigning a UID affects file
  ownership, so plan the change with the affected users.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

### LNX-USERS-003 Password Policy Is Enforced

- **Requirement:** Passwords meet the organisation's length and screening
  requirements (minimum length, breached/common-password screening, and history),
  enforced by the system (PAM) rather than by guidance. Arbitrary character-composition
  quotas and periodic calendar-driven expiration MUST NOT be imposed (NIST SP 800-63B-4
  SHALL NOT clauses; see IAM-PASSWORD-003) — passwords expire on compromise evidence, not
  by age, so accounts are not forced into predictable incrementing passwords.
- **Security Objective:** A password that is guessed or recovered offline is not
  sufficient to obtain access.
- **Risk:** A password policy that is documented but not enforced is a policy
  that is not followed. Accounts with weak or unchanged passwords are the most
  common entry point on a Linux host.
- **Applicability:** Applies to every Linux server that authenticates with
  passwords, including accounts that authenticate through PAM.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the password ageing settings for each account. `chage -l <user>`
     reports the minimum age, maximum age and warning days for an account and
     requires read access to the shadow database.
  2. Confirm the password-quality settings in the PAM configuration. On current
     distributions use `pam_pwquality` (settings in `/etc/security/pwquality.conf`
     and `/etc/pam.d/`) or `pam_passwdqc`. `pam_cracklib` was removed in Linux-PAM 1.5.0
     and must not be specified for new deployments.
  3. Confirm that the minimum length, breached/common-password screening, and
     password history are set to the values the baseline requires, and that no
     arbitrary composition quotas are configured.
  4. Confirm that no periodic maximum-password-age expiration is imposed (accounts
     change passwords on compromise evidence), and that no account is silently exempt
     from the length/screening/history policy.
  5. Confirm that the policy applies to all accounts, including system accounts
     that have a password.
- **Expected Result:** Password length, screening, and history are enforced for
  every account, without composition quotas or calendar expiration.
- **Evidence:** The password ageing output for a sample of accounts, the PAM
  configuration, and the baseline.
- **Remediation:** Set the length, screening, and history parameters in the PAM
  configuration (`pam_pwquality`/`pam_passwdqc`), remove composition quotas and
  periodic maximum-age settings, and apply the policy to existing accounts. Apply
  the change with a rollback, because raising the minimum length can lock users
  whose current passwords no longer qualify.
- **References:** NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.5
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-USERS-004 Inactive Accounts Are Disabled

- **Requirement:** Accounts that have not been used within the defined period are
  disabled, and the period is recorded.
- **Security Objective:** A credential that is not in use is not available for
  use by anyone.
- **Risk:** An account that is never used is still a valid credential. When its
  owner leaves or its password is exposed, the account can be used without
  anyone noticing, because no one expects traffic on it.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the last login time for each account. `lastlog` reports the last
     login time for every account and requires read access to the lastlog
     database.
  2. Compare each account's last login time against the defined inactivity period,
     and list the accounts that exceed it.
  3. Confirm that accounts that exceed the period are disabled, and that the
     disabling is recorded with the reason and the date.
  4. Confirm that the inactivity period is defined and recorded, and that it is
     reviewed when the account register is reviewed.
  5. Confirm that disabled accounts are not counted as active in the account
     register.
- **Expected Result:** No account is active beyond the inactivity period, and
  every disabled account is recorded.
- **Evidence:** The lastlog output, the inactivity list, and the disabling record.
- **Remediation:** Disable the inactive accounts, and record the reason and the
  date. Re-enable an account only through the request and approval process.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

### LNX-USERS-005 Group Membership Is Restricted

- **Requirement:** Membership of privilege-bearing and service groups is
  restricted to the accounts that need it, and the membership is reviewed.
- **Security Objective:** Group membership confers only the access the account
  needs.
- **Risk:** A group that grants access to a resource is shared by every member,
  and a member who does not need the access can use it. Groups accumulate
  members over time, and the access they grant is rarely reviewed.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the groups and their members. `getent group` reports every group and
     its members and requires no administrative privilege.
  2. Confirm the membership of each privilege-bearing group against the account
     register, and list the members who are not authorised.
  3. Confirm that the groups that grant access to sensitive resources are
     identified, and that their membership is restricted.
  4. Confirm that the review of group membership is performed at the defined
     interval, and that the result is recorded.
  5. Confirm that a change to group membership is made through the request and
     approval process.
- **Expected Result:** Every group's membership matches the account register,
  and the membership is reviewed.
- **Evidence:** The group listing, the comparison result, and the review record.
- **Remediation:** Remove the unauthorised members, and establish the review
  interval. Record the reason for any membership that is retained.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-USERS-006 System and Service Accounts Are Secured

- **Requirement:** System and service accounts cannot be used to log in
  interactively, have no password or a locked password, and are assigned only the
  privileges their service needs.
- **Security Objective:** A service account is a credential for a service, not a
  user, and cannot be used as one.
- **Risk:** A service account that can log in interactively is a user account
  with a name that no one recognises. A service account that holds more
  privilege than its service needs gives the service, and anyone who compromises
  it, more access than it should have.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the system and service accounts. `getent passwd` reports every
     account; system accounts are those with UIDs in the range the distribution
     reserves for them.
  2. Confirm that each system account's login shell is a non-interactive shell
     such as `/usr/sbin/nologin` or `/bin/false`, or that the account is locked.
  3. Confirm that each system account has no password or a locked password. On
     Linux, the password field in `/etc/shadow` for a locked account begins
     with `!` or `*`.
  4. Confirm that each system account owns only the files and directories its
     service needs, and that the ownership is recorded.
  5. Confirm that no system account is a member of a privilege-bearing group
     unless the service requires it.
- **Expected Result:** System accounts cannot log in, have no password, and hold
  only the privileges their service needs.
- **Evidence:** The account listing, the shell and password state, and the
  ownership record.
- **Remediation:** Set the login shell to a non-interactive shell, lock the
  password, and correct the ownership and group membership. Apply the change
  with a rollback, because a service account that cannot run its service
  breaks the service.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

### LNX-USERS-007 Home Directory Permissions Are Restricted

- **Requirement:** Each user's home directory is owned by the user and is not
  writable by group or other, and the files within it are protected from other
  users.
- **Security Objective:** A user's files are not readable or writable by other
  users on the host.
- **Risk:** A home directory that is writable by group or other allows another
  user to place files in it, to modify the user's configuration, or to read
  files that should be private. The risk is highest for the configuration files
  that the shell and the applications read on login.
- **Applicability:** Applies to every Linux server that has human users.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the home directory for each account. `getent passwd` reports the
     home directory for each account.
  2. Confirm the ownership and permissions of each home directory. `stat -c
     '%a %U %G' <home>` reports the mode and owner; the mode must not grant
     write to group or other.
  3. Confirm that the files within the home directory, in particular the shell
     configuration and the SSH configuration, are not writable by group or
     other.
  4. Confirm that the home directories of accounts that no longer exist are
     removed or archived.
  5. Confirm that the permissions are set by the account creation process and
     are not left at the distribution default where that default is unsafe.
- **Expected Result:** Home directories are owned by their users and are not
  writable by group or other.
- **Evidence:** The permission listing for each home directory and the
  configuration files within it.
- **Remediation:** Correct the ownership and permissions, and remove or archive
  the home directories of accounts that no longer exist. Apply the change with
  a rollback, because changing permissions on a home directory can affect the
  user's applications.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.4
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-USERS-008 Account Lockout Is Configured

- **Requirement:** Accounts are locked after a defined number of failed
  authentication attempts, and the lockout is released through a documented
  process.
- **Security Objective:** An online guessing attack against an account is slowed
  and detected.
- **Risk:** An account with no lockout permits unlimited guessing, and an
  account whose lockout is released automatically permits the guessing to
  continue after a pause. The attack is only slowed, not stopped, when the
  lockout is temporary and short.
- **Applicability:** Applies to every Linux server that authenticates with
  passwords.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the lockout settings in the PAM configuration. On current
     distributions use `pam_faillock` (settings in `/etc/security/faillock.conf`
     and in `/etc/pam.d/`). `pam_tally2` was removed in Linux-PAM 1.5.0 —
     configurations still referencing it silently apply no lockout and must be
     migrated.
  2. Confirm that the number of failed attempts before lockout is set to the
     value the baseline requires.
  3. Confirm that the lockout duration is set, and that it is not zero.
  4. Confirm that the lockout applies to all accounts, and that no account is
     exempt.
  5. Confirm that the release of a lockout is performed through a documented
     process and is recorded.
- **Expected Result:** Lockout is configured for all accounts, and release is
  controlled.
- **Evidence:** The PAM configuration, the lockout settings, and the release
  record.
- **Remediation:** Set the lockout parameters in the PAM configuration, and
  apply them to all accounts. Apply the change with a rollback, because a
  misconfigured lockout can lock every user out.
- **References:** NIST SP 800-53 Rev. 5, AC-7, Unsuccessful Logon Attempts —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3,
  Incident Response — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-USERS-001 | Account Lifecycle Is Managed | Required | NOT-TESTED | | | | |
| LNX-USERS-002 | Every User Has a Unique UID | Required | NOT-TESTED | | | | |
| LNX-USERS-003 | Password Policy Is Enforced | Required | NOT-TESTED | | | | |
| LNX-USERS-004 | Inactive Accounts Are Disabled | Required | NOT-TESTED | | | | |
| LNX-USERS-005 | Group Membership Is Restricted | Required | NOT-TESTED | | | | |
| LNX-USERS-006 | System and Service Accounts Are Secured | Required | NOT-TESTED | | | | |
| LNX-USERS-007 | Home Directory Permissions Are Restricted | Required | NOT-TESTED | | | | |
| LNX-USERS-008 | Account Lockout Is Configured | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- CIS Critical Security Controls v8.1, _Account Management_ —
  <https://www.cisecurity.org/controls> — proprietary, member-gated
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
