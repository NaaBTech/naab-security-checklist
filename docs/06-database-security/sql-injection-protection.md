# Database SQL Injection Protection Checklist

## Metadata

- **Checklist ID:** DB-SQLI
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

SQL injection (SQLi) remains one of the most critical threats to enterprise data security. While application-layer input validation
and Object-Relational Mapping (ORM) frameworks provide essential first-line defenses, defense-in-depth requires that the database engine,
stored procedures, triggers, view definitions, and query execution contexts independently prevent, constrain, and detect malicious
SQL command injection.
This checklist establishes verifiable technical requirements for database-side SQL injection mitigation, enforcing server-side prepared
statements, prohibiting dynamic SQL concatenation within stored routines, restricting execution contexts to least privilege, enforcing
strong data typing, disabling native command execution procedures, and deploying database activity firewalls.

## 2. Scope

**In scope**

- Server-side prepared statement compilation and parameterized query enforcement across database engines.
- Safe procedural coding standards prohibiting dynamic string concatenation in stored procedures, functions, packages, and triggers.
- Execution context sandboxing (`EXECUTE AS` / `SECURITY DEFINER` vs. `SECURITY INVOKER`) and privilege separation.
- Enforcing strong database data types, domain constraints, and validation triggers on untrusted inputs.
- Deployment of database-layer firewalls, Query-Level Access Control (QLAC), and SQL syntax anomaly detection.
- Disabling dangerous native database procedures (`xp_cmdshell`, `UTL_FILE`, `UTL_HTTP`, `sp_OACreate`).
- Automated static code analysis (SAST) of database schema definitions, migrations, and PL/SQL / T-SQL / pgSQL routine scripts.

**Out of scope**

