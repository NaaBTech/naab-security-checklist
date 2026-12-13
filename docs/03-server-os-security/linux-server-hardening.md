# Linux Server Hardening

## Metadata

- **Checklist ID:** LNX-HARDEN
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

Linux server hardening is the practice of reducing the attack surface of a Linux host to
the functions its role requires, and of configuring the remaining functions securely.
The requirements here are Linux-specific; the universal requirements that apply to every
server regardless of operating system are in
[General Server Hardening](server-hardening.md).

## 2. Scope

**In scope**

- Distribution and kernel version currency
- Boot and bootloader protection
- Service minimisation and systemd unit configuration
- User and group configuration
- PAM configuration
- Mandatory access control
- Kernel parameters
- Filesystem mount options
- Time synchronisation
- Audit and logging

**Out of scope**

- The universal server requirements — see
  [General Server Hardening](server-hardening.md)
- SSH daemon configuration — see [Linux SSH Security](linux-ssh-security.md)
- The host firewall — see Linux Firewall Security
- The package management cycle — see
  Linux Package Management and Updates

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the distribution or
the kernel version state that dependency, because the configuration directives and the
available features differ between distributions and between kernel versions.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server, and the
  distribution and kernel version of each.
- **Preparation:** record the distribution, the version, the kernel version, and the
  role of each server.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. No control restarts a service or changes a configuration.

## 5. Security Checklist

### LNX-HARDEN-001 The Distribution and Kernel Are Supported and Current

- **Requirement:** The server runs a distribution and kernel version that the vendor
  still supports, and the kernel is within the supported range for the distribution.
- **Security Objective:** The host receives security fixes for its operating system.
- **Risk:** An unsupported distribution or kernel does not receive security fixes. The
  same is true of a supported distribution running an unsupported kernel, which is a
  common state on long-running hosts.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the distribution and version. `cat /etc/os-release` reports the
     `NAME` and `VERSION_ID` and requires no administrative privilege.
  2. Confirm the kernel version. `uname -r` reports the running kernel and requires
     no administrative privilege.
  3. Confirm that the distribution and the kernel are within the vendor's supported
     range, and record the support status and the end of support date.
  4. Confirm the update mechanism is configured to install security updates, and that
     the mechanism is enabled.
- **Expected Result:** The distribution and kernel are supported, and the update
  mechanism is configured.
- **Evidence:** The version inventory, the support status, and the update mechanism
  configuration.
- **Remediation:** Upgrade the distribution or the kernel to a supported version, with
  the rollback retained. Apply the change in a maintenance window, because a kernel
  upgrade requires a reboot.
- **References:** NIST SP 800-53 Rev. 5, SI-2, Flaw Remediation —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide to
  General Server Security, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-002 The Bootloader Is Protected

- **Requirement:** The bootloader is protected by a password, and the boot parameters
  cannot be modified without that password, and the server does not boot from
  removable media unless the boot order is protected.
- **Security Objective:** A person with physical access to the host cannot boot it
  into a state that bypasses the operating system's access controls.
- **Risk:** A bootloader that can be edited at boot time allows a user to boot a
  different kernel, to pass parameters that disable security features, or to boot
  from a removable device. Physical access to the host then yields full control of it.
- **Applicability:** Applies to every Linux server with a bootloader that supports
  password protection.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the bootloader in use. On most distributions, `grub` or `grub2` is the
     bootloader, and the configuration is in `/etc/default/grub` and
     `/boot/grub/grub.cfg`; read access to these files requires administrative
     privilege.
  2. Confirm that a password is set for the bootloader, and that the password is not
     the default.
  3. Confirm that the boot parameters cannot be edited without the password, and that
     the password is required to boot a non-default entry.
  4. Confirm the boot order, and that removable media is not the first boot device.
  5. Confirm that the bootloader configuration file is not writable by an
     unprivileged user.
- **Expected Result:** The bootloader is password-protected, the parameters cannot be
  edited without it, and the boot order does not prefer removable media.
