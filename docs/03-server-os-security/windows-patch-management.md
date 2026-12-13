# Windows Patch Management

## Metadata

- **Checklist ID:** WND-PATCH
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and Windows workstations in the environment
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Windows patching is the mechanism by which the operating system and its components
receive security fixes, and a host that is not patched on a defined cycle is a host
that accumulates known vulnerabilities. The patch process is not a single action:
it is the configuration of the update source, the selection of what to test, the
deployment to the host, the verification that the fix is present, and the
monitoring of the whole process. A failure at any stage leaves the host exposed
through a flaw that the vendor has already fixed.

This checklist states the requirements for the Windows patch management process.
The platform-specific implementation — the Group Policy, the WSUS server, the
configuration manager — is held in the technology profile for the Windows version
in use.

## 2. Scope

**In scope**

- The configuration of the Windows update client
- The selection of the update source, WSUS or Windows Update
- The testing of patches before deployment
- The deployment of patches to the host
- The verification that the patch is applied
- The patching of third-party applications
- The monitoring of the patch process

**Out of scope**

- The currency of the operating system's support period — see
  [General Server Hardening](server-hardening.md)
- The host firewall and network path — see
  [02 · Network Security](../02-network-security/index.md)
- The identity that performs the patching — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Linux patch management — see Linux Server Hardening

## 3. Applicability

Every control applies to every Windows host in the environment. A host that
cannot be patched through the standard process — an isolated system, an
air-gapped system or a system under a contractual freeze — records the controls
it cannot satisfy as not applicable with a written justification, and the
residual risk is recorded.

## 4. Prerequisites

- **Access required:** the Windows update configuration, the WSUS server
  configuration, the configuration management records, the patch deployment
  records, and the patch compliance records.
- **Permissions:** administrative privilege on every in-scope host, read access
  to the update server and to the configuration management system.
- **Preparation:** record the Windows version of each host, the update source in
  use, and the last patch date. A host whose patch level cannot be determined is
  a finding in its own right.
- **Authorisation:** all verification procedures are passive. Deployment of a
  patch to a production host requires a change window and a tested rollback.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WND-PATCH-001 … WND-PATCH-007 | Passive configuration, record and compliance review | No |

No control in this checklist installs a patch, restarts a host or changes a
configuration value. Remediation that changes the running configuration of a
production host requires a change window and a tested rollback.

## 5. Security Checklist

### WND-PATCH-001 Windows Update Is Configured to a Defined Source and Policy

- **Requirement:** Every Windows host is configured to receive updates from a
  defined source — WSUS or Windows Update — and the update policy is set in
  Group Policy or the configuration management system, and no host relies on
  its default configuration.
- **Security Objective:** The source of updates is known and controlled, so that
  an unapproved update or a missing update is detectable.
- **Risk:** A host that pulls updates from an uncontrolled source, or that has
  no defined policy, may receive updates that are not tested, or may receive none
  at all. A host that relies on its default configuration is a host whose update
  behaviour is whatever the vendor shipped, which is not the same as what the
  organisation intended.
- **Applicability:** Applies to every Windows host in the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the update source configured on each host. On Windows,
     `Get-WUSettings` or the registry under
     `HKLM\SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate` reports the
     configured source; the command requires administrative privilege.
  2. Confirm that the source is either the internal WSUS server or the approved
     external source, and that it matches the organisation's standard.
  3. Confirm that the update policy is set in Group Policy or the configuration
     management system, and that it is not left at the default.
  4. Confirm that the policy records the frequency, the approval rule and the
     maintenance window.
- **Expected Result:** Every host uses a defined update source and a documented
  update policy, and no host relies on its default configuration.
- **Evidence:** The update configuration, the Group Policy or configuration
  management record, and the policy document.
- **Remediation:** Configure the update source and the policy through Group
  Policy or the configuration management system, and remove any host that is
  not covered. Apply the change with a tested rollback.
- **References:** NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management
  Planning — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53
  Rev. 5, SI-2, Flaw Remediation —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-PATCH-002 WSUS or Windows Update Is the Approved Source

- **Requirement:** The internal WSUS server, where one is used, is the only
  approved source for Windows updates, and its configuration records the
  synchronisation schedule, the classification of updates that are approved, and
  the target groups to which they are assigned. WSUS was deprecated by Microsoft
  in September 2024 (supported through each Windows Server lifecycle, with the
  role removed in Windows Server 2028); a retained WSUS deployment therefore
  requires a documented migration plan (for example Windows Update client
  policies with Intune/Autopatch, or Azure Update Manager), and new deployments
  should adopt the successor mechanisms rather than installing WSUS.
