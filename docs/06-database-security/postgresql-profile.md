# PostgreSQL Database Security Hardening Profile

## Metadata

- **Checklist ID:** DB-PGSQL
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** PostgreSQL database servers and clusters (on-premises and cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and implementation procedures for PostgreSQL database
server clusters across all supported versions under the PostgreSQL Global Development Group (PGDG) 5-year lifecycle policy
(PostgreSQL 19, 18, 17, 16, and 15). PostgreSQL is renowned for its advanced extensibility, SQL standards compliance, and robust
security features; however, default installations often permit permissive schema grants, unencrypted client negotiations, legacy password
verifiers, and untrusted procedural languages.
This profile establishes the baseline configuration for securing PostgreSQL database clusters (`postgres`), covering `scram-sha-256`
authentication enforcement, `pg_hba.conf` host-based access control, mandatory TLS with client certificate verification, comprehensive
auditing via `pgaudit`, public schema grant isolation, untrusted extension restrictions, and physical/logical streaming replication wire
encryption.

## 2. Scope

**In scope**

- PostgreSQL 19, 18, 17, 16, and 15 server deployments across Linux and containerized environments.
- Password hashing verifier configuration and migration from legacy `md5` to `scram-sha-256`.
- Host-based authentication rules in `pg_hba.conf` and TCP socket listener binding in `postgresql.conf`.
- Mandatory TLS transport configuration and client certificate validation (`clientcert=verify-full`).
- PostgreSQL audit extension (`pgaudit`) installation, parameterization, and log routing.
- Revocation of default `PUBLIC` schema create grants and fixed `search_path` enforcement for `SECURITY DEFINER` functions.
- Extension governance and elimination of untrusted procedural languages (`plpythonu`, `plperlu`).
- Physical streaming replication and logical replication slot transport security.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Supported Version Classification (Source Verified: 2026-11-20)

| Release Track | Version | Status | Lifecycle Notes |
|---|---|---|---|
| Current Supported | PostgreSQL 19 | Active | GA late 2026; Supported to November 2031. Modern connection & security defaults. |
| Current Supported | PostgreSQL 18 | Active | GA September 2025; Supported to November 2030. Enhanced OAuth/SASL integration. |
| Current Supported | PostgreSQL 17 | Active | GA September 2024; Supported to November 2029. Query optimization & TLS logging. |
| Current Supported | PostgreSQL 16 | Active | GA September 2023; Supported to November 2028. Logical replication origin control. |
| Current Supported | PostgreSQL 15 | Active | GA October 2022; Supported to November 2027. Removed default public schema CREATE. |
| Previous / Retiring | PostgreSQL 14 | Retiring | EOL November 2026. Final maintenance release; migration to 15+ mandatory. |
| Legacy / EOL | PostgreSQL 10–13 | End-of-Life | Obsolete (PG13 EOL Nov 2025). Lacks modern SCRAM defaults and schema protections. |

*Out of Scope:* General database configuration hardening is detailed in `database-configuration-hardening.md`.
SQL injection prevention in stored routines is covered in `sql-injection-protection.md`.

Hardening PostgreSQL requires addressing its distinct authentication, authorization, and version-specific transitions:

1. **SCRAM-SHA-256 Authentication:** PostgreSQL introduced RFC 5802 SCRAM-SHA-256 authentication, which uses PBKDF2 with SHA-256
   and cryptographically binds client and server nonces. Legacy `md5` authentication uses a weak algorithm susceptible to offline
   hash cracking and pass-the-hash attacks, and is completely deprecated in modern releases.
2. **The pg_hba.conf Firewall:** PostgreSQL relies on `pg_hba.conf` as a declarative, top-down host-based access control firewall.
   Rules must use `hostssl` records exclusively for TCP connections, mandate `scram-sha-256` or `cert` authentication methods, and
   restrict client CIDR ranges.
3. **Public Schema Isolation:** Prior to PostgreSQL 15, the `public` schema permitted all database users (`PUBLIC`) to create objects,
   leading to trojan table creation and search-path hijacking attacks. While PostgreSQL 15+ removes this default privilege, databases
   migrated from older versions or legacy templates require explicit `REVOKE CREATE ON SCHEMA public FROM PUBLIC;`.
4. **The pgaudit Extension:** Core PostgreSQL lacks granular audit logging. The official `pgaudit` extension provides structured session
   and object audit records, logging DDL, role modifications, and read/write operations with full session context.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** PostgreSQL catalog and parameter inspection privileges (`pg_read_all_settings`,
  `pg_read_all_stats`, or `SUPERUSER` where catalog views such as `pg_authid` require it).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on target PostgreSQL clusters (`SUPERUSER` role, e.g., `postgres`).
- Access to cluster configuration files (`postgresql.conf`, `pg_hba.conf`, `pg_ident.conf`).
- Command-line diagnostic access via `psql` utility.
- Inspection of active server parameters via `SHOW` queries and `pg_settings` catalog views.
- Inspection of the PostgreSQL data directory file system permissions on the host operating system.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as unencrypted-connection or rejected-IP probes) MUST run
  exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-PGSQL-001 Native Password Authentication and scram-sha-256 Enforcement

