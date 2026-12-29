# Phase 0 — Discovery, Research and Architecture

> **Historical design record (research date 2026-11-12).** This document is the
> Phase 0 snapshot taken before the repository was initialised. It is retained
> as the design audit trail; statements in the present tense about the
> environment ("not yet initialised", "no Git remote") describe that starting
> point. The implementation that followed is recorded in `project-status.md`
> (maintained alongside this file, excluded from the built site), and the
> directory tree in §5 shows the as-designed structure: `owasp-masvs.csv` is now
> present (as is `owasp-llm-top10.csv`); only the two CIS mapping files
> remain planned, `cisco-catalyst-switching.md` was added to `docs/profiles/`
> during Phase 2, and `scripts/check-markdown.py` / `scripts/check-workflows.py`
> were added alongside the tree below.

**Project:** NaaB Security Checklist
**Repository:** `naab-security-checklist`
**Phase:** 0 — Discovery and Architecture
**Status:** Approved and implemented (Phases 0–3 authored; see banner above)
**Research date:** 2026-11-12
**Researcher:** OpenCode (automated source verification)

---

## 1. Environment Discovery

| Item | Finding |
|---|---|
| Workspace path | `<workspace>/naab-security-checklist` (local path intentionally not recorded) |
| Workspace state at start | Empty (no files, no directories) |
| Git | `git version 2.52.0.windows.1` — available; repository not yet initialized at research time (initialised and pushed during Phase 1) |
| Python | `Python 3.14.7` via launcher `py -3` (system `python` alias resolves to the Microsoft Store stub) |
| pip | `pip 26.2.1` — available and confirmed working |
| Node.js / npm | `node` and `npm` present (useful for `mkdocs` alternatives and markdown tooling) |
| Bun | `bun` present at `~\.bun\bin\bun.exe` |
| Network egress | Working. `https://` fetches to `owasp.org`, `nist.gov`, `rfc-editor.org`, `github.com` all succeeded |
| Python packages installed for this project | `markdown-it-py==4.3.0`, `PyYAML==6.0.3` (installed via `py -3 -m pip install`) |

### Environment constraints and how they are handled

1. **`python` is not directly on PATH** — only the `py` launcher resolves to a real interpreter.
   The project will therefore document and use `py -3 scripts/validate-checklists.py` on Windows,
   with `python3`/`python` as the documented command on Linux/macOS and in CI. The scripts themselves
   are interpreter-agnostic (Python 3.9+ syntax only).
2. **`PyYAML` is third-party and required** for the workflow/navigation checks; it is declared
   in `requirements-dev.txt`. The Markdown parser itself is dependency-free (standard library
   only): a small line-oriented Markdown scanner, not a regex over the whole document, so the
   core checklist validation runs without any third-party parser. (`markdown-it-py` was
   installed during research but is not used by the validator and is not a dependency.)
3. **At research time the repository was not a git repo yet.** `git init` plus an initial commit were part of
   Phase 1 (after approval), since the prompt asks for a GitHub-ready repository.

---

## 2. Source Research — Verified Findings

Every entry below was verified by fetching the publisher's own page or release API on
**2026-11-12**. Versions and dates are recorded exactly as published. Nothing here is
recalled from memory.

### 2.1 Critical correction: several commonly cited sources are superseded

The project brief names standards that are correct as *topics* but **no longer at the current
version**. Writing against the versions named in the brief would have produced a
repository that was wrong on the day it was published.

| Source | Version assumed by the brief | **Verified current version** | Evidence |
|---|---|---|---|
| OWASP Top 10 | 2021 | **OWASP Top 10:2025** | `top10.owasp.org` now redirects to `/2025/`; the 2025 list contains A01–A10 |
| OWASP ASVS | 4.x | **ASVS 5.0.0**, published 30 May 2025 | `asvs.owasp.org` — "The standard, ready to use: ASVS 5.0.0, Published 30 May 2025, Stable release" |
| OWASP WSTG | v4.x | **v4.2** is the canonical stable release (development toward 5.0) | `wstg.owasp.org` — "Stable (alias for current release; currently v4.2)" |
| OWASP MASVS | 1.x | **MASVS v2.1.0**, released 2024-01-18 | GitHub release API for `OWASP/masvs` → `tag_name: v2.1.0` |
| OWASP LLM Top 10 | 2023/24 | **OWASP Top 10 for LLM and GenAI Applications 2025** (LLM01:2025–LLM10:2025) | `genai.owasp.org/llm-top-10/` |
| OWASP API Security Top 10 | 2023 | **2023** confirmed current (2019 retained as legacy) | `api-security.owasp.org` navigation |
| IETF TLS 1.3 | RFC 8446 | **RFC 9846** (July 2026) now obsoletes RFC 8446 | `rfc-editor.org/info/rfc9846` — "This document obsoletes RFC 8446" |
| IETF TLS identity | RFC 6125 | **RFC 9525** (Nov 2023) obsoletes RFC 6125 | `rfc-editor.org/info/rfc9525` |
| NIST IR | SP 800-61 Rev. 2 | **SP 800-61 Rev. 3** (April 2025) | `csrc.nist.gov/pubs/sp/800/61/r3/final` — "Date Published: April 2025" |
| NIST SSDF | SP 800-218 (v1.0) | **SP 800-218, SSDF Version 1.1** (February 2022) | `csrc.nist.gov/pubs/sp/800/218/final` — title contains "Version 1.1" |
| NIST 800-53 | Rev. 5 (2020) | **Rev. 5, Release 5.2.0** (patch released 2025-08-27) | `csrc.nist.gov/pubs/sp/800/53/r5/upd1/final` — "Planning Note (08/27/2025)" |

