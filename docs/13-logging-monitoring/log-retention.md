# Log Retention Checklist

## Metadata

- **Checklist ID:** LOG-RETENTION
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SIEM indices, cloud object-storage archives, cold/glacier log vaults, and compliance data stores
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Security investigations routinely uncover intrusions months after initial compromise, yet organizations frequently lose critical historical
evidence to aggressive log rotation, undersized retention tiers, or unverified cold archives that cannot be rehydrated under incident
pressure. Conversely, retaining logs indefinitely without scheduled disposal violates privacy minimization obligations and inflates storage
risk.

This checklist establishes verifiable controls for tiered hot/warm/cold retention policies, minimum retention durations, legal hold
preservation, archive restoration testing, verifiable post-retention disposal, and storage capacity forecasting. It aligns with NIST SP
800-53
Rev. 5 AU-11 and AU-4, NIST SP 800-92, and OWASP ASVS v5.0.0 V16.1.1.

## 2. Scope

**In scope**

- Tiered Hot Warm and Cold Retention Policy Alignment (`LOG-RETENTION-001`)
- Regulatory and Incident Investigation Retention Minimums (`LOG-RETENTION-002`)
- Legal Hold Preservation and Automated Purge Suspension (`LOG-RETENTION-003`)
- Archived Log Restoration and Search Rehydration Testing (`LOG-RETENTION-004`)
- Cryptographic Erasure and Verifiable Retention Expiry Disposal (`LOG-RETENTION-005`)
- Storage Capacity Forecasting and Overwrite Prevention (`LOG-RETENTION-006`)

**Out of scope**

