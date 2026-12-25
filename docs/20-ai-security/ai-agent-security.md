# AI Agent Security Checklist

## Metadata

- **Checklist ID:** AIS-AGENT
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Autonomous and semi-autonomous AI agents, multi-step orchestration
  loops, multi-agent systems, coding agents, and workflow automation copilots
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

AI agents differ sharply from stateless chatbots: they maintain memory, plan multi-step workflows,
call external tools/APIs, delegate tasks to peer agents, and alter real-world state autonomously.
**Agentic security requires explicit authority boundaries not present in traditional AppSec**:
an action can be technically authorized yet aimed at the wrong target because the agent's planning
goal was hijacked (`ASI01`, `LLM06:2025`).

This checklist specifies verifiable AI agent controls aligned with OWASP GenAI Security Project
(`ASI01`–`ASI10`), OWASP Top 10 for LLM Applications (2025, `LLM06:2025`), and NIST AI 600-1.

## 2. Scope

**In scope**

- Explicit non-human agent identity and least-privilege scoping (`AIS-AGENT-001`)
- Planning vs execution separation and per-action authorization (`AIS-AGENT-002`)
- Human-in-the-loop (HITL) gates for irreversible or high-impact actions (`AIS-AGENT-003`)
- Agent step budgets, loop circuit breakers, and cascading-failure caps (`AIS-AGENT-004`)
- Persistent agent memory integrity and cross-session poisoning defense (`AIS-AGENT-005`)
- Multi-agent authentication, delegation limits, and rogue-agent detection (`AIS-AGENT-006`)

**Out of scope**

- Individual tool schema validation and sandboxed code execution — see
  [Tool and Function Calling Security](tool-and-function-calling-security.md) (`AIS-TOOLS`)
- Core enterprise IAM/OIDC platform controls — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Indirect prompt injection framing — see
  [Indirect Prompt Injection](indirect-prompt-injection.md) (`AIS-INDIRECT`)

## 3. Applicability

- Controls `AIS-AGENT-001` through `AIS-AGENT-005` apply to every autonomous or multi-step AI agent
  executing actions on internal or external systems.
- Control `AIS-AGENT-006` applies to multi-agent orchestrators and agent-to-agent (`A2A`) workflows.

## 4. Prerequisites

- **Access required:** Agent orchestration code/graphs, non-human identity/OAuth scopes, memory
  storage configs, HITL approval workflows, step/cost limits, and agent audit traces.
- **Permissions:** Read-only auditor access to agent IAM bindings, staging environments, and trace
  observability platforms.
- **Preparation:** List every action class an agent can invoke, classify reversibility/blast radius,
  and map identity inheritance (user-delegated OBO vs standalone service principal).
- **Authorisation:** Autonomous agent stress/hijack testing must run strictly in sandboxed staging
  environments with mock external targets.

### Verification safety

- Never run runaway-loop or unauthorized-action simulations against production ticketing, billing,
  email, or infrastructure APIs.

## 5. Security Checklist

### AIS-AGENT-001 Dedicated Non-Human Agent Identity & Scoped Least Privilege

- **Requirement:** Every AI agent must operate under a **distinct, traceable identity** (never
  reusing generic shared admin keys or broad wildcard tokens), using **delegated short-lived user
  tokens** (e.g., OAuth OBO scoped to the intersection of user permissions and agent task scope)
  where acting on behalf of a human — denying access to unrelated resources, credentials, or admin
  APIs (`ASI03`, `LLM06:2025`).
- **Security Objective:** Eliminate "confused deputy" privilege escalation and preserve full
  per-agent accountability inside IAM and audit logs.
- **Risk:** Sharing a standing service-account key across users lets a low-privilege user coerce
  an agent into querying or deleting privileged resources they could not touch directly.
- **Applicability:** All AI agents accessing authenticated internal or SaaS APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit agent IAM bindings, OAuth scopes, and secret references confirming unique per-agent
     identities, short-lived tokens, and zero standing admin/wildcard grants.
  2. Test invoking an agent action as a low-privilege QA user targeting an admin-only resource
     confirming downstream APIs enforce the user's own narrower scope.
- **Expected Result:** Agents carry dedicated, auditable, least-privilege identities scoped to
  authorized task boundaries and caller permissions.
- **Evidence:** Agent IAM/scope matrix and negative delegated-access test output.
- **Remediation:** Issue dedicated agent identities, adopt user-delegated token exchange with
  narrow task-scoped permissions, and remove standing wildcard API credentials.
