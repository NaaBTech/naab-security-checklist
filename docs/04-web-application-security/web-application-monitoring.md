# Web Application Security Monitoring

## Metadata

- **Checklist ID:** WEB-APPMON
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All web applications and their supporting services, in every
  environment
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

An application that is not observed cannot be defended, and an application that is
observed only for availability is observed for the wrong thing. Security monitoring
of a web application means recording the events that indicate compromise or abuse,
detecting the patterns that no individual event reveals, alerting the people who
can act, and feeding the result into the incident response process. This checklist
verifies that the application produces the right telemetry, that the telemetry is
analysed rather than merely collected, and that the coverage is reviewed as the
application changes.

## 2. Scope

**In scope**

- The security monitoring capability of the application and its supporting services
- Anomaly detection over authentication, authorisation, input validation and
  business-logic events
- Alerting on security events, with severity, routing and escalation
- The security dashboard that presents the monitoring state
- Integration of monitoring with incident response
- Review of monitoring coverage as the application changes

**Out of scope**

- General application performance monitoring — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- Infrastructure and host monitoring — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- Network intrusion detection — see
  [02 · Network Security](../02-network-security/index.md)
- Incident response process and playbooks — see
  [15 · Incident Response](../15-incident-response/index.md)

## 3. Applicability

Applies to every web application, including those whose monitoring is provided by
a platform or a shared service, because the platform records what it is configured
to record and the application is responsible for the events that matter. Where a
control cannot be satisfied by the platform in use, record it as not applicable
with a written justification and the compensating control.

## 4. Prerequisites

- **Access required:** the application's logging and monitoring configuration, the
  event catalogue or log inventory, the alerting configuration, the monitoring
  dashboard, and the incident response integration records.
- **Permissions:** read access to the monitoring platform, the application
  configuration and the incident response tooling. No administrative privilege on
  a running system is required for verification.
- **Preparation:** identify the application's security-relevant events, its
  trust boundaries and its critical business flows before assessing the controls.
- **Authorisation:** all verification is passive review of configuration and
  records. Active testing of monitoring — generating synthetic events or alerts —
  requires a defined scope and written authorisation.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-APPMON-001 … WEB-APPMON-006 | Passive configuration and record review | No |

No control in this checklist generates traffic, sends payloads or modifies state.

## 5. Security Checklist

### WEB-APPMON-001 A Security Monitoring Capability Is Implemented

- **Requirement:** The application implements a security monitoring capability
  that collects, stores and makes queryable the security-relevant events defined
  in its log inventory, and the capability is available for every environment in
  which the application runs, including production.
- **Security Objective:** The events that indicate compromise or abuse are
  recorded in a form that can be queried and analysed, rather than being lost in
  application output.
- **Risk:** An application without security monitoring is one whose compromise is
  discovered by the attacker's disclosure or by a customer complaint. The absence
  of monitoring is the absence of every later control in this checklist.
- **Applicability:** Applies to every web application, including those whose
  monitoring is provided by a platform or a shared service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the log inventory for the application and confirm it documents, for
     each layer, what is logged, the log format, where it is stored, how long it
     is kept and who may read it.
  2. Confirm that the events named in the inventory — authentication, failed
     authorisation, input validation failures, business-logic anomalies and
     security-control failures — are actually emitted by the application in
     production.
  3. Confirm that the events are stored in a system that is logically separate
     from the application, so that a compromise of the application does not
     compromise the record of the compromise.
  4. Confirm the monitoring capability is present in every environment, and that
     the production configuration is the one in use.
  5. Confirm the inventory is current with the deployed application by checking
     three events added in the last release.
- **Expected Result:** A current log inventory exists, every named event is
  emitted in production, the store is separate from the application, and three
  recent events are present in it.
- **Evidence:** The log inventory, a sample of emitted events from production, the
  storage configuration, and the inventory currency check.
- **Remediation:** Implement or enable the monitoring capability for every
  environment, document the event set in the inventory, and move the store to a
  system that is logically separate from the application. Where a platform
  provides the capability, configure it explicitly rather than relying on its
  default, and record the configuration.
- **References:** OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>; OWASP
  ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP Top 10:2025,
  A09 Security Logging and Alerting Failures — <https://top10.owasp.org/2025/>

### WEB-APPMON-002 Anomaly Detection Is Performed on Security Events

- **Requirement:** Security events are analysed for patterns that no individual
  event reveals — repeated authentication failures, impossible travel, unusual
  request rates, deviations from a user's established behaviour, and business-logic
  anomalies — and the detection rules and their thresholds are documented.
- **Security Objective:** A campaign that is invisible at the level of a single
  request is visible at the level of a pattern.