> **Consequence:** every checklist that cites a TLS, incident-response, SSDF or 800-53
> requirement in this repository will cite the current version, with the version string in
> the reference line. The `references/` registry records each source's verification date
> so drift is detectable.

### 2.2 Verified source registry (seed set)

**OWASP**

| Source | Current version | Notes verified |
|---|---|---|
| OWASP Application Security Verification Standard | **5.0.0** (30 May 2025) | Stable. Ships PDF/DOCX/CSV/JSON/XML. Requirement IDs in the 5.0.0 CSV export are **V-prefixed** (`V1.1.1` … `V17.3.2`) — 17 chapters, 62 sections, **345 requirements**. New chapters vs. 4.x: **V17 WebRTC**; restructured chapters include V9 Self-contained Tokens and V17. |
| OWASP Top 10 | **2025** | A01 Broken Access Control · A02 Security Misconfiguration · A03 Software Supply Chain Failures · A04 Cryptographic Failures · A05 Injection · A06 Insecure Design · A07 Authentication Failures · A08 Software or Data Integrity Failures · A09 Security Logging and Alerting Failures · A10 Mishandling of Exceptional Conditions. Licensed CC BY 3.0. |
| OWASP API Security Top 10 | **2023** | API1 BOLA · API2 Broken Authentication · API3 Broken Object Property Level Authorization · API4 Unrestricted Resource Consumption · API5 BFLA · API6 Unrestricted Access to Sensitive Business Flows · API7 SSRF · API8 Security Misconfiguration · API9 Improper Inventory Management · API10 Unsafe Consumption of APIs. |
| OWASP Web Security Testing Guide | **v4.2** (canonical for citation) | IDs `WSTG-<category>-<number>`; versioned citation form `WSTG-v42-<category>-<number>`. Versioned links `https://wstg.owasp.org/v4.2/...` are the recommended citation target. Dev branch targets 5.0. |
| OWASP Mobile Application Security (MASVS) | **v2.1.0** (2024-01-18) | Categories: MASVS-STORAGE, MASVS-CRYPTO, MASVS-AUTH, MASVS-NETWORK, MASVS-PLATFORM, MASVS-CODE, MASVS-RESILIENCE, **MASVS-PRIVACY** (new in 2.1.0). Ships CycloneDX 1.6 SBOM export. MASTG/MASWE remain the testing-methodology companions. |
| OWASP Top 10 for LLM and GenAI Apps | **2025** | LLM01 Prompt Injection · LLM02 Sensitive Information Disclosure · LLM03 Supply Chain · LLM04 Data and Model Poisoning · LLM05 Improper Output Handling · LLM06 Excessive Agency · LLM07 System Prompt Leakage · LLM08 Vector and Embedding Weaknesses · LLM09 Misinformation · LLM10 Unbounded Consumption. |

**NIST**

