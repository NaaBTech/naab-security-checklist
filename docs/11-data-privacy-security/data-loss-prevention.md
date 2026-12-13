# Data Loss Prevention Checklist

## Metadata

- **Checklist ID:** DPB-DLP
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Semiannual
- **Applicable Environments:** Enterprise networks, secure web gateways, cloud collaboration/SaaS,
  managed endpoints, and analytics export pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Preventing accidental or unauthorized exfiltration of classified data requires active inspection and
policy enforcement across network egress points, SaaS/email channels, user endpoints, AI tools, and
bulk export workflows. Relying exclusively on perimeter firewalls or authentication leaves authorized
users and compromised endpoints free to copy sensitive files onto removable media, personal cloud
drives, or external web forms undetected.

This checklist defines verifiable Data Loss Prevention (DLP) requirements spanning network egress,
cloud/email collaboration, endpoint controls, shadow AI upload channels, incident calibration, and
application bulk export prevention, aligned with NIST SP 800-53 Rev. 5 (`AC-4`, `SC-7`, `SI-4`),
NIST SP 800-122, and CIS Controls v8.1.

## 2. Scope

**In scope**

- Egress network and secure web gateway (SWG) DLP policy enforcement (`DPB-DLP-001`)
- SaaS, email, and collaboration egress content inspection (`DPB-DLP-002`)
- Endpoint DLP controls for removable media, clipboard, and local print (`DPB-DLP-003`)
- DLP policy coverage across shadow AI and unsanctioned upload channels (`DPB-DLP-004`)
- DLP incident alerting, triage, and false-positive calibration (`DPB-DLP-005`)
- Prevention of unsanctioned bulk export from application and analytics stores (`DPB-DLP-006`)

**Out of scope**

- Data classification taxonomy and machine-readable sensitivity labelling — see
  [Data Classification](data-classification.md) (`DPB-CLASS`)
- Prevention of third-party analytics/tracker leakage from browser application code — see
  [Sensitive Data Protection](sensitive-data-protection.md) (`DPB-SENSITIVE-005`)
- SIEM ingestion and security alert correlation engineering — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- Corporate networks, VPN egress points, and Zero Trust / SASE proxies (`DPB-DLP-001`, `DPB-DLP-004`).
- Enterprise email, chat, and cloud file-sharing platforms (`DPB-DLP-002`).
- Managed corporate workstations and administrative jump hosts (`DPB-DLP-003`).
- Customer-facing applications, BI tools, CRM instances, and data warehouses (`DPB-DLP-006`).
- Security operations teams managing DLP telemetry (`DPB-DLP-005`).

## 4. Prerequisites

- **Access required:** Read-only access to SASE/SWG, CASB, email DLP, endpoint DLP management
  consoles, SIEM alert dashboards, and BI/CRM export permission settings.
- **Permissions:** Security auditor read permissions across DLP rulebases, label-matching configs,
  and audit logs.
- **Preparation:** Coordinate with the DLP/SOC team to verify ruleset versions and ensure synthetic
  validation tests (such as non-sensitive canary markers) execute only in designated test accounts.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the system
  and data owners within the agreed scope.

### Verification safety

- Reviewing DLP policies, label bindings, and alert logs is passive and safe during normal
  operations.
- Active policy tests MUST use synthetic, non-regulated test strings (or vendor test tokens) from
  authorized test accounts rather than real personal or payment card data, so tests do not generate
  actual data exposure or corrupt production compliance metrics.

## 5. Security Checklist

### DPB-DLP-001 Egress Network and Web Proxy DLP Policy Enforcement

- **Requirement:** Network egress proxies and Secure Web Gateways (SWG) MUST enforce DLP inspection
  policies over authorized HTTPS egress paths to detect and block or quarantine unapproved outbound
  transfers of Restricted or Confidential data (including exact data match, regex/checksum detectors
  for credentials and payment numbers, and sensitivity labels).
- **Security Objective:** Detect and block unauthorized exfiltration of sensitive payloads across web
  uploads, unsanctioned file-transfer sites, and external APIs.
