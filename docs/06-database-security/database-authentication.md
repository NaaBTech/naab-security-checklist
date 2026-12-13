# Database Authentication Security Checklist

## Metadata

- **Checklist ID:** DB-AUTH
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

Database authentication verifies the cryptographic and identity credentials of clients—both human administrators and automated software
workloads—before establishing a database connection session. Because database systems are the definitive custodians of enterprise
data assets, compromising a database authentication credential provides direct access to high-value data stores, bypassing frontend
application security controls and business logic validations.

Historically, databases relied on simplistic, static username/password pairs stored in legacy hashing algorithms (such as MD5 or
single-iteration SHA-1) that are vulnerable to offline brute-force and dictionary attacks. A modern database authentication architecture
enforces modern cryptographic password verifiers (such as SCRAM-SHA-256 and caching_sha2_password), integrates human administrative
access with centralized enterprise identity providers (Active Directory, Kerberos, SAML/OIDC), leverages mutual TLS (mTLS) client
certificates for machine-to-machine authentication, dynamically provisions short-lived credentials via secrets vaults, and defends
connection listeners against brute-force attacks.

This checklist defines technical controls for establishing, managing, and hardening authentication mechanisms across database
management systems. It aligns with OWASP Top 10 (2025) A07:2025 (Authentication Failures), OWASP ASVS v5.0.0,
NIST SP 800-53 Rev. 5 Identification and Authentication (IA) family, and CIS Database Benchmarks.

## 2. Scope

**In scope**

- Enforcement of modern cryptographic password hashing and authentication verifier algorithms.
- Centralized enterprise identity provider integration (Active Directory, LDAP, Kerberos) for human DBAs.
- Mutual TLS (mTLS) and X.509 client certificate authentication for application workloads.
- Automated password complexity, rotation intervals, and account lockout thresholds.
- Machine credential vaulting and automated dynamic short-lived database credential generation.
- Brute-force authentication mitigation, connection rate limiting, and failed login backoff delays.
- Secure connection pool management and cross-tenant session identity preservation.

**Out of scope**

- Granular SQL object-level grants and role-based access control are governed in
- [`database-privilege-management.md`](database-privilege-management.md). Transport TLS cipher suite configuration is detailed in
- [`database-network-exposure.md`](database-network-exposure.md).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

A defense-in-depth database authentication model combines cryptographic strength with automated credential lifecycle governance:

1. **Cryptographic Password Verifiers:** Modern database engines replace raw password hashes with salted challenge-response protocols.
   PostgreSQL enforces SCRAM-SHA-256 (RFC 7677), and MySQL 8.x enforces `caching_sha2_password`, preventing password hash extraction
   from system tables from enabling credential replay.
2. **Federated and Directory Authentication:** To eliminate unmonitored local accounts, human database administrators authenticate
   via corporate Active Directory / Kerberos or cloud IAM providers. Disabling a user in corporate HR instantly terminates database access.
3. **Mutual TLS (mTLS) for Workloads:** In cloud and microservice environments, machine clients authenticate using ephemeral X.509
   client certificates issued by internal Public Key Infrastructure (PKI), eliminating static passwords from configuration files.
4. **Dynamic Secret Management:** Secret vaults (e.g., HashiCorp Vault) authenticate application pods and dynamically generate unique,
   short-lived database credentials (TTL of hours or days) that automatically expire, eliminating immortal static database passwords.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

Evaluating database authentication involves configuration inspection, credential auditing, and authentication negative testing:

- **Verifier Algorithm Auditing:** Query database user catalogs to inspect the password authentication plugin or hashing algorithm
  used by all defined accounts (confirming absence of `mysql_native_password`, `md5`, or plain text).
- **Directory Integration Review:** Review database authentication configuration files (`pg_hba.conf`, SQL Server Windows Authentication
  modes, Oracle OID/Kerberos) to confirm administrative roles require centralized directory authentication.
- **mTLS Handshake Probing:** Initiate database connections without a client certificate, or with an untrusted certificate, to confirm
  that the database server terminates the connection at the TLS handshake phase.
