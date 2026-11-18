# Linux System Services

## Metadata

- **Checklist ID:** LNX-SVC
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

System services are the processes that start at boot and run continuously on a Linux
host, and they are the host's primary interface to the network and to its users. A
service that is not required is a process that parses input and holds a socket for no
reason; a service that runs as the wrong account is a process whose compromise yields
the privileges of that account. This checklist covers the inventory, configuration and
monitoring of those services on a Linux host.

## 2. Scope

**In scope**

- The inventory of enabled and running services
- The disabling of services not required by the host's role
- The accounts under which services run
- The hardening of individual service units
- Socket activation and the sockets it exposes
- Timer units and scheduled tasks
- Service restart policies
- The monitoring of service state and availability

**Out of scope**

- The universal server requirements — see
  [General Server Hardening](server-hardening.md)
- The SSH daemon — see [Linux SSH Security](linux-ssh-security.md)
- The host firewall — see Linux Firewall Security
- The package management cycle — see
  [Linux Package Management and Updates](linux-package-management.md)

## 3. Applicability

Every control applies to every Linux server that uses systemd as its init system.
A server that uses a different init system records the controls as applicable with
the equivalent mechanism documented.

Controls that depend on the systemd version state that dependency, because the unit
directives and the available features differ between versions.

## 4. Prerequisites

- **Access required:** read access to the systemd unit configuration and to the
  service state, and administrative privilege on the server.
- **Permissions:** read access in a non-privileged role for `systemctl` queries of
  state; administrative privilege for reading unit files under `/etc/systemd/`.
- **Preparation:** record the distribution, the systemd version, and the role of
  each server. Obtain the security baseline for the host's role, which lists the
  units that are required.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control restarts a service or changes a configuration.

## 5. Security Checklist

### LNX-SVC-001 A Service Inventory Is Maintained and Reviewed

- **Requirement:** An inventory of every enabled and every running service on the
  host is maintained, records the unit name, the purpose, the account it runs under,
  the sockets it holds and the owner, and is reviewed at a defined interval.
- **Security Objective:** Every service on the host is known and accounted for.
- **Risk:** A service that is not in the inventory is a service that is not
  patched, not monitored and not reviewed. The inventory is the precondition for
  every other control in this checklist.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that an inventory exists and is current, and record its location and
     its last review date.
  2. Confirm that the inventory covers every enabled unit. `systemctl
     list-unit-files --state=enabled` lists the enabled units and requires read
     access to the systemd configuration.
  3. Confirm that the inventory covers every running unit. `systemctl
     list-units --type=service --state=running` lists the running services and
     requires read access to the systemd state.
  4. Confirm that each entry records the unit name, the purpose, the account, the
     sockets and the owner.
  5. Confirm that the inventory is reviewed at a defined interval, and that the
     review is recorded.
- **Expected Result:** The inventory is complete, current and reviewed.
- **Evidence:** The inventory, the unit listings and the review record.
- **Remediation:** Create or correct the inventory, and schedule the review. Where
  the inventory cannot be automated, perform a manual review at a shorter
  interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-8, System Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide to
  General Server Security, Section 2.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SVC-002 Unnecessary Services Are Disabled or Removed

- **Requirement:** Every enabled unit is required by the host's role, and every unit
  that is not required is disabled and, where it is not needed again, removed.
- **Security Objective:** The host's attack surface is limited to the functions its
  role needs.
- **Risk:** Every enabled service is a process that parses input and holds a socket.
  A service that is not required is one that is not patched, and it is usually the
  service through which a host is compromised.
- **Applicability:** Applies to every Linux server that uses systemd.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the security baseline for the host's role and distribution, and record
     its identifier and version.
  2. Compare the enabled units against the baseline. `systemctl list-unit-files
     --state=enabled` lists the enabled units and requires read access to the
     systemd configuration.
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

### LNX-SVC-003 Service Accounts Are Isolated and Least-Privilege

- **Requirement:** Every service runs under a dedicated account that is not shared
  with another service and is not a privileged account, and the account has no
  interactive login shell and no password.
- **Security Objective:** The compromise of one service does not yield the
  privileges of another, and a service account cannot be used to log in.
- **Risk:** A service that runs as root or as a shared account is a service whose
  compromise is a compromise of the host or of every service that shares the
  account. An account with a login shell and a password is an account that can be
  used for interactive access.
