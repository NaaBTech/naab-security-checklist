# AI Abuse and Resource Consumption Checklist

## Metadata

- **Checklist ID:** AIS-ABUSE
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Public and internal LLM APIs, GPU inference clusters, embedding
  endpoints, multi-modal generation services, and metered third-party AI integrations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Inference costs orders of magnitude more compute per request than ordinary REST calls. Without
**AI-specific consumption controls**, attackers exploit **unbounded consumption** (`LLM10:2025`)
for Denial-of-Service, **Denial-of-Wallet** (draining API billing budgets), **sponge inputs**
maximizing GPU latency, or **model extraction/distillation** scraping thousands of responses to
clone proprietary behavior.

This checklist specifies verifiable AI abuse and resource-consumption controls aligned with OWASP
Top 10 for LLM Applications (2025, `LLM10:2025`) and MITRE ATLAS.

## 2. Scope

**In scope**

- Token-aware rate limiting and per-user/tenant quotas (`AIS-ABUSE-001`)
- Hard input/output token, concurrency, and timeout ceilings (`AIS-ABUSE-002`)
- Spend budgets, billing anomaly alerts, and automated circuit breakers (`AIS-ABUSE-003`)
- Protection against model extraction, scraping, and distillation (`AIS-ABUSE-004`)
- Queue isolation, fair scheduling, and GPU DoS resilience (`AIS-ABUSE-005`)
- Bot, spam, and automated abuse defenses on public AI endpoints (`AIS-ABUSE-006`)

**Out of scope**

- Traditional L3/L4 volumetric DDoS protection — see
  [DDoS Protection](../02-network-security/ddos-protection.md) (`NET-DDOS`)
- Agent reasoning-loop step counters — see [AI Agent Security](ai-agent-security.md) (`AIS-AGENT`)
- Core gateway authentication and key brokering — see
  [Model Access Control](model-access-control.md) (`AIS-ACCESS`)

## 3. Applicability

- Controls `AIS-ABUSE-001` through `AIS-ABUSE-005` apply to all metered or GPU-backed AI APIs.
- Control `AIS-ABUSE-006` applies to public-facing or freemium customer AI applications.

## 4. Prerequisites

- **Access required:** AI gateway rate-limit rules, provider billing/budget alerts, inference
  server concurrency/queue configs, bot-management rules, and anomaly monitoring dashboards.
- **Permissions:** Read-only auditor access to gateway metrics, billing caps, and staging test
  harnesses.
- **Preparation:** Document baseline tokens-per-request, peak concurrency, unit cost per 1M tokens,
  and acceptable monthly spend variance thresholds.
- **Authorisation:** Load/rate-limit stress tests require written approval and isolated staging
  endpoints (never stress-test live production billing accounts).

### Verification safety

- Cap test-token counts explicitly when verifying rate-limit/budget rejections in staging to avoid
  unexpected provider charges.

## 5. Security Checklist

### AIS-ABUSE-001 Token-Aware Rate Limiting & Multi-Dimensional Quotas

- **Requirement:** AI gateways must enforce **token-aware rate limits** (tokens per minute/day,
  not solely raw requests per minute — since one 100K-token prompt dwarfs 100 tiny queries) scoped
  independently across **user ID, tenant ID, API key, IP, and endpoint tier** (`LLM10:2025`),
  returning standardized `HTTP 429` with `Retry-After` headers when exceeded.
- **Security Objective:** Prevent single noisy or malicious callers from exhausting shared inference
  throughput or billing budgets using large-context requests.
- **Risk:** Request-only rate limits allow an attacker to send maximum-context prompts every cycle,
  saturating GPU KV-cache memory and racking up massive costs while staying under RPM limits.
- **Applicability:** All production internal and customer-facing LLM/embedding APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect AI gateway configs verifying both RPM and **TPM/TPD (token-based)** quotas apply
     per user, tenant, and API key across all model tiers (especially expensive reasoning models).
  2. Trigger a controlled staging quota burst verifying `HTTP 429` enforcement and accurate
     per-tenant usage accounting.
- **Expected Result:** Token-aware quotas throttle abusive callers cleanly per identity/tenant
  without impacting unrelated users.
- **Evidence:** Gateway rate-limit policy export and staging `429` verification log.
- **Remediation:** Configure token-bucket TPM/TPD limiters at the AI gateway, assign tighter
  limits to expensive models, and isolate free/trial tiers from paid production pools.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-ABUSE-002 Hard Input/Output Token, Multimodal & Wall-Clock Timeout Caps

