# Incident Triage Checklist

## Metadata

- **Checklist ID:** IR-TRIAGE
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SOC/CSIRT operations, SIEM/EDR triage consoles, cloud control planes, and incident management queues
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident triage validates incoming alerts, determines whether a security event represents an actual compromise, scopes affected
identities and systems, and makes deliberate operational trade-offs before destructive remediation begins. Aligned with NIST SP
800-61 Rev. 3 (April 2025) as a CSF 2.0 Community Profile, triage operationalizes `RS.AN` (incident analysis) and `RS.MA-04`
(escalating or elevating incidents) to support informed risk decisions.

Containment is not automatically the first action during triage: rebooting a host or immediately severing network connections can
destroy volatile memory artifacts and alert an adversary before full blast radius is understood. This checklist verifies that triage
workflows enforce evidence-aware decision gates, blast-radius scoping, command handoff, and SLA tracking.

## 2. Scope

**In scope**

- Initial Alert Validation and False-Positive Disposition Workflow (`IR-TRIAGE-001`)
- Deliberate Containment Versus Observation Decision Gate (`IR-TRIAGE-002`)
- Volatile State Assessment Prior to Remediation Actions (`IR-TRIAGE-003`)
- Blast-Radius Scoping of Compromised Identities, Hosts, and Data (`IR-TRIAGE-004`)
- Incident Commander Assignment and Handoff Protocol (`IR-TRIAGE-005`)
- Time-Bound Triage SLA Tracking and Queue Escalation (`IR-TRIAGE-006`)

**Out of scope**

- Detection rule authoring and SIEM ingestion health covered in [Incident Detection](incident-detection.md).
- Executing containment isolation, forensic acquisition, or eradication covered in
  [Incident Containment](incident-containment.md), [Digital Forensics](digital-forensics.md), and
  [Incident Eradication](incident-eradication.md).

## 3. Applicability

Controls in this checklist apply across all SOC analysts, CSIRT responders, and on-call engineering responders:

- `IR-TRIAGE-001`, `IR-TRIAGE-002`, `IR-TRIAGE-003`, and `IR-TRIAGE-004` apply to every confirmed or suspected security incident.
- `IR-TRIAGE-005` applies to multi-team, prolonged, or high-severity incidents requiring formal command coordination.
- `IR-TRIAGE-006` applies wherever incident management queues enforce SLA targets and escalation timers.

## 4. Prerequisites

- **Access required:** Read-only access to SOC triage SOPs, ITSM/SOAR ticket templates, SIEM/EDR investigation consoles, identity
  provider sign-in logs, and SLA reporting dashboards.
- **Permissions:** Security analyst and incident auditor read permissions across ticketing and telemetry platforms.
- **Preparation:** Select a representative sample of closed alerts and escalated incidents from the preceding 90 days across
  different severity tiers.
- **Authorisation:** Verification must be performed by, or with written authorization of, the SOC Manager or Incident Response Lead.

### Verification safety

- Auditing closed triage tickets, inspecting SOPs, and verifying SLA configuration rules are passive and safe during normal
  operations.
- Do not modify active incident assignments, alter live containment flags, or close open alerts during inspection.

## 5. Security Checklist

### IR-TRIAGE-001 Initial Alert Validation and False-Positive Disposition Workflow

- **Requirement:** Triage analysts MUST follow a documented validation procedure to verify alert authenticity using corroborating
  telemetry (process lineage, identity logs, network flows, and asset context) before declaring a false positive or benign
  true positive. Every false-positive closure MUST record supporting evidence and analyst rationale.
- **Security Objective:** Prevent real intrusions from being prematurely dismissed as false positives while keeping analyst queues
  focused on verified threats.
- **Risk:** Undocumented or hasty alert dismissals frequently discard early indicators of high-severity breaches, allowing attackers
  to escalate privileges unchallenged.
- **Applicability:** All Tier-1 and Tier-2 SOC/CSIRT alert triage operations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect triage SOPs and ticketing closure workflows for mandatory corroboration steps and structured disposition codes (True
     Positive, Benign True Positive, False Positive).
  2. Verify the ticketing platform rejects false-positive closure without populated evidence notes or linked log references.
  3. Sample ten alerts closed as false positives in the past 60 days and verify corroborating evidence supports each dismissal.
- **Expected Result:** Structured disposition codes and mandatory evidence justifications are enforced by the ticketing tool, and
  sampled false-positive closures are technically substantiated.