| Publication | Version / date | Notes verified |
|---|---|---|
| NIST Cybersecurity Framework (CSF) | **2.0** | CSF 1.1 archived. Informative References + CSF 2.0 Tool + Community Profiles available. |
| NIST SP 800-53 | **Rev. 5, Release 5.2.0** (final 2020-09/12; patch 2025-08-27) | 20 control families including *Supply Chain Risk Management* and *PII Processing and Transparency*. OSCAL (JSON/XML/YAML) published. Release 5.2.0 changes: new SA-15(13), SA-24, SI-02(07); revision SI-07(12); discussion updates to SA-04/05/08/08(14), SI-02, SI-02(05). |
| NIST SP 800-61 | **Rev. 3** (April 2025) | Supersedes Rev. 2. **Material change:** Rev. 3 is now *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile* — the prescriptive 4-phase lifecycle of Rev. 2 is **no longer the current model**. This repository will not present the Rev. 2 lifecycle as current. |
| NIST SP 800-218 | **SSDF v1.1** (February 2022) | Supersedes CSWP 13 (SSDF v1.0). Practices PO/PW/PS/PP/RV families. Related: SP 800-218A. |
| NIST SP 800-207 | **Final, August 2020** | Zero Trust Architecture. Confirmed still the current ZTA publication. |
| NIST SP 800-52 | **Rev. 2** (August 2019) | TLS guidelines. **Currently under review** (Planning Note 05/07/2026, Crypto Publication Review Project) — the registry will mark this "under review". Requires TLS 1.2 w/ FIPS cipher suites; TLS 1.3 support required from 2024-01-01. |
| NIST AI RMF | **1.0** (2023-01-26) | **Under revision** as part of the White House AI Action Plan (verified on the AI RMF page, 2026). Companion: NIST-AI-600-1 GenAI Profile (2024-07-26). Concept note for a Critical Infrastructure Profile published 2026-04-07. |
| NIST SP 800-56A | **Rev. 3** (April 2018) | Referenced normatively by RFC 8725 for key-establishment validation. |

**CIS**

| Source | Version | Notes verified |
|---|---|---|
| CIS Controls (CIS Critical Security Controls) | **v8.1** | v8 and v7.1 retained for download; v8.1 claims backwards compatibility with prior versions. |
| CIS Benchmarks | Per-product, versioned | **Version numbers are product- and date-specific** (e.g. "CIS Apache HTTP Server Benchmark", "CIS PostgreSQL Benchmark"). Benchmarks are distributed to CIS SecureSuite members; the public catalogue does not expose per-benchmark version numbers. **Policy decision:** no CIS Benchmark version number will be asserted in this repository unless it was verified on the CIS site at authoring time; each citation records the benchmark name and the verification date. |

**IETF / RFC**

| RFC | Title | Status verified |
|---|---|---|
| **RFC 9846** | TLS 1.3 (July 2026) | **Current.** Obsoletes RFC 8446, RFC 5246 (TLS 1.2), RFC 5077, RFC 6961, RFC 7627, RFC 8422; updates RFC 5705, RFC 6066. Adds: forbids KeyShare reuse, forbids negotiating TLS 1.0/1.1 (per RFC 8996), mandates key update before exceeding usage limits, limits KeyUpdate count, `general_error` alert. Removes the RSA-PSS requirement (now RFC 9963). |
| RFC 8996 | Deprecating TLS 1.0 and TLS 1.1 | The deprecation basis now referenced by RFC 9846. |
| RFC 9525 | Service Identity in TLS (Nov 2023) | Obsoletes RFC 6125. DNS-ID only via `subjectAltName` `dNSName`; Common Name MUST NOT be used for service identity; wildcard constrained to the complete left-most label. |
| RFC 9700 | **BCP 240 — OAuth 2.0 Security BCP** (Jan 2025) | Current OAuth security BCP. Requires exact redirect-URI string matching; PKCE mandatory for public clients and required to be *supported* by AS; forbids the ROPC grant; requires sender-constrained tokens (mTLS RFC 8705 or DPoP RFC 9449) or refresh-token rotation; requires `iss` (RFC 9207) for mix-up defence; forbids open redirectors; forbids `http` redirect URIs except native loopback. |
| RFC 8725 | **BCP 225 — JWT Best Current Practices** (Feb 2020) | Algorithm allow-listing, validate `iss`/`sub`/`aud`, do not trust `jku`/`x5u`/`kid` without validation (SSRF/injection), explicit `typ` typing, mutually exclusive validation rule sets, no compression before encryption, UTF-8 only. |
| RFC 8446 | TLS 1.3 (Aug 2018) | **Obsolete** — retained for historical context only. |

### 2.3 Authoritative local artefact acquired

The **OWASP ASVS 5.0.0 machine-readable export** was downloaded and cached:

```text
https://github.com/OWASP/ASVS/releases/download/latest/OWASP_Application_Security_Verification_Standard_5.0.0_en.csv
```

Verified contents: 345 requirements across 17 chapters / 62 sections. Structure confirmed:

