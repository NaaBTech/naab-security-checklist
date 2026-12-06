# Windows Server Hardening

## Metadata

- **Checklist ID:** WND-HARDEN
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows Server hosts
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Windows Server hardening reduces the attack surface of a Windows host to the functions its
role requires and configures the remaining functions securely. The requirements here are
Windows-specific; the universal requirements that apply to every server regardless of
operating system are in [General Server Hardening](server-hardening.md).

## 2. Scope

**In scope**

- Operating system currency and support status
- Security baselines and configuration verification
- Service minimisation and Windows feature management
- User Account Control (UAC) configuration
- Local account hygiene and built-in account management
- Credential Guard and virtualisation-based security
- Secure Boot and firmware integrity
- Hardening verification and configuration drift

**Out of scope**

- The universal server requirements — see [General Server Hardening](server-hardening.md)
- Active Directory security — see [Active Directory Security](windows-active-directory.md)
- Group Policy — see [Group Policy Security](windows-group-policy.md)
- Windows authentication protocols — see [Windows Authentication](windows-authentication.md)
- The host firewall — see Windows Firewall Security
- Windows Defender configuration — see Windows Defender Security

## 3. Applicability

Every control applies to every Windows Server host. Controls that depend on the Windows
Server version or the hardware capability state that dependency, because the available
features and the configuration directives differ between versions and between hardware
configurations.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server, and the
  Windows Server version and build of each.
- **Preparation:** record the Windows Server edition, version, build number, and the role
  of each server.
- **Authorisation:** all verification procedures are passive. Remediation that changes the
  running configuration of a production host requires a change window and a tested
  rollback.

### Verification safety

All controls are read-only. No control restarts a service or changes a configuration.

## 5. Security Checklist

### WND-HARDEN-001 The Operating System Is Supported and Current

- **Requirement:** Each Windows Server runs a version that the vendor still supports, and
  the latest security updates are applied.
- **Security Objective:** The host receives security fixes for its operating system.
- **Risk:** An unsupported Windows Server does not receive security fixes. A supported
  server that is not current is exposed through vulnerabilities that the vendor has
  already fixed.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the Windows Server edition and version. `winver` or
     `Get-ComputerInfo | Select-Object OsName, OsVersion, OsBuildNumber` reports the
     installed version and requires no administrative privilege.
  2. Confirm that the version is within the vendor's supported range, and record the
     support status and the end of support date.
  3. Confirm that the latest security updates are applied, and record the last successful
     update date and the installed update level.
  4. Confirm that the update mechanism is configured to install security updates
     automatically or through an approved process.
- **Expected Result:** The operating system is supported and current, and the update
  mechanism is configured.
- **Evidence:** The version inventory, the support status, and the update record.
- **Remediation:** Upgrade to a supported version or apply the missing updates, with the
  rollback retained. Apply the change in a maintenance window, because a version upgrade
  may require a reboot.
- **References:** NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning
  (2022) — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-53 Rev. 5,
  SI-2, Flaw Remediation — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-002 A Security Baseline Is Applied and Verified

- **Requirement:** Each Windows Server is built from a documented security baseline, and
  the effective configuration is compared against the baseline at a defined interval.
- **Security Objective:** The running state of the host is known and matches a statement
  of intent.
- **Risk:** A baseline that exists only as a document is a baseline that is not applied. A
  host built from a standard image and then modified by hand drifts, and the drift is
  invisible until it is tested.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the security baseline document for the server's version, and record its
     identifier and version.
  2. Confirm the build record for the server, and that the build used the baseline.
  3. Compare the effective configuration against the baseline. `gpresult /r` displays the
     applied Group Policy settings and requires administrative privilege; the local
     security policy displays the effective local settings.
  4. Record the result of the comparison, including the date and the reviewer.
  5. Confirm that the comparison runs at a defined interval and that a drift is treated
     as a finding.
- **Expected Result:** The server was built from a baseline, its running state matches
  the baseline, and the comparison is repeated on a defined cycle.
- **Evidence:** The baseline identifier and version, the build record, the comparison
  result, and the review record.
- **Remediation:** Re-apply the baseline and record the result. Where the drift is
  deliberate, update the baseline and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-CIS-BENCHMARKS, CIS
  Benchmarks — <https://www.cisecurity.org/cis-benchmarks>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-003 Unnecessary Services and Windows Features Are Disabled or Removed

- **Requirement:** The Windows Server provides only the services, features and roles that
  its role requires, and every service, feature and role that is not required is
  disabled or removed.
- **Security Objective:** The attack surface of the host is limited to the functions the
  role needs.
- **Risk:** Every service that is enabled is a process that parses input and holds a
  listening socket. A service that no one uses is one that no one patches, and it is
  usually the service through which a host is compromised.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the security baseline for the server's role and version.
  2. Compare the enabled services against the baseline. `Get-Service | Where-Object
     {$_.StartType -ne 'Disabled'}` lists the services that are not disabled and
     requires no administrative privilege; `Get-WindowsFeature | Where-Object {$_.Installed}`
     lists the installed features and requires administrative privilege.
  3. Confirm that every service and feature not in the baseline is either disabled or
     removed, and that every item in the baseline is present.
  4. Count the services and features that are enabled but not in the baseline, and record
     them.
  5. Confirm that the baseline is versioned and that a change to it requires review.
