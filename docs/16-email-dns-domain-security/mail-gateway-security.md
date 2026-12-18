# Mail Gateway Security Checklist

## Metadata

- **Checklist ID:** EDM-GATEWAY
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Cloud and on-premises Secure Email Gateways (SEGs), integrated cloud
  email security (ICES), and mailbox border connectors
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Secure Email Gateways (SEGs) inspect inbound and outbound correspondence for malicious attachments,
weaponized links, header anomalies, and sensitive data leaks before messages reach user inboxes.
Bypassing the gateway by connecting directly to cloud mailbox hosts, delivering un-inspected macros
or nested archives, mis-handling indirect forwarder `ARC` chains, or failing open when malware
scanners degrade delivers ransomware and credential phishing straight to endpoints.

This checklist establishes verifiable requirements for strict SEG ingress enforcement, malicious
attachment and archive inspection, URL rewriting and sandboxing, header anomaly and `ARC` (`RFC 8617`)
verification, outbound DLP and forwarding controls, and fail-safe gateway monitoring aligned with
NIST SP 800-177 Rev. 1 and M3AAWG guidance.

## 2. Scope

**In scope**

- Strict MX ingress routing through authorized SEGs blocking direct-to-mailbox bypass (`EDM-GATEWAY-001`)
- Malicious attachment blocking, macro disarm, and archive inspection (`EDM-GATEWAY-002`)
- Time-of-click URL rewriting, detonation sandboxing, and redirect analysis (`EDM-GATEWAY-003`)
- Header anomaly detection and trusted-forwarder `ARC` verification (`EDM-GATEWAY-004`)
- Outbound gateway DLP, internal-header stripping, and auto-forward controls (`EDM-GATEWAY-005`)
- Fail-closed / safe-queue behavior and inspection engine health monitoring (`EDM-GATEWAY-006`)

**Out of scope**

- Base MTA process isolation and mailbox user login controls — see
  [Email Server Security](email-server-security.md) (`EDM-SERVER`)
- Executive impersonation banners, IDN lookalikes, and SOC clawback — see
  [Phishing Protection](phishing-protection.md) (`EDM-PHISHING`)
- Enterprise DLP policy taxonomy — see
  [Data Loss Prevention](../11-data-privacy-security/data-loss-prevention.md) (`DPB-DLP-002`)

## 3. Applicability

Applies universally to every organizational inbound and outbound email filtering path, whether
implemented via a perimeter SEG (appliance/cloud proxy in front of Exchange Online/Google Workspace)
or native API-integrated cloud email security controls.

## 4. Prerequisites

- **Access required:** Read-only access to SEG policy rules, cloud mailbox ingress connector ACLs,
  URL/attachment detonation policies, firewall rules covering port 25 ingress, and AV/sandbox
  health metrics.
- **Permissions:** Security auditor read permissions on email gateway admin consoles and cloud
  mailbox transport rules.
- **Preparation:** Identify all MX records, downstream mailbox tenant endpoints, and approved third-
  party relay/scanning hops (`ARC` sealed forwarders).
- **Authorisation:** Reading policy configs is passive; direct-to-MX-bypass tests or EICAR/test
  payload checks require prior system owner authorisation and non-production or test-mailbox scoping.

### Verification safety

- Reviewing SEG policies, mailbox receive connectors, and scanner telemetry is passive and safe.
- Do not submit live malware or untagged phishing tests across production mailboxes without explicit
  authorised test coordination; use standard harmless test markers only against dedicated test
  inboxes.

## 5. Security Checklist

### EDM-GATEWAY-001 Strict Inbound MX Routing Through Authorized Secure Email Gateways

- **Requirement:** Downstream mailbox platforms and internal mail servers must lock down inbound
  SMTP receive connectors and network ACLs to accept external port 25 traffic exclusively from
  authorized SEG egress IPs (or enforce verified TLS client certificates / connector headers),
  ensuring MX records advertise solely the SEG and preventing direct-to-tenant bypass.
