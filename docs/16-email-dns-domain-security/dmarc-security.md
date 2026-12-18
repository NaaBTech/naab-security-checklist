# DMARC Security Checklist

## Metadata

- **Checklist ID:** EDM-DMARC
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Organizational domains, mail subdomains, non-sending domains, and
  inbound DMARC evaluators
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Domain-based Message Authentication, Reporting, and Conformance (DMARC) binds the user-visible
`RFC 5322.From` header domain to authenticated SPF and DKIM identifiers, instructing receivers how
to handle spoofed messages and returning visibility reports. In May 2026, IETF published the
DMARCbis Standards Track suite (`RFC 9989`, `RFC 9990`, `RFC 9991`), obsoleting Informational
`RFC 7489`, introducing the DNS Tree Walk organizational domain discovery model, and adding `np=`
for non-existent subdomains while removing `pct=`, `rf=`, and `ri=`.

This checklist defines verifiable requirements for valid DMARC publication across sending and
non-sending domains, telemetry-driven progression toward `p=reject`, subdomain and non-existent
subdomain protection (`sp=`, `np=`), strict alignment evaluation, aggregate (`rua`) reporting with
external authorization records, and failure (`ruf`) privacy governance.

## 2. Scope

**In scope**

- Valid `_dmarc` TXT record publication under `RFC 9989` and legacy transition syntax (`EDM-DMARC-001`)
- Measured DMARC policy progression (`p=none` → `p=quarantine` → `p=reject`) (`EDM-DMARC-002`)
- Subdomain (`sp=`) and non-existent subdomain (`np=`) enforcement (`EDM-DMARC-003`)
- Identifier alignment (`adkim` / `aspf`) and multi-`From` validation (`EDM-DMARC-004`)
- Aggregate (`rua`) reporting and external `_report._dmarc` authorization (`EDM-DMARC-005`)
- Failure (`ruf`) telemetry privacy and SOC alert governance (`EDM-DMARC-006`)

**Out of scope**

- Underlying SPF record syntax and lookup limits — see [SPF Security](spf-security.md) (`EDM-SPF`)
- Underlying DKIM key generation and signing — see [DKIM Security](dkim-security.md) (`EDM-DKIM`)
- End-to-end sender inventory and BIMI/ARC workflows — see
  [Email Authentication](email-authentication.md) (`EDM-AUTH`)

## 3. Applicability

Applies to every domain registered by the organization—including primary mail domains, regional
brand domains, non-sending parked domains, and inbound receiving MTAs enforcing DMARC on external
traffic.

## 4. Prerequisites

- **Access required:** Public DNS query capability (`dig TXT _dmarc.<domain>`), DMARC aggregate
  reporting platform (`rua` telemetry), and inbound SEG DMARC enforcement settings.
- **Permissions:** Unprivileged DNS queries for public records; auditor read permissions on DMARC
  analytics dashboards and DNS change repositories.
- **Preparation:** Identify each domain's target state (active mail domain vs. non-sending parked
  domain) and verify whether third-party `rua=` processors publish external authorization records.
- **Authorisation:** Passive DNS lookups and read-only DMARC dashboard reviews are authorized
  within scope; policy escalations to `p=quarantine`/`p=reject` require change approval.

### Verification safety

- DNS TXT inspections and DMARC report reviews are passive and safe for production operations.
- Changing `p=none` to `p=quarantine` or `p=reject` directly drops unaligned legitimate traffic
  unless all active senders are first validated in `rua` reports.

## 5. Security Checklist

### EDM-DMARC-001 Valid DMARC Record Publication Under RFC 9989 / Legacy RFC 7489 Compatibility

- **Requirement:** Every owned domain MUST publish exactly one syntactically valid `v=DMARC1` `TXT`
  record at `_dmarc.<domain>` (multiple records yield no policy under RFC 9989 §5.6) aligned with
  `RFC 9989` (and explicitly accounting for receivers transitioning from obsoleted `RFC 7489`),
  avoiding ambiguous deprecated tags (`rf=`, `ri=`) and obsolete `pct=` partial enforcement when
  migrating to DMARCbis-compliant records.
- **Security Objective:** Guarantee that receiving MTAs parse a single unambiguous DMARC policy
  across both modern `RFC 9989` and legacy `RFC 7489` evaluators.
