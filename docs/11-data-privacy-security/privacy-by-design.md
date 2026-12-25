# Privacy by Design Checklist

## Metadata

- **Checklist ID:** DPB-DESIGN
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Software architecture, web/mobile UX, API design, analytics
  telemetry, AI/ML training pipelines, and SSDLC design gates
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Retrofitting privacy controls onto an application or data pipeline after launch—when excessive user
fields are already baked into schemas, identifiers are linked across analytics tables, and defaults
opt users into broad sharing—is brittle and prohibitively expensive. Privacy by Design embeds
data minimization, protective defaults, and architectural unlinkability directly into system design
before code is written.

This checklist defines verifiable engineering requirements for privacy-protective defaults,
schema/telemetry minimization, NISTIR 8062 privacy engineering objectives (predictability,
manageability, disassociability), cross-context unlinkability, design gates, and AI data privacy
governance aligned with NIST Privacy Framework v1.1 (Dec 2026), NISTIR 8062, and NIST SP 800-53
Rev. 5 (`PM-25`, `PT-2`, `SA-8`).

## 2. Scope

**In scope**

- Privacy-protective default settings and opt-in collection architecture (`DPB-DESIGN-001`)
- Data minimization at schema, API contract, and telemetry instrumentation layers (`DPB-DESIGN-002`)
- Architectural predictability, manageability, and disassociability engineering (`DPB-DESIGN-003`)
- Identity and activity unlinkability across analytical and telemetry systems (`DPB-DESIGN-004`)
- Privacy architecture gate reviews before feature release and schema expansion (`DPB-DESIGN-005`)
- AI training and inference data privacy governance (`DPB-DESIGN-006`)

**Out of scope**

- Legal compliance impact workflows and regulatory risk scoring — see
  [Privacy Impact Assessment](privacy-impact-assessment.md) (`DPB-PIA`)
- Secure coding, SAST, and CI/CD pipeline hardening — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- Detailed cryptographic key management and storage encryption — see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All newly designed or refactored user-facing applications, APIs, and data schemas (`DPB-DESIGN-001`,
  `DPB-DESIGN-002`, `DPB-DESIGN-003`, `DPB-DESIGN-005`).
- Product analytics, telemetry collectors, and identity federation integrations (`DPB-DESIGN-004`).
- Organizations building, fine-tuning, or integrating generative AI / ML models over customer or
  operational datasets (`DPB-DESIGN-006`).

## 4. Prerequisites

- **Access required:** Read-only access to UI account-creation/preference flows, OpenAPI/GraphQL
  contracts, database schemas, telemetry event schemas, architecture decision records (ADRs), and AI
  model training data-lineage registries.
- **Permissions:** Security and privacy architecture read permissions across design repositories,
  feature-flag configs, and ML data catalogs.
- **Preparation:** Obtain the organization's privacy design principles, default user profile configs,
  and recent feature architecture review records.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the system
  and engineering owners within the agreed scope.

### Verification safety

- Architecture reviews, OpenAPI contract checks, schema audits, and preference-default inspections are
  passive and safe.
- Inspecting new user onboarding defaults in UIs MUST use dedicated staging test accounts.

## 5. Security Checklist

### DPB-DESIGN-001 Privacy-Protective Default Settings and Opt-In Collection Architecture

- **Requirement:** New user accounts, application clients, and feature rollouts MUST default to the
  most privacy-protective settings (public profile visibility off, optional telemetry/profiling
  disabled, third-party data sharing disabled, and location/contact sync strictly opt-in) without
  dark patterns or nudging users into broader exposure during onboarding.
- **Security Objective:** Protect users who do not actively alter settings from unintended public
  disclosure or unnecessary tracking.
- **Risk:** Permissive defaults ("public by default" profiles or pre-enabled tracking toggles) expose
  personal records of millions of passive users immediately upon feature launch.
- **Applicability:** Consumer platforms, SaaS collaboration apps, mobile apps, and identity portals.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. In staging, register a brand-new standard user account accepting default prompts without changing
     optional settings.
  2. Inspect the resulting database/API preference object (`privacy_settings`, `marketing_opt_in`,
     `profile_visibility`, `telemetry_enabled`) to verify all optional sharing and tracking flags
     default to `false` / `private`.
  3. Inspect new feature release templates to confirm opt-in rather than silent opt-out behavior for
     newly introduced personal data processing.