- **Risk:** Without network/proxy-level inspection, compromised endpoints or malicious insiders can
  exfiltrate sensitive datasets over encrypted HTTPS sessions to external storage hosts unnoticed.
- **Applicability:** Enterprise user networks, VDI/jump hosts, and SASE egress gateways where TLS
  inspection is authorized by policy.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect the SWG/CASB DLP rulebase to verify active rules covering Restricted/Confidential labels,
     secrets/private keys, and regulated PII/financial identifiers on outbound `POST`/`PUT` requests.
  2. Confirm whether rules for high-impact transfers enforce `Block` (or `Quarantine`/justification
     override for Confidential workflows) rather than `Monitor-Only` everywhere.
  3. From a test workstation inside the inspected egress scope, attempt an outbound HTTPS upload
     containing a synthetic DLP test marker (never real sensitive data) to an external test endpoint
     and verify detection and blocking.
- **Expected Result:** Network/proxy DLP inspects authorized outbound HTTP(S) channels, enforces
  blocking rules for high-risk transfers, and logs/blocks synthetic test uploads.
- **Evidence:** SWG/SASE DLP policy exports, TLS-inspection exception list review, and synthetic
  egress test logs.
- **Remediation:** Enable SWG inline DLP inspection across managed egress traffic, restrict
  uninspected TLS bypass exceptions strictly to documented certificate-pinned endpoints, and switch
  critical detectors from audit-only to enforce mode.
- **References:** NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-122, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/122/final>; CIS Controls v8.1, Control 3 —
  <https://www.cisecurity.org/controls>

### DPB-DLP-002 SaaS, Email, and Collaboration Egress Content Inspection

- **Requirement:** Enterprise email gateways, cloud drives, and collaboration platforms MUST enforce
  DLP rules that inspect outbound messages, shared external links, and attachments for classified
  labels and sensitive identifiers, blocking external unencrypted transmission or requiring business
  justification and forced encryption/access revocation where external sharing is authorized.
- **Security Objective:** Prevent accidental misdirection of emails and over-permissive external file
  sharing containing customer PII or confidential business records.
- **Risk:** Auto-complete email errors and "anyone with the link" drive permissions are leading causes
  of reportable personal data breaches.
- **Applicability:** Email transport gateways (Microsoft Exchange Online, Google Workspace), cloud
  storage drives, and enterprise chat tools.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect email transport and SaaS DLP policies (for example, Microsoft Purview DLP or Google
     Workspace DLP rules) to confirm inspection covers both message bodies/attachments and cloud
     drive sharing events.
  2. Verify that Restricted files cannot be shared via anonymous/public links (`Anyone with link`) and
     that external email containing sensitive identifiers triggers blocking or mandatory encryption.
  3. Run a test from a sandboxed corporate test account attempting to share a labelled synthetic
     `Restricted` test document externally and verify the platform blocks the action.
- **Expected Result:** Email and collaboration platforms enforce automated DLP inspection, forbid
  public link sharing of Restricted documents, and block or protect sensitive external transfers.
- **Evidence:** Email/SaaS DLP configuration snapshots, public-link restriction policies, and synthetic
  test rejection screenshots/logs.
- **Remediation:** Enable SaaS DLP policies tied to sensitivity labels (`DPB-CLASS-003`), disable
  anonymous external link sharing for Confidential/Restricted tiers, and enforce outbound encryption
  for authorized external disclosures.
- **References:** NIST SP 800-53 Rev. 5, AC-4, AC-21 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-122, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/122/final>; OWASP User Privacy Protection Cheat Sheet —
  <https://cheatsheetseries.owasp.org/>

### DPB-DLP-003 Endpoint DLP Controls for Removable Media, Clipboard, and Local Print

- **Requirement:** Managed corporate endpoints and administrative workstations MUST enforce endpoint
  DLP policies restricting unencrypted copying of Confidential or Restricted files to removable USB
  storage, blocking unauthorized external cloud-sync clients, and controlling clipboard/screen capture
  or local printing from high-sensitivity administrative or customer-support sessions.