- Web application layer input validation and output encoding are detailed in Domain 04 (`WEB-INPUT` and `WEB-SQLI`).
- API gateway input schema validation is governed in Domain 05 (`API-INPUT`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Database-side injection prevention relies on isolating query structure from untrusted parameter values:

1. **Parameterization vs. Concatenation:** Prepared statements compile the SQL query syntax tree (AST) prior to parameter binding.
   Untrusted input is treated strictly as literal data by the query execution planner, rendering SQL syntax manipulation impossible.
2. **Defeating Second-Order SQLi:** Second-order SQL injection occurs when data previously stored in the database is subsequently
   concatenated into dynamic SQL statements within background batch jobs, triggers, or stored procedures. Safe parameterization within
   database routines prevents stored payload execution.
3. **Execution Context Management:** Stored procedures often execute with elevated privileges (e.g., `SECURITY DEFINER` in PostgreSQL or
   `EXECUTE AS OWNER` in SQL Server). If a procedure concatenates dynamic input, any unprivileged caller can execute arbitrary SQL with
   the procedure owner's full administrative permissions.
4. **Database Firewalling and Query Anomaly Detection:** Real-time database firewalls monitor SQL AST patterns, blocking queries that
   deviate from approved application baseline query profiles or exhibit SQLi signatures (e.g., `UNION SELECT`, `' OR 1=1 --`).

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on target databases to inspect stored routines, triggers, and configuration catalogs.
- Access to database code repositories, migration scripts (Flyway, Liquibase), and schema DDL definitions.
- Static application security testing (SAST) tools capable of scanning PL/SQL, T-SQL, and PL/pgSQL routines.
- Database activity monitoring (DAM) or database firewall configuration logs.
- Test database environment configured for query execution trace capture.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-SQLI-001 Server-Side Prepared Statements and Parameterized Queries

- **Requirement:** Database engines, connection poolers, and database-client driver interfaces MUST support and enforce server-side
  prepared statements and parameterized query execution. Application queries MUST transmit SQL statements and parameter bindings across
  separate protocol messages. Client-side query emulation modes that simulate parameterization via string concatenation or escaping
  (e.g., PDO `ATTR_EMULATE_PREPARES = true`) MUST be disabled in application database connection configurations.
- **Security Objective:** Guarantee that user-supplied input values are treated strictly as data literals by the database query planner,
  preventing any alteration of query syntax, operators, or command logic.
- **Risk:** Client-side query emulation or string concatenation allows attackers to inject malicious SQL syntax via encoding bypasses,
  charset mismatches, or multi-byte character injection vulnerabilities.
- **Applicability:** All relational databases receiving client queries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application database connection configurations and ORM initialization settings.
  2. Verify that native server-side prepared statements are enabled (e.g., in PHP PDO verify `ATTR_EMULATE_PREPARES => false`).
  3. Monitor database query logs or network packets during application query execution; confirm that the database logs separate
     `PREPARE` / `PARSE` and `EXECUTE` / `BIND` protocol events.
  4. Submit test input containing SQL metacharacters (`' OR '1'='1`) through parameterized query endpoints; verify that the input is
     evaluated literally without error or unauthorized data exposure.
- **Expected Result:** Database receives parameterized queries via native protocol binding; query emulation is disabled.
- **Evidence:** Connection configuration manifests, database server query trace logs showing parse/bind separation, and test query traces.
- **Remediation:** Disable query emulation in client drivers (`ATTR_EMULATE_PREPARES = false`), update database queries to use parameterized
  interfaces, and verify database daemon settings support prepared statement caching.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>

### DB-SQLI-002 Prohibition of Dynamic SQL Execution in Stored Procedures and Triggers

- **Requirement:** Stored procedures, user-defined functions, packages, and database triggers MUST NOT execute dynamically constructed
  SQL statements built via string concatenation with untrusted input parameters. Dynamic SQL execution constructs (e.g., SQL Server
  `EXEC(@sql)`, `sp_executesql` without parameters, PostgreSQL `EXECUTE query_string`, Oracle `EXECUTE IMMEDIATE`) MUST be prohibited
  unless strictly parameterized via native parameter binding (e.g., `sp_executesql @stmt, @params, @val` or
  `EXECUTE format(...) USING ...`).
- **Security Objective:** Prevent second-order SQL injection and privilege escalation within the database execution layer.
- **Risk:** Concatenating input inside stored procedures bypasses application-level parameterization, allowing attackers to hijack
  database routines and execute arbitrary commands with the procedure's execution privileges.
- **Applicability:** All stored routines, functions, and triggers across SQL Server, Oracle, PostgreSQL, and MySQL.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the database system catalog for routines containing dynamic SQL constructs:
     - In PostgreSQL: `SELECT proname, prosrc FROM pg_proc WHERE prosrc ILIKE '%EXECUTE %' AND prosrc ILIKE '%||%';`
     - In SQL Server:
       `SELECT OBJECT_NAME(object_id), definition FROM sys.sql_modules`
       `WHERE definition LIKE '%EXEC(%' OR definition LIKE '%sp_executesql%';`
     - In Oracle: `SELECT name, text FROM all_source WHERE UPPER(text) LIKE '%EXECUTE IMMEDIATE%' AND text LIKE '%||%';`
  2. Inspect identified routines; verify that any dynamic statement utilizes parameter placeholders and `USING` / parameter lists.
  3. Confirm that no routines concatenate untrusted parameter variables directly into the query string.
- **Expected Result:** Stored procedures do not perform string concatenation for dynamic SQL; all dynamic execution is parameterized.
- **Evidence:** System catalog query results, stored procedure DDL source code extracts, and static analysis audit reports.
- **Remediation:** Refactor stored procedures to use static queries or rewrite dynamic statements to use native parameter passing
  (e.g., `EXECUTE format('SELECT * FROM tbl WHERE id = $1') USING p_id;` in PL/pgSQL).
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V1.2.4, V1.3.2 — <https://asvs.owasp.org/>

### DB-SQLI-003 Principle of Least Privilege in Query Execution Contexts

- **Requirement:** Stored procedures, views, and functions MUST execute with the minimum privileges required to fulfill their specific
  business function. Stored routines MUST NOT default to elevated owner privileges (`SECURITY DEFINER` in PostgreSQL, `EXECUTE AS OWNER`
  in SQL Server, or `AUTHID DEFINER` in Oracle) unless strictly necessary and subjected to enhanced architectural review. Where
  elevated execution context is required, the routine MUST explicitly set a safe search path (`SET search_path = pg_catalog, public`) to
  prevent search path hijacking.
- **Security Objective:** Prevent attackers who exploit injection or logic flaws in stored routines from gaining administrative database
  privileges via elevated execution contexts.
- **Risk:** A `SECURITY DEFINER` procedure owned by a superuser runs with complete administrative authority; any injection flaw or
  unqualified table reference allows an unprivileged user to take over the entire database cluster.
- **Applicability:** All stored routines and procedural logic across enterprise databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT proname, prosecdef, proconfig FROM pg_proc WHERE prosecdef = true;` to identify `SECURITY DEFINER`
     routines.
  2. For each `SECURITY DEFINER` routine, verify that `proconfig` contains an explicit, fixed `search_path` setting (e.g.,
     `SET search_path = pg_catalog, pg_temp`).
  3. In SQL Server, query `sys.sql_modules` for `execute_as_clause` and identify procedures executing as `OWNER` or `SELF`.
  4. In Oracle, query `ALL_PROCEDURES` and check `AUTHID` settings; verify that `AUTHID CURRENT_USER` is used wherever possible.
  5. Verify that routine execution permissions (`EXECUTE`) are granted strictly to authorized roles, not `PUBLIC`.
- **Expected Result:** Routine execution contexts enforce least privilege; `SECURITY DEFINER` routines enforce fixed search paths.
- **Evidence:** Catalog queries showing execution context flags, search path configurations, and grant audits.
- **Remediation:** Change routine definitions to `SECURITY INVOKER` / `AUTHID CURRENT_USER`; for necessary definer routines, add
  `ALTER FUNCTION <name> SET search_path = pg_catalog, pg_temp;`.
- **References:** NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>

### DB-SQLI-004 Input Sanitization and Strong Typing in Database Stored Logic

- **Requirement:** Database table columns, stored procedure parameters, and function signatures MUST enforce strict, strong data types
  (e.g., `INTEGER`, `UUID`, `TIMESTAMP`, `BOOLEAN`) rather than generic string formats (`VARCHAR`, `TEXT`). Where string parameters are
  unavoidable, database schemas MUST enforce domain constraints, `CHECK` constraints, length boundaries, and regular expression pattern
  validation at the database schema layer.
- **Security Objective:** Leverage the database engine's native type system and constraint engine to reject invalid, oversized, or
  syntactically malformed injection payloads before they can be processed.
- **Risk:** Using loose, unconstrained string columns for numeric IDs, timestamps, or enum values allows attackers to supply arbitrary
  SQL syntax snippets without triggering type mismatch exceptions.
- **Applicability:** All database schemas, table definitions, and routine parameter signatures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database schema definitions: verify that surrogate keys, foreign keys, and status fields use native types (`BIGINT`,
     `UUID`, `INT`, `ENUM`).
  2. Inspect table constraints: query `information_schema.check_constraints` to verify that text fields storing structured data
     (e.g., email, postal code, phone) enforce strict `CHECK` constraints or regex validations.
  3. Review stored procedure parameter declarations; confirm that procedure arguments declare specific data types and maximum lengths.
  4. Attempt to invoke a stored procedure passing a string payload containing SQL syntax into a typed numeric or UUID parameter;
     verify immediate type conversion error prior to statement execution.
- **Expected Result:** Database schema and routine signatures enforce strict data types, length limits, and validation constraints.
- **Evidence:** Table DDL scripts, parameter signature listings, and type constraint failure test logs.
- **Remediation:** Alter table definitions to replace generic `VARCHAR` columns with specific types (`UUID`, `INT`, `DATE`), and add
  `CHECK` constraints on formatted text columns.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS
  Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; OWASP ASVS v5.0.0, V1.2.4, V2.2.1 —
  <https://asvs.owasp.org/>

### DB-SQLI-005 Database-Level Firewall Rules and Anomaly Detection

- **Requirement:** High-assurance database environments SHOULD deploy database firewalling capabilities, Database Activity Monitoring
  (DAM), or SQL pattern anomaly detection engines (e.g., Oracle Database Firewall, GreenSQL, AWS GuardDuty RDS Protection, Azure SQL
  Advanced Threat Protection). The firewall MUST establish an approved query syntax baseline, alerting on or blocking statements that
  exhibit anomalous Abstract Syntax Trees (ASTs), unapproved structural changes, or known SQLi signatures.
- **Security Objective:** Detect and block zero-day SQL injection attacks in real time at the database protocol layer, even if application
  safeguards are bypassed.
- **Risk:** Complex enterprise applications frequently contain legacy endpoints where parameterization is incomplete; without database-layer
  inspection, SQLi attacks against these endpoints succeed completely undetected.
- **Applicability:** Critical databases storing financial, medical, or classified information.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database firewall or cloud threat detection configuration (e.g., Azure Defender for SQL, AWS GuardDuty RDS).
  2. Verify that SQL anomaly detection rules are active and configured to monitor all production application connections.
  3. Transmit a simulated SQL injection probe (e.g., `' OR '1'='1` or `UNION SELECT NULL, NULL`) from an authorized test connection.
  4. Verify that the database firewall or threat detection engine generates a high-severity security alert within 60 seconds.
  5. Check SIEM event ingestion to confirm real-time receipt of the database injection alert.
- **Expected Result:** Database threat monitoring detects SQL injection patterns and transmits alerts to security operations.
- **Evidence:** Database threat detection configuration dashboards, test injection alert notifications, and SIEM incident logs.
- **Remediation:** Enable cloud threat detection for managed databases (e.g., AWS GuardDuty RDS, Azure SQL Advanced Threat Protection)
  or deploy DAM appliances with AST-based SQL inspection.
- **References:** NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-SQLI-006 Disabling Dangerous Database Extensions and Command Execution Procedures

- **Requirement:** Database engines MUST disable or drop all built-in stored procedures, extended stored procedures, and native packages
  that allow interaction with the host operating system, local file system, external network sockets, or Windows Registry. Specifically,
  procedures including `xp_cmdshell`, `sp_OACreate`, `sp_OAMethod` in SQL Server, `UTL_FILE`, `UTL_HTTP`, `UTL_TCP`, `UTL_SMTP` in Oracle,
  and `COPY ... FROM PROGRAM` in PostgreSQL MUST be disabled or strictly restricted to superusers with all `PUBLIC` grants revoked.
- **Security Objective:** Eliminate high-impact post-exploitation primitives, preventing SQL injection vulnerabilities from escalating
  into operating system command execution, host compromise, or internal network lateral movement.
- **Risk:** Attackers discovering SQL injection vulnerabilities immediately leverage these procedures to spawn reverse shells, write
  web shells to host disks, read sensitive host files, or exfiltrate database contents via outbound DNS/HTTP requests.
- **Applicability:** All production relational database systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Microsoft SQL Server, execute:
     `SELECT name, value_in_use FROM sys.configurations WHERE name IN ('xp_cmdshell', 'Ole Automation Procedures');`
     and verify `value_in_use = 0`.
  2. In Oracle, check permissions:
     `SELECT grantee, table_name, privilege FROM dba_tab_privs`
     `WHERE table_name IN ('UTL_FILE', 'UTL_HTTP', 'UTL_TCP', 'DBMS_JAVA') AND grantee = 'PUBLIC';`
     and verify zero rows.
  3. In PostgreSQL, verify that non-superusers cannot execute `COPY ... FROM PROGRAM` and untrusted procedural languages are absent.
  4. Attempt to execute an OS command procedure from an application role connection; verify immediate permission denied failure.
- **Expected Result:** Dangerous OS command and file system procedures are disabled or restricted; `PUBLIC` privileges are revoked.
- **Evidence:** Query results from `sys.configurations`, `dba_tab_privs`, and permission denied test execution transcripts.
- **Remediation:** Disable Ole Automation and `xp_cmdshell` in SQL Server (`sp_configure 'xp_cmdshell', 0; RECONFIGURE;`), and revoke
  `PUBLIC` execution rights on `UTL_` packages in Oracle (`REVOKE EXECUTE ON UTL_FILE FROM PUBLIC;`).
- **References:** NIST SP 800-53 Rev. 5, CM-7, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>

### DB-SQLI-007 Automated Static and Dynamic Analysis for Database Code Assets

- **Requirement:** All database code assets—including stored procedure source files, DDL migration scripts, database view definitions,
  trigger source code, and ORM query mapping files—MUST be integrated into automated Static Application Security Testing (SAST) pipelines.
  SAST rules MUST scan for dynamic SQL concatenation, unparameterized queries, dangerous procedure usage, and unconstrained permissions.
  The CI/CD pipeline MUST fail builds that introduce high-severity SQL injection vulnerabilities into database migration scripts.
- **Security Objective:** Detect and eliminate SQL injection vulnerabilities and unsafe procedural patterns during development and code
  review prior to production deployment.
- **Risk:** Manual code reviews routinely overlook subtle dynamic SQL concatenation or second-order injection paths in complex stored
  procedures, allowing exploitable flaws to enter production databases.
- **Applicability:** All development workflows managing database migrations, schemas, and stored procedures.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definition files (e.g., GitHub Actions, GitLab CI) for automated database SAST scanning steps.
  2. Confirm that SAST scanners (e.g., Semgrep, SonarQube, sqlfluff, CodeQL) include rulesets for SQL, PL/SQL, or T-SQL code.
  3. Review CI/CD pipeline branch protection rules; verify that pipeline failures block pull request merging.
  4. Introduce a test migration script containing dynamic string concatenation into a test branch; verify that the CI pipeline
     flags the violation and halts the build.
- **Expected Result:** Automated SAST tools analyze all database migration and procedure code, failing builds on detected SQLi risks.
- **Evidence:** CI/CD pipeline configuration files, scanner rule profiles, and pipeline execution logs demonstrating blocked vulnerable PRs.
- **Remediation:** Add SQL SAST rules (e.g., Semgrep SQL rules, SonarQube T-SQL/PL-SQL analyzer) to CI/CD workflows and enforce gating.
- **References:** NIST SP 800-218, PW.1, PW.2 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-SQLI-001 | Server-Side Prepared Statements and Parameterized Queries | Required | NOT-TESTED | | | | |
| DB-SQLI-002 | Prohibition of Dynamic SQL Execution in Stored Procedures and Triggers | Required | NOT-TESTED | | | | |
| DB-SQLI-003 | Principle of Least Privilege in Query Execution Contexts | Required | NOT-TESTED | | | | |
| DB-SQLI-004 | Input Sanitization and Strong Typing in Database Stored Logic | Required | NOT-TESTED | | | | |
| DB-SQLI-005 | Database-Level Firewall Rules and Anomaly Detection | Recommended | NOT-TESTED | | | | |
| DB-SQLI-006 | Disabling Dangerous Database Extensions and Command Execution Procedures | Required | NOT-TESTED | | | | |
| DB-SQLI-007 | Automated Static and Dynamic Analysis for Database Code Assets | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- Microsoft SQL Server Security Documentation (2022) —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/> — Microsoft Documentation License
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN

**Related checklists**

- [web-input-validation.md](../04-web-application-security/web-input-validation.md) (`WEB-INPUT`)
- [web-sql-injection-prevention.md](../04-web-application-security/web-sql-injection-prevention.md) (`WEB-SQLI`)
- [input-validation.md](../05-api-web-services-security/input-validation.md) (`API-INPUT`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [`database-configuration-hardening.md`](database-configuration-hardening.md) (`DB-HARDENING`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