```text
V1  Encoding and Sanitization (30)      V10 OAuth and OIDC (36)
V2  Validation and Business Logic (13)   V11 Cryptography (24)
V3  Web Frontend Security (31)           V12 Secure Communication (12)
V4  API and Web Service (16)             V13 Configuration (21)
V5  File Handling (13)                   V14 Data Protection (13)
V6  Authentication (47)                  V15 Secure Coding and Architecture (21)
V7  Session Management (19)              V16 Security Logging and Error Handling (17)
V8  Authorization (13)                   V17 WebRTC (12)
V9  Self-contained Tokens (7)
```

**Decision:** the ASVS-to-internal-control mapping will be generated from this authoritative
CSV, not hand-written from memory. Every `ASVS v5.0.0-Vx.y.z` reference in the repository
will be checked against this file by the validator, so an invented ASVS requirement ID
becomes a CI failure rather than a silent error.

---

## 3. Architectural Decisions

### 3.1 Control identifier scheme

**Format:** `<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>`

| Element | Rule |
|---|---|
| `DOMAIN-CODE` | 2–5 uppercase letters. Maps to exactly one directory under `docs/`. A directory may define more than one code when it is naturally subdivided (domain 03 → `SRV`, `LNX`, `WND`). Never reused or reassigned. |
| `TOPIC-CODE` | 2–15 uppercase letters or digits. The subject area within the domain. Vendor-specific subjects use the vendor as the topic code (`DB-MYSQL-001`, `CLD-AWS-001`) so that one database vendor's configuration guidance is never presented as another's. **Amended in Phase 2** from 2–5: widened to 8 for Phase 1 identifiers (`NET-REMOTE`, `NET-WIRELESS`, `NET-IDSIPS`, `NET-EXPOSE`) and subsequently widened to 15 for descriptive Domain 04–09 identifiers (`WEB-AUTHRECOVERY`, `WEB-TENANTAUTHZ`, `DB-ENCTRANSIT`). The identifiers are retained because the scheme is append-only; the rule is widened instead. |
| `NNN` | Three digits, monotonically increasing within the domain code, never reused. |

**Registered domain codes**

| Directory | Code(s) | Directory | Code(s) |
|---|---|---|---|
| `01-governance-risk` | `GRC` | `11-data-privacy-security` | `DPB` |
| `02-network-security` | `NET` | `12-cryptography-secrets` | `CRY` |
| `03-server-os-security` | `SRV`, `LNX`, `WND` | `13-logging-monitoring` | `LOG` |
| `04-web-application-security` | `WEB` | `14-backup-disaster-recovery` | `BDR` |
| `05-api-web-services-security` | `API` | `15-incident-response` | `IR` |
| `06-database-security` | `DB` | `16-email-dns-domain-security` | `EDM` |
| `07-cloud-security` | `CLD` | `17-endpoint-security` | `END` |
| `08-container-orchestration-security` | `CTR` | `18-mobile-security` | `MOB` |
| `09-devsecops-security` | `DEV` | `19-physical-security` | `PHY` |
| `10-identity-access-security` | `IAM` | `20-ai-security` | `AIS` |

**Lifecycle rules**

- IDs are **append-only**. A withdrawn control is marked `Retired` in the control registry and
  points to its successor; the ID is never reused.
- Renaming a control preserves its ID. A materially different requirement gets a new ID.
- The registry lives in `references/control-registry.csv` and is validated in CI.

This satisfies the brief's examples: `NET-FW-001`, `NET-VPN-001`, `LNX-SSH-001`,
`WEB-AUTH-001`, `API-BOLA-001`, `DB-ACCESS-001`, `DOCKER-IMAGE-001` → `CTR-IMAGE-001`,
`IAM-MFA-001`. *(Note: `DOCKER-IMAGE-001` from the brief conflicts with the flat
`<DOMAIN>-<TOPIC>-<NNN>` scheme, since it has three semantic segments. It is normalised to
`CTR-IMAGE-001`; the alternative would be a four-segment scheme, which I judged less clean
because it splits the topic into two arbitrary parts.)*

### 3.2 Four-axis assessment model

The brief is explicit that four different things must never be conflated. The model is
carried in the control metadata and enforced by the validator:

| Axis | Values | Meaning |
|---|---|---|
| **Priority** | `Required` / `Recommended` / `Advanced` | Implementation expectation. **Not** a severity and **not** a risk rating. |
| **Risk** | free text under *Risk:* | Consequence if the requirement is not met. |
| **Applicability** | condition text under *Applicability:* | When the control binds. |
| **Assessment status** | `PASS` / `FAIL` / `PARTIAL` / `NOT-TESTED` / `N/A` | Outcome of an assessment. `N/A` requires a written justification. |

### 3.3 Checklist document template

Adopted exactly as specified in the brief, with three refinements decided here:

