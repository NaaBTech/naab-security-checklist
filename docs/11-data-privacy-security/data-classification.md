# Data Classification Checklist

## Metadata

- **Checklist ID:** DPB-CLASS
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise data platforms, cloud object stores, databases, SaaS
  collaboration suites, and application schemas
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Controls for encryption, access restriction, masking, retention, and disposal cannot operate
consistently unless an organization first knows what data it holds and what harm its disclosure,
alteration, or loss would cause. Unclassified repositories allow sensitive personal data, payment
records, and intellectual property to accumulate in general-purpose buckets, shared drives, and
analytics tables without matching safeguards.

This checklist establishes verifiable requirements for data classification taxonomy, automated
discovery, machine-readable labelling, unstructured repository coverage, schema-change gating, and
periodic reclassification aligned with NIST SP 800-53 Rev. 5 (`RA-2`), NIST SP 800-122, and OWASP
ASVS v5.0.0 (`V14.1.1`).

## 2. Scope

**In scope**

- Formal data classification taxonomy and protection-level handling matrix (`DPB-CLASS-001`)
- Authoritative sensitive data discovery and inventory reconciliation (`DPB-CLASS-002`)
- Machine-readable sensitivity labelling and metadata propagation (`DPB-CLASS-003`)
- Automated classification of unstructured storage and collaboration repositories (`DPB-CLASS-004`)
- Mandatory classification at data creation and schema change gates (`DPB-CLASS-005`)
- Periodic reclassification and declassification review (`DPB-CLASS-006`)

**Out of scope**

- Database schema column-tagging mechanics — see
  [Database Sensitive Data Protection](../06-database-security/sensitive-data-protection.md) (`DB-DATA-001`)
- Mapping each protection level to specific technical controls and client/server safeguards — see
  [Sensitive Data Protection](sensitive-data-protection.md) (`DPB-SENSITIVE`)
- Cryptographic algorithm selection and key custody — see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All corporate and production environments storing structured or unstructured data (`DPB-CLASS-001`,
  `DPB-CLASS-002`, `DPB-CLASS-006`).
- Cloud object storage, enterprise SaaS collaboration suites, and document repositories
  (`DPB-CLASS-003`, `DPB-CLASS-004`).
- Software delivery pipelines and database schema change workflows (`DPB-CLASS-005`).

## 4. Prerequisites

- **Access required:** Read-only access to the enterprise data classification policy, data catalog,
  cloud DSPM/discovery tooling (e.g., AWS Macie, Microsoft Purview, Google Cloud Sensitive Data
  Protection), schema migration repositories, and DLP label configurations.
- **Permissions:** Security auditor read permissions across data catalogs, object storage metadata,
  and repository CI checks.
- **Preparation:** Obtain the organization's authoritative data taxonomy and the list of regulated
  data categories (personal data, payment card data, health records, credentials) in scope.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the data
  governance and system owners within the agreed scope.

### Verification safety

- Policy inspection, catalog metadata queries, and label configuration reviews are passive and safe
  to execute against production governance planes.
- Automated discovery scans on large production object buckets or databases consume read IOPS and
  API quota; confirm scan schedules and throttling windows with platform owners before triggering
  on-demand jobs.

## 5. Security Checklist

### DPB-CLASS-001 Formal Data Classification Taxonomy and Handling Matrix

- **Requirement:** Organizations MUST maintain a formal data classification taxonomy defining clear,
  mutually exclusive sensitivity tiers (such as Public, Internal, Confidential, and Restricted / Highly
  Confidential), explicit criteria for assigning personal data and regulated attributes (including
  encoded payloads such as Base64 tokens or JWT claims), and a handling matrix specifying minimum
  storage, transmission, logging, retention, and disposal expectations per tier.
- **Security Objective:** Establish uniform rules so engineers, administrators, and automated systems
  apply consistent protections commensurate with data impact.
