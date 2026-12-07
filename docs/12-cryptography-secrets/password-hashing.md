# Password Hashing Checklist

## Metadata

- **Checklist ID:** CRY-HASHING
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Identity providers, authentication services, user credential databases, and passphrase-based KDF consumers
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Storing user passwords using fast general-purpose hashes (MD5, SHA-1, SHA-256), unsalted digests, or under-configured key derivation
functions allows attackers who obtain a database backup or SQL injection dump to crack millions of passwords per second on commodity GPUs.
Even strong algorithms degrade over time if work factors are not calibrated to current hardware and transparently upgraded during user
authentication.

This checklist defines verifiable controls for memory-hard password hashing, hardware-calibrated cost parameters, per-password CSPRNG salts,
keyed peppering, transparent legacy hash migration, and passphrase-based key derivation aligned with NIST SP 800-132, OWASP ASVS v5.0.0
V11.4, and the OWASP Password Storage Cheat Sheet.

## 2. Scope

**In scope**

- Memory-Hard Password Hashing Algorithm Selection (`CRY-HASHING-001`)
- Calibrated Work Factors and Memory Cost Parameters (`CRY-HASHING-002`)
- Unique Per-Password Cryptographic Salt Generation (`CRY-HASHING-003`)
- Keyed Peppering for High-Value Credential Databases (`CRY-HASHING-004`)
- Transparent Legacy Hash Migration on Authentication (`CRY-HASHING-005`)
- Password-Based Key Derivation Function Hardening (`CRY-HASHING-006`)

**Out of scope**

