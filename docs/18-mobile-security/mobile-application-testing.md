# Mobile Application Testing Checklist

## Metadata

- **Checklist ID:** MOB-TESTING
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Security testing, penetration testing, QA verification, and CI/CD
  automated security pipelines for Android and iOS mobile applications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Verifying mobile security requires structured methodology separating **testing execution** from
**control requirements**. OWASP MASTG v2.0.0 organizes mobile testing into modular, atomic test
cases (`MASTG-TEST-XXXX`) linked through **MASWE** (`MASWE-XXXX`) weaknesses back to **MASVS**
v2.1.0 controls. Testing mobile applications safely also requires strict written authorization,
staging isolation, synthetic accounts, and reproducible static, dynamic, network, and privacy checks.

This checklist specifies verifiable mobile security testing controls aligned with OWASP MASTG
v2.0.0, OWASP MASWE, OWASP MASVS v2.1.0, and NIST SP 800-115.

## 2. Scope

**In scope**

- Written testing authorization and production isolation rules (`MOB-TESTING-001`)
- Automated static analysis (SAST) and mobile manifest scanning (`MOB-TESTING-002`)
- Dynamic analysis and MASTG v2.0.0 atomic test execution (`MOB-TESTING-003`)
- Network interception and TLS/pinning resilience testing (`MOB-TESTING-004`)
- Binary reverse-engineering and instrumentation resistance testing (`MOB-TESTING-005`)
- Pre-release privacy and third-party SDK traffic auditing (`MOB-TESTING-006`)

**Out of scope**

- Specific app security requirements being tested — see `MOB-ANDROID`, `MOB-IOS`, `MOB-APP`,
  `MOB-AUTH`, `MOB-STORAGE`, `MOB-IPC`, `MOB-NETWORK`, `MOB-CRYPTO`, and `MOB-RUNTIME`
- Server-side web/API penetration testing methodology — see
  [04 · Web Application Security](../04-web-application-security/index.md) and
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)

## 3. Applicability

- Controls `MOB-TESTING-001`, `MOB-TESTING-002`, `MOB-TESTING-003`, `MOB-TESTING-004`, and
  `MOB-TESTING-006` apply to all mobile app security assessments and release-assurance programs.
- Control `MOB-TESTING-005` applies to risk-tiered assessments evaluating `MASVS-RESILIENCE`
  controls on high-value or regulated mobile applications.

## 4. Prerequisites

- **Access required:** Written Rules of Engagement (RoE), dedicated staging APK/IPA builds (plus
  debuggable/unpinned test variant only when authorized for API testing, alongside final release
  artifact), synthetic QA accounts, and instrumented test devices.
- **Permissions:** Explicit authorization from app owners, backend API owners, and any third-party
  SaaS providers hosting in-scope endpoints.
- **Preparation:** Define exact app versions, package/bundle IDs, backend host allowlists, test
  windows, stop-conditions, and data-handling rules for captured evidence.
- **Authorisation:** Mandatory written approval prior to executing any active, dynamic, or
  reverse-engineering test against any mobile app or backend endpoint.

### Verification safety

- Never test production customer accounts, run aggressive fuzzing against live APIs, or violate
  third-party SDK/provider Terms of Service during assessments.

## 5. Security Checklist

### MOB-TESTING-001 Written Testing Authorization & Production Isolation Rules

- **Requirement:** Every manual or automated mobile security assessment, penetration test, or
  dynamic instrumentation exercise must operate under signed Rules of Engagement (RoE) specifying
  exact app identifiers, target environment (staging/UAT preferred; explicit exclusions for
  production APIs and third-party services), synthetic test credentials, emergency contacts, and
  evidence redaction/retention requirements before testing begins (`NIST SP 800-115`).
- **Security Objective:** Ensure mobile security testing is legally authorized, safe for live users
  and infrastructure, and free of unintended third-party data exposure.
- **Risk:** Unauthorized testing or probing live backends/third-party endpoints triggers service
  outages, legal liability, rate-limit bans, and accidental collection of real user PII.
- **Applicability:** All internal, third-party, and automated dynamic mobile security assessments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm a signed authorization/RoE document exists covering app package/bundle IDs, build
     versions, staging backend hosts, third-party exclusions, and testing dates.
  2. Verify testers use dedicated synthetic accounts and store captured proxy logs/screenshots in
     encrypted, retention-bound assessment storage with sensitive tokens redacted.
- **Expected Result:** Documented authorization precedes all testing, production systems are
  protected, and evidence handling adheres to strict confidentiality rules.
- **Evidence:** Signed RoE metadata reference and assessment test-account confirmation.
- **Remediation:** Pause testing immediately until signed authorization is obtained and isolate
  dynamic testing onto dedicated staging builds and backends.
- **References:** NIST SP 800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final>; OWASP MASTG
  v2.0.0 — <https://mas.owasp.org/MASTG/>

### MOB-TESTING-002 Automated Static Analysis (SAST) & Mobile Manifest Scanning