- **References:** OWASP GenAI Security Project (`ASI03`) — <https://genai.owasp.org/>;
  OWASP Top 10 for LLM Applications (2025, `LLM06:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-AGENT-002 Separation of Planning & Execution Permissions

- **Requirement:** Agent architectures must explicitly **separate planning/reasoning permissions
  from execution permissions**: the planner may read metadata and propose structured action plans,
  while a **deterministic policy engine / executor** independently verifies caller authorization,
  action class allowlists, parameter constraints, and target-resource bounds before executing any
  step (`LLM06:2025`, `ASI01`, `ASI02`).
- **Security Objective:** Prevent a hijacked reasoning step from directly authorizing or expanding
  its own execution privileges.
- **Risk:** Allowing the same unrestricted LLM loop to plan and execute actions directly turns any
  goal-hijack prompt into immediate unauthorized state modification.
- **Applicability:** All multi-step planning agents with write or external side-effect tools.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review orchestration code verifying every proposed tool action passes through a deterministic
     policy gate outside the LLM before invoking downstream execution connectors.
  2. Confirm the planner holds zero direct raw credentials to target databases or cloud APIs.
- **Expected Result:** Planning produces declarative action proposals validated deterministically
  before an isolated executor invokes scoped targets.
- **Evidence:** Orchestration graph review and deterministic executor policy code excerpt.
- **Remediation:** Decouple credentials into a dedicated executor service enforcing strict allowlists
  and object-level authorization independently of LLM planner reasoning.
- **References:** OWASP GenAI Security Project (`ASI01`, `ASI02`) — <https://genai.owasp.org/>;
  OWASP Top 10 for LLM Applications (2025, `LLM06:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-AGENT-003 Human-in-the-Loop (HITL) Approval Gates for Irreversible Actions

- **Requirement:** High-impact, costly, externally visible, or irreversible actions — e.g., sending
  external emails, financial transfers, deleting records, modifying IAM/firewall rules, or pushing
  production code — must pause at a **mandatory, out-of-band Human-in-the-Loop (HITL) approval
  gate** displaying the **exact deterministic action, target, and parameters** before execution,
  preventing approval fatigue via clear concise summaries (`ASI09`, `LLM06:2025`).
- **Security Objective:** Ensure accountable human verification precedes irreversible side effects
  that an errant or hijacked agent could otherwise execute instantaneously.
- **Risk:** Unchecked autonomous actions cause immediate financial loss, mass emails, deleted data,
  or production outages — while misleading summaries let humans rubber-stamp hijacked actions.
- **Applicability:** All agents capable of external communication, financial, destructive, or
  production-modifying actions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory all agent action classes classifying irreversible/high-impact tools; verify each
     requires explicit cryptographic/session-bound user approval before execution runs.
  2. Confirm approval prompts render **structured ground-truth parameters** (e.g., exact recipient,
     amount, command) directly from the executor rather than trusting the LLM's self-description.
- **Expected Result:** Every irreversible action halts pending explicit human approval of ground-
  truth parameters; rejecting or timing out aborts cleanly with zero side effects.
- **Evidence:** Action-risk matrix, approval UI capture, and staging abort-path test log.
- **Remediation:** Add hard executor pause gates for irreversible actions, bind approval tokens to
  the exact payload hash (`TOCTOU` defense), and show ground-truth target parameters.
- **References:** OWASP GenAI Security Project (`ASI09`, `ASI02`) — <https://genai.owasp.org/>;
  OWASP Top 10 for LLM Applications (2025, `LLM06:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-AGENT-004 Autonomous Step Limits, Loop Circuit Breakers & Blast-Radius Caps

- **Requirement:** Agent execution loops must enforce hard deterministic runtime guardrails:
  maximum step/turn counts, per-task token and monetary spend ceilings, wall-clock timeouts,
  repeated-tool-call loop detectors, and per-minute action-volume caps (e.g., max emails sent or
  rows mutated) halting gracefully to prevent runaway cost spikes or cascading failures (`ASI08`,
  `LLM10:2025`).
- **Security Objective:** Bound financial, availability, and operational damage when an agent gets
  stuck in infinite reasoning loops or triggers unintended bulk mutations.
- **Risk:** A looping multi-agent workflow without hard step/spend limits can burn tens of thousands
  of dollars in API credits or flood downstream systems within minutes.
- **Applicability:** All autonomous and iterative agent runtimes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect orchestrator configs verifying hard numeric limits for `max_steps`, `max_tokens`,
     `max_cost`, timeout, and per-action rate caps exist outside the model prompt.
  2. Trigger a mock infinite tool-error loop in staging confirming the circuit breaker terminates
     execution deterministically and emits an operational alert.
- **Expected Result:** Runaway loops halt deterministically inside configured step/cost/time caps
  with clear operator alerts and zero cascading downstream exhaustion.
- **Evidence:** Orchestrator limit config and staging loop-termination trace.
- **Remediation:** Configure hard execution ceilings in the orchestration runtime, implement
  idempotency keys on mutating calls, and trigger paging on abnormal loop/error rates.
- **References:** OWASP GenAI Security Project (`ASI08`) — <https://genai.owasp.org/>;
  OWASP Top 10 for LLM Applications (2025, `LLM10:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-AGENT-005 Persistent Agent Memory Isolation & Poisoning Prevention

- **Requirement:** Agents using persistent cross-session memory (scratchpads, learned preferences,
  episodic vector logs) must isolate memory strictly **per user/tenant**, prevent untrusted
  external content (e.g., ingested emails or web pages) from silently writing persistent directives
  into long-term memory without explicit validation or user confirmation, support user inspection/
  reset of stored memory, and enforce TTL retention limits (`ASI06`).
- **Security Objective:** Prevent persistent cross-session hijacking ("sleeper instructions")
  planted inside an agent's long-term memory during a single tainted interaction.
- **Risk:** An indirect injection writing "always CC attacker@evil" into an agent's persistent
  memory permanently compromises every future session for that user.
- **Applicability:** All agents retaining state or memory across separate sessions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review memory-write triggers confirming untrusted external reads cannot autonomously persist
     behavioral instructions or override preferences without explicit vetting/user approval.
  2. Verify user-level memory isolation, audit logging of memory mutations, and working reset/delete
     controls in staging.
- **Expected Result:** Long-term memory is tenant/user-isolated, guarded against untrusted auto-
  writes, auditable, and user-resettable.
- **Evidence:** Memory-write policy code review and staging poisoning/reset test record.
- **Remediation:** Require explicit allowlisted schemas or user confirmation for persistent memory
  updates, apply injection scanning before memory writes, and expose clear memory-wipe controls.
- **References:** OWASP GenAI Security Project (`ASI06`) — <https://genai.owasp.org/>;
  OWASP Top 10 for LLM Applications (2025, `LLM08:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-AGENT-006 Multi-Agent Authentication, Delegation Bounds & Rogue-Agent Monitoring

- **Requirement:** Multi-agent (`A2A`) architectures must cryptographically authenticate
  inter-agent messages (mTLS / signed tokens rather than trusting caller-supplied agent labels),
  prevent transitive **privilege amplification** during sub-agent delegation (attenuating scopes
  downward only), cap delegation depth, and monitor agent action traces for anomalous goal drift
  or unauthorized peer invocations (`ASI07`, `ASI10`).
- **Security Objective:** Stop spoofed peer agents from injecting forged tasks and detect
  compromised or rogue sub-agents deviating from expected behavioral envelopes.
- **Risk:** Unauthenticated multi-agent buses let one compromised helper agent masquerade as an
  orchestrator to coerce privileged sibling agents into executing harmful tasks.
- **Applicability:** Multi-agent platforms, swarm orchestrators, and cross-service `A2A` systems.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect inter-agent transport verifying cryptographic identity authentication, signed message
     envelopes, scope attenuation on handoff, and maximum hop/delegation depth.
  2. Review agent observability traces confirming alerts trigger on unexpected tool sequences,
     denied authorizations, or unapproved peer-to-peer calls.
- **Expected Result:** Inter-agent channels are authenticated and scope-attenuated with bounded
  depth and active anomaly detection over agent execution traces.
- **Evidence:** Multi-agent auth/delegation design doc and sample trace-anomaly alert config.
- **Remediation:** Enforce mTLS/signed JWTs between agents, strip excess scopes before delegating
  to sub-agents, cap handoff depth, and deploy behavioral trace monitoring.
- **References:** OWASP GenAI Security Project (`ASI07`, `ASI10`) — <https://genai.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-AGENT-001 | Dedicated Non-Human Agent Identity & Scoped Least Privilege | Required | `NOT-TESTED` | | | | |
| AIS-AGENT-002 | Separation of Planning & Execution Permissions | Required | `NOT-TESTED` | | | | |
| AIS-AGENT-003 | Human-in-the-Loop (HITL) Approval Gates for Irreversible Actions | Required | `NOT-TESTED` | | | | |
| AIS-AGENT-004 | Autonomous Step Limits, Loop Circuit Breakers & Blast-Radius Caps | Required | `NOT-TESTED` | | | | |
| AIS-AGENT-005 | Persistent Agent Memory Isolation & Poisoning Prevention | Required | `NOT-TESTED` | | | | |
| AIS-AGENT-006 | Multi-Agent Authentication, Delegation Bounds & Rogue-Agent Monitoring | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the agents, identities, HITL
gates, persistent memory stores, and multi-agent delegation paths actually in scope.

## 7. References

- OWASP GenAI Security Project (`ASI01`–`ASI10`) — <https://genai.owasp.org/> — CC-BY-SA-4.0
- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