- **Requirement:** PostgreSQL database clusters MUST enforce `scram-sha-256` as the mandatory password hashing algorithm for all user
  roles. The server configuration parameter `password_encryption` MUST be set to `scram-sha-256` in `postgresql.conf`. Legacy and weak
  password encryption methods (specifically `md5` and `plaintext`) MUST be prohibited across all role definitions and `pg_hba.conf` rules.
  All existing role passwords hashed with MD5 MUST be rotated and upgraded to SCRAM-SHA-256 verifiers.
- **Security Objective:** Protect user password credentials using salted, iterated PBKDF2 with HMAC-SHA-256, preventing offline
  credential cracking and pass-the-hash attacks.
- **Risk:** MD5 password hashes are vulnerable to collision attacks, precomputed rainbow tables, and rapid GPU-assisted brute-forcing
  if `pg_authid` catalog contents are exposed.
- **Applicability:** All PostgreSQL user roles and authentication rules.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, check active server setting: `SHOW password_encryption;` and confirm `scram-sha-256`.
  2. Query `pg_authid` to inspect role password verifiers:
     `SELECT rolname, rolpassword FROM pg_authid WHERE rolpassword NOT LIKE 'SCRAM-SHA-256$%' AND rolpassword IS NOT NULL;`.
  3. Verify that zero active roles return MD5 or plaintext verifiers.
  4. Inspect `pg_hba.conf`; confirm that the authentication method column specifies `scram-sha-256` (or `cert` / `gss`) and contains
     zero occurrences of `md5` or `trust`.
- **Expected Result:** `password_encryption` is `scram-sha-256`; all password hashes begin with `SCRAM-SHA-256$`;
  `pg_hba.conf` requires SCRAM.
- **Evidence:** Query output from `pg_authid` and `pg_hba.conf` authentication rule listings.
- **Remediation:** Set `password_encryption = scram-sha-256` in `postgresql.conf`, execute `ALTER ROLE <username> PASSWORD 'new_pwd';`
  for all users, and update `pg_hba.conf` methods to `scram-sha-256`.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-53 Rev. 5, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### DB-PGSQL-002 Host-Based Access Control and pg_hba.conf Security Architecture

- **Requirement:** PostgreSQL clusters MUST configure `pg_hba.conf` following the principle of least privilege. Inbound network
  connections MUST be restricted to explicit, minimal client CIDR blocks. Permissive network wildcards (`0.0.0.0/0` or `all`) MUST NOT
  be combined with unauthenticated methods (`trust`) or weak methods (`password`). Local administrative connections MUST be restricted
  to local domain sockets using `peer` authentication. Remote superuser connections (`postgres`) MUST be prohibited or restricted to
  dedicated administrative bastion IP addresses.
- **Security Objective:** Provide strict perimeter network authorization at the database daemon layer, ensuring only authorized host
  IPs can attempt authentication.
- **Risk:** Overly broad `pg_hba.conf` rules (e.g., `host all all 0.0.0.0/0 md5`) expose database listeners to brute-force attacks and
  exploit attempts from untrusted networks.
- **Applicability:** All PostgreSQL cluster deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `pg_hba.conf` directly or query `SELECT * FROM pg_hba_file_rules;`.
  2. Verify that zero rules specify `trust` or `password` as the authentication method for TCP connections.
  3. Confirm that all remote connection rules specify specific internal subnet CIDRs (e.g., `10.10.2.0/24`) rather than `0.0.0.0/0`.
  4. Verify that local connections specify `peer` authentication for the `postgres` system account.
  5. Attempt a connection from an unlisted test IP address; confirm immediate rejection with a "no pg_hba.conf entry" error.
