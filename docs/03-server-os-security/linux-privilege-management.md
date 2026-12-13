# Linux Privilege Management

## Metadata

- **Checklist ID:** LNX-PRIV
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

Privilege management is the control over the paths by which an unprivileged user
becomes a privileged one, and over the privileges that the privileged accounts
hold. On a Linux host, privilege is not a single switch but a set of mechanisms
— root, su, sudo, setuid binaries, capabilities and file ownership — and a
weakness in any one of them yields full control.

## 2. Scope

**In scope**

- The root account and its protection
- The `su` command and its restrictions
- Privilege escalation paths and elevation mechanisms
- setuid and setgid binaries
- Linux capabilities
- The sudoers configuration (review only; the full sudo control set is in
  [Linux sudo Security](linux-sudo-security.md))
- Privilege monitoring and detection

**Out of scope**

- The sudo configuration itself — see [Linux sudo Security](linux-sudo-security.md)
- User and group account lifecycle — see
  [Linux User and Group Management](linux-user-group-management.md)
- The host firewall — see Linux Firewall Security

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the
distribution or kernel version state that dependency, because the available
mechanisms and their defaults differ between distributions and between kernel
versions.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server.
- **Permissions:** read access to the account databases, the sudoers files,
  the filesystem metadata and the audit logs.
- **Preparation:** record the distribution and kernel version of each server,
  and the list of authorised privileged accounts.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control changes a privilege or a configuration.

## 5. Security Checklist

### LNX-PRIV-001 The Root Account Is Protected

- **Requirement:** The root account is locked for direct login, its password is
  not used for routine administration, and direct root login is disabled on every
  access path.
- **Security Objective:** Root access is obtained only through a controlled
  elevation mechanism, never through direct authentication.
- **Risk:** An account that can be authenticated directly as root is a single
  credential that yields full control. A root password that is shared is a
  credential that cannot be attributed or revoked.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the root account's password state. On Linux, `passwd -S root`
     reports the status, and a locked account reports `L`.
  2. Confirm that root cannot log in on the console or through any remote
     access path. For SSH, `sshd -T | grep permitrootlogin` reports the
     effective value.
  3. Confirm that no service or script authenticates as root with a password.
  4. Confirm that root's home directory and configuration files are protected
     from modification by other accounts.
  5. Confirm that the root account's use is logged and reviewed.
- **Expected Result:** Root is locked for direct login, and elevation is the
  only path to it.
- **Evidence:** The password status, the access path configuration, and the
  review record.
- **Remediation:** Lock the root account, disable direct root login on every
  access path, and move administration to the elevation mechanism. Apply the
  change with a tested rollback, because locking root while no elevation
  mechanism works locks every administrator out.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.5
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-PRIV-002 The `su` Command Is Restricted

- **Requirement:** The `su` command is restricted to members of a defined group,
  and its use is logged.
- **Security Objective:** The ability to become another user, including root, is
  limited to those who are authorised to do so.
- **Risk:** An unrestricted `su` allows any user who knows a password to
  become any other user. The `su` command is also the simplest path from a
  compromised unprivileged account to root when the root password is known.
- **Applicability:** Applies to every Linux server that provides `su`.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the PAM configuration for `su`. The file is `/etc/pam.d/su`, and
     the `pam_wheel` module restricts `su` to members of a group.
  2. Confirm that `pam_wheel` is enabled and that the group it names is defined.
  3. Confirm that the group is restricted to the authorised administrators.
  4. Confirm that `su` to root requires the root password or is disabled in
     favour of sudo.
  5. Confirm that the use of `su` is recorded in the system log and is
     forwarded to the central store.
- **Expected Result:** `su` is restricted to a defined group and its use is
  logged.
- **Evidence:** The PAM configuration for `su`, the group membership, and the
  log configuration.
- **Remediation:** Enable `pam_wheel` for `su`, restrict the group, and
  configure logging. Apply the change with a rollback, because restricting
  `su` while no elevation mechanism works locks administrators out.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

### LNX-PRIV-003 Privilege Escalation Paths Are Identified and Controlled

- **Requirement:** Every path by which an unprivileged user can obtain elevated
  privileges is identified, and each is authorised and documented.
