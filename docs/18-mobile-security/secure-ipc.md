# Secure Inter-Process Communication Checklist

## Metadata

- **Checklist ID:** MOB-IPC
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Android and iOS applications exposing Intents, ContentProviders,
  BroadcastReceivers, Services, deep links, Universal Links, App Links, URL schemes, App Groups,
  or Share/Pasteboard extensions
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mobile operating systems rely on inter-process communication (IPC) mechanisms — Android Intents,
Binders, Broadcasts, ContentProviders, and iOS URL schemes, Universal Links, App Groups, and
extensions — to connect apps and system workflows. Misconfigured IPC exposes privileged actions to
malicious co-installed apps, enables Intent redirection and PendingIntent hijacking, lets rogue
apps hijack unverified custom URL schemes for OAuth callbacks, and leaks shared files across
sandbox boundaries.

This checklist defines verifiable IPC security controls aligned with OWASP MASVS v2.1.0
(`MASVS-PLATFORM-1`), MASTG v2.0.0, Android API 31–36 safer-intent guidance, and Apple Platform
Security.

## 2. Scope

**In scope**

- Minimal exposed IPC surface and caller identity verification (`MOB-IPC-001`)
- Intent validation and redirection exploitation prevention (`MOB-IPC-002`)
- Verified deep links (App Links / Universal Links) over custom schemes (`MOB-IPC-003`)
- ContentProvider, FileProvider, and App Group sharing restrictions (`MOB-IPC-004`)
- Pasteboard, Share extension, and Universal Clipboard boundaries (`MOB-IPC-005`)
- Explicit broadcasts, services, and `PendingIntent` immutability (`MOB-IPC-006`)

**Out of scope**

- Manifest baseline flags and broad component review — see
  [Android Security](android-security.md) (`MOB-ANDROID`)
- WebView JavaScript bridge isolation — see
  [Mobile Application Security](mobile-application-security.md) (`MOB-APP`)
- Cross-network API security — see
  [Mobile Network Communication](mobile-network-communication.md) (`MOB-NETWORK`)

## 3. Applicability

- Controls `MOB-IPC-001`, `MOB-IPC-003`, and `MOB-IPC-004` apply to all Android and iOS apps
  exposing external entry points, deep links, or shared storage groups.
- Controls `MOB-IPC-002` and `MOB-IPC-006` apply specifically to Android applications handling
  Intents, Broadcasts, Services, or `PendingIntent` objects (`API 31–36+` behaviors noted).
- Control `MOB-IPC-005` applies to apps handling sensitive data across share sheets, extensions, or
  cross-device clipboards.

## 4. Prerequisites

- **Access required:** Read-only access to merged Android manifests, iOS `Info.plist`/entitlements,
  `.well-known/assetlinks.json` and `apple-app-site-association` files, and IPC handler source code.
- **Permissions:** Auditor access to staging builds and test devices/emulators for benign IPC
  invocation checks (`adb shell am start`, `xcrun simctl openurl`).
- **Preparation:** List every exported component, deep-link domain, custom URL scheme, App Group,
  `FileProvider` path, and cross-app Binder/XPC interface.
- **Authorisation:** Dynamic IPC probing requires written owner approval on non-production devices.

### Verification safety

- Conduct IPC fuzzing and Intent redirection tests strictly on isolated QA devices with synthetic
  accounts and staging APIs.

## 5. Security Checklist

### MOB-IPC-001 Minimal Exposed IPC Surface & Caller Identity Verification

- **Requirement:** Mobile applications must expose only those IPC endpoints strictly required for
  documented integrations (`MASVS-PLATFORM-1`), enforce `signature`-level permissions or verified
  caller package/signing-certificate checks (`PackageManager` signing cert hash, `Binder.getCallingUid()`)
  on privileged Android IPC endpoints, and validate XPC/extension callers and audit tokens on iOS.
