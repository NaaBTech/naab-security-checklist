# Microsoft SQL Server Database Security Hardening Profile

## Metadata

- **Checklist ID:** DB-MSSQL
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Microsoft SQL Server database instances (Windows Server, Linux, and cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and implementation procedures for Microsoft SQL Server
enterprise instances, covering current mainstream releases (SQL Server 2025 and 2022) and extended support releases (SQL Server 2019).
SQL Server is widely deployed across enterprise Windows and Linux environments, providing advanced security capabilities including
Windows Integrated Authentication, Extensible Key Management (EKM), Always Encrypted with Secure Enclaves, Dynamic Data Masking (DDM),
and SQL Server Audit. However, default installations frequently operate with legacy mixed-mode authentication, enabled surface-area
features (e.g., `xp_cmdshell`, CLR), unencrypted database endpoints, and permissive sa accounts.
This profile establishes the baseline configuration for securing SQL Server database engines (`sqlservr`), covering Windows
Authentication enforcement, mandatory TLS encryption, TDE with EKM integration, Always Encrypted field protection, SQL Server Audit
specifications, surface area reduction, and Always On Availability Group endpoint security.

## 2. Scope

**In scope**

- Microsoft SQL Server 2025, 2022, and 2019 deployments across Windows Server and Linux hosts.
- Authentication mode hardening, Windows Integrated Authentication, and disabled `sa` account governance.
- Mandatory network transport encryption via TDS 8.0 `Strict` mode / `ForceEncryption` and TLS 1.3 / 1.2.
- Transparent Data Encryption (TDE) for database files, write-ahead logs, and tempdb with external EKM/Azure Key Vault.
- Always Encrypted with VBS Enclaves for cryptographic protection of sensitive card, tax, and personal data.
- SQL Server Audit specifications covering server-level and database-level security events.
- Surface area reduction: disabling `xp_cmdshell`, OLE Automation, CLR integration, and `cross db ownership chaining`.
- Always On Availability Groups, database mirroring endpoints, and encrypted HADR replication streams.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Supported Version Classification (Source Verified: 2026-11-20)

| Release Track | Version | Status | Lifecycle Notes |
|---|---|---|---|
| Current (Mainstream) | SQL Server 2025 | Active | GA late 2025; Mainstream to Jan 2031; Extended to Jan 2036. TLS 1.3 defaults. |
| Current (Mainstream) | SQL Server 2022 | Active | GA Jan 2023; Mainstream to Jan 2028; Extended to Jan 2033. Strict TDS 8.0 mode. |
| Previous (Extended) | SQL Server 2019 | Security Only | Mainstream ended Feb 2025; Extended to Jan 2030. Critical security fixes only. |
| Previous (Extended) | SQL Server 2017 | Security Only | Mainstream ended Oct 2022; Extended to Oct 2027. Legacy baseline. |
| Legacy / EOL | SQL Server 2016 | End-of-Life | Extended Support EOL July 2026. Unsupported without paid commercial ESU. |
| Legacy / EOL | SQL Server 2014 & older | End-of-Life | Obsolete. Missing modern Always Encrypted VBS enclaves and strict TLS. |

*Out of Scope:* Windows operating system host-level security and Active Directory controls are governed in Domain 03
(`WND-AD`, `WND-LSP`, `WND-HARDEN`).
Universal database auditing architecture is detailed in `database-auditing.md`.

Securing Microsoft SQL Server requires configuring its distinct security features and managing version differences:

1. **Authentication Architecture:** SQL Server supports Windows Authentication (Kerberos/NTLM) and Mixed Mode (SQL Server and Windows
   Authentication). Windows Authentication delegates identity verification to Active Directory, leveraging Kerberos ticket-granting,
   enterprise MFA, and centralized account lockout, eliminating SQL Server password management risks.
2. **Network Protocol Evolution (TDS 8.0 vs. TDS 7.x):**
   - SQL Server 2022 and 2025 support Tabular Data Stream (TDS) 8.0 with `Strict` encryption mode. In TDS 8.0, the TLS handshake
     precedes any TDS negotiation, protecting all packets (including pre-login) from interception or downgrade attacks.
   - SQL Server 2019 operates on TDS 7.x, where encryption is established using `ForceEncryption = Yes`, requiring verification of
     client-side trust settings to prevent MITM interception during initial pre-login exchanges.
3. **Always Encrypted with Enclaves:** Always Encrypted protects data at rest and in use.
   - SQL Server 2019 required specialized Intel SGX CPU hardware for secure enclaves.
   - SQL Server 2022 and 2025 support Virtualization-based Security (VBS) Enclaves, providing hardware-agnostic memory isolation
     governed by the Windows hypervisor, enabling secure cryptographic computations without hardware CPU vendor lock-in.
4. **Surface Area Reduction:** SQL Server contains legacy extended stored procedures (`xp_cmdshell`, `sp_OACreate`) that interact
   directly with the underlying Windows OS and file system. Restricting these features via `sp_configure` prevents SQL injection flaws
   from escalating into host command execution.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** SQL Server metadata inspection privileges (`VIEW SERVER STATE`, `VIEW ANY DEFINITION`,
  or `sysadmin` / `CONTROL SERVER` where server properties and audits require it).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on SQL Server instances (`sysadmin` or `CONTROL SERVER` server role).
- Access to SQL Server Configuration Manager (on Windows) or `mssql-conf` utility (on Linux).
- Access to SQL Server Management Studio (SSMS) or `sqlcmd` command-line utility.
- Query interface access to metadata views (`sys.configurations`, `sys.server_audits`, `sys.database_encryption_keys`).
- Inspection of Windows Certificate Store or Azure Key Vault for TDE and Always Encrypted master keys.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as unencrypted-connection or disabled-login probes) MUST run
  exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-MSSQL-001 Windows Authentication and Contained Database Authentication Hardening

