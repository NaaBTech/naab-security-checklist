# DNSSEC Security Checklist

## Metadata

- **Checklist ID:** EDM-DNSSEC
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Authoritative public DNS zones, managed cloud DNSSEC signers, HSM/KMS
  signing pipelines, and parent-child registrar `DS` delegations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Public DNS without Domain Name System Security Extensions (DNSSEC) allows off-path or on-path
attackers to forge unsigned referrals, poison resolver caches, spoof `MX` destinations, and
defeat DNSSEC-dependent protocols such as `DANE` (`RFC 7672`). Conversely, misconfigured DNSSEC—
publishing broken parent `DS` digests, using newly deprecated SHA-1 algorithms (`RFC 9905`), failing
to renew `RRSIG` expiration windows, or setting risky `NSEC3` hash iterations (`RFC 9276`)—causes
instantaneous worldwide `SERVFAIL` domain outages.

This checklist specifies verifiable requirements for authoritative public DNSSEC zone signing and
parent `DS` chain validation, modern cryptographic algorithm compliance (`RFC 8624`, `RFC 9904`,
`RFC 9905`), KSK/ZSK custody and controlled rollover, signature validity monitoring, `NSEC`/`NSEC3`
hardening (`RFC 9276`), and external chain monitoring aligned with RFC 9364 and NIST SP 800-81r3.

## 2. Scope

**In scope**

- Authoritative zone DNSSEC signing and end-to-end chain-of-trust validation (`EDM-DNSSEC-001`)
- Modern DNSSEC signing and `DS` digest algorithms prohibiting SHA-1 (`EDM-DNSSEC-002`)
- ZSK/KSK separation, private key custody, and controlled key rollover (`EDM-DNSSEC-003`)
- Automated `RRSIG` re-signing and validity-window expiry alerting (`EDM-DNSSEC-004`)
- `NSEC` / `NSEC3` denial-of-existence hardening per `RFC 9276` (`EDM-DNSSEC-005`)
- Multi-resolver external DNSSEC chain monitoring and alerting (`EDM-DNSSEC-006`)

**Out of scope**

- Recursive client resolver validation behavior inside internal networks — see
  [DNS Security](../02-network-security/dns-security.md) (`NET-DNS-004`)
- General `MX`/`STARTTLS`/`TLSA` email transport configuration — see
  [SMTP Security](smtp-security.md) (`EDM-SMTP-006`)
- Registrar lock enforcement preventing unauthorized `DS` deletion — see
  [Domain Hijacking Protection](domain-hijacking-protection.md) (`EDM-HIJACK`)

## 3. Applicability

Applies universally to every public authoritative DNS zone and delegated sub-zone controlled by the
organization, spanning both managed DNSSEC services (Route 53, Cloud DNS, Cloudflare, Azure DNS)
and self-managed DNSSEC signing pipelines (`BIND`, `KnotDNS`, `PowerDNS`, `OpenDNSSEC`).

## 4. Prerequisites

- **Access required:** Public DNS query utilities (`delv`, `dig +dnssec`), registrar/TLD `DS`
  delegation dashboards, authoritative zone signing key configuration, and external DNSSEC
  monitoring alerts.
- **Permissions:** Unprivileged external DNS queries; read permissions on managed DNSSEC settings
  and KMS/HSM signing key policies.
- **Preparation:** List every signed and unsigned organizational public domain, current `DNSKEY`
  algorithms, parent `DS` records, and managed vs. self-managed signing boundaries.
- **Authorisation:** Passive external `delv`/`dig` chain queries are safe; key rollovers or parent
  `DS` edits require change control approval and staged rollback windows.

### Verification safety

- External chain verification (`delv`, `dig +dnssec`, DNSViz analysis) is passive and completely
  safe against production zones.
- Never remove a live parent `DS` record or active `DNSKEY` abruptly during verification; all key
  transitions must verify TTL propagation and double-signing overlap first.

## 5. Security Checklist