- **Security Objective:** Prevent unauthorized co-installed apps from invoking sensitive internal
  operations, reading private records, or spoofing trusted companion apps.
- **Risk:** Checking only caller package name or trusting intent extras allows spoofed apps or
  arbitrary third-party applications to hijack privileged IPC workflows.
- **Applicability:** All Android and iOS apps exposing IPC interfaces, companion-app integrations,
  or bound services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inventory all exported Android components and iOS URL schemes/extensions; confirm each
     sensitive endpoint enforces cryptographic caller identity verification or `signature`
     protection level.
  2. Test invoking a restricted IPC endpoint from an untrusted third-party test app on a QA device
     confirming immediate denial without executing the action or leaking data.
- **Expected Result:** Only necessary IPC endpoints are exposed, and untrusted callers are denied
  prior to processing privileged operations.
- **Evidence:** IPC inventory matrix, caller-verification code excerpt, and negative invocation log.
- **Remediation:** Mark internal endpoints non-exported, apply `signature` permissions with
  signing-certificate verification for partner apps, and reject unverified caller UIDs.
- **References:** OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`) — <https://mas.owasp.org/>; Android
  Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-IPC-002 Intent Validation & Redirection Exploitation Prevention

- **Requirement:** Android apps receiving external `Intent` objects must never forward nested or
  caller-supplied `Intent` extras directly into `startActivity`, `startService`, or `sendBroadcast`
  without strictly validating the target package/component against an allowlist and stripping
  sensitive URI grant flags (`FLAG_GRANT_READ_URI_PERMISSION`, `FLAG_GRANT_WRITE_URI_PERMISSION`),
  leveraging Android 16/API 36 safer-intent and default Intent redirection protections where
  available while keeping explicit code defenses for older API levels.
- **Security Objective:** Prevent confused-deputy attacks where a malicious app uses an exported
  component to launch non-exported activities or access private `ContentProvider` URIs.
- **Risk:** Unvalidated Intent redirection lets any unprivileged app borrow the target app's
  permissions and access internal admin screens, files, or tokens.
- **Applicability:** All Android applications accepting external Intents (`API 21+`; API 36 adds
  expanded platform defaults that do not replace app-level checks on older versions).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Search source/decompiled code for `getParcelableExtra` / `getIntent` passed into
     `startActivity*`, `startService`, or `setResult` and confirm strict validation and URI-flag
     sanitization precede every launch.
  2. Test passing an unexpected nested Intent pointing to a non-exported QA activity via a benign
     test caller app, verifying the target rejects the launch cleanly.
- **Expected Result:** No nested external Intents are launched unvalidated, sensitive URI flags are
  stripped, and all Intent extras undergo strict schema/allowlist checks.
- **Evidence:** Static analysis scan output and benign Intent-redirection QA test result.
- **Remediation:** Avoid forwarding raw `Intent` extras; extract primitive parameters only, verify
  `resolveActivity` targets strictly against expected class/package, and drop grant flags.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`) —
  <https://mas.owasp.org/>; OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>

### MOB-IPC-003 Verified Deep Links (App Links / Universal Links) Over Custom Schemes

- **Requirement:** Deep links used for authentication callbacks, password resets, payment return
  flows, or sensitive state routing must use domain-verified **Android App Links**
  (`android:autoVerify="true"` with `/.well-known/assetlinks.json`) and **iOS Universal Links**
  (`applinks:` associated domains with `/.well-known/apple-app-site-association`) served over
  HTTPS without redirects, rather than unverified custom URL schemes (`myapp://`) which any
  malicious app can claim. Deep-link parameters must be treated as untrusted input.
- **Security Objective:** Prevent malicious co-installed apps from intercepting OAuth codes, reset
  links, or sensitive payment callbacks through custom URL scheme squatting.
- **Risk:** Multiple apps can register the same custom scheme on Android or iOS, enabling silent
  hijacking of sensitive callbacks and phishing redirects.
