# MySQL Database Security Hardening Profile

## Metadata

- **Checklist ID:** DB-MYSQL
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Oracle MySQL database servers (on-premises and cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and implementation procedures for Oracle MySQL database
instances, covering current Long-Term Support releases (MySQL 9.7 LTS, MySQL 8.4 LTS) alongside hardening requirements for legacy
deployments (MySQL 8.0). While universal database security controls establish high-level requirements across database engines, MySQL
features specific authentication verifiers, configuration variables, storage engine internals, and audit plugins that require
specialized hardening.
This profile establishes the baseline configuration for securing MySQL server daemons (`mysqld`), covering `caching_sha2_password`
authentication, mandatory transport TLS, InnoDB tablespace and redo/undo log encryption, the `audit_log` subsystem, `local_infile`
attack surface reduction, binary log security, and Group Replication transport protection.

## 2. Scope

**In scope**

- MySQL 9.7 LTS and 8.4 LTS enterprise and community server deployments across Linux and Windows operating systems.
- Supported version classification and lifecycle migration guidance for legacy MySQL 8.0 deployments.
- Native password hashing algorithm configuration and migration from deprecated/removed `mysql_native_password`.
- Mandatory network encryption via `require_secure_transport` and TLS 1.3 / 1.2 cipher enforcement.
- At-rest encryption for InnoDB system, file-per-table, redo log, and undo log tablespaces via component keyrings.
- Native MySQL Enterprise Audit plugin configuration and security event filtering.
- Disabling dangerous client-side file reading (`local_infile`) and unprivileged user file operations.
- Encrypted binary logging (binlog) and automated point-in-time recovery (PITR) configuration.
- Group Replication and asynchronous primary-standby replication wire encryption.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Supported Version Classification (Source Verified: 2026-11-20)

| Release Track | Version | Status | Lifecycle Notes |
|---|---|---|---|
| Current (LTS) | MySQL 9.7 LTS | Active | Premier to April 2031; Extended to April 2034. Legacy plugins removed. |
| Current (LTS) | MySQL 8.4 LTS | Active | Premier to April 2029; Extended to April 2032. Native password disabled. |
| Previous (Innovation) | MySQL 9.0–9.2 | Superseded | Rapid innovation releases; quarterly lifecycle. Continuous upgrade required. |
| Legacy / EOL | MySQL 8.0 | End-of-Life | Premier ended April 30, 2026 (Sustaining only). Migration to LTS required. |
| Legacy / EOL | MySQL 5.7 | End-of-Life | EOL October 2023. Vulnerable to known CVEs; legacy double SHA-1 prohibited. |

*Out of Scope:* MariaDB-specific plugins and storage engines are governed in [`mariadb-profile.md`](mariadb-profile.md).
General database access control principles are detailed in `database-access-control.md`.

Hardening MySQL requires understanding the security architecture of the MySQL server and version-specific transitions:

1. **Authentication Evolution and Deprecation:**
   - In MySQL 8.0, `caching_sha2_password` became the default authentication plugin, but legacy `mysql_native_password` (double SHA-1)
     remained loaded by default.
   - In MySQL 8.4 LTS, `mysql_native_password` is disabled by default (`--mysql-native-password=OFF`) and requires explicit manual
     activation if legacy connectors connect.
   - In MySQL 9.7 LTS, `mysql_native_password` is completely removed from the server engine; all client accounts MUST use
     `caching_sha2_password` or modern external authentication components (e.g., LDAP, Kerberos, WebAuthn/FIDO2).
2. **Keyring Component Subsystem:**
   - MySQL 8.0 used monolithic plugin keyrings (e.g., `keyring_file.so`, `keyring_vault.so`) loaded via `early-plugin-load`.
   - MySQL 8.4 LTS and 9.7 LTS transition to manifest-based keyring components (`component_keyring_file`, `component_keyring_kms`),
     configured in `mysqld.my` manifests, providing atomic key rotation, multi-tenant isolation, and improved FIPS 140 compliance.
3. **Network Transport Security:** Setting `require_secure_transport = ON` forces all client connections to use TLS, rejecting
   unencrypted TCP connections unconditionally regardless of individual user `REQUIRE SSL` grants.
4. **File System Boundaries:** Setting `local_infile = OFF` prevents attackers who discover SQL injection flaws from leveraging
   `LOAD DATA LOCAL INFILE` to read arbitrary host files from the client or server filesystem.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** MySQL catalog and parameter inspection privileges (`SHOW VARIABLES`, `SELECT` on
  `mysql.user` / `information_schema`, or `SYSTEM_VARIABLES_ADMIN` / `AUDIT_ADMIN` as noted per check).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on target MySQL instances (`SYSTEM_VARIABLES_ADMIN`, `AUDIT_ADMIN`, or full `SUPER`/DBA).
- Access to MySQL configuration files (`my.cnf`, `/etc/mysql/my.cnf`, or `/etc/my.cnf.d/`).
- Command-line diagnostic access via `mysql` client utility.
- Inspection of active server variables via `SHOW VARIABLES` and `SHOW STATUS` queries.
- Inspection of the MySQL data directory file system permissions on the host.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as unencrypted-connection or legacy-authentication rejection probes)
  MUST run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-MYSQL-001 Native Authentication and caching_sha2_password Enforcement

