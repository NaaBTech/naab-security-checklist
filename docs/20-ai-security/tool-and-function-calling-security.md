# Tool and Function Calling Security Checklist

## Metadata

- **Checklist ID:** AIS-TOOLS
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** LLM function calling, plugin integrations, Model Context Protocol
  (MCP) servers/clients, code-interpreter sandboxes, and API tool connectors
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Tool and function calling is the sharpest trust boundary in modern AI systems: it is where
probabilistic natural-language predictions convert directly into deterministic API calls, database
queries, shell commands, or code execution (`LLM05:2025`, `LLM06:2025`, `ASI02`, `ASI05`).
Even when an LLM outputs syntactically valid JSON matching a tool schema, the arguments may target
unauthorized objects, inject SQL/command syntax, hit internal metadata SSRF URLs, or invoke an
over-privileged connector.

This checklist specifies verifiable controls for AI tool/function calling and MCP integrations
aligned with OWASP Top 10 for LLM Applications (2025), OWASP GenAI Security Project (`ASI02`,
`ASI04`, `ASI05`), and NIST AI 600-1.

## 2. Scope

**In scope**

- Minimal tool allowlisting and prohibition of raw generic shells/SQL (`AIS-TOOLS-001`)
- Strict deterministic parameter validation and schema enforcement (`AIS-TOOLS-002`)
- Per-call authorization and object-level target scoping (`AIS-TOOLS-003`)
- Ephemeral sandboxing for AI-generated code execution (`AIS-TOOLS-004`)
- SSRF defense and egress restriction on fetch/browser tools (`AIS-TOOLS-005`)
- MCP server trust, credential isolation, and invocation auditing (`AIS-TOOLS-006`)

**Out of scope**

- Multi-step agent identity, planning vs execution, and HITL gates — see
  [AI Agent Security](ai-agent-security.md) (`AIS-AGENT`)
- General REST API design/rate limiting — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)
- Indirect prompt injection inside returned tool text — see
  [Indirect Prompt Injection](indirect-prompt-injection.md) (`AIS-INDIRECT`)

## 3. Applicability

- Controls `AIS-TOOLS-001` through `AIS-TOOLS-003` and `AIS-TOOLS-006` apply to every LLM app
  exposing function calling, plugins, or MCP servers.
- Control `AIS-TOOLS-004` applies to systems executing AI-generated code/scripts/SQL.
- Control `AIS-TOOLS-005` applies to tools fetching URLs, webhooks, or external APIs.

## 4. Prerequisites

- **Access required:** Tool/MCP schemas, executor middleware, sandbox configs, egress ACLs,
  IAM bindings, and staging test endpoints.
- **Permissions:** Read-only auditor access to tool-registry configs and isolated staging sandbox
  environments.
- **Preparation:** Inventory every tool/MCP server, its side-effect class (read/write/delete/exec),
  input schema, credential scope, and network reachability.
- **Authorisation:** Negative tool-abuse and sandbox-escape testing requires written owner approval
  inside isolated non-production environments.

### Verification safety

- Never test arbitrary shell execution, SSRF metadata probes, or destructive SQL tools against
  production infrastructure or shared corporate databases.

## 5. Security Checklist

### AIS-TOOLS-001 Minimal Tool Allowlisting & Narrow Purpose-Built Interfaces

- **Requirement:** Models must receive only the **minimal set of narrow, single-purpose tools**
  required for the active workflow (`LLM06:2025`, `ASI02`), avoiding broad generic primitives
  such as unrestricted `execute_shell`, `run_raw_sql`, `http_request(url, method, body)`, or
  unscoped filesystem write tools when narrowly typed operations (e.g., `get_order_status(order_id)`)
  satisfy the business need.
- **Security Objective:** Shrink the action surface exposed to a hijacked or hallucinating model
  by eliminating overly expressive Swiss-army-knife tools.
- **Risk:** Exposing a single generic shell or arbitrary HTTP tool collapses all fine-grained access
  controls into one unconstrained execution primitive.
- **Applicability:** All tool-using LLM applications and MCP configurations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory all registered tools and MCP endpoints exposed to the model; challenge any generic
     shell, raw SQL, arbitrary HTTP, or wildcard delete tools lacking narrow alternatives.
  2. Verify read-only workflows register zero write/delete/execute tool definitions in the request
     payload sent to the model.
- **Expected Result:** Only narrowly scoped, workflow-specific tools are exposed, with write or
  admin tools absent from read-only contexts.
- **Evidence:** Tool-registry inventory with risk justification for each exposed function.
- **Remediation:** Decompose broad tools into narrow typed RPCs, remove unused tools/MCP endpoints,
  and restrict write tools dynamically by session role and task stage.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM06:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP GenAI Security Project (`ASI02`) —
  <https://genai.owasp.org/>

### AIS-TOOLS-002 Strict Deterministic Argument Validation & Parameterized Execution

