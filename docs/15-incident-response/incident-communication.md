# Incident Communication Checklist

## Metadata

- **Checklist ID:** IR-COMMUNICATION
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** CSIRT/SOC communications, out-of-band channels, executive briefings, legal/PR workflows, and status portals
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident communication ensures that responders, executives, legal counsel, regulators, affected customers, and external partners
exchange accurate, timely, and confidential information throughout incident response and recovery. Aligned with NIST SP 800-61
Rev. 3 (April 2025) as a CSF 2.0 Community Profile, communication operationalizes `RS.CO` (incident response reporting and
communication) and `RC.CO` (incident recovery communication).

Communication failure is a recurring cause of delayed containment and regulatory non-compliance, particularly when primary corporate
email or chat platforms are compromised or unavailable. This checklist verifies that out-of-band channels, tested escalation contact
directories, stakeholder briefing cadences, regulatory/legal notification workflows, external public messaging controls, and
TLP-tagged threat sharing are established and periodically tested.

## 2. Scope

**In scope**

- Out-of-Band Communication Channels for Compromised Infrastructure (`IR-COMMUNICATION-001`)
- Verified Escalation Matrix and Tested On-Call Contact Directory (`IR-COMMUNICATION-002`)
- Executive, Legal, and Internal Stakeholder Briefing Cadence (`IR-COMMUNICATION-003`)
- Regulatory, Law Enforcement, and Affected-Party Notification Workflow (`IR-COMMUNICATION-004`)
- External Public Messaging Governance and Status Page Controls (`IR-COMMUNICATION-005`)
- TLP-Tagged Threat Indicator Sharing with External Partners (`IR-COMMUNICATION-006`)

**Out of scope**

- External vulnerability researcher intake via `security.txt` covered in [Incident Detection](incident-detection.md).
- Post-incident review report publication covered in [Post-Incident Review](post-incident-review.md).

## 3. Applicability

Controls in this checklist apply across incident command leadership, SOC/CSIRT personnel, Legal, Privacy, and Corporate
Communications:

- `IR-COMMUNICATION-001`, `IR-COMMUNICATION-002`, `IR-COMMUNICATION-003`, and `IR-COMMUNICATION-004` apply universally to every
  organization managing security incidents.
- `IR-COMMUNICATION-005` applies to organizations operating customer-facing SaaS/services or public status pages.
- `IR-COMMUNICATION-006` applies to organizations sharing indicators of compromise with ISACs, CERTs, suppliers, or peer CSIRTs.

## 4. Prerequisites

- **Access required:** Read-only access to the Incident Communication Plan, out-of-band messaging configuration, emergency contact
  directories, escalation test logs, pre-approved notification templates, and status-page publication workflows.
- **Permissions:** Security Governance/IR auditor read permissions across communication playbooks and escalation logs.
- **Preparation:** Gather records of recent contact-directory tests, out-of-band channel drills, and major incident communication
  timelines from the preceding 12 months.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Lead and Corporate
  Communications or Legal Lead.

### Verification safety

- Auditing communication plans, template libraries, access-control configurations, and historical test logs is passive and safe.
- Do not broadcast test alerts to executive distribution lists, public status pages, or external regulators during verification; use
  designated internal test groups or inspect prior drill transcripts.

## 5. Security Checklist

### IR-COMMUNICATION-001 Out-of-Band Communication Channels for Compromised Infrastructure

- **Requirement:** Organizations MUST maintain a pre-provisioned, encrypted out-of-band communication channel (independent of
  corporate email, primary SSO/IdP, and corporate chat servers) for incident command coordination, tested at least semiannually to
  verify responder onboarding and message delivery.
- **Security Objective:** Preserve confidential responder coordination even when an adversary has compromised corporate email, Slack/
  Teams, or the primary identity provider.
- **Risk:** Discussing containment plans inside a compromised corporate email or chat platform tips off the adversary, enabling
  counter-moves such as accelerated exfiltration or wiper deployment.
- **Applicability:** All incident response teams, executives, and legal/communications stakeholders.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the out-of-band communication platform architecture to verify authentication does not depend on corporate IdP/SSO or
     corporate mail servers for MFA/recovery.
  2. Review the roster of enrolled incident commanders, technical leads, legal counsel, and executives to confirm active account
     provisioning.
  3. Inspect drill records from the preceding 6 months verifying a live out-of-band communication test succeeded end-to-end.
- **Expected Result:** An independent encrypted out-of-band channel is provisioned for key responders and executives, and passed an
  operational test within the past 6 months.
