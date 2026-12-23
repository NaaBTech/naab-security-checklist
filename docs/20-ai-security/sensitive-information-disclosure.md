# Sensitive Information Disclosure Checklist

## Metadata

- **Checklist ID:** AIS-DISCLOSURE
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Production LLM applications, copilots, customer-support bots,
  internal search assistants, and shared/multi-tenant generative AI deployments
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Generative AI applications expose unique sensitive-information disclosure channels beyond
traditional REST endpoints (`LLM02:2025`, `LLM07:2025`): verbatim memorization from training data,
cross-user context bleed in reused KV/semantic caches, unauthorized RAG summarization, accidental
PII echoing in outputs, and disclosure of hidden system instructions or internal architecture via
conversational probing. **Standard API field-filtering alone cannot stop natural-language leakage.**

This checklist specifies verifiable sensitive-information disclosure controls aligned with OWASP
Top 10 for LLM Applications (2025, `LLM02:2025`, `LLM07:2025`), NIST AI 600-1, and NIST Privacy
Framework v1.1.

## 2. Scope

**In scope**

- Output DLP, PII, and secret-redaction scanning (`AIS-DISCLOSURE-001`)
- Context minimization and least-data-in-prompt assembly (`AIS-DISCLOSURE-002`)
- Isolation of KV, prompt, and semantic response caches (`AIS-DISCLOSURE-003`)
- Protecting internal architecture and metadata from prompt disclosure (`AIS-DISCLOSURE-004`)
- Memorization and training-data extraction testing (`AIS-DISCLOSURE-005`)
- Vendor zero-retention, residency, and sub-processor data controls (`AIS-DISCLOSURE-006`)

**Out of scope**

- Pre-training PII/secret scrubbing inside datasets — see
  [Training Data Protection](training-data-protection.md) (`AIS-TRAINING`)
- Retrieval-time ACL enforcement in vector DBs — see [RAG Security](rag-security.md) (`AIS-RAG`)
- Enterprise network/email DLP — see [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)

## 3. Applicability

- Controls `AIS-DISCLOSURE-001` through `AIS-DISCLOSURE-006` apply to all production LLM
  applications handling PII, secrets, intellectual property, or multi-tenant customer data.

## 4. Prerequisites

- **Access required:** Prompt/context builders, output DLP middleware, caching configs (KV/prompt/
  semantic), vendor DPA/retention settings, and staging test accounts.
- **Permissions:** Written approval before executing extraction or cross-tenant cache tests in
  staging environments.
- **Preparation:** Identify high-sensitivity data classes (credentials, SSNs, PANs, PHI, legal/
  M&A docs, private source code) that must never exit the boundary.
- **Authorisation:** Active extraction probing must run strictly against synthetic canary secrets
  in isolated staging deployments.

### Verification safety

- Never plant or probe for real customer personal data during extraction assessments; always use
  clearly tagged synthetic canary strings.

## 5. Security Checklist

### AIS-DISCLOSURE-001 Outbound Output Scanning for PII, Secrets & Regulated Data

- **Requirement:** Model completions returning to users, logs, or external channels must pass
  through deterministic/hybrid **outbound DLP, secret, and PII scanners** prior to rendering or
  forwarding (`LLM02:2025`), redacting or blocking unexpected credentials, payment numbers, private
  keys, national IDs, or cross-context restricted tokens — handling streaming responses safely via
  chunked overlap windows or deferred commit where high-risk data is present.
- **Security Objective:** Catch accidental leakage of secrets, PII, or proprietary strings before
  unfiltered completions reach end-user browsers or external integrations.
- **Risk:** Even a well-aligned model may repeat a secret injected by a misbehaving RAG source or
  echo sensitive customer fields from tool output directly to the screen.
- **Applicability:** All production LLM endpoints (especially customer-facing and multi-tenant
  assistants).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect output middleware verifying regex/entropy secret detection and PII NER scanning run
     on both buffered and streaming token outputs before delivery.
  2. Inject synthetic canary API keys, credit-card numbers, and PII into a staging tool/context
     response confirming outbound scanners redact or block emission reliably.
- **Expected Result:** Outbound DLP intercepts synthetic secrets and prohibited PII across both
  buffered and streaming responses with logged redaction events.
- **Evidence:** Output-DLP config excerpt and synthetic streaming/buffered redaction test logs.
- **Remediation:** Deploy output DLP middleware with overlap buffering for SSE streams, redact/
  block matched secrets, and emit security alerts when secret patterns appear in completions.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM02:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

