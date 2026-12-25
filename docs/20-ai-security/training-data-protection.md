# Training Data Protection Checklist

## Metadata

- **Checklist ID:** AIS-TRAINING
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** ML/LLM pre-training, supervised fine-tuning (SFT), RLHF/DPO
  preference pipelines, evaluation datasets, and enterprise data curation stores
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Training and fine-tuning datasets permanently shape model behavior and can leak memorized PII,
secrets, or copyrighted material directly into production completions (`LLM02:2025`, `LLM04:2025`).
Poisoned training examples can also plant dormant backdoors triggered by subtle tokens that pass
ordinary functional accuracy tests. Unlike database tables, **you cannot trivially `DELETE FROM`
weights** once sensitive or poisoned data has been trained into a model.

This checklist specifies verifiable training-data protection controls aligned with OWASP Top 10
for LLM Applications (2025, `LLM04:2025`, `LLM02:2025`), NIST AI 600-1, NIST Privacy Framework v1.1,
and NIST SP 800-218A.

## 2. Scope

**In scope**

- Data lineage, provenance, and licensing authorization (`AIS-TRAINING-001`)
- PII, secret, and credential scrubbing before training (`AIS-TRAINING-002`)
- Training data poisoning and backdoor anomaly screening (`AIS-TRAINING-003`)
- Dataset storage access control, encryption, and versioning (`AIS-TRAINING-004`)
- Separation of training, validation, and production customer data (`AIS-TRAINING-005`)
- Unlearning, retraining cadence, and erasure handling (`AIS-TRAINING-006`)

**Out of scope**

- RAG vector store ingestion and deletion — see [RAG Security](rag-security.md) (`AIS-RAG`)
- Model output PII leakage filtering — see
  [Sensitive Information Disclosure](sensitive-information-disclosure.md) (`AIS-DISCLOSURE`)
- Legal interpretation of privacy/IP statutes — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)

## 3. Applicability

- Controls `AIS-TRAINING-001` through `AIS-TRAINING-006` apply to any organization pre-training,
  fine-tuning, RLHF-tuning, or curating labeled evaluation datasets for AI models.

## 4. Prerequisites

- **Access required:** Dataset manifests/data cards, ETL curation scripts, secret/PII scrubbing
  configs, training-bucket IAM policies, and fine-tuning run metadata.
- **Permissions:** Read-only auditor access to dataset governance records and anonymized sample
  validation outputs (avoid viewing raw unmasked training PII unless legally authorized).
- **Preparation:** Inventory all fine-tuning corpora, external scraped/public sources, crowd-
  labeled preference sets, and retention/deletion requests.
- **Authorisation:** Passive pipeline and manifest review requires written owner approval.

### Verification safety

- Never export raw training datasets holding personal data or credentials outside approved
  encrypted ML environments during verification.

## 5. Security Checklist

### AIS-TRAINING-001 Dataset Provenance, Lineage & Authorized Use Verification

- **Requirement:** Every training, fine-tuning, and RLHF dataset must maintain an immutable
  **dataset card / lineage manifest** documenting exact source origin, collection date, legal/
  license basis and permitted usage, consent/opt-out status, preprocessing transforms, and SHA-256
  content hash — prohibiting ingestion of unverified scraped or unlicensed corpora (`LLM04:2025`,
  `NIST SP 800-218A`).
- **Security Objective:** Preserve end-to-end auditability from model weights back to authorized
  source data and prevent unauthorized IP or tainted sources from entering models.
- **Risk:** Untracked data pulls break breach impact assessment, violate customer opt-out terms,
  and leave organizations unable to identify which models trained on a compromised dataset.
- **Applicability:** All internally curated, licensed, synthetic, or community training datasets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample recent fine-tuned model releases and trace backward from model card → training job →
     versioned dataset hash → documented source provenance and legal approval.
  2. Verify unapproved external dataset URLs cannot be pulled automatically by training jobs.
- **Expected Result:** Every production fine-tuned model maps unambiguously to versioned,
  provenance-verified, legally approved dataset snapshots.
- **Evidence:** Sample model-to-dataset lineage record and source-approval sign-off.
- **Remediation:** Adopt versioned dataset registries/manifests (e.g., DVC/LakeFS/MLflow lineage),
  require data-card sign-off pre-training, and restrict training egress to approved registries.