- **Requirement:** Microsoft SQL Server instances MUST enforce Windows Authentication Mode exclusively (`Integrated Security = True`).
  Mixed Mode Authentication (SQL Server and Windows Authentication Mode) MUST be disabled unless required by legacy third-party systems
  subject to formal risk acceptance. The default system administrator account (`sa`) MUST be disabled (`ALTER LOGIN sa DISABLE;`),
  renamed, and assigned an unguessable 128-bit random password. Where SQL logins are unavoidable, password policy enforcement
  (`CHECK_POLICY = ON` and `CHECK_EXPIRATION = ON`) MUST be enforced.
- **Security Objective:** Eliminate static SQL Server passwords and enforce enterprise Kerberos authentication, directory-managed
  password complexity, multi-factor authentication, and centralized revocation.
- **Risk:** SQL Server authentication uses static passwords stored as SHA-512 hashes in `sys.sql_logins`; enabled `sa` accounts are
  the primary target for brute-force dictionary attacks across internal enterprise networks.
- **Applicability:** All Microsoft SQL Server 2019 and 2022 instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect authentication mode:
     `SELECT SERVERPROPERTY('IsIntegratedSecurityOnly');`
     and verify the returned value is `1` (Windows Authentication Mode).
  2. Inspect the `sa` login status:
     `SELECT name, is_disabled FROM sys.server_principals WHERE sid = 0x01;`
     and confirm `is_disabled = 1`.
  3. Where SQL logins exist, verify password policy:
     `SELECT name, is_policy_checked, is_expiration_checked FROM sys.sql_logins WHERE is_disabled = 0;`.
  4. Confirm that all enabled SQL logins have `is_policy_checked = 1` and `is_expiration_checked = 1`.
- **Expected Result:** Instance enforces Windows Authentication Mode (`1`); `sa` account is disabled; all SQL logins
  enforce password policies.
