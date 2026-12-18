# Email Authentication Architecture Checklist

## Metadata

- **Checklist ID:** EDM-AUTH
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Enterprise mail domains, marketing/transactional SaaS platforms,
  mailing-list/forwarding relays, and inbound boundary verifiers
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

SPF, DKIM, and DMARC only deliver effective anti-spoofing protection when combined across every
authorized outbound mail channel and preserved cleanly through indirect routing. Shadow IT SaaS
tools sending unauthenticated mail, unvalidated `Authentication-Results:` headers trusted from
outside networks (`RFC 8601`), forwarders breaking DKIM without `ARC` sealing (`RFC 8617`), and
unmonitored `rua` drops leave organizations vulnerable to both legitimate delivery disruption and
undetected sender spoofing.

This checklist establishes verifiable end-to-end architecture requirements for unified sender
inventories, dual SPF+DKIM alignment testing, outbound `ARC` signing on indirect flows, boundary
`Authentication-Results` stripping, BIMI/VMC governance, and shadow-sender detection aligned with
NIST SP 800-177 Rev. 1 and IETF standards.

## 2. Scope

**In scope**

- Unified authentication inventory across internal and third-party SaaS mail streams (`EDM-AUTH-001`)
- End-to-end cross-protocol alignment testing (SPF + DKIM + DMARC) (`EDM-AUTH-002`)
- Outbound `ARC` sealing for internal mailing-list and forwarder relays (`EDM-AUTH-003`)
- Inbound boundary stripping and recomputation of `Authentication-Results` (`EDM-AUTH-004`)
- BIMI and Verified Mark Certificate (VMC/CMC) governance (`EDM-AUTH-005`)
- Continuous DMARC/SPF/DKIM telemetry review and shadow-sender remediation (`EDM-AUTH-006`)

**Out of scope**

- Detailed SPF syntax and lookup limit rules — see [SPF Security](spf-security.md) (`EDM-SPF`)
- Detailed DKIM cryptography and rotation rules — see [DKIM Security](dkim-security.md) (`EDM-DKIM`)
- Detailed DMARC tag syntax and `p=` enforcement progression — see
  [DMARC Security](dmarc-security.md) (`EDM-DMARC`)

## 3. Applicability

- Controls `EDM-AUTH-001`, `EDM-AUTH-002`, `EDM-AUTH-004`, and `EDM-AUTH-006` apply to all
  organizations operating enterprise domains and inbound mail gateways.
- Control `EDM-AUTH-003` binds wherever internal distribution lists, ticketing bridges, or user
  forwarding services modify messages and re-transmit externally.
- Control `EDM-AUTH-005` applies as an `Advanced` requirement where BIMI brand logos are published.

## 4. Prerequisites

- **Access required:** Complete authorized-sender registry (ESPs, CRMs, HR/ITSM platforms), sample
  captured outbound message sources (`EML` with full headers), inbound SEG header-rewriting configs,
  and DMARC telemetry dashboards.
- **Permissions:** Auditor read permissions on DMARC telemetry tools, SEG configs, and SaaS mail
  integrations.
- **Preparation:** Collect at least one representative email generated from each corporate and SaaS
  sender stream for header inspection.
- **Authorisation:** Passive telemetry inspection and reading captured test message headers require
  system owner approval; synthetic loopback tests must target designated audit mailboxes only.

### Verification safety

- Reviewing sender inventories, sample message headers, and DMARC `rua` analytics is passive and
  non-disruptive.

## 5. Security Checklist

### EDM-AUTH-001 Unified Authentication Inventory Across All Authorized Mail Streams

- **Requirement:** Organizations must maintain an authoritative inventory mapping every approved
  mail-sending platform (on-premises MTAs, cloud suites, CRM, marketing ESP, HR, billing, and CI/CD
  notifiers) to its authorized sending domain/subdomain, assigned technical owner, SPF `include:`/IP,
  dedicated DKIM selector (`EDM-DKIM-003`), and verified DMARC alignment mode (`EDM-DMARC-004`).
- **Security Objective:** Prevent forgotten shadow-IT or vendor integrations from breaking under
  `p=reject` or persisting with stale DNS authorizations after offboarding.
