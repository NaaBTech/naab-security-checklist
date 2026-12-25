# Database Replication Security Checklist

## Metadata

- **Checklist ID:** DB-REPLICATION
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

High-availability database architectures, distributed database clusters, and read-scaling topologies rely on continuous replication
mechanisms to synchronize transactions from primary instances to standby replicas. Because replication streams transmit every committed
transaction—including schema definitions, administrative commands, and plain business records—unsecured replication feeds represent a
critical attack surface. Attackers with network visibility can mirror the entire database, inject rogue replica nodes into the cluster,
or execute unauthorized write transactions directly on read replicas.
This checklist provides verifiable technical requirements for securing database replication links. It establishes controls for
mandatory transport-layer encryption, dedicated least-privilege replication credentials, read-only enforcement on secondary nodes,
replication lag alerting, cluster membership authentication, binlog retention bounds, and split-brain containment.

## 2. Scope

**In scope**

- Transport-layer security (TLS 1.3 / 1.2) and mutual authentication for all inter-node replication feeds and cluster traffic.
- Dedicated least-privilege replication service accounts decoupled from administrative and application database roles.
- Mandatory read-only enforcement (`read_only` / `super_read_only` / `default_transaction_read_only`) on read replica instances.
- Continuous replication lag monitoring, heartbeat synchronization, and delay alerting.
- Cluster membership authentication, cluster secret tokens, and cryptographic node enrollment.
- Write-ahead log (WAL) and binary log (binlog) storage retention bounds and replication slot protection.
- Fencing mechanisms, quorum-based voting, and split-brain prevention protocols.

**Out of scope**

- General database network isolation and subnet boundaries are governed in `database-network-exposure.md`.
- Application-level high-availability failover routing is detailed in `database-availability-resilience.md`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing database replication requires defense-in-depth across the data transmission and cluster membership planes:

1. **Replication Protocol Encryption:** Replication streams exchange continuous streams of raw database changes. Physical streaming
   replication (PostgreSQL `pg_wal`), logical decoding, MySQL binlog replication, and SQL Server Always On Availability Group endpoints
   must be encapsulated in TLS with certificate chain verification.
2. **Dedicated Replication Principals:** Database replication must never execute under superuser credentials (`postgres`, `sa`, `root`).
   Dedicated accounts restricted solely to replication privileges (e.g., `REPLICATION` attribute in PostgreSQL, `REPLICATION SLAVE`
   in MySQL) limit the impact if replication credentials are leaked.
3. **Standby Immutability:** Secondary read replicas must strictly prohibit write operations. In MySQL, setting `read_only = ON` and
   `super_read_only = ON` ensures that even accounts with administrative privileges cannot inadvertently or maliciously insert,
   update, or drop data on a replica node.
4. **Split-Brain Mitigation:** Network partitions can isolate cluster nodes, leading multiple nodes to claim primary leadership.
   Enforcing odd-numbered quorum nodes (or witness/arbiter daemons) and automated STONITH ("Shoot The Other Node In The Head") fencing
   prevents split-brain data divergence and conflicting writes.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on primary and standby database nodes.
- Access to database cluster configuration files (`postgresql.conf`, `pg_hba.conf`, `my.cnf`, MongoDB replica set configuration).
- Network packet inspection or diagnostic query interfaces to verify replication transport security.
- Query interface access to replication monitoring catalog views (`pg_stat_replication`, `SHOW REPLICA STATUS`).
- Access to cluster management consoles (Patroni, Pacemaker/Corosync, Orchestrator, MongoDB Ops Manager).

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-REPLICATION-001 Mandatory Transport Encryption and Mutual TLS for Replication Links

- **Requirement:** All replication channels, synchronization feeds, and inter-node cluster communications MUST be encrypted using
  TLS protocol version 1.3 or TLS 1.2 with mutual authentication (mTLS). Unencrypted replication streams across internal networks
  MUST be strictly prohibited. Standby replica nodes MUST validate the primary server's X.509 certificate against an internal PKI trust
  anchor, and the primary server MUST verify the client certificate presented by the replica node before streaming WAL/binlog data.
- **Security Objective:** Guarantee that transactional changes in flight cannot be intercepted, monitored, or tampered with by network
  eavesdroppers, and prevent unauthorized rogue nodes from tapping replication feeds.
- **Risk:** Plaintext replication allows any attacker with local network access (or a compromised host in the same subnet) to capture
  every database transaction, extracting sensitive customer data, passwords, and tokens without connecting to the database engine.
