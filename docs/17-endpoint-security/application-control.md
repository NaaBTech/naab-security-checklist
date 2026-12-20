# Application Control Checklist

## Metadata

- **Checklist ID:** END-APPCONTROL
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Enterprise workstations, laptops, kiosks, PAWs, and managed endpoint
  OS families (`Windows App Control for Business`, `AppLocker`, `macOS Gatekeeper/Santa`, `Linux
  fapolicyd`)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Signature-based antivirus reacts after new malware campaigns appear, whereas explicit application
allowlisting prevents unapproved binaries, scripts, and malicious DLLs from executing at all. Weak
rule design—relying on wildcard directory paths writable by users (`%APPDATA%`, `/tmp`), ignoring
DLLs and scripts, or leaving risky dual-use signed binaries (`LOLBins`) permitted—creates trivial
allowlist bypasses.

This checklist specifies verifiable requirements grounded in `NIST SP 800-167` (*Guide to
Application Whitelisting*) and vendor architectures (`Windows App Control for Business`, `macOS
Gatekeeper + Santa`, `Linux fapolicyd`), explicitly distinguishing hash, path, publisher, and policy
rule mechanisms, enforcing code integrity across DLLs/scripts/drivers, blocking user-writable path
execution, hardening LOLBin blocks, managing signed policy rollouts, and isolating developer workflows.

## 2. Scope

**In scope**

- Explicit application allowlisting distinguishing publisher, hash, path, and policy mechanisms
  (`END-APPCONTROL-001`)
- Signed binary, DLL, script, and kernel driver code integrity enforcement (`END-APPCONTROL-002`)
- Denial of execution from user-writable directories (`AppData`, `Temp`, `Downloads`, `/tmp`)
  (`END-APPCONTROL-003`)
- Mitigation of trusted-binary and LOLBin allowlist bypasses (`END-APPCONTROL-004`)
- Staged audit-to-enforce rollout and cryptographically signed policy protection (`END-APPCONTROL-005`)
- Managed self-service software catalogs and isolated developer compilation sandboxes (`END-APPCONTROL-006`)

**Out of scope**

- Behavioral EDR detection and ransomware heuristic rules — see
  [Antivirus and EDR](antivirus-and-edr.md) (`END-EDR`)
- Browser extension allowlisting and macro controls — see
  [Workstation Hardening](workstation-hardening.md) (`END-HARDEN`)
- CI/CD software build signing and SLSA provenance — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)

## 3. Applicability

- Standard users, kiosks, reception/field devices, and PAWs (`END-DESKTOP-005`) enforce strict
  allowlisting (`END-APPCONTROL-001`–`005`).
- Developer/engineering endpoints implement `END-APPCONTROL-006` alongside `END-APPCONTROL-001`–`004`
  to avoid blocking legitimate compiler/build toolchains while maintaining fleet safety.

## 4. Prerequisites

- **Access required:** Read-only access to App Control/AppLocker XML/CIP policies (`Windows`), `Santa`
  / `Gatekeeper` MDM rules (`macOS`), `fapolicyd` trust rules (`Linux`), MDM Managed Installer apps,
  and Code Integrity operational telemetry logs.
- **Permissions:** Security auditor read access on MDM policy catalogs, SIEM Code Integrity logs
  (`Event 3076`/`3077`/`8004`), and developer exception workflows.
- **Preparation:** Identify the rule strategy per workstation group (`App Control for Business`,
  `AppLocker`, `Santa`, `fapolicyd`) and list approved publishers/managed installers.
- **Authorisation:** Reading policy rules and audit logs is passive; switching a policy from `Audit`
  to `Enforce` requires approved change control and pilot verification.

### Verification safety

- Reviewing App Control XML rules, signed `.cip` deployments, and `Audit` mode telemetry is passive
  and completely non-disruptive.
- Never push an untested `Enforce` application-control policy to broad production fleets without a
  staged `Audit` observation window (`END-APPCONTROL-005`), as missing rules break OS/line-of-business
  tools immediately.

## 5. Security Checklist

### END-APPCONTROL-001 Explicit Application Allowlisting Architecture Distinguishing Rule Mechanisms

- **Requirement:** Endpoints must deploy OS-enforced application allowlisting (`Windows App Control
  for Business` (formerly WDAC) / `AppLocker`, `macOS Gatekeeper + Santa`, `Linux fapolicyd`) using
  explicit rule hierarchies tailored to threat resistance per `NIST SP 800-167`: prefer **Publisher/
  Certificate + Version** and **Cryptographic Hash (`SHA-256`)** or **MDM Managed Installer** rules;
  restrict **Path** rules strictly to root/System-owned read-only locations (`%WINDIR%`, `%PROGRAMFILES%`,
  `/usr/bin`) stripped of user-writable subdirectories (and never allow wildcard user-profile paths).
