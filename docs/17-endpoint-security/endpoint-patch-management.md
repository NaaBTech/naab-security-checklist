# Endpoint Patch Management Checklist

## Metadata

- **Checklist ID:** END-PATCH
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Quarterly
- **Applicable Environments:** Enterprise desktops, laptops, VDI golden images, third-party
  applications, browsers, and endpoint UEFI/driver updates
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Workstations run hundreds of internet-facing parsers—browsers, PDF readers, office suites, VPN/ZTNA
agents, media codecs, and OS kernels—making them prime targets for client-side zero-day and N-day
exploitation. Delays in patching off-network roaming laptops, ignoring third-party user-space apps,
allowing perpetual user reboot deferrals, or continuing End-of-Life OS builds leave fleets exposed to
widely exploited vulnerabilities months after vendor patches ship.

This checklist specifies verifiable requirements grounded in `NIST SP 800-40 Rev. 4` (*Guide to
Enterprise Patch Management Planning*) covering ring-based OS/firmware patching, risk-based SLAs,
third-party application/browser patching, EOL OS retirement, internet-native signed patch delivery,
and compliance-backed reboot enforcement.

## 2. Scope

**In scope**

- Automated ring-based OS kernel and UEFI/firmware patching cadence (`END-PATCH-001`)
- Risk-based remediation SLAs (`KEV`/zero-day, Critical, High, Medium) (`END-PATCH-002`)
- Third-party application, browser, and runtime patch management (`END-PATCH-003`)
- Supported OS version lifecycle enforcement and EOL retirement (`END-PATCH-004`)
- Cryptographically verified update delivery across off-network roaming endpoints (`END-PATCH-005`)
- Stalled-patch alerting, reboot deadline enforcement, and posture feedback (`END-PATCH-006`)

**Out of scope**

- Server fleet OS and hypervisor patch orchestration — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- Enterprise vulnerability scanning architecture and DevSecOps SCA — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- Conditional access gating rules evaluating minimum OS patch levels — see
  [Device Compliance](device-compliance.md) (`END-COMPLIANCE-002`)

## 3. Applicability

Applies universally to all corporate Windows, macOS, and Linux endpoints, including remote/hybrid
laptops operating exclusively off-premises and persistent/non-persistent VDI images.

## 4. Prerequisites

- **Access required:** Read-only access to MDM update rings (`Windows Autopatch`/`WUfB`, `Jamf/macOS
  Declarative Device Management`, Linux patch orchestration), third-party patch catalogs (`Intune EPM`/
  `Patch My PC`/`Homebrew`/`unattended-upgrades`), vulnerability telemetry, and Conditional Access
  minimum-OS compliance policies.
- **Permissions:** Security auditor read permissions across patch dashboards and CVE vulnerability
  inventories.
- **Preparation:** Obtain the organization's formal patch SLA schedule and inventory of supported OS
  builds (`Windows 11/10 ESU`, `macOS N / N-1 / N-2`, supported Linux LTS kernels).
- **Authorisation:** Passive patch telemetry and compliance dashboard inspection require written scope
  authorisation; never trigger unscheduled forced fleet reboots during verification.

### Verification safety

- Auditing update ring configurations, installed KB/version inventories, and stalled-device reports is
  passive and non-disruptive.

## 5. Security Checklist

### END-PATCH-001 Automated OS & Firmware Patching Cadence & Rings

- **Requirement:** Endpoint OS security patches and vendor-signed UEFI/BIOS/driver updates (`NIST SP
  800-193`) must deploy automatically through staged deployment rings (`IT/Canary` -> `Early Pilot`
  -> `Broad Production`, per `NIST SP 800-40r4`) via MDM (`Windows Autopatch / WUfB`, macOS DDM
  Software Updates, Linux `unattended-upgrades`/MDM) with zero reliance on manual user opt-in.
- **Security Objective:** Deliver monthly quality/security updates and UEFI vulnerability fixes reliably
  while catching rare hardware regressions early in pilot rings before fleet-wide impact.
