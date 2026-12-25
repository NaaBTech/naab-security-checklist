# Web Password Security

## Metadata

- **Checklist ID:** WEB-PWD
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Passwords are the most common credential. Their policy determines how easily they
are guessed, their hashing determines how easily they are recovered, and their
storage determines how easily they are stolen. This checklist states the
requirements for password security in a web application.

## 2. Scope

**In scope**

- Password policy
- Password hashing algorithm selection
- Salt generation
- Work factor configuration
- Password verification
- Password migration
- Password reset security
- Password change security

**Out of scope**

- General authentication — see
  [Web Authentication Security](web-authentication-security.md)
- Multi-factor authentication — see
  [Web Multi-Factor Authentication](web-multi-factor-authentication.md)
- Account enumeration and lockout — see
  [Web Account Abuse Protection](web-account-abuse-protection.md)

## 3. Applicability

Every control applies to every web application that uses passwords.

## 4. Prerequisites

- **Access required:** the application's password policy, the hashing configuration,
  and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the hashing algorithm and work factor in use.
- **Authorisation:** mostly passive configuration/source review; the registration
  attempts in individual controls are active tests requiring test accounts.

### Verification safety

Configuration review is read-only. Registration attempts (length, breach,
and policy probes) MUST use dedicated test accounts in a test/staging
environment where supported, never real user accounts.

## 5. Security Checklist

### WEB-PWD-001 Password Policy Requires Sufficient Length

- **Requirement:** The application requires passwords of at least 15 characters for
  single-factor authentication (at least 8 characters only where the password is
  used exclusively as one factor inside MFA), does not impose a maximum length
  below 64 characters, and does not require specific character classes (NIST
  SP 800-63B-4 §3.1.1.2; ASVS V6.2.1; IAM-PASSWORD-001).
- **Security Objective:** Passwords are long enough to resist guessing.
- **Risk:** A short password is guessed quickly. A maximum length below 64
  prevents the use of passphrases. Character class requirements produce predictable
  patterns.
- **Applicability:** Applies to every web application that uses passwords.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to register (test account) with a password of 14 characters where
     single-factor authentication applies (7 characters where the password is
     only ever one MFA factor).
  2. Confirm that it is rejected.
  3. Attempt to register (test account) with a password of 15 characters
     (8 characters in the MFA-only case).
  4. Confirm that it is accepted.
  5. Attempt to register with a password of 64 characters.
  6. Confirm that it is accepted.
  7. Confirm that no character class requirement is imposed.
- **Expected Result:** Passwords below the applicable minimum (15 single-factor,
  8 MFA-only) are rejected; passwords up to at least 64 characters are accepted
  without character class requirements.
- **Evidence:** The registration form and the test result.
- **Remediation:** Set the minimum to at least 15 characters for single-factor
  authentication (at least 8 characters only where MFA is enforced) and the
  maximum to at least 64, and remove character class requirements.
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.2.1, V6.2.5, V6.2.9 — <https://asvs.owasp.org/>

### WEB-PWD-002 Passwords Are Checked Against Breach Databases

- **Requirement:** The application checks new passwords against a database of known
  breached passwords, and rejects passwords that are found.
- **Security Objective:** A password that is already known to attackers cannot be
  used.
- **Risk:** A password that has been breached is in the attacker's dictionary.
  Rejecting breached passwords removes the most common passwords from the
  attacker's arsenal.
- **Applicability:** Applies to every web application that uses passwords.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to register with a known breached password.
  2. Confirm that it is rejected.
  3. Confirm that the check is performed server-side.
  4. Confirm that the password is not sent to a third party in plaintext.
- **Expected Result:** Breached passwords are rejected.
- **Evidence:** The registration form and the test result.
- **Remediation:** Screen new passwords at registration and password change against a
  breached-password corpus (using privacy-preserving k-anonymity APIs or an offline bloom/hash
  dataset) and reject matches with clear remediation guidance.
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.2.4, V6.2.12 — <https://asvs.owasp.org/>

