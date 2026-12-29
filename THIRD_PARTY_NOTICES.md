# Third-Party Notices and Attribution

This repository contains **project-authored content** and **references to external material**.
It does **not** claim a single licence over the whole tree. This document records every
external source used as the basis for the checklists, the licence that applies to it, and the
manner in which it is used here.

The authoritative machine-readable version of the source list is
[`docs/references/source-registry.csv`](docs/references/source-registry.csv). The human-readable
companion is [`docs/references/source-registry.md`](docs/references/source-registry.md).

---

## 1. How external material is used

The project follows a strict separation:

| Category | Treatment |
|---|---|
| **Project-authored content** — checklists, control text, verification procedures, remediation guidance, profiles, mappings, documentation | Written independently by this project. Licensed **CC BY-SA 4.0**. |
| **External references** — standard identifiers, section numbers, control IDs, URLs | Cited by identifier and link. **Not** reproduced verbatim. |
| **Vendored artefacts** — the OWASP ASVS 5.0.0 requirement export only | Redistributed under the upstream licence, unmodified, with attribution retained. See [`docs/references/vendor/README.md`](docs/references/vendor/README.md). |
| **Member-gated material** — CIS Controls and CIS Benchmarks | **Identifiers only.** No description, safeguard text, benchmark content, or derivative guidance is reproduced. |

**Identification convention.** Every control that draws on an external standard carries an
explicit `**References:**` line naming the source, its version and, where the source has
identifiers, the exact section or requirement identifier. A reader can therefore always
separate "what this project asserts" from "what the external standard requires".

**Interpretation marking.** Where a control expresses this project's interpretation rather
than a direct requirement of the cited standard, the reference line says so explicitly.
A control that merely *relates to* a standard says so; it never implies equivalence.

---

## 2. OWASP Foundation projects

Each OWASP project below was verified individually; the verification date for each is
recorded in the source registry (the first verifications were on 2026-11-12, with
later additions verified on the dates shown in the table). The table covers the
13 OWASP projects registered in `docs/references/source-registry.csv`; it is not a
claim about OWASP projects this repository does not cite. The licence was confirmed
per project rather than assumed — in the event, every registered OWASP project
verified to CC BY-SA 4.0, subject to the Top 10 note below.