- **Security Objective:** No privilege escalation path exists that has not been
  deliberately provided.
- **Risk:** Privilege escalation paths accumulate: a sudo rule added for a
  project, a setuid binary installed by a package, a writable file owned by
  root. Each is individually small, and together they are a route to full
  control that no one designed.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the elevation mechanisms in use: sudo, su, setuid and setgid
     binaries, capabilities, and file ownership that grants write to a
     privileged path.
  2. Confirm that each mechanism is authorised and recorded in the privilege
     register.
  3. Confirm that no mechanism exists that is not in the register.
  4. Confirm that the register is reviewed at the defined interval, and that a
     change to it requires authorisation.
  5. Confirm that the enumeration is repeated after every change to the host.
- **Expected Result:** Every escalation path is identified, authorised and
  recorded.
- **Evidence:** The privilege register, the enumeration output, and the review
  record.
- **Remediation:** Build the privilege register from the enumeration, remove
  the paths that are not authorised, and establish the review interval.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 4, Secure Configuration of Enterprise Assets and
  Software — <https://www.cisecurity.org/controls>

### LNX-PRIV-004 setuid and setgid Binaries Are Audited

- **Requirement:** The setuid and setgid binaries on the host are enumerated,
  each is justified by a documented requirement, and unjustified ones are
  removed.
- **Security Objective:** No binary on the host elevates privilege without a
  recorded reason.
- **Risk:** A setuid binary runs with the privileges of its owner, usually
  root, regardless of who invokes it. A setuid binary that is not needed is
  a standing elevation path, and a setuid binary with a vulnerability is a
  route to root that requires no credentials.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the setuid and setgid binaries. `find / -xdev -perm
     /6000 -type f` lists them and requires read access to the filesystem.
  2. Compare the list against the distribution's baseline set, and record the
     binaries that are not in it.
  3. Confirm that each binary that is not in the baseline has a documented
     requirement and a compensating control.
  4. Confirm that binaries that are not needed are removed or have the setuid
     or setgid bit cleared.
  5. Confirm that the enumeration is repeated after every change to the host,
     and that the result is reviewed.
- **Expected Result:** Every setuid and setgid binary is justified, and the
  list matches the baseline plus the recorded exceptions.
- **Evidence:** The enumeration output, the baseline, the exception record, and
  the review record.
- **Remediation:** Remove or de-privilege the unjustified binaries, and
  record the reason for each that is retained. Apply the change with a
  rollback, because removing a setuid binary that a service uses breaks the
  service.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-PRIV-005 Linux Capabilities Are Audited

- **Requirement:** The capabilities granted to processes and files are
  enumerated, each is justified, and capabilities that grant root-equivalent
  power are not granted to unprivileged processes.
- **Security Objective:** Privilege is granted in the smallest unit the
  mechanism allows, and no unprivileged process holds a root-equivalent
  capability.
- **Risk:** Linux capabilities divide root's powers into smaller units, but
  several of them are equivalent to root: `CAP_SYS_ADMIN`, `CAP_DAC_OVERRIDE`
  and `CAP_SYS_PTRACE` among others. A process that holds one of these is a
  root process in practice, and a file with one of them is a setuid binary in
  practice.
- **Applicability:** Applies to every Linux server running a kernel that
  supports capabilities.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the capabilities of running processes. `capsh --print` reports
     the capabilities of the current process; for other processes, read
     `/proc/<pid>/status` and inspect the `CapEff` field.
  2. Enumerate the capabilities of files. `getcap -r /` reports the
     capabilities set on files and requires read access to the filesystem.
  3. Confirm that no unprivileged process holds a capability that is
     root-equivalent, and that each capability that is granted has a documented
     requirement.
  4. Confirm that the capabilities granted to services are set through the
     service manager's configuration rather than through file capabilities,
     where the distribution supports it.
  5. Confirm that the enumeration is repeated after every change to the host.
- **Expected Result:** Capabilities are enumerated, justified, and no
  unprivileged process holds a root-equivalent capability.
- **Evidence:** The capability listing for processes and files, and the
  justification record.