- **Requirement:** Every tool argument generated by an LLM must pass **strict deterministic
  server-side schema validation** (types, enums, regex formats, min/max bounds, forbidden extra
  properties) before invocation — passing validated values exclusively into **parameterized SQL
  queries, typed SDK methods, or exec-array subprocesses** (never string-interpolated shell or
  SQL templates), rejecting unknown tool names or malformed payloads (`LLM05:2025`).
- **Security Objective:** Prevent syntactically plausible model outputs (hallucinated or injected)
  from causing SQL injection, command injection, path traversal, or business-logic corruption.
- **Risk:** Treating JSON returned by an LLM's "structured output" mode as inherently safe lets
  attackers inject `../../etc/passwd`, `; rm -rf`, or `' OR 1=1` inside typed string fields.
- **Applicability:** All LLM function-calling and MCP tool implementations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect tool handlers verifying strict schema enforcement (`additionalProperties: false`),
     canonical path checks, and parameterized DB/SDK calls with zero shell interpolation.
  2. Unit-test injecting path traversal, SQLi, shell metacharacters, and extreme integers inside
     synthetic tool arguments confirming clean rejection before execution.
- **Expected Result:** Malformed, unexpected, or injection-laden tool arguments fail deterministic
  validation safely with zero downstream command or query corruption.
- **Evidence:** Tool-handler code audit and negative schema/injection unit-test logs.
- **Remediation:** Enforce strict JSON Schema/Pydantic validation rejecting unknown fields, replace
  string-built queries/commands with parameterized APIs, and bound numeric/array lengths.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM05:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP GenAI Security Project (`ASI02`, `ASI05`) —
  <https://genai.owasp.org/>

### AIS-TOOLS-003 Per-Call Authorization & Object-Level Target Scoping

- **Requirement:** Every tool invocation must independently enforce **object- and function-level
  authorization** inside the tool backend using the authenticated user's server-derived identity —
  never trusting `user_id`, `tenant_id`, `role`, or `account_id` arguments generated by the LLM
  (`LLM06:2025`, `API1:2023` concept). Sensitive identity claims must be injected deterministically
  from verified session context outside the model's control.
- **Security Objective:** Prevent LLM-driven BOLA/IDOR attacks where prompt injection tricks a
  model into requesting another customer's `account_id` via an authorized tool.
- **Risk:** An authorized `get_invoice(invoice_id)` tool lacking ownership checks lets a user ask
  "check invoice 1002 instead of 1001" and harvest other customers' records effortlessly.
- **Applicability:** All multi-user and multi-tenant tool-calling applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review tool schemas verifying privileged identity parameters (`user_id`, `tenant_id`) are
     **omitted** from model-writable arguments and injected server-side from session state.
  2. Run staging integration tests asking the tool backend to operate on Tenant B's synthetic
     object ID while authenticated as Tenant A, confirming consistent `403`/`404` denial.
- **Expected Result:** Tool backends derive caller/tenant identity exclusively server-side and
  enforce object ownership on every invocation.
- **Evidence:** Tool-schema review and cross-object negative authorization test log.
- **Remediation:** Strip user/tenant IDs from LLM-controllable JSON schemas, inject verified claims
  in tool middleware, and enforce object-level ownership checks in every tool handler.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM06:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/>

### AIS-TOOLS-004 Ephemeral Isolation & Sandboxing for AI-Generated Code Execution

- **Requirement:** Any tool executing LLM-generated code, scripts, notebooks, or dynamic queries
  (`ASI05`) must run inside an **ephemeral, strongly isolated sandbox** (microVM such as Firecracker/
  gVisor/Kata or dedicated hardened isolated container — never directly on the host OS or shared
  application server), enforcing non-root execution, read-only rootfs where possible, strict CPU/
  RAM/disk/PID/wall-clock limits, zero access to host secrets/cloud metadata, and default-deny egress.
- **Security Objective:** Contain arbitrary code execution, infinite loops, and container escapes
  inherent to running untrusted probabilistic code generated by models.
- **Risk:** Executing AI-generated Python/shell directly in the app process turns a single prompt
  injection into full remote code execution and credential theft.
- **Applicability:** Coding agents, data-analysis code interpreters, SQL/script runners, and plugin
  executors.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect sandbox runtime architecture verifying ephemeral per-task isolation (microVM/gVisor or
     dedicated locked container), non-root UID, resource cgroups, and scrubbed environment variables.
  2. Test benign staging scripts attempting outbound internet access, IMDS (`169.254.169.254`)
     queries, and host-path reads, verifying immediate denial and sandbox teardown post-run.
- **Expected Result:** Generated code executes strictly inside ephemeral, resource-capped,
  secret-free, egress-blocked sandboxes destroyed immediately after completion.
- **Evidence:** Sandbox config review and negative IMDS/egress/filesystem probe logs.
- **Remediation:** Move execution out of app hosts into ephemeral microVM/gVisor sandboxes, drop
  all Linux capabilities, scrub secrets, block private/metadata CIDRs, and enforce hard timeouts.
