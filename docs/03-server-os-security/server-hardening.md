# General Server Hardening

## Metadata

- **Checklist ID:** SRV-HARDEN
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every server in the environment, regardless of operating system or role
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A server that is not deliberately hardened is hardened by accident, and the accident
is usually on the side of exposure. Every operating system ships in a state that is
optimised for compatibility and demonstration, not for production: services are
enabled that no one will use, accounts exist that no one needs, ports are open that no
one has justified, and the default configuration of every component is the most
permissive one that works.

This checklist states the universal requirements — the ones that apply to every server
regardless of whether it runs Linux, Windows or anything else. The platform-specific
implementation of each requirement is held in the technology profiles for the
distribution or operating system version, so that the requirement exists once and the
implementation is documented once.

## 2. Scope

**In scope**

- The service inventory and the removal of what is not required
- The security baseline applied to the operating system
- The currency of the operating system and its components
- The lifecycle of credentials on the host
- The identification of the host on the network
- The verification that the hardening has actually been applied
- The management of configuration drift

**Out of scope**

- The network path to the host — see
  [02 · Network Security](../02-network-security/index.md)
- Linux-specific implementation — see
  [Linux Server Hardening](linux-server-hardening.md)
- Windows-specific implementation — see
  Windows Server Hardening
- The identity that logs in — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The host firewall — see Linux Firewall Security and
  Windows Firewall Security

## 3. Applicability

Every control applies to every server in the environment. A server that is a single
purpose appliance, a container host or a virtual appliance records the controls that
its platform cannot satisfy as not applicable with a written justification, and the
residual risk is recorded.

## 4. Prerequisites

- **Access required:** the asset inventory, the operating system image and build
  records, the configuration management records and the patch level of each server.
- **Permissions:** administrative privilege on every in-scope server, because the
  verification reads protected configuration and the remediation changes it.
- **Preparation:** record the operating system and version of each server, the role it
  performs, and the date it was built. A server whose build record is missing cannot
  be verified against a baseline and is a finding in its own right.
- **Authorisation:** all verification procedures are passive. Remediation that
  changes the running configuration of a production host requires a change window and
  a tested rollback.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| SRV-HARDEN-001 … SRV-HARDEN-009 | Passive configuration and record review | No |

No control in this checklist restarts a service, changes a configuration value, or
reboots a host. Remediation that changes the running configuration of a production
host requires a change window and a tested rollback.

## 5. Security Checklist

### SRV-HARDEN-001 Every Server Is Listed in the Asset Inventory With Its Role and Owner

- **Requirement:** Every server is recorded in the asset inventory with its hostname,
  operating system and version, the role it performs, the accountable owner, the
  build date and the date of its last review.
- **Security Objective:** The set of systems the organisation is responsible for is
  known and bounded, so that a server that is not managed is detectable.
- **Risk:** A server that is not in the inventory is not patched, not monitored and
  not reviewed, and it is the server that is found only when it is compromised. The
  absence of an inventory entry is the absence of every other control.
- **Applicability:** Applies to every server in the environment, including virtual
  machines, container hosts and appliances.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the asset inventory and compare it against the hosts that are actually
     running, using the network inventory, the hypervisor's host list and the
     provider's account records.
  2. For each server, confirm that the hostname, operating system and version, role,
     owner, build date and review date are present.
  3. Count the servers that are running but not inventoried, and the servers that are
     inventoried but cannot be found.
  4. Confirm that the inventory is owned and reviewed at a defined interval, and that
     the review record identifies the reviewer.
- **Expected Result:** Every running server is in the inventory with all required
  fields, and every inventoried server is accounted for.
- **Evidence:** The asset inventory, the reconciliation against the running hosts, and
  the review record.
- **Remediation:** Add the missing servers to the inventory with their full field set,
  and investigate the inventoried servers that cannot be found, because they may be
  decommissioned or they may be running under a different name. A server that cannot
  be reconciled is a finding and is treated as such until it is explained.
- **References:** NIST SP 800-53 Rev. 5, CM-8, System Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final;> NIST SP 800-123, Guide to
  General Server Security, Section 4 — <https://csrc.nist.gov/pubs/sp/800/123/final>

### SRV-HARDEN-002 Unnecessary Services, Packages and Features Are Disabled or Removed

- **Requirement:** The operating system of each server provides only the services,
  packages and features that its role requires, and every service, package and feature
  that is not required is disabled or removed.
- **Security Objective:** The attack surface of the host is limited to the functions
  the role needs.
- **Risk:** Every service that is enabled is a process that parses input, holds a
  listening socket and runs with some privilege. A service that no one uses is one
  that no one patches, and it is usually the service through which a host is
  compromised.
