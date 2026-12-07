# Incident Classification Checklist

## Metadata

- **Checklist ID:** IR-CLASSIFICATION
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SOC/CSIRT ticketing platforms, incident management systems, GRC workflows, and enterprise asset CMDBs
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident classification provides a consistent taxonomy, severity model, and regulatory trigger framework for evaluating declared
events and allocating proportional response resources. Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a CSF 2.0 Community
Profile, classification supports `RS.MA-03` (categorizing and prioritizing incidents) and `RS.AN` (incident analysis) so decisions
reflect business impact, data sensitivity, and operational risk rather than analyst guesswork.

Without standardized classification criteria, severe compromises involving regulated data or crown-jewel assets may be downgraded to
routine operational tickets, while minor anomalies trigger disruptive executive escalations. This checklist verifies that event
taxonomies, severity matrices, legal/regulatory trigger flags, asset criticality lookups, and automated classification workflows are
implemented and consistently applied.

## 2. Scope

**In scope**

- Standardized Incident Taxonomy and Event Categorization Schema (`IR-CLASSIFICATION-001`)
- Multi-Dimensional Severity Matrix and Impact Criteria (`IR-CLASSIFICATION-002`)
- Regulatory, Privacy, and Contractual Breach Trigger Identification (`IR-CLASSIFICATION-003`)
- Asset Criticality Mapping for Incident Prioritization (`IR-CLASSIFICATION-004`)
- Automated Ticket Tagging and Severity Escalation Rules (`IR-CLASSIFICATION-005`)
- Cross-Domain Incident Linking for Multi-Vector Campaigns (`IR-CLASSIFICATION-006`)

**Out of scope**

- Initial alert validation, false-positive disposition, and containment-versus-observation choices covered in
  [Incident Triage](incident-triage.md).
- Executing external regulatory filings or public announcements covered in [Incident Communication](incident-communication.md).

## 3. Applicability

Controls in this checklist apply across incident management systems and security operations teams:

- `IR-CLASSIFICATION-001`, `IR-CLASSIFICATION-002`, and `IR-CLASSIFICATION-003` apply universally to all organizations managing
  cybersecurity incidents.
- `IR-CLASSIFICATION-004` and `IR-CLASSIFICATION-005` apply where ticketing/SOAR platforms integrate with asset inventories or
  automated escalation workflows.
- `IR-CLASSIFICATION-006` applies to organizations operating across multiple infrastructure domains (cloud, endpoint, identity,
  application) that correlate related incidents into campaigns.

## 4. Prerequisites

- **Access required:** Read-only access to the Incident Response Plan classification appendix, ITSM/SOAR ticket schemas, severity
  escalation workflows, CMDB asset criticality tags, and privacy/legal escalation criteria.
- **Permissions:** Incident management platform viewer/auditor permissions and GRC documentation read access.
- **Preparation:** Gather a sample of closed incidents from the past 6 months across multiple severity levels to verify real-world
  classification consistency.
- **Authorisation:** Verification must be performed by, or with written authorization of, the SOC Manager or Incident Response
  Program Owner.

### Verification safety

- Reviewing ticket schemas, escalation rules, CMDB tags, and historical incident records is passive and safe during normal operations.
- Do not modify severity levels on active open incidents or trigger live legal/executive notification workflows during testing; verify
  automation logic in a sandbox or by inspecting rule definitions and historical execution logs.

## 5. Security Checklist

### IR-CLASSIFICATION-001 Standardized Incident Taxonomy and Event Categorization Schema

- **Requirement:** Organizations MUST maintain a standardized incident classification taxonomy that distinguishes adverse events from
  confirmed security incidents and categorizes incidents by attack vector or root mechanism (such as credential abuse, malware/
  ransomware, unauthorized data access, denial of service, and supply chain compromise) across the ticketing system.
- **Security Objective:** Enable consistent incident labeling, accurate operational metrics, and targeted routing to specialized
  playbooks and responders.
- **Risk:** Free-text or inconsistent incident categories obscure recurring attack patterns, misroute incidents to unequipped teams,
  and invalidate management trend reporting.
- **Applicability:** All security operations teams and incident ticketing systems.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the incident management taxonomy definition and confirm clear differentiation between informational events, false
     positives, and confirmed security incidents.
  2. Verify the ticketing platform enforces structured category fields rather than unvalidated free-text labels.
  3. Sample ten closed security tickets from the past 90 days and confirm category labels match the documented incident narrative.
- **Expected Result:** A documented incident taxonomy is enforced via structured ticketing fields, and sampled tickets accurately reflect
  assigned categories.
