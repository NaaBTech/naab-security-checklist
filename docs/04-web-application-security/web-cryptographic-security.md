# Web Cryptographic Security

## Metadata

- **Checklist ID:** WEB-CRYPTO
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Web applications and APIs that process, store or transmit
  sensitive data and that perform cryptographic operations, including services behind
  a reverse proxy or API gateway
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Cryptographic failures are a leading cause of data exposure in web applications: data
encrypted with the wrong algorithm, keys stored next to the data they protect, tokens
signed with a secret that is committed to source control, and random values drawn from
a non-cryptographic generator all produce the appearance of security without its
substance. This checklist states the requirements that make the use of cryptography in
a web application verifiable: what is protected, how it is protected, which keys are
used, how they are stored and rotated, and how a cryptographic failure is handled
without leaking information. The requirements are implementation-neutral so that they
apply whether the application uses a cloud KMS, a hardware security module, or an
in-process library.

## 2. Scope

**In scope**

- Encryption of data at rest and in transit under the application's control
- Selection and configuration of cryptographic algorithms, modes and key sizes
- Generation of keys, tokens and random values
- Storage, rotation and destruction of cryptographic keys and secrets
- Verification of tokens, signatures and encrypted payloads
- Handling of cryptographic errors and failures
- Prevention of deprecated and broken algorithms

**Out of scope**

- Transport layer configuration of the edge — see
  [02 · Network Security](../02-network-security/index.md)
- Password storage — see
  [Web Password Storage](web-password-storage.md)
