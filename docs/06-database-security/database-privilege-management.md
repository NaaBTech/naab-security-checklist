# Database Privilege Management Security Checklist

## Metadata

- **Checklist ID:** DB-PRIV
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

Database privilege management defines the granular permissions, administrative roles, and execution contexts granted to database
principals, governing their ability to create, inspect, modify, and delete data structures and system configurations. In database security,
the principle of least privilege dictates that every database identity—whether an interactive human DBA, an automated deployment pipeline,
or an application connection pool—must operate with the absolute minimum set of privileges required to perform its authorized function.

Over-privileged database accounts represent an acute enterprise vulnerability. When applications connect to production databases with
system administrator rights (`sa`, `root`, `SUPER`, `DBA`, `sysadmin`), a single application-layer flaw (such as SQL injection) or
credential leak results in total database compromise, arbitrary data modification, or operating system command execution. Rigorous
privilege management establishes strict boundaries: restricting application accounts strictly to Data Manipulation Language (DML),
segregating administrative roles, disabling dangerous OS-interaction procedures, enforcing safe execution contexts for stored procedures,
and continuously auditing permission entitlements.

This checklist establishes mandatory and recommended technical controls for defining, managing, bounding, and auditing privileges and
roles across database management systems. It aligns with OWASP Top 10 (2025) A01:2025 (Broken Access Control), OWASP ASVS v5.0.0,
NIST SP 800-53 Rev. 5 Access Control (AC) family, and CIS Database Benchmarks.

## 2. Scope

**In scope**

- Enforcing least privilege on application workloads, restricting runtime pools strictly to DML.
- Architecting role-based separation between database owners, system superusers, and operational roles.
- Restricting or disabling operating system command execution and direct filesystem access routines.
- Governing execution context boundaries for stored procedures and user-defined functions (UDFs).
- Revoking default and implicit permissions granted to `PUBLIC` roles and standard schemas.
- Implementing time-bounded Just-In-Time (JIT) administrative privilege elevation workflows.
- Executing continuous privilege entitlement audits, role reconciliation, and excess grant revocation.

**Out of scope**

- Host-based IP connection rules and default account lockdown are governed in
- [`database-access-control.md`](database-access-control.md). Database audit logging configuration is governed in
- database auditing controls (planned, `DB-AUDIT`).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

Effective privilege governance is structured around three core architectural tenets:

1. **DML vs. DDL Segregation:** Application runtime pools require only Data Manipulation Language permissions (`SELECT`, `INSERT`,
   `UPDATE`, `DELETE`) on specific tables. Data Definition Language permissions (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`) are strictly
   restricted to automated deployment pipelines and migration runners.
2. **Defensive Routine Execution (`SECURITY INVOKER`):** Stored procedures and functions execute by default with the privileges of the
   calling user (`SECURITY INVOKER` or `EXECUTE AS CALLER`). Elevated execution (`SECURITY DEFINER` or `EXECUTE AS OWNER`) is tightly
   regulated and guarded by strict parameter validation to eliminate privilege escalation bypasses.
3. **Revocation of Implicit Public Grants:** Standard database engines often grant broad permissions to the pseudo-role `PUBLIC`
   (e.g., PostgreSQL `public` schema object creation or SQL Server `guest` user access). Removing these implicit grants prevents
   unprivileged accounts from exploring or polluting system schemas.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

Auditing database privileges combines catalog querying, privilege mapping, and active permission testing:

- **Entitlement Catalog Querying:** Query system catalog views (`information_schema.table_privileges`, `sys.database_permissions`,
  `pg_roles`, `mysql.db`) to generate complete privilege inventories for every defined account.
- **Administrative Role Membership Verification:** Verify that runtime application accounts are not members of high-privilege roles
  (`sysadmin`, `db_owner`, `SUPER`, `DBA`, `pg_execute_server_program`).
- **Dangerous Routine Probing:** Verify that administrative stored procedures capable of OS shell execution (e.g., `xp_cmdshell`,
  `COPY ... FROM PROGRAM`) are disabled or restricted strictly to system administrators.
- **Routine Execution Context Auditing:** Inspect stored procedure DDL definitions to confirm procedures are created with `SECURITY INVOKER`
  unless an explicit, audited business exception mandates `SECURITY DEFINER`.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-PRIV-001 Principle of Least Privilege for Application Workloads

- **Requirement:** Database accounts assigned to application runtime connection pools MUST be restricted strictly to the Data
  Manipulation Language (DML) privileges (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) required for their specific business workflows.
  Data Definition Language (DDL) privileges (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME`), administrative privileges (`SUPER`,
  `PROCESS`, `SHUTDOWN`), and grant delegation rights (`WITH GRANT OPTION` / `WITH ADMIN OPTION`) MUST be strictly prohibited from
  runtime application accounts.
