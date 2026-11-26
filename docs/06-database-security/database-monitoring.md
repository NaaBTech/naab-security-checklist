# Database Monitoring Security Checklist

## Metadata

- **Checklist ID:** DB-MONITOR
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

Continuous monitoring of database performance, resource utilization, and operational events is vital for maintaining high
availability, detecting emerging security incidents, and diagnosing abnormal workload behavior. While security auditing tracks
compliance and administrative attribution, performance and telemetry monitoring provides real-time operational visibility into query
execution rates, lock contention, connection pool exhaustion, slow queries, and anomalous transaction surges.
This checklist provides concrete, verifiable technical requirements for database monitoring systems. It mandates proactive telemetry
collection, connection threshold alerting, slow query profiling with parameter sanitization, deadlock detection, privileged event
alerting, and seamless integration with Security Operations Centers (SOC) and incident response automation.

## 2. Scope

**In scope**

- Real-time database engine telemetry, health metrics, and listener availability monitoring.
- Connection pool utilization, active connection spikes, and starvation alerting.
- Slow query logging, execution plan analysis, and performance schema data masking.
- Automated lock contention, blocked transaction, and deadlock detection.
- Real-time alerting on anomalous administrative operations (`DROP DATABASE`, mass table deletions, privilege elevations).
- Telemetry masking ensuring diagnostic schemas (`pg_stat_statements`, `performance_schema`) do not store plaintext secrets.
- Integration with application performance monitoring (APM) and centralized security incident response systems.

**Out of scope**

