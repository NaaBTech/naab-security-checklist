# Post-Incident Review Checklist

## Metadata

- **Checklist ID:** IR-PIR
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Security operations, engineering teams, IT/cloud infrastructure, risk management, and executive governance
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Post-incident review (PIR) systematically examines resolved incidents and near-misses to reconstruct accurate timelines, identify
systemic technical and process contributing factors, measure response performance, and produce formal reports for organizational
learning. Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a CSF 2.0 Community Profile, post-incident review operationalizes
`ID.IM-02` and `ID.IM-03` (identifying improvements from security tests, exercises, and incident execution) alongside `GV.OV`
oversight outcomes.

Without structured, blameless reviews, organizations repeat the same architectural, detection, and coordination failures while staff
fear reporting early security mistakes. This checklist verifies mandatory PIR triggers, blameless facilitation, timeline and
detection-gap analysis, SLA performance metrics, formal report sign-off, and independent quality review for major incidents.

## 2. Scope

**In scope**

- Mandatory Post-Incident Review Thresholds and Scheduling SLA (`IR-PIR-001`)
- Blameless Root-Cause Facilitation and Contributing-Factor Analysis (`IR-PIR-002`)
- Reconstructed Incident Timeline and Detection-Gap Assessment (`IR-PIR-003`)
- Response Effectiveness Metrics and SLA Performance Evaluation (`IR-PIR-004`)
- Formal Post-Incident Report Publication and Leadership Sign-Off (`IR-PIR-005`)
- Independent Quality Assurance Review of Major Incident Handling (`IR-PIR-006`)

**Out of scope**

- Long-term corrective action execution, playbook updates, and trend analysis covered in [Lessons Learned](lessons-learned.md).
- Forensic artifact acquisition and timeline construction tooling covered in [Digital Forensics](digital-forensics.md).

## 3. Applicability

Controls in this checklist apply across security operations, engineering, and IT service management teams:

- `IR-PIR-001`, `IR-PIR-002`, `IR-PIR-003`, and `IR-PIR-005` apply to all qualifying security incidents and high-severity
  near-misses.
- `IR-PIR-004` applies to all organizations tracking response metrics across incident ticketing and SIEM/SOAR tooling.
- `IR-PIR-006` applies to major incidents (Sev-1/Critical) or regulated breaches requiring independent governance assurance.

## 4. Prerequisites

- **Access required:** Read-only access to post-incident review policy, PIR report repository, closed incident tickets from the past
  12 months, SIEM/SOAR metric dashboards, and independent QA review logs.
- **Permissions:** Security Governance/IR auditor read permissions across PIR archives and ITSM metrics.
- **Preparation:** Obtain the list of all Sev-1/Sev-2 incidents and notable near-misses closed over the preceding 12 months.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Program Owner and
  Risk/Governance Lead; treat sensitive legal-privileged PIR documents according to counsel handling rules.

### Verification safety

- Auditing PIR policies, closed report archives, metric dashboards, and attendance rosters is passive and safe during normal hours.
- Do not distribute restricted or legally privileged post-incident reports outside authorized audit scopes.

## 5. Security Checklist

### IR-PIR-001 Mandatory Post-Incident Review Thresholds and Scheduling SLA

- **Requirement:** Organizations MUST define objective severity and impact criteria (such as all Sev-1/Sev-2 incidents, confirmed
  data exposure, prolonged outages, or significant near-misses) that mandate a formal post-incident review within a bounded SLA
  (for example, initial session convened within 5 to 10 business days of operational closure).
- **Security Objective:** Ensure every consequential security event undergoes timely structured review while investigative context
  and responder recollections remain fresh.
- **Risk:** Treating PIRs as optional or scheduling them months later results in forgotten details, skipped retrospectives during
  busy periods, and unaddressed systemic weaknesses.
- **Applicability:** All security incidents and qualifying near-misses across the organization.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Incident Response Plan or PIR policy for explicit mandatory review triggers and maximum scheduling/completion SLAs.
  2. Cross-reference all closed Sev-1 and Sev-2 incidents over the past 12 months against the PIR report archive.
  3. Verify every qualifying incident has a completed PIR record initiated within the defined scheduling SLA.
- **Expected Result:** Objective PIR triggers and completion SLAs are documented, and 100% of qualifying historical incidents have a
  corresponding PIR completed on time.
