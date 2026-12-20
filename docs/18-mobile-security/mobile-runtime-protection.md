# Mobile Runtime Protection Checklist

## Metadata

- **Checklist ID:** MOB-RUNTIME
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** High-assurance Android and iOS mobile applications requiring
  platform attestation, anti-tampering, reverse-engineering resistance, or runtime integrity
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mobile applications execute inside hostile or untrusted user-controlled environments where attackers
can root/jailbreak devices, repackage APKs/IPAs, attach debuggers, inject Frida/Objection hooks, or
inspect compiled binaries statically. OWASP MASVS v2.1.0 explicitly separates these
**defense-in-depth** resilience controls (`MASVS-RESILIENCE-1` through `MASVS-RESILIENCE-4`) from
baseline functional security — they raise attacker cost and supply risk telemetry, but never
replace backend authorization or cryptographic correctness.

This checklist specifies verifiable runtime protection and attestation controls aligned with OWASP
MASVS v2.1.0, Google Play Integrity API, Apple App Attest, and Android/iOS platform integrity
APIs.

## 2. Scope

**In scope**

- Server-verified platform and app integrity attestation (`MOB-RUNTIME-001`)
- Root, jailbreak, and compromised environment risk signals (`MOB-RUNTIME-002`)
- Anti-tampering and binary/signature integrity checks (`MOB-RUNTIME-003`)
- Anti-static analysis, symbol stripping, and code obfuscation (`MOB-RUNTIME-004`)
- Anti-dynamic analysis, debugger, and hooking detection (`MOB-RUNTIME-005`)
- Runtime file and local asset integrity verification (`MOB-RUNTIME-006`)

**Out of scope**

- App store signing keys and CI/CD build hardening — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- Server-side authorization and token verification — see
  [Mobile Authentication](mobile-authentication.md) (`MOB-AUTH`)
- Enterprise MDM compliance enforcement — see
  [Mobile Device Management](mobile-device-management.md) (`MOB-MDM`)

## 3. Applicability

- Control `MOB-RUNTIME-001` applies to banking, payments, enterprise B2E, gaming anti-cheat, and
  high-value mobile apps needing verified client/device integrity.
- Controls `MOB-RUNTIME-002`, `MOB-RUNTIME-003`, `MOB-RUNTIME-004`, and `MOB-RUNTIME-006` are
  `Recommended` defense-in-depth measures prioritized by application risk tier.
- Control `MOB-RUNTIME-005` applies as an `Advanced` control for regulated financial, DRM, or
  high-threat mobile applications.

## 4. Prerequisites

- **Access required:** Read-only access to release build scripts (R8/ProGuard, Swift stripping,
  obfuscator configs), Play Integrity / App Attest server verifiers, and risk-engine policies.
- **Permissions:** Auditor access to staging builds, non-production attestation credentials, and
  authorized QA test devices.
- **Preparation:** Classify which operations require hard-fail blocking vs risk-scored step-up or
  server-side telemetry logging (avoid brittle false positives locking out legitimate users).
- **Authorisation:** Tampering and hooking resilience tests require written approval on isolated
  QA devices and staging backends.

### Verification safety

- Never disable backend attestation checks in production or execute anti-debug bypass testing
  against live customer fraud engines.

## 5. Security Checklist

### MOB-RUNTIME-001 Server-Verified Platform & App Integrity Attestation

- **Requirement:** High-assurance mobile apps must integrate OS-backed cryptographic attestation —
  **Google Play Integrity API** on Android (devices with Google Play Services) and **Apple App
  Attest / DeviceCheck** on iOS (`iOS 14+`) — validating attestation tokens, single-use server
  nonces/challenges, app signing digest, and device integrity verdicts exclusively **server-side**
  (`MASVS-RESILIENCE-1`). Client-side attestation booleans alone must never be trusted.
- **Security Objective:** Detect repackaged apps, unauthorized emulators, and compromised OS
  environments using hardware-backed vendor attestation before granting high-risk API access.
- **Risk:** Client-side integrity flags are trivially hooked; without server-verified attestation
  with fresh nonces, attackers replay valid verdicts or run automated scripts from emulators.
