# Endpoint Disk Encryption Checklist

## Metadata

- **Checklist ID:** END-ENCRYPT
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Corporate desktops, laptops, engineering workstations, and local OS/
  secondary storage volumes (`Windows BitLocker`, `macOS FileVault 2`, `Linux LUKS2`)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

End-user devices hold cached mail, authentication tokens, source trees, and sensitive documents that
fall directly into adversary hands whenever a laptop is stolen or hardware is retired. Simply
assigning an encryption policy in MDM without confirming live disk encryption status, enforcing
pre-boot authentication where TPM bus-sniffing applies, securing swap/hibernation files, or
protecting escrowed recovery keys undermines actual confidentiality protection.

This checklist defines verifiable requirements grounded in `NIST SP 800-111` (*Guide to Storage
Encryption Technologies for End User Devices*) verifying actual boot/volume encryption state,
pre-boot authentication defenses, recovery-key escrow and post-use rotation, software vs. hardware SED
verification, swap/hibernation coverage, and zero-touch provisioning checks.

## 2. Scope

**In scope**

- Hardware-backed full-disk encryption (FDE) verified on OS and fixed data volumes (`END-ENCRYPT-001`)
- Pre-boot authentication (`TPM+PIN` / `FileVault` / `LUKS2`) against cold-boot and bus attacks
  (`END-ENCRYPT-002`)
- Central recovery-key escrow separation and single-use key rotation (`END-ENCRYPT-003`)
- OS-managed software encryption preference over flawed hardware SED defaults (`END-ENCRYPT-004`)
- Swap, pagefile, hibernation, and crash-dump encryption integrity (`END-ENCRYPT-005`)
- Provisioning-time encryption and escrow verification before access (`END-ENCRYPT-006`)

**Out of scope**

- Portable USB/removable drive encryption (`BitLocker-To-Go`, hardware FIPS USB) — see
  [USB and Removable Media Security](usb-and-removable-media.md) (`END-USB-003`)
- Cryptographic media sanitization upon device end-of-life — see
  [Secure Data Disposal](../11-data-privacy-security/secure-data-disposal.md) (`DPB-DISPOSAL-002`)
- Database and server volume encryption — see [06 · Database Security](../06-database-security/index.md)

## 3. Applicability

Applies universally to every corporate desktop and laptop storing organizational data locally,
covering `BitLocker` (Windows), `FileVault 2` / Apple Silicon Data Protection (macOS), and `LUKS2`
(Linux). `END-ENCRYPT-002` notes architecture-specific pre-boot distinctions across Windows `TPM+PIN`,
macOS `FileVault` user-unlock, and Linux `LUKS2`.

## 4. Prerequisites

- **Access required:** Read-only access to MDM encryption compliance reports (`Intune`, `Jamf`, `AD`,
  `Linux MDM`), recovery key escrow vaults (audit logs and ACLs—no bulk key export required), and
  sample endpoint disk diagnostics (`manage-bde -status`, `fdesetup status`, `cryptsetup luksDump`).
- **Permissions:** Security auditor read permissions on MDM compliance dashboards and vault RBAC
  policies; recovery keys themselves must remain isolated from general audit views.
- **Preparation:** Inventory all OS platforms, fixed multi-disk laptops/desktops, and FDE key escrow
  systems in use.
- **Authorisation:** Passive MDM/telemetry queries and read-only `manage-bde`/`fdesetup` status
  checks require system owner authorization; never inspect or extract actual recovery passwords.

### Verification safety

- Checking `manage-bde -status`, `fdesetup status`, `lsblk`/`cryptsetup status`, and MDM encryption
  compliance states is passive and non-disruptive.
- Do not test recovery key rotation or key decryption on live user workstations outside approved IT
  support workflows or staging test laptops.

## 5. Security Checklist

### END-ENCRYPT-001 Hardware-Backed Full-Disk Encryption on All System & Data Volumes

- **Requirement:** All operating system volumes (`C:`, macOS system/Data volume, Linux `/`, `/home`,
  `/var`) AND fixed secondary internal drives must enforce full-disk encryption (`XTS-AES-256` or
  `XTS-AES-128` minimum with NIST SP 800-111 compliance) via `BitLocker` (Windows), `FileVault 2`
  (macOS), or `LUKS2` (Linux), verified by **live volume protection state (`100% Encrypted` and
  `Protection On`)** rather than relying solely on MDM policy assignment status.
- **Security Objective:** Guarantee that every block of organizational data resting on internal device
  storage is unreadable without authorized cryptographic keys.
