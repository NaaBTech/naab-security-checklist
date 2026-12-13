---
title: 20 Artificial Intelligence Security
---

# 20 · Artificial Intelligence Security

**Status:** Planned

## Scope

This domain covers the security of AI-enabled systems: large language model applications,
prompt injection, indirect prompt injection, retrieval-augmented generation security, AI
agent security, tool and function calling security, model access control, training data
protection, sensitive information disclosure, model supply chain security, AI output
validation, AI abuse and resource consumption, and model evaluation and red teaming.

The controls here are written against **OWASP Top 10 for LLM and GenAI Applications 2025**
and the wider OWASP GenAI Security Project, with **NIST AI RMF 1.0** and the **NIST AI 600-1
Generative AI Profile** supplying the governance and risk framing.

The brief for this domain requires an explicit statement, and it is repeated in the control
bodies: **AI-specific security recommendations are not interchangeable with traditional
application security controls.** A conventional application that validates its input and
authorises its actions can still be subverted when the "input" is a natural-language
instruction processed by a model, and the "authorisation" is granted to a component whose
behaviour is probabilistic. Several controls in this domain therefore have no direct
equivalent elsewhere in the repository — an output can be syntactically valid and
semantically wrong; an action can be authorised and still be performed on the wrong object;
and a system can be behaving exactly as instructed while the instruction was injected.

It does **not** cover the general software development practices that produce AI systems,
which are [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| LLM Application Security | `AIS-LLM` | Planned |
| Prompt Injection | `AIS-PROMPT` | Planned |
| Indirect Prompt Injection | `AIS-INDIRECT` | Planned |
| Retrieval-Augmented Generation (RAG) Security | `AIS-RAG` | Planned |
| AI Agent Security | `AIS-AGENT` | Planned |
| Tool and Function Calling Security | `AIS-TOOLS` | Planned |
| Model Access Control | `AIS-ACCESS` | Planned |
| Training Data Protection | `AIS-TRAINING` | Planned |
| Sensitive Information Disclosure | `AIS-DISCLOSURE` | Planned |
| Model Supply Chain Security | `AIS-SUPPLY` | Planned |
| AI Output Validation | `AIS-OUTPUT` | Planned |
| AI Abuse and Resource Consumption | `AIS-ABUSE` | Planned |
| Model Evaluation and Red Teaming | `AIS-EVAL` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| OWASP Top 10 for LLM and GenAI Applications | 2025 | LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM08 Vector and Embedding Weaknesses, LLM09 Misinformation, LLM10 Unbounded Consumption. |
| OWASP GenAI Security Project | current | Agentic Security, AI Bill of Materials, AI Data Security and AI Security Governance initiatives. |
| NIST AI RMF | 1.0 | Govern, Map, Measure, Manage. **Status: under revision** as part of the White House AI Action Plan (confirmed on the publisher page). |
| NIST AI 600-1 | Jul 2024 | Generative AI Profile — the 12 risk categories and suggested actions used for governance. |
| NIST SP 800-218 (SSDF) | 1.1 | Secure development of AI-enabled systems. |
| NIST SP 800-218A | Jul 2024 | SSDF practices specifically for generative AI and dual-use foundation models. |
| OWASP Cheat Sheet Series | — | LLM, vector and embedding, and AI security cheat sheets where available. |
| MITRE ATLAS | current | Adversarial threat landscape for AI systems — used for the red teaming checklist. |
| CIS Controls | v8.1 | Data and model protection controls where they apply. |

## Development Notes

- **Trust boundaries are explicit.** Every control that involves a model states where the
  model's output re-enters a trusted execution path — a tool invocation, a rendered page, a
  downstream query — because that boundary is where the risk concentrates.
- **Direct and indirect injection are separated.** Direct injection arrives in user input;
  indirect injection arrives in content the model retrieves, including documents, web pages,
  tool output, and other users' data in a shared retrieval store. Their detection and
  mitigation differ materially.
- **Agent authority is bounded by design.** The agent checklist requires explicit
  authorisation for each action class, separation of the permissions available to the
  planning step from those available to the execution step, and a human approval gate for
  irreversible actions.
- **Retrieval is treated as a supply chain.** The RAG checklist covers the ingestion path,
  the isolation of tenants in a shared vector store, the authorisation filter applied at
  retrieval time rather than at ingestion time, and the treatment of retrieved content as
  untrusted input.
- **Evaluation is reproducible.** The evaluation and red teaming checklist requires a
  versioned dataset, a defined baseline, and recorded results, so that a regression in
  security behaviour is detectable rather than anecdotal.

## Related Domains

- [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md) —
  the build pipeline, model artefact integrity and dependency risk.
- [05 · API & Web Services Security](../05-api-web-services-security/index.md) — the
  traditional API controls that remain applicable to model invocation endpoints.
- [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) — training data
  and prompt content that contain personal data.
- [15 · Incident Response](../15-incident-response/index.md) — AI-specific incident
  scenarios and detection.
