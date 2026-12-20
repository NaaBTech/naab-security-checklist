# Mobile Cryptography Checklist

## Metadata

- **Checklist ID:** MOB-CRYPTO
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Native, hybrid, and cross-platform Android and iOS applications
  performing encryption, signing, hashing, random generation, key derivation, or key storage
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mobile binaries ship straight to end users' devices, where static analysis and reverse engineering
readily expose hardcoded keys, deprecated algorithms (ECB, DES, MD5, SHA-1), reused IVs, weak
PRNGs, or broken key derivation. Unlike server backends where keys stay behind HSMs and network
perimeters, mobile cryptography must rely strictly on proven platform libraries and non-exportable
hardware keystores.

This checklist specifies verifiable mobile cryptography controls aligned with OWASP MASVS v2.1.0
(`MASVS-CRYPTO-1`, `MASVS-CRYPTO-2`), NIST SP 800-57, SP 800-90A, SP 800-131A, and SP 800-132.

## 2. Scope

**In scope**

- Approved cryptographic algorithms and authenticated encryption (`MOB-CRYPTO-001`)
- Elimination of hardcoded keys and embedded secrets (`MOB-CRYPTO-002`)
- Hardware-backed key generation, storage, and non-exportability (`MOB-CRYPTO-003`)
- Cryptographically secure pseudo-random number generation (`MOB-CRYPTO-004`)
- Password-based key derivation and salt management (`MOB-CRYPTO-005`)
- Key lifecycle, purpose binding, and rotation readiness (`MOB-CRYPTO-006`)

**Out of scope**

- Enterprise KMS/HSM governance and CA infrastructure — see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)
- TLS transport cipher policies — see
  [Mobile Network Communication](mobile-network-communication.md) (`MOB-NETWORK`)
- Plaintext local storage and backups — see
  [Mobile Data Storage](mobile-data-storage.md) (`MOB-STORAGE`)

## 3. Applicability

- Controls `MOB-CRYPTO-001` through `MOB-CRYPTO-005` apply to all Android and iOS applications
  performing cryptographic operations or protecting local/in-transit payloads.
- Control `MOB-CRYPTO-006` applies to apps managing long-lived local encryption keys, signing keys,
  or cryptographic protocols with multi-year lifetimes.

## 4. Prerequisites

- **Access required:** Read-only access to mobile source code, native C/C++ crypto modules, Gradle/
  SwiftPM dependency lists, and compiled release binaries for static secret scanning.
- **Permissions:** Auditor read access to crypto wrapper APIs, SAST/secret-scanning outputs, and
  key-generation parameters.
- **Preparation:** Inventory every cryptographic algorithm, mode, key size, storage location, and
  third-party crypto library used in the mobile app.
- **Authorisation:** Static inspection of source and release artifacts requires owner approval.

### Verification safety

- Never extract, log, or transmit real production signing keys or user encryption keys during
  cryptographic reviews.

## 5. Security Checklist

### MOB-CRYPTO-001 Modern Approved Cryptographic Algorithms & Authenticated Encryption

- **Requirement:** Mobile applications must use only vetted, platform-provided cryptographic
  libraries and current approved algorithms — e.g., **AES-256-GCM** (or ChaCha20-Poly1305) for
  authenticated symmetric encryption with unique per-message nonces/IVs, **RSA-2048+** (OAEP/PSS)
  or **ECDSA/ECDH P-256+** / **Ed25519**, and **SHA-256/SHA-384/SHA-512** — rejecting custom
  "rolled-own" ciphers, `DES`/`3DES`/`RC4`, `AES-ECB`, unauthenticated `CBC` without HMAC, `MD5`,
  and `SHA-1` for security purposes (`MASVS-CRYPTO-1`, `NIST SP 800-131A`).
- **Security Objective:** Preserve confidentiality, integrity, and authenticity of protected mobile
  data against offline cryptanalysis, padding-oracle attacks, and tampering.
- **Risk:** Broken algorithms, ECB block leakage, or reused GCM nonces completely defeat encryption
  and enable plaintext recovery or forged ciphertexts.