- **Evidence:** Server property query output and `sys.server_principals` status listings.
- **Remediation:** In SSMS, open Server Properties -> Security, select "Windows Authentication mode", restart SQL Server, and execute
  `ALTER LOGIN sa DISABLE;`.
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; Microsoft SQL Server Security Documentation —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/>; NIST SP 800-53 Rev. 5, IA-2, IA-5
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-MSSQL-002 Mandatory Network Encryption via ForceEncryption and Strict TLS

- **Requirement:** Microsoft SQL Server instances MUST enforce mandatory network transport encryption by setting `ForceEncryption = Yes`
  in SQL Server Configuration Manager (or `network.forceencryption = 1` in `mssql-conf` on Linux). SQL Server MUST be configured with a
  valid X.509 server certificate issued by an approved internal enterprise Certificate Authority (CA). Legacy protocols (SSL 3.0, TLS 1.0,
  TLS 1.1) MUST be disabled in the Windows Schannel registry or Linux OpenSSL configuration, enforcing TLS 1.3 or TLS 1.2 exclusively.
- **Security Objective:** Guarantee that all TDS protocol communications, authentication handshakes, queries, and returned recordsets
  are encrypted in flight, eliminating cleartext wire sniffing.
- **Risk:** Without `ForceEncryption = Yes`, clients connecting without encryption flags transmit database queries and results in
  plaintext across the local subnet.
- **Applicability:** All SQL Server instances accepting network connections.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server Configuration Manager, inspect Protocols for MSSQLSERVER Properties -> Flags tab; verify `ForceEncryption` is `Yes`.
  2. On Linux, inspect `/var/opt/mssql/mssql.conf` for `network.forceencryption = 1`.
  3. Query active client connections:
     `SELECT session_id, encrypt_option, net_transport FROM sys.dm_exec_connections WHERE session_id = @@SPID;`
     and confirm `encrypt_option = 'TRUE'`.
  4. Verify the accepted TLS versions through client connections, not a plain TLS scan: SQL Server on port 1433 speaks
     TDS prelogin before any TLS handshake, so tools such as `sslscan`/`testssl.sh` pointed directly at 1433 never complete
     a handshake and prove nothing. Instead, after disabling each legacy protocol in Schannel, attempt a forced-encryption
     client connection (for example `sqlcmd -S <host> -N -C` variants per the client in use) and confirm the legacy version
     is refused while a TLS 1.2+ connection succeeds and reports `encrypt_option = 'TRUE'`.
- **Expected Result:** `ForceEncryption` is `Yes`; active connections report `encrypt_option = 'TRUE'`; legacy TLS versions are disabled.
- **Evidence:** Registry or `mssql-conf` settings, `sys.dm_exec_connections` query outputs, and the forced-encryption
  connection test transcripts for each protocol version.
- **Remediation:** Set `ForceEncryption = Yes` in SQL Server Configuration Manager, bind a valid enterprise CA certificate, and disable
  obsolete TLS versions in Windows Schannel.
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1 — <https://asvs.owasp.org/>

### DB-MSSQL-003 Transparent Data Encryption (TDE) with Extensible Key Management (EKM)

- **Requirement:** Microsoft SQL Server databases storing sensitive, personal, or financial records MUST enable Transparent Data
  Encryption (TDE). The Database Encryption Key (DEK) MUST be encrypted using an asymmetric key managed in an external Enterprise Key
  Management (EKM) provider or Hardware Security Module (e.g., Azure Key Vault via SQL Server Connector for Microsoft Azure Key Vault),
  or protected by a server certificate backed by the Database Master Key (DMK). TDE MUST be verified active for user databases and `tempdb`.
- **Security Objective:** Protect database data files (`.mdf`), secondary files (`.ndf`), transaction logs (`.ldf`), and temporary
  storage blocks from offline inspection on cloned or stolen storage media.
- **Risk:** Unencrypted SQL Server database and log files can be attached directly to unauthorized SQL Server instances or inspected
  using raw hex editors, exposing all business records.