- **Security Objective:** Eliminate the common gateway-bypass vector where attackers look up default
  cloud tenant MX endpoints (`tenant.mail.protection.outlook.com` etc.) and deliver malicious payloads
  directly around the SEG.
- **Risk:** If cloud mailbox connectors remain open to arbitrary internet IPs while DNS `MX` points
  to a third-party SEG, attackers bypass every attachment, URL, and spoofing filter trivially.
- **Applicability:** All architectures using a third-party or perimeter SEG in front of internal or
  cloud mailbox tenants.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query public `MX` records confirming all domains point strictly to authorized SEG hostnames.
  2. Inspect cloud mailbox inbound connector restrictions (`RestrictDomainsToIPAddresses` / firewall
     port 25 ACLs) to verify non-SEG external IP ranges are blocked from direct SMTP delivery.
- **Expected Result:** Mailbox platforms accept external inbound SMTP exclusively from verified
  SEG egress IPs or authenticated connectors, rejecting direct external bypass connections.
- **Evidence:** DNS `MX` lookup results, mailbox inbound connector configs, and external port 25
  bypass-denial probe log.
- **Remediation:** Configure restrictive IP/TLS-certificate inbound connectors on the mailbox tenant
  matching the SEG's published egress ranges and close direct firewall exposure on port 25.
- **References:** NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

### EDM-GATEWAY-002 Malicious Attachment Filtering, Macro Blocking & Archive Recursion Inspection

- **Requirement:** Mail gateways must enforce strict executable/script file-type blocking (true
  MIME/magic-byte verification, blocking `.exe`, `.dll`, `.js`, `.vbs`, `.hta`, `.lnk`, `.iso`,
  `.img`, and double extensions), strip or quarantine weaponized Office macros (`xlsm`/`docm`
  from untrusted senders), and recursively unpack/inspect nested or encrypted archives (quarantining
  unscannable password-protected attachments unless routed via documented exception workflows).
- **Security Objective:** Stop initial-access malware, ransomware droppers, and container-smuggled
  payloads delivered via email attachments.
- **Risk:** Relying solely on filename extension matching or failing to inspect ISO/encrypted ZIP
  containers lets adversaries deliver undetected executable loaders straight into user downloads.
- **Applicability:** All inbound mail gateways and integrated cloud attachment scanners.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review attachment blocking lists verifying magic-byte content inspection rather than filename-only
     checks, covering scripts, disk-image containers (`.iso`/`.img`/`.vhd`), and Office macro files.
  2. Inspect handling rules for password-protected or recursively nested archives verifying default
     quarantine/hold behavior rather than pass-through delivery.
- **Expected Result:** High-risk executables, script types, unverified macro attachments, and
  unscannable encrypted archives are blocked or quarantined by default.
- **Evidence:** SEG attachment filter policies, container recursion depth settings, and test
  quarantine logs.
- **Remediation:** Enable true-file-type attachment filtering blocking risky executables/containers
  and set unscannable password-protected attachments to quarantine with controlled user release.
- **References:** NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>;
  NIST SP 800-53 Rev. 5, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### EDM-GATEWAY-003 Time-of-Click URL Rewriting, Detonation Sandboxing & Link Analysis

- **Requirement:** Email security gateways must analyze embedded URLs (including QR codes/URL
  shorteners/redirect chains and newly registered domains) at delivery and rewrite or inspect
  outbound links at click time (`Time-of-Click`), routing unknown executable or document attachments
  through dynamic behavioral sandboxing before final delivery (`Dynamic Delivery` or hold-until-verdict).
- **Security Objective:** Neutralize delayed-weaponization phishing links where attackers alter
  benign landing pages into credential harvesters after initial delivery.
- **Risk:** Static delivery-time URL checks fail when attackers host clean pages during initial
  scanning and flip the payload hours later before recipients click.
