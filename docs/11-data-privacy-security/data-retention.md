# Data Retention Checklist

## Metadata

- **Checklist ID:** DPB-RETENTION
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Databases, cloud object storage, data lakes, application queues,
  caches, and user account lifecycles
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Data retention is a foundational security control: every year that unnecessary personal, financial,
or operational data remains stored past its useful or legally mandated lifetime linearly expands the
blast radius of a breach, ransom event, or insider misuse. Retaining records "forever because storage
is cheap" also undermines privacy obligations and increases discovery and compliance overhead.

This checklist defines verifiable controls for retention schedules, automated lifecycle expiration,
derived-store scope alignment, tamper-resistant legal hold overrides, purge execution verification,
and inactive account pruning, aligned with NIST SP 800-53 Rev. 5 (`SI-12`, `AU-11`), NIST Privacy
Framework v1.1, and OWASP ASVS v5.0.0 (`V14.2.7`).

## 2. Scope

**In scope**

- Formal data retention schedule mapped to legal and operational requirements (`DPB-RETENTION-001`)
- Automated lifecycle expiration policies across production data stores (`DPB-RETENTION-002`)
- Retention scope enforcement across derived analytics, caches, and exports (`DPB-RETENTION-003`)
- Tamper-resistant legal hold overrides suspending automated deletion (`DPB-RETENTION-004`)
- Verification of scheduled purge execution and orphaned record sweeps (`DPB-RETENTION-005`)
- Inactive account and abandoned personal data lifecycle pruning (`DPB-RETENTION-006`)

**Out of scope**

- Irreversible physical/cryptographic media destruction upon retirement — see
  [Secure Data Disposal](secure-data-disposal.md) (`DPB-DISPOSAL`)
- Security audit log retention windows and SIEM storage sizing — see
  [Log Retention](../13-logging-monitoring/log-retention.md) (`LOG-RET`)
- Backup retention tiers and WORM immutability — see
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All systems storing operational, user, financial, or telemetry records (`DPB-RETENTION-001`,
  `DPB-RETENTION-002`, `DPB-RETENTION-005`).
- Data warehouses, object lakes, search indexes, and exports downstream of operational systems
  (`DPB-RETENTION-003`).
- Regulated entities and enterprises subject to litigation, regulatory preservation, or audit holds
  (`DPB-RETENTION-004`).
- Consumer and B2B platforms maintaining dormant user accounts (`DPB-RETENTION-006`).

## 4. Prerequisites

- **Access required:** Read-only access to the enterprise data retention schedule, cloud object
  lifecycle rules, database partition/TTL scheduler configurations, legal-hold workflows, and purge
  job logs.
- **Permissions:** Security auditor read permissions across S3/Azure/GCS lifecycle rules, database
  catalogs, data warehouse retention policies, and SIEM/cron job execution histories.
- **Preparation:** Identify all dataset categories from `DPB-CLASS-002` and obtain their approved
  maximum and minimum retention windows.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the data
  governance, legal, and system owners within the agreed scope.

### Verification safety

- Inspecting retention schedules, lifecycle JSON/YAML policies, and historical purge logs is passive
  and safe in production.
- Never execute ad-hoc delete queries or shorten production TTLs during an audit; validate deletion
  behavior only in staging or via non-destructive timestamp boundary queries (`SELECT MIN(created_at)`).

## 5. Security Checklist

### DPB-RETENTION-001 Formal Retention Schedule Mapped to Legal and Operational Requirements

- **Requirement:** Organizations MUST maintain a formal, approved data retention schedule assigning
  explicit minimum and maximum retention periods (and post-expiry disposition—deletion, purge, or
  verified anonymization) to every classified data category in the inventory (`DPB-CLASS-002`), grounded
  in documented operational need or statutory obligations rather than indefinite default storage.
- **Security Objective:** Eliminate "keep forever" storage defaults by establishing an authoritative
  upper bound on data lifetime per dataset category.
- **Risk:** Without defined maximum retention windows, engineering teams retain personal data and
  sensitive records indefinitely, maximizing exposure in any future breach.
- **Applicability:** All enterprise data stores, SaaS platforms, and data categories in the inventory.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the approved data retention schedule and verify every classified dataset category in
     `DPB-CLASS-002` maps to an explicit retention period and disposition action.
  2. Verify each maximum retention limit states its rationale (operational requirement or cited
     statutory minimum/maximum) and avoids open-ended "indefinite" terms outside explicitly
     justified archival exceptions.
  3. Confirm legal, privacy, and security owners have reviewed the schedule within the past 12 months.
- **Expected Result:** All inventory categories have approved minimum/maximum retention durations,
  disposition rules, and current annual review sign-off.
- **Evidence:** Approved retention schedule table, dataset-to-schedule mapping matrix, and annual
  review sign-off record.
- **Remediation:** Assign concrete retention limits and disposition targets to all unscheduled
  datasets and abolish indefinite-retention defaults across cloud and database templates.