- **Expected Result:** `pg_hba.conf` enforces granular CIDR restrictions; `trust` and `password` methods are absent.
- **Evidence:** Output from `SELECT * FROM pg_hba_file_rules;` and connection rejection test transcripts.
- **Remediation:** Remove wildcard CIDR rules from `pg_hba.conf`, replace `md5` with `scram-sha-256`, and enforce `peer` for local socket
  administrative access.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-53 Rev. 5, AC-3, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-PGSQL-003 Mandatory TLS Wire Encryption and Client Certificate Verification

- **Requirement:** PostgreSQL clusters MUST enforce TLS encryption for all client-server network connections by configuring `ssl = on`
  in `postgresql.conf` and declaring `hostssl` record types exclusively in `pg_hba.conf`. Plaintext TCP connection rules (`host` records
  without SSL enforcement) MUST be removed. The cluster MUST configure `ssl_min_protocol_version = 'TLSv1.2'` (or `'TLSv1.3'`) and
  restrict cipher suites to forward-secret AEAD ciphers (`ssl_ciphers`). For high-assurance environments, `clientcert=verify-full`
  MUST be enforced to mandate mutual TLS (mTLS).
- **Security Objective:** Eliminate cleartext transmission of queries, transaction data, and authentication tokens across network channels.
- **Risk:** Plaintext connections allow network-adjacent attackers to sniff SQL queries and credentials or perform man-in-the-middle
  manipulation on database sessions.
- **Applicability:** All PostgreSQL cluster network endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, check active SSL configuration: `SHOW ssl;` and confirm `on`.
  2. Check protocol versions: `SHOW ssl_min_protocol_version;` and confirm `TLSv1.2` or `TLSv1.3`.
  3. Inspect `pg_hba.conf` (or query `pg_hba_file_rules`); verify that all remote TCP records use the `hostssl` type.
  4. Attempt an unencrypted connection using `psql "sslmode=disable"`; verify immediate connection rejection.
  5. Query active SSL sessions: `SELECT pid, ssl, version, cipher, client_addr FROM pg_stat_ssl;` and confirm 100% of sessions use TLS.
- **Expected Result:** `ssl = on`; all TCP connections use `hostssl`; non-SSL connections are rejected; TLS 1.2+ is enforced.
- **Evidence:** Server settings query outputs, `pg_stat_ssl` inspection results, and blocked plaintext connection transcripts.
- **Remediation:** Configure `ssl = on`, `ssl_cert_file`, `ssl_key_file`, and `ssl_min_protocol_version = 'TLSv1.2'` in `postgresql.conf`,
  and convert all `host` lines to `hostssl` in `pg_hba.conf`.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1 — <https://asvs.owasp.org/>

### DB-PGSQL-004 Enterprise Auditing via pgaudit Extension

- **Requirement:** Production PostgreSQL clusters MUST install, configure, and enable the official PostgreSQL Audit extension
  (`pgaudit`). The extension MUST be loaded via `shared_preload_libraries` in `postgresql.conf`. The audit logging mask
  `pgaudit.log` MUST be configured to capture at least `ddl`, `role`, and `write` event classes. Auditing MUST capture statement
  execution time, database user, client IP address, and complete SQL statement text. Audit logs MUST be formatted for automated ingestion
  by central SIEM systems.
- **Security Objective:** Provide forensic attribution and compliance audit trails for all database schema alterations, permission grants,
  and sensitive administrative actions.
- **Risk:** Built-in PostgreSQL logging does not provide structured, tamper-evident auditing of administrative actions, leaving security
  teams unable to determine who created, altered, or deleted critical database objects.
- **Applicability:** All production and staging PostgreSQL database clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `postgresql.conf` for `shared_preload_libraries` and confirm `pgaudit` is included.
  2. In PostgreSQL, check active pgaudit settings: `SHOW pgaudit.log;` and confirm it includes `ddl, role, write` (or `all`).
  3. Verify extension installation: `SELECT extname, extversion FROM pg_extension WHERE extname = 'pgaudit';`.
  4. Execute a test DDL sequence: `CREATE TABLE audit_verify (id int); DROP TABLE audit_verify;`.
  5. Inspect the PostgreSQL server log; confirm that structured `AUDIT: SESSION` entries were recorded containing user, client IP,
     statement text, and timestamp.