- **Evidence:** The bootloader configuration, the file permissions, and the boot order.
- **Remediation:** Set the bootloader password, restrict the editing of boot
  parameters, and correct the boot order. Apply the change with a rollback, because a
  lost bootloader password requires physical access to recover.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-003 Unnecessary Services and Units Are Disabled

- **Requirement:** Every enabled systemd unit is required by the host's role, and every
  unit that is not required is disabled or removed.
- **Security Objective:** The host's attack surface is limited to the functions its
  role needs.
- **Risk:** Every enabled service is a process that parses input and holds a socket.
  A service that is not required is one that is not patched, and it is usually the
  service through which a host is compromised.
- **Applicability:** Applies to every Linux server that uses systemd. A server that
  uses a different init system records the equivalent mechanism.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the security baseline for the host's role and distribution, and record
     its identifier and version.
  2. Compare the enabled units against the baseline. `systemctl list-unit-files
     --state=enabled` lists the enabled units and requires read access to the systemd
     configuration.
  3. Confirm that every enabled unit is in the baseline, and that every unit in the
     baseline is present.
  4. Count the units that are enabled but not in the baseline, and record them.
  5. Confirm that the baseline is versioned and that a change to it requires review.
- **Expected Result:** The enabled units match the baseline for the role.
- **Evidence:** The baseline identifier and version, the unit listing, and the
  comparison result.
- **Remediation:** Disable or remove the units that are not in the baseline, and
  confirm that the units the role requires are present. Disable a unit before
  removing it, because removal cannot be reversed without reinstalling.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.1
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-004 Mandatory Access Control Is Enabled and Enforcing

- **Requirement:** A mandatory access control mechanism — SELinux or AppArmor — is
  enabled, is in enforcing mode, and is not disabled by a kernel parameter.
- **Security Objective:** A compromised process cannot access resources that its
  policy does not permit, even if the process has the privileges of its user.
- **Risk:** A mandatory access control mechanism that is installed but not enforcing
  provides no protection and a false sense of security. A mechanism that is disabled
  by a kernel parameter is disabled in a way that the configuration files do not
  reveal.
- **Applicability:** Applies to every Linux server. A distribution that does not
  support mandatory access control records the control as not applicable with a
  justification, and the residual risk is recorded.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the mechanism in use. `sestatus` reports the SELinux state and mode;
     `aa-status` reports the AppArmor state and the profiles loaded. Both commands
     require read access to the kernel state.
  2. Confirm that the mechanism is enabled and in enforcing mode, and that it is not
     disabled by a kernel parameter. On systems that boot with GRUB, the kernel
     parameters in `/etc/default/grub` must not include `selinux=0` or
     `apparmor=0`.
  3. Confirm that the profiles that are loaded are the ones the baseline requires,
     and that no profile is in complain mode.
  4. Confirm that the mechanism starts on boot and cannot be disabled by an
     unprivileged user.
- **Expected Result:** Mandatory access control is enabled, enforcing, and not
  disabled by a kernel parameter.
- **Evidence:** The status output, the kernel parameters, and the profile list.
- **Remediation:** Enable the mechanism and set it to enforcing mode, and remove any
  kernel parameter that disables it. Setting the mechanism to enforcing mode on a
  system that has never enforced can cause services to fail, so first set it to
  permissive mode, review the denials, and then set it to enforcing.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-005 Baseline Sysctl Configuration Is Persisted and Protected From Tampering

- **Requirement:** A baseline `sysctl` configuration profile is deployed persistently in
  `/etc/sysctl.d/` (or `/etc/sysctl.conf`), applied cleanly at boot without conflicting
  drop-in overrides, and protected by `root:root` ownership and non-world/group-writable
  permissions; specific kernel security parameter values and runtime protections are
  assessed separately under `LNX-KERNEL-002`.
- **Security Objective:** Ensure the server's sysctl hardening baseline survives reboots,
  cannot be silently overridden by lower-precedence drop-in files, and cannot be modified
  by non-root accounts.
