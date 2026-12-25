# Model Supply Chain Security Checklist

## Metadata

- **Checklist ID:** AIS-SUPPLY
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Foundation models, open-weight checkpoints, LoRA adapters, ML
  serialization formats, AI/LLM frameworks, inference containers, and AI-BOM pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

AI supply chains introduce risks that extend beyond conventional software dependencies (`LLM03:2025`,
`ASI04`): unsafe **pickle** model files executing arbitrary Python on load, silently swapped model
hub checkpoints, compromised third-party fine-tunes containing backdoors, vulnerable inference
servers (`vLLM`, `Ray`, `PyTorch`), and unverified LoRA adapters or prompt packages.

This checklist specifies verifiable model supply-chain controls aligned with OWASP Top 10 for LLM
Applications (2025, `LLM03:2025`), OWASP GenAI Security Project (AI-BOM / `ASI04`), NIST SP
800-218A, and NIST SP 800-161.

## 2. Scope

**In scope**

- Safe model serialization formats and banning unsafe pickle loads (`AIS-SUPPLY-001`)
- Cryptographic signing, hash pinning, and provenance verification (`AIS-SUPPLY-002`)
- AI Bill of Materials (AI-BOM) covering models, data, and frameworks (`AIS-SUPPLY-003`)
- Model hub vetting, private mirroring, and third-party risk review (`AIS-SUPPLY-004`)
- Vulnerability patching of ML/inference runtimes and frameworks (`AIS-SUPPLY-005`)
- Integrity verification of LoRA adapters, prompt templates, and guardrails (`AIS-SUPPLY-006`)

**Out of scope**

- General CI/CD, SBOM, and SLSA build pipelines — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- Training dataset curation and poisoning — see
  [Training Data Protection](training-data-protection.md) (`AIS-TRAINING`)
- Runtime MCP server permissions — see
  [Tool and Function Calling Security](tool-and-function-calling-security.md) (`AIS-TOOLS`)

## 3. Applicability

- Controls `AIS-SUPPLY-001` through `AIS-SUPPLY-006` apply to all organizations downloading,
  mirroring, fine-tuning, hosting, or shipping open-weight or third-party AI models.

## 4. Prerequisites

- **Access required:** Model registry/hub mirror configs, AI-BOM exports, inference Dockerfiles,
  model-loading code, CI artifact-signing configs, and SCA scan reports.
- **Permissions:** Read-only auditor access to ML artifact repositories, container registries, and
  deployment manifests.
- **Preparation:** Inventory all loaded model formats (`.safetensors`, `.gguf`, `.onnx`, `.pt`/
  `.bin`/`.pkl`), upstream registries, adapters, and inference serving dependencies.
- **Authorisation:** Passive artifact, config, and code inspection requires owner approval.

### Verification safety

- Never deserialize untrusted `.pkl`/`.pt` files outside a throwaway sandboxed scanner during
  audits; use static bytecode scanners (`picklescan` / `modelscan`) instead.

## 5. Security Checklist

### AIS-SUPPLY-001 Safe Model Serialization Formats & Banning Unsafe Pickle Loads

- **Requirement:** Production AI pipelines must use **non-executable tensor formats** — primarily
  **`safetensors`**, verified `ONNX`, or validated `GGUF` — and **prohibit loading untrusted Python
  `pickle`-based artifacts** (`.pkl`, legacy `.pt`/`.pth`/`.bin` without `weights_only=True`,
  unsafe `joblib`/`cloudpickle` loads) or setting `trust_remote_code=True` on external model hubs
  (`LLM03:2025`).
- **Security Objective:** Prevent arbitrary remote code execution (RCE) disguised inside downloaded
  model weights or custom hub loader scripts.
- **Risk:** Python `pickle` executes embedded opcodes immediately on load, and `trust_remote_code=True`
  executes arbitrary upstream Python code inside GPU clusters holding cloud credentials.
- **Applicability:** All Python/ML model loading, evaluation, and inference pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan codebases for `torch.load` without `weights_only=True`, `pickle.load`, `joblib.load`,
     and `trust_remote_code=True` — flagging unapproved exceptions.
  2. Inspect model registries verifying production checkpoints ship in `safetensors` / `ONNX` /
     `GGUF` and scan any legacy files statically using model-malware scanners without loading them.
- **Expected Result:** Production loaders reject unsafe pickle execution and `trust_remote_code`,
  preferring verified safe serialization formats.
- **Evidence:** Static code scan report and model-format inventory table.
- **Remediation:** Convert checkpoints to `safetensors`, enforce `weights_only=True` where PyTorch
  files remain temporarily, disable `trust_remote_code`, and block `.pkl` in CI ingestion gates.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM03:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST SP 800-218A —
  <https://csrc.nist.gov/pubs/sp/800/218/a/final>