| Project | Source | Version verified | Licence | Use in this repository |
|---|---|---|---|---|
| OWASP Application Security Verification Standard | <https://asvs.owasp.org/> | 5.0.0 (2025-05-30) | CC BY-SA 4.0 | Requirement identifiers cited as `OWASP ASVS v5.0.0, Vx.y.z`. The requirement list is vendored (see §3). Requirement **text is not reproduced** in checklists. |
| OWASP Top 10 | <https://top10.owasp.org/> | 2025 | CC BY-SA 4.0 (see note) | Risk-awareness reference only. Category names (`A01`–`A10`) and identifiers are referenced; category descriptions are not copied. |
| OWASP API Security Top 10 | <https://api-security.owasp.org/> | 2023 | CC BY-SA 4.0 | Risk identifiers (`API1:2023`–`API10:2023`) referenced. Descriptive content is not copied. |
| OWASP Web Security Testing Guide | <https://wstg.owasp.org/> | v4.2 | CC BY-SA 4.0 | Test-case identifiers cited in the form `WSTG-v42-<category>-<number>`. Test procedure text is not reproduced. |
| OWASP Mobile Application Security Verification Standard | <https://mas.owasp.org/> | 2.1.0 (2024-01-18) | CC BY-SA 4.0 | Requirement identifiers (`MASVS-STORAGE-1`, `MASVS-AUTH-2`, …) referenced. Requirement text is not reproduced. |
| OWASP Mobile Application Security Testing Guide | <https://mas.owasp.org/MASTG/> | 2.0.0 (verified 2026-12-20) | CC BY-SA 4.0 | Referenced as a testing-methodology source (modular atomic tests `MASTG-TEST-XXXX`). |
| OWASP Mobile Application Security Weakness Enumeration | <https://mas.owasp.org/MASWE/> | continuously updated (verified 2026-12-20) | CC BY-SA 4.0 | Referenced as a weakness taxonomy (`MASWE-XXXX`). |
| OWASP Mobile Top 10 | <https://owasp.org/www-project-mobile-top-10/> | 2024 (verified 2026-12-20) | CC BY-SA 4.0 | Risk-awareness reference only. Category names (`M1`–`M10`) and identifiers are referenced; category descriptions are not copied. |
| OWASP Top 10 for LLM and GenAI Applications | <https://genai.owasp.org/llm-top-10/> | 2025 | CC BY-SA 4.0 | Risk identifiers (`LLM01:2025`–`LLM10:2025`) referenced. Descriptive content is not copied. |
| OWASP GenAI Security Project | <https://genai.owasp.org/> | continuously updated (verified 2026-12-23) | CC BY-SA 4.0 | Umbrella reference for Agentic Security Initiative (`ASI01`–`ASI10`) and AI security guidance; identifiers referenced only. |
| OWASP Cheat Sheet Series | <https://cheatsheetseries.owasp.org/> | continuously updated; no single version | CC BY-SA 4.0 | Individual cheat sheets are cited by title and URL as supporting guidance. |
| OWASP Top 10 Proactive Controls | <https://owasp.org/www-project-proactive-controls/> | 2018 | CC BY-SA 4.0 | Cited as a design-time control catalog by identifier. |
| OWASP Top 10 CI/CD Security Risks | <https://owasp.org/www-project-top-10-ci-cd-security-risks/> | 2022 (verified 2026-11-22) | CC BY-SA 4.0 | Risk identifiers (`CICD-SEC-1`–`CICD-SEC-10`) referenced. Descriptive content is not copied. |

**Note on the OWASP Top 10 licence.** The `OWASP/Top10` repository `LICENSE` file states
**CC BY-SA 4.0**. The footer rendered on the 2025 edition website states
**Creative Commons Attribution 3.0 Unported**. The two statements differ. Both are recorded
here rather than reconciled by assumption. Because this repository cites Top 10 identifiers
only and reproduces none of its text, no redistribution question arises either way.

**Note on ASVS identifiers.** ASVS requirement identifiers may change between versions,
so every citation names the version. This repository cites them in the comma form
`OWASP ASVS v5.0.0, Vx.y.z` (the corpus-majority form), and the validator checks every
ASVS citation against the vendored 5.0.0 requirement list.

---

## 3. Vendored artefact

| Artefact | Licence | Attribution retained in | Redistribution terms |
|---|---|---|---|
| `docs/references/vendor/asvs-5.0.0-requirements.csv` | CC BY-SA 4.0 | [`docs/references/vendor/README.md`](docs/references/vendor/README.md) | Redistributed **unmodified** under CC BY-SA 4.0 with the complete licence text shipped in `LICENSES/CC-BY-SA-4.0.txt`. Any modification requires the ShareAlike obligation to be satisfied and the notice updated. |
| `docs/assets/fonts/roboto-*.woff2`, `docs/assets/fonts/roboto-mono-*.woff2` (8 files) | Apache-2.0 | This section | Roboto and Roboto Mono webfonts (Latin and Latin Extended subsets), self-hosted so the built site makes no load-time external requests. Redistributed unmodified under Apache-2.0; the complete licence text ships in `LICENSES/Apache-2.0.txt`. Copyright Google LLC / the Roboto and Roboto Mono project authors. |

These are the **only** third-party files redistributed inside the repository.

**Built-site artefacts.** The deployed documentation site additionally bundles the
Material for MkDocs theme's compiled CSS/JavaScript (MIT-licensed; Copyright Martin Donath /
squidfunk) and search assets produced by the pinned build dependencies in
`requirements-dev.txt` (MkDocs, PyYAML, and their transitive dependencies). These are
build-time components of the published site artefact, not repository content; their
respective upstream licences apply to the bundled copies. The Python dependencies are not
redistributed as source in this repository.