1. `Checklist ID` in metadata is the **document** identifier (`WEB-AUTH`), distinct from the
   per-control IDs it contains.
2. `Status` uses `Draft` / `Published` / `Retired`. Only `Published` checklists are listed as
   complete in the domain index; anything else is marked `Planned` or `In development`.
3. A `Verification Safety` note is added to *Prerequisites* for every checklist that
   contains active testing, stating the authorisation requirement and identifying
   service-disruptive checks — satisfying the brief's §14 "Safe testing" requirement
   consistently rather than ad hoc.

### 3.4 Reference management

- `references/source-registry.md` — human-readable registry: source, current version,
  publication date, verification date, status (`stable` / `draft` / `archived` / `deprecated` /
  `under-review`), canonical URL, licence note.
- `references/source-registry.csv` — machine-readable twin, consumed by the validator.
- `references/control-registry.csv` — append-only control ID ledger with title, checklist,
  domain code and lifecycle status.
- Each control's `**References:**` line cites in a fixed format:
  `<Source> <version>, <section / requirement ID> — <canonical URL>`
  e.g. `OWASP ASVS v5.0.0, V6.2.1 — https://asvs.owasp.org/`
- Every external URL used in the repository is recorded once in the registry and referenced by
  ID from checklists where practical, so link validation has a single source of truth.

### 3.5 Standards mapping format

`mappings/<standard-slug>.csv` with the header:

```text
internal_control_id,external_standard,external_control_id,external_version,relationship,notes
```

- `relationship` ∈ {`Direct`, `Partial`, `Related`}
- `notes` is mandatory for `Partial` and `Related` rows (states the scope difference).
- `Direct` rows require that the external requirement and the internal control address the
  same security requirement — never merely the same topic.
- One internal control may have many rows; one external requirement may have many rows.
- A validator checks that every `internal_control_id` exists in the control registry and
  that no external ID is invented for standards whose authoritative export is machine-readable
  (currently ASVS v5.0.0, verified against the cached CSV).

### 3.6 Validation tooling

`scripts/validate-checklists.py` — single entry point, standard library plus required `PyYAML`
(for workflow/navigation checks).

| Check | Method | Severity |
|---|---|---|
| Duplicate control IDs | Global registry scan across all `docs/`, `profiles/`, `mappings/` | **error** |
| Control ID format | Structural parser on heading text | **error** |
| Required checklist sections | Heading-tree comparison against the template | **error** |
| Required control fields | All 11 fields present and non-empty for every control block | **error** |
| Priority values | Enum check (`Required`/`Recommended`/`Advanced`) | **error** |
| Verification type values | Enum check (`Manual`/`Automated`/`Hybrid`) | **error** |
| Assessment status values | Enum check (5 values) | **error** |
| Metadata completeness | All 10 metadata keys present | **error** |
| Internal link validity | Parse every Markdown link; resolve relative paths against the file system; detect anchors | **error** |
| Internal control reference validity | Every `XXX-YYY-001` style token referenced in prose/profiles/mappings must exist | **error** |
| ASVS requirement authenticity | Every `ASVS v5.0.0-Vx.y.z` citation checked against the authoritative CSV | **error** |
| Source registry coverage | Every external URL used in a checklist must appear in the registry | **warning** |
| External link liveness | HTTP HEAD/GET on registry URLs | **warning** (network-dependent; opt-in via `--check-links`) |
| Filename conventions | lowercase, hyphen-separated, no spaces | **warning** |
| Markdown formatting | markdownlint config in CI | **error** in CI |
| Orphaned documents | Files not reachable from any index | **warning** |

Exit code is non-zero when any **error** is present. Output is grouped by file with
`file:line` locations and a summary table.

Additional scripts:

- `scripts/build-registry.py` — regenerates `references/control-registry.csv` and
  `references/source-registry.csv` from the documents themselves.
- `scripts/check-links.py` — standalone link checker (usable without the full validator).
- `scripts/validate-checklists.py --strict` — promotes warnings to errors (used in CI).

### 3.7 GitHub Actions

| Workflow | Trigger | Permissions | Notes |
|---|---|---|---|
| `validate.yml` | push, PR | `contents: read` | Runs `validate-checklists.py --strict`. No secrets. |
| `lint-markdown.yml` | push, PR | `contents: read` | `markdownlint-cli2`. Config committed at `.markdownlint-cli2.yaml`. |
| `links.yml` | schedule (weekly) + manual | `contents: read` | External link liveness. Runs on schedule to limit network flakiness on PRs. |
| `docs-build.yml` | push to `main`, manual | `contents: read`, `pages: write` (on the deploy job only) | `mkdocs build --strict`, then Pages deploy. Deploy job is gated on `push` to `main` and does not run on PRs. |
| `codeql.yml` | push, PR, schedule | `contents: read`, `security-events: write` | CodeQL for the Python scripts. |