- **Risk:** Without a clear taxonomy and handling matrix, engineering teams apply inconsistent ad-hoc
  safeguards, leaving sensitive customer attributes unprotected or conflating public and internal data.
- **Applicability:** All business units, applications, and infrastructure environments processing or
  storing organizational or user data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the published data classification standard and verify that each tier defines unambiguous
     inclusion rules, concrete examples (PII, authentication secrets, financial records, encoded tokens),
     and designated data-owner roles.
  2. Verify the handling matrix maps every tier to concrete expectations across storage, transit,
     logging, access review, retention, and disposal.
  3. Confirm the standard accounts for applicable privacy and sector obligations by name without
     leaving regulated categories unclassified.
- **Expected Result:** An approved, current data classification taxonomy and handling matrix exist
  with complete tier-to-control mappings covering all data categories in scope.
- **Evidence:** Approved data classification standard, handling matrix document, and annual sign-off
  record.
- **Remediation:** Author and ratify a tiered classification policy covering structured, unstructured,
  and encoded data, then publish the tier handling matrix in developer onboarding documentation.
- **References:** NIST SP 800-53 Rev. 5, RA-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-122, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/122/final>; OWASP ASVS v5.0.0-V14.1.1 —
  <https://asvs.owasp.org/>; CIS Controls v8.1, Control 3 (Data Protection) —
  <https://www.cisecurity.org/controls>

### DPB-CLASS-002 Authoritative Sensitive Data Discovery and Inventory Reconciliation

- **Requirement:** Organizations MUST operate automated sensitive data discovery across production
  databases, cloud object stores, and data lakes to maintain an authoritative data inventory mapping
  each data store, dataset owner, data category, and sensitivity tier. Uncataloged or shadow stores
  discovered during scans MUST be reconciled into the inventory or remediated within defined SLAs.
- **Security Objective:** Ensure no unknown or shadow data repository escapes classification,
  monitoring, or lifecycle governance.
- **Risk:** Shadow exports, forgotten analytics sandboxes, and uncataloged object buckets frequently
  accumulate sensitive personal data outside security oversight and become primary breach targets.
- **Applicability:** Cloud accounts, data warehouses, relational/NoSQL estates, and shared storage
  services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automated discovery configurations across cloud accounts (for example, AWS Macie
     classification jobs, GCP Cloud DLP inspection triggers, or Microsoft Purview scans):

     ```bash
     aws macie2 list-classification-jobs --filter-criteria '{"includes":[{"key":"jobStatus","values":["RUNNING","PAUSED"]}]}'
     ```

  2. Export the enterprise data inventory and verify that every active production database and storage
     account has a named owner, last-scanned timestamp, and assigned classification tier.
  3. Cross-reference billing or asset inventories (all S3 buckets, RDS instances, GCS buckets, Azure
     storage accounts) against the data inventory to detect uncataloged repositories.
- **Expected Result:** Automated discovery runs continuously or on a scheduled cadence across active
  estates, and zero production data stores remain uncataloged or unowned.
- **Evidence:** Discovery job status exports, enterprise data catalog extract, and cloud asset vs.
  inventory reconciliation report.
- **Remediation:** Enable automated discovery across all production storage accounts, onboard missing
  repositories into the data catalog with designated owners, and decommission orphaned stores.
