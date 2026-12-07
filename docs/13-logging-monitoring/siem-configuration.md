# SIEM Configuration Checklist

## Metadata

- **Checklist ID:** LOG-SIEM
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Self-hosted and cloud-managed SIEM clusters, log analytics engines, and SOAR integration hubs
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The Security Information and Event Management (SIEM) platform serves as the analytical core of security operations. Misconfigured parsers,
single-node failure points, unpartitioned indices, unversioned platform configurations, unguarded ingestion quotas, or stale integration
credentials degrade detection reliability and threaten availability during high-volume security incidents.

This checklist specifies verifiable controls for SIEM cluster high availability, parser and Common Information Model (CIM) accuracy, index
partitioning and query performance, configuration backup and change control, ingestion quota safeguards, and integration credential hygiene.
It aligns with NIST SP 800-53 Rev. 5 AU-4, CM-3, CP-9, IA-5, and SI-4, NIST SP 800-92, and OWASP ASVS v5.0.0 V16.2.4.

## 2. Scope

**In scope**

- SIEM Platform High Availability and Cluster Redundancy (`LOG-SIEM-001`)
- Parser Accuracy and Common Information Model Mapping (`LOG-SIEM-002`)
- Index Partitioning and Query Performance Governance (`LOG-SIEM-003`)
- SIEM Configuration Backup and Infrastructure Change Control (`LOG-SIEM-004`)
- Ingestion Quota Management and Burst Throttling Safeguards (`LOG-SIEM-005`)
- External Integration Credential Rotation and Mutual TLS (`LOG-SIEM-006`)

**Out of scope**

- Transport security and log collector pipeline design (see [Centralized Logging](centralized-logging.md)).
- Detection rule logic, correlation rules, and alert triage (see [Detection Engineering](detection-engineering.md),
  [Security Event Correlation](security-event-correlation.md), and [Alert Management](alert-management.md)).
