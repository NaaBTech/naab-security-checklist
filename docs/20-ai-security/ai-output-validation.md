# AI Output Validation Checklist

## Metadata

- **Checklist ID:** AIS-OUTPUT
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** All applications rendering, storing, parsing, or downstream-executing
  outputs produced by LLMs and generative AI models (browsers, Markdown, APIs, SQL, code, emails)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Improper output handling (`LLM05:2025`) occurs when downstream systems treat probabilistic model
completions as trusted HTML, SQL, shell commands, JSON schemas, URLs, or factual claims. **AI
output validation requires recognizing both classic syntactic danger and AI-specific semantic
risk**: an output can be syntactically valid JSON yet semantically wrong, fabricated
(`LLM09:2025`), or referencing nonexistent software packages ("slopsquatting").

This checklist specifies verifiable output-validation controls aligned with OWASP Top 10 for LLM
Applications (2025, `LLM05:2025`, `LLM09:2025`), NIST AI 600-1, and OWASP ASVS v5.0.0 (`V1.2`
encoding concepts).

## 2. Scope

**In scope**

- Context-aware encoding and sanitization of rendered LLM output (`AIS-OUTPUT-001`)
- Prohibition of unvalidated eval/shell/SQL execution of completions (`AIS-OUTPUT-002`)
- Strict structured-output schema and semantic bounds checking (`AIS-OUTPUT-003`)
- Safe link/URL rendering and package/dependency hallucination checks (`AIS-OUTPUT-004`)
- Misinformation, grounding, and confidence-calibration safeguards (`AIS-OUTPUT-005`)
- Fail-safe handling on malformed, truncated, or refused outputs (`AIS-OUTPUT-006`)

**Out of scope**

- Outbound DLP/PII secret redaction inside responses — see
  [Sensitive Information Disclosure](sensitive-information-disclosure.md) (`AIS-DISCLOSURE`)
- Web application XSS/CSP baselines broadly — see
  [04 · Web Application Security](../04-web-application-security/index.md)
- Tool argument authorization checks — see
  [Tool and Function Calling Security](tool-and-function-calling-security.md) (`AIS-TOOLS`)

## 3. Applicability

- Controls `AIS-OUTPUT-001` through `AIS-OUTPUT-006` apply to every system consuming, displaying,
  persisting, or programmatically acting on LLM completions.

## 4. Prerequisites

- **Access required:** Frontend Markdown/HTML rendering components, downstream parsers/executors,
  JSON schema validators, grounding/citation logic, and staging test harnesses.
- **Permissions:** Read-only auditor access to frontend/backend repos and staging endpoints.
- **Preparation:** Map **every** sink where model output lands (browser DOM, email body, SQL,
  subprocess, JSON API, mobile WebView, code repo, CSV export).
- **Authorisation:** XSS/injection/malformed-output sink testing must run strictly on staging
  builds using non-destructive probes.

### Verification safety

- Use benign proof-of-concept probes (e.g., harmless `<img src=x>` or synthetic JSON faults) on
  staging UIs rather than destructive payloads.

## 5. Security Checklist

### AIS-OUTPUT-001 Context-Aware Encoding & Safe HTML/Markdown Rendering

- **Requirement:** Every LLM completion rendered inside web browsers, emails, PDFs, or mobile
  WebViews must be treated as **untrusted user input** (`LLM05:2025`): encode by default for the
  target output context, sanitize Markdown-to-HTML through a strict allowlist sanitizer (e.g.,
  `DOMPurify` with raw HTML disabled), prohibit `dangerouslySetInnerHTML` / `v-html` / raw script
  tags on unsanitized completions, and neutralize CSV formula prefixes (`=`, `+`, `-`, `@`) on
  exported tables.
- **Security Objective:** Eliminate XSS, HTML injection, CSS redress, and spreadsheet formula
  injection triggered by malicious or hijacked model outputs.
- **Risk:** Rendering raw LLM Markdown or HTML turns an indirect prompt injection inside a
  summarized document directly into stored/reflected XSS inside the victim's authenticated session.
- **Applicability:** All web, email, desktop, PDF, and mobile UIs rendering AI-generated output.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect frontend renderers confirming strict Markdown sanitization, raw-HTML disabled, safe
     `CSP`, and zero unsanitized DOM-injection sinks receiving LLM text.
  2. Test staging outputs containing `<script>`, `<svg onload=...>`, `javascript:` links, and
     CSV `=CMD|` cells verifying safe neutralization without execution.
- **Expected Result:** All rendered AI outputs are strictly encoded/sanitized with zero script or
  formula execution across browser and export sinks.