Security properties enforced:

- Third-party actions pinned to commit SHA with the version in a trailing comment.
- Default `permissions: contents: read`; every job that needs more declares it explicitly.
- No pull-request code executes with write permissions. (As implemented, the
  `pull_request_target` labeler and first-interaction workflows use the
  `GITHUB_TOKEN` without checking out pull-request code.)
- `pip install` in CI uses pinned versions from `requirements-dev.txt`.
- The build workflow does not execute untrusted PR code with write permissions; the Pages
  deploy job runs only on `main`.

### 3.8 Documentation website

MkDocs + Material, with `mkdocs.yml` at the root and Markdown as the single source of truth.

- `nav` is generated by a helper (`scripts/build-nav.py`) from the directory tree and domain
  index files, so navigation never drifts from content.
- `plugins`: `search` only (the `tags` plugin was enabled initially but removed because
  no page carries tag metadata; `macros` was considered during planning and never wired in).
- `markdown_extensions`: `admonition`, `tables`, `toc`, `pymdownx.*` (details, superfences,
  highlight), `attr_list`.
- Version information: `extra.version` in `mkdocs.yml` is a plain version string; the
  optional `mike` plugin for versioned docs is **not** installed or configured (switching
  to it is a future, deliberate change recorded in ADR-008's successor evaluation scope).
- Persian translation support: file names and IDs are language-neutral so a translation can
  be added later without renaming the English tree; no locale directory or i18n plugin is
  reserved in `mkdocs.yml` today (see `CONTRIBUTING.md`).
- Code blocks are labelled with a platform hint (`bash`, `powershell`, `yaml`) and every
  command block includes the required privilege level in prose.

---

## 4. Assumptions

Stated explicitly so they can be challenged at approval time.

1. **Scope of "content".** The brief's 20 domains contain roughly 250 individual checklist
   topics. Writing every one to the full 11-field control standard is on the order of
   300,000–450,000 words. This is a multi-session effort, not a single one.
   **Proposed approach:** every domain index lists *all* its planned checklists from the brief
   with an explicit status (`Published` / `In development` / `Planned` / `Not started`) — no
   empty files are created to fake completeness. Content is then authored domain by domain to
   the full quality bar. **Phase 2 covers five domains**: Network Security; Server and
   Operating System Security (Linux and Windows); Web Application Security; API and Web
   Services Security; and Database Security. The remaining checklists in those domains,
   and all of Phase 3's domains, are delivered in subsequent increments with honest status
   markers.
2. **Control count per checklist** — typically 8–20 controls, each representing exactly one
   independently verifiable requirement, as required by §7 of the brief.
3. **Licensing** — **split licensing model** (final decision, approved at Phase 0 review):
   project-authored documentation, checklists, profiles, mappings and templates are
   **CC BY-SA 4.0**; the original Python scripts, validators and tooling under
   `scripts/` and `tests/` are **Apache License 2.0**; third-party material retains its
   original licence. The repository does **not** claim a single licence over the whole
   tree. Complete licence texts live in `LICENSES/`, per-component scope in `LICENSE`,
   Apache-2.0 attribution in `NOTICE`, and the full third-party attribution and
   redistribution record in `THIRD_PARTY_NOTICES.md`.
   The licence of **each** external source is verified individually rather than assumed
   from the publisher — OWASP projects in particular do not all carry identical terms.
   CIS Controls and CIS Benchmarks are referenced **by identifier only**; no description,
   safeguard text or derivative content is reproduced.
4. **Maintainer field** — metadata uses `NaaB Security Checklist Maintainers` as the
   placeholder maintainer value until real names are supplied. This is flagged as a
   known limitation in the Phase 5 report. The value is a single field in each checklist's
   metadata block, so it is easy to update later.
5. **`references/` authoritative exports** — the ASVS 5.0.0 CSV is vendored into
   `references/vendor/` with its licence/attribution note so the validator can run offline
   and deterministically. Other standards do not have equally stable machine-readable public
   exports, so their external IDs are checked by hand at authoring time and recorded in the
   mapping notes.
6. **CIS Benchmarks** — treated as *reference*, not as a citable source of specific requirement
   text, because benchmark content is member-gated and versioned per product/date. Controls
   that follow CIS Benchmark practice will say so in the `References` line
   ("alignment: CIS Benchmark — <product> — verified <date>") without asserting a control ID
   or version that could not be verified.
7. **Assessment templates** — `templates/` will include the checklist skeleton, a control
   authoring template, a findings/assessment-report template and a risk-acceptance memo
   template, all in Markdown.
8. **No Git remote was configured** in the research environment; `git init` and local commits were
   performed, and the `origin` remote was configured during Phase 1.

---

## 5. Directory Structure

```text
naab-security-checklist/
├── README.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── CHANGELOG.md
├── LICENSE                        # split-licence summary
├── NOTICE                         # Apache-2.0 notice and third-party scope
├── THIRD_PARTY_NOTICES.md         # external sources, licences, redistribution terms
├── LICENSES/                      # complete licence texts
├── mkdocs.yml
├── requirements-dev.txt
├── pytest.ini
├── .markdownlint-cli2.yaml
├── .gitignore
├── templates/                     # at the root: MkDocs reserves docs/templates/
│   ├── checklist-template.md
│   ├── control-template.md
│   ├── assessment-report-template.md
│   ├── risk-acceptance-template.md
│   ├── mapping-specification.md
│   └── mapping-template.csv
├── scripts/
│   ├── validate-checklists.py
│   ├── check-links.py
│   ├── build-registry.py
│   ├── build-nav.py
│   ├── check-markdown.py
│   ├── check-workflows.py
│   └── naabcheck/                 # shared validation library
├── tests/
│   ├── fixtures/
│   └── test_validator.py
└── docs/                          # documentation site source (MkDocs docs_dir)
    ├── index.md                   # site home
    ├── 00-overview/
    │   ├── index.md               # scope, model, how to use
    │   ├── phase-0-architecture.md
    │   ├── contributing-checklist.md
    │   └── roadmap.md
    ├── 01-governance-risk/
    ├── 02-network-security/
    ├── 03-server-os-security/
    ├── 04-web-application-security/
    ├── 05-api-web-services-security/
    ├── 06-database-security/
    ├── 07-cloud-security/
    ├── 08-container-orchestration-security/
    ├── 09-devsecops-security/
    ├── 10-identity-access-security/
    ├── 11-data-privacy-security/
    ├── 12-cryptography-secrets/
    ├── 13-logging-monitoring/
    ├── 14-backup-disaster-recovery/
    ├── 15-incident-response/
    ├── 16-email-dns-domain-security/
    ├── 17-endpoint-security/
    ├── 18-mobile-security/
    ├── 19-physical-security/
    ├── 20-ai-security/
    │   └── index.md               # one index.md per domain, plus the checklist files
    ├── profiles/
    │   ├── index.md
    │   ├── production-server.md
    │   ├── internet-facing-web-application.md
    │   ├── public-api-service.md
    │   ├── linux-production-server.md
    │   ├── windows-production-server.md
    │   ├── enterprise-network.md
    │   ├── cloud-environment.md
    │   ├── saas-multi-tenant-platform.md
    │   ├── docker-host.md
    │   ├── kubernetes-cluster.md
    │   ├── production-database.md
    │   ├── cicd-environment.md
    │   ├── security-operations-environment.md
│   └── cisco-catalyst-switching.md  # technology profile (added in Phase 2)
    ├── mappings/
    │   ├── index.md
    │   ├── owasp-asvs.csv
    │   ├── owasp-top10.csv
    │   ├── owasp-api-top10.csv
    │   ├── owasp-wstg.csv
    │   ├── owasp-masvs.csv
    │   ├── nist-csf.csv
    │   ├── nist-sp-800-53.csv
    │   ├── nist-ssdf.csv
    │   ├── cis-controls.csv
    │   └── cis-benchmarks.csv
    ├── references/
    │   ├── index.md
    │   ├── source-registry.md
    │   ├── source-registry.csv
    │   ├── control-registry.csv
    │   └── vendor/
    │       ├── README.md
    │       └── asvs-5.0.0-requirements.csv  # authoritative export + attribution note
    └── assets/
        └── stylesheets/extra.css
```

### Structural adjustment made during Phase 1

`profiles/`, `mappings/` and `references/` were moved under `docs/` during Phase 1. Two
MkDocs 1.6 constraints force this:

1. The documentation source must be a **subdirectory** of the configuration file's
   directory, and every navigation entry must name a file inside it. A site that offers
   navigation by technology profile and by standards mapping therefore requires those
   directories to live inside `docs/`.
2. MkDocs reserves the name `docs/templates/` for **theme template overrides**. Files in
   that directory are silently excluded from the built site, which is why `templates/`
   stays at the repository root.

The repository-root governance documents — `README.md`, `CONTRIBUTING.md`,
`CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`, `LICENSE`, `NOTICE` and
`THIRD_PARTY_NOTICES.md` — are the project's GitHub front door and are deliberately not
reproduced in the site. **No document is duplicated anywhere in the repository.**

## 6. Implementation Roadmap

| Phase | Scope | Exit criteria |
|---|---|---|
| **0 — Discovery & Architecture** *(this document)* | Environment, source verification, ID scheme, template, registry, validation design | **Approval given** |
| **1 — Repository Foundation** | Directory tree, root `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`, `LICENSE`, `NOTICE`, `templates/`, `references/` registry seeded with the verified sources, first working `scripts/validate-checklists.py` (+ unit tests), GitHub workflows, `mkdocs.yml`, `docs/00-overview/` | `py -3 scripts/validate-checklists.py --strict` exits 0 on a clean tree; `mkdocs build --strict` succeeds; all workflows lint-valid |
| **2 — Core Security Checklists** | Domain 02 Network, 03 Server/OS (LNX + WND), 04 Web App, 05 API, 06 Database — full-depth development; domain indexes for all 20 | Each published checklist passes the validator; domain indexes show honest status; ASVS mappings generated from the authoritative CSV |
| **3 — Advanced Security Domains** | 07 Cloud, 08 Container, 09 DevSecOps, 12 Cryptography, 11 Data/Privacy, 15 IR, 16 Email/DNS, 17 Endpoint, 18 Mobile, 19 Physical, 20 AI, and the remaining domains from the original priority ordering — 01 Governance and Risk, 10 IAM, 13 Logging and Monitoring, 14 Backup and Disaster Recovery | Same as Phase 2 |
| **4 — Profiles & Standards Mapping** | 13 environment profiles; 10 mapping files generated and hand-verified | Profiles reference only existing control IDs; mappings validated |
| **5 — Final Quality Review** | Full repository audit + development report | All Phase 5 checklist items in §15 of the brief pass |

**Phase 2 scope** (approved at Phase 0 review): five domains receive full-depth, research-backed
development. Every published control carries all eleven required fields, with technically
accurate verification procedures, expected results, evidence requirements, remediation
guidance and authoritative references. Technical depth is not reduced to increase the number
of published controls.

1. `02-network-security` → `net-firewall.md`, `net-segmentation.md`, `net-vpn.md`,
   `net-dns.md`
2. `03-server-os-security` → `linux-server-hardening.md`, `ssh-security.md`,
   `windows-server-hardening.md`
3. `04-web-application-security` → `web-authentication.md`, `web-session-management.md`,
   `web-access-control.md`, `web-input-validation.md`, `web-security-headers.md`
4. `05-api-web-services-security` → `api-authentication.md`, `api-bola.md`,
   `api-authorization.md`, `oauth-2.md`, `jwt.md`
5. `06-database-security` → `db-access-control.md`, `db-encryption.md`, `db-hardening.md`
   plus the six vendor profiles

The remaining checklists in those five domains, and every Phase 3 domain, follow in later
increments. All 20 domain directories and their index pages exist from Phase 1, with
accurate development status.

---

## 7. Decisions Taken at Phase 0 Review

| # | Decision | Outcome |
|---|---|---|
| 1 | **Licence** | **Split model.** Project-authored documentation under **CC BY-SA 4.0**; original Python tooling under **Apache-2.0**; third-party material retains its original licence. See `LICENSE`, `LICENSES/`, `NOTICE` and `THIRD_PARTY_NOTICES.md`. |
| 2 | **Content throughput** | **Incremental, with honest status markers.** Every domain index lists all its planned checklists and their true status. No empty or misleading checklist documents. |
| 3 | **Phase 2 scope** | **The first five domains at full depth**: Network, Server/OS (Linux and Windows), Web Application, API and Web Services, and Database Security. |
| 4 | **Maintainer metadata** | The placeholder `NaaB Security Checklist Maintainers` is retained until real names are supplied. It is a single field per checklist metadata block, so it is trivial to update. |

### Architecture corrections applied at Phase 0 review

- There are **20 security domain directories** and **22 control identifier domain codes**,
  because domain 03 is subdivided into `SRV`, `LNX` and `WND`.
- `CHANGELOG.md` is the changelog file name.
- The control identifier format, the append-only registry strategy and the four-axis
  assessment model are unchanged.
- The authoritative ASVS CSV validation approach, the reference registry and mappings
  architecture, the GitHub Actions security design and the MkDocs + Material architecture
  are unchanged.

---

*Phase 0 report. Phase 1 began after the approval recorded in §7.*
