# Mobile Application Security Checklist

## Metadata

- **Checklist ID:** MOB-APP
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native, hybrid, React Native, Flutter, and Kotlin Multiplatform
  mobile applications on Android and iOS
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Cross-platform mobile application security addresses weaknesses shared across Android and iOS:
outdated app builds still calling live APIs, vulnerable third-party SDKs, improper input validation,
unsafe WebView bridges, UI overlay/screenshot leaks, and excessive user data collection. OWASP
MASVS v2.1.0 consolidates these controls across `MASVS-CODE`, `MASVS-PLATFORM`, and `MASVS-PRIVACY`
(introduced in v2.1.0).

This checklist defines platform-neutral application security controls complementing the OS-specific
checklists (`MOB-ANDROID`, `MOB-IOS`) and specialized storage, auth, IPC, network, and crypto
checklists.

## 2. Scope

**In scope**

- Supported platform floor and forced app update enforcement (`MOB-APP-001`)
- Third-party SDK and dependency vulnerability governance (`MOB-APP-002`)
- Untrusted input validation, output encoding, and injection defense (`MOB-APP-003`)
- Secure WebView configuration and JavaScript bridge isolation (`MOB-APP-004`)
- Sensitive UI protection, tapjacking, and app-switcher masking (`MOB-APP-005`)
- Privacy data minimization, transparency, and user data controls (`MOB-APP-006`)

**Out of scope**

- Backend API authorization and server-side business logic — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)
- Enterprise privacy program governance and GDPR legal compliance — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)
- Build pipeline and source-code repository hardening — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)

## 3. Applicability

- Controls `MOB-APP-001`, `MOB-APP-002`, `MOB-APP-003`, and `MOB-APP-006` apply to all production
  mobile applications.
- Control `MOB-APP-004` applies to every app embedding `WebView`, `WKWebView`, or hybrid web
  runtimes (Cordova, Capacitor, Ionic, or in-app help pages).
- Control `MOB-APP-005` applies to banking, healthcare, enterprise, messaging, and credential UIs.

## 4. Prerequisites

- **Access required:** Read-only access to mobile app source code, dependency manifests (Gradle,
  SwiftPM/CocoaPods, `package.json`, `pubspec.yaml`), SBOMs, and privacy policy disclosures.
- **Permissions:** Auditor read access to SCA scan outputs, backend version-gating configs, and
  staging builds on Android and iOS test devices.
- **Preparation:** Inventory all embedded WebViews, third-party analytics/ad/crash SDKs, and
  sensitive screens displaying PII, payment data, or secrets.
- **Authorisation:** Interactive UI/WebView testing requires written approval from app owners.

### Verification safety

- SCA review, SBOM inspection, and static code review are passive and non-destructive.
- Perform dynamic WebView injection tests only against staging/non-production backends.

## 5. Security Checklist

### MOB-APP-001 Supported Platform Floor & Forced App Update Mechanism

- **Requirement:** Mobile applications must enforce a documented minimum OS version floor receiving
  vendor security updates (`MASVS-CODE-1`) and provide a server-controlled forced-update mechanism
  (`MASVS-CODE-2`) capable of gracefully blocking obsolete, vulnerable app versions from accessing
  backend APIs while directing users exclusively to official app distribution stores.
- **Security Objective:** Prevent exploited legacy mobile clients from remaining active indefinitely
  in the field after security patches ship.
- **Risk:** Unlike web apps, mobile binaries persist on user devices for months or years; without
  forced updates, critical cryptographic, auth, or SDK vulnerabilities stay exploitable.
- **Applicability:** All production Android and iOS applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm the backend API evaluates client version headers or signed attestation metadata (not
     easily spoofed UI flags alone) and returns a structured upgrade-required response (e.g.,
     HTTP `426 Upgrade Required`).
  2. Test a below-minimum client build verifying it halts sensitive API operations and links only to
     the official Google Play, Apple App Store, or managed enterprise store URL.
- **Expected Result:** Retired client versions are rejected server-side and prompted to update from
  an authoritative store with no bypass option.
- **Evidence:** Backend version-gate configuration, API `426` test log, and client UI capture.
- **Remediation:** Implement server-driven minimum-version checks with signed Play/App Store
  metadata, add an un-dismissible forced-update screen, and define sunset SLAs for old releases.
- **References:** OWASP MASVS v2.1.0 (`MASVS-CODE-1`, `MASVS-CODE-2`) — <https://mas.owasp.org/>;
  OWASP Mobile Top 10 (2024, `M8`) — <https://owasp.org/www-project-mobile-top-10/>

### MOB-APP-002 Mobile Third-Party SDK & Dependency Vulnerability Governance

- **Requirement:** Mobile apps must maintain a complete dependency and third-party SDK inventory
  (SBOM covering native libraries, Gradle/Maven, SwiftPM/CocoaPods, npm, or Dart packages), run
  automated SCA checks on every release build, and remediate or formally risk-accept known
  vulnerabilities before shipping (`MASVS-CODE-3`), eliminating abandoned or unauthorized SDKs.
