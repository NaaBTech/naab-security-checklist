# Database Auditing Security Checklist

## Metadata

- **Checklist ID:** DB-AUDIT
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

Comprehensive security auditing is essential for establishing accountability, detecting unauthorized schema alterations, tracing
data breaches, and ensuring compliance across enterprise database systems. Database administrative accounts wield extensive powers to
alter schema structures, modify user privileges, bypass application logic, and extract bulk sensitive records.
This checklist provides concrete, verifiable technical requirements for implementing robust database audit logging across relational
and NoSQL databases. It covers native auditing configuration, DDL and privileged operation tracking, sensitive data access logging,
audit log immutability, SIEM integration, and the separation of administrative duties from audit trail governance.

## 2. Scope

**In scope**

- Native database audit logging configuration (PostgreSQL `pgaudit`, MySQL Enterprise Audit, SQL Server Audit, Oracle Unified Audit,
  MongoDB Audit).
- Logging of database authentication events, successful logins, failed attempts, and connection origins.
- Auditing of Data Definition Language (DDL) statements, schema alterations, and system configuration modifications.
- Auditing of Data Control Language (DCL) statements, role creation, and privilege grants.
- Selective Data Manipulation Language (DML) auditing on designated high-sensitivity tables and regulated data columns.
- Cryptographic integrity, write-once storage, and tamper-resistance of database audit trails.
- Real-time audit log streaming to centralized SIEM / log management platforms.
- Separation of duties preventing database administrators from disabling, modifying, or truncating audit logs.

**Out of scope**

- Host operating system event auditing is governed in Domain 03 (`SRV-AUDIT` and `WND-EVT`).
- Centralized SIEM collection architectures and SOC correlation rules are covered in Domain 13.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Effective database auditing balances security visibility against performance overhead and storage consumption:

1. **Native Audit Engines:** Relying on standard error logs is insufficient for compliance; databases require dedicated auditing
   facilities (e.g., `pgaudit` extension in PostgreSQL, SQL Server Server/Database Audit Specifications, Oracle Unified Auditing)
   that record detailed execution context, including session user, current role, client IP, statement text, and execution outcome.
2. **DDL and DCL Auditing:** All statements altering database objects (`CREATE`, `ALTER`, `DROP`) and security policies (`GRANT`,
   `REVOKE`) must be logged unconditionally regardless of the executing role.
3. **Selective DML Auditing:** Indiscriminately logging every `SELECT` query across large OLTP databases causes catastrophic I/O
   degradation and storage exhaustion. Auditing must target access to tables containing classified sensitive data (PII, financial,
   authentication tokens), queries executed by privileged administrative roles, or queries modifying production state.
4. **Separation of Duties (SoD):** A fundamental audit requirement is that the database superuser (`postgres`, `sa`, `root`) cannot
   alter or delete the audit trail. Audit logs must be directed to append-only files or remote syslog/SIEM servers with read-only
   access for security auditors.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on target database instances (`SUPERUSER`, `CONTROL SERVER`, `AUDIT_ADMIN`, or cloud DBA).
- Host operating system access to inspect database audit log directories and file system permissions.
- Access to centralized log management / SIEM console to verify event ingestion and field parsing.
- Query interface access to execute and inspect native audit catalog views (`sys.fn_get_audit_file`, `UNIFIED_AUDIT_TRAIL`).
- Execution of test DDL and DCL transactions to verify triggered audit events.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-AUDIT-001 Native Database Audit Facility Configuration and Activation

- **Requirement:** Database engines MUST activate native, purpose-built auditing modules or extensions (such as PostgreSQL `pgaudit`,
  MySQL Enterprise Audit / Percona Audit Log Plugin, Microsoft SQL Server Audit, Oracle Unified Auditing, or MongoDB Audit). The audit
  facility MUST be configured at the instance/server level and initialized automatically upon database service startup. Standard error
  logging or query execution trace debugging MUST NOT be used as a substitute for a structured audit subsystem.
- **Security Objective:** Provide structured, tamper-evident audit records containing complete session, principal, and statement
  metadata for all security-relevant database operations.
- **Risk:** Without a dedicated audit facility, security investigations cannot determine who performed unauthorized actions, what data
  was accessed, or how privilege escalation was achieved.
