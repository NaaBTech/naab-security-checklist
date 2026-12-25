# Oracle Database Security Hardening Profile

## Metadata

- **Checklist ID:** DB-ORACLE
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Oracle Database servers and CDB/PDB deployments (on-premises and cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and implementation procedures for Oracle Database enterprise
installations, covering current Long-Term Support releases (Oracle AI Database 26ai / Oracle Database 23ai and Oracle Database 19c).
Oracle Database powers many of the world's most critical financial, governmental, and healthcare record management systems. Its
architecture features an exceptionally rich security framework—including Oracle Unified Auditing, Transparent Data Encryption (TDE)
via Oracle Key Vault, Oracle Database Vault (privilege containment), Data Redaction, and Real Application Security (RAS). However,
default Oracle deployments often retain sample schemas, permissive default password profiles, legacy network parameters, and broad
`PUBLIC` package grants.
This profile establishes baseline configurations for securing Oracle database instances, covering default account lockdown, mandatory
TCPS transport encryption, TDE tablespace encryption, Unified Auditing enforcement, revocation of dangerous `PUBLIC` packages,
Database Vault privilege separation, and Data Guard redo transport security.

## 2. Scope

**In scope**

- Oracle AI Database 26ai, 23ai, and 19c Enterprise Edition installations on Linux and Oracle Solaris platforms.
- Default database account locking, password profile parameters, and strong verifier enforcement.
- Oracle Net Services listener hardening, Native Network Encryption (NNE), and TCPS (TLS) configuration.
- Transparent Data Encryption (TDE) for tablespaces, redo logs, and temporary storage with Oracle Key Vault.
- Oracle Unified Auditing activation, pre-configured security policies, and pure unified auditing migration.
- Restricting dangerous native procedural packages (`UTL_FILE`, `UTL_HTTP`, `UTL_TCP`, `DBMS_JAVA`) from `PUBLIC`.
- Oracle Database Vault realms protecting application schemas from privileged DBAs.
- Oracle Data Guard redo transport encryption, broker authentication, and RMAN backup encryption.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Supported Version Classification (Source Verified: 2026-11-20)

| Release Track | Version | Status | Lifecycle Notes |
|---|---|---|---|
| Current (LTS) | Oracle AI DB 26ai / 23ai | Active | GA late 2025 baseline; Premier to Dec 2031. Pure unified auditing standard. |
| Current (LTS) | Oracle Database 19c | Active | GA Apr 2019; Premier to Dec 2029; Extended to Dec 2032. Enterprise workhorse. |
| Previous (Innovation) | Oracle Database 21c | Innovation | GA Aug 2021; Premier ends July 2027; no Extended. Direct upgrade to 26ai. |
| Legacy / EOL | Oracle DB 12c & 18c | End-of-Life | EOL. Traditional auditing deprecated; lacks modern TLS 1.3 protocol support. |
| Legacy / EOL | Oracle DB 11g & older | End-of-Life | Obsolete. Critical vulnerabilities; missing modern TDE keystores and vaults. |

*Out of Scope:* Oracle Cloud Infrastructure (OCI) tenancy and IAM management are governed in Domain 07 (`CLD`).
General database access control and least-privilege principles are covered in `database-access-control.md`.

Hardening Oracle Database requires configuring its multi-layered enterprise security subsystems and managing version transitions:

1. **Oracle Net TCPS vs. Native Network Encryption (NNE):** While Oracle Net supports proprietary Native Network Encryption via
   `sqlnet.ora`, industry standards (NIST SP 800-52, PCI-DSS) mandate standard TLS (TCPS) using X.509 certificates and secure port 2484.
2. **Oracle Unified Auditing Architecture:**
   - In Oracle 19c, Unified Auditing operates in mixed mode by default, requiring administrators to explicitly relink the binary
     (`make -f ins_rdbms.mk uniaud_on`) or set initialization parameters to enforce pure unified auditing mode.
   - In Oracle 23ai and 26ai, Unified Auditing is purely unified by default; legacy `AUDIT_TRAIL` parameters are completely desupported.
     Audit records are written to a secure, append-only internal table (`AUDSYS.AUD$UNIFIED`) with cryptographic hash verification.
3. **Oracle Database Vault Privilege Containment:** Standard DBAs with `SELECT ANY TABLE` or `DBA` role can inspect all customer data.
   Database Vault implements Realms around sensitive application schemas, preventing even `SYSDBA` or `SYSTEM` from reading application
   data without explicit Realm authorization. Oracle 23ai / 26ai adds mandatory realm simulation and automated privilege path analysis.
4. **Transparent Data Encryption (TDE) & Keystores:** Oracle TDE encrypts tablespaces and redo logs using hardware or software keystores
   (Oracle Wallet). The keystore must be backed by Oracle Key Vault or external PKCS#11 HSMs to decouple key custody from DBAs.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Oracle data dictionary inspection privileges (`SELECT_CATALOG_ROLE`, `AUDIT_VIEWER`,
  or `SYSDBA` / `AUDIT_ADMIN` as noted per check).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on Oracle Database instances (`SYSDBA`, `SYSOPER`, or `AUDIT_ADMIN`).