- **Security Objective:** Prevent supply-chain compromise, vulnerable native C/C++ parser flaws, and
  unwanted SDK data exfiltration inside released binaries.
- **Risk:** Third-party mobile SDKs run inside the app's full OS privilege and sandbox boundary,
  inheriting access to user tokens, sensors, and local data.
- **Applicability:** All production mobile applications (native and cross-platform).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline logs verifying SCA runs against lockfiles and compiled artifacts (e.g.,
     native `.so`/`.xcframework` dependencies) with blocking gates on critical/high CVEs.
  2. Reconcile the generated SBOM against the approved SDK register, verifying each SDK has a
     business owner, version pin, and reviewed data-collection scope.
- **Expected Result:** Current SBOM and clean SCA scan exist for the latest release, with all open
  exceptions documented, time-bound, and owner-approved.
- **Evidence:** Release SBOM, CI SCA report, and approved third-party SDK inventory.
- **Remediation:** Upgrade or remove vulnerable/abandoned SDKs, enforce lockfile pinning and
  artifact checksum verification in CI, and establish periodic SDK security review gates.
- **References:** OWASP MASVS v2.1.0 (`MASVS-CODE-3`) — <https://mas.owasp.org/>; OWASP Mobile Top
  10 (2024, `M2`) — <https://owasp.org/www-project-mobile-top-10/>; NIST SP 800-218 v1.1 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### MOB-APP-003 Untrusted Input Validation, Output Encoding & Injection Defense

- **Requirement:** Mobile apps must validate and constrain all untrusted inputs — user entries,
  deep-link parameters, push payloads, QR codes, NFC tags, BLE adverts, and backend JSON responses —
  before parsing, querying local SQLite/Room/CoreData stores, rendering HTML/WebViews, or constructing
  outbound API paths (`MASVS-CODE-4`), using parameterized queries and strict type/length bounds.
- **Security Objective:** Prevent local SQL injection, XSS in embedded web contexts, path traversal,
  memory corruption in native code, and unsafe deserialization on mobile devices.
- **Risk:** Untrusted data entering via QR codes, push notifications, or compromised APIs can
  corrupt local databases, steal session tokens, or execute arbitrary script inside WebViews.
- **Applicability:** All production Android and iOS applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Run static analysis rules checking raw SQL concatenation, dynamic HTML/JS string building,
     `eval`/deserialization sinks, and unsafe file-path joins using external parameters.
  2. Fuzz deep-link queries, QR payloads, and form inputs on staging builds verifying graceful
     rejection without crashes, local query alteration, or script execution.
- **Expected Result:** All database operations are parameterized, external inputs match strict
  schemas, and negative input tests fail safely.
- **Evidence:** SAST query report and staging input-validation test results.
- **Remediation:** Replace concatenated SQL with bound parameters (Room/SQLite/CoreData), enforce
  schema validation at ingress boundaries, and sanitize or avoid rendering untrusted HTML.
- **References:** OWASP MASVS v2.1.0 (`MASVS-CODE-4`) — <https://mas.owasp.org/>; OWASP Mobile Top
  10 (2024, `M4`) — <https://owasp.org/www-project-mobile-top-10/>

### MOB-APP-004 Secure WebView Configuration & JavaScript Bridge Isolation

- **Requirement:** Embedded WebViews (`android.webkit.WebView` on Android; `WKWebView` on iOS,
  avoiding deprecated `UIWebView`) must disable JavaScript unless required, prohibit file-scheme
  and universal file URL access (`setAllowFileAccess(false)`, `setAllowFileAccessFromFileURLs(false)`),
  restrict navigation to explicit HTTPS allowlists, avoid exposing sensitive native methods via
  `addJavascriptInterface` / `WKScriptMessageHandler` to untrusted origins, and purge cookies/caches
  on logout.
- **Security Objective:** Prevent untrusted web content inside a mobile app from invoking native
  privileged APIs or reading local sandbox files.
- **Risk:** Overly permissive WebViews turn a single reflected XSS or hijacked third-party widget
  into arbitrary local file read or full native-code bridge invocation.
- **Applicability:** All Android and iOS apps embedding WebViews or hybrid web frameworks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect WebView setup code on Android (`WebSettings`) and iOS (`WKWebViewConfiguration`)
     confirming file access, mixed content, and debug inspection (`setWebContentsDebuggingEnabled`)
     are disabled in release builds.
  2. Audit every native JavaScript bridge handler verifying strict origin validation before
     executing actions and confirm non-allowlisted URLs open in the system browser instead.
- **Expected Result:** WebViews run least-privilege settings, block untrusted origins/schemes,
  expose zero sensitive bridges to third-party pages, and clear session state on logout.
- **Evidence:** Static code audit of WebView configurations and navigation-allowlist test log.
- **Remediation:** Migrate legacy `UIWebView` to `WKWebView`, disable file/universal access and
  mixed content, enforce HTTPS origin allowlists in navigation delegates, and minimize JS bridges.
- **References:** OWASP MASVS v2.1.0 (`MASVS-PLATFORM-2`) — <https://mas.owasp.org/>; OWASP
  MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>; Android Developers Security and Privacy
  Documentation — <https://developer.android.com/privacy-and-security>