- RBAC and query auditing for SIEM users (see [Log Access Control](log-access-control.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All enterprise SIEM deployments (Elasticsearch/OpenSearch Security, Splunk, Microsoft Sentinel, QRadar, Chronicle/SecOps, or equivalent).
- All SIEM ingestion nodes, indexers, search heads, and external connector services.
- Both self-managed clusters (all controls) and SaaS/cloud-managed SIEMs (specifically parser mapping, configuration backup, quota, and
  connector credential controls).

## 4. Prerequisites

- **Access required:** Read-only administrative access to SIEM cluster health APIs, index templates, parser mappings, configuration Git
  repositories, ingestion usage dashboards, and connector secret configurations.
- **Permissions:** SIEM platform auditor / read-only administrator role.
- **Preparation:** Obtain the SIEM architecture diagram, daily EPS/GB ingestion baseline, and parser schema specification.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting cluster health, shard allocation, index mappings, backup logs, and connector configs is passive and safe in production.
- Failover drills, heavy synthetic ingestion bursts, or credential rotation tests MUST be run only in staging or during an approved
  maintenance window.

## 5. Security Checklist

### LOG-SIEM-001 SIEM Platform High Availability and Cluster Redundancy

- **Requirement:** Self-managed SIEM indexer, storage, and search tiers MUST be deployed across redundant fault domains (multiple nodes and
  availability zones) with automated failover, quorum enforcement, and index replication enabled so single-node or single-zone failures do
  not halt ingestion or search.
- **Security Objective:** Maintain uninterrupted detection, alerting, and log ingestion during hardware failures or rolling maintenance.
- **Risk:** Single-node SIEM components or un-replicated shards create single points of failure that blind the SOC during infrastructure
  outages or targeted availability attacks.
- **Applicability:** All self-hosted SIEM clusters and dedicated log-analytics platforms (N/A with justification for vendor-managed SaaS
  SIEMs where SLA is verified contractually).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query SIEM cluster health, node topology, and shard replication settings.

     ```bash
     curl -s -X GET "https://siem.example.internal/_cluster/health?pretty" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

  2. Verify cluster status is `green`, `number_of_replicas >= 1` on security indices, and master/coordinator nodes span three fault domains.
  3. Review results of the latest cluster failover or rolling-upgrade availability test.
- **Expected Result:** Cluster health is green with active replicas distributed across fault domains, and recent failover tests
  confirmed zero
  ingestion downtime.
- **Evidence:** Cluster health JSON output, shard allocation settings, and latest availability test summary.
- **Remediation:** Deploy multi-AZ master/indexer nodes with `number_of_replicas >= 1`, configure quorum settings to prevent
  split-brain, and
  schedule periodic failover exercises.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-4, CP-10, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-SIEM-002 Parser Accuracy and Common Information Model Mapping

- **Requirement:** Every SIEM log source MUST map fields consistently into a documented Common Information Model (such as ECS, OCSF, or
  vendor CIM), preserving raw original messages alongside normalized fields and validating parser accuracy whenever source formats change.
- **Security Objective:** Ensure cross-platform correlation rules and threat queries work uniformly regardless of vendor log syntax.
- **Risk:** Broken or inconsistent field mappings (for example, swapping `source.ip` and `destination.ip` or dropping `user.name`) silently
  invalidate detection rules across entire product lines.
- **Applicability:** All SIEM parsers, ingest pipelines, and log normalization transforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM ingest pipelines and field mapping templates for key security sources (IdP, firewall, EDR, cloud audit, web proxy).
  2. Query sampled events across each source type to verify normalized canonical fields (`@timestamp`, `event.action`, `event.outcome`,
     `source.ip`, `user.name`) and `event.original` / raw payload are populated accurately.
  3. Confirm automated parser regression tests run before deploying parser updates.
- **Expected Result:** Canonical CIM fields and raw payloads are accurately populated across sampled sources, and parser updates pass schema
  regression checks.
- **Evidence:** Sample normalized SIEM event exports across five source types and parser test suite output.
- **Remediation:** Standardize parsers on a single canonical schema (ECS/OCSF), retain raw event fields, and enforce unit test fixtures for
  every parser change.
- **References:** OWASP ASVS v5.0.0, V16.2.4 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-SIEM-003 Index Partitioning and Query Performance Governance

- **Requirement:** SIEM indices MUST be partitioned by log category, sensitivity tier, and time/size rollover bounds with tuned shard sizing
  and query timeout/resource guards so runaway historical searches cannot starve scheduled detection rules.
- **Security Objective:** Guarantee deterministic query latency for real-time correlation rules and analyst triage under heavy search load.
- **Risk:** Oversharded or unpartitioned indices cause memory exhaustion and query timeouts, delaying scheduled SIEM detection runs beyond
  alerting SLAs.
- **Applicability:** All SIEM indexers, data lakes, and analytics workspaces.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect index templates and rollover policies to confirm time/size-based rollover (e.g., 30–50 GB per shard) and logical index
     separation by source class.
  2. Review scheduled detection rule execution logs over the past 7 days for skipped runs, search timeouts, or concurrency queue delays.

     ```bash
     curl -s -X GET "https://siem.example.internal/_cat/shards?v&s=store:desc" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}" | head -n 25
     ```

  3. Verify search workload isolation or query timeout guardrails protect scheduled rule execution from ad-hoc user queries.
- **Expected Result:** Shard sizes remain within platform guidelines, scheduled rules complete within target windows without skips, and
  ad-hoc searches cannot starve detection engines.
- **Evidence:** Index template settings, shard sizing output, and 7-day rule execution timing report.
- **Remediation:** Adjust rollover sizes and shard counts, isolate ad-hoc search pools from scheduled alerting tiers, and enforce search
  concurrency and timeout limits.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-4, SC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-SIEM-004 SIEM Configuration Backup and Infrastructure Change Control

- **Requirement:** SIEM platform configurations—including index templates, parsers, dashboards, alert connectors, RBAC roles, and system
  settings—MUST be stored under version control or backed up daily to immutable off-cluster storage under formal change management.
- **Security Objective:** Enable rapid deterministic recovery of SIEM analytics capabilities after misconfiguration or cluster failure.
- **Risk:** Without versioned configuration backups, an accidental parser edit or cluster outage forces weeks of manual rebuilding while
  detections remain blind.
- **Applicability:** All self-hosted and cloud-managed SIEM deployments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the SIEM configuration-as-code repository or automated daily configuration snapshot logs.
  2. Verify recent SIEM schema, parser, and RBAC changes trace to peer-reviewed pull requests or approved change tickets.
  3. Confirm configuration backups are encrypted, stored off-cluster, and periodically verified for restore completeness.
- **Expected Result:** SIEM settings and analytics artifacts are version-controlled, changes undergo peer review, and off-cluster backups
  complete daily.
- **Evidence:** Git commit/PR history for SIEM configs and recent off-cluster configuration snapshot verification logs.
- **Remediation:** Export SIEM configurations into GitOps pipelines (Terraform, Ansible, or native SIEM API sync) and schedule encrypted
  off-cluster configuration backups.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, CM-3, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.DS-11 — <https://www.nist.gov/cyberframework>

### LOG-SIEM-005 Ingestion Quota Management and Burst Throttling Safeguards

- **Requirement:** SIEM workspaces MUST enforce ingestion burst monitoring, per-source volume anomaly alerts, and prioritized quota headroom
  so noisy non-security telemetry cannot exhaust daily license or ingestion caps and drop Tier-0 security logs.
- **Security Objective:** Protect critical authentication and audit streams from starvation during volumetric traffic spikes or log loops.
- **Risk:** A misconfigured debug loop or DDoS flood on web access logs can consume daily SIEM quotas in hours, causing hard ingestion
  caps to
  drop critical identity and endpoint security events.
- **Applicability:** All metered or rate-limited SIEM workspaces and log ingestion tiers.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review daily SIEM ingestion quota settings, soft warning thresholds (e.g., 80% daily cap), and per-source rate limits.
  2. Verify Tier-0 security logs (IdP, cloud audit, EDR, firewall) reside on prioritized pipelines or are exempted from non-critical
     throttling.
  3. Inspect the past 90 days of ingestion usage metrics to confirm no unplanned quota exhaustion or silent throttling occurred.
- **Expected Result:** Ingestion volume alerts warn ahead of license/quota limits, and non-critical debug floods cannot drop Tier-0 security
  telemetry.
- **Evidence:** Quota configuration export, ingestion spike alert rules, and 90-day daily ingestion utilization chart.
- **Remediation:** Separate verbose application debug logs from Tier-0 security indices, configure per-source volume anomaly alerts, and
  enforce burst throttling only on low-priority streams.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-4, AU-5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-SIEM-006 External Integration Credential Rotation and Mutual TLS

- **Requirement:** All API keys, service principals, OAuth client secrets, and certificates used by the SIEM to pull SaaS logs or push
  alerts
  to SOAR/ticketing systems MUST follow least-privilege scoping, enforce TLS 1.2/1.3 verification, and be rotated on a defined schedule or
  via short-lived federated credentials.
- **Security Objective:** Prevent compromise of external log connectors from exposing SIEM workspaces or granting lateral access into SaaS
  tenants.
- **Risk:** Long-lived over-privileged SIEM connector credentials become high-value targets for attackers seeking read access across cloud,
  identity, and ticketing environments.
- **Applicability:** All SIEM log pullers, webhook/SOAR integrations, and external threat-intel connectors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inventory all external connector secrets, service accounts, and client certificates configured in the SIEM platform.
  2. Check secret age and rotation timestamps in the secrets manager or cloud IAM console, confirming compliance with the rotation policy.
  3. Verify connector permissions are scoped strictly to read-only log endpoints (or write-only alert endpoints) with TLS certificate
     validation enabled.
- **Expected Result:** All SIEM integration credentials are least-privilege, encrypted in a secrets vault, verified over TLS, and within
  approved rotation age.
- **Evidence:** Connector credential inventory with last-rotated dates and IAM scope review extracts.
- **Remediation:** Migrate static SIEM connector keys to workload identity federation or vault-managed rotating secrets, remove excess IAM
  scopes, and enable strict TLS verification.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, IA-5, AC-6, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-SIEM-001 | SIEM Platform High Availability and Cluster Redundancy | Required | `NOT-TESTED` | | | | |
| LOG-SIEM-002 | Parser Accuracy and Common Information Model Mapping | Required | `NOT-TESTED` | | | | |
| LOG-SIEM-003 | Index Partitioning and Query Performance Governance | Recommended | `NOT-TESTED` | | | | |
| LOG-SIEM-004 | SIEM Configuration Backup and Infrastructure Change Control | Required | `NOT-TESTED` | | | | |
| LOG-SIEM-005 | Ingestion Quota Management and Burst Throttling Safeguards | Recommended | `NOT-TESTED` | | | | |
| LOG-SIEM-006 | External Integration Credential Rotation and Mutual TLS | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Rev. 5 (Release 5.2.0), AC-6, AU-3, AU-4, AU-5, CM-3, CP-9, CP-10, IA-5, SC-5, SC-6, SC-8, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (CSF) 2.0, PR.DS — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