- Access to Oracle Net configuration files (`sqlnet.ora`, `listener.ora`, `tnsnames.ora`).
- Command-line diagnostic access via `sqlplus` or `lsnrctl` utilities.
- Inspection of data dictionary views (`DBA_USERS`, `V$ENCRYPTION_WALLET`, `UNIFIED_AUDIT_TRAIL`, `DBA_TAB_PRIVS`).
- Access to Oracle Wallet / Oracle Key Vault management consoles.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as unencrypted-connection or locked-account probes) MUST run
  exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-ORACLE-001 Default User Account Lockdown and Password Profile Enforcement

- **Requirement:** All sample schemas, demonstration accounts (`SCOTT`, `HR`, `OE`, `PM`, `IX`, `SH`), and unneeded default database
  users in Oracle Database MUST be dropped or locked with expired passwords (`ACCOUNT LOCK PASSWORD EXPIRE`). Default system accounts
  (`SYS`, `SYSTEM`) MUST be assigned high-entropy passwords. All active user accounts MUST be assigned a hardened security profile
  enforcing: failed login limits (`FAILED_LOGIN_ATTEMPTS <= 5`), no arbitrary periodic password expiry
  (`PASSWORD_LIFE_TIME UNLIMITED` — passwords rotate on suspected compromise, not by calendar; see IAM-PASSWORD-003),
  complex verification logic (`PASSWORD_VERIFY_FUNCTION`), and password reuse prevention
  (`PASSWORD_REUSE_TIME >= 365` with `PASSWORD_REUSE_MAX >= 10`).
- **Security Objective:** Eliminate default credential pairs, mitigate brute-force password guessing, and enforce enterprise password
  hygiene across all Oracle user accounts.
- **Risk:** Known default credentials on unlocked sample or maintenance accounts represent one of the most common initial compromise
  vectors in Oracle database environments.
- **Applicability:** All Oracle Database 19c and 23ai database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL*Plus, query default sample accounts:
     `SELECT username, account_status FROM dba_users WHERE username IN ('SCOTT', 'HR', 'OE', 'PM', 'IX', 'SH', 'BI', 'ANONYMOUS');`.
  2. Verify that all listed accounts report `LOCKED` or `LOCKED(TIMED)` or are completely absent from `dba_users`.
  3. Inspect active password profiles:
     `SELECT profile, resource_name, limit FROM dba_profiles WHERE resource_name`
     `IN ('FAILED_LOGIN_ATTEMPTS', 'PASSWORD_LIFE_TIME', 'PASSWORD_VERIFY_FUNCTION', 'PASSWORD_REUSE_TIME', 'PASSWORD_REUSE_MAX');`.
  4. Verify that `FAILED_LOGIN_ATTEMPTS <= 5`, `PASSWORD_VERIFY_FUNCTION` is set to an approved verification function
     (e.g., `ORA12C_STRONG_VERIFY_FUNCTION`), `PASSWORD_LIFE_TIME` carries no arbitrary periodic expiry (`UNLIMITED`),
     and reuse limits (`PASSWORD_REUSE_TIME`/`PASSWORD_REUSE_MAX`) are enforced.
  5. Confirm that no active user accounts are assigned the default `DEFAULT` profile without hardened limits.