- **Evidence:** PIR policy trigger matrix, 12-month Sev-1/Sev-2 incident export, and matching PIR completion timestamps.
- **Remediation:** Codify mandatory PIR triggers and completion SLAs into incident closure gates so qualifying tickets cannot close
  without a scheduled PIR link.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `RS.AN-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PIR-002 Blameless Root-Cause Facilitation and Contributing-Factor Analysis

- **Requirement:** Post-incident reviews MUST follow a blameless facilitation charter examining systemic technical, architectural,
  tooling, and process contributing factors (such as missing guardrails, unclear runbooks, or alert fatigue) rather than attributing
  fault to individual employees, and MUST include cross-functional participants from engineering, operations, and security.
- **Security Objective:** Foster psychological safety and honest disclosure so teams uncover true systemic failure modes rather than
  concealing human errors.
- **Risk:** Blame-oriented reviews cause staff to withhold mistakes, delay incident reporting, and stop at superficial "user error"
  conclusions while underlying control flaws persist.
- **Applicability:** All facilitated post-incident review sessions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the PIR facilitation guide for explicit blameless review principles and structured root-cause techniques (such as Five
     Whys across technical, detection, and process dimensions).
  2. Inspect attendance logs from recent PIR sessions to confirm participation by affected engineering/IT owners alongside SOC/CSIRT
     responders.
  3. Audit five completed PIR reports to verify findings address systemic control and process gaps rather than blaming individuals.
- **Expected Result:** Facilitation guides enforce blameless systemic analysis, cross-functional teams participate, and completed
  reports focus on architectural and process root causes.
- **Evidence:** Blameless PIR facilitation guide, session attendance rosters, and five audited redacted PIR reports.
- **Remediation:** Adopt a formal blameless PIR charter, train facilitators on systemic root-cause questioning, and require affected
  system owners to join PIR sessions.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `GV.OC-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PIR-003 Reconstructed Incident Timeline and Detection-Gap Assessment

- **Requirement:** Every post-incident review MUST establish an end-to-end UTC chronological timeline spanning initial compromise
  (where determinable), first anomalous indicator, detection alert, triage, containment, eradication, and recovery, explicitly
  documenting why earlier control or detection layers missed or delayed spotting the activity.
- **Security Objective:** Pinpoint exact detection blind spots, alert delays, and containment bottlenecks across the attack
  progression.
- **Risk:** Without analyzing dwell time and missed detection opportunities, organizations cannot improve early-stage detection
  coverage before the next attack.
- **Applicability:** All qualifying security incidents undergoing PIR.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the standard PIR report template for a mandatory UTC timeline table covering compromise, detection, containment,
     eradication, and recovery milestones.
  2. Verify the template includes a dedicated Detection & Visibility Gap Analysis section evaluating log availability, alert logic,
     and preventive control bypasses.
  3. Review recent PIR reports to confirm timelines use consistent UTC timestamps and explicitly document missed detection
     opportunities.
- **Expected Result:** PIR reports consistently contain UTC-aligned milestone timelines and explicit analysis of detection and
  preventive control gaps.