- **Applicability:** All production SQL Server databases processing sensitive records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query `sys.databases` and `sys.dm_database_encryption_keys`:
     `SELECT d.name, d.is_encrypted, k.encryption_state, k.encryptor_type FROM sys.databases d`
     `LEFT JOIN sys.dm_database_encryption_keys k ON d.database_id = k.database_id;`.
  2. Verify that all sensitive user databases report `is_encrypted = 1` and `encryption_state = 3` (Encrypted).
  3. Verify that `tempdb` reports `encryption_state = 3` (TDE automatically encrypts `tempdb` when any database is encrypted).
  4. Confirm that the encryptor type uses an asymmetric key (EKM) or backed certificate (`CERTIFICATE` or `ASYMMETRIC KEY`).
- **Expected Result:** Target databases and `tempdb` report `encryption_state = 3` (Encrypted) with external or certificate-backed DEKs.
- **Evidence:** Query results from `sys.dm_database_encryption_keys` and certificate/EKM inventory listings.
- **Remediation:** Create a Database Encryption Key using AES-256
  (`CREATE DATABASE ENCRYPTION KEY WITH ALGORITHM = AES_256 ENCRYPTION BY SERVER CERTIFICATE ...`),
  and enable encryption (`ALTER DATABASE db_name SET ENCRYPTION ON;`).
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MSSQL-004 Always Encrypted with Secure Enclaves for Sensitive Columns

- **Requirement:** Columns containing high-risk sensitive data (credit card PANs, national identification numbers, banking secrets)
  SHOULD be protected using SQL Server Always Encrypted. Where indexing, rich comparisons, or in-place computations are required,
  organizations SHOULD configure Always Encrypted with Virtualization-Based Security (VBS) or SGX Secure Enclaves. Column Master Keys
  (CMK) MUST be stored outside the SQL Server host in Azure Key Vault or the Windows Certificate Store of authorized client workstations.
- **Security Objective:** Protect highly sensitive data against memory inspection, SQL injection data harvesting, and rogue database
  administrators by keeping decryption keys strictly on client applications.
- **Risk:** Standard TDE decrypts data in the SQL Server buffer pool; administrators with `sysadmin` rights or attackers exploiting
  SQL injection can execute queries returning plaintext sensitive columns.
- **Applicability:** Databases processing high-compliance sensitive fields (PCI-DSS, HIPAA).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query column encryption metadata:
     `SELECT t.name AS table_name, c.name AS column_name, c.encryption_type_desc, k.name AS cek_name`
     `FROM sys.columns c JOIN sys.tables t ON c.object_id = t.object_id`
     `JOIN sys.column_encryption_keys k ON c.column_encryption_key_id = k.column_encryption_key_id;`.
  2. Verify that designated sensitive columns report `DETERMINISTIC` or `RANDOMIZED` encryption.
  3. Execute a `SELECT` statement on the encrypted column using SSMS without Always Encrypted parameterization; confirm that the returned
     values are ciphertext binary (`0x01...`).
  4. Inspect the Column Master Key definition in `sys.column_master_keys`; confirm the key path points to Azure Key Vault or Windows
     Certificate Store.
- **Expected Result:** Sensitive columns are encrypted with Always Encrypted; queries executed without client keys return ciphertext.
- **Evidence:** Query outputs from `sys.columns` and `sys.column_master_keys`, and SSMS query output showing binary ciphertext.
- **Remediation:** Configure Always Encrypted via SSMS or PowerShell, generate Column Master Keys in Azure Key Vault, and alter target
  columns to `ENCRYPTED WITH (COLUMN_ENCRYPTION_KEY = ..., ENCRYPTION_TYPE = RANDOMIZED)`.
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.2.3, V14.1.1 — <https://asvs.owasp.org/>

### DB-MSSQL-005 Server Audit and Database Audit Specification Architecture

