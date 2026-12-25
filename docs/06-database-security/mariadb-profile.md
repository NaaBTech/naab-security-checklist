# MariaDB Database Security Hardening Profile

## Metadata

- **Checklist ID:** DB-MARIADB
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** MariaDB database servers (on-premises and cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and implementation procedures for MariaDB database
server instances across active Long-Term Support releases (MariaDB 12.3 LTS, 11.8 LTS, 11.4 LTS, and 10.11 LTS). While originating
as a MySQL fork, modern MariaDB diverged significantly in its cryptographic subsystems, authentication plugin architecture
(favoring `ed25519` and native PAM over `caching_sha2_password`), tablespace encryption frameworks (supporting multiple key IDs and
encryption types across InnoDB and Aria), audit logging architecture (`server_audit` plugin), and synchronous multi-master
replication (Galera Cluster).
This profile establishes baseline configurations for securing MariaDB server daemons (`mariadbd`), covering modern authentication,
mandatory TLS, data-at-rest encryption plugins, the MariaDB Audit plugin, file system boundary hardening, encrypted binary logging,
and Galera Cluster State Snapshot Transfer (SST) encryption.

## 2. Scope

**In scope**

- MariaDB 12.3 LTS, 11.8 LTS, 11.4 LTS, and 10.11 LTS deployments across Linux and Windows systems.
- Password hashing and authentication plugin hardening via `ed25519`, `sha256_password`, and `unix_socket`.
- Mandatory network encryption via `require_secure_transport = ON` and TLS 1.3 / 1.2 cipher suites.
- Data-at-rest encryption using file key management or AWS KMS key management plugins across InnoDB and Aria storage engines.
- MariaDB Audit Plugin (`server_audit`) configuration and security event filtering.
- Client-side file access restrictions (`local_infile`) and `secure_file_priv` sandboxing.
- Binary logging encryption, GTID consistency, and Point-in-Time Recovery (PITR) configuration.
- Galera Cluster synchronous multi-master transport encryption and SST transfer security.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Supported Version Classification (Source Verified: 2026-11-20)

| Release Track | Version | Status | Lifecycle Notes |
|---|---|---|---|
| Current (LTS) | MariaDB 12.3 LTS | Active | GA May 2026; Community support to June 2029. Modern 3-year LTS cadence. |
| Current (LTS) | MariaDB 11.8 LTS | Active | GA June 2025; Community support to June 2028. Shift to 3-year window. |
| Current (LTS) | MariaDB 11.4 LTS | Active | GA May 2024; Community support to May 2029. Recommended 5-year LTS. |
| Current (LTS) | MariaDB 10.11 LTS | Active | GA February 2023; Community support to February 2028. 5-year legacy LTS. |
| Previous (Rolling) | MariaDB 11.5–11.7 | Superseded | Short-term 1-year rolling releases; production requires tracking LTS. |
| Legacy / EOL | MariaDB 10.6 LTS | End-of-Life | EOL July 2026. Migration to 10.11 LTS or 11.4/12.3 LTS required. |
| Legacy / EOL | MariaDB 10.4–10.5 | End-of-Life | Obsolete. Lacks modern TLS 1.3 and advanced Aria/InnoDB key schemes. |

*Out of Scope:* MySQL-specific components (e.g., MySQL Enterprise Audit) are detailed in [`mysql-profile.md`](mysql-profile.md).
Universal database privilege governance is covered in `database-privilege-management.md`.

Securing MariaDB requires addressing its distinct security primitives, configuration parameters, and version lifecycles:

1. **Ed25519 and Modern Authentication:** Unlike MySQL 8's SHA-2 caching approach, MariaDB developed the `ed25519` authentication
   plugin using elliptic curve digital signatures (EdDSA), providing exceptional resistance to brute-force attacks and eliminating
   password transmission risks. MariaDB 12.3 LTS further hardens PAM and external directory authentication.
2. **Modular Key Management & Data-at-Rest Encryption:** MariaDB features a modular encryption architecture where the core engine interacts
   with encryption key management plugins (e.g., `file_key_management`, `aws_key_management`). MariaDB allows individual tables,
   system tablespaces, temporary tables, and binary logs to use distinct 32-bit Key IDs with independent key versioning.
3. **MariaDB Server Audit Plugin:** The `server_audit` plugin provides comprehensive activity tracking across connections, queries,
   and administrative tables, with native syslog forwarding and JSON output formatting.
4. **Galera Cluster SST Encryption:** Galera multi-master synchronization relies on State Snapshot Transfers (SST) using tools such
   as `socat` or `mariabackup`. MariaDB 11.4+ and 12.3 LTS enforce SSL certificates for SST automatically when Galera provider
   options specify TLS parameters (`socket.ssl_cert`, `socket.ssl_key`).

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** MariaDB catalog and parameter inspection privileges (`SHOW VARIABLES`, `SELECT` on
  `mysql.user` / `information_schema`, or `BINLOG ADMIN` / `PROCESS` as noted per check).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on target MariaDB instances (`SUPER` or `BINLOG ADMIN`, `RELOAD`, `PROCESS`).
- Access to MariaDB configuration files (`server.cnf`, `/etc/my.cnf.d/server.cnf`, `/etc/mysql/mariadb.conf.d/`).
- Command-line diagnostic access via `mariadb` (or `mysql`) client utility.
- Inspection of active server variables via `SHOW VARIABLES` and `SHOW STATUS` queries.
- Inspection of the MariaDB data directory and encryption key files on the host file system.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as unencrypted-connection or legacy-authentication rejection probes)
  MUST run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-MARIADB-001 Native Authentication and ed25519 / sha256_password Plugin Hardening