### MOB-APP-005 Sensitive UI Protection, Tapjacking & Screenshot/App-Switcher Masking

- **Requirement:** Screens displaying credentials, OTPs, payment details, recovery phrases, or
  highly sensitive PII must mask or redact previews in the OS app-switcher snapshot (`FLAG_SECURE`
  on Android; privacy overlay view on iOS scene backgrounding), prevent UI redress/overlay attacks
  (`filterTouchesWhenObscured` / `hideOverlayWindows` on Android 12/API 31+), and disable keyboard
  autocorrect/learning on sensitive input fields (`MASVS-PLATFORM-3`).
- **Security Objective:** Protect sensitive on-screen information from shoulder-surfing snapshots,
  malicious overlay apps, and unintended OS recents thumbnails.
- **Risk:** Cached app-switcher screenshots persist unencrypted on disk, and malicious overlay apps
  can hijack taps to authorize fraudulent transfers or credential changes.
- **Applicability:** Financial, healthcare, enterprise admin, messaging, and auth-sensitive mobile
  apps.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Place sensitive screens in the background on Android and iOS test devices confirming the OS
     recents switcher shows a blank/blurred overlay rather than readable PII or balances.
  2. Confirm Android sensitive action buttons block obscured touch events and sensitive fields set
     secure/non-personalized keyboard hints (`inputType` / `autocorrectionType = .no`).
- **Expected Result:** Sensitive screens are masked in app switchers, obscured overlays cannot
  trigger critical actions, and screenshots are blocked where required by policy.
- **Evidence:** App-switcher verification screenshots (redacted) and Android overlay test output.
- **Remediation:** Apply `FLAG_SECURE` and `setHideOverlayWindows(true)` (API 31+) on sensitive
  Android activities; install a privacy cover view on iOS `sceneWillResignActive`.
- **References:** OWASP MASVS v2.1.0 (`MASVS-PLATFORM-3`) — <https://mas.owasp.org/>; Android
  Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>

### MOB-APP-006 Privacy Data Minimization, Consent & User Data Control

- **Requirement:** Mobile applications must minimize collection of sensitive user data and
  hardware/advertising identifiers (`MASVS-PRIVACY-1`, `MASVS-PRIVACY-2`), disclose accurate data
  collection and sharing practices inside both store labels (Play Data Safety / Apple Privacy
  Nutrition Labels) and in-app notices (`MASVS-PRIVACY-3`), and provide self-service controls for
  users to inspect, export, revoke consent for, or delete their account and data (`MASVS-PRIVACY-4`).
- **Security Objective:** Align technical app behavior with declared privacy promises and limit
  user tracking and unnecessary PII retention.
- **Risk:** Discrepancies between actual SDK telemetry and store privacy declarations erode user
  trust, violate app-store policies, and create statutory privacy exposure.
- **Applicability:** All consumer and enterprise mobile applications handling personal data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare observed outbound SDK/app telemetry (see `MOB-TESTING-006`) against published Google
     Play Data Safety declarations, Apple Privacy Labels, and in-app privacy notices.
  2. Exercise account-deletion, consent-withdrawal, and identifier-reset workflows confirming data
     is actually purged or stopped rather than merely hidden in UI.
- **Expected Result:** Observed collection matches public disclosures, non-essential identifiers
  are omitted, and in-app deletion/consent controls operate end-to-end.
- **Evidence:** Disclosure-to-traffic reconciliation table and account-deletion verification record.
- **Remediation:** Remove non-essential tracking SDKs, update store privacy declarations before
  every release modifying SDKs, and wire in-app deletion triggers to backend erasure workflows.
- **References:** OWASP MASVS v2.1.0 (`MASVS-PRIVACY-1`, `MASVS-PRIVACY-2`, `MASVS-PRIVACY-3`,
  `MASVS-PRIVACY-4`) — <https://mas.owasp.org/>; OWASP Mobile Top 10 (2024, `M6`) —
  <https://owasp.org/www-project-mobile-top-10/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-APP-001 | Supported Platform Floor & Forced App Update Mechanism | Required | `NOT-TESTED` | | | | |
| MOB-APP-002 | Mobile Third-Party SDK & Dependency Vulnerability Governance | Required | `NOT-TESTED` | | | | |
| MOB-APP-003 | Untrusted Input Validation, Output Encoding & Injection Defense | Required | `NOT-TESTED` | | | | |
| MOB-APP-004 | Secure WebView Configuration & JavaScript Bridge Isolation | Required | `NOT-TESTED` | | | | |
| MOB-APP-005 | Sensitive UI Protection, Tapjacking & Screenshot/App-Switcher Masking | Recommended | `NOT-TESTED` | | | | |
| MOB-APP-006 | Privacy Data Minimization, Consent & User Data Control | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the mobile apps, cross-platform
frameworks, WebViews, and third-party SDKs actually in scope, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- NIST SP 800-218 v1.1 — <https://csrc.nist.gov/pubs/sp/800/218/final> — US-GOV-PUBLIC-DOMAIN
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
