# Cryptographic Algorithms Checklist

## Metadata

- **Checklist ID:** CRY-ALGO
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Application runtimes, cryptographic libraries, APIs, data-at-rest encryption services, and signing systems
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Selecting weak, deprecated, or improperly parameterized cryptographic primitives undermines confidentiality, integrity, and authenticity
across every dependent layer of a system. Legacy block modes such as ECB, broken hashes such as MD5 and SHA-1, reused nonces in AEAD
ciphers, and insufficient asymmetric key lengths expose encrypted data and digital signatures to practical cryptanalytic attacks.

This checklist establishes verifiable requirements for cryptographic algorithm selection, minimum security strength, nonce uniqueness,
constant-time execution, and cryptographic agility aligned with NIST SP 800-131A Rev. 2, NIST SP 800-57 Part 1 Rev. 5, and OWASP ASVS
v5.0.0 V11. It ensures that every cryptographic operation uses version-stated, approved primitives and fails securely under error
conditions.

## 2. Scope

**In scope**

- Approved Symmetric Ciphers and Authenticated Encryption Modes (`CRY-ALGO-001`)
- Minimum Asymmetric Key Lengths and Security Strength (`CRY-ALGO-002`)
- Approved Collision-Resistant Cryptographic Hash Functions (`CRY-ALGO-003`)
- Unique Nonce and Initialization Vector Generation (`CRY-ALGO-004`)
- Constant-Time Execution and Secure Cryptographic Failure Handling (`CRY-ALGO-005`)
- Cryptographic Agility and Post-Quantum Transition Readiness (`CRY-ALGO-006`)

**Out of scope**

- Cryptographic key lifecycle storage, HSM boundaries, and key zeroization — see
  [Encryption Key Management](encryption-key-management.md)
- Password-specific memory-hard hashing and key stretching — see [Password Hashing](password-hashing.md)
- Random bit generator entropy sourcing and DRBG seeding — see
  [Secure Random Number Generation](secure-random-number-generation.md)
