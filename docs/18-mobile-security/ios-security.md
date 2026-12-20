# iOS Security Checklist

## Metadata

- **Checklist ID:** MOB-IOS
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native, hybrid, and cross-platform iOS/iPadOS applications and
  managed Apple mobile devices running supported OS versions (e.g., iOS 17, iOS 18, and iOS 26)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Apple's iOS/iPadOS platform integrates hardware Secure Boot, the Secure Enclave, mandatory app
sandboxing, Data Protection classes, Keychain Services, App Transport Security (ATS), and App Attest.
However, developers frequently weaken these defaults through overly broad entitlements, lax
Keychain accessibility attributes, unencrypted files excluded from Data Protection, missing Privacy
Manifests (`PrivacyInfo.xcprivacy`, enforced by App Store Connect since spring 2024 on iOS 17+), or
supporting obsolete iOS releases without critical security patches.

This checklist specifies verifiable iOS platform security requirements aligned with Apple Platform
Security, OWASP MASVS v2.1.0, MASTG v2.0.0, and NIST SP 800-124 Rev. 2.

## 2. Scope

**In scope**

- Secure Boot chain, OS integrity, and supported iOS version floor (`MOB-IOS-001`)
- App Sandbox, entitlements minimization, and code-signing verification (`MOB-IOS-002`)
- iOS Data Protection classes and backup exclusion (`MOB-IOS-003`)
- App Tracking Transparency, Privacy Manifests, and required reason APIs (`MOB-IOS-004`)
- Hardware-backed Keychain access control and Secure Enclave keys (`MOB-IOS-005`)
- Lockdown Mode compatibility and app extension isolation (`MOB-IOS-006`)

**Out of scope**

- Android platform controls — see [Android Security](android-security.md) (`MOB-ANDROID`)
- Detailed ATS/TLS and certificate pinning rules — see
  [Mobile Network Communication](mobile-network-communication.md) (`MOB-NETWORK`)
- Enterprise MDM policies — see [Mobile Device Management](mobile-device-management.md)
  (`MOB-MDM`)

## 3. Applicability

- Controls `MOB-IOS-001` through `MOB-IOS-005` apply to all production iOS/iPadOS apps.
- Control `MOB-IOS-006` applies to high-risk user apps, enterprise messaging/finance apps, and apps
  shipping Share, Today, Notification Service, or Keyboard extensions.

## 4. Prerequisites

- **Access required:** Read-only access to the Xcode project/workspace, `Info.plist`,
  `*.entitlements`, `PrivacyInfo.xcprivacy`, signing configuration metadata, App Store Connect
  compliance records, and release `.ipa` archives.
- **Permissions:** Auditor read access to repository files, CI/CD archive pipelines, and test devices
  (never private distribution certificates or `.p12` keys).
- **Preparation:** Identify deployment target (`IPHONEOS_DEPLOYMENT_TARGET`), distribution model
  (App Store, Unlisted, Custom/ABM, Enterprise In-House), and bundled app extensions/SDKs.
- **Authorisation:** Device-level dynamic testing or App Attest server probing requires written
  owner approval.

### Verification safety

- Inspecting `.ipa` metadata, entitlements (`codesign -d --entitlements -`), and Privacy Manifests
  is passive and safe.
- Do not revoke Apple Developer certificates or alter provisioning profiles during audits.

## 5. Security Checklist

### MOB-IOS-001 Secure Boot Chain, System Integrity & Device OS Support Floor

- **Requirement:** Production iOS/iPadOS applications must set their minimum deployment target to a
  security-supported iOS release (avoiding EOL OS lines that no longer receive security updates),
  ship critical updates promptly to address Apple platform vulnerabilities (such as WebKit or kernel
  fixes in iOS 18/iOS 26), and rely on Apple's hardware Secure Boot chain rather than attempting to
  run sensitive enterprise workloads on jailbroken or unmanaged OS states.
