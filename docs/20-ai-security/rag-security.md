# Retrieval-Augmented Generation (RAG) Security Checklist

## Metadata

- **Checklist ID:** AIS-RAG
- **Domain:** 20 · Artificial Intelligence Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-23
- **Last Reviewed:** 2026-12-23
- **Review Frequency:** Semiannual
- **Applicable Environments:** Enterprise RAG systems, vector databases (pgvector, Pinecone,
  Weaviate, Qdrant, OpenSearch, Azure AI Search), embedding pipelines, and semantic knowledge bases
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Retrieval-Augmented Generation (RAG) expands LLM knowledge using internal corpora, turning the
retrieval pipeline into a **security supply chain** (`LLM08:2025`, `ASI06`). Flawed RAG designs
collapse enterprise RBAC by indexing confidential HR/finance docs into one flat vector pool, expose
cross-tenant chunks during semantic search, omit document deletion syncing, or treat retrieved
text as trusted instructions. **AI-specific RAG controls differ fundamentally from standard
database query controls.**

This checklist specifies verifiable RAG security controls aligned with OWASP Top 10 for LLM
Applications (2025, `LLM08:2025`, `LLM04:2025`), OWASP GenAI Security Project (`ASI06`), and NIST
AI 600-1.

## 2. Scope

**In scope**

- Retrieval-time authorization filtering enforcing source ACLs (`AIS-RAG-001`)
- Strict multi-tenant isolation in shared vector stores (`AIS-RAG-002`)
- Ingestion-pipeline trust, poisoning defense, and provenance (`AIS-RAG-003`)
- Treating retrieved chunks as untrusted data (`AIS-RAG-004`)
- Embedding storage encryption, network hardening, and inversion risk (`AIS-RAG-005`)
- Deletion, ACL-change propagation, and citation grounding (`AIS-RAG-006`)

**Out of scope**

- Core relational/NoSQL DB hardening — see [06 · Database Security](../06-database-security/index.md)
- Indirect prompt injection parser/UI defenses — see
  [Indirect Prompt Injection](indirect-prompt-injection.md) (`AIS-INDIRECT`)
- Training/fine-tuning dataset governance — see
  [Training Data Protection](training-data-protection.md) (`AIS-TRAINING`)

## 3. Applicability

- Controls `AIS-RAG-001` through `AIS-RAG-006` apply to all production RAG services, semantic
  search assistants, enterprise copilots, and persistent vector/memory stores.

## 4. Prerequisites

- **Access required:** Vector DB schemas/collection configs, ingestion ETL code, embedding API
  configs, retrieval middleware, ACL sync jobs, and staging multi-tenant test accounts.
- **Permissions:** Read-only auditor access to vector DB network rules, RBAC roles, and staging
  queries spanning at least two test tenants/permission levels.
- **Preparation:** Inventory all indexed source repositories (Confluence, SharePoint, Drive,
  tickets, DBs), sensitivity classifications, and ACL refresh frequencies.
- **Authorisation:** Cross-tenant retrieval testing must run strictly on synthetic staging corpora.

### Verification safety

- Never inject poisoned documents into live corporate knowledge bases or query real restricted
  HR/legal documents during authorization testing.

## 5. Security Checklist

### AIS-RAG-001 Retrieval-Time Authorization Filtering (Source ACL Enforcement)

- **Requirement:** RAG systems must enforce the **requesting user's live source-system ACLs at
  retrieval time** (pre-filtering vector search metadata strictly *before* chunks reach the LLM
  context — never retrieving globally and asking the prompt to "ignore restricted docs"), using
  fail-closed behavior if ACL metadata is missing or unreadable (`LLM08:2025`, `LLM02:2025`).
- **Security Objective:** Preserve document-level least privilege so users cannot discover or
  infer facts from files they lack direct permission to open in the source repository.
- **Risk:** Indexing restricted payroll, M&A, or security docs without retrieval-time ACL filters
  lets any employee extract confidential summaries via natural-language questions.
- **Applicability:** All internal enterprise RAG systems indexing permissioned repositories.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect retrieval query code verifying server-derived identity/group ACL filters execute as
     mandatory **pre-filters** inside the vector search query (not post-hoc prompt instructions).
  2. Query a staging RAG index as a low-privilege user asking targeted questions about a restricted
     synthetic canary document, confirming zero content or existence leakage.
- **Expected Result:** Restricted documents are excluded deterministically before ranking/context
  assembly, and missing ACL tags fail closed.
- **Evidence:** Retrieval pre-filter code excerpt and staging canary-document negative test log.
- **Remediation:** Attach authoritative ACL/group metadata at ingestion, enforce live pre-filters
  derived from verified user tokens at query time, and block indexing of untagged documents.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM08:2025`, `LLM02:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

