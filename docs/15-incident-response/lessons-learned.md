# Lessons Learned Checklist

## Metadata

- **Checklist ID:** IR-LESSONS
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Engineering backlogs, SIEM/EDR pipelines, architecture baselines, awareness programs, and risk governance
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Lessons learned transforms insights from post-incident reviews and exercises into concrete, verified changes across detection rules,
playbooks, system architectures, hardening standards, training curricula, and enterprise risk registers. Aligned with NIST SP 800-61
Rev. 3 (April 2025) as a CSF 2.0 Community Profile, this checklist operationalizes `ID.IM-03` and `ID.IM-04` (executing
improvements to incident plans and cybersecurity posture) and `GV.RM` / `GV.OV` risk governance feedback loops.

Producing a post-incident report without tracking remediation items to verified closure creates an illusion of progress while
identical root causes persist across production environments. This checklist verifies that corrective actions are tracked with
accountable owners, detection and playbook updates close identified gaps, architecture and training evolve from findings, closure
testing validates fixes, and macro trend analysis informs executive risk strategy.

## 2. Scope

**In scope**

- Actionable Remediation Backlog Tracking with Assigned Owners and Dates (`IR-LESSONS-001`)
- Detection Rule, Playbook, and Alert Tuning Feedback Loop (`IR-LESSONS-002`)
- Architecture, Control, and Hardening Standard Updates from Findings (`IR-LESSONS-003`)
- Targeted Staff Awareness and Scenario Training Updates (`IR-LESSONS-004`)
- Closure Verification Testing for Post-Incident Corrective Actions (`IR-LESSONS-005`)
- Recurring Incident Trend Analysis and Systemic Risk Reporting (`IR-LESSONS-006`)

**Out of scope**

- Conducting the post-incident review session and writing the initial PIR report covered in
  [Post-Incident Review](post-incident-review.md).
- Immediate tactical patching required prior to system restoration covered in [Incident Eradication](incident-eradication.md).

## 3. Applicability

Controls in this checklist bind across security governance, SOC/detection engineering, platform architecture, and engineering
delivery teams:

- `IR-LESSONS-001`, `IR-LESSONS-002`, and `IR-LESSONS-005` apply universally to all organizations executing post-incident corrective
  actions.
- `IR-LESSONS-003` and `IR-LESSONS-004` apply whenever incident reviews uncover systemic architectural weaknesses or human-factor
  gaps.
- `IR-LESSONS-006` applies to governance and risk programs aggregating incident trends across multiple quarters or business units.

## 4. Prerequisites

- **Access required:** Read-only access to engineering/security issue trackers (Jira/Azure Boards/GitHub Issues), detection
  engineering git repositories, playbook change logs, security awareness curricula, closure test records, and risk committee decks.
- **Permissions:** Security Governance auditor and engineering backlog read-only permissions.
- **Preparation:** Sample corrective action items produced from post-incident reviews and tabletop exercises over the past 12
  months.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Program Owner and
  Information Security Leadership.

### Verification safety

- Auditing issue trackers, git commit histories for detection rules, training curriculum diffs, and risk committee reports is passive
  and safe.
- Do not modify open backlog priorities, close remediation tickets, or re-run live exploit tests against production systems during
  audit checks; execute regression validation strictly in staging or purple-team test environments.

## 5. Security Checklist

### IR-LESSONS-001 Actionable Remediation Backlog Tracking with Assigned Owners and Dates

- **Requirement:** Every corrective and preventive action identified during a post-incident review or exercise MUST be converted into
  a tracked work item in the authoritative engineering or security backlog with a single accountable owner, priority tier, target
  completion date, and bidirectional link to the originating incident record, monitored by leadership until closure.
- **Security Objective:** Ensure post-incident improvements compete cleanly alongside product work and do not vanish inside static
  meeting notes.
- **Risk:** Action items left inside PDFs or wiki pages without assigned owners, due dates, or backlog visibility routinely stall
  unimplemented until a repeat incident occurs.
- **Applicability:** All engineering, IT, and security teams assigned post-incident corrective actions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Select three recent post-incident reviews or exercise reports and extract all documented action items.
  2. Query the authoritative issue tracker to verify every extracted action item exists as a tracked ticket linked to the parent
     incident ID, with an assigned owner and target due date.
  3. Inspect overdue action-item escalation workflows to confirm missed target dates trigger Security/Engineering leadership review.
- **Expected Result:** All PIR and exercise action items are tracked in authoritative backlogs with single owners, target dates,
  parent links, and overdue escalation tracking.
