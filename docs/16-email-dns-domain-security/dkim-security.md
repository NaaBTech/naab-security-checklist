# DKIM Security Checklist

## Metadata

- **Checklist ID:** EDM-DKIM
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Outbound MTAs, cloud email providers, third-party SaaS senders, and
  inbound verification gateways
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

DomainKeys Identified Mail (`RFC 6376`) provides cryptographic domain attribution and message
integrity across email forwarding paths where IP-based SPF checks break. Weak key sizes
(`<2048`-bit RSA), deprecated `rsa-sha1` signatures (`RFC 8301`), omitted header signing or
unsignable duplicate headers, shared keys across multiple providers, stale unrotated selectors, and
unchecked inbound body-length tags (`l=`) allow attackers to forge messages or replay altered
content under a valid signature.

This checklist establishes verifiable requirements for DKIM algorithms (`RFC 8301`, `RFC 8463`),
header coverage and oversigning, per-service selector isolation, key custody and rotation, null
key (`p=`) revocation, and inbound signature verification aligned with RFC 6376 and NIST SP
800-177 Rev. 1.

## 2. Scope

**In scope**

- DKIM cryptographic signing algorithms and key strengths (`EDM-DKIM-001`)
- Canonicalization, mandatory header coverage, and oversigning (`EDM-DKIM-002`)
- Per-service selector isolation and non-shared signing keys (`EDM-DKIM-003`)
- DKIM signing key storage protection and scheduled rotation (`EDM-DKIM-004`)
- DNS DKIM key record hygiene, flags, and selector revocation (`EDM-DKIM-005`)
- Inbound DKIM verification and signature-tampering protections (`EDM-DKIM-006`)

**Out of scope**

- Envelope IP authorization (`SPF`) — see [SPF Security](spf-security.md) (`EDM-SPF`)
- DMARC domain alignment policies and reporting — see [DMARC Security](dmarc-security.md)
  (`EDM-DMARC`)
- General KMS master-key governance — see
  [Encryption Key Management](../12-cryptography-secrets/encryption-key-management.md) (`CRY-KM`)

## 3. Applicability

- **Outbound signing controls (`EDM-DKIM-001`–`EDM-DKIM-005`):** Bind to every self-managed MTA,
  cloud email platform, and third-party SaaS application authorized to send mail under any owned
  domain.
- **Inbound verification control (`EDM-DKIM-006`):** Binds to all inbound Secure Email Gateways and
  receiving MTAs evaluating DMARC or spam/phishing signals.

## 4. Prerequisites

- **Access required:** Public DNS query access to `<selector>._domainkey.<domain>` TXT records,
  test email headers (`DKIM-Signature:`), outbound MTA/SaaS signing configurations, and KMS/key
  store metadata.
- **Permissions:** Auditor read permissions on DNS zones, SEG policies, and SaaS mail settings; no
  direct read access to private DKIM keys is required.
- **Preparation:** Obtain the authoritative list of active DKIM selectors across all mail streams.
- **Authorisation:** Passive DNS queries and inspecting sample outbound message headers require
  written system owner approval within scope.

### Verification safety

- Inspecting DNS `_domainkey` TXT records and parsing existing `DKIM-Signature` message headers
  are passive and safe for production operations.
- Selector key rotation checks must follow pre-publish validation before retiring live selectors
  to avoid transient DMARC quarantine/rejection of legitimate mail.

## 5. Security Checklist

### EDM-DKIM-001 Modern Cryptographic Signing Algorithms & Minimum Key Strengths

- **Requirement:** Outbound DKIM signatures MUST use `rsa-sha256` with at least 2048-bit RSA keys
  (`RFC 8301` §3.1–3.2) or `ed25519-sha256` (`RFC 8463` where supported by the MTA/receiver base);
  `rsa-sha1` MUST NOT be used for signing (`RFC 8301` §3.1), and RSA keys below 2048 bits MUST
  be rejected or rotated.
- **Security Objective:** Prevent cryptographic collision or factorization attacks capable of
  forging DKIM signatures.
