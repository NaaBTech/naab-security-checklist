# Database Sensitive Data Protection Checklist

## Metadata

- **Checklist ID:** DB-DATA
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

Enterprise databases store vast quantities of sensitive, confidential, and highly regulated data assets—such as Personally
Identifiable Information (PII), Payment Card Industry data (PCI-DSS PAN), protected health information (ePHI), financial records,
and authentication secrets. Defending these assets requires specialized, data-centric safeguards that protect records even when
broad storage and network perimeters are breached or when developers, analysts, and test environments require access to database schemas.
This checklist provides verifiable technical requirements for database-level sensitive data protection. It covers automated data
classification cataloging, Dynamic Data Masking (DDM), static data obfuscation for non-production environments, automated data
retention purging, tokenization, Row-Level and Column-Level Security (RLS/CLS), and shadow data discovery.

## 2. Scope

**In scope**

- Automated identification, tagging, and cataloging of sensitive database columns and document attributes.
- Dynamic Data Masking (DDM) preventing unprivileged query users from viewing sensitive plaintext data.
- Static data masking, obfuscation, and pseudonymization for development, QA, and staging database refreshes.
- Automated data retention enforcement, partitioning, and cryptographic purging of expired records.
- Tokenization, format-preserving encryption (FPE), and surrogate identifier substitution.
- Fine-grained Row-Level Security (RLS) and Column-Level Security (CLS) access controls.
- Continuous discovery of unclassified sensitive data elements, shadow columns, and uncataloged test schemas.

**Out of scope**

- Full volume and tablespace encryption at rest is detailed in [`encryption-at-rest.md`](encryption-at-rest.md).
- Application-layer field projection and mass assignment filtering are governed in Domain 05 (`API-OUTPUT`).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Protecting sensitive database records requires implementing security directly at the data object and schema layers:

1. **Dynamic Data Masking (DDM):** Native DDM (e.g., SQL Server Dynamic Data Masking, Oracle Data Redaction, PostgreSQL masking
   views) intercepts queries on the fly, replacing sensitive values (such as SSNs `XXX-XX-1234` or emails `a***@example.com`) with
   masked equivalents for users lacking explicit `UNMASK` privileges, without altering the underlying disk data.
2. **Static Masking for Test Environments:** Production databases must never be cloned directly to development or QA environments in
   plaintext. Static data masking permanently transforms real sensitive records into synthetically generated, structurally valid
   pseudonymized data before database dumps are delivered to non-production clusters.
3. **Data Retention and Cryptographic Erasure:** Regulatory frameworks (GDPR, CCPA) mandate that sensitive records are retained strictly
   as long as legally necessary. Automated partitioning and purging routines delete expired records, while cryptographic erasure ensures
   deleted partition keys cannot be recovered.
4. **Row-Level Security (RLS):** RLS attaches security predicate functions directly to tables, dynamically filtering query result sets
   based on the executing session user's tenant ID, role, or geographical division, preventing unauthorized horizontal data access.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

- Administrative query privileges on database catalogs to inspect masking rules and security policies.
- Access to data dictionary metadata views (`sys.masked_columns`, `ALL_REDACTION_POLICIES`, `information_schema`).
- Multiple test database accounts representing masked unprivileged roles and privileged `UNMASK` administrators.
- Access to database staging and QA environments to verify static masking and de-identification pipelines.
- Execution of sample `SELECT` statements across sensitive tables to evaluate dynamic masking behavior.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-DATA-001 Automated Sensitive Data Discovery and Schema Classification Tagging

- **Requirement:** Database schemas MUST implement and maintain formal sensitive data classification metadata. Organizations MUST
  deploy automated classification discovery scanners to catalog all columns, fields, and document attributes storing Personally
  Identifiable Information (PII), payment data (PCI-DSS), healthcare records (HIPAA), or credentials. Discovered fields MUST be tagged
  with standardized classification attributes (e.g., SQL Server `ADD SENSITIVITY CLASSIFICATION`, AWS Macie, or custom data catalog
  extended properties).
- **Security Objective:** Maintain a complete, accurate inventory of all sensitive data elements across the database estate to guide
  the application of encryption, masking, and auditing controls.
- **Risk:** Without automated data classification, security teams are unaware of shadow tables or newly added columns storing sensitive
  customer data, leaving them unprotected by encryption or access controls.
- **Applicability:** All relational and document databases storing corporate or customer information.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query `SELECT schema_name, table_name, column_name, label, information_type FROM sys.sensitivity_classifications;`.
  2. In PostgreSQL / MySQL, query table comments or catalog metadata for classification tags (e.g., `pg_description`).
  3. Review the automated data discovery pipeline (e.g., Microsoft Purview, AWS Glue DataBrew, open-source classifiers); confirm scans
     execute at least quarterly.
  4. Compare the discovered sensitive column inventory against the current audit and masking configuration; verify 100% coverage.