- **Evidence:** Renderer/CSP audit excerpt and negative XSS/CSV-injection test outputs.
- **Remediation:** Disable raw HTML in Markdown libraries, wrap HTML rendering in strict allowlist
  sanitizers, add strict CSP headers, and prefix dangerous CSV formula characters on export.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM05:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP ASVS 5.0.0 (`v5.0.0-V1.2.4`) —
  <https://asvs.owasp.org/>

### AIS-OUTPUT-002 Prohibition of Direct Eval, Shell, or SQL Execution of Completions

- **Requirement:** Downstream code must **never pass raw LLM completions** directly into `eval()`,
  `exec()`, `subprocess(shell=True)`, raw dynamic SQL, template engines (SSTI), or OS file paths
  (`LLM05:2025`). Where structured queries or commands are needed, force constrained outputs mapped
  through explicit allowlisted templates, AST validators, parameterized queries, and isolated
  execution sandboxes (`AIS-TOOLS-004`).
- **Security Objective:** Prevent arbitrary code execution, SSTI, and database compromise caused
  by direct interpretation of untrusted probabilistic text.
- **Risk:** Piping "text-to-SQL" output straight to a read-write DB connection or running generated
  Python inline allows immediate data destruction, exfiltration, or host takeover.
- **Applicability:** Text-to-SQL, code-generation, workflow-automation, and reporting apps.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run SAST rules tracing LLM SDK return variables to `eval`, `exec`, `shell=True`, raw SQL
     execution, `render_template_string`, and unchecked file writes.
  2. Verify any text-to-SQL feature runs against a **read-only, least-privilege DB role** with AST
     statement-type allowlisting (`SELECT` only), query timeouts, and row limits.
- **Expected Result:** Zero direct unsafe interpretation sinks exist; necessary text-to-SQL runs
  strictly validated, read-only, bounded, and row-capped.
- **Evidence:** SAST taint-trace summary and DB-role/AST-guard configuration review.
- **Remediation:** Remove direct `eval`/shell sinks, adopt parameterized query builders, enforce
  read-only scoped DB accounts for text-to-SQL, and route code execution to ephemeral sandboxes.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM05:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP ASVS 5.0.0 (`v5.0.0-V1.2.5`) —
  <https://asvs.owasp.org/>

### AIS-OUTPUT-003 Strict Structured-Output Schema & Semantic Validation

- **Requirement:** Machine-consumed LLM outputs (JSON, XML, YAML, enums, ratings) must be parsed
  using **safe non-executing parsers** (`yaml.safe_load`, strict JSON) and validated against
  **explicit schemas plus semantic business rules** (valid enum ranges, referential existence of
  referenced IDs, cross-field consistency, maximum string/array lengths) **before** persisting to
  databases or driving downstream automation (`LLM05:2025`, `LLM09:2025`).
- **Security Objective:** Catch syntactically valid yet semantically nonsensical, fabricated, or
  out-of-bounds model outputs before they corrupt records or business logic.
- **Risk:** Constrained decoding guarantees valid JSON syntax only — a model can still return a
  refund of `9999999` or a nonexistent SKU ID that passes simple type parsing.
- **Applicability:** All AI classification, extraction, routing, and API-integration pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect output parsers confirming strict schema validation (`additionalProperties: false`),
     safe YAML/XML parsing (XXE disabled), and deterministic semantic range/reference checks.
  2. Unit-test malformed JSON, negative/huge numeric values, unknown enums, and fabricated entity
     IDs confirming clean rejection or safe fallback routing.
- **Expected Result:** Machine-consumed outputs pass both strict structural schema and semantic
  business-rule verification prior to downstream persistence or action.
- **Evidence:** Schema/business-rule validation code and negative parsing unit-test results.
- **Remediation:** Add strict Pydantic/JSON Schema validators plus database foreign-key/range
  checks rejecting out-of-policy model outputs safely into human review or retry queues.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM05:2025`, `LLM09:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-OUTPUT-004 Hallucinated URL, Citation & Package ("Slopsquatting") Verification

- **Requirement:** Applications surfacing AI-generated **external URLs, legal/medical citations,
  or software package install commands** should verify programmatically that referenced URLs/
  documents actually exist in trusted allowlists or authoritative registries (rather than fabricated
  lookalike domains or nonexistent packages targeted by **package hallucination / slopsquatting**
  attacks) and warn users before following unverified suggestions.
- **Security Objective:** Protect developers and end users from visiting malicious lookalike
  domains or installing attacker-registered hallucinated npm/PyPI packages.
- **Risk:** Attackers monitor common LLM package hallucinations and register those exact names on
  public registries, tricking users who copy-paste AI install commands straight into malware.