- **Expected Result:** Freshly created accounts and new features default to private/minimal sharing
  settings requiring explicit user opt-in for optional exposure or secondary tracking.
- **Evidence:** Default user-preference configuration code and staging post-registration setting JSON
  excerpt.
- **Remediation:** Change default account/feature settings schemas to opt-in (`false` / `private`)
  across backend creation handlers and migrate legacy permissive defaults safely with notice.
- **References:** NIST Privacy Framework v1.1 (CT.PO-P, CM.AW-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, PT-4, PM-25 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Regulation (EU) 2016/679 (GDPR), Article 25(2) (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

### DPB-DESIGN-002 Data Minimization at Schema, API Contract, and Telemetry Instrumentation Layers

- **Requirement:** Application forms, API request/response contracts, and analytics SDKs MUST collect,
  persist, and return strictly the minimum personal attributes necessary for the stated function—making
  non-essential identity fields optional or absent, rejecting undocumented extra fields, and storing
  coarse attributes (e.g., verification boolean `age_verified=true`) rather than raw identity
  documents or full birthdates wherever possible.
- **Security Objective:** Prevent sensitive personal attributes from ever entering storage if they are
  not functionally required, eliminating breach exposure by construction.
- **Risk:** Collecting unnecessary full birthdates, physical addresses, or raw ID images "in case we
  need them later" creates toxic data liabilities with zero operational value.
- **Applicability:** Registration forms, KYC/verification workflows, OpenAPI contracts, and mobile/web
  analytics instrumentation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit registration, checkout, and onboarding schemas against documented business necessity; flag
     mandatory fields (such as full birth date, phone, gender, or full address) where not functionally
     required.
  2. Review KYC/age/attribute verification flows to verify systems retain verification outcome tokens
     and discard raw identity documents promptly post-verification unless legally bound.
  3. Inspect OpenAPI/GraphQL response models to confirm extra unrequested PII attributes are omitted
     (`API-OUTPUT-001`, `WEB-SENSDATA-001`).
- **Expected Result:** Schemas, forms, and APIs omit unnecessary personal fields, retain boolean/token
  attestations instead of raw identity artifacts where viable, and document field-level necessity.
- **Evidence:** Schema necessity review notes, verification document disposal workflow, and API DTO
  allowlist configs.
- **Remediation:** Mark non-essential form fields optional or remove them, replace raw verification
  artifact storage with signed outcome attestations, and prune unused columns from schemas.
- **References:** OWASP ASVS v5.0.0-V14.2.6 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, PT-3, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST Privacy Framework v1.1 (CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-DESIGN-003 Architectural Predictability, Manageability, and Disassociability Engineering

- **Requirement:** System architectures processing personal data MUST embed the three NISTIR 8062
  privacy engineering objectives into technical design decisions: **predictability** (transparent
  observable data flows matching user expectations), **manageability** (granular APIs and schemas
  supporting selective modification, withdrawal, and deletion), and **disassociability** (separating
  identity attributes from operational transactions via pseudonymous handles, minimal payloads, or
  unlinkable tokens where identity is unneeded).
- **Security Objective:** Translate abstract privacy principles into concrete software architecture
  patterns resistant to silent tracking and tightly coupled PII leakage.
- **Risk:** Tightly coupling raw user identities directly into every microservice message, queue, and
  analytical event makes selective deletion and disassociation structurally impossible later.
- **Applicability:** Distributed system architects, platform engineering teams, and product backends.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review architecture decision records (ADRs) and data-flow diagrams for key user-facing systems to
     verify explicit separation of direct identity stores from operational/transactional payloads
     (disassociability).
  2. Verify microservices schemas support field-level modification and deletion (`DPB-PRIVACY-005`)
     rather than embedding immutable PII blobs inside append-only event logs (manageability).
  3. Compare architectural data flows against user-facing disclosures to verify no undisclosed
     background sharing or enrichment occurs (predictability).
- **Expected Result:** System ADRs and event schemas separate direct identities from operational
  events, support granular lifecycle updates without immutable PII traps, and align with disclosures.
- **Evidence:** System ADRs, event-bus schema definitions lacking raw PII, and manageability workflow
  reviews.
- **Remediation:** Refactor append-only event schemas to reference resolvable subject IDs rather than
  embedding raw PII payloads, and segregate identity vaults from operational event buses.
- **References:** NISTIR 8062, Section 2 & Section 3 (Privacy Engineering Objectives) —
  <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>; NIST Privacy Framework v1.1 (ID.DE-P, CT.DM-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### DPB-DESIGN-004 Identity and Activity Unlinkability Across Analytical and Telemetry Systems

- **Requirement:** Product telemetry, usage metrics, crash reports, and multi-service analytics MUST
  NOT reuse stable cross-context user identifiers (such as raw primary user IDs, email hashes, or
  persistent hardware/advertising IDs) across unrelated product contexts or partner feeds where
  correlation is not strictly authorized, using rotating context-scoped pseudonymous identifiers
  instead (`DPB-ANON-002`).
- **Security Objective:** Prevent passive behavioral profiling and cross-system correlation across
  distinct product features, third-party tools, and operational crash dumps.
- **Risk:** Embedding the same persistent `user_id` or email hash into web analytics, mobile crash
  logs, and billing events lets third parties or internal leaks reconstruct complete user timelines.
- **Applicability:** Multi-product platforms, analytics event schemas, mobile crash reporting, and
  federated SSO relying-party integrations (pairwise subject identifiers).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect telemetry event schemas across at least two distinct subsystems (e.g., frontend product
     analytics and crash reporting) to verify whether a shared raw `user_id` or email hash is emitted.
  2. Verify OIDC/federated external relying-party integrations evaluate pairwise pseudonymous `sub`
     identifiers where cross-RP correlation is unnecessary.
  3. Confirm analytics event identifiers rotate periodically or scope exclusively per purpose context.
- **Expected Result:** Unrelated telemetry and external federation contexts use unlinkable/pairwise
  or rotating context-scoped identifiers rather than global stable user IDs.
- **Evidence:** Telemetry schema diffs, OIDC pairwise identifier config, and event payload samples.
- **Remediation:** Introduce context-specific rotating pseudonymous IDs for analytics/crash tools
  and enable pairwise subject identifiers on external SSO integrations.
- **References:** NISTIR 8062, Section 3 (Disassociability) —
  <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf>; NIST SP 800-53 Rev. 5, PM-25, PT-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-DESIGN-005 Privacy Architecture Gate Reviews Before Feature Release and Schema Expansion

- **Requirement:** Engineering change management MUST incorporate a mandatory privacy-by-design review
  gate during RFC/design sign-off and schema/API expansion for features introducing new personal data
  types, new third-party SDKs/sub-processors, cross-system joins, or automated profiling, blocking
  release until design mitigations and `DPB-PIA` triage are recorded.
- **Security Objective:** Catch invasive telemetry, missing deletion hooks, and undisclosed sharing
  before engineering teams ship irreversible data pipelines to production.
- **Risk:** Without formal pre-release gates, teams ship permanent schemas and third-party trackers
  under sprint pressure that require months of risky migration to unwind afterward.
- **Applicability:** Engineering RFC processes, product release checklists, and data-platform schema
  approvals.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect engineering RFC templates, Jira/release readiness checklists, and CI/PR ownership rules
     (`CODEOWNERS` on telemetry/schema paths) to verify mandatory privacy review triggers.
  2. Sample five recent production releases involving new personal data attributes or external SDKs and
     verify recorded privacy review sign-off before deployment.
  3. Confirm rejected or deferred privacy findings block production feature-flag enablement until
     resolved (`DPB-PIA-004`).
- **Expected Result:** Release workflows enforce privacy design gates on personal-data expansions,
  evidenced across sampled production feature launches.
- **Evidence:** RFC/release gate checklists, `CODEOWNERS` schema rules, and five sampled pre-release
  privacy sign-offs.
- **Remediation:** Embed privacy design triage questions into RFC and PR templates, assign privacy
  reviewers to schema/SDK paths via `CODEOWNERS`, and require triage sign-off before launch.
- **References:** NIST Privacy Framework v1.1 (GV.PO-P, ID.RA-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, PM-25, SA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Regulation (EU) 2016/679 (GDPR), Article 25 (named reference only) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679>

### DPB-DESIGN-006 AI Training and Inference Data Privacy Governance

- **Requirement:** AI and machine learning systems consuming operational or user-generated data for
  model training, fine-tuning, retrieval-augmented generation (RAG), or prompt evaluation MUST verify
  explicit lawful basis/consent for training use, scrub unrequired PII prior to corpus ingestion,
  isolate per-tenant RAG retrieval indexes against cross-tenant context leakage, and mitigate model
  memorization and inference risks aligned with NIST Privacy Framework v1.1 AI privacy guidance.
- **Security Objective:** Prevent unauthorized inclusion of private user data in shared model weights,
  RAG indexes, or external inference logs, and defend against unintended PII regurgitation.
- **Risk:** Fine-tuning foundation models or indexing multi-tenant RAG stores on raw customer tickets
  exposes one user's personal records verbatim in another user's model completions.
- **Applicability:** Internal ML platforms, RAG pipelines, fine-tuning workflows, and AI-enabled
  product features.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect ML/AI training data lineage records to verify every dataset used for training or
     fine-tuning carries documented training authorization (`DPB-PRIVACY-002`) and automated PII
     scrubbing/de-identification prior to training.
  2. Verify RAG vector databases and retrieval APIs enforce strict tenant and user ACL filtering BEFORE
     passing retrieved chunks into LLM context prompts.
  3. Confirm external LLM provider integrations disable prompt/completion training retention
     contractually and technically (`zero-data-retention` / opted-out enterprise endpoints).
- **Expected Result:** AI training sets exclude unauthorized/unscrubbed PII, RAG queries isolate
  tenant ACLs before prompt construction, and inference endpoints prohibit vendor training retention.
- **Evidence:** AI data-lineage records, PII pre-training scrubber logs, RAG tenant-ACL test results,
  and inference endpoint zero-retention settings.
- **Remediation:** Insert PII redaction and training-consent filters ahead of corpus ingestion, enforce
  pre-retrieval metadata ACL filtering in vector stores, and bind enterprise non-training AI APIs.
- **References:** NIST Privacy Framework v1.1 (AI Privacy Risk Guidance, CT.PO-P, PR.DS-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, PT-2, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-226 (Differential Privacy in ML) — <https://csrc.nist.gov/pubs/sp/800/226/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-DESIGN-001 | Privacy-Protective Default Settings and Opt-In Collection Architecture | Required | NOT-TESTED | | | | |
| DPB-DESIGN-002 | Data Minimization at Schema, API Contract, and Telemetry Instrumentation Layers | Required | NOT-TESTED | | | | |
| DPB-DESIGN-003 | Architectural Predictability, Manageability, and Disassociability Engineering | Recommended | NOT-TESTED | | | | |
| DPB-DESIGN-004 | Identity and Activity Unlinkability Across Analytical and Telemetry Systems | Recommended | NOT-TESTED | | | | |
| DPB-DESIGN-005 | Privacy Architecture Gate Reviews Before Feature Release and Schema Expansion | Required | NOT-TESTED | | | | |
| DPB-DESIGN-006 | AI Training and Inference Data Privacy Governance | Recommended | NOT-TESTED | | | | |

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

- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- NISTIR 8062, _An Introduction to Privacy Engineering and Risk Management in Federal Systems_
  (2017) — <https://nvlpubs.nist.gov/nistpubs/ir/2017/NIST.IR.8062.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-226, _Guidelines for Evaluating Differential Privacy Guarantees_ (Mar 2025) —
  <https://csrc.nist.gov/pubs/sp/800/226/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard, v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- Regulation (EU) 2016/679 (General Data Protection Regulation) —
  <https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679> — EUR-LEX-PUBLIC-TEXT
  (named reference only; not legal advice)

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