- **Security Objective:** Updates are sourced from a controlled server whose
  content is approved before it reaches the host.
- **Risk:** A WSUS server that is not itself configured and maintained becomes
  a single point of failure for the patch process, and a server that approves
  updates without review passes untested fixes to the fleet. Where Windows
  Update is used directly, the absence of an approval record means the
  organisation cannot state what is on the host.
- **Applicability:** Applies to every environment that uses WSUS (with the migration
  expectation above). Where Windows Update is used directly — the preferred source
  for new deployments now that WSUS is deprecated — the control is satisfied by the
  update policy record.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the WSUS server is running and is synchronised, and record the
     synchronisation schedule.
  2. Confirm that updates are classified before approval, and that the
     classification records the person who approved them.
  3. Confirm that target groups exist and that each host is a member of the
     correct group.
  4. Confirm that the WSUS server is patched and monitored as a production
     host.
  5. Where Windows Update is used directly, confirm the update policy record
     states the source and the approval rule.
- **Expected Result:** The update source is a controlled and monitored server
  with an approval record, or the direct source is documented in the policy.
- **Evidence:** The WSUS configuration, the synchronisation record, the
  approval record, and the group membership.
- **Remediation:** Configure the WSUS server with a defined synchronisation
  schedule and an approval process, and assign each host to the correct group.
  Where WSUS is not in use, record the direct source in the update policy.
- **References:** NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; Microsoft Windows Security
  Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-PATCH-003 Patches Are Tested Before Deployment

- **Requirement:** Each patch is tested in a representative environment before it
  is deployed to production, and the test record states the scope of the test,
  the result, and the person who performed it.
- **Security Objective:** A patch that breaks a production service is found
  before it is deployed.
- **Risk:** A patch that is deployed without testing may fix a security flaw and
  introduce a service failure. The test is also the only verification that the
  patch installs successfully on the organisation's specific configuration.
- **Applicability:** Applies to every Windows patch deployed to a production
  host. A patch that is deployed to a single-purpose host with no test
  environment records the reason and the compensating control.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a test environment exists that is representative of production.
  2. Confirm that each patch is applied to the test environment before
     production, and that the test record states the patch identifier, the date
     and the result.
  3. Confirm that the test covers the installation, the service start and the
     function of the host's role.
  4. Confirm that a patch that fails the test is not deployed, and that the
     failure is recorded with the reason.
  5. Confirm that the test record is retained for the organisation's
     investigation period.
- **Expected Result:** Every patch is tested before deployment, and the test
  record states the scope, the result and the tester.
- **Evidence:** The test environment specification, the test record, and the
  deployment gate.
- **Remediation:** Build the test environment if it does not exist, and gate
  production deployment on a passing test. Where a patch must be deployed
  without testing, record the reason and the rollback procedure.
- **References:** NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53 Rev. 5,
  SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-PATCH-004 Patches Are Deployed Within the Defined Window

- **Requirement:** Each security patch is deployed to every in-scope host within
  the organisation's defined patch window, and the deployment record states the
  patch identifier, the host, the date and the person who deployed it.
- **Security Objective:** Known vulnerabilities are removed within a defined
  period.
- **Risk:** A patch that is tested but not deployed is a patch that does not
  protect the host. The window exists to bound the exposure, and a host that
  misses the window is a host that is exposed for longer than the organisation
  decided was acceptable.
- **Applicability:** Applies to every Windows host in the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the organisation's patch window, and record its duration.
  2. Obtain the patch deployment record for the period, and compare the deployment
     date of each patch against the window.
  3. Count the hosts and patches that missed the window, and record them.
  4. Confirm that a missed window is raised as a finding rather than being
     absorbed.
  5. Confirm that exceptions to the window are recorded with an approver and a
     review date.
- **Expected Result:** Every security patch is deployed within the defined
  window, and every exception is recorded and time-bounded.
- **Evidence:** The patch window, the deployment record, and the exception
  register.
- **Remediation:** Deploy the outstanding patches, and investigate the cause of
  the missed window. Where a host cannot be patched within the window, record
  the reason and the compensating control.
- **References:** NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53 Rev. 5,
  SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-PATCH-005 Patch Application Is Verified

- **Requirement:** The application of each patch is verified on the host, by
  reading the installed update record rather than by relying on the deployment
  tool's report, and the verification is recorded.
- **Security Objective:** A patch that was deployed but did not install is
  detected.
- **Risk:** A deployment tool reports success when the installer returns a
  code, and the installer may return a code that does not mean the patch is
  present. The only evidence that a patch is applied is the host's own record
  of installed updates.
