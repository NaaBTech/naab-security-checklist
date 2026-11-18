# Linux Mandatory Access Control

## Metadata

- **Checklist ID:** LNX-MAC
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

Mandatory access control (MAC) constrains what a process may do regardless of the
privileges of its user: a process that is compromised can reach only the
resources its policy permits. SELinux and AppArmor are the two mechanisms in
common use, and both are effective only when they are enabled, in enforcing
mode, and backed by a reviewed policy that covers the services the host runs.

## 2. Scope

**In scope**

- The state and mode of the MAC mechanism
- The profiles and domains that are loaded and enforced
- The booleans and tunables that modify policy behaviour
- The unconfined domains and the processes that run in them
- The policy modules that are loaded
- The denials the mechanism produces and their review
- The authoring and testing of profiles
- The integration of the mechanism with the services the host runs

**Out of scope**

- Whether the mechanism is enabled and enforcing — see
  [Linux Server Hardening](linux-server-hardening.md), control LNX-HARDEN-004
- The host firewall — see [Linux Firewall Security](linux-firewall-security.md)
- The filesystem permissions — see
  [Linux Filesystem Permissions](linux-filesystem-permissions.md)

## 3. Applicability

Every control applies to every Linux server that supports SELinux or AppArmor. A
server whose distribution does not support mandatory access control records the
controls as not applicable with a justification, and the residual risk is
recorded. Controls that depend on the mechanism or the distribution state that
dependency, because the available commands, file paths and policy formats differ
between SELinux and AppArmor and between distributions.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server, and
  read access to the MAC policy and its configuration.
- **Permissions:** read access to the kernel state and the policy store; on
  SELinux systems, read access to `/etc/selinux` and the policy database; on
  AppArmor systems, read access to `/etc/apparmor.d` and `/sys/kernel/security/apparmor`.
- **Preparation:** record the mechanism in use, the distribution, the version
  and the mode of each server, and the services the host runs.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. No control changes a policy mode, loads a module or
relabels a filesystem.

## 5. Security Checklist

### LNX-MAC-001 The MAC Policy Is in Enforcing Mode

- **Requirement:** The mandatory access control mechanism is in enforcing mode,
  and it is not in permissive or disabled mode, and the mode cannot be changed
  to permissive by an unprivileged user.
- **Security Objective:** The policy is enforced, not merely consulted.
- **Risk:** A mechanism in permissive mode logs denials but does not block them,
  which gives a false sense of protection. A mechanism whose mode can be changed
  by an unprivileged user can be disabled by any compromised process.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the mechanism in use and its mode. On SELinux systems, `getenforce`
     reports the current mode and `sestatus` reports the configured mode; both
     require read access to the kernel state. On AppArmor systems, `aa-status`
     reports the mode and the profiles loaded.
  2. Confirm that the mode is enforcing, and that it is not permissive or
     disabled.
  3. Confirm that the configured mode, in `/etc/selinux/config` on SELinux
     systems or in the AppArmor configuration, matches the running mode.
  4. Confirm that no kernel parameter disables the mechanism. On systems that
     boot with GRUB, the kernel parameters in `/etc/default/grub` must not
     include `selinux=0` or `apparmor=0`.
  5. Confirm that the mode cannot be changed by an unprivileged user.
- **Expected Result:** The mechanism is in enforcing mode, the configured mode
  matches, and no kernel parameter disables it.
- **Evidence:** The mode output, the configuration file and the kernel
  parameters.
- **Remediation:** Set the mode to enforcing in the configuration file and
  apply it, and remove any kernel parameter that disables the mechanism. Where
  the mechanism has never enforced, first set it to permissive, review the
  denials, and then set it to enforcing.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide
  to General Server Security, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-MAC-002 Every Service Has a MAC Profile in Enforcing Mode

- **Requirement:** Every service that the host runs has a mandatory access control
  profile or domain, and the profile is in enforcing mode, and no profile is in
  complain mode.
- **Security Objective:** No service runs without the constraint of the policy.
- **Risk:** A service that runs in an unconfined or complain-mode profile is
  not constrained by the policy, and a compromise of that service gives the
  attacker the privileges of its user with no further control.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the profiles or domains that are loaded. On SELinux systems,
     `seinfo -t` lists the types and `ps -eZ` shows the context of each
     process; on AppArmor systems, `aa-status` lists the loaded profiles and
     their mode.
  2. Compare the list against the services the host runs, and record the
     services that have no profile.
  3. Confirm that no profile is in complain mode. On SELinux systems, a type
     that is not in enforcing mode is recorded in `/etc/selinux/targeted/contexts`;
     on AppArmor systems, `aa-status` reports the complain-mode profiles.
  4. Confirm that the profiles that are loaded are the ones the baseline requires.
  5. Confirm that a profile added to the baseline requires review.
- **Expected Result:** Every service has a profile in enforcing mode, and no
  profile is in complain mode.