- **Requirement:** MySQL user accounts MUST enforce `caching_sha2_password` as the mandatory authentication plugin. Legacy and insecure
  authentication plugins (specifically `mysql_native_password` and `sha256_password`) MUST NOT be used for application or administrative
  accounts. On MySQL 8.4 LTS and MySQL 9.x, the default plugin policy `authentication_policy` MUST specify `caching_sha2_password`
  (`authentication_policy = 'caching_sha2_password,,'`), and `mysql_native_password` MUST remain disabled (`OFF` on 8.4; removed in 9.x).
  (Note: `default_authentication_plugin` was deprecated in 8.0 and removed in MySQL 8.4.0.)
- **Security Objective:** Protect user password credentials using salted SHA-256
  password hashing (with the server-side credential cache avoiding repeated full
  authentication exchanges), preventing offline credential recovery and dictionary
  attacks. Note that `caching_sha2_password` is a fast salted hash, not a
  memory-hard password KDF in the Argon2id/scrypt sense; credential resistance
  therefore still depends on password strength and on protecting `mysql.user`.
- **Risk:** `mysql_native_password` relies on un-salted double SHA-1 hashing, which is highly vulnerable to rapid offline cracking
  via modern GPU-accelerated hash recovery tools if hashes are leaked from `mysql.user`.
- **Applicability:** All MySQL 9.7, 8.4, and 8.0 database user accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `mysql.user` to inspect authentication plugins:
     `SELECT user, host, plugin FROM mysql.user WHERE plugin != 'caching_sha2_password' AND account_locked = 'N';`.
  2. Verify that zero active accounts use `mysql_native_password` or other legacy plugins.
  3. Query active server configuration: on MySQL 8.4+ / 9.x, execute `SHOW VARIABLES LIKE 'authentication_policy';` and confirm factor 1
     is `caching_sha2_password` (on legacy MySQL 8.0 only, check `default_authentication_plugin`).
  4. In MySQL 8.4, verify the legacy plugin is inactive via
     `SELECT PLUGIN_STATUS FROM information_schema.PLUGINS WHERE PLUGIN_NAME = 'mysql_native_password';`
     (expected `DISABLED` or empty). In MySQL 9.x, confirm the plugin is absent.
- **Expected Result:** All active user accounts authenticate via `caching_sha2_password`; legacy plugins are absent or disabled.
- **Evidence:** Query output from `mysql.user` and server variable status listings.
- **Remediation:** Alter existing user accounts to use the modern plugin:
  `ALTER USER 'username'@'host' IDENTIFIED WITH caching_sha2_password BY 'StrongPassword!';`, and set
  `authentication_policy = 'caching_sha2_password,,'` in `my.cnf` (do not use removed `default_authentication_plugin` on MySQL 8.4+).
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### DB-MYSQL-002 Mandatory TLS Encryption and Cipher Suite Configuration

- **Requirement:** The MySQL server daemon MUST enforce mandatory TLS encryption by configuring `require_secure_transport = ON` in
  `my.cnf`. The server MUST enforce TLS version 1.3 or TLS 1.2 via `tls_version = 'TLSv1.2,TLSv1.3'` and reject older versions (TLS 1.0,
  TLS 1.1). Forward-secret cipher suites utilizing ECDHE and AES-GCM
  (e.g., `tls_ciphersuites = 'TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256'`)
  MUST be configured.
- **Security Objective:** Eliminate plaintext database communications and protect queries and credentials from eavesdropping and
  downgrade attacks on internal networks.
- **Risk:** If `require_secure_transport = OFF`, clients connecting without explicit TLS flags transmit passwords and business records
  in cleartext across the local network.