- **Expected Result:** `pgaudit` is loaded at startup, capturing DDL, role, and write operations in structured server logs.
- **Evidence:** `pg_extension` query output, `pgaudit.log` setting inspection, and sample audit log extract.
- **Remediation:** Add `pgaudit` to `shared_preload_libraries` in `postgresql.conf`, set `pgaudit.log = 'ddl, role, write'`, restart
  PostgreSQL, and execute `CREATE EXTENSION pgaudit;`.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1, V16.3.1 — <https://asvs.owasp.org/>

### DB-PGSQL-005 Public Schema Grant Isolation and Search Path Hijacking Prevention

- **Requirement:** PostgreSQL databases MUST revoke default `CREATE` privileges on the `public` schema from `PUBLIC` by executing
  `REVOKE CREATE ON SCHEMA public FROM PUBLIC;`. Applications MUST deploy schemas under dedicated, named application schemas owned by
  the application role. Furthermore, all functions and procedures executing with elevated owner privileges (`SECURITY DEFINER`) MUST
  explicitly configure a fixed, secure search path (`SET search_path = pg_catalog, pg_temp`) to eliminate search-path hijacking attacks.
- **Security Objective:** Prevent unprivileged users from injecting malicious functions, operators, or trojan tables into the shared
  public schema, and prevent privilege escalation via hijacked function search paths.
- **Risk:** If `PUBLIC` can create objects in `public`, an unprivileged user can create an object shadowing a system function or table,
  tricking administrative scripts or `SECURITY DEFINER` functions into executing malicious code with superuser privileges.
- **Applicability:** All PostgreSQL databases (versions 15 and earlier specifically; verified in versions 16 and 17).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect permissions on the public schema:
     `SELECT nspname, has_schema_privilege('public', 'public', 'CREATE') FROM pg_namespace WHERE nspname = 'public';`.
  2. Verify that `has_schema_privilege` returns `false`.
  3. Query `pg_proc` for `SECURITY DEFINER` functions:
     `SELECT proname, proconfig FROM pg_proc WHERE prosecdef = true;`.
  4. Confirm that all `SECURITY DEFINER` functions have `search_path` explicitly defined in `proconfig`
     (e.g., `search_path=pg_catalog, pg_temp`).
  5. Attempt to create a table in the public schema as an unprivileged application user; verify permission denied.
- **Expected Result:** `PUBLIC` cannot create objects in `public`; `SECURITY DEFINER` functions enforce secure search paths.
- **Evidence:** Query results from `pg_namespace` and `pg_proc`.
- **Remediation:** Execute `REVOKE CREATE ON SCHEMA public FROM PUBLIC;` on all databases, and add `SET search_path = pg_catalog, pg_temp`
  to all `SECURITY DEFINER` function definitions.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-53 Rev. 5, AC-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-PGSQL-006 Untrusted Procedural Language and Extension Sandboxing

- **Requirement:** PostgreSQL databases MUST NOT install or permit untrusted procedural languages (such as `plpythonu`, `plperlu`,
  or `pltclu`). Only trusted, sandboxed languages (`plpgsql`, `sql`) MUST be available for user routine authoring. Furthermore, the
  installation of compiled binary extensions (`CREATE EXTENSION`) MUST be restricted exclusively to superusers, and third-party extension
  libraries MUST reside in certified, read-only operating system directories.
- **Security Objective:** Prevent users or SQL injection payloads from executing arbitrary operating system commands, accessing local
  files, or making raw network connections via untrusted language interpreters.
- **Risk:** Untrusted languages (`plpythonu`, `plperlu`) allow any user with function creation privileges to execute Python or Perl code
  directly in the database process with the full operating system privileges of the `postgres` system account.
- **Applicability:** All PostgreSQL database instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, query `pg_language` for untrusted languages:
     `SELECT lanname, lanpltrusted FROM pg_language WHERE NOT lanpltrusted;`.
  2. Confirm that zero untrusted languages (e.g., `plpythonu`, `plperlu`, `C`) are available for unprivileged execution.
  3. Verify that non-superusers cannot create C-language functions or install extensions:
     `SELECT rolname, rolsuper FROM pg_roles WHERE rolsuper = false;` is only the
     starting point — extension installation rights follow the extension control
     file, not a single database privilege: `CREATE EXTENSION` requires superuser
     unless the extension is marked `trusted` in its control file, in which case
     the database owner may install it. Confirm which extensions are trusted
     (`SELECT name, trusted FROM pg_available_extensions;`), that no untrusted
     language or C extension is installable by non-superusers beyond the approved
     list, and that this matches policy.
  4. Inspect the PostgreSQL `pkglibdir` on the host OS; verify permissions prevent non-root writing.
