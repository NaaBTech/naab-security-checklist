# Web Password Storage

## Metadata

- **Checklist ID:** WEB-PWDSTORE
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Web applications and APIs that store or verify user
  passwords or comparable long-lived credentials, including services that delegate
  authentication but retain a password store
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A password that is stored as plaintext, as an unsalted hash, or as a fast hash such as
SHA-256 or MD5 is not stored at all: it is published in a form that can be reversed
or matched in milliseconds on commodity hardware. Even a correctly chosen algorithm
fails if its parameters are too weak, its salt is reused or predictable, or its
verification path leaks information through timing or error messages. This checklist
states the requirements for storing and verifying passwords in a web application so
that a compromise of the password store does not yield usable credentials, and so
that the store can be migrated to a stronger construction without forcing every user
to reset their password. The requirements are implementation-neutral and apply
whether the application hashes in process or delegates to a dedicated service.

## 2. Scope

**In scope**

- Selection of the password hashing algorithm and its parameters
- Generation and handling of per-password salts
- Work factor and cost parameters, including memory and parallelism
- Verification of a submitted password against the stored hash
- Migration from a weaker to a stronger hashing construction
- Use of a server-side pepper in addition to the salt

**Out of scope**

- Transport of the password from client to server — see
  [02 · Network Security](../02-network-security/index.md)
- Password policy and composition rules — see
  [Web Authentication](../04-web-application-security/index.md)
- Cryptographic key management — see
  [Web Cryptographic Security](web-cryptographic-security.md)
- Account lockout and brute-force defence — see
  [Web Authentication](../04-web-application-security/index.md)

## 3. Applicability

Every control applies to any web application or API that stores or verifies a user
password or a comparable long-lived credential, including a password store retained
by an application that otherwise delegates authentication. An application that does
not store passwords at all, because it delegates authentication entirely to an
identity provider and retains no credential, records the controls as not applicable
with a written justification naming the provider and the protocol.

## 4. Prerequisites

- **Access required:** the application source code, the password storage schema and a
  sample of stored records, the hashing configuration, and read access to the
  secrets store that holds any pepper.
- **Permissions:** read access to the password store and to the pepper, which
  requires the authorisation of the system owner. Verification that submits passwords
  requires a test environment or a defined scope.
- **Preparation:** identify the hashing algorithm and parameters currently in use,
  the format and length of the stored records, and whether a pepper is applied. An
  application whose password store format is not known cannot be assessed.
- **Authorisation:** verification that reads configuration and source code is
  passive. Active tests that submit passwords to a live endpoint require written
  authorisation and a defined test scope.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-PWDSTORE-001 … WEB-PWDSTORE-006 | Passive configuration, source and record review; active verification tests only in a test environment | No in a test environment; active tests require authorisation |

No control requires a production change. Active tests are performed against a test
deployment or a defined scope with the written authorisation of the system owner.

## 5. Security Checklist

### WEB-PWDSTORE-001 Passwords Are Hashed With an Approved, Computationally Intensive Function

- **Requirement:** Every password the application stores is hashed with an approved,
  computationally intensive key derivation function — Argon2id, bcrypt or scrypt —
  with parameters that balance security and performance, and no password is stored as
  plaintext, as a reversible encryption, or as the output of a general-purpose hash
  such as SHA-256, SHA-1 or MD5.
- **Security Objective:** A compromise of the password store does not yield usable
  passwords, and the cost of an offline attack is high enough to defeat it.
- **Risk:** A password stored as plaintext or as a fast hash is recovered in
  milliseconds, and even a correct algorithm with parameters that are too weak
  leaves the store vulnerable to an offline brute-force attack on commodity
  hardware.
- **Applicability:** Applies to every stored password and comparable credential,
  including passwords in legacy tables and in backups. A store that uses a managed
  hashing service is assessed against the service's algorithm and parameters.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the password storage schema and a sample of stored records, and record
     the algorithm identifier and the parameter string embedded in each record.
  2. Confirm the algorithm is Argon2id, bcrypt or scrypt, and that no record is
     plaintext or the output of a general-purpose hash.
  3. Confirm the parameters meet or exceed the current guidance for the algorithm,
     and that they are recorded in the configuration rather than hard-coded in
     source.
  4. Confirm the application rejects a password that does not meet the policy before
     hashing, and that a password is never logged or returned in an error response.
  5. Count the records that use a non-approved algorithm, and record them for
     migration.
- **Expected Result:** Every stored password uses an approved, computationally
  intensive function with parameters that meet current guidance.
- **Evidence:** The storage schema, the sample records, the hashing configuration,
  and the count of legacy records.
- **Remediation:** Migrate the store to an approved function and parameters, and
  re-hash on next successful authentication where a full migration is not possible.
  Remove any logging or error path that exposes a password.
- **References:** OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, Password Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>

### WEB-PWDSTORE-002 Each Password Uses a Unique, Cryptographically Random Salt

- **Requirement:** Every password is hashed with a unique salt generated by a
  cryptographically secure pseudo-random number generator, of at least 128 bits of
  entropy, and no salt is reused across passwords or derived from the password, the
  username or any predictable value.
