# Linux Kernel Security

## Metadata

- **Checklist ID:** LNX-KERNEL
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

The kernel is the trusted computing base of the host: every process, every file
access and every network connection passes through it. A weakness in the kernel, or
a kernel configured to permit unsafe behaviour, is a weakness of the whole host. This
checklist covers the loading of kernel modules, the kernel parameters that affect
security, the memory protection features, the auditing of kernel events, the
filtering of system calls, the kernel lockdown mode and the currency of the kernel
version.

## 2. Scope

**In scope**

- The loading and unloading of kernel modules
- The kernel parameters that affect security
- Address space layout randomisation
- The no-execute and execution-protection features
- The auditing of kernel and system events
- The filtering of system calls with seccomp
- The kernel lockdown mode
- The currency of the kernel version

**Out of scope**

- The universal server requirements — see
  [General Server Hardening](server-hardening.md)
- The SSH daemon — see [Linux SSH Security](linux-ssh-security.md)
- The host firewall — see Linux Firewall Security
- The package management cycle — see
  [Linux Package Management and Updates](linux-package-management.md)
- Mandatory access control — see
  [Linux Server Hardening](linux-server-hardening.md)

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the kernel
version state that dependency, because the available features and the configuration
directives differ between kernel versions.

Some controls require kernel features that are only available from a specific
version; where a feature is not available, the control is recorded as not
applicable with a justification, and the residual risk is recorded.

## 4. Prerequisites

- **Access required:** read access to the kernel configuration, the module list and
  the kernel parameters, and administrative privilege on the server.
- **Permissions:** read access in a non-privileged role for `sysctl` and `lsmod`;
  administrative privilege for reading the kernel configuration and the boot
  parameters.
- **Preparation:** record the distribution, the kernel version, and the hardware
  platform of each server, because the available features and the configuration
  directives differ between kernels and between platforms.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control loads or unloads a module or changes a
kernel parameter.

## 5. Security Checklist

### LNX-KERNEL-001 Kernel Module Loading Is Restricted

- **Requirement:** The loading of kernel modules is restricted to the modules the
  host requires, module loading is not permitted by unprivileged users, and the
  module loading configuration is protected.
- **Security Objective:** A process cannot load a kernel module that gives it
  kernel-level capability.
- **Risk:** An unrestricted module loading configuration permits any user to load
  a module, and a loadable module has full access to the kernel. A module that is
  not required is a module that is not reviewed.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the module loading configuration. On Linux, `/etc/modprobe.d/` and
     `/etc/modules-load.d/` hold the configuration, and `lsmod` lists the loaded
     modules.
  2. Confirm that unprivileged users cannot load modules. The `CAP_SYS_MODULE`
     capability is required to load a module, and the kernel parameter
     `kernel.modules_disabled` disables module loading entirely once set.
  3. Confirm that the module loading configuration is protected from modification
     by an unprivileged user.
  4. Confirm that the list of loaded modules is reviewed against the baseline for
     the host's role.
- **Expected Result:** Module loading is restricted, unprivileged users cannot
  load modules, and the configuration is protected.
- **Evidence:** The module configuration, the loaded module list, and the file
  permissions.
- **Remediation:** Restrict module loading, protect the configuration, and review
  the loaded modules. Apply the change with a tested rollback, because disabling
  module loading can prevent a driver from loading.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide to
  General Server Security, Section 3.3 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-KERNEL-002 Kernel Parameters Are Set to Secure Values

- **Requirement:** The kernel parameters that affect the security of the host are
  set to the values the baseline requires, and the parameters are applied at boot
  and cannot be changed by an unprivileged user.
- **Security Objective:** The kernel's security-relevant behaviour is set
  deliberately rather than by default.
- **Risk:** The kernel's default parameters are optimised for compatibility, and
  several of them permit behaviour that a production host should not allow: source
  routing, ICMP redirects, and the ability to read kernel memory.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the effective values of the security-relevant parameters. `sysctl -a`
     reports all parameters and their values; `sysctl <name>` reports a single
     parameter. Both require no administrative privilege to read.
  2. Compare the values against the baseline, and record the parameters that
     differ.
  3. Confirm that the parameters are set at boot, in `/etc/sysctl.conf` or in a
     file under `/etc/sysctl.d/`, and that the files are not writable by an
     unprivileged user.
  4. Confirm that the parameters cannot be changed by an unprivileged user, and
     that a change is audited.
- **Expected Result:** The security-relevant kernel parameters match the baseline,
  are applied at boot, and cannot be changed unprivileged.
- **Evidence:** The parameter listing, the baseline, and the boot-time
  configuration.
