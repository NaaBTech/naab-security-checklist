# Secure Random Number Generation Checklist

## Metadata

- **Checklist ID:** CRY-RANDOM
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Application runtimes, operating system kernels, containers, virtual machines, HSMs, and token generators
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Every cryptographic key, initialization vector, salt, CSRF token, password-reset link, and session identifier relies on unpredictability.
Using non-cryptographic pseudo-random generators (`Math.random()`, `rand()`, `random.random()`), predictable UUID versions, under-seeded
early-boot kernel pools, or cloned VM RNG states allows attackers to predict generated secrets and bypass authentication or break
encryption completely.

This checklist defines verifiable controls for approved DRBG/CSPRNG usage, minimum token entropy, early-boot hardware seeding, fork and
snapshot state isolation, high-concurrency resilience, and continuous RNG health testing aligned with NIST SP 800-90A Rev. 1, IETF RFC
4086, FIPS 140-3, and OWASP ASVS v5.0.0 V11.5.

## 2. Scope

**In scope**

- Approved Deterministic Random Bit Generator Usage (`CRY-RANDOM-001`)
- Minimum 128-Bit Entropy for Security Tokens (`CRY-RANDOM-002`)
- Hardware Entropy Seeding and Early-Boot Readiness (`CRY-RANDOM-003`)
- DRBG Reseeding Intervals and Fork-Safety Controls (`CRY-RANDOM-004`)
- High-Concurrency CSPRNG Resilience Under Load (`CRY-RANDOM-005`)
- Continuous Health Testing of Cryptographic RNG Modules (`CRY-RANDOM-006`)

**Out of scope**

