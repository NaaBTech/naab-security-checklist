# Database Access Control Security Checklist

## Metadata

- **Checklist ID:** DB-ACCESS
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

Database access control governs the fundamental security boundary between database management systems (DBMS) and client entities,
dictating who may connect to a database cluster, which client hosts are permitted, and what objects connected principals are authorized
to access. Databases serve as the central repository for critical intellectual property, customer records, and regulated financial and
health data. Consequently, weak or overly permissive access controls represent one of the most catastrophic risk vectors in enterprise
environments, allowing compromised applications or rogue insiders to achieve widespread data exfiltration.

A defensible database access control architecture enforces defense-in-depth: eliminating default accounts, enforcing strict segregation
between administrative and application identities, restricting client host origins, limiting grants strictly to required objects, and
mandating row-level and column-level access boundaries for multi-tenant datasets. By enforcing least-privilege principles directly within
the database engine, organizations ensure that a breach at the application layer cannot cascade into universal database compromise.

This checklist establishes mandatory and recommended controls for governing access to relational, document, and NoSQL databases. It
aligns with OWASP Top 10 (2025) A01:2025 (Broken Access Control) and A02:2025 (Security Misconfiguration), OWASP ASVS v5.0.0,
NIST SP 800-53 Rev. 5 Access Control (AC) family, and CIS Database Benchmarks.

## 2. Scope

**In scope**

- Elimination, renaming, and credential hardening of default vendor database accounts.
- Separation of administrative, application runtime, migration, and diagnostic user identities.
- Host-based and network CIDR origin binding for database user accounts.
- Least-privilege object-level grant management (tables, views, stored procedures).
- Access restrictions on direct interactive database access to production environments.
- Continuous identification, deactivation, and deprovisioning of dormant database accounts.
- Row-level security (RLS) and column-level permissions for shared multi-tenant datastores.

**Out of scope**

- Low-level authentication mechanisms and password hashing are addressed in
- [`database-authentication.md`](database-authentication.md). Network subnet segregation and listener binding are covered in
- [`database-network-exposure.md`](database-network-exposure.md).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

Database access control operates through layered security abstractions:

1. **Principal Segregation:** Database users must be mapped to distinct functional roles. Runtime application pools connect under
   restricted service accounts, schema migrations execute under dedicated deployment accounts, and human administrators use personal,
   audited credentials.
2. **Host-Based Access Rules:** Database engines verify both the user identity and the originating IP address before evaluating
   credentials. By binding accounts to specific application subnets (e.g., PostgreSQL `pg_hba.conf` or MySQL `user@'10.0.1.%'`),
   stolen credentials cannot be exploited from unauthorized networks.
3. **Object-Level Authorization:** Grants are applied at the granular schema, table, view, or routine level. Global privileges
   (`GRANT ALL`, `SUPER`, `sysadmin`) are reserved exclusively for cluster bootstrap and maintenance.
4. **Engine-Level Row and Column Isolation:** In shared database architectures, row-level security (RLS) policies enforce tenant
   isolation at the engine level, guaranteeing that a flawed `WHERE` clause in application code cannot expose foreign tenant records.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

Evaluating database access control requires active permission enumeration, configuration audits, and privilege escalation probes:

- **Default Account Enumeration:** Query system catalogs to verify that standard vendor accounts (`root`, `sa`, `postgres`, `SYS`,
  `scott`) are locked, renamed, or assigned high-entropy secrets, and sample databases are removed.
- **Host Binding Audits:** Inspect client connection rules to ensure no production accounts specify wildcard origins (`%` or `0.0.0.0/0`).
- **Object Privilege Audits:** Review object-level permissions granted to application users to confirm absence of administrative flags
  (`SUPER`, `DBA`, `sysadmin`, `CREATE USER`).
- **Row-Level Security Verification:** Execute test queries as restricted tenant roles to verify that row-level security policies
  suppress unauthorized tenant records automatically.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-ACCESS-001 Default Account Lockdown and Renaming

- **Requirement:** Default administrative, system, and demonstration accounts provided out-of-the-box by database engines (such as
  `root`, `sa`, `SYSTEM`, `SYS`, `postgres`, `scott`, or `test`) MUST be disabled, locked, renamed, or assigned high-entropy unique
  passwords immediately upon installation. Default demonstration schemas, sample tables, and test databases (such as MySQL `test`,
  SQL Server `pubs`/`AdventureWorks`, or Oracle sample schemas) MUST be dropped completely prior to production commissioning.
- **Security Objective:** Eliminate universal, well-known attack targets and unauthorized access avenues created by default database
  installations and factory credentials.
- **Risk:** Attackers and automated worms actively probe database listeners with default usernames and blank or default passwords.
  Leaving default accounts active permits instantaneous, unauthenticated superuser takeover of the entire database server.
