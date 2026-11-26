# Database Availability and Resilience Security Checklist

## Metadata

- **Checklist ID:** DB-AVAIL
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

Database availability is an essential pillar of information security, ensuring that authorized principals and business services
maintain timely, reliable access to critical data assets. Threat actors routinely target database availability through distributed
denial-of-service (DDoS) traffic surges, connection starvation attacks, storage exhaustion exploits, and resource-heavy queries.
Furthermore, infrastructure hardware failures, network partitioning, and physical data center outages can cause sudden cluster
failure if high-availability architectures and disaster recovery mechanisms are not rigorously designed, configured, and tested.
This checklist establishes verifiable technical requirements for database availability and operational resilience. It mandates
multi-zone clustering with automated failover, connection pool resilience, split-brain protection, storage auto-growth bounds,
cross-region disaster recovery readiness, and empirical RTO/RPO validation drills.

## 2. Scope

**In scope**

- High-availability (HA) database clustering across multiple availability zones or physical server racks.
- Automated health probing, seamless primary failover orchestration, and standby promotion.
- Application client connection pool resilience, graceful connection draining, and fast retry logic.
- Quorum consensus voting, automated node fencing, and split-brain mitigation during network partitions.
- Automated storage expansion, tablespace growth limits, and disk space exhaustion prevention.
- Cross-region disaster recovery (DR) standby architecture and warm standby synchronization.
- Scheduled empirical failover drills validating Recovery Time Objectives (RTO) and Recovery Point Objectives (RPO).

**Out of scope**