---

## 4. NIST publications

NIST publications are works of the United States Government and are generally **not subject to
copyright in the United States**. Where a NIST work carries a third-party contributor
statement, this repository treats the identifiers and concepts as freely usable and does not
reproduce large verbatim passages. The registry records the status of each publication.

| Publication | Version verified | Status at verification | Note |
|---|---|---|---|
| NIST Cybersecurity Framework (CSF) | 2.0 | stable | CSF 1.1 archived. |
| NIST SP 800-53 | Rev. 5, Release 5.2.0 | stable | Release 5.2.0 patch dated 2025-08-27. |
| NIST SP 800-53A | Rev. 5 | stable | Assessment procedures. |
| NIST SP 800-61 | Rev. 3 | stable | Rev. 3 is a CSF 2.0 Community Profile; the Rev. 2 four-phase lifecycle is not presented as current. |
| NIST SP 800-218 | SSDF v1.1 | stable | Supersedes CSWP 13 (v1.0). |
| NIST SP 800-218A | 1 | stable | AI-enabled development companion. |
| NIST SP 800-207 | — (2020-08) | stable | Zero Trust Architecture. |
| NIST SP 800-37 | Rev. 2 | stable | Risk Management Framework (RMF). |
| NIST SP 800-39 | — | stable | Managing Information Security Risk. |
| NIST SP 800-52 | Rev. 2 | **under review** | Planning Note 2026-05-07. |
| NIST SP 800-57 | Part 1 Rev. 5 | stable | Key management. |
| NIST SP 800-56A | Rev. 3 | stable | Key establishment. |
| NIST SP 800-63 | Rev. 3 | **obsolete** | Superseded by SP 800-63-4 (final). Registry marks Rev. 3 `obsolete`. |
| NIST SP 800-131A | Rev. 2 | stable | Cryptographic transition. |
| NIST SP 800-160 | Vol. 1 Rev. 1 | stable | Engineering Trustworthy Secure Systems (2022-11; replaces 2016 edition). |
| NIST AI RMF | 1.0 | **under review** | Being revised as part of the White House AI Action Plan (confirmed on the publisher page). |
| NIST AI 600-1 | 1 | stable | Generative AI Profile. |

---

## 5. Center for Internet Security (CIS)

### CIS Critical Security Controls v8.1

<https://www.cisecurity.org/controls>

CIS Controls are distributed to CIS SecureSuite members. The following constraints apply in
this repository and are enforced by review:

- **Identifiers and names only.** Control numbers (`1`, `2.1`, `13.2`, …), safeguard
  identifiers and control names may be cited so a reader can locate the source material.
- **No reproduction.** CIS control descriptions, safeguard text, assessment procedures and
  implementation guidance are **not** copied, paraphrased at length, or converted into
  derivative content.
- **No redistribution.** No CIS document, PDF, diagram or assessment artifact is redistributed
  in this repository.
- **Link, do not mirror.** Every reference points to the official CIS source.

### CIS Benchmarks

<https://www.cisecurity.org/cis-benchmarks>

CIS Benchmarks are product-specific and version-specific, and the catalogue does not expose
per-benchmark version numbers publicly. Consequently:

- **No benchmark version number is asserted** anywhere in this repository unless it was
  verified on the CIS site at the time of authoring.
- Each citation gives the **benchmark name** and the **canonical CIS URL**; the
  **verification date** is recorded once in the source registry
  (`docs/references/source-registry.csv`), not repeated in each citation.
- A citation does not assert that the benchmark requires the control, and no CIS text
  is reproduced.

Example of the citation form used in the corpus:

```text
**References:** CIS Benchmarks, Apache HTTP Server — https://www.cisecurity.org/cis-benchmarks
```

---

## 6. IETF / RFC publications