- **Brute-Force Lockout Testing:** Inject repeated failed login attempts from a test host to confirm that account lockout rules or
  progressive connection delays engage automatically.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-AUTH-001 Strong Password Hashing and Native Verifier Algorithms

- **Requirement:** Database engines MUST enforce modern, cryptographically robust password hashing algorithms and challenge-response
  protocols for all native accounts. In PostgreSQL, `password_encryption` MUST be set to `scram-sha-256`; legacy `md5` hashing MUST NOT
  be permitted. In MySQL 8.4+, `authentication_policy` MUST default to `caching_sha2_password` (and legacy `mysql_native_password`
  MUST remain disabled). In MariaDB, modern authentication plugins such as `ed25519`, `sha256_password`, or `unix_socket` MUST be
  enforced instead of `mysql_native_password`. In Microsoft SQL Server, Windows Authentication or SHA-512 logins MUST be enforced.
- **Security Objective:** Protect stored database credentials against offline cracking, rainbow tables, and pass-the-hash attacks if
  database backup files or system privilege tables (`mysql.user`, `pg_authid`) are compromised.
- **Risk:** Weak hashing algorithms (such as MD5 or single-pass SHA-1) can be cracked in seconds using consumer graphics hardware,
  allowing attackers who obtain database backups to recover all administrative and service account passwords.
- **Applicability:** All database instances maintaining local native password accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, connect as an administrator and execute `SHOW password_encryption;`. Confirm value is `scram-sha-256`.
  2. In PostgreSQL, query `SELECT rolname, rolpassword FROM pg_authid;` and verify all hashes start with `SCRAM-SHA-256$`.
  3. In MySQL 8.4+, execute `SHOW VARIABLES LIKE 'authentication_policy';` and verify `caching_sha2_password` (check
     `default_authentication_plugin` only on legacy MySQL 8.0); in MariaDB, inspect active plugins with
     `SELECT plugin_name, plugin_status FROM information_schema.plugins WHERE plugin_name = 'ed25519';`.
  4. In MySQL and MariaDB, query `SELECT user, plugin FROM mysql.user;` and verify no active accounts use `mysql_native_password`.
  5. In SQL Server, inspect login authentication types and confirm legacy password encryption is not permitted.
- **Expected Result:** Database uses modern, salted challenge-response hashing algorithms; legacy MD5 and SHA-1 verifiers are absent.
- **Evidence:** SQL query output transcripts showing active password encryption parameters and user plugin assignments.
- **Remediation:** Update database configuration files (e.g., `postgresql.conf` set `password_encryption = 'scram-sha-256'`), restart
  the engine, and reset existing user passwords to re-hash them using the new cryptographic verifier.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; PostgreSQL Documentation —
  <https://www.postgresql.org/docs/>; MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### DB-AUTH-002 Centralized Directory and Identity Provider Integration

- **Requirement:** Human database administrators (DBAs), developers, and support operators MUST authenticate to database platforms
  through centralized enterprise identity providers (Active Directory, Kerberos, LDAP, or cloud IAM/OIDC). Static local database
  passwords for human users MUST NOT be permitted in production environments. Centralized authentication MUST enforce enterprise
  identity policies, including multi-factor authentication (MFA), centralized password aging, and immediate credential revocation upon
  employee departure.
- **Security Objective:** Centralize identity lifecycle governance, eliminating unmanaged local database accounts and ensuring that
  departed personnel lose database access instantaneously across all environments.
- **Risk:** Managing local passwords individually across dozens of database instances leads to unrotated credentials, orphaned DBA
  accounts, shared administrative logins, and inability to enforce corporate MFA policies.
- **Applicability:** All database environments accessed by human administrators or support engineers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review database authentication configuration files (`pg_hba.conf` in PostgreSQL, `sqlnet.ora` in Oracle, SQL Server Mixed Mode).
  2. Query database user tables to identify human accounts and check whether their authentication method maps to external directories.
  3. Confirm that human users authenticate via GSSAPI/Kerberos, LDAP, or PAM rather than native local passwords.
  4. Verify that administrative connections from human workstations require corporate MFA before reaching the database.
  5. Test revoking a test user account in the central Active Directory/LDAP directory and verify immediate rejection of database logins.
