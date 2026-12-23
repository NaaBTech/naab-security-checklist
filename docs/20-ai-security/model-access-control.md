# Model Access Control Checklist

## Metadata

- **Checklist ID:** AIS-ACCESS
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Self-hosted model serving engines (vLLM, TGI, Triton, Ollama),
  managed cloud AI endpoints, model weight registries, fine-tuning APIs, and AI gateways
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Model endpoints, weight repositories, and inference APIs hold expensive intellectual property,
fine-tuned proprietary knowledge, and compute budgets. Exposing unauthenticated local inference
servers (`Ollama`, `vLLM`) to networks, sharing one static provider API key across all teams, or
leaving model weight buckets world-readable invites model theft, unauthorized fine-tuning, and
data-exposure breaches.

This checklist specifies verifiable access control requirements for AI models, inference APIs,
and weight storage aligned with NIST SP 800-53 Rev. 5 (`AC-3`, `AC-6`, `IA-2`, `SC-8`), MITRE
ATLAS (model theft/access), and NIST AI RMF 1.0 (under revision).

## 2. Scope

**In scope**

- Strong authentication and zero unauthenticated model endpoints (`AIS-ACCESS-001`)
- RBAC separation across inference, fine-tuning, admin, and weight access (`AIS-ACCESS-002`)
- Network isolation and private connectivity for model servers (`AIS-ACCESS-003`)
- Protection and access control of proprietary model weights (`AIS-ACCESS-004`)
- Centralized AI gateway key brokering, rotation, and revocation (`AIS-ACCESS-005`)
- Access governance for commercial/third-party AI SaaS providers (`AIS-ACCESS-006`)

**Out of scope**

- Rate limiting, quotas, and extraction throttling — see
  [AI Abuse and Resource Consumption](ai-abuse-and-resource-consumption.md) (`AIS-ABUSE`)
- Core enterprise SSO/MFA/PAM infrastructure — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Model artifact signing and supply-chain verification — see
  [Model Supply Chain Security](model-supply-chain-security.md) (`AIS-SUPPLY`)

## 3. Applicability

- Controls `AIS-ACCESS-001`, `AIS-ACCESS-002`, `AIS-ACCESS-005`, and `AIS-ACCESS-006` apply to
  all organizations consuming hosted or self-hosted AI models.
- Controls `AIS-ACCESS-003` and `AIS-ACCESS-004` apply specifically to self-hosted inference
  engines, private fine-tuning clusters, and proprietary model weights.

## 4. Prerequisites

- **Access required:** AI gateway/proxy configs, cloud IAM policies for AI services, model
  registry ACLs, inference-server network/bind configs, and vendor API-key inventories.
- **Permissions:** Read-only auditor access to IAM roles, VPC/NSG rules, and key-rotation logs.
- **Preparation:** List every inference server, cloud model endpoint, model storage bucket, and
  SaaS AI workspace across dev, staging, and production.
- **Authorisation:** Passive config review and non-intrusive unauthenticated probe verification
  require written owner approval.

### Verification safety

- Never attempt to download production proprietary model weights or revoke active production
  provider keys during an audit.

## 5. Security Checklist

### AIS-ACCESS-001 Mandatory Authentication on All Model Inference & Admin Endpoints

- **Requirement:** Every model-serving endpoint, inference API, embedding server, and AI
  management UI — including internal/developer engines (`vLLM`, `TGI`, `Triton`, `Ollama`,
  notebook servers) — must require **strong authentication** (OIDC/mTLS/scoped gateway tokens),
  prohibiting unauthenticated inference, metrics, or admin ports anywhere beyond loopback.
- **Security Objective:** Prevent unauthorized internal or external actors from abusing GPU
  compute, querying private fine-tuned models, or tampering with live serving parameters.
- **Risk:** Thousands of self-hosted LLM servers are exposed unauthenticated by default, allowing
  immediate compute theft, unauthorized model extraction, or arbitrary model unloading.
- **Applicability:** All production, staging, and shared internal model endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan internal/external attack surfaces and Kubernetes/cloud configs for exposed model-serving
     ports (`11434`, `8000`, `8001`, `8080`, `8888`) lacking gateway auth.
  2. Issue an unauthenticated request against each production/staging inference and admin endpoint
     confirming immediate `401`/`403` rejection.
- **Expected Result:** Zero unauthenticated inference, embedding, or management endpoints exist on
  shared or external networks.
- **Evidence:** Endpoint inventory with unauthenticated probe status codes and gateway config.
- **Remediation:** Bind raw model servers strictly to localhost/private pod networks behind an
  authenticating AI gateway or mTLS sidecar enforcing OIDC/scoped credentials.