### AIS-SUPPLY-002 Cryptographic Model Signing, Hash Pinning & Provenance Verification

- **Requirement:** Every model artifact, checkpoint, and adapter promoted to production must be
  **pinned to an immutable commit/digest** (never floating `main` or `latest` tags), verified by
  cryptographic **SHA-256 digest and signature** (e.g., Sigstore/Cosign or KMS-signed model
  manifests) at **both** mirror ingestion and runtime load (`LLM03:2025`, `NIST SP 800-218A`).
- **Security Objective:** Detect upstream checkpoint tampering, silent vendor substitutions, or
  compromised mirror artifacts before inference execution.
- **Risk:** Pulling floating `latest` weights lets an upstream account takeover silently swap a
  backdoored checkpoint directly into production on the next pod restart.
- **Applicability:** All self-hosted and locally packaged AI/ML models and adapters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review deployment manifests and download scripts confirming immutable commit SHA / digest pins
     (zero mutable `:latest` or `main` references).
  2. Confirm CI signs promoted artifacts and runtime startup verifies digest/signature mismatch
     causes fail-closed abort rather than warning-only continue.
- **Expected Result:** Production deployments pin exact immutable digests verified cryptographically
  prior to serving traffic.
- **Evidence:** Deployment manifest excerpt, signing verification log, and negative tamper test.
- **Remediation:** Pin exact Hugging Face/registry revision SHAs, sign vetted artifacts internally
  (e.g., Sigstore), and enforce fail-closed digest verification in serving init containers.
- **References:** NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final>;
  Sigstore Documentation — <https://docs.sigstore.dev/>

### AIS-SUPPLY-003 AI Bill of Materials (AI-BOM) & Model Card Governance

- **Requirement:** Organizations must maintain a machine-readable **AI Bill of Materials (AI-BOM)**
  (e.g., CycloneDX ML-BOM / SPDX AI profile) alongside human-readable **model cards** documenting
  base model origin, version/digest, license terms, intended use, known limitations, training-data
  lineage reference, fine-tuning adapters, guardrail layers, and runtime software dependencies
  (`LLM03:2025`, `NIST AI 600-1`).
- **Security Objective:** Enable rapid vulnerability impact triage and compliance verification
  when a foundation model, license, dataset, or ML library suffers a security disclosure.
- **Risk:** Without an AI-BOM, teams cannot quickly answer which deployed products inherit a
  compromised base model, banned license, or vulnerable tokenizer/runtime library.
- **Applicability:** All production AI systems (both proprietary builds and vendor integrations).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify CI generates or updates an AI-BOM/model card per production release referencing exact
     base model digest, dataset ID, license, and ML dependency versions.
  2. Confirm the inventory can query affected deployments rapidly by base model ID or framework CVE.
- **Expected Result:** Current AI-BOMs and model cards exist for production AI systems covering
  models, datasets, licenses, and runtime dependencies.
- **Evidence:** Sample CycloneDX ML-BOM / SPDX AI artifact and published model card.
- **Remediation:** Extend existing SBOM generation (`09-devsecops-security`) with ML-BOM fields
  capturing base model provenance, adapters, and evaluation references.
- **References:** OWASP GenAI Security Project — <https://genai.owasp.org/>; CycloneDX
  Specification — <https://cyclonedx.org/specification/overview/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-SUPPLY-004 External Model Hub Vetting & Private Internal Mirroring

- **Requirement:** Production builds and GPU clusters must **never pull models directly from
  public third-party hubs** at runtime; all approved open-weight models must pass source/license/
  security vetting (checking publisher authenticity, typosquatting, malware scan, and license) and
  be promoted into a **private, access-controlled internal artifact mirror** before deployment.
- **Security Objective:** Eliminate runtime availability dependency on external hubs, prevent
  typosquatted malicious model downloads, and create a single enforced approval checkpoint.
- **Risk:** Attackers publish typosquatted popular model repos carrying malicious code; direct
  runtime hub pulls bypass scanning and expose clusters to silent upstream tampering.
- **Applicability:** All organizations consuming open-weight models or public datasets.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify egress rules block production inference pods from reaching public model hubs directly.
  2. Inspect internal model-registry promotion workflows verifying publisher verification, malware
     scanning (`modelscan`), and license review precede mirror approval.
- **Expected Result:** Production runtimes fetch exclusively from vetted private mirrors containing
  approved, scanned, license-cleared artifacts.
- **Evidence:** Egress policy export and model-promotion approval ticket sample.
- **Remediation:** Mirror approved models into private encrypted object storage/artifact registries,
  block runtime public-hub egress, and gate ingestion through automated scanning + review.