- Transport-layer endpoint protocol enforcement — see [TLS Configuration](tls-configuration.md) and
  [02 · Network Security](../02-network-security/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All applications, microservices, and storage layers performing symmetric encryption (`CRY-ALGO-001`, `CRY-ALGO-004`).
- All systems generating or verifying asymmetric keys, digital signatures, and key establishment (`CRY-ALGO-002`).
- All components computing cryptographic digests, HMACs, or signature hashes (`CRY-ALGO-003`).
- All cryptographic implementations handling untrusted ciphertexts, MACs, or signatures (`CRY-ALGO-005`).
- All long-lived platforms and regulated workloads planning cryptographic lifecycle transitions (`CRY-ALGO-006`).

## 4. Prerequisites

- **Access required:** Read-only access to application source code, dependency manifests, cryptographic policy configurations, KMS key
  specifications, and SAST/CBOM reports.
- **Permissions:** Security auditor read permissions across source repositories, runtime configuration files, and build pipelines.
- **Preparation:** Identify all cryptographic libraries (for example OpenSSL, BoringSSL, libsodium, Bouncy Castle, or cloud KMS SDKs) and
  compile an inventory of cipher, hash, and asymmetric primitives in scope.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the system and application owners within the
  agreed scope.

### Verification safety

- Source code inspection, SAST queries, and KMS metadata reviews are passive and safe during normal operations.
- Runtime padding-oracle or negative cryptographic fault-injection tests MUST run exclusively in non-production staging environments to
  avoid triggering error-rate alerts or service degradation.

## 5. Security Checklist

### CRY-ALGO-001 Approved Symmetric Ciphers and Authenticated Encryption Modes

- **Requirement:** Symmetric encryption MUST use approved authenticated encryption with associated data (AEAD) modes—specifically AES-128
  or AES-256 in GCM or CCM mode, or ChaCha20-Poly1305—or an approved cipher paired with an approved HMAC in Encrypt-then-MAC mode.
  Deprecated ciphers (DES, 3DES, RC4, Blowfish) and insecure block modes or padding schemes (ECB, unauthenticated CBC, PKCS#1 v1.5
  encryption padding) MUST NOT be used.
- **Security Objective:** Protect data confidentiality and ciphertext integrity simultaneously, preventing chosen-ciphertext and block
  manipulation attacks.
- **Risk:** Using ECB leaks plaintext patterns, unauthenticated CBC enables bit-flipping and padding oracle attacks, and deprecated
  ciphers like 3DES or RC4 can be broken within practical computational bounds.
- **Applicability:** All applications, databases, and services encrypting data at rest or in application payloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan application source code and configuration files for symmetric cipher specifications and block modes:

     ```bash
     rg -n -i "(AES/ECB|DESede|RC4|Blowfish|PKCS1Padding|AES/CBC/PKCS5)" <repo-path>
     ```

  2. Inspect cryptographic helper modules to verify that AES-GCM, AES-CCM, ChaCha20-Poly1305, or Encrypt-then-MAC with HMAC-SHA-256 or
     stronger is explicitly configured.
  3. Verify that encryption callers supply and validate authentication tags on decryption rather than ignoring tag verification errors.
- **Expected Result:** Zero occurrences of ECB, DES, 3DES, RC4, or unauthenticated CBC in active encryption paths; all symmetric
  encryption uses approved AEAD or Encrypt-then-MAC constructions.
- **Evidence:** Static analysis scan output, cryptographic wrapper code excerpts, and KMS/library algorithm configuration snapshots.
- **Remediation:** Replace deprecated ciphers and unauthenticated modes with AES-256-GCM or ChaCha20-Poly1305. When CBC is required for
  strict legacy interoperability, enforce Encrypt-then-MAC using HMAC-SHA-256 and document a time-bound exception.
- **References:** NIST SP 800-131A Rev. 2, Section 2 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>;
  OWASP ASVS v5.0.0-V11.3.1, v5.0.0-V11.3.2, v5.0.0-V11.3.3, v5.0.0-V11.3.5 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-ALGO-002 Minimum Asymmetric Key Lengths and Security Strength

- **Requirement:** All newly provisioned asymmetric cryptographic primitives MUST provide at least 128 bits of equivalent security strength:
  RSA keys MUST be at least 3072 bits (with existing 2048-bit RSA keys permitted only under tracked legacy transition), elliptic curve keys
  MUST use curves providing at least 256 bits (such as NIST P-256, P-384, Curve25519, or Ed25519), and finite-field Diffie-Hellman groups
  MUST be at least 3072 bits. RSA keys under 2048 bits, DSA, and curves under 256 bits MUST be rejected.
  The 2048-bit RSA figures stated in context-specific checklists (for example DKIM,
  JWT signing and secrets management) are legacy/interoperability floors for those
  contexts, not the general target: newly provisioned keys meet the 3072-bit
  requirement above, and an existing 2048-bit key that only meets a context floor is
  a tracked legacy transition, not a pass against this control.
- **Security Objective:** Ensure asymmetric signatures, key establishment, and encryption resist factorization and discrete-logarithm
  attacks throughout their intended protection lifetime.
- **Risk:** Undersized RSA, DSA, or ECC keys allow adversaries to recover private keys, forge digital signatures, and decrypt intercepted
  key exchanges.
- **Applicability:** All PKI certificates, code-signing keys, JWT signing keys, SSH host keys, and asymmetric key-exchange implementations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query key metadata in cloud KMS, HSMs, or certificate inventories to inspect asymmetric key types and bit lengths:

     ```bash
     openssl x509 -in <cert-file> -noout -text | rg -n "Public Key Algorithm|Public-Key|ASN1 OID"
     ```

  2. Review code and configuration templates that generate RSA, ECDSA, EdDSA, or DH keys to confirm key-size and curve parameters meet
     minimum 128-bit security strength.
  3. Confirm that legacy 2048-bit RSA keys, if still active, are logged in an exception register with a scheduled migration to 3072-bit
     RSA or ECC.
- **Expected Result:** All newly generated asymmetric keys meet or exceed 128-bit security strength (RSA >= 3072 bits or ECC >= 256 bits),
  and no RSA keys below 2048 bits or weak curves remain in production.
- **Evidence:** KMS key specification exports, X.509 certificate public-key inspection logs, and key generation source excerpts.
- **Remediation:** Re-provision undersized keys using P-256, P-384, Ed25519, or RSA-3072/4096, update key-generation defaults in
  libraries and templates, and revoke superseded certificates.
- **References:** NIST SP 800-131A Rev. 2, Sections 3-4 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>;
  NIST SP 800-57 Part 1 Rev. 5, Section 5.6.1 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  OWASP ASVS v5.0.0-V11.2.3, v5.0.0-V11.6.1 — <https://asvs.owasp.org/>

### CRY-ALGO-003 Approved Collision-Resistant Cryptographic Hash Functions

- **Requirement:** Cryptographic hashing for digital signatures, HMAC construction, key derivation functions, and integrity verification
  MUST use approved SHA-2 (SHA-256, SHA-384, SHA-512) or SHA-3 family functions providing at least 256-bit digest output where collision
  resistance is required. MD5 and SHA-1 MUST NOT be used for any cryptographic purpose.
- **Security Objective:** Prevent hash collision, length-extension, and chosen-prefix attacks against digital signatures, message
  authentication codes, and integrity manifests.
- **Risk:** MD5 and SHA-1 suffer from practical collision attacks that allow attackers to forge certificates, substitute signed artifacts,
  or bypass integrity checks.
- **Applicability:** All digital signatures, HMACs, certificate thumbprints, artifact checksums, and KDF constructions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run static searches across source repositories and CI/CD scripts to locate MD5 or SHA-1 calls:

     ```bash
     rg -n -i "\b(md5|sha1|sha-1|hmac-md5|hmac-sha1)\b" <repo-path>
     ```

  2. Distinguish non-cryptographic legacy checksums (such as cache keys, if any) from security-relevant integrity, signature, or HMAC
     paths, verifying zero MD5/SHA-1 usage in cryptographic contexts.
  3. Confirm that signature and integrity verification routines enforce SHA-256 or stronger digest algorithms.
- **Expected Result:** Zero instances of MD5 or SHA-1 in digital signatures, HMACs, KDFs, or integrity verification; all cryptographic
  digests use SHA-256, SHA-384, SHA-512, or SHA-3.
- **Evidence:** Static search results, classified finding review, and cryptographic configuration files showing SHA-256 or stronger.
- **Remediation:** Migrate all signature, HMAC, and integrity checks from MD5/SHA-1 to SHA-256, SHA-384, or SHA-3-256. For HMAC and KDFs,
  re-key and re-sign dependent tokens during rollout.
- **References:** NIST SP 800-131A Rev. 2, Section 5 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>;
  OWASP ASVS v5.0.0-V11.4.1, v5.0.0-V11.4.3 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-ALGO-004 Unique Nonce and Initialization Vector Generation

- **Requirement:** Initialization vectors (IVs) and nonces MUST NEVER be reused under the same encryption key for AEAD modes (such as
  AES-GCM or ChaCha20-Poly1305) or stream/CTR ciphers. Nonces MUST be generated using an algorithm-appropriate method (either a CSPRNG
  with sufficient bit length, such as 96-bit nonces under bounded key usage, or a monotonic/deterministic counter scoped per key, or
  XChaCha20-Poly1305 192-bit random nonces).
- **Security Objective:** Preserve confidentiality and authentication guarantees of stream and AEAD ciphers by eliminating keystream and
  authentication-key recovery caused by nonce collisions.
- **Risk:** Reusing a single nonce with AES-GCM or ChaCha20-Poly1305 under the same key enables plaintext recovery via XOR cancellation and
  allows attackers to recover the Poly1305 or GHASH authentication key to forge arbitrary ciphertexts.
- **Applicability:** All services and libraries invoking symmetric AEAD or block cipher modes directly or via envelope encryption wrappers.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect all encryption call sites in application code to verify that nonces/IVs are generated freshly per encryption call and stored
     alongside ciphertext rather than hardcoded or derived statically.
  2. Search for static or zero-filled IV/nonce literals in cryptographic wrappers:

     ```bash
     rg -n -i "(iv\s*=|nonce\s*=|0x00|zeros)" <crypto-module-path>
     ```

  3. For AES-GCM with 96-bit random nonces, verify that total encryptions per key are strictly bounded (well below 2^32 invocations) via key
     rotation or per-record DEK derivation.
- **Expected Result:** Every encryption operation produces a unique nonce/IV using an approved CSPRNG or deterministic counter; no static
  or reused IVs exist; key invocation limits are enforced.
- **Evidence:** Code review excerpts of encryption wrappers, automated unit tests verifying distinct IV outputs across repeated calls, and
  key-usage rotation thresholds.
- **Remediation:** Generate fresh IVs/nonces per encryption operation via the platform CSPRNG or use AES-GCM-SIV / XChaCha20-Poly1305 where
  high-volume random nonces are required. Rotate keys immediately if nonce reuse is discovered.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 5.3.6 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  OWASP ASVS v5.0.0-V11.3.4 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-ALGO-005 Constant-Time Execution and Secure Cryptographic Failure Handling

- **Requirement:** Secret-dependent comparisons (such as MAC tag verification, HMAC checks, and signature comparisons) MUST execute in
  constant time without early-exit short-circuiting. Cryptographic decryption and verification routines MUST fail securely with uniform,
  opaque error responses that do not distinguish padding, tag, or format errors to external callers.
- **Security Objective:** Eliminate timing side-channels and padding or decryption oracle attacks that allow attackers to recover MAC tags,
  keys, or plaintext bytes iteratively.
- **Risk:** Non-constant-time equality checks leak valid MAC prefixes over network timing measurements, while verbose cryptographic error
  messages enable padding oracle attacks that decrypt ciphertexts without the key.
- **Applicability:** All authentication tag checks, webhook signature validators, decryption endpoints, and token parsers.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect MAC, HMAC, and token verification code to confirm use of constant-time comparison primitives (such as `hmac.compare_digest`,
     `crypto.timingSafeEqual`, or `subtle.ConstantTimeCompare`) rather than standard equality operators (`==`, `equals()`).
  2. Inspect exception handlers around decryption and signature verification to confirm that padding errors, tag mismatches, and malformed
     envelope errors return a single generic failure response externally.
  3. In a staging environment, send malformed ciphertexts with altered padding bytes and altered MAC tags to verify identical response
     codes, bodies, and timing distributions.
- **Expected Result:** All secret comparisons use constant-time library primitives; decryption and validation failures produce uniform
  external errors without leaking cryptographic failure modes.
- **Evidence:** Source code review records of constant-time comparison calls, error-handling logic, and staging test transcripts showing
  indistinguishable failure responses.
- **Remediation:** Replace standard equality operators on cryptographic digests with language-provided constant-time comparison functions,
  use AEAD ciphers that verify integrity before decryption, and normalize external error responses.
- **References:** OWASP ASVS v5.0.0-V11.2.4, v5.0.0-V11.2.5 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-ALGO-006 Cryptographic Agility and Post-Quantum Transition Readiness

- **Requirement:** Applications and cryptographic services MUST abstract algorithm identifiers, key lengths, and cipher parameters behind
  configuration or versioned envelope metadata rather than hardcoding primitives into immutable data formats, and MUST maintain a documented
  migration plan toward standardized post-quantum cryptography (PQC) algorithms.
- **Security Objective:** Enable rapid, non-disruptive replacement of compromised or deprecated algorithms and prepare long-lived sensitive
  data for post-quantum transition.
- **Risk:** Hardcoded cryptographic primitives and unversioned ciphertext envelopes prevent timely remediation when an algorithm is weakened
  and expose harvested encrypted data to future quantum decryption threats.
- **Applicability:** All enterprise platforms, long-term data stores, identity providers, and systems handling data with multi-year
  confidentiality requirements.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect ciphertext storage schemas, token headers, and application configuration files to verify that algorithm identifiers and key
     versions are stored as explicit metadata or configurable parameters.
  2. Verify that cryptographic abstraction layers allow switching algorithms or re-encrypting stored records without rewriting business
     logic.
  3. Review the organizational cryptographic transition plan to verify it identifies priority workloads for post-quantum key
     encapsulation and digital signature migration.
- **Expected Result:** Ciphertext and signature formats carry versioned algorithm metadata, algorithms can be swapped via configuration or
  key versioning, and a documented PQC migration roadmap is maintained.
- **Evidence:** Envelope schema specifications, configuration-driven cipher selection code, and the approved PQC transition roadmap
  document.
- **Remediation:** Introduce versioned cryptographic envelope headers (`alg`, `kid`, `ver`) across storage and messaging formats, centralize
  crypto primitives behind internal service wrappers, and establish a prioritized PQC readiness inventory.
- **References:** OWASP ASVS v5.0.0-V11.1.4, v5.0.0-V11.2.2 — <https://asvs.owasp.org/>;
  NIST SP 800-131A Rev. 2, Section 1 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-ALGO-001 | Approved Symmetric Ciphers and Authenticated Encryption Modes | Required | `NOT-TESTED` | | | | |
| CRY-ALGO-002 | Minimum Asymmetric Key Lengths and Security Strength | Required | `NOT-TESTED` | | | | |
| CRY-ALGO-003 | Approved Collision-Resistant Cryptographic Hash Functions | Required | `NOT-TESTED` | | | | |
| CRY-ALGO-004 | Unique Nonce and Initialization Vector Generation | Required | `NOT-TESTED` | | | | |
| CRY-ALGO-005 | Constant-Time Execution and Secure Cryptographic Failure Handling | Recommended | `NOT-TESTED` | | | | |
| CRY-ALGO-006 | Cryptographic Agility and Post-Quantum Transition Readiness | Advanced | `NOT-TESTED` | | | | |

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

- NIST SP 800-131A Transitioning Cryptographic Technologies (Rev. 2) — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 1 Key Management (Rev. 5) — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V11 Cryptography — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
