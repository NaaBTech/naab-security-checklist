# Group Policy Security

## Metadata

- **Checklist ID:** WND-GPO
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Active Directory domains using Group Policy
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Group Policy is the mechanism by which configuration is distributed across a Windows
environment, and a compromise of a Group Policy object is a compromise of every host to
which it applies. The requirements here are Group Policy-specific; the universal server
requirements are in [General Server Hardening](server-hardening.md).

## 2. Scope

**In scope**

- GPO integrity and content
- SYSVOL permissions and replication
- GPO review and change control
- Restricted Groups configuration
- Security filtering and scope of application
- WMI filtering
- GPO backup and version control

**Out of scope**

- The universal server requirements — see [General Server Hardening](server-hardening.md)
- Active Directory security — see [Active Directory Security](windows-active-directory.md)
- Windows Server hardening — see [Windows Server Hardening](windows-server-hardening.md)
- Windows authentication — see [Windows Authentication](windows-authentication.md)

## 3. Applicability

Every control applies to every Active Directory domain that uses Group Policy. Controls
that depend on the number or the role of the GPOs state that dependency.

## 4. Prerequisites

- **Access required:** administrative privilege on the domain controllers and read access
  to the Group Policy objects.
- **Preparation:** record the GPO inventory, the SYSVOL path, and the GPO backup
  location.
- **Authorisation:** all verification procedures are passive. Remediation that changes a
  GPO requires a change window and a tested rollback.

### Verification safety

All controls are read-only. No control modifies a GPO or restarts a service.

## 5. Security Checklist

### WND-GPO-001 GPO Integrity Is Verified

- **Requirement:** Every GPO's content is verified against its recorded hash or version,
  and a modification that is not authorised is detected.
- **Security Objective:** A GPO that has been modified without authorisation is detected
  before it is applied.
- **Risk:** A GPO is a file in SYSVOL that is applied to every host in its scope. A
  modification that is not detected is a modification that is applied, and it is applied
  to every host.
- **Applicability:** Applies to every GPO in every domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the GPOs. `Get-GPO -All` lists them and requires read access to the
     directory.
  2. For each GPO, confirm that a hash or version is recorded, and that the recorded
     value matches the current content.
  3. Confirm that the verification runs at a defined interval and that a mismatch is
     treated as a finding.
  4. Confirm that the GPO content is stored in SYSVOL and that the SYSVOL replication
     is operating.
- **Expected Result:** Every GPO's content is verified, and a mismatch is detected.
- **Evidence:** The GPO inventory, the hash or version record, and the verification
  result.
- **Remediation:** Enable GPO integrity verification, record the hash or version of each
  GPO, and define the action on a mismatch. Apply the change with a rollback, because
  restoring a GPO from backup can interrupt a configuration that depends on it.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-GPO-002 SYSVOL Permissions Are Restricted

- **Requirement:** The SYSVOL share and its folders are writable only by the accounts
  that are authorised to modify GPOs, and the read access is limited to the accounts
  that require it.
- **Security Objective:** A user who is not authorised to modify a GPO cannot modify
  one, and a user who is not authorised to read one cannot read it.
- **Risk:** SYSVOL is a network share, and its permissions are the permissions that
  control who can modify GPOs. A permission that is too broad allows any user to modify
  a GPO, which is a modification that is applied to every host in its scope.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the permissions on the SYSVOL share and its folders. The permissions are
     reviewed and require administrative privilege.
  2. Confirm that write access is limited to the accounts that are authorised to modify
     GPOs, and that read access is limited to the accounts that require it.
  3. Confirm that no unauthorised account has write access, and that no group that
     contains unauthorised accounts has write access.
  4. Confirm that the permissions are reviewed at a defined interval.
- **Expected Result:** SYSVOL permissions are restricted and reviewed.
- **Evidence:** The SYSVOL permission listing and the review record.
- **Remediation:** Correct the SYSVOL permissions and remove the unauthorised access.
  Apply the change with a rollback, because changing SYSVOL permissions can interrupt
  GPO processing.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-GPO-003 GPOs Are Reviewed and Change-Controlled

- **Requirement:** Every GPO is reviewed at a defined interval, changes to a GPO are
  made through a change process that identifies the author and the reviewer, and the
  change is tested before it is applied.
- **Security Objective:** A change to a GPO is authorised, attributable and tested.
- **Risk:** A GPO that is changed without review is a configuration that is applied to
  every host in its scope without anyone having checked it. A change that is not tested
  may break the hosts it applies to.
- **Applicability:** Applies to every GPO in every domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a change process exists for GPOs, and that it identifies the author
     and the reviewer.
  2. Select three GPO changes from the period and confirm that each has an author, a
     reviewer, and a test record.
  3. Confirm that every GPO is reviewed at a defined interval, and that the review is
     recorded.
  4. Confirm that a change that is not tested is not applied.
- **Expected Result:** GPOs are reviewed and change-controlled, and changes are tested.
- **Evidence:** The change process, the change record for three sampled changes, and the
  review record.
- **Remediation:** Move GPO changes under a change process with authorisation, review
  and testing. Apply the change with a rollback, because a GPO change that is applied
  without testing can interrupt the hosts it applies to.
- **References:** NIST SP 800-53 Rev. 5, CM-3, Configuration Change Control —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-GPO-004 Restricted Groups Are Used to Control Privileged Membership

- **Requirement:** Restricted Groups is used to enforce the membership of privileged
  groups, so that unauthorised members are removed automatically.
- **Security Objective:** The membership of a privileged group cannot be changed without
  an authorised change to the GPO that controls it.
- **Risk:** A privileged group whose membership is managed by hand can be modified by
  anyone with write access to the group, and the modification is not detected until it
  is reviewed.