- **Applicability:** Coding assistants, dependency recommenders, research/citation copilots, and
  customer-support bots emitting URLs or install steps (`Recommended`).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. For citation/RAG bots, verify displayed links strictly reference retrieved authorized source
     IDs rather than free-form URLs invented by the model.
  2. For coding/DevOps workflows, verify automated SCA/registry checks validate AI-suggested
     dependencies against approved registries, age, and provenance before installation.
- **Expected Result:** Citations link strictly to verified sources, and suggested external packages
  or domains pass verification/warning gates before use.
- **Evidence:** Citation-binding code review or package-verification policy check.
- **Remediation:** Restrict UI links to server-verified reference registries and require lockfile/
  SCA review for any AI-suggested third-party package before installation.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM09:2025`, `LLM03:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-OUTPUT-005 Misinformation, Grounding & High-Stakes Human Verification

- **Requirement:** LLM features supporting consequential decisions (legal, healthcare, finance,
  safety, security triage, customer commitments) must implement **source grounding / retrieval
  verification**, avoid presenting probabilistic guesses with fabricated confidence scores, clearly
  communicate AI limitations in the UI, and require **qualified human review** before binding
  external commitments or high-stakes actions (`LLM09:2025`, `NIST AI 600-1`).
- **Security Objective:** Reduce harmful over-reliance on plausible-sounding hallucinations
  (confabulations) in high-consequence business workflows.
- **Risk:** Unchecked hallucinations lead to incorrect medical/legal guidance, unauthorized public
  policy promises, or flawed security-incident conclusions.
- **Applicability:** All high-stakes, advisory, customer-commitment, and compliance AI workflows.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review UI and SOPs for high-stakes AI features verifying clear "verify before acting" cues,
     inline source citations, and documented human-review sign-off prior to external emission.
  2. Sample evaluation outputs checking unanswerable/out-of-scope prompts to confirm the system
     abstains gracefully rather than fabricating plausible answers.
- **Expected Result:** High-stakes workflows ground claims, abstain cleanly when unsupported, and
  enforce qualified human review before binding action.
- **Evidence:** UI capture, abstention test results, and human-review SOP documentation.
- **Remediation:** Add RAG grounding with strict abstention prompts, display supporting source
  snippets beside answers, and insert mandatory human review before external commitments.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM09:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-OUTPUT-006 Fail-Safe Handling of Truncated, Refused & Malformed Completions

- **Requirement:** Application logic must explicitly handle **`finish_reason=length` (truncated)**,
  **safety refusals**, **content-filter trips**, **empty strings**, and **schema-parse failures**
  deterministically — never silently storing partial/corrupted outputs, retrying infinitely, or
  passing error/refusal prose into downstream parsers expecting structured commands.
- **Security Objective:** Prevent partial-output truncation bugs, infinite retry storms, and
  undefined downstream state when model behavior deviates from the happy path.
- **Risk:** Truncating a JSON/policy output mid-object or passing a refusal sentence ("I cannot do
  that") into a workflow parser can silently flip boolean logic or stall business queues.
- **Applicability:** All automated and user-facing LLM integrations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect inference response handlers verifying explicit branching on `finish_reason`,
     refusal flags, empty output, and bounded exponential retry limits (`<= 2–3` retries).
  2. Unit-test simulated truncated JSON, safety-refusal text, and empty completions confirming
     fail-closed safe handling without unhandled exceptions or corrupted DB writes.
- **Expected Result:** Non-standard completion states trigger clean bounded retries or explicit
  safe fallback without polluting downstream systems.
- **Evidence:** Response-handler code audit and unit-test suite results for failure states.
- **Remediation:** Check completion stop reasons strictly before parsing, cap retry loops, and
  route unrecoverable failures cleanly to dead-letter/manual review queues.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM05:2025`, `LLM10:2025`) —
  <https://genai.owasp.org/llm-top-10/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-OUTPUT-001 | Context-Aware Encoding & Safe HTML/Markdown Rendering | Required | `NOT-TESTED` | | | | |
| AIS-OUTPUT-002 | Prohibition of Direct Eval, Shell, or SQL Execution of Completions | Required | `NOT-TESTED` | | | | |
| AIS-OUTPUT-003 | Strict Structured-Output Schema & Semantic Validation | Required | `NOT-TESTED` | | | | |
| AIS-OUTPUT-004 | Hallucinated URL, Citation & Package ("Slopsquatting") Verification | Recommended | `NOT-TESTED` | | | | |
| AIS-OUTPUT-005 | Misinformation, Grounding & High-Stakes Human Verification | Required | `NOT-TESTED` | | | | |
| AIS-OUTPUT-006 | Fail-Safe Handling of Truncated, Refused & Malformed Completions | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the output sinks, renderers,
text-to-SQL roles, schema validators, and grounding controls actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- OWASP ASVS 5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