- **Applicability:** High-value, financial, ticketing, enterprise, and abuse-sensitive Android and
  iOS apps (note: Play Integrity requires Google Play Services; document fallback for non-GMS
  Android distributions).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review backend attestation verifier code confirming server-generated single-use nonces,
     cryptographic signature verification against Google/Apple roots, package/bundle ID pinning,
     and request-hash binding (App Attest server assertion validation).
  2. Replay a previously captured attestation token or submit a token from an unsigned/re-signed
     QA build to staging, verifying server rejection or risk-score escalation.
- **Expected Result:** Backend validates fresh, non-replayed, cryptographically signed Play
  Integrity / App Attest verdicts tied to the authentic app identity.
- **Evidence:** Backend verifier code review and staging replay/tampered-build rejection logs.
- **Remediation:** Move all verdict parsing server-side, bind verdicts to single-use server
  challenges and sensitive request hashes, and apply tiered actions (block vs step-up vs alert).
- **References:** Google Play Integrity API Documentation —
  <https://developer.android.com/google/play/integrity>; Apple DeviceCheck — Establishing Your App's
  Integrity — <https://developer.apple.com/documentation/DeviceCheck/establishing-your-app-s-integrity>;
  Apple DeviceCheck — Validating Apps That Connect to Your Server —
  <https://developer.apple.com/documentation/DeviceCheck/validating-apps-that-connect-to-your-server>;
  OWASP MASVS v2.1.0 (`MASVS-RESILIENCE-1`) — <https://mas.owasp.org/>

### MOB-RUNTIME-002 Root, Jailbreak & Compromised Environment Risk Signals

- **Requirement:** Risk-sensitive mobile apps should evaluate multiple local platform-integrity
  signals (rooted/jailbroken filesystem indicators, unlocked bootloader, test-keys builds, suspicious
  OS writeability, and emulator artifacts) as **supporting telemetry** alongside server-side
  attestation (`MOB-RUNTIME-001`), enforcing a documented risk-tiered response (warn, degrade
  high-risk features, require step-up, or block regulated sessions) with defined false-positive
  support paths (`MASVS-RESILIENCE-1`).
- **Security Objective:** Raise the effort required to run sensitive corporate or financial sessions
  on compromised devices where the OS sandbox is disabled.
- **Risk:** Compromised devices allow privileged processes to read app private files, dump runtime
  memory, and bypass OS keystore protections.
- **Applicability:** Financial, healthcare, enterprise B2E, and regulated mobile applications
  (`Recommended` defense-in-depth — always pair with server-side controls).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review integrity-signal logic confirming checks are distributed, combined with backend
     attestation where available, and do not hard-crash unexpectedly without clear user guidance.
  2. Launch a staging build on a rooted/jailbroken QA device and a clean device, verifying expected
     risk telemetry, warning, or policy block fires accurately without false positives.
- **Expected Result:** Multi-signal compromise checks accurately differentiate clean vs compromised
  test environments and enforce documented risk policy.
- **Evidence:** Policy matrix and clean vs rooted/jailbroken staging test records.
- **Remediation:** Combine server attestation verdicts with local checks, avoid single-string naive
  file checks alone, and ensure telemetry feeds fraud/SOC monitoring.
- **References:** OWASP MASVS v2.1.0 (`MASVS-RESILIENCE-1`) — <https://mas.owasp.org/>; OWASP
  MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>

### MOB-RUNTIME-003 Anti-Tampering & Binary/Signature Integrity Checks

- **Requirement:** Production mobile apps handling high-risk operations should verify at runtime
  that the running binary's signing certificate digest, package/bundle ID, installer source, and
  critical DEX/library/Mach-O segments match expected release values (`MASVS-RESILIENCE-2`),
  reporting anomalies to backend telemetry and halting sensitive operations if unauthorized
  repackaging or code modification is detected.
- **Security Objective:** Detect and deter attackers from modifying app logic (e.g., removing TLS
  pinning or payment checks) and redistributing trojanized clones.
- **Risk:** Repackaged mobile binaries circulated outside official app stores harvest credentials
  and defraud end users while damaging brand trust.
- **Applicability:** High-risk consumer, banking, brand-sensitive, and enterprise mobile apps.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Modify a harmless string or resource in a staging APK/IPA, re-sign it with a QA debug key, and
     execute core workflows verifying detection triggers telemetry/refusal as designed.
  2. Confirm release signing certificate digests are verified cleanly across legitimate Google
     Play App Signing vs direct enterprise distribution channels.