- **Risk:** Devices marked "policy assigned" in MDM frequently pause in `Suspended`, `Used Space Only`
  (leaving deleted unencrypted sectors exposed), or leave secondary NVMe drives unencrypted.
- **Applicability:** 100% of corporate laptops and desktop workstations across all OS families.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM compliance reports confirming live device-reported `PercentageEncrypted = 100%`,
     `ProtectionStatus = On` (`manage-bde -status` for ALL fixed volumes, `fdesetup status`,
     `lsblk -f` and `cryptsetup status`), and `XTS-AES-256` / `AES-XTS` cipher verification.
  2. Confirm Windows policy selects `Encrypt entire drive` (rather than `Used space only`) on systems
     with pre-existing unencrypted data and enforces encryption across secondary internal fixed disks.
- **Expected Result:** Live device telemetry verifies 100% full-volume encryption (`Protection On`)
  across all OS and secondary internal fixed drives using `XTS-AES-256` (or approved `128+`-bit FDE).
- **Evidence:** Live MDM encryption telemetry summary (`excl. policy-only status`) and sample
  `manage-bde`/`fdesetup`/`cryptsetup` host outputs.
- **Remediation:** Remediate paused/unencrypted volumes automatically via MDM scripts, enforce full
  drive encryption across secondary fixed volumes, and block non-encrypted devices via Conditional
  Access (`END-COMPLIANCE-002`).
- **References:** NIST SP 800-111, *Guide to Storage Encryption Technologies for End User Devices* —
  <https://csrc.nist.gov/pubs/sp/800/111/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### END-ENCRYPT-002 Pre-Boot Authentication (TPM+PIN / Secure Boot / User Unlock) Against Cold-Boot & Evil-Maid Attacks

- **Requirement:** Portable laptops carrying sensitive/regulated data or operating in higher-risk
  environments must enforce pre-boot authentication (`BitLocker TPM + Startup PIN`, `LUKS2 passphrase`
  or `TPM2+PIN`, and `FileVault` OS login unlock where Apple Silicon hardware encryption binds volume
  keys to user credentials before boot completion) rather than unattended TPM-only automatic boot,
  preventing discrete-TPM SPI/LPC bus sniffing and offline boot-drive extraction.
- **Security Objective:** Ensure physical possession of a powered-off laptop cannot silently unseal
  volume keys without user authentication knowledge (`something you know + hardware root`).
- **Risk:** TPM-only BitLocker without a pre-boot PIN unseals the Volume Master Key automatically at
  power-on, leaving Windows endpoints vulnerable to low-cost discrete-TPM bus-interposer attacks
  and unattended Windows login bypasses.
- **Applicability:** Portable laptops (mandatory for regulated/high-risk/executive fleets; evaluated
  by risk tier on stationary office desktops using `END-DESKTOP-001`/`006`).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit BitLocker MDM key-protector policies (`Require startup PIN with TPM` / minimum 6–8 digit
     complexity) and inspect sample `manage-bde -protectors -get C:` output verifying `TPMAndPin`
     (not standalone `TPM` only) on target laptops.
  2. Inspect macOS (`FileVault` user unlock at boot prior to user volume mount) and Linux (`LUKS2`
     pre-boot passphrase / `systemd-cryptenroll` TPM2+PIN) verification on sample reboot behavior.
- **Expected Result:** Target laptops require pre-boot user secret (`PIN`/passphrase/FileVault unlock)
  prior to releasing full OS access, verified via protector configuration and observed boot behavior.
- **Evidence:** Sample `manage-bde -protectors` output (`TPMAndPin`), MDM pre-boot policies, and
  boot-verification test notes.
- **Remediation:** Enable `Require additional authentication at startup` (`TPM + PIN`) via Intune/GPO
  or deploy network-unlock strictly for wired corporate-office desktops alongside `TPM+PIN` off-LAN.
- **References:** NIST SP 800-111 — <https://csrc.nist.gov/pubs/sp/800/111/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform
  Security Guide — <https://support.apple.com/guide/security/welcome/web>

### END-ENCRYPT-003 Secure Recovery Key Escrow, Dual Access Separation & Auto-Rotation

- **Requirement:** All BitLocker Recovery Passwords, FileVault Personal Recovery Keys (`PRK`), and
  Linux LUKS recovery keys must be backed up **exclusively** inside encrypted, audit-logged enterprise
  MDM/IdP key vaults (preventing plaintext storage on network shares, local files, or user-visible
  Microsoft/personal Apple ID clouds), restrict key-retrieval permissions to MFA-verified helpdesk/
  security roles, and automatically rotate recovery keys immediately after single retrieval/use.
