# Encryption Key Management Checklist

## Metadata

- **Checklist ID:** CRY-KM
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Cloud KMS services, hardware security modules (HSMs), enterprise key vaults, and encrypted workloads
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Strong cryptographic algorithms provide no security if the keys protecting data and signatures are weakly generated, shared across unrelated
functions, stored alongside ciphertext, or never destroyed upon retirement. Improper key custody allows a single application or storage
breach to compromise historical backups, cross-tenant datasets, and trusted signing authorities.

This checklist defines verifiable controls for cryptographic key governance, single-purpose key isolation, FIPS 140-3 validated module
protection, envelope encryption hierarchies, dual-control master key custody, and verifiable key zeroization aligned with NIST SP 800-57
Part 1 Rev. 5, NIST SP 800-57 Part 2 Rev. 1, and FIPS 140-3.

## 2. Scope

**In scope**

- Cryptographic Key Lifecycle Policy and Ownership (`CRY-KM-001`)
- Single-Purpose Cryptographic Key Separation (`CRY-KM-002`)
- FIPS 140-3 Validated Cryptographic Modules and Hardware Key Protection (`CRY-KM-003`)
- Envelope Encryption Hierarchy and Key Wrapping Controls (`CRY-KM-004`)
- Dual-Control Split Knowledge for Master Key Operations (`CRY-KM-005`)
- Secure Key Zeroization and Cryptographic Destruction (`CRY-KM-006`)

**Out of scope**

