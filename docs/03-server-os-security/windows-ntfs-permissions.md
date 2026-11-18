# Windows NTFS Permissions

## Metadata

- **Checklist ID:** WND-NTFS
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations using NTFS
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

NTFS permissions are the access control on the host's files and folders, and they
are the control that determines who can read, modify or delete the data on the
disk. A default NTFS installation grants broad access to groups such as Users
and Authenticated Users, inheritance propagates those grants everywhere, and
over time the access control list on any folder becomes a record of every
decision anyone ever made about it.

This checklist states the requirements for NTFS permissions on a Windows host.
The platform-specific implementation of each requirement is held in the Windows
security documentation, so that the requirement exists once and the
implementation is documented once.

## 2. Scope

**In scope**

- The default permissions applied to the file system
- Inheritance and the propagation of permissions
- The review of access control lists
- The protection of sensitive files and folders
- Share permissions and their relationship with NTFS permissions
- Monitoring of permission changes
- The remediation of excessive permissions

**Out of scope**

- Share-level access over the network — see Windows Firewall Security
- The identity that logs in — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The encryption of the data at rest — see Windows Server Hardening
- The audit of object access — see Windows Event Logging

## 3. Applicability

Every control applies to every Windows host that uses NTFS. A host that uses a
different file system records the controls that NTFS cannot satisfy as not
applicable with a written justification.

## 4. Prerequisites

- **Access required:** the NTFS permission configuration of each host, the
  share configuration, the sensitive file register, and the permission change
  audit records.
- **Permissions:** administrative privilege on every in-scope host, because the
  verification reads protected configuration.
- **Preparation:** record the operating system version and build of each host,
  and confirm the list of shares and the locations that hold sensitive data.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control changes a permission or restarts a
service. Remediation that changes permissions on a production host requires a
change window and a tested rollback.

## 5. Security Checklist

### WND-NTFS-001 Default Permissions Are Restricted

- **Requirement:** The default permissions on the file system are restricted so
  that broad groups such as Everyone, Users and Authenticated Users do not hold
  write or modify access to system and application directories, and the default
  permission set is recorded and reviewed.
- **Security Objective:** The host's files and folders are not writable by
  anyone who can log on.
- **Risk:** Default permissions that grant write access to broad groups allow
  any user who can log on to modify system and application files, and the
  modification is not attributable to a specific person. The default permission
  set is the starting point from which every other permission decision is made.
- **Applicability:** Applies to every Windows host that uses NTFS.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the default permissions on the system and application directories,
     and record the groups and the rights each holds.
  2. Confirm that broad groups do not hold write or modify access to those
     directories, and record any exception with its justification.
  3. Confirm that the default permission set is documented and reviewed at a
     defined interval.
  4. Confirm that the default permission set is applied to new volumes and
     directories.
- **Expected Result:** Broad groups do not hold write or modify access to
  system and application directories, and the default set is documented and
  reviewed.
- **Evidence:** The permission listing, the default permission document, and
  the review record.
- **Remediation:** Remove write and modify access from broad groups on the
  system and application directories, and document the default permission set.
  Test the change before deploying it to production.
- **References:** SRC-NIST-SP800-53, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-BENCHMARKS,
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks>

### WND-NTFS-002 Inheritance Is Controlled

- **Requirement:** Permission inheritance is controlled so that permissions
  propagate only where intended, and inheritance is blocked on folders that
  hold sensitive data, and the inheritance configuration is recorded and
  reviewed.
- **Security Objective:** A permission granted to a parent folder does not
  silently reach the child folders that should not inherit it.
- **Risk:** Uncontrolled inheritance propagates broad permissions everywhere,
  and a permission granted once reaches every folder beneath it. Inheritance
  that is not reviewed is inheritance that is not understood.
- **Applicability:** Applies to every Windows host that uses NTFS.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the inheritance configuration on the in-scope folders, and
     record the folders on which inheritance is enabled and on which it is
     blocked.
  2. Confirm that inheritance is blocked on the folders that hold sensitive
     data, and that explicit permissions are set on those folders.
  3. Confirm that the inheritance configuration is reviewed when a folder is
     added or when its role changes.
  4. Confirm that the inheritance configuration is recorded and reviewed at a
     defined interval.
