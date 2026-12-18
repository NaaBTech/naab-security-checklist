# SPF Security Checklist

## Metadata

- **Checklist ID:** EDM-SPF
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** All organizational domains, sending subdomains, third-party ESPs,
  and parked/defensive domains
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Sender Policy Framework (`RFC 7208`) declares which mail hosts are authorized to transmit mail on
behalf of a domain's envelope sender (`MAIL FROM`) and `HELO`/`EHLO` identity. Publishing duplicate
SPF records, exceeding the 10-DNS-lookup threshold, ending policies with `+all`/`?all`, leaving
retired SaaS `include:` targets in place, or omitting SPF on non-sending domains leads to silent
authentication `PermError` bypasses or open spoofing.

This checklist establishes verifiable requirements for syntactic RFC 7208 validity, strict fail
enforcement, DNS lookup budget hygiene, dedicated sender subdomain scoping, parked-domain denial,
and sender inventory lifecycle aligned with RFC 7208 and NIST SP 800-177 Rev. 1.

## 2. Scope

**In scope**

- Syntactically valid single `v=spf1` record publication without deprecated mechanisms (`EDM-SPF-001`)
- Explicit `-all` / justified `~all` enforcement and prohibition of `+all` / `?all` (`EDM-SPF-002`)
- RFC 7208 10-DNS-lookup and 2-void-lookup compliance (`EDM-SPF-003`)
- `HELO`/`EHLO` identity records and third-party return-path subdomain isolation (`EDM-SPF-004`)
- Defensive `v=spf1 -all` records on non-sending and parked domains (`EDM-SPF-005`)
- Third-party sender authorization review and IP decommissioning (`EDM-SPF-006`)

**Out of scope**

- Cryptographic message signing (`DKIM`) — see [DKIM Security](dkim-security.md) (`EDM-DKIM`)
- DMARC header `From` alignment and aggregate enforcement — see
  [DMARC Security](dmarc-security.md) (`EDM-DMARC`)
- Combined authentication architecture and shadow-sender review — see
  [Email Authentication](email-authentication.md) (`EDM-AUTH`)

## 3. Applicability

Applies universally to every public DNS zone controlled by the organization, including apex
domains, mail subdomains, third-party cloud/SaaS return-path subdomains, and domains registered
defensively that carry no `MX` records.

## 4. Prerequisites

- **Access required:** Public DNS query access (`dig` / `host` / DoH), DNS management console or
  DNS IaC repo, and the authoritative inventory of authorized mail senders/ESPs.
- **Permissions:** Unprivileged DNS queries for public checks; read access to internal sender
  inventories and DNS zone configs.
- **Preparation:** Compile the complete domain roster (sending, non-sending, and parked domains)
  and all approved ESP/SaaS return-path hosts.
- **Authorisation:** DNS record verification via read-only queries is authorized within the domain
  scope; zone edits require change management approval.

### Verification safety

- External TXT record lookups and recursive SPF evaluation are passive, non-disruptive, and safe
  to run against production zones at any time.

## 5. Security Checklist

### EDM-SPF-001 Syntactically Valid v=spf1 Publication on All Active Domains

- **Requirement:** Each sending domain MUST publish exactly one valid SPF policy using the DNS
  `TXT` record type beginning with `v=spf1` (`RFC 7208` §3.1, §3.2); domains MUST NOT publish
  multiple `v=spf1` records (which causes `PermError`), MUST NOT rely on the obsolete `SPF` RR type
  99, and SHOULD NOT use the deprecated `ptr` mechanism (`RFC 7208` §5.5).
- **Security Objective:** Ensure receiving MTAs evaluate a deterministic, unambiguous SPF policy
  without triggering `PermError` bypasses.
- **Risk:** Publishing two separate `v=spf1` TXT strings at the same label causes receivers to
  return `PermError` under RFC 7208 §4.5, degrading DMARC SPF evaluation and causing legitimate
  mail delivery failures or inconsistent spam-filter outcomes.
- **Applicability:** All owned organizational domains and mail-sending subdomains.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `TXT` records (`dig +short TXT <domain>`) across all organizational domains and count
     records starting with `v=spf1`.
  2. Parse each record with an RFC 7208 validator to verify syntax, absence of `ptr:`/`ptr`
     mechanisms, absence of obsolete RR type 99 reliance, and TXT chunk encoding under 255 octets
     per string.
- **Expected Result:** Exactly one valid `v=spf1` TXT record exists per active domain with zero
  syntax errors, zero duplicate SPF strings, and zero `ptr` mechanisms.
- **Evidence:** DNS `TXT` query outputs and automated RFC 7208 syntax validation reports.
- **Remediation:** Merge split `v=spf1` records into a single TXT string (multi-string concatenated
  where >255 octets), remove any `ptr` terms and type-99 records, and re-test via validator.
- **References:** IETF RFC 7208, *Sender Policy Framework (SPF)*, Sections 3.1–3.2, 4.5, 5.5 —
  <https://www.rfc-editor.org/info/rfc7208>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SPF-002 Enforcement of Fail (-all) vs. Documented Softfail (~all) Posture