- **References:** NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final>;
  NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>; OWASP Top 10 for LLM
  Applications (2025, `LLM04:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-TRAINING-002 Pre-Training PII, Secret & Sensitive Data Scrubbing

- **Requirement:** Automated sanitization pipelines must run **prior to training/fine-tuning** to
  detect, redact, tokenize, or exclude **hardcoded secrets, API keys, passwords, source-code
  credentials, and unnecessary PII/PHI** (plus deduplicate repetitive records that sharply increase
  verbatim memorization risk), verifying scrub effectiveness via post-pipeline sampling (`LLM02:2025`).
- **Security Objective:** Prevent models from memorizing and later regurgitating credentials,
  customer emails, national IDs, or private records to unrelated users.
- **Risk:** Once trained into weights, memorized secrets or PII can be extracted by targeted
  completion prompts and cannot be deleted cleanly without retraining.
- **Applicability:** All fine-tuning, RLHF, and custom pre-training pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect curation pipelines verifying automated secret scanners and PII entity recognizers
     (plus deduplication steps) execute before dataset promotion to training storage.
  2. Feed a synthetic staging dataset seeded with fake API keys and PII tokens confirming the
     scrubber catches and redacts/drops seeded values within documented recall thresholds.
- **Expected Result:** Automated secret/PII scrubbing and deduplication run as mandatory
  pre-training gates with verified detection performance.
- **Evidence:** Pipeline config excerpt and synthetic-canary scrubbing test report.
- **Remediation:** Insert automated secret/PII sanitization and deduplication stages pre-training,
  block direct raw-dump fine-tuning, and document residual memorization risk where PII is required.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM02:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST Privacy Framework v1.1 —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### AIS-TRAINING-003 Data Poisoning & Label-Flip / Backdoor Anomaly Screening

- **Requirement:** Training pipelines ingesting external, crowdsourced, or user-feedback data
  must apply **integrity and statistical anomaly checks** detecting suspicious duplicates, label
  skew, outlier clusters, hidden triggers, unexpected Unicode tags, or injection strings before
  merging batches — using peer review/human curation for high-impact preference (`RLHF`/`DPO`)
  datasets (`LLM04:2025`, `MITRE ATLAS`).
- **Security Objective:** Detect intentional poisoning campaigns attempting to skew model outputs,
  weaken safety refusals, or plant dormant trigger backdoors.
- **Risk:** Poisoning as little as a fraction of a percent of fine-tuning or RLHF examples can
  reliably bypass model alignment or force attacker-chosen outputs on trigger phrases.
- **Applicability:** All fine-tuning, RLHF/feedback-loop, and continuous-learning pipelines.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review ingestion QA checks verifying outlier/distribution drift monitoring, duplicate-burst
     detection, and prompt-injection/trigger scanning on candidate training batches.
  2. Confirm external or end-user feedback (thumbs-up/down, chat logs) enters an isolated review
     queue rather than auto-retraining production models unchecked.
- **Expected Result:** Automated anomaly checks and human review quarantine tainted or anomalous
  training batches prior to model training.
- **Evidence:** Dataset QA/drift check report and feedback-curation approval workflow docs.
- **Remediation:** Gate feedback loops behind curated approval queues, add automated distribution/
  outlier/injection checks, and maintain immutable golden evaluation splits.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM04:2025`) —
  <https://genai.owasp.org/llm-top-10/>; MITRE ATLAS — <https://atlas.mitre.org/>

### AIS-TRAINING-004 Training Dataset Access Control, Encryption & Immutability

- **Requirement:** Raw and curated training datasets must be encrypted at rest (KMS) and in transit
  (TLS 1.2+/1.3), restricted strictly via least-privilege IAM to dedicated curation/training roles
  (separating write/append rights from read-only training job runners), versioned immutably to
  prevent silent retroactive tampering, and logged for all bulk reads and modifications.
- **Security Objective:** Protect training assets from unauthorized alteration (poisoning) and
  confidential data exfiltration.
- **Risk:** World-writable training buckets let any compromised CI job or contractor silently swap
  poisoned files directly into the next scheduled fine-tuning run.
- **Applicability:** All cloud and on-premises training data lakes and annotation platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit bucket/dataset-registry ACLs verifying KMS encryption, object versioning/immutability,
     blocked public access, and read-only mounts for training GPU workers.
  2. Confirm access/modification audit logs flow to centralized monitoring with alerts on
     unexpected dataset writes or bulk downloads.
- **Expected Result:** Training stores are encrypted, immutable/versioned, least-privilege, and
  audited against silent tampering or theft.
- **Evidence:** Storage ACL/versioning policy export and audit-log configuration check.
- **Remediation:** Enable immutability/versioning on curated snapshots, downgrade training jobs to
  read-only dataset hashes, and restrict curation writes to reviewed pipelines.