- **Evidence:** Out-of-band platform architecture summary, enrolled responder roster, and semiannual communication drill log.
- **Remediation:** Provision an independent encrypted messaging and voice bridge outside the corporate identity boundary, enroll
  primary and backup stakeholders, and schedule semiannual activation tests.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.CO-02`, `RS.MA-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-COMMUNICATION-002 Verified Escalation Matrix and Tested On-Call Contact Directory

- **Requirement:** Incident response teams MUST maintain a current internal and external contact directory (containing phone, SMS,
  and out-of-band identifiers for leadership, IT/cloud owners, Legal, Privacy, PR, DFIR retainers, and critical vendors) stored both
  online and in an accessible offline/out-of-band copy, with escalation paths tested at least quarterly.
- **Security Objective:** Eliminate delays caused by stale phone numbers, unreachable personnel, or inaccessible SharePoint/wiki
  directories during outages.
- **Risk:** Communication breakdowns and outdated escalation directories directly stall containment approval when systems or primary
  intranets are offline.
- **Applicability:** All security operations teams and incident command personnel.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect the emergency contact directory to verify inclusion of primary and backup contacts across IR, IT/cloud, Legal, Privacy,
     PR, cyber insurance, and external DFIR retainers.
  2. Verify an encrypted offline or out-of-band copy of the contact directory is cached on responder jump hosts or mobile vaults in
     case corporate wikis are unreachable.
  3. Review quarterly escalation-tree test logs confirming reachability of designated roles within defined SLA windows.
- **Expected Result:** Up-to-date primary/backup escalation matrices exist online and offline, and quarterly reachability tests verify
  timely contact delivery.
- **Evidence:** Emergency contact directory inventory, offline cache verification record, and quarterly escalation test report.
- **Remediation:** Audit and refresh contact lists quarterly, distribute encrypted offline directory copies to Incident Commanders,
  and run scheduled quarterly paging/call-tree tests.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.CO-02`, `GV.RR-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-6, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 17 — <https://www.cisecurity.org/controls>

### IR-COMMUNICATION-003 Executive, Legal, and Internal Stakeholder Briefing Cadence

- **Requirement:** High-severity incidents MUST establish a formal briefing cadence and need-to-know distribution lists for
  executive leadership, Legal Counsel, Privacy, HR, and operational teams, using standardized situation reports (SITREPs) that
  separate confirmed facts from ongoing hypotheses and restrict sensitive technical IOCs from broad distribution.
- **Security Objective:** Keep leadership aligned on business impact and resource needs while preventing premature speculation or
  leakage of active investigation details.
- **Risk:** Ad-hoc or unverified status messages create executive panic, trigger inaccurate internal rumors, or inadvertently leak
  sensitive compromise details across unprivileged channels.
- **Applicability:** All Sev-1 and Sev-2 cybersecurity incidents.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Incident Communication Plan for defined briefing intervals by severity tier and explicit need-to-know audience lists.
  2. Review the standardized SITREP template to confirm separate sections for confirmed facts, containment status, business impact,
     and next update time.
  3. Audit past major incident records to verify timely, structured executive and legal briefings were delivered per cadence.
- **Expected Result:** Defined severity-based briefing cadences, standardized SITREP templates, and need-to-know distribution rules
  are documented and evidenced in past incidents.
- **Evidence:** Incident Communication Plan briefing table, SITREP template, and redacted major-incident briefing logs.
- **Remediation:** Define severity-based executive/legal briefing intervals, adopt a structured fact-vs-hypothesis SITREP format, and
  restrict distribution lists to authorized need-to-know stakeholders.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.CO-02`, `RC.CO-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-COMMUNICATION-004 Regulatory, Law Enforcement, and Affected-Party Notification Workflow

- **Requirement:** Organizations MUST maintain a Legal-led notification workflow identifying potential statutory, regulatory,
  contractual, and law enforcement reporting obligations (including jurisdiction-specific notification timelines and cyber-insurer
  notice triggers), while ensuring external notifications are reviewed and authorized by Legal Counsel and executive leadership.
- **Security Objective:** Satisfy external notification obligations accurately and within mandated statutory or contractual
  timeframes without unauthorized premature disclosures.
- **Risk:** Late, incomplete, or unauthorized external notifications expose the organization to regulatory enforcement, breach-of-
  contract claims, and litigation risk.
- **Applicability:** All organizations subject to data-protection laws, sector regulations, cyber insurance policies, or B2B
  notification SLAs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect external notification playbooks for a jurisdiction/contract matrix mapping data types and customer tiers to Legal review
     triggers and notification workflows.
  2. Verify explicit approval gates prohibiting technical responders from independently notifying regulators, customers, or external
     parties without Legal and Executive sign-off.
  3. Confirm pre-drafted, Legal-vetted notification templates exist for affected customers, regulators, and law enforcement contacts.
