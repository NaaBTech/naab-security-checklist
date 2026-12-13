# Database Patch Management Security Checklist

## Metadata

- **Checklist ID:** DB-PATCH
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Relational, document, and NoSQL database servers (on-premises and
  cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Database management systems are complex software platforms that are frequently targeted by threat actors seeking remote code
execution, privilege escalation, and authentication bypass vulnerabilities. Failing to apply timely security patches leaves databases
vulnerable to known exploits, automated scanning worms, and public exploit toolkits. At the same time, database updates carry high
operational risk, as schema incompatibilities or unexpected query planner changes can cause service disruptions or data corruption.
This checklist provides verifiable technical requirements for database patch and lifecycle management. It covers continuous CVE
vulnerability tracking, risk-based remediation SLAs, pre-deployment testing in representative staging environments, zero-downtime
rolling patch updates, third-party extension patching, end-of-life (EOL) version governance, and tested rollback procedures.

## 2. Scope

**In scope**

- Continuous monitoring of vendor security advisories, CVE alerts, and database vulnerability feeds.
- Timely, risk-based application of security patches and cumulative maintenance updates.
- Mandatory pre-production regression and performance testing in isolated staging environments.
- Zero-downtime rolling patch updates across high-availability (HA) database clusters.
- Security patching and inventory governance of third-party plugins, drivers, and procedural language extensions.
- End-of-Life (EOL) tracking, vendor support lifecycle monitoring, and planned major version upgrades.
- Pre-patch full backup verification and tested emergency rollback playbooks.

**Out of scope**

- Host operating system kernel and system package patching is governed in Domain 03 (`LNX-PKG` and `WND-PATCH`).
- Application dependency vulnerability scanning is detailed in Domain 09 (`DEV-SCA`, `DEV-DEPS`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Maintaining a secure, resilient database patching pipeline requires structured lifecycle governance:

1. **Vulnerability Tracking and Severity SLAs:** Vendor security patches (e.g., PostgreSQL quarterly updates, Oracle Critical Patch
   Updates (CPU), Microsoft Patch Tuesday, MySQL Cumulative Updates) must be evaluated against documented SLAs (e.g., Critical/CVSS >= 9.0
   patched within 14 days; High within 30 days).
2. **Staging Environment Parity:** Applying patches directly to production without testing risks application breakage or query planner
   regressions. Staging environments must mirror production database engine minor versions, extensions, and configuration flags.
3. **Rolling Cluster Updates:** In high-availability environments (e.g., PostgreSQL streaming replication, MySQL Group Replication,
   Always On Availability Groups), patches must be applied in a rolling fashion—first patching standby replicas, validating replication,
   and performing controlled failover—eliminating downtime.
4. **Third-Party Extension Security:** Extensions (e.g., PostGIS, `pgcrypto`, MySQL authentication plugins) introduce external code
   into the database kernel and must be tracked and patched alongside the core database engine.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative access to query database version, build numbers, and installed extension versions
  (`SELECT version();`, `SELECT @@version`).
- Access to enterprise patch management systems, infrastructure-as-code manifests, or container image registries.
- Security vulnerability scanning reports (Nessus, Qualys, AWS Inspector, Trivy).
- Documented patch deployment runbooks and change control ticket records.
- Access to staging environment test execution transcripts and pre-patch backup verification records.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-PATCH-001 Continuous Database Vulnerability Tracking and Security Advisory Monitoring

- **Requirement:** Organizations MUST establish continuous monitoring of official database vendor security advisories, Common
  Vulnerabilities and Exposures (CVE) databases, and security mailing lists (e.g., PostgreSQL security announcements, Oracle Critical
  Patch Updates (CPU), Microsoft Security Update Guide, MySQL security advisories). Identified vulnerabilities MUST be evaluated against
  the database inventory within 5 business days, establishing an applicable Common Vulnerability Scoring System (CVSS) risk score.
- **Security Objective:** Ensure proactive awareness of newly discovered database vulnerabilities and emerging threat campaigns targeting
  the organization's specific database engines and extensions.
- **Risk:** Failure to track security advisories results in organizations remaining unaware of critical remote code execution or
  authentication bypass vulnerabilities that are actively exploited in the wild.
- **Applicability:** All deployed database engines, versions, and active extensions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the documented vulnerability management process; verify that official vendor security feeds are subscribed to and actively
     monitored by the security engineering team.
  2. Inspect the latest vulnerability assessment report for database assets.
  3. Verify that newly published CVEs affecting the deployed database products are documented with impact assessments.
  4. Confirm that assigned remediation priority aligns with documented organizational risk SLAs.
- **Expected Result:** Vendor security feeds are monitored continuously; new vulnerabilities are triaged and tracked.
- **Evidence:** Threat intelligence subscription logs, vulnerability triage tickets, and database vulnerability management registers.
- **Remediation:** Subscribe security engineers to vendor security announcement lists (e.g., `pgsql-announce`, Oracle CPU notifications)
  and integrate automated CVE alerting into the security operations ticketing system.
- **References:** NIST SP 800-53 Rev. 5, RA-5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PATCH-002 Risk-Based Security Patch Remediation SLAs

- **Requirement:** Database engines, operating system service layers, and database container images MUST be patched in accordance
  with formal, risk-based remediation Service Level Agreements (SLAs). Critical security vulnerabilities (CVSS score 9.0–10.0 or
  actively exploited zero-days) MUST be remediated or mitigated within 14 calendar days of vendor patch availability. High-severity
  vulnerabilities (CVSS 7.0–8.9) MUST be remediated within 30 calendar days. Medium-severity vulnerabilities MUST be addressed within
  the next scheduled quarterly maintenance cycle.
- **Security Objective:** Limit the window of exposure during which known exploitable vulnerabilities exist on
  production database instances.
- **Risk:** Prolonged patch delays allow automated exploit scanners and ransomware operators to identify and weaponize known
  vulnerabilities across internal or perimeter networks.
- **Applicability:** All production, staging, and development database servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query active database versions across all running instances
     (e.g., `SELECT version();` in PostgreSQL, `SELECT @@version;` in SQL Server).
  2. Compare running versions against the latest vendor-released patch levels.
  3. Inspect vulnerability scanner reports (e.g., Qualys, Nessus, AWS Inspector); verify that zero unpatched Critical vulnerabilities
     older than 14 days or High vulnerabilities older than 30 days are reported.
  4. Inspect closed change management tickets to verify historical compliance with remediation SLAs.
- **Expected Result:** Database patch levels comply with risk-based SLAs; no unmitigated critical CVEs exceed 14 days.
- **Evidence:** Database version query outputs, vulnerability scanner compliance reports, and change management records.
- **Remediation:** Schedule and deploy vendor security patches within the required SLA timeframe; if patching must be delayed, implement
  formal compensating controls and documented risk acceptance.
- **References:** NIST SP 800-53 Rev. 5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PATCH-003 Pre-Production Staging Verification and Regression Testing

- **Requirement:** Database security patches, cumulative updates, and major version upgrades MUST be thoroughly tested in a representative
  staging or pre-production environment prior to production deployment. Staging environments MUST replicate production database engine
  minor versions, extension configurations, character sets, and collation settings. The validation process MUST execute automated
  application regression suites, verify database schema compatibility, and benchmark query execution plans for performance regressions.
- **Security Objective:** Prevent operational disruptions, unexpected query plan degradation, data corruption, or application failures
  caused by untested database software updates.
- **Risk:** Applying patches directly to production without testing can trigger breaking schema changes, disable critical extensions,
  or alter query execution plans, resulting in severe application outages or data loss.
- **Applicability:** All database maintenance updates and patch deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect change control tickets for upcoming database patches; verify that staging test execution is documented.
  2. Review automated CI/CD staging test run results: confirm that end-to-end integration and regression suites passed against the
     patched staging database.
  3. Check execution plans for key performance-critical queries before and after patch application in staging;
     confirm no severe regressions.
  4. Verify that staging testing includes a simulated post-patch database service restart and connectivity check.
- **Expected Result:** Patches are validated in staging environments with passing automated test suites before production rollout.
- **Evidence:** Staging test execution reports, change management approval records, and performance benchmark comparison logs.
- **Remediation:** Mandate staging verification in change control policies; require automated integration test pass sign-off before
  authorizing production patch deployment.
- **References:** NIST SP 800-53 Rev. 5, CA-2, CM-3, CM-4, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PATCH-004 Zero-Downtime Rolling Patch Updates for Clustered Environments

- **Requirement:** High-availability (HA) database clusters, multi-node replica sets, and distributed database topologies MUST utilize
  rolling patch deployment strategies to apply security updates without interrupting application availability. The rolling update
  process MUST: (1) apply the patch to a standby/secondary replica node, (2) verify replica synchronization and health, (3) execute a
  controlled failover promoting the patched replica to primary, and (4) patch the former primary node.
- **Security Objective:** Enable timely security patch application on mission-critical, 24/7 databases without requiring planned
  business downtime.
- **Risk:** When patching requires full system downtime, organizations frequently defer security updates for months or years to avoid
  business disruption, leaving critical systems exposed to known exploits.
- **Applicability:** All clustered and replicated database architectures.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the documented rolling patch deployment runbook for the database cluster.
  2. Inspect historical change execution records for the last cluster patch; verify that standby nodes were patched sequentially before
     initiating controlled failover.
  3. Verify that application traffic experienced zero dropped transactions or that application connection poolers gracefully handled
     the momentary failover transition.
  4. Confirm that all nodes in the cluster report the identical, updated patch version upon maintenance completion.
- **Expected Result:** Clustered databases are patched via rolling updates with continuous service availability.
- **Evidence:** Rolling patch runbooks, maintenance execution logs, and post-patch cluster version status outputs.
- **Remediation:** Implement rolling patch procedures using cluster managers (e.g., Patroni switchover, Orchestrator graceful failover,
  MongoDB rolling maintenance).
- **References:** NIST SP 800-53 Rev. 5, CP-2, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PATCH-005 Third-Party Extension and Plugin Vulnerability Governance

- **Requirement:** Organizations MUST maintain a formal inventory of all third-party database extensions, plugins, foreign data wrappers
  (FDWs), and procedural language interpreters installed on database servers (e.g., PostGIS, `pg_repack`, MySQL auth plugins, MongoDB
  storage plugins). Installed extensions MUST be monitored for CVEs and updated in lockstep with the core database engine. Extensions
  that are no longer maintained, unapproved, or contain unpatched critical vulnerabilities MUST be dropped.
- **Security Objective:** Ensure that external binary modules running inside the database address space do not introduce unmanaged
  vulnerabilities or compromise database stability.
- **Risk:** Database extensions execute with the full privileges of the database process; vulnerabilities in third-party extensions
  (e.g., buffer overflows in spatial or image processing libraries) allow remote attackers to achieve host code execution.
- **Applicability:** All databases utilizing third-party extensions or plugins.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT extname, extversion FROM pg_extension;`.
  2. In MySQL, query `SELECT PLUGIN_NAME, PLUGIN_VERSION, PLUGIN_STATUS FROM information_schema.plugins WHERE PLUGIN_TYPE != 'BUILTIN';`.
  3. Compare installed extension versions against vendor latest releases and vulnerability catalogs.
  4. Verify that all installed extensions are documented in the approved software baseline.
  5. Check for deprecated or unmaintained extensions and confirm that an upgrade or removal plan exists.
- **Expected Result:** All active database extensions are approved, inventoried, and running supported, patched versions.
- **Evidence:** Extension catalog query outputs and software inventory documentation.
- **Remediation:** Execute `ALTER EXTENSION <name> UPDATE;` in PostgreSQL, update plugin libraries on disk, and drop unused or unmaintained
  extensions (`DROP EXTENSION <name>;`).
- **References:** NIST SP 800-53 Rev. 5, CM-7, CM-8, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PATCH-006 End-of-Life (EOL) Version Tracking and Major Upgrade Lifecycle

- **Requirement:** Organizations MUST maintain a lifecycle tracking registry documenting the official End-of-Life (EOL) and End-of-Support
  (EOS) dates for all deployed database engine major versions. Upgrade projects to supported major versions MUST be initiated at least
  6 months prior to the vendor EOL date. Production databases MUST NOT operate on database versions that have passed vendor end-of-life
  without an approved extended commercial support agreement and formal risk acceptance.
- **Security Objective:** Prevent databases from operating on abandoned software platforms that no longer receive security patches or
  vulnerability fixes from upstream maintainers.
- **Risk:** Running EOL database versions guarantees that newly discovered zero-day vulnerabilities will never be patched, exposing the
  system to permanent, unmitigated exploit risks.
- **Applicability:** All database deployments across the enterprise.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the database inventory: map running major versions against official vendor EOL roadmaps (e.g., PostgreSQL EOL schedule,
     MySQL release lifecycle, Microsoft SQL Server support lifecycle).
  2. Verify that no production database runs an EOL version (examples as of late 2026:
     PostgreSQL 14 or older — 13 reached EOL in November 2025 and 14 in November 2026 —
     MySQL 5.7, and SQL Server 2016 or older; always confirm against the current vendor
     lifecycle pages, since these examples age).
  3. Check the technology roadmap; confirm that upgrade projects are scheduled for any database version within 6 months of EOL.
  4. For any exception, verify that an active vendor extended security support contract is in place.
- **Expected Result:** All database instances run actively supported major versions; EOL systems are retired or upgraded.
- **Evidence:** Database version inventory lists, vendor EOL matrix references, and approved migration project plans.
- **Remediation:** Plan and execute major version upgrades (e.g., using `pg_upgrade`, AWS RDS blue/green deployments, or replication-based
  cutover) before vendor support concludes.
- **References:** NIST SP 800-53 Rev. 5, SA-22, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PATCH-007 Pre-Patch Backup Verification and Emergency Rollback Playbooks

- **Requirement:** Prior to applying any security patch, cumulative update, or major version upgrade, administrators MUST verify the
  creation and recoverability of a full database backup and storage snapshot. Patch deployment plans MUST document explicit, tested
  rollback procedures—including snapshot restoration steps, replica rebuild instructions, and application configuration rollback points—that
  can be executed within documented operational downtime windows if the patch fails.
- **Security Objective:** Guarantee operational resilience and rapid recovery capability if a software update introduces critical defects,
  corrupts database files, or fails during schema migration.
- **Risk:** Patching without verified backups or rollback plans risks unrecoverable database corruption, leaving teams unable to either
  complete the upgrade or restore the previous functioning state.
- **Applicability:** All database patching and maintenance operations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect change control tickets for database maintenance; confirm that pre-patch backup completion is a mandatory prerequisite gate.
  2. Verify that a full backup or storage snapshot was generated and verified immediately prior to patch execution.
  3. Review the documented rollback section of the patch plan: confirm that step-by-step restoration commands and rollback criteria
     are documented.
  4. In staging, review records of a simulated patch failure and rollback exercise; verify that the rollback restored the database to
     its pre-patch operational state.
- **Expected Result:** Full verified backups exist prior to patching; rollback procedures are documented and tested.
- **Evidence:** Pre-patch backup logs, change management rollback procedures, and staging rollback test transcripts.
- **Remediation:** Include mandatory backup creation and rollback runbooks in change request templates; block patch execution if pre-patch
  backups are missing or unverified.
- **References:** NIST SP 800-53 Rev. 5, CP-9, CP-10, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-PATCH-001 | Continuous Database Vulnerability Tracking and Security Advisory Monitoring | Required | NOT-TESTED | | | | |
| DB-PATCH-002 | Risk-Based Security Patch Remediation SLAs | Required | NOT-TESTED | | | | |
| DB-PATCH-003 | Pre-Production Staging Verification and Regression Testing | Required | NOT-TESTED | | | | |
| DB-PATCH-004 | Zero-Downtime Rolling Patch Updates for Clustered Environments | Required | NOT-TESTED | | | | |
| DB-PATCH-005 | Third-Party Extension and Plugin Vulnerability Governance | Required | NOT-TESTED | | | | |
| DB-PATCH-006 | End-of-Life (EOL) Version Tracking and Major Upgrade Lifecycle | Required | NOT-TESTED | | | | |
| DB-PATCH-007 | Pre-Patch Backup Verification and Emergency Rollback Playbooks | Required | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED

**Related checklists**

- [database-configuration-hardening.md](database-configuration-hardening.md) (`DB-HARDENING`)
- [database-backup-security.md](database-backup-security.md) (`DB-BACKUP`)
- [`database-availability-resilience.md`](database-availability-resilience.md) (`DB-AVAIL`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