- **Applicability:** All clustered, distributed, or replicated database architectures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect primary replication connection configuration on standby nodes:
     - In PostgreSQL, check `primary_conninfo` in `postgresql.conf` for `sslmode=verify-full`, `sslcert`, and `sslkey`.
     - In MySQL, query `SELECT * FROM performance_schema.replication_connection_configuration;` and verify `SSL_ALLOWED = 'YES'`
       and `SSL_VERIFY_SERVER_CERT = 'YES'`.
     - In MongoDB, verify `net.tls.clusterFile` and `net.tls.mode: requireTLS`.
  2. Inspect primary server authentication rules: in PostgreSQL verify `pg_hba.conf` allows replication connections strictly via
     `hostssl ... clientcert=verify-full`.
  3. Capture network traffic on the replication port using `tcpdump`; confirm all payload packets contain TLS Application Data records.
- **Expected Result:** Replication links enforce TLS 1.3/1.2 with mutual certificate validation; unencrypted replication is blocked.
- **Evidence:** Replication configuration settings, `pg_hba.conf` rules, and packet capture transcripts demonstrating TLS encapsulation.
- **Remediation:** Configure `sslmode=verify-full` and client certificates in `primary_conninfo`, enable `require_secure_transport = ON`
  in MySQL, and enforce `hostssl` in PostgreSQL `pg_hba.conf`.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>

### DB-REPLICATION-002 Dedicated Least-Privilege Replication User Accounts

- **Requirement:** Database replication MUST execute under dedicated service accounts restricted strictly to necessary replication
  privileges. The replication account MUST NOT possess superuser privileges (`SUPERUSER`, `ALL PRIVILEGES`, `sysadmin`), MUST NOT
  possess DDL execution rights, and MUST NOT be granted access to user tables or administrative procedures. Authentication credentials
  for replication accounts MUST be stored in secure vaults and rotated regularly.
- **Security Objective:** Restrict the blast radius if replication credentials or connection strings are exposed in configuration
  files, preventing an attacker from executing arbitrary queries or taking over the primary database.
- **Risk:** Using administrative superuser accounts (such as `postgres` or `root`) for replication grants an attacker who discovers
  replication configuration settings complete administrative control over the entire database estate.
- **Applicability:** All database replication configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT rolname, rolsuper, rolreplication FROM pg_roles WHERE rolname = '<repl_user>';` and confirm
     `rolreplication = true` and `rolsuper = false`.
  2. In MySQL, execute `SHOW GRANTS FOR '<repl_user>'@'<host>';` and confirm privileges are limited strictly to `REPLICATION SLAVE`
     and `REPLICATION CLIENT`.
  3. Attempt an unauthorized query (e.g., `SELECT * FROM sensitive_table;` or `CREATE TABLE test (id int);`) using the replication
     account credentials; verify that permission denied errors are returned.
- **Expected Result:** Replication account holds only replication privileges; superuser and object manipulation privileges are absent.
- **Evidence:** Query outputs from `pg_roles` or `SHOW GRANTS`, and test execution transcripts demonstrating blocked
  non-replication queries.
- **Remediation:** Create a dedicated user with minimal privileges (e.g., `CREATE USER replicator WITH REPLICATION PASSWORD '...';` in
  PostgreSQL; `GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%'` in MySQL), and update replication configs to use this account.
- **References:** NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-REPLICATION-003 Strict Read-Only Enforcement on Standby Replicas

- **Requirement:** Standby read-replica instances MUST enforce strict read-only mode to prevent rogue, unintended, or malicious data
  modifications. Configurations MUST ensure that even privileged administrative users cannot accidentally write data directly to a
  standby node. In MySQL / MariaDB, `read_only = ON` and `super_read_only = ON` MUST be configured. In PostgreSQL, read replicas
  MUST operate as hot standbys with `default_transaction_read_only = on`. In SQL Server, secondary availability replicas MUST be
  configured as `READ_ONLY` routing targets.
- **Security Objective:** Guarantee data consistency across the cluster and prevent data drift, split-brain divergence, or malicious
  tampering on secondary instances.
- **Risk:** If a standby replica permits writes, applications or administrators misdirected to the standby can insert or alter records,
  causing catastrophic data divergence, replication errors, and data loss upon failover.
- **Applicability:** All read replica and standby database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MySQL read replicas, execute `SHOW VARIABLES LIKE '%read_only%';` and confirm both `read_only` and `super_read_only` are `ON`.
  2. In PostgreSQL read replicas, execute `SELECT pg_is_in_recovery();` and confirm `true`.
  3. Attempt an `INSERT`, `UPDATE`, or `DROP TABLE` statement from an administrative session connected to the standby instance.
  4. Verify that the database engine rejects the transaction with an error indicating that the server is read-only.
