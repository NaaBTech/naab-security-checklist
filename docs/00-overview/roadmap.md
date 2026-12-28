# Roadmap

This document records the development phases of NaaB Security Checklist, what is in scope for
each, and what remains.

## Principles

1. **Quality over quantity.** A smaller number of controls that are technically accurate,
   verifiable and traceable is worth more than a large number of generic entries. No
   checklist is published to inflate a count.
2. **No placeholder content.** An empty checklist file, or one whose controls contain
   filler, is a defect. Domain indexes state honest development status instead.
3. **Stable identifiers.** A published control identifier is never reused and never
   reassigned. The registry is append-only.
4. **Verify before publishing.** A checklist moves to `Published` only after it passes the
   validator, its references are confirmed against the original source, and it has been
   technically reviewed.

## Phase 0 — Discovery and Architecture ✅

**Status: complete.**

- Environment discovery and toolchain confirmation.
- Verification of every primary source, including confirmation that several commonly cited
  versions had been superseded (OWASP Top 10 2021 → 2025, ASVS 4.x → 5.0.0, WSTG → v4.2,
  MASVS 1.x → 2.1.0, RFC 8446 → RFC 9846, SP 800-61r2 → r3, SSDF 1.0 → 1.1).
- Control identifier scheme, four-axis assessment model, checklist template, reference
  management approach, validation strategy, CI design and website architecture.

Deliverable: [`phase-0-architecture.md`](phase-0-architecture.md).

## Phase 1 — Repository Foundation ✅

**Status: complete.**

- Directory structure for all 20 domains, plus profiles, mappings, references, templates,
  scripts, tests and GitHub configuration.
