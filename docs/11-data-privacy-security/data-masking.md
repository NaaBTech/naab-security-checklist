# Data Masking Checklist

## Metadata

- **Checklist ID:** DPB-MASKING
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Web/mobile UIs, API DTOs, customer support consoles, reporting exports,
  and non-production data seeding pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Exposing full sensitive identifiers—credit card primary account numbers, national IDs, tax numbers,
bank accounts, or authentication tokens—in user interfaces, customer-support screens, and non-production
databases dramatically amplifies insider abuse, shoulder-surfing, and staging-environment breach
impact. Masking reduces exposure without breaking legitimate support or testing workflows, provided
masking happens server-side and cannot be bypassed via raw API responses or staging dumps.

This checklist specifies requirements for UI/API presentation masking, role-aware dynamic unmasking
workflows, cross-dataset consistency, irreversible static masking for non-production environments,
diagnostic bundle redaction, and resistance against reversible masking weaknesses aligned with OWASP
ASVS v5.0.0 (`V14.2.6`), NIST SP 800-122, and NIST SP 800-53 Rev. 5.

## 2. Scope

**In scope**

- UI and API presentation-layer masking and field minimization (`DPB-MASKING-001`)
- Role-aware dynamic masking and audited unmask justification (`DPB-MASKING-002`)
- Deterministic and format-preserving masking consistency across joined datasets (`DPB-MASKING-003`)
- Irreversible static masking prior to non-production environment seeding (`DPB-MASKING-004`)
- Masking coverage for support exports, reports, and diagnostic bundles (`DPB-MASKING-005`)
- Validation against reversible masking weaknesses and plaintext fallback paths (`DPB-MASKING-006`)

**Out of scope**

- Database-native DDL/DML masking implementation syntax — see
  [Database Sensitive Data Protection](../06-database-security/sensitive-data-protection.md) (`DB-DATA-002`, `DB-DATA-003`)
- API DTO projection and schema enforcement — see
  [API Output Filtering](../05-api-web-services-security/output-filtering.md) (`API-OUTPUT-001`, `API-OUTPUT-004`)
- Statistical anonymization and differential privacy guarantees — see
  [Data Anonymization and Pseudonymization](data-anonymization-and-pseudonymization.md) (`DPB-ANON`)

## 3. Applicability

Applicability binds per requirement across the target environment:

- Customer portals, admin consoles, and API backends displaying sensitive identifiers (`DPB-MASKING-001`,
  `DPB-MASKING-006`).
- Customer support, fraud investigation, and finance back-office dashboards (`DPB-MASKING-002`).
- Data engineering ETL pipelines refreshing QA, UAT, or developer sandboxes (`DPB-MASKING-003`,
  `DPB-MASKING-004`).
- Support ticketing attachments, diagnostic bundle generators, and scheduled PDF/CSV reporting tools
  (`DPB-MASKING-005`).

## 4. Prerequisites

- **Access required:** Read-only access to UI/API serialization handlers, staging database refresh
  scripts, support portal role configurations, and diagnostic bundle generators.
- **Permissions:** Security auditor read permissions across source repositories, staging environments,
  and non-privileged support test accounts.
- **Preparation:** Identify all sensitive identifiers subject to partial display (`last4`, masked
  email/phone) and obtain staging accounts representing unprivileged support and privileged unmask
  roles.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the system
  and data owners within the agreed scope.

### Verification safety

- Code inspection, staging refresh configuration checks, and API schema reviews are passive and safe.
- Testing unmasked-view bypasses and inspecting JSON API responses for hidden plaintext fields MUST use
  staging test accounts with synthetic records so real customer PII is never displayed or captured.

## 5. Security Checklist

### DPB-MASKING-001 UI and API Presentation Layer Masking and Field Minimization

- **Requirement:** Applications MUST return only the minimum sensitive data required for each screen
  or workflow, applying server-side masking/truncation (e.g., showing only the last 4 digits of a
  payment card or bank account, or partial email/phone characters) BEFORE serialization so full
  plaintext values are never sent in underlying JSON/GraphQL/HTML payloads unless explicitly required
  and authorized (`DPB-MASKING-002`).
