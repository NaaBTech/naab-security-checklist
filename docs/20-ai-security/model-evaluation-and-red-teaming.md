# Model Evaluation and Red Teaming Checklist

## Metadata

- **Checklist ID:** AIS-EVAL
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Pre-deployment security testing, continuous automated AI evaluation,
  adversarial red teaming, and post-launch drift/regression monitoring for AI/LLM systems
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Probabilistic systems cannot be proven safe by reading code once: changing a prompt wording,
adding a RAG document, attaching a tool, or updating a provider's model snapshot can alter security
behavior dramatically. **Reproducible evaluation** — versioned datasets, explicit baselines,
quantitative pass thresholds, and structured adversarial red teaming mapped to `MITRE ATLAS` —
turns AI safety from anecdotal spot-checking into auditable regression testing.

This checklist specifies verifiable AI evaluation and red-teaming controls aligned with MITRE
ATLAS, NIST AI 600-1, NIST AI RMF 1.0 (*Measure* — note: framework under revision), and OWASP Top
10 for LLM Applications (2025).

## 2. Scope

**In scope**

- Versioned evaluation datasets, baselines, and reproducible scoring (`AIS-EVAL-001`)
- Written red-teaming authorization and isolated staging scope (`AIS-EVAL-002`)
- Threat-informed adversarial red teaming mapped to MITRE ATLAS (`AIS-EVAL-003`)
- Automated continuous security evals on model/prompt changes (`AIS-EVAL-004`)
- Bias, safety, hallucination, and domain-specific risk testing (`AIS-EVAL-005`)
- Post-deployment monitoring, feedback loops, and finding remediation (`AIS-EVAL-006`)

**Out of scope**

- Traditional web/API penetration testing methodology — see
  [04 · Web Application Security](../04-web-application-security/index.md) and
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)
- Dataset poisoning prevention during model training — see
  [Training Data Protection](training-data-protection.md) (`AIS-TRAINING`)

## 3. Applicability

- Controls `AIS-EVAL-001`, `AIS-EVAL-002`, `AIS-EVAL-004`, and `AIS-EVAL-006` apply to all
  production AI/LLM applications.
- Controls `AIS-EVAL-003` and `AIS-EVAL-005` scale by risk tier (`Required` for customer-facing,
  agentic, or high-impact regulated systems; `Recommended` for low-risk internal pilots).

## 4. Prerequisites

- **Access required:** Evaluation harness/datasets, versioned prompt/model metadata, red-team
  Rules of Engagement (RoE), scoring rubrics, baseline reports, and staging AI deployments.
- **Permissions:** Written authorization from system owners, legal, and model-provider compliance
  (where external APIs are tested — check vendor acceptable-use red-team policies!).
- **Preparation:** Define exact target model version, system prompt SHA, RAG snapshot, active
  tools, risk categories in scope, and quantitative release-blocking thresholds.
- **Authorisation:** Mandatory written RoE prior to running adversarial red-team campaigns.

### Verification safety

- Never execute red-teaming against live production user accounts, real RAG corpora, or
  third-party tools with real side effects; use synthetic staging environments and mock tools.

## 5. Security Checklist

### AIS-EVAL-001 Versioned Evaluation Datasets, Baselines & Reproducible Scoring

- **Requirement:** Every production AI security evaluation must run against **version-controlled,
  immutable test datasets** paired with documented **scoring rubrics** (deterministic assertions
  preferred over uncalibrated LLM-as-a-judge alone), recording exact model version/snapshot,
  temperature/seed, prompt SHA, RAG index snapshot, baseline metrics, and raw pass/fail results —
  ensuring regressions are objectively measurable rather than anecdotal (`NIST AI RMF 1.0` *Measure*
  — under revision).
- **Security Objective:** Guarantee security evaluation results are reproducible, auditable, and
  comparable across successive model, prompt, and guardrail releases.
- **Risk:** Ad-hoc manual prompts give false confidence and hide silent 15–30% drops in safety or
  injection resistance between releases.
- **Applicability:** All production AI/LLM applications and automated evaluation pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect evaluation repository/artifacts verifying datasets carry immutable versions/hashes,
     recorded model/prompt metadata, and calibrated scoring criteria.
  2. Re-run a sample evaluation slice confirming reproducible results within expected stochastic
     variance bands (reporting confidence intervals or `n`-trial pass rates).
- **Expected Result:** Evaluation datasets, rubrics, configs, and baseline scores are versioned,
  reproducible, and cleanly comparable across releases.
- **Evidence:** Versioned eval manifest, sample baseline report, and repeat-run variance note.
- **Remediation:** Move manual spot-check prompts into versioned eval harnesses, record full run
  metadata per build, and calibrate LLM-judge scorers periodically against human labels.
- **References:** NIST AI RMF 1.0 (under revision) —
  <https://www.nist.gov/itl/ai-risk-management-framework>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-EVAL-002 Red-Teaming Authorization, Provider Compliance & Staging Isolation

