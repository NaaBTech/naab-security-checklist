# Windows Service Account Security

## Metadata

- **Checklist ID:** WND-SVC
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers running services under dedicated accounts
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A Windows service runs with the privileges of the account it runs under, and that
account is often the most powerful account on the host. Service accounts that
are shared, over-privileged, or managed by hand accumulate credentials that
cannot be rotated without breaking the service, and they become the path through
which a single compromise becomes a fleet compromise.

This checklist states the requirements for the security of Windows service
accounts. The platform-specific implementation of each requirement is held in
the Windows security documentation, so that the requirement exists once and the
implementation is documented once.

## 2. Scope

**In scope**

- Managed service accounts and group managed service accounts
- The privileges granted to service accounts
- Password management for service accounts
- Service isolation and the separation of services
- Service hardening and the reduction of the service's attack surface
- Monitoring of service account activity

**Out of scope**

- The identity provider that authenticates the accounts — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Windows event logging — see Windows Event Logging
- The services themselves and their configuration — see
  [General Server Hardening](server-hardening.md)

## 3. Applicability

Every control applies to every Windows host that runs services under dedicated
accounts. A host that runs all of its services under built-in accounts records
the controls that do not apply as not applicable with a written justification.

## 4. Prerequisites

- **Access required:** the service account inventory, the account configuration
  in Active Directory, the service configuration on each host, and the service
  monitoring records.
- **Permissions:** administrative privilege on every in-scope host and read
  access to the Active Directory configuration.
- **Preparation:** record the operating system version and build of each host,
  and confirm that the domain functional level supports managed service
  accounts.
- **Authorisation:** all verification procedures are passive. Remediation that
  changes a running service requires a change window and a tested rollback.

### Verification safety

All controls are read-only. No control restarts a service or changes an
account. Remediation that changes a running service requires a change window
and a tested rollback.

## 5. Security Checklist

### WND-SVC-001 Managed Service Accounts Are Used Where Possible

- **Requirement:** Services run under managed service accounts (MSAs) wherever
  the application supports them, and the set of services that cannot use an MSA
  is recorded with the reason.
- **Security Objective:** The service account's password is managed by the
  operating system rather than by a person.
- **Risk:** A service account whose password is managed by a person is one whose
  password is written down, shared, or never rotated, and the account is
  compromised by the credential rather than by the service.
- **Applicability:** Applies to every Windows host that runs services under
  dedicated accounts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the services and the accounts they run under.
  2. Confirm that each service that supports a managed service account runs
     under one, and record the account type.
  3. For each service that does not use an MSA, record the reason and the
     compensating control.
  4. Confirm that the inventory is reviewed at a defined interval.
- **Expected Result:** Services use managed service accounts where supported,
  and the exceptions are recorded with reasons.
- **Evidence:** The service inventory, the account type for each service, and
  the exception register.
- **Remediation:** Convert the services that support it to managed service
  accounts, and record the reason for each service that cannot be converted.
  Test the conversion before deploying it to production.
- **References:** SRC-NIST-SP800-53, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-SVC-002 Group Managed Service Accounts Are Used for Multi-Host Services

- **Requirement:** Services that run on more than one host use group managed
  service accounts (gMSAs), and the gMSA configuration — the hosts that are
  permitted to retrieve the password, and the password retrieval interval — is
  recorded and reviewed.
- **Security Objective:** A single account serves a service across multiple
  hosts without a shared password.
- **Risk:** A service that runs on several hosts under a single account with a
  shared password turns a compromise of one host into a compromise of the
  account on every host. A gMSA removes the shared password and manages the
  rotation centrally.
- **Applicability:** Applies to every service that runs on more than one host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the services that run on more than one host.
  2. Confirm that each such service runs under a gMSA, and record the gMSA.
  3. Confirm the gMSA configuration — the hosts that are permitted to retrieve
     the password, and the password retrieval interval — and record it.
  4. Confirm that the configuration is reviewed at a defined interval.
