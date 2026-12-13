# Personal Data Protection Checklist

## Metadata

- **Checklist ID:** DPB-PRIVACY
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Organizations, applications, data warehouses, consent platforms, and
  third-party data processors handling personal data
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Handling Personally Identifiable Information (PII) and personal data carries specific architectural
and operational obligations beyond general confidentiality: knowing why personal data is processed,
binding collection to a documented purpose, respecting user consent withdrawals, fulfilling access and
erasure requests across distributed data stores, and governing cross-border data transfers. Without
technical enforcement, privacy commitments remain paper promises contradicted by backend pipelines.

This checklist specifies technical and operational verification requirements for personal data
governance aligned with NIST Privacy Framework v1.1, NIST SP 800-53 Rev. 5 (`PT` family), NIST
SP 800-122, and ISO/IEC 27701:2025, with named regulatory cross-references (such as Regulation (EU)
2016/679 (GDPR)) strictly for scope identification and **not** as legal advice.

## 2. Scope

**In scope**

- Record of Processing Activities (RoPA) and personal data flow inventory (`DPB-PRIVACY-001`)
- Purpose limitation and processing basis binding across pipelines (`DPB-PRIVACY-002`)
- Granular consent capture, withdrawal propagation, and auditability (`DPB-PRIVACY-003`)
- Automated data subject access and portability request fulfillment (`DPB-PRIVACY-004`)
- Verified erasure and rectification propagation across downstream stores (`DPB-PRIVACY-005`)
- Cross-border personal data transfer inventory and technical safeguard verification (`DPB-PRIVACY-006`)

**Out of scope**

- Legal interpretation of privacy statutes, contractual clauses, or regulatory adequacy decisions
  (consult qualified legal counsel)
- Data retention schedules and backup sanitization mechanics — see
  [Data Retention](data-retention.md) (`DPB-RETENTION`) and
  [Secure Data Disposal](secure-data-disposal.md) (`DPB-DISPOSAL`)
- De-identification math and differential privacy evaluations — see
  [Data Anonymization and Pseudonymization](data-anonymization-and-pseudonymization.md) (`DPB-ANON`)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All systems, applications, and sub-processors collecting, storing, transmitting, or analyzing
  personal data (`DPB-PRIVACY-001`, `DPB-PRIVACY-002`, `DPB-PRIVACY-005`).
- User-facing applications and marketing/telemetry flows relying on user consent (`DPB-PRIVACY-003`).
- Systems serving individuals covered by data subject access, portability, or erasure rights
  (`DPB-PRIVACY-004`, `DPB-PRIVACY-005`).
- Distributed cloud deployments, CDNs, support tools, and third-party SaaS processors transferring
  personal data across jurisdictions (`DPB-PRIVACY-006`).

## 4. Prerequisites

- **Access required:** Read-only access to the Record of Processing Activities (RoPA), consent
  management platform (CMP), data subject request (DSR) orchestration workflows, ETL/pipeline DAGs,
  and vendor/sub-processor inventory.
- **Permissions:** Security and privacy auditor read permissions across DSR tooling, CMP logs, API
  service configurations, and cloud region/egress policies.
- **Preparation:** Obtain the current RoPA, privacy notices, sub-processor list, and DSR SLA metrics.
  Set up dedicated test user accounts in staging for consent and DSR workflow verification.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the system,
  data, and privacy governance owners within the agreed scope.

### Verification safety

- Reviewing RoPA entries, CMP settings, and cloud region configurations is passive and safe.
- End-to-end DSR access/export/erasure tests MUST target synthetic test accounts in staging (or
  strictly isolated non-production records) so real user records are never modified or deleted.

## 5. Security Checklist

### DPB-PRIVACY-001 Record of Processing Activities (RoPA) and Data Flow Inventory

- **Requirement:** Organizations acting as personal data controllers or processors MUST maintain an
  up-to-date, machine-searchable inventory (Record of Processing Activities) linking each processing
  activity to the personal data categories processed, data subjects, purpose, retention period, internal
  systems, external recipients/sub-processors, and cross-border transfer destinations.
- **Security Objective:** Maintain end-to-end visibility over where personal data enters, moves, and
  terminates so engineering controls and privacy rights can reach every relevant store.