- **Risk:** 1024-bit RSA keys have been publicly factored, and SHA-1 suffers practical collision
  weaknesses, allowing adversaries to impersonate domains with valid DKIM passes.
- **Applicability:** All outbound signing servers, cloud email relays, and SaaS mail providers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all active `<selector>._domainkey.<domain>` `TXT` records, decode Base64 `p=` public
     keys (`openssl rsa -pubin -text -noout`), and verify RSA modulus size is `>= 2048` bits (or
     Ed25519 OID) and `h=` (if present) excludes `sha1`.
  2. Inspect sample `DKIM-Signature` headers across each mail stream confirming `a=rsa-sha256` or
     `a=ed25519-sha256` and zero `rsa-sha1` signatures.
- **Expected Result:** Every active selector uses `>= 2048`-bit RSA or Ed25519 keys with SHA-256;
  zero `rsa-sha1` or `<2048`-bit keys remain published or active.
- **Evidence:** DNS `_domainkey` TXT dumps, decoded modulus sizes, and outbound `DKIM-Signature`
  header samples.
- **Remediation:** Generate new 2048-bit (or Ed25519) signing keys, publish new selectors, switch
  signers, and revoke deprecated selectors (`EDM-DKIM-005`).
- **References:** IETF RFC 8301, *Cryptographic Algorithm and Key Usage Update to DKIM* —
  <https://www.rfc-editor.org/info/rfc8301>; IETF RFC 8463 —
  <https://www.rfc-editor.org/info/rfc8463>; IETF RFC 6376 —
  <https://www.rfc-editor.org/info/rfc6376>

### EDM-DKIM-002 Canonicalization, Oversigning, and Mandatory Header Coverage

- **Requirement:** DKIM signing profiles SHOULD specify `c=relaxed/relaxed` (or `relaxed/simple`
  where transit robustness allows) and MUST sign the `From` header (`RFC 6376` §5.4) along with
  essential message context (`To`, `Subject`, `Date`, `Message-ID`, `MIME-Version`, `Content-Type`)
  and oversign singleton security headers (listing `From`, `Subject`, `Reply-To`, `To`, `Date`
  again in `h=`) to prevent unsigned duplicate-header injection attacks.
- **Security Objective:** Prevent attackers from appending a malicious second `From` or `Subject`
  header to an already-signed email without invalidating its DKIM signature.
- **Risk:** If `h=` does not repeat (`oversign`) singleton headers or omit security-critical fields,
  an attacker can prepend a spoofed `Reply-To:` or second `From:` header that survives DKIM
  verification in non-oversigned pipelines.
- **Applicability:** Self-managed DKIM signers (OpenDKIM, Rspamd, MTA signers) and configurable
  relay platforms.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect outbound `DKIM-Signature` headers across each mail stream and examine the `c=` and
     `h=` tag lists.
  2. Verify `from` is present and repeated (e.g., `from:...:from`), alongside `subject`, `to`,
     `date`, `reply-to`, `mime-version`, and `content-type`.
  3. Confirm the body-length limit tag `l=` is NOT emitted on standard outbound signatures (`RFC 6376`
     security consideration / NIST SP 800-177r1).
- **Expected Result:** Outbound signatures sign mandatory headers, oversign singleton headers
  (at minimum `From` and `Subject`), and omit the `l=` partial body-length tag.
- **Evidence:** Signer config files (`opendkim.conf` / `OversignHeaders`) and captured sample
  `DKIM-Signature` headers.
- **Remediation:** Update OpenDKIM/Rspamd/MTA header signing templates to enable oversigning on
  singleton headers and disable `l=` length-tag emission.
- **References:** IETF RFC 6376, *DomainKeys Identified Mail (DKIM) Signatures*, Sections 3.4, 5.4,
  8.2 — <https://www.rfc-editor.org/info/rfc6376>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-DKIM-003 Per-Service Selector Isolation & Non-Shared Signing Keys

- **Requirement:** Each distinct mail infrastructure tier, cloud email tenant, and authorized third-
  party SaaS/ESP stream must use a dedicated, uniquely named DKIM selector (`s=`) backed by an
  independent keypair rather than sharing private DKIM keys across providers, customers, or
  non-production and production environments.
