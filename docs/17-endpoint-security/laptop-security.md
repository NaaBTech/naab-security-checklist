# Laptop Security Checklist

## Metadata

- **Checklist ID:** END-LAPTOP
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Corporate laptops, field/remote workstations, hybrid work devices, and
  international travel devices
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Portable laptops routinely leave physically secured office networks and operate on home Wi-Fi,
hotel hotspots, airports, and co-working spaces, exposing them to physical theft, cold-boot or
sleep-state attacks, untrusted LAN MITM probing, and rogue firmware manipulation. When stolen or
lost without pre-boot protection, full-disk encryption, and rapid remote-lock/wipe workflows,
offline access yields cached files, local browser cookies, and VPN secrets.

This checklist specifies verifiable requirements for off-network zero-trust tunneling, untrusted
network hygiene, sleep/hibernate and cold-boot mitigation, rapid lost/stolen device lock/wipe
containment, firmware/recovery locking, and international travel safeguards aligned with NIST SP
800-207, NIST SP 800-193, and vendor platform guidance.

## 2. Scope

**In scope**

- Zero-trust remote tunneling and always-on authenticated connectivity off-network (`END-LAPTOP-001`)
- Public network hygiene, disabled open-Wi-Fi auto-join, and suppressed sharing (`END-LAPTOP-002`)
- Sleep-to-hibernate power transitions and DMA cold-boot resistance (`END-LAPTOP-003`)
- Remote lock, remote wipe, and lost/stolen laptop containment SLA (`END-LAPTOP-004`)
- Pre-boot physical firmware/RecoveryOS lock and signed update integrity (`END-LAPTOP-005`)
- Travel endpoint configuration, privacy screens, and unmanaged cloud sync blocks (`END-LAPTOP-006`)

**Out of scope**

- BitLocker/FileVault/LUKS2 disk encryption algorithms, pre-boot PIN, and key escrow — see
  [Disk Encryption](disk-encryption.md) (`END-ENCRYPT`)
- Host firewall profile rules (`Public` profile defaults) — see
  [Endpoint Firewall](endpoint-firewall.md) (`END-FIREWALL`)
- Smartphones and tablets — see [18 · Mobile Security](../18-mobile-security/index.md)

## 3. Applicability

Applies universally to every corporate laptop and portable workstation operating outside physical
corporate premises, with `END-LAPTOP-006` binding additionally to staff travelling across borders or
carrying high-sensitivity data.

## 4. Prerequisites

- **Access required:** Read-only access to MDM policies (Intune, Jamf, Workspace ONE), ZTNA/VPN
  client configurations, remote-wipe playbooks, and corporate travel security procedures.
- **Permissions:** Security auditor read permissions on MDM compliance portals, ZTNA posture checks,
  and lost/stolen incident tickets.
- **Preparation:** Identify active laptop platforms (`Windows`, `macOS`, `Linux`) and verify the
  remote-wipe and token-revocation SLA targets.
- **Authorisation:** Passive MDM profile inspection is safe; never trigger an actual remote lock or
  remote wipe test outside a pre-authorized spare/test laptop.

### Verification safety

- Auditing Wi-Fi policies, power/hibernate settings, ZTNA configs, and wipe procedures is passive
  and completely non-disruptive.
- Test remote-wipe automation strictly on designated non-production QA laptops.

## 5. Security Checklist

### END-LAPTOP-001 Zero-Trust Remote Access & Always-On Authenticated Tunneling

- **Requirement:** Laptops operating outside trusted corporate networks must authenticate access to
  private enterprise resources strictly through managed Zero Trust Network Access (`ZTNA`, `NIST SP
  800-207`, `NET-ZTNA`) or always-on MFA-bound VPN tunnels (`NET-VPN`) using hardware-backed
  device identity certificates (`END-COMPLIANCE-001`), routing internet DNS/web egress through
  Protective DNS (`EDM-DNS-005`) and Secure Web Gateway controls where policy dictates.
- **Security Objective:** Protect data in transit over untrusted Wi-Fi and verify live endpoint identity
  and posture prior to granting internal resource reachability.
- **Risk:** Permitting unauthenticated local-network access or unmanaged remote direct logins exposes
  workstation traffic to local Wi-Fi eavesdropping, ARP spoofing, and unmanaged credential replay.
