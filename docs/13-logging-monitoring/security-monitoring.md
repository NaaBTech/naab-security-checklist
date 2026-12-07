# Security Monitoring Checklist

## Metadata

- **Checklist ID:** LOG-MONITORING
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SOC operations, cloud and on-premises estates, network perimeters, endpoints, and identity infrastructure
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Collecting logs without continuous monitoring creates a compliance illusion: security telemetry accumulates silently in storage while active
compromises go unnoticed for weeks or months. Effective security monitoring requires complete coverage across endpoints, network flows, and
cloud control planes, continuous verification that log sources remain alive, disciplined operational review of high-risk logs, threat
intelligence enrichment, and regular asset-inventory reconciliation.

This checklist specifies controls for continuous telemetry visibility, domain coverage, log-source heartbeat monitoring, scheduled log
review, threat-intel enrichment, and asset reconciliation. It aligns with NIST CSF 2.0 DE.CM, NIST SP 800-53 Rev. 5 AU-6 and SI-4, NIST SP
800-61 Rev. 3, and OWASP Top 10:2025 A09.

## 2. Scope

**In scope**

- Continuous Telemetry Visibility Across Critical Assets (`LOG-MONITORING-001`)
- Endpoint Network and Cloud Control Plane Coverage (`LOG-MONITORING-002`)
- Automated Log Source Silence and Heartbeat Detection (`LOG-MONITORING-003`)
- Scheduled Operational Review of High-Risk Security Logs (`LOG-MONITORING-004`)
- Threat Intelligence Feed Enrichment During Ingestion (`LOG-MONITORING-005`)
- Asset Inventory Reconciliation Against Active Log Sources (`LOG-MONITORING-006`)

**Out of scope**

