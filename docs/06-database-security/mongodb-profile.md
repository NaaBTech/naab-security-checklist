# MongoDB Database Security Hardening Profile

## Metadata

- **Checklist ID:** DB-MONGODB
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** MongoDB Community and Enterprise servers and replica sets (on-premises and cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This profile provides concrete, verifiable technical security requirements and implementation procedures for MongoDB Community and
Enterprise database deployments across supported major versions (MongoDB 9.0, 8.0, and 7.0) alongside lifecycle migration guidance
for legacy installations (MongoDB 6.0). Document-oriented NoSQL databases present unique security considerations regarding schema-free
JSON/BSON document models, server-side JavaScript execution, internal replica set clustering, and client-side encryption.
This profile establishes the baseline configuration for hardening `mongod` and `mongos` daemons, covering SCRAM-SHA-256 and X.509
authentication, mandatory transport TLS, WiredTiger storage encryption at rest, native enterprise audit logging, Client-Side Field
Level Encryption (CSFLE), Queryable Encryption (QE), network binding, and replica set cluster authorization.

## 2. Scope

**In scope**

- MongoDB Community and Enterprise server editions (versions 9.0, 8.0, and 7.0) across Linux and container environments.
- Supported version classification and sequential upgrade path requirements for legacy MongoDB 6.0 deployments.
- Authentication mechanisms (`SCRAM-SHA-256`, `MONGODB-X509`) and complete deprecation of legacy verifiers.
- Wire encryption via mandatory TLS 1.3 / 1.2 on all client and intra-cluster communication endpoints.
- At-rest encryption for the WiredTiger storage engine using KMIP or enterprise cloud KMS providers.
- Enterprise audit logging subsystem configuration and structured JSON audit event filtering.
- Client-Side Field Level Encryption (CSFLE) and Queryable Encryption (QE) implementation standards.
- Surface area reduction: network interface binding, disabling server-side JavaScript execution, and removing sample databases.
- High-availability cluster security: keyfile/X.509 cluster authentication and arbiter avoidance.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

### Supported Version Classification (Source Verified: 2026-11-20)

| Release Track | Version | Status | Lifecycle Notes |
|---|---|---|---|
| Current Supported | MongoDB 9.0 | Active | GA September 2026; Supported to October 2031. Modern 5-year support lifecycle. |
| Current Supported | MongoDB 8.0 | Active | GA October 2024; Supported to October 2029. Standard 5-year enterprise baseline. |
| Current Supported | MongoDB 7.0 | Active | GA August 2023; Supported to August 2027. Introduced Queryable Encryption equality. |
| Legacy / EOL | MongoDB 6.0 | End-of-Life | EOL July 31, 2025. Unsupported without commercial ELS; sequential upgrade required. |
| Legacy / EOL | MongoDB 4.4–5.0 | End-of-Life | Obsolete. Missing Queryable Encryption, strict TLS defaults, and driver support. |

*Out of Scope:* Relational SQL engine profiles (MySQL, PostgreSQL, MSSQL, Oracle) are governed in their dedicated technology profiles.
General database access control principles are detailed in `database-access-control.md`.

Securing MongoDB requires understanding document database architectures and version-specific cryptographic advancements:

1. **Authentication Databases and Verifiers:**
   - User accounts are anchored within specific authentication databases (`admin` for DBAs, `$external` for X.509/LDAP/Kerberos).
   - `SCRAM-SHA-256` uses HMAC-SHA-256 with 15,000 iterations by default, significantly stronger than legacy `SCRAM-SHA-1`.
   - In MongoDB 8.0 and 9.0, legacy `MONGODB-CR` is completely removed from server binaries.
2. **Client-Side Field Level Encryption (CSFLE) & Queryable Encryption (QE):**
   - MongoDB 6.0 standardized CSFLE, where client applications encrypt BSON fields before transmission using AEAD encryption.
   - MongoDB 7.0, 8.0, and 9.0 provide Queryable Encryption (QE), enabling cryptographic equality, range, and prefix indexing on
     encrypted ciphertext fields without exposing plaintext values, decryption keys, or query filters to the database server or DBAs.
3. **Storage Engine Encryption:** MongoDB Enterprise features native WiredTiger encryption at rest using AES-256-CBC or AES-256-GCM,
   integrated with KMIP servers or AWS KMS / Azure Key Vault / GCP Cloud KMS for centralized master key management.
4. **Intra-Cluster Authorization:** Replica set members and sharded cluster components (`mongod`, `mongos`, config servers) must
   authenticate to each other using internal membership credentials (cryptographic keyfiles or mutual X.509 certificates).

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** MongoDB diagnostic and user-metadata privileges (`clusterMonitor`, `readAnyDatabase`,
  or `userAdminAnyDatabase` as noted per check).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

Security assessments for MongoDB instances must follow a structured procedure:

1. **Configuration Inspection:** Review `mongod.conf` or `mongos.conf` for network, security, and audit directives.
2. **Runtime Status Verification:** Connect via `mongosh` to query server status, active parameters, and authentication configuration.
3. **TLS and Cipher Verification:** Test client listener endpoints using `openssl s_client` and verification scripts.
4. **Audit and Log Inspection:** Examine generated audit logs and destination syslog streams for mandatory security events.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (such as unencrypted-connection or legacy-SCRAM probes) MUST run
  exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-MONGODB-001 SCRAM-SHA-256 and X.509 Client Certificate Authentication

- **Requirement:** MongoDB deployments MUST enforce strong authentication mechanisms, mandating `SCRAM-SHA-256` or mutual X.509 client
  certificate authentication (`MONGODB-X509`). Legacy, cryptographically weak mechanisms (`MONGODB-CR` and `SCRAM-SHA-1`) MUST be disabled
  by restricting `setParameter.authenticationMechanisms` to `SCRAM-SHA-256` or `MONGODB-X509` in `mongod.conf`. All user accounts MUST
  enforce least-privilege role assignments; granting `root` or `dbOwner` to application service accounts is strictly prohibited.
- **Security Objective:** Eliminate weak password hash cracking vulnerabilities and ensure all database users and applications
  authenticate using collision-resistant cryptographic challenge-response or PKI certificates.
- **Risk:** Weak authentication mechanisms like `SCRAM-SHA-1` or `MONGODB-CR` (which uses MD5) expose stored password credentials to
  rapid offline hash-cracking attacks if configuration or credential dumps are leaked.
- **Applicability:** All MongoDB `mongod` and `mongos` instances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `/etc/mongod.conf` to confirm authentication is enabled:
     verify `security.authorization: "enabled"` is present.
  2. Check configured authentication mechanisms:
     `setParameter: { authenticationMechanisms: "SCRAM-SHA-256,MONGODB-X509" }`.
  3. Connect via `mongosh` as an administrator and query user credentials in the `admin` database:
     `db.getSiblingDB("admin").system.users.find({}, { user: 1, db: 1, credentials: 1 }).toArray();`.
  4. Verify that the `credentials` object contains `SCRAM-SHA-256` and contains zero `SCRAM-SHA-1` or `MONGODB-CR` hashes.
  5. Attempt to authenticate using a test client configured with `SCRAM-SHA-1`; confirm that authentication is rejected.
- **Expected Result:** Authentication is mandatory; only `SCRAM-SHA-256` and `MONGODB-X509` mechanisms are accepted.
- **Evidence:** `mongod.conf` configuration snippet, output of `system.users` credential scan, and rejected legacy connection logs.
- **Remediation:** In `mongod.conf`, set `security.authorization: "enabled"` and add `setParameter: { authenticationMechanisms:`
  `"SCRAM-SHA-256" }`. Re-create or update all user passwords while `SCRAM-SHA-256` is enabled to generate SHA-256 credentials.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MongoDB Security Documentation — <https://www.mongodb.com/docs/manual/security/>;
  NIST SP 800-53 Rev. 5, IA-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V11.4.2 — <https://asvs.owasp.org/>

### DB-MONGODB-002 Mandatory Network TLS and Cluster Internal Transport Encryption

- **Requirement:** MongoDB deployments (`mongod` and `mongos`) MUST mandate TLS version 1.3 or 1.2 for all incoming client connections
  and internal cluster communications. In `net.tls`, `net.tls.mode` MUST be set to `requireTLS`. Unencrypted plaintext connections MUST
  be rejected unconditionally. Server certificates MUST be issued by an enterprise-managed Certificate Authority (CA) and configured via
  `net.tls.certificateKeyFile` and `net.tls.CAFile`. Certificate validation MUST be strictly enforced by ensuring
  `net.tls.allowInvalidCertificates` is set to `false` (or omitted).
- **Security Objective:** Guarantee the cryptographic confidentiality and integrity of all BSON query payloads, update streams, and
  authentication credentials in transit across network boundaries.
- **Risk:** Unencrypted MongoDB traffic exposes document contents, collection names, and authentication exchanges to passive network
  wiretapping, session interception, and man-in-the-middle attacks.
- **Applicability:** All MongoDB server and router nodes across all environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `net.tls` in `/etc/mongod.conf`; verify `mode: requireTLS`, `certificateKeyFile`, and `CAFile` are configured.
  2. Verify that `allowInvalidCertificates` and `allowInvalidHostnames` are absent or explicitly set to `false`.
  3. Attempt an unencrypted plaintext connection using `mongosh --host <host> --port 27017 --tls=disabled`; confirm rejection.
  4. Test TLS endpoint ciphers using `openssl s_client -connect <host>:27017 -tls1_2` and `-tls1_3`; confirm successful handshake.
  5. Attempt a connection with TLS 1.0 or TLS 1.1; verify handshake failure.
- **Expected Result:** Plaintext and legacy TLS connections are rejected; only TLS 1.2 and TLS 1.3 with valid CA trust are accepted.
- **Evidence:** `mongod.conf` network configuration block and `openssl s_client` test results.
- **Remediation:** Configure `net.tls` in `/etc/mongod.conf` with `mode: requireTLS`, provide trusted CA certificates, and restrict
  allowed cipher suites.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MongoDB Security Documentation — <https://www.mongodb.com/docs/manual/security/>;
  NIST SP 800-52 Rev. 2 (under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V12.1.1, V12.2.1 — <https://asvs.owasp.org/>

### DB-MONGODB-003 WiredTiger Storage Engine Encryption at Rest via KMIP

- **Requirement:** MongoDB Enterprise deployments storing sensitive, confidential, or regulated data MUST enable native WiredTiger
  encryption at rest using AES-256-CBC or AES-256-GCM. Encryption keys MUST be managed through an external Key Management Interoperability
  Protocol (KMIP) compliant key management server or an enterprise cloud KMS provider (AWS KMS, Azure Key Vault, Google Cloud KMS).
  Local encryption keyfiles (`security.encryptionKeyFile`) MUST NOT be used in production environments. File permissions on any local
  keystore files or KMIP client certificates MUST be restricted to `0400` or `0600` owned strictly by the `mongodb` service account.
- **Security Objective:** Protect MongoDB database files (`.wt`), journals, and diagnostic logs against offline data theft, compromised
  disk snapshots, and unauthorized storage volume access.
- **Risk:** Unencrypted WiredTiger data files stored on disk can be parsed and extracted by anyone with host-level filesystem access,
  bypassing all database-level authentication and access control rules.
- **Applicability:** All production MongoDB Enterprise deployments processing sensitive or regulated data.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `security.enableEncryption` in `/etc/mongod.conf`; verify value is `true`.
  2. Verify KMIP configuration: check `security.kmip.serverName`, `security.kmip.port`, `security.kmip.clientCertificateFile`,
     and `security.kmip.serverCAFile`.
  3. Verify that `security.encryptionCipherMode` is configured to `AES256-CBC` or `AES256-GCM`.
  4. In `mongosh`, execute `db.serverStatus().wiredTiger.encryption` to verify runtime encryption status.
  5. Verify filesystem permissions on `/var/lib/mongodb` and KMIP client certificate files; confirm `0400` or `0600` permissions.
- **Expected Result:** WiredTiger encryption is enabled with KMIP or cloud KMS key management; data files are encrypted on disk.
- **Evidence:** `mongod.conf` security block, `serverStatus` encryption output, and client certificate permission listings.
- **Remediation:** Enable encryption in `/etc/mongod.conf`: set `security.enableEncryption: true`, configure `security.kmip` parameters
  pointing to the enterprise KMS, and restart the `mongod` service.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MongoDB Security Documentation — <https://www.mongodb.com/docs/manual/security/>;
  NIST SP 800-53 Rev. 5, SC-12, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MONGODB-004 Native Audit Log Subsystem and Security Event Filtering

- **Requirement:** MongoDB Enterprise instances MUST enable the native security audit subsystem (`auditLog`). The audit destination
  (`auditLog.destination`) MUST be configured as `file` or `syslog` with `auditLog.format: JSON` (or `BSON`). The audit filter
  (`auditLog.filter`) MUST be configured to capture security-relevant events, including authentication successes and failures
  (`authenticate`), authorization failures (`authCheck`), user and role administration (`createUser`, `dropUser`, `grantRolesToUser`,
  `revokeRolesFromUser`), schema modification (`createCollection`, `dropDatabase`), and cluster membership changes. Audit log files
  MUST be written to a dedicated, secured storage volume and forwarded to a centralized SIEM system in real time.
- **Security Objective:** Maintain a complete, tamper-resistant, chronological record of all security-critical database operations,
  authentication attempts, and administrative actions for forensic analysis and compliance auditing.
- **Risk:** Without structured audit logging, malicious privilege escalations, unauthorized data access, and brute-force authentication
  attacks cannot be detected or investigated post-incident.
- **Applicability:** All production MongoDB Enterprise clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `auditLog` configuration in `/etc/mongod.conf`:
     verify `destination: file`, `format: JSON`, and `path: /var/log/mongodb/audit.json` are specified.
  2. Verify that `auditLog.filter` includes `atype` filters capturing `authenticate`, `authCheck`, `createUser`, `dropUser`, and DDL.
  3. In `mongosh`, trigger a failed authentication attempt using an invalid password.
  4. Inspect the generated `/var/log/mongodb/audit.json` file; confirm a JSON record with `atype: "authenticate"` and `result: 18`
     (or non-zero failure code) was immediately recorded.
  5. Verify that log shipping agents (e.g., Vector, Filebeat, Fluentd) actively forward `audit.json` to the enterprise SIEM.
- **Expected Result:** Native JSON audit logging is active; authentication failures and administrative actions are logged with full detail.
- **Evidence:** `mongod.conf` audit configuration block and sample JSON audit records demonstrating captured security events.
- **Remediation:** Configure `auditLog` in `/etc/mongod.conf` with `destination: file`, `format: JSON`, define a comprehensive `filter`,
  and establish automated SIEM log shipping.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MongoDB Security Documentation — <https://www.mongodb.com/docs/manual/security/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.1.1, V16.3.1 — <https://asvs.owasp.org/>

### DB-MONGODB-005 Client-Side Field Level Encryption (CSFLE) and Queryable Encryption

- **Requirement:** Applications storing highly sensitive fields (e.g., National Identification Numbers, payment card primary account
  numbers, health records, or banking credentials) SHOULD implement MongoDB Client-Side Field Level Encryption (CSFLE) or Queryable
  Encryption. Sensitive document attributes MUST be encrypted on the client application tier before transmission over the network,
  ensuring that plaintext values and Data Encryption Keys (DEKs) are never accessible in database memory, storage, or query logs.
  Customer Master Keys (CMKs) MUST be managed in a hardware-backed cloud KMS
  (AWS KMS, Azure Key Vault, Google Cloud KMS, or HashiCorp Vault).
- **Security Objective:** Provide cryptographic defense-in-depth where even complete database host or memory compromise does not
  reveal sensitive plaintext data fields.
- **Risk:** Standard at-rest encryption does not protect data from compromised database administrators or memory inspection attacks
  while the database process is active; CSFLE isolates sensitive values from the database server entirely.
- **Applicability:** Applications handling restricted, regulated, or high-consequence personal data fields in MongoDB.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review application source code and MongoDB client configuration for CSFLE / Queryable Encryption initialization.
  2. Inspect the client encryption schema (e.g., `schemaMap`) to verify that all sensitive fields specify deterministic or
     randomized AEAD encryption (`AEAD_AES_256_CBC_HMAC_SHA_512-Deterministic` or `AEAD_AES_256_CBC_HMAC_SHA_512-Random`).
  3. Verify that the KMS provider configuration uses an enterprise KMS and does not embed hardcoded master keys in source code.
  4. Query the target collection directly from `mongosh` as an administrator: `db.customers.findOne({}, { ssn: 1 });`.
  5. Verify that the returned field value is a binary ciphertext subtype (`BinData(6, ...)`) rather than plaintext.
- **Expected Result:** Sensitive fields are encrypted client-side; direct database queries return only encrypted binary ciphertext.
- **Evidence:** Client `schemaMap` configuration review, KMS provider binding, and `mongosh` query output confirming ciphertext values.
- **Remediation:** Implement CSFLE or Queryable Encryption in the application data tier using official MongoDB drivers and enterprise KMS.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  MongoDB Security Documentation — <https://www.mongodb.com/docs/manual/security/>;
  NIST SP 800-53 Rev. 5, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### DB-MONGODB-006 Network Interface Binding, JavaScript Engine, and Surface Area Hardening

- **Requirement:** MongoDB server and router daemons (`mongod` and `mongos`) MUST explicitly bind only to trusted internal network
  interfaces via `net.bindIp` (e.g., `127.0.0.1` or dedicated private VPC IP addresses) and MUST NOT bind to `0.0.0.0` or expose
  listening ports directly to public networks. Server-side JavaScript execution MUST be disabled by setting
  `security.javascriptEnabled: false` in `mongod.conf` unless strictly required by business applications, mitigating Server-Side
  JavaScript Injection (SSJI). The default `test` database and sample collections MUST be removed from production clusters.
- **Security Objective:** Minimize the external attack surface of the database deployment and eliminate code execution vectors
  stemming from untrusted JavaScript evaluation in query expressions.
- **Risk:** Binding to all interfaces exposes the database port (27017) to automated internet scanning, while enabled server-side
  JavaScript allows attackers exploiting query injection flaws to execute arbitrary JavaScript logic on the database host.
- **Applicability:** All MongoDB `mongod` and `mongos` deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `net.bindIp` in `/etc/mongod.conf`; verify that `0.0.0.0` is absent and only specific private/loopback IPs are configured.
  2. Check `security.javascriptEnabled` in `/etc/mongod.conf`; verify that it is explicitly set to `false`.
  3. Verify port listening state: execute `ss -tulpn | grep 27017` on the host; confirm binding is restricted to internal IP addresses.
  4. In `mongosh`, attempt to execute a `$where` JavaScript expression: `db.collection.find({ $where: "this.a > 1" });`.
  5. Verify that the query fails with an error indicating that JavaScript execution is disabled.
  6. Verify that the default `test` database is absent by listing databases:
     `db.getMongo().getDBNames()` and confirm `test` is not listed. (Listing is the
     verification; dropping is a remediation action, performed deliberately under
     change control — never as the check itself.)
- **Expected Result:** MongoDB binds only to internal private IPs; server-side JavaScript is disabled; sample databases are absent.
- **Evidence:** `mongod.conf` network and security settings, `ss` network socket listing, and failed `$where` query output.
- **Remediation:** Set `net.bindIp` to internal IP addresses only, add `security.javascriptEnabled: false` under `security` in
  `mongod.conf`, drop the `test` database, and restart the service.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>; MongoDB
  Security Documentation — <https://www.mongodb.com/docs/manual/security/>; NIST SP 800-53 Rev. 5, CM-7,
  SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-MONGODB-007 Replica Set Security, KeyFile Authentication, and Arbiter Governance

- **Requirement:** All MongoDB replica sets and sharded clusters MUST enforce internal cluster authentication using either mutual X.509
  member certificates (`security.clusterAuthMode: x509`) or a cryptographically secure keyfile (`security.keyFile`). Keyfiles MUST contain
  a minimum of 64 characters of random high-entropy data (base64-encoded) and MUST have filesystem permissions restricted to
  `0400` or `0600` owned exclusively by the `mongodb` service account. Replica set arbiters (`arbiterOnly: true`) SHOULD NOT be deployed
  in production environments handling sensitive data, as arbiters introduce security risks without holding data copies; an odd number of
  data-bearing voting members MUST be used instead.
- **Security Objective:** Guarantee that only legitimate, cryptographically verified nodes can join the replica set or sharded cluster,
  and prevent network nodes from participating in cluster consensus without holding proper authorization credentials.
- **Risk:** Without internal cluster authentication, rogue nodes can connect to the replica set, join elections, receive replicated
  data streams, and compromise database cluster integrity.
- **Applicability:** All MongoDB replica sets and sharded cluster deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `/etc/mongod.conf` for internal authentication: verify `security.clusterAuthMode: x509` or `security.keyFile` is defined.
  2. If using keyfiles, check file permissions on the keyfile path: execute `stat -c "%a %U" /etc/mongodb.key`; verify `400 mongodb`
     or `600 mongodb`.
  3. Verify keyfile content entropy: confirm key contains at least 64 random characters.
  4. In `mongosh`, execute `rs.conf()` to inspect replica set members.
  5. Verify that no member has `arbiterOnly: true` configured in production clusters.
- **Expected Result:** Internal cluster authentication is active via X.509 or keyfile with strict permissions; no arbiters are present.
- **Evidence:** `mongod.conf` cluster authentication directives, keyfile permission listing, and `rs.conf()` output.
- **Remediation:** Generate a secure keyfile (`openssl rand -base64 756 > /etc/mongodb.key`), set permissions (`chmod 400 /etc/mongodb.key;`
  `chown mongodb:mongodb /etc/mongodb.key`), configure `security.keyFile` in `mongod.conf`, and replace arbiters with secondary nodes.
- **References:** CIS Benchmarks: MongoDB Benchmark — <https://www.cisecurity.org/cis-benchmarks/>; MongoDB
  Security Documentation — <https://www.mongodb.com/docs/manual/security/>; NIST SP 800-53 Rev. 5, AC-3,
  IA-3, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-MONGODB-001 | SCRAM-SHA-256 and X.509 Client Certificate Authentication | Required | NOT-TESTED | | | | |
| DB-MONGODB-002 | Mandatory Network TLS and Cluster Internal Transport Encryption | Required | NOT-TESTED | | | | |
| DB-MONGODB-003 | WiredTiger Storage Engine Encryption at Rest via KMIP | Required | NOT-TESTED | | | | |
| DB-MONGODB-004 | Native Audit Log Subsystem and Security Event Filtering | Required | NOT-TESTED | | | | |
| DB-MONGODB-005 | Client-Side Field Level Encryption (CSFLE) and Queryable Encryption | Recommended | NOT-TESTED | | | | |
| DB-MONGODB-006 | Network Interface Binding, JavaScript Engine, and Surface Area Hardening | Required | NOT-TESTED | | | | |
| DB-MONGODB-007 | Replica Set Security, KeyFile Authentication, and Arbiter Governance | Required | NOT-TESTED | | | | |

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
- MongoDB Security Documentation (8.0) — <https://www.mongodb.com/docs/manual/security/> — SSPL / CC BY-NC-SA
  3.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-52 Guidelines for TLS Implementations (Rev. 2, under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final> —
  US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