### EDM-DNSSEC-001 Authoritative Zone DNSSEC Signing & Validated Delegation Chain

- **Requirement:** Every public authoritative organizational domain and delegated mail/service sub-
  zone MUST be signed with DNSSEC (`RFC 4033`, `RFC 4034`, `RFC 4035`, `RFC 9364`), publish matching
  `DS` records at its parent zone (via registrar/delegating zone), and validate cleanly from the IANA
  root trust anchor without `Bogus` or unsigned gap failures.
- **Security Objective:** Prevent cache-poisoned and on-path forged DNS answers for organizational web,
  API, email (`MX`, `SPF`, `DMARC`, `DKIM`), and `CAA` lookups at validating resolvers worldwide.
- **Risk:** Unsigned domains allow attackers to spoof authoritative answers (`A`/`MX`/`TXT`) for any
  validating resolver, while mismatched `DNSKEY` vs. parent `DS` causes instant global `SERVFAIL`
  blackouts.
- **Applicability:** All owned public domains and delegated sub-zones (`TLDs supporting DNSSEC`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run `delv +rtrace <domain> SOA` (or independent validating resolver checks from the root anchor)
     against every public domain confirming `fully validated` resolution status.
  2. Verify parent TLD `DS` records (`dig @<tld-ns> <domain> DS`) match the active child KSK
     `DNSKEY` (`flags=257`) identically.
- **Expected Result:** Every owned public domain passes full cryptographic DNSSEC validation from
  the root anchor down to its `SOA`, `MX`, `A`/`AAAA`, and `_dmarc` resource records.
- **Evidence:** `delv` validation trace logs and parent `DS` vs. child `DNSKEY` parity outputs.
- **Remediation:** Enable DNSSEC signing on authoritative zones, publish matching `DS` digests at
  the domain registrar, and verify propagation with `delv` across multiple resolvers.
- **References:** IETF RFC 9364, *DNS Security Extensions (DNSSEC)* —
  <https://www.rfc-editor.org/info/rfc9364>; IETF RFC 4035 —
  <https://www.rfc-editor.org/info/rfc4035>; NIST SP 800-81 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/81/r3/final>

### EDM-DNSSEC-002 Modern DNSSEC Signing & Digest Algorithms

- **Requirement:** Authoritative zones MUST sign `DNSKEY`/`RRSIG` records using vetted modern
  algorithms per `RFC 8624`, `RFC 9904`, and `RFC 9905`—preferring `ECDSAP256SHA256` (algorithm 13)
  or `ED25519` (algorithm 15) or `RSASHA256` (`>=2048`-bit, algorithm 8)—and publish `SHA-256` (`DS`
  digest type 2); zones MUST NOT generate new `RSASHA1` (`alg 5`), `RSASHA1-NSEC3-SHA1` (`alg 7`),
  or `DS` SHA-1 (`digest type 1`) records (`RFC 9905` deprecates SHA-1 signing).
- **Security Objective:** Maintain cryptographic soundness against collision and weak-key attacks and
  ensure compatibility with validating resolvers deprecating legacy SHA-1 algorithms.
- **Risk:** Legacy `RSASHA1` (`alg 5`/`7`) signatures expose zones to chosen-prefix SHA-1 collision
  risks and imminent validation breakage as resolvers disable SHA-1 support per `RFC 9905`.
- **Applicability:** All DNSSEC-signed public authoritative zones.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `dig +short DNSKEY <domain>` and `dig +short DS <domain>` across all signed zones and
     extract algorithm IDs and `DS` digest types.
  2. Flag any zone emitting algorithm `5`, `7`, `1`/`3`/`6`/`12` or `DS` digest type `1` (`SHA-1`)
     or RSA keys under 2048 bits (`alg 8`/`10`).
- **Expected Result:** Active `DNSKEY`s use algorithm `13` (`ECDSAP256SHA256`), `15` (`ED25519`), or
  `>= 2048`-bit algorithm `8` (`RSASHA256`), paired solely with `DS` digest type `2` (`SHA-256`).
- **Evidence:** Zone `DNSKEY` and `DS` record listings confirming algorithm and digest types.
- **Remediation:** Execute a controlled double-signature/algorithm rollover (`RFC 9364`) from legacy
  SHA-1 or small RSA keys to `ECDSAP256SHA256` (`alg 13`) and `SHA-256` `DS` (`type 2`).
- **References:** IETF RFC 9905, *Deprecating the Use of SHA-1 in DNSSEC Signature Algorithms* —
  <https://www.rfc-editor.org/info/rfc9905>; IETF RFC 9904 —
  <https://www.rfc-editor.org/info/rfc9904>; IETF RFC 8624 —
  <https://www.rfc-editor.org/info/rfc8624>

### EDM-DNSSEC-003 ZSK/KSK Separation, Key Storage Protection & Controlled Rollover

- **Requirement:** Self-managed DNSSEC deployments must separate Zone Signing Keys (ZSK) from Key
  Signing Keys (KSK) (or use documented CSK models where managed by hardened signers), protect
  signing keys inside an HSM or cloud KMS (`NIST SP 800-81r3` / `800-57`), and execute tested
  pre-publish ZSK and double-signature/double-DS KSK rollovers (or authenticated `CDS`/`CDNSKEY`
  automation per `RFC 7344` where parent registrars support verified automated updates).
- **Security Objective:** Prevent zone signing key theft while ensuring periodic key rotation executes
  without causing cached-key `SERVFAIL` outages.
- **Risk:** Compromise of an unprotected ZSK/KSK private key enables silent cryptographic forgery of
  all zone records, while improper key deletion prior to TTL expiration locks clients out globally.
- **Applicability:** Self-managed DNSSEC signers (key custody + rollover) and managed DNS platforms
  (DS rollover governance with registrars).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit private key custody confirming HSM/KMS isolation or strict non-exportable managed cloud
     DNSSEC signing (zero plaintext private ZSK/KSK files stored on public web/zone-git servers).
  2. Review KSK/ZSK rotation procedures confirming TTL pre-publish overlap waits (`>= 2x max TTL`)
     and `CDS`/`CDNSKEY` validation safeguards if automated DS updates (`RFC 7344`) are enabled.
- **Expected Result:** DNSSEC private keys are HSM/KMS protected and rollovers enforce TTL-safe
  staged timing windows verified prior to old-key removal.
- **Evidence:** HSM/KMS key policy excerpts, DNSSEC rollover SOP, and past rollover change logs.
- **Remediation:** Move self-managed zone keys into HSM/PKCS#11 or managed cloud DNSSEC signers and
  document/rehearse staged ZSK/KSK rollover timelines respecting zone `DNSKEY`/`DS` TTLs.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; IETF RFC
  9364 — <https://www.rfc-editor.org/info/rfc9364>; IETF RFC 7344 —
  <https://www.rfc-editor.org/info/rfc7344>; NIST SP 800-57 Part 1 Rev. 5 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### EDM-DNSSEC-004 Signature Validity Window Monitoring & Automated Re-Signing

- **Requirement:** Self-managed DNSSEC signers MUST automate `RRSIG` zone re-signing well ahead of
  signature expiration boundaries (with `RRSIG` validity lifetimes calibrated between 7–30 days and
  re-signing triggered when >= 1/3 lifetime remains) and monitor live external `RRSIG` expiration
  timestamps continuously to prevent silent zone outage from expired signatures.
- **Security Objective:** Guarantee signatures never expire due to stalled cron jobs, HSM connectivity
  glitches, or frozen hidden-primary pipelines.
- **Risk:** Expired `RRSIG` timestamps trigger immediate `Bogus` (`SERVFAIL`) rejection at all
  validating resolvers worldwide—even though underlying records are intact.
- **Applicability:** All DNSSEC-signed authoritative zones, especially self-managed or hidden-primary
  signing setups.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `dig +dnssec <domain> SOA` across every authoritative NS and inspect `RRSIG` inception
     and expiration timestamps verifying at least 48+ hours of remaining validity beyond expected
     re-sign cycle.
  2. Verify automated external synthetic checks alert on-call engineers if remaining `RRSIG` lifetime
     falls below warning thresholds (`< 72h`) or if inception dates skew.
- **Expected Result:** Automated re-signing renews `RRSIG` records reliably ahead of expiry, and active
  monitoring alerts before any signature nears expiration.
- **Evidence:** Live `RRSIG` timestamp audit outputs and automated expiry alert rules.
- **Remediation:** Enable automated inline-signing / managed signer renewal and deploy synthetic
  monitoring probes checking `RRSIG` remaining validity windows per zone.
- **References:** IETF RFC 9364 — <https://www.rfc-editor.org/info/rfc9364>; NIST SP 800-81 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/81/r3/final>

### EDM-DNSSEC-005 NSEC / NSEC3 Opt-Out & Zone Enumeration Risk Management

- **Requirement:** Where `NSEC3` (`RFC 5155`) hashed authenticated denial of existence is deployed
  to deter trivial `NSEC` zone walking on sensitive enterprise domains, zone parameters MUST follow
  `RFC 9276` Best Current Practice—setting additional iterations to `0` (`RFC 9276` §3.1) and using
  an empty salt (`-`, `RFC 9276` §3.2) to avoid CPU exhaustion DoS—with Opt-Out disabled on corporate
  enterprise zones containing security-sensitive delegations.
- **Security Objective:** Prevent CPU-amplification verification attacks from excessive `NSEC3`
  iteration counts while controlling zone-walking exposure appropriately.
- **Risk:** High legacy `NSEC3` iteration counts (`100`+) create asymmetric CPU DoS amplification at
  validating resolvers and fail validation thresholds in modern resolvers (`RFC 9276`), while `NSEC3`
  Opt-Out leaves unsigned delegations vulnerable to spoofing.
- **Applicability:** All DNSSEC-signed public zones configured with `NSEC3` (or `NSEC` risk assessment).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query non-existent random labels (`dig +dnssec nonexistent-<rand>.<domain>`) and inspect
     returned `NSEC`/`NSEC3` (`NSEC3PARAM`) records.
  2. For `NSEC3`-enabled zones, verify `iterations = 0`, `salt = -` (`RFC 9276`), and Opt-Out flag
     is `0` unless the zone operates as a high-scale public delegation registry with explicit reason.
- **Expected Result:** All `NSEC3` zones enforce `iterations=0`, empty salt `-`, and Opt-Out disabled,
  avoiding high-iteration DoS penalties.
- **Evidence:** `NSEC3PARAM` and negative-response `dig +dnssec` captures per zone.
- **Remediation:** Reconfigure `NSEC3` policies (`rndc signing -nsec3param 1 0 0 -` or provider default)
  per `RFC 9276` and disable `Opt-Out` on corporate zones.
- **References:** IETF RFC 9276, *Guidance for NSEC3 Parameter Settings* —
  <https://www.rfc-editor.org/info/rfc9276>; IETF RFC 5155 —
  <https://www.rfc-editor.org/info/rfc5155>

### EDM-DNSSEC-006 Multi-Resolver DNSSEC Monitoring & Broken-Chain Alerting

- **Requirement:** Organizations should monitor signed zones continuously from independent external
  vantage points and validating resolvers (running synthetic validation + `SOA`/`DNSKEY`/`DS` parity
  checks) to detect broken delegation chains, rogue `DS` updates, or algorithm mismatches before
  customer or email disruption propagates.
- **Security Objective:** Detect broken DNSSEC delegations or unauthorized parent `DS` changes within
  minutes before cached negative/SERVFAIL entries impact availability.
- **Risk:** A subtle registrar `DS` mismatch or secondary NS desync often passes internal non-
  validating health checks while silently cutting off all DNSSEC-validating ISP and mail peers.
- **Applicability:** All DNSSEC-signed public domains.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect external synthetic DNS monitors verifying independent multi-vantage DNSSEC validation
     checks run continuously against apex, `www`, and `MX` targets.
  2. Confirm alerts page DNS/security on-call immediately upon `SERVFAIL` / `Bogus` validation status
     or `DS` record drift (`EDM-HIJACK-004`).
- **Expected Result:** Independent validating probes test DNSSEC chains continuously and generate
  actionable alerts on any validation or `DS`-sync failure.
- **Evidence:** Synthetic DNSSEC monitoring configs and recent validation probe status logs.
- **Remediation:** Onboard all signed domains into external DNSSEC synthetic probes (DNSViz/RIPE/
  cloud monitors) wired to on-call paging.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; IETF
  RFC 9364 — <https://www.rfc-editor.org/info/rfc9364>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-DNSSEC-001 | Authoritative Zone DNSSEC Signing & Validated Delegation Chain | Required | `NOT-TESTED` | | | | |
| EDM-DNSSEC-002 | Modern DNSSEC Signing & Digest Algorithms | Required | `NOT-TESTED` | | | | |
| EDM-DNSSEC-003 | ZSK/KSK Separation, Key Storage Protection & Controlled Rollover | Required | `NOT-TESTED` | | | | |
| EDM-DNSSEC-004 | Signature Validity Window Monitoring & Automated Re-Signing | Required | `NOT-TESTED` | | | | |
| EDM-DNSSEC-005 | NSEC / NSEC3 Opt-Out & Zone Enumeration Risk Management | Recommended | `NOT-TESTED` | | | | |
| EDM-DNSSEC-006 | Multi-Resolver DNSSEC Monitoring & Broken-Chain Alerting | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the public DNS zones, signing key
stores, parent `DS` delegations, and external DNSSEC probes actually in scope, and those excluded.

## 7. References

- IETF RFC 9364, *DNS Security Extensions (DNSSEC)* (2023) —
  <https://www.rfc-editor.org/info/rfc9364> — IETF-TRUST-LEGAL
- IETF RFC 4033 / RFC 4034 / RFC 4035, *DNSSEC Core Specifications* (2005) —
  <https://www.rfc-editor.org/info/rfc4035> — IETF-TRUST-LEGAL
- IETF RFC 8624, *Algorithm Implementation Requirements and Usage Guidance for DNSSEC* (2019) —
  <https://www.rfc-editor.org/info/rfc8624> — IETF-TRUST-LEGAL
- IETF RFC 9904, *DNSSEC Cryptographic Algorithm Recommendation Update Process* (2025) —
  <https://www.rfc-editor.org/info/rfc9904> — IETF-TRUST-LEGAL
- IETF RFC 9905, *Deprecating the Use of SHA-1 in DNSSEC Signature Algorithms* (2025) —
  <https://www.rfc-editor.org/info/rfc9905> — IETF-TRUST-LEGAL
- IETF RFC 9276, *Guidance for NSEC3 Parameter Settings* (2022) —
  <https://www.rfc-editor.org/info/rfc9276> — IETF-TRUST-LEGAL
- IETF RFC 5155, *DNSSEC Hashed Authenticated Denial of Existence* (2008) —
  <https://www.rfc-editor.org/info/rfc5155> — IETF-TRUST-LEGAL
- IETF RFC 7344, *Automating DNSSEC Delegation Trust Maintenance* (2014) —
  <https://www.rfc-editor.org/info/rfc7344> — IETF-TRUST-LEGAL
- NIST SP 800-81 Rev. 3, *Secure Domain Name System (DNS) Deployment Guide* (2026) —
  <https://csrc.nist.gov/pubs/sp/800/81/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 1 Rev. 5, *Recommendation for Key Management* (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