- **Requirement:** Microsoft SQL Server instances MUST configure SQL Server Audit to capture security-relevant events. A Server Audit
  MUST be created writing to a protected file destination or the Windows Security Log. A Server Audit Specification MUST capture at least:
  `FAILED_LOGIN_GROUP`, `SUCCESSFUL_LOGIN_GROUP`, `SERVER_ROLE_MEMBER_CHANGE_GROUP`, `SERVER_PERMISSION_CHANGE_GROUP`, and
  `DATABASE_CHANGE_GROUP`. Database Audit Specifications MUST be created on sensitive databases capturing DDL and DCL operations.
- **Security Objective:** Provide structured, tamper-evident audit records for compliance verification, administrative attribution,
  and security incident detection.
- **Risk:** Without SQL Server Audit, security teams cannot identify who elevated permissions, created backdoor logins, or dropped
  tables during a security breach.
- **Applicability:** All production SQL Server instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query `sys.server_audits`:
     `SELECT name, is_state_enabled, type_desc, predicate FROM sys.server_audits;`
     and confirm `is_state_enabled = 1`.
  2. Query `sys.server_audit_specification_details`:
     `SELECT audit_action_name FROM sys.server_audit_specification_details d`
     `JOIN sys.server_audit_specifications s ON d.server_specification_id = s.server_specification_id`
     `WHERE s.is_state_enabled = 1;`.
  3. Verify that `FAILED_LOGIN_GROUP`, `SUCCESSFUL_LOGIN_GROUP`, and role/permission change groups are active.
  4. In user databases, query `sys.database_audit_specifications` and confirm active database audit specifications.
  5. Execute an administrative `CREATE LOGIN test_audit` and `DROP LOGIN test_audit`; query `sys.fn_get_audit_file` to confirm the
     event was logged.
- **Expected Result:** Server and database audit specifications are enabled, capturing logins, role changes, and schema alterations.
- **Evidence:** Query outputs from `sys.server_audits`, audit specification details, and `sys.fn_get_audit_file` event records.
- **Remediation:** Create a Server Audit and Server Audit Specification in T-SQL:
  `CREATE SERVER AUDIT SecAudit TO FILE (FILEPATH = 'E:\Audits\') WITH (ON_FAILURE = CONTINUE);`
  `ALTER SERVER AUDIT SecAudit WITH (STATE = ON);`.
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1, V16.3.1 — <https://asvs.owasp.org/>

### DB-MSSQL-006 Surface Area Reduction and Disabling Dangerous Extended Procedures

- **Requirement:** SQL Server instances MUST disable all unnecessary surface-area features via `sp_configure`. Features including
  `xp_cmdshell` (operating system shell execution), `Ole Automation Procedures` (COM object instantiation), `clr enabled` (Common
  Language Runtime integration), `Remote access`, and `Database Mail XPs` MUST be configured to `0` (disabled) unless supported by a
  documented business requirement. The `cross db ownership chaining` setting MUST be set to `0` globally.
- **Security Objective:** Eliminate high-impact exploitation primitives, preventing SQL injection vulnerabilities from escalating into
  operating system command execution, DLL injection, or cross-database privilege escalation.
- **Risk:** If `xp_cmdshell` or Ole Automation is enabled, any attacker achieving SQL injection with administrative privileges can
  immediately execute arbitrary Windows commands, deploy ransomware, or exfiltrate credentials.
- **Applicability:** All Microsoft SQL Server instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query `sys.configurations` for dangerous features:
     `SELECT name, value_in_use FROM sys.configurations`
     `WHERE name IN ('xp_cmdshell', 'Ole Automation Procedures', 'clr enabled', 'cross db ownership chaining', 'remote access');`.
  2. Confirm that `value_in_use = 0` for all listed features.
  3. Verify that `Ad Hoc Distributed Queries` is also disabled (`value_in_use = 0`).
  4. Attempt to execute `EXEC xp_cmdshell 'whoami';` from a privileged test connection; verify failure with a configuration error.
