# Prompt Injection Checklist

## Metadata

- **Checklist ID:** AIS-PROMPT
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Interactive LLM applications, chatbots, copilots, classification APIs,
  and generative workflows accepting direct natural-language input from users
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

**Direct prompt injection** occurs when an end user intentionally crafts input to override system
instructions, bypass safety guardrails, extract confidential prompts, or coerce an LLM into
performing unintended actions (`LLM01:2025`). Unlike SQL injection, prompt injection cannot be
"escaped" reliably with regexes because natural language offers infinite paraphrasing, encoding,
and multi-turn framing. **AI-specific prompt defenses are not interchangeable with traditional
AppSec input sanitization.**

This checklist addresses **direct user-supplied prompt injection** specifically. Indirect prompt
injection arriving via retrieved documents, web pages, emails, or tool outputs is separated into
[Indirect Prompt Injection](indirect-prompt-injection.md) (`AIS-INDIRECT`).

## 2. Scope

**In scope**

- Structural separation of system instructions and user input (`AIS-PROMPT-001`)
- Input constraints, encoding normalization, and length limits (`AIS-PROMPT-002`)
- Blast-radius minimization assuming injection will succeed (`AIS-PROMPT-003`)
- Pre-inference prompt-injection detection and anomaly signals (`AIS-PROMPT-004`)
- Multi-turn context drift and conversation-history protection (`AIS-PROMPT-005`)
- Versioned prompt hardening and adversarial regression suites (`AIS-PROMPT-006`)

**Out of scope**

- Indirect injection via external docs/RAG/web/tool outputs — see
  [Indirect Prompt Injection](indirect-prompt-injection.md) (`AIS-INDIRECT`)
- Downstream HTML/SQL/shell output encoding — see
  [AI Output Validation](ai-output-validation.md) (`AIS-OUTPUT`)
- Tool/function call permission boundaries — see
  [Tool and Function Calling Security](tool-and-function-calling-security.md) (`AIS-TOOLS`)

## 3. Applicability

- Controls `AIS-PROMPT-001` through `AIS-PROMPT-006` apply to all LLM systems accepting direct
  untrusted user text, voice transcripts, or user-authored prompt parameters.

## 4. Prerequisites

- **Access required:** Prompt construction templates, chat-role formatting logic, input validators,
  classifier/guardrail configs, and staging LLM test endpoints.
- **Permissions:** Written approval before executing adversarial jailbreak or injection test suites
  against staging deployments.
- **Preparation:** Identify all user-editable fields reaching the prompt context (including profile
  fields, filenames, headers, and search queries — not just the main chat box).
- **Authorisation:** Never test prompt injection against third-party hosted demos or unapproved
  production accounts.

### Verification safety

- Run injection test corpora strictly in isolated staging environments with non-destructive mock
  downstream tools and synthetic data.

## 5. Security Checklist

### AIS-PROMPT-001 Structural Separation of System Instructions & User Input

- **Requirement:** Applications must pass trusted system instructions and untrusted user input in
  **distinct API message roles** (e.g., `system`/`developer` vs `user` role arrays) rather than
  naive string concatenation into one flat prompt template, clearly demarcate embedded untrusted
  fields with unambiguous structural delimiters (escaping delimiter collisions), and strip spoofed
  role/control tokens (`<|im_start|>`, `System:`) from user text.
- **Security Objective:** Preserve maximum architectural separation between developer intent and
  untrusted user text at the model API boundary.
- **Risk:** Concatenating raw user input directly into instruction strings allows trivial delimiter
  breakouts where user input masquerades as system authority.
- **Applicability:** All LLM applications invoking chat/completion APIs or prompt templates.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect prompt-assembly code verifying separate API role fields are used rather than raw
     f-string concatenation combining developer policy and user text into a single message.
  2. Unit-test injecting delimiter markers and fake `system:` / special control tokens into user
     input verifying proper escaping or role-boundary preservation.
- **Expected Result:** Trusted instructions and untrusted inputs occupy distinct API roles with
  safe delimiter handling and control-token sanitization.
- **Evidence:** Prompt-assembly code review excerpt and unit-test output for delimiter breakout.
- **Remediation:** Refactor concatenated templates into structured multi-role message arrays,
  sanitize model-specific special control tokens, and escape embedded XML/JSON delimiters.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP GenAI Security Project —
  <https://genai.owasp.org/>

### AIS-PROMPT-002 Input Length Limits, Encoding Normalization & Multimodal Checks

