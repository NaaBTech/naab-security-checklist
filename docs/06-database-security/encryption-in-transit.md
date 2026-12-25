# Database Encryption in Transit Security Checklist

## Metadata

- **Checklist ID:** DB-ENCTRANSIT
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

Database wire protocols transmit highly sensitive SQL queries, query execution plans, schema structures, and returned business
records across internal networks. Without cryptographic protection, network eavesdroppers, rogue virtual network taps, or compromised
intermediate hops can intercept plaintext credentials and exfiltrate database records.
This checklist provides verifiable technical requirements for enforcing transport layer security across all database network channels,
mandating modern TLS protocol versions, hardened cipher suites, strict server certificate validation, mutual TLS (mTLS) client
authentication, encrypted inter-node replication, and automated certificate lifecycle management.

## 2. Scope

**In scope**

- Mandatory TLS configuration for all application-to-database connections.
- Hardening of database daemon TLS protocol versions (TLS 1.3 and TLS 1.2) and cipher suites.
- Client-side truststore validation, certificate authority (CA) chain verification, and hostname validation.
- Mutual TLS (mTLS) client certificate authentication for application tiers and microservices.
- High-availability cluster replication, synchronization streams, and inter-node gossip channel encryption.
- Administrative consoles, CLI utilities, and monitoring agent connection encryption.
- Automated certificate monitoring, expiration alerting, and zero-downtime rotation.

**Out of scope**

