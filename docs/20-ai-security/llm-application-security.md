# LLM Application Security Checklist

## Metadata

- **Checklist ID:** AIS-LLM
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Production applications integrating foundation models, hosted LLM
  APIs, self-hosted open-weight models, copilots, and generative AI features
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Large language model (LLM) applications blend deterministic software with probabilistic natural-
language engines where instructions and untrusted data share one context window. **AI-specific
security controls are not interchangeable with traditional application security controls**: an app
can pass SQLi, XSS, and OAuth checks yet still leak system prompts, hallucinate harmful guidance,
or execute unauthorized actions when model output re-enters a trusted execution path.

This checklist specifies baseline governance and architecture controls for LLM applications aligned
with OWASP Top 10 for LLM and GenAI Applications (2025), NIST AI 600-1, NIST AI RMF 1.0 (status:
under revision), and NIST SP 800-218A.

## 2. Scope

**In scope**

- AI system inventory, risk classification, and owner assignment (`AIS-LLM-001`)
- Explicit architectural trust boundaries around model inference (`AIS-LLM-002`)
- System prompt hygiene and zero secrets in instruction contexts (`AIS-LLM-003`)
- Layered input/output guardrails and policy enforcement (`AIS-LLM-004`)
- Model telemetry, prompt/response auditability, and privacy masking (`AIS-LLM-005`)
- AI incident playbooks, fallback UX, and kill-switch readiness (`AIS-LLM-006`)

**Out of scope**

- Direct and indirect prompt injection specifics — see `AIS-PROMPT` and `AIS-INDIRECT`
- Vector stores and retrieval ACLs — see [RAG Security](rag-security.md) (`AIS-RAG`)
- Autonomous planning and tool invocation — see `AIS-AGENT` and `AIS-TOOLS`
- Standard REST/API gateway hardening — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)

## 3. Applicability

- Controls `AIS-LLM-001` through `AIS-LLM-006` apply to all production LLM-powered applications,
  internal copilots, customer-facing chatbots, and automated summarization/classification features.

## 4. Prerequisites

- **Access required:** System architecture diagrams, prompt templates, model provider configs,
  data-classification inventories, guardrail settings, and logging/observability pipelines.
- **Permissions:** Read-only auditor access to application repos, orchestration configs, API gateway
  policies, and redacted inference telemetry.
- **Preparation:** Identify every model endpoint (hosted SaaS vs self-hosted), data sensitivity
  tier, connected downstream systems, and whether the model triggers external side effects.
- **Authorisation:** Active adversarial probing against LLM endpoints requires written owner
  approval and non-production staging targets.

### Verification safety

- Never submit real customer PII, secrets, or proprietary source code into unapproved external
  LLM sandboxes during audits.

## 5. Security Checklist

### AIS-LLM-001 AI System Inventory, Risk Classification & Accountable Ownership

- **Requirement:** Every deployed LLM model, endpoint, copilot, fine-tuned checkpoint, and prompt
  pipeline must be registered in an authoritative AI system inventory recording business owner,
  model provider/version, hosting region, data sensitivity ceiling, autonomy level, and risk tier
  (aligned with NIST AI RMF 1.0 *Map/Govern* — note: framework under revision — and NIST AI 600-1).
- **Security Objective:** Prevent shadow AI deployments from bypassing security review, data-loss
  controls, or lifecycle decommissioning.
- **Risk:** Uninventoried LLM integrations silently send regulated corporate records to third-party
  model vendors or persist unpatched vulnerable orchestration frameworks in production.
- **Applicability:** All production and pilot AI/LLM applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Reconcile the AI system inventory against cloud API billing, outbound egress logs to known
     LLM providers, and internal app registries to uncover shadow AI integrations.
  2. Verify each cataloged system names an accountable owner, approved model version, permitted
     data classification ceiling, and completed pre-launch risk review.
- **Expected Result:** Every active LLM integration appears in the inventory with complete owner,
  risk-tier, vendor, and data-classification metadata.
- **Evidence:** AI system inventory export and egress-to-inventory reconciliation memo.
- **Remediation:** Register shadow integrations immediately, retire unapproved AI pilots, and gate
  new LLM API keys behind formal architecture/risk onboarding.
- **References:** NIST AI RMF 1.0 (under revision) —
  <https://www.nist.gov/itl/ai-risk-management-framework>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

### AIS-LLM-002 Explicit Architectural Trust Boundaries Around Model Inference