- **Applicability:** All relational, document, and NoSQL database management systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Connect to the database instance using an administrative auditing account.
  2. Query system catalogs to enumerate active users (e.g., in MySQL query `mysql.user`, in PostgreSQL query `pg_roles`, in SQL Server
     query `sys.server_principals`).
  3. Verify that default accounts (`root`, `sa`, `postgres`) are either renamed, locked (`account_locked = 'Y'`), or have high-entropy
     passwords configured without blank entries.
  4. Query database schemas to verify that sample and test databases (e.g., `test`, `sample`) do not exist.
  5. Attempt an authentication handshake using known default credentials (e.g., `root` with empty password) and confirm rejection.
- **Expected Result:** Default accounts are locked, renamed, or securely configured, and demonstration databases are absent.
- **Evidence:** Query transcripts of database user lists and catalog schema records proving absence of default accounts and test databases.
- **Remediation:** Drop sample databases, lock or rename factory administrative accounts (e.g., in MySQL execute
  `ALTER USER 'root'@'localhost' ACCOUNT LOCK;` or alter `sa` in SQL Server), and create custom administrative accounts.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5,
  IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V6.3.2, V13.2.3 —
  <https://asvs.owasp.org/>

### DB-ACCESS-002 Separation of Administrative, Application, and Diagnostic Roles

- **Requirement:** Database systems MUST enforce strict identity segregation between operational roles. Dedicated, distinct accounts
  MUST be provisioned for: (1) application runtime queries (restricted to DML operations), (2) schema migration pipelines (restricted
  to specific DDL operations), (3) automated backup agents, and (4) monitoring/telemetry agents. Application runtime connections MUST
  NOT connect using database superuser, schema owner, or administrative credentials under any operational circumstances.
- **Security Objective:** Contain the impact of application-layer compromises (such as SQL injection or credential theft) by ensuring
  runtime connections possess only the minimal privileges needed to execute standard queries.
- **Risk:** When an application connects to a database as `root`, `sa`, or schema owner (`dbo`), an SQL injection vulnerability allows
  attackers to drop entire tables, alter schema structures, create rogue administrative accounts, or execute operating system commands.
- **Applicability:** All databases supporting multi-tier enterprise applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application database configuration files and connection pool connection strings.
  2. Identify the database user account utilized by the application runtime.
  3. Query database privilege tables to inspect the role memberships and global privileges assigned to the application user.
  4. Verify that the application user does not possess administrative privileges (`SUPER`, `sysadmin`, `DBA`, `ALTER ANY USER`).
  5. Confirm that CI/CD migration scripts connect using a separate migration account that is not used by runtime application pools.
- **Expected Result:** Application runtime connections use dedicated, unprivileged accounts segregated from administrative identities.
- **Evidence:** Connection pool configuration extracts and database role grant query outputs demonstrating role segregation.
- **Remediation:** Create dedicated application roles with bounded DML grants, reconfigure connection pools to use the restricted role,
  and delegate DDL migrations to automated deployment pipelines using temporary migration credentials.
- **References:** OWASP ASVS v5.0.0, V8.1.1, V8.2.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks/>

### DB-ACCESS-003 Host-Based and Network Access Restriction Rules

- **Requirement:** Every database user account MUST be cryptographically and architecturally restricted to specific client IP addresses,
  authorized CIDR subnets, or local Unix domain sockets. Database accounts MUST NOT be configured with universal wildcard host patterns
  (such as `user@'%'` in MySQL or `host all all 0.0.0.0/0 md5` in PostgreSQL `pg_hba.conf`). Administrative accounts MUST be restricted
  strictly to authorized management bastions or local loopback interfaces.
- **Security Objective:** Eliminate off-path credential exploitation by ensuring that valid database credentials cannot be utilized
  from unauthorized network locations.
- **Risk:** If database accounts permit connections from any host (`%`), an attacker who intercepts or steals database credentials can
  connect directly from external or compromised machines across the corporate network or Internet.
- **Applicability:** All relational and NoSQL database listener access configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, inspect `pg_hba.conf` and confirm that all client host lines specify explicit CIDR blocks rather than `0.0.0.0/0`.
  2. In MySQL/MariaDB, query `SELECT user, host FROM mysql.user;` and verify that no accounts specify `%` in the `host` column.
  3. In SQL Server/Oracle, review endpoint firewall rules and connection validation triggers.
  4. Attempt to connect using a valid application credential from an unauthorized test IP address.
  5. Verify that the database server rejects the connection at the host-validation stage before processing authentication.
- **Expected Result:** Database accounts reject connections originating from unauthorized IP addresses, and wildcard hosts are absent.
- **Evidence:** `pg_hba.conf` configuration excerpts, `mysql.user` query transcripts, and rejected connection log entries.
- **Remediation:** Update host-based access files (e.g., `pg_hba.conf`) and database user host definitions to bind accounts strictly to
  the application server subnet (e.g., `10.20.4.0/24`) or specific IP addresses.