- **Applicability:** All production Android and iOS applications using cryptography.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run SAST/grep rules across app source and bundled native code flagging `ECB`, `DES`, `RC4`,
     `MD5`, `SHA1`, `PKCS1Padding`, static IVs, and custom cipher implementations.
  2. Verify every symmetric encryption site uses AEAD (`AES/GCM/NoPadding`, `CryptoKit` `AES.GCM`
     or `ChaChaPoly`) with freshly generated nonces per encryption operation.
- **Expected Result:** Zero deprecated algorithms, zero custom crypto, and authenticated encryption
  with unique nonces across all cryptographic call sites.
- **Evidence:** SAST cryptographic rule scan output and manual review of crypto utility classes.
- **Remediation:** Replace legacy algorithms with platform AEAD (`AES-GCM`/`ChaChaPoly`), modern
  elliptic-curve primitives (`CryptoKit`, `Jetpack`/`AndroidKeyStore`), and `SHA-256+`.
- **References:** OWASP MASVS v2.1.0 (`MASVS-CRYPTO-1`) — <https://mas.owasp.org/>; NIST SP
  800-131A Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>; OWASP Mobile Top 10 (2024,
  `M10`) — <https://owasp.org/www-project-mobile-top-10/>

### MOB-CRYPTO-002 Elimination of Hardcoded Cryptographic Keys & Embedded Secrets

- **Requirement:** Mobile source code, resource files, `BuildConfig`, `Info.plist`, native `.so`
  libraries, and compiled binaries must contain **zero** hardcoded symmetric keys, private signing
  keys, static salts/IVs, database passphrases, or privileged cloud/backend API secrets
  (`MASVS-CRYPTO-2`, `M1`). Required external service access must be brokered via backend APIs
  using short-lived per-user credentials.
- **Security Objective:** Prevent credential extraction through trivial APK/IPA decompilation,
  string dumping, or dynamic memory inspection.
- **Risk:** Every secret shipped inside a mobile binary — even XOR'd, Base64'd, or hidden in C++
  NDK libraries — is effectively public to any user who downloads the app.
- **Applicability:** All production Android and iOS applications and bundled SDKs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run automated secret scanners (e.g., Gitleaks/TruffleHog rules plus binary string extraction)
     against source history, `assets/`, `res/`, `Info.plist`, and compiled release APK/IPA bundles.
  2. Review any unavoidable public identifiers (e.g., Firebase project IDs or Maps keys) confirming
     they are strictly restricted server-side by package name, SHA-256 signing cert, or bundle ID.
- **Expected Result:** No private cryptographic keys, static encryption keys, or unrestricted API
  secrets appear anywhere in source code or compiled release artifacts.
- **Evidence:** Secret-scanning CI report and binary-inspection confirmation for public SDK keys.
- **Remediation:** Rotate exposed secrets immediately, proxy privileged API calls through owned
  backends, generate unique keys per device/install, and restrict public SDK keys by app signature.
- **References:** OWASP MASVS v2.1.0 (`MASVS-CRYPTO-2`) — <https://mas.owasp.org/>; OWASP Mobile
  Top 10 (2024, `M1`, `M10`) — <https://owasp.org/www-project-mobile-top-10/>

### MOB-CRYPTO-003 Hardware-Backed Key Generation, Storage & Non-Exportability

- **Requirement:** Device-local symmetric and asymmetric keys protecting credentials, sessions, or
  sensitive records must be generated directly inside hardware-backed keystores (`Android Keystore`
  TEE/StrongBox; `iOS Secure Enclave` / Keychain), marked non-exportable, and configured without
  unencrypted disk export or permissive fallback to software-only plaintext storage. On Android
  16/API 36+, cross-app key sharing must use the official Key Sharing API rather than raw export.
- **Security Objective:** Prevent raw key material from ever entering extractable app storage or
  leaving the device's trusted execution environment.
- **Risk:** Software-exported keys can be dumped from memory or backups and cloned off-device to
  decrypt stolen stores or forge device-bound signatures.