- **Expected Result:** `xp_cmdshell`, Ole Automation, CLR, and cross-database ownership chaining are disabled (`value_in_use = 0`).
- **Evidence:** Query results from `sys.configurations` and test execution error transcripts.
- **Remediation:** Disable dangerous features using `sp_configure`:
  `EXEC sp_configure 'show advanced options', 1; RECONFIGURE;`
  `EXEC sp_configure 'xp_cmdshell', 0; EXEC sp_configure 'Ole Automation Procedures', 0; RECONFIGURE;`.
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  NIST SP 800-53 Rev. 5, CM-7, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-MSSQL-007 Always On Availability Groups Endpoints and Replication Encryption

- **Requirement:** SQL Server Always On Availability Groups, Database Mirroring, and Service Broker endpoints MUST enforce TLS network
  encryption by specifying `AUTHENTICATION = CERTIFICATE` (or `WINDOWS NEGOTIATE`) and `ENCRYPTION = REQUIRED`. Database endpoints
  configured with `ENCRYPTION = DISABLED` or `ENCRYPTION = SUPPORTED` (which allows unencrypted fallback) MUST NOT be permitted.
  Replication communication ports (default 5022) MUST be restricted by host firewalls to authorized cluster node IPs strictly.
- **Security Objective:** Prevent transaction interception, eavesdropping, and tampering across Always On Availability Group cluster nodes.
- **Risk:** If database mirroring endpoints allow unencrypted transport, all replicated transactional data—including sensitive customer
  records—transits the network in cleartext, exposing the entire database to network taps.
- **Applicability:** All SQL Server instances configured with Always On Availability Groups or Database Mirroring.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query `sys.database_mirroring_endpoints`:
     `SELECT name, state_desc, connection_auth_desc, encryption_algorithm_desc FROM sys.database_mirroring_endpoints;`.
  2. Verify that `encryption_algorithm_desc` specifies `AES` or `AES_GCM` (not `DISABLED`).
  3. Query `sys.endpoints` to confirm that all communication endpoints enforce `is_admin_endpoint = 0` and encryption.
  4. Capture network packets on port 5022 during active transactions; confirm that traffic contains ciphertext
     payloads and no plaintext SQL.
- **Expected Result:** Availability Group endpoints mandate AES encryption; unencrypted replication transport is prohibited.
- **Evidence:** Query outputs from `sys.database_mirroring_endpoints` and packet capture inspection transcripts.
- **Remediation:** Alter the database mirroring endpoint to mandate encryption:
  `ALTER ENDPOINT Hadr_endpoint FOR DATABASE_MIRRORING (ENCRYPTION = REQUIRED ALGORITHM AES);`.
- **References:** CIS Benchmarks: Microsoft SQL Server Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Microsoft SQL Server Security Documentation — <https://learn.microsoft.com/en-us/sql/relational-databases/security/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-MSSQL-001 | Windows Authentication and Contained Database Authentication Hardening | Required | NOT-TESTED | | | | |
| DB-MSSQL-002 | Mandatory Network Encryption via ForceEncryption and Strict TLS | Required | NOT-TESTED | | | | |
| DB-MSSQL-003 | Transparent Data Encryption (TDE) with Extensible Key Management (EKM) | Required | NOT-TESTED | | | | |
| DB-MSSQL-004 | Always Encrypted with Secure Enclaves for Sensitive Columns | Recommended | NOT-TESTED | | | | |
| DB-MSSQL-005 | Server Audit and Database Audit Specification Architecture | Required | NOT-TESTED | | | | |
| DB-MSSQL-006 | Surface Area Reduction and Disabling Dangerous Extended Procedures | Required | NOT-TESTED | | | | |
| DB-MSSQL-007 | Always On Availability Groups Endpoints and Replication Encryption | Required | NOT-TESTED | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- Microsoft SQL Server Security Documentation (2022) —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/> — Microsoft Documentation License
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

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
