# Mobile Data Storage Checklist

## Metadata

- **Checklist ID:** MOB-STORAGE
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native and cross-platform Android and iOS applications storing
  credentials, session tokens, PII, cached API responses, or offline business records locally
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mobile devices are routinely lost, stolen, backed up to consumer clouds, inspected via USB forensic
tools, or shared across profiles. Writing tokens, passwords, or PII into plaintext
`SharedPreferences`, `UserDefaults`, unencrypted SQLite databases, world-readable external storage,
logs, clipboards, or cloud backups exposes sensitive data far beyond the app sandbox.

This checklist specifies verifiable mobile data storage and leakage-prevention controls aligned
with OWASP MASVS v2.1.0 (`MASVS-STORAGE-1`, `MASVS-STORAGE-2`), MASTG v2.0.0, and platform
security documentation for Android and iOS.

## 2. Scope

**In scope**

- Elimination of secrets and PII from plaintext local stores (`MOB-STORAGE-001`)
- Hardware-protected credential and token vaulting (`MOB-STORAGE-002`)
- Exclusion of sensitive state from OS cloud backups and transfers (`MOB-STORAGE-003`)
- Clipboard, keyboard cache, autofill, and notification leakage prevention (`MOB-STORAGE-004`)
- Application log and crash-report sanitization (`MOB-STORAGE-005`)
- Complete local data erasure on logout and cache expiry (`MOB-STORAGE-006`)

**Out of scope**

- Cryptographic algorithm selection and key derivation parameters — see
  [Mobile Cryptography](mobile-cryptography.md) (`MOB-CRYPTO`)
- Enterprise data classification and legal retention schedules — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)
- Desktop/laptop full-disk encryption — see
  [Disk Encryption](../17-endpoint-security/disk-encryption.md) (`END-ENCRYPT`)

## 3. Applicability

- Controls `MOB-STORAGE-001` through `MOB-STORAGE-006` apply to all Android and iOS applications
  handling authentication tokens, credentials, PII, financial data, or regulated records.

## 4. Prerequisites

- **Access required:** Read-only access to mobile source code, storage wrappers, backup XML/plist
  configurations, logging/crash-SDK settings, and staging builds on Android and iOS test devices.
- **Permissions:** Auditor access to inspect the app's private data directory on a non-production
  test device/emulator, backup manifests, and redacted crash/telemetry payloads.
- **Preparation:** Inventory all local persistence engines (Keystore/Keychain, DataStore,
  SharedPreferences, UserDefaults, SQLite/Room/CoreData/Realm, caches, temp files, SD/external).
- **Authorisation:** Device filesystem inspection requires written approval and synthetic QA data.

### Verification safety

- Never extract or store real customer credentials, production PII, or live session tokens on
  auditor test laptops during storage verification.

## 5. Security Checklist

### MOB-STORAGE-001 Elimination of Secrets & Sensitive Data from Plaintext Local Stores

- **Requirement:** Mobile applications must never store passwords, API secrets, bearer/refresh
  tokens, payment details, or sensitive PII in plaintext `SharedPreferences`, `DataStore`,
  `NSUserDefaults`, unencrypted `SQLite`/`CoreData`/`Realm` databases, plist/JSON files, cookies,
  or Android external/shared storage (`getExternalFilesDir` / `MediaStore`). Any sensitive structured
  data required offline must be encrypted using platform-approved authenticated encryption with
  hardware-protected keys (`MASVS-STORAGE-1`).
- **Security Objective:** Prevent unauthorized disclosure of sensitive records from device backups,
  rooted/jailbroken filesystems, forensic extraction, or shared storage reads.
- **Risk:** Plaintext XML/plist/SQLite artifacts are recovered immediately via physical device
  analysis, backup tools, or co-installed apps with storage access on older Android API levels.
