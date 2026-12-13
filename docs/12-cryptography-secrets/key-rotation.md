# Key Rotation Checklist

## Metadata

- **Checklist ID:** CRY-ROTATION
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Cloud KMS services, secrets managers, JWT/HMAC issuers, database encryption, and static credential stores
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Every cryptographic key and static secret has a bounded safe operational lifetime (cryptoperiod) determined by data volume encrypted,
exposure risk, and algorithm strength. Keys that are never rotated accumulate massive ciphertext volume under one key, increase the impact
of undetected leakage, and leave operations teams unprepared to re-key systems safely during an active security incident.

This checklist establishes verifiable requirements for cryptoperiod definition, automated KMS key rotation, zero-downtime dual-version
overlap windows, re-encryption of historical data, emergency compromise re-keying playbooks, and static credential rotation cadences
aligned with NIST SP 800-57 Part 1 Rev. 5, NIST SP 800-53 Rev. 5, and OWASP ASVS v5.0.0 V11.

## 2. Scope

**In scope**

- Defined Cryptoperiods by Key Class and Exposure (`CRY-ROTATION-001`)
- Automated Scheduled Encryption Key Rotation (`CRY-ROTATION-002`)
- Zero-Downtime Dual-Version Key Overlap Window (`CRY-ROTATION-003`)
- Data Re-Encryption Upon Key Version Retirement (`CRY-ROTATION-004`)
- Emergency Compromise Key Revocation and Re-Keying Playbook (`CRY-ROTATION-005`)
- Automated Credential and API Secret Rotation Cadence (`CRY-ROTATION-006`)

**Out of scope**