- **References:** PostgreSQL Documentation — <https://www.postgresql.org/docs/>; MySQL Reference Manual —
  <https://dev.mysql.com/doc/refman/8.4/en/>; CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-ACCESS-004 Least-Privilege Object-Level Grant Restrictions

- **Requirement:** Database accounts MUST be granted permissions strictly at the specific object level (tables, views, stored
  procedures) required for their documented business scope. Global wildcard grants (such as `GRANT ALL ON *.*` in MySQL or `GRANT ALL ON
  ALL TABLES` across entire schemas) MUST NOT be granted to runtime application users. Applications that require read-only access MUST
  be restricted to `SELECT` privileges; data mutation privileges (`INSERT`, `UPDATE`, `DELETE`) MUST be granted on a table-by-table basis.
- **Security Objective:** Limit the blast radius of application-layer compromises by preventing unauthorized reading or tampering with
  unrelated database objects and tables.
- **Risk:** Overly broad grants allow a compromised microservice with access to one table to read or truncate unrelated tables (such as
  audit logs, user credentials, or financial ledgers) hosted in the same database instance.
- **Applicability:** All database users and role permission architectures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Connect to the database with an administrative account and inspect object-level permissions granted to application accounts.
  2. In MySQL, execute `SHOW GRANTS FOR 'app_user'@'host';` and verify that grants are scoped to specific tables.
  3. In PostgreSQL, query `information_schema.table_privileges` where `grantee = 'app_role'`.
  4. In SQL Server, query `sys.database_permissions` for application database principals.
  5. Confirm that read-only reporting accounts possess zero `INSERT`, `UPDATE`, or `DELETE` privileges across all tables.
- **Expected Result:** Application accounts possess only granular, object-level permissions aligned with documented business necessity.
- **Evidence:** Database privilege inspection query transcripts demonstrating granular table-level grants.
- **Remediation:** Revoke global and schema-wide wildcard permissions (`REVOKE ALL PRIVILEGES`), and issue targeted grants strictly on
  individual required tables and views (e.g., `GRANT SELECT, INSERT ON app_db.orders TO 'order_service';`).
- **References:** OWASP ASVS v5.0.0, V8.1.1, V8.2.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks/>

### DB-ACCESS-005 Direct Interactive Access Prohibition for Production Databases

- **Requirement:** Direct, interactive database access (via database administration GUI clients like DBeaver, pgAdmin, SSMS, or terminal
  CLI utilities) by human engineers and administrators to production databases MUST be prohibited by default. When emergency or break-glass
  administrative access is required for incident response or data repair, access MUST be brokered through an audited Privileged Access
  Management (PAM) bastion or secure identity-aware database proxy. The proxy MUST enforce multi-factor authentication (MFA), session
  video/keystroke recording, time-bounded access approvals, and command auditing.
- **Security Objective:** Eliminate unmonitored human access to production data, preventing accidental data deletion, unauthorized
  schema modifications, and direct data exfiltration.
- **Risk:** Unrestricted interactive DBA access allows individual engineers to query, export, or modify millions of customer records
  without independent approval, creating severe insider threats and making forensic audit trails unreliable.
- **Applicability:** All production database clusters and sensitive data environments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review firewall and network routing rules between developer workstations and production database subnets.
  2. Verify that direct network routing from user workstations to production database ports (3306, 5432, 1433, 1521) is blocked.
  3. Review the Privileged Access Management (PAM) or database proxy configuration (e.g., Teleport, StrongDM, CyberArk).
  4. Verify that connecting via the PAM solution requires multi-factor authentication and manager approval.
  5. Initiate an approved emergency administrative session and confirm that session keystrokes and queries are recorded in audit stores.
- **Expected Result:** Production databases cannot be reached directly from workstations; emergency access is brokered through audited PAM.
- **Evidence:** Network firewall rules, PAM proxy architecture diagrams, access approval tickets, and session audit logs.
- **Remediation:** Block workstation-to-database routing at the perimeter firewall, deploy a centralized database access proxy, and mandate
  just-in-time access workflows for production database interventions.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-ACCESS-006 Dormant Account Identification and Deprovisioning

- **Requirement:** The database platform and identity infrastructure MUST continuously track and audit account authentication events to
  identify dormant, abandoned, or orphaned database accounts. Local database accounts and user roles with no recorded login activity
  exceeding a documented threshold (recommended: maximum 90 days), as well as accounts associated with departed employees or retired
  microservices, MUST be automatically locked and queued for deprovisioning within 14 days of identification.