- **References:** NIST SP 800-161 — <https://csrc.nist.gov/pubs/sp/800/161/final>; OWASP Top 10
  for LLM Applications (2025, `LLM03:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-SUPPLY-005 ML Framework, Tokenizer & Inference-Engine Vulnerability Management

- **Requirement:** Inference engines (`vLLM`, `TGI`, `Triton`, `Ray`, `Ollama`), orchestration
  frameworks (`LangChain`, `LlamaIndex`, MCP SDKs), tokenizers, and GPU CUDA/driver stacks must be
  tracked in **SCA/container scans** and patched against documented exploitability-prioritized SLAs
  — remediating critical RCE, deserialization, and SSRF CVEs promptly before runtime exposure.
- **Security Objective:** Close traditional software vulnerabilities in rapidly moving AI/ML
  infrastructure stacks that frequently expose RCE and privilege-escalation flaws.
- **Risk:** AI orchestration and serving frameworks experience rapid vulnerability churn; unpatched
  serving containers expose underlying GPU nodes and cloud IAM roles immediately.
- **Applicability:** All self-hosted inference, training, and orchestration deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review SCA and container-image scan reports covering inference servers, Python packages, and
     orchestration SDKs, verifying active remediation tracking inside SLA thresholds.
  2. Check for unauthenticated/vulnerable Ray/Jupyter/serving components exposed across clusters.
- **Expected Result:** ML runtimes and orchestration libraries are continuously scanned and kept
  within supported patched versions inside documented SLAs.
- **Evidence:** Recent container/SCA scan export for AI serving images and patch SLA report.
- **Remediation:** Upgrade vulnerable ML frameworks/base images, enable automated dependency PRs,
  and enforce blocking CI gates on critical known-exploited CVEs.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM03:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST SP 800-218 v1.1 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### AIS-SUPPLY-006 Integrity Control of LoRA Adapters, System Prompts & Guardrail Configs

- **Requirement:** Fine-tuning **adapters (LoRA/PEFT)**, production **system prompts**, guardrail
  policy files, and evaluation rubrics must be treated as **production security code** — stored in
  version control with protected branches, mandatory peer review, change logs, cryptographic pins,
  and automated regression evaluation (`AIS-PROMPT-006`) prior to deployment rather than edited live
  inside unsecured UIs or mutable buckets.
- **Security Objective:** Prevent unauthorized tampering with behavioral layers that govern model
  safety, tone, and authorization boundaries just as strongly as base model weights.
- **Risk:** Unreviewed edits to a shared system prompt or LoRA adapter can silently strip safety
  refusals or introduce hidden backdoor behaviors without modifying a single line of app code.
- **Applicability:** All production LLM apps using configurable prompts, adapters, or guardrails.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify production prompts, guardrail rules, and adapter manifests reside in branch-protected
     Git repos requiring PR review and CI eval passage before release.
  2. Confirm direct live edits in admin dashboards are disabled or restricted strictly to break-
     glass emergency workflows with immutable audit trails.
- **Expected Result:** Prompts, adapters, and guardrails undergo version-controlled PR review,
  automated regression eval, and signed immutable promotion.
- **Evidence:** Repository branch-protection config and recent prompt/adapter PR history.
- **Remediation:** Migrate live dashboard prompts/configs into GitOps repositories, require two-
  party review for guardrail edits, and pin adapter hashes in deployment specs.
- **References:** NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final>;
  OWASP GenAI Security Project (`ASI04`) — <https://genai.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-SUPPLY-001 | Safe Model Serialization Formats & Banning Unsafe Pickle Loads | Required | `NOT-TESTED` | | | | |
| AIS-SUPPLY-002 | Cryptographic Model Signing, Hash Pinning & Provenance Verification | Required | `NOT-TESTED` | | | | |
| AIS-SUPPLY-003 | AI Bill of Materials (AI-BOM) & Model Card Governance | Recommended | `NOT-TESTED` | | | | |
| AIS-SUPPLY-004 | External Model Hub Vetting & Private Internal Mirroring | Required | `NOT-TESTED` | | | | |
| AIS-SUPPLY-005 | ML Framework, Tokenizer & Inference-Engine Vulnerability Management | Required | `NOT-TESTED` | | | | |
| AIS-SUPPLY-006 | Integrity Control of LoRA Adapters, System Prompts & Guardrail Configs | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the model formats, mirrors,
AI-BOMs, ML frameworks, adapters, and prompt repos actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- OWASP GenAI Security Project — <https://genai.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-218A — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218 v1.1 — <https://csrc.nist.gov/pubs/sp/800/218/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-161 — <https://csrc.nist.gov/pubs/sp/800/161/final> — US-GOV-PUBLIC-DOMAIN
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- CycloneDX Specification — <https://cyclonedx.org/specification/overview/> — Apache-2.0
- Sigstore Documentation — <https://docs.sigstore.dev/> — Apache-2.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