- **Expected Result:** Sample accounts are locked or dropped; all active accounts enforce hardened password profiles with
  verification functions.
- **Evidence:** Query outputs from `dba_users` and `dba_profiles`.
- **Remediation:** Drop sample schemas, lock default accounts (`ALTER USER hr ACCOUNT LOCK PASSWORD EXPIRE;`), and create/assign a hardened
  profile (`CREATE PROFILE secure_prof LIMIT FAILED_LOGIN_ATTEMPTS 5 PASSWORD_LIFE_TIME UNLIMITED`
  `PASSWORD_REUSE_TIME 365 PASSWORD_REUSE_MAX 10 PASSWORD_VERIFY_FUNCTION ora12c_strong_verify_function;`).
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-53 Rev. 5, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-ORACLE-002 Native Network Encryption (NNE) and TLS TCPS Listener Configuration

- **Requirement:** Oracle Net listeners MUST be configured to enforce Transport Layer Security (TCPS) on dedicated TLS listener endpoints
  (default port 2484) using valid enterprise X.509 certificates. Unencrypted TCP listeners on port 1521 MUST be disabled or restricted
  to local IPC/loopback. Where legacy client constraints require Native Network Encryption (NNE) in `sqlnet.ora`, parameters
  `SQLNET.ENCRYPTION_SERVER = REQUIRED`, `SQLNET.ENCRYPTION_TYPES_SERVER = (AES256)`, and `SQLNET.CRYPTO_CHECKSUM_SERVER = REQUIRED`
  MUST be enforced.
- **Security Objective:** Guarantee that all SQL*Net queries, PL/SQL blocks, and returned datasets are encrypted in transit using
  industry-standard TLS 1.3 / 1.2 or AES-256 native network encryption.
- **Risk:** Plaintext SQL*Net traffic exposes database credentials and sensitive query payloads to network sniffing across internal
  switches and virtualized networks.
- **Applicability:** All Oracle Net listener endpoints and database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `listener.ora` on the database server; confirm listener endpoint specifies `PROTOCOL=TCPS` and `PORT=2484`.
  2. In `sqlnet.ora`, verify wallet configuration (`WALLET_LOCATION`) and
     `SSL_CLIENT_AUTHENTICATION = TRUE` (or `FALSE` if server-only TLS).
  3. Verify NNE configuration in `sqlnet.ora`: check that `SQLNET.ENCRYPTION_SERVER` is `REQUIRED` with `AES256`.
  4. Attempt an unencrypted TCP connection using `sqlplus`: `sqlplus user/pwd@host:1521/service`; confirm connection rejection.
  5. Query active session encryption status via `V$SESSION_CONNECT_INFO`:
     `SELECT sid, network_service_banner FROM v$session_connect_info WHERE sid = SYS_CONTEXT('USERENV','SID');`
     and verify encryption banner confirms AES-256 or TLS.
- **Expected Result:** Oracle Net enforces TCPS or AES-256 NNE; unencrypted connections are rejected.
- **Evidence:** `listener.ora`, `sqlnet.ora` configuration files, and `v$session_connect_info` query outputs.
- **Remediation:** Configure TCPS listener in `listener.ora` with Oracle Wallet certificates, and configure `sqlnet.ora` to require
  TCPS or AES-256 encryption.
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1 — <https://asvs.owasp.org/>

### DB-ORACLE-003 Transparent Data Encryption (TDE) with Oracle Key Vault / Software Keystore

- **Requirement:** Oracle Database instances processing sensitive data MUST enable Transparent Data Encryption (TDE) for all user
  tablespaces, temporary tablespaces, and undo tablespaces (`ENCRYPT USING 'AES256'`). Transparent Data Encryption MUST be backed by an
  external hardware security module (HSM), Oracle Key Vault, or an isolated, password-protected Software Keystore (Oracle Wallet).
  Auto-login wallets (`cwallet.sso`) MUST be restricted with operating system file permissions (`0400` or `0600`) owned strictly by
  the `oracle` service user.
- **Security Objective:** Protect Oracle data files (`.dbf`), redo logs, and tempfiles against offline theft, volume copying, or storage
  media salvage.
- **Risk:** Unencrypted tablespaces allow anyone who obtains physical or virtual disk snapshots to extract raw tables and rows without
  authenticating to the database instance.