- **Applicability:** Applies to every server. The set of services that a role
  requires is platform and role specific and must be stated in the baseline.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the security baseline for the server's role and operating system version.
     The baseline is the authoritative list of services the role requires.
  2. Compare the services that are enabled on the server against the baseline. On
     Linux, `systemctl list-unit-files --state=enabled` lists the enabled units and
     requires read access to the systemd configuration. On Windows,
     `Get-Service | Where-Object {$_.StartType -ne 'Disabled'}` lists the services
     that are not disabled and requires no administrative privilege.
  3. Confirm that every service not in the baseline is either disabled or removed, and
     that every service in the baseline is present.
  4. Count the services that are enabled but not in the baseline, and record them.
  5. Confirm that the baseline is versioned and that a change to it requires review.
- **Expected Result:** The enabled services match the baseline for the role, and the
  baseline is versioned and reviewed.
- **Evidence:** The baseline document, the service listing, the comparison result, and
  the baseline review record.
- **Remediation:** Disable or remove the services that are not in the baseline, and
  confirm that the services the role requires are present. Disable a service before
  removing it, because removal cannot be reversed without reinstalling, and confirm
  that no other service depends on it.
- **References:** NIST SP 800-123, Guide to General Server Security, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/123/final;> NIST SP 800-53 Rev. 5, CM-7, Least
  Functionality — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-HARDEN-003 A Security Baseline Is Applied and Verified Against the Running State

- **Requirement:** Each server is built from a documented security baseline for its
  operating system and version, and the effective configuration is compared against the
  baseline at a defined interval, with the result recorded.
- **Security Objective:** The running state of the host is known and matches a
  statement of intent.
- **Risk:** A baseline that exists only as a document is a baseline that is not
  applied. A host built from a standard image and then modified by hand drifts, and
  the drift is invisible until it is tested. The build record and the verification
  record are the only evidence that the baseline was ever applied.
- **Applicability:** Applies to every server. The baseline is platform and version
  specific and is referenced by identifier and version rather than reproduced.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the baseline document for the server's operating system and version, and
     record its identifier and version.
  2. Confirm the build record for the server, and that the build used the baseline.
  3. Compare the effective configuration of the server against the baseline. On Linux,
     the configuration management tool's last run report shows the divergences; on
     Windows, `gpresult /r` and the local security policy display the effective
     settings.
  4. Record the result of the comparison, including the date and the reviewer.
  5. Confirm that the comparison runs at a defined interval and that the result is
     reviewed, and that a configuration drift is treated as a finding.
- **Expected Result:** The server was built from a baseline, its running state
  matches the baseline, and the comparison is repeated on a defined cycle.
- **Evidence:** The baseline identifier and version, the build record, the comparison
  result, and the review record.
- **Remediation:** Re-apply the baseline and record the result. Where the drift is
  deliberate — a change that the baseline does not cover — update the baseline and
  record the reason, rather than leaving the drift undocumented.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final;> NIST SP 800-123, Section 2.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### SRV-HARDEN-004 The Operating System and Its Components Are Within Their Support Period

- **Requirement:** Each server runs an operating system and a set of components that
  the vendor still supports, and the environment records the end of support date for
  each, and the support status is reviewed at a defined interval.
- **Security Objective:** The host is not exposed through a vulnerability that the
  vendor has already fixed.
- **Risk:** An operating system past its end of support does not receive security
  fixes. The same is true of components that are not part of the operating system but
  are on the same patch cycle — a web server, a database engine, a language runtime.
  The most dangerous case is the server that is still running a supported operating
  system with an unsupported component installed on it.
- **Applicability:** Applies to every server. The support status is per product and
  per version, and is recorded rather than inferred from the operating system's own
  version.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the operating system and its version, and the version of each component
     that is on the host's own patch cycle.
  2. Confirm that each is within the vendor's supported range, and record the support
     status and the end of support date.
  3. Confirm that the end of support dates are reviewed at a defined interval, and
     that a date approaching end of support is raised as a finding rather than being
     discovered at the point of failure.
  4. Confirm that the environment has a defined process for replacing or upgrading a
     component before its end of support, and that the process is followed.
- **Expected Result:** Every server runs a supported operating system and supported
  components, and the support dates are recorded and reviewed.
- **Evidence:** The version inventory with support status, the end of support register,
  and the review record.
- **Remediation:** Schedule the upgrade or replacement with the rollback retained, and
  record the residual risk and a review date for any component that cannot be upgraded.
  Where an upgrade is blocked by a dependency, record the dependency and the plan to
  remove it.