- **Risk:** Attackers rarely trigger a single alarming event; they generate a
  sequence of individually plausible ones. Without anomaly detection the sequence
  is indistinguishable from normal traffic, and the attack completes.
- **Applicability:** Applies to every web application that records security
  events.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the documented set of anomaly detection rules and their thresholds.
  2. Confirm that at least the following pattern classes are covered:
     repeated authentication failures from one source, impossible travel or
     concurrent sessions, request rates outside the documented baseline, and
     business-logic anomalies such as repeated failed authorisation or unusual
     transaction values.
  3. Confirm that each rule has a documented threshold and that the threshold is
     justified by a baseline measurement rather than by default.
  4. Confirm that the rules are reviewed when the application changes, and that a
     change to a threshold is recorded with its reason.
  5. Confirm that the rules produce a finding that can be queried, not only a
     counter.
- **Expected Result:** Documented rules cover all four pattern classes, each with
  a justified threshold, and each produces a queryable finding.
- **Evidence:** The rule set, the baseline measurements, the threshold
  justifications, and a sample finding.
- **Remediation:** Define the rule set from a baseline of normal behaviour,
  document each threshold with its justification, and implement the rules in the
  monitoring platform or in a documented detection pipeline. Review the rules on
  every significant application change.
- **References:** OWASP ASVS v5.0.0, V16.3.3 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  OWASP Cheat Sheet Series, _Logging_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html>

### WEB-APPMON-003 Security Alerts Are Defined, Routed and Escalated

- **Requirement:** Security events and anomaly findings that require human action
  raise alerts with a defined severity, a documented owner, a routing path and an
  escalation that fires when the alert is not acknowledged within a defined
  interval.
- **Security Objective:** A security event that matters reaches a person who can
  act on it, at a severity that reflects its urgency.
- **Risk:** A monitoring platform that collects events but never alerts is a
  recording device, not a defence. Alerts that are misrouted or that lack
  escalation are acknowledged late or not at all, and the window for containment
  closes.
- **Applicability:** Applies to every web application that records security
  events.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the alert catalogue and confirm each alert has a severity, an owner,
     a routing destination and an escalation interval.
  2. Confirm that alerts exist for at least the following: repeated
     authentication failure, successful authentication from a new location or
     device, failed authorisation on a privileged function, input validation
     failure rates above threshold, and business-logic anomalies.
  3. Confirm that each alert's routing destination is a channel that is monitored
     outside business hours where the application runs outside business hours.
  4. Confirm that the escalation interval is defined and that an unacknowledged
     alert escalates to a second recipient.
  5. Confirm that alert fatigue is managed: the catalogue records the
     false-positive rate for each alert and the date it was last tuned.
- **Expected Result:** A documented catalogue covers all five alert classes, each
  with severity, owner, routing and escalation, and each carries a false-positive
  rate and tune date.
- **Evidence:** The alert catalogue, the routing configuration, and the
  false-positive records.
- **Remediation:** Define the catalogue from the anomaly rules and the event
  set, assign an owner and a severity to each, configure routing and escalation in
  the monitoring platform, and record the false-positive rate and tune date for
  each alert. Review the catalogue on every significant application change.
- **References:** OWASP ASVS v5.0.0, V16.3.3 (defined security events are logged —
  the alert sources this control routes) — <https://asvs.owasp.org/>; NIST SP 800-53
  Rev. 5, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP Top 10:2025,
  A09 Security Logging and Alerting Failures — <https://top10.owasp.org/2025/>

### WEB-APPMON-004 A Security Dashboard Is Maintained

- **Requirement:** A security dashboard exists that presents the current state of
  the application's security monitoring — authentication and authorisation
  failures, anomaly findings, open alerts, and monitoring health — to the people
  responsible for the application, and it is reviewed on a defined cadence.
- **Security Objective:** The security state of the application is visible to
  those who are accountable for it, without requiring a query against the log
  store.
- **Risk:** A monitoring state that can only be seen by querying the store is one
  that is seen rarely. A dashboard that is reviewed on a cadence makes the state
  part of routine operation, and makes a deterioration visible before it becomes
  an incident.
- **Applicability:** Applies to every web application that records security
  events.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a security dashboard exists and is reachable by the
     application's accountable owners.
  2. Confirm that it displays at least: authentication and authorisation failure
     counts and trends, open anomaly findings, open alerts by severity, and the
     health of the monitoring pipeline itself.
  3. Confirm that the dashboard is reviewed on a defined cadence and that the
     review is recorded.
  4. Confirm that a dashboard that shows a gap — a missing data source, a stale
     feed, an alert that has not fired in an unexpectedly long time — is treated
     as a finding.
  5. Confirm that access to the dashboard is restricted to the people who need it,
     and that access is logged.