- **Remediation:** Set the parameters in the baseline file and apply them with
  `sysctl --system` or a reboot, and confirm the effective values. Apply the
  change in a maintenance window, because some parameter changes affect network
  behaviour.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.3
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-KERNEL-003 Address Space Layout Randomisation Is Enabled

- **Requirement:** Address space layout randomisation is enabled for the kernel and
  for user-space processes, and the setting is applied at boot and cannot be
  disabled by an unprivileged user.
- **Security Objective:** The location of code and data in memory is unpredictable.
- **Risk:** A host with address space layout randomisation disabled permits an
  attacker who has a memory corruption vulnerability to predict where code and
  data reside, and to build a reliable exploit.
- **Applicability:** Applies to every Linux server whose kernel supports address
  space layout randomisation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the effective value of the randomisation parameters. `sysctl
     kernel.randomize_va_space` reports the value and requires no administrative
     privilege.
  2. Confirm that the value is the value the baseline requires, which is the
     value that enables randomisation for the kernel and for user space.
  3. Confirm that the parameter is set at boot, in `/etc/sysctl.conf` or in a file
     under `/etc/sysctl.d/`, and that the files are not writable by an
     unprivileged user.
  4. Confirm that the parameter cannot be changed by an unprivileged user.
- **Expected Result:** Address space layout randomisation is enabled and protected.
- **Evidence:** The parameter value and the boot-time configuration.
- **Remediation:** Set the parameter in the baseline file and apply it, and
  confirm the effective value. Apply the change in a maintenance window.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.3
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-KERNEL-004 Execution Protection Is Enabled

- **Requirement:** The no-execute and execution-protection features of the platform
  are enabled, the kernel is configured to use them, and they are not disabled by
  a kernel parameter.
- **Security Objective:** A page of memory that holds data cannot be executed.
- **Risk:** A host with execution protection disabled permits an attacker to
  execute code from a data page, which is the basis of many memory corruption
  exploits.
- **Applicability:** Applies to every Linux server whose platform supports
  execution protection.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the platform supports execution protection, and that it is
     enabled in the firmware.
  2. Confirm that the kernel is configured to use it. The kernel parameters and
     the kernel configuration record the setting.
  3. Confirm that no kernel parameter disables it. On systems that boot with
     GRUB, the kernel parameters in `/etc/default/grub` must not include a
     parameter that disables execution protection.
  4. Confirm that the setting is applied at boot and cannot be changed by an
     unprivileged user.
- **Expected Result:** Execution protection is enabled and used by the kernel.
- **Evidence:** The firmware setting, the kernel configuration and the boot
  parameters.
- **Remediation:** Enable execution protection in the firmware and the kernel, and
  remove any kernel parameter that disables it. Apply the change with a tested
  rollback, because changing the execution protection setting requires a reboot.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.3
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-KERNEL-005 Kernel Events Are Audited

- **Requirement:** The kernel audit subsystem is enabled, the audit rules that the
  baseline requires are loaded, and the audit records are forwarded to the central
  store.
- **Security Objective:** Security-relevant kernel events are recorded and
  retained.
- **Risk:** A kernel that does not audit produces no record of the events that
  matter most: module loading, privilege changes, file access and system call
  execution. Without the record, an investigation cannot reconstruct what
  happened.
- **Applicability:** Applies to every Linux server whose kernel supports the audit
  subsystem.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the audit subsystem is enabled and running. `auditctl -s`
     reports the status and requires administrative privilege.
  2. Confirm that the audit rules are loaded. `auditctl -l` lists the rules and
     requires administrative privilege.
  3. Confirm that the rules match the baseline for the host's role.
  4. Confirm that the audit records are forwarded to the central store, and that
     the forwarding is verified to be operating.
  5. Confirm that the audit daemon starts on boot and is enabled.
- **Expected Result:** The audit subsystem is enabled, the baseline rules are
  loaded, and the records are forwarded.
- **Evidence:** The audit status, the rule listing, and the forwarding
  configuration.
- **Remediation:** Enable the audit subsystem, load the baseline rules, and
  configure the forwarding. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### LNX-KERNEL-006 Seccomp Filtering Is Applied to Services

- **Requirement:** Every service that the baseline requires to be filtered runs
  under a seccomp profile that restricts the system calls it may make, and the
  profile is enforced rather than in audit mode.
- **Security Objective:** A service can make only the system calls its function
  needs.
- **Risk:** A service running without a seccomp profile can make every system call
  the kernel offers, and a vulnerability in the service can be turned into a
  kernel-level exploit through a system call that the service never needed.