- **Applicability:** All Android and iOS apps processing deep links, OAuth redirects, or magic
  links.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect manifests/entitlements confirming App Links (`autoVerify="true"`) and Universal Links
     are configured and fetch both `assetlinks.json` and `apple-app-site-association` verifying
     HTTPS, `200 OK`, `application/json`, valid package/Team ID + SHA-256 cert fingerprint, and no
     `30x` redirect.
  2. Flag any custom URL schemes handling tokens, auth codes, or sensitive mutations.
- **Expected Result:** All sensitive deep links use verified HTTPS App Links / Universal Links with
  valid association files and strict parameter validation.
- **Evidence:** Association JSON validation output and manifest/entitlement deep-link review.
- **Remediation:** Migrate sensitive flows from custom schemes to verified App Links / Universal
  Links, publish correctly signed association files, and validate all incoming path/query values.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; IETF RFC 8252 —
  <https://www.rfc-editor.org/info/rfc8252>

### MOB-IPC-004 Content Provider, FileProvider & App Group Sharing Restrictions

- **Requirement:** Android `ContentProvider` components must default to `android:exported="false"`,
  restrict `FileProvider` `<paths>` XML to narrow subdirectories (never `<root-path>` or full
  internal app dir), reject `../` path traversal in `openFile` implementations, and use short-lived
  `grantUriPermissions` scoped to specific URIs. On iOS, App Groups (`com.apple.security.application-groups`)
  must share only minimal non-secret state needed between the main app and its extensions.
- **Security Objective:** Prevent arbitrary sandbox file read/write or SQL injection across
  shared content providers and App Group containers.
- **Risk:** Exporting a misconfigured `FileProvider` or `ContentProvider` with `<root-path>` lets
  external apps read private preferences, session tokens, and SQLite databases directly.
- **Applicability:** All Android apps declaring `ContentProvider`/`FileProvider` and all iOS apps
  declaring App Group entitlements.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit `file_paths.xml` and every `ContentProvider` entry in the merged Android manifest
     confirming narrow paths, `exported="false"` (or explicit read/write permissions), and canonical
     path checks in any custom `openFile()` handler.
  2. Audit iOS App Group directories to confirm no raw master keys or long-lived refresh tokens are
     stored unencrypted in shared group containers accessible to broad extensions.
- **Expected Result:** Providers expose minimal scoped paths with traversal protection, and App
  Groups share only required, appropriately protected data.
- **Evidence:** `file_paths.xml`/manifest review and iOS App Group contents inventory.
- **Remediation:** Replace `<root-path>` with narrow `<cache-path>`/`<files-path>` subdirs,
  validate canonical paths against allowed base dirs, and apply strict extension data scoping.