- **Risk:** Duplicate `_dmarc` TXT records, misplaced `v=DMARC1` tag ordering, or malformed URIs
  invalidate the entire DMARC policy, allowing direct domain spoofing.
- **Applicability:** All owned organizational apex domains and subdomains publishing custom policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `_dmarc.<domain>` `TXT` records for every domain in the corporate domain inventory.
  2. Parse records with a validator supporting `RFC 9989` and verify exactly one record exists,
     `v=DMARC1` appears first, tag syntax is error-free, and deprecated `pct=`/`rf=`/`ri=` usage
     is tracked for retirement rather than masking incomplete rollout.
- **Expected Result:** Exactly one syntactically valid `_dmarc.<domain>` TXT record exists per
  domain with no syntax errors or invalid duplicate entries.
- **Evidence:** DNS `_dmarc` query outputs and automated RFC 9989/7489 syntax validator logs.
- **Remediation:** Consolidate duplicate `_dmarc` records, repair tag ordering/URI syntax, and
  schedule removal of deprecated tags (`pct=`/`rf=`/`ri=`) per organizational `RFC 9989` migration.
- **References:** IETF RFC 9989, *Domain-Based Message Authentication, Reporting, and Conformance
  (DMARC)*, Section 5 — <https://www.rfc-editor.org/info/rfc9989>; IETF RFC 7489 (obsolete) —
  <https://www.rfc-editor.org/info/rfc7489>

### EDM-DMARC-002 Enforced DMARC Policy Progression (p=quarantine to p=reject) Based on Telemetry

- **Requirement:** Active sending domains must progress from `p=none` monitoring only after `rua`
  reports show legitimate senders achieve aligned SPF or DKIM pass (`EDM-AUTH-001`), enforcing
  `p=quarantine` and progressing to `p=reject` (with non-sending and parked domains publishing
  `p=reject` immediately without an extended `p=none` phase).
- **Security Objective:** Prevent unauthorized actors from sending spoofed email claiming the
  organization's visible `From` domain.
- **Risk:** Leaving sending or parked domains indefinitely at `p=none` provides visibility only and
  blocks zero direct-domain phishing messages.
- **Applicability:** All organizational domains; non-sending domains require immediate `p=reject`.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit every domain's `p=` tag (`none`, `quarantine`, `reject`); require documented remediation
     tracking and target promotion dates for any active domain still at `p=none`.
  2. For active domains at `p=quarantine`/`p=reject`, verify `rua` telemetry confirms zero blocked
     legitimate enterprise mail streams prior to escalation; verify 100% of non-sending domains
     publish `p=reject`.
- **Expected Result:** Non-sending domains enforce `p=reject`, and sending domains enforce `p=reject`
  or `p=quarantine` (or hold documented telemetry-backed remediation plans from `p=none`).
- **Evidence:** Domain policy inventory, `rua` compliance reports, and escalation change records.
- **Remediation:** Remediate unaligned legitimate senders identified in `rua` reports, elevate
  `p=none` domains to `p=quarantine` then `p=reject`, and set `p=reject` on all parked domains.
- **References:** IETF RFC 9989, Sections 5.4, 6 — <https://www.rfc-editor.org/info/rfc9989>;
  NIST SP 800-177 Rev. 1, Section 2.3 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-DMARC-003 Subdomain (sp=) and Non-Existent Subdomain (np=) Policy Protection

- **Requirement:** Organizational `_dmarc` records MUST explicitly set `sp=reject` (or documented
  `sp=quarantine`) rather than defaulting weakly when testing at `p=none`, SHOULD publish
  `np=reject` (`RFC 9989` §5.4) to reject mail spoofing non-existent subdomains while preserving
  compatibility for active legitimate subdomains, and MUST publish defensive `_dmarc` policies if
  an active organizational domain holds `p=none`.
- **Security Objective:** Prevent adversaries from bypassing organizational domain controls by
  forging unconfigured or non-existent subdomains (such as `billing-alerts.example.com`).
- **Risk:** Attackers exploit missing `sp=`/`np=` controls to send unchallenged phishing from
  invented subdomains when the parent domain focuses only on apex enforcement.
- **Applicability:** All apex organizational domains (`p=` record holders).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Parse `_dmarc.<domain>` TXT records to verify `sp=` and `np=` tags are present and enforced
     (`sp=reject` / `sp=quarantine`, `np=reject` per `RFC 9989`).
  2. Query a synthetic non-existent subdomain (`_dmarc.<nonexistent>.<domain>`) through an
     RFC 9989 evaluator to confirm DNS Tree Walk inheritance resolves to the intended policy.
