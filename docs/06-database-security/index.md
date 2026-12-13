---
title: 06 Database Security
---

# 06 · Database Security

**Status:** Draft

## Scope

This domain covers the protection of the data store itself: who may connect, how they
authenticate, what they may do once connected, how the listener is exposed, how data is
encrypted at rest and in transit, how the engine is configured, how access and security events
are audited, how backups are protected, and how the platform is monitored and patched.

It contains two distinct kinds of content:

1. **Universal database controls.** Requirements that apply to any relational or
   document database: least-privilege access, separate administrative accounts, no default
   credentials, encryption at rest and in transit, auditing of privileged activity, tested
   restores, and exposure minimisation.
2. **Vendor-specific profiles.** Concrete configuration for MySQL, MariaDB, PostgreSQL,
   Microsoft SQL Server, Oracle Database and MongoDB.

The separation is deliberate and is enforced by the control identifier scheme: vendor-specific
controls use the vendor as the topic segment (`DB-MYSQL-001`, `DB-MARIADB-001`, `DB-PGSQL-001`,
`DB-MSSQL-001`, `DB-ORACLE-001`, `DB-MONGODB-001`), so no vendor's recommendation can ever be
read as another vendor's. A MySQL setting is never presented as a PostgreSQL setting, and a
control that is genuinely cross-vendor is stated once in the universal family.

Each vendor profile states the exact product and major version it applies to, and records
where a parameter differs between major versions.

## Planned Checklists

This domain consists of 15 universal database security checklists (105 controls) and 6 technology profiles (42 controls),
totaling 21 security documents and 147 controls:

### Universal Database Security Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Database Access Control | `DB-ACCESS` | Draft | Authoring Complete | 7 | [database-access-control.md](database-access-control.md) |
| Database Authentication | `DB-AUTH` | Draft | Authoring Complete | 7 | [database-authentication.md](database-authentication.md) |
| Database Privilege Management | `DB-PRIV` | Draft | Authoring Complete | 7 | [database-privilege-management.md](database-privilege-management.md) |
| Database Network Exposure | `DB-NETWORK` | Draft | Authoring Complete | 7 | [database-network-exposure.md](database-network-exposure.md) |
| Encryption at Rest | `DB-ENCREST` | Draft | Authoring Complete | 7 | [encryption-at-rest.md](encryption-at-rest.md) |
| Encryption in Transit | `DB-ENCTRANSIT` | Draft | Authoring Complete | 7 | [encryption-in-transit.md](encryption-in-transit.md) |
| Database Configuration Hardening | `DB-HARDENING` | Draft | Authoring Complete | 7 | [database-configuration-hardening.md](database-configuration-hardening.md) |
| SQL Injection Protection | `DB-SQLI` | Draft | Authoring Complete | 7 | [sql-injection-protection.md](sql-injection-protection.md) |
| Database Auditing | `DB-AUDIT` | Draft | Authoring Complete | 7 | [database-auditing.md](database-auditing.md) |
| Database Backup Security | `DB-BACKUP` | Draft | Authoring Complete | 7 | [database-backup-security.md](database-backup-security.md) |
| Database Replication Security | `DB-REPLICATION` | Draft | Authoring Complete | 7 | [database-replication-security.md](database-replication-security.md) |
| Database Monitoring | `DB-MONITOR` | Draft | Authoring Complete | 7 | [database-monitoring.md](database-monitoring.md) |
| Sensitive Data Protection | `DB-DATA` | Draft | Authoring Complete | 7 | [sensitive-data-protection.md](sensitive-data-protection.md) |
| Database Patch Management | `DB-PATCH` | Draft | Authoring Complete | 7 | [database-patch-management.md](database-patch-management.md) |
| Database Availability and Resilience | `DB-AVAIL` | Draft | Authoring Complete | 7 | [database-availability-resilience.md](database-availability-resilience.md) |

### Vendor Technology Profiles

| Technology Profile | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| MySQL Profile | `DB-MYSQL` | Draft | Authoring Complete | 7 | [mysql-profile.md](mysql-profile.md) |
| MariaDB Profile | `DB-MARIADB` | Draft | Authoring Complete | 7 | [mariadb-profile.md](mariadb-profile.md) |
| PostgreSQL Profile | `DB-PGSQL` | Draft | Authoring Complete | 7 | [postgresql-profile.md](postgresql-profile.md) |
| Microsoft SQL Server Profile | `DB-MSSQL` | Draft | Authoring Complete | 7 | [mssql-profile.md](mssql-profile.md) |
| Oracle Database Profile | `DB-ORACLE` | Draft | Authoring Complete | 7 | [oracle-profile.md](oracle-profile.md) |
| MongoDB Profile | `DB-MONGODB` | Draft | Authoring Complete | 7 | [mongodb-profile.md](mongodb-profile.md) |
| **Domain Total** | | | | **147** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 21 security documents · 147 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 126 · `Recommended`: 21 · `Advanced`: 0 |
| **Verification types** | `Automated`: 136 · `Hybrid`: 0 · `Manual`: 11 |
| **Related environment profiles** | [`production-database.md`](../profiles/production-database.md), [`saas-multi-tenant-platform.md`](../profiles/saas-multi-tenant-platform.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| OWASP ASVS | v5.0.0 | V1.2 Injection Prevention, V14 Data Protection, V12 Secure Communication, V16 Security Logging and Error Handling. |
| OWASP Top 10 | 2025 | A02 Security Misconfiguration, A05 Injection, A04 Cryptographic Failures. |
| OWASP Cheat Sheet Series | — | SQL Injection Prevention, Database Security, and MySQL, PostgreSQL and MongoDB cheat sheets. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | AC, IA, SC, AU and CP families applied to database systems. |
| NIST SP 800-52 Rev. 2 | Aug 2019 | TLS configuration for database connections. **Status: under review.** |
| IETF RFC 9846 | Jul 2026 | TLS 1.3 for in-transit encryption. |
| CIS Benchmarks | per product | MySQL, MariaDB, PostgreSQL, Microsoft SQL Server, Oracle Database and MongoDB configuration baselines. Referenced as **alignment** only — the benchmark text is member-gated and is not reproduced. |
| Vendor documentation | per product | Oracle, Microsoft, PostgreSQL, MySQL, MariaDB and MongoDB official security and configuration guides. |

## Development Notes

- **Injection prevention is split by layer.** The database-side defence (least privilege for
  the application account, no `EXECUTE` on arbitrary routines, restricted dynamic SQL) is
  distinct from the application-side defence (parameterised queries). Both are specified;
  neither is presented as sufficient alone.
- **Administrative separation is a first-class control.** Separating the account used for
  schema administration from the account used by the application, and from the account used
  by the monitoring tooling, prevents a single compromise from reaching every layer.
- **Dynamic SQL and stored procedures get their own treatment.** Both are legitimate tools
  and both are common injection vectors. The checklists state how to permit them safely
  rather than banning them by default.
- **Version dependence is explicit.** A configuration parameter is stated together with the
  product and major version it applies to, because defaults and parameter names change
  between major versions.

## Related Domains

- [04 · Web Application Security](../04-web-application-security/index.md) — the
  application-side half of injection prevention and the origin of database traffic.
- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — APIs that
  expose database-backed objects directly.
- [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md) —
  the general framework for the database backup requirements specified here.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — storage of
  database encryption keys and connection credentials.