- **Security Objective:** Two users with the same password do not share a hash, and
  a precomputed table or a rainbow table cannot be applied to the store.
- **Risk:** A reused or predictable salt lets an attacker build a single table that
  cracks every account that shares it, and the absence of a salt at all reduces the
  store to a lookup against a precomputed hash table.
- **Applicability:** Applies to every stored password. A store that uses a managed
  hashing service is assessed against the service's salt handling.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the stored records and confirm each contains a salt field or an embedded
     salt, and that the salt differs between records.
  2. Confirm the salt is generated by a CSPRNG and is at least 128 bits in length,
     by reviewing the code that creates it.
  3. Confirm no salt is derived from the password, the username, the email address or
     any other predictable input.
  4. Confirm salts are not reused when a password is changed, by checking that a
     password change produces a new salt.
  5. Attempt to find two records with the same salt, and record the result.
- **Expected Result:** Every record has a unique salt of at least 128 bits generated
  by a CSPRNG, and no two records share a salt.
- **Evidence:** The record inspection, the salt generation code, and the duplicate
  salt search result.
- **Remediation:** Replace the salt source with a CSPRNG call producing at least 128
  bits, and re-hash on next successful authentication. Confirm the change against a
  sample of records.
- **References:** OWASP ASVS v5.0.0, V11.5.1 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, Password Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>

### WEB-PWDSTORE-003 The Work Factor Is Set to Resist Offline Attack

- **Requirement:** The cost parameters of the hashing function — memory, iterations
  and parallelism for Argon2id, the cost factor for bcrypt, the CPU and memory cost
  for scrypt — are set so that a single hash takes a substantial and deliberate
  amount of time and memory on the production hardware, and the parameters are
  reviewed and raised as hardware improves.
- **Security Objective:** An attacker who obtains the store cannot test candidate
  passwords faster than the application can verify a legitimate one.
- **Risk:** Parameters that are too low let an attacker test billions of candidates
  per second, and parameters that are never reviewed become too low as hardware
  improves, silently eroding the protection.
- **Applicability:** Applies to every stored password. The specific values are
  hardware and risk specific and are recorded rather than asserted.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the cost parameters in use for each algorithm, and the hardware on which
     they were set.
  2. Measure the time and memory taken to hash a single password on the production
     hardware, and confirm it meets the organisation's threshold.
  3. Confirm the parameters were chosen with reference to current guidance for the
     algorithm and the hardware class.
  4. Confirm the parameters are reviewed at a defined interval and raised as
     hardware improves, and that the review is recorded.
  5. Confirm the verification path uses the same parameters as the hashing path, so
     that verification is not faster than hashing.
- **Expected Result:** Hashing takes a substantial and deliberate time and memory on
  production hardware, and the parameters are reviewed and raised on a defined cycle.
- **Evidence:** The parameter record, the measurement on production hardware, and the
  review record.
- **Remediation:** Raise the parameters to meet the threshold, measure again, and
  confirm verification still completes within the application's timeout. Record the
  new parameters and schedule the next review.
- **References:** OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, Password Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>

### WEB-PWDSTORE-004 Password Verification Is Constant-Time and Leaks No Information

- **Requirement:** Password verification compares the submitted password against the
  stored hash in a way that does not reveal, through the response code, the response
  body or the response time, whether the username exists or whether the password was
  close to correct, and the comparison of the hash is performed in constant time.
- **Security Objective:** An attacker cannot enumerate valid usernames or learn
  whether a guessed password was partially correct.
- **Risk:** A difference in response code, body or timing between a failed and a
  successful authentication lets an attacker enumerate accounts and focus a
  brute-force attack on accounts that exist, and the attack is invisible in
  application logs.
- **Applicability:** Applies to every authentication path that accepts a password,
  including login, password change and password reset.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Submit a valid username with a wrong password, an unknown username with any
     password, and a valid username with a correct password, and record the response
     code, body and timing for each.
  2. Confirm the response code and body are indistinguishable between a wrong
     password and an unknown username.
  3. Confirm the response time is indistinguishable, by repeating each request many
     times and comparing the distributions.
  4. Review the verification code and confirm the hash comparison is performed in
     constant time, with no short-circuit.
  5. Confirm the application logs the failure without including the submitted
     password.
- **Expected Result:** Invalid credentials produce an indistinguishable response and
  timing, and no information about the username or the password is disclosed.
- **Evidence:** The request matrix with response codes, bodies and timings, the code
  review of the comparison, and the log excerpt.
- **Remediation:** Replace the failure response with a single generic message, add a
  constant-time delay or a dummy hash computation for unknown usernames, and replace
  short-circuit comparisons with constant-time equivalents. Confirm the change
  against the request matrix.
- **References:** OWASP ASVS v5.0.0, V6.3.8 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V11.2.4 — <https://asvs.owasp.org/> OWASP Top 10 2021, A07
  Identification and Authentication Failures — <https://top10.owasp.org/>