- **Applicability:** All MySQL server network listeners.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MySQL, execute `SHOW VARIABLES LIKE 'require_secure_transport';` and verify `ON`.
  2. Execute `SHOW VARIABLES LIKE 'tls_version';` and confirm only `TLSv1.2,TLSv1.3` (or `TLSv1.3`) are configured.
  3. Attempt an unencrypted TCP connection: `mysql -h <host> -u <user> --ssl-mode=DISABLED -p`; verify immediate connection failure.
  4. Query active session status: `SHOW STATUS LIKE 'Ssl_cipher';` and `SHOW STATUS LIKE 'Ssl_version';` to confirm active ciphers.
- **Expected Result:** Unencrypted connections are refused; active connections negotiate TLS 1.2/1.3 with approved AEAD ciphers.
- **Evidence:** Server variable outputs, status queries, and terminal output demonstrating blocked non-SSL connection attempts.
- **Remediation:** Add `require_secure_transport = ON`, `tls_version = 'TLSv1.2,TLSv1.3'`, and modern cipher parameters to `my.cnf`,
  and restart MySQL.
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1 — <https://asvs.owasp.org/>

### DB-MYSQL-003 InnoDB Tablespace, Redo Log, and Undo Log Encryption at Rest

- **Requirement:** MySQL databases processing sensitive data MUST enable InnoDB Transparent Data Encryption (TDE). All user tablespaces
  MUST be created with `ENCRYPTION = 'Y'`. Furthermore, global encryption MUST be enforced for write-ahead redo logs and rollback undo
  logs by configuring `innodb_redo_log_encrypt = ON` and `innodb_undo_log_encrypt = ON` in `my.cnf`. Keyring components (e.g.,
  `component_keyring_file` or HashiCorp Vault keyring) MUST be initialized before enabling encryption.
- **Security Objective:** Ensure that raw InnoDB tablespace data files (`.ibd`), redo logs, and undo tablespaces cannot be read from
  underlying storage blocks without cryptographic keys.
- **Risk:** Without redo and undo log encryption, committed and rolled-back sensitive transaction records remain stored in plaintext
  in `ib_logfile*` and `undo_*` files, exposing data even if individual tables are encrypted.
- **Applicability:** All MySQL database storage volumes hosting sensitive data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active keyring status: in MySQL 8.4 and 9.7 LTS, query `SELECT * FROM performance_schema.keyring_component_status;`;
     in legacy MySQL 8.0, query `SELECT * FROM performance_schema.keyring_status;` to confirm active status.
  2. Query user tablespaces for encryption:
     `SELECT name, encryption FROM information_schema.innodb_tablespaces WHERE encryption != 'Y';`.
  3. Verify that zero user tablespaces return `encryption != 'Y'`.
  4. Check log encryption variables:
     `SHOW VARIABLES LIKE 'innodb_redo_log_encrypt';` and `SHOW VARIABLES LIKE 'innodb_undo_log_encrypt';` and confirm `ON`.
  5. Check `SHOW VARIABLES LIKE 'default_table_encryption';` and verify `ON`.
- **Expected Result:** Keyring is initialized; user tablespaces, redo logs, and undo logs enforce AES-256 encryption.
- **Evidence:** Keyring status query results and `information_schema.innodb_tablespaces` records.
- **Remediation:** Configure keyring component in `my.cnf`, set `innodb_redo_log_encrypt = ON`, `innodb_undo_log_encrypt = ON`, and
  `default_table_encryption = ON`, and alter existing tablespaces: `ALTER TABLEspace <name> ENCRYPTION = 'Y';`.
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MYSQL-004 Native Audit Log Plugin and Security Event Auditing

- **Requirement:** Production MySQL servers MUST enable and configure the native MySQL Enterprise Audit plugin (`audit_log`) or an
  approved compatible open-source equivalent (e.g., Percona Audit Log Plugin). The audit subsystem MUST capture authentication events
  (`CONNECT`, `DISCONNECT`, `CHANGE_USER`), administrative operations (`ALTER_USER`, `GRANT`, `REVOKE`), and DDL schema alterations.
  Audit log format MUST be set to `JSON` for automated SIEM ingestion, with log rotation configured to prevent disk exhaustion.
- **Security Objective:** Provide forensic attribution and compliance audit trails for all security-relevant database operations.
- **Risk:** Without an active audit plugin, malicious query execution, administrative privilege manipulation, and unauthorized logins
  leave no trace in database server logs.