- **Security Objective:** Prevent local physical exfiltration and bypass of network DLP controls via
  removable drives, personal sync apps, or unmanaged printers.
- **Risk:** Even when network egress is locked down, unrestricted USB ports and local print queues
  allow complete extraction of local datasets without leaving network traces.
- **Applicability:** Corporate laptops, VDI desktops, and privileged administrative workstations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM/EDR/DLP endpoint policy profiles (Intune, Jamf, CrowdStrike, Purview Endpoint DLP,
     etc.) to confirm USB mass-storage write blocking or mandatory device-ID allowlisting with hardware
     encryption enforcement.
  2. Verify policy rules preventing Restricted-labelled files from being synced to unsanctioned personal
     storage clients or uploaded via personal browser profiles.
  3. On a test managed endpoint, confirm copying a synthetically labelled `Restricted` file to an
     unauthorized removable drive is blocked and logged.
- **Expected Result:** Unsanctioned USB mass storage writes and personal sync transfers of classified
  data are blocked on managed endpoints and recorded in central DLP logs.
- **Evidence:** Endpoint DLP policy JSON/XML extracts, MDM device-control configuration profiles, and
  test block audit events.
- **Remediation:** Deploy endpoint DLP and MDM device-control policies restricting removable media to
  approved encrypted devices and blocking Restricted content exfiltration via USB, print, or sync
  paths.
- **References:** NIST SP 800-53 Rev. 5, MP-7, AC-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 3 —
  <https://www.cisecurity.org/controls>

### DPB-DLP-004 DLP Policy Coverage Across Shadow AI and Unsanctioned Upload Channels

- **Requirement:** Browser isolation, SASE, and endpoint DLP controls MUST cover paste and file-upload
  actions to external generative AI services, public code/paste sites, and unsanctioned SaaS tools,
  blocking Confidential/Restricted data submission to unapproved services while guiding users toward
  contracted, zero-retention enterprise AI instances.
- **Security Objective:** Prevent employees from inadvertently submitting customer PII, source code,
  or proprietary datasets into external third-party AI training or logging pipelines.
- **Risk:** Pasting classified records or logs containing PII into public web prompts transfers data
  outside organizational custody, retention controls, and deletion guarantees.
- **Applicability:** All corporate endpoints, browser profiles, and internet egress proxies.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SWG/CASB and browser DLP rules to confirm external generative AI domains and public
     paste repositories are categorized and governed by upload/paste policies.
  2. Confirm that submitting Restricted-labelled files or sensitive patterns to unapproved AI domains
     is blocked at the browser/proxy layer, while approved enterprise instances enforce contractual
     no-training / zero-retention terms.
  3. Verify DNS/proxy block or isolation telemetry captures unauthorized AI upload attempts.
- **Expected Result:** Unapproved external AI and paste uploads containing sensitive data are blocked
  or isolated, and approved enterprise AI channels enforce contractual data-protection terms.
- **Evidence:** CASB/browser-extension DLP policy configurations, approved AI service registry, and
  synthetic paste/upload block logs.
- **Remediation:** Configure browser and proxy DLP rules restricting paste/upload to unapproved AI
  services and deploy enterprise-contracted AI gateways with DLP pre-filtering.
- **References:** NIST Privacy Framework v1.1 (CT.DP-P, PR.DS-P / AI guidance) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>; NIST SP 800-53 Rev. 5,
  AC-4, SA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-DLP-005 DLP Incident Alerting, Triage, and False-Positive Calibration

- **Requirement:** DLP policy triggers MUST generate structured security telemetry streamed to the
  central SIEM/SOAR platform with defined triage SLAs, escalation workflows for confirmed sensitive
  exposures, and regular detector tuning to minimize false positives that cause alert fatigue or
  trigger policy rollbacks.
- **Security Objective:** Ensure true exfiltration attempts are rapidly investigated while keeping DLP
  detectors accurate enough to sustain blocking enforcement.
- **Risk:** Untriaged alerts leave active leaks undetected, whereas noisy regex-only rules cause teams
  to disable blocking rules entirely.
