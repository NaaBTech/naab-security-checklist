# Password Policies Checklist

## Metadata

- **Checklist ID:** IAM-PASSWORD
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise identity providers, Active Directory, web applications, and local authentication stores
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Legacy password policies built around short arbitrary complexity quotas and mandatory 90-day rotation drive users toward
predictable substitutions, incremental patterns, and sticky-note reuse—weakening security while increasing operational
friction. Modern authentication standards replace guesswork heuristics with length, compromised-password screening,
passphrase usability, and strong memory-hard hashing.

This checklist codifies password policy, validation, and verifier storage controls aligned with NIST SP 800-63B-4
(July 2025), OWASP ASVS v5.0.0, and the OWASP Password Storage Cheat Sheet.

## 2. Scope

**In scope**

- Minimum Length Standards and Support for Long Passphrases (`IAM-PASSWORD-001`)
- Breached Password Corpus and Context-Specific Blocklist Screening (`IAM-PASSWORD-002`)
- Removal of Arbitrary Complexity Rules and Periodic Rotation Mandates (`IAM-PASSWORD-003`)
- Password Manager Compatibility, Paste Support, and Safe Input Handling (`IAM-PASSWORD-004`)
- Memory-Hard Password Hashing and Cryptographic Salt Storage Controls (`IAM-PASSWORD-005`)
- Initial Activation Credentials and Current-Password Verification on Change (`IAM-PASSWORD-006`)

**Out of scope**

- Multi-factor authentication and passwordless WebAuthn adoption (see
  [Multi-Factor Authentication](multi-factor-authentication.md))
- Password reset and forgotten-credential recovery workflows (see
  [Account Recovery Security](account-recovery-security.md))