- **Applicability:** All production and staging database instances processing sensitive or business-critical data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, check `shared_preload_libraries` in `postgresql.conf`; verify `pgaudit` is listed and `pgaudit.log` is configured.
  2. In MySQL, execute `SHOW PLUGINS LIKE 'audit_log';` or query `performance_schema` to confirm the audit plugin is `ACTIVE`.
  3. In Microsoft SQL Server, query `SELECT name, is_state_enabled FROM sys.server_audits;` and confirm `is_state_enabled = 1`.
  4. In Oracle, query `SELECT VALUE FROM V$OPTION WHERE PARAMETER = 'Unified Auditing';` and confirm `TRUE`.
  5. In MongoDB, inspect `mongod.conf` for `auditLog.destination` and `auditLog.format: BSON` or `JSON`.
- **Expected Result:** Native audit engine is loaded, enabled at service startup, and actively capturing events.
- **Evidence:** Plugin status queries, server audit catalog records, and database configuration file parameters.
- **Remediation:** Enable the vendor audit module (e.g., add `pgaudit` to `shared_preload_libraries` in PostgreSQL, install `audit_log`
  plugin in MySQL, or create a Server Audit in SQL Server).
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>

### DB-AUDIT-002 Comprehensive Authentication and Session Event Auditing

- **Requirement:** Database audit policies MUST log all authentication attempts, including successful user logins, failed login attempts,
  disconnections, and connection origin network addresses (client IP and port). Audit records for authentication events MUST record the
  authenticated username, the requested database name, authentication method, client application identifier, timestamp with millisecond
  precision, and specific failure reason (e.g., invalid password, expired account, unauthorized client host).
- **Security Objective:** Enable detection of credential stuffing, brute-force password guessing attacks, and unauthorized connection
  attempts from unapproved network endpoints.
- **Risk:** Failure to log authentication events blinds security monitoring to ongoing credential attacks and prevents attribution
  during post-incident forensics.
- **Applicability:** All database instances accepting network connections.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database audit policy configurations for session logging (e.g., PostgreSQL `log_connections = on`, `log_disconnections = on`,
     MySQL audit filter for `connect` events, SQL Server audit action groups `SUCCESSFUL_LOGIN_GROUP` and `FAILED_LOGIN_GROUP`).
  2. Initiate an intentional failed login attempt using an invalid password from a test host.
  3. Inspect the audit log; verify an event was generated containing timestamp, client IP, username, and authentication failure reason.
  4. Initiate a successful login from an authorized application role; verify the login event is logged with full session metadata.
- **Expected Result:** Both successful logins and failed authentication attempts are logged with client IP, username, and timestamp.
- **Evidence:** Audit log extracts demonstrating capture of successful and failed authentication events.
- **Remediation:** Configure `log_connections = on` and `log_disconnections = on` in `postgresql.conf`, or add login audit action groups
  in SQL Server Server Audit specifications.
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-3, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.3.1 — <https://asvs.owasp.org/>

### DB-AUDIT-003 Auditing of DDL, DCL, and Administrative Operations

- **Requirement:** Database audit configurations MUST capture all Data Definition Language (DDL) statements (`CREATE`, `ALTER`, `DROP`,
  `TRUNCATE`), Data Control Language (DCL) statements (`GRANT`, `REVOKE`), role administration operations (`CREATE ROLE`, `ALTER USER`,
  `DROP USER`), and server-level configuration changes. Auditing of administrative operations MUST apply to all principals, including
  database superusers, database administrators, and automated schema migration roles.
- **Security Objective:** Maintain a complete, immutable audit record of schema alterations, privilege elevations, and configuration
  modifications to prevent and trace insider threats and unauthorized schema tampering.
- **Risk:** Unlogged DDL and DCL operations allow rogue administrators or compromised superuser credentials to alter security policies,
  inject backdoors (e.g., malicious triggers or views), or exfiltrate permissions without leaving an investigative trail.
- **Applicability:** All relational and document database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review database audit policy definitions: in PostgreSQL verify `pgaudit.log` includes `ddl, role`; in SQL Server check for
     `SCHEMA_OBJECT_CHANGE_GROUP`, `DATABASE_ROLE_MEMBER_CHANGE_GROUP`, and `DATABASE_PERMISSION_CHANGE_GROUP`.
  2. Execute a test DDL statement from an administrative session (e.g., `CREATE TABLE audit_test (id int); DROP TABLE audit_test;`).
  3. Execute a test DCL statement (e.g., `GRANT SELECT ON audit_test TO test_role;`).
  4. Verify that audit log records are immediately generated recording the executing user, client host, exact statement text, and timestamp.