- **Expected Result:** Inheritance is controlled and blocked on sensitive
  folders, and the configuration is recorded and reviewed.
- **Evidence:** The inheritance configuration, the sensitive folder register,
  and the review record.
- **Remediation:** Block inheritance on the folders that hold sensitive data
  and set explicit permissions on them, and review the inheritance
  configuration when a folder is added. Test the change before deploying it to
  production.
- **References:** SRC-NIST-SP800-53, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-NTFS-003 Access Control Lists Are Reviewed

- **Requirement:** The access control list of every folder that holds
  business data is reviewed at a defined interval, and the review confirms
  that the permissions match the data's classification and the role that
  requires them.
- **Security Objective:** The permissions on the data match the data's
  classification.
- **Risk:** An access control list that is set once and never reviewed
  accumulates grants that are no longer needed, and the data becomes readable
  by people who should not be able to read it. The review is the control that
  removes the accumulated grants.
- **Applicability:** Applies to every Windows host that holds business data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the folders that hold business data are identified and
     recorded.
  2. Confirm that the access control list of each such folder is reviewed at a
     defined interval, and review the review records for the period.
  3. Confirm that the review checks the groups and the rights against the
     data's classification and the role that requires them.
  4. Confirm that a finding from the review is followed up, and that the
     follow-up is recorded.
- **Expected Result:** The access control lists are reviewed on a defined
  cycle, against the data's classification, and findings are followed up.
- **Evidence:** The folder register, the review records, and the follow-up
  records.
- **Remediation:** Schedule the review with a named owner and a defined
  interval, and require a recorded outcome. Where the volume of folders makes
  manual review impractical, apply a tool and record the tool.
- **References:** SRC-NIST-SP800-53, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-CONTROLS,
  CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

### WND-NTFS-004 Sensitive Files and Folders Are Protected

- **Requirement:** The files and folders that hold sensitive data are protected
  by explicit permissions that grant access only to the accounts and groups
  that require it, and the protection is verified by inspection.
- **Security Objective:** Sensitive data is readable and writable only by those
  who need it.
- **Risk:** Sensitive data that is protected only by its location, and not by
  its permissions, is readable by anyone who can reach the location. The
  protection is the permission, not the path.
- **Applicability:** Applies to every Windows host that holds sensitive data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the locations that hold sensitive data are identified and
     recorded in the sensitive data register.
  2. Confirm the permissions on each such location, and record the accounts and
     groups that hold access.
  3. Confirm that access is granted only to the accounts and groups that
     require it, and that no broad group holds access.
  4. Confirm that the protection is verified by inspection at a defined
     interval.
- **Expected Result:** Sensitive locations are protected by explicit
  permissions, and the protection is verified by inspection.
- **Evidence:** The sensitive data register, the permission listing, and the
  verification record.
- **Remediation:** Set explicit permissions on the sensitive locations,
  removing access from broad groups, and verify the result. Test the change
  before deploying it to production.
- **References:** SRC-NIST-SP800-53, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-53,
  SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-NTFS-005 Share Permissions and NTFS Permissions Are Aligned

- **Requirement:** The share permissions on every network share are aligned
  with the NTFS permissions, so that the effective permission is the most
  restrictive of the two, and no share grants broader access than the NTFS
  permissions allow.
- **Security Objective:** The effective permission on a shared resource is the
  most restrictive of the share and the NTFS permission.
- **Risk:** A share that grants broader access than the NTFS permissions
  creates a path by which a user reaches data they should not be able to
  reach, and the broader grant is invisible to anyone who inspects only the
  NTFS permissions.
- **Applicability:** Applies to every network share on every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the network shares on each host.
  2. Confirm the share permissions and the NTFS permissions on each share, and
     record both.
  3. Confirm that the effective permission is the most restrictive of the two,
     and that no share grants broader access than the NTFS permissions.
  4. Confirm that the alignment is reviewed when a share is added or changed.