- **Applicability:** All enterprise email gateways protecting workforce user mailboxes.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect URL defense settings confirming active link rewriting/time-of-click inspection, follow-
     redirect depth checking, and QR-code/image link scanning where supported.
  2. Review sandbox attachment policy confirming dynamic execution holds suspicious attachments
     pending verdict rather than delivering pre-detonation.
- **Expected Result:** Links undergo both delivery-time and click-time reputation/sandbox checks,
  and unknown active attachments wait for sandbox verdict prior to opening.
- **Evidence:** URL defense and sandbox policy exports alongside sample sandbox verdict logs.
- **Remediation:** Enable Time-of-Click URL protection and Dynamic Delivery sandboxing across all
  user mailbox groups with alerts on post-click verdict flips.
- **References:** NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

### EDM-GATEWAY-004 Spoofing, Header Anomaly & Authenticated Received Chain (ARC) Verification

- **Requirement:** Inbound gateways must enforce structural RFC 5322 header validation (rejecting
  duplicate `From:`, malformed display-name encodings, or null/unmatched reply anomalies) and
  MUST evaluate Authenticated Received Chain (`ARC`, `RFC 8617`) cryptographic seals strictly when
  the immediate signing intermediary belongs to an explicitly trusted list of forwarders/mailing
  lists (`EDM-AUTH-003`), preventing arbitrary external hosts from forging `arc=pass`.
- **Security Objective:** Preserve legitimate forwarded/mailing-list deliveries without creating an
  ARC-based DMARC bypass for attackers.
- **Risk:** Blindly trusting `ARC-Authentication-Results` (`cv=pass`) from any unvetted external
  signer lets an attacker self-seal a spoofed email and bypass DMARC quarantine/reject policies.
- **Applicability:** All inbound Secure Email Gateways enforcing DMARC and receiving forwarded mail.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect `ARC` seal trust lists in gateway/cloud mail settings to verify `ARC` overrides occur
     only for named, explicitly trusted forwarding intermediaries (`cv=pass` + allowlisted `d=`).
  2. Verify transport rules flag/reject duplicate `From:` headers and mismatches between `RFC 5321
     MAIL FROM`, `From:`, and `Reply-To:` domains (`EDM-PHISHING-001`).
- **Expected Result:** `ARC` overrides bind exclusively to explicitly trusted forwarder domains, and
  structurally malformed/multi-`From` messages are rejected or quarantined.
- **Evidence:** Trusted `ARC` sealer lists and anti-spoofing/header anomaly transport policy rules.
- **Remediation:** Remove wildcard/universal `ARC` trust overrides, restrict `ARC` evaluation to
  vetted forwarder domains, and enable strict malformed-header filtering.
- **References:** IETF RFC 8617, *The Authenticated Received Chain (ARC) Protocol* —
  <https://www.rfc-editor.org/info/rfc8617>; IETF RFC 9989 —
  <https://www.rfc-editor.org/info/rfc9989>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-GATEWAY-005 Outbound Gateway DLP, Header Stripping & Misdirected-Email Safeguards

- **Requirement:** Outbound mail gateways must route through active Data Loss Prevention policy
  inspection (`DPB-DLP-002`), strip internal RFC 1918 IP/host `Received:` hops from authenticated
  outbound user submissions where architecture allows (`privacy header scrubbing`), and prohibit
  user-configured automatic forwarding of corporate mail to arbitrary external personal accounts
  unless explicitly approved by security policy.
- **Security Objective:** Prevent sensitive corporate data, internal network topology details, and
  BEC-abused auto-forwards from silently leaving the mail perimeter.
- **Risk:** Compromised accounts routinely configure silent inbox auto-forwarding rules to external
  webmail boxes, while unstripped outbound headers leak internal hostnames and IP addresses.
- **Applicability:** All enterprise outbound SEGs and hosted mailbox tenants.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit outbound SEG/DLP connectors (`DPB-DLP-002`) and cloud anti-spam outbound policies to
     verify automated external inbox forwarding is blocked globally or restricted via explicit group
     exceptions.
  2. Inspect sample outbound email headers delivered externally confirming internal client IPs and
     private MTA hostnames are scrubbed by the edge relay.
