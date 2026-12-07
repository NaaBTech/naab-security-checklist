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
| 10 — Identity & Access Management | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 12 — Cryptography & Secrets Management | Draft / Authoring Complete | 10 | 0 | 10 | 60 |
| 13 — Logging, Monitoring & SIEM | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| 14 — Backup, Recovery & Disaster Recovery | Draft / Authoring Complete | 11 | 0 | 11 | 66 |
| 15 — Incident Response | Draft / Authoring Complete | 12 | 0 | 12 | 72 |
| Environment Profiles (`docs/profiles/`) | Draft / Authoring Complete | 0 | 13 | 13 | — |
| Other domains (01, 11, 16–20) | Planned | 0 | 0 | 0 | 0 |
| **Total** | | **225** | **23** | **248** | **1692** |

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

- Security checklist documents: 225
- Profiles: 23 (13 composite environment profiles + 10 technology profiles)
- Total security documents: 248
- Defined controls: 1692
- Reserved identifiers: 0 (`IAM-MFA-001` promoted)
- Total registered identifiers: 1692
- Retired identifiers: 0
- References: 202
- Mapping rows: 424 across 7 CSV files (`owasp-asvs.csv`, `owasp-top10.csv`, `owasp-api-top10.csv`,
  `owasp-wstg.csv`, `nist-csf.csv`, `nist-sp-800-53.csv`, `nist-ssdf.csv`)
- Automated tests: 103
- Control registry: 1692 rows (1692 defined + 0 reserved)

## F. Known Limitations

1. Seven domains remain planned (`01`, `11`, `16`–`20`).
2. `owasp-masvs.csv`, `cis-controls.csv`, and `cis-benchmarks.csv` remain planned pending Domain 18 and
   CIS member-gated safeguard verification.
3. Earlier Phase 0–3 bootstrap commits retain `.invalid` email attribution in Git history (current local
   `git config user.email` is valid).
4. Repository remains private (`0.10.0-draft`) until all domains are complete and independent
   technical reviews promote checklists to `Published`.

## G. Next Development Steps

1. Independent technical review of Domains 02–10 and 12–15 (`Authoring Complete` → `Technical Review` → `Published`).
2. Phase 3 (continued): Domain 11 — Data Protection & Privacy (`11-data-privacy-security/`), then Domains `16`–`20` and `01`.
3. Continue expanding cross-standard mappings (`cis-*`, `owasp-masvs.csv`) as remaining domains are authored.

## H. How to Start With a New Agent

1. Read `AGENTS.md`.
2. Read `docs/00-overview/project-status.md`.
3. Run `git status` and `git log`.
4. Run the full validation suite.
5. Read `docs/00-overview/registry-reconciliation.md` for historical Domain 02–04 reconciliation details.
6. Read `docs/00-overview/contributing-checklist.md` for authoring standards.
7. Proceed to Domain 11 (`11-data-privacy-security/`) for continued Phase 3 development.

## Key Files

- `AGENTS.md` — Agent instructions
- `docs/00-overview/project-status.md` — Current status
- `docs/00-overview/registry-reconciliation.md` — Control count reconciliation
- `docs/00-overview/contributing-checklist.md` — Authoring standards
- `docs/00-overview/phase-0-architecture.md` — Architecture
