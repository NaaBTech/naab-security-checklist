# Incident Detection Checklist

## Metadata

- **Checklist ID:** IR-DETECTION
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SIEM/SOAR platforms, EDR/XDR telemetry, cloud audit trails, web/API applications, and SOC intake queues
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident detection ensures that potentially adverse cybersecurity events across networks, hosts, cloud control planes,
applications, and external vulnerability reports are reliably surfaced, correlated, time-synchronized, and routed for response.
Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a CSF 2.0 Community Profile, this checklist operationalizes the Detect (`DE.CM`,
`DE.AE`) and early Respond (`RS.MA-02`) outcomes that bridge monitoring signals to incident management.

Without reliable telemetry ingestion, application-layer visibility, synchronized clocks, and accessible external reporting channels,
intrusions go undetected for months or generate uncorrelatable fragments that delay triage. While detailed logging architecture is
specified in Domain 13, this checklist verifies that the incident response team receives timely, intact, actionable detection signals.

## 2. Scope

**In scope**

- Continuous Security Telemetry Ingestion and Correlation Coverage (`IR-DETECTION-001`)
- Application Security Event Logging and Error Visibility (`IR-DETECTION-002`)
- Synchronized UTC Timestamps and Log Integrity Verification (`IR-DETECTION-003`)
- External Security Reporting and RFC 9116 Intake Channel (`IR-DETECTION-004`)
- Automated Alert Routing, Enrichment, and Queue Deduplication (`IR-DETECTION-005`)
- Threat Intelligence Indicator Matching and Anomaly Hunting (`IR-DETECTION-006`)

**Out of scope**

- Detailed SIEM storage engineering, retention architectures, and baseline log schemas covered in
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md).
- Alert triage, false-positive disposition, and severity classification covered in
  [Incident Triage](incident-triage.md) and [Incident Classification](incident-classification.md).

## 3. Applicability

Controls in this checklist bind across telemetry consumers, SOC operations, and internet-facing applications:

- `IR-DETECTION-001`, `IR-DETECTION-002`, and `IR-DETECTION-003` apply to all production workloads, identity providers, cloud
  accounts, and applications generating security telemetry for incident response.
- `IR-DETECTION-004` applies to all public-facing web applications, APIs, and organizational domains receiving external reports.
- `IR-DETECTION-005` applies to SOC/CSIRT alerting pipelines; `IR-DETECTION-006` applies to mature security operations conducting
  proactive threat intelligence matching and threat hunting.

## 4. Prerequisites

- **Access required:** Read-only access to SIEM/XDR consoles, alert routing rules, NTP/time-sync configurations, application logging
  inventories, and public web server `/.well-known/security.txt` endpoints.
- **Permissions:** Security analyst read-only access to SIEM dashboards, ingestion health monitors, and alert queue configurations.
- **Preparation:** Compile a list of production cloud accounts, identity providers, critical applications, and public domains in scope.
- **Authorisation:** Verification must be performed by, or with written authorization of, the SOC Lead or system owner, and must not
  exceed agreed boundaries.

### Verification safety

- Querying SIEM ingestion health, reading logging configurations, checking NTP offset metrics, and fetching `security.txt` via HTTPS
  GET are passive and safe during normal operations.
- Do not inject synthetic malware payloads or unapproved attack traffic into production networks to test alert firing; verify rule
  logic against historical rule execution logs or run simulated test events only in designated staging environments.

## 5. Security Checklist

### IR-DETECTION-001 Continuous Security Telemetry Ingestion and Correlation Coverage

- **Requirement:** Incident response teams MUST receive continuous, near-real-time security telemetry from all critical asset
  classes (identity providers, endpoints/EDR, network perimeter/DNS, and cloud control-plane audit logs) into a centralized correlation
  platform. Ingestion silence or drop-outs for critical log sources MUST generate operational health alerts.
- **Security Objective:** Eliminate detection blind spots across hybrid infrastructure and detect telemetry pipeline failures before an
  incident occurs.
- **Risk:** Silent log-shipper failures or unmonitored cloud accounts allow adversaries to operate completely unseen during initial
  access and privilege escalation.
- **Applicability:** All production networks, endpoints, identity platforms, and cloud environments.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Compare the authoritative asset and cloud-account inventory against active log sources reporting into the SIEM or XDR platform.
  2. Inspect ingestion latency metrics and confirm critical identity and cloud control-plane sources report within SLA (for example,
     under 5 minutes).
  3. Verify active dead-man-switch or heartbeat monitors exist to alert responders when a critical log source stops transmitting.
  4. Review historical ingestion-health tickets to confirm silent log-shipper failures trigger timely remediation.
- **Expected Result:** Every critical asset class actively streams telemetry within defined latency thresholds, and ingestion drop-out
  alerts are enabled and tested.
- **Evidence:** SIEM source coverage report comparing asset inventory to active feeds, latency dashboards, and source-health alert rules.
- **Remediation:** Onboard missing log sources into the central collector, configure automated dead-man-switch alerts for telemetry
  gaps, and verify ingestion health daily.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.CM-01`, `DE.CM-09`, `DE.AE-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, AU-6, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 8, Control 17 — <https://www.cisecurity.org/controls>