- **Applicability:** All production Android and iOS apps persisting local state.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Populate synthetic sensitive records in a staging build, exercise core offline workflows, and
     inspect the app sandbox (`shared_prefs/`, `databases/`, `Library/Preferences/`, `Documents/`,
     `Caches/`) for plaintext strings, tokens, or PII.
  2. Run static analysis rules flagging plaintext persistence of fields named `token`, `password`,
     `secret`, `ssn`, `card`, or `pan`, and any writes to Android legacy external storage.
- **Expected Result:** Zero credentials, tokens, or unencrypted PII exist in plaintext local
  stores, caches, or shared storage directories.
- **Evidence:** Redacted sandbox inspection log and SAST rule scan output.
- **Remediation:** Move secrets to Keychain / Keystore-wrapped vaults, encrypt offline databases
  (e.g., SQLCipher with random hardware-wrapped key), and remove unnecessary local PII caching.
- **References:** OWASP MASVS v2.1.0 (`MASVS-STORAGE-1`) — <https://mas.owasp.org/>; OWASP Mobile
  Top 10 (2024, `M9`) — <https://owasp.org/www-project-mobile-top-10/>; OWASP MASTG v2.0.0 —
  <https://mas.owasp.org/MASTG/>

### MOB-STORAGE-002 Hardware-Protected Credential & Token Vaulting

- **Requirement:** Authentication tokens, session keys, and database encryption keys stored on
  mobile devices must be encrypted/wrapped using the OS hardware-backed keystore (`Android Keystore`
  AES-256-GCM / TEE or StrongBox, wrapping `DataStore`/encrypted preferences — avoiding deprecated
  `EncryptedSharedPreferences` assumptions without migration plan; `iOS Keychain` with
  `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` and `kSecAttrSynchronizable=false`).
- **Security Objective:** Bind locally stored session material to device-unique hardware keys that
  cannot be trivially extracted or transplanted to another host.
- **Risk:** Storing tokens encrypted with a static or software-only key merely obscures them; once
  the app binary is reversed, all users' cached tokens become decryptable offline.
- **Applicability:** All Android and iOS apps caching authentication or encryption credentials.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review credential-vault wrapper code on Android confirming AES-GCM keys reside in
     `AndroidKeyStore` (non-exportable) and do not silently fall back to plaintext on key errors.
  2. Review iOS Keychain calls confirming `*ThisDeviceOnly` accessibility, sync disabled for device
     sessions, and appropriate `SecAccessControl` for high-sensitivity tokens.
- **Expected Result:** All local credentials/keys are wrapped by non-exportable OS keystore or
  Keychain hardware primitives with fail-closed error handling.
- **Evidence:** Vault implementation review excerpt and unit test demonstrating decryption failure
  without keystore access.
- **Remediation:** Replace custom obfuscation or static-key wrappers with Android Keystore +
  DataStore encryption or native iOS Keychain APIs using `*ThisDeviceOnly` classes.
- **References:** OWASP MASVS v2.1.0 (`MASVS-STORAGE-1`, `MASVS-CRYPTO-2`) —
  <https://mas.owasp.org/>; Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-STORAGE-003 Sensitive Data Exclusion from OS Cloud Backups & Transfer Logs

- **Requirement:** Mobile applications must explicitly exclude authentication tokens, private keys,
  local databases containing PII, and cached payloads from OS cloud backups and device-to-device
  transfers (`android:allowBackup="false"` or granular `dataExtractionRules` for Android 12/API 31+
  and `fullBackupContent` for API 30 and lower; iOS `isExcludedFromBackup = true` and
  `*ThisDeviceOnly` Keychain items) (`MASVS-STORAGE-2`).
- **Security Objective:** Prevent sensitive local artifacts from leaving the hardware trust
  boundary into third-party cloud backups or migrated personal devices.
- **Risk:** Backed-up session tokens or unencrypted SQLite caches remain accessible in cloud account
  archives even after local app deletion or device wipe.
- **Applicability:** All Android and iOS apps storing session material, keys, or regulated data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Android `AndroidManifest.xml`, `backup_rules.xml`, and `data_extraction_rules.xml`
     verifying both `cloud-backup` and `device-transfer` blocks exclude secrets and sensitive DBs.
  2. Inspect iOS file creation paths and run a staging backup test verifying sensitive files are
     marked `NSURLIsExcludedFromBackupKey` and absent from backup listings.
