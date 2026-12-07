# Backup Strategy Checklist

## Metadata

- **Checklist ID:** BDR-STRATEGY
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Production servers, databases, cloud workloads, SaaS platforms, and stateful infrastructure
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

An ad-hoc or undocumented backup program leaves critical datasets unprotected, omits application state and configuration dependencies,
and accumulates unverified snapshots that fail during a crisis. Without a formal backup strategy tied to asset criticality and
retention obligations, organizations discover missing databases, crash-corrupted filesystems, or unrecoverable SaaS tenants only after
data loss occurs.

This checklist defines verifiable requirements for data scope classification, 3-2-1-1-0 backup topology, automated job scheduling and
failure alerting, application-consistent capture, retention and legal hold governance, and NIST SP 800-88 Rev. 2 media sanitization at
end of life.

## 2. Scope

**In scope**

- Data inventory and backup scope classification (`BDR-STRATEGY-001`)
- Three-two-one-one-zero backup topology standard (`BDR-STRATEGY-002`)
- Automated backup scheduling and execution monitoring (`BDR-STRATEGY-003`)
- Application-consistent and quiesced backup capture (`BDR-STRATEGY-004`)
- Retention policy alignment and legal hold governance (`BDR-STRATEGY-005`)
- Media sanitization and end-of-life backup disposal (`BDR-STRATEGY-006`)

**Out of scope**

- Backup encryption and key custody (see [Backup Encryption](backup-encryption.md)).
- Immutability locks and air-gapped vaulting (see [Immutable and Offline Backups](immutable-and-offline-backups.md)).
- Database-native replication and platform backup implementations (see [06 · Database Security](../06-database-security/index.md)
  and [07 · Cloud Security](../07-cloud-security/index.md)).

## 3. Applicability

This checklist applies to all environments storing business, operational, security, or regulated data across on-premises data centers,
public clouds, hybrid infrastructure, and managed SaaS platforms. Requirements bind according to data classification and criticality
tiers defined by the organization.

## 4. Prerequisites

- **Access required:** Read-only access to the asset inventory, backup management console, cloud backup policies, retention rules,
  alerting configuration, and media disposal logs.
- **Permissions:** Security auditor or backup reader role capable of inspecting backup plans, schedules, job histories, and policy
  configurations without modifying backups.
- **Preparation:** Obtain the authoritative list of production systems, data stores, configuration repositories, and applicable
  regulatory retention schedules prior to assessment.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system and data owners, and must not
  extend beyond the agreed assessment scope.

### Verification safety

- Inspecting asset inventories, backup schedules, job logs, retention policies, and sanitization certificates is passive and safe during
  normal operations.
- Testing quiescing hooks or snapshot scripts against live databases MUST NOT be triggered on production outside an approved maintenance
  window; verify configuration and historical job telemetry instead.

## 5. Security Checklist

### BDR-STRATEGY-001 Data Inventory and Backup Scope Classification

- **Requirement:** Organizations MUST maintain a current inventory of all production data stores, configuration repositories, identity
  directories, secrets stores, and application state, and assign each asset to a documented backup tier with explicit inclusion or
  exclusion justification.
- **Security Objective:** Prevent critical workloads, configuration state, or shadow data stores from silently falling outside backup
  coverage.
- **Risk:** Uncatalogued databases, infrastructure-as-code state files, or identity configurations are omitted from backup jobs and become
  permanently unrecoverable after hardware failure or cyberattack.
- **Applicability:** All production workloads, infrastructure platforms, and critical SaaS repositories.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the enterprise CMDB or cloud resource inventory and reconcile it against active backup plan target lists.
  2. Verify that stateful databases, object stores, VM volumes, Kubernetes persistent volumes, IaC state, and identity stores are mapped
     to a backup tier.
  3. Confirm that any production asset excluded from backups has a documented, owner-approved rationale (such as stateless compute rebuilt
     from source).
- **Expected Result:** Every production stateful asset is mapped to an assigned backup tier, and unbacked assets have documented
  stateless or archival justifications.
- **Evidence:** Asset-to-backup-tier mapping register, exclusion approval records, and reconciliation report dated within the last quarter.
- **Remediation:** Enroll uncovered production assets into automated tag-based or policy-driven backup groups and document formal
  exclusions for stateless components.
- **References:** NIST SP 800-53 Rev. 5, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  CIS Controls v8.1, Control 11 — <https://www.cisecurity.org/controls>

### BDR-STRATEGY-002 Three-Two-One-One-Zero Backup Topology Standard

