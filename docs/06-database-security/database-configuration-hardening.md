# Database Configuration Hardening Security Checklist

## Metadata

- **Checklist ID:** DB-HARDENING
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

Database daemons are complex software platforms that interact directly with low-level operating system APIs, file systems, network
interfaces, and shared memory segments. Default database installations frequently prioritize convenience, enabling legacy debugging
protocols, sample databases, broad file system privileges, unconstrained memory allocations, and administrative shell helpers.
This checklist provides concrete, verifiable technical requirements for hardening database daemon configurations and host execution
environments, ensuring that database processes run with minimal operating system privileges, restrictive umasks, disabled external
extensions, bound resource allocations, and sanitized error disclosures.

## 2. Scope

**In scope**

- Running database daemons under dedicated, unprivileged operating system service accounts.
- File system access control, configuration file permissions, data directory security, and process umask hardening.
- Disabling default sample databases, demonstration schemas, test accounts, and remote management utilities.
- Restricting untrusted User-Defined Functions (UDFs), foreign data wrappers (FDWs), and native dynamic libraries.
- Establishing query timeout thresholds, connection limits, and memory consumption boundaries to mitigate Denial of Service (DoS).
- Sanitizing database error messages and suppressing internal stack traces, schema details, and file paths.
- Operating system sandboxing, Linux kernel capabilities, seccomp filters, and core dump memory sanitization.

**Out of scope**