- **Applicability:** All production Oracle Database 19c and 23ai databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL*Plus, query keystore status:
     `SELECT wrl_type, wrl_parameter, status, wallet_type FROM v$encryption_wallet;`
     and confirm `status = 'OPEN'`.
  2. Query tablespace encryption status:
     `SELECT tablespace_name, encrypted FROM dba_tablespaces WHERE contents = 'PERMANENT';`.
  3. Verify that all permanent user tablespaces report `encrypted = 'YES'`.
  4. Query `v$encrypted_tablespaces` to confirm encryption algorithm is `AES256`.
  5. Check OS file permissions on the wallet directory; verify permissions on `ewallet.p12` and `cwallet.sso` are `0600` or `0400`.
- **Expected Result:** Keystore is open; all permanent tablespaces enforce AES-256 encryption; wallet files enforce strict permissions.
- **Evidence:** Query outputs from `v$encryption_wallet`, `dba_tablespaces`, and file system permission listings.
- **Remediation:** Configure software keystore in `sqlnet.ora`, open the wallet, set the master encryption key
  (`ADMINISTER KEY MANAGEMENT SET KEY USING TAG 'master_key' IDENTIFIED BY "pwd" WITH BACKUP;`),
  and encrypt tablespaces (`ALTER TABLESPACE <name> ENCRYPTION ONLINE USING 'AES256' ENCRYPT;`).
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-ORACLE-004 Oracle Unified Auditing Architecture and Mixed Mode Migration

- **Requirement:** Oracle Database instances MUST enable Oracle Unified Auditing in pure unified auditing mode. Mixed-mode auditing
  MUST be transitioned to pure mode by relinking the Oracle binary (`make -f ins_rdbms.mk uniaud_on`). Pre-configured security audit
  policies (`ORA_SECURECONFIG`, `ORA_LOGON_FAILURES`) and custom audit policies capturing DDL operations, role grants, and administrative
  sessions MUST be enabled. Audit records in `UNIFIED_AUDIT_TRAIL` MUST be exported continuously to an external SIEM system and purged
  via `DBMS_AUDIT_MGMT` retention schedules.
- **Security Objective:** Provide high-performance, tamper-evident audit logging for all security-relevant database events in a
  consolidated, read-only audit repository.
- **Risk:** Operating with traditional auditing or disabled unified auditing blinds security operations to privilege abuse, failed
  attacks, and unauthorized schema changes.
- **Applicability:** All Oracle Database 19c and 23ai instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL*Plus, verify unified auditing status:
     `SELECT VALUE FROM V$OPTION WHERE PARAMETER = 'Unified Auditing';`
     and confirm `TRUE`.
  2. Query active audit policies:
     `SELECT policy_name, enabled_option FROM audit_unified_enabled_policies;`.
  3. Verify that `ORA_SECURECONFIG`, `ORA_LOGON_FAILURES`, and custom administrative policies are `ENABLED`.
  4. Execute a test DDL sequence in a non-production test schema with a uniquely named object (for example
     `CREATE TABLE tst_aud_<unique-id> (id int); DROP TABLE tst_aud_<unique-id>;` — never a fixed name, so a
     pre-existing object cannot be dropped by the test).
  5. Query `UNIFIED_AUDIT_TRAIL` for the unique test object from step 4:
     `SELECT dbusername, action_name, object_name, event_timestamp FROM unified_audit_trail WHERE object_name = '<UNIQUE_OBJECT_NAME>';`
     and confirm audit capture.
- **Expected Result:** Pure Unified Auditing is active; `ORA_SECURECONFIG` is enabled; DDL and failed logins generate audit records.
- **Evidence:** Query results from `V$OPTION`, `audit_unified_enabled_policies`, and `unified_audit_trail`.
- **Remediation:** Relink Oracle kernel with Unified Auditing (`uniaud_on`), restart instance, and enable policies:
  `AUDIT POLICY ORA_SECURECONFIG; AUDIT POLICY ORA_LOGON_FAILURES;`.
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1, V16.3.1 — <https://asvs.owasp.org/>

### DB-ORACLE-005 Revocation of Dangerous PUBLIC Package Execution Privileges

