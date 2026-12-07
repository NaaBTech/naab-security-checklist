# Recovery Time and Recovery Point Objectives Checklist

## Metadata

- **Checklist ID:** BDR-RTO
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Production services, database replication, backup transfer pipelines, and disaster recovery architectures
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Recovery Time Objective (RTO) and Recovery Point Objective (RPO) are frequently stated as aspirational SLA numbers in policy documents
that have never been reconciled against backup intervals, network bandwidth physics, decryption times, or inter-service startup
dependencies. Discovering during a real outage that restoring a 20 TB database over an offsite link takes 36 hours against a promised
4-hour RTO causes severe financial, contractual, and operational failure.

This checklist establishes verifiable controls to treat RTO and RPO as measurable engineering properties: tier-based assignment from BIA,
alignment of snapshot and log-shipping cadence with RPO, empirical restore throughput benchmarking against RTO, real-time replication lag
alerting, dependency-ordered critical path timing, and post-restore Work Recovery Time (WRT) verification.

## 2. Scope

**In scope**

- Formal RTO and RPO assignment by service tier (`BDR-RTO-001`)
- Backup frequency and replication lag alignment with RPO (`BDR-RTO-002`)
- Measured restore throughput validation against RTO (`BDR-RTO-003`)
- Real-time replication lag and RPO breach alerting (`BDR-RTO-004`)
- Dependency-ordered recovery sequencing and critical path timing (`BDR-RTO-005`)
- Work recovery time and data reconciliation verification (`BDR-RTO-006`)

**Out of scope**

- BIA creation and business continuity governance (see [Business Continuity](business-continuity.md)).
- General sandbox restore test procedures and IaC reconstitution (see [Restore Testing](restore-testing.md)).
- Regional failover runbooks and alternate site selection (see [Disaster Recovery Planning](disaster-recovery-planning.md)).

## 3. Applicability

This checklist applies to all production applications, databases, stateful services, and infrastructure platforms with defined business
availability or data-loss tolerance SLAs.

## 4. Prerequisites

- **Access required:** Read-only access to service tier SLA registers, backup schedules, database replication lag metrics, restore drill
  timing logs, and dependency architecture maps.
- **Permissions:** Security auditor or SRE/monitoring reader permissions across backup tools, database replication consoles, and
  time-series monitoring platforms.
- **Preparation:** Collect documented RTO/RPO targets per service tier alongside the timing transcripts from recent restore drills.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the service and infrastructure owners, and
  must not extend beyond the agreed scope.

### Verification safety

- Inspecting SLA matrices, backup schedules, replication metrics, and historical restore timing logs is passive and safe.
- Benchmarking bulk restore throughput MUST run in isolated non-production test environments or throttled staging targets so production
  storage IOPS and WAN links are never saturated.

## 5. Security Checklist

### BDR-RTO-001 Formal RTO and RPO Assignment by Service Tier

- **Requirement:** Every production application and data store MUST be assigned explicit, business-approved Recovery Time Objective (RTO)
  and Recovery Point Objective (RPO) targets derived from the Business Impact Analysis and recorded in the service catalog.
- **Security Objective:** Eliminate ambiguity over acceptable downtime and data loss limits so engineering teams design matching backup
  and replication architectures.
- **Risk:** Without explicit RTO and RPO targets per system, infrastructure teams select arbitrary daily backup defaults that silently
  violate customer SLAs or regulatory continuity expectations.
- **Applicability:** All production services, databases, and critical SaaS repositories.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the enterprise service catalog or CMDB and check for populated, business-approved `RTO` and `RPO` fields on all production
     services.
  2. Cross-check assigned RTO/RPO tiers against Maximum Tolerable Downtime (MTD) thresholds recorded in the BIA, verifying `RTO < MTD`.
  3. Confirm documented sign-off by both business owners and platform engineering leads.
- **Expected Result:** Every production system has explicit, BIA-aligned RTO and RPO targets strictly within MTD bounds with owner
  sign-off.
- **Evidence:** Service catalog RTO/RPO export, BIA alignment matrix, and stakeholder approval records.
- **Remediation:** Define standardized criticality tiers (such as Tier-0 through Tier-3) with default RTO/RPO ceilings and assign every
  production asset in the service catalog.