- Database network exposure and firewall controls are detailed in `database-network-exposure.md`.
- Operating system-level host hardening is governed in Domain 03 (`LNX-HARDEN` and `WND-HARDEN`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Hardening the database daemon forms the core defense against host privilege escalation and lateral movement:

1. **Service Account Isolation:** Database daemons (e.g., `postgres`, `mysql`, `mssql`, `mongod`) must never execute under root or
   `NT AUTHORITY\SYSTEM`. If an attacker achieves Remote Code Execution (RCE) via a database vulnerability or malicious stored procedure,
   the blast radius is confined to unprivileged service boundaries.
2. **Strict File System Boundaries:** The database service account requires ownership and access strictly to its configuration and data
   directories. All other host file systems must be inaccessible. Restrictive process umask (`0027` or `0077`) ensures newly created
   tablespaces and write-ahead log files are shielded from unauthorized host users.
3. **Restricting Dynamic Extensions (UDFs):** Native extensions (such as PostgreSQL C-language functions, MySQL `libplugin`, or SQL
   Server CLR integration) execute arbitrary native code inside the database address space. Restricting extension loading to signed,
   trusted system directories prevents attackers from executing arbitrary shared libraries (`.so` / `.dll`).
4. **Denial of Service (DoS) Containment:** Unbounded query allocations allow unindexed or recursive queries to exhaust host CPU,
   file descriptors, and RAM, crashing the database engine. Enforcing statement timeouts, max connections, and query memory bounds
   protects cluster availability.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Operating system command shell access with administrative privileges (`sudo` on Linux, Administrator on Windows).
- Database administrative query interface access (`psql`, `mysql`, `sqlcmd`, `mongosh`).
- Access to database daemon configuration files (`postgresql.conf`, `my.cnf`, `mongod.conf`, Registry).
- Operating system process inspection utilities (`ps`, `systemctl`, `Get-Process`, `Get-Service`).
- Inspection of operating system permission bits and access control lists on database directories.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-HARDENING-001 Dedicated Unprivileged Service Account Execution

- **Requirement:** Database daemons MUST execute under a dedicated, unprivileged operating system service account (e.g., `postgres`,
  `mysql`, `mongod`, `NT Service\MSSQLSERVER`). Database services MUST NOT run under superuser accounts (`root`, `Administrator`,
  or `LocalSystem`). The service account MUST NOT possess an interactive login shell, MUST NOT belong to the `sudoers` or local
  administrators group, and MUST have its password or interactive authentication disabled.
- **Security Objective:** Confine the blast radius of database engine exploits or code execution vulnerabilities, preventing attackers
  from obtaining host operating system superuser privileges.
- **Risk:** Running a database as `root` or `LocalSystem` means any SQL injection leading to command execution (or a buffer overflow in
  the database network parser) results in complete compromise of the underlying host operating system.
- **Applicability:** All self-managed database daemon installations across Linux and Windows operating systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On Linux, execute `ps -ef | grep -E 'postgres|mysqld|mongod|sqlservr'` and inspect the process owner (UID/user column).
  2. Verify that the running process owner is an unprivileged user (UID != 0, not `root`).
  3. Inspect `/etc/passwd` for the database service account and verify the shell is configured as `/usr/sbin/nologin` or `/bin/false`.
  4. Verify the database account is absent from `/etc/sudoers` and `sudoers.d/`.
  5. On Windows, execute `Get-WmiObject win32_service | Where-Object {$_.Name -like "*SQL*"} | Select Name, StartName` in PowerShell
     and confirm the service runs under a virtual service account (e.g., `NT Service\MSSQLSERVER`) or managed service account (gMSA),
     not `LocalSystem`.
- **Expected Result:** Database process runs under a dedicated unprivileged user with no interactive login shell and no admin rights.
- **Evidence:** Process status outputs (`ps -ef`, `Get-WmiObject`), `/etc/passwd` extracts, and service configuration properties.
- **Remediation:** Reconfigure database systemd unit files or Windows Service configurations to execute under an unprivileged dedicated
  user; lock the service user account password (`passwd -l`).
- **References:** NIST SP 800-53 Rev. 5, AC-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>

### DB-HARDENING-002 Restrictive File System Permissions and Process Umask

- **Requirement:** Database data directories, transaction logs, configuration files, and SSL/TLS private keys MUST enforce restrictive
  file system permissions. On Linux hosts, data directories MUST be owned by the database user and group with permissions `0700` or `0750`;
  configuration files MUST be `0640` or `0600`; TLS private keys MUST be `0600` or `0400`. The database daemon process MUST enforce a
  restrictive umask (`0027` or `0077`). On Windows hosts, NTFS ACLs MUST restrict access exclusively to the database service account and
  the local Administrators group, disabling inheritance from drive roots.
- **Security Objective:** Prevent local non-administrative users, co-hosted services, or compromised processes from reading database
  data files, stealing private keys, or tampering with database configuration.
- **Risk:** World-readable database files or weak directory permissions allow unprivileged local users or attackers with low-privilege
  host access to extract raw data, read passwords from configuration files, or inject malicious configurations.
- **Applicability:** All database server hosts and file storage directories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On Linux, inspect database directory permissions: `stat -c "%a %U %G %n" /var/lib/postgresql/data` (or MySQL / MongoDB data dir).
  2. Verify that directory permissions do not exceed `0700` or `0750`.
  3. Verify that TLS private key files enforce permissions `0600` or `0400` owned strictly by the service user.
  4. Inspect the process umask: check `/proc/<db_pid>/status` for `Umask: 0027` or `0077`, or verify the systemd service file contains
     `UMask=0027`.
  5. On Windows, execute `icacls "C:\Program Files\Microsoft SQL Server\MSSQL*\MSSQL\DATA"` and confirm only `NT Service\MSSQLSERVER`
     and `Administrators` have permissions.
- **Expected Result:** Database data directories, configs, and private keys enforce strict permissions with zero world-access bits.
- **Evidence:** `stat`, `ls -la`, and `icacls` permission outputs.
- **Remediation:** Apply `chmod 0700` to data directories, `chmod 0600` to private keys, `chmod 0640` to config files, `chown` to the
  database service account, and add `UMask=0027` to systemd service unit files.
- **References:** NIST SP 800-53 Rev. 5, AC-3, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-HARDENING-003 Disabling Remote Administrative Interfaces and Unnecessary Features

- **Requirement:** Production database installations MUST disable or remove all sample databases, demonstration schemas, test user
  accounts, default empty passwords, web-based management consoles, and unneeded external network listeners. Default databases (such as
  `test` in MySQL, `sample` in Oracle, or `AdventureWorks` in SQL Server) MUST be dropped. Embedded HTTP/web management consoles (such as
  MongoDB legacy HTTP status interface or MySQL enterprise monitor agent) MUST be disabled unless explicitly required and access-controlled.
- **Security Objective:** Minimize the database attack surface by eliminating default attack vectors, well-known test credential pairs,
  and unauthenticated management endpoints.
- **Risk:** Sample databases and default test accounts contain known schema structures, weak permissions, and documented credentials
  routinely leveraged by automated scanners and penetration testers for initial foothold.
- **Applicability:** All production and staging database environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MySQL, execute `SELECT user, host FROM mysql.user WHERE user = '' OR user = 'test';` and confirm zero rows returned.
  2. In MySQL, check for the existence of the `test` database: `SHOW DATABASES LIKE 'test';` and confirm it is absent.
  3. In Oracle, verify that demonstration schemas (`SCOTT`, `HR`, `OE`, `PM`) are either dropped or locked with expired passwords.
  4. In MongoDB, verify in `mongod.conf` that `net.http.enabled` is absent or set to `false`.
  5. In SQL Server, confirm sample databases (`AdventureWorks`, `Northwind`) are absent from `sys.databases`.
- **Expected Result:** Sample databases, anonymous accounts, and test schemas are completely absent from production instances.
- **Evidence:** Database catalog query results and configuration file extracts demonstrating feature deactivation.
- **Remediation:** Execute `mysql_secure_installation` or manually drop test databases and anonymous users (`DROP DATABASE test;
  DROP USER ''@'localhost';`); drop sample schemas in enterprise databases.
- **References:** NIST SP 800-53 Rev. 5, CM-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-HARDENING-004 Untrusted User-Defined Functions (UDFs) and External Extension Restrictions

- **Requirement:** Database engines MUST restrict the installation, compilation, and execution of User-Defined Functions (UDFs),
  external stored procedures, dynamic link libraries, and third-party extensions. Untrusted procedural languages (e.g., PostgreSQL
  `plperlu`, `plpythonu`, `pltclu`) MUST NOT be installed. Loading of dynamic library files MUST be restricted to certified, read-only
  system directories. Features permitting operating system command execution (such as SQL Server `xp_cmdshell` and Oracle `DBMS_SCHEDULER`
  OS jobs) MUST be disabled.
- **Security Objective:** Prevent untrusted database users or SQL injection payloads from executing arbitrary operating system code,
  loading malicious binaries, or bypassing database security controls via native extensions.
- **Risk:** If UDF or untrusted procedural language execution is enabled, any database account with create routine privileges (or an
  application susceptible to SQL injection) can execute arbitrary shell commands on the host operating system.
- **Applicability:** All relational databases supporting procedural extensions and external libraries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `SELECT lanname, lanpltrusted FROM pg_language WHERE NOT lanpltrusted;` and confirm untrusted languages
     (`plpythonu`, `plperlu`) are absent.
  2. In Microsoft SQL Server, execute:
     `SELECT name, value_in_use FROM sys.configurations WHERE name IN ('xp_cmdshell', 'clr enabled', 'show advanced options');`
     and verify `value_in_use = 0` for `xp_cmdshell` and `clr enabled`.
  3. In MySQL, check `SELECT @@plugin_dir;` and confirm file system permissions on the plugin directory prevent writing by non-root users;
     verify `SHOW VARIABLES LIKE 'local_infile';` is `OFF`.
  4. In Oracle, verify that `UTL_FILE`, `UTL_TCP`, `UTL_HTTP`, and `DBMS_JAVA` privileges are revoked from `PUBLIC`.
- **Expected Result:** Untrusted procedural languages and OS command execution extensions are disabled; plugin directories are read-only.
- **Evidence:** Query outputs from `pg_language`, `sys.configurations`, and directory permission listings.
- **Remediation:** In MSSQL run `sp_configure 'xp_cmdshell', 0; RECONFIGURE;`; in PostgreSQL execute `DROP EXTENSION IF EXISTS <name>;`;
  in MySQL set `local_infile = OFF` in `my.cnf`.
- **References:** NIST SP 800-53 Rev. 5, CM-7, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>

### DB-HARDENING-005 Resource Consumption Bounds and DoS Mitigation

- **Requirement:** Database engines MUST configure strict resource consumption limits to protect cluster availability against denial
  of service (DoS), query resource exhaustion, and memory starvation. Configurations MUST establish maximum concurrent connection limits
  (`max_connections`), per-statement execution timeouts (`statement_timeout` or `max_execution_time`), idle connection timeouts
  (`idle_in_transaction_session_timeout`), and maximum memory allocation bounds for query work buffers
  (`work_mem`, `innodb_buffer_pool_size`).
- **Security Objective:** Prevent runaway queries, unindexed Cartesian joins, or distributed connection exhaustion attacks from exhausting
  system RAM, CPU, or connection slots and taking the database offline.
- **Risk:** Without resource constraints, a single malicious or poorly written query can consume all available RAM, triggering the
  operating system Out-Of-Memory (OOM) killer to terminate the database daemon, or exhaust all available connection slots.
- **Applicability:** All production database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, inspect `postgresql.conf` for `statement_timeout > 0`, `idle_in_transaction_session_timeout > 0`, and realistic
     `max_connections` (appropriate for instance size, typically 100-500 behind connection poolers).
  2. In MySQL, inspect `SHOW VARIABLES LIKE 'max_connections';` and `SHOW VARIABLES LIKE 'max_execution_time';` to verify active thresholds.
  3. In MongoDB, inspect `net.maxIncomingConnections` in `mongod.conf`.
  4. Execute a simulated long-running statement exceeding the timeout threshold (e.g., `SELECT pg_sleep(30);` when timeout is 5000ms);
     verify the query is aborted with a timeout cancellation message.
- **Expected Result:** Query execution timeouts, connection bounds, and idle transaction timeouts are configured and actively enforced.
- **Evidence:** Configuration file parameter values and test query execution logs demonstrating timeout enforcement.
- **Remediation:** Configure `statement_timeout = 30000` (30s) and `idle_in_transaction_session_timeout = 60000` (60s) in `postgresql.conf`,
  or `max_execution_time = 30000` in MySQL `my.cnf`.
- **References:** NIST SP 800-53 Rev. 5, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-HARDENING-006 Error Message Masking and Diagnostic Information Sanitization

- **Requirement:** Database servers MUST configure error handling and logging parameters to prevent leaking sensitive diagnostic
  details, internal file system paths, SQL syntax snippets, table structures, and credential information to client applications.
  Client error messages MUST return generic error codes or high-level status descriptions. Verbose diagnostic traces, debug logs, and
  stack dumps MUST be directed exclusively to secured internal database server logs with restricted read access.
- **Security Objective:** Prevent attackers from harvesting internal schema details, software patch levels, and underlying operating
  system paths through error-based reconnaissance and error-based SQL injection.
- **Risk:** Detailed database error messages returned to clients accelerate exploit development by revealing column names, data types,
  library versions, and file paths, facilitating blind or error-based SQL injection exploitation.
- **Applicability:** All client-facing database error responses and logging outputs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, verify `client_min_messages = error` or `notice` in `postgresql.conf`, ensuring debug messages are not sent to clients.
  2. Transmit an invalid SQL statement with syntax errors from a standard client application connection.
  3. Inspect the returned client payload; verify that server file paths, OS details, and internal execution stack traces are suppressed.
  4. Review database server error log configurations; verify that detailed diagnostic traces are written strictly to local server log files.
  5. Check file permissions on the database log directory; confirm that only the database service user and root can read log files.
- **Expected Result:** Client applications receive concise, sanitized error codes; detailed diagnostics are logged securely on the host.
- **Evidence:** Client error output transcripts, database server logging configuration files, and log file permissions.
- **Remediation:** Set `client_min_messages = error` in PostgreSQL, configure application frameworks to sanitize database exception
  strings, and restrict database log permissions to `0640` or `0600`.
- **References:** NIST SP 800-53 Rev. 5, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS
  Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; OWASP ASVS v5.0.0, V16.5.1 —
  <https://asvs.owasp.org/>

### DB-HARDENING-007 Operating System Kernel and Memory Protection for Database Daemons

- **Requirement:** Database server host operating systems MUST enforce kernel-level protections and process sandboxing for database
  daemons. Linux hosts MUST apply SELinux in `enforcing` mode or AppArmor in `enforce` mode with dedicated database profiles. Process core
  dumps MUST be disabled or encrypted to prevent in-memory cryptographic keys and sensitive database records from spilling to disk.
  Linux systemd service units SHOULD apply sandboxing directives (`ProtectSystem=strict`, `ProtectHome=true`, `PrivateTmp=true`,
  `NoNewPrivileges=true`).
- **Security Objective:** Provide kernel-enforced containment preventing compromised database processes from tampering with system
  binaries, accessing user home directories, or writing sensitive memory contents to unencrypted core dump files.
- **Risk:** If a database daemon crashes or is exploited, unconstrained processes can read other host files, while unencrypted core dumps
  store plaintext cryptographic keys, database passwords, and cached data rows on disk.
- **Applicability:** All self-managed Linux database host operating systems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On Linux, execute `getenforce` (for SELinux) or `aa-status` (for AppArmor) and verify the database profile is active in enforcing mode.
  2. Inspect `/etc/security/limits.conf` and `sysctl fs.suid_dumpable` to verify core dumps are disabled (`* hard core 0` and
     `fs.suid_dumpable = 0`).
  3. Inspect the database systemd unit file (e.g., `/etc/systemd/system/postgresql.service` or `/usr/lib/systemd/system/mysqld.service`).
  4. Verify the presence of hardening directives: `PrivateTmp=true`, `ProtectSystem=full` or `strict`, `ProtectHome=true`,
     and `NoNewPrivileges=true`.
  5. Check `/etc/fstab` to confirm database temporary directories (`/tmp`, `/var/tmp`) are mounted with `noexec,nosuid,nodev`.
- **Expected Result:** Mandatory Access Control (MAC) is enforcing; core dumps are disabled; systemd sandboxing directives are enabled.
- **Evidence:** `getenforce`/`aa-status` command outputs, `sysctl` settings, and systemd service unit configuration files.
- **Remediation:** Enable SELinux/AppArmor with official database policies, set `fs.suid_dumpable = 0` in `/etc/sysctl.conf`, and add
  hardening directives to systemd unit override files (`systemctl edit <service>`).
- **References:** NIST SP 800-53 Rev. 5, CM-7, SC-39, SI-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-HARDENING-001 | Dedicated Unprivileged Service Account Execution | Required | NOT-TESTED | | | | |
| DB-HARDENING-002 | Restrictive File System Permissions and Process Umask | Required | NOT-TESTED | | | | |
| DB-HARDENING-003 | Disabling Remote Administrative Interfaces and Unnecessary Features | Required | NOT-TESTED | | | | |
| DB-HARDENING-004 | Untrusted User-Defined Functions (UDFs) and External Extension Restrictions | Required | NOT-TESTED | | | | |
| DB-HARDENING-005 | Resource Consumption Bounds and DoS Mitigation | Required | NOT-TESTED | | | | |
| DB-HARDENING-006 | Error Message Masking and Diagnostic Information Sanitization | Required | NOT-TESTED | | | | |
| DB-HARDENING-007 | Operating System Kernel and Memory Protection for Database Daemons | Recommended | NOT-TESTED | | | | |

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
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial
- Microsoft SQL Server Security Documentation (2022) —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/> — Microsoft Documentation License
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [database-network-exposure.md](database-network-exposure.md) (`DB-NETWORK`)
- [`encryption-at-rest.md`](encryption-at-rest.md) (`DB-ENCREST`)
- [`encryption-in-transit.md`](encryption-in-transit.md) (`DB-ENCTRANSIT`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