- **Security Objective:** Contain the impact of application vulnerabilities (such as SQL injection) by preventing attackers from
  altering database schemas, dropping tables, or escalating privileges.
- **Risk:** When an application connects with DDL permissions or grant options, an attacker exploiting SQL injection can drop entire
  production databases, truncate audit tables, or grant superuser privileges to a rogue user.
- **Applicability:** All application service accounts and connection pools connecting to database systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify the database user account utilized by the application connection pool.
  2. Query system privilege catalogs to list all assigned permissions (e.g., in MySQL `SHOW GRANTS FOR 'app_user';`, in PostgreSQL
     inspect `has_table_privilege()` outputs).
  3. Verify that the account possesses zero DDL privileges (`CREATE`, `DROP`, `ALTER`, `TRUNCATE`).
  4. Verify that the account does not hold `WITH GRANT OPTION`.
  5. Attempt to execute a `CREATE TABLE` or `DROP TABLE` statement using the application connection and confirm rejection.
- **Expected Result:** Application account is restricted to DML; DDL operations and grant delegation are rejected with permission errors.
- **Evidence:** Privilege query transcripts and SQL error logs demonstrating rejection of DDL commands.
- **Remediation:** Revoke all DDL and administrative privileges from the application user, granting only specific DML rights on
  documented tables (e.g., `REVOKE ALL ON *.* FROM 'app_user'; GRANT SELECT, INSERT, UPDATE, DELETE ON app_db.orders TO 'app_user';`).
- **References:** OWASP ASVS v5.0.0, V8.1.1, V8.2.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks/>

### DB-PRIV-002 Separation of Database Owner (DBO) and System Privileges

- **Requirement:** Routine administrative operations MUST NOT be executed using system superuser accounts (`sa`, `postgres`, `root`).
  Organizations MUST establish a hierarchy of granular administrative roles with partitioned responsibilities: (1) Schema Administrators
  (managing DDL migrations within specific schemas), (2) Security Administrators (managing user accounts, roles, and audit policies), and
  (3) Backup and Recovery Administrators. Schema ownership (`dbo` in SQL Server, table owners in PostgreSQL/Oracle) MUST be decoupled
  from system-level administration.
- **Security Objective:** Eliminate single points of absolute administrative compromise and ensure that operational errors or
  credential compromises do not compromise the entire database cluster.
- **Risk:** Using a monolithic superuser for daily maintenance concentrates total control in individual accounts, bypassing auditability
  and increasing the risk of catastrophic accidental or malicious cluster destruction.
- **Applicability:** All database cluster administrative environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the server role memberships and administrative groups defined on the database server.
  2. In SQL Server, query `sys.server_role_members` and confirm that only the break-glass account is a member of `sysadmin`.
  3. In PostgreSQL, query `pg_roles` where `rolsuper = true` and confirm superuser status is restricted to cluster bootstrap roles.
  4. In MySQL, query `SELECT user, host FROM mysql.global_grants WHERE priv = 'SUPER';`.
  5. Verify operational DBAs use dedicated role accounts (e.g., `backup_admin`, `schema_admin`) rather than shared superuser logins.