- **Expected Result:** Repackaged/re-signed QA binaries fail integrity verification and emit
  expected tamper signals without disrupting legitimate store-distributed builds.
- **Evidence:** Re-signed build test log and backend tamper-event telemetry capture.
- **Remediation:** Implement runtime signing-certificate and critical-section checksum checks
  backed by Play Integrity / App Attest server verification and non-trivial response paths.
- **References:** OWASP MASVS v2.1.0 (`MASVS-RESILIENCE-2`) — <https://mas.owasp.org/>; OWASP
  Mobile Top 10 (2024, `M7`) — <https://owasp.org/www-project-mobile-top-10/>

### MOB-RUNTIME-004 Anti-Static Analysis, Symbol Stripping & Code Obfuscation

- **Requirement:** Release mobile builds must enable code shrinking, minification, and obfuscation
  for Java/Kotlin bytecode (`R8` with `minifyEnabled = true` and `shrinkResources = true` on
  Android), strip debug symbols and dead code from native C/C++/Swift/Objective-C binaries
  (`STRIP_INSTALLED_PRODUCTS`, `DEPLOYMENT_POSTPROCESSING` on iOS; `strip` on NDK `.so` files),
  and securely archive mapping/dSYM files **outside** the distributed binary for server-side crash
  symbolication (`MASVS-RESILIENCE-3`).
- **Security Objective:** Increase reverse-engineering effort and prevent release binaries from
  handing attackers readable class names, method signatures, internal comments, and debug symbols.
- **Risk:** Unobfuscated APKs and unstripped binaries let attackers decompile business logic,
  internal API schemas, and security checks cleanly within minutes using `jadx` or `Hopper`.
- **Applicability:** All production Android and iOS applications (`Recommended` baseline;
  commercial obfuscators for high-threat apps).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Decompile the release APK with `jadx` (or inspect `.dex` class names) and run `nm`/`file` on
     embedded `.so` and iOS Mach-O binaries confirming symbols are stripped and class/method names
     are obfuscated (beyond documented reflection/serialization keep rules).
  2. Verify `mapping.txt` / `.dSYM` files are excluded from the APK/IPA artifact and uploaded
     privately to internal crash-symbolication storage.
- **Expected Result:** Release binaries are obfuscated and symbol-stripped, with mapping/dSYM
  files retained exclusively in access-controlled private storage.
- **Evidence:** Decompilation summary excerpt, `nm`/symbol check output, and CI config audit.
- **Remediation:** Enable R8 minification/obfuscation with narrow keep rules, turn on Xcode symbol
  stripping, remove debug symbols from release artifacts, and protect mapping archives in CI.
- **References:** OWASP MASVS v2.1.0 (`MASVS-RESILIENCE-3`) — <https://mas.owasp.org/>; OWASP
  Mobile Top 10 (2024, `M7`) — <https://owasp.org/www-project-mobile-top-10/>

### MOB-RUNTIME-005 Anti-Dynamic Analysis, Debugger & Hooking Detection

- **Requirement:** High-threat mobile applications should implement resilient anti-dynamic analysis
  defenses detecting attached debuggers (`ptrace` / `PT_DENY_ATTACH` on iOS, `Debug.isDebuggerConnected`
  and `TracerPid` inspection on Android), dynamic instrumentation frameworks (e.g., Frida/Objection
  artifacts, suspicious memory maps, hooked trampolines), and unexpected runtime library injection,
  evaluating detections via non-obvious, server-correlated responses rather than a single
  easy-to-patch `exit()` function (`MASVS-RESILIENCE-4`).
- **Security Objective:** Slow down interactive runtime hooking, memory dumping, and automated
  protocol reverse engineering against high-value mobile targets.
- **Risk:** Without runtime instrumentation awareness, attackers hook authentication, crypto, and
  pinning methods cleanly during live execution to bypass client defenses.