- **Expected Result:** Sensitive columns are cataloged, classified, and tagged with sensitivity metadata in the database catalog.
- **Evidence:** Query outputs from sensitivity classification catalog views and data catalog discovery reports.
- **Remediation:** Execute sensitivity classification commands on identified sensitive columns (e.g., `ADD SENSITIVITY CLASSIFICATION TO
  dbo.Users.SSN WITH (LABEL = 'Confidential - PII', INFORMATION_TYPE = 'National ID');`).
- **References:** NIST SP 800-53 Rev. 5, RA-2, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.1.1, V14.1.2 — <https://asvs.owasp.org/>

### DB-DATA-002 Dynamic Data Masking (DDM) for Unprivileged Query Access

- **Requirement:** Database engines MUST enforce Dynamic Data Masking (DDM) on columns containing sensitive personal identifiers,
  phone numbers, email addresses, credit card numbers, and banking details. Queries executed by general application users, support
  analysts, customer service representatives, and reporting tools MUST return masked, redacted, or partially obfuscated values.
  The privilege to view unmasked data (`UNMASK` in SQL Server, `EXEMPT REDACTION POLICY` in Oracle) MUST be restricted strictly to
  designated, audited administrative roles with explicit business justification.
- **Security Objective:** Obfuscate sensitive data in query results in real time, preventing unprivileged users and compromised frontend
  queries from viewing sensitive records while preserving query filtering and join capabilities.
- **Risk:** Granting unmasked read access to database columns allows unauthorized support staff, external contractors, or SQL injection
  vulnerabilities to expose entire customer datasets in cleartext.
- **Applicability:** All database tables and columns storing sensitive customer or employee attributes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In SQL Server, query `sys.masked_columns` and inspect `masking_function` for sensitive fields.
  2. In Oracle, query `ALL_REDACTION_POLICIES` and `ALL_REDACTION_VALUES`.
  3. Execute a `SELECT` statement on a masked column using an unprivileged application role connection; verify that values are returned
     masked (e.g., `XXXX-XXXX-XXXX-1234` or `a***@example.com`).
  4. Execute the same query using a privileged role with `UNMASK` rights; verify that plaintext data is returned.
  5. Check database audit logs to confirm that unmasked query executions are logged with the executing identity.
- **Expected Result:** Unprivileged queries return masked data; unmasking requires explicit, audited administrative grants.
- **Evidence:** Masking policy catalog definitions and test query execution outputs comparing masked vs unmasked results.
- **Remediation:** Apply dynamic masking rules to sensitive columns
  (e.g., `ALTER TABLE Users ALTER COLUMN SSN ADD MASKED WITH (FUNCTION = 'partial(0,"XXX-XX-",4)');`).
- **References:** NIST SP 800-53 Rev. 5, AC-3, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.2.6 — <https://asvs.owasp.org/>

### DB-DATA-003 Static Data Masking and De-Identification for Non-Production Environments

- **Requirement:** Production database copies, backups, and snapshot dumps MUST NOT be restored into development, QA, testing, or
  analytics environments without prior static data masking, irreversibly obfuscating or pseudonymizing all sensitive records.
  The static masking pipeline MUST permanently overwrite personal identifiers, addresses, contact details, authentication credentials,
  and payment attributes with structurally valid synthetic data while preserving relational integrity and data distributions.
- **Security Objective:** Eliminate production sensitive data from lower-trust development and staging environments, mitigating the
  risk of developer workstation compromise or testing cluster leaks.
- **Risk:** Development and test environments routinely operate with weaker access controls, shared credentials, and broader network
  exposure; copying unmasked production data to test clusters is a primary cause of major data breaches.
- **Applicability:** All non-production environments refreshed from production database sources.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the database refresh and staging pipeline automation (e.g., Delphix, Redgate Data Masker, custom ETL masking scripts).
  2. Query sensitive tables in the QA/staging database (e.g., `SELECT email, ssn, phone, credit_card FROM users LIMIT 10;`).
  3. Verify that all returned values are synthetic, pseudonymized strings and do not match any live production customer records.
  4. Confirm that user password hashes in the test database are overwritten with fixed, dummy hash values.
  5. Verify that the static masking pipeline runs within an isolated environment before test database access is granted.
- **Expected Result:** Non-production databases contain 100% synthetic or masked data; production sensitive records are absent.
- **Evidence:** Masking ETL job configurations and sample query results from test environments demonstrating obfuscation.
- **Remediation:** Deploy automated static data masking tools in the database backup refresh pipeline; mandate that unmasked production
  dumps are blocked from entering non-production VPCs.