- **Applicability:** Applies to every Active Directory domain that uses Restricted
  Groups. A domain that does not use Restricted Groups records the control as not
  applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that Restricted Groups is configured for the privileged groups. The GPO
     settings are reviewed and require administrative privilege.
  2. Confirm that the membership of each privileged group is defined in the GPO, and
     that no member is present that is not in the definition.
  3. Confirm that the GPO is applied to the scope that contains the group.
  4. Confirm that the Restricted Groups configuration is reviewed at a defined
     interval.
- **Expected Result:** Restricted Groups is configured and enforced, and the
  configuration is reviewed.
- **Evidence:** The Restricted Groups configuration, the group membership, and the review
  record.
- **Remediation:** Configure Restricted Groups for the privileged groups and apply the
  GPO to the correct scope. Apply the change with a rollback, because a GPO that
  removes a member that a service depends on interrupts the service.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-GPO-005 Security Filtering Is Restricted

- **Requirement:** Security filtering on each GPO is restricted to the groups and
  accounts that require the policy, and the default Authenticated Users permission is
  removed where it is not required.
- **Security Objective:** A GPO is applied only to the hosts and users it is intended
  for.
- **Risk:** A GPO that applies to Authenticated Users is applied to every user and host
  in the scope, including those that should not receive it. A security setting that is
  applied to the wrong hosts can disable a required control or enable a dangerous one.
- **Applicability:** Applies to every GPO in every domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the GPOs and their security filtering. `Get-GPO -All` and the GPO
     settings are reviewed and require administrative privilege.
  2. Confirm that the security filtering on each GPO is restricted to the groups and
     accounts that require the policy.
  3. Confirm that the default Authenticated Users permission is removed where it is not
     required, and that the replacement permission is documented.
  4. Confirm that the security filtering is reviewed at a defined interval.
- **Expected Result:** Security filtering is restricted and reviewed.
- **Evidence:** The GPO inventory, the security filtering configuration, and the review
  record.
- **Remediation:** Restrict the security filtering on each GPO and remove the default
  Authenticated Users permission where it is not required. Apply the change with a
  rollback, because restricting filtering can prevent a required policy from being
  applied.
- **References:** NIST SP 800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-GPO-006 WMI Filtering Is Used to Scope Policies

- **Requirement:** WMI filtering is used to scope GPOs to the hosts that require them,
  and the WMI filters are documented and reviewed.
- **Security Objective:** A GPO is applied only to the hosts that match its intended
  scope.
- **Risk:** A GPO that is applied by OU or by security group alone may be applied to
  hosts that should not receive it, because the OU or the group does not capture the
  host's role precisely. A WMI filter that is incorrect or undocumented is a filter
  that is not trusted.
- **Applicability:** Applies to every GPO that is scoped by host role or operating
  system version.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the WMI filters. `Get-GPO -All` and the WMI filter settings are
     reviewed and require administrative privilege.
  2. Confirm that every WMI filter is documented with its purpose and its query.
  3. Confirm that the WMI filters are reviewed at a defined interval, and that an
     incorrect filter is corrected.
  4. Confirm that the WMI filters are applied only to the GPOs that require them.
- **Expected Result:** WMI filtering is used and reviewed.
- **Evidence:** The WMI filter inventory, the documentation, and the review record.
- **Remediation:** Document the WMI filters, correct any that are incorrect, and apply
  them to the GPOs that require them. Apply the change with a rollback, because a WMI
  filter that is too narrow prevents a required policy from being applied.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-GPO-007 GPO Backup and Version Control Are Maintained

- **Requirement:** Every GPO is backed up on a defined schedule, the backup is stored
  in a location that is protected and off the production path, and the GPO version is
  tracked so that a change can be reverted.
- **Security Objective:** A GPO that is modified or deleted can be restored to a known
  good state.
- **Risk:** A GPO that is not backed up cannot be restored, and a GPO that is modified
  without version tracking cannot be reverted. The loss of a GPO is the loss of the
  configuration of every host in its scope.
- **Applicability:** Applies to every GPO in every domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a backup schedule exists for GPOs, and that the schedule runs at a
     defined interval.
  2. Confirm that the backup is stored in a protected location that is off the
     production path.
  3. Confirm that the GPO version is tracked, and that a change can be reverted to a
     previous version.
  4. Confirm that the backup is tested by restoring a GPO to a test environment.
- **Expected Result:** GPOs are backed up, the backup is protected and tested, and the
  version is tracked.
- **Evidence:** The backup schedule, the backup location, the version record, and the
  restore test record.
- **Remediation:** Establish the backup schedule and the protected storage, track the
  GPO version, and test the restore. Apply the change with a rollback, because a backup
  that is not tested may not be restorable.
- **References:** NIST SP 800-53 Rev. 5, CP-9, System Backup —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-GPO-001 | GPO Integrity Is Verified | Required | NOT-TESTED | | | | |
| WND-GPO-002 | SYSVOL Permissions Are Restricted | Required | NOT-TESTED | | | | |
| WND-GPO-003 | GPOs Are Reviewed and Change-Controlled | Required | NOT-TESTED | | | | |
| WND-GPO-004 | Restricted Groups Are Used to Control Privileged Membership | Required | NOT-TESTED | | | | |
| WND-GPO-005 | Security Filtering Is Restricted | Required | NOT-TESTED | | | | |
| WND-GPO-006 | WMI Filtering Is Used to Scope Policies | Recommended | NOT-TESTED | | | | |
| WND-GPO-007 | GPO Backup and Version Control Are Maintained | Required | NOT-TESTED | | | | |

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
- SRC-VENDOR-WINDOWS, _Microsoft Windows Security Documentation_ —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