- **Security Objective:** Prevent unauthorized actors from retrieving escrowed recovery keys to unlock
  stolen drives while avoiding single-use key stagnation after IT support rescues.
- **Risk:** Compromising a helpdesk account with unmonitored access to static recovery keys grants
  decryption capability over stolen drives indefinitely, whereas failing to escrow keys causes permanent
  business data loss upon TPM updates.
- **Applicability:** 100% of encrypted corporate endpoints (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM encryption recovery settings verifying recovery key escrow to corporate Entra ID /
     Jamf Pro / Linux MDM vault is mandatory prior to completion and personal Microsoft/iCloud backup
     is blocked by policy.
  2. Inspect vault RBAC (`IAM-PAM`) confirming strict least-privilege retrieval, immutable SIEM logging
     of every recovery-key read event, and automated post-retrieval key rotation enabled (`Intune`/Jamf).
- **Expected Result:** 100% of encrypted endpoints hold valid escrowed keys in enterprise vaults with
  personal cloud escrow blocked, audited RBAC reads, and automatic post-use rotation.
- **Evidence:** MDM recovery escrow & auto-rotation configs, vault RBAC permissions, and SIEM read-audit
  alert verification.
- **Remediation:** Block personal cloud key backups via MDM, enforce enterprise recovery escrow + auto-
  rotation, and restrict helpdesk key-view access to audited MFA-gated workflows.
- **References:** NIST SP 800-111 — <https://csrc.nist.gov/pubs/sp/800/111/final>; NIST SP 800-57
  Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### END-ENCRYPT-004 Hardware-Supported Encryption & Cryptographic Erase Readiness

- **Requirement:** Endpoint BitLocker and FDE policies must enforce OS-managed software encryption
  (disabling default delegation to third-party SSD hardware Self-Encrypting Drive / OPAL engines
  unless independently validated against CVE/firmware flaws, per Microsoft BitLocker and NIST SP 800-111
  guidance), while leveraging hardware AES-NI / Apple Silicon UID crypto acceleration so both live
  performance and reliable cryptographic erasure (`DPB-DISPOSAL-002`) hold.
- **Security Objective:** Protect endpoints against historical SSD hardware SED firmware bypass flaws
  where drives shipped with zero-passphrase master passwords or broken PRNGs.
- **Risk:** Relying blindly on unvetted SSD hardware encryption (`eDrive`/OPAL fallback) has repeatedly
  permitted physical drive extraction in plaintext without knowing the BitLocker password.
- **Applicability:** All Windows, macOS, and Linux endpoints supporting NVMe/SATA SSDs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit BitLocker MDM/GPO settings (`Configure use of hardware-based encryption for OS/fixed
     drives = Disabled`) verifying forced software `XTS-AES` fallback (`manage-bde -status` showing
     `Encryption Method: XTS-AES 256` without `Hardware Encryption`).
  2. Verify Apple Silicon / T2 Macs confirm native Apple Platform Security hardware crypto engine with
     per-device UID key wrapping and immediate `Erase All Content and Settings` cryptographic purge.
- **Expected Result:** Windows/Linux endpoints enforce vetted OS software FDE (`XTS-AES`) rather
  than unvetted SSD hardware SED engines, and Macs use validated Silicon UID crypto wrapping.
- **Evidence:** MDM software-encryption enforcement config and sample `manage-bde -status` cipher check.
- **Remediation:** Disable unvetted BitLocker hardware-encryption delegation in MDM/GPO and re-encrypt
  any hardware-encrypted Windows drives with OS software `XTS-AES-256`.
- **References:** NIST SP 800-111 — <https://csrc.nist.gov/pubs/sp/800/111/final>; Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform
  Security Guide — <https://support.apple.com/guide/security/welcome/web>

### END-ENCRYPT-005 Swap, Hibernation, Crash-Dump & Temporary Storage Encryption

- **Requirement:** Endpoint swap partitions, Windows pagefiles (`pagefile.sys`), hibernation files
  (`hiberfil.sys`), and crash memory dumps MUST reside solely within actively FDE-protected volumes
  or utilize dedicated ephemeral per-boot encrypted swap keys (`cryptswap` on Linux), preventing RAM
  secrets, session tokens, or decrypted file fragments from writing in plaintext to disk sectors.
- **Security Objective:** Eliminate plaintext RAM-to-disk residue leakage via swap, hibernation, or
  kernel crash dumps.
- **Risk:** Even with `/home` encrypted on Linux desktops, an unencrypted `swap` partition stores raw
  decrypted passwords, TLS keys, and document fragments cleanly recoverable offline.
- **Applicability:** All corporate desktops and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Check Linux endpoints (`swapon --show`, `lsblk -f`, `/etc/crypttab`) confirming 100% of swap
     volumes/files sit inside `dm-crypt`/LUKS containers or encrypted swap devices (`never raw unencrypted
     partitions`).
  2. Confirm on Windows/macOS endpoints that pagefile/VM swap and `hiberfil.sys` reside solely on the
     encrypted OS volume (`manage-bde`/`fdesetup`) and crash dump access is restricted to `SYSTEM`/root.
- **Expected Result:** All swap, pagefile, hibernation, and crash dump targets reside strictly inside
  encrypted storage volumes or per-boot encrypted swap devices.
- **Evidence:** Sample `swapon`/`lsblk` verification outputs and OS volume location checks.
- **Remediation:** Relocate or re-provision Linux swap inside LUKS/per-boot random `cryptswap`, remove
  unencrypted external scratch partitions, and ensure Windows pagefiles reside on encrypted `C:`.
- **References:** NIST SP 800-111 — <https://csrc.nist.gov/pubs/sp/800/111/final>; Kernel.org and
  Linux Distribution Security Documentation — <https://www.kernel.org/doc/html/latest/>

### END-ENCRYPT-006 Verification of Encryption Coverage on Newly Provisioned & Re-Imaged Endpoints

- **Requirement:** Automated zero-touch endpoint provisioning workflows (`Autopilot`, `Apple Automated
  Device Enrollment`, `Linux provisioning`) must complete full-disk encryption and verify successful
  recovery key escrow into the corporate vault **before** issuing production corporate VPN/802.1X/SSO
  credentials (`END-COMPLIANCE-002`) or releasing devices to end users.
- **Security Objective:** Eliminate the "day-zero shipping gap" where newly imaged laptops reach field
  users unencrypted while waiting for manual policy sync.
- **Risk:** Laptops shipped to remote employees prior to completed FDE and key escrow create immediate
  plaintext exposure windows if lost in transit or misconfigured locally.
- **Applicability:** All newly provisioned and re-imaged corporate workstations and laptops.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit Autopilot/ADE/MDM Enrollment Status Page (`ESP`) / provisioning scripts confirming `Disk
     Encryption` (`silent BitLocker` / `FileVault deferred/immediate` + key escrow confirmation) runs as
     a blocking prerequisite before user desktop handoff or Conditional Access compliance pass.
  2. Sample newly provisioned devices from the past 30 days verifying 100% achieved `Encrypted` state
     and recorded recovery key escrow on Day 1.
- **Expected Result:** Zero-touch provisioning enforces verified FDE and recovery key escrow prior to
  production resource access or end-user handoff.
- **Evidence:** Autopilot/ADE provisioning gate configs and 30-day new-device compliance sample.
- **Remediation:** Enforce blocking encryption/escrow checks in Autopilot ESP / macOS DEP setup
  workflows and gate initial SSO token issuance on compliance attestation (`END-COMPLIANCE-002`).
- **References:** NIST SP 800-111 — <https://csrc.nist.gov/pubs/sp/800/111/final>; NIST SP 800-124
  Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-ENCRYPT-001 | Hardware-Backed Full-Disk Encryption on All System & Data Volumes | Required | `NOT-TESTED` | | | | |
| END-ENCRYPT-002 | Pre-Boot Authentication (TPM+PIN / Secure Boot / User Unlock) Against Cold-Boot & Evil-Maid Attacks | Required | `NOT-TESTED` | | | | |
| END-ENCRYPT-003 | Secure Recovery Key Escrow, Dual Access Separation & Auto-Rotation | Required | `NOT-TESTED` | | | | |
| END-ENCRYPT-004 | Hardware-Supported Encryption & Cryptographic Erase Readiness | Recommended | `NOT-TESTED` | | | | |
| END-ENCRYPT-005 | Swap, Hibernation, Crash-Dump & Temporary Storage Encryption | Required | `NOT-TESTED` | | | | |
| END-ENCRYPT-006 | Verification of Encryption Coverage on Newly Provisioned & Re-Imaged Endpoints | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the FDE volume coverage, pre-boot
protectors, recovery key escrow vaults, and swap configurations actually in scope, and excluded items.

## 7. References

- NIST SP 800-111, *Guide to Storage Encryption Technologies for End User Devices* (2007) —
  <https://csrc.nist.gov/pubs/sp/800/111/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 1 Rev. 5, *Recommendation for Key Management* (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-124 Rev. 2, *Guidelines for Managing the Security of Mobile Devices in the Enterprise*
  (2023) — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN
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
