# Phishing Protection Checklist

## Metadata

- **Checklist ID:** EDM-PHISHING
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Enterprise email platforms, Secure Email Gateways, SOC email triage
  pipelines, and executive/high-risk user mailboxes
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Even with `p=reject` DMARC policies protecting direct domain spoofing, adversaries target users
via executive display-name impersonation, Internationalized Domain Name (IDN) punycode homographs,
newly registered cousin domains, lookalike `Reply-To:` lures, and Business Email Compromise (BEC)
campaigns. Without impersonation classifiers, brand-cousin monitoring, rapid user reporting with
automated post-delivery mailbox clawback, and optional S/MIME cryptographic signing for high-trust
approvals, phishing campaigns bypass perimeter controls and reach decision-makers.

This checklist specifies technical anti-phishing engineering controls for display-name and VIP
spoof filtering, homograph/cousin-domain protection, external-sender indicators, defensive domain
monitoring, SOC reporting and post-delivery clawback, and S/MIME message signing aligned with NIST
SP 800-177 Rev. 1 and M3AAWG guidance.

## 2. Scope

**In scope**

- Executive, VIP, and display-name impersonation detection (`EDM-PHISHING-001`)
- IDN punycode homograph and lookalike cousin-domain filtering (`EDM-PHISHING-002`)
- External sender warning indicators and first-contact sender telemetry (`EDM-PHISHING-003`)
- Proactive lookalike-domain detection and takedown workflows (`EDM-PHISHING-004`)
- User phishing reporting mechanisms and automated post-delivery mailbox clawback (`EDM-PHISHING-005`)
- S/MIME or PGP cryptographic signing for high-trust communications (`EDM-PHISHING-006`)

**Out of scope**

- Human security awareness training programs — see
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)
- Core SPF/DKIM/DMARC authentication records — see [DMARC Security](dmarc-security.md) (`EDM-DMARC`)
- Malware attachment blocking and sandboxing — see
  [Mail Gateway Security](mail-gateway-security.md) (`EDM-GATEWAY`)

## 3. Applicability

- Controls `EDM-PHISHING-001`–`EDM-PHISHING-005` apply across all enterprise mail platforms and
  Secure Email Gateways handling external inbound mail.
- Control `EDM-PHISHING-006` applies as an `Advanced` safeguard for finance, executive, legal, and
  treasury workflows authorizing wire transfers or sensitive approvals over email.

## 4. Prerequisites

- **Access required:** Read-only access to anti-phishing policies (Microsoft Defender for Office 365
  impersonation policies, Google Workspace safety settings, or SEG anti-BEC rules), VIP/executive
  target rosters, brand monitoring feeds, and SOAR clawback playbooks.
- **Permissions:** Security auditor read permissions on SEG/tenant anti-phishing consoles and SOC
  phishing-triage workflows.
- **Preparation:** Obtain the maintained list of high-profile target identities (executives, board
  members, finance approvers) and protected corporate/brand domains.
- **Authorisation:** Passive configuration review is safe; synthetic BEC/lookalike test dispatches
  require documented authorization and scoping to dedicated test mailboxes.

### Verification safety

- Auditing impersonation rules, external banners, and clawback automation configurations is passive
  and non-disruptive.
- Phishing simulation tests or live clawback verification must run solely on test messages/test
  mailboxes to avoid deleting legitimate production user messages.

## 5. Security Checklist

### EDM-PHISHING-001 Executive, VIP & Lookalike Display-Name Spoof Detection

- **Requirement:** Email security filters must enforce display-name impersonation protection covering
  executives, finance approvers, HR, and IT administrators alongside protected corporate domain names,
  quarantining or flagging external messages where the `From` display name matches an internal
  identity or where `From` conflicts with `Reply-To` domains.
- **Security Objective:** Detect CEO-fraud, payroll-redirect, and vendor-invoice BEC lures that pass
  authentication under free webmail or lookalike sender accounts.
- **Risk:** Attackers register external freemail accounts carrying an executive's exact display name
  to solicit wire transfers or gift cards because DMARC does not restrict free-provider sender names.
- **Applicability:** All inbound email security platforms serving corporate users.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect anti-impersonation user/domain policies verifying inclusion of current executives,
     board members, finance signatories, and primary brand domains, kept updated on role changes.
  2. Verify action settings quarantine/flag matching external messages and detect external `Reply-To`
     mismatches on high-risk lures.
- **Expected Result:** Impersonation policies actively protect high-risk personnel and domains and
  quarantine or isolate suspect display-name and `Reply-To` mismatches.
- **Evidence:** Impersonation policy configurations, protected-user roster sync logs, and quarantine
  rule actions.
- **Remediation:** Populate and automate sync of high-target VIP/finance identities into gateway
  impersonation protection and enable `Reply-To` mismatch flagging.
- **References:** NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

### EDM-PHISHING-002 Confusable / Homograph (IDN Punycode) & Lookalike Domain Defense