- **References:** NIST SP 800-34 Rev. 1, Section 3.2.2 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-RTO-002 Backup Frequency and Replication Lag Alignment with RPO

- **Requirement:** Scheduled backup intervals, transaction log shipping cadences, and cross-region replication pipelines MUST execute at
  frequencies strictly shorter than each system's stated RPO (including transfer completion time, not merely job start time).
- **Security Objective:** Guarantee that available recovery points remain fresh enough to satisfy RPO commitments at any moment of failure.
- **Risk:** Running nightly backups on a system with a 1-hour RPO—or overlooking slow offsite replication windows—guarantees up to 24+
  hours of permanent data loss during a site outage.
- **Applicability:** All backup policies, WAL/binlog archiving pipelines, and cross-region storage replication configs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Compare each production system's documented RPO against its configured snapshot frequency, transaction log shipping interval, and
     offsite replication completion duration.
  2. Query backup completion timestamps and database PITR WAL archiving status:

     ```bash
     aws rds describe-db-instances --query "DBInstances[].{ID:DBInstanceIdentifier,LatestRestorable:LatestRestorableTime}"
     ```

  3. Verify that worst-case gaps between completed offsite recovery points stay strictly below the assigned RPO.
- **Expected Result:** Configured capture intervals plus offsite transfer durations remain consistently shorter than the stated RPO for
  every tier.
- **Evidence:** Backup schedule exports, RDS/database PITR lag outputs, and RPO-to-schedule compliance comparison table.
- **Remediation:** Increase snapshot frequency, enable continuous transaction log shipping (PITR), or upgrade replication bandwidth where
  actual capture-plus-copy intervals exceed RPO.
- **References:** NIST SP 800-53 Rev. 5, CP-9, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-RTO-003 Measured Restore Throughput Validation Against RTO

- **Requirement:** Organizations MUST measure end-to-end elapsed restore duration—from incident declaration through data transfer,
  decryption, database log replay, and application health readiness—during periodic restore drills and prove observed recovery time is
  less than or equal to the system's stated RTO.
- **Security Objective:** Validate empirically that network bandwidth, storage IOPS, and operational steps can deliver recovery within
  committed RTO bounds.
- **Risk:** Multi-terabyte datasets often take days to hydrate from cold object storage or offsite vaults, invalidating nominal 4-hour RTO
  promises made without empirical benchmarking.
- **Applicability:** All Tier-0, Tier-1, and Tier-2 systems with formal RTO SLAs.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect timestamped logs from the most recent full-scale restore drills for each critical tier.
  2. Calculate total elapsed time covering infrastructure provisioning, payload download/decryption, WAL replay, and health verification.
  3. Compare measured recovery duration against stated RTO and confirm margin exists for real-world operational friction.
- **Expected Result:** Empirical restore timings from actual backup media demonstrate full recovery within stated RTO, or documented
  remediation plans address shortfalls.
- **Evidence:** Timestamped restore drill logs, throughput calculations (GB/s), and RTO compliance tracking ledger.
- **Remediation:** Optimize recovery architecture—such as pre-provisioned warm standby replicas, parallel restore streams, or higher
  provisioned IOPS—or formally adjust contractual RTO to match tested capability.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-03 — <https://www.nist.gov/cyberframework>

### BDR-RTO-004 Real-Time Replication Lag and RPO Breach Alerting

- **Requirement:** Monitoring systems MUST continuously track replication lag, transaction log shipping delay, and age of the latest
  verified offsite backup, triggering automated alerts whenever recovery currency reaches 75% of the system's RPO threshold.
- **Security Objective:** Detect stalled replication or delayed offsite copies before a subsequent failure causes an unrecoverable RPO
  breach.
- **Risk:** Silent replication stalls or throttled WAN links can leave secondary DR sites hours or days behind primary without triggering
  job-failure alerts.
- **Applicability:** Continuous database replication, storage array replication, cloud vault copy jobs, and PITR log shipping.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect monitoring rules in Prometheus, CloudWatch, Azure Monitor, or enterprise NMS covering replication lag and last-successful
     offsite backup age.
  2. Query current replication lag metrics across critical databases and vault copy jobs:

     ```bash
     aws cloudwatch describe-alarms --alarm-name-prefix "rpo-breach-"
     ```

  3. Confirm alarm thresholds fire prior to exceeding RPO and route to on-call responders.