- **References:** OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`, `MASVS-STORAGE-1`) —
  <https://mas.owasp.org/>; Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>

### MOB-IPC-005 Pasteboard, Share Extension & Universal Clipboard Boundary Controls

- **Requirement:** Applications exposing iOS Share Extensions or Android `SEND`/`SEND_MULTIPLE`
  intent targets must validate incoming MIME types, file sizes, and URIs safely (preventing
  unbounded memory consumption or malicious file handling), and apps handling regulated corporate
  data must respect MDM data-leakage policies restricting open-in/share-to-personal-app flows and
  cross-device clipboard sync (`Universal Clipboard` / managed pasteboard policies).
- **Security Objective:** Prevent corporate data exfiltration across personal/unmanaged apps and
  protect extensions against malformed shared payloads.
- **Risk:** Unrestricted share sheets allow users or malware to copy regulated documents straight
  from managed enterprise apps into personal cloud drives or messaging apps.
- **Applicability:** Enterprise mobile apps and apps acting as Share targets or source apps for
  sensitive files.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify Share Extension / `ACTION_SEND` handlers enforce explicit MIME allowlists, size caps,
     and safe stream parsing without rendering untrusted HTML/SVG directly.
  2. On MDM-managed test devices, confirm corporate data cannot be copied or shared to unmanaged
     apps when MAM/MDM data-loss-prevention policies are enabled.
- **Expected Result:** Share handlers safely constrain untrusted inputs and respect managed vs
  unmanaged app sharing boundaries.
- **Evidence:** Extension input-validation review and MDM/MAM DLP share-blocking test record.
- **Remediation:** Implement strict MIME/size checks in share receivers and configure managed
  open-in / pasteboard restrictions through Intune App Protection, Android Enterprise, or Apple MDM.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  OWASP MASVS v2.1.0 (`MASVS-STORAGE-2`, `MASVS-PLATFORM-1`) — <https://mas.owasp.org/>

### MOB-IPC-006 Explicit Broadcast, Service & PendingIntent Immutability

- **Requirement:** Internal Android broadcasts and service starts must use **explicit Intents**
  (naming target class/package) or in-process patterns (`LiveData`/`SharedFlow`/callbacks) rather
  than implicit global broadcasts, and all `PendingIntent` instances must specify
  `PendingIntent.FLAG_IMMUTABLE` (mandatory declaration on Android 12/API 31+) unless mutability is
  explicitly required — in which case the inner Intent must be explicit and strictly scoped
  (`API 34+` restricts mutable implicit PendingIntents).
- **Security Objective:** Prevent broadcast sniffing, spoofing, and `PendingIntent` hijacking by
  co-installed malicious applications.
- **Risk:** Mutable implicit `PendingIntent` objects handed to system services or third-party apps
  can be altered by an attacker to redirect intents or abuse the creator app's permissions.
- **Applicability:** All Android applications (`API 23+`; `API 31+` flag requirement; `API 34+`
  explicit-target enforcement for mutable PendingIntents).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan Android code for `PendingIntent.get*`, `sendBroadcast`, and `registerReceiver`, verifying
     `FLAG_IMMUTABLE` default, explicit receiver export flags (`RECEIVER_NOT_EXPORTED` mandatory
     on Android 14/API 34+ for dynamic receivers), and absence of sensitive data in implicit
     broadcasts.
  2. Confirm no deprecated `LocalBroadcastManager` or unprotected sticky broadcasts remain.
- **Expected Result:** Dynamic receivers specify `RECEIVER_NOT_EXPORTED` where internal, internal
  IPC avoids implicit broadcasts, and `PendingIntent` objects default to `FLAG_IMMUTABLE`.
- **Evidence:** Static analysis report covering `PendingIntent` and `registerReceiver` call sites.
- **Remediation:** Add `FLAG_IMMUTABLE`, replace implicit broadcasts with explicit Intents or
  in-process reactive streams, and pass `RECEIVER_NOT_EXPORTED` on Android 13/14+ dynamic receivers.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-PLATFORM-1`) —
  <https://mas.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-IPC-001 | Minimal Exposed IPC Surface & Caller Identity Verification | Required | `NOT-TESTED` | | | | |
| MOB-IPC-002 | Intent Validation & Redirection Exploitation Prevention | Required | `NOT-TESTED` | | | | |
| MOB-IPC-003 | Verified Deep Links (App Links / Universal Links) Over Custom Schemes | Required | `NOT-TESTED` | | | | |
| MOB-IPC-004 | Content Provider, FileProvider & App Group Sharing Restrictions | Required | `NOT-TESTED` | | | | |
| MOB-IPC-005 | Pasteboard, Share Extension & Universal Clipboard Boundary Controls | Recommended | `NOT-TESTED` | | | | |
| MOB-IPC-006 | Explicit Broadcast, Service & PendingIntent Immutability | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the IPC components, deep links,
providers, App Groups, and extensions actually in scope, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY
- Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web> —
  APPLE-PROPRIETARY
- IETF RFC 8252 — <https://www.rfc-editor.org/info/rfc8252> — IETF-TRUST-LEGAL
- NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