- **Expected Result:** Human database access is federated through centralized enterprise directories enforcing MFA and single sign-on.
- **Evidence:** Authentication configuration files and user catalog query logs proving external directory binding for human users.
- **Remediation:** Configure database directory authentication plugins (e.g., PostgreSQL `gssapi`/`ldap` in `pg_hba.conf`, SQL Server
  Windows Authentication mode), map corporate security groups to database roles, and disable local password logins for human users.
- **References:** NIST SP 800-53 Rev. 5, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-AUTH-003 Mutual TLS (mTLS) and X.509 Client Certificate Authentication

- **Requirement:** In high-assurance environments and cloud-native microservice architectures, application-to-database connections
  MUST authenticate using mutual Transport Layer Security (mTLS) with client X.509 digital certificates. The database server MUST be
  configured to mandate client certificates, verify the certificate trust chain against an authorized internal Certificate Authority (CA),
  validate certificate expiration and revocation status (via CRL or OCSP), and map the certificate Subject Common Name (CN) or SAN
  directly to authorized database roles.
- **Security Objective:** Eliminate the transmission and storage of static database passwords by binding authentication directly to
  cryptographic key pairs managed by internal PKI.
- **Risk:** Static database passwords stored in environment variables or configuration files are susceptible to theft via log leakage,
  memory dumps, or unauthorized filesystem access.
- **Applicability:** All application workloads connecting across cloud networks or containerized environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review database TLS configuration settings to verify client certificate verification is enforced (e.g., `ssl_ca_file` and
     `clientcert=verify-full` in PostgreSQL `pg_hba.conf`).
  2. Attempt a database connection with a valid username and password but omitting the client certificate.
  3. Verify that the database server rejects the connection at the TLS handshake phase.
  4. Attempt a connection presenting a self-signed or expired client certificate and confirm immediate rejection.
  5. Connect presenting a valid, CA-signed client certificate and verify successful authentication without supplying a password.
- **Expected Result:** Database mandates valid X.509 client certificates and rejects connections without compliant certificates.
- **Evidence:** Database SSL/TLS configuration directives and connection test logs proving certificate validation enforcement.
- **Remediation:** Configure the database server to mandate mTLS (e.g., in PostgreSQL `pg_hba.conf` set
  `hostssl ... cert clientcert=verify-full`), distribute client certificates via automated PKI (e.g., cert-manager, Vault),
  and map certificate CNs to database roles.
- **References:** PostgreSQL Documentation — <https://www.postgresql.org/docs/>; MySQL Reference Manual —
  <https://dev.mysql.com/doc/refman/8.4/en/>; OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>;
  IETF RFC 9846 — <https://www.rfc-editor.org/info/rfc9846>

### DB-AUTH-004 Automated Password Length, Screening and History Policies

- **Requirement:** Where local native database passwords must be utilized (e.g., system maintenance or legacy integrations), the DBMS
  MUST enforce automated password policy validation aligned with ASVS V6.2: a minimum length (16 characters recommended for local
  database accounts; at least 15 where a second factor protects the account), rejection of common/breached passwords and of
  passwords containing the username, and a password history preventing reuse of the last 10 passwords. Arbitrary composition
  quotas (mandatory upper/lower/digit/symbol mixes) and periodic calendar-driven expiration MUST NOT be imposed — they drive
  predictable incrementing passwords; rotation is triggered by suspected compromise (ASVS v5.0.0, V6.2.5, V6.2.10; IAM-PASSWORD-003).
- **Security Objective:** Defend local database accounts against brute-force, dictionary, and password-guessing attacks.
- **Risk:** Weak or short database passwords allow attackers scanning database ports to guess credentials within hours using automated
  dictionary tools.