- **Security Objective:** Prevent execution of corporate apps and sensitive data on unpatched OS
  versions lacking current kernel, sandbox, and WebKit mitigations.
- **Risk:** Supporting legacy unpatched iOS releases exposes users to publicly known zero-click
  WebKit, sandbox-escape, and privilege-escalation exploits.
- **Applicability:** All production iOS/iPadOS applications and managed device fleets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `IPHONEOS_DEPLOYMENT_TARGET` in Xcode build settings / `MinimumOSVersion` inside the
     release `.ipa` `Info.plist`.
  2. Verify App Store / MDM compliance policies enforce minimum supported iOS patch versions and
     block retired app builds from authenticating server-side.
- **Expected Result:** Deployment targets align with supported iOS releases and managed fleets/apps
  enforce OS update compliance thresholds.
- **Evidence:** Release `Info.plist` extract and MDM minimum OS compliance rule export.
- **Remediation:** Raise `MinimumOSVersion` on a documented lifecycle schedule, communicate upgrade
  windows to users, and enforce server-side minimum OS/app version gating where warranted.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; OWASP MASVS v2.1.0 (`MASVS-CODE-1`,
  `MASVS-CODE-2`) — <https://mas.owasp.org/>

### MOB-IOS-002 App Sandbox, Entitlements Minimization & Code Signing Verification

- **Requirement:** Release iOS/iPadOS binaries must be validly signed with production distribution
  certificates and provisioning profiles (disabling `get-task-allow`), declare only the minimum
  required entitlements (e.g., avoid unnecessary App Groups, Keychain Access Groups, iCloud,
  associated domains, or background modes), and strip development/debug configurations prior to
  release.
- **Security Objective:** Preserve Apple's mandatory app sandbox isolation and prevent unnecessary
  inter-app data sharing or debugger attachment.
- **Risk:** Shipping `get-task-allow=true` enables arbitrary debugger attachment, while broad
  entitlements expand the blast radius across shared containers, extensions, and iCloud storage.
- **Applicability:** All production iOS/iPadOS `.ipa` builds and embedded extensions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run `codesign -d --entitlements :-` and `codesign --verify --deep --strict` on the unpacked
     release `.ipa` payload and every `.appex` extension bundle.
  2. Verify `get-task-allow` is absent or `false`, provisioning profile matches production
     distribution (not development/ad-hoc for App Store releases), and every entitlement maps to a
     documented feature.
- **Expected Result:** Valid production code signature across the main binary and all extensions,
  with minimal justified entitlements and debugging disabled.