- **Evidence:** Sampled PIR action lists mapped to issue-tracker ticket IDs, backlog SLA report, and overdue escalation policy.
- **Remediation:** Integrate PIR closure workflows with the issue tracker to auto-generate linked remediation epics, require owner
  and due-date fields, and report overdue items monthly to leadership.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `ID.IM-04`, `GV.OV-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, PM-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-LESSONS-002 Detection Rule, Playbook, and Alert Tuning Feedback Loop

- **Requirement:** Detection engineering and SOC teams MUST update SIEM/EDR correlation rules, log ingestion coverage, false-positive
  tuning, and incident playbooks based on observed attacker techniques and detection gaps surfaced during incidents, within defined
  post-incident sprint SLAs.
- **Security Objective:** Continuously harden detection coverage and responder playbooks against the exact adversary TTPs and blind
  spots encountered in real operations.
- **Risk:** Failing to feed real incident TTPs back into SIEM rules and playbooks forces responders to fight the next intrusion with
  the same blind spots and manual effort.
- **Applicability:** SOC/CSIRT, detection engineering, and SOAR automation teams.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect detection engineering and playbook change logs over the past 6 months for commits or PRs referencing specific incident or
     PIR identifiers.
  2. Verify incident closure workflows explicitly ask whether new detections, telemetry onboarding, or playbook edits are required.
  3. Confirm new or tuned detection rules include documented test cases or replay validation to avoid flooding SOC queues with noise.
- **Expected Result:** Version-controlled SIEM rules and IR playbooks demonstrate regular updates traced directly to incident and
  exercise findings.
- **Evidence:** Git/PR history for detection rules and playbooks citing PIR tickets, plus rule validation test outputs.
- **Remediation:** Establish a mandatory post-incident handoff between IR responders and detection engineers, tracking new rule and
  playbook updates within standard sprint SLAs.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `ID.IM-04`, `DE.CM-09`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-LESSONS-003 Architecture, Control, and Hardening Standard Updates from Findings

- **Requirement:** When incidents reveal systemic control failures (such as overly permissive IAM defaults, missing egress filtering,
  or insecure error handling), organizations MUST propagate corrective changes into baseline cloud/OS hardening standards, IaC
  modules, and architectural guardrails across all sibling environments — not merely the single affected host.
- **Security Objective:** Eliminate entire classes of recurring vulnerability across the fleet rather than applying localized
  band-aids to one compromised service.
- **Risk:** Patching only the breached server leaves identical misconfigurations active across dozens of sibling accounts and
  applications awaiting exploitation.
- **Applicability:** Cloud platform engineering, security architecture, and DevSecOps teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review recent systemic incident PIRs to identify baseline control or architectural weaknesses (for example, IAM policy flaws,
     missing segmentation, or logging omissions).
  2. Inspect golden IaC modules, policy-as-code rules, or OS hardening baselines to verify preventive updates were rolled out across
     all sibling environments.
  3. Confirm updated hardening standards were communicated to platform and application teams with automated compliance checks.
- **Expected Result:** Systemic incident findings trigger fleet-wide updates to IaC baselines, policy-as-code guardrails, and
  hardening standards rather than isolated point fixes.
- **Evidence:** Baseline IaC/policy-as-code PRs linked to PIRs and fleet-wide compliance scan results post-rollout.
- **Remediation:** Create an architectural feedback loop from PIRs to platform baseline owners and convert recurring misconfigurations
  into automated policy-as-code preventive guardrails.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `PR.PS-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, CM-2, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-LESSONS-004 Targeted Staff Awareness and Scenario Training Updates

- **Requirement:** Incident trends involving human factors (such as MFA fatigue, social engineering, mishandled incident reporting, or
  unsafe secret handling) MUST inform updates to security awareness campaigns, phishing simulations, and role-specific responder or
  developer training within the next training cycle.
- **Security Objective:** Address recurring human-factor entry vectors with realistic, contextualized training without blaming
  individual employees.
- **Risk:** Generic annual compliance videos fail to counter evolving social-engineering lures or operational missteps observed in
  actual organizational incidents.
- **Applicability:** Security awareness programs, engineering enablement, and SOC/CSIRT training teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect training and phishing-simulation program change logs over the past 12 months for updates driven by observed incident
     patterns or helpdesk social-engineering attempts.
  2. Verify developer or responder technical labs incorporate sanitized lessons from real organizational incidents (such as secret
     leakage or token-handling mistakes).
  3. Review anonymized awareness metrics confirming delivery to high-exposure roles (helpdesk, finance, administrators).