- Compliance and forensic audit logging is detailed in [`database-auditing.md`](database-auditing.md).
- Operating system security auditing and telemetry collection are governed in Domain 03 (`SRV-AUDIT` and `WND-EVT`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing database monitoring requires balancing deep diagnostic visibility against data exposure risks:

1. **Diagnostic Visibility vs. Secret Exposure:** Diagnostic facilities (e.g., PostgreSQL `pg_stat_statements`, MySQL
   `performance_schema`, SQL Server Query Store) capture query text for slow query analysis. If parameterized queries are not used,
   diagnostic tables store plaintext user passwords or credit card numbers, which can be read by any user with monitoring grants.
2. **Connection Pool and Starvation Metrics:** Sudden spikes in active connections often signify distributed denial of service (DDoS),
   connection pool leaks, or credential stuffing attacks. Proactive alerting on connection usage exceeding 80% of `max_connections`
   enables timely intervention before service denial.
3. **Deadlock and Lock Contention Tracking:** Lock contention blocks worker threads and exhausts connection slots. Automated deadlock
   graphs identify conflicting transactions, helping distinguish concurrency bugs from intentional row-locking denial of service.
4. **Anomalous Behavioral Alerts:** Beyond standard infrastructure metrics, monitoring systems must evaluate behavioral anomalies—such
   as an unexpected drop in transactions, queries scanning millions of rows, or mass data modifications during off-peak hours.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative or monitoring query privileges (`pg_monitor`, `PROCESS`, `VIEW SERVER STATE`).
- Access to database performance schema configurations (`postgresql.conf`, `my.cnf`, Query Store properties).
- Access to enterprise monitoring platforms (Prometheus, Datadog, New Relic, Dynatrace, CloudWatch).
- Inspection of active alert rules, notification routing (PagerDuty, Slack), and escalation policies.
- Query interface access to performance catalog views (`pg_stat_activity`, `sys.dm_exec_requests`).

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-MONITOR-001 Real-Time Engine Telemetry and Listener Availability Probing

- **Requirement:** Database engines MUST be monitored continuously via automated, low-overhead health probes and telemetry agents.
  Monitoring probes MUST execute lightweight synthetic transactions (e.g., `SELECT 1;`) at intervals not exceeding 30 seconds to
  verify listener availability, socket responsiveness, and query execution capability. Synthetic probes MUST connect through the same
  network interfaces and TLS configurations as production applications.
- **Security Objective:** Provide continuous, real-time verification of database listener health and immediate notification upon
  daemon crashes, network unreachability, or socket exhaustion.
- **Risk:** Relying solely on operating system process monitoring fails to detect internal engine deadlocks, frozen listeners, or
  connection starvation where the daemon is running but cannot accept client queries.
- **Applicability:** All production database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the monitoring configuration (e.g., Prometheus Blackbox exporter, Datadog database integration, AWS Route 53 health check).
  2. Verify that the health probe connects to the database listener port over TLS and executes a query (e.g., `SELECT 1`).
  3. Verify that probe execution frequency is set to <= 30 seconds with a failure threshold of 2-3 consecutive attempts.
  4. Temporarily block the probe connection in a test environment; verify that the monitoring platform fires a high-severity alert
     within 60 seconds.
- **Expected Result:** Synthetic health probes verify end-to-end database connectivity every 30 seconds; outages trigger alerts immediately.
- **Evidence:** Monitoring agent configuration files, alert history logs, and synthetic probe uptime metrics.
- **Remediation:** Configure automated health probes in monitoring tools (e.g., Datadog, Prometheus) executing `SELECT 1` over TLS.
- **References:** NIST SP 800-53 Rev. 5, CP-2, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-MONITOR-002 Connection Pool Saturation and Concurrency Alerting

- **Requirement:** Database monitoring systems MUST track active, idle, and waiting client connections in real time. Automated alerts
  MUST trigger when active connections exceed 75% (warning) and 85% (critical) of the maximum allowable connection limit
  (`max_connections`). Alerting MUST also trigger when connection wait queues or connection acquisition times in application connection
  poolers exceed documented baseline thresholds.
- **Security Objective:** Prevent connection starvation and denial of service by alerting operators to sudden connection spikes,
  connection pooling leaks, or runaway thread allocation.
- **Risk:** Unmonitored connection spikes rapidly exhaust all available database worker processes; once `max_connections` is reached,
  the database rejects all subsequent application requests, causing cascading application failures.
- **Applicability:** All production databases and connection poolers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT count(*), state FROM pg_stat_activity GROUP BY state;`.
  2. In MySQL, query `SHOW GLOBAL STATUS LIKE 'Threads_connected';` and compare against `@@max_connections`.
  3. Inspect monitoring alert rules (e.g., Prometheus alert on `pg_stat_activity_count / pg_settings_max_connections > 0.75`).
  4. Review alert notification routing to confirm alerts are dispatched to the primary database operations channel.
- **Expected Result:** Active connections are tracked continuously; alerts fire when connection utilization reaches 75% and 85%.
- **Evidence:** Connection count monitoring graphs, alert rule definitions, and metric export configurations.
- **Remediation:** Implement Prometheus alert rules for connection saturation, adjust connection pooler maximums (e.g., PgBouncer),
  and configure client-side connection pooling to limit concurrent database threads.
- **References:** NIST SP 800-53 Rev. 5, SC-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-MONITOR-003 Slow Query Profiling and Query Performance Sanitization

- **Requirement:** Database systems MUST configure slow query logging and query execution profiling to identify inefficient, unindexed,
  or resource-intensive queries. The slow query threshold MUST be set based on workload baselines (typically between 500ms and 2000ms).
  Slow query logs and performance tracking views (`pg_stat_statements`, MySQL `slow_query_log`, SQL Server Query Store) MUST sanitize
  or normalize literal values to prevent sensitive data (passwords, card numbers, personal data) from persisting in cleartext logs.
- **Security Objective:** Enable performance optimization and query denial-of-service diagnosis while preventing diagnostic logs from
  leaking confidential parameter values.
- **Risk:** Slow queries consuming 100% CPU degrade database throughput; however, un-sanitized query logging captures customer data
  and credentials in plaintext log files that are widely accessible to developers and tools.
- **Applicability:** All production database engines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, inspect `postgresql.conf` for `log_min_duration_statement` (e.g., `1000` for 1s) and verify `pg_stat_statements`
     is configured with normalized query hashes.
  2. In MySQL, verify `slow_query_log = ON`, `long_query_time = 1`, and `log_slow_admin_statements = ON`.
  3. In SQL Server, check that Query Store is enabled: `SELECT actual_state_desc FROM sys.database_query_store_options;`.
  4. Execute a slow query containing test parameter literals; inspect the slow query log and confirm literal parameters are either
     normalized (`$?` or `$1`) or that the query was executed via prepared statements.
- **Expected Result:** Queries exceeding duration thresholds are logged; query texts are normalized to prevent parameter leakage.
- **Evidence:** Configuration parameter outputs, sample slow query log excerpts demonstrating parameter normalization,
  and Query Store status.
- **Remediation:** Configure `log_min_duration_statement = 1000` in PostgreSQL, enable `slow_query_log` in MySQL, and enforce
  parameterized queries in application code.
- **References:** NIST SP 800-53 Rev. 5, AU-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.2.5 — <https://asvs.owasp.org/>

### DB-MONITOR-004 Automated Lock Contention, Blocked Query, and Deadlock Detection

- **Requirement:** Database monitoring systems MUST continuously inspect active locks and transaction wait states to detect blocking
  chains and deadlocks. Automated alerts MUST trigger when a transaction remains blocked for longer than a documented threshold
  (e.g., blocked > 30 seconds). Database engines MUST log detailed deadlock graphs (including session IDs, blocked statement texts,
  held locks, and victim transaction details) to local diagnostic logs for root-cause analysis.
- **Security Objective:** Rapidly detect and resolve concurrency bottlenecks, resource contention, or intentional lock-holding denial
  of service attacks.
- **Risk:** Long-running uncommitted transactions or lock-holding attacks block application worker threads, leading to widespread
  application timeouts and database connection exhaustion.
- **Applicability:** All production relational databases supporting concurrent transactional workloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, verify `log_lock_waits = on` and `deadlock_timeout` (typically 1s) in `postgresql.conf`.
  2. In SQL Server, check that deadlock logging is enabled via Extended Events or trace flag 1222.
  3. In MySQL, execute `SHOW ENGINE INNODB STATUS;` and inspect the `LATEST DETECTED DEADLOCK` section.
  4. Simulate a blocking scenario in a test environment; verify that the database engine logs a lock wait warning when the wait duration
     exceeds the configured threshold.
  5. Confirm that the monitoring platform triggers an alert when blocked processes exceed the threshold.
- **Expected Result:** Lock waits and deadlocks are automatically logged with complete transaction graphs and trigger monitoring alerts.
- **Evidence:** Database configuration settings, simulated deadlock log extracts, and monitoring alert notifications.
- **Remediation:** Set `log_lock_waits = on` in PostgreSQL, enable Extended Events deadlock tracking in SQL Server, and configure
  application transaction timeouts.
- **References:** NIST SP 800-53 Rev. 5, SC-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-MONITOR-005 Immediate Alerting on High-Impact Administrative Operations

- **Requirement:** Database monitoring systems MUST integrate with audit streams or activity monitors to fire immediate, high-priority
  security alerts upon the execution of dangerous or high-impact administrative commands. Monitored events MUST include: dropping
  databases or tables (`DROP DATABASE`, `DROP TABLE`), truncating tables (`TRUNCATE`), granting superuser privileges (`GRANT ALL`,
  adding members to `sysadmin`/`SUPERUSER`), disabling security controls (disabling TDE, disabling auditing), and altering replication
  configurations.
- **Security Objective:** Provide real-time notification to security engineering and operations upon unauthorized destructive actions
  or administrative privilege escalation.
- **Risk:** Attackers or malicious insiders executing destructive commands can delete entire datasets within seconds; without real-time
  alerting, incident response teams are alerted only after application users report outages.
- **Applicability:** All production database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM correlation rules and monitoring alert specifications targeting database DDL and DCL event codes.
  2. Verify that alert rules exist for `DROP`, `TRUNCATE`, and privilege elevation statements.
  3. Execute a test DDL statement in a non-production instance (e.g., `CREATE TABLE canary_test (id int); DROP TABLE canary_test;`).
  4. Confirm that the security monitoring system triggers a real-time alert (via email, PagerDuty, or security chat) within 60 seconds
     identifying the principal, statement, and timestamp.
- **Expected Result:** High-impact administrative commands generate immediate high-priority alerts to security personnel.
- **Evidence:** SIEM correlation rule configurations, alert notification payloads, and test execution transcripts.
- **Remediation:** Configure event stream rules in SIEM or database activity monitoring (DAM) appliances to trigger urgent notifications
  on all `DROP`, `TRUNCATE`, and superuser grant statements.
- **References:** NIST SP 800-53 Rev. 5, AU-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-MONITOR-006 Storage Capacity, Disk Growth, and Tablespace Headroom Monitoring

- **Requirement:** Database monitoring systems MUST monitor storage volume capacity, tablespace utilization, transaction log disk space,
  and cloud storage auto-growth headroom. Automated warning alerts MUST trigger when available storage falls below 20%, and critical
  alerts MUST trigger when storage falls below 10% (or less than a documented minimum gigabyte threshold, such as 50 GB). Alerts MUST
  track the daily rate of storage growth to project disk exhaustion timelines.
- **Security Objective:** Prevent unexpected database crashes, transaction rollback failures, or database corruption caused by
  abrupt disk space exhaustion.
- **Risk:** When a database server runs out of disk space, active transactions fail abruptly, write-ahead logs cannot flush, and the
  database daemon terminates, potentially causing transaction log corruption and prolonged downtime.
- **Applicability:** All database storage volumes, data partitions, and transaction log directories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query database storage utilization views: in PostgreSQL check `pg_database_size()` and `pg_tablespace_size()`; in SQL Server
     execute `sys.dm_db_file_space_usage`.
  2. Inspect monitoring dashboards to confirm active disk space tracking on database partitions (`/var/lib/postgresql`, `E:\MSSQL\Data`).
  3. Verify that alert rules trigger at 80% and 90% disk utilization thresholds.
  4. For cloud databases (AWS RDS, Azure SQL), verify that storage auto-scaling is enabled with a defined maximum storage limit.
- **Expected Result:** Disk space and tablespace utilization are monitored continuously with multi-tier threshold alerts.
- **Evidence:** Disk capacity monitoring graphs, alert rule definitions, and cloud auto-scaling configuration parameters.
- **Remediation:** Configure disk space alert thresholds in monitoring systems, enable cloud storage auto-growth with defined maximums,
  and establish automated temporary file cleanup jobs.
- **References:** NIST SP 800-53 Rev. 5, CP-2, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-MONITOR-007 Access Control and Principle of Least Privilege for Monitoring Agents

- **Requirement:** Monitoring agents, APM collectors, and performance telemetry probes MUST connect to the database using dedicated
  monitoring accounts configured with the absolute minimum privileges required to collect performance metrics. Monitoring accounts
  MUST NOT be granted superuser privileges (`SUPERUSER`, `sysadmin`, `ALL PRIVILEGES`) and MUST NOT be granted read or write permissions
  on user business tables. Vendor-provided read-only monitoring roles (e.g., PostgreSQL `pg_monitor` or `pg_read_all_stats`, SQL Server
  `VIEW SERVER STATE`, MySQL `PROCESS, REPLICATION CLIENT`) MUST be enforced.
- **Security Objective:** Confine the blast radius if monitoring agent credentials or configuration files are compromised on host
  servers or container clusters.
- **Risk:** Granting administrative or broad read access to monitoring agents means a compromise of the monitoring tool (or an APM
  agent configuration leak) exposes all database tables and customer records to attackers.
- **Applicability:** All monitoring agent credentials and APM database integration accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT rolname, rolsuper FROM pg_roles WHERE rolname = '<monitor_user>';` and confirm `rolsuper = false`;
     verify membership is restricted to `pg_monitor` or `pg_read_all_stats`.
  2. In SQL Server, query `sys.server_permissions` for the monitoring login; confirm it possesses `VIEW SERVER STATE` and
     `VIEW ANY DEFINITION`, but is absent from `sysadmin`.
  3. In MySQL, query `SHOW GRANTS FOR '<monitor_user>'@'<host>';` and confirm privileges are limited to `PROCESS, REPLICATION CLIENT`.
  4. Attempt to execute `SELECT * FROM customer_data;` using the monitoring account; confirm immediate permission denied error.
- **Expected Result:** Monitoring account possesses minimal diagnostic privileges; user table access and superuser rights are absent.
- **Evidence:** Query outputs from role and grant catalog views, and test query execution transcripts demonstrating blocked table reads.
- **Remediation:** Revoke administrative privileges from monitoring accounts and grant vendor-standard monitoring roles (e.g.,
  `GRANT pg_monitor TO datadog_user;` in PostgreSQL).
- **References:** NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-MONITOR-001 | Real-Time Engine Telemetry and Listener Availability Probing | Required | NOT-TESTED | | | | |
| DB-MONITOR-002 | Connection Pool Saturation and Concurrency Alerting | Required | NOT-TESTED | | | | |
| DB-MONITOR-003 | Slow Query Profiling and Query Performance Sanitization | Required | NOT-TESTED | | | | |
| DB-MONITOR-004 | Automated Lock Contention, Blocked Query, and Deadlock Detection | Required | NOT-TESTED | | | | |
| DB-MONITOR-005 | Immediate Alerting on High-Impact Administrative Operations | Required | NOT-TESTED | | | | |
| DB-MONITOR-006 | Storage Capacity, Disk Growth, and Tablespace Headroom Monitoring | Required | NOT-TESTED | | | | |
| DB-MONITOR-007 | Access Control and Principle of Least Privilege for Monitoring Agents | Required | NOT-TESTED | | | | |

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
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [`database-auditing.md`](database-auditing.md) (`DB-AUDIT`)
- [`database-availability-resilience.md`](database-availability-resilience.md) (`DB-AVAIL`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