- **Requirement:** Critical production data MUST follow a 3-2-1-1-0 architecture: at least three copies of data, stored on at least two
  distinct storage media or failure domains, with at least one copy offsite, at least one copy immutable or air-gapped, and zero
  unresolved verification errors.
- **Security Objective:** Eliminate single points of failure across storage hardware, physical sites, and administrative control planes.
- **Risk:** Keeping only local snapshots or single-region copies exposes both production and backups to correlated storage failures, site
  disasters, or administrative compromise.
- **Applicability:** All Tier-1 and Tier-2 production systems and regulated data repositories.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect backup architecture diagrams and active replication policies for each critical workload tier.
  2. Query backup repository and replication targets using read-only CLI tools to confirm distinct storage media and offsite placement:

     ```bash
     aws backup list-backup-vaults --output table
     az backup vault list --output table
     ```

  3. Confirm that at least one replica resides offsite in a separate failure domain with immutability or offline isolation enabled, and
     review recent verification error counts.
- **Expected Result:** At least three data copies exist across two distinct media or tiers, including one offsite copy and one immutable
  or offline copy, with zero unresolved backup or verification errors.
- **Evidence:** Backup topology architecture diagram, repository configuration exports, replication policy logs, and error-free job
  summaries.
- **Remediation:** Configure automated offsite replication to a separate region or facility and enable immutable storage or offline media
  tiering for all critical workloads.
- **References:** NIST SP 800-53 Rev. 5, CP-9(1), CP-9(3) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-03 — <https://www.nist.gov/cyberframework>;
  CIS Controls v8.1, Safeguard 11.4 — <https://www.cisecurity.org/controls>

### BDR-STRATEGY-003 Automated Backup Scheduling and Execution Monitoring

- **Requirement:** Backup jobs for all in-scope systems MUST execute automatically on defined schedules and generate real-time alerts to
  operations staff whenever a job fails, misses its schedule window, or terminates incomplete.
- **Security Objective:** Ensure backup execution does not depend on manual operator action and detect backup failures before recovery
  windows are compromised.
- **Risk:** Silent backup failures or forgotten manual scripts leave systems without usable recovery points for weeks prior to an
  incident.
- **Applicability:** All production backup plans, agents, and cloud snapshot policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect scheduler configurations across backup orchestrators and cloud backup services to confirm recurring automated execution.
  2. Query job execution logs for the past 30 days and identify any failed, skipped, or stalled backup jobs:

     ```bash
     aws backup list-backup-jobs --by-created-after "$(date -u -d '30 days ago' +%Y-%m-%dT%H:%M:%SZ)"
     ```

  3. Review alerting rules in the monitoring or ITSM platform to verify automated ticket or alert creation on job failure or missed
     schedule heartbeats.
- **Expected Result:** Backup schedules run automatically without manual triggers, missed or failed jobs generate timely alerts, and
  historical failures show documented resolution.
- **Evidence:** Scheduler policy exports, 30-day job status summary report, and alerting rule definitions with sample alert notifications.
- **Remediation:** Replace manual backup scripts with centralized scheduler policies and configure dead-man-switch alerts for missed backup
  heartbeats and non-zero exit statuses.
- **References:** NIST SP 800-53 Rev. 5, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 11.2 — <https://www.cisecurity.org/controls>

### BDR-STRATEGY-004 Application-Consistent and Quiesced Backup Capture

- **Requirement:** Stateful databases, directory services, and multi-volume applications MUST use application-consistent backup mechanisms
  (such as database dump/log shipping, VSS writers, or coordinated filesystem freeze hooks) rather than unquiesced crash-consistent
  snapshots alone.
- **Security Objective:** Guarantee that restored application volumes and databases mount cleanly without transaction log corruption or
  split-brain state.
- **Risk:** Crash-consistent snapshots taken during active writes can produce torn database pages, broken indexes, and unrecoverable
  application state upon restoration.
- **Applicability:** All transactional databases, directory servers, and multi-disk stateful workloads.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review backup agent and snapshot policy configurations for transactional systems (PostgreSQL, MySQL, SQL Server, Active Directory,
     or Kubernetes StatefulSets).
  2. Verify that pre-freeze and post-thaw hooks, Volume Shadow Copy Service (VSS) writers, or native online backup APIs are enabled.
  3. Inspect recent backup logs for quiesce confirmation messages and absence of forced crash-consistent fallback warnings.