- **Expected Result:** Outbound auto-forwarding to external domains is blocked by default, DLP
  policies inspect outbound mail, and internal client `Received:` headers are scrubbed.
- **Evidence:** Outbound forwarding policy configs, header inspection sample, and DLP connector link.
- **Remediation:** Disable automatic external forwarding globally in tenant outbound policies,
  enable `header_checks` privacy scrubbing on edge MTAs, and link outbound flow to `DPB-DLP-002`.
- **References:** NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-GATEWAY-006 Gateway Fail-Closed/Safe-Queue Behaviour & Inspection Availability Monitoring

- **Requirement:** Mail gateways must monitor anti-malware signature freshness, URL lookup latency,
  and sandbox queue health continuously; when critical inspection engines fail or time out, gateways
  must defer (`4xx` temporary SMTP deferral) or hold messages in quarantine rather than silently
  failing open (`bypassing AV/sandbox scanning`) into user inboxes.
- **Security Objective:** Ensure transient malware scanner or sandbox outages never become silent
  malware delivery windows.
- **Risk:** Default `fail-open` milter/content-filter settings (`milter_default_action = accept`)
  let attackers intentionally overwhelm or crash a scanner to bypass all attachment inspection.
- **Applicability:** All self-managed and appliance/cloud-managed SEGs using milters or sandboxes.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect milter and content-filter fallback actions (`milter_default_action`, sandbox timeout
     handling) confirming `tempfail` (`4xx` defer) or hold-in-quarantine rather than `accept`.
  2. Check AV signature update timestamps (`< 4h` freshness) and alerting rules on sandbox/scanner
     health degradation or queue depth spikes.
- **Expected Result:** Scanner/milter timeouts defer or quarantine mail cleanly (`tempfail`/`hold`),
  signature definitions update automatically, and health alerts fire on engine degradation.
- **Evidence:** Milter/sandbox fallback config excerpts, signature status logs, and alert rules.
- **Remediation:** Change `milter_default_action = tempfail` and sandbox timeouts to hold/quarantine
  rather than deliver-unscanned, and alert on signature staleness or scanner errors.
- **References:** NIST SP 800-53 Rev. 5, SC-24, SI-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; M3AAWG Published Documents —
  <https://m3aawg.org/published-documents>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-GATEWAY-001 | Strict Inbound MX Routing Through Authorized Secure Email Gateways | Required | `NOT-TESTED` | | | | |
| EDM-GATEWAY-002 | Malicious Attachment Filtering, Macro Blocking & Archive Recursion Inspection | Required | `NOT-TESTED` | | | | |
| EDM-GATEWAY-003 | Time-of-Click URL Rewriting, Detonation Sandboxing & Link Analysis | Required | `NOT-TESTED` | | | | |
| EDM-GATEWAY-004 | Spoofing, Header Anomaly & Authenticated Received Chain (ARC) Verification | Recommended | `NOT-TESTED` | | | | |
| EDM-GATEWAY-005 | Outbound Gateway DLP, Header Stripping & Misdirected-Email Safeguards | Recommended | `NOT-TESTED` | | | | |
| EDM-GATEWAY-006 | Gateway Fail-Closed/Safe-Queue Behaviour & Inspection Availability Monitoring | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the SEGs, ICES connectors, mailbox
tenant receive paths, and DLP policies actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 8617, *The Authenticated Received Chain (ARC) Protocol* (2019) —
  <https://www.rfc-editor.org/info/rfc8617> — IETF-TRUST-LEGAL
- IETF RFC 9989, *Domain-Based Message Authentication, Reporting, and Conformance (DMARC)* (2026) —
  <https://www.rfc-editor.org/info/rfc9989> — IETF-TRUST-LEGAL
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