- **Risk:** Ad-hoc `sysctl -w` changes are lost on reboot, and poorly ordered or writable
  `/etc/sysctl.d/` drop-in files allow configuration drift or tampering to revert kernel
  hardening silently.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List all active configuration files in precedence order using `sysctl --system` (as
     root in dry-run/inspection or by reviewing `/etc/sysctl.conf`, `/etc/sysctl.d/*.conf`,
     `/run/sysctl.d/*.conf`, and `/usr/lib/sysctl.d/*.conf`) and confirm no higher-priority
     drop-in overrides the hardening baseline.
  2. Verify ownership and permissions of `/etc/sysctl.conf` and `/etc/sysctl.d/*.conf`
     (`stat -c '%a %U:%G %n' /etc/sysctl.conf /etc/sysctl.d/*.conf`): all files are owned
     by `root:root` with mode `0644` or stricter.
  3. Confirm that running `sysctl` values match the persisted baseline rather than relying
     on ephemeral runtime `sysctl -w` edits (cross-reference `LNX-KERNEL-002` for parameter
     values).
- **Expected Result:** The sysctl hardening baseline is persisted in root-owned,
  non-writable drop-in files without conflicting overrides and matches effective runtime
  state.
- **Evidence:** File permission listing, `sysctl --system` precedence review, and baseline
  diff output.
- **Remediation:** Consolidate baseline settings into a numbered drop-in file such as
  `/etc/sysctl.d/99-hardening.conf` owned by `root:root` (`chmod 0644`), remove
  conflicting overrides, and apply with `sysctl --system` in a maintenance window.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.3
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-006 Filesystem Mount Options Are Set to Secure Values

- **Requirement:** The filesystems are mounted with the options the baseline requires,
  including the options that prevent the execution of files, the creation of device
  nodes and the setting of setuid bits where the filesystem does not need them.
- **Security Objective:** A filesystem that does not need to execute code cannot be
  used to execute it.
- **Risk:** A filesystem mounted without the `noexec`, `nodev` and `nosuid` options
  allows a user who can write to it to execute a program, to create a device node, or
  to run a setuid binary. The most common case is `/tmp`, which is writable by
  everyone and is therefore the natural place for an attacker to put an executable.
- **Applicability:** Applies to every Linux server. The options are set per filesystem
  and per role, and the baseline states which options apply to which filesystem.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the mount options for every filesystem. `findmnt` displays the mount
     options for each filesystem and requires no administrative privilege.
  2. Compare the options against the baseline, and record the filesystems that
     differ.
  3. Confirm that the options are set in `/etc/fstab` or in the equivalent mount
     configuration, so that they survive a reboot.
  4. Confirm that the options cannot be changed by an unprivileged user.
- **Expected Result:** Every filesystem is mounted with the options the baseline
  requires, and the options survive a reboot.
- **Evidence:** The mount listing, the baseline, and the mount configuration.
- **Remediation:** Set the mount options in the mount configuration and remount the
  filesystem, and confirm the effective options. Apply the change in a maintenance
  window, because remounting a filesystem that a service is using can interrupt it.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.4
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-007 Time Synchronisation Is Configured and Verified

- **Requirement:** The server synchronises its clock to the organisation's designated
  time sources, the synchronisation is verified to be operating, and the time daemon's
  configuration is protected.
- **Security Objective:** The server's clock is trustworthy.
- **Risk:** A server whose clock is not synchronised produces records whose
  timestamps are wrong, and a clock that can be set by an unauthorised source can be
  moved by an attacker.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the time daemon in use and its configuration. `timedatectl show`
     reports the current source and the synchronisation state; `chronyc sources` or
     `ntpq -p` report the configured sources and their state. Both require no
     administrative privilege.
  2. Confirm that the sources are the organisation's designated time sources, and
     that no other source can set the clock.
  3. Confirm that the synchronisation is verified to be operating, and that the
     daemon's configuration is protected from modification by an unprivileged user.
  4. Confirm that the time daemon starts on boot and is enabled.
- **Expected Result:** The server synchronises to the designated sources, the
  synchronisation is verified, and the configuration is protected.
- **Evidence:** The time daemon configuration, the source listing, and the
  synchronisation state.