- **Security Objective:** Prevent browser DOM/DevTools inspection or client-side API scraping from
  recovering full sensitive fields that the UI merely hides visually.
- **Risk:** Masking values only in frontend CSS/JavaScript leaves complete PANs, national IDs, and
  secrets present in API network responses accessible to any caller or browser script.
- **Applicability:** All web/mobile frontend APIs, BFFs, and customer/operator portals.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect API DTO mappers and backend view serializers for endpoints displaying payment cards,
     banking details, national IDs, or API secrets.
  2. In staging, load UI pages displaying masked values while capturing raw HTTP responses in browser
     DevTools or an intercepting proxy; confirm JSON/HTML responses contain only the masked string
     rather than the full unmasked field.
  3. Confirm CVV/CVC and secret authentication values are never returned to any screen under any
     circumstance.
- **Expected Result:** Sensitive values displayed as masked in UIs arrive already masked/truncated in
  server responses, and non-displayable verification secrets never leave the server.
- **Evidence:** Backend DTO masking code excerpts and captured staging HTTP response bodies showing
  server-masked fields.
- **Remediation:** Move masking/truncation into server-side DTO projection layers (`API-OUTPUT-001`)
  and remove full-value attributes from standard view payloads.
- **References:** OWASP ASVS v5.0.0-V14.2.6 — <https://asvs.owasp.org/>;
  NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>;
  NIST SP 800-53 Rev. 5, AC-3, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-MASKING-002 Role-Aware Dynamic Masking and Audited Unmask Justification

- **Requirement:** Where authorized staff (such as fraud investigators or Tier-2 support) require
  conditional access to complete unmasked fields, full values MUST remain masked by default on record
  load, require an explicit on-demand "reveal" action gated by granular `UNMASK` authorization and
  step-up session validity, and emit an immutable audit log naming operator identity, target record,
  timestamp, and ticket/business justification.
- **Security Objective:** Preserve operational troubleshooting while creating strict accountability and
  friction against mass browsing of unmasked customer records.
- **Risk:** Displaying unmasked PII automatically to all support staff enables undetectable silent
  screenshot harvesting and insider data theft.
- **Applicability:** Internal CRM, admin, support, finance, and fraud-review tooling.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Log into staging support/admin portals with both standard Tier-1 and privileged unmask test
     roles; verify sensitive fields render masked by default for both roles on initial screen load.
  2. Trigger an explicit reveal request as a Tier-1 role and confirm server-side authorization denial
     (`403 Forbidden`).
  3. Trigger a reveal request as a privileged role with justification and confirm the central audit
     log records operator ID, record ID, field revealed, and ticket reference.
- **Expected Result:** Default record views return masked fields, unauthorized unmask requests fail
  closed (`403`), and authorized reveals produce complete immutable audit events.
- **Evidence:** Staging reveal RBAC denial transcript, successful reveal audit log entry, and backend
  reveal endpoint authorization code.
- **Remediation:** Implement separate explicit `reveal` endpoints enforcing fine-grained `UNMASK`
  permissions, require ticket-linked justification parameters, and stream reveal events to the SIEM.
- **References:** OWASP ASVS v5.0.0-V14.2.6 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-3, AU-2, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-MASKING-003 Deterministic and Format-Preserving Masking Consistency Across Joined Datasets

- **Requirement:** Static masking pipelines refreshing multi-table or cross-service non-production
  environments MUST preserve referential integrity across foreign keys, joins, and sharded databases
  using deterministic keyed transformations or lookup consistency scoped strictly per environment
  refresh, while maintaining realistic data formats without leaking original plaintext relationships
  across refreshes.
- **Security Objective:** Keep QA, integration, and performance tests functionally accurate without
  tempting teams to fall back to unmasked production dumps due to broken joins.
- **Risk:** Naive random masking per table breaks foreign-key joins and test suites, leading developers
  to bypass masking pipelines and copy raw production data into dev laptops.
