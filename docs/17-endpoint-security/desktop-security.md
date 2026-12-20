# Desktop Security Checklist

## Metadata

- **Checklist ID:** END-DESKTOP
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Corporate desktops, engineering workstations, virtual desktop/thin-client
  terminals, shared kiosks, and Privileged Access Workstations (PAWs)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Fixed corporate desktops and engineering workstations hold source code, financial tooling, browser
session cookies, and administrative access across enterprise offices and labs. Leaving UEFI/BIOS
setup unlocked for USB booting, running interactive sessions with standing administrator privileges,
exposing LSASS credentials in unprotected RAM, sharing persistent user sessions on kiosk
terminals, or accessing Tier-0 infrastructure from general-purpose productivity desktops invites
physical tampering and credential harvesting.

This checklist specifies verifiable requirements for hardware root-of-trust and UEFI Secure Boot
(`NIST SP 800-193`), workstation screen-lock and Credential Guard protections, non-privileged
daily sessions, multi-user kiosk isolation, Privileged Access Workstations (PAWs), and DMA port
hardening aligned with NIST SP 800-53 Rev. 5 and vendor security baselines.

## 2. Scope

**In scope**

- Hardware root-of-trust (`TPM 2.0`/Secure Enclave) and UEFI Secure Boot enforcement (`END-DESKTOP-001`)
- Workstation inactivity lock, cached logon limits, and Credential Guard (`END-DESKTOP-002`)
- Standard-user daily login enforcement and managed JIT local privilege control (`END-DESKTOP-003`)
- Shared kiosk, lab, and multi-user workstation session isolation (`END-DESKTOP-004`)
- Privileged Access Workstation (PAW) hardware isolation for Tier-0 admins (`END-DESKTOP-005`)
- Peripheral DMA lockdown, Wake-on-LAN, and untrusted boot-order restrictions (`END-DESKTOP-006`)

**Out of scope**

- Off-premises travel, Wi-Fi, and remote-wipe controls — see
  [Laptop Security](laptop-security.md) (`END-LAPTOP`)
- Cross-OS configuration baselines, browser policies, and LOLBin controls — see
  [Workstation Hardening](workstation-hardening.md) (`END-HARDEN`)
