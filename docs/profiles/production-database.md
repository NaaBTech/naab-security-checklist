# Production Database — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to production relational and document database platforms — whether self-hosted on
dedicated servers or deployed on cloud-managed database services — storing operational,
financial, regulated or customer-identifying records.

This profile does **not** cover:

- Database engine-specific configuration syntax and parameter verification, which are
  documented in [PostgreSQL Profile](../06-database-security/postgresql-profile.md),
  [MySQL Profile](../06-database-security/mysql-profile.md),
  [MariaDB Profile](../06-database-security/mariadb-profile.md),
  [MSSQL Profile](../06-database-security/mssql-profile.md),
  [Oracle Profile](../06-database-security/oracle-profile.md) and
  [MongoDB Profile](../06-database-security/mongodb-profile.md).
- Application-layer query construction and ORM parameterization, covered under
  [SQL Injection Protection](../06-database-security/sql-injection-protection.md) and
  Domain `04` checklists.
- General host OS hardening details beyond service minimisation, covered in
  [Production Server](production-server.md),
  [Linux Production Server](linux-production-server.md) and
  [Windows Production Server](windows-production-server.md).
- Organisational governance, covered separately in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md), and physical media
  vaulting, covered in [19 · Physical Security](../19-physical-security/index.md) (legal
  statutory privacy determinations remain outside this profile, while data retention,
  masking, and cryptographic erasure controls are drawn from Domain `11`).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