- **Requirement:** MariaDB user accounts MUST authenticate using modern, cryptographically strong authentication plugins. For interactive
  application and administrative accounts, organizations MUST enforce `ed25519` (Elliptic Curve Digital Signature Algorithm) or
  `sha256_password`. For local system maintenance, the `unix_socket` authentication plugin SHOULD be enforced for the local root user.
  Legacy authentication (`mysql_native_password` / `old_password`) MUST be phased out and prohibited for new user provisioning.
- **Security Objective:** Provide modern elliptic-curve (Ed25519) or SHA-256 challenge-response authentication verifiers,
  eliminating weak password hashing vulnerabilities on user accounts.
- **Risk:** Storing passwords with legacy single/double SHA-1 hashing allows attackers who obtain database dumps to crack passwords
  rapidly using commodity offline hardware.
- **Applicability:** All MariaDB 10.11 and 11.4 user accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `mysql.user` to inspect authentication plugins:
     `SELECT user, host, plugin FROM mysql.user WHERE plugin NOT IN ('ed25519', 'sha256_password', 'unix_socket') AND is_role = 'N';`.
  2. Confirm that zero non-role user accounts use `mysql_native_password`.
  3. Verify that the `ed25519` plugin is loaded:
     `SELECT plugin_name, plugin_status FROM information_schema.plugins WHERE plugin_name = 'ed25519';`
     and confirm `ACTIVE`.
  4. Verify that local root uses socket authentication:
     `SELECT user, host, plugin FROM mysql.user WHERE user = 'root' AND host = 'localhost';` and confirm `unix_socket`.
- **Expected Result:** Accounts enforce `ed25519` or `sha256_password`; local root uses `unix_socket`; legacy plugins are absent.
- **Evidence:** Query results from `mysql.user` and `information_schema.plugins`.
- **Remediation:** Install the ed25519 plugin (`INSTALL SONAME 'auth_ed25519';`), alter existing accounts
  (`ALTER USER 'user'@'host' IDENTIFIED VIA ed25519 USING PASSWORD('StrongPassword!');`), and enforce socket auth for root.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### DB-MARIADB-002 TLS Encryption Enforcement and require_secure_transport Configuration

- **Requirement:** The MariaDB server daemon MUST mandate TLS encryption for all incoming TCP network connections by configuring
  `require_secure_transport = ON` in `server.cnf`. The server MUST enforce TLS version 1.3 or TLS 1.2 via `tls_version = 'TLSv1.2,TLSv1.3'`
  and reject legacy SSL/TLS versions. The server MUST configure forward-secret cipher suites utilizing ECDHE and AES-GCM
  (`ssl_cipher = 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384'`).
- **Security Objective:** Eliminate cleartext network communications and protect queries, credentials, and returned datasets from
  interception and downgrade attacks across internal networks.
- **Risk:** Without `require_secure_transport = ON`, clients connecting without explicit TLS configuration transmit sensitive queries
  and credentials in cleartext over the network.
- **Applicability:** All MariaDB network listener configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MariaDB, execute `SHOW VARIABLES LIKE 'require_secure_transport';` and verify `ON`.
  2. Execute `SHOW VARIABLES LIKE 'tls_version';` and confirm only `TLSv1.2,TLSv1.3` (or `TLSv1.3`) are listed.
  3. Attempt an unencrypted TCP connection using `mariadb -h <host> -u <user> --skip-ssl -p`
     (the MariaDB client option; `--ssl-mode` is a MySQL client option and is rejected here);
     verify connection failure.
  4. Query active connection status: `SHOW STATUS LIKE 'Ssl_cipher';` and `SHOW STATUS LIKE 'Ssl_version';` to confirm active encryption.