- Algorithm parameters and cipher selection — see [Cryptographic Algorithms](cryptographic-algorithms.md)
- Scheduled rotation intervals and compromise re-keying workflows — see [Key Rotation](key-rotation.md)
- Application passwords, API tokens, and dynamic credentials — see [Secrets Management](secrets-management.md)
- Database engine transparent data encryption specifics — see [06 · Database Security](../06-database-security/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All organizations operating cryptographic keys across cloud, hybrid, or on-premises environments (`CRY-KM-001`, `CRY-KM-002`).
- All production encryption, signing, and key-wrapping workloads (`CRY-KM-003`, `CRY-KM-004`).
- All root, master, and CA-signing keys requiring elevated custody controls (`CRY-KM-005`).
- All cryptographic keys reaching end of cryptoperiod, decommission, or compromise (`CRY-KM-006`).

## 4. Prerequisites

- **Access required:** Read-only access to key management policies, cloud KMS/HSM IAM policies, key metadata, HSM partition configurations,
  and cryptographic audit logs.
- **Permissions:** Security auditor read permissions on KMS/HSM management planes without permission to export, decrypt, or schedule
  deletion of key material.
- **Preparation:** Obtain the key inventory, KMS key ARNs/IDs (`<kms-key-id>`), HSM cluster identifiers, and documented key management
  policy before inspection.
- **Authorisation:** Verification must be performed with written authorisation of infrastructure and security owners.

### Verification safety

- Inspecting KMS policies, HSM validation certificates, and key usage flags is passive and safe during normal operations.
- Testing key zeroization, deletion scheduling, or quorum revocation MUST ONLY be conducted using dedicated test keys in non-production
  environments to avoid irreversible data loss.

## 5. Security Checklist

### CRY-KM-001 Cryptographic Key Lifecycle Policy and Ownership

- **Requirement:** Organizations MUST maintain a formal cryptographic key management policy aligned with NIST SP 800-57 covering pre-
  operational, operational, post-operational, and destroyed lifecycle states, defining named key custodians, authorized applications, and
  rules prohibiting unauthorized sharing of symmetric or private keys.
- **Security Objective:** Establish clear governance, accountability, and lifecycle rules for every cryptographic key from generation
  through destruction.
- **Risk:** Without documented lifecycle governance and key ownership, orphaned or overshared keys persist indefinitely without rotation or
  access review, increasing breach blast radius.
- **Applicability:** All production and non-production systems using cryptographic keys.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the organizational cryptographic key management policy and confirm it addresses key generation, distribution, storage, usage,
     backup/escrow, rotation, compromise handling, and destruction.
  2. Sample five production keys from the key inventory and verify each records a named technical owner, approved cryptographic purpose,
     allowed data classification, and lifecycle state.
  3. Verify that the policy prohibits sharing private keys across multiple entities and restricts symmetric shared keys strictly to defined
     communicating peers.
- **Expected Result:** An approved, annually reviewed key management policy exists; every sampled production key has an assigned custodian,
  documented purpose, and bounded sharing scope.
- **Evidence:** Approved key management policy document, key ownership register excerpts, and annual review sign-off records.
- **Remediation:** Publish a key management policy aligned with NIST SP 800-57 Part 1 and Part 2, assign explicit owners to all active KMS
  and HSM keys, and decommission unowned keys after impact validation.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 7 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-57 Part 2 Rev. 1, Section 2 — <https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final>;
  OWASP ASVS v5.0.0-V11.1.1 — <https://asvs.owasp.org/>

### CRY-KM-002 Single-Purpose Cryptographic Key Separation

- **Requirement:** Each cryptographic key MUST be restricted to exactly one cryptographic function (for example, encryption/decryption,
  digital signing, key wrapping, or MAC authentication) enforced through technical key-usage attributes in KMS/HSM policies and X.509
  extensions. A single key MUST NOT be reused across distinct functions or environments (such as production and staging).
- **Security Objective:** Prevent cross-protocol and cross-domain attacks where operations under one cryptographic role leak or forge
  outputs under another role.
- **Risk:** Reusing an RSA key for both signing and decryption enables chosen-ciphertext oracle attacks to forge signatures, while sharing
  keys across environments allows non-production compromise to decrypt production data.
- **Applicability:** All KMS keys, HSM key slots, asymmetric key pairs, and symmetric master keys.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query key usage attributes in cloud KMS or HSM management APIs for all active production keys:

     ```bash
     aws kms describe-key --key-id <kms-key-id> --query "KeyMetadata.{KeyUsage:KeyUsage,KeySpec:KeySpec}"
     ```

  2. Inspect IAM and KMS resource policies to verify that encryption keys permit only encrypt/decrypt/generate-data-key actions and signing
     keys permit only sign/verify actions.
  3. Cross-check key identifiers across production and non-production configurations to confirm zero cross-environment key sharing.
- **Expected Result:** Every active key enforces a single `KeyUsage` attribute (`ENCRYPT_DECRYPT`, `SIGN_VERIFY`, or `GENERATE_VERIFY_MAC`),
  and production keys are never referenced in non-production environments.
- **Evidence:** KMS `describe-key` or HSM slot attribute exports, IAM key policies, and environment configuration diffs.
- **Remediation:** Provision separate keys per cryptographic role and per environment, constrain key policies to role-specific actions, and
  migrate dual-purpose workloads before revoking shared keys.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 5.2 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  OWASP ASVS v5.0.0-V11.1.1, v5.0.0-V11.1.2 — <https://asvs.owasp.org/>

### CRY-KM-003 FIPS 140-3 Validated Cryptographic Modules and Hardware Key Protection

- **Requirement:** Root keys, key encryption keys (KEKs), and high-value signing keys MUST be generated, stored, and operated inside FIPS
  140-3 validated hardware security modules (HSMs) or managed KMS services backed by FIPS 140-3 validated HSMs, with non-exportable private
  or master key material. Application cryptographic libraries MUST use validated module implementations.
- **Security Objective:** Anchor cryptographic trust in tamper-resistant hardware boundaries and validated cryptographic implementations
  that protect keys against memory extraction and software defects.
- **Risk:** Software-only key storage on application servers allows host compromises, core dumps, or container escapes to extract plaintext
  master keys undetected.
- **Applicability:** All production KMS keys, CA keys, code-signing keys, and regulated cryptographic workloads.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect KMS key origin and protection level metadata to confirm hardware HSM backing (`Origin: AWS_KMS` or HSM-backed key vault tier)
     and verify that `extractable` / export attributes are disabled.
  2. Obtain the FIPS 140-3 CMVP validation certificate numbers for deployed HSMs and OS/runtime cryptographic modules.
  3. Verify that application workloads call KMS/HSM APIs for KEK/signing operations rather than loading raw plaintext master keys from local
     files.
- **Expected Result:** Production KEKs and signing keys reside inside FIPS 140-3 validated HSMs or KMS backends with export disabled, and
  current CMVP validation references are recorded.
- **Evidence:** KMS key origin metadata, HSM FIPS 140-3 validation certificate references, and application KMS integration configurations.
- **Remediation:** Migrate plaintext software master keys into FIPS 140-3 validated cloud KMS or hardware HSM partitions, disable key export
  flags, and re-encrypt dependent data keys.
- **References:** NIST FIPS 140-3 — <https://csrc.nist.gov/pubs/fips/140-3/final>;
  NIST SP 800-57 Part 1 Rev. 5, Section 6.2 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  OWASP ASVS v5.0.0-V11.2.1 — <https://asvs.owasp.org/>

### CRY-KM-004 Envelope Encryption Hierarchy and Key Wrapping Controls

- **Requirement:** Large datasets and distributed storage systems MUST use a multi-tier envelope encryption hierarchy separating
  HSM-protected Key Encryption Keys (KEKs) from per-object or per-tenant Data Encryption Keys (DEKs). DEKs MUST be cryptographically
  wrapped using approved authenticated key wrapping before storage and MUST NEVER be persisted in plaintext alongside encrypted data.
- **Security Objective:** Minimize exposure of root/KEK material, limit plaintext key lifetimes in memory, and enable scalable per-tenant or
  per-object cryptographic isolation.
- **Risk:** Encrypting massive volumes directly under a single static key increases cryptanalytic exposure, prevents granular tenant
  cryptographic erasure, and requires full dataset re-encryption upon rotation.
- **Applicability:** All cloud storage encryption, application-layer field encryption, backup archives, and multi-tenant data stores.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect data-at-rest encryption architecture and KMS call flows (`GenerateDataKey`, `Encrypt`, `Decrypt`) to confirm DEKs are
     generated dynamically and wrapped by a KMS KEK.
  2. Inspect stored ciphertext records or database metadata columns to verify that only wrapped DEKs and key identifiers (`<kms-key-id>`)
     are persisted, never plaintext DEKs.
  3. Verify that IAM/KMS policies enforce encryption context or Additional Authenticated Data (AAD) binding wrapped DEKs to their owning
     tenant or resource identifier.
- **Expected Result:** Applications use envelope encryption with HSM/KMS-wrapped DEKs bound via encryption context, and no plaintext DEKs
  appear in persistent storage.
- **Evidence:** Application envelope encryption code excerpts, KMS IAM policy conditions, and database schema/metadata inspection records.
- **Remediation:** Refactor direct KEK encryption paths to generate per-record or per-object DEKs wrapped via KMS `GenerateDataKey`, bind
  resource identifiers in AAD/encryption context, and zeroize plaintext DEKs from memory immediately after use.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 5.3 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Key Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-KM-005 Dual-Control Split Knowledge for Master Key Operations

- **Requirement:** Administrative operations on root keys, offline CA keys, and HSM security-officer partitions—including master key
  generation, backup escrow reconstruction, export, and destruction—MUST require dual control and split knowledge using an M-of-N quorum
  (at least 2-of-3) of independent key custodians.
- **Security Objective:** Prevent any single compromised account or malicious insider from unilaterally extracting, reconstructing, or
  destroying foundational trust keys.
- **Risk:** Single-administrator custody over master keys or HSM backups enables silent key theft, unauthorized CA signing, or malicious
  cryptographic ransomware via irreversible key deletion.
- **Applicability:** All hardware HSM clusters, root/subordinate CA key ceremonies, and customer-managed master key escrow operations.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect HSM partition quorum policies and KMS administrative IAM policies to confirm M-of-N approval or multi-party authorization is
     enforced for critical key lifecycle actions.
  2. Review the latest key ceremony scripts and signed witness logs to verify independent custodians hold distinct smartcards, PINs, or key
     shares under split knowledge.
  3. Confirm that no single IAM principal holds simultaneous permissions to administer KMS keys, approve deletions, and read encrypted
     escrow backups.
- **Expected Result:** M-of-N quorum enforcement is technically configured on HSMs and privileged KMS operations, and key ceremony records
  confirm dual-control separation across independent custodians.
- **Evidence:** HSM quorum policy output, IAM separation-of-duties review, and signed key ceremony witness logs.
- **Remediation:** Enable HSM M-of-N quorum authentication, separate KMS key administration from cryptographic data-plane permissions, and
  enforce multi-party approval workflows for key deletion and escrow recovery.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 6.2.2 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-57 Part 2 Rev. 1, Section 4 — <https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final>

### CRY-KM-006 Secure Key Zeroization and Cryptographic Destruction

- **Requirement:** Decommissioned, expired, or compromised cryptographic keys MUST undergo verified zeroization in volatile memory and
  cryptographic destruction across primary HSM slots, KMS backups, and key escrow shares after a documented pending-deletion safeguard
  window, producing tamper-evident destruction records.
- **Security Objective:** Ensure retired key material cannot be recovered from memory, decommissioned hardware, or backup snapshots to
  decrypt previously protected data.
- **Risk:** Residual key material in RAM, unzeroized HSMs, or stale backups allows attackers who later acquire storage media or retired
  appliances to decrypt historical sensitive archives.
- **Applicability:** All retired KMS keys, HSM partitions, ephemeral session keys in memory, and decommissioned cryptographic appliances.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect KMS key deletion configurations to verify mandatory waiting periods (such as 7–30 days) for accidental-deletion protection,
     followed by permanent irreversible key material destruction.
  2. Review HSM decommissioning and key-destruction SOPs to verify cryptographic zeroization of HSM partitions before hardware disposal or
     cloud tenant release.
  3. Inspect application crypto wrappers to confirm plaintext DEKs and private keys are held in mutable buffers and explicitly wiped
     immediately after use where supported by the runtime.
- **Expected Result:** Documented key destruction procedures cover memory zeroization, KMS deletion workflows, and HSM sanitization, with
  audit logs recording completed destructions.
- **Evidence:** KMS deletion audit events, HSM zeroization certificates or runbook logs, and code review excerpts of in-memory key wiping.
- **Remediation:** Implement formal key retirement and zeroization runbooks, enforce waiting-period alerts on KMS `ScheduleKeyDeletion`, and
  update cryptographic wrappers to zeroize temporary key buffers.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 8.3 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-53 Rev. 5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Key Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-KM-001 | Cryptographic Key Lifecycle Policy and Ownership | Required | `NOT-TESTED` | | | | |
| CRY-KM-002 | Single-Purpose Cryptographic Key Separation | Required | `NOT-TESTED` | | | | |
| CRY-KM-003 | FIPS 140-3 Validated Cryptographic Modules and Hardware Key Protection | Required | `NOT-TESTED` | | | | |
| CRY-KM-004 | Envelope Encryption Hierarchy and Key Wrapping Controls | Recommended | `NOT-TESTED` | | | | |
| CRY-KM-005 | Dual-Control Split Knowledge for Master Key Operations | Advanced | `NOT-TESTED` | | | | |
| CRY-KM-006 | Secure Key Zeroization and Cryptographic Destruction | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-57 Part 1 Key Management (Rev. 5) — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 2 Best Practices for Key Management Organizations (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final> — US-GOV-PUBLIC-DOMAIN
- FIPS 140-3 Security Requirements for Cryptographic Modules (140-3) — <https://csrc.nist.gov/pubs/fips/140-3/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V11 Cryptography — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Key Management Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