- **Expected Result:** Untrusted procedural languages are absent; C and untrusted extension creation is
  restricted to superusers, and only policy-approved trusted extensions are installable by database owners.
- **Evidence:** Query results from `pg_language` and host directory permission listings.
- **Remediation:** Drop untrusted languages (`DROP LANGUAGE IF EXISTS plpythonu CASCADE;`), restrict C and
  untrusted extension installation to superusers, and audit `pg_available_extensions` to remove or un-trust
  any unapproved trusted extensions.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-53 Rev. 5, CM-7, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-PGSQL-007 Physical and Logical Streaming Replication Transport Security

- **Requirement:** PostgreSQL physical streaming replication links and logical replication subscriptions MUST enforce TLS transport
  security with strict certificate validation (`sslmode=verify-full`). Standby nodes MUST configure `primary_conninfo` with
  `sslmode=verify-full` and dedicated replication certificates (`sslcert`, `sslkey`). Dedicated replication roles (`rolreplication = true`)
  possessing zero superuser privileges MUST be used for replication connections. Replication slot disk consumption MUST be bounded via
  `max_slot_wal_keep_size`.
- **Security Objective:** Guarantee the confidentiality and integrity of replicated transactions, prevent rogue standby enrollment,
  and protect primary disk availability against stalled replication slots.
- **Risk:** Plaintext replication allows internal attackers to mirror all committed transactions, while unconstrained replication slots
  can fill the primary disk to 100% and take down the entire database cluster.
- **Applicability:** All PostgreSQL streaming replication and logical replication topologies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On standby nodes, inspect `primary_conninfo` in `postgresql.conf` (or `postgresql.auto.conf`); confirm `sslmode=verify-full`.
  2. Query `pg_roles` for the replication user: `SELECT rolname, rolsuper, rolreplication FROM pg_roles WHERE rolreplication = true;`.
     Confirm `rolsuper = false`.
  3. Inspect `max_slot_wal_keep_size` in `postgresql.conf`; confirm it is set to a finite bound (e.g., `50GB`).
  4. Query `pg_stat_replication` on the primary; confirm active standby sessions report `ssl = true` and `sync_state`.
- **Expected Result:** Replication connections enforce TLS `verify-full` using dedicated replication users; slots have size bounds.
- **Evidence:** Replication configuration settings, `pg_roles` query output, and `pg_stat_replication` inspection records.
- **Remediation:** Configure `sslmode=verify-full` in `primary_conninfo`, set `max_slot_wal_keep_size = '50GB'` in `postgresql.conf`,
  and revoke superuser rights from replication accounts.
- **References:** CIS Benchmarks: PostgreSQL Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  PostgreSQL Documentation — <https://www.postgresql.org/docs/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, CP-9, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-PGSQL-001 | Native Password Authentication and scram-sha-256 Enforcement | Required | NOT-TESTED | | | | |
| DB-PGSQL-002 | Host-Based Access Control and pg_hba.conf Security Architecture | Required | NOT-TESTED | | | | |
| DB-PGSQL-003 | Mandatory TLS Wire Encryption and Client Certificate Verification | Required | NOT-TESTED | | | | |
| DB-PGSQL-004 | Enterprise Auditing via pgaudit Extension | Required | NOT-TESTED | | | | |
| DB-PGSQL-005 | Public Schema Grant Isolation and Search Path Hijacking Prevention | Required | NOT-TESTED | | | | |
| DB-PGSQL-006 | Untrusted Procedural Language and Extension Sandboxing | Required | NOT-TESTED | | | | |
| DB-PGSQL-007 | Physical and Logical Streaming Replication Transport Security | Required | NOT-TESTED | | | | |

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
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-52 Guidelines for TLS Implementations (Rev. 2, under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final> —
  US-GOV-PUBLIC-DOMAIN

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-authentication.md](database-authentication.md) (`DB-AUTH`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [encryption-at-rest.md](encryption-at-rest.md) (`DB-ENCREST`)
- [encryption-in-transit.md](encryption-in-transit.md) (`DB-ENCTRANSIT`)

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