- **References:** NIST SP 800-53 Rev. 5, SC-28, SI-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks/>; OWASP ASVS v5.0.0, V14.1.2, V14.2.4 —
  <https://asvs.owasp.org/>

### DB-DATA-004 Automated Data Retention, Archiving, and Cryptographic Purging

- **Requirement:** Database systems MUST enforce automated data lifecycle policies that archive or purge customer records, historical
  audit trails, and transaction logs that exceed documented regulatory retention limits (e.g., GDPR right-to-be-forgotten, financial
  7-year retention). Purging routines MUST execute irreversible data deletion (e.g., `DROP PARTITION`, secure vacuuming, or cryptographic
  erasure of per-tenant encryption keys). Empty disk blocks previously holding purged data MUST NOT be recoverable from storage media.
- **Security Objective:** Minimize data liability and comply with legal retention mandates by ensuring expired personal records are
  systematically eliminated from production and backup storage.
- **Risk:** Retaining sensitive data indefinitely exponentially expands the blast radius of data breaches and exposes the organization
  to severe regulatory penalties under data privacy laws.
- **Applicability:** All databases storing personal, financial, or regulated records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automated retention job definitions (e.g., pg_partman retention policies, scheduled partitioning drop scripts, cron jobs).
  2. Query database tables for records exceeding maximum retention thresholds
     (e.g., `SELECT count(*) FROM user_logs WHERE created_at < NOW() - INTERVAL '3 years';`).
  3. Confirm that zero rows older than the documented retention period exist in active tables.
  4. Verify that tablespace vacuuming or space reclamation routines (`VACUUM FULL`, `OPTIMIZE TABLE`) execute following mass deletions
     to overwrite storage pages.
- **Expected Result:** Expired records are automatically purged or archived; active tables enforce retention boundaries.
- **Evidence:** Retention job schedules, partitioning drop logs, and database row count verification queries.
- **Remediation:** Implement time-based table partitioning (e.g., range partitioning by month) and configure automated jobs to drop
  expired partitions (`DROP TABLE partition_old;`).
- **References:** NIST SP 800-53 Rev. 5, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V14.2.7 — <https://asvs.owasp.org/>

### DB-DATA-005 Tokenization and Surrogate Identifier Substitution

- **Requirement:** Databases storing high-risk sensitive data (such as primary account numbers, bank routing numbers, or national
  identifiers) SHOULD replace plaintext values with irreversible, non-sensitive tokens or surrogate UUIDs before storage. The mapping
  vault between tokens and real data MUST be isolated in a dedicated, hardware-secured tokenization engine governed by independent
  access controls. Tokenized values MUST preserve format and data type constraints where required for application compatibility.
- **Security Objective:** De-scope the database from regulatory compliance boundaries (such as PCI-DSS) and eliminate exposure of
  raw payment and national identification numbers.
- **Risk:** Storing raw primary account numbers or social security numbers directly in general application tables makes every database
  query a compliance audit point and exposes catastrophic data in any database dump.
- **Applicability:** Payment processing and high-assurance identity verification databases.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect table schemas storing payment or identity data; verify that fields store surrogate tokens (UUIDs or random strings) rather
     than raw card or national identity numbers.
  2. Attempt a query on the payment table; confirm that the card number column contains tokenized strings (e.g., `tok_1N4b...`).
  3. Verify that the tokenization engine (e.g., HashiCorp Vault Transform Secrets Engine, dedicated PCI token vault) operates in an
     isolated VPC with strict mTLS authentication.
  4. Verify that the database service account possesses zero access to the token de-tokenization API.
- **Expected Result:** High-risk attributes are replaced with tokens; raw sensitive numbers never enter general database tables.
- **Evidence:** Schema DDL definitions, sample query results displaying tokenized attributes, and token vault network architecture diagrams.
- **Remediation:** Integrate an external tokenization service (e.g., HashiCorp Vault FPE/Tokenization, Stripe tokenization) and replace
  sensitive column values with generated tokens.
- **References:** NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS
  Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; OWASP ASVS v5.0.0, V14.1.2, V14.2.4 —
  <https://asvs.owasp.org/>

### DB-DATA-006 Row-Level Security (RLS) and Column-Level Security (CLS) Enforcement

- **Requirement:** Multi-tenant databases, shared schema environments, and role-segregated applications MUST enforce Row-Level
  Security (RLS) and Column-Level Security (CLS) directly at the database engine layer. Database security policies MUST dynamically
  restrict query result sets based on session variables (e.g., tenant ID, user role, organization unit), preventing unauthorized
  horizontal data browsing across tenant boundaries even if application-level WHERE clauses are omitted.
- **Security Objective:** Provide defense-in-depth against broken object-level authorization (BOLA) and multi-tenant data leakage by
  enforcing tenant isolation natively within the database query execution planner.
