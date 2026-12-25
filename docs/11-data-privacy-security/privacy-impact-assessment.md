# Privacy Impact Assessment Checklist

## Metadata

- **Checklist ID:** DPB-PIA
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise governance, product management, software architecture,
  vendor procurement, and AI/analytics initiatives processing personal data
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Evaluating security vulnerabilities alone fails to identify harms arising from authorized personal
data processing itself: over-collection, automated profiling bias, silent secondary re-identification,
or unmitigated third-party transfers. A structured Privacy Impact Assessment (PIA / Data Protection
Impact Assessment) surfaces privacy risks early so architectural mitigations are engineered before
systems process live personal data.

This checklist specifies verifiable requirements for mandatory PIA screening triggers, end-to-end
data-flow documentation, systematic risk scoring, binding remediation tracking before launch, and
change-driven re-evaluation aligned with NIST SP 800-53 Rev. 5 (`RA-8`), NIST Privacy Framework v1.1,
NISTIR 8062, and named statutory impact-assessment provisions (not legal advice).

## 2. Scope

**In scope**

- Mandatory PIA/DPIA screening criteria and trigger thresholds (`DPB-PIA-001`)
- End-to-end personal data flow mapping and element inventory within PIAs (`DPB-PIA-002`)
- Systematic privacy risk scoring, re-identification analysis, and proportionality review (`DPB-PIA-003`)
- Binding mitigation action plans tracking privacy risks to production closure (`DPB-PIA-004`)
- Periodic and change-driven PIA re-evaluation across system lifecycles (`DPB-PIA-005`)

**Out of scope**

- Technical software architecture design patterns (defaults, unlinkability, minimization) — see
  [Privacy by Design](privacy-by-design.md) (`DPB-DESIGN`)
- Enterprise threat modeling for security exploits — see
  [Web Threat Modeling](../04-web-application-security/web-threat-modeling.md) and
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)
- Formal legal determinations regarding statutory DPIA sufficiency or regulatory consultation
  (consult qualified privacy legal counsel)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All new applications, major features, vendor procurements, analytics initiatives, and AI deployments
  processing personal data (`DPB-PIA-001` through `DPB-PIA-005`).
- Especially binding for high-risk processing: sensitive categories (health, biometrics, minors,
  financial/credit scoring), large-scale systematic profiling, automated decision-making, or new
  tracking technologies.

## 4. Prerequisites

- **Access required:** Read-only access to the PIA/DPIA register, privacy triage questionnaires,
  product launch / vendor procurement tickets, risk acceptance records, and mitigation issue trackers.
- **Permissions:** Security and privacy auditor read permissions across GRC/PIA repositories and
  architecture sign-off logs.
- **Preparation:** Obtain the organization's PIA policy, screening criteria, risk-scoring rubric, and
  a list of all production features and third-party data processors launched in the past 12 months.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the privacy
  governance, risk, and system owners within the agreed scope.

### Verification safety

- All PIA register, procurement ticket, and risk-tracking reviews are completely passive and safe
  during normal operations.

## 5. Security Checklist

### DPB-PIA-001 Mandatory PIA/DPIA Trigger Thresholds for High-Risk Processing Initiatives

- **Requirement:** Organizations MUST enforce a mandatory privacy screening gate during project
  initiation, product onboarding, and third-party vendor procurement that triggers a full PIA/DPIA
  whenever processing meets defined high-risk thresholds (including sensitive personal categories,
  large-scale behavioral monitoring or profiling, automated high-impact decisions, novel biometric/AI
  processing, cross-system linkage, or onboarding new personal-data sub-processors).
- **Security Objective:** Prevent high-risk personal data systems and vendors from reaching production
  without structured privacy risk analysis.
- **Risk:** Optional or ad-hoc PIA processes get skipped during tight release schedules or shadow SaaS
  purchases, leaving high-impact privacy harms undiscovered until public incidents occur.
- **Applicability:** Product development pipelines, internal IT procurements, and AI/analytics projects.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the PIA standard and screening questionnaire to confirm explicit, objective trigger
     thresholds matching organizational risk appetite and applicable frameworks.
  2. Cross-reference the past 12 months of newly onboarded vendors processing PII and major customer-facing
     feature launches against the PIA register.
  3. Confirm every project or vendor meeting high-risk trigger criteria completed triage and full PIA
     initiation prior to production data ingestion.
- **Expected Result:** Documented objective triggers govern PIA initiation, integrated into project
  and procurement gates, with zero unscreened high-risk launches in sampled history.
- **Evidence:** Approved PIA screening policy, last-12-months vendor/feature launch reconciliation, and
  completed triage questionnaires.