- **Applicability:** All production MySQL servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query active audit plugins: `SHOW PLUGINS LIKE 'audit_log';` and confirm `STATUS = 'ACTIVE'`.
  2. Inspect audit configuration variables:
     `SHOW VARIABLES LIKE 'audit_log_format';` and confirm `JSON`.
  3. Check active audit filter rules: `SELECT * FROM mysql.audit_log_filter;` to verify rules capture logins, DDL, and DCL events.
  4. Inspect the audit log file path: `SHOW VARIABLES LIKE 'audit_log_file';` and verify file permissions on disk (`0600` or `0640`).
  5. Execute an administrative `CREATE USER` and `DROP USER` sequence; confirm the events are recorded in the audit JSON log file.
- **Expected Result:** Audit log plugin is active and logging structured JSON events covering authentication and administrative DDL/DCL.
- **Evidence:** Plugin status query output, audit log variables, and sample audit JSON log excerpts.
- **Remediation:** Install and enable the audit plugin (`INSTALL PLUGIN audit_log SONAME 'audit_log.so';`), set `audit_log_format = JSON`,
  and define audit filters capturing connection, DDL, and DCL events.
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1, V16.3.1 — <https://asvs.owasp.org/>

### DB-MYSQL-005 Local Infile and Operating System Boundary Hardening

- **Requirement:** The MySQL server daemon and client connections MUST disable the `local_infile` capability by configuring
  `local_infile = OFF` in `my.cnf`. Furthermore, the server parameter `secure_file_priv` MUST be configured to a dedicated, restricted
  directory path (or set to `NULL` to disable all server-side file imports and exports). Unrestricted file access (`secure_file_priv = ""`)
  MUST be strictly prohibited.
- **Security Objective:** Prevent exploitation of client-side file reading mechanisms and prevent SQL injection attacks from reading
  or writing arbitrary files on the database server host.
- **Risk:** If `local_infile` is enabled, a rogue or compromised MySQL server can command connected clients to transmit arbitrary
  local files from the client machine; if `secure_file_priv` is empty, attackers with `FILE` privileges can overwrite OS files.
- **Applicability:** All MySQL database server and client configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MySQL, execute `SHOW VARIABLES LIKE 'local_infile';` and confirm `OFF`.
  2. Execute `SHOW VARIABLES LIKE 'secure_file_priv';` and verify the value is either `NULL` or points to an isolated empty directory
     (not empty string `""`).
  3. Attempt a `LOAD DATA LOCAL INFILE` query from a client session; verify that the server rejects the query with an error.
  4. Query `mysql.user` for accounts holding `File_priv = 'Y'`: `SELECT user, host FROM mysql.user WHERE File_priv = 'Y';`.
  5. Confirm that only the root/administrative account holds `File_priv`, and that application roles have `File_priv = 'N'`.
- **Expected Result:** `local_infile` is disabled; `secure_file_priv` is non-empty; application users lack `FILE` privileges.
- **Evidence:** Server variable query results and `mysql.user` permission outputs.
- **Remediation:** Add `local_infile = OFF` and `secure_file_priv = /var/lib/mysql-files` (or `secure_file_priv = NULL`) to `my.cnf`,
  and revoke `FILE` privileges from application accounts (`REVOKE FILE ON *.* FROM 'user'@'host';`).
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-MYSQL-006 Binary Log Encryption, Retention, and PITR Configuration

- **Requirement:** MySQL production servers MUST enable binary logging (`log_bin = ON`) with Global Transaction Identifiers
  (`gtid_mode = ON` and `enforce_gtid_consistency = ON`). Binary log files MUST be encrypted at rest by setting
  `binlog_encryption = ON`. Binary log retention MUST be enforced via `binlog_expire_logs_seconds` (e.g., `259200` for 3 days) to
  guarantee Point-in-Time Recovery (PITR) without risking disk space exhaustion.
- **Security Objective:** Guarantee secure, encrypted transaction auditing and recovery capabilities while preventing transaction log
  dumps from exposing sensitive data.
- **Risk:** Unencrypted binary logs contain a record of every data modification statement in plaintext; an attacker who accesses binlog
  files can extract sensitive records without logging into MySQL.