- **Requirement:** System architecture documentation and code must define explicit **trust
  boundaries** treating both **model inputs** (user prompts, uploads, retrieved text) and **model
  outputs** (completions, structured JSON, tool arguments) as **untrusted data**. Deterministic
  authorization, business-rule enforcement, and validation must sit strictly **outside** the model
  at the boundary where output re-enters trusted execution paths.
- **Security Objective:** Prevent probabilistic model behavior from directly controlling security
  enforcement, authorization, or privileged execution decisions.
- **Risk:** Placing security rules only inside natural-language prompts guarantees eventual bypass
  because probabilistic models cannot provide deterministic enforcement guarantees.
- **Applicability:** All LLM-enabled systems (especially those connecting to databases, UIs, or
  downstream APIs).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review architecture diagrams verifying every ingress source and every egress consumer of LLM
     output is marked as a trust boundary backed by deterministic server-side checks.
  2. Inspect application code confirming authorization, tenant scoping, and schema validation run
     in deterministic code outside the LLM call rather than solely inside prompt instructions.
- **Expected Result:** All model trust boundaries are explicitly documented and enforced by
  deterministic code outside the probabilistic model layer.
- **Evidence:** Annotated AI data-flow diagram and deterministic enforcement code excerpts.
- **Remediation:** Refactor prompt-only policy checks into deterministic server-side middleware
  and validate every model output before passing it to downstream interpreters or UIs.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`, `LLM05:2025`,
  `LLM06:2025`) — <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

### AIS-LLM-003 System Prompt Hygiene & Zero Secrets in Instruction Contexts

- **Requirement:** System prompts must **never** contain API keys, passwords, database credentials,
  internal signing secrets, privileged endpoint tokens, or sensitive authorization bypass logic
  (`LLM07:2025`). Assume system prompts can be partially or fully extracted by adversarial users;
  keep confidential business logic and secrets strictly in server-side code/vaults outside the
  context window.
- **Security Objective:** Eliminate credential exposure and security bypasses resulting from system
  prompt leakage or extraction attacks.
- **Risk:** Users routinely extract system prompts through phrasing tricks, role-play, or encoding
  prompts, instantly harvesting any secret or internal rule embedded inside the prompt text.
- **Applicability:** All LLM applications using system, developer, or meta-prompts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan prompt templates, orchestration configs, and version-controlled prompt stores using
     secret scanners and manual review for embedded credentials, internal URLs, or RBAC rules.
  2. Run controlled prompt-extraction tests in staging confirming no secrets, keys, or hidden
     authorization overrides leak even if instructional wording is disclosed.
- **Expected Result:** Zero credentials, private tokens, or deterministic access-control rules
  exist inside system prompts or context templates.
- **Evidence:** Prompt-repository secret scan report and staging extraction test log.
- **Remediation:** Move secrets out of prompts into secret vaults/server-side injectors and enforce
  authorization deterministically outside the LLM.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM07:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-LLM-004 Layered Guardrails & Policy Enforcement Controls

- **Requirement:** Production LLM applications should deploy defense-in-depth input and output
  guardrails (content moderation, PII redaction, topic/scope classifiers, injection heuristics)
  aligned to application risk tier — while documenting that probabilistic guardrails **reduce risk
  rather than guarantee immunity**, and configuring fail-closed or safe-refusal handling when a
  guardrail service times out or errors.
- **Security Objective:** Filter abusive inputs, sensitive outputs, and policy violations across
  both ingress and egress inference paths without relying on a single fragile filter.
- **Risk:** Skipping layered guardrails lets toxic, off-policy, or sensitive content flow directly
  to users; fail-open guardrail timeouts expose raw unfiltered traffic during outages.
- **Applicability:** Customer-facing and regulated internal LLM applications.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review guardrail pipeline configuration confirming both pre-inference (input) and
     post-inference (output) checks are enabled with explicit fail-closed/fallback behavior.
  2. Simulate a guardrail dependency timeout in staging confirming traffic degrades safely rather
     than bypassing policy checks silently.
- **Expected Result:** Layered input/output guardrails are active, version-tracked, and fail safely
  under timeout or error conditions.
- **Evidence:** Guardrail policy config export and staging timeout-behavior test result.
- **Remediation:** Implement independent pre/post guardrail layers outside the base model prompt,
  set safe fallback messages on guardrail failure, and track block/false-positive metrics.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`, `LLM02:2025`,
  `LLM09:2025`) — <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