- **Evidence:** Taxonomy specification document, ITSM/SOAR field schema configuration, and 10-ticket audit sample.
- **Remediation:** Define a controlled incident category taxonomy aligned with NIST CSF 2.0 (`RS.MA-03`), configure mandatory dropdown
  fields in the ticketing tool, and train analysts on boundary criteria.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MA-03`, `RS.AN-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CLASSIFICATION-002 Multi-Dimensional Severity Matrix and Impact Criteria

- **Requirement:** Incident classification MUST evaluate severity using an objective, multi-dimensional matrix combining technical
  scope, functional/availability impact, information sensitivity (confidentiality/integrity), and recoverability effort. Each
  severity tier MUST define explicit response SLAs and escalation triggers.
- **Security Objective:** Ensure incident severity reflects actual enterprise risk so high-impact incidents receive immediate
  executive and cross-functional mobilization.
- **Risk:** Single-factor or subjective severity scoring under-classifies slow data exfiltration or crown-jewel compromise while
  over-escalating noisy commodity alerts.
- **Applicability:** All incident response teams and ITSM/SOAR workflows.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the documented severity matrix (for example, Sev-1/Critical through Sev-4/Low) for explicit criteria across functional,
     information, and recoverability impact dimensions.
  2. Verify each severity tier specifies target acknowledgment, triage, and escalation SLAs.
  3. Re-score five sampled past incidents against the documented matrix to confirm analyst assignments matched policy criteria.
- **Expected Result:** A multi-dimensional severity matrix defines unambiguous scoring thresholds and SLAs, and historical incident
  ratings align consistently with the rubric.