- **Risk:** Requiring manual WSUS approval queues or user-triggered Windows/macOS updates creates weeks
  of exposure across distributed remote laptops and leaves Intel/AMD/UEFI firmware unpatched.
- **Applicability:** 100% of managed corporate desktops, laptops, and VDI golden images.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM update-ring policies confirming automated monthly OS patching (`QualityUpdateDeferral
     <= 3–7 days` across broad rings) plus automated driver/UEFI firmware delivery (`Dell/Lenovo/HP/
     Apple` signed updates).
  2. Verify canary/pilot ring coverage (`>= 5%` representative hardware) executes ahead of broad
     deployment with rollback pause-controls documented (`NIST SP 800-40r4`).
- **Expected Result:** Automated ring-based OS and UEFI firmware updates execute fleet-wide without
  manual user intervention.
- **Evidence:** MDM OS/firmware update ring configurations and pilot-to-broad rollout telemetry.
- **Remediation:** Enable automated Windows Update for Business / Autopatch rings (including driver
  & firmware rings), macOS DDM automated update policies, and Linux unattended security updates.
- **References:** NIST SP 800-40 Rev. 4, *Guide to Enterprise Patch Management Planning* (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP 800-193 —
  <https://csrc.nist.gov/pubs/sp/800/193/final>

### END-PATCH-002 Risk-Based Remediation SLAs (Critical / High / Actively Exploited)

- **Requirement:** Endpoint patch governance must define and track binding remediation SLAs anchored
  in exploitability (`NIST SP 800-40r4`): `<= 48–72 hours` expedited emergency rollout for actively
  exploited zero-days/emergency advisories, `<= 14 days` for Critical/High OS and browser patches,
  and `<= 30 days` for Medium severity updates, enforcing zero-day emergency ring bypass capabilities.
- **Security Objective:** Compress the exposure window between public exploit availability and fleet-
  wide endpoint remediation.
- **Risk:** Treating zero-day browser/OS RCEs on the same slow 30-day WSUS cycle as low-risk updates
  grants threat actors weeks to compromise roaming user laptops.
- **Applicability:** All enterprise workstations and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the formal patch SLA policy verifying explicit emergency/expedited windows (`<= 72h`),
     Critical/High windows (`<= 14d`), and Medium windows (`<= 30d`).
  2. Audit EDR/vulnerability telemetry (`last 90 days`) verifying median time-to-remediate across
     recent Critical OS/browser patches and expedited deployment records for emergency advisories.
- **Expected Result:** Binding risk-prioritized SLAs govern endpoint updates, supported by verified
  expedited rollout capability (`<= 72h`) and telemetry compliance tracking.
- **Evidence:** Patch SLA policy, last-90-day remediation metrics, and expedited update log sample.
- **Remediation:** Enable MDM `Expedite Quality Updates` / macOS `DDM target localDateTime` rapid
  security response triggers and automate SLA breach escalations.
- **References:** NIST SP 800-40 Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP
  800-53 Rev. 5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-PATCH-003 Comprehensive Third-Party Application, Browser & Extension Patching

- **Requirement:** Patch management must extend beyond base OS updates to centrally cover third-party
  internet-facing desktop applications—including web browsers (`forced auto-update + relaunch grace`),
  PDF viewers, Microsoft 365/office suites, archive utilities, VPN/ZTNA agents, conferencing clients,
  and developer runtimes (`Git`, `Node`, `Python`, `JDK`)—via MDM/Enterprise App Management catalogs.
- **Security Objective:** Eliminate high-impact RCEs in third-party parsers and long-running browser
  tabs left open without restarts for weeks.
- **Risk:** Fully patched Windows/macOS kernels remain vulnerable if users run unpatched PDF readers,
  7-Zip/WinRAR, or browsers ignoring pending security updates across multi-week uptime streaks.
- **Applicability:** All managed corporate workstations and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM/third-party patching tooling (`Intune Enterprise App Management`, `Patch My PC`, `Jamf
     App Installers`, Linux package managers) verifying automated coverage across browsers, PDF tools,
     VPN/ZTNA agents, office suites, and common collaboration/dev runtimes.
  2. Verify browser policies enforce automatic background update checks and forced restart prompts
     (`RelaunchNotification` `<= 48–72 hours`).
- **Expected Result:** Third-party desktop applications and browsers update automatically through
  centralized tooling with enforced restart deadlines and tracked CVE currency.
- **Evidence:** Third-party patch catalog inventory, browser relaunch policy, and vulnerability scan
  currency report.
- **Remediation:** Onboard high-risk third-party utilities into automated MDM app patching and enforce
  browser `RelaunchNotification` deadlines (`END-HARDEN-005`).
- **References:** NIST SP 800-40 Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; CIS
  Critical Security Controls v8.1 — <https://www.cisecurity.org/controls>

### END-PATCH-004 Supported OS Lifecycle Enforcement & End-of-Life Retirement

- **Requirement:** Endpoints MUST run vendor-supported operating system releases receiving active
  security updates (`e.g., Windows 11 supported builds or explicitly enrolled Windows 10 ESU`, currently
  supported `macOS` branches, and active `Linux` LTS releases); endpoints running End-of-Life (EOL)
  OS builds or unsupported feature versions MUST be flagged and blocked from corporate SSO/ZTNA
  access via Device Compliance (`END-COMPLIANCE-002`).
- **Security Objective:** Prevent legacy unpatched workstations (`unsupported OS builds lacking monthly
  security patches`) from anchoring persistent network footholds.
- **Risk:** Unpatched EOL workstations cannot receive vendor fixes for newly published kernel or SMB
  exploits, acting as permanent soft targets inside corporate networks.
- **Applicability:** 100% of corporate desktops, laptops, and VDI endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query MDM/CMDB OS build inventories verifying zero production endpoints run End-of-Life OS
     releases without an approved, documented ESU/isolation mitigation ticket.
  2. Audit Conditional Access / MDM compliance policies (`END-COMPLIANCE-002`) verifying `Minimum OS
     Version` checks actively block obsolete OS builds from authenticating (`blocked at IdP/ZTNA`).
- **Expected Result:** Active fleet endpoints run vendor-supported OS versions, and minimum-OS
  Conditional Access gates enforce automatic access blocks on EOL releases.
- **Evidence:** Fleet OS version distribution table and MDM `Minimum OS Version` compliance rule.
- **Remediation:** Enforce feature-update upgrade rings (`Windows 11` / current `macOS`), migrate or
  isolate legacy hardware dependencies offline, and tighten MDM Minimum OS compliance thresholds.
- **References:** NIST SP 800-40 Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>;
  Microsoft Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>;
  Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web>

### END-PATCH-005 Cryptographic Update Integrity & Offline/Roaming Delivery Availability

- **Requirement:** OS and application updates MUST be fetched strictly from vendor-authenticated
  HTTPS CDN endpoints or internal WSUS/repository servers enforcing TLS 1.2/1.3 (`CRY-TLS`) and
  cryptographic signature verification (`Authenticode`/Microsoft Catalog/Apple Notarization/GPG-signed
  `apt`/`dnf` metadata), while enabling internet-direct MDM patch delivery so roaming remote laptops
  patch cleanly off-network without waiting for corporate VPN connectivity.
- **Security Objective:** Protect endpoints from rogue MITM update-server spoofing (`WSUS HTTP/evil-wsus`
  or unsigned `.deb`/`.pkg` tampering) while ensuring continuous patching for remote workers.
- **Risk:** Plaintext internal HTTP WSUS endpoints allow any on-path LAN attacker to serve arbitrary
  system-privileged executables as Windows updates, while VPN-only WSUS traps remote laptops unpatched.
- **Applicability:** All endpoint patch infrastructures (`cloud MDM`, `WSUS`, `macOS`, `Linux` repos).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit update source settings confirming zero plaintext `http://` WSUS/repo mirrors (`https://`
     only + cryptographic GPG/`Authenticode` signature checks enabled).
  2. Confirm off-network roaming laptops pull OS/third-party updates directly over internet cloud CDNs
     (`WUfB`/`Apple CDN`/`cloud MDM`) without requiring full-tunnel VPN check-in.
- **Expected Result:** Every patch source uses TLS + cryptographic package verification and delivers
  updates directly to roaming laptops off-VPN.
- **Evidence:** Update URL/WSUS TLS config, `apt`/`dnf` GPG config checks, and remote-laptop patch
  check-in logs.
- **Remediation:** Eliminate legacy plaintext HTTP WSUS links (`migrate to WUfB/Autopatch or enforce
  TLS-pinned WSUS + cloud CMG`), enforce GPG checks across Linux repos, and verify remote delivery.
- **References:** NIST SP 800-40 Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; NIST SP
  800-53 Rev. 5, SI-2, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-PATCH-006 Patch Compliance Telemetry, Stalled-Endpoint Alerting & Reboot Enforcement

- **Requirement:** Endpoint management must track patch installation failures, pending-reboot age, and
  silent deferral drift across the fleet (`>= 95%` SLA compliance target within window), enforcing
  mandatory countdown reboot deadlines (`Auto-restart after grace period <= 3–7 days` post-install)
  and feeding prolonged unpatched states directly into Device Compliance (`END-COMPLIANCE-003`).
- **Security Objective:** Prevent kernel and security patches from sitting unapplied in "Pending
  Reboot" state for weeks while users repeatedly dismiss restart prompts.
- **Risk:** Many high-severity OS kernel updates take effect solely after reboot; indefinite restart
  snoozing leaves laptops fully vulnerable despite patch download logs claiming "Installed."
- **Applicability:** All managed corporate workstations and laptops.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM update deadline configs (`DeadlineForFeatureUpdates`/`DeadlineForQualityUpdates`,
     macOS DDM `TargetLocalDateTime` forced restart) verifying finite non-dismissible reboot deadlines.
  2. Audit fleet patch dashboards tracking pending-reboot duration (`> 7 days` flagged) and failed
     install errors (`0x80...` remediated via MDM repair scripts or compliance blocks).
- **Expected Result:** Finite reboot deadlines force restarts within SLA, and failed or stalled
  patching devices trigger alerting and automated remediation.
- **Evidence:** MDM update deadline configs and fleet pending-reboot/error telemetry summary.
- **Remediation:** Configure Intune/Autopatch and macOS DDM forced-reboot grace deadlines (`e.g., 3–5
  days`) and auto-flag devices exceeding patch SLA in Conditional Access (`END-COMPLIANCE-003`).
- **References:** NIST SP 800-40 Rev. 4 — <https://csrc.nist.gov/pubs/sp/800/40/r4/final>;
  Microsoft Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-PATCH-001 | Automated OS & Firmware Patching Cadence & Rings | Required | `NOT-TESTED` | | | | |
| END-PATCH-002 | Risk-Based Remediation SLAs (Critical / High / Actively Exploited) | Required | `NOT-TESTED` | | | | |
| END-PATCH-003 | Comprehensive Third-Party Application, Browser & Extension Patching | Required | `NOT-TESTED` | | | | |
| END-PATCH-004 | Supported OS Lifecycle Enforcement & End-of-Life Retirement | Required | `NOT-TESTED` | | | | |
| END-PATCH-005 | Cryptographic Update Integrity & Offline/Roaming Delivery Availability | Required | `NOT-TESTED` | | | | |
| END-PATCH-006 | Patch Compliance Telemetry, Stalled-Endpoint Alerting & Reboot Enforcement | Recommended | `NOT-TESTED` | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the update rings, third-party app
catalogs, supported OS baselines, and deadline enforcement policies actually in scope, and excluded items.

## 7. References

- NIST SP 800-40 Rev. 4, *Guide to Enterprise Patch Management Planning* (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-193, *Platform Firmware Resiliency Guidelines* (2018) —
  <https://csrc.nist.gov/pubs/sp/800/193/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY
- CIS Critical Security Controls v8.1 (identifier alignment only) —
  <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