- **Applicability:** Applies to every Linux server that uses systemd.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each service in the inventory, confirm the account it runs under. The
     `User=` and `Group=` directives in the unit file report the account, and the
     effective value is reported by `systemctl show <unit> -p User -p Group`.
  2. Confirm that no service runs as root unless the service requires root and no
     lesser privilege is available, and that the reason is recorded.
  3. Confirm that no account is used by more than one service.
  4. Confirm that each service account has no interactive login shell. The shell is
     recorded in `/etc/passwd` and is read with `getent passwd <account>`.
  5. Confirm that each service account has no password. The password state is
     reported by `passwd -S <account>`.
- **Expected Result:** Every service runs under a dedicated, unprivileged,
  non-interactive account.
- **Evidence:** The unit files, the account records, and the password state.
- **Remediation:** Create a dedicated account for each service that lacks one, set
  the shell to `nologin` or `false`, lock the password, and change the unit to use
  the account. Apply the change with a tested rollback, because changing a service
  account can break file access.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SVC-004 Service Units Are Hardened

- **Requirement:** Every service unit applies the hardening directives the baseline
  requires, including the restrictions on filesystem access, kernel capabilities,
  network access, privilege escalation and system call filtering, and the unit
  cannot be weakened by an unprivileged user.
- **Security Objective:** A service can reach only the resources its function needs.
- **Risk:** A service running without hardening directives has the full capability
  set of its account, and a weakness in the service is a weakness of the account.
  A unit file that is writable by an unprivileged user is a unit file that can be
  replaced.
- **Applicability:** Applies to every Linux server that uses systemd.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each service in the inventory, read the unit file and confirm the
     hardening directives present. `systemctl cat <unit>` displays the unit file
     and its drop-in overrides.
  2. Confirm that the directives the baseline requires are present: filesystem
     protection, capability bounding, privilege escalation control, system call
     filtering and network access restriction.
  3. Confirm that the drop-in directories are not writable by an unprivileged user,
     and that no drop-in overrides a hardening directive without authorisation.
  4. Confirm that the unit file and its drop-ins are owned by root and are not
     writable by group or other.
- **Expected Result:** Every service unit applies the baseline hardening
  directives, and the files are protected.
- **Evidence:** The unit files, the drop-in directories and their permissions.
- **Remediation:** Add the hardening directives to the unit, and correct the file
  permissions. Test the service after each directive is added, because a
  hardening directive can prevent the service from starting.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SVC-005 Socket Activation Is Secured

- **Requirement:** Every socket unit that activates a service is reviewed, the
  socket is bound to the address and port the service requires, the socket is not
  exposed more widely than the service requires, and unused socket units are
  disabled.
- **Security Objective:** A socket that activates a service does not expose the
  service more widely than its function requires.
- **Risk:** A socket unit binds a port and starts a service on demand, and a socket
  that is enabled but not reviewed is a service that is reachable without anyone
  deciding that it should be. A socket bound to a wildcard address exposes the
  service on every interface.
- **Applicability:** Applies to every Linux server that uses systemd socket
  activation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the socket units. `systemctl list-unit-files --type=socket` lists the
     socket units and requires read access to the systemd configuration.
  2. For each enabled socket unit, read the unit file with `systemctl cat
     <socket>` and confirm the listen address and port.
  3. Confirm that the listen address is the address the service requires, and that
     the socket is not bound more widely than the service requires.
  4. Confirm that every enabled socket unit is required by the host's role, and
     that unused socket units are disabled.
  5. Confirm that the socket units are not writable by an unprivileged user.
- **Expected Result:** Every socket unit is reviewed, bound to the required
  address, and unused sockets are disabled.
- **Evidence:** The socket unit listings, the unit files and the permissions.
- **Remediation:** Disable the unused socket units, correct the listen addresses,
  and protect the unit files. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SVC-006 Timer Units and Scheduled Tasks Are Reviewed

- **Requirement:** Every timer unit and every scheduled task is reviewed, is
  required by the host's role, runs under a dedicated account, and is not writable
  by an unprivileged user.
- **Security Objective:** A scheduled task does not run with privileges or a
  schedule that its function does not require.
- **Risk:** A timer unit or a cron job runs a command on a schedule, and a task
  that is not reviewed is a task that runs with the privileges of whoever created
  it. A task that is writable by an unprivileged user is a task that can be
  replaced.
