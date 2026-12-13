# Linux sudo Security

## Metadata

- **Checklist ID:** LNX-SUDO
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Linux servers that use sudo
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

sudo is the principal mechanism by which an unprivileged user obtains elevated
privileges on a Linux host. Its configuration is a policy document: it states who
may run what, as whom, and under what conditions. A sudoers file that is
over-permissive, unmonitored or editable by the wrong account is not a
configuration error but a standing privilege grant.

## 2. Scope

**In scope**

- The integrity and protection of the sudoers files
- Least privilege in the sudoers rules
- Restrictions on passwordless elevation
- Logging and monitoring of sudo use
- The sudo session timeout
- The `secure_path` setting
- Restrictions on editors and other escape paths
- Management of the sudo group

**Out of scope**

- The general privilege review — see
  [Linux Privilege Management](linux-privilege-management.md)
- User and group account lifecycle — see
  [Linux User and Group Management](linux-user-group-management.md)
- The PAM configuration that sudo uses — see Linux PAM Security

## 3. Applicability

Every control applies to every Linux server that uses sudo. A server that does
not use sudo records the controls as not applicable with a justification, and
records the alternative elevation mechanism it uses.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server.
- **Permissions:** read access to the sudoers files, the sudo log and the
  account databases.
- **Preparation:** record the sudo version on each server, because the
  directives and defaults differ between versions. On Linux, `sudo --version`
  reports the version.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control changes the sudo configuration.

## 5. Security Checklist

### LNX-SUDO-001 The sudoers Files Are Protected

- **Requirement:** The sudoers files are owned by root, are not writable by
  group or other, and are edited only through the dedicated editing tool.
- **Security Objective:** The sudo policy cannot be altered by an account that
  is not authorised to alter it.
- **Risk:** A sudoers file that is writable by an unprivileged account is a
  file that any account can edit to grant itself root. A sudoers file that is
  edited directly, rather than through the dedicated tool, can contain a syntax
  error that disables sudo for every administrator.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the ownership and permissions of the sudoers files. The main file
     is `/etc/sudoers`, and the included files are under `/etc/sudoers.d/`.
     `stat -c '%a %U %G' /etc/sudoers /etc/sudoers.d/*` reports the mode and
     owner; the mode must not grant write to group or other.
  2. Confirm that the included files are not writable by an unprivileged user,
     and that no included file is a symbolic link to a file outside the
     directory.
  3. Confirm that the files are edited only through `visudo`, which validates
     the syntax before saving.
  4. Confirm that the sudoers files are monitored for change, and that a
     change is detected and reviewed.
  5. Confirm that the files are backed up, and that the backup is protected.
- **Expected Result:** The sudoers files are protected from modification and
  are edited only through the dedicated tool.
- **Evidence:** The permission listing, the file inventory, and the change
  monitoring record.
- **Remediation:** Correct the ownership and permissions, remove any
  unauthorised included file, and require the use of `visudo`. Apply the
  change with a rollback, because a sudoers file that is unreadable disables
  sudo for every administrator.
- **References:** NIST SP 800-53 Rev. 5, CM-5, Access Restrictions for Change —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SUDO-002 Least Privilege Is Applied in sudoers

- **Requirement:** Every sudoers rule grants only the commands the account
  needs, as the user it needs to be, and no rule grants all commands.
- **Security Objective:** sudo is a targeted elevation, not a general one.
- **Risk:** A rule that grants all commands grants root. A rule that grants a
  command that can be used to run other commands — a shell, an editor, a
  package manager — grants root in practice. A rule that is broader than the
  need is a privilege that was never intended.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective sudoers configuration. `sudo -l -U <user>` reports the
     commands a user may run, for each user, and requires administrative
     privilege.
  2. Confirm that no rule grants all commands, and that no rule uses a
     wildcard that matches more than the intended commands.
  3. Confirm that no permitted command can be used to obtain a shell, to edit
     a file, or to run another command.
  4. Confirm that the user and group specified in each rule are the ones the
     account needs, and not root where a lesser user would do.
  5. Confirm that the rules are grouped by role, and that each group has a
     named owner and a review date.
- **Expected Result:** Every rule is specific, and no rule grants all
  commands or a shell escape.