- **Expected Result:** Legal-led external notification playbooks, approval gates, and pre-vetted templates address regulatory,
  contractual, and insurer reporting obligations.
- **Evidence:** External notification playbook, approval gate policy, and Legal-reviewed notification template catalog.
- **Remediation:** Partner with Legal and Privacy teams to build a regulatory/contractual notification matrix, stage pre-approved
  templates, and enforce sign-off gates before external dispatch.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.OC-03`, `RS.CO-02`, `RS.CO-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-COMMUNICATION-005 External Public Messaging Governance and Status Page Controls

- **Requirement:** Public-facing incident communications — including service status pages, press statements, and social media
  updates — MUST be authored under a single authorized spokesperson model with Legal/PR approval, protected by MFA-enforced access on
  status-page publishing accounts, and hosted independently of compromised primary infrastructure.
- **Security Objective:** Deliver accurate, consistent public service updates during availability or security events while preventing
  unauthorized status-page tampering or conflicting statements.
- **Risk:** Uncoordinated employee posts or a compromised status-page account spreads misinformation, erodes customer trust, and
  exposes sensitive technical root causes publicly.
- **Applicability:** Customer-facing SaaS providers, public enterprises, and organizations maintaining external status portals.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect public crisis-communication SOPs for single-spokesperson designation, pre-approved holding statements, and Legal/PR
     sign-off workflows.
  2. Verify external status pages are hosted on independent third-party infrastructure with hardware or strong MFA and role-restricted
     publishing permissions.
  3. Confirm employee social-media/communications policies instruct staff to route external incident inquiries exclusively to Corporate
     Communications.
- **Expected Result:** Public crisis messaging enforces Legal/PR approval, holding templates, and MFA-protected external status-page
  hosting.
- **Evidence:** Crisis communication SOP, holding statement templates, and status-page hosting and MFA configuration records.
- **Remediation:** Host status pages independently with strong MFA, prepare pre-approved holding statements, and enforce Legal/PR
  review before public updates.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RC.CO-03`, `RC.CO-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-COMMUNICATION-006 TLP-Tagged Threat Indicator Sharing with External Partners

- **Requirement:** Organizations sharing threat intelligence, attacker indicators, or defensive mitigations with external partners,
  suppliers, ISACs, or sector CERTs MUST sanitize victim-identifying details unless authorized and MUST label all shared artifacts
  using the Traffic Light Protocol (TLP) alongside defined handling instructions.
- **Security Objective:** Strengthen collective ecosystem defense against active threats without inadvertently disclosing sensitive
  internal architecture or breach details.
- **Risk:** Sharing untagged or unsanitized logs externally can leak customer data, proprietary network layouts, or non-public
  compromise facts outside intended trust boundaries.
- **Applicability:** Organizations participating in ISACs, vendor security coordination, or sector threat-sharing communities.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect external information-sharing procedures for mandatory TLP classification rules (TLP:RED, TLP:AMBER, TLP:GREEN,
     TLP:CLEAR) and data-sanitization checklists.
  2. Verify Legal/IR Lead approval is required before sharing TLP:AMBER or TLP:GREEN indicator bundles externally.
  3. Review redacted samples of outbound threat-sharing advisories to confirm TLP markings and removal of sensitive internal hostnames
     or customer identifiers.
- **Expected Result:** External threat-sharing workflows enforce TLP classification, sanitization reviews, and explicit authorization
  before release.
- **Evidence:** Threat-sharing SOP with TLP guidance, sanitization checklist, and redacted sample outbound advisory.
- **Remediation:** Publish a TLP classification and sanitization standard for external indicator sharing, and mandate dual IR/Legal
  review prior to external release.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.CO-03`, `ID.RA-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-COMMUNICATION-001 | Out-of-Band Communication Channels for Compromised Infrastructure | Required | `NOT-TESTED` | | | | |
| IR-COMMUNICATION-002 | Verified Escalation Matrix and Tested On-Call Contact Directory | Required | `NOT-TESTED` | | | | |
| IR-COMMUNICATION-003 | Executive, Legal, and Internal Stakeholder Briefing Cadence | Required | `NOT-TESTED` | | | | |
| IR-COMMUNICATION-004 | Regulatory, Law Enforcement, and Affected-Party Notification Workflow | Required | `NOT-TESTED` | | | | |
| IR-COMMUNICATION-005 | External Public Messaging Governance and Status Page Controls | Recommended | `NOT-TESTED` | | | | |
| IR-COMMUNICATION-006 | TLP-Tagged Threat Indicator Sharing with External Partners | Advanced | `NOT-TESTED` | | | | |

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

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