- **Expected Result:** All DDL and DCL operations generate detailed audit records documenting statement text and acting identity.
- **Evidence:** Audit configuration manifests, test DDL execution transcripts, and corresponding audit log entries.
- **Remediation:** Update audit policies to include DDL and DCL action classes (e.g., set `pgaudit.log = 'ddl, role, write'` in
  `postgresql.conf`, or enable role/schema audit action groups in SQL Server).
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.3.3 — <https://asvs.owasp.org/>

### DB-AUDIT-004 Targeted Auditing of Sensitive Data Access (DML)

- **Requirement:** Databases containing highly confidential, financial, healthcare, or regulatory data MUST enforce targeted Data
  Manipulation Language (DML) auditing (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) on designated sensitive tables, schemas, or views.
  Auditing policies SHOULD capture query execution across sensitive objects while excluding high-volume, low-risk operational tables
  to preserve system performance.
- **Security Objective:** Provide accountability for access to regulated data elements, enabling detection of unauthorized data browsing,
  bulk exfiltration, or unauthorized record modifications.
- **Risk:** Without DML auditing on sensitive tables, malicious insiders or attackers who compromise application accounts can browse or
  steal sensitive records undetected.
- **Applicability:** Databases processing classified sensitive data (PCI-DSS PAN, HIPAA ePHI, GDPR sensitive personal data).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database audit policy configurations for object-level audit rules targeting sensitive tables (e.g., SQL Server Database
     Audit Specification targeting `customer_payment_methods`, Oracle Unified Audit policy for `SELECT` on `credit_cards`).
  2. In PostgreSQL, check if `pgaudit.log_relation = on` or specific table audit roles are assigned.
  3. Execute a test `SELECT` and `UPDATE` query against a sensitive table using an authorized user account.
  4. Query the audit trail; verify that the audit log captures the executing principal, affected table, operation type, and execution time.
- **Expected Result:** DML operations on sensitive tables generate audit records documenting user identity and query type.
- **Evidence:** Database audit specification manifests and audit trail query records.
- **Remediation:** Create targeted database audit specifications for sensitive tables (e.g., in SQL Server:
  `ADD (SELECT, INSERT, UPDATE, DELETE ON dbo.SensitiveTable BY public)`).
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.1.1, V16.3.3 — <https://asvs.owasp.org/>

### DB-AUDIT-005 Audit Log Integrity, Immutability, and Separation of Duties

- **Requirement:** Database audit log files and storage destinations MUST be protected against tampering, modification, and unauthorized
  deletion. Database administrators (DBAs) and database service accounts MUST NOT possess operating system or file system privileges to
  delete, overwrite, or truncate audit log files. Audit logs written to local disks MUST enforce append-only permissions or be forwarded
  synchronously to external, write-once (WORM) storage or dedicated log collection appliances.
- **Security Objective:** Ensure that audit trails remain forensically sound and cannot be altered or purged by an attacker or rogue DBA
  attempting to conceal malicious activity.
- **Risk:** If a database administrator or compromised superuser account can modify or truncate audit logs, the entire audit trail is
  rendered untrustworthy for forensics and legal compliance.
- **Applicability:** All production database environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect file system permissions on the database audit log directory: verify that the database service account has write/append access
     but non-administrative OS users have zero access (`0700` or `0750`).
  2. Verify that local audit files are mounted on dedicated partitions with `noexec` or managed via an append-only file
     attribute (`chattr +a`).
  3. Attempt to delete or overwrite an active audit log file using a standard database administrative session; verify failure.
  4. Confirm that audit log shipping to centralized log servers uses dedicated transport credentials distinct from database admin users.
- **Expected Result:** Audit log files cannot be deleted or modified by database engine users; separation of duties is strictly enforced.
- **Evidence:** File system permission listings (`ls -ld`, `stat`), access control lists, and audit log write test transcripts.
- **Remediation:** Restrict audit directory permissions to root-owned append-only files, stream logs via OS syslog/auditd daemon, or ship
  logs to AWS S3 Object Lock / WORM storage buckets.
- **References:** NIST SP 800-53 Rev. 5, AC-6, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>

### DB-AUDIT-006 Real-Time Audit Log Forwarding and SIEM Integration

- **Requirement:** Database audit logs MUST be forwarded in near real-time (within 60 seconds) to a centralized Security Information
  and Event Management (SIEM) system, log aggregation platform, or security data lake. Log forwarding agents (e.g., Fluentbit, Vector,
  Filebeat, CloudWatch Agent, native syslog) MUST transmit logs over encrypted TLS connections with mutual authentication.