- **Risk:** Uninventoried SaaS senders routinely trigger false-positive outages when DMARC escalates
  or tempt administrators to weaken DMARC back to `p=none`.
- **Applicability:** All business units provisioning applications or third-party platforms capable
  of sending organizational email.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Reconcile the centralized authorized-sender registry against procurement/SaaS catalogs and live
     DMARC `rua` passing-volume senders over the last 30 days.
  2. Confirm every entry records an active business owner, subdomain/return-path, SPF/DKIM alignment
     method, and last verification date within the past quarter.
- **Expected Result:** Every legitimate active mail sender appears in the inventory with complete
  owner attribution, dedicated DKIM selector, and verified DMARC alignment design.
- **Evidence:** Authoritative sender-stream registry reconciled against 30-day `rua` source reports.
- **Remediation:** Assign owners and remediate alignment for uncatalogued legitimate SaaS tools, and
  enforce procurement/IT security gates requiring `EDM-AUTH` onboarding before DNS approval.
- **References:** NIST SP 800-177 Rev. 1, *Trustworthy Email* —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>; M3AAWG Published Documents —
  <https://m3aawg.org/published-documents>

### EDM-AUTH-002 Cross-Protocol Alignment Integrity (SPF + DKIM + DMARC)

- **Requirement:** Every authorized production mail stream SHOULD pass aligned DKIM authentication
  (and aligned SPF on custom `MAIL FROM` subdomains where supported by the sender platform) so that
  `RFC 9989` DMARC alignment holds resiliently across both direct delivery and external mailing-list
  forwarding (`RFC 9989` §4.3 clarifies SPF alignment evaluates strictly the `MAIL FROM` identity).
- **Security Objective:** Ensure legitimate organizational mail maintains dual/resilient cryptographic
  and network authentication rather than relying on fragile SPF-only passes.
- **Risk:** Senders relying solely on SPF without aligned DKIM fail DMARC immediately whenever a
  recipient mailbox auto-forwards messages externally.
- **Applicability:** All active corporate and third-party SaaS mail streams.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Dispatch controlled test messages from each inventoried mail stream to a verifier mailbox and
     parse `Authentication-Results` (`RFC 8601`).
  2. Confirm `dkim=pass` with `header.d` aligned to `RFC 5322.From`, `spf=pass` aligned with
     `smtp.mailfrom` where applicable, and overall `dmarc=pass`.
- **Expected Result:** Every inventoried production mail stream demonstrates `dmarc=pass` backed by
  aligned DKIM (and aligned SPF where custom return-path is configured).
- **Evidence:** Captured `Authentication-Results` EML header outputs across all inventoried streams.
- **Remediation:** Configure custom return-path domains and per-service DKIM keys on non-aligned SaaS
  senders (`EDM-DKIM-003`) before enforcing `p=reject`.
- **References:** IETF RFC 9989, Section 4.3 — <https://www.rfc-editor.org/info/rfc9989>; IETF RFC
  8601 — <https://www.rfc-editor.org/info/rfc8601>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-AUTH-003 Indirect Mail Flow & Trusted Forwarder ARC Policy

- **Requirement:** Any internal mailing-list manager, helpdesk relay, or automatic forwarder that
  modifies headers/subjects or alters the `MAIL FROM` envelope before re-sending externally MUST be
  configured to add `ARC-Seal`, `ARC-Message-Signature`, and `ARC-Authentication-Results` headers
  (`RFC 8617`) recording pre-modification authentication state (`SRS` + `ARC`).
- **Security Objective:** Preserve cryptographic proof of prior SPF/DKIM/DMARC verification when
  authorized intermediaries rewrite subjects or add mailing-list footers.
- **Risk:** Modifying `Subject:` tags or appending list footers breaks incoming DKIM signatures while
  re-transmission breaks SPF, causing legitimate forwarded mail to be rejected at downstream DMARC
  receivers.
- **Applicability:** Mailing-list servers (Mailman, Google Groups, Exchange distribution relays) and
  ticketing/forwarding bridges.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory mailing lists, external forwarders, and ticketing relays modifying inbound mail before
     outbound re-emission.
  2. Inspect relayed message headers confirming valid `ARC-Seal` (`i=1`), `ARC-Message-Signature`,
     and `ARC-Authentication-Results` headers signed with the intermediary's domain key.
