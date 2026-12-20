# Workstation Hardening Checklist

## Metadata

- **Checklist ID:** END-HARDEN
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Windows, macOS, and Linux corporate workstations managed via MDM,
  Group Policy, or configuration management
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Out-of-the-box workstation operating systems prioritize convenience over defense-in-depth, enabling
legacy name-resolution protocols (`LLMNR`/`NetBIOS`), permissive script interpreters (`PowerShell v2`,
`WSH`), unvetted browser extensions, and weak macro defaults. Adversaries landing on an endpoint via
phishing routinely weaponize built-in scripting engines and legacy protocols within seconds to harvest
credentials and move laterally.

This checklist establishes cross-platform configuration hardening controls covering centralized
vendor/CIS-aligned OS security baselines, legacy protocol elimination, script/macro/LOLBin restriction,
hardware/OS exploit mitigations, enterprise browser lockdown, and continuous drift remediation aligned
with NIST SP 800-53 Rev. 5 (`CM-6`, `CM-7`) and CIS Benchmarks (alignment only).

## 2. Scope

**In scope**

- MDM/policy-enforced OS security configuration baselines (`END-HARDEN-001`)
- Elimination of legacy protocols (`SMBv1`, `LLMNR`, `NetBIOS`) and unnecessary services (`END-HARDEN-002`)
- Script interpreter, internet macro (`MotW`), and LOLBin restriction (`END-HARDEN-003`)
- OS memory and code-integrity exploit mitigations (`HVCI`, `SIP`, `Gatekeeper`, `ASLR`) (`END-HARDEN-004`)
- Enterprise browser security policy and extension allowlisting (`END-HARDEN-005`)
- Automated baseline drift detection and remediation (`END-HARDEN-006`)

**Out of scope**

- Full-disk encryption and pre-boot PIN — see [Disk Encryption](disk-encryption.md) (`END-ENCRYPT`)
- Host firewall packet rules — see [Endpoint Firewall](endpoint-firewall.md) (`END-FIREWALL`)
- Full binary allowlisting policies — see [Application Control](application-control.md)
  (`END-APPCONTROL`)