- **References:** NIST SP 800-53 Rev. 5 (`SC-28`, `AC-6`, `SI-7`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218A —
  <https://csrc.nist.gov/pubs/sp/800/218/a/final>

### AIS-TRAINING-005 Strict Isolation of Customer, Evaluation & Cross-Tenant Training Data

- **Requirement:** Production customer prompts and uploaded files must **never** be used to train
  or fine-tune shared foundation or cross-tenant models **without explicit informed opt-in and
  documented legal basis** (`AIS-ACCESS-006`). Additionally, **holdout security/evaluation datasets
  must remain strictly segregated** from training corpora to prevent benchmark contamination and
  overfitting illusions.
- **Security Objective:** Honor customer confidentiality and prevent false assurance caused by
  models memorizing evaluation test questions.
- **Risk:** Mixing Tenant A's data into a shared fine-tuned model leaks private facts to Tenant B;
  leaking red-team eval sets into training creates dangerously inflated safety scores.
- **Applicability:** Multi-tenant SaaS AI builders, enterprise ML teams, and evaluation pipelines.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect data-routing pipelines confirming tenant prompts are excluded from shared fine-tuning
     buckets unless explicitly opted in, and customer-specific adapters isolate weights per tenant.
  2. Verify hash/overlap checks confirm evaluation and red-team benchmark sets never appear inside
     training manifests.
- **Expected Result:** Tenant data is excluded from shared training by default, and evaluation sets
  stay isolated from training corpora.
- **Evidence:** Data-routing policy review and train/eval deduplication overlap check output.
- **Remediation:** Segregate tenant fine-tuning jobs/storage per customer, enforce opt-in flags
  server-side, and run automated decontamination checks between train and eval sets.
- **References:** NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>;
  NIST Privacy Framework v1.1 — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

### AIS-TRAINING-006 Erasure Requests, Retraining Cadence & Differential Privacy Considerations

- **Requirement:** Organizations fine-tuning models on personal data must maintain a documented
  **deletion/remediation plan** addressing right-to-erasure or discovered secret leakage — tracking
  exact models trained on each subject/record so affected models can be **retrained from clean
  snapshots** (or retired) within policy SLAs — and should evaluate privacy-enhancing techniques
  such as **differential privacy (`DP-SGD`, `NIST SP 800-226`)** when training on high-risk PII.
- **Security Objective:** Ensure privacy/erasure obligations and post-incident secret remediation
  remain executable even when data enters parametric model weights.
- **Risk:** Failing to track which model versions ingested a leaked secret or revoked user's data
  leaves organizations unable to remediate compliance or breach obligations.
- **Applicability:** Fine-tuned and custom-trained models ingesting personal or sensitive data.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the model-retraining/erasure runbook confirming dataset lineage can identify every
     checkpoint trained on a flagged record and trigger scheduled clean retraining/retirement.
  2. Where sensitive PII fine-tuning occurs, check whether privacy-budget/DP controls or strong
     anonymization alternatives were formally assessed (`NIST SP 800-226`).
- **Expected Result:** Clean retraining/retirement workflows are documented and linked to dataset
  lineage, and privacy-enhancing options are assessed for sensitive training sets.
- **Evidence:** Erasure-to-retrain runbook and privacy/DP assessment record.
- **Remediation:** Prefer RAG over fine-tuning for mutable/regulated personal data so deletions
  stay instantaneous; schedule periodic clean retrains for fine-tuned models holding mutable data.
- **References:** NIST SP 800-226 — <https://csrc.nist.gov/pubs/sp/800/226/final>;
  NIST Privacy Framework v1.1 — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-TRAINING-001 | Dataset Provenance, Lineage & Authorized Use Verification | Required | `NOT-TESTED` | | | | |
| AIS-TRAINING-002 | Pre-Training PII, Secret & Sensitive Data Scrubbing | Required | `NOT-TESTED` | | | | |
| AIS-TRAINING-003 | Data Poisoning & Label-Flip / Backdoor Anomaly Screening | Recommended | `NOT-TESTED` | | | | |
| AIS-TRAINING-004 | Training Dataset Access Control, Encryption & Immutability | Required | `NOT-TESTED` | | | | |
| AIS-TRAINING-005 | Strict Isolation of Customer, Evaluation & Cross-Tenant Training Data | Required | `NOT-TESTED` | | | | |
| AIS-TRAINING-006 | Erasure Requests, Retraining Cadence & Differential Privacy Considerations | Recommended | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the datasets, curation pipelines,
lineage registries, and fine-tuned models actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US-GOV-PUBLIC-DOMAIN
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework v1.1 —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-226 — <https://csrc.nist.gov/pubs/sp/800/226/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- MITRE ATLAS — <https://atlas.mitre.org/> — APACHE-2.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