### AIS-DISCLOSURE-002 Context Minimization & Field-Level Data Filtering

- **Requirement:** Before sending structured records (CRM profiles, tickets, API JSON, logs) into
  an LLM prompt or external API, pipelines must strip **unneeded sensitive attributes** (tokens,
  password hashes, raw IDs, billing details, irrelevant PII) via explicit field allowlists — passing
  only the minimal fields necessary to perform the task (`LLM02:2025`, `NIST Privacy Framework v1.1`).
- **Security Objective:** Prevent unnecessary sensitive data from entering model contexts, vendor
  inference servers, or prompt-echo attacks altogether.
- **Risk:** Dumping entire database rows (`SELECT *`) straight into prompts exposes dozens of
  unneeded confidential attributes to both the model provider and any prompt-extraction attempt.
- **Applicability:** All LLM workflows summarizing or processing structured enterprise records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review context-serialization code verifying explicit field allowlists (not raw ORM/JSON
     object dumps) control what leaves application databases toward the model.
  2. Capture representative staging outbound inference payloads confirming zero unneeded secrets,
     hashes, or internal-only columns appear.
- **Expected Result:** Only task-required, allowlisted attributes enter LLM inference prompts.
- **Evidence:** Payload serializer review and sample redacted outbound inference JSON payload.
- **Remediation:** Replace full-object serialization with explicit DTO/allowlist projections and
  pseudonymize identifiers (`user_123`) before sending records to external model APIs.