- **References:** NIST SP 800-53 Rev. 5, SI-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (GV.PO-P,
  CT.DM-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  CIS Controls v8.1, Control 3 (Safeguard 3.2/3.4 scope — identifier only) —
  <https://www.cisecurity.org/controls>

### DPB-RETENTION-002 Automated Lifecycle Expiration Policies Across Production Data Stores

- **Requirement:** Sensitive data stores MUST enforce automated data retention classification and
  expiration (cloud bucket lifecycle rules, database time-partition drops, NoSQL TTL indexes, or
  scheduled purge jobs) that delete or anonymize outdated or unnecessary records automatically on a
  defined schedule without relying on manual ad-hoc cleanup.
- **Security Objective:** Enforce retention boundaries mechanically at scale so data expires cleanly
  when its business utility ends.
- **Risk:** Manual periodic deletion scripts are routinely forgotten, disabled silently during
  incidents, or abandoned during system ownership changes.
- **Applicability:** Object storage buckets, transactional databases, caches, NoSQL collections, and
  SaaS retention settings.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud storage lifecycle rules across production buckets:

     ```bash
     aws s3api get-bucket-lifecycle-configuration --bucket <bucket-name>
     ```

  2. Inspect database TTL indexes or partition-rotation schedules (e.g., MongoDB `expireAfterSeconds`,
     PostgreSQL `pg_partman`/cron jobs) and verify configured ages match `DPB-RETENTION-001`.
  3. Query minimum record creation timestamps (`SELECT MIN(created_at) FROM <table>;` or oldest
     object dates) on active stores to confirm records older than the retention ceiling (plus grace
     window) are absent unless under legal hold.
- **Expected Result:** Automated lifecycle expiration policies are configured across production stores
  and oldest live record timestamps conform to the approved retention ceiling.
- **Evidence:** Bucket lifecycle JSON exports, database TTL/partition configs, and oldest-record
  boundary query outputs.
- **Remediation:** Configure native object lifecycle rules, TTL indexes, or partitioned drop jobs
  matching the retention schedule and execute staged backlog cleanups.
- **References:** OWASP ASVS v5.0.0-V14.2.7 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>

### DPB-RETENTION-003 Retention Scope Enforcement Across Derived Analytics, Caches, and Exports

- **Requirement:** Data retention ceilings MUST apply uniformly across downstream derived systems—data
  warehouses, lakehouse tables, machine learning feature stores, search indexes, temporary S3/CSV
  exports, and staging clones—ensuring expired sensitive records are purged from copies as well as
  primary OLTP databases.
- **Security Objective:** Prevent sensitive records deleted from primary production tables from
  persisting indefinitely in shadow analytical tables, staging dumps, or ad-hoc exports.
- **Risk:** Purging a customer record from an application database provides zero risk reduction if an
  untracked Snowflake/BigQuery replica or S3 export bucket retains the complete history forever.
- **Applicability:** Analytics pipelines, BI warehouses, search clusters, ML training buckets, and
  export staging areas.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Trace three classified OLTP tables through downstream ETL pipelines into data warehouses, search
     indexes, and object-store export buckets.
  2. Verify each downstream store carries its own automated expiration/retention rule (e.g., BigQuery
     table/partition expiration, S3 temporary export 7-day lifecycle rule, OpenSearch ISM policy).
  3. Confirm non-production staging clones and manual export locations enforce short auto-expiration
     (`<= 30` days or ephemeral task lifetime) and zero unmasked PII (`DB-DATA-003`).
- **Expected Result:** Derived analytics, search, and export stores enforce retention ceilings aligned
  with (or shorter than) source policies, leaving zero unexpiring copies.
- **Evidence:** Lineage-to-retention comparison table and downstream warehouse/search/bucket TTL
  configurations.
- **Remediation:** Bind partition expiration and object lifecycle policies to all ETL destination
  tables, search indexes, and export buckets, and replace long-lived analytics PII with aggregated or
  anonymized forms (`DPB-ANON`).
- **References:** NIST Privacy Framework v1.1 (CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, SI-12, PT-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-RETENTION-004 Tamper-Resistant Legal Hold Overrides Suspending Automated Deletion

- **Requirement:** Automated retention and purge pipelines MUST support authorized, time-bounded legal
  hold mechanisms that suspend deletion strictly for scoped custodians, accounts, or datasets under
  active legal or regulatory preservation, while logging every hold placement/release and preventing
  blanket suspension of enterprise-wide deletion.
- **Security Objective:** Satisfy preservation duties cleanly during litigation or investigations without
  permanently disabling automated retention across unaffected data.
- **Risk:** Ad-hoc workarounds ("turn off the retention cron job until legal finishes") disable
  lifecycle protection globally and leave years of unrelated data exposed indefinitely.
- **Applicability:** All production stores, email archives, and object repositories implementing
  automated purge workflows.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect legal hold mechanisms (e.g., S3 Object Lock Legal Hold, Purview eDiscovery holds,
     application `legal_hold` flags) to verify holds can scope to specific entities or datasets
     without disabling global purge jobs.
  2. Confirm legal hold placement and release require authorized legal/compliance approval and generate
     immutable audit logs.
  3. Review active holds older than 12 months to verify periodic necessity reviews exist.
- **Expected Result:** Legal holds operate with granular scoping, dual authorization/audit logging,
  and periodic review while unaffected data continues expiring normally.
- **Evidence:** Granular legal-hold policy/workflow config, hold audit log sample, and active hold
  review register.
- **Remediation:** Replace global job-disable patterns with scoped legal-hold flags or cloud object
  legal holds, enforce authorization audit trails, and institute quarterly hold reviews.
- **References:** NIST SP 800-53 Rev. 5, SI-12, AU-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (GV.PO-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-RETENTION-005 Verification of Scheduled Purge Execution and Orphaned Record Sweeps

- **Requirement:** Organizations MUST monitor scheduled retention/purge jobs for silent failures,
  backlog growth, or foreign-key/permission blocks, alert operations teams on missed runs, and verify
  that orphaned child records and attachments (object blobs whose parent database row expired) are
  swept regularly.
- **Security Objective:** Guarantee retention mechanisms actually execute to completion rather than
  silently failing while appearing configured on paper.
- **Risk:** Broken cron permissions, schema locks, or deleted DB rows leaving orphaned S3/blob objects
  silently accumulate years of sensitive data despite valid-looking policy settings.
- **Applicability:** Database purge jobs, cloud lifecycle workflows, and blob/attachment storage
  associated with relational records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect purge scheduler telemetry and alert rules for the past 90 days to verify every scheduled
     execution completed cleanly without silent timeout or lock failures.
  2. Verify monitoring alerts fire when a purge job fails, misses its schedule, or leaves backlog
     counts growing over consecutive cycles.
  3. Check reconciliation jobs between primary metadata tables and blob/object attachments to verify
     orphaned objects lacking active parent references are detected and purged.
- **Expected Result:** Purge jobs emit completion metrics, alert on missed/failed runs, and reconcile
  and remove orphaned attachments reliably.
- **Evidence:** 90-day purge execution log summaries, failure alert rule configs, and orphan-sweep
  reconciliation reports.
- **Remediation:** Instrument purge jobs with dead-man's-switch alerting and deleted-row counters, fix
  blocking constraints, and schedule periodic reference-integrity orphan sweeps.
- **References:** OWASP ASVS v5.0.0-V14.2.7 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, SI-12, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-RETENTION-006 Inactive Account and Abandoned Personal Data Lifecycle Pruning

- **Requirement:** User-facing platforms MUST define inactivity thresholds for dormant accounts and
  abandoned personal profiles (after appropriate advance notification where appropriate), automatically
  deactivating credentials and purging or irreversibly anonymizing personal details once the dormancy
  window expires without an active legal or contractual retention requirement.
- **Security Objective:** Shrink the dormant user footprint that attracts credential stuffing while
  minimizing personal data retained for inactive individuals.
- **Risk:** Millions of dormant accounts created years earlier retain complete PII, identity tokens,
  and historical credentials long after users abandoned the service.
- **Applicability:** Consumer platforms, B2B SaaS user directories, and identity portals holding user
  profiles.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect account lifecycle policy definitions (`IAM-LIFECYCLE`) to confirm documented inactivity
     windows for dormancy notification, credential suspension, and personal profile pruning.
  2. Query user directory statistics (aggregate counts only) for accounts with no authentication or
     contractual activity beyond the maximum dormancy period and inspect exception justifications.
  3. Verify dormant-account pruning workflows invoke full downstream erasure/anonymization per
     `DPB-PRIVACY-005`.
- **Expected Result:** Inactive accounts beyond approved dormancy thresholds are systematically
  deactivated and pruned or anonymized across primary and downstream stores.
- **Evidence:** Account dormancy policy, aggregate dormant-account age histogram, and automated
  dormancy purge workflow logs.
- **Remediation:** Define dormancy tiers with user notification windows, automate account credential
  suspension, and trigger downstream PII pruning after dormancy expiry.
- **References:** NIST Privacy Framework v1.1 (CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, AC-2, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V14.2.7 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-RETENTION-001 | Formal Retention Schedule Mapped to Legal and Operational Requirements | Required | NOT-TESTED | | | | |
| DPB-RETENTION-002 | Automated Lifecycle Expiration Policies Across Production Data Stores | Required | NOT-TESTED | | | | |
| DPB-RETENTION-003 | Retention Scope Enforcement Across Derived Analytics, Caches, and Exports | Required | NOT-TESTED | | | | |
| DPB-RETENTION-004 | Tamper-Resistant Legal Hold Overrides Suspending Automated Deletion | Recommended | NOT-TESTED | | | | |
| DPB-RETENTION-005 | Verification of Scheduled Purge Execution and Orphaned Record Sweeps | Required | NOT-TESTED | | | | |
| DPB-RETENTION-006 | Inactive Account and Abandoned Personal Data Lifecycle Pruning | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-122, _Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)_ (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard, v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls, v8.1 — <https://www.cisecurity.org/controls> —
  PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