RFCs published by the IETF Trust carry the IETF Trust Legal Provisions. This repository
cites RFC identifiers, section numbers and normative requirement keywords; it does not
reproduce RFC text. Where a control paraphrases an RFC requirement, the requirement keyword
(`MUST`, `SHOULD`, `MAY`) used by the RFC is preserved so that the strength of the
obligation is not altered.

| RFC | Title | Verified status |
|---|---|---|
| RFC 9846 | TLS 1.3 | Current (2026-07); obsoletes RFC 8446 and RFC 5246. |
| RFC 9525 | Service Identity in TLS | Current; obsoletes RFC 6125. |
| RFC 8996 | Deprecating TLS 1.0 and TLS 1.1 | Current. |
| RFC 9700 | OAuth 2.0 Security BCP (BCP 240) | Current (2025-01). |
| RFC 6749 | OAuth 2.0 Framework | Current base specification. |
| RFC 7636 | PKCE | Current. |
| RFC 8705 | mTLS for OAuth 2.0 | Current. |
| RFC 9449 | DPoP | Current. |
| RFC 9207 | Authorization Server Issuer Identification | Current. |
| RFC 8414 | Authorization Server Metadata | Current. |
| RFC 8252 | OAuth 2.0 for Native Apps | Current. |
| RFC 8725 | JWT Best Current Practices (BCP 225) | Current. |
| RFC 7519 | JSON Web Token | Current base specification. |
| RFC 9068 | JWT Access Token Profile | Current. |
| RFC 9396 | Rich Authorization Requests | Current. |
| RFC 8707 | Resource Indicators | Current. |
| RFC 9114 | HTTP/3 | Current. |
| RFC 9110 | HTTP Semantics | Current. |
| RFC 6962 | Certificate Transparency | Current. |
| RFC 4033 / RFC 4034 | DNSSEC Protocol / Resource Records | Current. |
| RFC 6376 | DomainKeys Identified Mail (DKIM) Signatures | Current. |
| RFC 7489 | DMARC | Current; successor status to be confirmed at authoring time. |
| RFC 7208 | Sender Policy Framework (SPF) | Current. |
| RFC 7671 | The DNS-Based Authentication of Named Entities (DANE) Protocol | Current. |
| RFC 3986 | URI Generic Syntax | Current. |
| RFC 2119 / RFC 8174 | BCP 14 requirement keywords | Current. |
| RFC 8446 | TLS 1.3 | **Obsolete** — cited for historical context only. |

---

## 7. Vendor documentation

Documentation published by technology vendors is proprietary and is **referenced by URL and
version**, never redistributed. The registry records the canonical location for each vendor
source; individual checklist citations name the specific page and its last-updated date.

| Vendor group | Canonical source | Redistribution |
|---|---|---|
| MITRE ATLAS | `atlas.mitre.org` | Referenced only by technique/tactic identifiers. |
| Linux distributions (Red Hat, AlmaLinux, Ubuntu, Debian) and the Linux kernel | Distribution documentation portals and `kernel.org` | Referenced only. Cited with the specific distribution guide and version. |
| Microsoft Windows / Azure security guidance | `learn.microsoft.com` | Referenced only. Cited with page title and last-updated date. |
| Docker | `docs.docker.com` | Referenced only. |
| Kubernetes | `kubernetes.io` (documentation licensed CC BY 4.0) | Referenced only. Cited with the version of the referenced feature. |
| Amazon Web Services | `docs.aws.amazon.com` | Referenced only. |
| Google Cloud | `cloud.google.com` | Referenced only. |

---

## 8. Attribution statement for reuse

If you reuse project-authored content from this repository, the attribution and licence
requirements are:

> "NaaB Security Checklist" contributors, licensed under
> [CC BY-SA 4.0](LICENSES/CC-BY-SA-4.0.txt).
> Source: <https://github.com/NaaBTech/naab-security-checklist>.

External standards remain under their own licences and must be cited directly. A mapping in
`docs/mappings/` is **not** a substitute for the standard it points to, and is not a claim of
equivalence.

---

*Last reviewed: 2026-12-28. Next review: on any change to the source registry, and at least
annually.*