- **Remediation:** Embed mandatory privacy triage questions into vendor security reviews and project
  kickoff templates, and conduct retroactive PIAs for any unscreened active systems.
- **References:** NIST SP 800-53 Rev. 5, RA-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (ID.RA-P,
  GV.PO-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  Regulation (EU) 2016/679 (GDPR), Article 35 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>;
  ISO/IEC 27701:2025 (PIMS — named reference only)

### DPB-PIA-002 End-to-End Personal Data Flow Mapping and Data Elements Inventory

- **Requirement:** Every full PIA MUST document concrete, technically verified data-flow diagrams and
  field-level inventories tracing personal data from collection through APIs, caches, message queues,
  databases, analytics warehouses, backup regions, and external third-party recipients—including data
  retention durations (`DPB-RETENTION-001`) and user rights paths (`DPB-PRIVACY-004`, `DPB-PRIVACY-005`).
- **Security Objective:** Ground risk assessment in actual engineering data flows rather than
  high-level marketing descriptions that omit downstream copies and logs.
- **Risk:** Incomplete narrative PIAs miss intermediate logs, crash trackers, and cross-region replicas
  where personal data leaks or escapes deletion controls.
- **Applicability:** All initiatives undergoing a full PIA/DPIA.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample three completed PIAs from the past year and inspect their data-flow diagrams and element
     tables.
  2. Compare each PIA's documented stores and recipients against actual architecture specs (`DPB-DESIGN`),
     third-party script inventories, and RoPA entries (`DPB-PRIVACY-001`).
  3. Confirm each diagram records storage regions, retention targets, and external recipients accurately.
- **Expected Result:** Completed PIAs contain accurate, engineering-verified data-flow diagrams and
  field inventories matching deployed storage and third-party integration paths.
- **Evidence:** Sampled PIA data-flow diagrams, field-element inventories, and architecture parity
  verification notes.
- **Remediation:** Require system architects to validate PIA data-flow diagrams against schemas,
  network egress logs, and RoPA records before PIA sign-off.
- **References:** NISTIR 8062, Section 3 & Section 4 — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>;
  NIST SP 800-53 Rev. 5, RA-8, PT-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Privacy Framework v1.1 (ID.IM-P, ID.DE-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-PIA-003 Systematic Privacy Risk Scoring, Re-Identification Analysis, and Proportionality Review

- **Requirement:** PIAs MUST evaluate both **privacy risks from problematic data actions**
  (unwanted collection, surveillance, non-transparent profiling, re-identification, or cross-context
  linkage per NISTIR 8062 / NIST Privacy Framework) and **security breach impact** (`DPB-CLASS-001`),
  assessing necessity and proportionality of each data element and documenting residual risk ratings
  reviewed by qualified privacy and security stakeholders.
- **Security Objective:** Distinguish inherent privacy harms caused by authorized processing design from
  external attacker security breaches, ensuring neither risk vector is overlooked.
- **Risk:** Reducing a PIA to a generic IT security checklist misses harms such as excessive tracking,
  inaccurate automated profiling, and unconsented inference even when servers are well patched.
- **Applicability:** All initiatives undergoing a full PIA/DPIA.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the PIA assessment methodology and sampled PIA reports to confirm risks are analyzed
     separately for security breach impact and problematic data actions (necessity, proportionality,
     transparency, re-identification/linkage risk).
  2. Confirm necessity/proportionality challenges examine whether less-invasive alternatives (e.g.,
     aggregation, shorter retention, local processing) were evaluated.
  3. Verify qualified security and privacy reviewers (or Data Protection Officer where appointed)
     recorded independent sign-off notes.
- **Expected Result:** Sampled PIAs document proportionality evaluations, problematic-data-action risk
  scores, re-identification considerations, and independent reviewer sign-offs.
- **Evidence:** PIA risk methodology rubric, sampled completed risk matrices, and reviewer sign-off
  records.
- **Remediation:** Update PIA templates with NISTIR 8062 problematic-data-action categories and
  necessity-alternatives sections, and enforce independent privacy review sign-off.
- **References:** NISTIR 8062, Section 4 (Privacy Risk Model) —
  <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>; NIST Privacy Framework v1.1 (ID.RA-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, RA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-PIA-004 Binding Mitigation Action Plans Tracking Privacy Risks to Production Closure

- **Requirement:** Every medium, high, or critical privacy risk identified during a PIA MUST produce a
  tracked mitigation plan linked to engineering tickets with assigned owners, target completion dates,
  and verification criteria; high or critical unmitigated privacy risks MUST block production launch
  until implemented and verified (or formally escalated under time-bound executive risk acceptance
  where permitted).
- **Security Objective:** Ensure PIA findings drive concrete engineering changes rather than becoming
  archived PDF reports disconnected from release readiness.
- **Risk:** Completing a PIA that lists high privacy risks while silently shipping the feature anyway
  renders the assessment ineffective and leaves severe exposures live.
- **Applicability:** All projects, features, and vendor onboardings with open PIA findings.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect open and recently closed PIA mitigation plans and trace listed technical controls (e.g.,
     IP masking, retention TTLs, consent gating) to linked Jira/issue tracker tickets.
  2. Verify whether features with unresolved High/Critical PIA findings were held prior to launch or
     covered by explicit time-bounded executive risk acceptance with compensating controls.
  3. Confirm closed mitigation tickets attach implementation verification evidence rather than self-asserted
     closure.
- **Expected Result:** PIA findings track through engineering tickets with evidence-verified closure,
  and High/Critical risks never silently ship unmitigated.
- **Evidence:** PIA mitigation tracker, sampled linked engineering closure tickets, and any formal
  risk acceptance memos.
- **Remediation:** Link PIA registers directly to release-blocker issue trackers and enforce verification
  sign-off before lifting launch holds on High/Critical privacy risks.
- **References:** NIST SP 800-53 Rev. 5, RA-8, PM-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (ID.RA-P,
  GV.RM-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-PIA-005 Periodic PIA Re-Evaluation on Material Processing, Vendor, or Jurisdictional Changes

- **Requirement:** Organizations MUST maintain a living PIA register and trigger mandatory PIA
  re-evaluation on a defined cadence (at least every 12–24 months for high-risk processing) and
  immediately upon material scope changes—such as adding new personal data fields, integrating AI/ML
  training or new sub-processors, expanding cross-border transfers, or experiencing a related privacy
  incident.
- **Security Objective:** Prevent approved point-in-time PIAs from becoming dangerously outdated as
  product features, vendors, and data pipelines evolve.
- **Risk:** A system cleared under a narrow initial PIA frequently evolves into high-risk profiling or
  adds unvetted SaaS sub-processors years later with no refreshed assessment.
- **Applicability:** All active systems and vendors covered by existing PIAs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the active PIA register for review timestamps and verify high-risk processing assessments
     show review or update within the required periodic cadence.
  2. Cross-check recent material changes (new AI features, sub-processor changes, or schema expansions
     affecting PII) against PIA revision history to verify trigger-based updates occurred.
  3. Confirm retired systems or terminated vendors record formal PIA closure matching decommissioning
     records (`DPB-DISPOSAL-005`).
- **Expected Result:** Active PIAs carry current periodic reviews and show documented revisions when
  material data-flow or vendor changes occurred.
- **Evidence:** PIA register review schedule extract, sampled change-triggered PIA revision logs, and
  change-management integration triggers.
- **Remediation:** Schedule automated periodic review reminders in the PIA register and tie sub-processor
  additions and `DPB-DESIGN-005` schema changes to mandatory PIA delta reviews.
- **References:** NIST SP 800-53 Rev. 5, RA-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST Privacy Framework v1.1 (GV.RM-P,
  ID.RA-P) — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  ISO/IEC 27701:2025 (PIMS — named reference only)

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-PIA-001 | Mandatory PIA/DPIA Trigger Thresholds for High-Risk Processing Initiatives | Required | NOT-TESTED | | | | |
| DPB-PIA-002 | End-to-End Personal Data Flow Mapping and Data Elements Inventory | Required | NOT-TESTED | | | | |
| DPB-PIA-003 | Systematic Privacy Risk Scoring, Re-Identification Analysis, and Proportionality Review | Required | NOT-TESTED | | | | |
| DPB-PIA-004 | Binding Mitigation Action Plans Tracking Privacy Risks to Production Closure | Required | NOT-TESTED | | | | |
| DPB-PIA-005 | Periodic PIA Re-Evaluation on Material Processing, Vendor, or Jurisdictional Changes | Recommended | NOT-TESTED | | | | |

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
| Total controls | 5 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- NISTIR 8062, _An Introduction to Privacy Engineering and Risk Management in Federal Systems_
  (2017) — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf> — US-GOV-PUBLIC-DOMAIN
- Regulation (EU) 2016/679 (General Data Protection Regulation) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679> — EUR-LEX-PUBLIC-TEXT
  (named reference only; not legal advice)
- ISO/IEC 27701:2025, _Information security, cybersecurity and privacy protection — Privacy
  information management systems — Requirements and guidance_ (named reference only)

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