- **Expected Result:** Forwarding and list-expansion relays preserve Sender Rewriting Scheme (`SRS`)
  or sign valid `ARC` sets prior to downstream delivery.
- **Evidence:** List/forwarder configurations and sample relayed EML header chains showing `ARC-*`.
- **Remediation:** Enable `ARC` sealing (and `SRS` where rewriting envelope senders) on mailing lists
  and avoid header/footer modifications on already-DKIM-signed external flows where possible.
- **References:** IETF RFC 8617, *The Authenticated Received Chain (ARC) Protocol* —
  <https://www.rfc-editor.org/info/rfc8617>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-AUTH-004 Authentication Results Header Strip-and-Recompute on Inbound Boundary

- **Requirement:** Receiving edge MTAs and Mail Delivery Agents MUST inspect inbound messages at the
  trust boundary and delete or rename any pre-existing `Authentication-Results:` header field
  whose `authserv-id` matches the local administrative domain (`RFC 8601` §5) prior to appending
  freshly computed verification results.
- **Security Objective:** Prevent an external attacker from injecting forged `Authentication-Results:
  example.com; dmarc=pass` headers into raw email data to deceive downstream filters or MUAs.
- **Risk:** Without boundary stripping, downstream filters or client plugins that trust unverified
  `Authentication-Results` headers treat forged spoofed mail as authenticated (`AUTH` spoofing).
- **Applicability:** All inbound border MTAs, SEGs, and internal mailbox trust boundaries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review edge MTA/SEG header-cleanup policies (`header_checks`, SpamAssassin/Rspamd `authserv-id`
     stripping settings) verifying removal of untrusted external `Authentication-Results` headers.
  2. Inject a synthetic staging test message carrying a forged `Authentication-Results:
     <local-authserv-id>; dmarc=pass` header and inspect delivered headers to verify removal.
- **Expected Result:** Forged external `Authentication-Results` headers matching the organization's
  `authserv-id` are stripped at ingress and replaced solely by verified results.
- **Evidence:** MTA header-stripping configs and staging boundary-stripping test message output.
- **Remediation:** Configure edge MTA `header_checks` or SEG ingress rules per `RFC 8601` §5 to
  strip or `X-` prefix external `Authentication-Results` headers claiming local `authserv-id`.
- **References:** IETF RFC 8601, *Message Header Field for Indicating Message Authentication Status*,
  Section 5 — <https://www.rfc-editor.org/info/rfc8601>

### EDM-AUTH-005 BIMI & Verified Mark Certificate (VMC) Governance

- **Requirement:** Organizations publishing Brand Indicators for Message Identification (`BIMI`) DNS
  records (`default._bimi.<domain>`) must enforce prerequisite DMARC `p=quarantine` (no `pct<100`
  legacy exceptions) or `p=reject` across organizational and sending subdomains, serve a conforming
  SVG Tiny P/S trademark logo over HTTPS, obtain a CA-issued Verified Mark Certificate (VMC) or
  Common Mark Certificate (CMC) where required by supporting receivers, and monitor VMC expiration
  and CT logs alongside TLS certificates (`EDM-CT`).
- **Security Objective:** Prevent unauthorized brand-logo display and ensure cryptographic brand
  identity indicators rely strictly on enforced DMARC authentication.
- **Risk:** An expired VMC, weak DMARC `p=none`/`sp=none`, or unprotected SVG host silently strips
  brand verification badges or creates trust-indicator confusion across customer mailboxes.
- **Applicability:** Organizations deploying `BIMI` on customer-facing domains.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Query `default._bimi.<domain>` `TXT` records, verify the `l=` SVG image URL fetches cleanly over
     HTTPS matching SVG Tiny P/S rules, and inspect the `a=` PEM Verified Mark Certificate chain.
  2. Verify prerequisite apex and subdomain DMARC enforcement (`p=quarantine` or `p=reject`,
     `sp=quarantine`/`reject`) and track VMC expiry inside the certificate inventory (`CRY-CERT-003`).