- **Expected Result:** Both Android (API <=30 and API 31+) and iOS builds exclude all secrets,
  keys, and sensitive local files from backup and transfer mechanisms.
- **Evidence:** Backup XML config review and iOS backup-exclusion attribute inspection output.
- **Remediation:** Add explicit `dataExtractionRules` and `fullBackupContent` exclusions on
  Android and apply `isExcludedFromBackup = true` to sensitive iOS files and directories.
- **References:** OWASP MASVS v2.1.0 (`MASVS-STORAGE-2`) — <https://mas.owasp.org/>; Android
  Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-STORAGE-004 Clipboard, Keyboard Cache, Autofill & Notification Leakage Prevention

- **Requirement:** Sensitive fields and data — passwords, OTPs, PINs, account/card numbers, and
  recovery phrases — must prevent inadvertent leakage through system clipboards (mark copied
  secrets sensitive via `ClipDescription.EXTRA_IS_SENSITIVE` on Android 13/API 33+; use expiring
  local-only `UIPasteboardOption.localOnly` / `.expirationDate` on iOS), disable keyboard learning
  and autocorrect, set `autofill` semantics safely, and redact PII/codes from lock-screen push
  notifications (`VISIBILITY_PRIVATE` on Android; redacted previews on iOS) (`MASVS-STORAGE-2`).
- **Security Objective:** Close side-channel OS caches where sensitive values persist outside the
  app's encrypted container and remain readable by background apps or bystanders.
- **Risk:** Plain clipboard entries sync across devices via Universal Clipboard or are read by
  other apps, while lock-screen notifications expose OTPs and private messages without unlocking.
- **Applicability:** All mobile apps handling credentials, MFA codes, financial data, or private
  communications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Test copying sensitive values (if copy is allowed) verifying Android API 33+ marks content
     sensitive and iOS sets `localOnly` and short expiry (`<= 60s`), or disables copy completely.
  2. Trigger sensitive push notifications and inspect keyboard/dictionary behavior while the device
     is locked, verifying no plaintext OTP, balance, or PII displays on the lock screen or caches
     into autocomplete suggestions.
- **Expected Result:** Sensitive values are masked in lock-screen notifications, excluded from
  keyboard dictionaries, and protected with sensitive/local-only/expiring pasteboard flags.
- **Evidence:** Code review of input/pasteboard/notification APIs and locked-screen QA captures.
- **Remediation:** Apply `EXTRA_IS_SENSITIVE`, iOS expiring/local pasteboard options, non-caching
  keyboard input flags, and lock-screen notification redaction templates.
- **References:** OWASP MASVS v2.1.0 (`MASVS-STORAGE-2`, `MASVS-PLATFORM-3`) —
  <https://mas.owasp.org/>; OWASP Mobile Top 10 (2024, `M9`) —
  <https://owasp.org/www-project-mobile-top-10/>

### MOB-STORAGE-005 Application Log & Crash-Report Sanitization

- **Requirement:** Production mobile builds must strip or suppress verbose debug logging (`Log.d`,
  `Log.v`, `print`, `NSLog` debug sinks) and enforce structured redaction across retained system
  logs (`os_log` private redaction on iOS) and third-party crash-reporting / observability SDKs
  (e.g., breadcrumbs, HTTP bodies, headers, screen screenshots) so passwords, tokens, session IDs,
  keys, and PII never enter logs or external telemetry (`MASVS-STORAGE-2`).
- **Security Objective:** Prevent sensitive user secrets from leaking into device log buffers
  (`logcat` / unified log), support bundles, or third-party crash SaaS dashboards.
- **Risk:** Unredacted HTTP interceptors or crash breadcrumbs frequently upload bearer tokens and
  PII to external vendors or expose them via local ADB/sysdiagnose exports.