- **Expected Result:** Unencrypted connection attempts are rejected; active connections negotiate TLS 1.2/1.3 with approved AEAD ciphers.
- **Evidence:** Server variable outputs, status queries, and command output demonstrating rejected non-SSL connection attempts.
- **Remediation:** Add `require_secure_transport = ON`, `tls_version = 'TLSv1.2,TLSv1.3'`, and modern `ssl_cipher` settings to `server.cnf`,
  and restart MariaDB.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1 — <https://asvs.owasp.org/>

### DB-MARIADB-003 Data-at-Rest Encryption via File Key Management and InnoDB Encryption

- **Requirement:** MariaDB database servers processing sensitive data MUST configure native Data-at-Rest Encryption. A certified key
  management plugin (e.g., `file_key_management` with an encrypted key file, or `aws_key_management`) MUST be loaded. The server MUST
  enforce global encryption for all InnoDB tablespaces (`innodb_encrypt_tables = FORCE` or `ON`), undo logs (`innodb_encrypt_log = ON`),
  and temporary tables (`encrypt_tmp_disk_tables = ON`). The encryption key file MUST be protected by restrictive
  host file permissions (`0400`).
- **Security Objective:** Ensure that physical storage files, transaction logs, and temporary swap tables are encrypted at rest with
  AES-256 or AES-128, preventing data exposure from copied or stolen storage media.
- **Risk:** Unencrypted tablespace files (`.ibd`), redo logs, and temporary files allow attackers with raw filesystem access to read
  sensitive records without authenticating to MariaDB.
- **Applicability:** All MariaDB instances processing sensitive or confidential data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active key management plugins:
     `SELECT plugin_name, plugin_status FROM information_schema.plugins WHERE plugin_name LIKE '%key_management%';`
     and confirm `ACTIVE`.
  2. Query tablespace encryption status by joining the full tablespace list against the encryption view:
     `SELECT t.name, e.encryption_scheme FROM information_schema.innodb_tablespaces t
     LEFT JOIN information_schema.innodb_tablespaces_encryption e ON e.name = t.name
     WHERE t.name NOT LIKE 'mysql\\_%' AND (e.encryption_scheme IS NULL OR e.encryption_scheme != 1);`.
     (The encryption view alone is insufficient evidence: it contains metadata about *encrypted* tablespaces, and a
     never-encrypted tablespace may have no row at all — zero rows there does not prove encryption.)
  3. Verify that the joined query returns zero user tablespaces with missing or non-encrypted (`encryption_scheme != 1`) status.
  4. Query server configuration: `SHOW VARIABLES LIKE 'innodb_encrypt_tables';` (confirm `FORCE` or `ON`) and
     `SHOW VARIABLES LIKE 'innodb_encrypt_log';` (confirm `ON`).
  5. Inspect the file key file on the host OS; verify permissions are `0400` owned strictly by the `mysql` service account.
- **Expected Result:** Key management plugin is active; all InnoDB tablespaces, undo logs, and temp tables enforce encryption at rest.
- **Evidence:** Query results from `innodb_tablespaces_encryption`, server variable outputs, and file system permission listings.
- **Remediation:** Configure `file_key_management` or `aws_key_management` in `server.cnf`, set `innodb_encrypt_tables = FORCE`,
  `innodb_encrypt_log = ON`, and `encrypt_tmp_disk_tables = ON`, and restart MariaDB.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MARIADB-004 MariaDB Audit Plugin Configuration and Forensic Logging

- **Requirement:** Production MariaDB instances MUST enable and configure the native MariaDB Audit Plugin (`server_audit`). The audit
  subsystem MUST be configured to capture user connection events (`server_audit_events = 'CONNECT,QUERY_DDL,QUERY_DCL'`), failed login
  attempts, role elevations, and schema alterations. Audit logs MUST be written to dedicated, secured files on disk or streamed directly
  to the operating system syslog daemon (`server_audit_output_type = SYSLOG`).
- **Security Objective:** Provide immutable, structured forensic audit records for compliance verification and incident investigation.
- **Risk:** Without audit logging, unauthorized administrative actions, schema modifications, and brute-force authentication attacks
  occur without detection or attribution.