- Nonce uniqueness per cipher invocation and AEAD constructions — see [Cryptographic Algorithms](cryptographic-algorithms.md)
- Password salt length and KDF stretching — see [Password Hashing](password-hashing.md)
- HSM physical tamper protections — see [Encryption Key Management](encryption-key-management.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All applications and libraries generating keys, nonces, salts, or security tokens (`CRY-RANDOM-001`, `CRY-RANDOM-002`).
- All virtualized hosts, containers, embedded appliances, and multi-worker servers (`CRY-RANDOM-003`, `CRY-RANDOM-004`).
- High-throughput TLS terminators, session issuers, and authentication services (`CRY-RANDOM-005`).
- FIPS 140-3 validated hardware and software cryptographic RNG modules (`CRY-RANDOM-006`).

## 4. Prerequisites

- **Access required:** Read-only access to application source repositories, OS kernel/VM boot configurations, runtime RNG library configs,
  and FIPS module validation artifacts.
- **Permissions:** Security auditor read permissions across source repositories, host sysctl/kernel entropy settings, and staging load-test
  telemetry.
- **Preparation:** Identify all token generators, session managers, key generation routines, and base VM/container image templates in scope.
- **Authorisation:** Verification must be performed with written authorisation of system and application owners.

### Verification safety

- Source code scanning and inspecting kernel entropy readiness (`/proc/sys/kernel/random/entropy_avail` or `getrandom()` status) are
  passive and safe during normal operations.
- High-concurrency RNG stress tests and VM-snapshot clone checks MUST run exclusively in isolated staging environments.

## 5. Security Checklist

### CRY-RANDOM-001 Approved Deterministic Random Bit Generator Usage

- **Requirement:** All cryptographic keys, nonces, salts, and unpredictable security tokens MUST be generated using the operating system's
  CSPRNG (`getrandom()`, `/dev/urandom` post-initialization, `BCryptGenRandom`, `SecRandomCopyBytes`, or language wrappers such as Python
  `secrets`, Node `crypto.randomBytes`, Go `crypto/rand`, Java `SecureRandom`) or a NIST SP 800-90A Rev. 1 approved DRBG (`Hash_DRBG`,
  `HMAC_DRBG`, `CTR_DRBG`). Non-cryptographic PRNGs (`rand()`, `mt_rand()`, `Math.random()`, Python `random`) and `Dual_EC_DRBG` MUST NOT
  be used for security-sensitive values.
- **Security Objective:** Ensure every generated cryptographic secret or security token is computationally indistinguishable from true
  random and unpredictable even after observing prior outputs.
- **Risk:** Standard language PRNGs use small predictable internal states that attackers can reconstruct from a handful of observed tokens,
  allowing prediction of future session IDs, reset links, or keys.
- **Applicability:** All application codebases, scripts, and cryptographic libraries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan application source repositories for non-cryptographic PRNG APIs used near token, password, key, IV, or session contexts:

     ```bash
     rg -n -i "(Math\.random|random\.(random|randint|choice)|mt_rand|srand|\brand\()" <repo-path>
     ```

  2. Verify that security-sensitive generation routines call OS-backed CSPRNG interfaces (`secrets`, `crypto.randomBytes`, `crypto/rand`,
     `SecureRandom`) or validated SP 800-90A DRBGs.
  3. Confirm that `Dual_EC_DRBG` is absent from all cryptographic provider configurations.
- **Expected Result:** Zero non-cryptographic PRNG calls exist in security-relevant paths; all keys, nonces, salts, and tokens originate
  from OS CSPRNGs or approved SP 800-90A DRBGs.
- **Evidence:** Static code scan outputs, manual code-review verification of RNG wrapper modules, and SAST rule configurations.
- **Remediation:** Replace non-cryptographic PRNG calls with language-native CSPRNG APIs (`secrets.token_bytes`, `crypto.randomBytes`,
  `crypto/rand.Read`), and invalidate any tokens previously generated with weak PRNGs.
- **References:** NIST SP 800-90A Rev. 1, Section 10 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>;
  IETF RFC 4086, Section 6 — <https://www.rfc-editor.org/info/rfc4086>;
  OWASP ASVS v5.0.0-V11.5.1 — <https://asvs.owasp.org/>

### CRY-RANDOM-002 Minimum 128-Bit Entropy for Security Tokens

- **Requirement:** Unpredictable security tokens—including session identifiers, CSRF tokens, password reset tokens, OAuth state/PKCE
  verifiers, API keys, and magic login links—MUST contain at least 128 bits of CSPRNG-sourced entropy (16 random bytes before encoding).
  Standard UUIDs (including UUIDv1 and UUIDv4, which contain fixed version/variant bits and <= 122 random bits or predictable timestamps)
  MUST NOT be relied upon as security secrets per OWASP ASVS V11.5.1.
- **Security Objective:** Eliminate brute-force guessing and predictability across all authentication, authorization, and anti-CSRF tokens.
- **Risk:** Short tokens (32-bit or 64-bit), timestamp-based UUIDv1 identifiers, or low-entropy codes can be guessed or enumerated by remote
  attackers within practical request budgets.
- **Applicability:** All authentication services, web applications, API key issuers, and workflow token generators.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect token generation code for session IDs, API keys, CSRF tokens, and password-reset tokens to verify byte lengths >= 16 bytes
     (128 bits) or >= 32 bytes (256 bits) for long-lived API keys:

     ```bash
     rg -n -i "(uuid\.uuid|randomUUID|token_hex|token_urlsafe|randomBytes)" <repo-path>
     ```

  2. Verify that UUID generation is limited to non-secret object identifiers and is never used for bearer tokens, reset tokens, or API
     secrets.
  3. Confirm that encoded token strings (Base64URL/hex) preserve full underlying byte entropy without lossy character-set reduction.
- **Expected Result:** All secret security tokens are generated from >= 128 bits of CSPRNG output, and UUIDs are excluded from secret
  token roles.
- **Evidence:** Code review excerpts for each token generator class and unit tests asserting minimum decoded byte length >= 16 bytes.
- **Remediation:** Update token generators to draw at least 16–32 random bytes from the OS CSPRNG encoded in URL-safe Base64 or hex, and
  rotate existing weak or UUID-based secret tokens.
- **References:** OWASP ASVS v5.0.0-V11.5.1 — <https://asvs.owasp.org/>;
  IETF RFC 4086, Section 2 — <https://www.rfc-editor.org/info/rfc4086>;
  OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-RANDOM-003 Hardware Entropy Seeding and Early-Boot Readiness

- **Requirement:** Hosts, virtual machines, and containers MUST seed kernel CSPRNG pools from hardware entropy sources (such as CPU
  `RDRAND`/`RDSEED`, TPM, virtio-rng, or NIST-compliant jitter entropy) and ensure cryptographic services block or defer key/certificate
  generation until the kernel CSPRNG reports initialization complete (`getrandom()` / `GRND_NONBLOCK` ready).
- **Security Objective:** Prevent predictable key or certificate generation caused by low-entropy states immediately after VM, container, or
  appliance boot.
- **Risk:** Headless VMs and embedded appliances generating SSH host keys or TLS keys during early boot before sufficient entropy is
  collected can produce identical or guessable prime factors.
- **Applicability:** All cloud VMs, bare-metal servers, container base images, and network/virtual appliances.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. On Linux hosts and VMs, verify hardware RNG or `virtio-rng` availability and confirm kernel CRNG initialization status during boot:

     ```bash
     dmesg | rg -i "random:.*crng init done|rng|virtio_rng"
     cat /sys/devices/virtual/misc/hw_random/rng_current 2>/dev/null || true
     ```

  2. Inspect systemd service units or container entrypoints that generate keys on first boot to confirm they use blocking `getrandom()`
     interfaces rather than reading `/dev/urandom` prior to CRNG initialization.
  3. Verify cloud/hypervisor VM templates attach `virtio-rng` or equivalent paravirtualized entropy devices.
- **Expected Result:** Kernel CSPRNG initializes cleanly from hardware/virtio entropy before cryptographic services generate keys, and no
  key-generation script reads uninitialized entropy pools.
- **Evidence:** Host `dmesg`/entropy device outputs, hypervisor `virtio-rng` template settings, and first-boot key-generation unit files.
- **Remediation:** Enable `virtio-rng` on hypervisor VM templates, deploy kernel jitter-entropy daemons where hardware RNG is absent, and
  ensure key generation relies on `getrandom()` blocking semantics until CRNG initialization completes.
- **References:** NIST SP 800-90A Rev. 1, Section 8.6 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>;
  IETF RFC 4086, Section 4 and Section 5 — <https://www.rfc-editor.org/info/rfc4086>

### CRY-RANDOM-004 DRBG Reseeding Intervals and Fork-Safety Controls

- **Requirement:** User-space DRBGs and application cryptographic pools MUST enforce NIST SP 800-90A reseeding intervals and MUST detect
  process forks (`pthread_atfork`, `MADV_WIPEONFORK`, or PID checks) as well as VM snapshot/clone events so child processes or cloned
  instances never share identical post-fork RNG sequences.
- **Security Objective:** Prevent duplicate keys, nonces, or tokens across forked worker processes or cloned VM snapshots.
- **Risk:** Pre-forked application workers or resumed VM snapshots with identical user-space DRBG state generate identical random numbers,
  causing catastrophic AES-GCM nonce reuse or duplicate session keys.
- **Applicability:** Multi-process application servers (Gunicorn, uWSGI, Nginx workers), OpenSSL-based runtimes, and snapshotted VMs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review cryptographic library versions (OpenSSL 3.x, BoringSSL, libsodium) to confirm built-in fork-safe DRBG protection
     (`MADV_WIPEONFORK` or PID tracking) is active.
  2. Inspect multi-worker application configurations to verify any custom or seeded user-space PRNG/DRBG is initialized post-fork or invokes
     OS `getrandom()` directly.
  3. For golden VM images and live snapshots, verify cloned instances run re-seeding hooks (`vmgenid` or cloud-init RNG reseed) and
     regenerate host/application ephemeral keys on clone boot.
- **Expected Result:** User-space DRBGs automatically reseed on process fork and bounded call intervals, and cloned VMs refresh entropy
  states via `vmgenid` or startup scripts.
- **Evidence:** Crypto library version/fork-protection verification, worker startup code review, and VM snapshot/clone reseed configuration.
- **Remediation:** Upgrade outdated cryptographic libraries lacking fork-safe DRBGs, avoid caching custom PRNG state across `fork()`, and
  enable ACPI `vmgenid` on hypervisors supporting live VM cloning.
- **References:** NIST SP 800-90A Rev. 1, Section 8.6.8 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>;
  IETF RFC 4086, Section 7 — <https://www.rfc-editor.org/info/rfc4086>

### CRY-RANDOM-005 High-Concurrency CSPRNG Resilience Under Load

- **Requirement:** CSPRNG implementations MUST operate cleanly under heavy concurrent demand (such as TLS handshake bursts or concurrent
  login storms) without blocking indefinitely on `/dev/random`, starving application threads, or falling back silently to a
  non-cryptographic generator.
- **Security Objective:** Maintain both unpredictability and high availability under peak cryptographic request concurrency.
- **Risk:** Reading legacy blocking `/dev/random` under heavy load stalls TLS handshakes and session issuance, while insecure fallback code
  silently degrades token randomness during entropy pressure.
- **Applicability:** High-traffic TLS proxies, API gateways, authentication servers, and token-issuing microservices.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Search code and configuration files for legacy `/dev/random` references (as opposed to `getrandom()` or post-boot `/dev/urandom`) or
     insecure fallback branches on RNG errors:

     ```bash
     rg -n "/dev/random\b" <repo-path>
     ```

  2. Confirm that RNG failure paths fail closed (aborting operation cleanly) rather than falling back to timestamp-seeded or weak PRNGs.
  3. Review staging load-test results simulating peak token/TLS generation concurrency to confirm zero RNG blocking latency spikes.
- **Expected Result:** No active services block on legacy `/dev/random`, RNG errors fail closed with zero weak fallbacks, and peak load
  tests confirm stable CSPRNG throughput.
- **Evidence:** Source search outputs, fail-closed RNG wrapper code excerpts, and staging concurrency benchmark metrics.
- **Remediation:** Replace blocking `/dev/random` paths with `getrandom()` or OS CSPRNG APIs, eliminate weak PRNG fallback paths, and verify
  thread-local DRBG scaling under load testing.
- **References:** OWASP ASVS v5.0.0-V11.5.2 — <https://asvs.owasp.org/>;
  NIST SP 800-90A Rev. 1, Section 9 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>

### CRY-RANDOM-006 Continuous Health Testing of Cryptographic RNG Modules

- **Requirement:** Cryptographic modules operating in FIPS 140-3 mode and hardware RNG devices MUST execute power-up Known-Answer Tests
  (KATs) and continuous health tests (repetition count and adaptive proportion tests) on entropy sources, entering an error/fail-closed
  state and alerting operators if health checks fail.
- **Security Objective:** Detect hardware RNG faults, stuck entropy bits, or DRBG implementation corruption before weak random outputs are
  used to generate keys.
- **Risk:** Silent failure of a hardware noise source or DRBG state corruption can produce repeated or constant outputs undetected without
  continuous self-testing.
- **Applicability:** FIPS 140-3 validated HSMs, OS FIPS-mode kernels, and regulated cryptographic workloads.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect HSM and FIPS 140-3 cryptographic module documentation and configuration to confirm power-up KATs and continuous health tests
     are enabled and cannot be bypassed.
  2. Review OS/HSM system logs for RNG self-test initialization pass messages (`fips_mode`, `drbg` KAT status) and verify SIEM alerting is
     configured for any module self-test failure event.
  3. Confirm that cryptographic operations halt (fail closed) if a module enters a FIPS RNG error state.
- **Expected Result:** FIPS 140-3 modules and HSMs execute startup KATs and continuous health checks, fail closed on faults, and alert
  operations upon self-test errors.
- **Evidence:** FIPS module self-test startup logs, HSM health-check status outputs, and SIEM alerting rules for RNG/module failures.
- **Remediation:** Enable FIPS 140-3 validated provider mode on cryptographic modules/HSMs, confirm continuous health testing is active, and
  configure log alerts for cryptographic self-test failures.
- **References:** NIST FIPS 140-3, Section 4.9 — <https://csrc.nist.gov/pubs/fips/140-3/final>;
  NIST SP 800-90A Rev. 1, Section 11 — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-RANDOM-001 | Approved Deterministic Random Bit Generator Usage | Required | `NOT-TESTED` | | | | |
| CRY-RANDOM-002 | Minimum 128-Bit Entropy for Security Tokens | Required | `NOT-TESTED` | | | | |
| CRY-RANDOM-003 | Hardware Entropy Seeding and Early-Boot Readiness | Required | `NOT-TESTED` | | | | |
| CRY-RANDOM-004 | DRBG Reseeding Intervals and Fork-Safety Controls | Recommended | `NOT-TESTED` | | | | |
| CRY-RANDOM-005 | High-Concurrency CSPRNG Resilience Under Load | Recommended | `NOT-TESTED` | | | | |
| CRY-RANDOM-006 | Continuous Health Testing of Cryptographic RNG Modules | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-90A Recommendation for Random Number Generation Using Deterministic Random Bit Generators (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 4086 Randomness Requirements for Security — <https://www.rfc-editor.org/info/rfc4086> — IETF-TRUST-LEGAL
- FIPS 140-3 Security Requirements for Cryptographic Modules (140-3) — <https://csrc.nist.gov/pubs/fips/140-3/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V11 Cryptography — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