- **Applicability:** Applies to every Linux server whose kernel supports seccomp.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each service in the inventory, confirm whether a seccomp profile is
     applied. On systemd, the `SystemCallFilter=` directive in the unit file
     applies the profile.
  2. Confirm that the profile restricts the system calls to those the service
     requires.
  3. Confirm that the profile is enforced, and is not in audit or complain mode.
  4. Confirm that the profile is not writable by an unprivileged user.
- **Expected Result:** Every required service runs under an enforced seccomp
  profile.
- **Evidence:** The unit files and the seccomp profiles.
- **Remediation:** Add the seccomp profile to the unit, and confirm the service
  starts and operates correctly. Apply the change with a tested rollback, because
  a profile that is too restrictive can prevent the service from starting.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.3
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-KERNEL-007 Kernel Lockdown Mode Is Enabled

- **Requirement:** The kernel is booted in lockdown mode, the mode is not disabled
  by a kernel parameter, and the mode restricts the interfaces that permit
  modification of the running kernel.
- **Security Objective:** The running kernel cannot be modified through interfaces
  that would otherwise permit it.
- **Risk:** A kernel without lockdown permits a privileged process to modify the
  running kernel through interfaces such as `/dev/mem`, `/dev/kmem` and the
  kexec system call. A compromised privileged process can use those interfaces to
  install a rootkit.
- **Applicability:** Applies to every Linux server whose kernel supports lockdown
  mode.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the lockdown state. The file `/sys/kernel/security/lockdown` reports
     the current mode and requires read access to the security filesystem.
  2. Confirm that the mode is the mode the baseline requires, which is the mode
     that restricts modification of the running kernel.
  3. Confirm that no kernel parameter disables lockdown. On systems that boot with
     GRUB, the kernel parameters in `/etc/default/grub` must not include a
     parameter that disables lockdown.
  4. Confirm that the mode is applied at boot and cannot be changed by an
     unprivileged user.
- **Expected Result:** The kernel is in lockdown mode, and the mode is protected.
- **Evidence:** The lockdown state file and the boot parameters.
- **Remediation:** Enable lockdown mode in the kernel configuration and the boot
  parameters, and confirm the effective state. Apply the change with a tested
  rollback, because lockdown mode can prevent some management tools from
  operating.
- **References:** NIST SP 800-53 Rev. 5, SI-7, Software, Firmware and Information
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.3 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-KERNEL-008 The Kernel Version Is Supported and Current

- **Requirement:** The running kernel is a version that the vendor still supports,
  and the kernel is within the supported range for the distribution.
- **Security Objective:** The host receives security fixes for its kernel.
- **Risk:** An unsupported kernel does not receive security fixes. The same is true
  of a supported distribution running an unsupported kernel, which is a common
  state on long-running hosts.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the running kernel version. `uname -r` reports the running kernel
     and requires no administrative privilege.
  2. Confirm the distribution and version. `cat /etc/os-release` reports the
     `NAME` and `VERSION_ID` and requires no administrative privilege.
  3. Confirm that the kernel is within the vendor's supported range for the
     distribution, and record the support status and the end of support date.
  4. Confirm that the update mechanism is configured to install kernel security
     updates, and that the mechanism is enabled.
- **Expected Result:** The kernel is supported, and the update mechanism is
  configured.
- **Evidence:** The version inventory, the support status, and the update mechanism
  configuration.
- **Remediation:** Upgrade the kernel to a supported version, with the rollback
  retained. Apply the change in a maintenance window, because a kernel upgrade
  requires a reboot.
- **References:** NIST SP 800-53 Rev. 5, SI-2, Flaw Remediation —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.1
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-KERNEL-001 | Kernel Module Loading Is Restricted | Required | NOT-TESTED | | | | |
| LNX-KERNEL-002 | Kernel Parameters Are Set to Secure Values | Required | NOT-TESTED | | | | |
| LNX-KERNEL-003 | Address Space Layout Randomisation Is Enabled | Required | NOT-TESTED | | | | |
| LNX-KERNEL-004 | Execution Protection Is Enabled | Required | NOT-TESTED | | | | |
| LNX-KERNEL-005 | Kernel Events Are Audited | Required | NOT-TESTED | | | | |
| LNX-KERNEL-006 | Seccomp Filtering Is Applied to Services | Required | NOT-TESTED | | | | |
| LNX-KERNEL-007 | Kernel Lockdown Mode Is Enabled | Required | NOT-TESTED | | | | |
| LNX-KERNEL-008 | The Kernel Version Is Supported and Current | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- NIST SP 800-123, _Guide to General Server Security_ (2017) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- CIS Controls v8.1 — <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — various vendor

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