- **Applicability:** All production MySQL servers supporting replication or point-in-time recovery.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MySQL, execute `SHOW VARIABLES LIKE 'log_bin';` and confirm `ON`.
  2. Execute `SHOW VARIABLES LIKE 'binlog_encryption';` and confirm `ON`.
  3. Verify GTID configuration: `SHOW VARIABLES LIKE 'gtid_mode';` is `ON` and `enforce_gtid_consistency` is `ON`.
  4. Verify retention settings: `SHOW VARIABLES LIKE 'binlog_expire_logs_seconds';` is greater than 0 (e.g., 259200).
  5. Inspect the binary log directory on the host; verify that reading binlog files with `strings <binlog_file>` reveals ciphertext.
- **Expected Result:** Binary logs are active, encrypted with AES-256, governed by GTID, and bounded by expiration policies.
- **Evidence:** Query outputs for binlog server variables and binary log file inspection transcripts.
- **Remediation:** Add `log_bin = ON`, `binlog_encryption = ON`, `gtid_mode = ON`, `enforce_gtid_consistency = ON`, and
  `binlog_expire_logs_seconds = 259200` to `my.cnf`.
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-53 Rev. 5, CP-9, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MYSQL-007 Group Replication and Replication Feed Transport Security

- **Requirement:** Multi-node MySQL clusters utilizing Group Replication or asynchronous replication MUST encrypt all inter-node
  communications and replication streams using TLS. In Group Replication, administrators MUST configure
  `group_replication_ssl_mode = REQUIRED` and `group_replication_recovery_ssl_mode = REQUIRED`. In asynchronous replication, replication
  channels MUST specify `REQUIRE_SSL = 1` and `SSL_VERIFY_SERVER_CERT = 1`. Replication accounts MUST be dedicated and restricted
  solely to `REPLICATION SLAVE` and `REPLICATION CLIENT`.
- **Security Objective:** Prevent transaction interception, tampering, or malicious replica injection across MySQL cluster nodes.
- **Risk:** Plaintext replication allows internal network eavesdroppers to mirror all database modifications and permits unauthorized
  nodes to join the replication stream.
- **Applicability:** All MySQL replication and Group Replication topologies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In Group Replication, query `SHOW VARIABLES LIKE 'group_replication_ssl_mode';` and confirm `REQUIRED`.
  2. Query `performance_schema.replication_connection_configuration` to verify active channels enforce `SSL_ALLOWED = 'YES'`
     and `SSL_VERIFY_SERVER_CERT = 'YES'`.
  3. Query `mysql.user` for replication users: confirm they possess only `REPLICATION SLAVE` and `REPLICATION CLIENT` privileges.
  4. Inspect packet captures on the Group Replication communication port (typically 33061); confirm all payloads are TLS encrypted.
- **Expected Result:** Replication channels mandate TLS encryption with certificate verification and use
  least-privilege replication accounts.
- **Evidence:** Performance schema replication tables, server variable queries, and packet capture transcripts.
- **Remediation:** Configure `group_replication_ssl_mode = REQUIRED` in `my.cnf`, and issue `CHANGE REPLICATION SOURCE TO SOURCE_SSL=1,
  SOURCE_SSL_VERIFY_SERVER_CERT=1;` for asynchronous channels.
- **References:** CIS Benchmarks: MySQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-MYSQL-001 | Native Authentication and caching_sha2_password Enforcement | Required | NOT-TESTED | | | | |
| DB-MYSQL-002 | Mandatory TLS Encryption and Cipher Suite Configuration | Required | NOT-TESTED | | | | |
| DB-MYSQL-003 | InnoDB Tablespace, Redo Log, and Undo Log Encryption at Rest | Required | NOT-TESTED | | | | |
| DB-MYSQL-004 | Native Audit Log Plugin and Security Event Auditing | Required | NOT-TESTED | | | | |
| DB-MYSQL-005 | Local Infile and Operating System Boundary Hardening | Required | NOT-TESTED | | | | |
| DB-MYSQL-006 | Binary Log Encryption, Retention, and PITR Configuration | Required | NOT-TESTED | | | | |
| DB-MYSQL-007 | Group Replication and Replication Feed Transport Security | Required | NOT-TESTED | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-52 Guidelines for TLS Implementations (Rev. 2, under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final> —
  US-GOV-PUBLIC-DOMAIN

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-authentication.md](database-authentication.md) (`DB-AUTH`)
- [encryption-at-rest.md](encryption-at-rest.md) (`DB-ENCREST`)
- [encryption-in-transit.md](encryption-in-transit.md) (`DB-ENCTRANSIT`)
- [`mariadb-profile.md`](mariadb-profile.md) (`DB-MARIADB`)

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