### WEB-PWD-003 Passwords Are Hashed With a Memory-Hard Function

- **Requirement:** The application hashes passwords with a memory-hard function —
  Argon2id, bcrypt, or scrypt — and does not use a fast hash such as SHA-256 or
  MD5.
- **Security Objective:** A stolen password database cannot be cracked quickly.
- **Risk:** A fast hash is computed in nanoseconds. A memory-hard function takes
  milliseconds and gigabytes of memory, making bulk cracking impractical.
- **Applicability:** Applies to every web application that stores passwords.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the hashing algorithm in use.
  2. Confirm that it is Argon2id, bcrypt, or scrypt.
  3. Confirm that it is not SHA-256, SHA-1, MD5, or any other fast hash.
  4. Confirm that the algorithm is configured with appropriate parameters.
- **Expected Result:** Passwords are hashed with a memory-hard function.
- **Evidence:** The source code and the configuration.
- **Remediation:** Replace fast/legacy hashes (MD5, SHA-1, SHA-256) with Argon2id
  (preferred per OWASP), scrypt, or bcrypt using current OWASP parameter minimums,
  never truncating passwords silently or encrypting instead of hashing.
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### WEB-PWD-004 Password Salts Are Unique and Random

- **Requirement:** Each password is hashed with a unique, cryptographically random
  salt of at least 128 bits, and the salt is stored alongside the hash.
- **Security Objective:** Two identical passwords produce different hashes.
- **Risk:** A password hashed without a salt produces the same hash for the same
  password. An attacker who cracks one hash has cracked every account with that
  password.
- **Applicability:** Applies to every web application that stores passwords.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the salt generation mechanism.
  2. Confirm that the salt is unique per password.
  3. Confirm that the salt is cryptographically random and at least 128 bits.
  4. Confirm that the salt is stored alongside the hash.
- **Expected Result:** Each password has a unique random salt.
- **Evidence:** Password-hashing helper source code and sample hashed database records (synthetic
  test users) showing unique random per-user salts of at least 128 bits.
- **Remediation:** Generate a unique per-password CSPRNG salt of at least 128 bits
  using the password-hashing library's built-in salt generator, and persist it with the
  encoded hash string (never reusing global or static salts).
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V11.4.2, V11.5.1 — <https://asvs.owasp.org/>

### WEB-PWD-005 The Work Factor Is Configured Appropriately

- **Requirement:** The hashing work factor is configured so that hashing takes at
  least 250 milliseconds on the production hardware, and the work factor is reviewed
  annually.
- **Security Objective:** Hashing is slow enough to resist bulk cracking.
- **Risk:** A work factor that is too low makes hashing fast and cracking fast. A
  work factor that is too high makes login slow. The balance must be struck
  deliberately.
- **Applicability:** Applies to every web application that stores passwords.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the work factor in use.
  2. Measure the time taken to hash a password on production hardware.
  3. Confirm that it is at least 250 milliseconds.
  4. Confirm that the work factor is reviewed annually.
- **Expected Result:** Hashing takes at least 250 milliseconds.
- **Evidence:** The configuration and the measurement.
- **Remediation:** Benchmark Argon2id/scrypt/bcrypt parameters on production-equivalent
  hardware, tune memory/time/parallelism so hashing meets the target latency floor (at
  least ~250 ms without enabling DoS), and review parameters annually as hardware scales.
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V11.4.2, V11.4.4 — <https://asvs.owasp.org/>

### WEB-PWD-006 Legacy Password Hashes Are Migrated

- **Requirement:** Passwords hashed with a legacy algorithm are migrated to the
  current algorithm on the next successful login, and the migration is tracked.
- **Security Objective:** No password remains hashed with a weak algorithm.
- **Risk:** An application that never migrates legacy hashes accumulates accounts
  protected by weak algorithms. The migration must happen automatically, on login,
  so that it does not require user action.