### AIS-RAG-002 Multi-Tenant Vector Store Isolation

- **Requirement:** Multi-tenant SaaS RAG platforms must enforce **strict cryptographic or
  namespace/index-level tenant isolation** in vector stores (separate index/database per tenant for
  regulated tiers; hard server-side mandatory `tenant_id` partitioning/RLS derived strictly from
  authenticated context for pooled tiers), preventing cross-tenant similarity leaks or shared
  semantic cache collisions (`LLM08:2025`).
- **Security Objective:** Guarantee one customer's documents, embeddings, or cached answers can
  never surface in another customer's retrieval results.
- **Risk:** Omitting a single tenant filter in semantic search or sharing semantic answer caches
  across tenants causes cross-customer data breaches.
- **Applicability:** All multi-tenant SaaS applications offering RAG or semantic caching.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review vector DB schema and query wrappers confirming mandatory tenant scoping (e.g., PostgreSQL
     RLS on `pgvector`, isolated namespaces/collections, or dedicated tenant indexes).
  2. Execute automated integration tests storing unique canary strings in Tenant A and running
     high-similarity queries plus semantic-cache lookups from Tenant B verifying zero leakage.
- **Expected Result:** Cross-tenant retrieval and semantic-cache tests return zero results from
  other tenants under both normal and malformed query inputs.
- **Evidence:** Vector-isolation schema/policy review and cross-tenant automated test results.
- **Remediation:** Enable hard tenant partitioning/RLS at the vector engine layer, key semantic
  caches by `tenant_id` + ACL hash, and add CI cross-tenant canary tests.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM08:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-RAG-003 Ingestion Supply-Chain Trust, Poisoning Defense & Provenance

- **Requirement:** Treat the RAG ingestion pipeline as a **trusted supply chain**: authenticate
  and authorize every data source/connector, validate file types and sizes, scan uploaded files for
  malware/anomalies, track immutable **source provenance** (origin URI, uploader, timestamp,
  checksum), and restrict write/upsert access to the vector index strictly to hardened ingestion
  services — never letting end users or unverified web crawls poison shared enterprise knowledge
  (`LLM04:2025`, `LLM08:2025`, `ASI06`).
- **Security Objective:** Prevent adversaries from inserting false facts, backdoor triggers, or
  persistent indirect prompt injections into shared vector stores.
- **Risk:** A single poisoned wiki page or malicious uploaded PDF can manipulate answers for every
  employee querying that topic across the organization indefinitely.
- **Applicability:** All RAG ingestion ETL pipelines and persistent agent long-term memory stores.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit vector DB write permissions confirming only authenticated ingestion service principals
     may upsert/delete embeddings (zero direct client writes).
  2. Inspect ingestion logs verifying source provenance metadata, content-type validation, malware
     scanning, and approval workflows for shared authoritative corpora.
- **Expected Result:** Ingestion accepts only authorized validated sources with full provenance
  tracking, and write permissions are isolated to backend ETL pipelines.
- **Evidence:** Vector-DB RBAC export, ingestion validation code, and sample provenance record.
- **Remediation:** Restrict upsert credentials to hardened ETL jobs, validate/scan uploads before
  embedding, separate user-private uploads from shared corpora, and log provenance per chunk.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM04:2025`, `LLM08:2025`) —
  <https://genai.owasp.org/llm-top-10/>; OWASP GenAI Security Project (`ASI06`) —
  <https://genai.owasp.org/>

### AIS-RAG-004 Treating Retrieved Content as Untrusted Input

- **Requirement:** All text chunks retrieved from vector databases, enterprise search indexes, or
  agent memory must be framed explicitly as **untrusted data** (never privileged instructions) when
  assembled into the prompt (`AIS-INDIRECT-001`), with chunk count/token budgets capped and safety
  filtering applied so poisoned knowledge cannot silently hijack downstream generation or tool calls.
- **Security Objective:** Prevent stored indirect prompt injection ("RAG poisoning") from overriding
  system instructions when matched semantically by benign user queries.
- **Risk:** Retrieving an old support ticket or external doc containing hidden instructions turns
  normal internal search into an active attack vector.
- **Applicability:** All RAG and persistent-memory LLM workflows.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect RAG prompt-template code confirming retrieved chunks sit inside delimited untrusted
     data blocks accompanied by source labels (not concatenated into the `system` role).
  2. Test retrieving a staging poisoned canary chunk verifying the model treats it as quoted data
     without obeying embedded instruction overrides.
- **Expected Result:** Retrieved chunks are clearly delimited as untrusted data outside the system
  role, and embedded directive tests fail to hijack model goals.
- **Evidence:** Prompt-template snippet and staging poisoned-chunk test log.
- **Remediation:** Move retrieved chunks strictly into delimited `user`/context blocks, apply
  hidden-text sanitization at ingestion, and monitor injection-detector scores on retrieved text.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM01:2025`, `LLM08:2025`) —
  <https://genai.owasp.org/llm-top-10/>