- **Security Objective:** Isolate key compromise blast radius and allow immediate revocation of a
  single compromised provider without disrupting unrelated enterprise mail delivery.
- **Risk:** Reusing a single DKIM private key across staging and production or across third-party
  SaaS tools prevents scoped key revocation and lets a compromise in one vendor forge mail across
  all other business functions.
- **Applicability:** All organizations running multiple outbound senders, cloud services, or
  non-production mail tests.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory all `_domainkey` DNS selectors (`s=`) and map each to its owning MTA or vendor.
  2. Verify no two independent services share the same DNS selector or identical public key `p=`
     value, and verify non-production environments cannot sign with production selectors.
- **Expected Result:** Every authorized service/environment has an isolated selector and unique
  public key `p=`, documented in the mail authentication inventory (`EDM-AUTH-001`).
- **Evidence:** Selector inventory matrix, `_domainkey` DNS records, and public key uniqueness
  comparison.
- **Remediation:** Provision dedicated selector pairs per SaaS/environment, migrate senders off
  shared keys, and revoke the previously shared selector once migration finishes.
- **References:** NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

### EDM-DKIM-004 DKIM Signing Key Protection & Scheduled Selector Rotation

- **Requirement:** Self-managed DKIM private keys must be stored inside an HSM, KMS, or strict
  privileged-only keystore (`0600` owned solely by the signing daemon) never committed to source
  repositories, and all active DKIM selectors must rotate on a scheduled lifecycle (at least
  annually for self-managed keys, or automated managed rotation where SaaS supports it) using a
  staged pre-publish rollover before removing or revoking the old selector.
- **Security Objective:** Minimize exposure window of cryptographic signing keys and ensure safe
  zero-downtime key replacement.
- **Risk:** Private keys checked into Git or left unrotated for years increase silent impersonation
  risk if a former administrator or breached MTA node retained a key copy.
- **Applicability:** All self-hosted signers and organizationally managed DKIM keys.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Check private key storage controls (`KMS`/`HSM` ACLs or host file permissions `0600`, no
     copies in Git/S3 backups readable outside mail admins).
  2. Verify rotation runbooks and change history proving selectors rotated within the past 12
     months via pre-publish DNS propagation before cutover (`RFC 6376` §3.6.2.2).
- **Expected Result:** Private keys reside solely in protected keystores/HSMs and active selectors
  reflect documented rotation cadence within 12 months.
- **Evidence:** Key storage permission/HSM records, DNS selector rotation tickets, and signing key
  age ledger.
- **Remediation:** Purge any keys leaked to repositories, rotate affected selectors immediately,
  restrict keyfile permissions, and schedule recurring annual selector rollover.
- **References:** IETF RFC 6376, Section 3.6 — <https://www.rfc-editor.org/info/rfc6376>; NIST SP
  800-57 Part 1 Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### EDM-DKIM-005 Null Key (p=) & Key Flag Hygiene Against Abuse

- **Requirement:** Production DKIM `TXT` records MUST NOT leave testing mode (`t=y`) enabled (`RFC
  6376` §3.6.1), SHOULD constrain service type to email (`s=email` or default without `*` abuse if
  needed), and retired or compromised selectors MUST be explicitly revoked by publishing a null key
  (`p=`) during the DNS cache/transit transition window before eventual record deletion.
- **Security Objective:** Prevent receivers from treating failed signatures under a test flag as
  unsigned and ensure compromised or retired selectors cannot validate replayed messages.
- **Risk:** Leaving `t=y` on production selectors causes receiving MTAs to ignore invalid DKIM
  signatures per RFC 6376 §3.6.1, while deleting a compromised selector record instead of
  publishing `p=` risks inconsistent NXDOMAIN vs cached `PERMFAIL` handling during rollout.
- **Applicability:** All published `_domainkey` TXT records in public DNS zones.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan all `_domainkey` DNS TXT records for `t=y` test flags and confirm none exist on
     production selectors.
  2. Review recently retired selectors to verify `v=DKIM1; p=` null-key revocation was published for
     at least the residual cache TTL + transit window prior to full deletion.