- General collision-resistant hashing for signatures and integrity — see [Cryptographic Algorithms](cryptographic-algorithms.md)
- CSPRNG entropy sourcing and token generation — see [Secure Random Number Generation](secure-random-number-generation.md)
- Authentication rate limiting, MFA, and account lockout — see [10 · Identity & Access Management](../10-identity-access-security/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All applications, identity providers, and internal services storing user or service passwords (`CRY-HASHING-001`, `CRY-HASHING-002`,
  `CRY-HASHING-003`).
- High-value credential stores requiring defense-in-depth against offline database dumps (`CRY-HASHING-004`).
- Systems migrating from legacy hash formats or lower work factors (`CRY-HASHING-005`).
- Applications deriving symmetric encryption keys from user passphrases or PINs (`CRY-HASHING-006`).

## 4. Prerequisites

- **Access required:** Read-only access to authentication service source code, password hashing configuration parameters, database
  credential schema/prefixes (never raw password inputs), and hardware benchmark notes.
- **Permissions:** Security auditor read permissions on source repositories and non-sensitive hash format prefixes (e.g., `$argon2id$...`
  algorithm headers in staging or metadata summaries).
- **Preparation:** Identify all authentication stores, identity brokers, and passphrase-keyed encryption modules in scope.
- **Authorisation:** Verification must be performed with written authorisation of application and security owners; auditors MUST NOT attempt
  offline password cracking against production user hashes.

### Verification safety

- Source code review, parameter inspection, and prefix verification are passive and safe during normal operations.
- Latency and CPU/memory benchmarking of Argon2id/bcrypt cost parameters MUST run in staging or isolated benchmark hosts to prevent
  authentication-tier memory exhaustion or DoS in production.

## 5. Security Checklist

### CRY-HASHING-001 Memory-Hard Password Hashing Algorithm Selection

- **Requirement:** Stored passwords MUST be hashed using an approved memory-hard password hashing function—preferring `Argon2id`, with
  `scrypt` or `bcrypt` permitted when `Argon2id` is unavailable, or `PBKDF2-HMAC-SHA256`/`SHA512` only where FIPS 140-3 compliance
  mandates it. Fast general-purpose hashes (MD5, SHA-1, SHA-256, SHA-512) and reversible encryption MUST NOT be used for password storage.
- **Security Objective:** Resist GPU, ASIC, and FPGA brute-force password cracking in the event of credential database exposure.
- **Risk:** Fast digests allow adversaries with leaked password tables to evaluate billions of guesses per second on off-the-shelf GPUs,
  compromising weak and moderate passwords rapidly.
- **Applicability:** All authentication services, user tables, and local credential stores.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect password hashing implementation code and dependency configurations to confirm `Argon2id` (or approved `scrypt`/`bcrypt`/FIPS
     `PBKDF2`) is invoked:

     ```bash
     rg -n -i "(argon2|scrypt|bcrypt|pbkdf2|hashlib\.sha|messageDigest)" <auth-service-path>
     ```

  2. Inspect staging database hash format strings (or schema documentation) to confirm stored hashes carry approved PHC identifiers
     (`$argon2id$`, `$2b$`, `$scrypt$`) rather than raw hex digests.
  3. Verify that passwords are never encrypted with symmetric/asymmetric ciphers or truncated (noting `bcrypt` 72-byte input limits if
     used).
- **Expected Result:** All active password hashing paths use `Argon2id` (or approved `scrypt`/`bcrypt`/FIPS `PBKDF2`), with zero plaintext,
  encrypted, or fast-hash storage.
- **Evidence:** Authentication hashing code excerpts, sample staging hash algorithm prefixes, and dependency manifests.
- **Remediation:** Migrate password hashing libraries to `Argon2id` (or FIPS `PBKDF2-HMAC-SHA256` where required) and wrap password inputs
  consistently without truncation bugs.
- **References:** OWASP ASVS v5.0.0-V11.4.2 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>;
  NIST SP 800-132, Section 5 — <https://csrc.nist.gov/pubs/sp/800/132/final>

### CRY-HASHING-002 Calibrated Work Factors and Memory Cost Parameters

- **Requirement:** Password hashing parameters MUST meet or exceed current OWASP Password Storage Cheat Sheet baselines and be explicitly
  documented alongside their target authentication server hardware assumptions—for example, `Argon2id` with at least 19 MiB memory
  (`m=19456`), 2 iterations (`t=2`), and parallelism 1 (`p=1`) (or `m=47104, t=1` / `m=12288, t=3`), `bcrypt` work factor >= 10 (preferring
  12), or `PBKDF2-HMAC-SHA256` >= 600,000 iterations (`PBKDF2-HMAC-SHA512` >= 210,000)—calibrated to balance brute-force resistance against
  server login latency and DoS bounds.
- **Security Objective:** Maintain an explicitly measured, defensible computational and memory cost per password verification guess.
- **Risk:** Default library settings (such as `PBKDF2` with 1,000 iterations or low-memory `Argon2`) offer negligible cracking resistance on
  modern hardware, while uncalibrated excessive memory costs expose login endpoints to memory-exhaustion DoS.
- **Applicability:** All authentication services and password-hashing configurations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect password-hashing configuration constants in source code or environment configs to extract exact memory (`m`), iteration (`t`),
     parallelism (`p`), or cost factor values.
  2. Compare configured parameters against current OWASP Password Storage Cheat Sheet and NIST SP 800-132 baselines.
  3. Review staging benchmark records demonstrating per-login verification latency (typically 100–300 ms) and bounded concurrent memory
     consumption under peak login load.
- **Expected Result:** Configured work factors meet or exceed OWASP baselines (`Argon2id` >= 19 MiB `t=2`, `bcrypt` >= 10, or
  `PBKDF2-SHA256` >= 600,000) and include documented hardware calibration benchmarks.
- **Evidence:** Hashing configuration code excerpts, benchmark latency/memory measurements, and documented hardware assumption notes.
- **Remediation:** Raise under-configured work factors to current OWASP baselines after benchmarking login latency and concurrency limits on
  representative authentication hardware.
- **References:** NIST SP 800-132, Section 5.2 — <https://csrc.nist.gov/pubs/sp/800/132/final>;
  OWASP ASVS v5.0.0-V11.4.2, v5.0.0-V11.4.4 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-HASHING-003 Unique Per-Password Cryptographic Salt Generation

- **Requirement:** Every password hash MUST incorporate a unique, unpredictable cryptographic salt of at least 128 bits (16 bytes)
  generated by an approved CSPRNG at creation and password change time. Static global salts, reused salts, or deterministic salts derived
  from usernames, emails, or user IDs MUST NOT be used.
- **Security Objective:** Defeat precomputed rainbow tables and ensure identical passwords across different accounts or password histories
  produce completely unrelated hashes.
- **Risk:** Missing, short, or predictable salts allow attackers to precompute lookups or crack identical passwords across multiple users in
  a single pass.
- **Applicability:** All password storage implementations and credential migration pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect password hashing calls to verify salt generation delegates to the library's CSPRNG (e.g., `argon2-cffi`, `bcrypt.gensalt`) or
     explicitly generates >= 16 random bytes via the OS CSPRNG.
  2. Search for hardcoded salt constants or username-derived salt concatenation:

     ```bash
     rg -n -i "(salt\s*=|username.*salt|email.*salt)" <auth-service-path>
     ```

  3. Verify in unit tests that hashing the same test password twice produces distinct salt segments and distinct output hashes.
- **Expected Result:** Every password hash uses a unique >= 128-bit CSPRNG salt; identical passwords yield distinct hashes; zero static or
  user-derived salts exist.
- **Evidence:** Salt generation code review records and unit test results confirming unique salts across identical password inputs.
- **Remediation:** Remove custom static or username-based salting and delegate salt generation to standard `Argon2id`/`bcrypt` libraries or
  `>= 16`-byte OS CSPRNG calls, flagging legacy hashes for upgrade.
- **References:** NIST SP 800-132, Section 5.1 — <https://csrc.nist.gov/pubs/sp/800/132/final>;
  OWASP ASVS v5.0.0-V11.4.2, v5.0.0-V11.5.1 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-HASHING-004 Keyed Peppering for High-Value Credential Databases

- **Requirement:** High-value credential stores SHOULD apply an additional secret pepper—either via keyed HMAC (`HMAC-SHA256`) pre-hashing
  or AEAD encryption of the resulting password hash—using a high-entropy secret key stored exclusively in an HSM, KMS, or secrets vault
  separate from the database.
- **Security Objective:** Prevent offline password cracking when an attacker obtains only a database backup or SQL injection dump without
  accessing the application runtime or KMS key.
- **Risk:** Even strong memory-hard hashes can eventually be brute-forced offline for weak user passwords if an attacker exfiltrates a
  standalone database snapshot.
- **Applicability:** High-security identity providers, privileged admin databases, and regulated customer authentication stores.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect authentication architecture and storage code to verify whether password hashes are encrypted/wrapped with a KMS key or
     pre-HMACed with a vault-managed pepper (`kid`-versioned for rotation).
  2. Verify that the pepper secret or KMS key resides outside the database server and cannot be read via database SQL permissions or backup
     snapshots.
  3. Confirm that pepper rotation (via AEAD key re-wrapping) is documented so changing the pepper does not lock out all users.
- **Expected Result:** Password hashes are protected with a KMS/HSM-held pepper or AEAD wrapper isolated from the database, with versioned
  pepper rotation supported.
- **Evidence:** Authentication architecture diagram, KMS/secrets policy showing separation from DB tier, and hash-wrapping code excerpts.
- **Remediation:** Wrap computed `Argon2id` hash strings with KMS/AEAD envelope encryption (versioned by `kid`) before writing to the user
  table, isolating KMS decrypt permissions strictly to the auth service.
- **References:** OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>;
  OWASP ASVS v5.0.0-V11.4.2 — <https://asvs.owasp.org/>

### CRY-HASHING-005 Transparent Legacy Hash Migration on Authentication

- **Requirement:** When upgrading password hashing algorithms or raising cost parameters, authentication services MUST transparently re-hash
  legacy entries to the current `Argon2id` target configuration upon successful login, and MUST enforce a scheduled wrap-and-retire or
  forced-reset policy for inactive accounts retaining deprecated hash formats.
- **Security Objective:** Eliminate legacy weak hashes progressively without mass user disruption while bounding the lifetime of
  unmigrated dormant accounts.
- **Risk:** Leaving legacy MD5/SHA-1/low-cost hashes in user tables indefinitely allows attackers who dump the database years later to
  crack dormant or unmigrated accounts trivially.
- **Applicability:** Any authentication database with historical accounts created under older algorithms or lower work factors.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect login verification logic to verify `needs_rehash()` checks compare stored hash algorithm/parameters against current targets
     and rewrite the hash inside the successful login flow.
  2. Query aggregated algorithm prefix counts (non-sensitive counts only, no hashes) in the user database to track remaining legacy
     formats.
  3. Review the retirement policy for accounts still holding weak legacy hashes that have not authenticated within the migration window
     (e.g., wrapping with AEAD or requiring password reset on next login).
- **Expected Result:** Login handlers transparently upgrade outdated hashes via `needs_rehash()`, legacy counts are tracked, and a sunset
  plan exists for dormant legacy accounts.
- **Evidence:** Authentication `needs_rehash()` code excerpts, aggregated algorithm distribution metrics, and legacy retirement policy.
- **Remediation:** Add `needs_rehash()` transparent re-hashing on successful authentication, wrap any unmigrated legacy hashes under a KMS
  AEAD layer immediately, and enforce password resets on dormant weak-hash accounts.
- **References:** OWASP ASVS v5.0.0-V11.2.2, v5.0.0-V11.4.2 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-HASHING-006 Password-Based Key Derivation Function Hardening

- **Requirement:** Whenever symmetric encryption keys are derived directly from user passwords, passphrases, or recovery PINs (rather than
  stored randomly in a KMS), applications MUST use an approved key-stretching KDF—such as `Argon2id` or NIST SP 800-132 `PBKDF2` with
  `HMAC-SHA256`/`SHA512`—with unique >= 128-bit salts and high stretching parameters matching the sensitivity of the derived key.
- **Security Objective:** Prevent offline brute-force recovery of passphrase-derived encryption keys protecting client vaults, backups, or
  exported key files.
- **Risk:** Deriving encryption keys with a single fast SHA-256 pass or low-iteration PBKDF2 lets attackers recover the encryption key from
  captured ciphertext or backup files at trivial cost.
- **Applicability:** Client-side encryption tools, password-protected key exports (PKCS#12/PEM), and passphrase-derived storage wrappers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Search codebase and key-export scripts for passphrase-to-key derivation calls (`PBKDF2`, `EVP_BytesToKey`, `scrypt`, `Argon2`):

     ```bash
     rg -n -i "(pbkdf2|EVP_BytesToKey|scrypt|argon2|DeriveKey)" <repo-path>
     ```

  2. Verify that legacy non-standard derivations (`EVP_BytesToKey` with MD5) are absent and that iteration/memory parameters meet current
     NIST SP 800-132 and OWASP ASVS V11.4.4 expectations.
  3. Confirm that exported private keys and backup archives encrypted with passphrases enforce strong PBKDF2/scrypt/Argon2 parameters with
     random >= 128-bit salts.
- **Expected Result:** All password-based key derivation paths use `Argon2id`, `scrypt`, or high-iteration `PBKDF2-HMAC-SHA256+` with unique
  >= 128-bit salts and zero legacy MD5/single-hash KDFs.
- **Evidence:** Static search findings, KDF configuration parameters, and key-export encryption profile verification logs.
- **Remediation:** Replace `EVP_BytesToKey` or low-iteration KDFs with `Argon2id` or `PBKDF2-HMAC-SHA256` (>= 600,000 iterations) and
  re-encrypt existing passphrase-protected key archives.
- **References:** NIST SP 800-132, Section 5 — <https://csrc.nist.gov/pubs/sp/800/132/final>;
  OWASP ASVS v5.0.0-V11.4.4 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-HASHING-001 | Memory-Hard Password Hashing Algorithm Selection | Required | `NOT-TESTED` | | | | |
| CRY-HASHING-002 | Calibrated Work Factors and Memory Cost Parameters | Required | `NOT-TESTED` | | | | |
| CRY-HASHING-003 | Unique Per-Password Cryptographic Salt Generation | Required | `NOT-TESTED` | | | | |
| CRY-HASHING-004 | Keyed Peppering for High-Value Credential Databases | Advanced | `NOT-TESTED` | | | | |
| CRY-HASHING-005 | Transparent Legacy Hash Migration on Authentication | Recommended | `NOT-TESTED` | | | | |
| CRY-HASHING-006 | Password-Based Key Derivation Function Hardening | Required | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-132 Recommendation for Password-Based Key Derivation (1) — <https://csrc.nist.gov/pubs/sp/800/132/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V11 Cryptography — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Password Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
