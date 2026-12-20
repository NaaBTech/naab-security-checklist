# Android Security Checklist

## Metadata

- **Checklist ID:** MOB-ANDROID
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native, hybrid, and cross-platform Android applications and managed
  Android devices targeting supported API levels (Android 13/API 33 through Android 16/API 36)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Android's open ecosystem spans diverse OEM firmware, custom ROMs, sideloaded APKs, and multiple
active OS API levels. Security behavior changes substantially across releases: runtime permissions
began at API 23, cleartext blocking became default at API 28, scoped storage hardened at API 29–30,
explicit `android:exported` became mandatory at API 31, safer intents expanded in API 34–36, and
`FileIntegrityManager` / Private Space arrived in API 35.

This checklist specifies verifiable Android platform security controls aligned with OWASP MASVS
v2.1.0, MASTG v2.0.0, Android Developers Security documentation, and AOSP Platform Security.

## 2. Scope

**In scope**

- Verified Boot, SELinux enforcing mode, and hardware-backed Keystore/StrongBox (`MOB-ANDROID-001`)
- Target SDK currency, minimum supported API floor, and update enforcement (`MOB-ANDROID-002`)
- Manifest component hardening, explicit `exported` flags, and permissions (`MOB-ANDROID-003`)
- Runtime permission minimization, scoped storage, and Private Space awareness (`MOB-ANDROID-004`)
- Release build hygiene (`debuggable=false`), backup exclusion, and APK/AAB signing (`MOB-ANDROID-005`)
- Android security patch level (SPL) floor enforcement (`MOB-ANDROID-006`)

**Out of scope**

- Apple iOS platform controls — see [iOS Security](ios-security.md) (`MOB-IOS`)
- Detailed Intent redirection and deep-link validation — see
  [Secure Inter-Process Communication](secure-ipc.md) (`MOB-IPC`)
- Enterprise MDM fleet policies — see [Mobile Device Management](mobile-device-management.md)
  (`MOB-MDM`)

## 3. Applicability

- Controls `MOB-ANDROID-001` through `MOB-ANDROID-005` apply to all production Android applications
  and supported deployment targets.
- Control `MOB-ANDROID-006` applies to enterprise and regulated apps enforcing device OS compliance
  and SPL thresholds.

## 4. Prerequisites

- **Access required:** Read-only access to the Android source repository (`AndroidManifest.xml`,
  `build.gradle`/`.kts`, `proguard-rules.pro`), CI/CD build logs, Google Play Console (if used),
  and release APK/AAB artifacts.
- **Permissions:** Auditor read access to repository settings, release signing configs (metadata
  only, never private signing keys), and test devices or emulators.
- **Preparation:** Identify the app's `minSdk`, `targetSdk`, `compileSdk`, distribution channels
  (Google Play vs enterprise/sideload), and supported device classes.
- **Authorisation:** Dynamic inspection on live devices or production APIs requires written owner
  approval.

### Verification safety

- Static inspection of manifests, Gradle build scripts, and release artifacts is passive and safe.
- Do not modify signing keys, Play App Signing configurations, or production feature flags during
  an audit.

## 5. Security Checklist

### MOB-ANDROID-001 Verified Boot, SELinux Enforcing & Hardware-Backed Keystore/StrongBox

- **Requirement:** Applications handling regulated, financial, or corporate credentials must verify
  or require supported Android devices operating with Android Verified Boot (`AVB`), SELinux in
  `Enforcing` mode, and file-based encryption (`FBE`, mandatory on new devices launching with
  Android 10/API 29+), and must prefer hardware-backed Android Keystore or StrongBox Keymaster
  (Android 9/API 28+) for asymmetric signing and wrapping keys.
- **Security Objective:** Anchor app credential security in verified platform hardware rather than
  software-only storage exposed on modified or rooted operating systems.
- **Risk:** Compromised boot chains, permissive SELinux policies, or software-only keystores let
  attackers extract keys and bypass OS sandbox isolation.