- **Requirement:** Oracle Database instances MUST revoke `EXECUTE` privileges from `PUBLIC` on all built-in packages that permit operating
  system command execution, local file system manipulation, network socket communication, and dynamic SQL execution. Specifically,
  privileges MUST be revoked on: `UTL_FILE`, `UTL_HTTP`, `UTL_TCP`, `UTL_SMTP`, `UTL_INADDR`, `DBMS_JAVA`, `DBMS_JAVA_TEST`,
  `DBMS_JOB`, `DBMS_SCHEDULER`, `DBMS_RANDOM`, `DBMS_XMLGEN`, and `DBMS_OBFUSCATION_TOOLKIT`. Access to these packages MUST be granted
  strictly to specific, audited roles with documented justification.
- **Security Objective:** Eliminate post-exploitation primitives, preventing SQL injection vulnerabilities from escalating into
  host command execution, SSRF attacks, or data exfiltration via outbound network connections.
- **Risk:** If `UTL_HTTP` or `UTL_FILE` is granted to `PUBLIC`, any unprivileged user (or SQL injection flaw) can read host files,
  interact with cloud metadata endpoints (`169.254.169.254`), or exfiltrate data via outbound HTTP requests.
- **Applicability:** All Oracle Database 19c and 23ai databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `dba_tab_privs` for dangerous packages granted to `PUBLIC`:
     `SELECT table_name, privilege FROM dba_tab_privs WHERE grantee = 'PUBLIC'`
     `AND table_name IN ('UTL_FILE', 'UTL_HTTP', 'UTL_TCP', 'UTL_SMTP', 'DBMS_JAVA', 'DBMS_JAVA_TEST');`.
  2. Confirm that zero rows are returned.
  3. Attempt to execute `UTL_HTTP.REQUEST` from an unprivileged test user session; verify that compilation/execution fails with `PLS-00201`
     or `ORA-00942` (identifier must be declared).
- **Expected Result:** Dangerous network, file, and OS manipulation packages have `PUBLIC` execute privileges revoked.
- **Evidence:** Query output from `dba_tab_privs` demonstrating zero `PUBLIC` grants on target packages.
- **Remediation:** Revoke execution rights from `PUBLIC`:
  `REVOKE EXECUTE ON UTL_FILE FROM PUBLIC; REVOKE EXECUTE ON UTL_HTTP FROM PUBLIC; REVOKE EXECUTE ON UTL_TCP FROM PUBLIC;`.
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-53 Rev. 5, AC-6, CM-7, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-ORACLE-006 Oracle Database Vault and Separation of Administrative Duties

- **Requirement:** High-assurance and regulated Oracle databases processing sensitive customer or financial data SHOULD implement Oracle
  Database Vault. Security administrators MUST configure Database Vault Realms around sensitive application schemas and tables. Realms
  MUST prevent privileged administrative roles (`DBA`, `SYSDBA`, `SYSTEM`) from accessing, querying, or modifying application business
  records without explicit authorization. Administrative duties MUST be separated into distinct roles: Database Administrator (operations),
  Security Administrator (`DV_OWNER`), and Audit Administrator (`AUDIT_ADMIN`).
- **Security Objective:** Enforce strict separation of duties and prevent privileged database administrators from viewing, tampering
  with, or exfiltrating sensitive application records.
- **Risk:** Standard Oracle DBA accounts possess broad administrative grants (`SELECT ANY TABLE`, `UPDATE ANY TABLE`); without Database
  Vault, any rogue DBA or compromised DBA credential can exfiltrate entire databases undetected.
- **Applicability:** High-assurance, financial, and healthcare Oracle databases.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Check Database Vault status:
     `SELECT * FROM v$option WHERE parameter = 'Oracle Database Vault';`
     and confirm `TRUE`.
  2. Query `DVSYS.DBA_DV_REALM` to verify active realm definitions protecting application schemas.
  3. Connect as `SYSTEM` or `SYSDBA`; attempt a `SELECT * FROM <realm_protected_table>;`.
  4. Verify that the query is rejected with an `ORA-01031: insufficient privileges` error caused by Database Vault realm violation.
  5. Check `unified_audit_trail` to confirm that the realm violation attempt was logged as an audit event.