- **Requirement:** Every SPF record MUST end with an explicit qualifier-bound `all` (or `redirect=`)
  directive—enforcing `-all` (fail) or documented transitional `~all` (softfail) paired with an
  enforced DMARC policy—and MUST NOT publish `+all` (allow the entire internet) or `?all`
  (neutral pass-through).
- **Security Objective:** Deny unauthorized hosts authorization to transmit mail using the
  domain's envelope identity.
- **Risk:** Publishing `+all` explicitly authorizes every IP address worldwide to send mail as the
  domain, while `?all` neutralizes SPF enforcement even when DMARC alignment checks evaluate SPF.
- **Applicability:** All active sending and non-sending domains.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the terminal mechanism/modifier of every `v=spf1` record across the domain inventory.
  2. Flag any record ending in `+all`, `?all`, or missing a terminal `all` / `redirect=` target;
     verify any `~all` record has documented forwarding/DMARC alignment rationale (`EDM-DMARC-002`).
- **Expected Result:** Zero domains publish `+all`, `?all`, or an unbounded SPF record; every
  domain enforces `-all` or documented `~all` under DMARC monitoring.
- **Evidence:** Domain-wide SPF policy audit table showing terminal qualifiers and exceptions.
- **Remediation:** Replace `+all` or `?all` immediately with `~all` during DMARC telemetry review
  and transition to `-all` once legitimate senders are inventoried and aligned.
- **References:** IETF RFC 7208, Section 4.6 — <https://www.rfc-editor.org/info/rfc7208>; NIST
  SP 800-177 Rev. 1, Section 2.1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SPF-003 RFC 7208 10-DNS-Lookup Limit Compliance & Flattening Safety

- **Requirement:** SPF record evaluation MUST NOT exceed 10 DNS-querying mechanisms and modifiers
  (`include`, `a`, `mx`, `ptr`, `exists`, `redirect`) including nested lookups, and MUST NOT exceed
  2 void DNS lookups returning `NXDOMAIN` or zero records (`RFC 7208` §4.6.4); if IP flattening
  services or scripts are used, automated synchronization MUST refresh provider ranges before IPs
  rotate.
- **Security Objective:** Prevent silent `PermError` authentication breakdowns caused by SaaS
  `include:` sprawl or stale flattened IP blocks.
- **Risk:** Adding numerous SaaS tools to apex SPF easily exceeds 10 nested DNS lookups, causing
  receiving MTAs to fail SPF with `PermError` and drop legitimate corporate mail or bypass checks.
- **Applicability:** All domains authorizing multiple cloud or third-party mail services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute a recursive RFC 7208 evaluator counting total DNS-querying terms across nested
     `include:`, `mx`, `a`, and `exists:` lookups as well as void lookup responses.
  2. Where automated SPF flattening is used, verify refresh cadence, CI/webhook change tracking,
     and staleness alerting against upstream provider DNS changes.
- **Expected Result:** Total recursive DNS lookups per domain are strictly `<= 10`, void lookups
  are `<= 2`, and flattened records track upstream SaaS IPs automatically.
- **Evidence:** Recursive SPF lookup tree outputs and flattening pipeline health logs.
- **Remediation:** Offload third-party bulk/transactional senders onto dedicated subdomains
  (`EDM-SPF-004`), consolidate redundant `include:` chains, replace single-host `a`/`mx` lookups
  with static `/cidr` `ip4`/`ip6` ranges, or deploy monitored dynamic flattening.
- **References:** IETF RFC 7208, Section 4.6.4 — <https://www.rfc-editor.org/info/rfc7208>; NIST
  SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SPF-004 HELO/EHLO Identity Authorization & Dedicated Return-Path Subdomains

- **Requirement:** Each self-managed outbound MTA hostname announced in `HELO`/`EHLO` SHOULD publish
  a dedicated `v=spf1 a -all` (or explicit `ip4:`/`ip6:`) record covering only its egress IPs, and
  third-party marketing, CRM, and ticketing senders should isolate their `MAIL FROM` return-path
  onto dedicated subdomains (e.g., `mail.<service>.<domain>`) rather than overloading the apex SPF
  record.
- **Security Objective:** Limit SPF blast radius per service and allow RFC 7208 §2.3 `HELO` fallback
  validation when null reverse-paths (`MAIL FROM: <>` bounces) occur.
- **Risk:** Authorizing dozens of third-party SaaS IPs on the organizational apex record enables any
  multi-tenant SaaS customer or shared cloud pool to pass SPF for the corporate apex domain and
  consumes the 10-lookup budget.
- **Applicability:** Organizations operating self-hosted MTAs and external SaaS/ESP mail streams.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory MTA `HELO`/`EHLO` FQDNs and query `TXT` for each hostname to confirm a tightly
     scoped `v=spf1` record resolving solely to that MTA's outbound IPs.
  2. Review apex SPF `include:` entries and verify external SaaS/ESP platforms use dedicated
     sending subdomains (`return-path` / custom `MAIL FROM`) unless a documented exception applies.