- **Expected Result:** `BIMI` records reference valid HTTPS SVG Tiny P/S logos and active VMC/CMC
  chains backed by strictly enforced DMARC policies.
- **Evidence:** `_bimi` DNS record, VMC chain expiry verification, and prerequisite DMARC checks.
- **Remediation:** Escalate prerequisite DMARC policies to `p=reject`, host valid SVG Tiny P/S and
  VMC PEM assets over HTTPS, and onboard VMC renewal into automated expiry alerting.
- **References:** M3AAWG Published Documents — <https://m3aawg.org/published-documents>; NIST SP
  800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-AUTH-006 Continuous DMARC/SPF/DKIM Telemetry Review & Shadow-Sender Detection

- **Requirement:** Security and messaging operations must review `rua` aggregate authentication
  reports continuously (weekly review cadence plus automated threshold alerting) to detect sudden
  drops in passing authentication rates, new unapproved shadow-IT sending services, and spikes in
  DMARC-failing source IPs/ASNs, remediating broken alignments promptly.
- **Security Objective:** Maintain sustained email authentication integrity after initial rollout and
  detect unsanctioned SaaS senders or active spoofing waves early.
- **Risk:** Vendor certificate/DKIM changes or marketing teams spinning up unvetted ESP tools silently
  erode DMARC pass rates if `rua` telemetry goes unmonitored after reaching `p=reject`.
- **Applicability:** All active organizational domains publishing `rua=` telemetry.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify automated threshold alerts notify messaging/SOC teams on unknown passing/failing source
     IPs (`shadow senders`), drops in DKIM/SPF alignment (`<98%` authorized pass), and fail spikes.
  2. Review the past 30 days of remediation tickets spawned by `rua` report reviews confirming timely
     triage and sender onboarding or blocking.
- **Expected Result:** Automated DMARC analytics generate shadow-sender and pass-rate alerts, backed
  by documented remediation tickets.
- **Evidence:** DMARC analytics alert rule exports, 30-day compliance trend report, and remediation
  tickets.
- **Remediation:** Configure automated webhook/email alerting on DMARC telemetry thresholds and assign
  weekly review ownership across security and IT messaging operations.
- **References:** IETF RFC 9990, *DMARC Aggregate Reporting* —
  <https://www.rfc-editor.org/info/rfc9990>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-AUTH-001 | Unified Authentication Inventory Across All Authorized Mail Streams | Required | `NOT-TESTED` | | | | |
| EDM-AUTH-002 | Cross-Protocol Alignment Integrity (SPF + DKIM + DMARC) | Required | `NOT-TESTED` | | | | |
| EDM-AUTH-003 | Indirect Mail Flow & Trusted Forwarder ARC Policy | Recommended | `NOT-TESTED` | | | | |
| EDM-AUTH-004 | Authentication Results Header Strip-and-Recompute on Inbound Boundary | Required | `NOT-TESTED` | | | | |
| EDM-AUTH-005 | BIMI & Verified Mark Certificate (VMC) Governance | Advanced | `NOT-TESTED` | | | | |
| EDM-AUTH-006 | Continuous DMARC/SPF/DKIM Telemetry Review & Shadow-Sender Detection | Required | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the authorized mail streams,
forwarding relays, BIMI records, and `rua` telemetry pipelines actually in scope, and those
explicitly excluded.

## 7. References

- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 9989, *Domain-Based Message Authentication, Reporting, and Conformance (DMARC)* (2026) —
  <https://www.rfc-editor.org/info/rfc9989> — IETF-TRUST-LEGAL
- IETF RFC 9990, *DMARC Aggregate Reporting* (2026) —
  <https://www.rfc-editor.org/info/rfc9990> — IETF-TRUST-LEGAL
- IETF RFC 8617, *The Authenticated Received Chain (ARC) Protocol* (2019) —
  <https://www.rfc-editor.org/info/rfc8617> — IETF-TRUST-LEGAL
- IETF RFC 8601, *Message Header Field for Indicating Message Authentication Status* (2019) —
  <https://www.rfc-editor.org/info/rfc8601> — IETF-TRUST-LEGAL
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