- **Applicability:** All production Android and iOS applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Monitor Android `logcat` and iOS unified logs (`Console.app` / `os_log`) during staging
     authentication, payment, and error flows searching for synthetic credentials, tokens, or PII.
  2. Inspect crash-reporting SDK configuration and ProGuard/R8 `-assumenosideeffects` rules to
     confirm debug logs are stripped in release and sensitive fields are scrubbed before upload.
- **Expected Result:** Zero secrets, tokens, or unmasked PII appear in device logs, HTTP debug
  interceptors, or crash-report payloads in release builds.
- **Evidence:** Filtered staging log capture, crash-SDK scrubbing config, and R8/build rule audit.
- **Remediation:** Gate verbose logging strictly to debug builds, strip `Log.d`/`Log.v` via R8 in
  release, use iOS `os_log` `privacy: .private` defaults, and configure allowlist-based crash
  telemetry scrubbing.
- **References:** OWASP MASVS v2.1.0 (`MASVS-STORAGE-2`) — <https://mas.owasp.org/>; OWASP MASTG
  v2.0.0 — <https://mas.owasp.org/MASTG/>

### MOB-STORAGE-006 Complete Local Data Erasure on Logout & Cache Expiry

- **Requirement:** On explicit user logout, session revocation, account switch, or device-wipe
  signal, mobile apps must completely purge all local session tokens, Keystore/Keychain secrets,
  encrypted database keys/rows, WebView cookies and storage, HTTP URL caches (`URLCache` / OkHttp
  cache), and downloaded temporary files. Short-lived HTTP response caches must set `Cache-Control:
  no-store` for sensitive endpoints and apply automated TTL cleanup (`NIST SP 800-88` concept).
- **Security Objective:** Ensure subsequent users of a shared or reassigned mobile device cannot
  recover a previous user's cached records, tokens, or session state.
- **Risk:** Incomplete logout leaves sensitive offline caches, WebView cookies, or SQLite records
  accessible even after the user believes their session was ended.
- **Applicability:** All Android and iOS apps handling authenticated accounts or shared devices.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Populate synthetic sensitive data (API caches, WebView session, offline DB, temp PDFs,
     Keychain/Keystore entries), perform logout, and re-inspect the entire app sandbox and
     Keychain/Keystore store.
  2. Confirm sensitive backend responses include `Cache-Control: no-store` and verify HTTP disk
     caches contain no residual PII or bearer tokens.
- **Expected Result:** All user-scoped local artifacts, credentials, caches, and WebView stores are
  deleted upon logout or account switch.
- **Evidence:** Pre-logout vs post-logout sandbox diff and response header check output.
- **Remediation:** Implement a centralized teardown routine wiping Keychain/Keystore items, local
  databases, HTTP/image/WebView caches, and temp directories during logout and fresh-install boot.
- **References:** OWASP MASVS v2.1.0 (`MASVS-STORAGE-1`, `MASVS-STORAGE-2`) —
  <https://mas.owasp.org/>; NIST SP 800-88 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-STORAGE-001 | Elimination of Secrets & Sensitive Data from Plaintext Local Stores | Required | `NOT-TESTED` | | | | |
| MOB-STORAGE-002 | Hardware-Protected Credential & Token Vaulting | Required | `NOT-TESTED` | | | | |
| MOB-STORAGE-003 | Sensitive Data Exclusion from OS Cloud Backups & Transfer Logs | Required | `NOT-TESTED` | | | | |
| MOB-STORAGE-004 | Clipboard, Keyboard Cache, Autofill & Notification Leakage Prevention | Required | `NOT-TESTED` | | | | |
| MOB-STORAGE-005 | Application Log & Crash-Report Sanitization | Required | `NOT-TESTED` | | | | |
| MOB-STORAGE-006 | Complete Local Data Erasure on Logout & Cache Expiry | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the mobile local stores, caches,
backup rules, and telemetry pipelines actually in scope, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY
- Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web> —
  APPLE-PROPRIETARY
- NIST SP 800-88 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