- **Evidence:** Triage validation SOP, ticketing schema validation rule, and 10-ticket disposition audit log.
- **Remediation:** Configure mandatory disposition fields and evidence notes on ticket closure, and conduct weekly peer QA reviews of
  false-positive closures.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.AE-02`, `RS.AN-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-TRIAGE-002 Deliberate Containment Versus Observation Decision Gate

- **Requirement:** Triage playbooks MUST include an explicit decision gate requiring the Incident Commander or lead responder to
  choose deliberately between immediate containment and time-bounded continued observation, and to record the reasoning and risk
  trade-off (adversary dwell risk versus full scope discovery and evidence preservation) in the incident record.
- **Security Objective:** Ensure containment timing is a conscious, risk-informed operational decision rather than an unexamined
  reflex that tips off attackers or leaves secondary footholds undiscovered.
- **Risk:** Reflexive partial containment alerts sophisticated adversaries to pivot to unmonitored persistence backdoors, whereas
  unbounded observation without safeguards permits active data theft or ransomware deployment.
- **Applicability:** All confirmed security incidents prior to executing containment actions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review triage and containment playbooks for an explicit Containment vs. Observation decision checklist and authorization criteria.
  2. Verify incident ticket templates capture the chosen strategy, decision owner, rationale, and observation expiration time if
     containment is deferred.
  3. Audit five recent Sev-1/Sev-2 incidents to confirm decision reasoning was documented before containment execution.
- **Expected Result:** Playbooks and ticket records document deliberate containment-versus-observation reasoning, including time
  limits and risk sign-off when observation is chosen.
- **Evidence:** Triage decision-gate playbook excerpt, incident template schema, and five audited incident decision logs.
- **Remediation:** Insert an explicit containment-versus-observation gate into triage playbooks and require Incident Commander
  sign-off whenever containment is intentionally deferred.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-03`, `RS.MI-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-TRIAGE-003 Volatile State Assessment Prior to Remediation Actions

- **Requirement:** Before authorizing host isolation, process termination, service restarts, or credential revocation, triage
  responders MUST evaluate whether volatile memory, active network sockets, ephemeral container state, or live authentication
  sessions must be captured first, documenting the cost trade-off between forensic value and ongoing damage.
- **Security Objective:** Preserve critical volatile attack evidence that cannot be recovered from disk or central logs once a
  workload is killed or rebooted.
- **Risk:** Immediate reboots or container terminations permanently destroy in-memory payloads, decryption keys, and unlogged
  attacker command histories, preventing root-cause determination.
- **Applicability:** All endpoint, server, container, and cloud workload incidents during triage.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect triage SOPs for a mandatory pre-containment volatile evidence check covering RAM, active network connections, open file
     handles, and ephemeral workload logs.
  2. Confirm responders have clear criteria specifying when volatile capture is mandatory versus when immediate isolation overrides
     preservation (such as active ransomware encryption).
  3. Review recent host-compromise tickets to verify volatile preservation decisions were explicitly recorded before containment.
- **Expected Result:** Pre-containment volatile-evidence checkpoints are embedded in triage workflows and documented in incident
  records prior to destructive remediation.
- **Evidence:** Pre-containment volatile assessment checklist and sampled incident triage records showing pre-action decisions.
- **Remediation:** Add a volatile-state assessment gate to host and container triage playbooks, pairing explicit capture triggers
  with fast-path override criteria for destructive attacks.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-06`, `RS.MI-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-86, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/86/final>

### IR-TRIAGE-004 Blast-Radius Scoping of Compromised Identities, Hosts, and Data

- **Requirement:** Triage procedures MUST mandate structured lateral-movement and blast-radius scoping across compromised user or
  service identities, sibling hosts, shared secrets, OAuth/API tokens, and accessible data repositories before transitioning from
  triage to eradication.
- **Security Objective:** Identify the full footprint of an intrusion so containment and eradication address every affected asset
  rather than only the initial alerting system.
- **Risk:** Scoping only the single host or account named in the initial alert leaves attacker-controlled secondary accounts, API
  keys, and lateral hosts active inside the environment.
- **Applicability:** All confirmed cybersecurity incidents across endpoints, identities, networks, and cloud environments.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review triage scoping checklists for mandatory pivot queries covering user sign-in history, MFA registrations, API token
     issuance, lateral network connections, and data access logs.
  2. Verify automated or scripted SIEM/IdP pivot templates exist for rapid identity and host blast-radius enumeration:

     ```bash
     grep -rn "blast-radius\|lateral-pivot\|oauth-audit" docs/ playbooks/ 2>/dev/null || true
     ```

  3. Audit closed confirmed incidents to verify an enumerated affected-asset and identity inventory was completed prior to
     eradication sign-off.
