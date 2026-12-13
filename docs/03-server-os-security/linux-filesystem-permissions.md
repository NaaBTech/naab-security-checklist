# Linux Filesystem Permissions

## Metadata

- **Checklist ID:** LNX-FS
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

Filesystem permissions are the access control of last resort on a Linux host:
they decide which account may read, write or execute a file. Permissions that
are too loose let an unprivileged account read a secret or write to a path a
service trusts, and permissions that are too tight break a service. The
requirements here cover the modes, the special bits, the attributes and the
monitoring that keep the permissions correct.

## 2. Scope

**In scope**

- The modes of sensitive files
- World-writable files and directories
- The setuid and setgid bits
- Unowned and groupless files
- The default umask
- Access control lists
- The immutable and append-only attributes
- The monitoring of permissions for change

**Out of scope**

- The filesystem mount options — see
  [Linux Server Hardening](linux-server-hardening.md), control LNX-HARDEN-006
- The mandatory access control policy — see
  [Linux Mandatory Access Control](linux-mandatory-access-control.md)
- The package management cycle — see
  Linux Package Management and Updates

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the
filesystem type state that dependency, because the available attributes and
access control mechanisms differ between filesystems.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server, and
  read access to the filesystem and its metadata.
- **Permissions:** read access to file modes, ownership and attributes; on
  systems that use access control lists, read access to the ACLs.
- **Preparation:** record the filesystem type of each partition and the services
  the host runs.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. No control changes a mode, an ownership or an
attribute.

## 5. Security Checklist

### LNX-FS-001 Sensitive Files Have Restrictive Modes

- **Requirement:** The files that hold secrets, credentials and configuration
  are owned by the account that needs them, are not readable or writable by
  group or other, and are not executable unless they are programs.
- **Security Objective:** A secret cannot be read by an account that does not
  need it.
- **Risk:** A file that is readable by group or other exposes its contents to
  every account on the host, and a credential file that is readable by other is
  a credential that has leaked. The most common case is a private key or a
  password file left with a mode that was convenient at creation.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the sensitive files on the host: private keys, credential files,
     password databases, and configuration files that hold secrets.
  2. Confirm the mode and ownership of each. `stat -c '%a %U %G' <file>`
     reports the mode and owner and requires read access to the file's metadata.
  3. Confirm that no sensitive file is readable or writable by group or other,
     and that no sensitive file is executable unless it is a program.
  4. Confirm that the ownership is the account that needs the file, and that
     no file is owned by a shared or service account that does not need it.
  5. Confirm that the modes survive a reboot and a package update.
- **Expected Result:** Every sensitive file has a restrictive mode and correct
  ownership.
- **Evidence:** The file listing, the modes and the ownership.
- **Remediation:** Correct the mode and ownership of each file, and confirm the
  change. Apply the change with a rollback, because a mode change can prevent
  a service from reading its own configuration.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide
  to General Server Security, Section 3.4 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-FS-002 No World-Writable Files or Directories Exist

- **Requirement:** No file or directory is writable by every user, except the
  directories the operating system requires to be world-writable, and every
  world-writable directory has the sticky bit set.
- **Security Objective:** An unprivileged account cannot overwrite a file that
  another account depends on.