- **Risk:** Uninventoried processing pipelines and sub-processors create blind spots where personal
  data persists indefinitely or fails to respond to security incidents and erasure requests.
- **Applicability:** All organizations and platforms processing personal data of customers, staff, or
  end users.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the RoPA repository to confirm entries record controller/processor role, processing
     purposes, PII categories, storage locations, sub-processors, and retention links (`DPB-RETENTION`).
  2. Reconcile at least three active production data pipelines or SaaS integrations from infrastructure
     and SSO/API inventories against RoPA entries to confirm complete coverage.
  3. Confirm the RoPA records a review date within the past 12 months and updates on onboarding of
     new sub-processors or features.
- **Expected Result:** The RoPA covers active personal data processing systems and sub-processors
  accurately, with no unrecorded production PII flows identified in sampled reconciliation.
- **Evidence:** Current RoPA export, sampled system-to-RoPA reconciliation notes, and last review
  attestation.
- **Remediation:** Catalog missing applications and sub-processors in the RoPA, assign system owners,
  and tie vendor onboarding and feature review gates (`DPB-PIA`) to RoPA updates.
- **References:** NIST Privacy Framework v1.1 (ID.IM-P, GV.PO-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, PT-2, PT-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Regulation (EU) 2016/679 (GDPR), Article 30 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>;
  ISO/IEC 27701:2025 (PIMS — named reference only)

### DPB-PRIVACY-002 Purpose Limitation and Lawful Basis Binding Across Processing Pipelines

- **Requirement:** Applications and data pipelines MUST enforce purpose limitation technically by
  associating collected personal data fields with authorized processing purposes (or scope tags) and
  blocking secondary uses (such as marketing outreach, third-party sharing, or model training) unless
  authorized under the recorded basis and privacy notice.
- **Security Objective:** Prevent unauthorized repurposing ("purpose creep") of personal data collected
  for security, billing, or primary service delivery.
- **Risk:** Repurposing security telemetry (such as MFA phone numbers) or operational data into
  marketing or analytics without authorization undermines user trust and breaches privacy commitments.
- **Applicability:** Data ingestion APIs, event buses, data warehouses, and analytics/ML feature
  stores.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect published privacy notices and RoPA purpose records for primary vs. secondary uses.
  2. Review ETL DAGs, event-bus consumers, and feature-store ingestion configs to confirm MFA/security
     attributes and restricted operational fields are excluded from marketing or profiling pipelines.
  3. Confirm purpose/access tags or distinct schemas separate operational security processing from
     analytics/marketing datasets.
- **Expected Result:** Secondary pipelines ingest only personal fields authorized for their specific
  purpose, and security-only personal attributes are isolated from marketing and unrelated analytics.
- **Evidence:** Schema/pipeline isolation configs, event-consumer allowlists, and RoPA purpose
  cross-check records.
- **Remediation:** Separate purpose-bound schemas and topics, apply column/schema access controls
  blocking cross-purpose reads, and enforce purpose metadata checks on new pipeline consumers.
- **References:** NIST SP 800-53 Rev. 5, PT-2, PT-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (CT.PO-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  Regulation (EU) 2016/679 (GDPR), Articles 5–6 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

### DPB-PRIVACY-003 Granular Consent Capture, Withdrawal Propagation, and Auditability

- **Requirement:** Where processing depends on user consent (such as non-essential tracking cookies,
  marketing communications, or optional analytics sharing), interfaces MUST present granular,
  unbundled opt-in choices free of pre-checked boxes, record immutable timestamps and notice versions
  of consent decisions, and propagate consent withdrawals across tag managers and backend systems
  so processing stops promptly.
- **Security Objective:** Ensure user consent choices are genuine, verifiable, and enforced in
  runtime code rather than merely recorded cosmetically in a banner.
- **Risk:** Broken Consent Management Platform (CMP) integrations allow tracking beacons or marketing
  sync jobs to continue firing after a user rejects or withdraws consent.
- **Applicability:** Web/mobile frontends, CMP integrations, marketing automation, and analytics
  pipelines relying on consent.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. In staging, load the unauthenticated site in a clean browser profile and inspect network requests
     before banner interaction; verify non-essential analytics/advertising scripts do not fire prior to
     explicit opt-in where required.
  2. Grant consent for one category while denying another, then withdraw consent; inspect outbound
     network beacons and backend preference APIs to confirm denied/withdrawn tags halt immediately.
  3. Inspect the consent ledger schema to verify immutable logging of subject identifier, timestamp,
     notice version, and scope granted/withdrawn.
- **Expected Result:** Non-essential scripts honor initial denial and immediate withdrawal, and
  consent receipts capture timestamped versioned preferences accurately.
- **Evidence:** Clean-profile network captures before/after consent changes and sample redacted consent
  audit ledger records.
- **Remediation:** Gate third-party scripts and backend sync webhooks strictly on verified CMP state
  tokens, remove pre-selected optional checkboxes, and log immutable consent version receipts.
- **References:** NIST SP 800-53 Rev. 5, PT-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (CM.AW-P,
  CT.PO-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  Regulation (EU) 2016/679 (GDPR), Article 7 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

### DPB-PRIVACY-004 Automated Data Subject Access and Portability Request Fulfillment

- **Requirement:** Systems subject to individual access or portability workflows MUST provide a
  verified intake and fulfillment workflow that authenticates the requester robustly (preventing
  fraudulent disclosure of third-party PII), gathers in-scope personal data across primary and
  downstream stores, excludes unrelated third-party personal data, and delivers structured
  machine-readable exports within SLA deadlines.
- **Security Objective:** Enable timely, complete fulfillment of individual access and portability
  requests without creating an account-takeover or social-engineering data leak vector.
- **Risk:** Weak requester authentication on DSR portals lets attackers exfiltrate complete user
  dossiers, while incomplete manual gathering omits downstream warehouse or SaaS records.
- **Applicability:** Customer-facing platforms and SaaS providers handling consumer or employee
  personal data.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect DSR intake authentication controls to confirm verified session/identity authentication
     before processing access/export requests.
  2. Review the DSR orchestration map to confirm exports aggregate records from primary databases,
     analytics profiles, support systems, and relevant sub-processors, formatted in structured CSV/JSON.
  3. In staging, run a DSR export for a synthetic test account containing multi-user shared objects
     (comments/messages) and verify the export strips unrelated third-party identifiers and meets SLA
     tracking.
- **Expected Result:** DSR intake authenticates requesters safely, aggregates all in-scope stores
  cleanly in machine-readable format, redacts other individuals' PII, and tracks SLA closure.
- **Evidence:** DSR workflow diagram, staging synthetic export sample, and quarterly DSR SLA compliance
  metrics.
- **Remediation:** Enforce authenticated requester verification on DSR portals, automate connectors to
  all RoPA-listed stores holding personal data, and apply third-party redaction filters to exports.
- **References:** NIST SP 800-53 Rev. 5, PT-1, PT-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  Regulation (EU) 2016/679 (GDPR), Articles 15, 20 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

### DPB-PRIVACY-005 Verified Erasure and Rectification Propagation Across Downstream Stores

- **Requirement:** Account deletion, erasure, and rectification requests MUST propagate reliably from
  primary user stores to caches, search indexes, event streams, data warehouses, and third-party
  sub-processors (via deletion queues, tombstones, or vendor APIs), recording cryptographic/audit
  completion receipts and documenting legal/audit retention exceptions rather than silently leaving
  copies intact.
- **Security Objective:** Ensure "deleted" or corrected personal data actually disappears or updates
  across distributed architectures instead of persisting in stale replicas and SaaS tools.
- **Risk:** Soft-deleting a row in a primary SQL table while leaving full PII replicas in Elasticsearch,
  analytics warehouses, and CRM connectors defeats user erasure guarantees.
- **Applicability:** Multi-store applications, event-driven microservices, data warehouses, and SaaS
  integrations holding personal data.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect deletion and rectification orchestration code (e.g., deletion saga, Kafka tombstone
     events, sub-processor webhook calls) to trace every store listed in `DPB-PRIVACY-001`.
  2. In staging, trigger erasure for a synthetic test user and query downstream search indexes, caches,
     analytics tables, and mocked sub-processor queues after the propagation window to verify removal
     or irreversible anonymization.
  3. Verify immutable audit logs record which records were erased vs. retained under documented legal
     holds without retaining raw deleted PII in the completion receipt itself.
- **Expected Result:** Erasure and rectification propagate end-to-end across downstream stores and
  sub-processors, backed by PII-free audit completion receipts.
- **Evidence:** Orchestration DAGs/sagas, staging erasure verification query outputs across downstream
  stores, and sample deletion audit logs.
- **Remediation:** Implement automated deletion propagation events across all downstream stores and
  third-party APIs, add post-deletion reconciliation sweeps, and remove PII from deletion audit logs.
- **References:** NIST Privacy Framework v1.1 (CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, PT-1, MP-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Regulation (EU) 2016/679 (GDPR), Articles 16, 17 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

### DPB-PRIVACY-006 Cross-Border Personal Data Transfer Inventory and Technical Safeguard Verification

- **Requirement:** Organizations transferring personal data across jurisdictions MUST maintain an
  accurate inventory of source and destination regions (including cloud failover replicas, CDN edge
  caches, telemetry SaaS, and remote support access) and enforce technical safeguards (region
  pinning, organization policies denying unapproved cloud regions, encryption with customer-controlled
  keys where required) matching the documented transfer basis.
- **Security Objective:** Prevent unintended multi-region replication, SaaS telemetry export, or
  support access from violating data residency commitments and transfer safeguards.
- **Risk:** Cloud defaults (global CDN logs, multi-region disaster recovery, US-hosted error trackers)
  frequently ship regulated personal data across borders unbeknownst to compliance owners.
- **Applicability:** Multi-region cloud infrastructure, global SaaS telemetry/support tools, and
  distributed engineering teams.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud organization policies (AWS SCP `aws:RequestedRegion`, Azure Policy allowed
     locations, GCP Resource Location constraint) to confirm workloads processing region-pinned
     personal data cannot deploy or replicate into unapproved geographies:

     ```bash
     gcloud resource-manager org-policies describe constraints/gcp.resourceLocations --organization=<org-id>
     ```

  2. Cross-check third-party APM/crash/support tools and database cross-region replica configs against
     the cross-border transfer inventory.
  3. Verify supplementary technical measures (transit TLS, customer-managed KMS custody per `CLD-SHARED-006`)
     are active on approved cross-border flows.
- **Expected Result:** Cloud location constraints enforce residency boundaries, third-party SaaS
  regions match the transfer inventory, and required encryption safeguards are active.
- **Evidence:** Cloud location-policy outputs, replication topology review, and verified sub-processor
  region inventory.
- **Remediation:** Enforce cloud location guardrails prohibiting unapproved regions, migrate global
  telemetry endpoints to regional ingestion endpoints, and align encryption custody with transfer
  safeguards.
- **References:** NIST SP 800-53 Rev. 5, SC-7, SA-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (GV.PO-P,
  PR.DS-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  Regulation (EU) 2016/679 (GDPR), Chapter V (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-PRIVACY-001 | Record of Processing Activities (RoPA) and Data Flow Inventory | Required | NOT-TESTED | | | | |
| DPB-PRIVACY-002 | Purpose Limitation and Lawful Basis Binding Across Processing Pipelines | Required | NOT-TESTED | | | | |
| DPB-PRIVACY-003 | Granular Consent Capture, Withdrawal Propagation, and Auditability | Required | NOT-TESTED | | | | |
| DPB-PRIVACY-004 | Automated Data Subject Access and Portability Request Fulfillment | Recommended | NOT-TESTED | | | | |
| DPB-PRIVACY-005 | Verified Erasure and Rectification Propagation Across Downstream Stores | Required | NOT-TESTED | | | | |
| DPB-PRIVACY-006 | Cross-Border Personal Data Transfer Inventory and Technical Safeguard Verification | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-122, _Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)_ (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- Regulation (EU) 2016/679 (General Data Protection Regulation) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679> — EUR-LEX-PUBLIC-TEXT
  (named reference only; not legal advice)
- ISO/IEC 27701:2025, _Information security, cybersecurity and privacy protection — Privacy
  information management systems — Requirements and guidance_ (named reference only)

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
