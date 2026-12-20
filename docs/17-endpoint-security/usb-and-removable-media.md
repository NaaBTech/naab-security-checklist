# USB and Removable Media Security Checklist

## Metadata

- **Checklist ID:** END-USB
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Corporate desktops, laptops, engineering/OT workstations, removable
  storage devices, optical drives, and mobile tethering ports
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Removable storage devices (`USB flash drives`, external SSDs, SD cards, smartphone MTP mounts) serve
simultaneously as an initial-access malware ingress vector (`BadUSB`, `LNK`/`AutoRun` droppers) and
a high-speed data exfiltration channel bypassing network DLP inspection (`DPB-DLP-003`). Controls
that restrict only inbound reads leave sensitive intellectual property open to silent USB copying,
while write-only restrictions fail to stop infected drives from compromising endpoints.

This checklist establishes bidirectional device-control requirements aligned with NIST SP 800-53 Rev.
5 (`MP-7`), NIST SP 800-88 Rev. 2, and endpoint DLP baselines: bidirectional USB blocking, no-exec/
AutoRun suppression, VID/PID allowlisting paired with mandatory encryption, BadUSB/HID safeguards,
optical/MTP/wireless media restrictions, and time-bounded audited exceptions with sanitization.

## 2. Scope

**In scope**

- Bidirectional blocking (read/execute AND write) of unapproved removable storage (`END-USB-001`)
- AutoRun/AutoPlay disablement and `noexec` execution blocking on external media (`END-USB-002`)
- Hardware VID/PID allowlisting and mandatory BitLocker-To-Go/encrypted media enforcement (`END-USB-003`)
- BadUSB HID keyboard spoofing, USBGuard, and lock-screen accessory protections (`END-USB-004`)
- Smartphone MTP/PTP, optical drives, and local wireless transfer controls (`END-USB-005`)
- SIEM mount/copy auditing, time-bounded exceptions, and media sanitization (`END-USB-006`)

**Out of scope**

- Enterprise endpoint DLP content classification rules and proxy DLP — see
  [Data Loss Prevention](../11-data-privacy-security/data-loss-prevention.md) (`DPB-DLP-003`)
- Internal volume encryption (`BitLocker`/`FileVault`/`LUKS2`) — see
  [Disk Encryption](disk-encryption.md) (`END-ENCRYPT`)
- Physical datacenter USB port blocking — see [19 · Physical Security](../19-physical-security/index.md)

## 3. Applicability

Applies universally to all corporate desktops, laptops, and VDI endpoints supporting USB, PCIe/
Thunderbolt, SD card slots, optical readers, or wireless peer-to-peer transfer (`AirDrop`/`Bluetooth`).

## 4. Prerequisites

- **Access required:** Read-only access to MDM/EDR Device Control policies (Intune Attack Surface
  Reduction / Defender Device Control, CrowdStrike USB Device Control, Jamf, Linux `usbguard`/udev),
  hardware exception registries, and SIEM device-mount event logs.
- **Permissions:** Security auditor read permissions on MDM/EDR Device Control consoles and SIEM
  device-audit logs.
- **Preparation:** Obtain the list of approved encrypted hardware media (`VID`/`PID`/`Serial`) and
  documented business exceptions.
- **Authorisation:** Reading device-control policy rules is passive; insertion of approved test media
  requires a pre-authorized test laptop and benign hardware.

### Verification safety

- Auditing MDM/EDR Device Control configurations and reviewing mount event logs is passive and safe.
- Never insert unknown or unvetted USB media into any corporate workstation during testing (`only
  organization-owned formatted test media against designated test endpoints`).

## 5. Security Checklist

### END-USB-001 Bidirectional Blocking of Unapproved Removable Storage Media

- **Requirement:** Endpoint MDM and EDR/DLP device-control policies must block **both** read/mount
  access (preventing malware ingress) and write access (preventing data exfiltration per `DPB-DLP-003`)
  for unapproved USB flash drives, external hard drives, and SD card readers by default across all
  corporate workstations, permitting access solely via documented security-approved exceptions.
- **Security Objective:** Close both incoming removable-media infection vectors and outgoing offline
  bulk file copying simultaneously.