- **Applicability:** Applies to every web application that has migrated its
  hashing algorithm.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a migration path exists.
  2. Confirm that it triggers on the next successful login.
  3. Confirm that the migration is tracked.
  4. Confirm that all legacy hashes are eventually migrated.
- **Expected Result:** Legacy hashes are migrated on login.
- **Evidence:** The source code and the migration tracking.
- **Remediation:** Implement transparent re-hashing on successful login to upgrade
  legacy hashes to the current memory-hard algorithm and parameters, record migration
  progress metrics, and force password resets for accounts remaining unmigrated after the
  deprecation deadline.
- **References:** NIST SP 800-63B-4, Section 3.1.1 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V11.2.2 — <https://asvs.owasp.org/>

### WEB-PWD-007 Password Reset Is Secure

- **Requirement:** The password reset flow uses a single-use, time-limited token
  that is delivered to the registered email address, and the token is invalidated
  after use or expiry.
- **Security Objective:** A password reset cannot be performed by anyone other than
  the account owner.
- **Risk:** A reset flow that uses a predictable token, or that does not expire,
  or that does not invalidate the token after use, allows an attacker to reset
  another user's password.
- **Applicability:** Applies to every web application that allows password reset.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Request a password reset.
  2. Confirm that a token is sent to the registered email.
  3. Confirm that the token is single-use.
  4. Confirm that the token expires.
  5. Confirm that the token is invalidated after use.
- **Expected Result:** Password reset uses a single-use, time-limited token.
- **Evidence:** The reset flow and the test result.
- **Remediation:** Generate CSPRNG single-use reset tokens (≥128 bits), store only
  hashes server-side with a short TTL, deliver them exclusively via the verified account
  channel, invalidate tokens atomically on use/expiry, and return generic responses.
- **References:** NIST SP 800-63B-4, Section 4.2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.4.1, V6.4.3 — <https://asvs.owasp.org/>

### WEB-PWD-008 Password Change Requires the Current Password

- **Requirement:** The application requires the current password before a password
  change is accepted, and the change is confirmed by re-authentication.
- **Security Objective:** A password change cannot be performed by anyone who does
  not know the current password.
- **Risk:** A password change that does not require the current password allows an
  attacker who has gained session access to take over the account permanently.
- **Applicability:** Applies to every web application that allows password change.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Attempt to change the password without providing the current password.
  2. Confirm that it is rejected.
  3. Attempt to change the password with the current password.
  4. Confirm that it is accepted.
  5. Confirm that the change requires re-authentication.
- **Expected Result:** Password change requires the current password.
- **Evidence:** The password change form and the test result.
- **Remediation:** Verify the user's current password server-side before accepting a
  password change, enforce CSRF and rate limits on the endpoint, rotate sessions afterward,
  and notify the user via their registered contact channel.
- **References:** NIST SP 800-63B-4, Section 4.2 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; OWASP
  ASVS v5.0.0, V6.2.2, V6.2.3 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-PWD-001 | Password Policy Requires Sufficient Length | Required | NOT-TESTED | | | | |
| WEB-PWD-002 | Passwords Are Checked Against Breach Databases | Required | NOT-TESTED | | | | |
| WEB-PWD-003 | Passwords Are Hashed With a Memory-Hard Function | Required | NOT-TESTED | | | | |
| WEB-PWD-004 | Password Salts Are Unique and Random | Required | NOT-TESTED | | | | |
| WEB-PWD-005 | The Work Factor Is Configured Appropriately | Required | NOT-TESTED | | | | |
| WEB-PWD-006 | Legacy Password Hashes Are Migrated | Required | NOT-TESTED | | | | |
| WEB-PWD-007 | Password Reset Is Secure | Required | NOT-TESTED | | | | |
| WEB-PWD-008 | Password Change Requires the Current Password | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