- **Evidence:** The profile listing, the service inventory and the baseline.
- **Remediation:** Install or author the missing profiles, and move the
  complain-mode profiles to enforcing mode after reviewing their denials. Apply
  the change with a rollback, because a profile that is too restrictive can
  prevent a service from starting.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1,
  Control 10, Malware Defenses — <https://www.cisecurity.org/controls>

### LNX-MAC-003 MAC Booleans and Tunables Are Reviewed

- **Requirement:** The booleans and tunables that modify the mandatory access
  control policy are set to the values the baseline requires, and every boolean
  that is enabled is recorded with its justification.
- **Security Objective:** The policy is not loosened by a default-on tunable.
- **Risk:** SELinux booleans and AppArmor tunables default to values chosen for
  compatibility, and several of them permit behaviour that a production host
  should not allow, such as allowing a web server to make outbound connections
  or allowing a container to access the host filesystem.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the booleans or tunables and their values. On SELinux systems,
     `getsebool -a` lists the booleans and their state; on AppArmor systems,
     `aa-status` and the files under `/etc/apparmor.d/tunables` report the
     tunables.
  2. Compare the values against the baseline, and record the booleans that
     differ.
  3. Confirm that every boolean that is enabled is recorded with its
     justification, and that the justification is reviewed.
  4. Confirm that the boolean values are applied at boot, and that they cannot
     be changed by an unprivileged user.
  5. Confirm that a change to a boolean is detected and reviewed.
- **Expected Result:** The booleans and tunables match the baseline, and every
  enabled boolean is justified.
- **Evidence:** The boolean listing, the baseline and the justification record.
- **Remediation:** Set the booleans to the values the baseline requires, and
  record the justification for any that must be enabled. Apply the change with a
  rollback, because a boolean change can affect the behaviour of several
  services.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks>

### LNX-MAC-004 No Unconfined Domain Runs a Network-Facing Service

- **Requirement:** No process that is reachable from the network runs in an
  unconfined domain, and every unconfined process is identified and justified.
- **Security Objective:** A network-facing process is always constrained by
  policy, even if it is compromised.
- **Risk:** A process that runs unconfined is not constrained by the policy at
  all, and a network-facing process that runs unconfined gives an attacker who
  compromises it the privileges of its user with no further control. The
  unconfined domain is the most common place a service ends up when a profile
  is missing or disabled.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the processes that run in an unconfined domain. On SELinux systems,
     `ps -eZ | grep unconfined` reports them; on AppArmor systems, `aa-status`
     reports the unconfined profiles.
  2. Identify the processes that are reachable from the network, and confirm
     that none of them runs unconfined.
  3. Record every unconfined process with its justification, and confirm that
     the justification is reviewed.
  4. Confirm that a process that is started in an unconfined domain is detected.
  5. Confirm that the unconfined domain is not used as a default for new
     services.
- **Expected Result:** No network-facing process runs unconfined, and every
  unconfined process is justified.
- **Evidence:** The process listing, the network exposure and the justification
  record.
- **Remediation:** Constrain the unconfined processes by assigning them a
  profile, and justify any that must remain unconfined. Apply the change with a
  rollback, because assigning a profile to a running process can interrupt it.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide
  to General Server Security, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-MAC-005 Policy Modules Are Controlled and Reviewed

- **Requirement:** The policy modules that are loaded are the ones the baseline
  requires, and every module is versioned, and a change to the loaded modules
  requires review.
- **Security Objective:** The policy is built from a known set of modules.
- **Risk:** A module that is loaded outside the baseline can widen the policy
  silently, and a module that is removed can disable a protection without
  anyone knowing. Modules are the unit in which policy is added and changed.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the loaded policy modules. On SELinux systems, `semodule -l` lists
     the modules; on AppArmor systems, the profiles under `/etc/apparmor.d` are
     the modules.
  2. Compare the list against the baseline, and record the modules that differ.
  3. Confirm that every module is versioned, and that the version is recorded.
  4. Confirm that a change to the loaded modules requires review, and that the
     change is recorded.
  5. Confirm that the modules cannot be loaded or removed by an unprivileged
     user.
- **Expected Result:** The loaded modules match the baseline, and every change
  is reviewed.
- **Evidence:** The module listing, the baseline and the change record.
- **Remediation:** Load the missing modules and remove the unauthorised ones,
  and version the modules. Apply the change with a rollback, because removing a
  module can disable a protection a service depends on.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.2 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-MAC-006 MAC Denials Are Monitored and Reviewed

- **Requirement:** The denials that the mandatory access control mechanism
  produces are collected, and they are reviewed at a defined interval, and a
  denial that indicates an attack is investigated.
