# Data Anonymization and Pseudonymization Checklist

## Metadata

- **Checklist ID:** DPB-ANON
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Data warehouses, analytics pipelines, research data exports,
  AI/ML training corpora, telemetry collectors, and public statistical releases
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Merely stripping a person's name or hashing an email address with plain SHA-256 does not make a
dataset anonymous. Longitudinal event traces, rare quasi-identifier combinations (birth date, postal
code, timestamps), and unsalted hashes remain trivially linkable back to real individuals using
external auxiliary datasets or fast dictionary enumeration. Organizations must explicitly distinguish
reversible/linkable pseudonymization from rigorous anonymization backed by quantified re-identification
resistance.

This checklist specifies verifiable requirements for threat-model separation, cryptographic
pseudonymization and key isolation, quantitative disclosure-risk assessment, quasi-identifier
generalization, differential privacy evaluation, and periodic re-identification testing aligned with
NIST SP 800-226 (2025), NISTIR 8062, NIST SP 800-122, and NIST SP 800-53 Rev. 5.

## 2. Scope

**In scope**

- Threat-model separation of pseudonymized vs. anonymized datasets (`DPB-ANON-001`)
- Keyed HMAC / cryptographic pseudonymization and re-identification key isolation (`DPB-ANON-002`)
- Quantitative re-identification risk assessment for microdata releases (`DPB-ANON-003`)
- Quasi-identifier generalization and singling-out mitigation in telemetry and logs (`DPB-ANON-004`)
- Evaluation of differential privacy guarantees, privacy loss budgets, and hazards (`DPB-ANON-005`)
- Periodic re-identification linkage testing and auxiliary-data prohibition (`DPB-ANON-006`)

**Out of scope**

- UI/API visual masking and staging database refresh obfuscation — see
  [Data Masking](data-masking.md) (`DPB-MASKING`)
- General key lifecycle and HSM hardware custody rules — see
  [Encryption Key Management](../12-cryptography-secrets/encryption-key-management.md) (`CRY-KM`)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All analytics, data science, and telemetry teams transforming personal data (`DPB-ANON-001`,
  `DPB-ANON-004`).
- Architectures substituting direct identifiers with cryptographic pseudonyms while preserving
  longitudinal tracking (`DPB-ANON-002`).
- Teams publishing or sharing microdata tables, research cohorts, or vendor analytics extracts
  (`DPB-ANON-003`, `DPB-ANON-006`).
- Systems claiming differential privacy protection for statistical queries, dashboards, or ML models
  (`DPB-ANON-005`).

## 4. Prerequisites

- **Access required:** Read-only access to de-identification transformation scripts, data release
  governance assessments, KMS/HSM separation policies for pseudonym keys, differential privacy tool
  configurations, and privacy-budget ledgers.
- **Permissions:** Security and privacy engineering read permissions across data transformation
  pipelines, metadata catalogs, and release review artifacts.
- **Preparation:** Identify all datasets classified as "pseudonymized" or "anonymized" (`DPB-CLASS-002`)
  together with the stated recipient boundary and adversary model for each.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the data
  governance and system owners within the agreed scope.

### Verification safety

- Reviewing transformation algorithms, KMS separation rules, and privacy-risk reports is passive.
- Re-identification attack simulations MUST run in isolated analytical sandboxes using approved test
  cohorts and authorized scope, never retaining newly linked identity tables afterward.

## 5. Security Checklist

### DPB-ANON-001 Threat-Model Separation of Pseudonymized vs. Anonymized Datasets

- **Requirement:** Data governance records and technical schemas MUST explicitly distinguish
  **pseudonymized** datasets (which retain linkability and carry residual re-identification risk and
  MUST still be governed as personal data with access, retention, and DSR controls) from
  **anonymized** datasets (where technical safeguards demonstrably prevent singling out, linkage, and
  inference under the stated adversary model). Unsalted hashes or stripped-name tables MUST NOT be
  labelled "anonymized."
- **Security Objective:** Prevent organizations from erroneously dropping privacy, retention, and
  access safeguards on pseudonymized records that remain re-identifiable.
- **Risk:** Misclassifying pseudonymized event logs or hashed emails as "anonymous" exposes sensitive
  individual behavior to unrestricted internal sharing or public release.