- **References:** NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning
  — <https://csrc.nist.gov/pubs/sp/800/40/r4/final;> NIST SP 800-53 Rev. 5, SI-2,
  Flaw Remediation — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-HARDEN-005 Credentials on the Host Are Unique, Rotated and Protected

- **Requirement:** Every credential stored on a host is unique to that host or to the
  account it belongs to, is not a vendor default, is not shared between hosts, and is
  protected at rest and in transit by the host's own controls.
- **Security Objective:** Possession of one host does not yield the credentials of
  another.
- **Risk:** Default credentials are the single most common entry point into a host.
  A host that shares a password or a key with another host turns a single compromise
  into a fleet compromise, and a credential that is stored in a readable file is one
  that can be read by anything that can read the file.
- **Applicability:** Applies to every server. The credential inventory includes the
  operating system, the services, the database engines and the application accounts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the credentials stored on the host: local accounts, service accounts,
     SSH keys, API keys, database accounts, and application accounts.
  2. Confirm that no credential is a vendor default, and that no credential is shared
     between hosts or between services.
  3. Confirm that each credential is unique to its account or to the host, and that
     the credential is stored in the host's protected store rather than in a
     configuration file or a script.
  4. Confirm that the credential rotation interval is defined and that the rotation
     procedure accounts for the dependency between the credential and the services
     that use it.
  5. Confirm that the credential inventory is reconciled against the inventory of
     services that use them.
- **Expected Result:** Every credential is unique, non-default and protected, and the
  inventory is reconciled.
- **Evidence:** The credential inventory, the storage configuration for each
  credential, and the rotation schedule.
- **Remediation:** Rotate any credential that is default, shared or stored in a
  readable location, and record the rotation. Where a credential cannot be rotated
  without a service interruption, plan the rotation as a change with a rollback.
- **References:** NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final;> NIST SP 800-57 Part 1 Rev. 5,
  Recommendation for Key Management: Part 1 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### SRV-HARDEN-006 The Host's Identity on the Network Is Known and Stable

- **Requirement:** Every host has a single, stable identity on the network — a
  hostname, a DNS record and a network address — and the identity is recorded in the
  asset inventory and the DNS name space, and is not derived from a property that
  changes when the host is rebuilt or moved.
- **Security Objective:** A host can be identified reliably when it is the subject of
  an incident, a patch or an audit.
- **Risk:** A host whose identity changes when it is rebuilt, or whose address is
  assigned dynamically without a record, cannot be correlated with the records of
  what it did. An attacker who gains a foothold on such a host benefits from the
  ambiguity.
- **Applicability:** Applies to every server. The identity scheme is
  organisation-specific and must be documented.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that each server has a hostname and a DNS record, and that both are
     recorded in the asset inventory.
  2. Confirm that the address assigned to the server is stable across a reboot, and
     record the assignment mechanism.
  3. Confirm that the DNS record matches the network address, and that the record is
     not a wildcard or a shared name.
  4. Confirm that the identity scheme is documented, and that the scheme does not
     depend on a property that changes when the host is rebuilt.
- **Expected Result:** Every host has a single, stable, documented identity that
  survives a rebuild.
- **Evidence:** The asset inventory, the DNS record, and the identity scheme document.
- **Remediation:** Assign a hostname and a DNS record to each server that lacks one,
  and document the identity scheme. Where a host's identity has changed, update the
  inventory and the DNS record together.
- **References:** NIST SP 800-53 Rev. 5, CM-8, System Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final;> IETF RFC 8499, DNS
  Terminology — <https://www.rfc-editor.org/info/rfc8499>

### SRV-HARDEN-007 Hardening Is Verified by Test and by Inspection

- **Requirement:** Every server's hardening is verified by a combination of
  configuration inspection and a runtime test, and the verification is performed by
  someone other than the person who applied the hardening.
- **Security Objective:** A hardening control that was applied incorrectly is found
  before it is relied upon.
- **Risk:** A configuration that is correct on paper but wrong in effect is the common
  failure mode of hardening. A verification that inspects only the configuration
  cannot detect a setting that is overridden by an included file, a default that is
  restored by an update, or a service that re-enables itself.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the verification procedure for the server's baseline includes both
     configuration inspection and a runtime test, and that the two are distinct.
  2. Confirm that the verification is performed by a person who did not apply the
     hardening, or by an automated tool that was not written by that person.
  3. Confirm that the verification result is recorded, with the date, the verifier
     and the outcome.
  4. Confirm that a verification that fails is treated as a finding rather than being
     repeated until it passes.
- **Expected Result:** The hardening is verified by inspection and by test, by an
  independent person or tool, and the result is recorded.
- **Evidence:** The verification procedure, the result record, and the identity of the
  verifier.