- **Expected Result:** Every MTA `HELO` hostname carries an accurate tight SPF record, and external
  SaaS mail streams are isolated onto dedicated subdomains where supported.
- **Evidence:** `HELO` FQDN DNS outputs and sender-subdomain mapping table.
- **Remediation:** Publish `v=spf1 ip4:<mta-ip> -all` on each outbound MTA FQDN and migrate
  external ESP return-path envelopes to service-specific subdomains with strict DKIM signing.
- **References:** IETF RFC 7208, Section 2.3 — <https://www.rfc-editor.org/info/rfc7208>; NIST SP
  800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SPF-005 Defensive v=spf1 -all Records on Non-Sending & Parked Domains

- **Requirement:** Every registered domain and subdomain with `MX` records absent or configured for
  null mail service MUST publish `v=spf1 -all` (explicit fail for all senders) alongside restrictive
  DMARC (`EDM-DMARC-002`) so attackers cannot exploit unconfigured domains for direct spoofing.
- **Security Objective:** Eliminate spoofing blind spots across defensive, brand-protection, legacy,
  or web-only domains.
- **Risk:** Domains lacking any `v=spf1` record return SPF `None`, making defensive/parked domains
  prime targets for BEC and brand phishing that appears to pass relaxed gateway heuristics.
- **Applicability:** All owned non-sending, parked, redirect-only, and web-only domains.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Cross-reference the authoritative registrar domain inventory (`EDM-DOMAIN-001`) against mail
     stream authorization records to identify all non-sending domains.
  2. Query `TXT` and `MX` records across non-sending domains and confirm each publishes `v=spf1 -all`
     and either no `MX` record or null `MX 0 .` (`RFC 7505` pattern) where mail receipt is disabled.
- **Expected Result:** 100% of owned non-sending and parked domains publish `v=spf1 -all`.
- **Evidence:** Automated domain roster DNS query report covering every registered domain.
- **Remediation:** Add `v=spf1 -all` TXT records to all non-sending DNS zones via DNS IaC policy.
- **References:** IETF RFC 7208 — <https://www.rfc-editor.org/info/rfc7208>; NIST SP 800-177
  Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SPF-006 Third-Party Sender Authorization Lifecycle & IP Decommissioning

- **Requirement:** Organizations must audit apex and subdomain SPF `include:` entries and static
  `ip4:`/`ip6:` CIDRs at least quarterly and upon SaaS/vendor offboarding, removing decommissioned
  vendors and reassigned cloud IP addresses before IP reassignment exposes the domain to unauthorized
  sending.
- **Security Objective:** Prevent dormant third-party entries and recycled cloud provider IP blocks
  from granting implicit SPF pass status to unrelated tenants.
- **Risk:** Leaving retired ESPs or released cloud IPs inside `v=spf1` allows whoever next leases
  those cloud IPs or sends from that ESP tenant to pass SPF authentication checks for the domain.
- **Applicability:** All domains authorizing cloud gateways, static egress IPs, or SaaS senders.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Reconcile every `ip4:`, `ip6:`, `a:`, and `include:` entry in active SPF records against current
     procurement/vendor records and cloud EIP/NAT gateway inventories.
  2. Confirm a change ticket and DNS update exist within offboarding SLA for every recently retired
     SaaS tool or decommissioned MTA IP.
- **Expected Result:** Zero orphan `include:` statements or unowned IP blocks exist in any active
  SPF record; quarterly reconciliation is documented.
- **Evidence:** Annotated SPF inventory review, vendor offboarding tickets, and DNS diff history.
- **Remediation:** Remove stale `include:` directives and orphaned CIDR entries immediately and
  embed SPF record cleanup in SaaS/infrastructure decommissioning checklists.
- **References:** NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-SPF-001 | Syntactically Valid v=spf1 Publication on All Active Domains | Required | `NOT-TESTED` | | | | |
| EDM-SPF-002 | Enforcement of Fail (-all) vs. Documented Softfail (~all) Posture | Required | `NOT-TESTED` | | | | |
| EDM-SPF-003 | RFC 7208 10-DNS-Lookup Limit Compliance & Flattening Safety | Required | `NOT-TESTED` | | | | |
| EDM-SPF-004 | HELO/EHLO Identity Authorization & Dedicated Return-Path Subdomains | Recommended | `NOT-TESTED` | | | | |
| EDM-SPF-005 | Defensive v=spf1 -all Records on Non-Sending & Parked Domains | Required | `NOT-TESTED` | | | | |
| EDM-SPF-006 | Third-Party Sender Authorization Lifecycle & IP Decommissioning | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the registered domains, sending
subdomains, and ESPs actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 7208, *Sender Policy Framework (SPF) for Authorizing Use of Domains in Email, Version 1*
  (2014) — <https://www.rfc-editor.org/info/rfc7208> — IETF-TRUST-LEGAL
- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