- **Expected Result:** Subdomain (`sp=`) and non-existent subdomain (`np=`) policies enforce
  `quarantine`/`reject` matching risk posture, verified across DNS Tree Walk boundaries.
- **Evidence:** Apex `_dmarc` TXT records and Tree Walk policy resolution test outputs.
- **Remediation:** Add `sp=reject` and `np=reject` to apex `_dmarc` records (moving legitimate
  exceptions to explicit subdomain `_dmarc` overrides first).
- **References:** IETF RFC 9989, Section 5.4 — <https://www.rfc-editor.org/info/rfc9989>; NIST
  SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-DMARC-004 Strict Identifier Alignment (aspf / adkim) Verification & Header From Binding

- **Requirement:** Domains MUST require DMARC identifier alignment on outbound streams and inbound
  evaluators MUST verify the `RFC 5322.From` domain matches the authenticated SPF `MAIL FROM`
  domain (`RFC 9989` §4.3 removes legacy `HELO`-only alignment fallback) or DKIM `d=` domain under
  configured `aspf=` / `adkim=` mode (strict `=s` for high-trust/financial apex domains, or relaxed
  `=r` where subdomain delegation requires organizational alignment), rejecting messages carrying
  multiple conflicting `RFC 5322.From` headers (`RFC 9989` §6.6).
- **Security Objective:** Close bypasses involving mismatched subdomains (`adkim=s` vs `r`),
  unaligned `Return-Path` bounces, and multi-`From` header smuggling.
- **Risk:** Relaxed alignment across shared hosting subdomains or unvalidated multi-`From` headers
  lets an attacker with control of one low-trust subdomain spoof the parent apex domain.
- **Applicability:** High-trust organizational mail domains and all inbound DMARC receivers.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `adkim=` and `aspf=` settings across high-trust apex domains; verify strict alignment
     (`s`) is enforced where shared multi-tenant subdomains exist.
  2. Test inbound SEG/MTA DMARC handling using multi-`From` synthetic headers to confirm automatic
     rejection or DMARC failure without delivering ambiguous `From` values to users.
- **Expected Result:** Alignment strictness reflects domain trust boundaries (`=s` where required),
  and inbound receivers reject/fail messages carrying multiple `RFC 5322.From` headers.
- **Evidence:** DMARC alignment policy inventory and inbound multi-`From` test logs.
- **Remediation:** Set `adkim=s; aspf=s` on isolated apex domains without arbitrary subdomain
  senders, and configure inbound SEGs to reject multi-`From` messages.
- **References:** IETF RFC 9989, Sections 4.3, 5.4, 6.6 —
  <https://www.rfc-editor.org/info/rfc9989>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-DMARC-005 Aggregate (rua) Reporting Pipeline & External Authorization Records

- **Requirement:** Every `_dmarc` record MUST configure a monitored `rua=` reporting URI (`RFC 9990`)
  capable of ingesting compressed XML aggregate reports, and any third-party external reporting
  destination (`rua=mailto:...@vendor.tld`) MUST publish a valid `_report._dmarc.<vendor.tld>` TXT
  authorization record (`v=DMARC1;`) per `RFC 9990` §7.1 so receivers deliver reports reliably.
- **Security Objective:** Maintain continuous visibility into alignment failures, shadow senders,
  and active spoofing campaigns across all owned domains.
- **Risk:** Unmonitored `rua` inboxes or missing external `_report._dmarc` DNS records cause
  receiving providers to drop aggregate reports silently, blinding security teams before and after
  policy enforcement.