- Server OS hardening — see [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Applies universally to corporate Windows, macOS, and Linux workstations. Platform-specific controls
(`HVCI`/`WSH`/`LLMNR` on Windows; `SIP`/`Gatekeeper` on macOS; `sysctl`/`MAC` on Linux) bind per
deployed endpoint operating system.

## 4. Prerequisites

- **Access required:** Read-only access to MDM/GPO/UEM configuration baseline profiles (Microsoft
  Intune Security Baselines, Jamf/Kandji blueprints, Ansible/Salt/Fleet policies), browser cloud
  management portals, and sample host compliance reports.
- **Permissions:** Security auditor read permissions on endpoint management platforms and browser
  admin consoles.
- **Preparation:** Identify exact OS versions in production and the approved baseline references
  (Microsoft Security Baselines / CIS Benchmarks alignment — note CIS Benchmarks are member-gated and
  referenced as alignment only without reproducing benchmark text).
- **Authorisation:** Passive configuration review requires system owner authorization; policy rollouts
  must test through pilot rings before broad enforcement.

### Verification safety

- Auditing MDM baseline assignments, browser policies, and read-only OS exploit mitigation queries
  is passive and safe in production.
- Disabling legacy services or browser extensions broadly without pilot testing can disrupt legacy
  line-of-business plugins; validate telemetry in audit/pilot rings first.

## 5. Security Checklist

### END-HARDEN-001 MDM/Policy-Enforced OS Security Configuration Baselines

- **Requirement:** Every managed Windows, macOS, and Linux workstation must apply a centrally managed,
  version-pinned OS hardening baseline aligned with Microsoft Security Baselines, Apple Platform
  Security / macOS Security Compliance Project guidance, or CIS Benchmarks (`alignment reference only`)
  covering account policies, SMB signing, UAC/Gatekeeper/sudo defaults, and service minimization.
- **Security Objective:** Eliminate insecure factory OS defaults consistently across heterogeneous
  workstation fleets.
- **Risk:** Ad-hoc manual setup or unmanaged builds leave critical OS hardening settings absent or
  inconsistent across departments.
- **Applicability:** All corporate workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit Intune Security Baselines / GPOs / Jamf Compliance Profiles / Linux Ansible-Fleet policies
     confirming documented baseline assignment across 100% of enrolled workstation groups.
  2. Sample host policy state (`gpresult` / Intune MDM diagnostics / `osquery`) verifying baseline
     settings enforce SMB signing, hardened UAC/Gatekeeper, and secure audit defaults.
- **Expected Result:** Documented OS hardening baselines are assigned across all workstation OS
  families with verified compliance tracking.
- **Evidence:** Assigned MDM/GPO baseline policies and fleet compliance status summary.
- **Remediation:** Assign vendor-recommended OS security baselines via MDM pilot rings, document any
  narrow business-required exceptions (`GRC` / security sign-off), and enforce fleet-wide.
- **References:** Microsoft Windows Security Documentation (Security Baselines) —
  <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; CIS Benchmarks (alignment only) —
  <https://www.cisecurity.org/cis-benchmarks>; NIST SP 800-53 Rev. 5, CM-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-HARDEN-002 Elimination of Legacy Protocols, Print Spoolers & Unnecessary Local Services

- **Requirement:** Workstation baselines must disable obsolete protocols and local attack surfaces:
  disable `SMBv1`, `LLMNR` (Link-Local Multicast Name Resolution), `NetBIOS over TCP/IP`, and
  `mDNS` responder advertisement on untrusted networks; disable inbound `Print Spooler` client-to-
  server remote printing (`and Spooler service entirely on non-printing endpoints`), `WinRM`, `RDP`,
  and local `SSH` daemons on standard user endpoints unless explicitly required and firewall-scoped.
- **Security Objective:** Shut down broadcast name-poisoning (`Responder`), legacy SMB exploits, and
  unnecessary listening daemon surfaces on user workstations.
- **Risk:** Active `LLMNR`/`NBT-NS` broadcasting allows an attacker on corporate or guest Wi-Fi to
  poison local lookups and capture Net-NTLMv2 hashes within minutes.
- **Applicability:** All corporate workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query MDM/GPO configurations and host state verifying `SMBv1` uninstalled/disabled, `Enable
     Multicast = 0` (`LLMNR` disabled), `NetBIOS` disabled, and SMB packet signing required.
  2. Scan or query local listening sockets (`Get-NetTCPConnection`, `lsof -i`) confirming standard
     workstations expose zero unintended `RDP` (`3389`), `WinRM` (`5985/5986`), `SSH` (`22`), or
     unrestricted remote print listeners.
- **Expected Result:** `SMBv1`, `LLMNR`, `NetBIOS`, and unnecessary listening services are disabled
  across standard workstations.
- **Evidence:** Registry/MDM policy excerpts (`LLMNR`, `SMB1`) and baseline socket inventory output.
- **Remediation:** Push GPO/MDM disablement for `LLMNR`, `NetBIOS`, `SMBv1`, and inbound `Print
  Spooler`/remote management services; use cloud universal printing where local printing is needed.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-53 Rev. 5, CM-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-HARDEN-003 Script Interpreter, Macro & Living-off-the-Land (LOLBin) Hardening

- **Requirement:** Workstations must remove legacy `PowerShell 2.0`, enforce `Constrained Language
  Mode` (or signed script policy via `END-APPCONTROL`) on non-developer endpoints alongside Script
  Block Logging, block Windows Script Host (`wscript.exe`/`cscript.exe`) and `mshta.exe` execution
  from user space, block Office VBA/XLM4 macros originating from internet/untrusted zones
  (`Mark-of-the-Web` blocking), and restrict unnecessary archive/image auto-mount handlers (`ISO`/
  `VHD`).
- **Security Objective:** Disrupt initial-access phishing payloads relying on malicious Office macros,
  JS/VBS droppers, HTA scripts, and unsigned PowerShell obfuscation.
- **Risk:** Permissive WSH/PowerShell and Office macro settings let a single downloaded document or
  HTML smuggling payload execute arbitrary download-and-exec chains straight into memory.
- **Applicability:** Windows corporate workstations (plus equivalent Office/script policies on macOS
  and Linux desktops).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM Office/Attack Surface Reduction/AppLocker policies verifying `Block macros from running
     in Office files from the Internet` is enabled and `PowerShell v2` feature is removed.
  2. Verify `wscript`/`cscript`/`mshta` execution restrictions (or ASR rules blocking child script
     execution from email/Office/browsers) and `Mark-of-the-Web` enforcement are active.
- **Expected Result:** `PowerShell 2.0` is absent, untrusted internet Office macros are blocked, and
  `WSH`/`MSHTA`/script droppers are prevented on standard workstations.
- **Evidence:** MDM Office/script restriction configs and `Get-WindowsOptionalFeature` verification log.
- **Remediation:** Uninstall `PowerShellv2Root`, enforce Office MotW macro blocking via MDM, block
  `WSH`/`MSHTA` for standard users, and migrate legitimate automation scripts to signed repositories.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-83 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/83/r1/final>

### END-HARDEN-004 Memory & Exploit Mitigations (ASLR, DEP, HVCI/SIP & Gatekeeper)

- **Requirement:** Workstations MUST enforce OS-native kernel and userland exploit mitigations:
  Data Execution Prevention (`DEP`), mandatory Address Space Layout Randomization (`ASLR`), Control
  Flow Guard (`CFG`), and Hypervisor-Protected Code Integrity (`HVCI` / Memory Integrity) on Windows;
  System Integrity Protection (`SIP`), Signed System Volume (`SSV`), and strict `Gatekeeper`
  notarization enforcement on macOS; and kernel ASLR/MAC (`AppArmor`/`SELinux`) on Linux desktops.
- **Security Objective:** Raise exploitation cost significantly against browser zero-days, document
  memory corruption, and unsigned kernel rootkits.
- **Risk:** Disabling `HVCI` or `SIP`/`Gatekeeper` to accommodate legacy software exposes kernel memory
  and unsigned system extensions directly to privilege escalation exploits.
- **Applicability:** All corporate workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query Windows fleet status verifying `HVCI` (`HypervisorEnforcedCodeIntegrity = 1`), `DEP`,
     mandatory `ASLR`, and Exploit Protection XML rules applied to browsers/Office/PDF viewers.
  2. Query macOS endpoints verifying `csrutil status` (`enabled`), `spctl --status` (`assessments
     enabled`), and Gatekeeper bypass disabled via MDM; verify Linux `kernel.randomize_va_space = 2`
     and AppArmor/SELinux enforcing mode.
- **Expected Result:** Memory and kernel code-integrity protections (`HVCI`, `ASLR`, `DEP`, `SIP`,
  `Gatekeeper`, Linux `MAC`) are enabled and enforced fleet-wide.
- **Evidence:** Fleet exploit-protection telemetry reports across Windows, macOS, and Linux fleets.
- **Remediation:** Enable `HVCI` and Exploit Protection defaults via Intune/GPO (retiring incompatible
  unsigned drivers), lock `Gatekeeper`/`SIP` on macOS, and enforce `AppArmor`/`SELinux` on Linux.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; Kernel.org and Linux Distribution Security
  Documentation — <https://www.kernel.org/doc/html/latest/>

### END-HARDEN-005 Enterprise Browser Hardening, Extension Allowlisting & Isolation

- **Requirement:** Managed web browsers (`Edge`, `Chrome`, `Safari`, `Firefox`) must be enrolled in
  enterprise browser policy management enforcing automatic updates (`<= 48h` forced restart grace),
  phishing/malware Safe Browsing, Site Isolation, memory/sandbox protections, explicit **extension
  allowlisting** (`deny all extensions except explicitly vetted IDs` — blocking arbitrary Web Store
  installs), disabled built-in browser password saving where enterprise password managers or SSO
  govern credentials, and strict TLS 1.2/1.3 defaults.
- **Security Objective:** Close the primary user-facing attack vector—malicious browser extensions
  and unpatched zero-days—while preventing plaintext browser credential hoarding.
- **Risk:** Compromised or malicious browser extensions obtain full DOM, session-cookie, and
  keystroke access across every authenticated SaaS portal, bypassing MFA cleanly.
- **Applicability:** All enterprise desktops and laptops running managed browsers.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM/Chrome Enterprise/Edge/Safari policies confirming `ExtensionInstallBlocklist = *`
     paired with explicit `ExtensionInstallAllowlist` entries, `SafeBrowsingEnabled`, forced relaunch
     update notifications, and `PasswordManagerEnabled = false` where corporate vault/SSO is standard.
  2. Sample live endpoints (`chrome://policy` / `edge://policy`) verifying cloud policies apply cleanly
     without local override.
- **Expected Result:** Browsers enforce automatic patching, Safe Browsing, extension allowlisting,
  and corporate credential-storage policies across all managed devices.
- **Evidence:** Browser management policy exports and sample `edge://policy` / `chrome://policy` dumps.
- **Remediation:** Enroll corporate browsers into cloud policy management, enforce wildcard extension
  blocking paired with a security-reviewed allowlist, and set strict auto-relaunch update windows.
- **References:** NIST SP 800-53 Rev. 5, CM-6, CM-7, SI-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### END-HARDEN-006 Automated Baseline Drift Detection & Remediation

- **Requirement:** Endpoint management platforms must evaluate configuration baseline compliance
  continuously (daily check-in), detect unauthorized local overrides (such as disabled UAC, altered
  firewall profiles, or modified `Gatekeeper`/MAC settings), trigger automated remediation back to
  baseline state, and feed persistent non-compliance directly into device compliance gating
  (`END-COMPLIANCE-002`).
- **Security Objective:** Prevent "configure-and-forget" baseline erosion over an endpoint's multi-year
  lifecycle.
- **Risk:** Temporary troubleshooting exemptions or local admin overrides permanently weaken endpoint
  controls if configuration drift goes unmeasured and uncorrected.
- **Applicability:** All managed corporate workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review MDM/configuration-management drift detection settings verifying automated periodic policy
     refresh (`GPO` refresh / Intune sync / Jamf compliance checks / Ansible/Fleet remediation).
  2. Audit recent baseline drift reports confirming detected policy deviations either auto-remediated
     or triggered compliance-state quarantine (`END-COMPLIANCE-003`).
- **Expected Result:** Automated drift checks run continuously across the fleet, auto-remediating
  or flagging non-compliant overrides within SLA.
- **Evidence:** MDM configuration-drift compliance dashboards and sample auto-remediation logs.
- **Remediation:** Enable recurring MDM proactive remediations / Jamf compliance scripts / config-
  management convergence runs and wire unresolved drift alerts into conditional access status.
- **References:** NIST SP 800-53 Rev. 5, CM-2, CM-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-HARDEN-001 | MDM/Policy-Enforced OS Security Configuration Baselines | Required | `NOT-TESTED` | | | | |
| END-HARDEN-002 | Elimination of Legacy Protocols, Print Spoolers & Unnecessary Local Services | Required | `NOT-TESTED` | | | | |
| END-HARDEN-003 | Script Interpreter, Macro & Living-off-the-Land (LOLBin) Hardening | Required | `NOT-TESTED` | | | | |
| END-HARDEN-004 | Memory & Exploit Mitigations (ASLR, DEP, HVCI/SIP & Gatekeeper) | Required | `NOT-TESTED` | | | | |
| END-HARDEN-005 | Enterprise Browser Hardening, Extension Allowlisting & Isolation | Required | `NOT-TESTED` | | | | |
| END-HARDEN-006 | Automated Baseline Drift Detection & Remediation | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the OS hardening baselines, browser
policies, exploit mitigations, and drift monitors actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-83 Rev. 1, *Guide to Malware Incident Prevention and Handling for Desktops and
  Laptops* (2013) — <https://csrc.nist.gov/pubs/sp/800/83/r1/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — VARIOUS-VENDOR
- CIS Critical Security Controls v8.1 (identifier alignment only) —
  <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED
- CIS Benchmarks (product/version alignment only) —
  <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