- Detailed SIEM cluster tuning and index sizing (see [SIEM Configuration](siem-configuration.md)).
- Detection rule authoring, testing, and attack replay (see [Detection Engineering](detection-engineering.md)).
- Incident containment and eradication procedures (see [15 · Incident Response](../15-incident-response/index.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All SOC and security monitoring operations covering production applications, cloud tenants, corporate networks, and endpoints.
- All critical infrastructure tiers, identity providers, perimeter gateways, and workload fleets.
- Organizations utilizing threat intelligence feeds or managing dynamic cloud/container asset inventories.

## 4. Prerequisites

- **Access required:** Read-only access to SOC monitoring dashboards, asset inventory/CMDB exports, SIEM log-source health monitors, threat
  intelligence integration configs, and operational review logs.
- **Permissions:** Security auditor read permissions across SIEM, EDR/NDR consoles, cloud monitoring planes, and CMDB tools.
- **Preparation:** Obtain the current critical asset list (Tier-0 identity, internet-facing services, sensitive data stores) and monitoring
  shift/review schedule.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- All checks in this checklist inspect configurations, dashboards, inventory reconciliations, and historical review records passively
  and are
  safe in production.

## 5. Security Checklist

### LOG-MONITORING-001 Continuous Telemetry Visibility Across Critical Assets

- **Requirement:** Organizations MUST maintain 24/7 continuous security monitoring across all Tier-0 identity systems, internet-facing
  services, crown-jewel data stores, and production infrastructure, with documented coverage SLAs and after-hours escalation paths.
- **Security Objective:** Detect malicious activity promptly regardless of time of day, holiday windows, or regional operating hours.
- **Risk:** Adversaries deliberately stage ransomware and data exfiltration outside business hours when unstaffed monitoring queues leave
  critical alerts unacknowledged for days.
- **Applicability:** All production environments, critical business systems, and internet-exposed assets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the SOC monitoring operating model, shift roster, or managed detection provider contract confirming 24/7 coverage of critical
     assets.
  2. Inspect after-hours escalation logs and on-call paging tests from the last 90 days.
  3. Verify mean time to acknowledge (MTTA) for critical alerts meets documented operational targets across business and off-hours.
- **Expected Result:** Continuous 24/7 monitoring coverage and verified escalation workflows exist for all critical assets without off-hours
  blind windows.
- **Evidence:** SOC coverage schedule/MSSP SLA excerpt, paging escalation logs, and 90-day MTTA metrics report.
- **Remediation:** Establish 24/7 SOC or automated on-call rotation for high-severity alerts covering all Tier-0 and internet-facing assets,
  and test escalation paging monthly.
- **References:** NIST CSF 2.0, DE.CM-01, DE.CM-09 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, DE.CM — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### LOG-MONITORING-002 Endpoint Network and Cloud Control Plane Coverage

- **Requirement:** Security monitoring MUST ingest telemetry from all three foundational planes—endpoint/host process and EDR events,
  network perimeter/DNS/flow telemetry, and cloud/SaaS control-plane audit logs—so lateral movement across layers cannot evade visibility.
- **Security Objective:** Eliminate single-plane blind spots across host execution, network traversal, and cloud API operations.
- **Risk:** Monitoring only network perimeters misses encrypted host-to-host lateral movement and cloud API abuse, while endpoint-only
  monitoring misses unmanaged IoT, rogue VMs, and DNS C2 channels.
- **Applicability:** All enterprise, hybrid, and cloud-native environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the SIEM data-source catalog to verify active ingestion across EDR/host logs, DNS/firewall/flow logs, and cloud/IdP audit logs.
  2. Check event volume over the past 24 hours for each telemetry plane across production environments.

     ```bash
     curl -s -X GET "https://siem.example.internal/api/v1/sources/summary?window=24h" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

  3. Confirm no production VPC, cluster, or subnet lacks network flow and control-plane telemetry.
- **Expected Result:** Active, non-zero telemetry flows continuously from endpoint, network/DNS, and cloud/IdP planes into central
  monitoring.
- **Evidence:** SIEM source-plane summary output and cloud VPC flow / DNS / EDR coverage report.
- **Remediation:** Enable missing VPC flow logs, DNS query logging, EDR agent telemetry, or SaaS audit connectors and onboard them into the
  SIEM ingestion pipeline.
- **References:** NIST CSF 2.0, DE.CM-01, DE.CM-06 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.2 — <https://www.cisecurity.org/controls>

### LOG-MONITORING-003 Automated Log Source Silence and Heartbeat Detection

- **Requirement:** The monitoring platform MUST continuously track expected event arrival rates and heartbeat signals per registered log
  source, alerting operations automatically if any critical source stops transmitting beyond its configured threshold (e.g., 15–60 minutes
  for Tier-0 sources).
- **Security Objective:** Detect broken forwarders, revoked API tokens, or attacker-disabled agents before prolonged telemetry blackouts
  occur.
- **Risk:** Silent log source dropouts often remain undiscovered until an incident occurs and investigators realize the affected host
  stopped
  logging months earlier.
- **Applicability:** All registered production log sources, cloud connectors, and network sensors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM log-source health or silent-host monitoring rules.
  2. Verify distinct thresholds exist for high-volume Tier-0 sources (IdP, firewalls, CloudTrail, domain controllers) versus low-volume
     hosts.
  3. Review recent silent-source alerts and confirm operations resolved or decommissioned flagged hosts cleanly.
- **Expected Result:** Automated silence/heartbeat monitors cover all registered sources and generate actionable operational tickets upon
  dropout.
- **Evidence:** Silent-source monitor rule definitions, threshold table, and sample resolved dropout ticket.
- **Remediation:** Deploy scheduled SIEM source-liveness queries comparing last-seen timestamps against expected reporting intervals, and
  link alerts to platform support workflows.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

### LOG-MONITORING-004 Scheduled Operational Review of High-Risk Security Logs

- **Requirement:** Security personnel MUST conduct and document periodic reviews of high-risk audit records—including break-glass account
  usage, failed privileged escalations, SIEM access logs, and anomaly summaries—even when automated alerts did not trigger.
- **Security Objective:** Catch low-and-slow threats, subtle configuration drift, and blind spots missed by automated detection signatures.
- **Risk:** Relying exclusively on automated alerts allows stealthy adversaries using legitimate administrative tools or living-off-the-land
  techniques below alert thresholds to persist undetected.
- **Applicability:** All security operations teams and system owners managing high-risk or regulated environments.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the SOC or security engineering operational review calendar and standard review checklist.
  2. Examine completed review tickets or sign-off logs from the last three scheduled review cycles (weekly/monthly).
  3. Verify each review covered break-glass logins, privilege changes, silent sources, and SIEM administrative actions, with follow-up items
     tracked to closure.
- **Expected Result:** Documented, recurring log reviews occur on schedule with recorded analyst sign-off and tracked remediation findings.
- **Evidence:** Completed log-review tickets or audit sign-off records for the past three cycles.
- **Remediation:** Institute a weekly or bi-weekly documented review cadence for high-risk audit reports and track findings in the security
  ticketing queue.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.11 — <https://www.cisecurity.org/controls>

### LOG-MONITORING-005 Threat Intelligence Feed Enrichment During Ingestion

- **Requirement:** Monitoring pipelines MUST enrich incoming network, DNS, and authentication telemetry with curated threat intelligence
  indicators (known malicious IPs, C2 domains, Tor exit nodes, and file hashes) with defined indicator aging and false-positive vetting.
- **Security Objective:** Accelerate recognition of known-bad infrastructure and compromised hosts during triage and automated detection.
- **Risk:** Without automated threat-intel matching and indicator aging, analysts overlook connections to known command-and-control
  servers or
  drown in stale IP-reputation false positives.
- **Applicability:** All SIEM ingestion pipelines, NDR/DNS monitoring layers, and SOC triage workflows.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect threat intelligence feed integrations (STIX/TAXII, MISP, commercial feeds) and indicator TTL/expiration rules.
  2. Query recent enrichment lookup failures or feed-sync timestamps to verify feeds updated within the last 24 hours.
  3. Confirm threat-intel matches include indicator source, confidence score, and first/last-seen context in enriched events.
- **Expected Result:** Curated threat-intel feeds synchronize within 24 hours, expire stale IOCs automatically, and enrich matching security
  events with confidence context.
- **Evidence:** Feed synchronization status output, IOC aging configuration, and sample enriched SIEM event.
- **Remediation:** Configure automated STIX/TAXII or threat-intel lookup tables with strict TTL decay policies and exclude unvetted
  low-trust
  feeds from high-severity paging.
- **References:** NIST SP 800-61 Rev. 3, DE.AE, ID.RA — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST CSF 2.0, DE.AE-07 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, PM-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-MONITORING-006 Asset Inventory Reconciliation Against Active Log Sources

- **Requirement:** Organizations MUST reconcile their authoritative asset and cloud account inventory against active SIEM log sources at
  least monthly, creating remediation tickets for any active host, cluster, or cloud account missing expected telemetry agents or
  connectors.
- **Security Objective:** Close visibility gaps created by shadow IT, newly provisioned cloud accounts, or failed deployment images.
- **Risk:** Unmonitored hosts and newly created cloud accounts become blind-spot beachheads where attackers operate without generating any
  telemetry in the SIEM.
- **Applicability:** All dynamic cloud environments, Kubernetes clusters, virtual machine fleets, and corporate endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run or inspect the automated reconciliation report comparing active CMDB/cloud inventory assets against hosts reporting logs in the
     past 24 hours.

     ```bash
     python3 scripts/reconcile_log_sources.py --inventory cmdb-export.json --siem-sources active-sources.json
     ```

  2. Review the percentage of active production assets transmitting required logs and inspect tickets opened for unmonitored outliers.
  3. Verify newly provisioned cloud accounts automatically inherit log-collection baselines via landing-zone policies.
- **Expected Result:** Monthly (or continuous) inventory reconciliation achieves full coverage of active production assets, with exceptions
  tracked to remediation.
- **Evidence:** Latest CMDB-to-SIEM reconciliation report and remediation tickets for any uncovered assets.
- **Remediation:** Automate continuous asset-to-SIEM reconciliation jobs, embed log forwarders in golden images/IaC modules, and enforce
  cloud landing-zone diagnostic policies.
- **References:** NIST CSF 2.0, ID.AM-01, DE.CM-01 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, CM-8, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-MONITORING-001 | Continuous Telemetry Visibility Across Critical Assets | Required | `NOT-TESTED` | | | | |
| LOG-MONITORING-002 | Endpoint Network and Cloud Control Plane Coverage | Required | `NOT-TESTED` | | | | |
| LOG-MONITORING-003 | Automated Log Source Silence and Heartbeat Detection | Required | `NOT-TESTED` | | | | |
| LOG-MONITORING-004 | Scheduled Operational Review of High-Risk Security Logs | Recommended | `NOT-TESTED` | | | | |
| LOG-MONITORING-005 | Threat Intelligence Feed Enrichment During Ingestion | Recommended | `NOT-TESTED` | | | | |
| LOG-MONITORING-006 | Asset Inventory Reconciliation Against Active Log Sources | Required | `NOT-TESTED` | | | | |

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

- NIST Cybersecurity Framework (CSF) 2.0, ID.AM, DE.CM, DE.AE — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-2, AU-5, AU-6, CM-8, PM-16, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 (2025), A09 Security Logging and Alerting Failures — <https://top10.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