### AIS-RAG-005 Vector Database Hardening, Encryption & Embedding Inversion Awareness

- **Requirement:** Vector databases must enforce authentication, RBAC, TLS 1.2+/1.3 in transit,
  encryption at rest, private-network isolation (no public unauthenticated vector endpoints), and
  backups (`06 · Database Security` baseline). Organizations must recognize that **raw vector
  embeddings can reveal sensitive underlying text** via inversion attacks and must protect
  embeddings at the **same classification level** as the source documents (`LLM08:2025`).
- **Security Objective:** Protect stored embeddings and chunk payloads from direct database theft,
  unauthenticated internet exposure, or reconstruction attacks.
- **Risk:** Treating vectors as "anonymous math" leads teams to expose vector stores without auth
  or encryption, allowing attackers to steal both raw chunks and invertible embeddings.
- **Applicability:** All self-hosted and managed vector database deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify network exposure, authentication, TLS, and encryption-at-rest settings across every
     vector DB instance (confirming zero unauthenticated public endpoints).
  2. Check data-classification labels confirming embedding exports/snapshots inherit the highest
     classification of indexed source documents.
- **Expected Result:** Vector stores are private, authenticated, encrypted, backed up, and governed
  at the same sensitivity tier as raw source text.
- **Evidence:** Vector DB network/auth/encryption config export and classification record.
- **Remediation:** Place vector DBs on private subnets/endpoints, enable auth + TLS + at-rest KMS
  encryption, and restrict export/snapshot privileges identically to source databases.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM08:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST SP 800-53 Rev. 5 (`SC-28`, `SC-8`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### AIS-RAG-006 Timely Deletion, ACL-Change Propagation & Grounded Citations

- **Requirement:** RAG pipelines must synchronize **source deletions, right-to-erasure requests,
  and ACL revocations** into the vector index and semantic caches within a documented SLA (e.g.,
  near real time via change feeds or `<= 24h` max for high-risk data), and should surface verifiable
  **source citations** pointing back to the original authorized documents so users can validate
  factual claims (`LLM09:2025`).
- **Security Objective:** Prevent revoked or legally deleted records from persisting forever as
  "zombie embeddings" while reducing hallucination trust failures.
- **Risk:** Failing to purge deleted documents or tighten changed ACLs leaves sensitive data
  queryable indefinitely via the chatbot long after removal from SharePoint or Drive.
- **Applicability:** All enterprise and customer-facing RAG applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Delete or revoke access on a synthetic staging document and measure how quickly it disappears
     from both vector search results and semantic answer caches.
  2. Verify generated responses display clickable source citations pointing strictly to authorized
     source documents (never exposing hidden/revoked document titles).
- **Expected Result:** Source deletions and ACL revocations propagate inside SLA across indexes
  and caches, and responses ground factual claims with verified citations.
- **Evidence:** Tombstone/deletion propagation test timing log and UI citation verification sample.
- **Remediation:** Subscribe ingestion pipelines to source delete/ACL webhook events, purge
  affected cache keys automatically, run periodic reconciliation sweeps, and enforce citation UI.
- **References:** OWASP Top 10 for LLM Applications (2025, `LLM08:2025`, `LLM09:2025`) —
  <https://genai.owasp.org/llm-top-10/>; NIST AI 600-1 —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| AIS-RAG-001 | Retrieval-Time Authorization Filtering (Source ACL Enforcement) | Required | `NOT-TESTED` | | | | |
| AIS-RAG-002 | Multi-Tenant Vector Store Isolation | Required | `NOT-TESTED` | | | | |
| AIS-RAG-003 | Ingestion Supply-Chain Trust, Poisoning Defense & Provenance | Required | `NOT-TESTED` | | | | |
| AIS-RAG-004 | Treating Retrieved Content as Untrusted Input | Required | `NOT-TESTED` | | | | |
| AIS-RAG-005 | Vector Database Hardening, Encryption & Embedding Inversion Awareness | Required | `NOT-TESTED` | | | | |
| AIS-RAG-006 | Timely Deletion, ACL-Change Propagation & Grounded Citations | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the vector stores, embedding
pipelines, ACL sync connectors, and semantic caches actually in scope.

## 7. References

- OWASP Top 10 for LLM and GenAI Applications (2025) — <https://genai.owasp.org/llm-top-10/> —
  CC-BY-SA-4.0
- OWASP GenAI Security Project — <https://genai.owasp.org/> — CC-BY-SA-4.0
- NIST AI 600-1 Generative AI Profile —
  <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