- **Requirement:** Every model invocation must enforce explicit server-side hard caps on
  **input context tokens**, **`max_output_tokens`** (never leaving generation length unbounded),
  **file/image/audio upload size & page counts**, **streaming concurrency**, and **request timeouts**
  (`LLM10:2025`) — rejecting oversized or adversarial "sponge" requests prior to GPU scheduling.
- **Security Objective:** Prevent single pathological inputs or infinite rambling completions from
  monopolizing GPU memory and latency budgets.
- **Risk:** Uncapped `max_tokens` or huge PDF uploads cause out-of-memory worker crashes, queue
  starvation, and unexpected multi-dollar single-request charges.
- **Applicability:** All LLM, vision, audio, and embedding endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review inference client/gateway defaults confirming explicit `max_tokens`, input token caps,
     upload-size limits, and hard timeouts across every model invocation site.
  2. Submit an oversized prompt and a long-output test request in staging confirming rejection or
     clean truncation at exact configured ceilings.
- **Expected Result:** All inference calls operate within strict deterministic input, output,
  attachment, and timeout boundaries.
- **Evidence:** Gateway/client cap config review and staging boundary-test logs.
- **Remediation:** Set conservative `max_output_tokens` per task, tokenize/count input before
  dispatching to upstream APIs, and enforce gateway-level timeout and body-size caps.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-ABUSE-003 Financial Spend Budgets, Anomaly Alerts & Auto-Throttling Caps

- **Requirement:** Metered external AI API accounts and cloud GPU deployments must configure
  **tiered billing budgets** (daily/monthly hard caps where supported plus automated warning alerts
  at e.g. `50%`, `80%`, `100%`), **anomaly detection** paging on sudden spend velocity spikes, and
  automated **graceful degradation** (switching non-critical features to smaller models or pausing
  requests) before Denial-of-Wallet escalates (`LLM10:2025`).
- **Security Objective:** Cap financial exposure from credential leaks, abusive scraping, runaway
  bugs, or sudden traffic spikes inside minutes rather than end-of-month invoices.
- **Risk:** Without hard caps and real-time spend alerts, a single leaked key or looping workflow
  can generate catastrophic cloud/API charges overnight.
- **Applicability:** All commercial LLM API subscriptions and autoscaling cloud GPU workloads.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect provider billing dashboards and AI gateway budget settings verifying active warning
     alerts, hard spend caps, and per-project/app cost tags.
  2. Verify on-call paging routing receives simulated budget-threshold alerts and documented
     emergency downgrade/pause runbooks exist.
- **Expected Result:** Active spend budgets, velocity anomaly alerts, and automated throttling/
  fallback caps protect every metered AI account.
- **Evidence:** Provider/gateway budget config screenshot and alert-routing test record.
- **Remediation:** Split accounts/projects per environment, enable hard monthly caps + hourly
  velocity alerts, tag spend by app/tenant, and enforce per-tenant cost ceilings at the gateway.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-ABUSE-004 Model Extraction, Logit Abuse & Distillation Scraping Defense

- **Requirement:** Proprietary or fine-tuned model endpoints exposed externally must minimize
  **internal signal exposure** (disable full token `logprobs` / probability vectors unless strictly
  required by contract), apply **behavioral scraping detection** flagging systematic boundary-probing
  or synthetic bulk query patterns, watermark high-value outputs where feasible, and enforce
  contractual anti-distillation terms (`LLM10:2025`, `MITRE ATLAS` Model Extraction).
- **Security Objective:** Raise the cost and detectability of adversaries attempting to clone
  proprietary model capabilities via systematic API querying.
- **Risk:** Exposing full `logprobs` and unlimited queries enables attackers to train high-fidelity
  distilled clone models at a fraction of original R&D investment.
- **Applicability:** Externally exposed proprietary, fine-tuned, or value-differentiated models.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify production API responses omit raw `logprobs`/internal confidence vectors and limit
     batch probing volume per caller.
  2. Review monitoring rules detecting systematic diverse-query scraping, automated key rotation
     evasion, or repeated meta-prompts probing model boundaries.
- **Expected Result:** Unneeded internal model probabilities are suppressed, and behavioral
  monitoring flags suspected extraction/distillation patterns for review.
