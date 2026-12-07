# Alert Management Checklist

## Metadata

- **Checklist ID:** LOG-ALERTS
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SOC alert queues, SOAR platforms, paging integrations, and incident triage tooling
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

An unactionable flood of noisy, unprioritized alerts is operationally equivalent to having no detection capability at all: critical true
positives are buried beneath thousands of benign notifications, analysts experience severe alert fatigue, and delivery failures go
unnoticed. Treating alert volume, routing reliability, and disposition hygiene as measurable security properties ensures every high-risk
signal reaches a responder in time to contain an attack.

This checklist specifies controls for risk-based alert severity taxonomy, triage SLAs and escalation routing, automated alert enrichment and
deduplication, alert fatigue governance, notification channel failover, and closed-loop disposition tracking. It aligns with NIST SP 800-61
Rev. 3, NIST CSF 2.0 DE.AE, NIST SP 800-53 Rev. 5 IR-4 and SI-4, and OWASP Top 10:2025 A09.

## 2. Scope

**In scope**

- Severity Taxonomy and Risk-Based Alert Prioritization (`LOG-ALERTS-001`)
- Triage Service Level Targets and Escalation Routing (`LOG-ALERTS-002`)
- Alert Enrichment Context and Automated Deduplication (`LOG-ALERTS-003`)
- Alert Fatigue Measurement and Noise Suppression Governance (`LOG-ALERTS-004`)
- Alert Delivery Channel Redundancy and Failover Testing (`LOG-ALERTS-005`)
- Closed-Loop Alert Disposition and False Positive Tracking (`LOG-ALERTS-006`)

**Out of scope**