- **Applicability:** All production MariaDB database servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MariaDB, execute `SHOW PLUGINS LIKE 'server_audit';` and confirm `STATUS = 'ACTIVE'`.
  2. Inspect audit configuration variables: `SHOW VARIABLES LIKE 'server_audit_logging';` and confirm `ON`.
  3. Verify captured event classes: `SHOW VARIABLES LIKE 'server_audit_events';` and confirm it includes `CONNECT,QUERY_DDL,QUERY_DCL`.
  4. Verify output type: `SHOW VARIABLES LIKE 'server_audit_output_type';` (confirm `SYSLOG` or `FILE`).
  5. Execute a test DDL sequence in a non-production test schema with a uniquely named object (for example
     `CREATE TABLE audit_chk_<unique-id> (id int); DROP TABLE audit_chk_<unique-id>;` — never a fixed name, so a
     pre-existing object of the same name cannot be dropped); verify that the audit log immediately records the user,
     client IP, statement, and timestamp.
- **Expected Result:** Server audit plugin is active, capturing connection, DDL, and DCL events with verified logging output.
- **Evidence:** Audit plugin status queries, server audit variable outputs, and sample audit log extracts.
- **Remediation:** Add `plugin_load_add = server_audit`, `server_audit_logging = ON`, and
  `server_audit_events = 'CONNECT,QUERY_DDL,QUERY_DCL'` to `server.cnf`.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1, V16.3.1 — <https://asvs.owasp.org/>

### DB-MARIADB-005 Local Infile and System Variable Execution Safeguards

- **Requirement:** The MariaDB server daemon and client connections MUST disable client-side local file reading by configuring
  `local_infile = OFF` in `server.cnf`. Server-side file import and export routines MUST be restricted by setting `secure_file_priv`
  to an explicit, dedicated directory (or set to `NULL` to disable all file operations). Furthermore, the `FILE` administrative
  privilege MUST be revoked from all application user roles.
- **Security Objective:** Prevent exploitation of local file read primitives and eliminate vectors allowing attackers to read or write
  arbitrary files on database client or server operating systems.
- **Risk:** If `local_infile` is enabled, malicious servers or man-in-the-middle attackers can force connecting clients to upload
  arbitrary local files; an unrestricted `secure_file_priv` permits writing web shells or reading system configuration files via SQL.
- **Applicability:** All MariaDB server and client installations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MariaDB, execute `SHOW VARIABLES LIKE 'local_infile';` and confirm `OFF`.
  2. Execute `SHOW VARIABLES LIKE 'secure_file_priv';` and verify the value is `NULL` or points to a dedicated empty path (not `""`).
  3. Attempt an unauthorized `LOAD DATA LOCAL INFILE` statement; confirm that the server returns an execution error.
  4. Query `mysql.user` for accounts with `File_priv = 'Y'`: `SELECT user, host FROM mysql.user WHERE File_priv = 'Y';`.
  5. Verify that only designated administrative accounts possess `File_priv`, and that application users have `File_priv = 'N'`.
- **Expected Result:** `local_infile` is disabled; `secure_file_priv` is restricted; application users lack file access privileges.
- **Evidence:** Server variable query results and user privilege grant outputs.
- **Remediation:** Configure `local_infile = OFF` and `secure_file_priv = /var/lib/mysql-files` in `server.cnf`, and execute
  `REVOKE FILE ON *.* FROM 'app_user'@'host';`.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-MARIADB-006 Binary Logging, Cryptographic Integrity, and Replication Security

- **Requirement:** MariaDB production servers MUST enable binary logging (`log_bin = ON`) with checksum verification enabled
  (`binlog_checksum = CRC32`). Encrypting binary log files at rest MUST be enforced via `encrypt_binlog = ON`. Binary log retention
  MUST be constrained by setting `binlog_expire_logs_seconds` (e.g., `259200` for 3 days) to protect storage capacity. Replication
  streams connecting to replicas MUST enforce TLS encryption using `MASTER_SSL = 1` and `MASTER_SSL_VERIFY_SERVER_CERT = 1`.
- **Security Objective:** Guarantee the cryptographic confidentiality and block integrity of replication transactions while preventing
  binary logs from consuming all server disk space.
- **Risk:** Unencrypted binary logs allow unauthorized users with filesystem access to read all database transactions in cleartext,
  while unencrypted replication streams expose transactions to network eavesdroppers.