- **Security Objective:** A violation of the policy is detected and acted on.
- **Risk:** A denial that is not reviewed is a signal that is lost, and a denial
  that indicates an attack is indistinguishable from one that indicates a
  misconfiguration until it is read. Denials are the mechanism's audit trail.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that denials are collected. On SELinux systems, denials are logged
     to the audit log and to `/var/log/audit/audit.log`; on AppArmor systems,
     they are logged to the kernel log and to `journalctl`.
  2. Confirm that the denials are forwarded to the central store, and that the
     forwarding is verified to be operating.
  3. Confirm that the denials are reviewed at a defined interval, and that the
     review is recorded.
  4. Confirm that a denial that indicates an attack is investigated, and that
     the investigation is recorded.
  5. Confirm that the review covers the denials for every profile, not only for
     the network-facing services.
- **Expected Result:** Denials are collected, forwarded and reviewed, and an
  attack indication is investigated.
- **Evidence:** The log configuration, the forwarding verification and the
  review record.
- **Remediation:** Configure the collection and forwarding of denials, and
  schedule the review. Where forwarding is not available, review the local log
  at a shorter interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, AU-6, Audit Review, Analysis, and
  Reporting — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP
  800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### LNX-MAC-007 Profiles Are Authored and Tested Before Deployment

- **Requirement:** A mandatory access control profile is authored in a test
  environment before it is deployed, and it is tested in complain or permissive
  mode before it is set to enforcing, and the test result is recorded.
- **Security Objective:** A profile is correct before it constrains a service.
- **Risk:** A profile that is deployed directly to enforcing mode can prevent a
  service from starting or can deny a legitimate operation, and the service
  fails in production. A profile that is never tested in a non-enforcing mode
  is a profile whose denials have never been read.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a test environment exists for profile authoring, and that it
     is not the production host.
  2. Confirm that a new profile is first deployed in complain or permissive
     mode, and that the denials it produces are reviewed.
  3. Confirm that the profile is set to enforcing mode only after the denials
     have been reviewed and resolved.
  4. Confirm that the test result is recorded, including the denials that were
     reviewed and the changes that were made.
  5. Confirm that a change to a profile requires review and is tested before
     deployment.
- **Expected Result:** Profiles are authored and tested before deployment, and
  the test result is recorded.
- **Evidence:** The test environment, the denials reviewed and the change record.
- **Remediation:** Establish the authoring and testing process, and apply it to
  the next profile change. Where a profile must be changed in production, first
  set it to complain or permissive mode, review the denials, and then set it to
  enforcing.
- **References:** NIST SP 800-53 Rev. 5, CM-3, Configuration Change Control —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 2.2 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-MAC-008 MAC Is Integrated with the Services the Host Runs

- **Requirement:** The mandatory access control mechanism is integrated with the
  services the host runs, so that each service starts in its profile, uses the
  file contexts the profile requires, and is relabelled when the mechanism is
  updated.
- **Security Objective:** The policy is effective for the services, not only
  present on the host.
- **Risk:** A mechanism that is enabled but not integrated with a service is
  not effective for that service, and the service runs as if the mechanism were
  absent. File contexts that are wrong are the most common cause, and they
  produce denials that are misread as attacks.
- **Applicability:** Applies to every Linux server that supports SELinux or
  AppArmor.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that each service starts in its profile, by checking the process
     context after the service starts.
  2. Confirm that the file contexts the service uses are correct, by running
     the context verification tool for the mechanism. On SELinux systems,
     `restorecon -Rv` reports the files whose context differs from the policy;
     on AppArmor systems, `aa-status` reports the profiles and their
     attachments.
  3. Confirm that a service that is updated is relabelled, and that the
     relabelling is recorded.
  4. Confirm that the integration is tested after a policy update, and that the
     test result is recorded.
  5. Confirm that a service that fails to start in its profile is detected and
     investigated.
- **Expected Result:** The mechanism is integrated with every service, and the
  file contexts are correct.
- **Evidence:** The process contexts, the context verification output and the
  change record.
- **Remediation:** Correct the file contexts and the service integration, and
  test the integration after each policy update. Apply the change with a
  rollback, because a context change can affect several services.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123,
  Section 3.2 — <https://csrc.nist.gov/pubs/sp/800/123/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-MAC-001 | The MAC Policy Is in Enforcing Mode | Required | NOT-TESTED | | | | |
| LNX-MAC-002 | Every Service Has a MAC Profile in Enforcing Mode | Required | NOT-TESTED | | | | |
| LNX-MAC-003 | MAC Booleans and Tunables Are Reviewed | Required | NOT-TESTED | | | | |
| LNX-MAC-004 | No Unconfined Domain Runs a Network-Facing Service | Required | NOT-TESTED | | | | |
| LNX-MAC-005 | Policy Modules Are Controlled and Reviewed | Required | NOT-TESTED | | | | |
| LNX-MAC-006 | MAC Denials Are Monitored and Reviewed | Required | NOT-TESTED | | | | |
| LNX-MAC-007 | Profiles Are Authored and Tested Before Deployment | Required | NOT-TESTED | | | | |
| LNX-MAC-008 | MAC Is Integrated with the Services the Host Runs | Required | NOT-TESTED | | | | |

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

- CIS Controls v8.1 — <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2017) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