- **Security Objective:** Eliminate the attack surface of forgotten, unmonitored database accounts that accumulate over time.
- **Risk:** Dormant accounts retain active passwords and permissions indefinitely without owner oversight, serving as prime targets for
  attackers conducting credential stuffing or insider exploitation.
- **Applicability:** All database instances and directory-integrated database roles.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Connect to the database with an administrative account and query account last-login metadata.
  2. In MySQL, take the last connection timestamp from audit logs / `performance_schema` account/login records or the
     identity provider logs — `information_schema.user_attributes` holds administrator-defined attributes, not login
     history, and must not be used as a last-login source.
  3. In SQL Server, take it from server audit records (the `sys.dm_exec_sessions` DMV shows only _current_ sessions;
     a dormant account is invisible there by definition).
  4. In PostgreSQL, review connection logging records (`log_connections` / pgaudit / server log aggregation) —
     `pg_stat_activity` likewise shows only currently connected backends, never last-login times for dormant roles.
  5. Identify accounts with no authentication events within the past 90 days.
  6. Verify that identified dormant accounts are locked or flagged for decommissioning in identity management systems.
- **Expected Result:** Dormant accounts exceeding 90 days of inactivity are systematically identified, locked, and deprovisioned.
- **Evidence:** Dormant account audit reports, automated account lifecycle script logs, and account locking change records.
- **Remediation:** Deploy automated database maintenance scripts or IAM governance tools that query login timestamps monthly and execute
  `ALTER USER ... ACCOUNT LOCK` on accounts exceeding the inactivity threshold.
- **References:** NIST SP 800-53 Rev. 5, AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-ACCESS-007 Row-Level and Column-Level Security for Multi-Tenant Data

- **Requirement:** Where multiple tenants, organizational business units, or classification tiers share common database tables in a
  consolidated database architecture, access boundaries MUST be enforced using native database-engine security primitives—specifically
  Row-Level Security (RLS) in PostgreSQL, Row-Level Security in SQL Server, or Virtual Private Database (VPD) in Oracle. The database
  engine MUST automatically restrict query results and data modifications based on session tenant contexts (e.g., `session_user` or
  application context variables), ensuring that data isolation does not rely solely on application-layer `WHERE` clauses.
- **Security Objective:** Provide cryptographic and engine-enforced multi-tenant data isolation, preventing cross-tenant data leakage
  caused by application software bugs or flawed query construction.
- **Risk:** Relying solely on developers to include `WHERE tenant_id = ?` in every application query inevitably results in accidental
  omissions, leading to catastrophic cross-tenant data leaks and severe regulatory violations.
- **Applicability:** All multi-tenant SaaS platforms sharing consolidated database schemas or tables across customers.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database schema definitions for active Row-Level Security policies (e.g., `pg_policies` in PostgreSQL).
  2. Confirm that RLS is explicitly enabled on sensitive multi-tenant tables (`ALTER TABLE ... ENABLE ROW LEVEL SECURITY;`).
  3. Set up a test database connection simulating Tenant A's session context (`SET app.current_tenant_id = 'tenant-a';`).
  4. Execute an unfiltered query (`SELECT * FROM orders;`) and verify that only Tenant A records are returned.
  5. Attempt to insert or update a record using Tenant B's identifier and verify that the database engine rejects the operation.
- **Expected Result:** Database engine automatically filters rows by tenant context; cross-tenant queries return zero records.
- **Evidence:** Database RLS policy DDL scripts and test execution transcripts demonstrating cross-tenant query suppression.
- **Remediation:** Enable Row-Level Security on all multi-tenant tables, define security policies linking rows to session context
  identifiers, and configure application connection middleware to set tenant context upon acquiring connections.
- **References:** PostgreSQL Documentation — <https://www.postgresql.org/docs/>; Microsoft SQL Server
  Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  OWASP ASVS v5.0.0, V8.1.1, V8.2.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-ACCESS-001 | Default Account Lockdown and Renaming | Required | NOT-TESTED | | | | |
| DB-ACCESS-002 | Separation of Administrative, Application, and Diagnostic Roles | Required | NOT-TESTED | | | | |
| DB-ACCESS-003 | Host-Based and Network Access Restriction Rules | Required | NOT-TESTED | | | | |
| DB-ACCESS-004 | Least-Privilege Object-Level Grant Restrictions | Required | NOT-TESTED | | | | |
| DB-ACCESS-005 | Direct Interactive Access Prohibition for Production Databases | Required | NOT-TESTED | | | | |
| DB-ACCESS-006 | Dormant Account Identification and Deprovisioning | Recommended | NOT-TESTED | | | | |
| DB-ACCESS-007 | Row-Level and Column-Level Security for Multi-Tenant Data | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial
- Microsoft SQL Server Security Documentation (2022) —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/> — Microsoft Documentation License

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