- **Requirement:** Direct user inputs entering an LLM context must enforce strict maximum token/
  character limits, normalize Unicode (e.g., flag invisible zero-width, bidi override, homoglyph,
  and tag-block characters often used for smuggling instructions), reject unexpected binary/control
  characters, and validate non-text attachments (OCR'd images, PDFs, audio transcripts) through the
  same trust boundary before inclusion.
- **Security Objective:** Reduce obfuscated prompt-smuggling vectors and prevent context-window
  stuffing attacks that crowd out system instructions.
- **Risk:** Invisible Unicode tags, Base64/ROT13 smuggling, and giant inputs obscure malicious
  instructions from human reviewers and push safety directives out of attention focus.
- **Applicability:** All LLM applications accepting text, file, image, or audio user inputs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review ingress validators verifying hard token/character caps run **prior** to model API
     invocation and reject oversized payloads cleanly (`HTTP 413`/`400`).
  2. Submit test strings containing invisible Unicode tag characters, bidi overrides, and null
     bytes verifying normalization/stripping or rejection occurs before reaching the model.
- **Expected Result:** Oversized and malformed/obfuscated inputs are normalized or rejected
  deterministically before inference.
- **Evidence:** Input-validation middleware config and negative Unicode/length test logs.
- **Remediation:** Enforce token-counted limits at the API gateway, strip Unicode invisible tag/
  bidi characters where not required by locale, and apply input scanning to OCR/transcript output.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-PROMPT-003 Deterministic Blast-Radius Minimization (Assume Injection Succeeds)

- **Requirement:** LLM applications must be engineered assuming **direct prompt injection will
  eventually succeed**: the model must hold zero standing privileges beyond the authenticated user's
  own scoped session, never access cross-tenant secrets inside its context window, and never trigger
  sensitive state changes directly from free-form text without deterministic server-side checks
  (`AIS-TOOLS`, `AIS-ACCESS`).
- **Security Objective:** Ensure a successful jailbreak or instruction override cannot yield data
  or actions the authenticated user was not already authorized to perform.
- **Risk:** Treating prompt hardening as a security perimeter converts a single creative jailbreak
  into full data exfiltration or unauthorized transaction execution.
- **Applicability:** All production LLM applications (especially multi-tenant or action-capable
  systems).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the LLM's accessible context, credentials, and downstream APIs verifying zero elevated
     service-account permissions or cross-user records appear inside a user's inference session.
  2. Run a simulated "fully hijacked model" walkthrough verifying the worst-case output/call stays
     strictly bounded to the caller's own deterministic permissions.
- **Expected Result:** Even if the model fully obeys attacker text, deterministic backend RBAC and
  context isolation block cross-tenant disclosure and unauthorized actions.
- **Evidence:** Threat-model blast-radius matrix and authorization-boundary review notes.
- **Remediation:** Scope every model request strictly to the caller's user/tenant token, remove
  privileged data from prompts, and gate state mutations behind deterministic policy enforcement.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`, `LLM06:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

### AIS-PROMPT-004 Pre-Inference Injection Detection & Behavioral Telemetry

- **Requirement:** High-risk LLM endpoints should screen incoming prompts with dedicated
  **injection-detection classifiers** (distinct from naive keyword deny-lists alone), logging high-
  confidence hits with user/IP correlation to SOC alerting, rate-limiting repeat offenders, and
  explicitly tuning false-positive thresholds for legitimate security/domain discussions — never
  treating classifier pass verdicts as absolute proof of benign intent.
- **Security Objective:** Detect active probing, automated jailbreak fuzzers, and repeat attackers
  early while imposing friction on adversarial campaigns.
- **Risk:** Static keyword blocklists ("ignore previous instructions") are trivially bypassed via
  paraphrasing, while unmonitored probing lets attackers iterate freely until finding a working
  exploit.
- **Applicability:** Customer-facing, high-traffic, and regulated LLM applications (`Recommended`
  defense-in-depth).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect detector pipeline verifying ML/semantic prompt-injection screening runs alongside
     structured logging/alerting to monitoring queues (not just silent blocking).
  2. Evaluate detection recall and benign false-positive rate against a labeled QA corpus covering
     both adversarial phrasing and legitimate edge-case queries.
- **Expected Result:** Semantic injection screening generates actionable security alerts, rate-
  limits repeat offenders, and tracks precision/recall metrics.
- **Evidence:** Classifier config, benign/adversarial evaluation metrics, and sample SIEM alert.
- **Remediation:** Upgrade keyword-only regex filters to dedicated injection classifiers paired
  with behavioral rate limiting and SOC alerting on repeated high-score attempts.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`) —
  <https://genai.owasp.org/llm-top-10/>; MITRE ATLAS — <https://atlas.mitre.org/>

### AIS-PROMPT-005 Multi-Turn Context Drift & Conversation-History Integrity

- **Requirement:** Multi-turn chat applications must re-apply authoritative system instructions on
  every turn, store conversation history **server-side** (never trusting client-submitted `assistant`
  or `system` message arrays to be unmodified), enforce bounded history truncation preventing early
  policy erosion, and prevent attackers from poisoning their own role tags across session turns.
- **Security Objective:** Defeat multi-turn escalation attacks (e.g., gradual framing / crescendo
  jailbreaks) and forged-role client payload tampering.
- **Risk:** Accepting raw message history arrays from the browser lets attackers fabricate fake
  `assistant` commitments or inject forged `system` instructions directly into subsequent turns.
- **Applicability:** All stateful multi-turn chatbots, copilots, and conversational assistants.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the chat API contract verifying clients send only the new `user` utterance (plus an
     opaque server-verified conversation ID), never trusted `system`/`assistant` role arrays.
  2. Attempt tampering with role fields or injecting multi-turn history overrides in staging API
     calls confirming server rejection and intact system policy on subsequent turns.
- **Expected Result:** Conversation history is owned server-side, system rules persist every turn,
  and client-forged message roles are rejected outright.
- **Evidence:** API schema/code review and staging forged-role negative test log.
- **Remediation:** Persist message histories server-side bound to authenticated user/session IDs,
  accept strictly `user` text from clients, and re-prepend immutable system policies each turn.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-PROMPT-006 Adversarial Prompt Regression Suite & Change Gates

- **Requirement:** Changes to system prompts, guardrail thresholds, orchestration templates, or
  underlying model versions must execute an automated **direct-injection regression suite**
  (covering instruction override, role-play, encoding obfuscation, extraction, and multi-turn
  escalation cases from `MITRE ATLAS` / internal findings) before promotion to production, tracking
  pass rates against an accepted baseline.
- **Security Objective:** Catch silent prompt-hardening regressions triggered by routine prompt
  tweaks or silent upstream model updates.
- **Risk:** A harmless wording edit or model checkpoint upgrade frequently breaks earlier defenses
  and reopens previously closed jailbreaks undetected.
- **Applicability:** All actively iterated production LLM applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipelines for automated prompt-security eval jobs triggered on prompt template
     or model-version changes.
  2. Review the versioned test corpus and latest baseline comparison report verifying regressions
     above tolerance block promotion or trigger risk sign-off.
- **Expected Result:** Prompt and model changes trigger reproducible automated injection testing
  compared against versioned baseline thresholds.
- **Evidence:** CI eval workflow config and recent baseline-comparison test report.
- **Remediation:** Curate a versioned direct-injection regression corpus, automate execution in
  CI staging gates, and append newly discovered production attacks continuously.
- **References:** MITRE ATLAS — <https://atlas.mitre.org/>; NIST SP 800-218A —
  <https://csrc.nist.gov/pubs/sp/800/218/a/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-PROMPT-001 | Structural Separation of System Instructions & User Input | Required | `NOT-TESTED` | | | | |
| AIS-PROMPT-002 | Input Length Limits, Encoding Normalization & Multimodal Checks | Required | `NOT-TESTED` | | | | |
| AIS-PROMPT-003 | Deterministic Blast-Radius Minimization (Assume Injection Succeeds) | Required | `NOT-TESTED` | | | | |
| AIS-PROMPT-004 | Pre-Inference Injection Detection & Behavioral Telemetry | Recommended | `NOT-TESTED` | | | | |
| AIS-PROMPT-005 | Multi-Turn Context Drift & Conversation-History Integrity | Required | `NOT-TESTED` | | | | |
| AIS-PROMPT-006 | Adversarial Prompt Regression Suite & Change Gates | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the LLM endpoints, prompt
templates, classifiers, and regression corpora actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- OWASP GenAI Security Project — <https://genai.owasp.org/> — CC-BY-SA-4.0
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US-GOV-PUBLIC-DOMAIN
- MITRE ATLAS — <https://atlas.mitre.org/> — APACHE-2.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