- **Evidence:** Severity classification matrix document, SLA lookup table, and re-scoring audit worksheet for five sampled tickets.
- **Remediation:** Replace single-metric or subjective severity definitions with a multi-axis impact rubric aligned with NIST SP 800-61
  Rev. 3 and enforce scoring justification fields in incident tickets.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MA-03`, `RS.AN-08`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 — <https://www.nist.gov/cyberframework>

### IR-CLASSIFICATION-003 Regulatory, Privacy, and Contractual Breach Trigger Identification

- **Requirement:** Classification workflows MUST include explicit screening criteria to identify incidents involving personal data,
  regulated workloads, payment data, or contractual customer-notification obligations, and MUST automatically flag such incidents for
  immediate Legal and Privacy Officer review without delaying technical containment.
- **Security Objective:** Surface time-sensitive statutory and contractual breach-assessment obligations early in the incident
  lifecycle.
- **Risk:** Failing to flag regulated data involvement during classification causes organizations to miss statutory notification
  windows, incurring severe regulatory penalties and contractual liabilities.
- **Applicability:** All organizations handling personal, regulated, healthcare, financial, or B2B customer-hosted data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect incident classification forms and runbooks for explicit questions or flags covering personal data, regulated data sets,
     and customer-impacting SLAs.
  2. Confirm checking a regulatory or privacy trigger automatically notifies Legal and Privacy liaisons without blocking technical
     containment steps.
  3. Verify classification guidance references relevant statutory/contractual notification clock starts without requiring analysts to
     interpret legal statutes independently.
- **Expected Result:** Classification workflows capture data-sensitivity and regulatory flags, triggering immediate parallel review by
  Legal and Privacy teams.
- **Evidence:** Incident intake/classification form schema, parallel legal escalation workflow rules, and privacy trigger reference guide.
- **Remediation:** Add mandatory data-classification and customer-impact screening fields to incident tickets and configure automated
  parallel notification to Legal/Privacy when triggered.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.OC-03`, `RS.MA-03`, `RS.CO-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CLASSIFICATION-004 Asset Criticality Mapping for Incident Prioritization

- **Requirement:** Incident classification MUST incorporate authoritative asset criticality, business service tier, and data
  classification metadata from the CMDB or cloud inventory so incidents affecting Tier-0 identity or crown-jewel systems receive
  automatic priority elevation.
- **Security Objective:** Prioritize finite response capacity toward assets whose compromise poses the greatest business or systemic
  risk.
- **Risk:** Without asset context, an alert on a domain controller, CI/CD signing server, or customer database is triaged in the same
  queue position as a low-risk test workstation.
- **Applicability:** All environments maintaining an asset inventory, cloud tagging standard, or CMDB.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify the CMDB or cloud tagging inventory defines criticality tiers (such as Tier-0/Crown Jewel through Tier-3/Non-Production).
  2. Inspect SOAR/SIEM integration configs to confirm asset criticality tags populate automatically on incident creation.
  3. Sample recent incidents involving Tier-0 or production database assets and confirm priority elevation occurred per policy.
- **Expected Result:** Asset criticality tiers are automatically pulled into incident records and drive documented priority elevation.
- **Evidence:** CMDB criticality tier schema, SOAR enrichment lookup configuration, and sampled incident priority audit logs.
- **Remediation:** Standardize asset criticality tags across the CMDB and cloud accounts, connect lookup tables to the incident
  platform, and add elevation rules for Tier-0/Tier-1 systems.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.AM-05`, `RS.MA-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; CIS Controls v8.1, Control 1, Control 17 — <https://www.cisecurity.org/controls>

### IR-CLASSIFICATION-005 Automated Ticket Tagging and Severity Escalation Rules

- **Requirement:** Incident management platforms MUST support automated classification tagging based on alert metadata and MUST
  automatically escalate incident severity and paging notifications when new scope indicators (such as lateral movement to Tier-0
  systems, active ransomware encryption, or confirmed data staging) are added during investigation.
- **Security Objective:** Ensure incident severity dynamically reflects evolving threat scope rather than remaining frozen at initial
  under-estimated values.
- **Risk:** An incident initially classified as low severity can escalate into a domain-wide breach while responders still operate
  under relaxed low-severity SLAs.
- **Applicability:** Automated SIEM/SOAR and ITSM incident management deployments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SOAR or ITSM automation rules for automatic category tagging and dynamic severity re-evaluation triggers.
  2. Verify rules trigger immediate escalation and on-call paging when high-risk indicators (for example, Tier-0 host added, privilege
     escalation, or bulk exfiltration flag) are attached to an open incident.
  3. Review automation execution logs from a staging test or past escalated incident to confirm paging fired within SLA.
- **Expected Result:** Automated tagging populates initial categories, and dynamic severity escalation rules fire reliably when
  high-impact observables are linked.
- **Evidence:** SOAR/ITSM escalation rule exports and sandbox execution or historical escalation audit logs.
- **Remediation:** Implement dynamic severity escalation triggers in the SOAR/ITSM workflow tied to Tier-0 asset tags and confirmed
  high-impact observables, and test escalation routing in staging.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MA-02`, `RS.MA-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CLASSIFICATION-006 Cross-Domain Incident Linking for Multi-Vector Campaigns

- **Requirement:** Incident classification procedures MUST define criteria and platform support for linking separate alerts and domain
  incidents (such as phishing email, identity token theft, cloud API abuse, and endpoint malware) under a single parent campaign case
  when shared indicators or attacker infrastructure are observed.
- **Security Objective:** Provide unified situational awareness and coordinated containment across multi-stage attacks spanning
  separate operational teams.
- **Risk:** Treating interconnected attack stages as isolated tickets allows an adversary evicted from an endpoint to persist via a
  stolen cloud token or secondary backdoor handled in an unlinked queue.
- **Applicability:** Multi-domain organizations with separate endpoint, identity, cloud, or application operations teams.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify the incident management system supports parent-child case linking and shared indicator correlation across teams.
  2. Inspect SOPs for criteria requiring analysts to search for related identity, email, cloud, and endpoint incidents before closing
     or downgrading an investigation.
  3. Review a multi-domain incident record from the past 12 months to verify linked child tickets were coordinated under one Incident
     Commander.
- **Expected Result:** Parent-child campaign linking is supported, SOPs mandate cross-domain indicator checks, and multi-vector events
  are unified under single command.
- **Evidence:** ITSM parent-child schema configuration, cross-domain correlation SOP, and a redacted multi-vector campaign case record.
- **Remediation:** Enable parent-child incident linking across security queues, establish cross-domain pivot checklists during
  classification, and assign unified Incident Command on linked campaigns.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-03`, `RS.MA-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-CLASSIFICATION-001 | Standardized Incident Taxonomy and Event Categorization Schema | Required | `NOT-TESTED` | | | | |
| IR-CLASSIFICATION-002 | Multi-Dimensional Severity Matrix and Impact Criteria | Required | `NOT-TESTED` | | | | |
| IR-CLASSIFICATION-003 | Regulatory, Privacy, and Contractual Breach Trigger Identification | Required | `NOT-TESTED` | | | | |
| IR-CLASSIFICATION-004 | Asset Criticality Mapping for Incident Prioritization | Recommended | `NOT-TESTED` | | | | |
| IR-CLASSIFICATION-005 | Automated Ticket Tagging and Severity Escalation Rules | Recommended | `NOT-TESTED` | | | | |
| IR-CLASSIFICATION-006 | Cross-Domain Incident Linking for Multi-Vector Campaigns | Advanced | `NOT-TESTED` | | | | |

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

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