- **References:** NIST Privacy Framework v1.1 (ID.IM-P, CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>; NIST SP 800-53 Rev. 5, CM-8,
  RA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0-V14.1.1 —
  <https://asvs.owasp.org/>

### DPB-CLASS-003 Machine-Readable Sensitivity Labelling and Metadata Propagation

- **Requirement:** Sensitive files, cloud storage objects, and structured datasets MUST carry
  persistent, machine-readable classification labels (such as Microsoft Purview sensitivity labels,
  cloud object tags/labels, or data catalog taxonomy tags) that propagate across downstream copies
  and policy enforcement engines. Automated access, encryption, and DLP policies MUST evaluate
  these labels rather than relying solely on manual folder naming.
- **Security Objective:** Enable policy engines across storage, DLP, and IAM systems to enforce
  protection consistently as data moves between platforms.
- **Risk:** When classification exists only in spreadsheets or filenames, automated controls cannot
  distinguish regulated files from low-risk assets when data is copied, synced, or shared.
- **Applicability:** Enterprise productivity suites, cloud object storage, data catalogs, and DLP
  policy engines.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect cloud storage tags and enterprise sensitivity label policies to verify standardized
     machine-readable label identifiers (`Sensitivity=Restricted`, `PII=True`).
  2. Sample newly exported files and derived datasets in staging or test repositories to confirm
     sensitivity metadata persists across file export, ETL, or bucket replication.
  3. Inspect at least two enforcement rules (DLP or IAM attribute-based access policies) and verify
     their conditions reference the standardized sensitivity label key/value.
- **Expected Result:** Sensitivity labels are machine-readable, standardized, preserved across
  downstream derivations, and consumed directly by automated enforcement rules.
- **Evidence:** Label schema definitions, sample object metadata exports, and DLP/ABAC policy snippets
  matching on label attributes.
- **Remediation:** Standardize classification label schemas across identity, storage, and DLP
  platforms, configure ETL pipelines to preserve lineage tags, and bind IAM/DLP rules to label values.
- **References:** NIST SP 800-53 Rev. 5, AC-16, MP-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-CLASS-004 Automated Classification of Unstructured Storage and Collaboration Repositories

- **Requirement:** Unstructured collaboration repositories (object buckets, shared drives, wikis,
  ticketing attachments, and chat file stores) MUST undergo automated content inspection to detect
  and classify unmarked documents containing PII, financial identifiers, or credentials, applying
  remediation actions (auto-labelling, owner quarantine notification, or restricted sharing) upon
  detection.
- **Security Objective:** Prevent sensitive records uploaded by staff or customers into informal tools
  from remaining exposed with organization-wide link sharing.
- **Risk:** Spreadsheets, CSV dumps, and support attachments containing customer PII frequently bypass
  structured database controls and are leaked through over-broad collaboration link permissions.
- **Applicability:** Shared file servers, cloud object buckets, Google Workspace / Microsoft 365
  drives, and support ticketing systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect auto-labelling and repository DLP policies covering email attachments, shared drives,
     and object buckets to confirm active classifiers for national IDs, payment cards, credentials, and
     health/personal data patterns.
  2. Review recent scan logs from the collaboration and storage classifiers to verify alerts and
     automated restricted-sharing actions trigger on unmarked uploads.
  3. In a non-production test workspace, upload a synthetic test pattern (never real PII) matching a
     classified pattern and verify automatic detection and label/policy enforcement.
- **Expected Result:** Automated classifiers inspect unstructured repositories, apply sensitivity
  labels or quarantine actions, and restrict public/external sharing on sensitive matches.
- **Evidence:** Auto-labelling configuration exports, classifier execution metrics, and synthetic test
  trigger logs.
- **Remediation:** Enable content-inspection auto-labelling across unstructured collaboration platforms
  and configure default sharing restrictions for newly classified items.
- **References:** NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>;
  NIST SP 800-53 Rev. 5, MP-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Control 3 — <https://www.cisecurity.org/controls>

### DPB-CLASS-005 Mandatory Classification at Data Creation and Schema Change Gates

- **Requirement:** Software delivery and data engineering workflows MUST require explicit data
  classification metadata whenever a new storage resource, API payload field carrying user attributes,
  analytics event, or database table/column is introduced. Schema or IaC pull requests lacking
  documented sensitivity metadata MUST be flagged before production deployment.
- **Security Objective:** Shift classification left to design and pull-request time rather than relying
  exclusively on post-hoc scanning after data accumulates.
- **Risk:** Without creation-time gates, new telemetry events and database columns collect sensitive
  personal attributes silently without retention, masking, or access-control inheritance.
- **Applicability:** CI/CD schema migration repositories, data warehouse dbt/SQL models, telemetry
  schemas, and IaC storage definitions.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect CI/CD pull request checks and IaC policy-as-code rules (e.g., OPA/Rego or repository
     linters) covering Terraform/Bicep storage modules and schema migration files.
  2. Verify that new tables, telemetry schemas, or storage buckets require a classification tag or
     schema annotation before merge/deployment.
  3. Review a sample of five recent schema or storage-resource pull requests to confirm classification
     metadata was recorded prior to deployment.
- **Expected Result:** Storage provisioning and schema evolution workflows enforce classification
  metadata prior to production merge, verified across recent deployment history.
- **Evidence:** CI policy check definitions, PR template requirements, and sampled merged schema PRs
  showing populated classification tags.
- **Remediation:** Add required classification tag validation to IaC policy checks and schema review
  linters, blocking unannotated tables, buckets, and tracking events.
- **References:** NISTIR 8062, Section 3 — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>;
  OWASP ASVS v5.0.0-V14.1.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, CM-3, RA-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-CLASS-006 Periodic Reclassification and Declassification Review

- **Requirement:** Data owners MUST review classification assignments at least annually and upon
  material changes in regulatory scope, dataset aggregation, or third-party sharing to verify whether
  sensitivity tiers must be elevated (for example due to linkage risk or newly regulated attributes)
  or formally downgraded after verified de-identification or expiry of confidentiality windows.
- **Security Objective:** Keep classification accurate over time as data combinations change risk or
  legacy secrets expire.
- **Risk:** Aggregating multiple low-sensitivity attributes creates high-risk personal profiles that
  remain under-protected if classification stays static; conversely, mislabelled non-sensitive data
  bloats operational exceptions.
- **Applicability:** All cataloged datasets in the enterprise data inventory.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect data catalog governance logs and annual review records to confirm data owners attested
     to dataset classifications within the past 12 months.
  2. Verify that dataset joins or analytics enrichments combining previously separate personal or
     behavioral feeds trigger classification re-evaluation.
  3. Confirm that any downgrade from `Restricted` or `Confidential` to a lower tier records explicit
     justification and verification evidence (such as de-identification verification per `DPB-ANON`).
- **Expected Result:** Active datasets carry current owner attestations within the review window,
  elevation rules apply to high-risk enrichments, and downgrades carry auditable approval.
- **Evidence:** Data catalog attestation logs, reclassification change tickets, and downgrade approval
  records.
- **Remediation:** Schedule automated annual classification attestation workflows in the data catalog
  and mandate re-evaluation whenever datasets are joined or externally published.
- **References:** NIST SP 800-53 Rev. 5, RA-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (GV.RM-P,
  ID.RA-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-CLASS-001 | Formal Data Classification Taxonomy and Handling Matrix | Required | NOT-TESTED | | | | |
| DPB-CLASS-002 | Authoritative Sensitive Data Discovery and Inventory Reconciliation | Required | NOT-TESTED | | | | |
| DPB-CLASS-003 | Machine-Readable Sensitivity Labelling and Metadata Propagation | Recommended | NOT-TESTED | | | | |
| DPB-CLASS-004 | Automated Classification of Unstructured Storage and Collaboration Repositories | Required | NOT-TESTED | | | | |
| DPB-CLASS-005 | Mandatory Classification at Data Creation and Schema Change Gates | Recommended | NOT-TESTED | | | | |
| DPB-CLASS-006 | Periodic Reclassification and Declassification Review | Recommended | NOT-TESTED | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-122, _Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)_ (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- NISTIR 8062, _An Introduction to Privacy Engineering and Risk Management in Federal Systems_
  (2017) — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard, v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls, v8.1 — <https://www.cisecurity.org/controls> —
  PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