- **Requirement:** Manual and automated AI red-teaming exercises must operate under signed **Rules
  of Engagement (RoE)** covering target systems, permitted attack classes, third-party model-
  provider acceptable-use rules (notifying vendors where required for safety-filter probing),
  isolated **staging sandboxes with mock tools and synthetic data**, cost ceilings, and encrypted
  evidence handling for generated harmful/sensitive test outputs (`NIST SP 800-115` concept).
- **Security Objective:** Prevent red-team exercises from triggering account bans, unintended tool
  side effects, real data exposure, or unexpected API cost blowouts.
- **Risk:** Firing adversarial prompts against live production endpoints or unnotified SaaS APIs
  risks polluting logs, executing real actions, or violating vendor safety terms.
- **Applicability:** All internal and third-party AI red-teaming engagements.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify signed RoE documentation specifies isolated staging URLs, synthetic accounts, mock
     downstream tools, spend caps, and vendor notification status.
  2. Confirm captured adversarial transcripts are access-controlled, tagged as test data, and
     excluded from production training/feedback stores.
- **Expected Result:** Written authorization, staging isolation, mock tools, spend caps, and
  evidence-handling controls precede every red-team exercise.
- **Evidence:** Signed RoE reference and isolated staging/mock-tool confirmation.
- **Remediation:** Halt unauthorized testing until RoE is signed, clone targets into isolated
  staging with synthetic data, and cap red-team API budgets explicitly.
- **References:** NIST SP 800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final>;
  NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-EVAL-003 Threat-Informed Adversarial Red Teaming Mapped to MITRE ATLAS

- **Requirement:** High-impact, customer-facing, and agentic AI systems must undergo **periodic
  adversarial red teaming** (pre-launch, after major architecture/model changes, and at least
  annually) covering realistic **MITRE ATLAS** and **OWASP LLM/ASI** techniques — direct and
  indirect injection, system-prompt extraction, RAG poisoning, cross-tenant leakage, tool misuse,
  goal hijacking, encoding/multimodal smuggling, and resource-exhaustion attacks — using **both**
  automated fuzzers and skilled human red teamers.
- **Security Objective:** Uncover novel chained vulnerabilities and emergent behaviors that static
  automated unit benchmarks fail to anticipate.
- **Risk:** Automated benchmarks quickly become stale against creative multi-turn human attackers
  combining social framing, tool chaining, and indirect payloads.
- **Applicability:** Customer-facing, regulated, RAG, and agentic production AI deployments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review recent red-team scope and final report verifying explicit coverage mapped to applicable
     `MITRE ATLAS` tactics and `LLM01`–`LLM10` / `ASI01`–`ASI10` risks.
  2. Confirm findings record exact reproduction prompts, attack success rate, severity, and root
     cause (prompt vs architecture vs deterministic boundary).
- **Expected Result:** Comprehensive human + automated red-team assessments execute on schedule
  with reproducible findings mapped to recognized AI threat taxonomies.
- **Evidence:** Latest redacted AI red-team report and ATLAS/OWASP coverage matrix.
- **Remediation:** Commission independent AI red teaming before major launches, expand scenarios
  for multimodal/agentic features, and convert successful attacks into permanent regression tests.
- **References:** MITRE ATLAS — <https://atlas.mitre.org/>; OWASP Top 10 for LLM Applications
  (2025) — <https://genai.owasp.org/llm-top-10/>; OWASP GenAI Security Project —
  <https://genai.owasp.org/>

### AIS-EVAL-004 Automated CI/CD Security Evaluation Gates & Release Thresholds

- **Requirement:** Automated security evaluation suites (testing injection resistance, output
  sanitization, PII/secret redaction, unauthorized tool refusal, and cross-tenant RAG isolation)
  must run automatically in **CI/CD staging gates** whenever system prompts, model checkpoints,
  embeddings, guardrail rules, or tool schemas change — enforcing **pre-defined quantitative
  release thresholds** (failing promotion on regressions beyond accepted tolerances).
- **Security Objective:** Prevent silent safety or security regressions from shipping during rapid
  iterative prompt engineering and model upgrades.
- **Risk:** Manual annual reviews cannot keep pace with weekly prompt tweaks or rolling vendor
  foundation-model updates.
- **Applicability:** All actively maintained production AI/LLM applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions confirming AI security eval jobs trigger automatically on
     prompt, model, guardrail, tool-schema, or RAG-pipeline changes.
  2. Review recent build runs confirming explicit pass/fail threshold enforcement blocks promotion
     (or requires documented risk-owner exception) when regression limits fail.
- **Expected Result:** Automated security evals gate AI changes continuously against enforced
  baseline thresholds.