- **References:** NIST SP 800-53 Rev. 5 (`AC-3`, `IA-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; MITRE ATLAS — <https://atlas.mitre.org/>

### AIS-ACCESS-002 Least-Privilege RBAC Separating Inference, Fine-Tuning & Administration

- **Requirement:** IAM and AI-platform RBAC must strictly separate **read-only inference callers**,
  **dataset/RAG curators**, **fine-tuning/training engineers**, **model publishers/approvers**,
  and **platform administrators** — prohibiting inference apps from modifying model weights,
  re-training checkpoints, reading unrelated tenants' fine-tuning datasets, or altering guardrails.
- **Security Objective:** Contain compromise of an inference client or app server so attackers
  cannot poison models, exfiltrate training corpora, or disable safety policies.
- **Risk:** Granting broad cloud AI admin roles to serving apps turns a single app bug into full
  model-registry overwrite and training-data theft.
- **Applicability:** All enterprise cloud AI platforms, self-hosted ML platforms, and AI gateways.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit IAM policies/roles attached to inference service accounts verifying absence of
     fine-tuning, model-upload, dataset-read, and guardrail-edit permissions.
  2. Confirm publishing/promoting a new model version to production requires distinct reviewer/
     deployer privileges and change approval.
- **Expected Result:** Distinct least-privilege roles separate runtime inference, training,
  publishing, and platform administration cleanly.
- **Evidence:** IAM/RBAC role-permission matrix for AI service and human accounts.
- **Remediation:** Split monolithic AI roles into task-scoped IAM policies, remove write/admin
  rights from inference tokens, and enforce separation of duties for model promotion.
- **References:** NIST SP 800-53 Rev. 5 (`AC-6`, `AC-5`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST AI RMF 1.0 (under revision) —
  <https://www.nist.gov/itl/ai-risk-management-framework>

### AIS-ACCESS-003 Private Network Isolation & TLS Encryption for Model Serving

- **Requirement:** Internal model-serving engines, GPU clusters, training nodes, and vector
  databases must sit inside **private, segmented network zones** (VPC private endpoints / private
  link / mesh-isolated namespaces) unreachable from the public internet or general user LANs,
  encrypting all inference and training-control traffic in transit with TLS 1.2+/1.3 or mTLS.
- **Security Objective:** Block direct network reachability to model-serving stacks (reducing
  exposure to framework RCE/deserialization CVEs) and prevent eavesdropping on prompts/outputs.
- **Risk:** Rapidly evolving ML serving frameworks carry frequent critical vulnerabilities; exposing
  them over plaintext HTTP or public IPs invites immediate cluster compromise and prompt sniffing.
- **Applicability:** Self-hosted LLM inference clusters, private cloud AI endpoints, and training
  infrastructure.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review cloud VPC/firewall/Kubernetes NetworkPolicy configs confirming model servers lack
     public IPs and accept ingress solely from authorized AI gateway/app subnets.
  2. Verify TLS 1.2+/1.3 (or mTLS) is enforced end-to-end across gateway-to-model and client-to-
     gateway links.
- **Expected Result:** Model infrastructure is privately segmented, unreachable externally, and
  fully encrypted in transit.
- **Evidence:** NetworkPolicy/security-group export and TLS listener verification output.
- **Remediation:** Enable PrivateLink/Private Endpoints on managed AI services, restrict self-
  hosted pods via default-deny NetworkPolicies, and terminate mTLS/TLS at every hop.
- **References:** NIST SP 800-53 Rev. 5 (`SC-7`, `SC-8`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### AIS-ACCESS-004 Model Weight, Adapter & Checkpoint Storage Protection

- **Requirement:** Proprietary model weights, LoRA adapters, system prompts, and training
  checkpoints must reside in **private, encrypted object stores or artifact registries** (KMS-
  encrypted at rest, versioning/immutability enabled, zero anonymous read) with download access
  restricted strictly to authorized serving/training principals and **logged per read** to detect
  bulk weight exfiltration (`MITRE ATLAS` Exfiltration).
- **Security Objective:** Protect high-value intellectual property and prevent unauthorized
  modification or theft of fine-tuned models carrying embedded domain knowledge.
- **Risk:** Misconfigured public buckets or permissive read roles allow competitors or attackers
  to steal multi-million-dollar trained weights in minutes.
- **Applicability:** All organizations storing custom, fine-tuned, or licensed model weights.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect storage bucket/registry ACLs verifying public access is blocked, KMS encryption and
     versioning/immutability are active, and only named serving/training roles hold read access.
  2. Confirm object-level data-access logging is enabled with alerting on anomalous bulk downloads
     or access from unexpected identities/regions.
- **Expected Result:** Model artifacts are encrypted, non-public, version-protected, and audited
  at object-read granularity.
- **Evidence:** Bucket/registry ACL policy, KMS setting, and data-event logging config.
- **Remediation:** Block public access, apply KMS encryption and immutability locks, narrow read
  roles to serving node identities, and enable object-read SIEM alerting.
- **Remediation Note:** Treat fine-tuned LoRA adapters with the same confidentiality tier as base
  weights and training data.
- **References:** MITRE ATLAS — <https://atlas.mitre.org/>; NIST SP 800-53 Rev. 5 (`SC-28`,
  `AC-3`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### AIS-ACCESS-005 Centralized AI Gateway Key Brokering & Lifecycle Rotation

- **Requirement:** Organizations consuming external LLM APIs must broker upstream provider keys
  through a **centralized AI gateway / secret vault** issuing short-lived, app-scoped internal
  virtual keys — never distributing raw master provider API keys directly into developer laptops,
  client browsers, mobile apps, or shared repo `.env` files — with scheduled rotation and immediate
  revocation on staff departure or suspected leak.
- **Security Objective:** Maintain central revocation, usage attribution, and blast-radius
  isolation across all external AI API consumption.
- **Risk:** Raw provider keys embedded in apps or shared Slack channels lead to rapid billing
  exhaustion, unauthorized scraping, and zero per-app revocation granularity.
- **Applicability:** All teams and apps invoking commercial/external LLM APIs.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review secret stores and AI gateway configuration verifying upstream provider keys live solely
     inside the gateway/vault and apps authenticate using scoped virtual tokens or workload IAM.
  2. Run secret scans over client/mobile repos confirming zero provider keys (`sk-...`, etc.) exist
     client-side, and confirm documented rotation/revocation runbooks work cleanly.
- **Expected Result:** Master provider keys are centralized behind a gateway/vault with zero
  client-side exposure, per-app scoping, and tested rotation/revocation.
- **Evidence:** AI gateway auth config, secret-scan clean report, and rotation log sample.
- **Remediation:** Deploy an AI gateway issuing per-app scoped keys/budgets, rotate exposed raw
  provider keys immediately, and proxy all browser/mobile calls through authenticated backends.
- **References:** NIST SP 800-53 Rev. 5 (`IA-5`, `AC-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP Top 10 for LLM Applications (2025,
  `LLM10:2025`) — <https://genai.owasp.org/llm-top-10/>

### AIS-ACCESS-006 Enterprise SSO, Data-Use Opt-Out & Access Reviews for AI SaaS

- **Requirement:** Commercial AI SaaS workspaces (enterprise copilots, coding assistants, chat
  platforms) must integrate with **corporate SSO/SCIM + phishing-resistant MFA**, enforce contractual
  **zero-training / data-retention controls** blocking vendor reuse of corporate prompts/code for
  model training, disable unauthorized third-party connector plugins, and undergo **quarterly
  entitlement reviews**.
- **Security Objective:** Prevent unauthorized staff access, uncontrolled shadow accounts, and
  silent leakage of corporate IP into shared vendor foundation models.
- **Risk:** Individual free-tier AI accounts bypass DLP, retain confidential prompts indefinitely,
  and may feed proprietary data into future model training runs.
- **Applicability:** All enterprise SaaS AI productivity and engineering subscriptions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify enterprise AI tenants enforce SSO/MFA, SCIM offboarding, disabled external sharing/
     unapproved plugins, and documented zero-training/data-residency contract terms.
  2. Review the latest quarterly license/entitlement recertification removing inactive or departed
     users and verifying DLP/acceptable-use policy training coverage.
- **Expected Result:** Approved AI SaaS runs under enterprise SSO/SCIM with verified zero-training
  commitments, restricted plugins, and regular access reviews.
- **Evidence:** Admin SSO/training-opt-out config capture, contract clause ref, and review sign-off.
- **Remediation:** Migrate teams off personal accounts to SSO-backed enterprise tiers, execute
  zero-training DPAs, restrict plugin marketplaces, and block unapproved consumer AI via egress/CASB.
- **References:** NIST AI RMF 1.0 (under revision) —
  <https://www.nist.gov/itl/ai-risk-management-framework>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-ACCESS-001 | Mandatory Authentication on All Model Inference & Admin Endpoints | Required | `NOT-TESTED` | | | | |
| AIS-ACCESS-002 | Least-Privilege RBAC Separating Inference, Fine-Tuning & Administration | Required | `NOT-TESTED` | | | | |
| AIS-ACCESS-003 | Private Network Isolation & TLS Encryption for Model Serving | Required | `NOT-TESTED` | | | | |
| AIS-ACCESS-004 | Model Weight, Adapter & Checkpoint Storage Protection | Required | `NOT-TESTED` | | | | |
| AIS-ACCESS-005 | Centralized AI Gateway Key Brokering & Lifecycle Rotation | Required | `NOT-TESTED` | | | | |
| AIS-ACCESS-006 | Enterprise SSO, Data-Use Opt-Out & Access Reviews for AI SaaS | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the model endpoints, gateways,
weight buckets, IAM roles, and AI SaaS workspaces actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST AI RMF 1.0 (under revision) — <https://www.nist.gov/itl/ai-risk-management-framework> —
  US-GOV-PUBLIC-DOMAIN
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- MITRE ATLAS — <https://atlas.mitre.org/> — APACHE-2.0

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