- Detection rule authoring, unit testing, and coverage mapping (see [Detection Engineering](detection-engineering.md)).
- Full incident response playbooks, forensics, and external breach notification (see [15 · Incident
  Response](../15-incident-response/index.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All security alerting pipelines, SIEM alert queues, EDR/cloud alert aggregators, and SOAR triage workflows.
- All SOC teams, MSSP escalation interfaces, and engineering on-call rotations receiving security alerts.

## 4. Prerequisites

- **Access required:** Read-only access to alert severity matrices, SOAR/ticketing queue metrics, notification routing configurations, and
  alert disposition reports.
- **Permissions:** SOC/SOAR read-only auditor permissions on alert management and paging systems.
- **Preparation:** Obtain the documented alert severity taxonomy, triage SLA targets, and the last 30–90 days of alert volume/disposition
  metrics.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Reviewing alert metrics, routing rules, severity matrices, and closed ticket dispositions is passive and safe in production.
- Synthetic alert-failover paging tests MUST use designated test alert payloads and pre-notified on-call test channels so real incident
  queues are not disrupted.

## 5. Security Checklist

### LOG-ALERTS-001 Severity Taxonomy and Risk-Based Alert Prioritization

- **Requirement:** Organizations MUST maintain a standardized alert severity taxonomy (e.g., Critical, High, Medium, Low, Informational)
  that maps detection severity to asset criticality, confidence, and exploitability, ensuring high-impact threats always sort ahead of
  low-risk
  anomalies.
- **Security Objective:** Direct analyst attention immediately to alerts representing genuine, high-consequence compromise risk.
- **Risk:** Flat or arbitrary alert severities cause analysts to triage low-impact port scans while ransomware staging or Tier-0 credential
  theft waits in the queue.
- **Applicability:** All security alerting tools, SIEM rules, and SOAR triage queues.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the documented alert severity matrix and verify criteria incorporate both technical impact and asset criticality (e.g., Tier-0
     identity or internet-facing prod uplift).
  2. Sample 20 active alerts across SIEM/EDR queues and confirm their assigned severities adhere to the documented taxonomy.
  3. Verify Critical and High alerts visually and programmatically override lower tiers in queue sorting and paging triggers.
- **Expected Result:** Alert severities consistently reflect threat impact and asset criticality across all detection sources.
- **Evidence:** Alert severity policy document and sampled queue export demonstrating accurate risk-based prioritization.
- **Remediation:** Standardize severity definitions across all detection tools, implement asset-criticality modifiers in SIEM/SOAR scoring,
  and re-classify mis-scored rules.
- **References:** NIST SP 800-61 Rev. 3, DE.AE, RS.MA — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST CSF 2.0, DE.AE-04 — <https://www.nist.gov/cyberframework>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

### LOG-ALERTS-002 Triage Service Level Targets and Escalation Routing

- **Requirement:** Every alert severity tier MUST have defined triage acknowledgment SLAs (e.g., <= 15 minutes for Critical, <= 1 hour for
  High), automated routing to responsible responders, and timed escalation triggers if an alert remains unacknowledged past SLA.
- **Security Objective:** Prevent critical security alerts from sitting unacknowledged in idle queues during active intrusions.
- **Risk:** Without enforced triage SLAs and escalation timers, acknowledged or missed alerts allow attackers uninterrupted dwell time for
  lateral movement and data exfiltration.
- **Applicability:** All SOC operations, automated SOAR workflows, and security on-call paging schedules.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SOAR/paging policy definitions for SLA timers and multi-tier escalation paths per severity level.
  2. Query the alert queue metrics over the past 90 days for MTTA compliance and SLA breach counts across Critical and High alerts.

     ```bash
     curl -s -X GET "https://soem.example.internal/api/v1/metrics/mtta?days=90&severity=critical,high" \
       -H "Authorization: Bearer ${SOAR_READ_TOKEN}"
     ```

  3. Confirm unacknowledged alerts past SLA automatically page secondary responders or SOC management.
- **Expected Result:** Clear MTTA SLAs exist per severity, automated escalations trigger upon breach, and 90-day metrics track compliance.
- **Evidence:** Escalation policy configuration and 90-day MTTA / SLA compliance report.
- **Remediation:** Configure automated escalation timers in the paging/SOAR platform and review SLA breach root causes during weekly SOC
  operations syncs.
- **References:** NIST SP 800-61 Rev. 3, RS.MA — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, IR-4, IR-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-ALERTS-003 Alert Enrichment Context and Automated Deduplication

- **Requirement:** Alerting pipelines MUST automatically group duplicate or burst alerts sharing the same root entity and rule within a
  defined window, and enrich each alert with asset owner, identity attributes, recent related events, and runbook links before analyst
  triage.
- **Security Objective:** Reduce manual lookup toil and prevent identical alert bursts from overwhelming analyst queues.
- **Risk:** Un-deduplicated alerts create hundreds of duplicate tickets for a single event, while unenriched alerts force analysts to waste
  critical minutes querying basic host and user ownership.
- **Applicability:** All SIEM alerting engines and SOAR case management integrations.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM/SOAR alert grouping (throttling/suppression-by-field) and automated enrichment playbooks.
  2. Sample five recent alerts in the case management queue and confirm they include asset owner, CMDB criticality, user department/role,
     and triage runbook URL.
  3. Verify duplicate bursts collapse into a single incident or alert group with an incremented occurrence count.
- **Expected Result:** Alerts are automatically deduplicated by entity and window, and arrive pre-enriched with ownership, identity, and
  runbook context.
- **Evidence:** SOAR enrichment playbook excerpt and sampled enriched/deduplicated alert payload.
- **Remediation:** Enable per-entity alert throttling/grouping windows in the SIEM and configure SOAR lookup actions to attach CMDB,
  IdP, and
  runbook context at alert creation.
- **References:** NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST CSF 2.0, DE.AE-02 — <https://www.nist.gov/cyberframework>

### LOG-ALERTS-004 Alert Fatigue Measurement and Noise Suppression Governance

- **Requirement:** Security operations MUST track daily alert volume per rule, false-positive ratios, and unactioned alert rates; rules that
  exceed noise thresholds (for example, > 80% false positives or persistently unactionable alerts) MUST enter mandatory tuning, suppression
  scoping, or retirement within a defined remediation window.
- **Security Objective:** Preserve analyst vigilance by eliminating chronic noisy rules that degrade signal-to-noise ratio.
- **Risk:** Chronic noisy alerts condition analysts to auto-close notifications reflexively, causing genuine compromise alerts to be
  dismissed
  alongside false positives.
- **Applicability:** All SOC teams and detection engineering functions operating production alerting queues.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the past 30 days of alert statistics grouped by rule ID, calculating total alert count and true-positive vs. false-positive
     ratio.
  2. Identify top-10 noisiest rules and verify whether documented tuning tickets or approved suppression rules exist.
  3. Confirm any temporary alert suppressions carry an owner, narrow scope (specific host/process/hash), justification, and mandatory expiry
     date.
- **Expected Result:** Alert noise metrics are reviewed continuously, noisy rules undergo documented tuning, and suppressions are narrowly
  scoped and time-bounded.
- **Evidence:** 30-day rule noise/FP report, active tuning tickets, and scoped suppression register with expiry dates.
- **Remediation:** Establish weekly top-noisy-rule tuning reviews, convert chronically unactionable alerts to informational hunt
  telemetry until
  tuned, and enforce expiry dates on all suppression exceptions.
- **References:** NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

### LOG-ALERTS-005 Alert Delivery Channel Redundancy and Failover Testing

- **Requirement:** Critical and High alert delivery pipelines (SIEM-to-SOAR, webhook-to-pager, email/chatops relays) MUST implement
  redundant
  delivery paths or health monitoring with dead-letter alerting, and undergo quarterly end-to-end delivery testing.
- **Security Objective:** Guarantee security alerts reliably reach responders even when a primary webhook, email relay, or SOAR worker
  fails.
- **Risk:** Expired webhook tokens, broken TLS certificates, or stalled SOAR queues silently drop critical alerts while the SIEM believes
  notifications were delivered.
- **Applicability:** All production alert notification pipelines connecting detection engines to SOC triage and on-call paging tools.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SIEM alert action connector logs for HTTP 4xx/5xx errors, webhook timeouts, or queued notification backlogs.
  2. Verify redundant delivery or out-of-band connector health alerting triggers if the primary SOAR/paging integration fails.
  3. Trigger a controlled synthetic test alert in the SIEM and confirm end-to-end receipt in the paging/ticketing queue within SLA.
- **Expected Result:** Alert connectors show zero silent delivery errors, failover/health alerts monitor the pipeline, and synthetic test
  alerts arrive within SLA.
- **Evidence:** Connector delivery error metrics, pipeline health alert config, and quarterly synthetic delivery test logs.
- **Remediation:** Configure secondary notification fallback channels for Critical alerts, monitor connector failure metrics
  continuously, and
  run automated synthetic heartbeat alerts end-to-end.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, IR-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, RS.CO — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### LOG-ALERTS-006 Closed-Loop Alert Disposition and False Positive Tracking

- **Requirement:** Every triaged alert MUST require a structured closing disposition code (True Positive Incident, Benign True Positive,
  False
  Positive, Duplicate) and brief closure rationale before ticket closure, feeding back into detection engineering metrics.
- **Security Objective:** Create an auditable triage record and supply ground-truth efficacy data to improve detection precision.
- **Risk:** Allowing analysts to bulk-close alerts without disposition codes hides detection failures, prevents false-positive measurement,
  and leaves auditors unable to verify alerts were genuinely investigated.
- **Applicability:** All SOC ticketing, SOAR case management, and EDR/SIEM triage workflows.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect case management closure schema to verify disposition category and closure notes are mandatory fields.
  2. Query closed security alerts over the past 30 days for blank, missing, or generic placeholder dispositions.
  3. Confirm disposition metrics are consumed by detection engineering tuning reports.
- **Expected Result:** Closed alerts enforce structured disposition codes and rationale, with minimal uncategorized closures and active
  feedback into rule tuning.
- **Evidence:** Case management mandatory field configuration and 30-day closed-alert disposition breakdown report.
- **Remediation:** Enforce mandatory disposition dropdowns and minimum-length investigation notes in SOAR/ticketing workflows and audit bulk
  closures monthly.
- **References:** NIST SP 800-61 Rev. 3, RS.MA, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-6, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-ALERTS-001 | Severity Taxonomy and Risk-Based Alert Prioritization | Required | `NOT-TESTED` | | | | |
| LOG-ALERTS-002 | Triage Service Level Targets and Escalation Routing | Required | `NOT-TESTED` | | | | |
| LOG-ALERTS-003 | Alert Enrichment Context and Automated Deduplication | Recommended | `NOT-TESTED` | | | | |
| LOG-ALERTS-004 | Alert Fatigue Measurement and Noise Suppression Governance | Required | `NOT-TESTED` | | | | |
| LOG-ALERTS-005 | Alert Delivery Channel Redundancy and Failover Testing | Required | `NOT-TESTED` | | | | |
| LOG-ALERTS-006 | Closed-Loop Alert Disposition and False Positive Tracking | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (CSF) 2.0, DE.AE — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-6, IR-4, IR-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 (2025), A09 Security Logging and Alerting Failures — <https://top10.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