- **Expected Result:** The enabled services and features match the baseline for the role,
  and the baseline is versioned and reviewed.
- **Evidence:** The baseline document, the service and feature listing, the comparison
  result, and the baseline review record.
- **Remediation:** Disable or remove the services and features that are not in the
  baseline, and confirm that the services the role requires are present. Disable a
  service before removing it, because removal cannot be reversed without reinstalling.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-123, Guide to
  General Server Security, Section 3.1 — <https://csrc.nist.gov/pubs/sp/800/123/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-004 User Account Control Is Enabled and Configured Securely

- **Requirement:** User Account Control (UAC) is enabled, and the elevation behaviour
  requires administrative approval, and the built-in Administrator account is not used
  for routine administration.
- **Security Objective:** A standard user cannot perform administrative actions without
  an explicit, auditable elevation.
- **Risk:** UAC disabled removes the boundary between standard and administrative
  execution, so any process that a user runs can run with full administrative privilege.
  Using the built-in Administrator account for routine work makes every process on that
  account administrative by default.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the UAC setting. The registry value
     `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\EnableLUA` must be
     `1`; read access requires administrative privilege.
  2. Confirm the elevation behaviour. The registry value
     `ConsentPromptBehaviorAdmin` must require administrative approval, and
     `PromptOnSecureDesktop` must be enabled.
  3. Confirm that the built-in Administrator account is disabled or is not used for
     routine administration.
  4. Confirm that the UAC settings are applied through the security baseline and are
     not overridden by a local policy.
- **Expected Result:** UAC is enabled, elevation requires administrative approval, and
  the built-in Administrator account is not used for routine work.
- **Evidence:** The registry values, the local security policy, and the account status.
- **Remediation:** Enable UAC and set the elevation behaviour to require administrative
  approval, and disable or restrict the built-in Administrator account. Apply the change
  with a rollback, because disabling UAC can affect applications that expect elevation.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-005 Local Accounts Are Managed and Protected

- **Requirement:** Local accounts are limited to those the role requires, default and
  built-in accounts are renamed or disabled, and the local password policy meets the
  organisation's standard.
- **Security Objective:** The host does not expose a known account name or a weak
  credential that can be used to gain access.
- **Risk:** The default names of the built-in accounts are known to every attacker, so
  renaming them removes a predictable target. A local account that is not needed is a
  credential that is not monitored.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the local accounts. `Get-LocalUser` lists the local accounts and their
     status and requires administrative privilege.
  2. Confirm that the built-in Administrator and Guest accounts are disabled or renamed,
     and that no account exists that the role does not require.
  3. Confirm that the local password policy meets the organisation's standard, and
     record the minimum length, complexity and age settings.
  4. Confirm that the local account inventory is reconciled against the asset inventory
     and the role of the host.
  5. Confirm that the local accounts are reviewed at a defined interval.
- **Expected Result:** The local accounts are limited to those the role requires, the
  built-in accounts are disabled or renamed, and the password policy meets the standard.
- **Evidence:** The local account listing, the password policy, and the review record.
- **Remediation:** Disable or remove the accounts that are not required, rename or
  disable the built-in accounts, and set the password policy to the organisation's
  standard. Apply the change with a rollback, because disabling an account that a
  service depends on interrupts the service.
- **References:** NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-63B-4, Digital
  Identity Guidelines — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-006 Credential Guard Is Enabled

- **Requirement:** Windows Defender Credential Guard is enabled where the hardware and
  firmware support it, so that credentials are protected in a virtualisation-based
  security environment.
- **Security Objective:** Credentials stored on the host cannot be extracted from memory
  by a process running on the host.
- **Risk:** Without Credential Guard, credentials that are in memory can be extracted by a
  process that has administrative privilege, including the credentials of users who
  have logged in to the host.
- **Applicability:** Applies to every Windows Server host that supports virtualisation-
  based security. A host that does not support it records the control as not applicable
  with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the hardware and firmware support virtualisation-based security.
     `msinfo32` reports the virtualisation-based security status and requires no
     administrative privilege.
  2. Confirm that Credential Guard is enabled. The registry value
     `HKLM\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity\Enabled`
     and the Credential Guard setting in the local security policy are checked.
  3. Confirm that the setting is applied through the security baseline and survives a
     reboot.
  4. Confirm that the host is not running a workload that is incompatible with
     Credential Guard.
- **Expected Result:** Credential Guard is enabled and operating, and the setting
  survives a reboot.
- **Evidence:** The system information output, the registry values, and the local
  security policy.