- **Expected Result:** Database Vault is enabled; privileged DBAs cannot query realm-protected application data.
- **Evidence:** `v$option` query output, `DVSYS.DBA_DV_REALM` listings, and terminal output demonstrating blocked DBA query.
- **Remediation:** Register and enable Oracle Database Vault via `DVSYS.CONFIGURE_DV`,
  create application realms (`DBMS_MACADM.CREATE_REALM`),
  and assign only authorized application service accounts to the realm.
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-ORACLE-007 Oracle Data Guard Redo Transport Security and RMAN Backup Encryption

- **Requirement:** Oracle Data Guard replication configurations MUST enforce network encryption for all redo transport sessions
  connecting primary and standby databases. Administrators MUST configure `LOG_ARCHIVE_DEST_n` with `SYNC` or `ASYNC` parameters utilizing
  TCPS listener endpoints or AES-256 Native Network Encryption. Furthermore, all Recovery Manager (RMAN) backup sets MUST be encrypted
  using native AES-256 encryption (`CONFIGURE ENCRYPTION FOR DATABASE ON;` and `CONFIGURE ENCRYPTION ALGORITHM 'AES256';`) backed by
  the Oracle TDE keystore.
- **Security Objective:** Guarantee the cryptographic confidentiality of replicated redo streams in flight and ensure all database
  backup files are encrypted at rest prior to disk or tape export.
- **Risk:** Unencrypted Data Guard redo streams transmit real-time transaction changes in cleartext, while unencrypted RMAN backup sets
  allow attackers who access backup storage to restore and expose the complete database.
- **Applicability:** All Oracle Data Guard replication and RMAN backup configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL*Plus, query Data Guard transport destinations:
     `SELECT dest_id, destination, status, net_timeout FROM v$archive_dest WHERE status = 'VALID' AND target = 'STANDBY';`.
  2. Verify that the destination TNS alias routes through a TCPS port (2484) or that `sqlnet.ora` mandates encryption.
  3. Query RMAN configuration: execute `RMAN> SHOW ENCRYPTION;`
     and verify `CONFIGURE ENCRYPTION FOR DATABASE ON;` and algorithm is `AES256`.
  4. Inspect active RMAN backup jobs in `V$RMAN_ENCRYPTION_ALGORITHMS` and `V$BACKUP_SET_DETAILS`; confirm `ENCRYPTED = 'YES'`.
- **Expected Result:** Data Guard redo transport uses TCPS/encryption; RMAN enforces default AES-256 backup encryption.
- **Evidence:** Query outputs from `v$archive_dest`, RMAN configuration outputs, and `V$BACKUP_SET_DETAILS` records.
- **Remediation:** Configure TCPS for Data Guard standby TNS entries in `tnsnames.ora`, and configure RMAN default encryption:
  `CONFIGURE ENCRYPTION FOR DATABASE ON; CONFIGURE ENCRYPTION ALGORITHM 'AES256';`.
- **References:** CIS Benchmarks: Oracle Database Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  Oracle Database Security Guide — <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, CP-9, SC-8, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V12.3.5, V14.2.4 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-ORACLE-001 | Default User Account Lockdown and Password Profile Enforcement | Required | NOT-TESTED | | | | |
| DB-ORACLE-002 | Native Network Encryption (NNE) and TLS TCPS Listener Configuration | Required | NOT-TESTED | | | | |
| DB-ORACLE-003 | Transparent Data Encryption (TDE) with Oracle Key Vault / Software Keystore | Required | NOT-TESTED | | | | |
| DB-ORACLE-004 | Oracle Unified Auditing Architecture and Mixed Mode Migration | Required | NOT-TESTED | | | | |
| DB-ORACLE-005 | Revocation of Dangerous PUBLIC Package Execution Privileges | Required | NOT-TESTED | | | | |
| DB-ORACLE-006 | Oracle Database Vault and Separation of Administrative Duties | Recommended | NOT-TESTED | | | | |
| DB-ORACLE-007 | Oracle Data Guard Redo Transport Security and RMAN Backup Encryption | Required | NOT-TESTED | | | | |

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
- Oracle Database Security Guide (26ai) —
  <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/> — Oracle License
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
- [`database-auditing.md`](database-auditing.md) (`DB-AUDIT`)

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