coordinates network isolation, host hardening, database access, encryption, auditing,
backup integrity and recovery.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 02 · Network Security | Authored | Default-deny zone boundaries isolating the database tier from public ingress. |
| 03 · Server OS Security | Authored | Minimal host footprint for self-hosted database nodes. |
| 06 · Database Security | Authored | Network isolation, auth, least privilege, TDE/TLS, replication, auditing, masking and backup. |
| 10 · Identity & Access Management | Authored | Dual-control approval for high-impact DBA and schema operations. |
| 11 · Data Protection & Privacy | Authored | Automated data retention lifecycles, irreversible static masking, and cryptographic disposal. |
| 12 · Cryptography & Secrets | Authored | Split-knowledge master key custody for TDE and KMS integrations. |
| 13 · Logging, Monitoring & SIEM | Authored | Cryptographic log chaining and signing for database audit streams. |
| 14 · Backup & Disaster Recovery | Authored | Logical consistency verification, quiesced capture and cryptographic erasure. |
| 15 · Incident Response | Authored | Verified clean backup selection and integrity validation prior to restore. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Data classification governance and exception approvals (`GRC-ASSET-005`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | Physical datacentre isolation and off-site media storage (`PHY-DATACENTER`, `PHY-HARDWARE-003`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-SEG-002`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Enforce default-deny policy between zones | Permit database listener ports solely from authorised application subnets and admin bastions. |
| [`SRV-HARDEN-002`](../03-server-os-security/server-hardening.md) | 03 · `SRV-HARDEN` | Remove unnecessary OS services and packages | On self-hosted database nodes, strip compilers, web servers and unrelated daemons. |
| [`DB-NETWORK-001`](../06-database-security/database-network-exposure.md) | 06 · `DB-NETWORK` | Isolate database listeners from public internet routing | Prohibit public IPs and direct internet ingress to every production database endpoint. |
| [`DB-ACCESS-002`](../06-database-security/database-access-control.md) | 06 · `DB-ACCESS` | Separate administrative, application and diagnostic roles | Ensure application connection pools never authenticate with DBA or schema-owner accounts. |
| [`DB-ACCESS-005`](../06-database-security/database-access-control.md) | 06 · `DB-ACCESS` | Prohibit direct interactive access to production databases | Route emergency human DBA queries through audited bastions or PAM workflows with approvals. |
| [`DB-AUTH-001`](../06-database-security/database-authentication.md) | 06 · `DB-AUTH` | Enforce strong native password hashing verifiers | Mandate `scram-sha-256`, `caching_sha2_password` or directory auth; ban legacy MD5/SHA1. |
| [`DB-PRIV-001`](../06-database-security/database-privilege-management.md) | 06 · `DB-PRIV` | Apply least privilege to application workloads | Grant application roles only required DML (`SELECT`/`INSERT`/`UPDATE`) on explicit schemas. |
| [`DB-HARDENING-004`](../06-database-security/database-configuration-hardening.md) | 06 · `DB-HARDENING` | Restrict untrusted UDFs and external extensions | Disable OS command extensions (`xp_cmdshell`, untrusted PLs, `LOAD DATA LOCAL`) by default. |
| [`DB-ENCREST-001`](../06-database-security/encryption-at-rest.md) | 06 · `DB-ENCREST` | Enforce Transparent Data Encryption for database storage | Enable TDE across data files, WAL/transaction logs and temporary tablespaces. |
| [`DB-ENCTRANSIT-001`](../06-database-security/encryption-in-transit.md) | 06 · `DB-ENCTRANSIT` | Mandate TLS encryption for client-server connections | Reject plaintext client negotiations (`hostnossl` / `require_secure_transport`) at the engine. |
| [`DB-REPLICATION-001`](../06-database-security/database-replication-security.md) | 06 · `DB-REPLICATION` | Mandate TLS and mTLS for replication links | Encrypt and mutually authenticate primary-to-standby streaming and logical replication streams. |
| [`DB-AUDIT-001`](../06-database-security/database-auditing.md) | 06 · `DB-AUDIT` | Configure and activate native database audit facility | Enable `pgaudit`, SQL Server Audit or equivalent native audit logging shipped off-host. |
| [`DB-BACKUP-002`](../06-database-security/database-backup-security.md) | 06 · `DB-BACKUP` | Enforce immutable WORM storage for database backups | Protect full backups and WAL/redo log archives with object lock against DBA or root deletion. |
| [`DB-DATA-003`](../06-database-security/sensitive-data-protection.md) | 06 · `DB-DATA` | Mask and de-identify sensitive data for non-production | Never restore unmasked production dumps into development, QA or staging databases. |
| [`DPB-RETENTION-002`](../11-data-privacy-security/data-retention.md) | 11 · `DPB-RETENTION` | Enforce automated lifecycle expiration across production stores | Purge or archive expired personal and operational records per approved schedules. |
| [`DPB-DISPOSAL-002`](../11-data-privacy-security/secure-data-disposal.md) | 11 · `DPB-DISPOSAL` | Verify cryptographic erasure for managed databases and volumes | Confirm KMS key destruction and snapshot purging eliminate recovery paths on retirement. |
| [`DPB-MASKING-004`](../11-data-privacy-security/data-masking.md) | 11 · `DPB-MASKING` | Apply irreversible static masking before non-prod seeding | Scrub PII and sensitive fields irreversibly before provisioning non-production clones. |
| [`BDR-INTEGRITY-004`](../14-backup-disaster-recovery/backup-integrity-verification.md) | 14 · `BDR-INTEGRITY` | Validate database logical consistency post-backup | Run automated restore-and-integrity checks (`DBCC CHECKDB` / `pg_amcheck`) on backup copies. |
| [`IR-RECOVERY-001`](../15-incident-response/incident-recovery.md) | 15 · `IR-RECOVERY` | Validate clean backup selection before restoration | Verify point-in-time recovery targets predate initial compromise before cutting over traffic. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`DB-ACCESS-007`](../06-database-security/database-access-control.md) | 06 · `DB-ACCESS` | Apply row-level and column-level security for multi-tenant data | Enforce RLS policies in the engine so tenant isolation holds even if app filters fail. |
| [`DB-AUDIT-004`](../06-database-security/database-auditing.md) | 06 · `DB-AUDIT` | Audit targeted sensitive data access (DML) | Log reads/exports on high-sensitivity PII, payment or credential tables without logging secrets. |
| [`DB-AUTH-003`](../06-database-security/database-authentication.md) | 06 · `DB-AUTH` | Enforce mutual TLS client certificate authentication | Authenticate service connection pools and replication clients with short-lived X.509 certs. |
| [`DB-AUTH-005`](../06-database-security/database-authentication.md) | 06 · `DB-AUTH` | Broker dynamic database credentials via secrets vault | Issue short-lived dynamic DB credentials per app instance instead of static DB passwords. |
| [`DB-ENCREST-004`](../06-database-security/encryption-at-rest.md) | 06 · `DB-ENCREST` | Use envelope encryption with external KMS integration | Store TDE master keys in an external KMS/HSM separate from database storage volumes. |
| [`DB-HARDENING-007`](../06-database-security/database-configuration-hardening.md) | 06 · `DB-HARDENING` | Harden OS kernel and memory protections for DB daemons | Isolate DB processes with dedicated unprivileged users, ulimits, MAC profiles and ASLR. |
| [`DB-PRIV-006`](../06-database-security/database-privilege-management.md) | 06 · `DB-PRIV` | Enforce time-bounded Just-In-Time DBA elevation | Grant elevated DBA roles solely via time-limited PAM tickets rather than standing memberships. |
| [`BDR-STRATEGY-004`](../14-backup-disaster-recovery/backup-strategy.md) | 14 · `BDR-STRATEGY` | Capture application-consistent quiesced backups | Coordinate snapshot freezes and WAL/transaction log checkpoints for consistent PITR recovery. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`IAM-PAM-006`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Require dual-control approval for high-impact actions | Gate production schema drops, bulk data exports and KMS key changes on peer approval. |
| [`CRY-KM-005`](../12-cryptography-secrets/encryption-key-management.md) | 12 · `CRY-KM` | Enforce dual-control split knowledge for master keys | Protect root TDE master key wrapping and backup decryption keys with quorum custody. |
| [`LOG-INTEGRITY-002`](../13-logging-monitoring/log-integrity.md) | 13 · `LOG-INTEGRITY` | Apply cryptographic log chaining and hash signing | Sign forwarded database audit logs so even compromised DBAs cannot alter DDL/DML history. |
| [`BDR-ENCRYPTION-006`](../14-backup-disaster-recovery/backup-encryption.md) | 14 · `BDR-ENCRYPTION` | Verify cryptographic erasure for expired backups | Confirm KMS key destruction and archive disposal when database retention periods expire. |

## Implementation notes

### Keeping data planes and administrative planes strictly private (`DB-NETWORK-001`, `NET-SEG-002`, `DB-ACCESS-005`)

Production databases must sit in non-routable private subnets (`DB-NETWORK-001`) reachable
only from explicit application nodes (`NET-SEG-002`) and audited administrative bastions
(`DB-ACCESS-005`). Direct developer workstation tunnels or public endpoints expose auth
parsers and unmasked datasets to brute-force and lateral abuse.

### Separating key custody from storage (`DB-ENCREST-001`, `DB-ENCREST-004`, `DB-BACKUP-002`)

Volume and TDE encryption (`DB-ENCREST-001`) provide little protection if the master key
wallet sits on the same filesystem as the data files or backups. Externalising key wrapping
into a separate KMS (`DB-ENCREST-004`) and storing backups in immutable WORM vaults
(`DB-BACKUP-002`) prevents snapshot theft and ransomware deletion.

### End-to-end audit attribution with pooled connections (`DB-ACCESS-002`, `DB-AUDIT-001`, `DB-AUTH-005`)

Application tiers commonly share connection pools that obscure individual end-user actions.
Separate app, admin and diagnostic accounts (`DB-ACCESS-002`), broker per-service dynamic
credentials (`DB-AUTH-005`) and stream native audit events (`DB-AUDIT-001`) with signed
integrity (`LOG-INTEGRITY-002`) so unauthorised schema or bulk-read activity is immediately
attributable.

## Important dependencies

- **Depends on:** `DB-NETWORK-001` and `NET-SEG-002` — network isolation must be in place
  before database authentication (`DB-AUTH-001`) and TLS policies (`DB-ENCTRANSIT-001`)
  are assessed as sufficient against external brute-force or downgrade attacks.
- **Depends on:** `DB-ENCREST-004` — external KMS availability and key-rotation lifecycle
  must be verified before enforcing `DB-ENCREST-001` and `DB-BACKUP-002`, because losing
  KMS key access renders backups unrecoverable.
- **Apply in order:** `NET-SEG-002` → `DB-NETWORK-001` → `DB-HARDENING-004` →
  `DB-ENCTRANSIT-001` → `DB-AUTH-001` → `DB-PRIV-001` → `DB-AUDIT-001`. Securing the
  network perimeter, extensions and TLS before tightening role grants prevents credential
  leakage during cutover.
- **Operational interplay:** `DB-DATA-003` and `BDR-INTEGRITY-004` interact during restore
  drills: logical consistency checks against production backups must execute inside an
  isolated clean-room sandbox, while developer and QA refreshes must receive statically
  masked datasets (`DB-DATA-003`).

## Control references

- [`NET-SEG`](../02-network-security/network-segmentation.md) — default-deny database
  tier segmentation.
- [`SRV-HARDEN`](../03-server-os-security/server-hardening.md) — host service
  minimisation for self-hosted databases.
- [`DB-NETWORK`](../06-database-security/database-network-exposure.md) — public routing
  isolation.
- [`DB-ACCESS`](../06-database-security/database-access-control.md) — role separation,
  bastion enforcement and RLS/CLS.
- [`DB-AUTH`](../06-database-security/database-authentication.md) — strong verifiers,
  mTLS and dynamic vault credentials.
- [`DB-PRIV`](../06-database-security/database-privilege-management.md) — least-privilege
  workloads and JIT DBA elevation.
- [`DB-HARDENING`](../06-database-security/database-configuration-hardening.md) — UDF
  restrictions and OS daemon protection.
- [`DB-ENCREST`](../06-database-security/encryption-at-rest.md) — TDE and external KMS
  envelope encryption.
- [`DB-ENCTRANSIT`](../06-database-security/encryption-in-transit.md) — mandatory TLS for
  client-server sessions.
- [`DB-REPLICATION`](../06-database-security/database-replication-security.md) — encrypted
  and mutually authenticated replication links.
- [`DB-AUDIT`](../06-database-security/database-auditing.md) — native audit activation
  and targeted DML logging.
- [`DB-BACKUP`](../06-database-security/database-backup-security.md) — immutable WORM
  backup storage.
- [`DB-DATA`](../06-database-security/sensitive-data-protection.md) — static masking for
  non-production copies.
- [`IAM-PAM`](../10-identity-access-security/privileged-access-management.md) —
  dual-control approval workflows.
- [`DPB-RETENTION`](../11-data-privacy-security/data-retention.md) — automated lifecycle
  expiration across production stores.
- [`DPB-DISPOSAL`](../11-data-privacy-security/secure-data-disposal.md) — cryptographic
  erasure verification for managed databases and volumes.
- [`DPB-MASKING`](../11-data-privacy-security/data-masking.md) — irreversible static
  masking for non-production seeding.
- [`CRY-KM`](../12-cryptography-secrets/encryption-key-management.md) — split-knowledge
  master key custody.
- [`LOG-INTEGRITY`](../13-logging-monitoring/log-integrity.md) — cryptographic audit log
  chaining.
- [`BDR-INTEGRITY`](../14-backup-disaster-recovery/backup-integrity-verification.md) —
  logical consistency validation post-backup.
- [`BDR-STRATEGY`](../14-backup-disaster-recovery/backup-strategy.md) — quiesced
  application-consistent backups.
- [`BDR-ENCRYPTION`](../14-backup-disaster-recovery/backup-encryption.md) —
  cryptographic erasure verification.
- [`IR-RECOVERY`](../15-incident-response/incident-recovery.md) — verified clean backup
  selection.

## Sources

- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and
  Organizations —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-57 Part 1 Rev. 5, Recommendation for Key Management —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>
- PostgreSQL Documentation —
  <https://www.postgresql.org/docs/>
- MySQL Reference Manual (8.4 LTS) —
  <https://dev.mysql.com/doc/refman/8.4/en/>
- MariaDB Documentation (11.4 LTS) —
  <https://mariadb.com/kb/en/documentation/>
- Microsoft SQL Server Security Documentation —
  <https://learn.microsoft.com/en-us/sql/relational-databases/security/>
- Oracle Database Security Guide (26ai) —
  <https://docs.oracle.com/en/database/oracle/oracle-database/26/dbseg/>
- MongoDB Security Documentation (8.0) —
  <https://www.mongodb.com/docs/manual/security/>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