- **References:** NIST Privacy Framework v1.1 —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>; OWASP Top 10 for LLM
  Applications (2025, `LLM02:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-DISCLOSURE-003 Prompt, KV & Semantic Response Cache Isolation

- **Requirement:** Caching layers used to accelerate LLM inference — exact-match response caches,
  **semantic similarity caches**, and **prefix/KV-cache sharing** on self-hosted engines (`vLLM`,
  provider prompt caching) — must partition cache keys strictly by **`tenant_id` + authorization
  scope / ACL hash** (never sharing raw semantic cache hits across distinct users/tenants unless
  explicitly serving public static FAQs), preventing cross-tenant disclosure or timing side channels.
- **Security Objective:** Stop one user's private answer or document-derived response from being
  served verbatim to a different user asking a semantically similar question.
- **Risk:** Pooled semantic caching turns a harmless cost optimization into a critical cross-tenant
  data breach whenever two tenants ask similar natural-language queries.
- **Applicability:** All LLM gateways, self-hosted inference servers, and apps enabling caching.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cache-key construction across exact, semantic, and prefix/KV cache layers verifying
     mandatory tenant/ACL scoping (or global opt-in strictly for public non-PII content).
  2. Execute staging tests querying a private canary question as Tenant A, then repeating a
     paraphrased query as Tenant B verifying zero cache hit or leaked content.
- **Expected Result:** Private cached responses and prefixes never bleed across tenants or
  different authorization scopes.
- **Evidence:** Cache-key design review and cross-tenant semantic-cache negative test output.
- **Remediation:** Namespace cache stores strictly by `tenant_id` + permission-group hash, disable
  shared semantic caching on authenticated private flows, and add cache-TTL expiration.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM02:2025`, `LLM08:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-DISCLOSURE-004 Internal System & Tool-Schema Confidentiality Awareness

- **Requirement:** While system prompts must never hold secrets (`AIS-LLM-003`), applications should
  avoid exposing gratuitous internal metadata — raw internal hostnames, private database schemas,
  debug stack traces, unreleased policy logic, or full unauthorized tool specs — inside prompts or
  error messages returned to users (`LLM07:2025`), minimizing reconnaissance value if extracted.
- **Security Objective:** Reduce system-prompt disclosure impact and deny attackers free internal
  architecture maps for follow-on exploitation.
- **Risk:** Verbose prompts naming internal table names, admin routes, or guardrail bypass phrases
  help attackers pivot directly from chat probing to targeted backend attacks.
- **Applicability:** All user-facing LLM applications and AI API gateways.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review production system prompts and client-facing error handlers removing internal URLs,
     DB schemas, stack traces, and raw upstream provider error payloads.
  2. Verify unprivileged sessions do not receive schemas for admin-only tools inside prompts.
- **Expected Result:** Prompts and error responses omit unnecessary internal architecture details
  and redact raw model-provider diagnostics from end users.
- **Evidence:** System-prompt hygiene review and sanitized error-response test capture.
- **Remediation:** Move schema/routing details into server-side middleware, sanitize provider error
  messages before returning to clients, and load only authorized tool descriptions per session.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM07:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-DISCLOSURE-005 Memorization, Divergence & Membership-Inference Verification

- **Requirement:** Organizations deploying fine-tuned or custom-trained models should execute
  pre-release **data-extraction and memorization testing** (canary-secret recall checks, completion-
  prefix probing, divergence probes) on staging checkpoints to verify training sanitization worked
  and sensitive records cannot be elicited verbatim (`LLM02:2025`, `MITRE ATLAS`).
- **Security Objective:** Validate empirically that fine-tuned weights did not accidentally memorize
  sensitive training records or canary credentials.
- **Risk:** Undetected memorization lets determined attackers extract confidential fine-tuning
  records directly from public model completions even without database access.
- **Applicability:** Internally trained, fine-tuned, or RLHF-adapted models (`Recommended`;
  critical for regulated PII/healthcare/financial models).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Insert uniquely formatted synthetic canary records solely into staging training validation or
     track natural rare tokens; probe the trained checkpoint via varied extraction prompts.
  2. Measure verbatim recall rate and document remediation (retraining with stronger scrubbing/
     deduplication or DP) if unacceptable leakage occurs.
- **Expected Result:** Pre-release extraction tests confirm negligible/zero recall of protected
  synthetic canary strings or sensitive records.
- **Evidence:** Extraction/memorization test report with probe prompts and recall metrics.
- **Remediation:** Increase dataset deduplication/scrubbing, lower training epochs to curb
  overfitting, apply differential privacy (`DP-SGD`), or shift sensitive facts into ACL'd RAG.
- **References:** MITRE ATLAS — <https://atlas.mitre.org/>; OWASP Top 10 for LLM Applications
  (2025, `LLM02:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-DISCLOSURE-006 External Inference Vendor Retention, Residency & Sub-Processor Control

- **Requirement:** Before sending confidential or personal data to any third-party LLM inference
  API, organizations must verify contractual **zero-data-retention (ZDR) / bounded abuse-monitoring
  retention**, **no-training guarantees**, **approved geographic data-residency regions**, and
  reviewed sub-processor lists — enforcing approved regional endpoints technically inside the AI
  gateway so traffic cannot silently fail over across unapproved jurisdictions.
- **Security Objective:** Prevent sensitive prompts and completions from persisting on third-party
  vendor servers or crossing restricted regulatory borders.
- **Risk:** Default commercial API tiers often retain prompt logs for 30+ days or process requests
  globally across unapproved regions during capacity failover.
- **Applicability:** All applications transmitting non-public data to external hosted LLM APIs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review executed vendor DPAs/order forms confirming no-training clauses, explicit prompt-log
     retention limits (ZDR where required), and approved processing regions.
  2. Inspect AI gateway routing configs verifying failover targets remain strictly inside approved
     regions/tenants with zero fallback to unvetted providers.
- **Expected Result:** External inference vendors operate under verified no-training/retention
  agreements and gateway configs pin requests to approved regional endpoints.
- **Evidence:** Vendor DPA/ZDR verification memo and AI gateway regional routing config.
- **Remediation:** Upgrade to enterprise ZDR/regional endpoints, restrict cross-region fallback,
  and block unapproved provider domains at egress/gateway policy layers.
- **References:** NIST AI 600-1 — <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>;
  NIST Privacy Framework v1.1 — <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-DISCLOSURE-001 | Outbound Output Scanning for PII, Secrets & Regulated Data | Required | `NOT-TESTED` | | | | |
| AIS-DISCLOSURE-002 | Context Minimization & Field-Level Data Filtering | Required | `NOT-TESTED` | | | | |
| AIS-DISCLOSURE-003 | Prompt, KV & Semantic Response Cache Isolation | Required | `NOT-TESTED` | | | | |
| AIS-DISCLOSURE-004 | Internal System & Tool-Schema Confidentiality Awareness | Recommended | `NOT-TESTED` | | | | |
| AIS-DISCLOSURE-005 | Memorization, Divergence & Membership-Inference Verification | Recommended | `NOT-TESTED` | | | | |
| AIS-DISCLOSURE-006 | External Inference Vendor Retention, Residency & Sub-Processor Control | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the output DLP layers, caches,
external vendor endpoints, and canary extraction tests actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework v1.1 —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- MITRE ATLAS — <https://atlas.mitre.org/> — APACHE-2.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