- **Security Objective:** Enforce an explicit-trust execution model that resists path-tampering, file
  renaming, and rogue drop-in executables while remaining maintainable across software updates.
- **Risk:** Naive path-only allowlists or unpinned rules allow attackers to copy unauthorized
  payloads into excluded subdirectories (e.g., `C:\Windows\Tasks` or `/tmp`) or spoof filenames.
- **Applicability:** All corporate desktops, laptops, kiosks, and PAWs (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit deployed App Control XML/JSON/fapolicyd rule sets verifying publisher/certificate/hash/
     Managed-Installer priority and confirming path exceptions explicitly exclude user-writable OS
     subdirectories (`Windows\Temp`, `Windows\Tasks`, `Users\*`, `/tmp`, `/var/tmp`).
  2. Verify active enforcement state (`DeviceGuard` Code Integrity `UMCI = Enforced`, `Santa`
     Lockdown/Monitor mode, `fapolicyd` active) across endpoint compliance reports.
- **Expected Result:** Explicit allowlisting uses cryptographic publisher, hash, or trusted-installer
  rules with path rules confined solely to immutable system-owned locations (`zero user-writable allow
  paths`).
- **Evidence:** Application control rule exports (`XML`/`fapolicyd.rules`), rule-audit check output,
  and fleet enforcement status.
- **Remediation:** Replace insecure broad path allowlists with publisher/certificate + Managed Installer
  rules, strip writable subpaths (`Windows\Temp`/`Tasks`) from path rules, and deploy via MDM.
- **References:** NIST SP 800-167, *Guide to Application Whitelisting* (2015) —
  <https://csrc.nist.gov/pubs/sp/800/167/final>; Microsoft Windows Security Documentation (App Control
  for Business) — <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### END-APPCONTROL-002 Signed Binary, DLL, Script & Driver Code Integrity Enforcement

- **Requirement:** Application control policies MUST cover not only primary executables (`.exe`/Mach-O/
  ELF) but also **dynamic libraries (`DLL`/`dylib`/`.so`), installers (`.msi`/`.pkg`/`.rpm`), scripts
  (`.ps1`/`.vbs`/`.js`/shell scripts), and kernel drivers** (`KMCI` + `Microsoft Recommended Driver
  Block Rules`), validating cryptographic Authenticode/notarization signatures before load.
- **Security Objective:** Close common DLL sideloading, MSI-wrapper execution, script-dropper, and
  Bring-Your-Own-Vulnerable-Driver (`BYOVD`) kernel bypasses.
- **Risk:** Blocking `.exe` launches while ignoring `.dll` or `.ps1` script enforcement lets attackers
  execute arbitrary unsigned code via DLL search-order hijacking or unsigned PowerShell payloads.
- **Applicability:** Windows (`UMCI` + `KMCI` + Driver Blocklist), macOS (`Gatekeeper` + notarization),
  and Linux (`fapolicyd` ELF + shared libraries + Kernel Module Signing).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit App Control policies confirming coverage across executables, `DLL`/`Script` enforcement
     (`Option 11 Enabled:Script Enforcement`, `AppLocker DLL/Script` rules), and active `Vulnerable
     Driver Blocklist` (`DriverBlockRules`).
  2. Test attempting to load an unapproved unsigned test DLL or unsigned `.ps1`/`.msi` on a staging
     endpoint verifying Code Integrity/App Control blocks execution with an audit event.
- **Expected Result:** Allowlisting enforces verification across executables, DLLs, scripts, installers,
  and kernel drivers (`Vulnerable Driver Blocklist` enabled).
- **Evidence:** App Control policy options/rule-collection export (`EXE`, `DLL`, `MSI`, `Script`,
  `Driver`) and staging block logs.
- **Remediation:** Enable DLL, script, installer, and kernel vulnerable-driver block rules alongside
  executable rules in App Control for Business / Santa / fapolicyd.
- **References:** NIST SP 800-167 — <https://csrc.nist.gov/pubs/sp/800/167/final>; Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### END-APPCONTROL-003 User-Writable Directory Execution Denial (AppData, Temp, Downloads, /tmp)