- **Evidence:** The sudoers listing and the rule review.
- **Remediation:** Narrow each rule to the specific commands and the specific
  user, and remove the rules that are not needed. Apply the change with a
  tested rollback, and confirm that a second administrator can still elevate.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SUDO-003 NOPASSWD Is Restricted

- **Requirement:** Passwordless elevation is granted only where a documented
  requirement exists, and the requirement is reviewed.
- **Security Objective:** A stolen or unattended session cannot be used to
  elevate without a secret.
- **Risk:** A rule with `NOPASSWD` allows anyone who can run a command as the
  account to elevate without authenticating. A `NOPASSWD` rule that is added
  for automation and never reviewed becomes a permanent passwordless path to
  root.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective sudoers configuration and identify every rule that
     contains `NOPASSWD`.
  2. Confirm that each `NOPASSWD` rule has a documented requirement and a
     compensating control.
  3. Confirm that the requirement is still current, and that the rule is
     reviewed at the defined interval.
  4. Confirm that the `NOPASSWD` rules are restricted to the specific
     commands and accounts they cover, and that no `NOPASSWD` rule grants all
     commands.
  5. Confirm that the number of `NOPASSWD` rules is recorded, and that an
     increase requires authorisation.
- **Expected Result:** `NOPASSWD` is used only where required and is
  reviewed.
- **Evidence:** The sudoers listing, the `NOPASSWD` rules, and the
  requirement record.
- **Remediation:** Remove `NOPASSWD` from rules that do not require it, and
  record the requirement for those that do. Apply the change with a tested
  rollback.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and
  Authentication (Organizational Users) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SUDO-004 sudo Use Is Logged

- **Requirement:** Every sudo invocation is logged, including the user, the
  command and the result, and the log is forwarded to the central store.
- **Security Objective:** Every elevation is recorded and is available for
  investigation.
- **Risk:** A sudo that is not logged cannot be investigated. A log that is
  stored only on the host can be altered by the account that elevated, and the
  account that elevated is usually root.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the sudo logging settings. `sudo -V` reports the compile-time
     defaults; the runtime settings are in `/etc/sudoers` and in
     `/etc/sudoers.d/`.
  2. Confirm that logging is enabled, and that the log records the user, the
     command, the working directory and the result.
  3. Confirm that the log is written to a file that is not writable by the
     accounts that use sudo.
  4. Confirm that the log is forwarded to the central store, and that the
     forwarding is verified to be operating.
  5. Confirm that the log is retained for the defined period, and that it is
     protected from modification.
- **Expected Result:** sudo use is logged in full and forwarded.
- **Evidence:** The sudo configuration, the log configuration, and the
  forwarding verification.
- **Remediation:** Enable logging and forwarding, and protect the log. Apply
  the change with a rollback, because a misconfigured log path can disable
  sudo.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide
  to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### LNX-SUDO-005 The sudo Session Timeout Is Set

- **Requirement:** The sudo authentication credential is cached for a defined
  and short period, and is not cached indefinitely.
- **Security Objective:** An unattended terminal does not remain elevated.
- **Risk:** A sudo credential that is cached for a long period, or
  indefinitely, allows anyone who can use the terminal during that period to
  elevate without authenticating. The risk is highest on shared or unattended
  consoles.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective sudoers configuration and identify the `timestamp_timeout`
     setting, which controls how long the credential is cached.
  2. Confirm that the value is set to the defined period, and that it is not
     `-1`, which caches the credential indefinitely.
  3. Confirm that the timeout applies to all users, and that no user is
     exempt.
  4. Confirm that the timeout is reviewed when the sudoers file is reviewed.
  5. Confirm that the value is recorded in the baseline.
- **Expected Result:** The credential is cached for a short, defined period.
- **Evidence:** The sudoers configuration and the baseline.
- **Remediation:** Set `timestamp_timeout` to the defined period, and apply the
  change through `visudo`. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-11, Device Lock —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SUDO-006 The sudo `secure_path` Is Set

- **Requirement:** The `secure_path` setting is set to a defined and minimal
  list of directories, and the user's own `PATH` is not used.
- **Security Objective:** A sudo command resolves to the binary the
  administrator intended, not to one placed by a user.
