# Linux Package Management and Updates

## Metadata

- **Checklist ID:** LNX-PKG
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

The packages installed on a host are the software that runs on it, and the
repositories they come from are the supply chain. A package that is not tracked
cannot be patched; a repository that is not trusted cannot be relied upon; an
update that is not verified is an update that may have been tampered with. This
checklist covers the trust of the repositories, the verification of packages and
updates, the currency of the installed software, and the detection of vulnerable
packages.

## 2. Scope

**In scope**

- The trust of the configured repositories
- The GPG verification of packages and repositories
- The currency of the installed packages
- The automatic installation of security updates
- The inventory of installed packages
- The detection of vulnerable packages
- The configuration of the repositories
- The verification of an update before it is applied

**Out of scope**

- The universal server requirements — see
  [General Server Hardening](server-hardening.md)
- The SSH daemon — see [Linux SSH Security](linux-ssh-security.md)
- The host firewall — see Linux Firewall Security
- The kernel version — see [Linux Kernel Security](linux-kernel-security.md)
- The service configuration — see [Linux System Services](linux-system-services.md)

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the package
manager or the distribution state that dependency, because the configuration
directives, the available features and the commands differ between package
managers and between distributions.

## 4. Prerequisites

- **Access required:** read access to the package manager configuration and to the
  installed package database, and administrative privilege on the server.
- **Permissions:** read access in a non-privileged role for package queries;
  administrative privilege for reading the repository configuration and the
  update mechanism configuration.
- **Preparation:** record the distribution, the package manager and the version of
  each server. Obtain the security baseline for the host's role, which lists the
  packages that are required.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. No control installs or removes a package or changes
the configuration.

## 5. Security Checklist

### LNX-PKG-001 Repositories Are Trusted

- **Requirement:** Every configured repository is a repository the organisation
  trusts, and no repository is configured that is not on the approved list.
- **Security Objective:** Packages are obtained only from sources the organisation
  has approved.
- **Risk:** A repository that is not trusted is a repository whose packages are
  not reviewed, and a package from an untrusted repository is a package whose
  contents are unknown. An attacker who can add a repository to a host can install
  arbitrary software on it.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the configured repositories. On Debian and Ubuntu, the repositories are
     in `/etc/apt/sources.list` and `/etc/apt/sources.list.d/`; on Red Hat, AlmaLinux
     and CentOS, they are in `/etc/yum.repos.d/`. The package manager's own command
     reports the configured repositories.
  2. Compare the repositories against the approved list, and record any repository
     that is not on it.
  3. Confirm that no repository is configured that the organisation has not
     approved, and that the approved list is versioned and requires review to
     change.
  4. Confirm that the repository configuration files are not writable by an
     unprivileged user.
- **Expected Result:** Every configured repository is on the approved list, and
  the configuration is protected.
- **Evidence:** The repository listing, the approved list, and the file
  permissions.
- **Remediation:** Remove the repositories that are not approved, and protect the
  configuration. Apply the change with a tested rollback, because removing a
  repository can make a required package unavailable.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-40 Rev. 4,
  Guide to Enterprise Patch Management Planning —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>

### LNX-PKG-002 Package Signatures Are Verified

- **Requirement:** Every package is verified against the repository's signature
  before it is installed, and the verification cannot be disabled by an
  unprivileged user.
- **Security Objective:** A package that has been tampered with is not installed.
- **Risk:** A package manager that does not verify signatures installs whatever
  is offered, and an attacker who can serve a package can serve a malicious one.
  A verification setting that can be disabled by an unprivileged user is a
  setting that provides no protection.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that GPG verification is enabled in the package manager
     configuration.
  2. Confirm that the verification applies to every repository, and that no
     repository is configured with verification disabled.
  3. Confirm that the GPG keys that verify the repositories are present, are the
     keys the organisation expects, and are protected from modification by an
     unprivileged user.
  4. Confirm that the verification cannot be disabled by an unprivileged user,
     and that an attempt to install an unsigned package is refused.
- **Expected Result:** GPG verification is enabled for every repository, and
  cannot be disabled unprivileged.
- **Evidence:** The package manager configuration, the GPG key listing, and the
  file permissions.
- **Remediation:** Enable GPG verification, install the expected keys, and
  protect the configuration. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SI-7, Software, Firmware and Information
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-40
  Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>

### LNX-PKG-003 Security Updates Are Applied Automatically

- **Requirement:** Security updates are installed automatically, the mechanism is
  enabled and verified to be operating, and the mechanism applies updates without
  requiring an interactive login.
- **Security Objective:** A security fix is applied without waiting for a human
  to notice it.
- **Risk:** A host that depends on a human to install security updates is a host
  that is unpatched between the release of the fix and the next maintenance
  window. The window between disclosure and exploitation is measured in hours.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the automatic update mechanism in use. On Debian and Ubuntu,
     `unattended-upgrades` is the mechanism; on Red Hat, AlmaLinux and CentOS,
     `dnf-automatic` is the mechanism. Both are configured in files under
     `/etc/`.
  2. Confirm that the mechanism is enabled, and that it applies security updates.
  3. Confirm that the mechanism is verified to be operating, by checking its log
     for recent activity.
  4. Confirm that the mechanism applies updates without an interactive login, and
     that its configuration is protected from modification by an unprivileged user.
- **Expected Result:** Security updates are applied automatically, and the
  mechanism is verified to be operating.
- **Evidence:** The mechanism configuration, the log and the file permissions.
- **Remediation:** Enable the mechanism, configure it to apply security updates,
  and protect the configuration. Apply the change with a tested rollback, because
  an automatic update can restart a service.