- Low-level binary replication protocol mechanics are detailed in `database-replication-security.md`.
- Enterprise-wide business continuity management is governed in Domain 14 (`BDR`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Architecting resilient database systems requires multi-layered availability safeguards:

1. **Multi-Availability Zone Redundancy:** Database instances must be distributed across distinct physical availability zones (AZs)
   with independent power, cooling, and network infrastructure. Synchronous replication within a cloud region guarantees zero data
   loss (RPO = 0) upon sudden hardware or zone failure.
2. **Automated Failover Orchestration:** High-availability cluster managers (e.g., Patroni, Orchestrator, AWS RDS Multi-AZ, Azure SQL
   Failover Groups) continuously monitor primary node health. If the primary becomes unresponsive, the cluster automatically promotes
   the most synchronized standby replica and updates DNS or connection routing within 30 to 60 seconds.
3. **Connection Draining and Driver Retry:** When a failover occurs, application connection poolers (PgBouncer, ProxySQL, HikariCP)
   must gracefully close severed connections, buffer client queries during the switchover window, and re-establish sessions to the new
   primary without exposing connection drop errors to end users.
4. **Disaster Recovery (DR) vs. High Availability (HA):** While HA protects against local hardware and zone failures within a single
   region, DR provides cross-region asynchronous replication to an independent geography, ensuring recovery if a regional catastrophic
   outage or cloud platform disruption occurs.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on database cluster nodes and high-availability orchestrators.
- Access to cloud infrastructure console, VPC routing, and multi-AZ deployment configurations.
- Access to client application connection pool configurations (HikariCP, PgBouncer, ProxySQL).
- Historical failover event logs, maintenance logs, and disaster recovery exercise reports.
- Execution of controlled simulated primary failover tests in staging environments.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-AVAIL-001 Multi-Availability Zone Redundant Architecture

- **Requirement:** Production databases supporting critical business services MUST be deployed in a multi-node, redundant architecture
  spanning at least two physically distinct Availability Zones (AZs) or independent data center failure domains. The architecture MUST
  maintain at least one synchronously synchronized standby replica capable of assuming primary leadership immediately upon primary
  host failure. Cloud-managed database services (e.g., AWS RDS, Azure SQL, GCP Cloud SQL) MUST have Multi-AZ deployment enabled.
- **Security Objective:** Guarantee operational survivability and continuous service delivery in the event of hardware failure, physical
  data center power loss, or localized network destruction.
- **Risk:** Single-AZ or single-node database deployments suffer extended, unrecoverable downtime whenever the underlying host hardware,
  hypervisor, or data center facility experiences an outage.
- **Applicability:** All production databases classified as business-critical or mission-critical.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud database configuration manifests (e.g., `aws rds describe-db-instances`); verify `MultiAZ: true` and confirm
     standby subnet resides in a distinct Availability Zone.
  2. For self-managed clusters, inspect host physical/cloud locations: confirm that primary and standby nodes reside in different
     availability zones or distinct server racks with independent power and network switches.
  3. Query cluster replication status on the primary; confirm that synchronous replication (`sync_state = sync`) is active to at
     least one secondary node.
- **Expected Result:** Database deployment spans multiple availability zones with active synchronous replication to a standby instance.
- **Evidence:** Cloud infrastructure configuration JSON exports, network subnet maps, and cluster replication topology queries.
- **Remediation:** Enable Multi-AZ deployment in cloud consoles or provision a synchronous standby database in a
  secondary availability zone.
- **References:** NIST SP 800-53 Rev. 5, CP-2, CP-6, CP-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AVAIL-002 Automated Health Probing and Unattended Failover Orchestration

- **Requirement:** Database clusters MUST employ automated cluster managers or consensus orchestrators (e.g., Patroni with etcd/Consul,
  GitHub Orchestrator, MongoDB Replica Set election, AWS RDS automated failover) to continuously monitor primary node health. Health
  probes MUST evaluate responsiveness at intervals not exceeding 10 seconds. When primary unreachability is confirmed by quorum, the
  orchestrator MUST automatically promote the standby replica to primary and update client routing endpoints within 60 seconds without
  requiring human intervention.
- **Security Objective:** Minimize service downtime and human error by automating primary failover detection and replica promotion.
- **Risk:** Manual failover procedures require on-call engineer paging, triage, and manual DNS or IP reassignment, extending service
  outages from seconds to several hours.
- **Applicability:** All high-availability database cluster deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cluster manager configuration files and parameters (e.g., `patroni.yml` TTL and loop_wait, Orchestrator settings).
  2. Verify that health check intervals are configured to <= 10 seconds with a failure threshold of 3 consecutive probes.
  3. In a non-production test cluster, execute an abrupt primary termination (e.g., `kill -9 <db_pid>` or stop host network interface).
  4. Measure elapsed time until the standby is promoted to primary; verify failover completes in <= 60 seconds.
  5. Verify that application traffic automatically reconnects to the newly promoted primary node.
- **Expected Result:** Automated failover promotes standby replica within 60 seconds upon primary failure without manual intervention.
- **Evidence:** Cluster manager configuration files, failover simulation execution logs, and elapsed time benchmark transcripts.
- **Remediation:** Deploy Patroni, Orchestrator, or cloud-native automated failover to manage primary lifecycle and replica elections.
- **References:** NIST SP 800-53 Rev. 5, CP-2, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AVAIL-003 Connection Pool Resiliency, Fast Retry, and Seamless Reconnection

- **Requirement:** Application tiers and database proxy layers (e.g., PgBouncer, ProxySQL, AWS RDS Proxy, HikariCP) MUST configure
  resilient connection pooling parameters to handle database failover smoothly. Configurations MUST include: connection validation
  queries prior to lease (`testOnBorrow` or `connectionTestQuery`), maximum connection lifetimes to prevent stale socket accumulation,
  exponential backoff retry policies for interrupted connections, and fast socket timeouts to detect dead server sockets promptly.
- **Security Objective:** Prevent application service crashes and cascading thread exhaustion when database connections are momentarily
  interrupted during planned maintenance or automated failovers.
- **Risk:** Without resilient connection pooling, a 30-second database failover causes application threads to hang indefinitely on dead
  TCP sockets, triggering application server thread exhaustion and full application crashes.
- **Applicability:** All application database client drivers, connection pools, and database proxies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application connection pool configurations (e.g., HikariCP, PgBouncer, SQLAlchemy pool settings).
  2. Verify that connection validation is active (e.g., `validationTimeout = 3000`, `maxLifetime = 1800000`).
  3. Verify that socket read and connect timeouts are configured (e.g., `connectTimeout = 5000`, `socketTimeout = 30000`).
  4. Initiate a graceful database switchover in a staging environment; verify that the application recovers cleanly within 15 seconds
     without requiring application server restarts.
- **Expected Result:** Application connection pools validate connections, handle failover gracefully, and reconnect without manual restarts.
- **Evidence:** Connection pool configuration files, application error log excerpts during failover, and retry metrics.
- **Remediation:** Configure pool settings in HikariCP (`validationTimeout = 5000`, `maxLifetime = 30m`), deploy a database proxy
  (e.g., RDS Proxy or PgBouncer), and enable application-level retry logic.
- **References:** NIST SP 800-53 Rev. 5, CP-2, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AVAIL-004 Split-Brain Prevention, Quorum Voting, and Node Fencing Integration

- **Requirement:** High-availability database clusters MUST deploy quorum-based consensus voting and automated node fencing (STONITH
  or cloud API instance termination) to eliminate split-brain conditions. Cluster architectures MUST require a strict majority of voting
  members (e.g., 2-of-3 or 3-of-5 nodes) to establish primary leadership. Any node that loses contact with the quorum majority MUST
  immediately demote itself to read-only or terminate its client listener socket.
- **Security Objective:** Prevent divergent data writes, corrupted transactional timelines, and conflicting primary nodes during
  network partitions.
- **Risk:** If a network partition isolates two nodes and both accept writes, data diverges irreversibly, resulting in data loss,
  corrupted ledger records, and catastrophic business impact upon recovery.
- **Applicability:** All multi-node clustered database environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review cluster topology: confirm an odd number of voting nodes (e.g., 3 data nodes, or 2 data nodes + 1 lightweight arbiter/witness).
  2. Inspect consensus store configurations (e.g., etcd, Consul, ZooKeeper); confirm quorum enforcement is active.
  3. Simulate a network partition isolating the active primary node from the remaining cluster members.
  4. Verify that the isolated primary immediately steps down, revokes client write access, and terminates existing client sessions.
  5. Confirm that fencing mechanisms (e.g., AWS EC2 StopInstance or IPMI reboot) execute to isolate the demoted node.
- **Expected Result:** Strict quorum majority governs leadership; isolated nodes step down immediately; split-brain is prevented.
- **Evidence:** Cluster configuration files, consensus logs, network partition simulation transcripts, and fencing audit records.
- **Remediation:** Add a witness node to 2-node clusters to achieve 3-node quorum, configure Patroni with etcd, and enable automated
  fencing scripts in cluster managers.
- **References:** NIST SP 800-53 Rev. 5, CP-2, CP-10, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AVAIL-005 Storage Auto-Scaling, Tablespace Quotas, and Disk Exhaustion Safeguards

- **Requirement:** Database storage volumes MUST configure automated storage expansion (storage auto-scaling) or enforce hard disk
  space alerts at 80% and 90% utilization. Storage auto-scaling MUST establish an explicit, pre-approved maximum storage boundary to
  prevent runaway costs while absorbing traffic spikes. In multi-tenant environments, database schemas MUST enforce per-tenant tablespace
  quotas or row limits to prevent a single abusive tenant from consuming all available database storage.
- **Security Objective:** Protect database operational continuity against storage exhaustion outages caused by unexpected data growth,
  bulk imports, or denial-of-service logging floods.
- **Risk:** When a database disk fills to 100%, write-ahead logs cannot flush, active transactions are aborted, and the database daemon
  terminates abruptly, risking database corruption and extended downtime.
- **Applicability:** All database storage volumes, data partitions, and transaction log disks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud database storage settings (e.g., AWS RDS `AllocatedStorage` and `MaxAllocatedStorage`); confirm auto-scaling is enabled.
  2. For self-managed databases, inspect LVM volume group configurations and verify thin provisioning or dynamic volume extension scripts.
  3. Verify that disk space monitoring alerts trigger at 80% (warning) and 90% (critical) thresholds.
  4. In multi-tenant databases, verify that user quotas or partition size boundaries are configured to constrain individual tenant storage.
- **Expected Result:** Storage auto-scaling absorbs sudden volume surges up to a configured ceiling; disk space alerts trigger proactively.
- **Evidence:** Cloud storage configuration parameters, monitoring alert definitions, and disk growth tracking metrics.
- **Remediation:** Enable storage auto-scaling with appropriate maximums in cloud managed databases, configure LVM auto-extend on Linux,
  and implement monitoring alerts at 80% disk capacity.
- **References:** NIST SP 800-53 Rev. 5, CP-2, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AVAIL-006 Cross-Region Disaster Recovery Architecture and Warm Standby Synchronization

- **Requirement:** Critical enterprise databases MUST maintain an asynchronous cross-region disaster recovery (DR) replica in a
  secondary, geographically distinct cloud region or separate physical data center. The DR replica MUST be continuously updated via
  asynchronous replication or continuous transaction log shipping. The secondary region MUST maintain pre-provisioned infrastructure
  templates (Infrastructure-as-Code) enabling rapid promotion and DNS routing switchover during a regional catastrophe.
- **Security Objective:** Guarantee business continuity and disaster recovery in the event of widespread regional cloud outages,
  fiber backbone cuts, or geopolitical/natural disasters destroying the primary operating facility.
- **Risk:** Relying solely on local high availability within a single cloud region leaves the entire enterprise vulnerable to total
  operational shutdown during regional cloud platform outages or physical disasters.
- **Applicability:** All mission-critical tier-1 databases.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database cross-region replication configuration (e.g., AWS RDS Cross-Region Read Replica, Azure SQL Geo-Replication).
  2. Verify that the secondary region resides at least 250 miles from the primary region (e.g., `us-east-1` and `us-west-2`).
  3. Query cross-region replication lag metrics; verify that replication delay across regions does not exceed documented RPO (e.g., < 5m).
  4. Confirm that Infrastructure-as-Code (Terraform/CloudFormation) templates exist to deploy application compute in the DR region.
- **Expected Result:** Cross-region read replica is active, continuously synchronized, and monitored with documented promotion runbooks.
- **Evidence:** Cross-region replication status outputs, cloud console architecture exports, and DR infrastructure templates.
- **Remediation:** Deploy an asynchronous read replica in a secondary region (e.g., AWS RDS Cross-Region Read Replica) and automate
  replication lag monitoring.
- **References:** NIST SP 800-53 Rev. 5, CP-6, CP-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AVAIL-007 Scheduled Empirical Disaster Recovery Drills and RTO/RPO Validation

- **Requirement:** Organizations MUST conduct scheduled, empirical disaster recovery exercises at least annually to validate database
  recoverability against formal Recovery Time Objectives (RTO) and Recovery Point Objectives (RPO). The exercise MUST simulate complete
  primary facility failure, execute automated or manual promotion of the secondary DR instance, redirect test application traffic, and
  measure actual elapsed downtime (RTO) and data loss (RPO). Post-drill remediation items MUST be tracked to completion.
- **Security Objective:** Provide verified, empirical evidence that disaster recovery procedures, automation scripts, and personnel
  can successfully restore database operations within business-approved recovery timeframes.
- **Risk:** Untested disaster recovery plans consistently fail during real emergencies due to outdated runbooks, expired credentials,
  network routing oversights, or missing application dependencies.
- **Applicability:** All production database environments with formal DR requirements.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the official report from the most recent disaster recovery exercise conducted within the past 12 months.
  2. Verify that the exercise tested database failover to the designated DR target under simulated outage conditions.
  3. Review measured recovery metrics: confirm that actual RTO and RPO complied with organizational business continuity SLAs.
  4. Confirm that post-exercise findings, gaps, and remediation tickets were documented and assigned accountable owners.
- **Expected Result:** Disaster recovery exercises are conducted annually, proving that database RTO and RPO targets are achievable.
- **Evidence:** Annual DR exercise test plans, execution audit logs, measured RTO/RPO metrics, and signed executive sign-off reports.
- **Remediation:** Schedule and execute an annual empirical database DR drill, document recovery runbooks, and remediate discovered gaps.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-AVAIL-001 | Multi-Availability Zone Redundant Architecture | Required | NOT-TESTED | | | | |
| DB-AVAIL-002 | Automated Health Probing and Unattended Failover Orchestration | Required | NOT-TESTED | | | | |
| DB-AVAIL-003 | Connection Pool Resiliency, Fast Retry, and Seamless Reconnection | Required | NOT-TESTED | | | | |
| DB-AVAIL-004 | Split-Brain Prevention, Quorum Voting, and Node Fencing Integration | Required | NOT-TESTED | | | | |
| DB-AVAIL-005 | Storage Auto-Scaling, Tablespace Quotas, and Disk Exhaustion Safeguards | Required | NOT-TESTED | | | | |
| DB-AVAIL-006 | Cross-Region Disaster Recovery Architecture and Warm Standby Synchronization | Recommended | NOT-TESTED | | | | |
| DB-AVAIL-007 | Scheduled Empirical Disaster Recovery Drills and RTO/RPO Validation | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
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

- [database-network-exposure.md](database-network-exposure.md) (`DB-NETWORK`)
- [database-replication-security.md](database-replication-security.md) (`DB-REPLICATION`)
- [database-backup-security.md](database-backup-security.md) (`DB-BACKUP`)
- [`database-monitoring.md`](database-monitoring.md) (`DB-MONITOR`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