- **Requirement:** Mobile CI/CD pipelines and security assessments must run automated static
  analysis covering source code (Kotlin/Java/Swift/Obj-C/Dart/JS/C++) **and** compiled release
  artifacts (`APK`/`AAB`/`IPA`), inspecting merged manifests, entitlements, `Info.plist`,
  `network_security_config.xml`, Privacy Manifests, hardcoded secrets, crypto misuse, and
  dependency CVEs (e.g., mapping findings to `MASWE` weakness IDs) on every major release.
- **Security Objective:** Catch common mobile misconfigurations, insecure API calls, and vulnerable
  dependencies continuously before binaries reach testers or app stores.
- **Risk:** Relying solely on annual manual tests leaves critical manifest, secret, or dependency
  regressions shipping unchecked across frequent weekly mobile release cycles.
- **Applicability:** All actively maintained Android and iOS application repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD workflows verifying SAST, secret scanning, SCA, and compiled-artifact scanning
     (e.g., MobSF/Android Lint/Xcode static analyzer/Semgrep mobile rules) execute automatically on
     release branches.
  2. Confirm findings are triaged against defined severity SLAs with blocking gates preventing
     unresolved critical flaws from releasing.
- **Expected Result:** Automated source and compiled-artifact static scans run on every release,
  with tracked remediation and exception approvals.
- **Evidence:** Recent CI static-scan report and severity-gate policy configuration.
- **Remediation:** Add mobile-specific SAST, secret, and artifact-manifest checks into CI/CD and
  baseline legacy warnings while failing builds on new high/critical issues.
- **References:** OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>; OWASP MASWE —
  <https://mas.owasp.org/MASWE/>; NIST SP 800-218 v1.1 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### MOB-TESTING-003 Dynamic Analysis & MASTG v2.0.0 Test-Case Verification

- **Requirement:** Major mobile releases and risk-significant changes must undergo dynamic runtime
  testing mapped to **OWASP MASTG v2.0.0** atomic test cases (`MASTG-TEST-XXXX`) across real or
  representative Android and iOS devices — inspecting runtime local storage, logs, Keystore/Keychain
  usage, IPC invocation, WebView behavior, biometric binding, and session teardown rather than
  relying on static code review alone.
- **Security Objective:** Validate that compiled runtime behavior matches intended design controls
  across actual OS API levels and device configurations.
- **Risk:** Static scans miss runtime-constructed secrets, dynamic SDK behavior, third-party
  library writes, and OS-version-specific sandbox or backup leaks.
- **Applicability:** All production Android and iOS applications prior to major releases or after
  security-critical architecture changes.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the assessment test plan confirming traceability from in-scope `MASVS v2.1.0` controls
     through `MASWE` weaknesses to executed `MASTG v2.0.0` atomic tests on both Android and iOS.
  2. Verify test evidence records exact app version, OS version/API level, device model, observed
     output, and reproducible remediation steps for every finding.
- **Expected Result:** Structured dynamic testing covers all in-scope MASVS categories with
  reproducible evidence across both platforms and relevant OS versions.
- **Evidence:** Completed MASTG v2.0.0 test matrix, finding log, and retest verification records.
- **Remediation:** Establish release-triggered mobile pentest/QA dynamic verification mapped to
  MASTG v2.0.0 and track closed findings through targeted retesting.
- **References:** OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>; OWASP MASWE —
  <https://mas.owasp.org/MASWE/>; OWASP MASVS v2.1.0 — <https://mas.owasp.org/>

### MOB-TESTING-004 Network Interception & TLS/Pinning Resilience Verification

- **Requirement:** Security testing must verify mobile network behavior under an authorized
  interception proxy (e.g., Burp/mitmproxy) on staging builds across **both** an unpinned/debug
  configuration (to inspect API auth, headers, query strings, and tokens) **and** the actual
  release build (to confirm cleartext blocking, system-CA-only trust, rejection of invalid/expired
  certificates, and SPKI pinning enforcement where implemented).
- **Security Objective:** Confirm production transport protections actually defeat active
  interception while validating backend API controls independently via authorized proxy testing.
- **Risk:** Testing only a debug build misses broken release pinning or leftover proxy overrides,
  while testing only a pinned build leaves backend API vulnerabilities unexamined.
- **Applicability:** All networked Android and iOS applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Test the actual release build with a user-installed test CA, expired certificate, and wrong
     hostname on staging endpoints confirming connections fail closed with zero sensitive leakage.
  2. Using an authorized QA proxy profile, verify HTTPS API calls carry no tokens/PII in URLs,
     enforce proper `Cache-Control`, and pass negative authorization/replay checks.
- **Expected Result:** Release builds reject untrusted/invalid TLS certificates and user CAs as
  designed, and proxied API tests confirm clean transport hygiene.
- **Evidence:** Release TLS-failure capture and redacted staging proxy test summary.
- **Remediation:** Fix any certificate-validation bypasses, strip debug trust configs from release,
  and re-run both unpinned API testing and release TLS verification before launch.
- **References:** OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>; OWASP MASVS v2.1.0
  (`MASVS-NETWORK-1`, `MASVS-NETWORK-2`) — <https://mas.owasp.org/>