- Root `README.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `CHANGELOG.md`.
- Split licensing model with complete licence texts, `NOTICE` and `THIRD_PARTY_NOTICES.md`.
- Seeded source registry and append-only control registry.
- The OWASP ASVS 5.0.0 machine-readable requirement export, vendored unmodified.
- Checklist, control, assessment report and risk acceptance templates.
- Python validation tooling with automated tests.
- GitHub Actions workflows for validation, Markdown linting, link checking, documentation
  build and CodeQL.
- MkDocs with Material for MkDocs and generated navigation. (Language-neutral file names
  and identifiers keep a future translation possible; no locale directory exists.)
- Index page for each of the 20 domains, with scope, planned checklists, relevant standards
  and honest development status.

No security checklist content is published in this phase.

## Phase 2 — Core Security Checklists ✅

**Status: authoring complete (at `Draft / Authoring Complete`, awaiting independent technical review).**
**Five** core domains received full-depth development across checklists and vendor profiles,
every control carrying all eleven required fields, verification procedures, expected results,
evidence requirements, remediation guidance and authoritative references.

| Priority | Domain | Index | State |
|---|---|---|---|
| 1 | Network Security | [`../02-network-security/index.md`](../02-network-security/index.md) | 17 checklists (+ 1 profile), 163 controls — Draft / Authoring Complete |
| 2 | Server & OS Security (Linux and Windows) | [`../03-server-os-security/index.md`](../03-server-os-security/index.md) | 30 checklists, 231 controls — Draft / Authoring Complete |
| 3 | Web Application Security | [`../04-web-application-security/index.md`](../04-web-application-security/index.md) | 38 checklists, 312 controls — Draft / Authoring Complete |
| 4 | API & Web Services Security | [`../05-api-web-services-security/index.md`](../05-api-web-services-security/index.md) | 20 checklists, 140 controls — Draft / Authoring Complete |
| 5 | Database Security | [`../06-database-security/index.md`](../06-database-security/index.md) | 15 checklists + 6 profiles, 147 controls — Draft / Authoring Complete |

Within each domain, the index lists the complete set of checklists and their identifiers.

**Deliverable per checklist:** a document that passes the strict validator, whose references
have been confirmed against the original source, and whose controls are verified before review.

## Phase 3 — Advanced Security Domains

**Status: authoring complete (all 20 domains).** All fifteen Phase 3 domains (`01`, `07`–`20`)
are now authored at `Draft / Authoring Complete` alongside Phase 2 (`02`–`06`), totalling
**2,165 cumulative controls** across Domains `01`–`20`. Independent technical review is required
before promoting any checklist to `Published`.

**Domain accounting.** The knowledge base has **20 security domains** in total. **5** are
developed at full depth in Phase 2 and **15** follow in Phase 3. No domain is merged into
another and none is omitted: every one of the 20 has its own directory and its own index
page, and the two phases together account for all 20.

| Phase | Domains | Count |
|---|---|---|
| Phase 2 | 02, 03, 04, 05, 06 | 5 |
| Phase 3 | 01, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20 | 15 |
| **Total** | | **20** |

| Domain | Index | State |
|---|---|---|
| 01 · Governance, Risk & Compliance | [`../01-governance-risk/index.md`](../01-governance-risk/index.md) | Draft / Authoring Complete (12 checklists, 72 controls) |
| 07 · Cloud Security | [`../07-cloud-security/index.md`](../07-cloud-security/index.md) | Draft / Authoring Complete (14 checklists + 3 profiles, 119 controls) |
| 08 · Container & Orchestration Security | [`../08-container-orchestration-security/index.md`](../08-container-orchestration-security/index.md) | Draft / Authoring Complete (17 checklists, 119 controls) |
| 09 · DevSecOps & Software Development Security | [`../09-devsecops-security/index.md`](../09-devsecops-security/index.md) | Draft / Authoring Complete (17 checklists, 119 controls) |
| 10 · Identity & Access Management | [`../10-identity-access-security/index.md`](../10-identity-access-security/index.md) | Draft / Authoring Complete (12 checklists, 72 controls) |
| 11 · Data Protection & Privacy | [`../11-data-privacy-security/index.md`](../11-data-privacy-security/index.md) | Draft / Authoring Complete (10 checklists, 60 controls) |
| 12 · Cryptography & Secrets Management | [`../12-cryptography-secrets/index.md`](../12-cryptography-secrets/index.md) | Draft / Authoring Complete (10 checklists, 60 controls) |
| 13 · Logging, Monitoring & SIEM | [`../13-logging-monitoring/index.md`](../13-logging-monitoring/index.md) | Draft / Authoring Complete (12 checklists, 72 controls) |
| 14 · Backup, Recovery & Disaster Recovery | [`../14-backup-disaster-recovery/index.md`](../14-backup-disaster-recovery/index.md) | Draft / Authoring Complete (11 checklists, 66 controls) |
| 15 · Incident Response | [`../15-incident-response/index.md`](../15-incident-response/index.md) | Draft / Authoring Complete (12 checklists, 72 controls) |
| 16 · Email, DNS & Domain Security | [`../16-email-dns-domain-security/index.md`](../16-email-dns-domain-security/index.md) | Draft / Authoring Complete (13 checklists, 77 controls) |
| 17 · Endpoint Security | [`../17-endpoint-security/index.md`](../17-endpoint-security/index.md) | Draft / Authoring Complete (11 checklists, 66 controls) |
| 18 · Mobile Security | [`../18-mobile-security/index.md`](../18-mobile-security/index.md) | Draft / Authoring Complete (11 checklists, 66 controls) |
| 19 · Physical Security | [`../19-physical-security/index.md`](../19-physical-security/index.md) | Draft / Authoring Complete (9 checklists, 54 controls) |
| 20 · Artificial Intelligence Security | [`../20-ai-security/index.md`](../20-ai-security/index.md) | Draft / Authoring Complete (13 checklists, 78 controls) |

Domains 10 (Identity & Access Management), 13 (Logging, Monitoring & SIEM) and 14 (Backup,
Recovery & Disaster Recovery) were sequenced after the five Phase 2 domains and are now
authored at `Draft / Authoring Complete`.

## Phase 4 — Profiles and Standards Mappings

**Status: complete for authored domains (CIS member-gated mappings pending).** All 13 composite
environment profiles and 10 technology profiles are authored at `Draft / Authoring Complete`;
9 standards mapping files (`808` rows) cover all twenty authored domains (`01`–`20`, including
full 20-domain coverage in `nist-csf.csv` and `nist-sp-800-53.csv`, Domain 05 in the OWASP
files, Domain 18 in `owasp-masvs.csv`, and Domain 20 in `owasp-llm-top10.csv`;
`cis-controls.csv` and `cis-benchmarks.csv` remain planned pending CIS safeguard verification).

### Environment and technology profiles

| Profile | Scope |
|---|---|
| `production-server` | A general-purpose production server |
| `internet-facing-web-application` | A web application reachable from the internet |
| `public-api-service` | A documented, publicly consumed API |
| `linux-production-server` | A Linux production host |
| `windows-production-server` | A Windows Server production host |
| `enterprise-network` | An enterprise internal network |
| `cloud-environment` | A public cloud environment |
| `saas-multi-tenant-platform` | A multi-tenant SaaS platform |
| `docker-host` | A host running Docker workloads |
| `kubernetes-cluster` | A Kubernetes cluster |
| `production-database` | A production database platform |
| `cicd-environment` | A CI/CD environment |
| `security-operations-environment` | A SOC or security operations platform |

A profile names its target environment, the domains it draws from, required, recommended and
advanced controls, important dependencies between controls, and the **original control
identifiers** it references. It never restates control text.

### Standards mappings

| File | Standard |
|---|---|
| `owasp-asvs.csv` | OWASP Application Security Verification Standard v5.0.0 |
| `owasp-top10.csv` | OWASP Top 10:2025 |
| `owasp-api-top10.csv` | OWASP API Security Top 10:2023 |
| `owasp-wstg.csv` | OWASP Web Security Testing Guide v4.2 |
| `owasp-masvs.csv` | OWASP MASVS v2.1.0 |
| `owasp-llm-top10.csv` | OWASP Top 10 for LLM and GenAI Applications 2025 |
| `nist-csf.csv` | NIST Cybersecurity Framework 2.0 |
| `nist-sp-800-53.csv` | NIST SP 800-53 Rev. 5 Release 5.2.0 |
| `nist-ssdf.csv` | NIST SP 800-218 SSDF v1.1 |
| `cis-controls.csv` | CIS Controls v8.1 — identifiers only |
| `cis-benchmarks.csv` | CIS Benchmarks — alignment only |

## Phase 5 — Final Quality Review

**Status: ready to start.** All 20 domains (`01`–`20`) are authored at
`Draft / Authoring Complete` and pass all 8 automated validation gates; independent human
technical review and CIS member-gated mapping verification remain pending. Track review
sign-off in `docs/00-overview/technical-review-tracker.md`.

- Every expected directory and index page exists and is reachable.
- Every published checklist follows the standard template.
- Control identifiers are unique and registry-consistent.
- Important recommendations have traceable references.
- Official links resolve.
- Markdown is clean and internal links work.
- CI workflows pass.
- The documentation site builds with `--strict`.
- No placeholder content is presented as complete documentation.
- Contribution and maintenance instructions are clear.

The phase produces a development report recording completed domains, published checklists,
control counts, standards referenced, validation results, known limitations and remaining
roadmap items.

## Maintenance beyond the initial release

- **Source re-verification.** Every source in the registry carries a verification date.
  Sources are re-checked on a schedule and immediately when a successor version is
  announced.
- **Deprecation handling.** When a source is superseded, affected controls are updated and
  the change is recorded in `CHANGELOG.md`. Identifiers are preserved.
- **Deprecation notices.** Where a control cites a source that is `obsolete` or
  `under-review` in the registry, the reference line says so.
- **Translations.** No locale directory exists today. Because file names and identifiers
  are language-neutral, a translation — including Persian — can be added later without
  restructuring the English content tree.