- **Applicability:** All production MariaDB instances utilizing binary logging or replication.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MariaDB, execute `SHOW VARIABLES LIKE 'log_bin';` and confirm `ON`.
  2. Execute `SHOW VARIABLES LIKE 'encrypt_binlog';` and confirm `ON`.
  3. Verify checksum configuration: `SHOW VARIABLES LIKE 'binlog_checksum';` and confirm `CRC32`.
  4. Check expiration threshold: `SHOW VARIABLES LIKE 'binlog_expire_logs_seconds';` and confirm greater than 0.
  5. Inspect replica connection status: execute `SHOW REPLICA STATUS;` (or `SHOW SLAVE STATUS;`) and verify `Master_SSL_Allowed = Yes`
     and `Master_SSL_Verify_Server_Cert = Yes`.
- **Expected Result:** Binary logs are encrypted and checksummed; replication feeds mandate TLS with certificate verification.
- **Evidence:** Server variable query results and replica connection status outputs.
- **Remediation:** Add `log_bin = ON`, `encrypt_binlog = ON`, `binlog_checksum = CRC32`, and `binlog_expire_logs_seconds = 259200` to
  `server.cnf`, and configure replication channels with `MASTER_SSL = 1`.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-53 Rev. 5, CP-9, SC-8, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MARIADB-007 Galera Cluster Inter-Node Encryption and State Snapshot Transfer (SST) Security

- **Requirement:** Multi-node MariaDB Galera Clusters MUST enforce mutual TLS encryption for all replication and consensus traffic on
  port 4567 by configuring `wsrep_provider_options` with `socket.ssl_key`, `socket.ssl_cert`, and `socket.ssl_ca`. Furthermore, State
  Snapshot Transfers (SST) used for provisioning new cluster nodes MUST enforce TLS encryption using `mariabackup` or `socat` with
  SSL certificates (`wsrep_sst_method = mariabackup` and SST SSL parameters configured in `server.cnf`).
- **Security Objective:** Protect entire cluster data dumps during node provisioning (SST) and prevent eavesdropping or node injection
  on Galera cluster communication channels.
- **Risk:** Galera SST transfers transmit a complete, raw snapshot of the entire database over the network when a node joins the cluster;
  unencrypted SST transfers expose the entire database to anyone on the cluster network segment.
- **Applicability:** All MariaDB Galera Cluster deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MariaDB Galera nodes, query `SHOW VARIABLES LIKE 'wsrep_provider_options';`.
  2. Verify that `socket.ssl_key`, `socket.ssl_cert`, and `socket.ssl_ca` are configured with valid file paths.
  3. Query `SHOW VARIABLES LIKE 'wsrep_sst_method';` and confirm `mariabackup`.
  4. Inspect the `sst` section in `server.cnf`; verify `tca`, `tcert`, and `tkey` parameters are specified for SST encryption.
  5. Capture packets on the Galera port (4567) and SST port (4444); confirm that traffic contains TLS records and zero plaintext data.
- **Expected Result:** Galera cluster inter-node communications and SST node provisioning streams are encrypted with TLS certificates.
- **Evidence:** `wsrep_provider_options` query output, configuration file excerpts, and packet capture analysis.
- **Remediation:** Configure SSL certificates in `wsrep_provider_options` and enable TLS for `mariabackup` in the `sst` configuration
  block in `server.cnf`.
- **References:** CIS Benchmarks: MariaDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MariaDB Documentation — <https://mariadb.com/kb/en/documentation/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-MARIADB-001 | Native Authentication and ed25519 / sha256_password Plugin Hardening | Required | NOT-TESTED | | | | |
| DB-MARIADB-002 | TLS Encryption Enforcement and require_secure_transport Configuration | Required | NOT-TESTED | | | | |
| DB-MARIADB-003 | Data-at-Rest Encryption via File Key Management and InnoDB Encryption | Required | NOT-TESTED | | | | |
| DB-MARIADB-004 | MariaDB Audit Plugin Configuration and Forensic Logging | Required | NOT-TESTED | | | | |
| DB-MARIADB-005 | Local Infile and System Variable Execution Safeguards | Required | NOT-TESTED | | | | |
| DB-MARIADB-006 | Binary Logging, Cryptographic Integrity, and Replication Security | Required | NOT-TESTED | | | | |
| DB-MARIADB-007 | Galera Cluster Inter-Node Encryption and State Snapshot Transfer (SST) Security | Required | NOT-TESTED | | | | |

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
- MariaDB Documentation (11.4 LTS) — <https://mariadb.com/kb/en/documentation/> — GPLv2 / CC BY-SA 3.0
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
- [`mysql-profile.md`](mysql-profile.md) (`DB-MYSQL`)

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