### MOB-TESTING-005 Binary Reverse-Engineering & Instrumentation Resistance Testing

- **Requirement:** For applications claiming `MASVS-RESILIENCE` protections, assessments must test
  the **actual obfuscated release binary** (never an unminified debug build) using static
  decompilation (`jadx`, `ghidra`, `nm`/`otool`) and dynamic instrumentation (`Frida`, `lldb`) on
  an isolated rooted/jailbroken QA device to verify obfuscation effectiveness, secret absence,
  attestation enforcement, and tamper/debugger detection behavior.
- **Security Objective:** Measure real-world attacker effort against compiled release protections
  and expose brittle client-only checks that fail trivially under reverse engineering.
- **Risk:** Evaluating resilience on design documents or debug builds leaves unstripped symbols,
  hardcoded secrets, or single-line boolean gates undiscovered until real attackers exploit them.
- **Applicability:** High-assurance, banking, fintech, gaming, and enterprise apps claiming
  `MASVS-RESILIENCE` coverage.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Decompile/disassemble the release APK/AAB/IPA verifying absence of secrets, meaningful symbol
     stripping, and expected R8/obfuscation coverage.
  2. Attempt controlled benign runtime hooks on staging (e.g., tampering with a local check or
     re-signing the package) documenting time-to-bypass and whether server-side attestation caught
     the modified client.
- **Expected Result:** Release binaries resist trivial static secret extraction and single-point
  bypass, and backend controls catch tampered clients reliably.
- **Evidence:** Static binary inspection report and authorized instrumentation test narrative.
- **Remediation:** Move trusted decisions server-side, enable missing stripping/obfuscation flags,
  and strengthen Play Integrity / App Attest backend verification.
- **References:** OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>; OWASP MASVS v2.1.0
  (`MASVS-RESILIENCE-1`–`4`) — <https://mas.owasp.org/>; NIST SP 800-101 Rev. 1 (reference) —
  <https://csrc.nist.gov/pubs/sp/800/101/r1/final>

### MOB-TESTING-006 Pre-Release Privacy & Third-Party SDK Traffic Auditing

- **Requirement:** Before shipping major mobile releases or onboarding/upgrading third-party SDKs,
  teams must capture outbound network traffic and OS permission accesses on a clean staging device
  **before and after** user consent/login to confirm no hidden analytics, advertising IDs, device
  fingerprints, or PII transmit unexpectedly and that all observed data flows match Play Data Safety
  and Apple Privacy Label / `PrivacyInfo.xcprivacy` disclosures (`MASVS-PRIVACY-1`–`3`).
- **Security Objective:** Detect undocumented third-party SDK data collection and pre-consent
  tracking regressions before reaching public app stores.
- **Risk:** Updated SDKs frequently introduce new telemetry domains or identifier collection that
  violate store declarations, user consent choices, and privacy regulations.
- **Applicability:** All consumer and enterprise Android and iOS applications embedding external
  SDKs or processing personal data.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Launch a clean-install staging build before accepting consent/ATT prompts and record all
     outbound DNS/HTTPS destinations, verifying zero tracking/ad beacons fire prior to opt-in.
  2. Reconcile every observed domain and payload data category against Apple Privacy Manifests,
     App Store Privacy Labels, and Google Play Data Safety declarations.
- **Expected Result:** Zero pre-consent tracking traffic occurs, and every observed outbound data
  category is accurately disclosed and minimized.
- **Evidence:** Clean-install pre/post-consent traffic inventory and disclosure reconciliation log.
- **Remediation:** Configure SDKs to defer initialization until explicit consent, remove redundant
  trackers, and update Privacy Manifests and store declarations before release submission.
- **References:** OWASP MASVS v2.1.0 (`MASVS-PRIVACY-1`, `MASVS-PRIVACY-2`, `MASVS-PRIVACY-3`) —
  <https://mas.owasp.org/>; OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-TESTING-001 | Written Testing Authorization & Production Isolation Rules | Required | `NOT-TESTED` | | | | |
| MOB-TESTING-002 | Automated Static Analysis (SAST) & Mobile Manifest Scanning | Required | `NOT-TESTED` | | | | |
| MOB-TESTING-003 | Dynamic Analysis & MASTG v2.0.0 Test-Case Verification | Required | `NOT-TESTED` | | | | |
| MOB-TESTING-004 | Network Interception & TLS/Pinning Resilience Verification | Required | `NOT-TESTED` | | | | |
| MOB-TESTING-005 | Binary Reverse-Engineering & Instrumentation Resistance Testing | Recommended | `NOT-TESTED` | | | | |
| MOB-TESTING-006 | Pre-Release Privacy & Third-Party SDK Traffic Auditing | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the mobile test scopes, MASTG
v2.0.0 test cases, build variants, and third-party SDKs actually tested, and those excluded.

## 7. References

- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- OWASP MASWE — <https://mas.owasp.org/MASWE/> — CC-BY-SA-4.0
- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218 v1.1 — <https://csrc.nist.gov/pubs/sp/800/218/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-101 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/101/r1/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