- **Expected Result:** Automated monitoring continuously measures backup currency and replication lag and alerts before RPO limits are
  exceeded.
- **Evidence:** Monitoring alarm definitions, lag dashboard snapshots, and alert routing escalation logs.
- **Remediation:** Implement continuous metrics on replication delay and time-since-last-offsite-backup with automated early-warning
  thresholds below RPO.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.CM-06 — <https://www.nist.gov/cyberframework>

### BDR-RTO-005 Dependency-Ordered Recovery Sequencing and Critical Path Timing

- **Requirement:** Disaster recovery architectures MUST model end-to-end dependency chains (DNS, PKI, IAM, networking, databases, message
  brokers, and application tiers) and validate that the cumulative critical-path recovery time remains within downstream application RTOs.
- **Security Objective:** Prevent hidden upstream dependency recovery times from pushing downstream services past their promised RTOs.
- **Risk:** An application rated for a 2-hour RTO cannot recover in 2 hours if it depends on an identity directory or database cluster
  whose own recovery takes 6 hours.
- **Applicability:** Multi-tier enterprise platforms and interdependent microservice environments.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect dependency graphs and boot-order sequences documented in enterprise DR runbooks.
  2. Verify that every foundational dependency (identity, DNS, KMS, core database) holds an RTO strictly less than or equal to every
     downstream service relying upon it.
  3. Review multi-service DR exercise timelines to confirm sequential critical-path execution stayed within composite RTO targets.
- **Expected Result:** Upstream dependencies carry tighter or equal RTOs than dependent workloads, and sequential critical-path recovery
  stays within business SLAs.
- **Evidence:** Dependency-ordered recovery sequence diagram, composite critical-path timeline, and multi-tier DR test results.
- **Remediation:** Align upstream foundational service RTOs with the strictest downstream consumer and parallelize independent recovery
  waves.
- **References:** NIST SP 800-34 Rev. 1, Section 3.2.3 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-RTO-006 Work Recovery Time and Data Reconciliation Verification

- **Requirement:** Total downtime budgets MUST explicitly include Work Recovery Time (WRT)—covering post-restore queue replay, financial
  or inventory ledger reconciliation, cache warming, and business verification—so `RTO + WRT <= MTD` for every critical function.
- **Security Objective:** Account for the operational effort required after IT systems boot up before normal business processing can
  safely resume.
- **Risk:** Declaring recovery complete at server startup overlooks hours or days needed to replay lost queues or reconcile data backlogs,
  breaching the business Maximum Tolerable Downtime.
- **Applicability:** Financial, e-commerce, order-processing, healthcare, and transactional enterprise systems.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review BIA and DR documentation for explicit WRT estimates alongside technical RTOs for Tier-1 systems.
  2. Inspect post-restore data reconciliation checklists used by business operations and database teams after failover drills.
  3. Verify `RTO + WRT` sums remain below documented Maximum Tolerable Downtime thresholds.
- **Expected Result:** WRT activities are quantified, rehearsed with data reconciliation procedures, and combined `RTO + WRT` totals fit
  inside MTD targets.
- **Evidence:** BIA/DRP WRT budget tables, post-restore reconciliation playbooks, and drill completion timestamps showing business resume
  readiness.
- **Remediation:** Quantify post-restore reconciliation and backlog replay durations during drills and incorporate WRT into total continuity
  architecture sizing.
- **References:** NIST SP 800-34 Rev. 1, Section 3.2.2 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-RTO-001 | Formal RTO and RPO Assignment by Service Tier | Required | `NOT-TESTED` | | | | |
| BDR-RTO-002 | Backup Frequency and Replication Lag Alignment with RPO | Required | `NOT-TESTED` | | | | |
| BDR-RTO-003 | Measured Restore Throughput Validation Against RTO | Required | `NOT-TESTED` | | | | |
| BDR-RTO-004 | Real-Time Replication Lag and RPO Breach Alerting | Required | `NOT-TESTED` | | | | |
| BDR-RTO-005 | Dependency-Ordered Recovery Sequencing and Critical Path Timing | Recommended | `NOT-TESTED` | | | | |
| BDR-RTO-006 | Work Recovery Time and Data Reconciliation Verification | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), CP-2, CP-4, CP-9, CP-10, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