- Key management for the host operating system — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- Secrets management for infrastructure — see
  [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Every control applies to any web application or API that performs a cryptographic
operation: encrypting data, signing a token or message, verifying a signature, hashing
a value for security purposes, or generating a random value that must be
unpredictable. A control that the application cannot satisfy because it delegates the
operation entirely to a managed service is recorded as not applicable with a written
justification that names the service and the contract under which it operates. Where
the application both performs and delegates the operation, both paths are assessed.

## 4. Prerequisites

- **Access required:** the application source code and build artefacts, the deployed
  configuration, the key inventory and the key management procedure, and read access
  to the cryptographic store or KMS configuration.
- **Permissions:** read access to the application's secrets and key material, which
  requires the authorisation of the system owner. Active testing that sends a
  malformed payload requires a test environment or a defined scope.
- **Preparation:** identify the data elements that the application protects
  cryptographically, the algorithm and key used for each, and the location in which
  each key is stored. An application whose key inventory is not known cannot be
  assessed for key management.
- **Authorisation:** verification that reads configuration and source code is passive.
  Active tests that submit crafted ciphertext, tokens or random-looking input to a
  live endpoint require written authorisation and a defined test scope.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-CRYPTO-001 … WEB-CRYPTO-009 | Passive configuration, source and record review; active payload tests only in a test environment | No in a test environment; active tests require authorisation |

No control requires a production change. Active tests are performed against a test
deployment or a defined scope with the written authorisation of the system owner.

## 5. Security Checklist

### WEB-CRYPTO-001 Sensitive Data Is Encrypted at Rest and in Transit Under the Application's Control

- **Requirement:** Every data element the application classifies as sensitive is
  encrypted at rest in every store the application writes to, including primary
  databases, object storage, caches, queues, backups and replicas, and is encrypted in
  transit on every hop under a channel the application controls or can verify, with
  the encryption and the key that protects it recorded in the data protection
  register.
- **Security Objective:** A compromise of a storage medium or a network path does not
  expose sensitive data.
- **Risk:** Sensitive data stored or transmitted without encryption is readable by
  anyone who obtains the medium or observes the path, and the absence of an
  inventory of protected data means protection is applied inconsistently and gaps are
  discovered only after a breach.
- **Applicability:** Applies to all sensitive data elements, including personal data,
  credentials, tokens, payment data and business confidential data. The classification
  and the register are organisation-specific.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the data classification and the data protection register, and confirm each
     sensitive data element is listed with its store, its encryption status and the key
     that protects it.
  2. For each store, confirm encryption at rest is enabled and that the encryption
     covers the data element rather than only the volume or the host, by inspecting the
     store configuration and a sample record.
  3. For each network path the data traverses, confirm TLS is enforced and that the
     application refuses a plaintext connection, using a proxy or a client configured
     to disable TLS.
  4. Confirm backups and replicas are covered by the same protection, and that a
     restore from backup does not bypass encryption.
  5. Count the sensitive data elements that are not listed or not encrypted, and
     record them.
- **Expected Result:** Every sensitive data element is encrypted at rest in every
  store and in transit on every path, and the register accounts for each.
- **Evidence:** The data protection register, the store and transit configuration, and
  the sample record inspection.
- **Remediation:** Encrypt the unprotected data elements, add them to the register,
  and confirm the encryption covers the data element rather than only the container.
  Where a store does not support the required encryption, migrate the data to a
  store that does or accept the residual risk in writing with a review date.
- **References:** OWASP ASVS v5.0.0, V11.3.2 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V11.3.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, SC-28,
  Protection of Information at Rest — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, SC-8, Transmission Confidentiality and Integrity —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-CRYPTO-002 Cryptographic Keys Are Managed Across a Defined Lifecycle

- **Requirement:** Every cryptographic key the application uses is governed by a
  documented key management policy that follows a key management standard such as NIST
  SP 800-57, covering generation, registration, distribution, installation, use,
  storage, rotation, revocation, recovery, archival and destruction, and that keys are
  not overshared beyond the number of entities that need them.
- **Security Objective:** Key material is treated as an asset with an owner and a
  lifecycle, so that a key is never orphaned, reused for an incompatible purpose, or
  left in service after it should have been retired.
- **Risk:** A key with no lifecycle is a key that is never rotated, never revoked and
  never destroyed, and a key shared with more entities than its policy allows turns a
  single compromise into a compromise of every system that trusts it.
- **Applicability:** Applies to every key the application uses, including keys held
  in a KMS, a HSM, a configuration store or a secrets manager. Keys held by a
  third-party service are governed by that service's contract and are recorded as
  such.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the key management policy and the key inventory, and confirm each key is
     listed with its purpose, owner, creation date, expiry or rotation date and the
     systems that hold it.
  2. Confirm the policy covers generation, registration, distribution, installation,
     use, storage, rotation, revocation, recovery, archival and destruction, and that
     each stage is assigned to a named role.
  3. Confirm keys are not shared with more entities than their policy allows, and that
     a private key is held by exactly one entity.
  4. Confirm a key cannot be used for a purpose other than the one recorded for it,
     by inspecting the key's usage flags or the application's key selection logic.
  5. Confirm the inventory is reviewed at a defined interval and that a key without a
     recorded owner is a finding.
- **Expected Result:** Every key is inventoried with a lifecycle, an owner and a
  rotation date, and the sharing and usage constraints are enforced.
- **Evidence:** The key management policy, the key inventory, and the review record.
- **Remediation:** Write the missing stages of the policy, assign owners, and bring
  the inventory into line with the policy. Retire any key whose owner cannot be
  identified, and record the reason and the date.
- **References:** OWASP ASVS v5.0.0, V11.1.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V11.1.2 — <https://asvs.owasp.org/> NIST SP 800-57 Part 1 Rev. 5,
  Recommendation for Key Management: Part 1 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### WEB-CRYPTO-003 Cryptographic Algorithms Are Selected From an Approved Set and Configured Defensively

- **Requirement:** The application uses only approved algorithms, modes and key sizes
  for every cryptographic operation: authenticated encryption such as AES-GCM or
  ChaCha20-Poly1305 for confidentiality and integrity, SHA-256 or stronger for
  general hashing, and RSA or ECC with parameters that provide at least 128 bits of
  security, and it never uses ECB mode, PKCS#1 v1.5 padding, or unauthenticated
  CBC.
- **Security Objective:** The protection applied to data cannot be broken by a
  known attack against the algorithm or its mode.
- **Risk:** An algorithm or mode that is known to be broken, or a configuration that
  provides fewer than 128 bits of security, gives an attacker a path to recover the
  plaintext or forge a message, and the failure is silent because the operation
  still succeeds.
- **Applicability:** Applies to every cryptographic operation in the application,
  including those performed by dependencies and by the runtime. An operation that
  uses an algorithm chosen by a third party is recorded with the algorithm and the
  party that chose it.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Search the source and the configuration for cryptographic calls, and record the
     algorithm, mode and key size used by each.
  2. Compare each against the approved set, and confirm no call uses ECB, PKCS#1 v1.5
     padding, unauthenticated CBC, or a hash function weaker than SHA-256 for a
     cryptographic purpose.
  3. Confirm the key size provides at least 128 bits of security for the algorithm
     chosen, using the standard equivalence table.
  4. Confirm the application is designed for crypto agility, so that algorithms, key
     lengths and modes can be reconfigured without a code change, and that keys and
     passwords can be replaced and data re-encrypted.
  5. Run a static analysis pass over the codebase for deprecated cryptographic APIs
     and record the result.
- **Expected Result:** Every cryptographic operation uses an approved algorithm,
  mode and key size, and no deprecated or unauthenticated construction is present.
- **Evidence:** The cryptographic inventory of calls, the approved set document, the
  static analysis result and the crypto agility design note.
- **Remediation:** Replace each non-approved construction with its approved
  equivalent, and validate the change against the encryption and signing flows. Where
  a dependency chooses the algorithm, upgrade or replace the dependency, or constrain
  it to an approved construction.
- **References:** OWASP ASVS v5.0.0, V11.3.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V11.3.2 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V11.2.2 —
  <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V11.2.3 — <https://asvs.owasp.org/>

### WEB-CRYPTO-004 Random Values Are Generated by a CSPRNG

- **Requirement:** Every random number, string, token, nonce and identifier that must
  be unpredictable is generated by a cryptographically secure pseudo-random number
  generator with at least 128 bits of entropy, and no non-cryptographic generator
  is used where unpredictability is required. UUIDv1/v3/v5 are predictable and
  forbidden for such values; UUIDv4 is CSPRNG-generated and unpredictable but
  carries only 122 bits of randomness, so it does not meet the 128-bit floor for
  secrets and tokens.
- **Security Objective:** Values that protect or identify a security-sensitive
  operation cannot be predicted or reproduced by an attacker.
- **Risk:** A value drawn from a predictable source can be enumerated, and a token,
  session identifier or nonce that can be predicted allows an attacker to forge or
  replay the operation it protects. Time-ordered UUIDs (v1/v3/v5) are predictable,
  and even random UUIDv4 falls short of the required 128 bits of entropy.
- **Applicability:** Applies to session identifiers, tokens, nonces, IVs, salts,
  password reset codes, API keys and any value used as a secret or a unique handle
  in a security-sensitive context.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Search the source for random value generation, and record the generator and the
     number of bits produced for each use.
  2. Confirm each security-sensitive use draws from a CSPRNG and produces at least
     128 bits of entropy.
  3. Confirm no use of a non-cryptographic generator, a timestamp, a counter or a
     UUID where unpredictability is required.
  4. Confirm the generator is designed to remain secure under heavy demand, and that
     the application does not exhaust or block on it.
  5. Review the generation of initial passwords and activation codes, and confirm they
     follow the password policy, are generated securely and expire after a short period
     or after first use.
- **Expected Result:** Every security-sensitive random value comes from a CSPRNG with
  at least 128 bits of entropy, and no predictable source is used.
- **Evidence:** The source review of random generation, the generator configuration,
  and the list of values with their source and bit length.
- **Remediation:** Replace each non-cryptographic or low-entropy source with a CSPRNG
  call producing at least 128 bits, and confirm the change against the flows that
  consume the value. Where a system-generated initial secret is involved, confirm it
  cannot become the long-term credential.
- **References:** OWASP ASVS v5.0.0, V11.5.1 — <https://asvs.owasp.org/>; OWASP ASVS
  v5.0.0, V11.5.2 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V6.4.1 —
  <https://asvs.owasp.org/>; NIST SP 800-90A Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final>

### WEB-CRYPTO-005 Tokens and Signed Messages Are Verified Before Use

- **Requirement:** Every token, signature or authenticated message the application
  accepts is verified for its presence and integrity before any of its contents are
  trusted, including digital signatures on JWTs or SAML assertions, and any unsigned
  or invalidly signed assertion is rejected, and replay is prevented by processing
  each assertion only once within its validity period.
- **Security Objective:** A forged, tampered or replayed token cannot be used to gain
  access or change state.
- **Risk:** A token whose signature is not verified, or whose validity is checked
  only after its contents are read, lets an attacker substitute or replay a token and
  take over an account or escalate privilege, and the failure is not visible in the
  application's normal operation.
- **Applicability:** Applies to every token or signed message the application
  accepts, including session tokens, access tokens, reset tokens, webhook payloads and
  assertions from an identity provider.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every point at which the application accepts a token or signed message,
     and record the verification performed at each.
  2. Confirm the signature or MAC is verified before any claim or payload field is
     read, and that an unsigned or invalidly signed input is rejected.
  3. Confirm the verification uses a key or secret that is stored and rotated under
     the key management policy, and that the key is not embedded in client code.
  4. Confirm replay protection: each token or assertion is uniquely processed and
     used only once within its validity period, and a reused value is rejected.
  5. Confirm the validity period, audience and issuer are checked, and that a token
     presented to the wrong audience or after expiry is rejected.
- **Expected Result:** Every accepted token and signed message is verified for
  integrity and validity before use, and replay is rejected.
- **Evidence:** The token handling code, the verification configuration, and the test
  results for unsigned, tampered, expired and replayed inputs.
- **Remediation:** Move verification ahead of any use of the token's contents, and
  reject any input that fails verification. Add replay protection where it is absent,
  and confirm the change against both valid and invalid inputs.
- **References:** OWASP ASVS v5.0.0, V6.8.2 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V6.8.3 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V11.6.1 —
  <https://asvs.owasp.org/>

### WEB-CRYPTO-006 Cryptographic Keys Are Stored Separately From the Data They Protect

- **Requirement:** Cryptographic keys and secrets are stored in a dedicated key store
  or secrets manager, separate from the application data and the application code,
  with access restricted to the service accounts that need them, and no key or secret
  is present in source control, configuration files shipped with the application, or
  client-side code.
- **Security Objective:** Possession of the application data or the codebase does not
  yield the keys that protect them.
- **Risk:** A key stored next to the data it encrypts, or committed to source
  control, is readable by anyone who can read that location, and the encryption
  provides no protection against the most likely attacker.
- **Applicability:** Applies to every key and secret the application uses. Keys held
  by a managed service are stored by that service and are recorded as such.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory every key and secret the application uses, and record where each is
     stored.
  2. Confirm no key or secret is present in source control, by searching the
     repository and its history for known key patterns and high-entropy strings.
  3. Confirm no key or secret is present in configuration files shipped with the
     application or in client-side bundles, by inspecting the build output.
  4. Confirm each key is held in a dedicated store with access restricted to the
     service accounts that need it, and that the store is not the same system that
     holds the encrypted data.
  5. Confirm the store's access configuration is reviewed at a defined interval and
     that any direct access to key material is logged.
- **Expected Result:** No key or secret is in source control or client code, and every
  key is held in a dedicated store with restricted access.
- **Evidence:** The key inventory with storage locations, the repository search
  result, the build output inspection, and the store access configuration.
- **Remediation:** Move any key found in source control or client code into the
  dedicated store, rotate it, and remove it from history. Restrict access to the
  store to the service accounts that need it, and confirm the application still
  operates after the change.
- **References:** OWASP ASVS v5.0.0, V11.1.1 — <https://asvs.owasp.org/> OWASP Top 10
  2025, A04 Cryptographic Failures — <https://top10.owasp.org/2025/> NIST SP 800-57 Part 1
  Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### WEB-CRYPTO-007 Cryptographic Keys Are Rotated on a Defined Schedule and on Compromise

- **Requirement:** Every key and secret has a defined rotation interval and a rotation
  procedure that accounts for the dependency between the key and the data and
  services that use it, and a key is rotated immediately on suspected compromise, and
  retired keys are destroyed rather than retained.
- **Security Objective:** The window in which a compromised key can be used is
  bounded, and a rotation does not break the system it protects.
- **Risk:** A key that is never rotated accumulates exposure, and a rotation that is
  not planned for dependencies fails in production or leaves old data unreadable.
- **Applicability:** Applies to every key and secret the application uses. The
  rotation interval is organisation-specific and is recorded rather than asserted.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm each key has a recorded rotation interval and a rotation procedure, and
     that the interval is justified by the key's purpose and exposure.
  2. Confirm the rotation procedure accounts for the dependency between the key and the
     services and data that use it, including re-encryption of existing data where the
     key protects data at rest.
  3. Confirm the procedure for rotation on suspected compromise, and that it does not
     depend on the compromised key itself.
  4. Confirm retired keys are destroyed and that the destruction is recorded, and that
     no retired key remains in service.
  5. Review the rotation record for the period and confirm every rotation due was
     performed or has a documented exception with a review date.
- **Expected Result:** Every key has a rotation interval and a tested procedure, and
  rotations due in the period were performed.
- **Evidence:** The key inventory with rotation intervals, the rotation procedures,
  and the rotation record for the period.
- **Remediation:** Define the missing intervals and procedures, and test each
  procedure in a non-production environment before relying on it. Rotate any key
  whose interval has lapsed, and record the rotation.
- **References:** OWASP ASVS v5.0.0, V11.2.2 — <https://asvs.owasp.org/> NIST SP
  800-57 Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> NIST SP
  800-53 Rev. 5, SC-12, Cryptographic Key Establishment and Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-CRYPTO-008 Cryptographic Failures Are Handled Without Leaking Information

- **Requirement:** Every cryptographic operation fails securely: errors are handled
  without revealing whether the failure was a padding error, a signature mismatch, a
  decryption failure or a key problem, and no padding oracle, timing side channel or
  error message distinguishes a valid from an invalid input, and all operations are
  constant-time with no short-circuit in comparisons, calculations or returns.
- **Security Objective:** An attacker cannot learn whether a cryptographic input
  was valid by observing the response or its timing.
- **Risk:** A difference in error message, response code or response time between
  a valid and an invalid cryptographic input allows an attacker to decrypt data,
  forge a signature or enumerate valid values, and the attack is invisible in
  application logs.
- **Applicability:** Applies to every cryptographic operation the application
  performs or exposes, including decryption, signature verification and token
  validation.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Identify every endpoint and code path that performs decryption, signature
     verification or token validation.
  2. Submit a set of invalid inputs — bad padding, wrong signature, expired token,
     tampered ciphertext — and record the response code, body and timing for each.
  3. Confirm the response is indistinguishable across failure types, and that no
     error message names the cryptographic failure.
  4. Confirm comparisons of MACs, signatures and tokens are performed in constant
     time, with no short-circuit, by reviewing the code or using a timing tool.
  5. Confirm the application logs the failure without including the input or the key
     material.
- **Expected Result:** Invalid cryptographic inputs produce an indistinguishable
  response and timing, and no information about the failure is disclosed.
- **Evidence:** The test matrix of invalid inputs with response codes, bodies and
  timings, the code review of comparisons, and the log excerpt.
- **Remediation:** Replace the error handling with a single generic failure response,
  replace short-circuit comparisons with constant-time equivalents, and confirm the
  change against the test matrix. Where a dependency performs the comparison, verify
  it is constant-time or wrap it.
- **References:** OWASP ASVS v5.0.0, V11.2.4 — <https://asvs.owasp.org/>; OWASP ASVS
  v5.0.0, V11.2.5 — <https://asvs.owasp.org/>; OWASP Top 10:2025, A04 Cryptographic
  Failures — <https://top10.owasp.org/>

### WEB-CRYPTO-009 Deprecated and Broken Algorithms Are Prevented From Being Used

- **Requirement:** The application prevents the use of deprecated or broken algorithms
  and constructions — including MD5 and SHA-1 for any cryptographic purpose, DES,
  3DES, RC4, ECB mode and PKCS#1 v1.5 padding — by configuration, by dependency
  constraint and by a build-time or runtime check, and maintains a documented
  migration plan to future standards such as post-quantum cryptography.
- **Security Objective:** A deprecated algorithm cannot be introduced or remain in
  use without being detected.
- **Risk:** A deprecated algorithm that is still permitted is eventually used, and a
  migration plan that does not exist is a migration that does not happen, leaving the
  application exposed when the algorithm is broken.
- **Applicability:** Applies to every cryptographic operation and dependency. The set
  of deprecated algorithms is organisation-specific and is recorded in the
  cryptographic policy.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Obtain the cryptographic policy and confirm the list of deprecated algorithms
     and constructions, and the date each was deprecated.
  2. Search the source, the configuration and the dependency tree for each deprecated
     algorithm, and record every occurrence.
  3. Confirm a build-time or runtime check rejects the use of a deprecated algorithm,
     by attempting to configure one and observing the failure.
  4. Confirm the application is designed for crypto agility, so that algorithms,
     modes and key sizes can be reconfigured, upgraded or swapped without a code
     change.
  5. Confirm a documented migration plan exists that outlines the path to new
     standards, including post-quantum cryptography, and that it is reviewed at a
     defined interval.
- **Expected Result:** No deprecated algorithm is in use, a check prevents its
  introduction, and a migration plan exists and is reviewed.
- **Evidence:** The cryptographic policy, the search results, the check
  demonstration, and the migration plan with its review record.
- **Remediation:** Remove each occurrence of a deprecated algorithm, add the check,
  and confirm the application operates with the approved replacement. Write or update
  the migration plan and schedule its review.
- **References:** OWASP ASVS v5.0.0, V11.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V11.1.4 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V11.2.2 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-CRYPTO-001 | Sensitive Data Is Encrypted at Rest and in Transit Under the Application's Control | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-002 | Cryptographic Keys Are Managed Across a Defined Lifecycle | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-003 | Cryptographic Algorithms Are Selected From an Approved Set and Configured Defensively | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-004 | Random Values Are Generated by a CSPRNG | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-005 | Tokens and Signed Messages Are Verified Before Use | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-006 | Cryptographic Keys Are Stored Separately From the Data They Protect | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-007 | Cryptographic Keys Are Rotated on a Defined Schedule and on Compromise | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-008 | Cryptographic Failures Are Handled Without Leaking Information | Required | NOT-TESTED | | | | |
| WEB-CRYPTO-009 | Deprecated and Broken Algorithms Are Prevented From Being Used | Required | NOT-TESTED | | | | |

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
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard v5.0.0 — <https://asvs.owasp.org/> —
  CC BY-SA 4.0
- OWASP Top 10:2025, A04 Cryptographic Failures — <https://top10.owasp.org/> — OWASP
- NIST SP 800-53 Rev. 5 Release 5.2.0, SC-8, SC-12, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, Recommendation for Key Management: Part 1 (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-90A Rev. 1, Recommendation for Random Number Generation Using Deterministic
  Random Bit Generators — <https://csrc.nist.gov/pubs/sp/800/90/a/r1/final> — US Government
  public domain
- OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