- **Expected Result:** Standby instances strictly reject all write transactions, even from privileged accounts.
- **Evidence:** Database configuration query results and terminal transcripts demonstrating blocked write operations on the replica.
- **Remediation:** Configure `super_read_only = ON` and `read_only = ON` in MySQL `my.cnf`, or verify `hot_standby = on` in PostgreSQL.
- **References:** NIST SP 800-53 Rev. 5, AC-3, CM-7, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-REPLICATION-004 Continuous Replication Lag Monitoring and Heartbeat Alerting

- **Requirement:** Database clusters MUST implement continuous monitoring and automated alerting for replication lag (measured in bytes,
  log sequence numbers, and elapsed seconds). Alerts MUST trigger when replication delay exceeds documented Recovery Point Objective (RPO)
  thresholds (e.g., lag > 60 seconds or > 100 MB). Replication monitoring probes MUST verify end-to-end heartbeat writes from primary to
  replicas, ensuring stalled replication streams are detected immediately.
- **Security Objective:** Prevent silent replication stalls and ensure that secondary standby instances remain sufficiently synchronized
  to support failover without violating data loss guarantees.
- **Risk:** Silent replication failure or accumulating lag leaves standby nodes hours or days behind primary state; if the primary
  fails, the organization is forced to choose between massive data loss or extended service downtime.
- **Applicability:** All production database replication topologies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `pg_stat_replication`:
     `SELECT application_name, client_addr, state, sync_state,`
     `pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS lag_bytes FROM pg_stat_replication;`
  2. In MySQL, query `SHOW REPLICA STATUS;` and inspect `Seconds_Behind_Source`.
  3. Verify that monitoring agents (e.g., Prometheus `postgres_exporter`, Datadog, CloudWatch) collect replication lag metrics.
  4. Inspect alert rule definitions in the monitoring system; confirm that active alert rules notify on-call engineers when lag exceeds
     the defined threshold.
  5. Check replication heartbeat tools (e.g., `pt-heartbeat`) to confirm active heartbeat generation and timestamp tracking.
- **Expected Result:** Replication lag is continuously measured; alerts trigger automatically upon delay threshold breaches.
- **Evidence:** Replication status query results, monitoring dashboard graphs, and alert configuration rule manifests.
- **Remediation:** Configure `postgres_exporter` or `mysqld_exporter` with Prometheus alert rules for `pg_stat_replication_lag` and
  `Seconds_Behind_Source`, and tune network bandwidth and replica hardware resources.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-REPLICATION-005 Cluster Membership Authentication and Cryptographic Node Enrollment

- **Requirement:** Database clustering and consensus software (e.g., MongoDB replica sets, MySQL Group Replication, Cassandra, Patroni,
  CockroachDB) MUST enforce strong authentication for all nodes joining or participating in the cluster. Nodes MUST present a shared
  cryptographic key file (`keyFile`), internal PKI certificates, or token-based cluster credentials. Unauthenticated node enrollment,
  promiscuous gossip listeners, and automatic acceptance of unknown nodes MUST be strictly prohibited.
- **Security Objective:** Prevent rogue, compromised, or unauthorized server instances from attaching to the database cluster and
  replicating sensitive data or voting in cluster leader elections.
- **Risk:** In loosely configured clusters, an attacker with local network access can start a rogue database instance, join the cluster,
  replicate the complete database, and disrupt consensus voting.
- **Applicability:** All clustered and distributed database technologies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MongoDB, inspect `mongod.conf` for `security.keyFile` or `security.clusterAuthMode: x509`.
  2. Verify that the key file on disk enforces restrictive permissions (`0400` or `0600`) owned strictly by the database service user.
  3. In MySQL Group Replication, verify `group_replication_ssl_mode = REQUIRED` and `group_replication_recovery_ssl_mode = REQUIRED`.
  4. Attempt to connect a simulated unauthenticated node or node with an invalid key file to the cluster; confirm rejection.
- **Expected Result:** Database cluster strictly authenticates all nodes via certificates or key files; unauthorized node join is blocked.
- **Evidence:** Cluster configuration files, key file permission listings, and test node rejection logs.
- **Remediation:** Deploy `security.keyFile` across all MongoDB cluster nodes, or enforce x.509 cluster certificate authentication
  in MySQL Group Replication and Patroni.
- **References:** NIST SP 800-53 Rev. 5, IA-2, IA-3, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-REPLICATION-006 Write-Ahead Log Retention Bounds and Replication Slot Protection

- **Requirement:** Primary database instances MUST configure upper bounds on write-ahead log (WAL) and binary log (binlog) retention
  to prevent disconnected or stalled replicas from exhausting all available disk space on the primary host. Where replication slots are
  used (e.g., PostgreSQL physical or logical replication slots), administrators MUST configure maximum slot sizes
  (`max_slot_wal_keep_size`) and automated monitoring to drop or invalidate inactive slots before storage exhaustion occurs.
- **Security Objective:** Protect primary database operational availability by preventing stalled replica connections from causing
  primary disk full outages.