- **Applicability:** High-assurance banking, fintech, DRM, and anti-fraud mobile apps (`Advanced`
  control; balance carefully against debugging/accessibility/supportability).
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attach a debugger (`lldb`/`gdb`) and a benign Frida QA probe to a staging release-like build
     on an isolated test device verifying detection fires and emits server-side telemetry or halts
     the protected transaction.
  2. Confirm detection does not rely solely on one trivially named exported boolean function and
     does not break accessibility services or normal production users.
- **Expected Result:** Debugger and hooking probes are detected accurately with resilient response
  handling and zero false-positive impact on normal users.
- **Evidence:** Authorized dynamic-analysis QA test record and telemetry verification.
- **Remediation:** Deploy layered anti-debug/anti-hook checks in native code where justified by
  threat model, pair with server-side anomaly detection, and test accessibility compatibility.
- **References:** OWASP MASVS v2.1.0 (`MASVS-RESILIENCE-4`) — <https://mas.owasp.org/>; OWASP
  MASTG v2.0.0 — <https://mas.owasp.org/MASTG/>

### MOB-RUNTIME-006 Runtime File & Local Asset Integrity Verification

- **Requirement:** Mobile applications loading dynamic local assets, offline configuration bundles,
  JavaScript/Flutter/React Native code-push bundles, or security-critical data files must verify
  cryptographic signatures or SHA-256 hashes before execution or parsing — using OS primitives such
  as Android 15/API 35+ `FileIntegrityManager` (`fs-verity`) where supported — and refuse to load
  tampered or unverified dynamic payloads.
- **Security Objective:** Prevent local asset poisoning, unauthorized OTA/code-push replacement,
  and offline configuration tampering on disk.
- **Risk:** Unsigned dynamic bundles downloaded over weak caches or writable directories allow
  attackers to inject arbitrary application logic while bypassing app-store code signing.
- **Applicability:** Hybrid apps using OTA JS/asset bundles (subject to store policies), offline
  ML/config loaders, and apps handling tamper-sensitive local files.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review code loading dynamic scripts, configs, ML models, or OTA bundles verifying asymmetric
     signature verification precedes execution (and respects app-store dynamic-code rules).
  2. Flip a single byte in a staged local asset/bundle file verifying the app detects the mismatch,
     refuses to load it, and falls back safely or re-downloads verified content.
- **Expected Result:** Every dynamically loaded local asset or bundle is cryptographically verified
  before use; tampered files are rejected safely.
- **Evidence:** Signature-verification code review and negative tampered-asset QA test log.
- **Remediation:** Sign OTA/dynamic bundles offline using CI-isolated private keys, embed only the
  verification public key in the app, and adopt `FileIntegrityManager` on Android API 35+ where apt.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; OWASP MASVS v2.1.0 (`MASVS-RESILIENCE-2`)
  — <https://mas.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-RUNTIME-001 | Server-Verified Platform & App Integrity Attestation | Required | `NOT-TESTED` | | | | |
| MOB-RUNTIME-002 | Root, Jailbreak & Compromised Environment Risk Signals | Recommended | `NOT-TESTED` | | | | |
| MOB-RUNTIME-003 | Anti-Tampering & Binary/Signature Integrity Checks | Recommended | `NOT-TESTED` | | | | |
| MOB-RUNTIME-004 | Anti-Static Analysis, Symbol Stripping & Code Obfuscation | Recommended | `NOT-TESTED` | | | | |
| MOB-RUNTIME-005 | Anti-Dynamic Analysis, Debugger & Hooking Detection | Advanced | `NOT-TESTED` | | | | |
| MOB-RUNTIME-006 | Runtime File & Local Asset Integrity Verification | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the runtime attestation APIs,
anti-tamper layers, obfuscation configs, and risk tiers actually in scope, and those excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP MASTG v2.0.0 — <https://mas.owasp.org/MASTG/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- Google Play Integrity API Documentation — <https://developer.android.com/google/play/integrity>
  — ANDROID-PROPRIETARY
- Apple DeviceCheck — Establishing Your App's Integrity —
  <https://developer.apple.com/documentation/DeviceCheck/establishing-your-app-s-integrity> —
  APPLE-PROPRIETARY
- Apple DeviceCheck — Validating Apps That Connect to Your Server —
  <https://developer.apple.com/documentation/DeviceCheck/validating-apps-that-connect-to-your-server>
  — APPLE-PROPRIETARY
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