- **Applicability:** High-value, enterprise, and credential-bearing Android apps; StrongBox
  requires compatible dedicated hardware security module (`API 28+`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Keystore generation code (`KeyGenParameterSpec`) confirming `setIsStrongBoxBacked(true)`
     with documented fallback to TEE-backed Keystore where StrongBox hardware is absent.
  2. Query MDM posture or server-side Play Integrity attestation verdicts confirming locked
     bootloader / verified boot state for enrolled devices.
- **Expected Result:** Sensitive keys use hardware-backed Keystore/StrongBox where available, and
  platform integrity requirements are enforced server-side.
- **Evidence:** Code review snippet of `KeyGenParameterSpec` and sample Play Integrity / MDM device
  posture export.
- **Remediation:** Migrate sensitive keys to Android Keystore with TEE/StrongBox backing and enforce
  server-side attestation policies for high-risk actions.
- **References:** AOSP Platform Security Documentation —
  <https://source.android.com/docs/security>; Android Developers Security and Privacy Documentation
  — <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-CRYPTO-2`,
  `MASVS-RESILIENCE-1`) — <https://mas.owasp.org/>

### MOB-ANDROID-002 Target SDK Currency, Minimum Supported API & Google Play Update Enforcement

- **Requirement:** Production Android apps must configure `targetSdk` to the current Google Play
  required API level (e.g., Android 16/API 36 for new apps and updates as enforced by Play policy),
  set `minSdk` to a security-maintained floor (avoiding legacy EOL APIs unless risk-accepted with
  compensating controls), and implement an enforceable update mechanism for critical vulnerabilities
  (`MASVS-CODE-1`, `MASVS-CODE-2`).
- **Security Objective:** Ensure apps opt into modern OS security defaults and prevent users from
  running unpatched app versions with known exploits.
- **Risk:** Outdated `targetSdk` disables modern OS hardening (e.g., safer intents, TLS tightening,
  scoped storage), while obsolete `minSdk` exposes users to unpatched kernel and WebView flaws.
- **Applicability:** All production Android applications (Play-distributed and enterprise APKs).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `build.gradle`/`.kts` and decoded `AndroidManifest.xml` (`aapt2 dump badging`) for
     `minSdkVersion` and `targetSdkVersion`.
  2. Verify Google Play In-App Updates (`AppUpdateType.IMMEDIATE`) or backend minimum-version
     API gating blocks obsolete app builds cleanly.
- **Expected Result:** `targetSdk` matches the current platform requirement, `minSdk` reflects a
  documented security floor, and forced-update gating rejects retired builds server-side.
- **Evidence:** `aapt2` badging output, Gradle config excerpt, and forced-update rejection test log.
- **Remediation:** Upgrade `targetSdk` and remediate API behavior changes annually; enforce minimum
  client version checks on backend APIs alongside in-app update prompts.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-CODE-1`,
  `MASVS-CODE-2`) — <https://mas.owasp.org/>

### MOB-ANDROID-003 Manifest Component Hardening, Exported Flags & Signature Permissions

- **Requirement:** Every `Activity`, `Service`, `BroadcastReceiver`, and `ContentProvider` in
  `AndroidManifest.xml` must explicitly declare `android:exported` (mandatory for components with
  intent filters on Android 12/API 31+), set `android:exported="false"` unless external invocation
  is strictly required, and protect required exported components with `signature` protection-level
  permissions (or verified caller checks) rather than open exposure.
- **Security Objective:** Minimize inter-app attack surface and block unauthorized local apps from
  invoking privileged internal components.
- **Risk:** Unintentionally exported components allow malicious co-installed apps to trigger
  sensitive actions, exfiltrate data, or poison internal state.
- **Applicability:** All Android applications (`API 21+`, mandatory explicit flag `API 31+`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Parse the merged release `AndroidManifest.xml` (not only source manifests) to list every
     component, its `exported` attribute, `intent-filter`, and `permission` guard.
  2. Confirm custom permissions used between sister apps use `android:protectionLevel="signature"`
     and verify third-party SDK manifests do not inject unexpectedly exported components.
- **Expected Result:** Only intentionally public components have `android:exported="true"`, each
  protected by appropriate permissions or strict runtime validation.
- **Evidence:** Merged manifest audit report and component exposure review table.
- **Remediation:** Set `android:exported="false"` on internal components, restrict cross-app IPC
  with `signature` permissions, and remove unneeded SDK manifest merges via `tools:node="remove"`.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`) —
  <https://mas.owasp.org/>

### MOB-ANDROID-004 Runtime Permission Minimization, Scoped Storage & Private Space Awareness

- **Requirement:** Android apps must request only the minimal set of permissions strictly required
  for visible features, prompt for dangerous runtime permissions (`API 23+`) contextually with clear
  rationale, adopt Scoped Storage (`API 29+`) / Photo Picker instead of broad `READ_EXTERNAL_STORAGE`
  or `MANAGE_EXTERNAL_STORAGE`, and handle Android 15/API 35+ Private Space and partial screen
  sharing gracefully without leaking sensitive media or metadata.
- **Security Objective:** Limit app blast radius, reduce unnecessary PII/sensor collection, and
  align with modern Android privacy boundaries.
- **Risk:** Broad permissions expose user contacts, location, files, or media unnecessarily and
  increase abuse impact if the app or an embedded SDK is compromised.
- **Applicability:** All Android apps targeting `API 29+` (runtime permissions `API 23+`; Private
  Space / `MediaStore` per-app version lockdown `API 35–36+`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Extract declared `<uses-permission>` entries from the merged release manifest and map each to
     a documented business feature; flag any broad storage, SMS, call-log, or background location
     permissions lacking formal justification.
  2. Exercise app behavior when permissions are denied or granted one-time, verifying graceful
     degradation without crash loops or bypassing Photo Picker.
- **Expected Result:** Only justified minimal permissions are declared, scoped storage is used,
  and denying optional permissions leaves core functionality usable.
- **Evidence:** Permission-to-feature traceability matrix and denial-path QA results.
- **Remediation:** Remove unused permissions (including transitive SDK permissions via
  `tools:node="remove"`), migrate to Scoped Storage/Photo Picker, and adopt granular `API 33+`
  media permissions.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-PRIVACY-1`,
  `MASVS-PRIVACY-3`) — <https://mas.owasp.org/>; OWASP Mobile Top 10 (2024, `M6`, `M8`) —
  <https://owasp.org/www-project-mobile-top-10/>