### WEB-PWDSTORE-005 Password Storage Can Be Migrated Without Forcing a Reset

- **Requirement:** The password store records the algorithm and its parameters with
  each hash, so that a record can be identified and re-hashed on the next successful
  authentication when the algorithm or its parameters change, and a migration path
  exists from any legacy construction to the approved one.
- **Security Objective:** The store can be moved to a stronger construction without
  invalidating every existing password.
- **Risk:** A store that does not record its construction cannot be migrated in
  place, and a migration that forces every user to reset their password is a
  migration that is delayed or abandoned.
- **Applicability:** Applies to every password store that uses more than one
  construction over its lifetime, including stores that contain legacy records.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the stored records and confirm each contains an algorithm identifier
     and its parameters, either embedded in the hash string or in a separate field.
  2. Confirm the verification path reads the identifier and parameters from the
     record and selects the matching verifier, rather than assuming a single
     construction.
  3. Confirm a migration path exists from each legacy construction to the approved
     one, and that re-hashing on next successful authentication is implemented.
  4. Confirm the re-hashed record uses the new construction and parameters, by
     authenticating with a legacy record and inspecting the updated record.
  5. Count the records that remain on a legacy construction, and record them.
- **Expected Result:** Every record carries its construction and parameters, and a
  migration path exists and is exercised.
- **Evidence:** The record inspection, the verification code, the migration
  procedure, and the count of legacy records.
- **Remediation:** Add the algorithm identifier and parameters to the record format,
  implement the verifier selection and the re-hashing on success, and confirm the
  change against a legacy record. Plan the retirement of records that cannot be
  migrated.
- **References:** OWASP ASVS v5.0.0, V11.2.2 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, Password Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html>

### WEB-PWDSTORE-006 A Server-Side Pepper Is Used in Addition to the Salt

- **Requirement:** Where a pepper is used, it is a secret value held outside the
  password store and outside the application database, applied as an HMAC or as an
  additional input to the hashing function, and it is stored in a dedicated secrets
  store with access restricted to the service accounts that need it, and it is
  rotated with a procedure that accounts for the records hashed under the previous
  value.
- **Security Objective:** A compromise of the password store alone does not yield
  hashes that can be attacked offline, because the attacker lacks the pepper.
- **Risk:** A pepper stored in the same database as the hashes provides no
  additional protection, and a pepper that cannot be rotated locks the store into a
  single value for its lifetime.
- **Applicability:** Applies only where a pepper is used. The use of a pepper is
  organisation-specific and is recorded as an architectural decision. An
  application that does not use a pepper records this control as not applicable with
  a written justification.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether a pepper is used, and record the decision and its basis.
  2. If a pepper is used, confirm it is held in a dedicated secrets store, separate
     from the password store and the application database.
  3. Confirm the pepper is applied as an HMAC or as an additional input to the
     hashing function, and not concatenated in a way that weakens the construction.
  4. Confirm access to the pepper is restricted to the service accounts that need it,
     and that access is logged.
  5. Confirm a rotation procedure exists that accounts for the records hashed under
     the previous value, and that the procedure has been tested.
- **Expected Result:** Where a pepper is used, it is stored separately from the
  hashes, applied correctly, and rotatable; where it is not used, the decision is
  recorded.
- **Evidence:** The architectural decision record, the secrets store configuration,
  the hashing code, and the rotation procedure.
- **Remediation:** Move the pepper into a dedicated secrets store if it is not
  already there, and restrict and log access. Write and test the rotation procedure
  before relying on it. Where a pepper is not used and is judged necessary, add it
  with a migration plan.
- **References:** OWASP ASVS v5.0.0, V11.4.4 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, Password Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html> —
  applied as an interpretation; the standard does not mandate a specific mechanism

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-PWDSTORE-001 | Passwords Are Hashed With an Approved, Computationally Intensive Function | Required | NOT-TESTED | | | | |
| WEB-PWDSTORE-002 | Each Password Uses a Unique, Cryptographically Random Salt | Required | NOT-TESTED | | | | |
| WEB-PWDSTORE-003 | The Work Factor Is Set to Resist Offline Attack | Required | NOT-TESTED | | | | |
| WEB-PWDSTORE-004 | Password Verification Is Constant-Time and Leaks No Information | Required | NOT-TESTED | | | | |
| WEB-PWDSTORE-005 | Password Storage Can Be Migrated Without Forcing a Reset | Required | NOT-TESTED | | | | |
| WEB-PWDSTORE-006 | A Server-Side Pepper Is Used in Addition to the Salt | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- OWASP Cheat Sheet Series, Password Storage Cheat Sheet —
  <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html> —
  CC BY-SA 4.0
- OWASP Top 10 2021, A07 Identification and Authentication Failures —
  <https://top10.owasp.org/> — OWASP
- NIST SP 800-63B, Digital Identity Guidelines: Authentication and Lifecycle
  Management — <https://csrc.nist.gov/pubs/sp/800/63/3/final> — US Government
  public domain
- NIST SP 800-132, Recommendation for Password-Based Key Derivation —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