- **Expected Result:** Awareness simulations and role-based training modules incorporate sanitized real-world incident patterns and
  target high-exposure roles.
- **Evidence:** Training curriculum update log, sanitized case-study materials, and targeted role completion metrics.
- **Remediation:** Schedule quarterly synchronization between CSIRT trend leads and security awareness/training owners to refresh
  simulations and role-specific exercises using sanitized incident lessons.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`PR.AT-01`, `PR.AT-02`, `ID.IM-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, AT-2, AT-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-LESSONS-005 Closure Verification Testing for Post-Incident Corrective Actions

- **Requirement:** High-priority post-incident corrective actions MUST NOT be marked resolved solely on implementer assertion; closure
  MUST require independent verification testing (such as purple-team replay, staging validation, configuration audit, or automated
  policy check) confirming the fix prevents or detects the original failure mode.
- **Security Objective:** Confirm remediation items genuinely close the gap under realistic execution rather than breaking silently
  or failing to cover edge cases.
- **Risk:** Unverified remediation tickets frequently miss edge cases, fail in production configurations, or regress silently,
  leaving the organization falsely confident against repeat attacks.
- **Applicability:** All high-priority security and engineering remediation items originating from PIRs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect issue-tracker workflows for PIR remediation tickets to confirm a mandatory Security/QA Verification state before final
     ticket closure.
  2. Sample five closed high-priority PIR action items from the past 6 months and review attached verification evidence (test
     transcripts, SIEM rule alerts, scanner outputs, or purple-team validation).
  3. Confirm failed verification checks reopen the ticket to the assigned owner rather than accepting partial workarounds without
     documented risk acceptance.
- **Expected Result:** High-priority PIR action items undergo independent verification testing with attached evidence prior to
  closure.
- **Evidence:** Issue-tracker workflow state rules and five sampled closed tickets with verification test artifacts.
- **Remediation:** Add a mandatory Security Verification workflow gate on PIR remediation tickets and define objective test evidence
  criteria before closing high-priority items.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-03`, `CA-05`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, CA-5, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-LESSONS-006 Recurring Incident Trend Analysis and Systemic Risk Reporting

- **Requirement:** Security leadership MUST perform at least semiannual trend analysis across all security incidents, near-misses,
  and PIR findings — grouping by root cause, attack vector, affected business unit, and control family — and feed systemic patterns
  into the enterprise risk register, control investment roadmap, and annual IRP review.
- **Security Objective:** Align incident response reality with strategic cybersecurity risk governance and budget prioritization.
- **Risk:** Focusing only on individual incident tickets obscures slow-burning systemic trends (such as repeated identity or vendor
  compromises) until a catastrophic breach occurs.
- **Applicability:** CISO office, Enterprise Risk Management, and SOC/CSIRT leadership.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect semiannual or quarterly risk/board security reports from the past 12 months for aggregated incident root-cause and
     attack-vector trend analysis.
  2. Verify the enterprise risk register reflects updates triggered by recurring incident categories or unresolved systemic PIR
     themes.
  3. Confirm the annual Incident Response Plan and playbook roadmap directly reference findings from aggregated trend reports.
- **Expected Result:** Aggregated incident trend analyses are produced semiannually, update the enterprise risk register, and guide
  annual IRP and security investment priorities.
- **Evidence:** Semiannual incident trend report, risk register update log, and annual IRP revision traceability notes.
- **Remediation:** Establish a semiannual incident-trend synthesis briefing for the Risk Committee, linking recurring incident
  categories directly to enterprise risk register entries and budget priorities.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.RM-02`, `GV.OV-03`, `ID.IM-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-5, PM-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-LESSONS-001 | Actionable Remediation Backlog Tracking with Assigned Owners and Dates | Required | `NOT-TESTED` | | | | |
| IR-LESSONS-002 | Detection Rule, Playbook, and Alert Tuning Feedback Loop | Required | `NOT-TESTED` | | | | |
| IR-LESSONS-003 | Architecture, Control, and Hardening Standard Updates from Findings | Recommended | `NOT-TESTED` | | | | |
| IR-LESSONS-004 | Targeted Staff Awareness and Scenario Training Updates | Recommended | `NOT-TESTED` | | | | |
| IR-LESSONS-005 | Closure Verification Testing for Post-Incident Corrective Actions | Required | `NOT-TESTED` | | | | |
| IR-LESSONS-006 | Recurring Incident Trend Analysis and Systemic Risk Reporting | Advanced | `NOT-TESTED` | | | | |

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

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