- **Applicability:** Staging/QA data-masking pipelines, multi-service test environments, and analytics
  testbeds.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect static masking configs covering related tables (`users`, `orders`, `invoices`, `events`)
     to verify surrogate identifiers and masked email/account keys remain referentially consistent
     across tables within a single environment snapshot.
  2. Confirm that environment-scoped masking salts/keys differ between separate non-production
     refreshes (or remain isolated in the masking runner) so masked keys cannot be correlated back to
     production via public rainbow tables or cross-dump comparison.
  3. Verify staging integration test suites execute cleanly against the masked dataset.
- **Expected Result:** Masked non-production datasets maintain cross-table referential integrity and
  format validity while isolating correlation secrets from developers.
- **Evidence:** Masking transformation configuration, cross-table join validation output on masked
  staging data, and refresh secret isolation review.
- **Remediation:** Configure deterministic environment-scoped masking rules (with ephemeral/isolated
  masking keys held outside dev environments) across linked schemas before test distribution.
- **References:** NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>;
  NISTIR 8062, Section 3 — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>

### DPB-MASKING-004 Irreversible Static Masking Before Non-Production Environment Seeding

- **Requirement:** Production data destined for development, QA, UAT, or vendor demo environments MUST
  undergo irreversible static masking (replacing names, emails, phones, addresses, free-text notes,
  and regulated identifiers with synthetic substitutes) inside an isolated staging/masking boundary
  BEFORE files or snapshots leave production custody; developers and QA engineers MUST NOT have read
  access to intermediate unmasked staging copies.
- **Security Objective:** Guarantee that breaches of lower-security dev, test, or contractor
  environments cannot compromise real user personal or financial data.
- **Risk:** Copying production snapshots into a staging DB and running an "in-place mask script" later
  leaves a window—plus transaction logs and snapshots—full of real production PII in lower tiers.
- **Applicability:** CI/CD seed pipelines, database refresh workflows, QA/UAT clusters, and local
  developer seed datasets.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect staging/QA database refresh architecture and verify masking transforms execute inside the
     production security boundary (mask-on-extract / isolated staging enclave) rather than after
     loading plaintext into non-production storage.
  2. Sample records across user profiles, free-text support comments, and JSON metadata columns in
     non-production databases to verify zero real production email domains, names, or IDs remain.
  3. Confirm transaction logs, snapshots, and temporary intermediate buckets used during masking reside
     exclusively in locked production-tier storage with automatic post-job expiration.
- **Expected Result:** Non-production environments contain only synthetically masked records produced
  inside the production trust boundary, with zero real PII or free-text leakages in QA/dev stores.
- **Evidence:** Refresh pipeline architecture diagram, non-production table sample queries, and
  automated PII-scanner scan report (`DPB-CLASS-002`) confirming zero real PII in QA/staging.
- **Remediation:** Refactor refresh workflows to mask during extraction or inside an isolated
  production enclave, extend masking to free-text/JSON columns, and wipe unmasked staging backups.
- **References:** NIST SP 800-53 Rev. 5, SA-11, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-122, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/122/final>; OWASP Cheat Sheet Series, _User Privacy
  Protection Cheat Sheet_ — <https://cheatsheetseries.owasp.org/>

### DPB-MASKING-005 Masking Coverage for Support Exports, Reports, and Diagnostics Bundles

- **Requirement:** Automated support diagnostic collectors, scheduled PDF/CSV reports, webhook
  payload previews, and customer-receipt generators MUST apply the same field masking rules enforced
  in primary application screens, preventing unmasked PII, API keys, or account numbers from escaping
  into offline exports and support attachments.
- **Security Objective:** Prevent secondary report and diagnostic exporters from bypassing UI masking
  protections.
- **Risk:** Engineers frequently implement masking carefully in the main React/API view while leaving
  scheduled CSV exports, invoice PDFs, or `support-bundle.tar.gz` dumps completely unmasked.