- **Applicability:** All local native database user accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In MySQL, verify that `validate_password` component is installed and configured (`SHOW VARIABLES LIKE 'validate_password%';`).
  2. In SQL Server, check that `CHECK_POLICY` is `ON` for all SQL logins (length/history/lockout) and that
     `CHECK_EXPIRATION` is `OFF` (no periodic calendar expiration; rotation on compromise only).
  3. In Oracle, verify that the default user profile enforces `PASSWORD_VERIFY_FUNCTION`.
  4. Attempt to create a test user with a short or common password (e.g., `Password123!`) and verify that the DBMS rejects the command.
  5. Attempt to reuse a recently used password during a password change operation and verify rejection.
- **Expected Result:** Database engine automatically rejects weak, common, or recently reused passwords.
- **Evidence:** Database password policy variable configuration extracts and SQL error logs demonstrating rejection of weak passwords.
- **Remediation:** Enable native password validation plugins (e.g., `INSTALL COMPONENT 'file://component_validate_password';` in MySQL),
  configure minimum length, breached-password screening, and history — without composition quotas or periodic expiration — and
  enforce password policy checks on all user accounts.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5,
  IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V6.2.1, V6.2.5, V6.2.9, V6.2.10 —
  <https://asvs.owasp.org/>

### DB-AUTH-005 Machine Credential Vaulting and Dynamic Secret Generation

- **Requirement:** Database credentials utilized by application workloads, microservices, and CI/CD automation MUST be managed through
  an enterprise secrets management system (e.g., HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, CyberArk). Production database
  passwords MUST NOT be hardcoded in application repositories, committed to version control, or stored in static configuration files.
  Organizations SHOULD leverage dynamic database secret engines that generate unique, temporary database credentials on-demand with
  short time-to-live (TTL) intervals (e.g., 1–24 hours) that automatically revoke upon expiration.
- **Security Objective:** Eliminate static, immortal database credentials and prevent catastrophic credential leakage from source code
  or container images.
- **Risk:** Hardcoded database credentials committed to git repositories or stored in plaintext configuration files are frequently
  leaked into developer workstations, CI/CD build logs, and third-party SaaS tools, exposing databases to unauthorized access.
- **Applicability:** All applications and automated workloads connecting to database systems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan application source code repositories and CI/CD configuration files with secret scanners (e.g., git-secrets, truffleHog).
  2. Confirm that zero database passwords or connection strings with embedded plaintext secrets are found in repositories.
  3. Inspect deployment manifests to confirm that database credentials are injected dynamically from secret managers at container startup.
  4. Where dynamic secrets are enabled, query the database user table to verify the presence of ephemeral accounts with expiration dates.
  5. Verify that expired dynamic credentials are automatically dropped by the secret manager.
- **Expected Result:** Database credentials are dynamically retrieved from vaults; static plaintext credentials are absent from code.
- **Evidence:** Automated secret-scanning clean audit reports and vault dynamic secret configuration documentation.
- **Remediation:** Deploy HashiCorp Vault Database Secrets Engine or cloud secret managers, configure application workloads to fetch
  credentials via IAM/Kubernetes service accounts, and remove all static connection credentials from code.
- **References:** OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-AUTH-006 Brute-Force Authentication Throttling and Connection Delays

- **Requirement:** Database servers and connection proxies MUST enforce brute-force mitigation controls against repeated failed
  authentication attempts. The DBMS or edge proxy MUST enforce progressive backoff connection delays, rate-limit authentication
  attempts per originating IP address, and lock accounts automatically upon reaching a configurable threshold of consecutive failed
  logins (recommended: maximum 5 failed attempts within 15 minutes, with a lockout duration of at least 30 minutes or manual administrator
  unlock).
- **Security Objective:** Neutralize automated online credential stuffing, password spraying, and dictionary attacks targeting
  database listeners.
- **Risk:** Without account lockout or connection throttling, an attacker with network access to a database port can execute millions
  of password guesses per hour until credentials are discovered.