- **Expected Result:** Multi-host services use gMSAs, and the configuration is
  recorded and reviewed.
- **Evidence:** The service inventory, the gMSA configuration, and the review
  record.
- **Remediation:** Create the gMSA, grant password retrieval to the required
  hosts, convert the services, and test the conversion. Remove any host from
  the retrieval list that no longer runs the service.
- **References:** SRC-NIST-SP800-53, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-SVC-003 Service Account Privileges Are Minimised

- **Requirement:** Each service account holds only the privileges and rights
  that the service requires, and the account is not a member of any
  administrative group, and the account's rights are recorded and reviewed at
  a defined interval.
- **Security Objective:** A compromised service account yields the least
  possible access.
- **Risk:** A service account that is a member of an administrative group, or
  that holds rights it does not need, turns a compromise of the service into a
  compromise of the host and potentially of the domain. The principle of least
  privilege is the control that limits the blast radius.
- **Applicability:** Applies to every service account.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the service accounts and the groups and rights each holds.
  2. Confirm that no service account is a member of an administrative group,
     and record any exception with its justification.
  3. Confirm that each account holds only the rights the service requires, and
     record the required rights.
  4. Confirm that the rights are reviewed at a defined interval.
- **Expected Result:** Service accounts hold only the required rights, are not
  administrative, and the rights are reviewed on a defined cycle.
- **Evidence:** The account inventory, the group membership, the rights
  assignment, and the review record.
- **Remediation:** Remove the service account from administrative groups and
  revoke the rights it does not need, and test the service. Where a right
  cannot be removed, record the reason and the compensating control.
- **References:** SRC-NIST-SP800-53, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-CONTROLS,
  CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

### WND-SVC-004 Service Account Passwords Are Managed and Rotated

- **Requirement:** Every service account that is not a managed service account
  has a password that is unique, long, randomly generated, stored in a
  protected store, and rotated at a defined interval, and the rotation does not
  break the service.
- **Security Objective:** The credential of a service account cannot be guessed,
  reused, or left unchanged indefinitely.
- **Risk:** A service account password that is short, predictable, shared or
  never rotated is the credential that is found by guessing, by reuse, or by
  reading it from a script. The password is the secret that protects the
  account.
- **Applicability:** Applies to every service account that is not a managed
  service account or a gMSA.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the service accounts that are not managed service accounts.
  2. Confirm that each such account has a unique password that is not shared
     with any other account or host.
  3. Confirm that the password meets the organisation's length and complexity
     requirement, and that it is stored in a protected store rather than in a
     script or a configuration file.
  4. Confirm that the rotation interval is defined and that the rotation
     procedure accounts for the service's dependency on the password.
  5. Confirm that the password is not a vendor default.
- **Expected Result:** Every non-managed service account has a unique, strong
  password stored in a protected store, with a defined rotation interval.
- **Evidence:** The account inventory, the password store configuration, and
  the rotation schedule.
- **Remediation:** Rotate any password that is default, shared, weak or stored
  in a readable location, and record the rotation. Where a password cannot be
  rotated without a service interruption, plan the rotation as a change with a
  rollback.
- **References:** SRC-NIST-SP800-53, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-57,
  Recommendation for Key Management —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### WND-SVC-005 Services Are Isolated From One Another

- **Requirement:** Each service runs under its own dedicated account, and
  services are not co-located on an account, and a service that fails does not
  take down the account that other services depend on.
- **Security Objective:** A compromise or failure of one service does not
  compromise or disable the others.
- **Risk:** Services that share an account share a fate: a compromise of one
  service yields the credentials of every service on that account, and a
  password change for one service breaks all of them. Isolation is the control
  that contains the blast radius.
- **Applicability:** Applies to every Windows host that runs more than one
  service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the services and the accounts they run under.
  2. Confirm that no two services share an account, and record any exception
     with its justification.
  3. Confirm that no service runs under an account that is used for interactive
     logon.
  4. Confirm that the isolation is reviewed when a service is added or changed.