- **Applicability:** Applies to every Windows host in the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. On each host, read the installed update record. On Windows,
     `Get-HotFix` or `Get-WUHistory` reports the installed updates; the
     command requires administrative privilege.
  2. Compare the installed updates against the patches that were deployed.
  3. Count the patches that were deployed but are not present on the host, and
     record them.
  4. Confirm that the verification is performed independently of the deployment
     tool.
  5. Confirm that a patch that is not present is raised as a finding.
- **Expected Result:** Every deployed patch is present on the host, and the
  verification is recorded.
- **Evidence:** The installed update record, the deployment record, and the
  comparison result.
- **Remediation:** Re-deploy the missing patches, and investigate the cause of
  the failed installation. Where a patch cannot be installed, record the reason
  and the compensating control.
- **References:** NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53 Rev. 5,
  SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-PATCH-006 Third-Party Applications Are Patched

- **Requirement:** Third-party applications installed on Windows hosts are
  inventoried and patched on a defined cycle, and the patching uses the
  application's own update mechanism or a configuration management tool, and
  the patch record is retained.
- **Security Objective:** The host is not exposed through a vulnerability in an
  application that the operating system's patch process does not cover.
- **Risk:** The operating system's patch process does not patch applications
  that are not part of the operating system. A host that is fully patched at
  the operating system level may still run an application with a known
  vulnerability, and that application is the entry point.
- **Applicability:** Applies to every Windows host that runs third-party
  applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the inventory of third-party applications on each host.
  2. Confirm that each application has a defined patch source and a defined
     patch cycle.
  3. Confirm that the patch record for the period states the application, the
     patch identifier, the host and the date.
  4. Count the applications that have no defined patch source, and record them.
  5. Confirm that an application that cannot be patched is either removed or
     recorded with a compensating control.
- **Expected Result:** Every third-party application is patched on a defined
  cycle, and the patch record is retained.
- **Evidence:** The application inventory, the patch source for each, and the
  patch record.
- **Remediation:** Define a patch source and cycle for each application, and
  remove or isolate any application that cannot be patched. Where an
  application is end of life, record the residual risk and a review date.
- **References:** NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53 Rev. 5,
  SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls
  v8.1 — <https://www.cisecurity.org/controls>

### WND-PATCH-007 Patch Compliance Is Monitored and Reported

- **Requirement:** The patch compliance of every Windows host is monitored and
  reported at a defined interval, and the report states the host, the patch
  level, the missing patches and the date, and the report is delivered to a
  person who can act on it.
- **Security Objective:** A host that falls out of compliance is detected
  before it is relied upon.
- **Risk:** A patch process that is not monitored is a patch process that
  fails silently. A host that misses a patch, or that is not patched at all,
  is not visible without a report, and the absence of visibility is the
  absence of control.
- **Applicability:** Applies to every Windows host in the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a monitoring tool is configured for patch compliance, and that
     it runs at a defined interval.
  2. Confirm that the report is delivered to a named recipient, and review the
     reports for the period.
  3. Confirm that the report states the host, the patch level, the missing
     patches and the date.
  4. Confirm that a host that is out of compliance is raised as a finding and
     followed up.
  5. Confirm that the monitoring covers every update source in use.
- **Expected Result:** Patch compliance is monitored and reported on a defined
  cycle, and every out-of-compliance host is followed up.
- **Evidence:** The monitoring configuration, the compliance reports, and the
  follow-up record.
- **Remediation:** Configure the monitoring tool, schedule it, and define the
  recipient and the action on a finding. Where monitoring cannot be deployed,
  perform a manual review at a shorter interval and record the reason.
- **References:** NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53 Rev. 5,
  SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-PATCH-001 | Windows Update Is Configured to a Defined Source and Policy | Required | NOT-TESTED | | | | |
| WND-PATCH-002 | WSUS or Windows Update Is the Approved Source | Required | NOT-TESTED | | | | |
| WND-PATCH-003 | Patches Are Tested Before Deployment | Required | NOT-TESTED | | | | |
| WND-PATCH-004 | Patches Are Deployed Within the Defined Window | Required | NOT-TESTED | | | | |
| WND-PATCH-005 | Patch Application Is Verified | Required | NOT-TESTED | | | | |
| WND-PATCH-006 | Third-Party Applications Are Patched | Required | NOT-TESTED | | | | |
| WND-PATCH-007 | Patch Compliance Is Monitored and Reported | Required | NOT-TESTED | | | | |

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

- NIST SP 800-40 Rev. 4, _Guide to Enterprise Patch Management Planning_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- CIS Controls v8.1 — <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