- **Applicability:** All Android and iOS apps generating device-bound cryptographic keys.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect Android `KeyGenParameterSpec` (`AndroidKeyStore`, `isStrongBoxBacked` where hardware
     exists, explicit `PURPOSE_*`) and iOS `SecKeyCreateRandomKey` (`kSecAttrTokenIDSecureEnclave`,
     `kSecAttrIsPermanent`).
  2. Verify no code writes raw private key bytes (`getEncoded()` / `SecKeyCopyExternalRepresentation`)
     to files, logs, preferences, or remote telemetry.
- **Expected Result:** Sensitive keys originate and remain inside TEE/StrongBox or Secure Enclave
  with strict non-exportability and documented purpose flags.
- **Evidence:** Key-generation code review excerpts and hardware-backing verification log.
- **Remediation:** Move key generation into `AndroidKeyStore` / Secure Enclave, remove raw key
  export calls, and handle StrongBox unavailability cleanly via TEE fallback rather than software.
- **References:** Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; AOSP Platform Security Documentation —
  <https://source.android.com/docs/security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-CRYPTO-004 Cryptographically Secure Pseudo-Random Number Generation

- **Requirement:** All cryptographic keys, nonces, IVs, salts, OAuth `state`/`code_verifier` values,
  and session tokens generated on mobile devices must use OS CSPRNGs (`java.security.SecureRandom`
  unseeded with predictable values on Android; `SecRandomCopyBytes` / `CryptoKit` CSPRNG on iOS),
  strictly prohibiting non-cryptographic PRNGs (`java.util.Random`, `Math.random()`, `rand()`,
  `srand(time)`, `arc4random` misused as seed) for security decisions (`MASVS-CRYPTO-1`).
- **Security Objective:** Ensure cryptographic randomness is unpredictable even to attackers who
  know device timestamps, process IDs, or previous outputs.
- **Risk:** Predictable IVs, tokens, or PKCE verifiers destroy confidentiality and let attackers
  guess session identifiers, forge nonces, or repeat GCM nonces.
- **Applicability:** All Android, iOS, and cross-platform mobile applications generating random
  security values.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan source code for non-cryptographic RNG APIs (`Random(`, `Math.random`, `srand`, `rand(`,
     `UUID` used improperly as secrets) and manually review `SecureRandom` calls for static
     `.setSeed()` invocations.
  2. Confirm `SecRandomCopyBytes` return status (`errSecSuccess`) is checked before using generated
     bytes on iOS.
- **Expected Result:** Every security-relevant random value draws strictly from an uncorrupted OS
  CSPRNG with return codes validated.
- **Evidence:** Static RNG scan results and code inspection of nonce/verifier generation utilities.
- **Remediation:** Replace insecure PRNGs with `SecureRandom()` (default constructor) or
  `SecRandomCopyBytes` / `SymmetricKey(size:)` and remove any hardcoded seeds.
- **References:** OWASP MASVS v2.1.0 (`MASVS-CRYPTO-1`) — <https://mas.owasp.org/>; NIST SP
  800-90A Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>

### MOB-CRYPTO-005 Password-Based Key Derivation & Salt Management

- **Requirement:** Whenever a mobile app derives an encryption key from a user-supplied password or
  passphrase (e.g., local encrypted vault or offline backup), it must use a memory-hard or modern
  iterated KDF — **Argon2id**, **scrypt**, or **PBKDF2-HMAC-SHA256+** configured with high tuned
  iteration counts (`NIST SP 800-132` concept, tuned to target mobile CPU budget without stalling
  UX) — combined with a unique per-vault CSPRNG salt (`>= 128 bits`). Single-pass hashes
  (`SHA-256(password)`) or static salts are prohibited.
- **Security Objective:** Raise the cost of offline brute-force cracking if an encrypted mobile
  vault or backup archive is extracted from the device.
- **Risk:** Fast unsalted hashes or low iteration counts let GPU clusters crack user PINs and
  passphrases in seconds offline.
- **Applicability:** Mobile apps deriving keys from user passphrases, PINs, or recovery codes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Locate every key-derivation routine across app code confirming Argon2id/scrypt/PBKDF2-HMAC-SHA256+
     usage, random >= 16-byte per-instance salt stored alongside ciphertext, and documented
     work-factor parameters.
  2. Flag direct `MessageDigest` / `CC_SHA256` calls taking raw password bytes directly as keys.