- **Risk:** Relying solely on application-level filtering (`WHERE tenant_id = ?`) leads to catastrophic tenant data leakage whenever
  a developer forgets a WHERE clause or an attacker exploits a BOLA API vulnerability.
- **Applicability:** All multi-tenant SaaS databases and applications with role-based data partitioning.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In PostgreSQL, verify `ALTER TABLE <name> ENABLE ROW LEVEL SECURITY;` and inspect `pg_policy` catalog entries.
  2. In SQL Server, query `sys.security_policies` and `sys.security_predicates` to verify active security filter predicates.
  3. In Oracle, query `ALL_POLICIES` to verify Virtual Private Database (VPD) policy definitions.
  4. Connect as a test user belonging to Tenant A; execute `SELECT * FROM tenant_documents;` without a `WHERE` clause.
  5. Verify that the query returns records belonging strictly to Tenant A; confirm records from Tenant B are completely invisible.
- **Expected Result:** Database engine natively restricts query results to authorized rows and columns based on session context.
- **Evidence:** RLS policy definitions in database catalogs and test query execution transcripts demonstrating tenant isolation.
- **Remediation:** Enable Row-Level Security on multi-tenant tables (e.g., `ALTER TABLE accounts ENABLE ROW LEVEL SECURITY; CREATE POLICY
  tenant_isolation ON accounts USING (tenant_id = current_setting('app.current_tenant')::uuid);`).
- **References:** NIST SP 800-53 Rev. 5, AC-3, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/>

### DB-DATA-007 Continuous Discovery of Shadow Columns and Uncataloged Schemas

- **Requirement:** Organizations MUST deploy automated, scheduled discovery scans to detect uncataloged shadow tables, temporary
  scratch tables (`tmp_*`, `backup_*`, `test_*`), unclassified sensitive columns, and orphaned database dumps across database instances.
  Scans MUST evaluate schema drift between production databases and code migration repositories, alerting security teams when new
  unclassified columns storing sensitive data patterns are introduced without appropriate classification tags and masking controls.
- **Security Objective:** Prevent the accumulation of unmanaged, forgotten sensitive data tables that bypass standard access controls,
  backup encryption, and retention policies.
- **Risk:** Developers often create temporary copy tables (`users_backup_2026`, `temp_export`) during maintenance operations; if left
  unmanaged, these shadow tables persist indefinitely without masking or access restrictions, becoming prime targets for attackers.
- **Applicability:** All production and staging database environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automated schema monitoring and drift detection configurations (e.g., Prisma, Flyway drift detect, custom catalog crawlers).
  2. Query database catalogs for temporary and shadow naming patterns:
     `SELECT table_name FROM information_schema.tables`
     `WHERE table_name ILIKE '%tmp%' OR table_name ILIKE '%bak%' OR table_name ILIKE '%copy%';`
  3. Verify that identified temporary tables older than 7 days trigger automated cleanup alerts or deletion tasks.
  4. Compare active schema column definitions against the registered data classification catalog; verify zero uncataloged columns.
- **Expected Result:** Shadow and temporary tables are identified and cleaned up automatically; new columns are cataloged promptly.
- **Evidence:** Catalog search queries, schema drift scan execution reports, and automated cleanup alerts.
- **Remediation:** Implement automated weekly catalog scans flagging tables matching temporary patterns, and enforce schema review
  checklists in CI/CD migration pipelines.
- **References:** NIST SP 800-53 Rev. 5, CM-6, CM-8, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-DATA-001 | Automated Sensitive Data Discovery and Schema Classification Tagging | Required | NOT-TESTED | | | | |
| DB-DATA-002 | Dynamic Data Masking (DDM) for Unprivileged Query Access | Required | NOT-TESTED | | | | |
| DB-DATA-003 | Static Data Masking and De-Identification for Non-Production Environments | Required | NOT-TESTED | | | | |
| DB-DATA-004 | Automated Data Retention, Archiving, and Cryptographic Purging | Required | NOT-TESTED | | | | |
| DB-DATA-005 | Tokenization and Surrogate Identifier Substitution | Recommended | NOT-TESTED | | | | |
| DB-DATA-006 | Row-Level Security (RLS) and Column-Level Security (CLS) Enforcement | Required | NOT-TESTED | | | | |
| DB-DATA-007 | Continuous Discovery of Shadow Columns and Uncataloged Schemas | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

**Related checklists**

- [database-access-control.md](database-access-control.md) (`DB-ACCESS`)
- [database-privilege-management.md](database-privilege-management.md) (`DB-PRIV`)
- [encryption-at-rest.md](encryption-at-rest.md) (`DB-ENCREST`)
- [`database-auditing.md`](database-auditing.md) (`DB-AUDIT`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