- **Applicability:** All corporate laptops operated remotely or in hybrid work models.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit ZTNA/VPN client profiles in MDM confirming always-on auto-connect off-network, machine/
     user certificate authentication (`SAML + device cert`), and captive-portal safe fallback only
     until tunnel establishment.
  2. Test off-network laptop connectivity confirming internal resources and corporate SSO enforce
     ZTNA/VPN posture and DNS traffic routes via Protective DNS (`EDM-DNS-005`).
- **Expected Result:** Off-network laptops establish authenticated ZTNA/VPN tunnels automatically
  and cannot reach internal systems without verified device posture.
- **Evidence:** MDM ZTNA/VPN client configs, Conditional Access policy exports, and off-net probe logs.
- **Remediation:** Deploy managed always-on ZTNA/VPN agents bound to MDM device certificates and
  enforce Conditional Access controls requiring verified compliant posture (`END-COMPLIANCE-002`).
- **References:** NIST SP 800-207, *Zero Trust Architecture* —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-124 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/124/r2/final>

### END-LAPTOP-002 Untrusted Public Network Hygiene & Auto-Connect/Sharing Suppression

- **Requirement:** Laptop MDM baselines must disable automatic connection to unencrypted open Wi-Fi
  networks and peer-to-peer Wi-Fi hotspots, prohibit auto-reconnection to unapproved historic SSIDs
  (`Evil Twin` prevention), suppress local file sharing (`SMB`, `AirDrop` set to Contacts Only/Off,
  `mDNS`/UPnP) on Public profiles, and enable hardware MAC address randomization when scanning off
  corporate SSIDs.
- **Security Objective:** Defeat rogue `Evil Twin` Wi-Fi access points, Karma/MANA probing attacks,
  and passive physical tracking across travel venues.
- **Risk:** Automatic SSID probing lets nearby attackers spin up a rogue hotspot matching a home or
  hotel SSID, intercepting connections and coercing NTLM/SMB hashes if sharing remains active.
- **Applicability:** All Wi-Fi-enabled corporate laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM Wi-Fi and sharing policies confirming open/WEP/WPA2-PSK arbitrary auto-join is disabled,
     corporate SSIDs mandate WPA2/WPA3-Enterprise (`NET-WIRELESS-001`) with server-cert validation,
     and `AirDrop`/SMB/network discovery are suppressed on Public networks.
  2. Confirm OS MAC randomization (`RandomHardwareAddresses` / macOS Private Wi-Fi Address) is enabled
     for off-corporate scanning/non-enterprise networks.
- **Expected Result:** Laptops prohibit auto-join to untrusted open SSIDs, validate corporate RADIUS
  certificates, disable public sharing services, and randomize MACs off-network.
- **Evidence:** MDM Wi-Fi configuration profiles, sharing restriction configs, and device state checks.
- **Remediation:** Push restrictive MDM Wi-Fi profiles pinning trusted RADIUS CAs for corporate SSIDs,
  disabling open auto-join and public sharing, and enabling MAC randomization.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  Microsoft Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>;
  Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web>

### END-LAPTOP-003 Sleep-to-Hibernate Power Transitions & DMA Cold-Boot Mitigation

- **Requirement:** Laptops carrying full-disk encryption should enforce immediate screen locking upon
  lid close or sleep entry (`<= 0` seconds lock grace delay), pair encryption with Kernel DMA
  Protection (`END-DESKTOP-006`), and configure unattended sleep-to-hibernate transitions (`e.g., S0/S3
  to Hibernate` after `<= 30–60` minutes on battery/standby, or full power-down policies for high-
  risk travel) so FDE keys do not remain indefinitely resident in powered RAM while stowed in bags.
- **Security Objective:** Limit residual in-RAM BitLocker/FileVault key exposure window during theft
  while a laptop rests in sleep/standby mode.
- **Risk:** A laptop stolen while sleeping (`S3` or Modern Standby) retains active encryption keys in
  DRAM, bypassing pre-boot PIN protection (`END-ENCRYPT-002`) unless forced to hibernate or locked
  against DMA/cold-boot tampering.