- **Expected Result:** Password-derived keys use a modern KDF with unique CSPRNG salt and tuned
  cost parameters benchmarked on target hardware.
- **Evidence:** KDF implementation review excerpt and benchmark/parameter documentation.
- **Remediation:** Migrate to Argon2id or PBKDF2-HMAC-SHA256+ with unique 128-bit salts and versioned
  parameter envelopes enabling future work-factor upgrades.
- **References:** NIST SP 800-132 — <https://csrc.nist.gov/pubs/sp/800/132/final>; OWASP MASVS
  v2.1.0 (`MASVS-CRYPTO-1`) — <https://mas.owasp.org/>

### MOB-CRYPTO-006 Key Lifecycle, Purpose Binding & Rotation Readiness

- **Requirement:** Mobile cryptographic keys must be strictly scoped to a single purpose (never
  reusing an encryption key for signing or HMAC), carry explicit algorithm/version metadata in
  ciphertext envelopes to support seamless rotation and cryptographic agility, enforce explicit key
  validity/invalidation rules (e.g., invalidating auth-bound keys on new biometric enrollment),
  and be permanently deleted from Keystore/Keychain on account removal (`MASVS-CRYPTO-2`, `NIST SP
  800-57`).
- **Security Objective:** Limit blast radius when a single key is compromised or an algorithm
  deprecates, and ensure obsolete keys cannot persist past account lifetime.
- **Risk:** Key reuse across contexts enables subtle cross-protocol attacks, and unversioned
  ciphertexts block emergency algorithm migration or key rotation in deployed apps.
- **Applicability:** All mobile apps retaining cryptographic keys across app upgrades or managing
  encrypted offline data stores.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review key inventory confirming separate keys for data encryption, request signing, and
     biometric unlock, with explicit `PURPOSE_*` flags where supported.
  2. Verify ciphertext envelopes carry a key-ID/version prefix and test rotating a key or
     re-encrypting staged data across an app upgrade without data loss.
- **Expected Result:** Keys are single-purpose, versioned envelopes support smooth rotation, and
  account-deletion workflows destroy associated device keys.
- **Evidence:** Mobile key-inventory specification and rotation/upgrade test record.
- **Remediation:** Separate signing vs encryption keys, prefix ciphertexts with key/algorithm
  version bytes, and tie key deletion into logout/reset/account-erasure routines.
- **References:** NIST SP 800-57 Part 1 Rev. 5 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>; OWASP MASVS v2.1.0 (`MASVS-CRYPTO-2`) —
  <https://mas.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-CRYPTO-001 | Modern Approved Cryptographic Algorithms & Authenticated Encryption | Required | `NOT-TESTED` | | | | |
| MOB-CRYPTO-002 | Elimination of Hardcoded Cryptographic Keys & Embedded Secrets | Required | `NOT-TESTED` | | | | |
| MOB-CRYPTO-003 | Hardware-Backed Key Generation, Storage & Non-Exportability | Required | `NOT-TESTED` | | | | |
| MOB-CRYPTO-004 | Cryptographically Secure Pseudo-Random Number Generation | Required | `NOT-TESTED` | | | | |
| MOB-CRYPTO-005 | Password-Based Key Derivation & Salt Management | Required | `NOT-TESTED` | | | | |
| MOB-CRYPTO-006 | Key Lifecycle, Purpose Binding & Rotation Readiness | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the cryptographic modules, key
stores, KDFs, and secret-scanning scopes actually covered, and those explicitly excluded.

## 7. References

- OWASP MASVS v2.1.0 — <https://mas.owasp.org/> — CC-BY-SA-4.0
- OWASP Mobile Top 10 (2024) — <https://owasp.org/www-project-mobile-top-10/> — CC-BY-SA-4.0
- NIST SP 800-57 Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-90A Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-131A Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-132 — <https://csrc.nist.gov/pubs/sp/800/132/final> — US-GOV-PUBLIC-DOMAIN
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY
- AOSP Platform Security Documentation — <https://source.android.com/docs/security> —
  ANDROID-PROPRIETARY
- Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web> —
  APPLE-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