- **Expected Result:** A dashboard exists, displays all four content areas, is
  reviewed on a cadence with a record, and access is restricted and logged.
- **Evidence:** The dashboard configuration, a screenshot or export, the review
  record, and the access-control configuration.
- **Remediation:** Build the dashboard from the event set, the anomaly findings
  and the alert catalogue, restrict access to accountable owners, log access, and
  add the review to the operational cadence. Where a platform provides a
  dashboard, configure it to show the four content areas rather than its default.
- **References:** OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V16.2.4 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AU-6
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-APPMON-005 Monitoring Is Integrated With Incident Response

- **Requirement:** The application's monitoring feeds the incident response
  process: an alert can be escalated to an incident, the monitoring data is
  available to the responder during the incident, and the incident record links
  back to the monitoring events that detected it.
- **Security Objective:** Detection and response are one process, not two, and the
  evidence that detected an incident is preserved for the investigation.
- **Risk:** Monitoring that is not connected to response detects an incident that
  no one acts on, and response that is not connected to monitoring investigates
  an incident without the evidence that would establish its scope and cause.
- **Applicability:** Applies to every web application that records security
  events.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that an alert can be promoted to an incident through a documented
     path, and that the promotion preserves the alert and its supporting events.
  2. Confirm that the responder can query the monitoring store during an incident
     without waiting for an access request.
  3. Confirm that the incident record contains a reference to the monitoring
     events or alerts that detected the incident.
  4. Confirm that monitoring data is retained for at least the duration of the
     incident response and investigation, and that retention is documented.
  5. Confirm that a post-incident review examines whether the monitoring detected
     the incident in time and whether the detection was acted on.
- **Expected Result:** A documented promotion path exists, responder access is
  pre-authorised, incident records link to monitoring events, retention covers
  the investigation, and post-incident reviews examine detection.
- **Evidence:** The integration configuration, the access arrangement, a sample
  incident record, the retention policy, and a post-incident review record.
- **Remediation:** Connect the alerting and incident response systems through a
  documented promotion path, pre-authorise responder access to the monitoring
  store, add a monitoring reference to the incident record template, and set
  retention to cover the investigation window. Add detection review to the
  post-incident review template.
- **References:** OWASP ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, IR-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-APPMON-006 Monitoring Coverage Is Reviewed

- **Requirement:** The set of events, anomaly rules and alerts is reviewed
  against the application's current functionality and threat model at a defined
  interval and on every significant change, and gaps are recorded and remediated.
- **Security Objective:** Monitoring keeps pace with the application, so that a
  new feature or a new threat is observed rather than being invisible.
- **Risk:** Monitoring that was complete at launch decays as features are added
  and as the threat landscape changes. A gap that is not reviewed is a gap that
  is not known, and an unknown gap is the one an attacker uses.
- **Applicability:** Applies to every web application that records security
  events.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a coverage review is scheduled at a defined interval and is
     triggered by significant application changes.
  2. Confirm that the review compares the event set, the anomaly rules and the
     alerts against the application's current functionality and threat model.
  3. Confirm that the review produces a record listing the gaps found and the
     remediation assigned to each.
  4. Confirm that the review is performed by someone other than the author of the
     change under review.
  5. Confirm that the previous review's gaps have been remediated or carry a
     recorded justification and a target date.
- **Expected Result:** A scheduled, triggered review exists, produces a gap
  record with owners, and previous gaps are closed or justified.
- **Evidence:** The review schedule, the trigger definition, the review record,
  and the remediation tracker.
- **Remediation:** Add the coverage review to the operational cadence and to the
  change process, define the comparison against functionality and threat model,
  and record gaps with owners and target dates. Close or justify every gap from
  the previous review before the next one.
- **References:** OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V16.3.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, CA-7
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-APPMON-001 | A Security Monitoring Capability Is Implemented | Required | NOT-TESTED | | | | |
| WEB-APPMON-002 | Anomaly Detection Is Performed on Security Events | Required | NOT-TESTED | | | | |
| WEB-APPMON-003 | Security Alerts Are Defined, Routed and Escalated | Required | NOT-TESTED | | | | |
| WEB-APPMON-004 | A Security Dashboard Is Maintained | Recommended | NOT-TESTED | | | | |
| WEB-APPMON-005 | Monitoring Is Integrated With Incident Response | Required | NOT-TESTED | | | | |
| WEB-APPMON-006 | Monitoring Coverage Is Reviewed | Recommended | NOT-TESTED | | | | |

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

- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP Cheat Sheet Series, _Logging_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html> — CC-BY-SA-4.0
- OWASP Top 10:2025, _A09 Security Logging and Alerting Failures_ —
  <https://top10.owasp.org/2025/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