- **References:** NIST SP 800-53 Rev. 5, SI-2, Flaw Remediation —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-40 Rev. 4 —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>

### LNX-PKG-004 A Package Inventory Is Maintained

- **Requirement:** An inventory of every installed package on the host is
  maintained, records the package name, the version and the repository it came
  from, and is reviewed at a defined interval.
- **Security Objective:** Every package on the host is known and accounted for.
- **Risk:** A package that is not in the inventory is a package that is not
  patched, not monitored and not reviewed. The inventory is the precondition for
  detecting a vulnerable package.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that an inventory exists and is current, and record its location and
     its last review date.
  2. Confirm that the inventory covers every installed package. The package
     manager's own query command lists the installed packages.
  3. Confirm that each entry records the package name, the version and the
     repository.
  4. Confirm that the inventory is reviewed at a defined interval, and that the
     review is recorded.
- **Expected Result:** The inventory is complete, current and reviewed.
- **Evidence:** The inventory, the package listing and the review record.
- **Remediation:** Create or correct the inventory, and schedule the review. Where
  the inventory cannot be automated, perform a manual review at a shorter
  interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-8, System Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide to
  General Server Security, Section 2.2 —
  <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-PKG-005 Vulnerable Packages Are Detected

- **Requirement:** The installed packages are scanned for known vulnerabilities at
  a defined interval, the scan covers every installed package, and a vulnerable
  package is reported and remediated.
- **Security Objective:** A package with a known vulnerability does not remain
  installed.
- **Risk:** A package with a known vulnerability is a package that an attacker can
  exploit. A scan that does not cover every package misses the one that matters.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a vulnerability scanning tool is configured for the host, and
     that it scans the installed packages.
  2. Confirm that the scan covers every installed package, and not a subset.
  3. Confirm that the scan runs at a defined interval, and that the result is
     delivered to a person who can act on it.
  4. Confirm that a vulnerable package is reported, and that the report leads to
     remediation.
- **Expected Result:** Every installed package is scanned, and a vulnerable
  package is reported and remediated.
- **Evidence:** The scanning configuration, the scan result and the remediation
  record.
- **Remediation:** Configure the scanning tool and schedule it. Where scanning
  cannot be deployed, perform a manual review at a shorter interval and record
  the reason.
- **References:** NIST SP 800-53 Rev. 5, RA-5, Vulnerability Monitoring and
  Scanning — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-40
  Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>

### LNX-PKG-006 Repository Configuration Is Protected

- **Requirement:** The repository configuration, the GPG keys and the package
  manager configuration are protected from modification by an unprivileged user,
  and a change to them is detected and reviewed.
- **Security Objective:** The supply chain configuration cannot be altered without
  authorisation.
- **Risk:** A repository configuration that is writable by an unprivileged user
  is a configuration that can be replaced, and a replacement can point the
  package manager at an attacker-controlled repository.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the file permissions of the repository configuration, the GPG keys
     and the package manager configuration.
  2. Confirm that none of them is writable by group or other.
  3. Confirm that a change to any of them is detected and reviewed, and that the
     detection covers the files and not only the directory.
  4. Confirm that the baseline is versioned, and that a change to it requires
     review.
- **Expected Result:** The repository configuration is protected, and a change is
  detected and reviewed.
- **Evidence:** The file permissions and the change detection configuration.
- **Remediation:** Correct the file permissions, and configure change detection.
  Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Section 2.2
  — <https://csrc.nist.gov/pubs/sp/800/123/final>

### LNX-PKG-007 Updates Are Verified Before Application

- **Requirement:** An update is verified against the repository's signature and
  its change record before it is applied, and the verification covers the package
  and the dependencies it introduces.
- **Security Objective:** An update that has been tampered with or that introduces
  an unreviewed dependency is not applied.
- **Risk:** An update that is applied without verification is an update that may
  have been tampered with, and an update that introduces a new dependency
  introduces new software that has not been reviewed.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the package manager verifies the signature of every update
     before applying it.
  2. Confirm that the change record of the update is reviewed before it is
     applied, and that the review covers the packages and the dependencies they
     introduce.
  3. Confirm that an update that fails verification is not applied, and that the
     failure is reported.
  4. Confirm that the verification cannot be bypassed by an unprivileged user.
- **Expected Result:** Every update is verified before it is applied, and a
  failed verification is not applied.
- **Evidence:** The package manager configuration and the change record.
- **Remediation:** Enable the verification, and require the review of the change
  record before an update is applied. Apply the change with a tested rollback.
- **References:** NIST SP 800-53 Rev. 5, SI-7, Software, Firmware and Information
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-40
  Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-PKG-001 | Repositories Are Trusted | Required | NOT-TESTED | | | | |
| LNX-PKG-002 | Package Signatures Are Verified | Required | NOT-TESTED | | | | |
| LNX-PKG-003 | Security Updates Are Applied Automatically | Required | NOT-TESTED | | | | |
| LNX-PKG-004 | A Package Inventory Is Maintained | Required | NOT-TESTED | | | | |
| LNX-PKG-005 | Vulnerable Packages Are Detected | Required | NOT-TESTED | | | | |
| LNX-PKG-006 | Repository Configuration Is Protected | Required | NOT-TESTED | | | | |
| LNX-PKG-007 | Updates Are Verified Before Application | Required | NOT-TESTED | | | | |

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
- NIST SP 800-123, _Guide to General Server Security_ (2017) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- NIST SP 800-40 Rev. 4, _Guide to Enterprise Patch Management Planning_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US Government public domain
- CIS Controls v8.1 — <https://www.cisecurity.org/controls> — proprietary, member-gated
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — proprietary, member-gated
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — various vendor

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