- **Expected Result:** Administrative responsibilities are partitioned into granular roles; superuser accounts are reserved for emergencies.
- **Evidence:** Database role membership query transcripts showing segregated administrative roles and minimal superuser accounts.
- **Remediation:** Create dedicated administrative roles with bounded privileges (e.g., `pg_read_all_data`, `BACKUP DATABASE` permissions),
  reassign DBAs to granular roles, and lock down superuser accounts.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; OWASP ASVS v5.0.0, V8.2.1 —
  <https://asvs.owasp.org/>

### DB-PRIV-003 Restriction of Operating System and File Access Routines

- **Requirement:** Database engine features and extended stored procedures that allow database principals to interact with the
  underlying operating system, execute shell commands, or perform arbitrary filesystem input/output MUST be disabled or restricted
  strictly to authenticated system superusers. Specifically: Microsoft SQL Server `xp_cmdshell` MUST be disabled (`show advanced options;
  xp_cmdshell = 0`); MySQL `local_infile` MUST be set to `OFF` and `secure_file_priv` MUST be set to a restricted directory or `NULL`;
  PostgreSQL `COPY ... FROM PROGRAM` and `pg_read_file()` MUST NOT be granted to non-superusers.
- **Security Objective:** Prevent attackers with database access from breaking out of the database engine to compromise the host
  operating system, access local files, or pivot to the internal network.
- **Risk:** If features like `xp_cmdshell` or `COPY FROM PROGRAM` are enabled and accessible, an SQL injection flaw immediately
  converts into full Remote Code Execution (RCE) on the database host server.
- **Applicability:** All relational database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, execute `sp_configure 'xp_cmdshell';` and verify `config_value` and `run_value` are `0`.
  2. In MySQL/MariaDB, execute `SHOW VARIABLES LIKE 'local_infile';` and verify value is `OFF`.
  3. In MySQL/MariaDB, execute `SHOW VARIABLES LIKE 'secure_file_priv';` and verify value points to a restricted path or `NULL`.
  4. In PostgreSQL, query `pg_roles` and verify non-superusers do not belong to `pg_read_server_files` or `pg_execute_server_program`.
  5. Attempt to execute an OS shell command or arbitrary file read as an application user and verify rejection.
- **Expected Result:** OS shell execution procedures are disabled; arbitrary filesystem access routines are blocked.
- **Evidence:** Configuration query transcripts showing `xp_cmdshell = 0`, `local_infile = OFF`, and secure file path restrictions.
- **Remediation:** Disable `xp_cmdshell` via `sp_configure`, disable `local_infile` in `my.cnf`, configure `secure_file_priv`, and
  revoke server file role memberships in PostgreSQL.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; Microsoft SQL Server
  Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>; OWASP ASVS v5.0.0, V1.2.5 —
  <https://asvs.owasp.org/>

### DB-PRIV-004 Stored Procedure and Routine Execution Boundaries