- **Requirement:** Standard corporate endpoints MUST unconditionally deny execution of untrusted
  user-supplied executables, installers, and scripts located inside user-writable directories
  (`%USERPROFILE%\Downloads`, `%LOCALAPPDATA%`, `%TEMP%`, `%APPDATA%`, `~/Downloads`, `/tmp`, `/var/tmp`,
  `/dev/shm`) unless validly signed by an explicitly allowlisted trusted publisher and approved rule.
- **Security Objective:** Neutralize commodity phishing downloads, browser drive-by droppers, and
  unprivileged staging binaries inside user profiles and temporary directories.
- **Risk:** User-installed SaaS updaters and malicious payloads alike rely heavily on running directly
  out of `AppData` or `Downloads`, bypassing traditional `%ProgramFiles%` administrative gates.
- **Applicability:** Standard corporate workstations, kiosks, and laptops across all OS families.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect App Control / AppLocker / `fapolicyd` / `mount` policies confirming zero blanket allow
     rules exist for `%APPDATA%`, `%LOCALAPPDATA%`, `Downloads`, or `/tmp` (`noexec` on `/tmp`,
     `/var/tmp`, `/dev/shm` on Linux).
  2. Attempt to launch a benign unapproved unsigned test binary copied into `%TEMP%` / `~/Downloads`
     on a staging host confirming immediate OS execution denial (`Event 3077`/`8004`).
- **Expected Result:** Unsigned or unapproved binaries residing in `AppData`, `Temp`, `Downloads`, or
  `/tmp` are blocked automatically across standard endpoints.
- **Evidence:** Policy exclusion/denial checks, Linux `mount` `noexec` output, and staging denial logs.
- **Remediation:** Remove any user-writable path exceptions, migrate legitimate per-user apps (such as
  Teams/browsers) into machine-wide `%ProgramFiles%` MDM deployments signed by publisher, and mount
  Linux temporary directories `noexec`.
- **References:** NIST SP 800-167 — <https://csrc.nist.gov/pubs/sp/800/167/final>; Kernel.org and
  Linux Distribution Security Documentation — <https://www.kernel.org/doc/html/latest/>

### END-APPCONTROL-004 Protection Against Trusted-Binary & LOLBin Allowlist Bypasses

- **Requirement:** Application control policies must incorporate Microsoft's `Recommended Block Rules`
  (or vendor-maintained deny lists for dual-use OS-signed LOLBins such as `msbuild.exe`,
  `installutil.exe`, `regasm.exe`, `regsvcs.exe`, `cmstp.exe`, `wmic.exe`, `certutil.exe` where not
  needed by operations) so attackers cannot abuse Microsoft/OS-signed utilities to proxy unsigned
  payload execution cleanly past publisher trust rules.
- **Security Objective:** Close well-known living-off-the-land allowlist bypasses that execute rogue
  C#/MSBuild/XSL payloads inside trusted Microsoft-signed host binaries.
- **Risk:** Even strict publisher-signed allowlists fail immediately if `MSBuild` or `InstallUtil`
  executes arbitrary user XML/C# scripts because the host binary carries a valid Microsoft signature.