### IR-DETECTION-002 Application Security Event Logging and Error Visibility

- **Requirement:** Production applications and APIs MUST maintain a documented logging inventory and emit structured security events
  for authentication operations, authorization failures, security-control bypass attempts, and unexpected backend or TLS errors,
  without logging raw credentials or payment data. Unhandled exceptions MUST be captured by a last-resort handler without leaking stack
  traces or secrets to callers.
- **Security Objective:** Equip responders with reliable application-layer detection signals to identify account takeover, access
  abuse, and exploitation attempts.
- **Risk:** Missing or unstructured application logs hide exploitation of business logic and APIs, while verbose error responses leak
  internal paths and tokens directly to attackers.
- **Applicability:** All production web applications, microservices, and APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review the application logging inventory documenting events logged per stack layer, formats, destinations, and retention.
  2. Query SIEM logs for sampled applications to confirm authentication outcomes, failed authorizations, validation/anti-automation
     bypass attempts, and unexpected TLS/backend errors are emitted in a parseable common format.
  3. Inspect log sanitization filters to verify passwords, session tokens, and payment details are excluded or masked.
  4. Verify in staging that unhandled error responses return generic client messages while logging full diagnostic context server-side.
- **Expected Result:** Application logging inventories are current, structured security events reach the log processor without
  sensitive credential exposure, and generic client errors preserve internal details.
- **Evidence:** Application logging inventory, SIEM query samples showing structured auth/error events, and staging error-handling test
  results.
- **Remediation:** Instrument missing security events in application middleware, apply credential masking filters, enforce centralized
  exception handlers, and register all log destinations in the inventory.
- **References:** OWASP ASVS v5.0.0-V16.1.1, v5.0.0-V16.2.1, v5.0.0-V16.2.3, v5.0.0-V16.2.4, v5.0.0-V16.2.5, v5.0.0-V16.3.1,
  v5.0.0-V16.3.2, v5.0.0-V16.3.3, v5.0.0-V16.3.4, v5.0.0-V16.5.1, v5.0.0-V16.5.4 — <https://asvs.owasp.org/>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.AE-02`, `DE.CM-09`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### IR-DETECTION-003 Synchronized UTC Timestamps and Log Integrity Verification

- **Requirement:** All hosts, network appliances, cloud services, and application logging pipelines MUST synchronize clocks against
  authoritative time sources and record timestamps in UTC or with an explicit timezone offset. Security logs used for detection MUST
  be protected against unauthorized alteration or deletion.
- **Security Objective:** Enable accurate cross-system event correlation and preserve detection log trustworthiness during active
  intrusions.
- **Risk:** Unsynchronized clocks or local-time ambiguity corrupt attack timelines, while unprotected logs allow attackers to erase
  traces of initial compromise.
- **Applicability:** All monitored servers, network devices, containers, and application logging components.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect NTP/chrony synchronization status and clock skew across sampled infrastructure hosts:

     ```bash
     chronyc tracking
     timedatectl status
     ```

  2. Query recent SIEM events across network, endpoint, and application sources to confirm ISO-8601 UTC timestamps or explicit offsets.
  3. Verify that log collector storage and SIEM indices enforce append-only, role-restricted access preventing local host root users
     from modifying transmitted logs.
- **Expected Result:** All monitored components remain time-synchronized within policy tolerance, emit UTC or offset-aware timestamps,
  and ship logs to tamper-protected storage.
- **Evidence:** Time synchronization command outputs, SIEM timestamp format samples, and IAM/ACL policies restricting log deletion.
- **Remediation:** Configure redundant authenticated NTP/chrony sources across all fleets, standardize log serializers on UTC, and
  enforce write-once or segregated log shipping permissions.
- **References:** OWASP ASVS v5.0.0-V16.2.2, v5.0.0-V16.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.AE-03`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5, AU-8, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-DETECTION-004 External Security Reporting and RFC 9116 Intake Channel

- **Requirement:** Organizations operating public-facing services MUST publish and monitor a standardized external security reporting
  channel, including an RFC 9116 compliant `/.well-known/security.txt` file with valid, unexpired contact details and an intake queue
  monitored by incident response personnel.
- **Security Objective:** Ensure external researchers, customers, and partners can rapidly reach responders when reporting active
  exploitation, leaked credentials, or exposed assets.
- **Risk:** Absent or unmonitored external reporting channels cause urgent breach notifications or vulnerability reports to bounce or
  sit unread while adversaries continue exploiting exposed systems.
- **Applicability:** All public-facing domains, web portals, and external API endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the well-known URI on primary public domains and verify HTTP 200 status and valid `Contact` and `Expires` fields:

     ```bash
     curl -fsSL https://example.org/.well-known/security.txt
     ```

  2. Confirm the `Expires` timestamp is in the future and the listed contact mailbox or portal routes directly into a monitored SOC or
     PSIRT ticketing queue.
  3. Review intake queue logs over the preceding 90 days to verify external reports receive timely acknowledgment.
- **Expected Result:** Valid, unexpired `security.txt` files are served over HTTPS on public domains and route reports into an
  actively monitored incident intake queue.
- **Evidence:** `curl` response capture for `/.well-known/security.txt`, routing configuration, and intake queue acknowledgment metrics.
- **Remediation:** Publish an RFC 9116 `security.txt` file with automated expiration renewal alerts and integrate the contact channel
  with SOC ticketing and alerting workflows.
- **References:** IETF RFC 9116 — <https://www.rfc-editor.org/info/rfc9116>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.AE-02`, `RS.MA-02`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5, IR-6, RA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-DETECTION-005 Automated Alert Routing, Enrichment, and Queue Deduplication