- **Remediation:** Remove the unjustified capabilities, and grant capabilities
  through the service manager where possible. Apply the change with a rollback,
  because removing a capability that a service needs breaks the service.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Linux kernel
  documentation, _Capabilities_ — <https://www.kernel.org/doc/html/latest/>

### LNX-PRIV-006 The sudoers Configuration Is Reviewed

- **Requirement:** The sudoers configuration is reviewed against the principle
  of least privilege, and every rule is justified and documented.
- **Security Objective:** sudo grants only the privileges an account needs, and
  nothing more.
- **Risk:** A sudoers file that grants broad privileges — a wildcard in the
  command list, a rule that permits any command, or a rule that covers a whole
  group — grants more than the account needs. A rule that is added for a
  task and never removed becomes a standing privilege.
- **Applicability:** Applies to every Linux server that uses sudo.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective sudoers configuration. `sudo -l -U <user>` reports the
     commands a user may run and requires administrative privilege.
  2. Confirm that every rule is specific to a command or a command set, and
     that no rule grants all commands.
  3. Confirm that no rule uses a wildcard that matches more than intended, and
     that shell escapes are not possible through the permitted commands.
  4. Confirm that the rules are grouped by role, and that each group has a
     named owner.
  5. Confirm that the review is performed at the defined interval and is
     recorded.
- **Expected Result:** Every sudoers rule is specific, justified and reviewed.
- **Evidence:** The sudoers listing, the rule review, and the review record.
- **Remediation:** Narrow the rules to the specific commands, remove the
  rules that are not needed, and establish the review interval. See
  [Linux sudo Security](linux-sudo-security.md) for the full control set.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security
  Controls v8.1, Control 5 — <https://www.cisecurity.org/controls>

### LNX-PRIV-007 Privilege Use Is Monitored

- **Requirement:** The use of elevated privileges is logged and monitored, and
  an alert is raised on use that is outside the expected pattern.
- **Security Objective:** A use of privilege that is not expected is detected
  before it is relied upon.
- **Risk:** Privilege that is used and not monitored is privilege that can be
  abused without detection. The first sign of a compromised privileged account
  is usually an unusual use of it.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that sudo, su and the elevation mechanisms log their use to the
     system log.
  2. Confirm that the log is forwarded to the central store, and that the
     forwarding is verified to be operating.
  3. Confirm that an alert is configured for use outside the expected pattern,
     such as use by an unexpected account, at an unexpected time, or of an
     unexpected command.
  4. Confirm that the alert is tested, and that the test result is recorded.
  5. Confirm that the log is retained for the defined period, and that it is
     protected from modification.
- **Expected Result:** Privilege use is logged, forwarded and monitored, and
  alerts are tested.
- **Evidence:** The logging configuration, the alert configuration, and the
  test record.
- **Remediation:** Configure logging and forwarding for the elevation
  mechanisms, and configure and test the alerts. Apply the change with a
  rollback, because a misconfigured alert can flood the operations team.
- **References:** NIST SP 800-53 Rev. 5, AU-6, Audit Review, Analysis and
  Reporting — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-PRIV-001 | The Root Account Is Protected | Required | NOT-TESTED | | | | |
| LNX-PRIV-002 | The `su` Command Is Restricted | Required | NOT-TESTED | | | | |
| LNX-PRIV-003 | Privilege Escalation Paths Are Identified and Controlled | Required | NOT-TESTED | | | | |
| LNX-PRIV-004 | setuid and setgid Binaries Are Audited | Required | NOT-TESTED | | | | |
| LNX-PRIV-005 | Linux Capabilities Are Audited | Required | NOT-TESTED | | | | |
| LNX-PRIV-006 | The sudoers Configuration Is Reviewed | Required | NOT-TESTED | | | | |
| LNX-PRIV-007 | Privilege Use Is Monitored | Required | NOT-TESTED | | | | |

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

- CIS Critical Security Controls v8.1, _Account Management_ —
  <https://www.cisecurity.org/controls> — proprietary, member-gated
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- Linux kernel documentation, _Capabilities_ —
  <https://www.kernel.org/doc/html/latest/> — various licence

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