- **Remediation:** Add the missing test to the verification procedure, and perform the
  verification with an independent person or tool. Where the verification reveals a
  failure, record it and remediate before re-verifying.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment, Section 4 — <https://csrc.nist.gov/pubs/sp/800/115/final;> NIST SP 800-53
  Rev. 5, CA-7, Continuous Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### SRV-HARDEN-008 Configuration Drift Is Detected and Reviewed

- **Requirement:** The effective configuration of each server is compared against its
  baseline at a defined interval, and a divergence is detected and reviewed, and the
  comparison runs automatically rather than being performed by hand.
- **Security Objective:** A change to the host's configuration is detected before it
  is relied upon.
- **Risk:** A host that is hardened on the day it is built drifts afterwards, as
  administrators make changes and as updates restore defaults. A drift that is not
  detected becomes the new baseline, and the hardening is eventually absent without
  anyone knowing.
- **Applicability:** Applies to every server. The tooling that performs the comparison
  is platform specific and is recorded in the technology profile.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a comparison tool is configured for the server and that it runs at
     a defined interval.
  2. Confirm that the comparison is performed automatically, and that the result is
     delivered to a person who can act on it.
  3. Confirm that the comparison covers the security-relevant settings, and that a
     setting that is added to the baseline is added to the comparison.
  4. Review the comparison results for the period and confirm that every divergence was
     either reconciled or recorded as an accepted change.
- **Expected Result:** The comparison runs automatically on a defined cycle, and every
  divergence is reviewed.
- **Evidence:** The comparison tool configuration, the comparison results for the
  period, and the review record.
- **Remediation:** Configure the comparison tool for the server, schedule it, and
  define the recipient and the action on divergence. Where a tool cannot be deployed,
  perform a manual review at a shorter interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final;> NIST SP 800-123, Section 2.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### SRV-HARDEN-009 Changes to the Host Are Authorised, Attributable and Reversible

- **Requirement:** Every change to a server's configuration is made through a
  process that identifies the person who made it, is reviewed by a second authorised
  person where the change affects a security control, and can be reversed to the
  previous configuration.
- **Security Objective:** A change to the host is attributable and reversible.
- **Risk:** A change made directly on a production host leaves no history that can be
  reconstructed and cannot be reversed quickly during an incident. The same is true
  of a change made by a person who is not identified.
- **Applicability:** Applies to every server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a change process exists for the server, and that it identifies the
     person who made the change and the person who reviewed it.
  2. Select three changes from the period and confirm that each has an author, a
     reviewer and a deployment record.
  3. Confirm that the deployed configuration matches the recorded source, by
     comparing the running configuration with the configuration management system's
     record.
  4. Confirm that a rollback procedure exists and that the previous configuration is
     retrievable.
- **Expected Result:** Every change is authorised, attributable and reversible, and the
  deployed state matches the recorded source.
- **Evidence:** The change process, the change record for three sampled changes, the
  configuration comparison, and the rollback procedure.
- **Remediation:** Move the host's configuration under a change process with
  authorisation and review, and ensure that the deployed state matches the recorded
  source. Where a change is made during an incident, record it retrospectively with
  the reason and the approver.
- **References:** NIST SP 800-53 Rev. 5, CM-3, Configuration Change Control —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final;> NIST SP 800-123, Section 2.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| SRV-HARDEN-001 | Every Server Is Listed in the Asset Inventory With Its Role and Owner | Required | NOT-TESTED | | | | |
| SRV-HARDEN-002 | Unnecessary Services, Packages and Features Are Disabled or Removed | Required | NOT-TESTED | | | | |
| SRV-HARDEN-003 | A Security Baseline Is Applied and Verified Against the Running State | Required | NOT-TESTED | | | | |
| SRV-HARDEN-004 | The Operating System and Its Components Are Within Their Support Period | Required | NOT-TESTED | | | | |
| SRV-HARDEN-005 | Credentials on the Host Are Unique, Rotated and Protected | Required | NOT-TESTED | | | | |
| SRV-HARDEN-006 | The Host's Identity on the Network Is Known and Stable | Required | NOT-TESTED | | | | |
| SRV-HARDEN-007 | Hardening Is Verified by Test and by Inspection | Required | NOT-TESTED | | | | |
| SRV-HARDEN-008 | Configuration Drift Is Detected and Reviewed | Required | NOT-TESTED | | | | |
| SRV-HARDEN-009 | Changes to the Host Are Authorised, Attributable and Reversible | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2017) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- IETF RFC 8499, _DNS Terminology_ (2018) —
  <https://www.rfc-editor.org/info/rfc8499> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