- **Risk:** Blocking only write access leaves infected personal drives able to mount malware onto
  corporate machines, whereas blocking only execute permissions fails to prevent multi-gigabyte source
  code or PII theft onto personal flash drives.
- **Applicability:** 100% of corporate desktops, laptops, and kiosks (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM/EDR Device Control policies (`Deny Read, Write, Execute` default rule on Removable
     Disks / USB Storage classes) confirming unapproved storage devices are denied bidirectionally.
  2. Test mounting an organization-owned unapproved USB flash drive on a staging endpoint verifying
     OS read, directory listing, and file write all fail with access-denied telemetry logged.
- **Expected Result:** Unapproved USB flash drives and SD cards are blocked from reading, writing, and
  mounting by default across all endpoint OS families.
- **Evidence:** MDM/EDR Device Control rule exports and staging read/write-denial test logs.
- **Remediation:** Deploy default-deny bidirectional Device Control policies in Defender/EDR/MDM
  targeting USB storage device classes (`DiskDrive` / `WPD` / `USBSTOR`), migrating valid users to
  scoped allowlists (`END-USB-003`).
- **References:** NIST SP 800-53 Rev. 5, MP-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-83 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/83/r1/final>; CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

### END-USB-002 Execution & AutoRun Prohibition Across Removable & Network Media

- **Requirement:** Endpoints MUST disable OS `AutoRun`/`AutoPlay` features across all removable and
  optical media (`NoDriveTypeAutoRun = 255`), enforce explicit no-execute policies blocking direct
  binary/script launch from any removable drive (`App Control` / `noexec` Linux mount / Defender
  ASR `Block untrusted and unsigned processes that run from USB`), and require malware scanning upon
  insertion even for approved drives (`END-USB-003`).
- **Security Objective:** Prevent removable-media worms, `.lnk` payloads, and Trojan executables from
  auto-executing or launching directly off mounted portable volumes.
- **Risk:** Even where read access is temporarily granted to ingest vendor media, direct execution
  from USB lets malicious binaries run before local antivirus/inspection settles.
- **Applicability:** All corporate workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit GPO/MDM registry and ASR rules (`NoDriveTypeAutoRun = 0xFF`, `Prevent auto-run` and ASR
     `b2b3f03d-6a65-4f7b-a9c7-1c7ef74a9ba4`) plus Linux `udev`/`fstab` `noexec,nosuid,nodev` flags.
  2. Verify on a staging endpoint with an approved test drive that executing a signed/unsigned test
     binary directly from the USB drive is blocked (`END-APPCONTROL`).
- **Expected Result:** AutoPlay/AutoRun is disabled OS-wide and execution directly from removable media
  is blocked even on allowlisted devices.
- **Evidence:** GPO/MDM AutoRun & ASR configs and staging USB execution-denial logs.
- **Remediation:** Set `NoDriveTypeAutoRun = 255` via GPO/MDM, enable Defender ASR USB execution
  blocking (`END-EDR-002`), and mount authorized Linux external volumes strictly with `noexec,nosuid`.
- **References:** NIST SP 800-83 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/83/r1/final>;
  Microsoft Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### END-USB-003 Hardware Allowlisting & Mandatory Encryption for Approved Portable Media

- **Requirement:** Any authorized removable-media write/read exception must restrict access strictly
  to approved hardware identifiers (`Vendor ID / Product ID / Hardware Serial Number`) paired with
  mandatory volume encryption (`Deny write access to removable drives not protected by BitLocker`
  on Windows, `APFS Encrypted` on macOS, `LUKS2` on Linux, or hardware-encrypted FIPS 140-3 validated
  drives) so plain unencrypted USB sticks can never accept corporate files (`END-ENCRYPT`).
- **Security Objective:** Guarantee that authorized portable business files cannot leave corporate
  premises in cleartext if an approved USB drive is lost in transit.
- **Risk:** Generic USB storage exceptions based purely on AD user group membership allow users to
  plug in arbitrary unencrypted promo sticks and walk out with plaintext files.
- **Applicability:** Workstations holding approved removable-media business exceptions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit Device Control exception rules verifying hardware-level `SerialNumber`/`InstanceId` or
     FIPS hardware-encrypted `VID/PID` pinning rather than generic wildcard storage allowlists.
  2. Audit BitLocker To Go / MDM encryption policies (`RDVDenyWriteAccess = 1` without BitLocker)
     confirming unencrypted external disks remain read-only or blocked on all exception systems.
- **Expected Result:** Authorized media exceptions bind to specific hardware IDs and reject write
  operations onto unencrypted portable volumes.
- **Evidence:** Scoped VID/PID/Serial exception lists and MDM BitLocker-To-Go write-denial configs.
- **Remediation:** Enforce `Deny write access to removable drives not protected by BitLocker` across
  the fleet, replace generic user exceptions with serial-pinned approved drives, and issue FIPS-
  validated hardware-encrypted media.
- **References:** NIST SP 800-111 — <https://csrc.nist.gov/pubs/sp/800/111/final>; NIST SP 800-53
  Rev. 5, MP-7, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-USB-004 BadUSB, HID Spoofing & Unauthorized Bus Access Prevention

- **Requirement:** Endpoints should defend against rogue `BadUSB`/malicious USB HID keystroke-
  injection devices and malicious peripheral bus enumeration using lock-screen peripheral restrictions
  (macOS `Allow accessories to connect = Ask for New Accessories / Never when locked`), Linux
  `USBGuard` device class allowlists (`blocking unexpected HID keyboards while screen is locked`), and
  Windows/BIOS Kernel DMA Protection (`END-DESKTOP-006`).
- **Security Objective:** Prevent physical attackers from plugging in programmable keystroke injectors
  (`Rubber Ducky`/`O.MG`) or rogue PCIe devices to execute admin commands when a machine sits locked.
- **Risk:** Even a screen-locked laptop blindly accepts simulated USB keyboard events unless OS/bus
  policies freeze new peripheral enumeration on locked desktops.
- **Applicability:** All portable laptops (`END-LAPTOP`), PAWs (`END-DESKTOP-005`), and high-risk
  desktop workstations.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Check macOS MDM security policies verifying `AllowAccessoriesWhenLocked = false` / supervised
     accessory approval (`Apple Platform Security`).
  2. Verify Linux `usbguard` daemon status/policy on Linux workstations and Kernel DMA Protection +
     lock-screen USB enumeration behavior across Windows/macOS fleets.
- **Expected Result:** Locked Apple Silicon Macs and Linux USBGuard hosts block unapproved new USB/
  Thunderbolt accessories until unlocked and approved.
- **Evidence:** MDM accessory-lock profiles, `usbguard` rule policies, and DMA protection reports.
- **Remediation:** Enforce supervised accessory lock policies on macOS via MDM, deploy `usbguard`
  allowlists on Linux desktops, and verify Kernel DMA Protection (`END-DESKTOP-006`).
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; Kernel.org and Linux Distribution Security
  Documentation — <https://www.kernel.org/doc/html/latest/>

### END-USB-005 Optical Media, MTP/PTP Smartphone Tethering & Wireless Media Transfer Controls

- **Requirement:** Endpoint device-control and DLP policies must extend beyond USB storage (`USBSTOR`)
  to govern Windows Portable Devices (`WPD` — smartphone `MTP`/`PTP` photo/file access), CD/DVD
  optical writers, Thunderbolt external enclosures, and local peer-to-peer wireless sharing (`Bluetooth
  OBEX` file transfer and macOS `AirDrop` to Everyone), preventing side-channel data bypasses.
- **Security Objective:** Eliminate alternate physical/short-range exfiltration channels when standard
  USB flash ports are blocked.
- **Risk:** Blocking `USBSTOR` alone fails if employees plug personal smartphones via USB (`MTP`) or
  transfer documents over Bluetooth OBEX / AirDrop.
- **Applicability:** 100% of corporate desktops and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM/EDR Device Control device-class IDs confirming `WPD` (`Windows Portable Devices` / MTP/
     PTP), optical drives (`CDRom`), and external SCSI/UAS enclosures are explicitly governed alongside
     `DiskDrive`.
  2. Confirm MDM profiles restrict `AirDrop` (`AllowAirDrop = false` or Contacts-Only per risk tier)
     and disable unapproved Bluetooth file-transfer OBEX profiles (`DPB-DLP-003`).
- **Expected Result:** WPD smartphone storage, optical burning, and public AirDrop/Bluetooth file
  sharing are explicitly blocked or controlled alongside standard USB drives.
- **Evidence:** Device Control WPD/CDRom class policies and MDM Bluetooth/AirDrop restrictions.
- **Remediation:** Add WPD/MTP/optical GUID classes to EDR/MDM Device Control block rules and lock
  AirDrop/Bluetooth file-sharing services via MDM profiles.
- **References:** NIST SP 800-53 Rev. 5, AC-19, MP-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### END-USB-006 Auditing, Exception Time-Bounding & Sanitization of Retired Removable Media

- **Requirement:** Endpoint telemetry (`END-MONITOR`) must log all removable-media insertion attempts
  (hardware IDs, user, action allowed/denied, and copied filenames/hashes where DLP inspects files),
  enforce automatic time-bound expiration (`<= 30–90 days`) on temporary USB access exceptions, and
  sanitize or destroy decommissioned portable drives under NIST SP 800-88 Rev. 2 (`DPB-DISPOSAL`).
- **Security Objective:** Maintain full forensic auditability of portable media usage, prevent stale
  exceptions from becoming permanent holes, and prevent residual data exposure on retired media.
- **Risk:** Forgotten temporary USB exemptions accumulate permanently across departments, while tossed
  flash drives in office bins expose unencrypted/deleted corporate data (`even after quick format`).
- **Applicability:** All endpoints subject to Device Control policies and any approved USB drive pools.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Query SIEM/EDR Device Control logs confirming full mount/allow/block/copy auditing with user
     and device hardware ID attribution (`VID`/`PID`/`Serial`).
  2. Review active temporary USB exception approvals verifying enforced expiration dates (`<= 90d`)
     and inspect NIST SP 800-88 Rev. 2 Purge/Destroy sanitization logs (`DPB-DISPOSAL-003`) for
     retired flash drives/SSDs.
- **Expected Result:** USB mount/block/file events stream to SIEM, temporary exceptions expire
  automatically, and retired portable media undergo verified sanitization or destruction.
- **Evidence:** SIEM device-control log samples, expiring-exception ticket ledger, and sanitization
  certificates.
- **Remediation:** Stream EDR Device Control events to SIEM, automate exception group TTLs via IAM
  lifecycle workflows, and implement physical shred/Purge disposal for retired flash media.
- **References:** NIST SP 800-88 Rev. 2, *Guidelines for Media Sanitization* (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP 800-53 Rev. 5, MP-6, MP-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-USB-001 | Bidirectional Blocking of Unapproved Removable Storage Media | Required | `NOT-TESTED` | | | | |
| END-USB-002 | Execution & AutoRun Prohibition Across Removable & Network Media | Required | `NOT-TESTED` | | | | |
| END-USB-003 | Hardware Allowlisting & Mandatory Encryption for Approved Portable Media | Required | `NOT-TESTED` | | | | |
| END-USB-004 | BadUSB, HID Spoofing & Unauthorized Bus Access Prevention | Recommended | `NOT-TESTED` | | | | |
| END-USB-005 | Optical Media, MTP/PTP Smartphone Tethering & Wireless Media Transfer Controls | Recommended | `NOT-TESTED` | | | | |
| END-USB-006 | Auditing, Exception Time-Bounding & Sanitization of Retired Removable Media | Required | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the Device Control policies, USB/
WPD/wireless scopes, exception ledgers, and disposal logs actually in scope, and excluded items.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-88 Rev. 2, *Guidelines for Media Sanitization* (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-111, *Guide to Storage Encryption Technologies for End User Devices* (2007) —
  <https://csrc.nist.gov/pubs/sp/800/111/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-83 Rev. 1 (2013) —
  <https://csrc.nist.gov/pubs/sp/800/83/r1/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — VARIOUS-VENDOR
- CIS Critical Security Controls v8.1 (identifier alignment only) —
  <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