- **Applicability:** Corporate laptops; mandatory on high-risk executive, M&A, and field-travel
  fleets (`Recommended` baseline across general fleets).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect MDM power/sleep policies confirming immediate lock on lid-close/sleep (`0` grace
     seconds) and configured `HibernateAfter` / `standbydelay` / `destroyfvkeyonstandby` settings
     matched to hardware capability.
  2. Confirm Kernel DMA Protection (`END-DESKTOP-006`) is active on all Thunderbolt/USB4 laptops so
     slept devices ignore unauthenticated PCIe enumeration.
- **Expected Result:** Lid-close locks immediately, DMA attacks are blocked at hardware/OS level,
  and idle standby transitions cleanly to hibernation within policy limits.
- **Evidence:** MDM power/hibernation profiles and sample `powercfg -a` / `pmset -g` verification logs.
- **Remediation:** Deploy MDM power profiles eliminating lock delays after sleep, configuring timed
  hibernation (or `destroyfvkeyonstandby` on supported Intel Macs / Hibernate on Windows), and
  enabling Kernel DMA Protection.
- **References:** NIST SP 800-111, *Guide to Storage Encryption Technologies for End User Devices* —
  <https://csrc.nist.gov/pubs/sp/800/111/final>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### END-LAPTOP-004 Remote Lock, Remote Wipe & Lost/Stolen Laptop Containment

- **Requirement:** Every corporate laptop must maintain active MDM/EDR command-and-control check-in
  supporting remote device lock, instantaneous SSO/IdP session revocation, and remote wipe/BitLocker-
  key-protector revocation (`IR-CONTAINMENT`), backed by a documented lost/stolen reporting SLA and
  tested wipe workflows targeting execution immediately upon user report.
- **Security Objective:** Render a lost or stolen corporate laptop unusable and revoke its cached
  cloud/VPN credentials before adversaries can attempt offline extraction.
- **Risk:** Delays between laptop theft at an airport and remote revocation allow thieves or active
  threat actors to leverage offline network access or intercept pre-revocation cloud sessions.
- **Applicability:** 100% of portable corporate laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review MDM/IdP lost-device incident runbooks verifying clear employee 24/7 reporting channels
     and immediate trigger steps: revoke Entra/Okta refresh tokens + `END-COMPLIANCE-006` cert
     revocation + MDM `Lock`/`Wipe` + EDR network containment (`END-EDR-005`).
  2. Audit recent lost-device incident tickets or quarterly QA test-laptop drills verifying remote
     lock and token revocation executed within target SLA (`e.g., < 1 hour`).
- **Expected Result:** Documented lost-laptop runbooks execute token revocation, cert revocation,
  and MDM remote lock/wipe cleanly and within SLA on drills and real losses.
- **Evidence:** Lost-device IR SOP, QA remote-wipe drill records, and recent ticket timestamps.
- **Remediation:** Enable MDM remote-lock/wipe commands across all laptop fleets, integrate IdP
  refresh-token revocation into one-click SOC lost-device playbooks, and drill execution quarterly.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>; NIST
  SP 800-61 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### END-LAPTOP-005 Pre-Boot Physical Firmware, RecoveryOS Lock & Signed Update Integrity

- **Requirement:** Laptops must protect UEFI firmware and pre-boot recovery menus (`Windows RE`,
  `macOS RecoveryOS`, `GRUB` bootloader) against unauthenticated physical modification using
  administrative firmware passwords or MDM-enforced Apple Silicon `Recovery Lock`, allow only
  cryptographically signed firmware updates (`NIST SP 800-193`), and disable external boot paths.
- **Security Objective:** Prevent thieves or physical "evil-maid" attackers from entering recovery
  shells, resetting local admin accounts, or altering boot chains while unattended.
- **Risk:** Leaving macOS RecoveryOS or GRUB edit menus unlocked without password authentication
  enables physical attackers to mount recovery shells, tamper with configurations, or downgrade boot
  security.
- **Applicability:** All corporate laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM telemetry verifying firmware setup passwords on Windows/Linux laptops and `Recovery
     Lock` / Firmware Password enabled on managed MacBooks (`Apple Platform Security`).
  2. Verify GRUB/Linux bootloaders enforce password protection against `init=/bin/sh` single-user
     kernel parameter editing alongside UEFI Secure Boot (`END-DESKTOP-001`).