- **Evidence:** PIR report template and sampled completed PIR timeline and detection-gap sections.
- **Remediation:** Update the PIR template with a structured UTC milestone table and mandatory detection-gap evaluation prompts for
  every stage of the incident.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `RS.AN-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PIR-004 Response Effectiveness Metrics and SLA Performance Evaluation

- **Requirement:** Post-incident reviews and operational dashboards MUST capture standardized timing and effectiveness metrics —
  including Dwell Time, Mean Time to Detect (MTTD), Mean Time to Acknowledge (MTTA), Mean Time to Contain (MTTC), Mean Time to
  Recover (MTTR), and total response effort — evaluated against internal SLA benchmarks.
- **Security Objective:** Quantify response speed and operational bottlenecks objectively over time to guide staffing and tooling
  investments.
- **Risk:** Without consistent timing metrics, leadership cannot verify whether detection and containment capabilities are improving
  or degrading as infrastructure scales.
- **Applicability:** SOC/CSIRT operations and incident management reporting platforms.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect incident platform metric definitions and dashboards to confirm standardized formulas for MTTD, MTTA, MTTC, and MTTR.
  2. Verify PIR reports record exact incident milestone durations and compare performance against target SLAs.
  3. Review quarterly management reporting to confirm metric trends exclude missing-timestamp distortions or explicitly document data
     limitations.
- **Expected Result:** Standardized response metrics are automatically computed from incident milestones, recorded in PIRs, and
  reviewed against SLAs quarterly.
- **Evidence:** Metric calculation specification, SIEM/ITSM dashboard screenshots, and quarterly IR performance review pack.
- **Remediation:** Define unambiguous milestone timestamp fields in the incident platform, automate MTTD/MTTC/MTTR calculations, and
  include SLA variance analysis in PIR reviews.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.OV-02`, `ID.IM-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PIR-005 Formal Post-Incident Report Publication and Leadership Sign-Off

- **Requirement:** Completed post-incident reviews MUST produce a formal report containing executive impact summary, root causes,
  evidence-backed timeline, what worked well, what failed, and prioritized remediation recommendations, reviewed and signed off by
  the Incident Commander, affected Service Owner, and Information Security Leadership (with Legal review where privilege applies).
- **Security Objective:** Establish authoritative organizational memory and executive endorsement for cross-team security
  improvements.
- **Risk:** Informal verbal retrospectives without written reports and leadership sign-off allow agreed findings to be disputed or
  forgotten within weeks.
- **Applicability:** All Sev-1, Sev-2, and compliance-relevant cybersecurity incidents.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the PIR publication procedure for mandatory report sections, Legal privilege handling criteria, and sign-off roles.
  2. Inspect completed PIR reports in the repository to verify executive summaries, balanced assessments of strengths and gaps, and
     documented sign-offs from IC, Service Owner, and CISO/Security Lead.
  3. Confirm sanitized versions of PIR takeaways are accessible to engineering teams where legal privilege does not restrict sharing.
- **Expected Result:** Formal PIR reports contain required analytical sections, carry leadership sign-offs, and are stored in a
  controlled repository with appropriate sanitization for engineering learning.
- **Evidence:** Completed PIR report archive, approval/sign-off metadata, and Legal privilege handling guidelines.
- **Remediation:** Standardize PIR report sign-off workflows in the governance repository and publish sanitized technical summaries for
  broader engineering teams.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `GV.OV-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PIR-006 Independent Quality Assurance Review of Major Incident Handling

- **Requirement:** Major incidents (Sev-1/Critical or regulated breaches) SHOULD undergo an independent quality assurance review by
  personnel not directly involved in executing the response (such as Risk/Audit, an external DFIR advisor, or a peer CSIRT lead) to
  evaluate adherence to playbooks, evidence integrity, and communication governance.
- **Security Objective:** Surface blind spots and normalization of deviance that primary responders may overlook when reviewing
  their own actions.
- **Risk:** Self-only reviews risk rationalizing skipped evidence steps, unapproved shortcuts, or unchallenged escalation delays
  during major crises.
- **Applicability:** Critical enterprise incidents, regulatory breaches, and multi-day crisis responses.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect incident governance policies for independent QA review criteria covering Sev-1 or regulated breach responses.
  2. Review QA assessment checklists evaluating playbook adherence, chain-of-custody completeness, containment decision documentation,
     and communication compliance.
  3. Inspect at least one major incident QA review record from the past 12 months (or exercise evaluation if no Sev-1 occurred).
- **Expected Result:** Independent QA review criteria and evaluation checklists exist for major incidents and are evidenced in recent
  Sev-1 or major-exercise reviews.
- **Evidence:** Independent QA review policy, QA assessment rubric, and redacted Sev-1 or exercise QA evaluation record.
- **Remediation:** Charter an independent peer or Internal Audit QA check for all Sev-1 incidents and major tabletop exercises using
  a standardized compliance rubric.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.OV-03`, `ID.IM-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, CA-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-PIR-001 | Mandatory Post-Incident Review Thresholds and Scheduling SLA | Required | `NOT-TESTED` | | | | |
| IR-PIR-002 | Blameless Root-Cause Facilitation and Contributing-Factor Analysis | Required | `NOT-TESTED` | | | | |
| IR-PIR-003 | Reconstructed Incident Timeline and Detection-Gap Assessment | Required | `NOT-TESTED` | | | | |
| IR-PIR-004 | Response Effectiveness Metrics and SLA Performance Evaluation | Recommended | `NOT-TESTED` | | | | |
| IR-PIR-005 | Formal Post-Incident Report Publication and Leadership Sign-Off | Required | `NOT-TESTED` | | | | |
| IR-PIR-006 | Independent Quality Assurance Review of Major Incident Handling | Advanced | `NOT-TESTED` | | | | |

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

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