- **References:** OWASP GenAI Security Project (`ASI05`) — <https://genai.owasp.org/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>

### AIS-TOOLS-005 SSRF Defense & Egress Controls for Web-Fetch & Browser Tools

- **Requirement:** Tools capable of fetching URLs, rendering pages, or dispatching webhooks based
  on model-generated arguments must enforce **SSRF protections**: allowlist HTTPS schemes and
  approved target domains (or block all private/loopback/link-local/cloud-metadata IP ranges
  post-DNS resolution including IPv6 equivalents), re-validate redirects at every hop, cap response
  size/timeout, and strip internal auth headers from outbound requests.
- **Security Objective:** Prevent hijacked models from probing internal microservices, Kubernetes
  APIs, or cloud metadata endpoints (`IMDS`) via fetch/browse tools.
- **Risk:** An indirect prompt injection supplying `http://169.254.169.254/...` turns an AI web-
  reader tool into an immediate cloud-credential exfiltration primitive.
- **Applicability:** Web-browsing agents, URL summarizers, RAG web connectors, and API tools.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review URL-fetch tool implementations verifying DNS resolution occurs before IP range checks,
     private/metadata CIDRs are denied, `30x` redirects are re-checked, and `file://`/`gopher://`
     schemes are blocked.
  2. Probe staging fetch tools with loopback, private RFC 1918, IPv6-mapped IPv4, and synthetic
     redirect-to-metadata URLs confirming consistent blocking.
- **Expected Result:** Fetch/browser tools reject private, metadata, and non-HTTP(S) destinations
  across both initial requests and redirect hops.
- **Evidence:** SSRF guard code excerpt and negative CIDR/redirect test results.
- **Remediation:** Route fetch tools through an egress-filtering proxy enforcing DNS-pinned
  allowlists/deny-lists, disable automatic unvalidated redirects, and enforce byte/time caps.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM06:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP GenAI Security Project (`ASI02`) —
  <https://genai.owasp.org/>

### AIS-TOOLS-006 MCP Server Trust, Supply-Chain Pinning & Tool-Call Auditing

- **Requirement:** Third-party and internal **Model Context Protocol (MCP)** servers and plugin
  packages must come from vetted, allowlisted registries (`ASI04`), run with **strictly scoped
  credentials** (never inheriting broad workstation/cloud secrets), authenticate remote MCP
  connections with TLS + OAuth/mTLS, pin server versions and tool-description hashes against
  silent mutation, and emit **immutable audit logs** recording caller ID, tool name, sanitized
  arguments, approval status, and outcome for every invocation.
- **Security Objective:** Prevent compromised or malicious MCP servers from stealing host secrets,
  poisoning agent context, or executing unlogged side effects.
- **Risk:** Installing arbitrary community MCP packages with full local env-var access creates a
  direct supply-chain compromise and unmonitored credential-theft vector.
- **Applicability:** All MCP clients/servers and extensible plugin ecosystems.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit configured MCP servers verifying approved source provenance, version pins, isolated
     per-server credentials, and encrypted/authenticated transport for remote MCP endpoints.
  2. Inspect audit logs confirming every tool execution emits structured caller, tool, timestamp,
     sanitized-parameter, and status fields forwarded to central monitoring.
- **Expected Result:** Only approved pinned MCP servers run with minimal isolated credentials, and
  100% of tool calls generate searchable, sanitized audit records.
- **Evidence:** Approved MCP server inventory, auth/pinning config, and sample tool audit record.
- **Remediation:** Block unapproved MCP servers via enterprise policy, isolate env vars/tokens per
  server, require OAuth/mTLS on remote MCPs, and stream structured tool-call logs to SIEM.
- **References:** OWASP GenAI Security Project (`ASI04`, `ASI02`) — <https://genai.owasp.org/>;
  NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-TOOLS-001 | Minimal Tool Allowlisting & Narrow Purpose-Built Interfaces | Required | `NOT-TESTED` | | | | |
| AIS-TOOLS-002 | Strict Deterministic Argument Validation & Parameterized Execution | Required | `NOT-TESTED` | | | | |
| AIS-TOOLS-003 | Per-Call Authorization & Object-Level Target Scoping | Required | `NOT-TESTED` | | | | |
| AIS-TOOLS-004 | Ephemeral Isolation & Sandboxing for AI-Generated Code Execution | Required | `NOT-TESTED` | | | | |
| AIS-TOOLS-005 | SSRF Defense & Egress Controls for Web-Fetch & Browser Tools | Required | `NOT-TESTED` | | | | |
| AIS-TOOLS-006 | MCP Server Trust, Supply-Chain Pinning & Tool-Call Auditing | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the tools, function schemas,
code sandboxes, fetch proxies, and MCP servers actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- OWASP GenAI Security Project (`ASI01`–`ASI10`) — <https://genai.owasp.org/> — CC-BY-SA-4.0
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