- Storage volume and tablespace encryption at rest is detailed in [`encryption-at-rest.md`](encryption-at-rest.md).
- Network-layer firewall baseline rules are governed in Domain 02 (`NET-FW` and `NET-TLS`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing database communications requires end-to-end cryptographic integrity across all network pathways:

1. **Mandatory vs. Opportunistic Encryption:** Legacy database protocols often default to opportunistic TLS (e.g., PostgreSQL `ssl=prefer`
   or MySQL `ssl_mode=PREFERRED`), permitting unencrypted fallback if a Man-in-the-Middle (MitM) attacker strips TLS negotiation flags.
   Production database architectures must mandate strict enforcement (e.g., `ssl=require`, `sslmode=verify-full`, or `ForceEncryption=YES`).
2. **Strict Certificate Chain Verification:** Enforcing TLS without client-side certificate validation leaves database connections
   vulnerable to active interception with self-signed rogue certificates. Clients must validate the server certificate against a trusted
   internal PKI root and verify that the Subject Alternative Name (SAN) matches the database host FQDN.
3. **Mutual TLS (mTLS) Authentication:** In zero-trust networks, mTLS pairs transport encryption with cryptographic identity
   verification, requiring client applications to present an X.509 certificate issued by an approved internal CA, eliminating
   reliance on static passwords.
4. **Cluster Inter-Node Security:** High-availability database clusters (such as PostgreSQL streaming replication, MySQL Group Replication,
   MongoDB replica sets, and Cassandra node gossip) exchange data across dedicated inter-node channels that must be encrypted with mTLS.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Network access to database listener ports from authorized client network segments.
- Command-line diagnostic utilities (`openssl s_client`, `nmap --script ssl-enum-ciphers`, database native CLIs).
- Administrative access to database configuration files (`postgresql.conf`, `my.cnf`, `mongod.conf`, SQL Server Configuration Manager).
- Client application connection string configuration files or environment manifests.
- Internal PKI certificate authority roots and validity inspection tools.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-ENCTRANSIT-001 Mandatory TLS Encryption for Client-Server Database Connections

- **Requirement:** Database engines MUST enforce mandatory Transport Layer Security (TLS) for all incoming client-server network
  connections. Database configurations MUST reject non-TLS connection attempts unconditionally; opportunistic TLS negotiation that
  permits unencrypted fallback (`ssl_mode=PREFERRED` or `ssl=prefer`) MUST be disabled.
- **Security Objective:** Guarantee that all application queries, authentication credentials, and returned datasets are encrypted on the
  wire, eliminating plaintext transmission across internal networks.
- **Risk:** Opportunistic encryption permits Man-in-the-Middle (MitM) attackers to perform SSL-stripping attacks, downgrading connections
  to cleartext and intercepting database passwords and sensitive business data.
- **Applicability:** All relational and NoSQL database daemons accepting network connections.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Attempt a plaintext TCP connection using a database client configured with SSL disabled (e.g., `psql "sslmode=disable"`,
     `mysql --ssl-mode=DISABLED`, or `sqlcmd` without `-N` / go-sqlcmd `-N disable`).
  2. Verify that the database daemon immediately terminates the connection with an SSL requirement error.
  3. Inspect database configuration files: in PostgreSQL verify `ssl = on` and `pg_hba.conf` uses `hostssl` records exclusively;
     in MySQL verify `require_secure_transport = ON`; in SQL Server check `ForceEncryption = Yes`; in MongoDB check
     `net.tls.mode: requireTLS`.
  4. Review active database connection metadata (e.g., `SELECT ssl, cipher FROM pg_stat_ssl;` or `SHOW STATUS LIKE 'Ssl_cipher';`).
- **Expected Result:** Plaintext connection attempts are rejected; all active connections utilize TLS encryption.
- **Evidence:** Terminal output showing rejected non-TLS connection attempt, database configuration parameters, and SSL session queries.
- **Remediation:** Set `require_secure_transport = ON` in MySQL, `ssl = on` and `hostssl` in PostgreSQL, `ForceEncryption = Yes` in
  SQL Server Configuration Manager, and `net.tls.mode: requireTLS` in MongoDB.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1, V12.3.1 — <https://asvs.owasp.org/>

### DB-ENCTRANSIT-002 TLS Protocol Version and Cipher Suite Hardening

- **Requirement:** Database servers MUST enforce TLS protocol version 1.3 or TLS 1.2 as the minimum acceptable transport layer security
  version. Legacy protocol versions (SSLv2, SSLv3, TLS 1.0, and TLS 1.1) MUST be disabled. Database cipher suites MUST be restricted to
  forward-secret (PFS) ciphers utilizing ECDHE key exchange paired with AES-GCM or ChaCha20-Poly1305 authenticated symmetric encryption.
  Insecure ciphers (RC4, 3DES, CBC-mode ciphers with known padding weaknesses, static RSA key exchange) MUST be disabled.
- **Security Objective:** Protect database traffic against cryptographic downgrade attacks, eavesdropping, and retrospective decryption
  via long-term private key compromise.
- **Risk:** Outdated TLS protocols and weak cipher suites are susceptible to known cryptographic attacks (e.g., POODLE, BEAST, Sweet32)
  and lack forward secrecy, allowing past captured traffic to be decrypted if server keys are compromised.
- **Applicability:** All database listener sockets configured with TLS.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan database listener port using `nmap --script ssl-enum-ciphers -p <port> <database-host>` or `sslscan <database-host>:<port>`.
  2. Verify that TLS 1.0 and TLS 1.1 are reported as disabled/rejected.
  3. Verify that only TLS 1.2 and TLS 1.3 protocols are accepted.
  4. Confirm that all offered cipher suites utilize ECDHE key exchange and AEAD encryption (e.g., `TLS_AES_256_GCM_SHA384`,
     `ECDHE-RSA-AES256-GCM-SHA384`).
  5. Confirm that CBC-mode, 3DES, and static RSA ciphers are absent from the accepted cipher list.
- **Expected Result:** Database server negotiates only TLS 1.2 or TLS 1.3 with forward-secret AEAD cipher suites.
- **Evidence:** `nmap` or `sslscan` execution transcripts and database cipher configuration settings.
- **Remediation:** Configure `ssl_min_protocol_version = 'TLSv1.2'` and modern `ssl_ciphers` in `postgresql.conf`; configure
  `tls_version = 'TLSv1.2,TLSv1.3'` and `tls_ciphersuites` in MySQL `my.cnf`.
- **References:** RFC 9846 — <https://www.rfc-editor.org/info/rfc9846>;
  RFC 9846 — <https://www.rfc-editor.org/info/rfc9846>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-131A Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V12.1.1, V12.1.2 — <https://asvs.owasp.org/>

### DB-ENCTRANSIT-003 Server Certificate Verification and Hostname Validation

- **Requirement:** Database client applications, microservices, connection pools, and administrative tools MUST validate the database
  server X.509 certificate against an approved internal Certificate Authority (CA) bundle. Clients MUST enforce hostname validation
  (Subject Alternative Name verification) to confirm the server certificate matches the target Fully Qualified Domain Name (FQDN).
  Client configurations that disable certificate validation (`TrustServerCertificate=True`, `sslmode=require` without CA verification,
  or `checkServerIdentity: false`) MUST NOT be permitted in production environments.
- **Security Objective:** Eliminate vulnerability to Man-in-the-Middle (MitM) attacks by ensuring database clients authenticate the
  genuine identity of the database host before transmitting authentication credentials.
- **Risk:** Disabling certificate verification allows any network-adjacent attacker or rogue proxy to present a self-signed or forged
  certificate, intercepting credentials and queries in cleartext.
- **Applicability:** All application connection strings, ORM configurations, and database client drivers connecting to production databases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application connection strings, secrets vaults, and environment variables across application deployment manifests.
  2. In PostgreSQL clients, verify `sslmode=verify-full` is specified alongside `sslrootcert=/path/to/root.crt`.
  3. In MySQL clients, verify `ssl-mode=VERIFY_IDENTITY` and `--ssl-ca` are configured.
  4. In Microsoft SQL Server connection strings, verify `Encrypt=True` and `TrustServerCertificate=False`.
  5. Verify that certificates deployed on database listeners contain valid DNS Subject Alternative Names (SANs) matching the internal FQDN.
- **Expected Result:** Database clients enforce full certificate validation and SAN hostname verification; insecure trust
  settings are absent.
- **Evidence:** Application configuration files, environment variable audits, and client driver connection string excerpts.
- **Remediation:** Update application connection strings to enforce `sslmode=verify-full` or equivalent, distribute internal PKI root CA
  certificates to application containers, and issue server certificates with proper DNS SAN attributes.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V12.3.2, V12.3.4 — <https://asvs.owasp.org/>

### DB-ENCTRANSIT-004 Mutual TLS (mTLS) Client Certificate Authentication

- **Requirement:** Database systems processing high-assurance, multi-tenant, or regulated data SHOULD enforce Mutual TLS (mTLS) client
  certificate verification for all service-to-database connections. The database daemon MUST require client applications to present an
  X.509 client certificate signed by an authorized enterprise CA, verifying certificate validity, path trust, and revocation status
  prior to session establishment. Client certificate identity (Common Name or SAN) SHOULD be mapped directly to database user roles.
- **Security Objective:** Enforce cryptographic, passwordless client authentication that eliminates static credential exposure and
  guarantees mutual trust between application nodes and database clusters.
- **Risk:** Relying solely on username/password authentication leaves databases exposed to credential theft via application source code
  leaks, memory dumping, or brute-force attacks across compromised internal networks.
- **Applicability:** Critical and sensitive databases operating in zero-trust network architectures.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database configuration for client certificate verification settings (e.g., PostgreSQL `pg_hba.conf` with
     `clientcert=verify-full`, MySQL `require_secure_transport = ON` and `REQUIRE X509`, MongoDB
     `net.tls.allowConnectionsWithoutCertificates: false`).
  2. Attempt a connection to the database presenting valid server TLS trust but without providing a client certificate; verify connection
     is rejected.
  3. Attempt a connection presenting a client certificate signed by an untrusted or self-signed CA; verify rejection.
  4. Connect presenting a valid, CA-signed client certificate; verify successful authentication and correct role mapping.
- **Expected Result:** Database requires and validates client certificates; connections without authorized client certificates fail.
- **Evidence:** Database configuration excerpts (`pg_hba.conf`, `my.cnf`), client certificate verification logs, and test
  session transcripts.
- **Remediation:** Deploy internal PKI client certificates to application workloads, configure database daemons with CA trust anchors,
  and enforce `clientcert=verify-full` or `REQUIRE X509` in user grant statements.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, IA-2, IA-5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V12.1.3 — <https://asvs.owasp.org/>

### DB-ENCTRANSIT-005 Cluster Replication and Inter-Node Wire Encryption

- **Requirement:** All inter-node network communications within high-availability (HA) database clusters, read-replica synchronization
  streams, disaster recovery data feeds, and distributed database cluster gossip protocols MUST be encrypted using TLS 1.3 or TLS 1.2
  with mutual authentication. Cluster replication streams MUST NOT traverse internal networks in plaintext.
- **Security Objective:** Prevent data interception, tampering, or malicious node injection across distributed database cluster nodes
  and replica synchronization links.
- **Risk:** Plaintext replication streams transmit every write, update, and deletion across the network, enabling passive network
  sniffers to mirror the entire database and allowing active attackers to inject rogue cluster nodes.
- **Applicability:** All clustered, distributed, or replicated database architectures (PostgreSQL streaming replication, MySQL Group
  Replication, MongoDB replica sets, Cassandra, CockroachDB).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect replication configuration files: in PostgreSQL check `primary_conninfo` for `sslmode=verify-full`; in MySQL check
     `group_replication_ssl_mode = REQUIRED` and `master_ssl = 1`; in MongoDB inspect `net.tls.clusterFile`.
  2. Capture packet headers on the replication interface using `tcpdump` or `tshark` during active write workloads.
  3. Verify that traffic on replication ports contains TLS Application Data records (`0x1703`) and zero plaintext SQL/BSON payloads.
  4. Attempt to join a simulated unauthorized replica node without the cluster TLS certificate; verify the cluster rejects the node.
- **Expected Result:** All inter-node and replication traffic is encrypted with TLS; unauthorized replica registration is rejected.
- **Evidence:** Replication configuration files, packet capture analysis demonstrating TLS encapsulation, and cluster membership audit logs.
- **Remediation:** Configure TLS and mTLS certificates for all replication channels (e.g., `sslmode=verify-full` in `recovery.conf` or
  `primary_conninfo`, `group_replication_ssl_mode = REQUIRED` in MySQL).
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V12.3.5 — <https://asvs.owasp.org/>

### DB-ENCTRANSIT-006 Database Administrative and Monitoring Tool TLS Enforcement

- **Requirement:** Database administrative GUI clients (pgAdmin, MySQL Workbench, SQL Server Management Studio, DBeaver), command-line
  interfaces (`psql`, `mysql`, `sqlcmd`, `mongosh`), Database Activity Monitoring (DAM) agents, and APM performance monitoring probes
  MUST connect to database servers exclusively over encrypted TLS sessions with certificate validation. Unencrypted administrative sessions
  and fallback flags in DBA tool profiles MUST be strictly prohibited.
- **Security Objective:** Ensure that administrative credentials, schema alterations, and diagnostic query traces executed by DBAs and
  automated monitoring tools cannot be intercepted on administrative network segments.
- **Risk:** Administrative sessions execute high-privilege operations (`CREATE USER`, `DROP TABLE`, bulk exports); intercepting an
  unencrypted administrative session exposes full database superuser control to network eavesdroppers.
- **Applicability:** All administrative workstations, jump hosts, bastions, and monitoring agent daemons.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review saved connection profiles in administrative tools (pgAdmin, DBeaver, MySQL Workbench) used by the database engineering team.
  2. Confirm that SSL/TLS is set to "Require" or "Verify Full" and points to the corporate internal CA certificate.
  3. Inspect monitoring agent configurations (e.g., Datadog, Prometheus exporters, New Relic, IBM Guardium) for database connection strings.
  4. Verify that monitoring agents specify TLS encryption flags and trust anchors in their configuration files.
  5. Inspect database audit logs for administrative logins; verify that the connection metadata records TLS protocol and cipher attributes.
- **Expected Result:** All administrative and monitoring tools connect exclusively over authenticated, encrypted TLS sessions.
- **Evidence:** Connection profile screenshots or JSON configurations, monitoring daemon config files, and database connection audit logs.
- **Remediation:** Enforce global corporate profile templates requiring TLS validation for DBA tools, and update monitoring agent configs
  to mandate TLS.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, AC-17, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-ENCTRANSIT-007 Certificate Expiration Monitoring and Automated Renewal

- **Requirement:** Database server and client X.509 certificates MUST be integrated into automated lifecycle monitoring and alerting
  systems. Automated alerts MUST trigger at least 30, 14, and 7 days prior to certificate expiration. Organizations SHOULD deploy automated
  certificate renewal mechanisms (such as ACME protocols, HashiCorp Vault PKI engines, or cert-manager) supporting zero-downtime certificate
  reloading without database service restarts.
- **Security Objective:** Prevent unexpected production database outages and avoid emergency reconfigurations resulting from expired TLS
  certificates.
- **Risk:** Expired TLS certificates immediately disrupt all application traffic, leading to critical application downtime, while emergency
  ad-hoc bypasses often leave databases operating in insecure, unverified cleartext modes.
- **Applicability:** All database environments utilizing TLS certificates.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query active database server certificates using OpenSSL:
     `echo | openssl s_client -connect <host>:<port> -starttls <db_proto> 2>/dev.null | openssl x509 -noout -dates`.
  2. Verify that remaining certificate validity exceeds 14 days.
  3. Inspect enterprise monitoring dashboards (e.g., Prometheus Blackbox exporter, Datadog TLS monitor) to confirm active certificate
     expiration probes and alerting rules.
  4. Review the automated renewal pipeline (e.g., `cert-manager` or Vault PKI agent) and verify that database reload hooks
     (e.g., `pg_ctl reload` in PostgreSQL, `ALTER INSTANCE RELOAD TLS` in MySQL) refresh certificates without terminating active sessions.
- **Expected Result:** Database certificates are continuously monitored with active expiration alerting, and automated renewal is tested.
- **Evidence:** Monitoring alert configuration rules, OpenSSL certificate inspection outputs, and automated renewal workflow manifests.
- **Remediation:** Register database endpoints in central certificate monitoring, configure alerting thresholds at 30 days before expiry,
  and automate certificate rotation via `cert-manager` or HashiCorp Vault.
- **References:** NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-ENCTRANSIT-001 | Mandatory TLS Encryption for Client-Server Database Connections | Required | NOT-TESTED | | | | |
| DB-ENCTRANSIT-002 | TLS Protocol Version and Cipher Suite Hardening | Required | NOT-TESTED | | | | |
| DB-ENCTRANSIT-003 | Server Certificate Verification and Hostname Validation | Required | NOT-TESTED | | | | |
| DB-ENCTRANSIT-004 | Mutual TLS (mTLS) Client Certificate Authentication | Recommended | NOT-TESTED | | | | |
| DB-ENCTRANSIT-005 | Cluster Replication and Inter-Node Wire Encryption | Required | NOT-TESTED | | | | |
| DB-ENCTRANSIT-006 | Database Administrative and Monitoring Tool TLS Enforcement | Required | NOT-TESTED | | | | |
| DB-ENCTRANSIT-007 | Certificate Expiration Monitoring and Automated Renewal | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-52 Guidelines for TLS Implementations (Rev. 2, under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- IETF TLS 1.3 (RFC 9846) — <https://www.rfc-editor.org/info/rfc9846> — IETF-TRUST-LEGAL
- NIST SP 800-131A Transitioning Cryptographic Technologies (2) —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> — US-GOV-PUBLIC-DOMAIN

**Related checklists**

- [database-network-exposure.md](database-network-exposure.md) (`DB-NETWORK`)
- [database-authentication.md](database-authentication.md) (`DB-AUTH`)
- [`encryption-at-rest.md`](encryption-at-rest.md) (`DB-ENCREST`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