- **Applicability:** All analytics warehouses, telemetry lakes, ML training sets, and external data
  sharing pipelines.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect data catalog entries and release approvals claiming "anonymous" or "de-identified" status.
  2. Verify every pseudonymized dataset retains a personal-data classification tier (`DPB-CLASS-001`)
     and remains subject to `DPB-RETENTION` and `DPB-PRIVACY` lifecycle controls.
  3. Confirm datasets claiming full anonymization record an explicit adversary/auxiliary-data threat
     model and quantitative verification report (`DPB-ANON-003` or `DPB-ANON-005`) rather than mere
     direct-identifier removal.
- **Expected Result:** Pseudonymized datasets remain protected as personal data, and only datasets with
  verified de-identification evidence are classified as anonymized.
- **Evidence:** Catalog classification records, de-identification standard definitions, and sampled
  anonymization sign-off reports.
- **Remediation:** Reclassify hashed or pseudonymized datasets as personal data in the catalog and
  enforce formal quantitative verification before granting anonymized status.
- **References:** NISTIR 8062, Section 3 (Disassociability) —
  <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>; NIST SP 800-122, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/122/final>; Regulation (EU) 2016/679 (GDPR), Article 4(5) &
  Recital 26 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>;
  ISO/IEC 27701:2025 (PIMS — named reference only)

### DPB-ANON-002 Keyed HMAC / Cryptographic Pseudonym Tokenization and Re-Identification Key Isolation

- **Requirement:** Pseudonymization of direct identifiers (email addresses, national IDs, customer
  UUIDs, device IDs) MUST use keyed cryptographic primitives (such as HMAC-SHA-256 with high-entropy
  secret keys or dedicated vault tokenization) rather than unkeyed hashes (`SHA-256(email)`), and the
  secret keying material or token lookup vault MUST reside in an isolated security boundary inaccessible
  to analysts and applications querying the pseudonymized dataset.
- **Security Objective:** Defend pseudonymized tables against offline dictionary enumeration of bounded
  identifier spaces (emails, phone numbers, SSNs) and prevent unauthorized re-linking.
- **Risk:** Plain `SHA-256(phone_number)` or `SHA-256(email)` across bounded domains can be reversed
  completely in minutes using precomputed GPU lookup tables.
- **Applicability:** Telemetry pipelines, analytical event tables, fraud-sharing feeds, and A/B test
  stores using pseudonymous user keys.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect pseudonymization functions in ETL jobs, SDKs, and ingestion microservices to verify
     unkeyed MD5/SHA-1/SHA-256 hashing of emails, phones, or national IDs is absent.
  2. Confirm keyed HMAC or dedicated vault tokenization is used, and inspect IAM/KMS policies to
     verify analytics warehouse roles cannot read the HMAC secret key or query the re-identification
     lookup vault.
  3. Confirm pseudonym keys use purpose-scoped separation where cross-system linkage is prohibited
     (`DPB-DESIGN-004`).
- **Expected Result:** Pseudonyms derive from keyed cryptographic mechanisms or isolated vaults, and
  downstream data consumers hold zero access to re-identification keys or lookup tables.
- **Evidence:** Pseudonymization transformation source code, KMS/IAM separation policies, and schema
  permissions on token vaults.
- **Remediation:** Replace unkeyed hashes with keyed HMAC-SHA-256 or vault tokenization, move HMAC
  keys into an isolated KMS/enclave boundary, and re-key compromised historical pseudonyms.
- **References:** NIST SP 800-53 Rev. 5, SC-12, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NISTIR 8062, Section 3 —
  <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>; NIST SP 800-122, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/122/final>

### DPB-ANON-003 Quantitative Re-Identification Risk Assessment for Microdata Releases

- **Requirement:** Before releasing record-level (microdata) datasets as anonymized to external
  researchers, partners, or broad internal analytics consumers, organizations MUST evaluate
  equivalence-class metrics—such as *k*-anonymity, *l*-diversity, or *t*-closeness against all
  quasi-identifiers (geography, age/birthdates, timestamps, gender, rare attributes)—enforcing minimum
  thresholds and cell suppression for small populations before release.
- **Security Objective:** Ensure published or broadly shared record-level datasets cannot single out
  individuals or infer sensitive attributes through rare demographic/behavioral combinations.
- **Risk:** Even without names or IDs, a handful of quasi-identifiers (ZIP code, birth date, visit
  date) uniquely identifies the vast majority of individuals in microdata tables.