- **Evidence:** API response config check and extraction-detection rule inventory.
- **Remediation:** Suppress `logprobs` in production gateways, enforce per-account query diversity
  monitoring, bind access to verified accounts, and include anti-distillation ToS restrictions.
- **References:** MITRE ATLAS — <https://atlas.mitre.org/>; OWASP Top 10 for LLM Applications
  (2025, `LLM10:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-ABUSE-005 Queue Isolation, Fair Scheduling & Graceful Degradation

- **Requirement:** Self-hosted and high-traffic AI platforms must implement **tenant/tier queue
  isolation** (separating interactive customer traffic from heavy batch jobs, evals, and free tiers),
  bounded queue depths with fast shedding (`HTTP 503` + `Retry-After`) under saturation, capped
  GPU autoscaling ceilings preventing unbounded cloud spend, and safe fallback responses when model
  backends become unavailable.
- **Security Objective:** Ensure heavy batch workloads or targeted abuse against one tier cannot
  starve critical customer-facing AI workflows.
- **Risk:** Pooling batch summarization, internal red-teaming, and live customer chat onto one
  shared queue allows a single job spike to cause global service timeouts.
- **Applicability:** High-traffic LLM services and self-hosted GPU inference clusters.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review inference scheduler/autoscaler configs confirming separate pools/priority queues for
     batch vs interactive vs internal test traffic and explicit max-replica GPU limits.
  2. Verify saturation triggers clean `503` shedding / smaller-model fallback rather than cascading
     timeouts across upstream web services.
- **Expected Result:** Workloads isolate fairly across queues with bounded autoscaling and clean
  overload shedding.
- **Evidence:** Queue/autoscaler config excerpt and saturation failover test notes.
- **Remediation:** Separate batch/async pools from interactive chat, configure priority queues and
  bounded queue depths, and cap autoscaling GPU node counts with alerting.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-ABUSE-006 Public Endpoint Bot, Spam & Automated Abuse Protection

- **Requirement:** Public, unauthenticated, or self-signup AI features must deploy **abuse and
  bot protections** — authenticated access preferred over anonymous endpoints, WAF/edge bot
  challenges, email/account verification gating free-trial credits, disposable-account throttling,
  and automated suspension for policy-violating prompt bursts — preventing mass spam generation or
  free-tier credential farming.
- **Security Objective:** Prevent scripted bots from draining free inference allowances or using
  public AI endpoints as free spam/phishing/malware-drafting relays.
- **Risk:** Anonymous LLM demos routinely attract botnets within hours of launch, exhausting GPU
  budgets and associating the organization's brand with abusive output.
- **Applicability:** Public-facing, freemium, and self-service consumer AI applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify public AI endpoints require authenticated accounts or strong edge bot/challenge gates
     with tightly capped anonymous trial budgets.
  2. Review abuse-prevention telemetry confirming automatic throttling/suspension of accounts
     exhibiting scripted burst generation or repeated safety violations.
- **Expected Result:** Public AI endpoints deter automated bot/trial farming and enforce rapid
  suspension of abusive accounts.
- **Evidence:** Edge WAF/bot config, free-tier quota settings, and sample abuse-action log.
- **Remediation:** Remove anonymous unbounded LLM access, add edge bot/TURNSTILE-class protections
  at signup/API edges, bind strict trial caps, and monitor abuse flags centrally.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-ABUSE-001 | Token-Aware Rate Limiting & Multi-Dimensional Quotas | Required | `NOT-TESTED` | | | | |
| AIS-ABUSE-002 | Hard Input/Output Token, Multimodal & Wall-Clock Timeout Caps | Required | `NOT-TESTED` | | | | |
| AIS-ABUSE-003 | Financial Spend Budgets, Anomaly Alerts & Auto-Throttling Caps | Required | `NOT-TESTED` | | | | |
| AIS-ABUSE-004 | Model Extraction, Logit Abuse & Distillation Scraping Defense | Recommended | `NOT-TESTED` | | | | |
| AIS-ABUSE-005 | Queue Isolation, Fair Scheduling & Graceful Degradation | Required | `NOT-TESTED` | | | | |
| AIS-ABUSE-006 | Public Endpoint Bot, Spam & Automated Abuse Protection | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the AI gateways, quotas, spend
caps, GPU pools, and public abuse controls actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- MITRE ATLAS — <https://atlas.mitre.org/> — APACHE-2.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