- Multi-tenant server OS hardening — see [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

- Controls `END-DESKTOP-001`, `END-DESKTOP-002`, `END-DESKTOP-003`, and `END-DESKTOP-006` apply to
  all corporate desktop and engineering workstations.
- Control `END-DESKTOP-004` applies specifically to shared call-center, lab, reception, or kiosk
  terminals used by multiple operators or untrusted visitors.
- Control `END-DESKTOP-005` applies as an `Advanced` control for Tier-0 identity, Active Directory,
  cloud organization root, and root PKI administrators (`IAM-PAM`).

## 4. Prerequisites

- **Access required:** Read-only access to endpoint management/MDM/GPO consoles (Intune, AD Group
  Policy, Jamf, Linux MDM), hardware firmware policy inventories, and kiosk/PAW provisioning profiles.
- **Permissions:** Security auditor read access across MDM compliance policies, GPOs, and sample
  workstation diagnostic outputs (`msinfo32`, `tpm.msc`, `mokutil`/`bootctl`, `csrutil`/`fdesetup`).
- **Preparation:** Obtain the desktop asset roster distinguishing standard corporate desktops,
  shared kiosks/labs, and Tier-0 PAW endpoints.
- **Authorisation:** Passive read-only MDM/GPO inspection requires written approval from endpoint
  engineering and system owners within scope.

### Verification safety

- Auditing MDM profiles, GPO settings, and read-only firmware status (`mokutil --sb-state`,
  `Confirm-SecureBootUEFI`) is passive and safe on live workstations.
- Never alter UEFI setup passwords or PAW firewall rules directly on active admin terminals during
  audits; validate changes via staging MDM rings first.

## 5. Security Checklist

### END-DESKTOP-001 Hardware Root-of-Trust (TPM 2.0 / Secure Enclave) & UEFI Secure Boot Enforcement

- **Requirement:** Corporate desktops must provision an active hardware root-of-trust (`TPM 2.0` on
  Windows/Linux or Apple T2/Silicon Secure Enclave on macOS), enable UEFI Secure Boot enforcing
  signed bootloaders and kernel images (`NIST SP 800-193`), enforce an administrative UEFI/firmware
  setup password (or Apple Silicon Startup/Recovery Lock), and prohibit external USB, optical, or
  unauthenticated PXE booting.
- **Security Objective:** Prevent unauthorized physical boot-media bypass, offline SAM/shadow
  extraction, and persistent bootkit injection prior to OS load.
- **Risk:** An unlocked BIOS/UEFI boot menu allows anyone with momentary physical access to boot a
  live USB toolkit, inspect unencrypted partitions, bypass local login, or flash modified boot code.
- **Applicability:** All corporate desktop workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query MDM/fleet hardware telemetry confirming TPM 2.0 Ready state (`Get-Tpm`), UEFI Secure
     Boot enabled (`Confirm-SecureBootUEFI`, `mokutil --sb-state`, or macOS Full Security), and
     current signed firmware revisions (`NIST SP 800-193`).
  2. Sample target desktop models verifying firmware setup passwords / MDM Recovery Lock are set and
     USB/external boot options remain locked behind firmware authentication.
- **Expected Result:** All in-scope desktops operate with active TPM 2.0/Secure Enclave, enforced
  Secure Boot, authenticated firmware settings, and blocked external boot paths.
- **Evidence:** Fleet TPM/Secure Boot telemetry export and sample firmware lock validation output.
- **Remediation:** Enable TPM 2.0 and UEFI Secure Boot in fleet BIOS/UEFI management packs (Dell
  Command/Lenovo/HP BIOS config or Apple MDM Recovery Lock), set unique per-policy firmware
  passwords, and lock boot order to the internal NVMe/OS disk.
- **References:** NIST SP 800-193, *Platform Firmware Resiliency Guidelines* —
  <https://csrc.nist.gov/pubs/sp/800/193/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### END-DESKTOP-002 Workstation Auto-Lock, Cached Credential Limits & Credential Guard

- **Requirement:** Desktops must enforce automatic idle screen locking (`<= 10 minutes` in standard
  offices; `<= 5 minutes` in shared/public areas) requiring full re-authentication on wake, limit
  cached domain logon verifiers (`CachedLogonsCount <= 2`, or `0` on fixed internal LAN workstations),
  and enable virtualization-based credential isolation (`Windows Defender Credential Guard` / VBS)
  to protect NTLM/Kerberos secrets from LSASS memory extraction.
- **Security Objective:** Prevent walk-up physical session hijacking and block Pass-the-Hash/Mimikatz
  credential dumping from workstation memory.
- **Risk:** Unattended unlocked desks grant immediate access to active SSO sessions, while legacy
  LSASS memory without Credential Guard surrenders domain hashes and TGTs upon a single local tool run.
- **Applicability:** All corporate desktop workstations; Credential Guard binds on Windows 10/11
  Enterprise/Education hardware supporting VBS/UEFI lock.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM/GPO screen-saver/power-lock settings (`Machine inactivity limit <= 600s` or `300s`,
     wake-require-password enabled, macOS `askForPasswordDelay = 0`) and `CachedLogonsCount`.
  2. Query Windows fleet status (`DeviceGuard` WMI `SecurityServicesRunning`) verifying VBS and
     Credential Guard active with UEFI lock across capable desktops.
- **Expected Result:** Screen inactivity locks trigger within policy limits, cached domain logons are
  strictly bounded, and Credential Guard runs active on capable Windows workstations.
- **Evidence:** MDM/GPO lock and Credential Guard compliance exports.
- **Remediation:** Push MDM/GPO machine inactivity lock (`<= 600s`), reduce `CachedLogonsCount` on
  fixed office desktops, and enable VBS + Credential Guard with UEFI Lock.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-53 Rev. 5, AC-11, AC-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-DESKTOP-003 Dedicated Non-Administrative Daily User Sessions & Managed Elevation

- **Requirement:** Standard corporate users must log in daily under unprivileged standard accounts
  without standing local administrator (`Administrators`, `wheel`, `sudo`) membership; local
  administrator accounts must disable default built-in `Administrator` (or restrict/rename) and rotate
  unique per-workstation passwords automatically via managed Local Administrator Password Solution
  (`Windows LAPS` / equivalent MDM secret rotation) or Ephemeral Privilege Management (`EPM`).
- **Security Objective:** Remove standing admin rights from routine phishing/browser execution paths
  and eliminate shared local admin password reuse enabling lateral movement (`Pass-the-Hash`).
- **Risk:** Compromising a browser tab or malicious macro under a standing local administrator grants
  malware instant permission to disable host firewalls, tamper with drivers, and extract local SAMs.
- **Applicability:** All enterprise desktops; managed developer exceptions must require explicit JIT
  elevation or isolated sandbox VMs (`END-APPCONTROL-006`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM/GPO local-group restriction policies (`Restricted Groups` / Intune Account Protection)
     confirming standard domain/Entra users are excluded from local `Administrators`/`sudoers`.
  2. Verify Windows LAPS (`Entra ID` / AD encrypted password backup with `<= 30`-day rotation and
     post-checkout reset) or equivalent macOS/Linux per-host JIT elevation tooling is active.
- **Expected Result:** Daily workstation sessions run unprivileged, standing local admin accounts
  use unique auto-rotated managed credentials, and temporary elevation is audited (`IAM-PAM`).
- **Evidence:** Local group compliance report, LAPS/EPM rotation configuration, and elevation audit logs.
- **Remediation:** Strip standing local admin memberships across standard user OU/groups, deploy LAPS
  with Entra/AD encryption, and adopt JIT/EPM approval tools for authorized technical roles.
- **References:** NIST SP 800-53 Rev. 5, AC-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### END-DESKTOP-004 Shared Kiosk, Lab & Multi-User Workstation Session Isolation

- **Requirement:** Shared desktops, manufacturing/lab terminals, and public kiosks must enforce
  dedicated multi-user/kiosk lockdown profiles isolating user state: automatically purging temporary
  profiles, clipboard, downloads, and browser session/credential storage upon logout or timeout,
  blocking persistent browser password managers, and restricting execution strictly to approved
  kiosk applications (`Assigned Access` / App Control).
- **Security Objective:** Prevent residual PII, session tokens, or cached downloads from persisting
  between consecutive operators on shared endpoints.
- **Risk:** Unwiped shared desktops let subsequent shift operators or public visitors hijack prior
  employees' still-active web sessions, downloads, or cached browser autofill tokens.
- **Applicability:** All shared workstations, call-center desks, manufacturing terminals, and kiosks.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect kiosk/shared-PC MDM policies (`SharedPCMode`, Windows `Assigned Access`, ChromeOS
     Managed Guest Session, or Linux ephemeral guest sessions) verifying automatic profile cleanup,
     idle logout, and disabled browser password saving/sync.
  2. Verify manually on a sample shared terminal that signing out wipes local `Downloads`, browser
     cookies, and session tokens completely before the next login.
- **Expected Result:** Shared terminals run under locked-down kiosk/ephemeral multi-user policies
  wiping user artifacts cleanly on every logout.
- **Evidence:** Shared-PC/kiosk MDM policies and post-logout cleanliness test logs.
- **Remediation:** Reconfigure shared desktops into Intune `SharedPC` / kiosk profiles, disable local
  browser credential persistence, and bind short idle-logout timers (`<= 5 min`).
- **References:** NIST SP 800-53 Rev. 5, AC-11, SC-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### END-DESKTOP-005 Privileged Access Workstation (PAW) Hardware Separation

- **Requirement:** Tier-0 administrative operations—managing Active Directory domain controllers,
  cloud organization root/IAM planes (`CLD-IAM`), enterprise Root CAs (`CRY-PKI`), MDM/EDR consoles,
  and production hypervisors—should execute solely from dedicated, hardened Privileged Access
  Workstations (`PAWs`) isolated onto dedicated management VLANs/ZTNA channels with web browsing,
  general email clients, and productivity suites blocked on the administrative host.
- **Security Objective:** Break the clean-source attack chain where phishing or browser exploits on an
  admin's daily laptop compromise Tier-0 control planes.
- **Risk:** Accessing Entra/AWS root or domain controller management from a standard user laptop
  receiving external email exposes organization-wide identity and backup keys to any phishing lure.
- **Applicability:** Tier-0 identity, cloud platform, PKI, security tooling, and hypervisor admins.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify Conditional Access / network ACLs (`IAM-CONDITIONAL`, `NET-SEG`) enforce device-certificate
     or hardware-PAW compliance constraints on Tier-0 portal/bastion logins (`blocking standard user
     workstations`).
  2. Inspect PAW MDM policies confirming general email clients, arbitrary internet browsing, and
     non-admin tools are blocked via host firewall (`END-FIREWALL`) and App Control (`END-APPCONTROL`).
- **Expected Result:** Tier-0 consoles accept access exclusively from dedicated PAWs stripped of
  untrusted email/web attack surfaces.
- **Evidence:** PAW hardware policy configs, Conditional Access device filters, and ACL enforcement logs.
- **Remediation:** Provision dedicated locked-down PAW devices (or reverse-hosted isolated admin
  environments where physical dual hardware is phased in) and gate Tier-0 IAM logins on PAW claims.
- **References:** Microsoft Windows Security Documentation (Privileged Access Architecture) —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-53 Rev. 5, AC-2, AC-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-DESKTOP-006 Peripheral Port Physical/Logical Lockdown & Wake-on-LAN/DMA Restrictions

- **Requirement:** Desktop workstations in publicly accessible or shared spaces should enforce Kernel
  Direct Memory Access (`DMA`) protection (blocking unauthenticated PCIe/Thunderbolt enumeration prior
  to OS login via IOMMU/VT-d/Apple DMA protections), disable Wake-on-LAN/network PXE boot unless
  explicitly justified for wired overnight maintenance, and lock physical/logical unused ports where
  threat models require (`END-USB`).
- **Security Objective:** Mitigate physical cold-boot/DMA bus-injection attacks and unauthorized
  network wake-up or PXE hijacking against stationary corporate desktops.
- **Risk:** Open Thunderbolt/PCIe slots on unattended office PCs allow rapid physical DMA memory
  reads bypassing screen locks, while active PXE boot lets rogue local devices serve malicious images.
- **Applicability:** Corporate desktops; critical in open offices, branches, and public-facing desks.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Check Windows `msinfo32` / PowerShell (`Kernel DMA Protection = On`) and UEFI/IOMMU configs
     verifying pre-boot DMA protection is active across Thunderbolt/USB4/PCIe ports.
  2. Inspect BIOS/UEFI policy confirming Wake-on-LAN (`WoL`) and network PXE boot are disabled or
     strictly scoped to wired NAC-authenticated (`NET-NAC-001`) maintenance segments.
- **Expected Result:** IOMMU/Kernel DMA Protection is active on supported desktops, and unmanaged
  PXE/WoL attack paths are disabled.
- **Evidence:** Fleet Kernel DMA Protection status and BIOS/UEFI configuration exports.
- **Remediation:** Enable VT-d/AMD-Vi/IOMMU and Windows Kernel DMA Protection via firmware updates
  and MDM, and disable unauthenticated PXE/Wake-on-LAN on standard desktops.
- **References:** NIST SP 800-193 — <https://csrc.nist.gov/pubs/sp/800/193/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-DESKTOP-001 | Hardware Root-of-Trust (TPM 2.0 / Secure Enclave) & UEFI Secure Boot Enforcement | Required | `NOT-TESTED` | | | | |
| END-DESKTOP-002 | Workstation Auto-Lock, Cached Credential Limits & Credential Guard | Required | `NOT-TESTED` | | | | |
| END-DESKTOP-003 | Dedicated Non-Administrative Daily User Sessions & Managed Elevation | Required | `NOT-TESTED` | | | | |
| END-DESKTOP-004 | Shared Kiosk, Lab & Multi-User Workstation Session Isolation | Required | `NOT-TESTED` | | | | |
| END-DESKTOP-005 | Privileged Access Workstation (PAW) Hardware Separation | Advanced | `NOT-TESTED` | | | | |
| END-DESKTOP-006 | Peripheral Port Physical/Logical Lockdown & Wake-on-LAN/DMA Restrictions | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the corporate desktops, shared
kiosks, and PAW fleets actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-193, *Platform Firmware Resiliency Guidelines* (2018) —
  <https://csrc.nist.gov/pubs/sp/800/193/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — VARIOUS-VENDOR

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
