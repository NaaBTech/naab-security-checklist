<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/naab-security-checklist-logo-dark.svg">
    <img src="assets/brand/naab-security-checklist-logo-light.svg" alt="NaaB Security Checklist" width="520">
  </picture>
</p>

# NaaB Security Checklist

<p>
  <a href="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/validate.yml"><img
    src="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/validate.yml/badge.svg?branch=main"
    alt="Validate"></a>
  <a href="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/lint-markdown.yml"><img
    src="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/lint-markdown.yml/badge.svg?branch=main"
    alt="Lint Markdown"></a>
  <a href="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/security.yml"><img
    src="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/security.yml/badge.svg?branch=main"
    alt="Security"></a>
  <a href="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/docs-build.yml"><img
    src="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/docs-build.yml/badge.svg?branch=main"
    alt="Documentation"></a>
  <a href="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/codeql.yml"><img
    src="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/codeql.yml/badge.svg?branch=main"
    alt="CodeQL"></a>
  <a href="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/scorecard.yml"><img
    src="https://github.com/NaaBTech/naab-security-checklist/actions/workflows/scorecard.yml/badge.svg?branch=main"
    alt="Scorecard"></a>
  <a href="LICENSE"><img
    src="https://img.shields.io/badge/License-CC_BY--SA_4.0_%26_Apache_2.0-blue.svg"
    alt="License: CC BY-SA 4.0 and Apache-2.0"></a>
</p>

**A research-backed, verifiable cybersecurity checklist knowledge base.**

Twenty security domains, technology and environment profiles, cross-standard mappings, and
automated validation — built for system administrators, network engineers, security
engineers, DevSecOps and security practitioners, developers, application security
specialists, cloud engineers, security auditors and IT managers.

Every control in this repository states a **testable requirement**, the exact **verification
procedure** including the privilege level required, the **expected result**, the **evidence**
to collect, how to **remediate** a failure, and the **authoritative source** it derives from
— with the version and the exact requirement identifier.