### MOB-ANDROID-005 Debuggable Flag, Backup Exclusion & Release APK/AAB Signing Integrity

- **Requirement:** Production Android release builds must set `android:debuggable="false"`, disable
  `android:testOnly`, disable unencrypted/unintended cloud and ADB backups (`android:allowBackup="false"`
  or explicit `dataExtractionRules` for Android 12/API 31+ excluding secrets and tokens), and sign
  releases with APK Signature Scheme v2/v3 (or Google Play App Signing) using CI-protected keys.
- **Security Objective:** Prevent trivial debugger attachment, offline backup extraction, and
  tampered release distribution.
- **Risk:** Shipping a debuggable or improperly signed build allows anyone to attach `jdb`/Frida,
  extract private app storage via backup tools, or forge update packages.
- **Applicability:** All production Android release APKs and Android App Bundles (AABs).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run `apksigner verify --verbose` and inspect the merged release manifest via `aapt2` confirming
     `debuggable` is absent/false, `testOnly` is absent/false, and `v2`/`v3` signatures verify.
  2. Inspect `android:allowBackup`, `fullBackupContent` (API 30 and lower), and
     `dataExtractionRules` (API 31+) confirming sensitive files, SharedPreferences, and databases
     are excluded from cloud backup and device-to-device transfer.
- **Expected Result:** Release artifacts are non-debuggable, signed with v2/v3 (Play App Signing
  upload key isolated in CI), and exclude sensitive state from backups.
- **Evidence:** `apksigner` verification output, manifest audit log, and backup-rules XML review.
- **Remediation:** Enforce release flags and lint checks in CI build gates, migrate upload keys to
  hardware/KMS-backed CI secrets, and define explicit `dataExtractionRules` excluding credentials.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-STORAGE-2`,
  `MASVS-RESILIENCE-2`) — <https://mas.owasp.org/>; OWASP Mobile Top 10 (2024, `M8`) —
  <https://owasp.org/www-project-mobile-top-10/>

### MOB-ANDROID-006 Android Platform Security Updates & Device Security Patch Level Floor

- **Requirement:** Organizations managing Android fleets or serving regulated transactions must
  define and enforce a minimum acceptable Android Security Patch Level (SPL) floor (e.g., within
  90 days of the latest OEM patch, or documented risk-based exception for EOL hardware) and track
  vendor security maintenance windows rather than relying solely on major OS version numbers.
- **Security Objective:** Close known kernel, Binder, media, and modem vulnerabilities exploited in
  the wild across active Android devices.
- **Risk:** Devices running unpatched Android SPLs remain vulnerable to publicly documented local
  privilege escalation and remote zero-click exploits even when running a recent app version.
- **Applicability:** Enterprise-managed Android fleets (`MDM`/`Android Enterprise`) and
  high-assurance mobile applications enforcing device compliance.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM compliance rules verifying automated SPL evaluation (`<= 90 days` target or
     documented risk-tier SLA) and non-compliance remediation actions (warning, Conditional Access
     block, or graceful quarantine).
  2. Export fleet SPL distribution metrics confirming visibility into OEMs lagging security fixes.
- **Expected Result:** SPL thresholds are documented, automatically enforced by MDM/backend policy,
  and lagging device models are tracked for retirement.
- **Evidence:** MDM compliance policy JSON/export and current fleet SPL age distribution report.
- **Remediation:** Update MDM compliance policies to require recent SPLs, procure Android
  Enterprise Recommended devices with documented patch SLAs, and plan replacements for EOL models.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  AOSP Platform Security Documentation — <https://source.android.com/docs/security>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-ANDROID-001 | Verified Boot, SELinux Enforcing & Hardware-Backed Keystore/StrongBox | Required | `NOT-TESTED` | | | | |
| MOB-ANDROID-002 | Target SDK Currency, Minimum Supported API & Google Play Update Enforcement | Required | `NOT-TESTED` | | | | |
| MOB-ANDROID-003 | Manifest Component Hardening, Exported Flags & Signature Permissions | Required | `NOT-TESTED` | | | | |
| MOB-ANDROID-004 | Runtime Permission Minimization, Scoped Storage & Private Space Awareness | Required | `NOT-TESTED` | | | | |
| MOB-ANDROID-005 | Debuggable Flag, Backup Exclusion & Release APK/AAB Signing Integrity | Required | `NOT-TESTED` | | | | |
| MOB-ANDROID-006 | Android Platform Security Updates & Device Security Patch Level Floor | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the Android apps, build variants,
API levels, and device fleets actually in scope, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY
- AOSP Platform Security Documentation — <https://source.android.com/docs/security> —
  ANDROID-PROPRIETARY
- NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