- **Requirement:** Mail gateways must detect and quarantine inbound messages originating from
  confusable lookalike domains (`typosquatting`, edit-distance 1–2 variants, character substitution
  such as `rn` vs `m`) and mixed-script IDN punycode (`xn--`) spoofing corporate or partner domains,
  PAIRed with domain age/reputation checks (`newly registered domains`).
- **Security Objective:** Block homograph and lookalike cousin-domain phishing designed to bypass
  exact-domain DMARC enforcement on the primary domain.
- **Risk:** Even with `p=reject` on `example.com`, an attacker registering `examp1e.com` or an IDN
  lookalike passes their own SPF/DKIM/DMARC records cleanly unless cousin-domain heuristics catch it.
- **Applicability:** All inbound Secure Email Gateways and integrated cloud phishing detectors.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review SEG/cloud domain-impersonation and lookalike heuristics confirming active fuzzy/edit-
     distance matching against corporate and key partner domains plus IDN punycode inspection.
  2. Confirm newly registered/observed domain rules hold or elevate risk scoring on external links
     and sender domains registered within recent days.
- **Expected Result:** Confusable lookalike variants and suspicious IDN punycode senders targeting
  protected domains are automatically flagged or quarantined.
- **Evidence:** Domain impersonation policy configs, newly-registered-domain rule thresholds, and
  sample blocked cousin-domain detections.
- **Remediation:** Enable domain-impersonation/intelligence rules in the SEG/ICES platform, include
  key vendor/partner domains alongside corporate domains, and quarantine high-confidence lookalikes.
- **References:** M3AAWG Published Documents — <https://m3aawg.org/published-documents>; NIST SP
  800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-PHISHING-003 External Sender Warning Banners & First-Time Sender Telemetry

- **Requirement:** Mail platforms should present native non-intrusive external-sender and first-contact
  indicators (preferring MUA native tags/banners such as Exchange native `External` tag rather than
  modifying MIME bodies prior to forwarding, which invalidates DKIM signatures) alongside alerting on
  first-time external correspondents impersonating frequent contacts.
- **Security Objective:** Provide clear sender-origin cues to recipients without breaking upstream
  cryptographic DKIM verification.
- **Risk:** Injecting inline HTML warning banners directly into the message body on transit alters
  message hashes (`bh=`), breaking DKIM verification and `ARC` integrity if forwarded downstream,
  while absent cues increase blind trust in external lures.
- **Applicability:** All enterprise cloud mail tenants and webmail/desktop MUAs.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify external-sender and first-contact warning features are enabled in mail tenant/MUA
     settings.
  2. Confirm indicators are rendered natively at the mailbox client layer (post-verification or UI
     metadata) rather than mutating MIME bodies upstream of DKIM verification.
- **Expected Result:** Recipients see clear native external/first-contact cues while original DKIM
  signatures remain valid prior to delivery.
- **Evidence:** Native external-tagging configuration (`Set-ExternalInOutlook` / equivalent) and
  captured message header verifying intact DKIM `pass` alongside external UI tag.
- **Remediation:** Replace destructive transport-rule HTML disclaimer prepend rules with native
  client-side external-sender tagging and first-contact warnings.
- **References:** M3AAWG Published Documents — <https://m3aawg.org/published-documents>; NIST SP
  800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-PHISHING-004 Defensive Registration & Takedown Monitoring for Cousin Domains

- **Requirement:** Organizations should continuously monitor Certificate Transparency logs (`EDM-CT`),
  WHOIS/RDAP newly registered domain feeds, and DNS `MX` activation across high-similarity cousin
  permutations of core corporate brands, maintaining documented registrar/abuse-desk takedown and
  blocklist update procedures (and optionally maintaining defensive registrations for critical brand
  typos configured with `EDM-SPF-005` / `EDM-DMARC-002`).
- **Security Objective:** Detect attacker phishing infrastructure setup before campaigns launch or
  revoke/sinkhole impersonating domains rapidly once observed.
- **Risk:** Attackers register lookalike domains, acquire valid ACME certificates, and configure `MX`/
  `SPF` days ahead of BEC launches; reactive blocking after victim reports leaves days of exposure.
- **Applicability:** Customer-facing brands, regulated enterprises, and targeted organizations.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify brand-impersonation monitoring ingests Certificate Transparency precertificates (`RFC 9162`)
     and newly registered lookalike domain feeds.
  2. Review recent takedown/blocking records confirming newly spotted impersonation domains are
     automatically pushed to Protective DNS (`EDM-DNS-005`) and SEG blocklists and escalated to
     abuse contacts.
- **Expected Result:** Lookalike registration and CT monitoring alerts fire automatically and feed
  internal DNS/SEG blocklists and external takedown playbooks.
- **Evidence:** Lookalike monitoring feed configuration, sample alert-to-blocklist tickets, and takedown
  SOP documentation.
- **Remediation:** Subscribe lookalike domain patterns into CT/RDAP monitoring tooling, link alerts to
  SEG/PDNS blocklists, and formalize registrar/hosting abuse-escalation templates.
- **References:** IETF RFC 9162, *Certificate Transparency Version 2.0* —
  <https://www.rfc-editor.org/info/rfc9162>; M3AAWG Published Documents —
  <https://m3aawg.org/published-documents>