- **Remediation:** Enable Credential Guard through the security baseline, and confirm
  that the host supports virtualisation-based security. Apply the change in a
  maintenance window, because enabling it requires a reboot.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-007 Secure Boot Is Enabled

- **Requirement:** Secure Boot is enabled, so that the firmware verifies the integrity of
  the bootloader and the operating system before it runs.
- **Security Objective:** A host cannot be booted from an unauthorised bootloader or
  operating system.
- **Risk:** A host without Secure Boot can be booted from a modified bootloader or a
  removable device, which bypasses the operating system's access controls.
- **Applicability:** Applies to every Windows Server host whose firmware supports Secure
  Boot. A host whose firmware does not support it records the control as not applicable
  with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the Secure Boot state. `Confirm-SecureBootUEFI` reports the state and
     requires administrative privilege; `msinfo32` reports it and requires no
     administrative privilege.
  2. Confirm that Secure Boot is enabled and that the firmware is in UEFI mode.
  3. Confirm that the boot order does not prefer removable media.
  4. Confirm that the firmware is protected by a password, so that the Secure Boot
     setting cannot be disabled without it.
- **Expected Result:** Secure Boot is enabled, the firmware is in UEFI mode, and the
  firmware is password-protected.
- **Evidence:** The Secure Boot state, the firmware mode, and the firmware configuration.
- **Remediation:** Enable Secure Boot and set the firmware to UEFI mode, and set a
  firmware password. Apply the change in a maintenance window, because enabling Secure
  Boot may require a reboot.
- **References:** NIST SP 800-53 Rev. 5, CM-7, Least Functionality —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-HARDEN-008 Hardening Is Verified by Test and by Inspection

- **Requirement:** Every Windows Server's hardening is verified by a combination of
  configuration inspection and a runtime test, and the verification is performed by
  someone other than the person who applied the hardening.
- **Security Objective:** A hardening control that was applied incorrectly is found
  before it is relied upon.
- **Risk:** A configuration that is correct on paper but wrong in effect is the common
  failure mode of hardening. A verification that inspects only the configuration cannot
  detect a setting that is overridden by a Group Policy object, a default that is
  restored by an update, or a service that re-enables itself.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the verification procedure for the server's baseline includes both
     configuration inspection and a runtime test, and that the two are distinct.
  2. Confirm that the verification is performed by a person who did not apply the
     hardening, or by an automated tool that was not written by that person.
  3. Confirm that the verification result is recorded, with the date, the verifier and
     the outcome.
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
  Assessment, Section 4 — <https://csrc.nist.gov/pubs/sp/800/115/final>;
  NIST SP 800-53 Rev. 5, CA-7, Continuous Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WND-HARDEN-009 Configuration Drift Is Detected and Reviewed

- **Requirement:** The effective configuration of each Windows Server is compared against
  its baseline at a defined interval, and a divergence is detected and reviewed, and the
  comparison runs automatically rather than being performed by hand.
- **Security Objective:** A change to the host's configuration is detected before it is
  relied upon.
- **Risk:** A host that is hardened on the day it is built drifts afterwards, as
  administrators make changes and as updates restore defaults. A drift that is not
  detected becomes the new baseline, and the hardening is eventually absent without
  anyone knowing.
- **Applicability:** Applies to every Windows Server host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a comparison tool is configured for the server and that it runs at a
     defined interval.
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
- **Remediation:** Configure the comparison tool for the server, schedule it, and define
  the recipient and the action on divergence. Where a tool cannot be deployed, perform a
  manual review at a shorter interval and record the reason.
- **References:** NIST SP 800-53 Rev. 5, CM-6, Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-HARDEN-001 | The Operating System Is Supported and Current | Required | NOT-TESTED | | | | |
| WND-HARDEN-002 | A Security Baseline Is Applied and Verified | Required | NOT-TESTED | | | | |
| WND-HARDEN-003 | Unnecessary Services and Windows Features Are Disabled or Removed | Required | NOT-TESTED | | | | |
| WND-HARDEN-004 | User Account Control Is Enabled and Configured Securely | Required | NOT-TESTED | | | | |
| WND-HARDEN-005 | Local Accounts Are Managed and Protected | Required | NOT-TESTED | | | | |
| WND-HARDEN-006 | Credential Guard Is Enabled | Required | NOT-TESTED | | | | |
| WND-HARDEN-007 | Secure Boot Is Enabled | Required | NOT-TESTED | | | | |
| WND-HARDEN-008 | Hardening Is Verified by Test and by Inspection | Required | NOT-TESTED | | | | |
| WND-HARDEN-009 | Configuration Drift Is Detected and Reviewed | Required | NOT-TESTED | | | | |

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
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-123, _Guide to General Server Security_ (2008) —
  <https://csrc.nist.gov/pubs/sp/800/123/final> — US Government public domain
- SRC-CIS-BENCHMARKS, _CIS Benchmarks_ — <https://www.cisecurity.org/cis-benchmarks> —
  proprietary, member-gated
- SRC-VENDOR-WINDOWS, _Microsoft Windows Security Documentation_ —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