- **Applicability:** Research data releases, open-data portals, external partner cohorts, and broad
  internal analytics marts claiming anonymization.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect pre-release risk assessment records for each microdata cohort to verify all direct and
     quasi-identifiers were enumerated and analyzed for equivalence-class size (*k*) and sensitive
     attribute diversity (*l* / *t*).
  2. Verify statistical disclosure tool outputs (e.g., ARX or equivalent) confirm calculated
     prosecutor/marketer re-identification risk falls below approved thresholds.
  3. Check sample released outputs to confirm outlier cells below the minimum threshold *k* were
     suppressed or aggregated.
- **Expected Result:** Every anonymized microdata release passes documented *k*-anonymity / attribute
  diversity thresholds with outlier cell suppression prior to distribution.
- **Evidence:** Disclosure risk evaluation report, transformation parameter logs, and outlier
  suppression verification results.
- **Remediation:** Apply generalization, coarsening, and cell suppression via statistical disclosure
  control tooling until re-identification risk meets policy thresholds, or replace microdata with
  differentially private aggregates.
- **References:** NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>;
  NISTIR 8062, Section 3 — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>;
  NIST SP 800-53 Rev. 5, PT-3, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-ANON-004 Quasi-Identifier Generalization and Singling-Out Mitigation in Telemetry and Logs

- **Requirement:** Telemetry pipelines, aggregate metrics, and diagnostic stores intended to operate
  as non-personal operational data MUST suppress or generalize high-uniqueness quasi-identifiers
  (truncating IPv4 `/24` or IPv6 `/48` prefixes or stripping IPs, rounding timestamps where granular
  correlation isn't required for security, stripping coarse geolocation/device fingerprints, and
  omitting unique user-agent entropy) so logs do not silently re-identify individuals.
- **Security Objective:** Prevent operational telemetry and product analytics from accumulating
  browser-fingerprint or IP-level tracking dossiers under a non-PII label.
- **Risk:** Combining full client IP addresses, high-precision timestamps, screen dimensions, and
  unique User-Agent headers makes users persistently trackable across sessions without login IDs.
- **Applicability:** Product telemetry collectors, observability metrics, CDN analytics, and
  non-security operational logs.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect telemetry collector schemas and edge/ingestion filters (for example, Vector/FluentBit/OTel
     processors) for IP truncation/removal and user-agent normalization rules.
  2. Query non-security analytics stores to confirm full raw client IP addresses, exact GPS
     coordinates, and raw device-fingerprint vectors are absent.
  3. Confirm security-detection SIEM logs requiring full source IP for incident response remain
     segregated with strict retention (`LOG-RET`) and access control rather than mirrored into product
     analytics.
- **Expected Result:** Product telemetry and non-security operational logs truncate/drop
  quasi-identifiers, keeping security IP telemetry strictly isolated in the SIEM.
- **Evidence:** Collector processor configuration snippets and product analytics schema queries showing
  absence of raw IP/fingerprint attributes.
- **Remediation:** Add IP masking/truncation and user-agent bucketing at telemetry ingestion
  collectors and decouple security SIEM pipelines from product analytics stores.