- **Applicability:** All database instances and proxy layers exposed to network traffic.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify the configured failed login attempt threshold in the database configuration or security policy.
  2. In MySQL, verify `connection_control` plugin configuration (`SHOW VARIABLES LIKE 'connection_control%';`).
  3. In SQL Server, check that `CHECK_POLICY` is active to inherit Windows account lockout policies.
  4. Execute an automated test sending 6 consecutive failed authentication attempts against a test account.
  5. Verify that the 6th attempt is blocked, the account is locked, or progressive connection delays (e.g., multi-second delay) engage.
  6. Confirm that the failed login attempts and subsequent lockout event are recorded in database security audit logs.
- **Expected Result:** Database engine locks accounts or throttles connections upon repeated failed authentication attempts.
- **Evidence:** Automated test logs showing connection delays or account lockout errors, and database audit log entries.
- **Remediation:** Enable connection control plugins (e.g., `INSTALL PLUGIN connection_control SONAME 'connection_control.so';` in MySQL),
  configure failed attempt thresholds, and integrate with OS or proxy account lockout mechanisms.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5, AC-7
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V6.3.1 —
  <https://asvs.owasp.org/>

### DB-AUTH-007 Secure Connection Pooling and Identity Preservation

- **Requirement:** When application connection poolers (such as PgBouncer, HikariCP, or c3p0) maintain shared persistent connections to
  database servers, the pooling architecture MUST NOT share administrative credentials or permit session context leakage between
  different client transactions. When a connection is returned to the pool, the pooler or database engine MUST execute session state
  reset commands (such as `DISCARD ALL` in PostgreSQL, `sp_reset_connection` in SQL Server, or equivalent session cleanup) to clear
  temporary tables, session variables, prepared statements, and user context before the connection is reassigned.
- **Security Objective:** Prevent session contamination, state leakage, and unauthorized cross-tenant privilege inheritance across
  shared pooled database connections.
- **Risk:** Without session state reset, a connection pooled after executing privileged operations or setting tenant session variables
  can retain those elevated privileges or session data when leased to a subsequent, unprivileged transaction.
- **Applicability:** All application tiers and middleware utilizing database connection pooling.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect connection pooler configuration files (e.g., `pgbouncer.ini` or application DataSource properties).
  2. In PgBouncer, verify `pool_mode` (session vs. transaction) and confirm `server_reset_query` is set to `DISCARD ALL`.
  3. In application connection pools, verify that connection test queries and reset queries are enabled.
  4. Execute a test transaction that sets a session variable (e.g., `SET custom.tenant_id = 'tenant-123';`) and returns the connection.
  5. Acquire the same connection in a subsequent transaction and query the session variable to confirm it has been cleared.
- **Expected Result:** Pooled connections completely reset session state, variables, and temporary tables between client checkouts.
- **Evidence:** Connection pooler configuration excerpts and automated test transcripts proving session variable reset.
- **Remediation:** Configure connection poolers to execute session reset commands on connection release (e.g., set
  `server_reset_query = DISCARD ALL` in PgBouncer) or use transaction pooling modes that guarantee clean session boundaries.
- **References:** PostgreSQL Documentation — <https://www.postgresql.org/docs/>; OWASP ASVS v5.0.0,
  V8.3.1, V7.1.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SC-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-AUTH-001 | Strong Password Hashing and Native Verifier Algorithms | Required | NOT-TESTED | | | | |
| DB-AUTH-002 | Centralized Directory and Identity Provider Integration | Required | NOT-TESTED | | | | |
| DB-AUTH-003 | Mutual TLS (mTLS) and X.509 Client Certificate Authentication | Recommended | NOT-TESTED | | | | |
| DB-AUTH-004 | Automated Password Length, Screening and History Policies | Required | NOT-TESTED | | | | |
| DB-AUTH-005 | Machine Credential Vaulting and Dynamic Secret Generation | Recommended | NOT-TESTED | | | | |
| DB-AUTH-006 | Brute-Force Authentication Throttling and Connection Delays | Required | NOT-TESTED | | | | |
| DB-AUTH-007 | Secure Connection Pooling and Identity Preservation | Required | NOT-TESTED | | | | |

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
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- IETF TLS 1.3 (RFC 9846) — <https://www.rfc-editor.org/info/rfc9846> — IETF-TRUST-LEGAL

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