- **Expected Result:** Each service runs under its own dedicated account, and
  no account is shared or used for interactive logon.
- **Evidence:** The service inventory, the account assignment, and the review
  record.
- **Remediation:** Assign a dedicated account to each service that shares one,
  and test the change. Where a shared account cannot be split, record the
  reason and the compensating control.
- **References:** SRC-NIST-SP800-53, SC-39, Process Isolation —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-CONTROLS,
  CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

### WND-SVC-006 Services Are Hardened

- **Requirement:** Each service is hardened: it runs with the minimum set of
  privileges, its network exposure is limited to the ports it requires, its
  configuration is not writable by unprivileged users, and the service is
  removed or disabled when it is not required.
- **Security Objective:** The service presents the smallest possible attack
  surface.
- **Risk:** A service that runs with more privilege than it needs, listens on
  more ports than it requires, or is left running when it is no longer needed
  is a service that can be exploited and that cannot be justified.
- **Applicability:** Applies to every service on every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that each service runs with the minimum set of privileges, and
     record the privileges.
  2. Confirm that the service listens only on the ports it requires, and record
     the ports.
  3. Confirm that the service's configuration is not writable by unprivileged
     users.
  4. Confirm that every service that is not required is disabled or removed.
  5. Confirm that the service inventory is reviewed at a defined interval.
- **Expected Result:** Each service runs with minimum privilege, limited
  exposure, protected configuration, and the inventory is reviewed.
- **Evidence:** The service inventory, the privilege and port records, the
  configuration permissions, and the review record.
- **Remediation:** Reduce the privileges and the network exposure of each
  service, protect its configuration, and disable or remove the services that
  are not required. Test each change before deploying it to production.
- **References:** SRC-NIST-SP800-53, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-BENCHMARKS,
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks>

### WND-SVC-007 Service Account Activity Is Monitored

- **Requirement:** The activity of service accounts is monitored on every
  in-scope host, and an alert is raised when a service account is used for
  interactive logon, when it authenticates from an unexpected host, or when it
  performs an action outside its normal pattern, and the monitoring is
  verified to be operating.
- **Security Objective:** Misuse of a service account is detected.
- **Risk:** A service account that is compromised is used by an attacker for
  lateral movement and privilege escalation, and the misuse is invisible unless
  the account's activity is monitored. An alert that is not verified may not be
  operating.
- **Applicability:** Applies to every service account.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that service account activity is forwarded to the central log store
     or SIEM.
  2. Confirm that an alert is raised when a service account is used for
     interactive logon, when it authenticates from an unexpected host, and when
     it performs an action outside its normal pattern.
  3. Confirm that the alert is delivered to a person who can act on it, and that
     the delivery is tested.
  4. Confirm that the monitoring is verified to be operating by correlating a
     test event in the central store.
- **Expected Result:** Service account activity is monitored, alerts are
  delivered and tested, and the monitoring is verified operating.
- **Evidence:** The forwarding configuration, the alert definitions, the
  delivery test record, and a sample event in the central store.
- **Remediation:** Configure the forwarding and the alerts, and test the
  delivery. Where the central store cannot receive the events, forward them
  through the available mechanism and record the limitation.
- **References:** SRC-NIST-SP800-53, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-SVC-001 | Managed Service Accounts Are Used Where Possible | Required | NOT-TESTED | | | | |
| WND-SVC-002 | Group Managed Service Accounts Are Used for Multi-Host Services | Required | NOT-TESTED | | | | |
| WND-SVC-003 | Service Account Privileges Are Minimised | Required | NOT-TESTED | | | | |
| WND-SVC-004 | Service Account Passwords Are Managed and Rotated | Required | NOT-TESTED | | | | |
| WND-SVC-005 | Services Are Isolated From One Another | Required | NOT-TESTED | | | | |
| WND-SVC-006 | Services Are Hardened | Required | NOT-TESTED | | | | |
| WND-SVC-007 | Service Account Activity Is Monitored | Required | NOT-TESTED | | | | |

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
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