- **Evidence:** `codesign` verification output and entitlements justification matrix.
- **Remediation:** Remove unused entitlements in Xcode Signing & Capabilities, restrict signing to
  CI-managed production profiles, and fail CI builds if `get-task-allow` is true.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`,
  `MASVS-RESILIENCE-2`) — <https://mas.owasp.org/>

### MOB-IOS-003 iOS Data Protection Classes & File/Backup Exclusion

- **Requirement:** Sensitive files stored inside the app sandbox must use the strongest practical
  iOS Data Protection class (`NSFileProtectionComplete` for data only needed when unlocked, or
  `NSFileProtectionCompleteUnlessOpen` for approved background writes; never `None` for sensitive
  data), and temporary, cache, or secret files must set `isExcludedFromBackup = true` so they are
  omitted from unencrypted/encrypted iCloud and local backups.
- **Security Objective:** Ensure file-level encryption keys are evicted from memory when the device
  locks and prevent sensitive local data from leaking into external backups.
- **Risk:** Leaving sensitive files at weaker protection classes or permitting iCloud backup allows
  offline extraction from locked devices or synced cloud accounts.
- **Applicability:** All iOS/iPadOS apps writing persistent local files, SQLite/CoreData stores,
  or cached payloads.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review entitlements (`com.apple.developer.default-data-protection`) and file-creation APIs
     setting `FileProtectionType` and `URLResourceValues.isExcludedFromBackup`.
  2. Verify on a test device or simulator/inspection dump that sensitive caches, tokens, and local
     databases do not appear in Finder/iTunes or iCloud backup manifests.
- **Expected Result:** Sensitive sandbox files enforce `NSFileProtectionComplete` (or documented
  `CompleteUnlessOpen` exception) and are excluded from device backups.
- **Evidence:** Entitlements/code review excerpt and backup exclusion test output.
- **Remediation:** Set default Data Protection entitlement to `NSFileProtectionComplete`, explicitly
  apply protection flags to SQLite/CoreData files, and exclude caches/secrets from backups.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; OWASP MASVS v2.1.0 (`MASVS-STORAGE-1`,
  `MASVS-STORAGE-2`) — <https://mas.owasp.org/>

### MOB-IOS-004 App Tracking Transparency, Privacy Manifests & Required Reason APIs

- **Requirement:** iOS/iPadOS apps and all bundled third-party SDKs must include accurate Privacy
  Manifest files (`PrivacyInfo.xcprivacy`, mandatory for App Store submission across iOS 17+ SDKs)
  declaring tracking domains, collected data types, and approved reasons for Required Reason APIs
  (e.g., file timestamp, disk space, system boot time, user defaults), and must obtain explicit
  user consent via App Tracking Transparency (`ATT`, iOS 14.5+) before cross-app tracking.
- **Security Objective:** Prevent covert device fingerprinting, unauthorized cross-app tracking, and
  undocumented SDK telemetry collection.
- **Risk:** Undisclosed SDK tracking or misuse of fingerprinting APIs violates platform policy,
  exposes users to surveillance, and risks App Store rejection.
- **Applicability:** All iOS/iPadOS apps and embedded third-party SDKs (`iOS 14.5+` ATT; `iOS 17+`
  Privacy Manifests).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Locate and parse `PrivacyInfo.xcprivacy` in the main app bundle and every embedded framework
     inside the release `.ipa`; verify declarations match Xcode Privacy Report output.
  2. Confirm `NSUserTrackingUsageDescription` and `ATTrackingManager.requestTrackingAuthorization`
     precede any tracking identifier (`IDFA`) access, or confirm tracking is absent altogether.
- **Expected Result:** Complete, accurate Privacy Manifests exist for the app and bundled SDKs,
  and no tracking occurs prior to explicit ATT consent.
- **Evidence:** Generated Xcode Privacy Report, parsed manifest list, and ATT prompt test capture.
- **Remediation:** Upgrade SDKs lacking privacy manifests, declare accurate Required Reason API
  codes, remove unneeded fingerprinting calls, and gate tracking strictly behind ATT opt-in.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; OWASP MASVS v2.1.0 (`MASVS-PRIVACY-2`,
  `MASVS-PRIVACY-3`) — <https://mas.owasp.org/>; OWASP Mobile Top 10 (2024, `M6`) —
  <https://owasp.org/www-project-mobile-top-10/>

### MOB-IOS-005 Hardware-Backed Keychain Access Control & Secure Enclave Usage

- **Requirement:** Credentials, tokens, and cryptographic keys stored in the iOS Keychain must use
  device-bound, non-migrating accessibility classes (`kSecAttrAccessibleWhenUnlockedThisDeviceOnly`
  or `kSecAttrAccessibleWhenPasscodeSetThisDeviceOnly`), protect high-sensitivity items with
  `SecAccessControl` (biometry/passcode flags), and generate non-exportable asymmetric signing keys
  directly inside the Secure Enclave (`kSecAttrTokenIDSecureEnclave`).
- **Security Objective:** Prevent credential extraction via backups, device migration, or physical
  dumping while tying key usage to authenticated device possession.
- **Risk:** Using `kSecAttrAccessibleAlways` (deprecated) or non-`ThisDeviceOnly` classes exposes
  secrets in backups, transfers them to untrusted devices, or allows access before first unlock.
- **Applicability:** All iOS/iPadOS apps storing authentication tokens, PII keys, or signing keys.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search source code and decompiled/binary strings for Keychain calls (`SecItemAdd`,
     `SecItemUpdate`, `SecKeyCreateRandomKey`), checking `kSecAttrAccessible` and
     `kSecAttrSynchronizable` flags.
  2. Verify Secure Enclave key attributes and confirm stale Keychain entries are cleared on first
     launch after reinstall (since Keychain items survive app deletion on iOS).
- **Expected Result:** All sensitive Keychain items use `*ThisDeviceOnly` unlocked classes, high-risk
  keys reside in the Secure Enclave, and reinstall cleanup prevents stale session reuse.
- **Evidence:** Keychain API audit log and reinstall lifecycle test verification.
- **Remediation:** Replace weak accessibility constants, disable iCloud Keychain sync for local
  session secrets, move signing keys to the Secure Enclave, and purge orphaned Keychain items on
  fresh install detection.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; OWASP MASVS v2.1.0 (`MASVS-STORAGE-1`,
  `MASVS-CRYPTO-2`) — <https://mas.owasp.org/>

### MOB-IOS-006 Lockdown Mode Readiness & Sensitive App Extension Isolation

- **Requirement:** High-assurance iOS/iPadOS applications should validate graceful functionality
  when Apple Lockdown Mode (`iOS 16+`) is active (e.g., restricted WebKit JIT and attachment handling)
  and must explicitly isolate custom app extensions (especially third-party keyboards, Share, and
  Notification Service extensions) from accessing sensitive main-app credentials or App Groups
  unless strictly authorized and minimal.
- **Security Objective:** Protect high-risk users running Lockdown Mode from application breakage
  and prevent cross-extension credential exposure (including iOS 18+ Locked/Hidden App privacy).
- **Risk:** Apps relying on insecure WebKit features fail for protected users, while overly broad
  App Group sharing lets a compromised extension exfiltrate main-app tokens or messages.
- **Applicability:** High-risk consumer, executive, finance, and enterprise iOS apps; apps with
  bundled `.appex` extensions or custom keyboard compatibility requirements.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Test critical user journeys on an iOS device with Lockdown Mode enabled, verifying core
     authentication and transaction flows remain operable.
  2. Inspect `com.apple.security.application-groups` and keyboard policies (`shouldAllowExtensionPointIdentifier`)
     to block untrusted third-party keyboards on sensitive credential fields where supported.
- **Expected Result:** Core workflows function under Lockdown Mode, third-party keyboards are
  restricted on sensitive inputs, and App Groups expose only minimal extension-required data.
- **Evidence:** Lockdown Mode test report and extension App Group data-flow review.
- **Remediation:** Remove hard dependencies on disabled WebKit JIT features, narrow App Group
  contents, and return `false` for untrusted keyboard extensions in `AppDelegate`.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`,
  `MASVS-PLATFORM-3`) — <https://mas.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-IOS-001 | Secure Boot Chain, System Integrity & Device OS Support Floor | Required | `NOT-TESTED` | | | | |
| MOB-IOS-002 | App Sandbox, Entitlements Minimization & Code Signing Verification | Required | `NOT-TESTED` | | | | |
| MOB-IOS-003 | iOS Data Protection Classes & File/Backup Exclusion | Required | `NOT-TESTED` | | | | |
| MOB-IOS-004 | App Tracking Transparency, Privacy Manifests & Required Reason APIs | Required | `NOT-TESTED` | | | | |
| MOB-IOS-005 | Hardware-Backed Keychain Access Control & Secure Enclave Usage | Required | `NOT-TESTED` | | | | |
| MOB-IOS-006 | Lockdown Mode Readiness & Sensitive App Extension Isolation | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the iOS/iPadOS apps, extensions,
OS versions, and managed fleets actually in scope, and those explicitly excluded.

## 7. References

- Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web> —
  APPLE-PROPRIETARY
- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