- **Expected Result:** Share permissions and NTFS permissions are aligned, and
  the effective permission is the most restrictive.
- **Evidence:** The share inventory, the share permissions, the NTFS
  permissions, and the review record.
- **Remediation:** Align the share permissions with the NTFS permissions, so
  that neither grants broader access than the other. Test the change before
  deploying it to production.
- **References:** SRC-NIST-SP800-53, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS,
  Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-NTFS-006 Permission Changes Are Monitored

- **Requirement:** Changes to NTFS permissions on sensitive locations are
  audited and monitored, and an alert is raised when a permission is added,
  removed or modified on a sensitive location, and the monitoring is verified
  to be operating.
- **Security Objective:** An unauthorised change to a permission is detected.
- **Risk:** A permission that is changed without an audit record cannot be
  attributed, and the organisation cannot establish who changed it or when. An
  alert that is not verified may not be operating.
- **Applicability:** Applies to every Windows host that holds sensitive data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that permission changes on sensitive locations are audited, and
     record the audit configuration.
  2. Confirm that the audit events are forwarded to the central log store or
     SIEM.
  3. Confirm that an alert is raised when a permission is added, removed or
     modified on a sensitive location, and that the alert is delivered to a
     person who can act on it.
  4. Confirm that the delivery of the alert is tested, and that the monitoring
     is verified to be operating by correlating a test event.
- **Expected Result:** Permission changes are audited and monitored, alerts are
  delivered and tested, and the monitoring is verified operating.
- **Evidence:** The audit configuration, the forwarding configuration, the
  alert definitions, the delivery test record, and a sample event.
- **Remediation:** Enable the audit on the sensitive locations, forward the
  events, configure the alert, and test the delivery. Where the central store
  cannot receive the events, forward them through the available mechanism and
  record the limitation.
- **References:** SRC-NIST-SP800-53, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-NIST-SP800-92,
  Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-NTFS-007 Excessive Permissions Are Remediated

- **Requirement:** Permissions that are broader than the data's classification
  requires are remediated, and the remediation is recorded with the before and
  after state, and the remediation is verified by inspection.
- **Security Objective:** The data is protected by the least privilege that its
  classification requires.
- **Risk:** An excessive permission that is identified but not remediated
  remains a finding, and the data remains exposed. Remediation that is not
  recorded cannot be verified, and remediation that is not verified may not
  have been applied.
- **Applicability:** Applies to every Windows host that holds business data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the excessive permissions identified in the access control
     list review are recorded in a remediation register.
  2. Confirm that each recorded permission has a remediation plan with a
     target date and an owner.
  3. Confirm that the remediation is applied and that the before and after
     state is recorded.
  4. Confirm that the remediation is verified by inspection, and that the
     verification is recorded.
- **Expected Result:** Excessive permissions are remediated, the before and
  after state is recorded, and the remediation is verified by inspection.
- **Evidence:** The remediation register, the before and after state, and the
  verification record.
- **Remediation:** Apply the remediation to remove the excessive permissions,
  record the before and after state, and verify the result by inspection. Test
  the change before deploying it to production, because removing a permission
  can break an application.
- **References:** SRC-NIST-SP800-53, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-CONTROLS,
  CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-NTFS-001 | Default Permissions Are Restricted | Required | NOT-TESTED | | | | |
| WND-NTFS-002 | Inheritance Is Controlled | Required | NOT-TESTED | | | | |
| WND-NTFS-003 | Access Control Lists Are Reviewed | Required | NOT-TESTED | | | | |
| WND-NTFS-004 | Sensitive Files and Folders Are Protected | Required | NOT-TESTED | | | | |
| WND-NTFS-005 | Share Permissions and NTFS Permissions Are Aligned | Required | NOT-TESTED | | | | |
| WND-NTFS-006 | Permission Changes Are Monitored | Required | NOT-TESTED | | | | |
| WND-NTFS-007 | Excessive Permissions Are Remediated | Required | NOT-TESTED | | | | |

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