> **Status: Alpha (draft) — 0.10.0-draft.** All domains are authored
> (`Draft / Authoring Complete`); none is `Published` yet, because independent technical
> review has not promoted them. Use it as a structured draft, not as a certified standard.
> **Start here:** [How to use the checklists](#how-to-use-the-checklists) ·
> [Documentation website](https://naabtech.github.io/naab-security-checklist/) ·
> [Project status](#project-status)

**Why not just use a bigger control list?** Raw control counts are easy to inflate and hard
to act on. The value here is that each control is executable as written — requirement,
verification procedure with privilege level, expected result, evidence, remediation, and the
exact source requirement it derives from — so an assessor can run it and record a defensible
pass/fail instead of interpreting a one-line slogan. The honest limit is maturity: until
independent review promotes checklists to `Published`, treat the content as a well-validated
draft and re-check safety-critical controls against their cited sources.

---

## Table of contents

- [Why this project exists](#why-this-project-exists)
- [What makes a control here different](#what-makes-a-control-here-different)
- [Security domains](#security-domains)
- [Profiles](#profiles)
- [Standards mappings](#standards-mappings)
- [How to use the checklists](#how-to-use-the-checklists)
- [The assessment model](#the-assessment-model)
- [Control identifier scheme](#control-identifier-scheme)
- [Official source policy](#official-source-policy)
- [Licensing](#licensing)
- [Documentation website](#documentation-website)
- [Repository layout](#repository-layout)
- [Validation and CI](#validation-and-ci)
- [Contributing](#contributing)
- [Security reporting](#security-reporting)
- [Project status](#project-status)
- [Roadmap](#roadmap)

---

## Why this project exists

Most cybersecurity checklists fail at one of three things: they are unverifiable, they are
untethered from any standard, or they quietly go stale.

A checklist that says *"ensure the firewall is properly configured"* cannot be assessed
twice and produce the same answer. A checklist that cites no source cannot be audited
against a recognised control framework. A checklist that cites a source version that was
superseded two years ago actively misleads.

This repository is built against those three failure modes:

- **Verifiable.** Controls are decomposed so that each is a single, independently testable
  condition. Verification procedures name the command, the configuration location, the
  privilege level and the expected output shape.
- **Traceable.** Every control cites a source with its version and exact requirement
  identifier. ASVS requirement identifiers are checked mechanically against the
  authoritative requirement list on every build — an invented identifier cannot survive.
- **Current.** The source registry records, for every standard, its current version, its
  publication date, its status (`stable`, `draft`, `archived`, `deprecated`, `obsolete`,
  `under-review`) and the date it was last verified.

That last point matters more than it sounds. During Phase 0 research, **ten of the
sources most commonly cited were found to be superseded**:

| Commonly cited | Verified current |
|---|---|
| OWASP Top 10:2021 | **OWASP Top 10:2025** |
| OWASP ASVS 4.x | **OWASP ASVS 5.0.0** (30 May 2025) |
| OWASP WSTG (unversioned) | **OWASP WSTG v4.2** |
| OWASP MASVS 1.x | **OWASP MASVS v2.1.0** |
| OWASP LLM Top 10 2023/24 | **OWASP Top 10 for LLM and GenAI 2025** |
| IETF RFC 8446 (TLS 1.3) | **IETF RFC 9846** (July 2026) |
| IETF RFC 6125 (TLS identity) | **IETF RFC 9525** |
| NIST SP 800-61 Rev. 2 | **NIST SP 800-61 Rev. 3** (April 2025) |
| NIST SP 800-218 (SSDF 1.0) | **NIST SP 800-218 SSDF 1.1** |
| NIST SP 800-53 Rev. 5 (2020) | **SP 800-53 Rev. 5, Release 5.2.0** |

## What makes a control here different

Every control has eleven fields:

| Field | Purpose |
|---|---|
| Requirement | The testable condition that must hold. |
| Security Objective | The security outcome the requirement produces. |
| Risk | What happens if the requirement is not met. |
| Applicability | When the control binds, with platform and version dependencies stated. |
| Priority | `Required`, `Recommended` or `Advanced`. |
| Verification Type | `Manual`, `Automated` or `Hybrid`. |
| Verification Procedure | Exact steps, including the privilege level and the expected output shape. |
| Expected Result | The observable pass condition, phrased so two assessors agree. |
| Evidence | The artefact to collect. |
| Remediation | How to correct the failure, including the order of operations and rollback. |
| References | Source, version, exact requirement identifier, URL. |

---

## Security domains

Each domain has an index page stating its scope, the checklists planned for it, the standards
it draws on, and its honest development status. **No checklist document is created until its
content is real**, and a checklist is only marked `Published` once it has been independently
reviewed.

| # | Domain | Status |
|---|---|---|
| 01 | [Governance, Risk & Compliance](docs/01-governance-risk/index.md) | Draft / Authoring Complete — 12 checklists, 72 controls |
| 02 | [Network Security](docs/02-network-security/index.md) | Draft / Authoring Complete — 17 checklists, 163 controls |
| 03 | [Server & OS Security](docs/03-server-os-security/index.md) | Draft / Authoring Complete — 30 checklists, 231 controls |
| 04 | [Web Application Security](docs/04-web-application-security/index.md) | Draft / Authoring Complete — 38 checklists, 312 controls |
| 05 | [API & Web Services](docs/05-api-web-services-security/index.md) | Draft / Authoring Complete — 20 checklists, 140 controls |
| 06 | [Database Security](docs/06-database-security/index.md) | Draft / Authoring Complete — 15 checklists, 6 profiles, 147 controls |
| 07 | [Cloud Security](docs/07-cloud-security/index.md) | Draft / Authoring Complete — 14 checklists, 3 profiles, 119 controls |
| 08 | [Container Security](docs/08-container-orchestration-security/index.md) | Draft / Authoring Complete — 17 checklists, 119 controls |
| 09 | [DevSecOps & Software Development Security](docs/09-devsecops-security/index.md) | Draft / Authoring Complete — 17 checklists, 119 controls |
| 10 | [Identity & Access Management](docs/10-identity-access-security/index.md) | Draft / Authoring Complete — 12 checklists, 72 controls |
| 11 | [Data Protection & Privacy](docs/11-data-privacy-security/index.md) | Draft / Authoring Complete — 10 checklists, 60 controls |
| 12 | [Cryptography & Secrets Management](docs/12-cryptography-secrets/index.md) | Draft / Authoring Complete — 10 checklists, 60 controls |
| 13 | [Logging, Monitoring & SIEM](docs/13-logging-monitoring/index.md) | Draft / Authoring Complete — 12 checklists, 72 controls |
| 14 | [Backup, Recovery & Disaster Recovery](docs/14-backup-disaster-recovery/index.md) | Draft / Authoring Complete — 11 checklists, 66 controls |
| 15 | [Incident Response](docs/15-incident-response/index.md) | Draft / Authoring Complete — 12 checklists, 72 controls |
| 16 | [Email, DNS & Domain Security](docs/16-email-dns-domain-security/index.md) | Draft / Authoring Complete — 13 checklists, 77 controls |
| 17 | [Endpoint Security](docs/17-endpoint-security/index.md) | Draft / Authoring Complete — 11 checklists, 66 controls |
| 18 | [Mobile Security](docs/18-mobile-security/index.md) | Draft / Authoring Complete — 11 checklists, 66 controls |
| 19 | [Physical Security](docs/19-physical-security/index.md) | Draft / Authoring Complete — 9 checklists, 54 controls |
| 20 | [Artificial Intelligence Security](docs/20-ai-security/index.md) | Draft / Authoring Complete — 13 checklists, 78 controls |

Plus [00 · Overview](docs/00-overview/index.md) — scope, the assessment model, the identifier
scheme, authoring standards and the roadmap.

## Profiles

Profiles assemble controls from multiple domains for a specific environment. They reference
the **original control identifiers** rather than repeating control text, so there is exactly
one authoritative statement of each requirement in the repository.

All **13 composite environment profiles** (`production-server`,
`internet-facing-web-application`, `public-api-service`, `linux-production-server`,
`windows-production-server`, `enterprise-network`, `cloud-environment`,
`saas-multi-tenant-platform`, `docker-host`, `kubernetes-cluster`, `production-database`,
`cicd-environment`, `security-operations-environment`) and **10 technology profiles** are
authored at `Draft / Authoring Complete`.

See [`docs/profiles/index.md`](docs/profiles/index.md).

## Standards mappings

Mappings record the relationship between an internal control and an external requirement.
The relationship is typed, and is never a claim of equivalence.

| Relationship | Meaning |
|---|---|
| `Direct` | The external requirement and the internal control address the same security requirement. |
| `Partial` | One covers part of the other. The scope difference is recorded. |
| `Related` | Same topic, different or non-overlapping obligations. The difference is recorded. |

**Active mappings (808 rows across 9 CSVs):** OWASP ASVS 5.0.0 · OWASP Top 10:2025 · OWASP API
Security Top 10:2023 · OWASP WSTG v4.2 · OWASP MASVS v2.1.0 · OWASP LLM Top 10:2025 · NIST CSF
2.0 · NIST SP 800-53 Rev. 5 · NIST SSDF v1.1. Planned mappings: CIS Controls · CIS Benchmarks.

See [`docs/mappings/index.md`](docs/mappings/index.md).

## How to use the checklists

### Quick navigation matrix by role

| Practitioner role | Start with domains | Recommended environment profiles |
|---|---|---|
| System / Infrastructure SRE | [03 Server & OS](docs/03-server-os-security/index.md), [14 Backup & DR](docs/14-backup-disaster-recovery/index.md) | [`production-server.md`](docs/profiles/production-server.md), [`linux-production-server.md`](docs/profiles/linux-production-server.md), [`windows-production-server.md`](docs/profiles/windows-production-server.md) |
| Network Security Engineer | [02 Network](docs/02-network-security/index.md), [12 Cryptography](docs/12-cryptography-secrets/index.md) | [`enterprise-network.md`](docs/profiles/enterprise-network.md), [`cisco-catalyst-switching.md`](docs/profiles/cisco-catalyst-switching.md) |
| Application / API Developer | [04 Web App](docs/04-web-application-security/index.md), [05 API](docs/05-api-web-services-security/index.md), [12 Cryptography](docs/12-cryptography-secrets/index.md) | [`internet-facing-web-application.md`](docs/profiles/internet-facing-web-application.md), [`public-api-service.md`](docs/profiles/public-api-service.md) |
| Cloud / Kubernetes / DevSecOps | [07 Cloud](docs/07-cloud-security/index.md), [08 Containers](docs/08-container-orchestration-security/index.md), [09 DevSecOps](docs/09-devsecops-security/index.md) | [`cloud-environment.md`](docs/profiles/cloud-environment.md), [`kubernetes-cluster.md`](docs/profiles/kubernetes-cluster.md), [`cicd-environment.md`](docs/profiles/cicd-environment.md) |
| Identity / Database Administrator | [10 IAM](docs/10-identity-access-security/index.md), [06 Database](docs/06-database-security/index.md) | [`saas-multi-tenant-platform.md`](docs/profiles/saas-multi-tenant-platform.md), [`production-database.md`](docs/profiles/production-database.md) |
| SOC Analyst / Incident Responder | [13 Logging & SIEM](docs/13-logging-monitoring/index.md), [15 Incident Response](docs/15-incident-response/index.md) | [`security-operations-environment.md`](docs/profiles/security-operations-environment.md) |

**For an assessor**

1. Choose the domain that matches the system, or start from a
   [profile](docs/profiles/index.md).
2. Work through the controls. For each, follow the *Verification Procedure* and record the
   result using the *Assessment Summary* table.
3. Where a control fails, write a finding using
   [`templates/assessment-report-template.md`](templates/assessment-report-template.md).
4. Where a finding is accepted rather than fixed, record the decision using
   [`templates/risk-acceptance-template.md`](templates/risk-acceptance-template.md).

**For a system owner**

Start with the *Required* controls of the relevant profile. They define the minimum state
that must hold for the environment to be considered secure within the stated scope.

**For a developer**

Start with the domain that covers the layer you are building. Each domain index lists the
standards it draws on, so you can see which requirements your code will be measured against
before you write it.

### Verification safety

Testing must be authorised. The project classifies every check:

| Class | Meaning | Precondition |
|---|---|---|
| Passive | Read-only inspection of configuration, logs and artefacts. | Access to the system. |
| Active | Generates traffic, sends payloads, attempts authentication. | Written authorisation, defined scope. |
| Disruptive | Could interrupt service or change state. | Maintenance window and rollback plan. |

Controls whose verification is active state the authorisation requirement in the control
body. Controls whose remediation risks locking an administrator out state the order of
operations and the rollback path.

## The assessment model

Four things are described, and this project keeps them strictly separate.

| Axis | Values |
|---|---|
| **Priority** | `Required` · `Recommended` · `Advanced` |
| **Risk** | Free text — the consequence of not meeting the requirement |
| **Applicability** | Free text — when the control binds |
| **Assessment status** | `PASS` · `FAIL` · `PARTIAL` · `NOT-TESTED` · `N/A` |

`N/A` requires a written justification. Priority is an implementation expectation — it is
not a severity, not a risk rating, and not an assessment result.

## Control identifier scheme

```text
<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>
```

| Element | Rule |
|---|---|
| `DOMAIN-CODE` | Two to five uppercase letters, mapped to one domain directory. There are **22 domain codes** for the **20 domain directories** — domain 03 is subdivided into `SRV`, `LNX` and `WND`. |
| `TOPIC-CODE` | Two to fifteen uppercase letters or digits. Vendor-specific content uses the vendor: `DB-MYSQL-001`, `CLD-AWS-001`. |
| `NNN` | Three digits, monotonically increasing, **never reused**. |

Identifiers are **append-only**. A withdrawn control is marked `Retired` in
[`docs/references/control-registry.csv`](docs/references/control-registry.csv) and points to its
successor. The registry is validated in CI.

## Official source policy

Every source is registered in
[`docs/references/source-registry.csv`](docs/references/source-registry.csv) with its current version,
publication date, verification date, lifecycle status, canonical URL and licence.

- **Standards are referenced, not reproduced.** Requirements are cited by identifier,
  version and section. OWASP ASVS identifiers are checked mechanically against the
  authoritative requirement list on every build.
- **Requirement keywords are preserved.** Where a standard says `MUST`, the control says
  `MUST`. Normative strength is not softened in paraphrase.
- **Interpretation is marked.** Where a control expresses this project's reading rather
  than a direct requirement of the standard, the reference line says so.
- **Vendor-specific guidance is separated from universal rules.** A MySQL setting is never
  presented as a PostgreSQL setting, and a vendor value is never presented as a universal
  requirement without its dependency being stated.
- **Sources are re-verified.** Each registry row carries the date it was last checked
  against the publisher.

### CIS material

CIS Controls and CIS Benchmarks are **member-gated**. This project references their control
identifiers and names only. It does not reproduce their descriptions, safeguard text,
assessment procedures or implementation guidance, and it does not publish derivative content
derived from them. A CIS Benchmark citation gives the benchmark name and the canonical
CIS URL (for example `CIS Benchmarks, Microsoft Windows Server —
https://www.cisecurity.org/cis-benchmarks`); the verification date is recorded in the
source registry, not in each citation, and no CIS text is reproduced.

## Licensing

This repository uses a **split licensing model**. It does not have a single licence over the
whole tree.

| Component | Path | Licence |
|---|---|---|
| Project-authored documentation, checklists, profiles, mappings, templates, repository documentation | `docs/`, `docs/profiles/`, `docs/mappings/`, `docs/references/` (except `docs/references/vendor/`), `templates/`, root Markdown files | **CC BY-SA 4.0** |
| Original Python scripts, validators and tooling | `scripts/`, `tests/` | **Apache-2.0** |
| Project configuration and CI artefacts | `.github/`, `VERSION`, `mkdocs.yml`, `requirements-dev.txt`, `requirements-audit.txt`, `requirements-dev.lock`, `requirements-audit.lock`, `pytest.ini`, listed dotfiles | **Apache-2.0** |
| Brand logo SVGs | `assets/brand/` | **All rights reserved** (brand/trademark asset; unmodified display only, per organization [`TRADEMARK.md`](https://github.com/NaaBTech/.github/blob/main/TRADEMARK.md)) |
| Generated catalog export (from the CC BY-SA 4.0 documentation) | `dist/catalog/` (`catalog.json`, `controls.csv`, `controls.xlsx`, `mappings.csv`) | **CC BY-SA 4.0** |
| Licence/notice documents | `LICENSE`, `NOTICE`, `LICENSES/README.md` | **CC BY-SA 4.0** |
| Unmodified licence texts | `LICENSES/CC-BY-SA-4.0.txt`, `LICENSES/Apache-2.0.txt` | **Their own terms** |
| Vendored OWASP ASVS 5.0.0 requirement export | `docs/references/vendor/` | **CC BY-SA 4.0** (upstream terms, unmodified) |
| Referenced external standards | not redistributed | **their respective licences** |

Complete licence texts are in [`LICENSES/`](LICENSES/) (see [`LICENSES/README.md`](LICENSES/README.md)). Per-component scope is in
[`LICENSE`](LICENSE); attribution requirements are in [`NOTICE`](NOTICE) and
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

**This project does not claim a single licence for the whole repository.** The two licences
were chosen for the nature of each artefact: CC BY-SA 4.0 suits documentation that is
intended to be shared and adapted while keeping derivatives open; Apache-2.0 suits tooling
because it is permissive and carries an explicit patent grant.

**No claim of certification.** This repository provides assessment guidance. It does not
certify or attest that any system is compliant with any standard, and a mapping is a
traceability record, not an audit result.

## Documentation website

Built with **MkDocs** and the **Material for MkDocs** theme, with client-side search,
generated navigation, and syntax highlighting. File names and identifiers are
language-neutral so a future translation — including Persian — can be added without
restructuring the English content tree (no locale directory exists today; see
`CONTRIBUTING.md`). Markdown remains the single source of truth; no content is duplicated
into website-only files.

```text
py -3 -m pip install --require-hashes -r requirements-dev.lock
py -3 -m mkdocs serve      # local preview
py -3 -m mkdocs build --strict
```

The live documentation site is published via GitHub Pages at
<https://naabtech.github.io/naab-security-checklist/>.

### Machine-readable catalog export

Export all `2,165` controls (11-field model), `304` checklists, `23` profiles, `808`
mappings, and `255` registered sources to `catalog.json`, `controls.csv`,
`controls.xlsx` (Excel workbook with Controls and Mappings sheets), and
`mappings.csv`:

```text
py -3 scripts/export-catalog.py --out-dir dist/catalog
```

The build output is written to `site/` (and catalog exports to `dist/`).

## Repository layout

```text
naab-security-checklist/
├── README.md                  # this file
├── CONTRIBUTING.md            # contribution process and review expectations
├── CODE_OF_CONDUCT.md         # community expectations
├── SECURITY.md                # how to report a security issue
├── CHANGELOG.md               # release history
├── AGENTS.md                  # instructions for AI coding agents
├── LICENSE                    # split-licence summary
├── NOTICE                     # Apache-2.0 notice and third-party scope
├── THIRD_PARTY_NOTICES.md     # external sources, licences, redistribution terms
├── LICENSES/                  # complete licence texts
├── GITHUB-PUBLICATION.md      # GitHub/Pages publication guide
├── mkdocs.yml                 # documentation site configuration
├── requirements-dev.txt       # direct development dependencies
├── requirements-dev.lock      # SHA-256 hash-pinned lockfile for CI installs
├── requirements-audit.txt     # pip-audit pin
├── requirements-audit.lock    # SHA-256 hash-pinned lockfile for pip-audit
├── pytest.ini                 # test runner configuration
├── dist/                      # tracked catalog export (dist/catalog/: catalog.json, controls.csv, controls.xlsx, mappings.csv)
├── templates/                 # checklist, control, report and memo templates
├── scripts/                   # validator, link checker, exporter, build helpers
│   └── naabcheck/             # shared validation library
├── tests/                     # automated tests
│   └── fixtures/              # deliberately imperfect validator fixtures
├── .github/                   # issue templates, PR template, CI workflows
└── docs/                      # documentation site source
    ├── index.md               # site home
    ├── 00-overview/           # scope, assessment model, authoring guide, roadmap
    │   └── decisions/         # architecture decision records (ADR-001…008)
    ├── 01-governance-risk/    # 20 security domains
    ├── 02-network-security/
    │   …
    ├── 20-ai-security/
    ├── profiles/              # environment and technology profiles
    ├── mappings/              # standards cross-reference files
    ├── references/            # source registry, control registry, vendored export
    └── assets/                # documentation site assets
```

> **Why `profiles/`, `mappings/` and `references/` live under `docs/` but `templates/` does
> not.** MkDocs requires the documentation source to be a subdirectory of the
> configuration file, and every navigation entry to be a file inside it — so
> everything the site serves lives under `docs/`. `templates/` is the exception: MkDocs
> reserves the name `templates/` for theme template overrides, which would silently
> exclude the checklist templates from the site. It therefore stays at the repository
> root, as does every root governance document. No content is duplicated anywhere.

## Validation and CI

The validator is the project's quality gate. It checks:

| Check | Severity |
|---|---|
| Repository structure and required files | error |
| All 20 domain index pages present and substantive | error |
| Control identifier uniqueness, format and domain-code validity | error |
| Control identifier registered in the append-only registry | error |
| Checklist structure and the eight required sections | error |
| Checklist metadata completeness | error |
| All eleven required control fields present and non-empty | error |
| Priority, verification type, assessment status and mapping relationship enumerations | error |
| Internal link resolution | error |
| Control identifier references resolve to a defined or reserved control | error |
| ASVS citations verified against the authoritative 5.0.0 requirement list | error |
| Mapping integrity, including notes on `Partial` and `Related` rows | error |
| Source registry completeness and status values | error |
| External URLs recorded in the source registry | warning |
| Markdown hygiene — trailing whitespace, tabs, line length | warning |
| Filename conventions | error |
| Orphaned documents | warning |

Run it locally:

```text
py -3 scripts/validate-checklists.py --strict
```

On Linux, macOS and GitHub Actions, use `python3` in place of `py -3`.

Run the tests:

```text
py -3 -m pytest tests -q
```

### Continuous integration

| Workflow | Trigger | Purpose |
|---|---|---|
| `validate.yml` | push (all branches), pull request, `workflow_dispatch` | Strict repository validation |
| `lint-markdown.yml` | push (all branches), pull request, `workflow_dispatch` | Markdown linting |
| `links.yml` | schedule, `workflow_dispatch` | External link liveness |
| `docs-build.yml` | push to `main` only, `workflow_dispatch` | Strict documentation build and Pages deploy |
| `codeql.yml` | push to `main` only, pull request, schedule, `workflow_dispatch` | CodeQL analysis of the Python tooling |
| `security.yml` | push to `main` only, pull request, schedule, `workflow_dispatch` | Secret scanning, vulnerability scanning and workflow lint (reusable workflows) |
| `scorecard.yml` | push to `main` only, schedule, `workflow_dispatch`, branch-protection-rule | OpenSSF Scorecard supply-chain analysis (public repositories) |
| `first-interaction.yml` | issue opened, `pull_request_target` opened | Welcome message for first-time contributors |
| `labeler.yml` | `pull_request_target` | Automatic pull-request labels from changed files |
| `auto-merge.yml` | `pull_request_target` | Org reusable Dependabot auto-merge gate (patch and `>=1.0` minor updates after named required checks pass) |

All workflows run with minimal permissions (`contents: read` by default), third-party
actions are pinned to reviewed commit SHAs, and no pull request can execute code with
write permissions.

## Contributing

Contributions are welcome — content, corrections, tooling and issue reports. Use
[GitHub Discussions](https://github.com/NaaBTech/naab-security-checklist/discussions) for
questions and review coordination, and see
[`CONTRIBUTING.md`](CONTRIBUTING.md) for the process, the authoring standards
([`docs/00-overview/contributing-checklist.md`](docs/00-overview/contributing-checklist.md))
and the review expectations.

By contributing you agree that your contribution is licensed under the terms that apply to
its component type.

## Security reporting

Do not open a public issue for a security defect in this repository's content. Follow
[`SECURITY.md`](SECURITY.md) to report it privately to the maintainers.

For a security defect in a system that these checklists assess, use your organisation's
normal vulnerability disclosure process.

## Project status

**Pre-release (`0.10.0-draft`, Public Repository) — All 20 Domains Authoring Complete (Draft / Authoring Complete)**
*(304 security checklists, 23 profiles — 13 environment and 10 technology — 327 security documents, 2,165 controls).*

The foundation, **all twenty security domains (`01`–`20`)**, twenty-three profiles, and nine
standards mapping files (`808` rows) are authored and validated:

- **Phase 2 (Core Domains 02–06):** Network Security (17 checklists, 163 controls),
  Server & OS Security (30 checklists, 231 controls), Web Application Security (38 checklists,
  312 controls), API & Web Services Security (20 checklists, 140 controls), and Database
  Security (15 universal checklists + 6 vendor profiles, 147 controls).
- **Phase 3 Complete (Domains 01, 07–20):** Governance, Risk & Compliance (12 checklists,
  72 controls), Cloud Security (14 universal checklists + 3 provider profiles, 119 controls),
  Container & Orchestration Security (17 checklists, 119 controls), DevSecOps & Software
  Development Security (17 checklists, 119 controls), Identity & Access Management (12 checklists,
  72 controls), Data Protection & Privacy (10 checklists, 60 controls), Cryptography & Secrets
  Management (10 checklists, 60 controls), Logging, Monitoring & SIEM (12 checklists, 72 controls),
  Backup, Recovery & Disaster Recovery (11 checklists, 66 controls), Incident Response (12 checklists,
  72 controls), Email, DNS & Domain Security (13 checklists, 77 controls), Endpoint Security
  (11 checklists, 66 controls), Mobile Security (11 checklists, 66 controls), Physical Security
  (9 checklists, 54 controls), and Artificial Intelligence Security (13 checklists, 78 controls).
- **Phase 4 (Profiles & Mappings — CIS pending):** All 13 composite environment profiles and
  10 technology profiles authored (`Draft / Authoring Complete`); 9 mapping CSVs (`owasp-asvs.csv`,
  `owasp-top10.csv`, `owasp-api-top10.csv`, `owasp-wstg.csv`, `owasp-masvs.csv`,
  `owasp-llm-top10.csv`, `nist-csf.csv`, `nist-sp-800-53.csv`, `nist-ssdf.csv`; `808` rows)
  active. Only member-gated CIS safeguard mappings remain planned.

The control registry contains **2,165** registered identifiers (`2,165` Draft controls, `0`
remaining reserved identifiers), backed by **255** verified authoritative sources (`Required`:
1,786 · `Recommended`: 348 · `Advanced`: 31; `Manual`: 1,020 · `Automated`: 902 · `Hybrid`: 243).
Every authored control carries all eleven required fields, a verification procedure, expected
result, evidence requirement, remediation guidance, and traceable reference. The repository
is public with GitHub Pages live at <https://naabtech.github.io/naab-security-checklist/>;
all checklists and profiles remain at `Draft / Authoring Complete` (no `v1.0.0` release tag)
until independent technical reviews promote checklists to `Published`.

Independent technical review (`Authoring Complete` → `Technical Review` → `Published`) and
member-gated CIS mappings follow next.

## Roadmap

See [`docs/00-overview/roadmap.md`](docs/00-overview/roadmap.md) for the full plan, the
per-phase scope and the maintenance model.

## For AI coding agents

This repository is designed to be continued by any AI coding agent. Start by reading:

- [`AGENTS.md`](AGENTS.md) - agent instructions and development rules.
- [`docs/00-overview/project-status.md`](docs/00-overview/project-status.md) - current state.
- [`docs/00-overview/project-handover.md`](docs/00-overview/project-handover.md) - handover document.

Do not assume previous conversation context is available.

---

*Licensed under a split model: documentation under CC BY-SA 4.0, tooling under Apache-2.0.
Third-party material retains its original licence — see [`LICENSE`](LICENSE) and
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).*

## More from NaaB Tech

- [NaaB Tools](https://naabtools.ir) — browser-based everyday and developer tools.
- [NaaB Gate](https://github.com/NaaBTech/naab-gate) — lightweight web request firewall for Apache and Nginx.
- [NaaB SysCheck](https://github.com/NaaBTech/naab-syscheck) — single-file PHP server and hosting diagnostics.
- [NaaB Smurf](https://github.com/NaaBTech/naab-smurf) — explainable Dota 2 draft workbench.

---

Part of [NaaB Tech](https://github.com/NaaBTech).