### EDM-PHISHING-005 End-to-End Email Phishing Triage, Reporting Add-in & Post-Delivery Clawback

- **Requirement:** Enterprise mail clients must deploy an accessible one-click phishing reporting
  button forwarding full raw headers (`RFC 5322` `.eml`) to a dedicated SOC triage pipeline, paired
  with automated Search-and-Purge (`post-delivery clawback` / Zero-Hour Auto Purge) capabilities to
  quarantine identical or campaign-linked malicious messages across all recipient mailboxes within
  defined containment SLAs (`IR-CONTAINMENT`).
- **Security Objective:** Minimize dwell time in unclicked mailboxes once any recipient or telemetry
  source identifies a delivered phishing campaign.
- **Risk:** Deleting a reported phish only from the reporting user's inbox leaves copies sitting in
  dozens of colleagues' unread folders waiting to be clicked hours later.
- **Applicability:** All enterprise mail environments and SOC operations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm phishing-report button deployment across desktop, web, and mobile MUAs submitting full
     raw headers/attachments to the SOC triage queue.
  2. Verify automated clawback/purge tooling (`TRAP`, ZAP, Workspace Investigation Tool, or SOAR
     mailbox API) can query by Message-ID/sender/URL hash and purge across all mailboxes within SLA
     with audit logging.
- **Expected Result:** Users report suspect emails natively with full header fidelity, and SOC
  automation purges campaign copies across all mailboxes cleanly.
- **Evidence:** MUA add-in deployment profile, SOC triage playbook, and recent clawback execution log.
- **Remediation:** Deploy integrated reporting add-in across mail clients and implement API-driven
  cross-mailbox quarantine/clawback permissions under least-privilege SOC roles.
- **References:** NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-PHISHING-006 S/MIME or PGP Cryptographic Signing for High-Trust Internal Communications

- **Requirement:** Organizations handling high-impact treasury transfers, executive approvals, or
  regulated sensitive communications over email should evaluate deploying S/MIME (`NIST SP 800-177
  Rev. 1` §5) or OpenPGP end-to-end cryptographic message signing and encryption backed by managed
  enterprise/public PKI (`CRY-PKI`) so recipients verify non-repudiable end-user certificate identity
  distinct from domain-level DMARC.
- **Security Objective:** Provide cryptographic individual-sender authenticity and message-body
  confidentiality resilient even against compromised mail relays or gateway tampering.
- **Risk:** Domain-level DKIM/DMARC proves a message originated from an organizational mail server
  rather than guaranteeing which authorized employee actually authored an approved payment order
  or preventing intermediate mailbox-store exposure.
- **Applicability:** High-assurance finance, legal, executive, and regulated sensitive workflows.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify high-trust workflows authorized for S/MIME or PGP; verify signer certificates issue from
     trusted corporate PKI (`CRY-PKI`) with CRL/OCSP revocation checking enabled on MUAs.
  2. Confirm receiving MUAs display explicit cryptographic signature validation failures rather than
     silently accepting unsigned/tampered messages purporting to come from protected signers.
- **Expected Result:** High-trust workflows utilize validated S/MIME or PGP signatures backed by
  managed certificate lifecycle and recipient MUA verification.
- **Evidence:** S/MIME issuance policy, MUA verification settings, and out-of-band approval policy.
- **Remediation:** Deploy automated S/MIME certificate enrollment for target executive/finance roles
  or relocate financial authorizations to out-of-band authenticated ERP approval workflows.
- **References:** NIST SP 800-177 Rev. 1, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>; IETF RFC 5280 —
  <https://www.rfc-editor.org/info/rfc5280>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-PHISHING-001 | Executive, VIP & Lookalike Display-Name Spoof Detection | Required | `NOT-TESTED` | | | | |
| EDM-PHISHING-002 | Confusable / Homograph (IDN Punycode) & Lookalike Domain Defense | Required | `NOT-TESTED` | | | | |
| EDM-PHISHING-003 | External Sender Warning Banners & First-Time Sender Telemetry | Recommended | `NOT-TESTED` | | | | |
| EDM-PHISHING-004 | Defensive Registration & Takedown Monitoring for Cousin Domains | Recommended | `NOT-TESTED` | | | | |
| EDM-PHISHING-005 | End-to-End Email Phishing Triage, Reporting Add-in & Post-Delivery Clawback | Required | `NOT-TESTED` | | | | |
| EDM-PHISHING-006 | S/MIME or PGP Cryptographic Signing for High-Trust Internal Communications | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the mail platforms, protected VIP
lists, lookalike feeds, and SOAR clawback scopes actually covered, and those explicitly excluded.

## 7. References

- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC
- IETF RFC 9162, *Certificate Transparency Version 2.0* (2021) —
  <https://www.rfc-editor.org/info/rfc9162> — IETF-TRUST-LEGAL
- IETF RFC 5280, *Internet X.509 Public Key Infrastructure Certificate and CRL Profile* (2008) —
  <https://www.rfc-editor.org/info/rfc5280> — IETF-TRUST-LEGAL
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