- **Applicability:** Reporting engines, support diagnostic tools, email receipt templates, and webhook
  test consoles.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Generate a sample support diagnostic bundle, scheduled CSV report, and email/PDF receipt in a
     staging environment populated with synthetic classified test fields.
  2. Inspect every generated artifact for plaintext secrets, unmasked card/bank numbers, session
     tokens, or full regulated identifiers.
  3. Confirm masking functions reside in a shared backend formatting/projection library rather than
     duplicated per output channel.
- **Expected Result:** Reports, PDFs, receipts, and diagnostic exports consistently enforce centralized
  field masking and exclude secrets.
- **Evidence:** Staging export samples, diagnostic bundle scrubber tests, and shared serializer code
  references.
- **Remediation:** Route all reporting, email, and diagnostic emitters through centralized redaction
  and masking helpers before artifact generation.
- **References:** OWASP ASVS v5.0.0-V14.2.4, v5.0.0-V14.2.6 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, MP-4, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-MASKING-006 Validation Against Reversible Masking Weaknesses and Plaintext Fallback Paths

- **Requirement:** Masking schemes MUST resist inference and trivial reversal: masked partial displays
  MUST NOT expose enough characters to allow brute-force reconstruction (e.g., showing first 6 and
  last 4 digits of a narrow BIN range plus check digit, or sorting/filtering masked columns by
  unmasked values), and applications MUST fail closed with full redaction (`****`) if a field fails
  format parsing rather than falling back to returning the raw value.
- **Security Objective:** Prevent inference attacks, partial-display reconstruction, and parser-error
  fallback leaks that defeat masking controls.
- **Risk:** A naive masking helper that catches an unexpected input length and executes `return raw;`
  in its `except`/`catch` branch silently exposes complete secrets on edge-case inputs.
- **Applicability:** Masking libraries, regex scrubbers, SQL masking views, and query/sort APIs.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect masking library source code and unit tests across boundary conditions (`null`, empty,
     short strings, Unicode, multi-line strings, non-standard PAN lengths) to confirm `catch`/fallback
     branches return fixed opaque placeholder strings rather than raw input.
  2. Verify API endpoints exposing masked lists do not permit exact-match search filters, range
     queries, or sorting directly on underlying unmasked values by unprivileged users (which leaks
     masked values via binary search / oracle queries).
  3. Confirm unit tests enforce fail-closed redaction behavior in CI.
- **Expected Result:** Masking utilities fail closed on malformed inputs without returning plaintext,
  and unprivileged queries cannot oracle-reconstruct masked values via sort/filter parameters.
- **Evidence:** Masking helper unit test suite results and source code verification of fallback and
  query-filter logic.
- **Remediation:** Replace plaintext fallback branches with fixed redaction placeholders, restrict
  partial character reveal lengths, and block unprivileged filtering/sorting on sensitive masked
  columns.
- **References:** OWASP ASVS v5.0.0-V14.2.6 — <https://asvs.owasp.org/>;
  NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-MASKING-001 | UI and API Presentation Layer Masking and Field Minimization | Required | NOT-TESTED | | | | |
| DPB-MASKING-002 | Role-Aware Dynamic Masking and Audited Unmask Justification | Recommended | NOT-TESTED | | | | |
| DPB-MASKING-003 | Deterministic and Format-Preserving Masking Consistency Across Joined Datasets | Recommended | NOT-TESTED | | | | |
| DPB-MASKING-004 | Irreversible Static Masking Before Non-Production Environment Seeding | Required | NOT-TESTED | | | | |
| DPB-MASKING-005 | Masking Coverage for Support Exports, Reports, and Diagnostics Bundles | Required | NOT-TESTED | | | | |
| DPB-MASKING-006 | Validation Against Reversible Masking Weaknesses and Plaintext Fallback Paths | Recommended | NOT-TESTED | | | | |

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

- OWASP Application Security Verification Standard, v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, _User Privacy Protection Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-122, _Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)_ (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NISTIR 8062, _An Introduction to Privacy Engineering and Risk Management in Federal Systems_
  (2017) — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