### AIS-LLM-005 Inference Telemetry, Auditability & Privacy-Safe Logging

- **Requirement:** LLM applications must log structured metadata for security monitoring and
  accountability — request ID, authenticated user/tenant ID, model ID/version, token counts,
  latency, guardrail verdicts, tool-call outcomes, and refusal flags — while applying **strict PII/
  secret redaction, encryption, and retention limits** before storing raw prompt or completion
  bodies (avoiding logging sensitive user prompts verbatim in unprotected SIEM indexes).
- **Security Objective:** Enable incident investigation, abuse detection, and cost attribution
  without creating a secondary sensitive-data lake of raw prompts.
- **Risk:** Missing telemetry blinds SOC teams to extraction/abuse attacks, whereas logging raw
  prompts unconditionally aggregates secrets, health info, and PII across logs.
- **Applicability:** All production LLM applications and API gateways.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect logging schemas confirming structured metadata fields populate per inference call and
     flow to centralized monitoring with access controls and retention limits.
  2. Submit synthetic PII/secret test strings in staging confirming redaction removes sensitive
     values from persisted logs before storage or forwarding.
- **Expected Result:** Security metadata is captured reliably per inference, and raw prompt/output
  retention is minimized, redacted, encrypted, and RBAC-restricted.
- **Evidence:** Sample redacted inference log record and retention/RBAC policy export.
- **Remediation:** Separate operational metadata logs from optional encrypted prompt-trace stores,
  apply automated PII/secret scrubbers pre-ingest, and shorten raw payload retention windows.
- **References:** NIST AI RMF 1.0 (under revision) —
  <https://www.nist.gov/itl/ai-risk-management-framework>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

### AIS-LLM-006 AI Incident Kill Switch, Model Rollback & Transparency UX

- **Requirement:** Production LLM features must expose an operational **kill switch / feature flag**
  capable of halting compromised model endpoints or switching immediately to a deterministic
  fallback workflow within minutes, maintain tested rollback paths to prior pinned model/prompt
  versions, disclose clearly when users interact with AI-generated outputs (`NIST AI 600-1`), and
  provide a user feedback/escalation channel for harmful or erroneous responses.
- **Security Objective:** Contain runaway hallucinations, prompt-injection campaigns, or vendor
  model regressions rapidly while keeping users appropriately calibrated to AI limitations.
- **Risk:** Without rapid rollback or a kill switch, organizations face prolonged outages or
  reputational harm during active prompt-injection or provider regression incidents.
- **Applicability:** All production user-facing and business-critical LLM applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Test toggling the AI feature flag/circuit breaker in staging confirming clean degradation to a
     non-AI fallback without crashing dependent application flows.
  2. Confirm UI clearly labels AI-generated output, includes accuracy disclaimers where relevant
     (`LLM09:2025`), and routes user-reported safety issues to a monitored review queue.
- **Expected Result:** Rapid kill-switch/rollback controls work cleanly, AI-generated content is
  transparently labeled, and user escalation paths are monitored.
- **Evidence:** Feature-flag dry-run log, rollback runbook, and UI disclosure capture.
- **Remediation:** Wrap LLM calls behind runtime feature flags and pinned model aliases, document
  AI-specific IR playbooks (`15-incident-response`), and add visible AI output labeling.
- **References:** NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>;
  OWASP Top 10 for LLM Applications (2025, `LLM09:2025`) — <https://genai.owasp.org/llm-top-10/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-LLM-001 | AI System Inventory, Risk Classification & Accountable Ownership | Required | `NOT-TESTED` | | | | |
| AIS-LLM-002 | Explicit Architectural Trust Boundaries Around Model Inference | Required | `NOT-TESTED` | | | | |
| AIS-LLM-003 | System Prompt Hygiene & Zero Secrets in Instruction Contexts | Required | `NOT-TESTED` | | | | |
| AIS-LLM-004 | Layered Guardrails & Policy Enforcement Controls | Recommended | `NOT-TESTED` | | | | |
| AIS-LLM-005 | Inference Telemetry, Auditability & Privacy-Safe Logging | Required | `NOT-TESTED` | | | | |
| AIS-LLM-006 | AI Incident Kill Switch, Model Rollback & Transparency UX | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the LLM applications, models,
prompts, guardrails, and telemetry stores actually in scope, and those excluded.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- NIST AI RMF 1.0 (under revision) — <https://www.nist.gov/itl/ai-risk-management-framework> —
  US-GOV-PUBLIC-DOMAIN
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