- **Security Objective:** Centralize database security telemetry for real-time threat detection, correlation with network and application
  logs, and preservation in the event of database server compromise.
- **Risk:** Storing audit logs solely on the local database server delays threat detection and results in total loss of investigative
  evidence if the database virtual machine or storage array is destroyed or wiped.
- **Applicability:** All enterprise and production databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the running processes on the database host to confirm the presence of an active log forwarding agent
     (e.g., `vector`, `fluent-bit`).
  2. Verify the log shipper configuration: confirm destination points to centralized SIEM/logging cluster via TLS (`protocol = tls`).
  3. Execute a test auditable transaction on the database.
  4. Query the SIEM console; confirm that the generated database audit event is indexed and searchable within 60 seconds.
  5. Verify that key event fields (username, client IP, statement, timestamp, status) are correctly parsed into structured fields.
- **Expected Result:** Database audit events are forwarded in real time over TLS and correctly parsed in the central SIEM.
- **Evidence:** Log shipper configuration files, process status outputs, and SIEM search query screenshots or API JSON responses.
- **Remediation:** Deploy a lightweight log forwarding agent on database hosts, configure TLS certificate validation to the SIEM receiver,
  and build field parsing rules for database audit formats.
- **References:** NIST SP 800-53 Rev. 5, AU-6, AU-9, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/>

### DB-AUDIT-007 Masking of Sensitive Data in Audit Logs

- **Requirement:** Database audit logging configurations and query logging engines MUST prevent the capture of sensitive plaintext data—such
  as user passwords, credit card numbers, national identification numbers, and cryptographic keys—within audit log text fields. Audit
  subsystems MUST redact, mask, or suppress parameter values containing sensitive data patterns, or utilize parameter hashing before
  writing query strings to audit records.
- **Security Objective:** Prevent audit trails from becoming an unintended secondary repository of sensitive business data and credentials.
- **Risk:** Plaintext SQL query auditing that captures statement parameters will log user passwords during `CREATE USER` / `ALTER USER`
  statements, or customer payment card numbers in raw `INSERT` statements, exposing sensitive data to anyone with log read access.
- **Applicability:** All database audit logging configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database audit parameters for password suppression or redaction settings (e.g., PostgreSQL `pgaudit.log_parameter = off` or
     `log_parameter_max_length = 0`, MySQL audit log password masking filters, SQL Server automatic password suppression in
     `CREATE/ALTER LOGIN`, since native PostgreSQL logs do not automatically redact credentials inside arbitrary DML/DDL literals).
  2. Execute a simulated user creation or password update statement (e.g., `ALTER USER test_user WITH PASSWORD 'secret123';`).
  3. Inspect the resulting audit log record; verify that the password literal is replaced with `*****`, `<redacted>`, or suppressed.
  4. Verify that application query parameter auditing does not expose PCI-DSS card data or encryption keys in plaintext log records.
- **Expected Result:** Passwords and sensitive parameters are masked or redacted in audit log records.
- **Evidence:** Audit log extracts demonstrating password masking during administrative operations.
- **Remediation:** Enable vendor password masking rules in audit plugins, avoid logging raw DML values on unmasked sensitive tables,
  and enforce parameterized queries so only statement templates are logged.
- **References:** NIST SP 800-53 Rev. 5, AU-3, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V16.2.5 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-AUDIT-001 | Native Database Audit Facility Configuration and Activation | Required | NOT-TESTED | | | | |
| DB-AUDIT-002 | Comprehensive Authentication and Session Event Auditing | Required | NOT-TESTED | | | | |
| DB-AUDIT-003 | Auditing of DDL, DCL, and Administrative Operations | Required | NOT-TESTED | | | | |
| DB-AUDIT-004 | Targeted Auditing of Sensitive Data Access (DML) | Recommended | NOT-TESTED | | | | |
| DB-AUDIT-005 | Audit Log Integrity, Immutability, and Separation of Duties | Required | NOT-TESTED | | | | |
| DB-AUDIT-006 | Real-Time Audit Log Forwarding and SIEM Integration | Required | NOT-TESTED | | | | |
| DB-AUDIT-007 | Masking of Sensitive Data in Audit Logs | Required | NOT-TESTED | | | | |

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
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-authentication.md](database-authentication.md) (`DB-AUTH`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [`database-monitoring.md`](database-monitoring.md) (`DB-MONITOR`)
- [`sensitive-data-protection.md`](sensitive-data-protection.md) (`DB-DATA`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