- **Expected Result:** Standard pivot checklists and rapid query templates enumerate all compromised identities, hosts, and data
  stores before eradication begins.
- **Evidence:** Blast-radius pivot playbook, automated SIEM/IdP query templates, and sampled incident affected-asset inventories.
- **Remediation:** Standardize cross-domain blast-radius query templates for identity, endpoint, and cloud telemetry, and require a
  completed scope table before closing triage.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-03`, `RS.AN-07`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-TRIAGE-005 Incident Commander Assignment and Handoff Protocol

- **Requirement:** Incidents reaching defined severity or duration thresholds MUST assign a single designated Incident Commander (IC)
  and follow a structured shift-handoff protocol using standardized situation reports (SITREPs) covering confirmed facts, open
  hypotheses, active containment state, and next actions.
- **Security Objective:** Maintain operational continuity and unified leadership across shift changes and multi-team investigations.
- **Risk:** Unstructured handoffs during multi-day incidents cause teams to lose track of blocked hosts, repeat investigative work,
  or prematurely lift containment controls.
- **Applicability:** All high-severity or multi-shift security incidents.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect incident command SOPs for explicit IC assignment rules and standardized shift-handoff SITREP templates.
  2. Review records of past multi-shift incidents to verify documented handoff summaries occurred at shift boundaries.
  3. Confirm each incident record identifies exactly one active Incident Commander at any point in time.
- **Expected Result:** Single IC ownership and standardized SITREP handoff logs are consistently maintained across shift transitions.
- **Evidence:** Incident command handoff SOP, SITREP template, and redacted multi-shift incident handoff records.
- **Remediation:** Publish a standardized SITREP handoff template in the incident platform and enforce explicit IC acknowledgment on
  every shift transition.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MA-01`, `RS.MA-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-TRIAGE-006 Time-Bound Triage SLA Tracking and Queue Escalation

- **Requirement:** Incident ticketing queues MUST track Mean Time to Acknowledge (MTTA) and Mean Time to Triage against severity
  SLAs, automatically escalating unacknowledged or stalled alerts to backup responders or SOC management before SLA breach.
- **Security Objective:** Prevent high-risk alerts from languishing in unmonitored queues during off-hours or staffing surges.
- **Risk:** Stalled triage queues allow fast-moving threats such as ransomware or token replay attacks to complete objectives before
  an analyst reviews the alert.
- **Applicability:** All SOC/CSIRT ticketing and paging systems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect ITSM/SOAR SLA configurations to verify defined MTTA and triage completion timers per severity level.
  2. Verify automated escalation rules re-page secondary responders or SOC leads when an alert remains unclaimed past threshold.
  3. Review quarterly SLA compliance metrics for Sev-1 and Sev-2 alerts to confirm breach alerts trigger corrective follow-up.
- **Expected Result:** Automated triage SLA timers and escalation notifications operate across all severity tiers, and compliance
  metrics are tracked regularly.
- **Evidence:** ITSM SLA timer configuration export, escalation rule definitions, and quarterly MTTA/triage SLA report.
- **Remediation:** Configure severity-based SLA timers and automatic secondary paging rules in the ticketing/paging platform, and
  review SLA breach trends monthly.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MA-02`, `RS.MA-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; CIS Controls v8.1, Control 17 — <https://www.cisecurity.org/controls>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-TRIAGE-001 | Initial Alert Validation and False-Positive Disposition Workflow | Required | `NOT-TESTED` | | | | |
| IR-TRIAGE-002 | Deliberate Containment Versus Observation Decision Gate | Required | `NOT-TESTED` | | | | |
| IR-TRIAGE-003 | Volatile State Assessment Prior to Remediation Actions | Required | `NOT-TESTED` | | | | |
| IR-TRIAGE-004 | Blast-Radius Scoping of Compromised Identities, Hosts, and Data | Required | `NOT-TESTED` | | | | |
| IR-TRIAGE-005 | Incident Commander Assignment and Handoff Protocol | Recommended | `NOT-TESTED` | | | | |
| IR-TRIAGE-006 | Time-Bound Triage SLA Tracking and Queue Escalation | Recommended | `NOT-TESTED` | | | | |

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

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-86 Guide to Integrating Forensic Techniques into Incident Response (2006) —
  <https://csrc.nist.gov/pubs/sp/800/86/final> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