- **References:** NISTIR 8062, Section 3 — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>;
  NIST Privacy Framework v1.1 (PR.DS-P, CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-ANON-005 Evaluation of Differential Privacy Guarantees, Budgets, and Implementation Hazards

- **Requirement:** Where organizations deploy Differential Privacy (DP) to protect statistical
  releases, interactive query engines, or ML model training, the DP implementation MUST document the
  unit of privacy (user-level vs. event-level), bound and track cumulative privacy-loss budgets
  (epsilon ε, delta δ) across repeated queries, enforce bounded contribution/sensitivity, and
  audit implementation hazards (floating-point precision attacks, deterministic random seeds, and
  post-processing integrity) aligned with NIST SP 800-226.
- **Security Objective:** Ensure mathematical differential privacy guarantees hold in practice rather
  than failing due to unbounded repeated queries, event-level dilution, or numerical side channels.
- **Risk:** Claiming "differential privacy" with unbounded query budgets (large cumulative ε),
  event-level units on multi-event users, or naive floating-point noise leaks complete underlying
  records despite formal theory.
- **Applicability:** Statistical query gateways, public analytics dashboards, synthetic data
  generators, and privacy-preserving ML training pipelines using DP.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review DP specification documents aligned to NIST SP 800-226 factors: verify explicit statement
     of privacy unit (user-level preferred over event-level), `(ε, δ)` parameters, and
     total composition budget across releases.
  2. Inspect the query/training gateway to confirm cumulative privacy-budget accounting blocks further
     queries once a dataset's budget is exhausted and bounds per-user sensitivity/clamping.
  3. Review library provenance and PRNG usage to confirm noise mechanisms use cryptographically
     secure randomness and mitigate floating-point/timing implementation hazards.
- **Expected Result:** DP deployments enforce user-scoped composition budgets, validated clipping
  bounds, CSPRNG noise mechanisms, and documented NIST SP 800-226 assurance reviews.
- **Evidence:** DP design specification, composition budget ledger configuration, and library
  implementation audit records.
- **Remediation:** Adopt vetted open-source DP libraries addressing floating-point hazards, enforce
  strict user-level privacy budget accounting, and re-state privacy unit scope accurately.
- **References:** NIST SP 800-226, *Guidelines for Evaluating Differential Privacy Guarantees*
  (2025) — <https://csrc.nist.gov/pubs/sp/800/226/final>; NIST Privacy Framework v1.1 (PR.DS-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-ANON-006 Periodic Re-Identification Testing and Prohibition of Auxiliary Dataset Linkage

- **Requirement:** Anonymized datasets retained for ongoing internal analytics or external sharing
  MUST undergo periodic re-identification testing (at least annually and whenever new public or
  internal auxiliary datasets become available) to confirm release assumptions still hold, paired
  with binding technical access restrictions and contractual prohibitions against recipients
  attempting re-identification or joining external datasets.
- **Security Objective:** Detect erosion of anonymization strength over time as external data brokers,
  breaches, and public registries expand attacker linkage capabilities.
- **Risk:** Datasets considered safely de-identified at release frequently become trivially
  linkable years later when newly published auxiliary datasets overlap with their quasi-identifiers.
- **Applicability:** All ongoing anonymized research cohorts, partner shares, and public statistical
  releases.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect external data-sharing agreements and internal warehouse terms of use for explicit
     prohibitions against re-identification attempts and unauthorized dataset linkage.
  2. Review authorized re-identification test reports from the past 12 months demonstrating empirical
     linkage resistance against representative current auxiliary datasets.
  3. Confirm a withdrawal/re-generalization escalation process triggers if re-identification risk
     exceeds acceptable thresholds.
- **Expected Result:** Recipient agreements prohibit linkage, periodic re-identification audits run at
  least annually, and degradation triggers dataset withdrawal or stronger generalization.
- **Evidence:** Recipient data-use terms, latest empirical re-identification test report, and
  corrective remediation log.
- **Remediation:** Insert anti-linkage obligations into data-sharing agreements, schedule annual
  red-team re-identification testing on persistent anonymized assets, and apply tighter coarsening
  or DP noise where risk drifted.
- **References:** NISTIR 8062, Section 3 — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>;
  NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>;
  NIST SP 800-53 Rev. 5, CA-8, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-ANON-001 | Threat-Model Separation of Pseudonymized vs. Anonymized Datasets | Required | NOT-TESTED | | | | |
| DPB-ANON-002 | Keyed HMAC / Cryptographic Pseudonym Tokenization and Re-Identification Key Isolation | Required | NOT-TESTED | | | | |
| DPB-ANON-003 | Quantitative Re-Identification Risk Assessment for Microdata Releases | Required | NOT-TESTED | | | | |
| DPB-ANON-004 | Quasi-Identifier Generalization and Singling-Out Mitigation in Telemetry and Logs | Recommended | NOT-TESTED | | | | |
| DPB-ANON-005 | Evaluation of Differential Privacy Guarantees, Budgets, and Implementation Hazards | Advanced | NOT-TESTED | | | | |
| DPB-ANON-006 | Periodic Re-Identification Testing and Prohibition of Auxiliary Dataset Linkage | Recommended | NOT-TESTED | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-226, *Guidelines for Evaluating Differential Privacy Guarantees* (Mar 2025) —
  <https://csrc.nist.gov/pubs/sp/800/226/final> — US-GOV-PUBLIC-DOMAIN
- NISTIR 8062, *An Introduction to Privacy Engineering and Risk Management in Federal Systems*
  (2017) — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-122, *Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)* (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- Regulation (EU) 2016/679 (General Data Protection Regulation) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679> — EUR-LEX-PUBLIC-TEXT
  (named reference only; not legal advice)
- ISO/IEC 27701:2025, *Information security, cybersecurity and privacy protection — Privacy
  information management systems — Requirements and guidance* (named reference only)

---

*Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements.*