- Non-human service account secret vaulting (see [Service Accounts](service-accounts.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-PASSWORD-001 through IAM-PASSWORD-006:** Apply to all enterprise identity directories, Active Directory domains,
  and custom web or API systems that accept or store user passwords.
- Where systems operate purely passwordless via WebAuthn/FIDO2 passkeys with passwords removed, password-creation
  controls may be documented as `N/A` with verification confirming password auth is disabled.

## 4. Prerequisites

- **Access required:** Read-only access to Active Directory fine-grained password policies, IdP password protection
  settings, application password validation code, and backend credential storage schemas.
- **Permissions:** Domain Read, Security Reader, or application source and configuration audit permissions.
- **Preparation:** Gather documented password policies, context-specific word lists, and hashing algorithm parameters.
- **Authorisation:** Verification must be performed with written authorization of the identity and application owners
  within the agreed assessment boundary.

### Verification safety

- Policy inspection, Group Policy reads, and codebase configuration audits are passive and safe for production.
- Password-change validation tests and breached-corpus rejection checks MUST run solely against test accounts in staging
  or approved test windows without exposing real user credentials.

## 5. Security Checklist

### IAM-PASSWORD-001 Minimum Length Standards and Support for Long Passphrases

- **Requirement:** User-chosen passwords MUST be at least 8 characters in length when paired with MFA, and MUST enforce
  at least 15 characters where password-only authentication remains permitted (or as recommended baseline). Systems MUST
  accept passwords of at least 64 characters without silent truncation, whitespace stripping, or character transformation.
- **Security Objective:** Prioritize password entropy through length and support multi-word passphrases and generated
  high-entropy strings.
- **Risk:** Short length limits, bcrypt 72-byte truncation bugs, or arbitrary maximum caps reject strong password
  manager outputs and allow offline cracking or online brute-forcing.
- **Applicability:** All identity directories, enterprise IdPs, and applications accepting password authentication.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query Active Directory Domain Password Policy and Fine-Grained Password Policies for `MinPasswordLength`:

     ```powershell
     Get-ADDefaultDomainPasswordPolicy | Select-Object MinPasswordLength,PasswordHistoryCount
     ```

  2. Inspect application validation rules and backend hashing pre-processing to confirm passwords up to at least 64
     characters (128+ recommended) are accepted and verified verbatim without silent truncation or case folding.
  3. In staging, set a 64-character test passphrase containing spaces and verify authentication fails if the final
     character is altered.
- **Expected Result:** Minimum length meets policy (>=8 with MFA, >=15 recommended/single-factor), passwords >=64
  characters are permitted, and full-length exact matching is enforced.
- **Evidence:** AD/IdP password policy output, application validation rule excerpt, and staging 64-character test log.
- **Remediation:** Raise minimum password lengths in directory and application validators, remove artificial upper caps
  below 64 characters, and ensure pre-hashing handles arbitrary lengths safely without silent truncation.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP ASVS v5.0.0-V6.2.1, v5.0.0-V6.2.8, v5.0.0-V6.2.9 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>

### IAM-PASSWORD-002 Breached Password Corpus and Context-Specific Blocklist Screening

- **Requirement:** Passwords submitted during registration, onboarding, or password change MUST be screened against a
  corpus of known breached passwords, at least the top 3,000 common passwords matching policy length, and a documented
  context-specific blocklist (organization names, product names, usernames, and domain terms).
- **Security Objective:** Prevent users from selecting compromised or trivially guessable passwords targeted in
  credential stuffing and dictionary attacks.
- **Risk:** Even 15-character passwords drawn from breached dumps, pop culture phrases, or company-name variations are
  immediately cracked by adversary dictionaries.
- **Applicability:** All enterprise identity directories, IdP self-service password portals, and custom user stores.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query enterprise IdP and Active Directory password protection settings (e.g., Entra Password Protection) to confirm
     both global banned-password checking and custom context-specific lists are active in Enforce mode:

     ```powershell
     Get-MgDirectorySetting | Where-Object { $_.DisplayName -eq 'Password Rule Settings' } |
       Select-Object -ExpandProperty Values
     ```

  2. Inspect custom application registration and password-change endpoints to verify breached-password API screening
     (such as k-anonymity SHA-1 prefix checks) and context-specific blocklist enforcement.
  3. In staging, attempt to register a known breached 16-character passphrase and an organization-name variant; confirm
     both are rejected with clear guidance.
- **Expected Result:** Both known-breached passwords and documented context-specific terms are blocked at registration
  and password change.
- **Evidence:** IdP password protection configuration export, documented context blocklist, and staging rejection logs.
- **Remediation:** Deploy Entra Password Protection or equivalent directory filter in Enforce mode, maintain a documented
  context-specific word list, and integrate k-anonymity breached-password screening into custom applications.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP ASVS v5.0.0-V6.1.2, v5.0.0-V6.2.4, v5.0.0-V6.2.11, v5.0.0-V6.2.12 — <https://asvs.owasp.org/>

### IAM-PASSWORD-003 Removal of Arbitrary Complexity Rules and Periodic Rotation Mandates

- **Requirement:** Password policies MUST NOT enforce arbitrary character composition quotas (requiring upper, lower,
  digits, and special characters) and MUST permit all printable Unicode characters including spaces. Passwords MUST NOT
  be subjected to periodic time-based expiration; rotation MUST be triggered only upon confirmed or suspected compromise
  or user-initiated change.
- **Security Objective:** Eliminate counterproductive complexity patterns and predictable rotation habits while focusing
  user effort on long, unique, unbreached passphrases.
- **Risk:** Mandatory 90-day expiration and rigid composition rules cause users to increment trailing digits (`Spring2026!`)
  and write down or reuse passwords across sites, degrading net security.
- **Applicability:** All enterprise directories, cloud IdPs, and applications managing user passwords.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect AD domain password policy and IdP password expiration policies to verify `MaxPasswordAge` is disabled (no
     periodic expiration) and `ComplexityEnabled` composition rules are removed where length + blocklisting govern:

     ```powershell
     Get-ADDefaultDomainPasswordPolicy | Select-Object ComplexityEnabled,MaxPasswordAge
     ```

  2. Query cloud IdP password policy settings to confirm `PasswordValidityPeriodInDays` is unlimited (`2147483647` or
     never-expire policy).
  3. Inspect application UI/API regex validators to verify arbitrary character-class restrictions are absent and Unicode
     plus whitespace characters are accepted.
- **Expected Result:** Arbitrary composition rules and periodic password rotation mandates are disabled; spaces and
  Unicode characters are permitted; rotation triggers only on compromise signals.
- **Evidence:** Directory and cloud IdP policy exports plus application password validator code inspection output.
- **Remediation:** Disable periodic password expiry in AD and IdP settings once breached-password screening and MFA are
  active, remove composition regexes, and bind forced resets strictly to compromise detections.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP ASVS v5.0.0-V6.2.5, v5.0.0-V6.2.10 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>

### IAM-PASSWORD-004 Password Manager Compatibility, Paste Support, and Safe Input Handling

- **Requirement:** Authentication and password-change forms MUST use masked password inputs (`type="password"`), MUST
  allow users to paste passwords from external password managers, and MUST NOT disable browser autofill helpers. Forms
  MAY offer a client-side reveal toggle for user verification while preventing caching in browser history or logs.
- **Security Objective:** Encourage adoption of unique, randomly generated high-entropy passwords via password managers.
- **Risk:** Blocking paste or autofill forces users to type memorable, lower-entropy passwords manually and encourages
  password reuse across applications.
- **Applicability:** All web and mobile user authentication, registration, and password-change interfaces.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect HTML/JS templates and mobile UI components for login, registration, and password reset forms to verify
     `onpaste="return false"`, clipboard blockers, and `autocomplete="off"` workarounds are absent.
  2. Verify password input elements specify `type="password"` and appropriate `autocomplete` hints (`current-password`
     and `new-password`).
  3. Test pasting a 32-character generated string from a password manager into login and password-change fields in a
     browser session.
- **Expected Result:** Password inputs mask entries, permit clipboard paste and password manager autofill, and operate
  cleanly without truncating pasted values.
- **Evidence:** Frontend form markup excerpt and browser compatibility verification log.
- **Remediation:** Remove clipboard/paste event blockers, set `type="password"` and standard `autocomplete` attributes,
  and ensure mobile text fields permit password manager integration.
- **References:** OWASP ASVS v5.0.0-V6.2.6, v5.0.0-V6.2.7, v5.0.0-V6.2.8 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-PASSWORD-005 Memory-Hard Password Hashing and Cryptographic Salt Storage Controls

- **Requirement:** Stored password verifiers MUST be hashed using an approved memory-hard key derivation function—Argon2id
  (preferred) or scrypt meeting OWASP Password Storage Cheat Sheet work factors, or PBKDF2-HMAC-SHA256 (>=600,000
  iterations) only where FIPS validation constrains choice—combined with a unique per-password CSPRNG salt of at least
  128 bits. Plaintext, reversible encryption, unsalted hashes, MD5, and SHA-1 are strictly prohibited.
- **Security Objective:** Maximize resistance to offline GPU/ASIC cracking if password verifier databases are exposed.
- **Risk:** Fast or unsalted password hashes allow attackers who obtain a database backup or SQL dump to recover user
  passwords at billions of guesses per second.
- **Applicability:** All custom applications, self-hosted identity servers, and legacy local credential databases.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect application authentication source code and configuration to identify the password hashing library and exact
     cost parameters (memory, iterations, parallelism, salt length).
  2. Inspect a sample of stored verifier hashes in a non-production database to confirm structured modern prefixes
     (such as `$argon2id$` or `$2b$`) and distinct per-user salts.
  3. Confirm no legacy unsalted, MD5, SHA-1, or encrypted password columns exist in active schemas.
- **Expected Result:** All active password verifiers use Argon2id or approved KDF parameters with unique >=128-bit salts;
  zero legacy weak hashes or reversible passwords remain.
- **Evidence:** Hashing configuration excerpt, sanitized non-production hash format sample, and migration audit note.
- **Remediation:** Migrate password hashing to Argon2id with OWASP-recommended parameters, enforce transparent re-hashing
  on next login for legacy hashes, and invalidate unmigrated legacy verifiers after transition deadline.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>;
  NIST SP 800-53 Rev. 5, IA-5(1) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-PASSWORD-006 Initial Activation Credentials and Current-Password Verification on Change

- **Requirement:** System-generated initial passwords or onboarding activation codes MUST be generated via CSPRNG, comply
  with password policy length, expire promptly or immediately after single use, and MUST force replacement upon first
  authentication. User-initiated password changes MUST require verification of the current password alongside any active
  MFA session policy.
- **Security Objective:** Prevent onboarding credential reuse, pre-hijacking of dormant initial accounts, and unauthorized
  password changes on unattended authenticated sessions.
- **Risk:** Predictable initial passwords (`Welcome2026!`) or password-change endpoints lacking current-password checks
  enable instant takeover of newly provisioned or momentarily unattended accounts.
- **Applicability:** All workforce onboarding workflows, IdP temporary access passes, and application password-change UIs.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect user provisioning scripts and IdP Temporary Access Pass (TAP) policies to confirm initial secrets are
     CSPRNG-generated, single-use, time-bounded, and require immediate password set or FIDO2 enrollment on first use.
  2. Inspect self-service password-change code and API endpoints to verify both `current_password` and `new_password`
     are required and validated server-side.
  3. In staging, attempt to log in repeatedly with an initial secret or call the password-change API omitting the current
     password; verify rejection.
- **Expected Result:** Initial activation secrets are random, single-use, and short-lived; password changes reject
  requests lacking valid current-password verification.
- **Evidence:** Provisioning/TAP policy export, password-change handler inspection note, and staging test logs.
- **Remediation:** Replace static default onboarding passwords with short-lived CSPRNG activation tokens or Temporary
  Access Passes, and enforce current-password checks on all password-change endpoints.
- **References:** OWASP ASVS v5.0.0-V6.2.2, v5.0.0-V6.2.3, v5.0.0-V6.4.1 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-PASSWORD-001 | Minimum Length Standards and Support for Long Passphrases | Required | `NOT-TESTED` | | | | |
| IAM-PASSWORD-002 | Breached Password Corpus and Context-Specific Blocklist Screening | Required | `NOT-TESTED` | | | | |
| IAM-PASSWORD-003 | Removal of Arbitrary Complexity Rules and Periodic Rotation Mandates | Required | `NOT-TESTED` | | | | |
| IAM-PASSWORD-004 | Password Manager Compatibility, Paste Support, and Safe Input Handling | Recommended | `NOT-TESTED` | | | | |
| IAM-PASSWORD-005 | Memory-Hard Password Hashing and Cryptographic Salt Storage Controls | Required | `NOT-TESTED` | | | | |
| IAM-PASSWORD-006 | Initial Activation Credentials and Current-Password Verification on Change | Required | `NOT-TESTED` | | | | |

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

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-63B-4 Authentication and Authenticator Management (4) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