- **Applicability:** Windows corporate workstations (standard users; developer builds isolated via
  `END-APPCONTROL-006`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit App Control supplemental/base block rules confirming current Microsoft `Recommended Block
     Rules` (`LOLBin` deny list) are merged and updated periodically alongside base policies.
  2. Verify on a staging non-developer endpoint that launching `msbuild.exe` or `installutil.exe` is
     denied by Code Integrity / App Control (`Event 3077`).
- **Expected Result:** High-risk signed OS LOLBins (`Recommended Block Rules`) are actively blocked on
  standard workstations and updated regularly against bypass research.
- **Evidence:** Merged block-rule XML/policy version check and staging LOLBin execution denial event.
- **Remediation:** Merge the current Microsoft Recommended Block Rules and Vulnerable Driver Block
  Rules into App Control base/supplemental policies and review updates semi-annually.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-167 —
  <https://csrc.nist.gov/pubs/sp/800/167/final>

### END-APPCONTROL-005 Staged Audit-to-Enforce Rollout & Signed Policy Lifecycle

- **Requirement:** New or updated application control rules should follow a disciplined lifecycle:
  collect fleet baseline telemetry in `Audit` mode first (`fixing false positives across pilot rings`),
  deploy **cryptographically signed** policies (`Signed Policy` enabled in App Control for Business so
  even local administrators cannot delete `.cip` policy files offline), and maintain an automated
  emergency deny-list workflow (`hash/signer block`) for rapid outbreak blocking (`END-EDR-005`).
- **Security Objective:** Ensure enforce-mode rollouts run safely without operational outages while
  preventing local administrators from stripping deployed App Control policy files.
- **Risk:** Deploying unsigned `.cip` policies allows an attacker with local admin access to delete the
  policy file and reboot cleanly out of application control; skipping Audit rings breaks business apps.
- **Applicability:** Managed endpoints enforcing `App Control for Business`, `Santa`, or `fapolicyd`.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review App Control deployment SOPs and recent change records confirming `Audit -> Pilot ->
     Enforce` progression using SIEM Code Integrity telemetry (`Event 3076` analysis) before enforce
     cutover.
  2. Verify deployed `.cip` policies omit `Enabled:Unsigned System Integrity Policy` (policy signed
     by enterprise/MDM PKI) and confirm MDM emergency hash-block distribution time (`< 1h`).
- **Expected Result:** Production application control policies follow staged audit-to-enforce
  rollouts, use cryptographic policy signing against tampering, and support rapid blocklist push.
- **Evidence:** Policy rollout SOP, `Option 6` signing verification in policy XML, and pilot audit
  logs.
- **Remediation:** Transition unsigned policies to PKI-signed `.cip` builds (with verified UEFI lock
  and tested recovery media procedures) and formalize SIEM-driven `Audit` verification before change.
- **References:** NIST SP 800-167 — <https://csrc.nist.gov/pubs/sp/800/167/final>; Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### END-APPCONTROL-006 Standard Software Catalog & Developer Exception Sandboxing

- **Requirement:** Corporate workstations should obtain authorized applications exclusively via
  security-vetted MDM self-service catalogs (`Intune Company Portal` / `Jamf Self Service` / internal
  `apt`/`dnf` repos backed by Managed Installer trust), while developers requiring compiler, build,
  and scripting flexibility should operate within scoped, isolated **Developer Sandboxes** (`signed Dev
  Drive`, `WSL2`/ephemeral containers, or dedicated engineering VMs) rather than disabling fleet-wide
  allowlisting.
- **Security Objective:** Satisfy engineering productivity without opening fleet-wide unsigned code
  execution holes for general business departments.
- **Risk:** Granting "developer exception" global allow-all policies across broad organizational OUs
  dismantles application control for high-target users; conversely, blocking local builds without clean
  sanctioned sandboxes drives shadow VM/BYOD workarounds.
- **Applicability:** All corporate users (managed catalogs) and software engineering teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect MDM self-service software catalogs and Managed Installer tagging confirming standard users
     install pre-vetted apps safely without admin credentials (`END-DESKTOP-003`).
  2. Audit developer endpoint policies confirming compilation/build workflows isolate onto scoped
     signed dev zones/VMs/containers rather than blanket `Audit-Only` exclusions across general OUs.
- **Expected Result:** Standard users consume vetted self-service software catalogs cleanly, and
  developer build workflows remain isolated without disabling allowlisting fleet-wide.
- **Evidence:** MDM catalog inventory, Managed Installer policy config, and developer sandbox policy.
- **Remediation:** Publish common enterprise utilities through signed MDM Managed Installer catalogs
  and isolate developer build exemptions strictly inside dedicated developer containers/VMs or Dev
  Drives.
- **References:** NIST SP 800-167 — <https://csrc.nist.gov/pubs/sp/800/167/final>; Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-APPCONTROL-001 | Explicit Application Allowlisting Architecture Distinguishing Rule Mechanisms | Required | `NOT-TESTED` | | | | |
| END-APPCONTROL-002 | Signed Binary, DLL, Script & Driver Code Integrity Enforcement | Required | `NOT-TESTED` | | | | |
| END-APPCONTROL-003 | User-Writable Directory Execution Denial (AppData, Temp, Downloads, /tmp) | Required | `NOT-TESTED` | | | | |
| END-APPCONTROL-004 | Protection Against Trusted-Binary & LOLBin Allowlist Bypasses | Required | `NOT-TESTED` | | | | |
| END-APPCONTROL-005 | Staged Audit-to-Enforce Rollout & Signed Policy Lifecycle | Recommended | `NOT-TESTED` | | | | |
| END-APPCONTROL-006 | Standard Software Catalog & Developer Exception Sandboxing | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the App Control/AppLocker/Santa/
fapolicyd rule sets, driver blocklists, signed `.cip` policies, and developer sandboxes in scope.

## 7. References

- NIST SP 800-167, *Guide to Application Whitelisting* (2015) —
  <https://csrc.nist.gov/pubs/sp/800/167/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation (App Control for Business) —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/> — VARIOUS-VENDOR

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