- **Applicability:** Applies to every Linux server that uses systemd timers or
  cron.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the timer units. `systemctl list-timers --all` lists the active timers
     and requires read access to the systemd state.
  2. For each timer unit, read the unit file and the unit it triggers, and confirm
     the command, the account and the schedule.
  3. List the scheduled tasks. On Linux, `crontab -l` for each account and the
     files under `/etc/cron.d/`, `/etc/cron.daily/`, `/etc/cron.hourly/`,
     `/etc/cron.weekly/` and `/etc/cron.monthly/` list the cron tasks.
  4. Confirm that every timer and every cron task is required by the host's role,
     runs under a dedicated account, and is not writable by an unprivileged user.
- **Expected Result:** Every timer and scheduled task is reviewed, required and
  protected.
- **Evidence:** The timer listings, the cron listings and the file permissions.
- **Remediation:** Remove the tasks that are not required, correct the accounts,
  and protect the files. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SVC-007 Service Restart Policies Are Defined and Safe

- **Requirement:** Every service has a restart policy that is defined deliberately,
  does not mask a failure by restarting indefinitely without alerting, and does not
  restart a service that has failed a defined number of times without operator
  intervention.
- **Security Objective:** A service that fails is noticed, and a service that fails
  repeatedly does not restart in a way that hides the failure.
- **Risk:** A service with no restart policy stays down after a failure; a service
  with an unconditional restart policy restarts after a failure and hides it, and
  a service that restarts in a loop consumes resources and can mask an attack.
- **Applicability:** Applies to every Linux server that uses systemd.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each service in the inventory, read the unit file and confirm the
     `Restart=` and `RestartSec=` directives.
  2. Confirm that the restart policy is defined deliberately, and is not left at
     its default.
  3. Confirm that the policy does not restart a service indefinitely without
     alerting, and that a service that fails a defined number of times stops and
     requires operator intervention.
  4. Confirm that the failure is recorded in the system log and that the record is
     forwarded to the central store.
- **Expected Result:** Every service has a deliberate restart policy, and a failure
  is recorded and alerted.
- **Evidence:** The unit files and the log configuration.
- **Remediation:** Set the restart policy and the failure threshold in the unit,
  and confirm the failure is alerted. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 3.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-SVC-008 Service State Is Monitored and Alerted

- **Requirement:** The state of every required service is monitored, a service that
  stops or fails is detected and alerted, and the monitoring covers the service
  process rather than only the port it listens on.
- **Security Objective:** A service that stops or is killed is detected promptly.
- **Risk:** A monitoring check that tests only the port detects a service that is
  listening but not serving, and misses a service that has been replaced. A
  service that stops and is not detected stays down until someone notices.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a monitoring system is configured for the host, and that the
     monitoring covers every required service.
  2. Confirm that the check covers the service process, and not only the port it
     listens on.
  3. Confirm that a service that stops or fails is detected and alerted, and that
     the alert is delivered to a person who can act on it.
  4. Confirm that the monitoring result is retained for the defined retention
     period.
- **Expected Result:** Every required service is monitored, and a failure is
  detected and alerted.
- **Evidence:** The monitoring configuration, the alert definition and the
  retention policy.
- **Remediation:** Configure the monitoring and the alerting, and confirm the
  alert is delivered. Where monitoring cannot be deployed, perform a manual
  check at a shorter interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3,
  Incident Response Recommendations —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-SVC-001 | A Service Inventory Is Maintained and Reviewed | Required | NOT-TESTED | | | | |
| LNX-SVC-002 | Unnecessary Services Are Disabled or Removed | Required | NOT-TESTED | | | | |
| LNX-SVC-003 | Service Accounts Are Isolated and Least-Privilege | Required | NOT-TESTED | | | | |
| LNX-SVC-004 | Service Units Are Hardened | Required | NOT-TESTED | | | | |
| LNX-SVC-005 | Socket Activation Is Secured | Required | NOT-TESTED | | | | |
| LNX-SVC-006 | Timer Units and Scheduled Tasks Are Reviewed | Required | NOT-TESTED | | | | |
| LNX-SVC-007 | Service Restart Policies Are Defined and Safe | Required | NOT-TESTED | | | | |
| LNX-SVC-008 | Service State Is Monitored and Alerted | Required | NOT-TESTED | | | | |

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
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- CIS Controls v8.1 — <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — various vendor

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