- **Applicability:** All domains publishing DMARC records (`p=none`, `p=quarantine`, `p=reject`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Parse `rua=` addresses across all `_dmarc` records and verify every external `mailto:` target
     domain publishes `<sending-domain>._report._dmarc.<report-domain>` (or wildcard
     `*._report._dmarc.<report-domain>`) TXT containing `v=DMARC1`.
  2. Inspect the DMARC analytics platform verifying fresh daily aggregate reports received within the
     last 72 hours for active mail domains and active bounce/ingestion health checks.
- **Expected Result:** All domains list valid `rua=` endpoints backed by valid `_report._dmarc` DNS
  authorizations and active telemetry ingestion.
- **Evidence:** DNS `_dmarc` and `_report._dmarc` TXT outputs alongside recent report ingestion logs.
- **Remediation:** Publish valid `rua=` endpoints, coordinate external report DNS authorization with
  reporting providers (`*._report._dmarc`), and confirm XML parsing pipeline operation.
- **References:** IETF RFC 9990, *DMARC Aggregate Reporting*, Section 7.1 —
  <https://www.rfc-editor.org/info/rfc9990>; IETF RFC 9989 —
  <https://www.rfc-editor.org/info/rfc9989>

### EDM-DMARC-006 Failure (ruf) Reporting Privacy Governance & Incident Triage

- **Requirement:** Prior to enabling forensic/failure (`ruf=`) reporting (`RFC 9991`), organizations
  must evaluate PII and confidential-header exposure (`RFC 9991` §5 privacy considerations), restrict
  `ruf=` targets to security-controlled encrypted mailboxes or vetted processors rather than unvetted
  external destinations, and integrate unexpected spoofing spikes from DMARC telemetry into SOC triage.
- **Security Objective:** Prevent unintended leakage of sensitive user/subject metadata via third-
  party failure reports while still operationalizing spoof intelligence for incident response.
- **Risk:** `ruf` forensic samples can include sensitive email headers, partial bodies, or internal
  recipients; careless external `ruf=` forwarding leaks corporate data to third parties or attackers.
- **Applicability:** All domains where `ruf=` is configured or evaluated alongside aggregate monitoring.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit all `_dmarc` records for `ruf=` and `fo=` parameters; verify privacy approval (`DPB-PIA`)
     and data-handling controls exist for any domain publishing `ruf=`.
  2. Confirm aggregate/failure spoofing spikes trigger alert rules and triage tickets in SOC workflows
     (`IR-DETECTION`).
- **Expected Result:** `ruf=` destinations are either omitted where unnecessary or strictly restricted
  to privacy-approved internal/contracted security sinks, and DMARC spoof alerts feed SOC triage.
- **Evidence:** DMARC `ruf=` privacy sign-off records, destination mailbox access ACLs, and SIEM/SOC
  spoof alert configurations.
- **Remediation:** Remove unapproved third-party `ruf=` addresses, limit `ruf=` to controlled secure
  collectors if retained, and link high-volume DMARC `fail` bursts into SOC alerting.
- **References:** IETF RFC 9991, *DMARC Failure Reporting*, Section 5 —
  <https://www.rfc-editor.org/info/rfc9991>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-DMARC-001 | Valid DMARC Record Publication Under RFC 9989 / Legacy RFC 7489 Compatibility | Required | `NOT-TESTED` | | | | |
| EDM-DMARC-002 | Enforced DMARC Policy Progression (p=quarantine to p=reject) Based on Telemetry | Required | `NOT-TESTED` | | | | |
| EDM-DMARC-003 | Subdomain (sp=) and Non-Existent Subdomain (np=) Policy Protection | Required | `NOT-TESTED` | | | | |
| EDM-DMARC-004 | Strict Identifier Alignment (aspf / adkim) Verification & Header From Binding | Recommended | `NOT-TESTED` | | | | |
| EDM-DMARC-005 | Aggregate (rua) Reporting Pipeline & External Authorization Records | Required | `NOT-TESTED` | | | | |
| EDM-DMARC-006 | Failure (ruf) Reporting Privacy Governance & Incident Triage | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the registered domains, `_dmarc`
policies, `rua`/`ruf` destinations, and inbound evaluators actually in scope, and those excluded.

## 7. References

- IETF RFC 9989, *Domain-Based Message Authentication, Reporting, and Conformance (DMARC)* (2026) —
  <https://www.rfc-editor.org/info/rfc9989> — IETF-TRUST-LEGAL
- IETF RFC 9990, *DMARC Aggregate Reporting* (2026) —
  <https://www.rfc-editor.org/info/rfc9990> — IETF-TRUST-LEGAL
- IETF RFC 9991, *DMARC Failure Reporting* (2026) —
  <https://www.rfc-editor.org/info/rfc9991> — IETF-TRUST-LEGAL
- IETF RFC 7489, *DMARC* (2015, obsolete — historical comparison only) —
  <https://www.rfc-editor.org/info/rfc7489> — IETF-TRUST-LEGAL
- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