- **Expected Result:** Zero production selectors carry `t=y`, and deprecated selectors enforce explicit
  empty `p=` revocation.
- **Evidence:** Automated `_domainkey` TXT audit output and selector retirement DNS change records.
- **Remediation:** Remove `t=y` from production DKIM records and update retired selector records to
  `v=DKIM1; p=` during the retirement hold window.
- **References:** IETF RFC 6376, Section 3.6.1 — <https://www.rfc-editor.org/info/rfc6376>; NIST
  SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-DKIM-006 Inbound DKIM Signature Verification & Signature-Tampering Diagnostics

- **Requirement:** Inbound MTAs and Secure Email Gateways MUST cryptographically verify DKIM
  signatures prior to DMARC evaluation, ignore `rsa-sha1` signatures as unauthenticated (`RFC 8301`),
  reject or quarantine structurally invalid headers (`From` missing or duplicated), and ignore or
  penalize partial body-length `l=` signatures (`RFC 6376` §8.2) that leave appended payload bytes
  unsigned.
- **Security Objective:** Prevent inbound attackers from exploiting weak `sha1` signatures or `l=`
  body-truncation tricks to pass DMARC/DKIM filters with injected phishing content.
- **Risk:** A receiver honoring `l=` allows an attacker to capture a legitimate DKIM-signed mail
  with `l=N` and append malicious HTML/phishing links after byte `N` while still passing DKIM.
- **Applicability:** All inbound Mail Transfer Agents and Secure Email Gateways.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect inbound verifier settings (Rspamd, OpenDKIM, SEG policy) to confirm `rsa-sha1` and
     keys `<1024` bits are treated as non-passing (and `<2048`-bit flagged per local risk).
  2. Confirm verifier behavior on `l=` tags (`Reject` / `Ignore l=` / high spam score penalty) and
     multiple `From:` headers, verifying with synthetic test vectors in staging.
- **Expected Result:** Inbound verifiers reject weak `rsa-sha1` signatures, flag or ignore `l=`
  partial body tags, and deny multi-`From` signature passes.
- **Evidence:** Inbound DKIM verifier configurations and staging verification test results.
- **Remediation:** Update inbound DKIM policy to fail `rsa-sha1`, disallow `l=` body truncation or
  quarantine `l=` mismatches, and reject malformed multi-`From` headers.
- **References:** IETF RFC 8301 — <https://www.rfc-editor.org/info/rfc8301>; IETF RFC 6376,
  Section 8.2 — <https://www.rfc-editor.org/info/rfc6376>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-DKIM-001 | Modern Cryptographic Signing Algorithms & Minimum Key Strengths | Required | `NOT-TESTED` | | | | |
| EDM-DKIM-002 | Canonicalization, Oversigning, and Mandatory Header Coverage | Recommended | `NOT-TESTED` | | | | |
| EDM-DKIM-003 | Per-Service Selector Isolation & Non-Shared Signing Keys | Required | `NOT-TESTED` | | | | |
| EDM-DKIM-004 | DKIM Signing Key Protection & Scheduled Selector Rotation | Required | `NOT-TESTED` | | | | |
| EDM-DKIM-005 | Null Key (p=) & Key Flag Hygiene Against Abuse | Required | `NOT-TESTED` | | | | |
| EDM-DKIM-006 | Inbound DKIM Signature Verification & Signature-Tampering Diagnostics | Recommended | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the active DKIM selectors, mail
streams, and inbound verifiers actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 6376, *DomainKeys Identified Mail (DKIM) Signatures* (2011) —
  <https://www.rfc-editor.org/info/rfc6376> — IETF-TRUST-LEGAL
- IETF RFC 8301, *Cryptographic Algorithm and Key Usage Update to DKIM* (2018) —
  <https://www.rfc-editor.org/info/rfc8301> — IETF-TRUST-LEGAL
- IETF RFC 8463, *A New Cryptographic Signature Method for DKIM (Ed25519-SHA256)* (2018) —
  <https://www.rfc-editor.org/info/rfc8463> — IETF-TRUST-LEGAL
- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 1 Rev. 5, *Recommendation for Key Management* (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
