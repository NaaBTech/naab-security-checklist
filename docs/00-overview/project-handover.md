# Project Handover — NaaB Security Checklist

## A. Project Overview

NaaB Security Checklist is an open-source repository of security checklists
covering 20 security domains. Each checklist provides verifiable security
requirements with assessment procedures, evidence requirements, and remediation
guidance. The repository is designed to be usable by security engineers,
auditors, developers, and AI agents.

## B. Current Project State

| Domain | Status | Checklists | Profiles | Total Docs | Controls |
|---|---|---:|---:|---:|---:|
| 02 — Network Security | Draft / Authoring Complete | 17 | 1 | 18 | 163 |
| 03 — Server & OS Security | Draft / Authoring Complete | 30 | 0 | 30 | 231 |
| 04 — Web Application Security | Draft / Authoring Complete | 38 | 0 | 38 | 312 |
| 05 — API & Web Services Security | Draft / Authoring Complete | 20 | 0 | 20 | 140 |
| 06 — Database Security | Draft / Authoring Complete | 15 | 6 | 21 | 147 |
| 07 — Cloud Security | Draft / Authoring Complete | 14 | 3 | 17 | 119 |
| 08 — Container & Orchestration Security | Draft / Authoring Complete | 17 | 0 | 17 | 119 |
| 09 — DevSecOps & Software Development Security | Draft / Authoring Complete | 17 | 0 | 17 | 119 |
| Other domains (01, 10–20) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **168** | **10** | **178** | **1350** |

No domain is Published. All require independent technical review.

## C. Development History

| Commit | Description |
|---|---|
| `8db9e6a` | Establish repository foundation (Phase 0 + Phase 1) |
| `54a69f8` | Resolve Phase 1 preflight review findings |
| `278f098` | Publish Domain 02 — Network Security |
| `46b5969` | Correct Domain 02 lifecycle + add Layer 2 switching coverage |
| `bcea9c3` | Publish Domain 03 — Server & OS Security |
| `784a5b4` | Publish Domain 04 — Web Application Security |
| `e32e918` | Publish Domain 05 — API & Web Services Security |
| `552beee` | Publish Domain 06 — Database Security |
| `1aaa723` | Author Domain 07 Batch 1 (Architecture, Identity & Governance) |
| `b9598e2` | Author Domain 07 Batch 2 (Infrastructure, Network & Workloads) |
| `f7f3303` | Author Domain 07 Batch 3 (Data Protection, Operations & Exposure) |
| `3e68dfc` | Author Domain 07 Batch 4 (Cloud Profiles & Governance) |
| `1dcd361` | Align SCC baseline with Premium tier and clarify provider prerequisites |
| `7521140` | Author Domain 08 Batch 1 (Docker, image, runtime, and isolation) |
| `8ac7512` | Author Domain 08 Batch 2 (Network, registry, signing, vulnerability, supply chain) |
| `0fad924` | Author Domain 08 Batch 3 (Kubernetes security, RBAC, PSS, admission control) |
| `6ff656d` | Author Domain 08 Batch 4 (Network policies, secrets, audit logging, runtime threat detection) |
| `17252e4` | Refine Domain 08 admission, PSS, SLSA, and runtime prerequisites |
| `95f35e1` | Author Domain 09 Batch 1 (SSDLC, secure coding, source code, git repository) |
| `748fd55` | Author Domain 09 Batch 2 (Code review, secrets scanning, CI/CD, build environment) |
| `682494e` | Author Domain 09 Batch 3 (IaC, SAST, DAST, SCA security) |
| `c04509d` | Author Domain 09 Batch 4 (Dependency, SBOM, artifact, release, supply chain) |

## D. Architecture and Key Decisions

- **20 security domains**, each with its own namespace code.
- **Control ID scheme:** `<DOMAIN>-<TOPIC>-<NNN>` (e.g., `WEB-AUTH-001`).
- **Append-only registry:** IDs are never reused, renamed, or deleted.
- **Four-axis assessment model:** Priority, Status, Verification Type, Review State.
- **Lifecycle:** Draft → Authoring Complete → Technical Review → Published.
- **Reference registry:** All cited URLs registered in `source-registry.csv`.
- **ASVS mapping:** ASVS 5.0.0 is primary source for web app security.
- **Validation:** `validate-checklists.py --strict`, pytest, markdown lint, link
  checker, registry check, nav check, workflow validation, MkDocs strict build.
- **Licensing:** CC BY-SA 4.0 (docs), Apache 2.0 (scripts), original licenses
  for third-party.

See `docs/00-overview/phase-0-architecture.md` for full details.

## E. Current Statistics

- Security checklist documents: 168
- Technology profiles: 10
- Total security documents: 178
- Defined controls: 1350
- Reserved identifiers: 1
- Total registered identifiers: 1351
- Retired identifiers: 0
- References: 193
- Mapping rows: 7 (ASVS, Domain 02 only)
- Automated tests: 101
- Control registry: 1351 rows (1350 defined + 1 reserved)

## F. Known Limitations

1. 1 reserved identifier remains for future domains (`IAM-MFA-001`).
2. 10 technology profiles exist (6 database profiles + 3 cloud profiles + `cisco-catalyst-switching.md`).
3. ASVS mapping CSV has only 7 rows (Domain 02). Domain 04–09 mappings not populated.
4. Origin remote (`https://github.com/NaaBTech/naab-security-checklist.git`) is configured locally.
5. Git author email uses `.invalid` suffix.
6. Domains 01, 10–20 are planned but not authored.

## G. Next Development Steps

1. Independent technical review of Domains 02–09.
2. Phase 3 (continued): Domain 10 — Identity & Access Management (IAM).
3. Populate ASVS mapping CSV for Domains 03–09.

## H. How to Start With a New Agent

1. Read `AGENTS.md`.
2. Read `docs/00-overview/project-status.md`.
3. Run `git status` and `git log`.
4. Run the full validation suite.
5. Read `docs/00-overview/registry-reconciliation.md` for historical Domain 02–04 reconciliation details.
6. Read `docs/00-overview/contributing-checklist.md` for authoring standards.
7. Proceed to Domain 10 (`10-identity-access-security/`) for continued Phase 3 development.

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-status.md` — Current status
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
- `docs/00-overview/phase-0-architecture.md` — Architecture