- **Requirement:** High-confidence security detections MUST automatically route to the incident management or ticketing queue with
  contextual enrichment (asset owner, environment criticality, user identity, and recent related alerts) and deduplication logic to
  prevent alert fatigue from masking true incidents.
- **Security Objective:** Accelerate analyst comprehension and prevent high-severity incident signals from being buried in noisy
  duplicate alerts.
- **Risk:** Unenriched or flooding alerts overwhelm responders, causing true-positive intrusion detections to be missed or dismissed
  during high-volume alert storms.
- **Applicability:** SOC/CSIRT alerting pipelines, SIEM correlation engines, and SOAR queues.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM/SOAR alert routing rules to verify automated ticket creation for critical and high-severity detections.
  2. Sample five recent alerts in the incident queue and confirm automated enrichment fields (hostname, owner, asset tier, user role)
     are populated prior to analyst pickup.
  3. Review deduplication or grouping rules to confirm identical repeated triggers within a defined window consolidate into a single
     case with updated hit counts.
- **Expected Result:** Alerts arrive in the response queue enriched with asset and identity context and grouped to prevent redundant
  ticket floods.
- **Evidence:** Alert routing rule definitions, sampled enriched ticket records, and alert-to-incident volume trend metrics.
- **Remediation:** Configure SOAR or SIEM enrichment lookups against CMDB and identity directories, and enable entity-based alert
  deduplication windows.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.AE-04`, `DE.AE-06`, `RS.MA-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-DETECTION-006 Threat Intelligence Indicator Matching and Anomaly Hunting

- **Requirement:** Security operations teams MUST ingest vetted threat intelligence feeds for automated indicator matching against
  current and historical logs, and conduct scheduled hypothesis-driven threat hunting for stealthy adversary behaviors that evade
  signature-based alerts.
- **Security Objective:** Detect advanced persistent threats, novel tooling, and post-exploitation techniques not covered by static
  alert rules.
- **Risk:** Relying solely on signature alerts allows living-off-the-land techniques and newly observed threat actor infrastructure to
  remain undetected inside production networks.
- **Applicability:** Organizations with dedicated SOC/CSIRT staff or managed detection and response (MDR) operations.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect threat intelligence platform (TIP) or SIEM threat-feed connectors to verify automated ingestion and indicator matching
     across DNS, proxy, firewall, and endpoint telemetry.
  2. Confirm retrospective indicator sweeps run against historical logs when high-confidence advisories are published.
  3. Review threat hunting logs from the past two quarters to verify structured hypotheses, executed queries, and documented outcomes.
- **Expected Result:** Automated threat intelligence matching runs continuously including retrospective sweeps, and documented threat
  hunting campaigns occur on a regular cadence.
- **Evidence:** Threat feed ingestion health metrics, retrospective hunt query logs, and quarterly threat hunt summary reports.
- **Remediation:** Integrate curated threat intelligence feeds with automated SIEM lookbacks and establish a monthly or quarterly
  threat hunting cadence mapped to adversary TTPs.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.AE-07`, `DE.CM-09`, `ID.RA-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, SI-4, PM-16 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-DETECTION-001 | Continuous Security Telemetry Ingestion and Correlation Coverage | Required | `NOT-TESTED` | | | | |
| IR-DETECTION-002 | Application Security Event Logging and Error Visibility | Required | `NOT-TESTED` | | | | |
| IR-DETECTION-003 | Synchronized UTC Timestamps and Log Integrity Verification | Required | `NOT-TESTED` | | | | |
| IR-DETECTION-004 | External Security Reporting and RFC 9116 Intake Channel | Required | `NOT-TESTED` | | | | |
| IR-DETECTION-005 | Automated Alert Routing, Enrichment, and Queue Deduplication | Recommended | `NOT-TESTED` | | | | |
| IR-DETECTION-006 | Threat Intelligence Indicator Matching and Anomaly Hunting | Advanced | `NOT-TESTED` | | | | |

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
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- IETF RFC 9116 A File Format to Aid in Security Vulnerability Disclosure (RFC 9116) —
  <https://www.rfc-editor.org/info/rfc9116> — IETF Trust Legal Provisions
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