- Immutability locks and cryptographic tamper evidence (see [Log Integrity](log-integrity.md)).
- Backup and disaster recovery of operational databases (see [14 · Backup & Disaster Recovery](../14-backup-disaster-recovery/index.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All centralized SIEM indices, log archive buckets, and local host rotation configs (`logrotate`, journald, event logs).
- All regulated environments (PCI DSS, HIPAA, SOX, GDPR, ISO/IEC 27001) and incident-response evidence repositories.
- All organizations subject to litigation holds, regulatory investigations, or contractual retention mandates.

## 4. Prerequisites

- **Access required:** Read-only access to data retention policies, SIEM Index Lifecycle Management (ILM) settings, cloud bucket lifecycle
  rules, and KMS encryption key metadata.
- **Permissions:** Auditor read permissions on SIEM cluster management, cloud storage lifecycle policies, and legal-hold workflows.
- **Preparation:** Obtain the approved records retention schedule and regulatory obligation matrix prior to verification.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Reviewing ILM policies, bucket lifecycle JSON, capacity metrics, and past restore test reports is passive and safe in production.
- Executing an archive rehydration drill MUST target a dedicated restoration namespace or sandbox cluster so production query capacity is
  not degraded.

## 5. Security Checklist

### LOG-RETENTION-001 Tiered Hot Warm and Cold Retention Policy Alignment

- **Requirement:** Organizations MUST define and enforce a documented tiered retention policy specifying hot (immediately searchable), warm,
  and cold/archived durations for each log class in the logging inventory, implemented via automated lifecycle management rules.
- **Security Objective:** Balance rapid SOC query performance for active investigations against cost-effective long-term historical
  preservation.
- **Risk:** Ad-hoc or unconfigured lifecycle rules either purge recent security logs prematurely due to disk limits or leave retention gaps
  between SIEM index eviction and archive ingestion.
- **Applicability:** All SIEM platforms, cloud log routers, and centralized log archive tiers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Compare the approved logging inventory retention schedule against SIEM ILM policies and cloud storage lifecycle JSON rules.
  2. Query active SIEM index lifecycle configurations to confirm hot, warm, cold, and delete phases match documented durations with zero
     gaps between tier transitions.

     ```bash
     curl -s -X GET "https://siem.example.internal/_ilm/policy/security-logs-policy?pretty" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

  3. Verify that logs transition to cold archive storage before deletion from hot/warm SIEM indices.
- **Expected Result:** Automated ILM and storage lifecycle rules match the documented tiered retention matrix with continuous coverage
  across
  all log classes.
- **Evidence:** Approved retention policy matrix and exported SIEM ILM / cloud lifecycle configuration files.
- **Remediation:** Codify automated ILM and storage lifecycle transitions for every log class, ensuring archive copy completion is verified
  prior to hot-tier index deletion.
- **References:** NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>

### LOG-RETENTION-002 Regulatory and Incident Investigation Retention Minimums

- **Requirement:** Security and audit logs MUST be retained for at least the longest applicable duration mandated by regulatory,
  contractual,
  or forensic dwell-time requirements (commonly a minimum of 90 days in immediately queryable storage and 12 months in total archive, or
  longer where regulated).
- **Security Objective:** Guarantee historical telemetry remains available across typical attacker dwell times and statutory audit windows.
- **Risk:** Short retention windows leave incident responders unable to determine initial access vectors, lateral movement scope, or
  compliance posture during post-breach inquiries.
- **Applicability:** All production security, authentication, network, and cloud control-plane audit logs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review legal, regulatory, and contractual retention requirements applicable to the organization and map each log category to its
     required minimum period.
  2. Query the oldest available security log timestamp in both the live SIEM hot/warm tier and the cold archive bucket.
  3. Confirm actual retained data spans at least the required minimum duration (or since system commissioning if newer).
- **Expected Result:** Both live searchable tiers and cold archives retain telemetry for at least the required regulatory and investigative
  minimums.
- **Evidence:** Retention compliance matrix and query/listing timestamps demonstrating earliest retained records in hot and cold tiers.
- **Remediation:** Extend SIEM ILM and archive lifecycle retention windows to satisfy the strictest applicable regulatory or forensic
  baseline, and expand storage allocations accordingly.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, RS.AN — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.3 — <https://www.cisecurity.org/controls>

### LOG-RETENTION-003 Legal Hold Preservation and Automated Purge Suspension

- **Requirement:** Log storage platforms MUST support placing explicit legal or incident holds on targeted date ranges, accounts, or indices
  that immediately suspend automated lifecycle expiration and object deletion until formally released by legal and security leadership.
- **Security Objective:** Prevent routine retention expiry jobs from destroying evidence relevant to active security incidents or
  litigation.
- **Risk:** Automated ILM purge jobs running during a multi-month investigation or legal dispute can permanently erase critical log ranges
  while teams are still analyzing them.
- **Applicability:** All centralized SIEM clusters and long-term log archive repositories.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect legal-hold procedures and technical hold mechanisms (e.g., S3 Object Lock Legal Hold, Azure Blob Legal Hold, SIEM snapshot
     locking).
  2. Verify documented authorization workflows for placing and lifting holds require dual approval from Legal and Security.
  3. Inspect a test or historical hold record to confirm automated lifecycle deletion skips held objects even past nominal expiry age.
- **Expected Result:** Technical legal-hold controls exist, override automated expiration rules cleanly, and require formal dual-party
  authorization to release.
- **Evidence:** Legal hold SOP, storage hold configuration excerpt, and audit log of hold placement/verification.
- **Remediation:** Enable object-level legal hold capabilities on archive storage, document the incident-to-hold trigger checklist, and
  train
  SOC leads to place holds at incident declaration.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-11, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, RS.AN — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### LOG-RETENTION-004 Archived Log Restoration and Search Rehydration Testing

- **Requirement:** Organizations MUST test restoration and SIEM rehydration of cold-archived logs at least semi-annually to verify archive
  readability, schema compatibility, decryption key availability, and restoration time within incident response targets.
- **Security Objective:** Confirm archived logs are practically usable during real investigations rather than unreadable cold blobs.
- **Risk:** Untested archives frequently fail during incidents due to rotated or deleted KMS keys, deprecated compression/schema formats, or
  unacceptable multi-day restore latencies.
- **Applicability:** All systems relying on cold/glacier object archives or offline snapshots to meet long-term retention requirements.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review archive restoration test logs from the past 12 months.
  2. Verify at least one recent test restored a representative historical date slice (e.g., 6-12 months old) into a dedicated sandbox search
     tier.
  3. Confirm restored events parsed accurately with timestamps, fields, and decryption intact, and measured time-to-query met SLA.
- **Expected Result:** Semi-annual rehydration drills succeed cleanly, confirming historical schema readability, key availability, and
  acceptable restore duration.
- **Evidence:** Signed restore test reports, sandbox query screenshots/outputs, and measured rehydration timing records.
- **Remediation:** Schedule recurring semi-annual cold-log rehydration drills, maintain archived parser/schema mappings alongside data, and
  preserve historical decryption key access under strict audit.
- **References:** NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-11, CP-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-RETENTION-005 Cryptographic Erasure and Verifiable Retention Expiry Disposal

- **Requirement:** Once logs exceed both their retention period and any active holds, expired records MUST be deterministically purged via
  automated lifecycle deletion or cryptographic key destruction (crypto-shredding) with deletion events recorded in the platform audit log.
- **Security Objective:** Satisfy data minimization and privacy retention limits without leaving orphaned copies in snapshots or replicas.
- **Risk:** Retaining personal identifiers and session metadata indefinitely beyond legal requirements increases breach blast radius and
  violates privacy regulations.
- **Applicability:** All log archives containing personal data, IP addresses, user identifiers, or regulated telemetry.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automated purge configurations, replica bucket lifecycle rules, and snapshot expiration settings across all storage tiers.
  2. Query the archive storage audit log for automated lifecycle expiration events to confirm expired partitions are actually removed.
  3. Verify no orphaned unmanaged copies remain outside the primary lifecycle-governed archive.
- **Expected Result:** Expired log partitions and backups are systematically purged on schedule unless held, and purge actions generate
  verifiable platform audit records.
- **Evidence:** Lifecycle expiration audit entries and storage inventory confirming synchronized expiry across primary and replica tiers.
- **Remediation:** Align snapshot and cross-region replica expiration rules with primary retention limits and enable audit logging on
  lifecycle deletion actions.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-11, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>

### LOG-RETENTION-006 Storage Capacity Forecasting and Overwrite Prevention

- **Requirement:** Log storage infrastructure MUST track daily ingestion growth rates, enforce storage utilization alerts (warning at
  75% and
  critical at 85%), and prevent silent circular overwrite of unarchived security records.
- **Security Objective:** Ensure unexpected log volume surges do not exhaust disk pools or force premature eviction of active security logs.
- **Risk:** Sudden verbose logging, attack traffic floods, or misconfigured debug levels can fill SIEM storage within hours and overwrite
  recent forensic data before archival completes.
- **Applicability:** All on-premises SIEM clusters, local syslog relays, and fixed-quota log storage nodes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM cluster disk/storage monitoring alerts and daily ingestion volume trend reports.
  2. Verify the SIEM storage _alert_ thresholds (targeted at <= 75% and <= 85% utilisation) in the monitoring/alerting
     configuration — separately from the cluster disk watermarks (`watermark.low`, `watermark.high`, `flood_stage`),
     which are shard-allocation and read-only thresholds (defaults 85%/90%/95%), not SOC alert thresholds. Lowering
     `flood_stage` to an alert level would trip indices read-only; do not conflate the two.

     ```bash
     curl -s -X GET "https://siem.example.internal/_cluster/settings?include_defaults=true&pretty" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}" | jq '.defaults.cluster.routing.allocation.disk'
     ```

  3. Confirm no circular ring-buffer overwrite is configured on primary security log stores without verified prior archive flush.
- **Expected Result:** Storage utilization alerts trigger well ahead of saturation, capacity forecasts cover planned growth, and unarchived
  logs are never silently overwritten.
- **Evidence:** Cluster disk watermark settings, capacity alert rules, and quarterly storage growth forecast review.
- **Remediation:** Configure proactive storage utilization alerts, establish elastic scaling or archive flush triggers, and enforce daily
  per-source ingestion anomaly alerts.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-4, AU-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-RETENTION-001 | Tiered Hot Warm and Cold Retention Policy Alignment | Required | `NOT-TESTED` | | | | |
| LOG-RETENTION-002 | Regulatory and Incident Investigation Retention Minimums | Required | `NOT-TESTED` | | | | |
| LOG-RETENTION-003 | Legal Hold Preservation and Automated Purge Suspension | Recommended | `NOT-TESTED` | | | | |
| LOG-RETENTION-004 | Archived Log Restoration and Search Rehydration Testing | Recommended | `NOT-TESTED` | | | | |
| LOG-RETENTION-005 | Cryptographic Erasure and Verifiable Retention Expiry Disposal | Recommended | `NOT-TESTED` | | | | |
| LOG-RETENTION-006 | Storage Capacity Forecasting and Overwrite Prevention | Required | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-4, AU-5, AU-9, AU-11, CP-4, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