- **Expected Result:** Stateful workload backups record successful application quiescing or native online transaction-consistent capture
  with zero fallback warnings.
- **Evidence:** Backup hook configurations, VSS writer status outputs, and backup job logs confirming application-consistent capture.
- **Remediation:** Enable database-native online backup agents or pre/post snapshot quiescing hooks and validate transaction log alignment
  during restore tests.
- **References:** NIST SP 800-53 Rev. 5, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4.3 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-STRATEGY-005 Retention Policy Alignment and Legal Hold Governance

- **Requirement:** Backup retention periods MUST align with documented legal, regulatory, and operational recovery requirements, purge
  expired backups automatically upon expiration, and enforce explicit legal hold overrides when litigation or incident preservation applies.
- **Security Objective:** Retain recoverable history for required windows without creating unmanaged data liability or premature deletion
  during disputes or investigations.
- **Risk:** Insufficient retention eliminates historical recovery points needed for slow-burn compromises, while indefinite retention
  violates privacy minimization obligations and inflates breach exposure.
- **Applicability:** All backup vaults, archival tiers, and compliance-governed repositories.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare configured backup lifecycle and retention rules against the corporate data retention schedule.
  2. Verify that automated lifecycle expiration rules delete backups once retention lapses unless an active legal hold flag is set.
  3. Review the legal hold process to confirm authorized legal or incident response teams can place holds without disabling general
     lifecycle hygiene.
- **Expected Result:** Configured backup retention durations match policy requirements per data tier, automated expiration operates as
  defined, and legal hold overrides are documented and auditable.
- **Evidence:** Retention policy matrix, vault lifecycle configuration exports, and legal hold procedure documentation.
- **Remediation:** Standardize lifecycle rules across backup tiers, enable automated post-retention pruning, and implement auditable legal
  hold tagging workflows.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, GV.OC-03 — <https://www.nist.gov/cyberframework>

### BDR-STRATEGY-006 Media Sanitization and End-of-Life Backup Disposal

- **Requirement:** Decommissioned backup media, retired physical tapes, expired cloud storage volumes, and decommissioned backup appliances
  MUST undergo documented sanitization using Clear, Purge, or Destroy techniques aligned with NIST SP 800-88 Rev. 2 prior to reuse or
  external disposal.
- **Security Objective:** Prevent residual backup data from being recovered from discarded hardware, returned lease equipment, or recycled
  media.
- **Risk:** Unsanitized backup tapes or decommissioned NAS/SAN drives sold or discarded externally expose complete historical enterprise
  datasets to unauthorized parties.
- **Applicability:** All physical backup media, tape libraries, on-premises backup appliances, and retired cloud storage media.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the media sanitization standard operating procedure to confirm alignment with NIST SP 800-88 Rev. 2 Clear, Purge, and
     Destroy categories based on media type and sensitivity.
  2. Review disposal records and Certificates of Destruction for backup media retired over the past 12 months.
  3. Verify chain-of-custody tracking from media retirement through cryptographic erase, degaussing, or physical shredding.
- **Expected Result:** Every retired backup medium has a completed sanitization log or vendor Certificate of Destruction referencing the
  applied NIST SP 800-88 Rev. 2 method and serial identifier.
- **Evidence:** Media sanitization SOP, asset retirement logs, cryptographic erasure logs, and signed Certificates of Destruction.
- **Remediation:** Establish a mandatory sanitization workflow in asset decommissioning checklists and contract certified destruction
  vendors for physical media that cannot be cryptographically purged.
- **References:** NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>;
  NIST SP 800-53 Rev. 5, MP-6, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-STRATEGY-001 | Data Inventory and Backup Scope Classification | Required | `NOT-TESTED` | | | | |
| BDR-STRATEGY-002 | Three-Two-One-One-Zero Backup Topology Standard | Required | `NOT-TESTED` | | | | |
| BDR-STRATEGY-003 | Automated Backup Scheduling and Execution Monitoring | Required | `NOT-TESTED` | | | | |
| BDR-STRATEGY-004 | Application-Consistent and Quiesced Backup Capture | Recommended | `NOT-TESTED` | | | | |
| BDR-STRATEGY-005 | Retention Policy Alignment and Legal Hold Governance | Required | `NOT-TESTED` | | | | |
| BDR-STRATEGY-006 | Media Sanitization and End-of-Life Backup Disposal | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Security and Privacy Controls (5.2.0), CP-9, MP-6, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-88 Guidelines for Media Sanitization (Rev. 2, Sep 2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