- **Applicability:** All active network, SaaS, email, and endpoint DLP deployments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify DLP alert streams arrive in the central SIEM with user identity, source device/service,
     destination, matched classifier/label, and enforcement action (`Block`, `Notify`, `Audit`).
  2. Review the past 30–90 days of DLP incident tickets to verify adherence to triage SLAs and
     escalation of confirmed high-severity incidents to Incident Response.
  3. Inspect false-positive tuning metrics (precision tracking, suppression exceptions with expiry) to
     confirm detectors are regularly calibrated rather than broadly disabled.
- **Expected Result:** DLP telemetry reaches the SIEM continuously, alerts are triaged within SLA, and
  detector tuning preserves high-confidence blocking.
- **Evidence:** SIEM DLP log ingestion samples, closed DLP incident ticket sample, and tuning review
  records.
- **Remediation:** Integrate DLP event feeds into SIEM correlation pipelines, define tiered severity
  SLAs, and replace coarse regex rules with proximity keywords, checksum checks, or exact data match.
- **References:** NIST SP 800-53 Rev. 5, SI-4, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (DE.AE-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-DLP-006 Prevention of Unsanctioned Bulk Export from Application and Analytics Stores

- **Requirement:** Applications, CRM platforms, customer support portals, and BI/analytics tools MUST
  enforce role-based restrictions, row/volume quotas, and anomaly alerting on bulk CSV/JSON exports
  containing personal or confidential records, ensuring raw bulk downloads require explicit
  authorization and watermarked or audited justification.
- **Security Objective:** Mitigate insider exfiltration and compromised-account harvesting through
  legitimate UI/API "Export All" functions that bypass perimeter DLP controls.
- **Risk:** Even strong network DLP cannot easily distinguish an authorized analyst report from a
  compromised account downloading 500,000 customer profiles via a CRM export button.
- **Applicability:** SaaS CRMs, internal admin panels, BI dashboards (Looker, Tableau, Power BI),
  and data warehouse query consoles.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect RBAC permissions and export feature flags in CRM, support portals, and BI platforms to
     verify standard support/analyst roles cannot run unbounded full-table exports of PII.
  2. Verify row-count thresholds or anomaly alerts trigger on unusually large downloads (`> threshold`
     records per user/hour) and log the exporting identity, filter criteria, and timestamp.
  3. Confirm privileged bulk-export workflows require step-up approval or recorded ticket
     justification.
- **Expected Result:** Unprivileged bulk PII exports are blocked or strictly capped, and authorized
  high-volume exports generate attributable audit logs and anomaly alerts.
- **Evidence:** BI/CRM permission matrices, export quota settings, and SIEM anomaly alert rule
  definitions for bulk downloads.
- **Remediation:** Revoke bulk export rights from general user roles, impose per-request row limits,
  require approval for bulk extracts, and alert on anomalous export volume in the SIEM.
- **References:** NIST SP 800-53 Rev. 5, AC-3, AC-6, AU-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0-V14.2.4, V14.2.6 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-DLP-001 | Egress Network and Web Proxy DLP Policy Enforcement | Required | NOT-TESTED | | | | |
| DPB-DLP-002 | SaaS, Email, and Collaboration Egress Content Inspection | Required | NOT-TESTED | | | | |
| DPB-DLP-003 | Endpoint DLP Controls for Removable Media, Clipboard, and Local Print | Required | NOT-TESTED | | | | |
| DPB-DLP-004 | DLP Policy Coverage Across Shadow AI and Unsanctioned Upload Channels | Recommended | NOT-TESTED | | | | |
| DPB-DLP-005 | DLP Incident Alerting, Triage, and False-Positive Calibration | Required | NOT-TESTED | | | | |
| DPB-DLP-006 | Prevention of Unsanctioned Bulk Export from Application and Analytics Stores | Required | NOT-TESTED | | | | |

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

- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-122, _Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)_ (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Cheat Sheet Series, _User Privacy Protection Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0
- OWASP Application Security Verification Standard, v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls, v8.1 — <https://www.cisecurity.org/controls> —
  PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