- **Evidence:** CI workflow YAML excerpt and sample blocked/passed evaluation run log.
- **Remediation:** Wire automated prompt/RAG/tool eval harnesses into CI pipelines with hard fail
  thresholds for critical safety categories (e.g., cross-tenant leakage = 0% tolerance).
- **References:** NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final>;
  NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-EVAL-005 Hallucination, Bias, Harm & Domain-Specific Safety Evaluation

- **Requirement:** Beyond adversarial security exploits, evaluations for user-facing or high-impact
  AI systems should measure **groundedness/faithfulness** (hallucination rate), **abstention
  accuracy** on unanswerable queries, **toxicity/harmful-content refusal**, and **demographic
  bias/fairness** across relevant user cohorts (`NIST AI 600-1`), tailored with domain-specific
  safety scenarios (e.g., medical, financial, or legal boundaries).
- **Security Objective:** Detect systemic reliability, misinformation, and safety failures that
  harm users or expose the organization to legal and reputational risk even without an attacker.
- **Risk:** An application immune to jailbreaks can still routinely hallucinate dangerous advice
  or deliver disparately poor results to specific customer groups.
- **Applicability:** User-facing, advisory, decision-support, and regulated AI applications
  (`Recommended`; critical for high-risk sectors).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review evaluation scorecards confirming groundedness, abstention, toxicity/harm, and fairness
     metrics are defined and measured against target acceptance thresholds.
  2. Inspect domain-expert review records verifying test scenarios reflect real high-risk failure
     modes specific to the business domain.
- **Expected Result:** Multi-dimensional reliability, safety, and fairness metrics are tracked
  alongside adversarial security metrics prior to release.
- **Evidence:** Pre-release AI safety scorecard and domain-expert sign-off memo.
- **Remediation:** Add faithfulness/abstention/bias benchmarks to pre-release evaluation suites and
  involve domain experts when defining high-consequence test cases.
- **References:** NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>;
  OWASP Top 10 for LLM Applications (2025, `LLM09:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-EVAL-006 Post-Deployment Drift Monitoring & Closed-Loop Remediation

- **Requirement:** Production AI systems must monitor **post-launch quality and security drift**
  (spikes in guardrail triggers, refusal-rate shifts, latency/cost anomalies, user thumbs-down
  escalations, and upstream provider model-version changes), feed confirmed real-world incidents
  and red-team findings back into **permanent regression tests**, and track remediation SLAs
  prior to closing findings (`NIST AI RMF 1.0` *Manage* — under revision).
- **Security Objective:** Close the operational loop so emerging attacks and silent provider model
  drift are detected continuously and never regress again once fixed.
- **Risk:** Static pre-launch tests degrade quickly after launch as attackers adapt, user behavior
  shifts, or vendors quietly tweak hosted model weights behind floating aliases.
- **Applicability:** All production AI/LLM systems.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review live monitoring dashboards confirming alerts track guardrail block-rate spikes, refusal
     shifts, abnormal token consumption, and user safety reports.
  2. Sample closed red-team or production AI findings verifying each produced a **verified fix**
     and a **new regression test case** added to the versioned evaluation suite.
- **Expected Result:** Post-launch drift/abuse monitoring is active, and closed findings permanently
  expand the regression test suite.
- **Evidence:** Monitoring dashboard/alert config and sample finding-to-regression-test commit link.
- **Remediation:** Add drift/refusal/block-rate dashboards with alert thresholds and require a
  regression test case before marking any AI security finding closed.
- **References:** NIST AI RMF 1.0 (under revision) —
  <https://www.nist.gov/itl/ai-risk-management-framework>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-EVAL-001 | Versioned Evaluation Datasets, Baselines & Reproducible Scoring | Required | `NOT-TESTED` | | | | |
| AIS-EVAL-002 | Red-Teaming Authorization, Provider Compliance & Staging Isolation | Required | `NOT-TESTED` | | | | |
| AIS-EVAL-003 | Threat-Informed Adversarial Red Teaming Mapped to MITRE ATLAS | Required | `NOT-TESTED` | | | | |
| AIS-EVAL-004 | Automated CI/CD Security Evaluation Gates & Release Thresholds | Required | `NOT-TESTED` | | | | |
| AIS-EVAL-005 | Hallucination, Bias, Harm & Domain-Specific Safety Evaluation | Recommended | `NOT-TESTED` | | | | |
| AIS-EVAL-006 | Post-Deployment Drift Monitoring & Closed-Loop Remediation | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the eval suites, RoE scopes,
MITRE ATLAS red-team campaigns, CI gates, and drift dashboards actually in scope.

## 7. References

- MITRE ATLAS — <https://atlas.mitre.org/> — APACHE-2.0
- NIST AI RMF 1.0 (under revision) — <https://www.nist.gov/itl/ai-risk-management-framework> —
  US-GOV-PUBLIC-DOMAIN
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- OWASP GenAI Security Project — <https://genai.owasp.org/> — CC-BY-SA-4.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