- Key custody, HSM separation, and final destruction procedures — see [Encryption Key Management](encryption-key-management.md)
- X.509 certificate automated renewal and revocation — see [Certificate Management](certificate-management.md)
- TLS Session Ticket Encryption Key (STEK) rotation — see [TLS Configuration](tls-configuration.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All cryptographic keys managed in KMS, HSMs, and secrets vaults (`CRY-ROTATION-001`, `CRY-ROTATION-002`).
- All token signing keys (JWKS), webhook HMAC secrets, and envelope KEKs supporting live rotation (`CRY-ROTATION-003`).
- All encrypted databases, object stores, and long-term data archives (`CRY-ROTATION-004`).
- All production systems relying on cryptographic keys or static API credentials (`CRY-ROTATION-005`, `CRY-ROTATION-006`).

## 4. Prerequisites

- **Access required:** Read-only access to key management policies, KMS automatic rotation settings, JWKS/secret versioning configurations,
  re-encryption job logs, and incident response playbooks.
- **Permissions:** Security auditor read permissions across KMS rotation status, secrets manager rotation schedules, and IR documentation.
- **Preparation:** Obtain the organization's cryptoperiod schedule, list of KMS keys (`<kms-key-id>`), and static credential inventory.
- **Authorisation:** Verification must be performed with written authorisation of system and security owners within the agreed scope.

### Verification safety

- Inspecting KMS rotation schedules, cryptoperiod matrices, and runbooks is passive and safe during normal operations.
- Testing emergency key rotation or disabling legacy key versions MUST ONLY be executed in staging environments unless performed as part
  of an approved production maintenance window.

## 5. Security Checklist

### CRY-ROTATION-001 Defined Cryptoperiods by Key Class and Exposure

- **Requirement:** Organizations MUST define maximum originator-usage and recipient-usage cryptoperiods for every cryptographic key class
  (Root/KEK, DEK, asymmetric signing keys, HMAC secrets, and symmetric data keys) grounded in NIST SP 800-57 Part 1 exposure factors,
  including both calendar limits and encryption invocation volume thresholds (e.g., AES-GCM nonce bounds).
- **Security Objective:** Limit the volume of data and duration of exposure protected by any single cryptographic key version.
- **Risk:** Undefined cryptoperiods allow keys to remain active for years beyond safe invocation or exposure thresholds, magnifying breach
  consequences and cryptanalytic wear-out risks.
- **Applicability:** All production KMS keys, HSM keys, application signing keys, and symmetric secrets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the organizational cryptographic key management standard to verify explicit cryptoperiod tables exist by key type and data
     classification.
  2. Confirm that symmetric AEAD keys specify both a time limit (for example, 90–365 days) and a message/volume ceiling well below cipher
     nonce-collision bounds.
  3. Cross-check five active production keys against their defined cryptoperiods to verify none exceed permitted active usage ages.
- **Expected Result:** Approved cryptoperiod schedules cover all active key classes with both time and usage bounds, and sampled production
  keys are within permitted lifetimes.
- **Evidence:** Approved cryptoperiod policy table, key age inventory report, and sample key creation/last-rotation timestamps.
- **Remediation:** Publish a NIST SP 800-57 aligned cryptoperiod matrix by key class, establish automated age alerts for keys exceeding
  policy thresholds, and schedule rotation for overdue keys.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 5.3.6 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CRY-ROTATION-002 Automated Scheduled Encryption Key Rotation

- **Requirement:** Cloud KMS KEKs, secrets vault transit keys, and symmetric application encryption keys MUST have automated scheduled
  rotation enabled at intervals compliant with defined cryptoperiods (typically <= 365 days for KEKs and <= 90 days for high-volume
  application keys), preserving prior key versions solely for decryption until re-encryption completes.
- **Security Objective:** Ensure cryptographic keys rotate reliably on schedule without human error, operational toil, or service
  interruption.
- **Risk:** Manual key rotation is frequently postponed due to operational fear of breaking decryption, resulting in stagnant multi-year
  keys.
- **Applicability:** All cloud KMS customer-managed keys, Vault transit keys, and symmetric key-wrapping keys.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query cloud KMS or Vault transit configurations to verify automatic rotation is enabled and configured within policy periods:

     ```bash
     aws kms get-key-rotation-status --key-id <kms-key-id>
     ```

  2. For Vault transit or custom key stores, inspect automated rotation timers/controllers and check key version creation timestamps.
  3. Verify that newly encrypted ciphertexts reference the latest active key version (`key_id` / `version`) automatically.
- **Expected Result:** Automated key rotation is enabled across all production encryption keys with rotation periods within policy and
  recent version rollover timestamps verified.
- **Evidence:** KMS `get-key-rotation-status` or Vault transit key metadata outputs showing rotation enabled and current rotation dates.
- **Remediation:** Enable automatic key rotation (`enable-key-rotation`) on cloud KMS keys and schedule automated rotation jobs for Vault
  transit or custom key stores.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 5.3.6 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Key Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-ROTATION-003 Zero-Downtime Dual-Version Key Overlap Window

- **Requirement:** Applications and APIs verifying signed tokens (JWKS/JWT), webhook HMAC signatures, or encrypted payloads MUST support
  simultaneous verification/decryption across at least two active key versions (`current` and `previous` identified by `kid` or version
  prefix) during a defined overlap window prior to retiring the old key version.
- **Security Objective:** Guarantee that key rotation completes seamlessly across distributed consumers without rejecting valid in-flight
  tokens or causing authentication outages.
- **Risk:** Single-key verification designs break live user sessions and API integrations upon rotation, forcing teams either to accept
  downtime or avoid rotating keys altogether.
- **Applicability:** All JWT issuers/verifiers, webhook HMAC providers, session cookie signers, and versioned ciphertext consumers.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect JWKS endpoints, HMAC verification routines, and ciphertext envelope parsers to verify support for multiple concurrent key
     versions (`kid` lookup or sequential fallback across active/grace keys).
  2. Verify that rotation runbooks follow a three-stage rollout: publish new verification key, switch signing to new key, wait for max
     token/session TTL overlap window, then retire old key.
  3. Test a dual-key rotation cycle in staging and confirm tokens signed with both the previous and new `kid` validate cleanly during the
     overlap window.
- **Expected Result:** Systems validate multiple concurrent key versions cleanly via `kid` or envelope metadata, and rotation procedures
  enforce an overlap window exceeding maximum token TTL.
- **Evidence:** JWKS/HMAC dual-key verification code excerpts, rotation SOP steps, and staging rotation test logs.
- **Remediation:** Add `kid` metadata and multi-key lookup arrays to token/HMAC validators, update JWKS publishing to retain the retiring
  public key during token TTL, and document the three-step rollout sequence.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 7 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  IETF RFC 8725, Section 3 — <https://www.rfc-editor.org/info/rfc8725>

### CRY-ROTATION-004 Data Re-Encryption Upon Key Version Retirement

- **Requirement:** Stored ciphertexts and wrapped DEKs encrypted under retired or deprecated KEK versions MUST be re-encrypted or re-wrapped
  under the current active key version via automated background batch jobs or lazy re-encryption on read, enabling old key versions to be
  disabled and destroyed once zero active records depend on them.
- **Security Objective:** Ensure key rotation actually retires historical exposure rather than preserving indefinite decryption reliance on
  every past key version.
- **Risk:** Without re-encryption or DEK re-wrapping, legacy key versions can never be retired or destroyed, leaving historical records
  vulnerable if an old key version was exposed.
- **Applicability:** All persistent databases, object stores, and application-encrypted fields using versioned KEKs or transit keys.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect database schemas or object metadata to verify records track the wrapping key version (`key_version` or `kms_key_id`).
  2. Verify the existence and execution logs of automated batch re-wrapping/re-encryption jobs or lazy-upgrade handlers on read/write.
  3. Query key-version distribution metrics to confirm ciphertexts encrypted under retired key versions drain to zero before key version
     disablement.
- **Expected Result:** Versioned metadata tracks which key protects each record, re-encryption/re-wrapping workflows migrate legacy records,
  and deprecated key versions are disabled once unused.
- **Evidence:** Re-encryption job configs/logs, key-version telemetry counts, and lazy re-wrapping code excerpts.
- **Remediation:** Implement envelope DEK re-wrapping (`ReEncrypt`) batch workers triggered after KEK rotation, track ciphertext key
  versions in storage metadata, and disable old versions once telemetry confirms zero dependencies.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 8 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  OWASP ASVS v5.0.0-V11.2.2 — <https://asvs.owasp.org/>

### CRY-ROTATION-005 Emergency Compromise Key Revocation and Re-Keying Playbook

- **Requirement:** Organizations MUST maintain and periodically test an emergency key compromise playbook detailing immediate revocation,
  out-of-band key rotation, invalidation of active sessions/tokens signed by the compromised key, and downstream re-encryption within
  defined incident response SLAs.
- **Security Objective:** Enable rapid containment of key compromise incidents without improvisation, minimizing attacker dwell time and
  unauthorized decryption or token forgery.
- **Risk:** Improvised emergency rotations during an active breach frequently omit secondary caches, backup keys, or active session stores,
  allowing attackers to retain access even after primary rotation.
- **Applicability:** All production KMS keys, JWT/session signing keys, webhook secrets, and service credentials.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the emergency key-compromise runbook and verify it includes step-by-step commands to disable compromised key versions, generate
     replacements, purge JWKS/key caches, and invalidate issued sessions.
  2. Confirm that escalation paths cover both internal infrastructure keys and third-party vendor/SaaS API keys.
  3. Inspect tabletop exercise or non-production emergency rotation drill records from the past 12 months confirming execution within target
     RTO.
- **Expected Result:** A documented, current emergency compromise playbook covers revocation, cache invalidation, and session purging, and
  has been exercised within the past year.
- **Evidence:** Approved compromise re-keying playbook, third-party key contact list, and tabletop/drill after-action reports.
- **Remediation:** Author an emergency key revocation and re-keying runbook covering all key classes, document cache/session invalidation
  steps, and run an annual non-production emergency rotation drill.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 8.2 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CRY-ROTATION-006 Automated Credential and API Secret Rotation Cadence

- **Requirement:** Where static credentials—such as legacy database passwords, third-party SaaS API keys, webhook shared secrets, and
  break-glass tokens—cannot be replaced with dynamic short-lived credentials, they MUST undergo automated scheduled rotation (typically <=
  90 days) via secrets-manager rotation Lambdas/workers with overlap validation.
- **Security Objective:** Bound the exposure window of unavoidable static secrets and detect broken rotation dependencies proactively.
- **Risk:** Unrotated static API keys and database passwords accumulate across employee turnovers and vendor integrations, becoming
  high-value persistent entry points.
- **Applicability:** All static application credentials, third-party integration tokens, and break-glass secrets in secrets vaults.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the secrets manager inventory for all static secrets and verify automated rotation schedules
     (`RotationEnabled: true` **and** `AutomaticallyAfterDays <= 90` — listing rotation-disabled secrets alone
     evidences neither):

     ```bash
     aws secretsmanager list-secrets --query "SecretList[?RotationEnabled==\`false\` || AutomaticallyAfterDays > \`90\`].Name"
     ```

     Every secret returned must either be remediated or be a documented manual-rotation exception (step 3).

  2. Inspect rotation worker logs to confirm recent scheduled rotations succeeded without fallback to stale credentials.
  3. Verify that any third-party credential requiring manual vendor-portal rotation has automated expiry reminders and documented dual-key
     swap steps.
- **Expected Result:** Automated rotation is enabled for supported static secrets with <= 90-day cadences; unsupported third-party tokens
  have tracked manual rotation tickets and alerts.
- **Evidence:** Secrets manager rotation configuration exports, rotation worker execution logs, and tracked exception/reminder records.
- **Remediation:** Enable secrets manager automatic rotation using dual-user/dual-key rotation functions, configure <= 90-day rotation
  intervals, and establish calendar/ticket automation for manual third-party API keys.
- **References:** NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-ROTATION-001 | Defined Cryptoperiods by Key Class and Exposure | Required | `NOT-TESTED` | | | | |
| CRY-ROTATION-002 | Automated Scheduled Encryption Key Rotation | Required | `NOT-TESTED` | | | | |
| CRY-ROTATION-003 | Zero-Downtime Dual-Version Key Overlap Window | Recommended | `NOT-TESTED` | | | | |
| CRY-ROTATION-004 | Data Re-Encryption Upon Key Version Retirement | Recommended | `NOT-TESTED` | | | | |
| CRY-ROTATION-005 | Emergency Compromise Key Revocation and Re-Keying Playbook | Required | `NOT-TESTED` | | | | |
| CRY-ROTATION-006 | Automated Credential and API Secret Rotation Cadence | Required | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-57 Part 1 Key Management (Rev. 5) — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), IA-5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- IETF RFC 8725 JSON Web Token Best Current Practices — <https://www.rfc-editor.org/info/rfc8725> — IETF-TRUST-LEGAL
- OWASP Application Security Verification Standard (5.0.0), V11 Cryptography — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Key Management and Secrets Management Cheat Sheets — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