- **Risk:** A world-writable file can be overwritten by any account, which
  permits the injection of content into a file a service reads. A
  world-writable directory without the sticky bit permits any account to delete
  or rename another account's files within it.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Find the world-writable files and directories. `find / -xdev -perm -0002
     -type f` finds world-writable files; `find / -xdev -perm -0002 -type d`
     finds world-writable directories. Both require read access to the
     filesystem.
  2. Compare the result against the list of directories the operating system
     requires to be world-writable, such as `/tmp` and `/var/tmp`.
  3. Confirm that every world-writable directory has the sticky bit set. `find /
     -xdev -perm -0002 -type d ! -perm -1000` finds the ones that do not.
  4. Record every world-writable file or directory that is not required, and
     remove the world-writable bit.
  5. Confirm that a new world-writable file or directory is detected.
- **Expected Result:** No unrequired world-writable file or directory exists,
  and every world-writable directory has the sticky bit.
- **Evidence:** The find output and the exception list.
- **Remediation:** Remove the world-writable bit from the unrequired files and
  directories, and set the sticky bit on the required directories. Apply the
  change with a rollback, because a mode change can affect a service that
  writes to the path.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks>

### LNX-FS-003 The Setuid and Setgid Bits Are Audited

- **Requirement:** Every file with the setuid or setgid bit is required by the
  baseline, and the baseline is reviewed, and no unauthorised setuid or setgid
  binary exists.
- **Security Objective:** A program cannot gain the privileges of its owner
  unless it is required to.
- **Risk:** The setuid and setgid bits cause a program to run with the
  privileges of its owner or group, and a setuid binary owned by root gives any
  user who runs it root privileges for the duration of the program. A setuid
  binary that is not required is a privilege escalation path.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Find the files with the setuid and setgid bits. `find / -xdev \( -perm
     -4000 -o -perm -2000 \) -type f` finds them and requires read access to
     the filesystem.
  2. Compare the result against the baseline, and record the files that are not
     in it.
  3. For each file that is not in the baseline, confirm the owner, the
     package it belongs to, and whether it is required.
  4. Confirm that the baseline is versioned, and that a change to it requires
     review.
  5. Confirm that a new setuid or setgid file is detected.
- **Expected Result:** Every setuid and setgid file is in the baseline, and no
  unauthorised one exists.
- **Evidence:** The find output and the baseline.
- **Remediation:** Remove the setuid or setgid bit from the unauthorised files,
  or remove the files, and review the baseline. Apply the change with a
  rollback, because removing a setuid bit can break a program that depends on
  it.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-FS-004 No Unowned or Groupless Files Exist

- **Requirement:** Every file on the host has a valid owner and a valid group,
  and no file is owned by a user or group that no longer exists.
- **Security Objective:** Every file is accountable to an account that exists.
- **Risk:** A file owned by a deleted account has no owner who can be held
  responsible for it, and a process that creates files under a deleted account's
  UID can reuse that UID to gain access to the files. Unowned files are also a
  sign that an account was removed without cleaning up.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Find the files with no valid owner or group. `find / -xdev \( -nouser -o
     -nogroup \)` finds them and requires read access to the filesystem.
  2. Record the files and the UIDs or GIDs they carry.
  3. Confirm that each file is either reassigned to a valid account or removed.
  4. Confirm that the removal of an account includes the reassignment or
     removal of its files.
  5. Confirm that a new unowned or groupless file is detected.
- **Expected Result:** No unowned or groupless file exists.
- **Evidence:** The find output and the reassignment record.
- **Remediation:** Reassign the files to a valid account or remove them. Apply
  the change with a rollback, because removing a file can break a service that
  depends on it.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-FS-005 The Default Umask Is Restrictive

- **Requirement:** The default umask for interactive and non-interactive shells
  is at least 027, and it is set in a system-wide location that applies to all
  accounts. (Umask is per-process: any user can relax it inside their own shell,
  so system-wide configuration sets the secure default for new shells — it cannot
  and need not prevent a user from changing their own session's umask with the
  `umask` builtin. What must be prevented is a less restrictive _default_.)
- **Security Objective:** A file that is created is not readable by every
  account by default.
- **Risk:** A umask of 022 creates files that are readable by every account,
  and a umask that is set only in a user's profile can be changed by that user
  and is not enforced. The default umask is applied to every file that is
  created without an explicit mode.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the umask in effect for an interactive shell. `umask` reports it
     and requires no administrative privilege.
  2. Confirm the umask in effect for a non-interactive shell, by reading the
     system-wide shell configuration files.
  3. Confirm that the umask is at least 027 in both cases.
  4. Confirm that the umask is set in a system-wide location, such as
     `/etc/profile`, `/etc/bash.bashrc` or a file under `/etc/profile.d/`, and
     that the file is not writable by an unprivileged user.
  5. Confirm that no system-wide configuration sets a less restrictive default
     (for example a permissive `umask` in `/etc/profile.d/` or a login.defs
     `UMASK` override); a user relaxing the umask inside their own shell is
     expected behaviour, not a finding.
- **Expected Result:** The default umask is at least 027 in interactive and
  non-interactive shells, and it is set system-wide.
- **Evidence:** The umask output and the configuration files.
- **Remediation:** Set the umask in the system-wide configuration files, and
  confirm the effective value. Apply the change with a rollback, because a
  restrictive umask can prevent a service from reading a file another service
  created.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-FS-006 Access Control Lists Are Reviewed

- **Requirement:** Access control lists are used only where the baseline
  requires them, and every ACL entry is justified, and no ACL grants access to
  an account that does not need it.
- **Security Objective:** Extended permissions are explicit and minimal.
- **Risk:** An access control list can grant access that the mode does not
  reflect, and an ACL that is not reviewed can accumulate entries that widen
  access beyond what the mode suggests. ACLs are invisible to a review that
  looks only at modes.
- **Applicability:** Applies to every Linux server whose filesystems support
  access control lists.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Find the files that have access control lists. `getfacl -R` on the
     relevant trees reports them, and requires read access to the filesystem.
  2. For each ACL entry, confirm the account or group it grants access to and
     the permission it grants, and the justification.
  3. Confirm that no ACL grants access to an account that does not need it.
  4. Confirm that the ACLs are versioned, and that a change to them requires
     review.
  5. Confirm that a new ACL entry is detected.
- **Expected Result:** ACLs are used only where required, and every entry is
  justified.
- **Evidence:** The ACL listing and the justification record.
- **Remediation:** Remove the unjustified ACL entries, and record the
  justification for the remainder. Apply the change with a rollback, because an
  ACL change can affect a service that depends on the extended permission.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks>

### LNX-FS-007 Critical Files Are Protected with the Immutable Attribute

- **Requirement:** The files whose integrity is critical to the host's security
  are protected with the immutable or append-only attribute, so that they cannot
  be modified or deleted even by the root account without first removing the
  attribute.
- **Security Objective:** A critical file cannot be altered by a compromised
  privileged account without a deliberate step.
- **Risk:** A privileged account that is compromised can modify any file the
  account may write, including the files that enforce the host's security. The
  immutable attribute requires a deliberate step to remove, which is both a
  barrier and a signal.
- **Applicability:** Applies to every Linux server whose filesystems support
  extended attributes.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the filesystem supports extended attributes. `lsattr` reports
     the attributes and requires read access to the filesystem.
  2. Identify the critical files: the bootloader configuration, the SSH host
     keys, the firewall rules and the MAC policy.
  3. Confirm that each critical file has the immutable or append-only attribute
     set, where the baseline requires it.
  4. Confirm that the attribute is set by a process that is authorised to set it,
     and that the setting is recorded.
  5. Confirm that a change to the attribute is detected.
- **Expected Result:** The critical files have the required attributes, and a
  change is detected.
- **Evidence:** The attribute listing and the change record.
- **Remediation:** Set the required attributes on the critical files, and
  record the setting. Apply the change with a rollback, because an immutable
  attribute can prevent a legitimate update from being applied.
- **References:** NIST SP 800-53 Rev. 5, SI-7, Software, Firmware, and
  Information Integrity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-FS-008 Permission Changes Are Monitored

- **Requirement:** Changes to file modes, ownership, attributes and access
  control lists are detected and reviewed at a defined interval, and the
  detection covers the security-relevant paths.
- **Security Objective:** A change to a permission is detected before it is
  relied upon.
- **Risk:** A permission that is changed without detection becomes the new
  baseline, and the hardening is eventually absent without anyone knowing. A
  permission change is often the first sign of a compromise.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a monitoring tool is configured and that it runs at a defined
     interval.
  2. Confirm that the monitoring covers the security-relevant paths, including
     the sensitive files, the setuid binaries and the system configuration
     directories.
  3. Confirm that a change to a mode, an ownership, an attribute or an access
     control list is detected, and that the detection produces a review.
  4. Confirm that the baseline is versioned, and that a change to it requires
     review.
  5. Confirm that the result is delivered to a person who can act on it.
- **Expected Result:** Permission changes are monitored, and a change is
  detected and reviewed.
- **Evidence:** The monitoring tool configuration, the monitoring results and
  the review record.
- **Remediation:** Configure the monitoring tool and schedule it. Where a tool
  cannot be deployed, perform a manual review at a shorter interval and record
  the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide
  to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-FS-001 | Sensitive Files Have Restrictive Modes | Required | NOT-TESTED | | | | |
| LNX-FS-002 | No World-Writable Files or Directories Exist | Required | NOT-TESTED | | | | |
| LNX-FS-003 | The Setuid and Setgid Bits Are Audited | Required | NOT-TESTED | | | | |
| LNX-FS-004 | No Unowned or Groupless Files Exist | Required | NOT-TESTED | | | | |
| LNX-FS-005 | The Default Umask Is Restrictive | Required | NOT-TESTED | | | | |
| LNX-FS-006 | Access Control Lists Are Reviewed | Required | NOT-TESTED | | | | |
| LNX-FS-007 | Critical Files Are Protected with the Immutable Attribute | Recommended | NOT-TESTED | | | | |
| LNX-FS-008 | Permission Changes Are Monitored | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