- **Risk:** A sudo that uses the user's `PATH` can be made to run a different
  binary than the one the rule names, by placing a file with the same name
  earlier in the path. This is a standard privilege escalation technique.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective sudoers configuration and identify the `secure_path`
     setting.
  2. Confirm that `secure_path` is set, and that it contains only the
     directories the baseline requires.
  3. Confirm that the directories in `secure_path` are not writable by
     unprivileged users.
  4. Confirm that the user's `PATH` is not used, by confirming that
     `secure_path` is set and that `env_reset` is enabled.
  5. Confirm that the value is recorded in the baseline.
- **Expected Result:** `secure_path` is set to a minimal, protected list.
- **Evidence:** The sudoers configuration and the directory permissions.
- **Remediation:** Set `secure_path` and enable `env_reset` through `visudo`.
  Apply the change with a tested rollback, because a misconfigured path can
  prevent sudo commands from running.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SUDO-007 Editors and Other Escape Paths Are Restricted

- **Requirement:** The editors and other programs that can be used to escape
  sudo are not permitted, or are permitted only with restrictions that prevent
  escape.
- **Security Objective:** A permitted sudo command cannot be used to obtain a
  shell or to edit a protected file.
- **Risk:** An editor invoked through sudo can be used to open a shell or to
  edit any file. A pager can be used to run a shell. A package manager can be
  used to run arbitrary commands. Each is a standard escalation path.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective sudoers configuration and identify the permitted
     commands.
  2. Confirm that no editor, pager, shell or package manager is permitted
     without restriction.
  3. Where such a program must be permitted, confirm that it is restricted so
     that it cannot escape: for editors and pagers, the `NOEXEC` tag prevents
     executing other programs (shells) from within them. Note the limit of this
     restriction: an editor running as root can still directly read and modify
     any file, so `NOEXEC` does not make a sudo editor safe — the residual risk
     must be accepted explicitly or the editor removed from sudoers.
  4. Confirm that the restriction is tested, and that the test result is
     recorded.
  5. Confirm that the list of permitted programs is reviewed when the
     sudoers file is reviewed.
- **Expected Result:** No permitted command provides an unrestricted escape
  path.
- **Evidence:** The sudoers listing, the restriction configuration, and the
  test record.
- **Remediation:** Remove the unrestricted programs. Where one is unavoidable,
  restrict it with `NOEXEC` and the other tags and record the residual risk (for
  an editor, direct root file modification remains possible). Apply the change
  with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53 Rev. 5,
  CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-SUDO-008 The sudo Group Is Managed

- **Requirement:** Membership of the group that grants sudo access is restricted
  to the authorised administrators, and the membership is reviewed.
- **Security Objective:** sudo access is held only by those who are authorised
  to have it.
- **Risk:** A group that grants sudo access accumulates members over time, and
  each member holds the full privileges of the group. A member who no longer
  needs sudo access retains it until someone removes them.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the group that grants sudo access. On most distributions this is
     the `sudo` or `wheel` group, named in `/etc/sudoers`.
  2. List the members of the group. `getent group <group>` reports the
     members and requires no administrative privilege.
  3. Compare the membership against the account register, and list the members
     who are not authorised.
  4. Confirm that the review of membership is performed at the defined
     interval, and that the result is recorded.
  5. Confirm that a change to membership is made through the request and
     approval process.
- **Expected Result:** The sudo group contains only authorised administrators.
- **Evidence:** The group listing, the comparison result, and the review record.
- **Remediation:** Remove the unauthorised members, and establish the review
  interval. Apply the change with a rollback, because removing a member who is
  currently connected does not terminate their session.
- **References:** NIST SP 800-53 Rev. 5, AC-2, Account Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-SUDO-001 | The sudoers Files Are Protected | Required | NOT-TESTED | | | | |
| LNX-SUDO-002 | Least Privilege Is Applied in sudoers | Required | NOT-TESTED | | | | |
| LNX-SUDO-003 | NOPASSWD Is Restricted | Required | NOT-TESTED | | | | |
| LNX-SUDO-004 | sudo Use Is Logged | Required | NOT-TESTED | | | | |
| LNX-SUDO-005 | The sudo Session Timeout Is Set | Required | NOT-TESTED | | | | |
| LNX-SUDO-006 | The sudo `secure_path` Is Set | Required | NOT-TESTED | | | | |
| LNX-SUDO-007 | Editors and Other Escape Paths Are Restricted | Required | NOT-TESTED | | | | |
| LNX-SUDO-008 | The sudo Group Is Managed | Required | NOT-TESTED | | | | |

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
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — various vendor licence

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