- **Requirement:** Stored procedures, user-defined functions (UDFs), and database packages MUST be created with explicit execution
  context boundaries. Procedures MUST execute under the security context of the invoking user: PostgreSQL functions default to
  `SECURITY INVOKER`; in MySQL routines MUST explicitly declare `SQL SECURITY INVOKER` because MySQL's default is `DEFINER`
  (every MySQL routine runs with its definer's privileges unless declared otherwise); SQL Server uses `EXECUTE AS CALLER`.
  Routines requiring elevated rights (`SECURITY DEFINER` / `SQL SECURITY DEFINER` / `EXECUTE AS OWNER`)
  MUST be strictly audited, MUST validate and sanitize all dynamic input parameters, and MUST explicitly qualify object references with
  schema names (`schema.table`) to prevent search path hijacking.
- **Security Objective:** Eliminate privilege escalation vulnerabilities where unprivileged users leverage poorly secured elevated
  stored procedures to execute unauthorized commands.
- **Risk:** An unprivileged user executing a `SECURITY DEFINER` procedure that incorporates unvalidated input or relies on an unqualified
  table name can manipulate the `search_path` to execute arbitrary code with the procedure owner's superuser privileges.
- **Applicability:** All database instances containing stored procedures, functions, or triggers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Enumerate stored procedures with elevated execution context (`SECURITY DEFINER` or `EXECUTE AS OWNER`).
  2. In PostgreSQL, query `pg_proc` where `prosecdef = true`. In MySQL, query
     `information_schema.ROUTINES` for `SECURITY_TYPE = 'DEFINER'` — remember this is MySQL's default, so an
     undeclared routine that is definers-context by default must be treated as elevated and either declared
     `SQL SECURITY INVOKER` or justified and audited like any other definer routine.
  3. In SQL Server, query `sys.sql_modules` for procedures where `execute_as_principal_id IS NOT NULL`.
  4. Inspect the source code of elevated procedures to verify that all referenced tables and views are schema-qualified.
  5. Confirm that elevated procedures enforce strict parameter validation and do not execute raw dynamic SQL concatenation.
- **Expected Result:** Procedures default to `SECURITY INVOKER`; elevated procedures are strictly audited, schema-qualified, and sanitized.
- **Evidence:** Procedure catalog query outputs and source code audit logs of all `SECURITY DEFINER` routines.
- **Remediation:** Alter procedures to use `SECURITY INVOKER` / `EXECUTE AS CALLER` where possible; for necessary definer procedures,
  explicitly set a fixed, secure search path (e.g., `SET search_path = pg_catalog, pg_temp;` in PostgreSQL) and qualify all table names.
- **References:** PostgreSQL Documentation — <https://www.postgresql.org/docs/>; MySQL Reference Manual —
  <https://dev.mysql.com/doc/refman/8.4/en/>; OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/>

### DB-PRIV-005 Prohibition of Public and Default Schema Grant Inheritance

- **Requirement:** Default permissions granted to the `PUBLIC` pseudorole or universal default schema MUST be revoked. In PostgreSQL,
  `CREATE` privilege on the `public` schema MUST be revoked from `PUBLIC` (`REVOKE CREATE ON SCHEMA public FROM PUBLIC;`). In Microsoft
  SQL Server, the `guest` user MUST be disabled in user databases (`REVOKE CONNECT FROM guest;`). In Oracle, default execution grants
  to `PUBLIC` on sensitive packages (such as `UTL_FILE`, `UTL_HTTP`, `UTL_SMTP`, `DBMS_LOB`) MUST be revoked.
- **Security Objective:** Prevent newly created or unprivileged accounts from automatically inheriting object creation, data inspection,
  or outbound networking privileges through default system roles.
- **Risk:** If `PUBLIC` retains `CREATE` on the public schema, any authenticated user can create malicious functions, temporary tables,
  or shadow objects, enabling privilege escalation and denial-of-service.
- **Applicability:** All relational database instances (PostgreSQL, SQL Server, Oracle).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT has_schema_privilege('public', 'public', 'CREATE');` and verify the result is `false`.
  2. In SQL Server, query `SELECT has_dbaccess('guest');` across all user databases and confirm access is disabled.
  3. In Oracle, query `DBA_TAB_PRIVS` where `GRANTEE = 'PUBLIC'` and verify absence of grants on `UTL_FILE` and `UTL_HTTP`.
  4. Create a temporary unprivileged test account and confirm it cannot create objects in the default schema.
- **Expected Result:** `PUBLIC` permissions on default schemas and packages are revoked; new users inherit zero baseline privileges.
- **Evidence:** System catalog query logs demonstrating revoked `PUBLIC` privileges and disabled `guest` accounts.
- **Remediation:** Execute revocation commands: `REVOKE CREATE ON SCHEMA public FROM PUBLIC;` in PostgreSQL, `REVOKE CONNECT FROM guest;`
  in SQL Server, and revoke sensitive package permissions from `PUBLIC` in Oracle.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; PostgreSQL Documentation —
  <https://www.postgresql.org/docs/>; Microsoft SQL Server Security Documentation —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/>

### DB-PRIV-006 Time-Bounded Just-In-Time (JIT) Privilege Elevation

- **Requirement:** Administrative, DDL, or emergency privileges required by human engineers (e.g., during database migrations, schema
  updates, or active incident response) MUST NOT be granted as permanent standing privileges. Elevation MUST be granted Just-In-Time (JIT)
  via an automated Privileged Access Management (PAM) workflow, MUST require multi-party approval and change ticket correlation, MUST be
  strictly time-bounded (recommended: maximum 2–4 hours), and MUST be automatically revoked upon session termination or window expiry.
- **Security Objective:** Eliminate standing superuser privileges, minimizing the window of opportunity for credential misuse or
  accidental administrative errors.
- **Risk:** Standing administrative accounts remain vulnerable 24/7. An engineer whose workstation is compromised outside working
  hours provides attackers with full administrative database access.
- **Applicability:** All human DBA and engineering accounts accessing production database environments.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the enterprise PAM or identity governance tool managing database administrative access.
  2. Review role assignments in production databases to confirm that no individual human accounts hold permanent standing superuser rights.
  3. Initiate a temporary elevation request through the PAM workflow, verifying change ticket linkage and required approvals.
  4. Confirm that elevated privileges become active upon approval and that all actions are attributed to the specific user.
  5. Verify that elevated permissions are automatically stripped after the approved duration expires.
- **Expected Result:** Administrative privileges are granted exclusively via time-bounded JIT workflows with zero standing access.
- **Evidence:** PAM platform elevation workflow configurations, change management tickets, and automated permission revocation logs.
- **Remediation:** Remove standing DBA permissions from personal user accounts, integrate database role provisioning into an enterprise
  PAM solution (e.g., CyberArk, Teleport, HashiCorp Boundary), and enforce automated expiration timers.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-PRIV-007 Periodic Privilege Entitlement Auditing and Reconciliation

- **Requirement:** Organizations MUST execute periodic, automated privilege entitlement audits (recommended: at least quarterly) that
  reconcile assigned database permissions, role memberships, and schema ownerships against formal identity governance records. Any
  unapproved, lingering, or orphan privileges—including privileges granted during emergency change windows that were not properly
  revoked—MUST be flagged as security findings and remediated within a documented SLA.
- **Security Objective:** Prevent privilege creep and identify permission drift where users accumulate excessive permissions over
  time as roles evolve.
- **Risk:** Over time, employees change roles or projects but retain legacy database permissions, creating massive over-privileged
  entitlements that violate corporate access policies.
- **Applicability:** All enterprise database management systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review reports from the most recent quarterly database privilege access review.
  2. Cross-reference database user permission extracts against HR employment status and authorized access request records.
  3. Verify that all assigned administrative and DDL permissions have documented, current business justification.
  4. Confirm that unapproved privilege discrepancies identified during the review were revoked within the designated SLA.
  5. Verify that automated entitlement scripts generate alerts when permission drift is detected between reviews.
- **Expected Result:** Quarterly privilege audits are conducted, documented, and all unauthorized permissions are revoked.
- **Evidence:** Quarterly access review reports, privilege discrepancy remediation tickets, and audit sign-off records.
- **Remediation:** Automate monthly or quarterly privilege reporting scripts that export user grants to identity governance tools,
  mandating manager recertification and automatically revoking uncertified permissions.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; OWASP ASVS v5.0.0, V8.1.1 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-PRIV-001 | Principle of Least Privilege for Application Workloads | Required | NOT-TESTED | | | | |
| DB-PRIV-002 | Separation of Database Owner (DBO) and System Privileges | Required | NOT-TESTED | | | | |
| DB-PRIV-003 | Restriction of Operating System and File Access Routines | Required | NOT-TESTED | | | | |
| DB-PRIV-004 | Stored Procedure and Routine Execution Boundaries | Required | NOT-TESTED | | | | |
| DB-PRIV-005 | Prohibition of Public and Default Schema Grant Inheritance | Required | NOT-TESTED | | | | |
| DB-PRIV-006 | Time-Bounded Just-In-Time (JIT) Privilege Elevation | Recommended | NOT-TESTED | | | | |
| DB-PRIV-007 | Periodic Privilege Entitlement Auditing and Reconciliation | Required | NOT-TESTED | | | | |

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

- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- Microsoft SQL Server Security Documentation (2022) —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/> — Microsoft Documentation License
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