- **Risk:** If a standby replica disconnects or falls behind, an unconstrained replication slot on the primary retains all subsequent
  WAL files, rapidly consuming 100% of primary storage and crashing the production database.
- **Applicability:** All database engines utilizing replication slots, transaction log retention, or binary log replication.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, inspect `postgresql.conf` for `max_slot_wal_keep_size > 0` (e.g., `100GB` or appropriate bound).
  2. In PostgreSQL, query `pg_replication_slots`:
     `SELECT slot_name, active, wal_status,`
     `pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained_size FROM pg_replication_slots;`
  3. In MySQL, verify `binlog_expire_logs_seconds` or `max_binlog_size` configuration settings.
  4. Verify that disk space alerting triggers at 80% and 90% disk utilization on primary WAL partitions.
- **Expected Result:** Replication slots have hard maximum size bounds; binlogs expire automatically; disk space is protected.
- **Evidence:** Database configuration settings, replication slot catalog queries, and disk space alert manifests.
- **Remediation:** Set `max_slot_wal_keep_size = '50GB'` in PostgreSQL `postgresql.conf`, set `binlog_expire_logs_seconds = 259200` (3 days)
  in MySQL, and configure alerts for inactive replication slots.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>

### DB-REPLICATION-007 Split-Brain Mitigation, Quorum Governance, and Node Fencing

- **Requirement:** High-availability database clusters MUST deploy quorum-based consensus mechanisms and automated node fencing (such
  as STONITH, cloud instance termination, or network isolation) to prevent split-brain conditions during network partitioning.
  Cluster configurations MUST require a strict majority (e.g., 2-of-3 or 3-of-5 nodes) to elect a primary leader. Replicas that lose
  quorum MUST automatically demote themselves to read-only or terminate their client-facing listener interfaces.
- **Security Objective:** Eliminate the risk of divergent writes, duplicate primary leaders, and conflicting transactional histories
  during network partitions or infrastructure failures.
- **Risk:** In a split-brain scenario, two independent nodes believe they are the legitimate primary, accepting conflicting writes
  from different application instances and leading to irreconcilable data corruption and audit breakdown.
- **Applicability:** All automated failover and clustered database environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review cluster architecture documentation: verify an odd number of voting members (e.g., 3 nodes or 2 nodes + 1 witness/arbiter).
  2. Inspect cluster manager configuration (e.g., Patroni `dcs` settings, Orchestrator `Raft`, MongoDB replica set configuration).
  3. Simulate a network partition isolating the primary from all other nodes; verify that the isolated node immediately steps down from
     primary leadership and becomes read-only.
  4. Verify that remaining majority nodes elect a single new primary without manual intervention.
  5. Confirm that fencing mechanisms (e.g., AWS API instance reboot/stop or STONITH) execute to isolate the failed node.
- **Expected Result:** Majority quorum is enforced; isolated primary nodes step down automatically; split-brain is prevented.
- **Evidence:** Cluster topology configuration exports, failover simulation logs, and consensus quorum settings.
- **Remediation:** Deploy an odd-numbered quorum topology (add an arbiter if operating 2 data nodes), configure Patroni with DCS
  (etcd/Consul), and enable automated node fencing.
- **References:** NIST SP 800-53 Rev. 5, CP-2, CP-10, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-REPLICATION-001 | Mandatory Transport Encryption and Mutual TLS for Replication Links | Required | NOT-TESTED | | | | |
| DB-REPLICATION-002 | Dedicated Least-Privilege Replication User Accounts | Required | NOT-TESTED | | | | |
| DB-REPLICATION-003 | Strict Read-Only Enforcement on Standby Replicas | Required | NOT-TESTED | | | | |
| DB-REPLICATION-004 | Continuous Replication Lag Monitoring and Heartbeat Alerting | Required | NOT-TESTED | | | | |
| DB-REPLICATION-005 | Cluster Membership Authentication and Cryptographic Node Enrollment | Required | NOT-TESTED | | | | |
| DB-REPLICATION-006 | Write-Ahead Log Retention Bounds and Replication Slot Protection | Required | NOT-TESTED | | | | |
| DB-REPLICATION-007 | Split-Brain Mitigation, Quorum Governance, and Node Fencing | Required | NOT-TESTED | | | | |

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

- NIST SP 800-52 Guidelines for TLS Implementations (Rev. 2, under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License

**Related checklists**

- [database-network-exposure.md](database-network-exposure.md) (`DB-NETWORK`)
- [encryption-in-transit.md](encryption-in-transit.md) (`DB-ENCTRANSIT`)
- [`database-availability-resilience.md`](database-availability-resilience.md) (`DB-AVAIL`)
- [`database-monitoring.md`](database-monitoring.md) (`DB-MONITOR`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