- **Remediation:** Configure the designated sources, and protect the configuration.
  Apply the change with a rollback, because a misconfigured time source stops
  synchronisation.
- **References:** NIST SP 800-53 Rev. 5, AU-8, Time Stamps —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; IETF RFC 5905, Network Time
  Protocol Version 4 — <https://www.rfc-editor.org/info/rfc5905>

### LNX-HARDEN-008 The Host's Configuration Is Monitored for Change

- **Requirement:** The effective configuration of the host is compared against the
  baseline at a defined interval, and a change is detected and reviewed.
- **Security Objective:** A change to the host's configuration is detected before it
  is relied upon.
- **Risk:** A host that is hardened on the day it is built drifts afterwards, and a
  drift that is not detected becomes the new baseline.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a comparison tool is configured and that it runs at a defined
     interval.
  2. Confirm that the comparison covers the security-relevant settings, and that the
     result is delivered to a person who can act on it.
  3. Confirm that a change to the configuration is detected, and that the detection
     produces a review.
  4. Confirm that the baseline is versioned and that a change to it requires review.
- **Expected Result:** The configuration is monitored for change, and a change is
  detected and reviewed.
- **Evidence:** The comparison tool configuration, the comparison results, and the
  review record.
- **Remediation:** Configure the comparison tool and schedule it. Where a tool cannot
  be deployed, perform a manual review at a shorter interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 2.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-HARDEN-009 Changes to the Host Are Authorised, Attributable and Reversible

- **Requirement:** Every change to the host's configuration is made through a
  process that identifies the person who made it, is reviewed by a second authorised
  person where the change affects a security control, and can be reversed to the
  previous configuration.
- **Security Objective:** A change to the host is attributable and reversible.
- **Risk:** A change made directly on a production host leaves no history that can be
  reconstructed and cannot be reversed quickly during an incident.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a change process exists for the host, and that it identifies the
     person who made the change and the person who reviewed it.
  2. Select three changes from the period and confirm that each has an author, a
     reviewer and a deployment record.
  3. Confirm that the deployed configuration matches the recorded source, by
     comparing the running configuration with the configuration management system's
     record.
  4. Confirm that a rollback procedure exists and that the previous configuration is
     retrievable.
- **Expected Result:** Every change is authorised, attributable and reversible, and
  the deployed state matches the recorded source.
- **Evidence:** The change process, the change record for three sampled changes, the
  configuration comparison, and the rollback procedure.
- **Remediation:** Move the host's configuration under a change process with
  authorisation and review. Where a change is made during an incident, record it
  retrospectively with the reason and the approver.
- **References:** NIST SP 800-53 Rev. 5, CM-3, Configuration Change Control —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 2.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-HARDEN-001 | The Distribution and Kernel Are Supported and Current | Required | NOT-TESTED | | | | |
| LNX-HARDEN-002 | The Bootloader Is Protected | Required | NOT-TESTED | | | | |
| LNX-HARDEN-003 | Unnecessary Services and Units Are Disabled | Required | NOT-TESTED | | | | |
| LNX-HARDEN-004 | Mandatory Access Control Is Enabled and Enforcing | Required | NOT-TESTED | | | | |
| LNX-HARDEN-005 | Baseline Sysctl Configuration Is Persisted and Protected From Tampering | Required | NOT-TESTED | | | | |
| LNX-HARDEN-006 | Filesystem Mount Options Are Set to Secure Values | Required | NOT-TESTED | | | | |
| LNX-HARDEN-007 | Time Synchronisation Is Configured and Verified | Required | NOT-TESTED | | | | |
| LNX-HARDEN-008 | The Host's Configuration Is Monitored for Change | Required | NOT-TESTED | | | | |
| LNX-HARDEN-009 | Changes to the Host Are Authorised, Attributable and Reversible | Required | NOT-TESTED | | | | |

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
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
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
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- IETF RFC 5905, _Network Time Protocol Version 4: Protocol and Algorithms
  Specification_ (2010) — <https://www.rfc-editor.org/info/rfc5905> — IETF Trust legal
  provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