- **Expected Result:** Pre-boot firmware settings, macOS RecoveryOS, and Linux bootloader edit paths
  are cryptographically or password-locked across the laptop fleet.
- **Evidence:** MDM firmware/Recovery Lock inventory and sample Linux GRUB password configuration check.
- **Remediation:** Deploy MDM Recovery Lock on Apple Silicon Macs, lock UEFI firmware setups via
  vendor enterprise packs, set GRUB superuser hashes, and restrict external boot devices.
- **References:** NIST SP 800-193 — <https://csrc.nist.gov/pubs/sp/800/193/final>; Apple Platform
  Security Guide — <https://support.apple.com/guide/security/welcome/web>

### END-LAPTOP-006 Secure Travel Configuration & Browser Profile/Local Sync Isolation

- **Requirement:** Corporate laptops must restrict sign-in to unmanaged personal browser profiles and
  unsanctioned consumer cloud storage sync clients (`DPB-DLP-003`), prohibit local caching of
  sensitive bulk repositories where unnecessary, and provide dedicated sanitized travel loaner
  devices (and privacy display filters) for travel to high-risk jurisdictions, re-imaging or auditing
  loaner endpoints upon return.
- **Security Objective:** Prevent sensitive corporate data, browser passwords, and intellectual
  property from leaking into personal accounts or border-inspection seizures.
- **Risk:** Employees signing Chrome/Edge into personal accounts sync corporate bookmarks, tokens,
  and autofill secrets home, while carrying primary production laptops through invasive inspections
  exposes full-company mail caches and SSH keys.
- **Applicability:** All corporate laptops; clean travel loaners bind per corporate travel-risk policy.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect MDM browser and DLP policies (`DPB-DLP-003`, `END-HARDEN-005`) verifying personal
     browser profile sign-in (`BrowserSignin` / `RestrictSigninToPattern`) and consumer cloud sync
     (`Dropbox`, personal `OneDrive`/`iCloud Drive`) are blocked or restricted.
  2. Review travel-security SOPs and loaner pool logs confirming high-risk travel uses wiped minimal-
     access loaner laptops re-imaged upon return.
- **Expected Result:** Personal browser/cloud sync paths are blocked by policy, and high-risk travel
  uses dedicated sanitized loaners wiped upon return.
- **Evidence:** MDM browser/sync restriction policies, travel security SOP, and loaner wipe records.
- **Remediation:** Configure MDM browser tenant-restriction patterns blocking personal sync accounts,
  block unsanctioned cloud sync agents, and provision a dedicated re-imageable travel loaner pool.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>; NIST
  SP 800-53 Rev. 5, AC-19, MP-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-LAPTOP-001 | Zero-Trust Remote Access & Always-On Authenticated Tunneling | Required | `NOT-TESTED` | | | | |
| END-LAPTOP-002 | Untrusted Public Network Hygiene & Auto-Connect/Sharing Suppression | Required | `NOT-TESTED` | | | | |
| END-LAPTOP-003 | Sleep-to-Hibernate Power Transitions & DMA Cold-Boot Mitigation | Recommended | `NOT-TESTED` | | | | |
| END-LAPTOP-004 | Remote Lock, Remote Wipe & Lost/Stolen Laptop Containment | Required | `NOT-TESTED` | | | | |
| END-LAPTOP-005 | Pre-Boot Physical Firmware, RecoveryOS Lock & Signed Update Integrity | Required | `NOT-TESTED` | | | | |
| END-LAPTOP-006 | Secure Travel Configuration & Browser Profile/Local Sync Isolation | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the laptop fleets, ZTNA/VPN
clients, wipe runbooks, and travel loaner controls actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-207, *Zero Trust Architecture* (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-124 Rev. 2, *Guidelines for Managing the Security of Mobile Devices in the Enterprise*
  (2023) — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-193, *Platform Firmware Resiliency Guidelines* (2018) —
  <https://csrc.nist.gov/pubs/sp/800/193/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-111, *Guide to Storage Encryption Technologies for End User Devices* (2007) —
  <https://csrc.nist.gov/pubs/sp/800/111/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3 (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
