---
title: 17 Endpoint Security
---

# 17 · Endpoint Security

**Status:** Draft

## Scope

This domain covers the security of enterprise desktops, laptops, engineering workstations, shared
kiosks, and Privileged Access Workstations (`PAWs`): hardware root-of-trust and Secure Boot,
off-network laptop posture and remote wipe, cross-OS configuration baselines, behavioral EDR and
ransomware defense, host-based firewalls, full-disk encryption with pre-boot authentication,
bidirectional USB/removable-media restrictions, explicit application allowlisting, OS/third-party
patch SLAs, endpoint audit telemetry, and real-time device compliance enforcement. All 11 checklists
are authored at `Draft / Authoring Complete` pending independent technical review.

Specifically, Domain 17 covers:

- Desktop TPM 2.0/Secure Boot, Credential Guard, standard user sessions, kiosks, and PAWs (`END-DESKTOP`)
- Laptop zero-trust ZTNA/VPN tunneling, public Wi-Fi hygiene, sleep/DMA defense, and remote wipe (`END-LAPTOP`)
- Cross-OS baselines, legacy protocol removal, script/macro/LOLBin hardening, and browsers (`END-HARDEN`)
- Enterprise EDR blocking, behavioral ransomware rules, tamper protection, and host isolation (`END-EDR`)
- Multi-profile default-deny host firewalls, local-merge blocking, and stealth/VPN binding (`END-FIREWALL`)
- Live-verified FDE (`BitLocker`/`FileVault`/`LUKS2`), pre-boot auth, key escrow, and swap (`END-ENCRYPT`)
- Bidirectional USB/WPD/wireless blocking, AutoRun denial, encrypted VID/PID media, and BadUSB (`END-USB`)
- Explicit allowlisting separating publisher/hash/path rules, DLLs/scripts/drivers, and LOLBins (`END-APPCONTROL`)
- Automated OS/firmware/third-party patch rings, exploitability SLAs, and EOL OS retirement (`END-PATCH`)
- Comprehensive endpoint telemetry (`4688`/ScriptBlock/EDR), roaming shipping, and secret scrubbing (`END-MONITOR`)
- MDM hardware attestation, real-time Conditional Access posture, and device retirement (`END-COMPLIANCE`)

It does **not** cover server OS hardening (`03 · Server & OS Security`), smartphones and tablets
(`18 · Mobile Security`), or organizational security awareness (`01 · Governance, Risk & Compliance`).

## Planned Checklists

| ID | Topic | Status | Review State | Controls | Checklist |
|---|---|---|---|---:|---|
| `END-DESKTOP` | Desktop Security | Draft | Authoring Complete | 6 | [View](desktop-security.md) |
| `END-LAPTOP` | Laptop Security | Draft | Authoring Complete | 6 | [View](laptop-security.md) |
| `END-HARDEN` | Workstation Hardening | Draft | Authoring Complete | 6 | [View](workstation-hardening.md) |
| `END-EDR` | Antivirus and EDR | Draft | Authoring Complete | 6 | [View](antivirus-and-edr.md) |
| `END-FIREWALL` | Endpoint Firewall | Draft | Authoring Complete | 6 | [View](endpoint-firewall.md) |
| `END-ENCRYPT` | Disk Encryption | Draft | Authoring Complete | 6 | [View](disk-encryption.md) |
| `END-USB` | USB & Removable Media | Draft | Authoring Complete | 6 | [View](usb-and-removable-media.md) |
| `END-APPCONTROL` | Application Control | Draft | Authoring Complete | 6 | [View](application-control.md) |
| `END-PATCH` | Endpoint Patch Management | Draft | Authoring Complete | 6 | [View](endpoint-patch-management.md) |
| `END-MONITOR` | Endpoint Monitoring | Draft | Authoring Complete | 6 | [View](endpoint-monitoring.md) |
| `END-COMPLIANCE` | Device Compliance | Draft | Authoring Complete | 6 | [View](device-compliance.md) |

### Summary & Quick Navigation

- **Domain coverage:** 11 security documents · 66 controls
- **Priority breakdown:** `Required`: 49 · `Recommended`: 16 · `Advanced`: 1
- **Verification breakdown:** `Automated`: 31 · `Hybrid`: 20 · `Manual`: 15
- **Profiles:** [CI/CD Environment](../profiles/cicd-environment.md),
  [Enterprise Network](../profiles/enterprise-network.md),
  [Security Operations Environment](../profiles/security-operations-environment.md)
- **Mappings:** [NIST SP 800-53](../mappings/nist-sp-800-53.csv),
  [NIST CSF 2.0](../mappings/nist-csf.csv)

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-53 | Rev. 5 (Rel. 5.2.0) | `AC`, `AU`, `CM`, `IA`, `MP`, `SC`, `SI` endpoint control baselines. |
| NIST SP 800-40 | Rev. 4 (Sep 2022) | Enterprise patch management cadence, risk SLAs, and deployment rings. |
| NIST SP 800-111 | Nov 2007 | End-user device storage encryption, pre-boot auth, and recovery keys. |
| NIST SP 800-167 | Oct 2015 | Application allowlisting rule mechanisms, lifecycle, and enforcement. |
| NIST SP 800-83 | Rev. 1 (Jul 2013) | Malware prevention, behavioral detection, containment, and triage. |
| NIST SP 800-193 | May 2018 | Platform firmware resiliency, Secure Boot, and signed UEFI updates. |
| NIST SP 800-124 | Rev. 2 (May 2023) | MDM/UEM managed device posture, enrollment, and retirement lifecycle. |
| NIST SP 800-207 | Aug 2020 | Zero Trust Architecture device-bound identity and Conditional Access. |
| CIS Controls / Benchmarks | v8.1 / per product | Control identifier alignment and OS baseline alignment only (member-gated). |
| Vendor Security Baselines | Current | Microsoft Windows Security, Apple Platform Security, Linux Kernel docs. |

## Development Notes

- Encryption controls verify live boot/volume state and pre-boot protection rather than MDM
  policy assignment alone, separating OS software FDE from unvetted hardware SED defaults.
- Application control explicitly separates hash, publisher/certificate, Managed Installer, and
  read-only path mechanisms, pairing DLL/script/driver enforcement with LOLBin block rules.
- Device compliance links live MDM, EDR risk, 802.1X NAC, and IdP Conditional Access signals with
  finite grace windows and user self-remediation flows.
- Removable media controls enforce bidirectional read/write blocking, execution denial, and
  hardware-encrypted VID/PID allowlisting.

## Related Domains

- [03 · Server & OS Security](../03-server-os-security/index.md) — server OS hardening and baselines
- [10 · Identity & Access Management](../10-identity-access-security/index.md) — PAM and Conditional Access
- [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) — endpoint DLP and disposal
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — central SIEM ingestion and detections
- [18 · Mobile Security](../18-mobile-security/index.md) — smartphone/tablet MAM and mobile threat defense
