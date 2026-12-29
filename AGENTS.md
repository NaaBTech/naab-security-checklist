# AGENTS.md — NaaB Security Checklist

This file is the primary instruction set for any AI coding agent working on this
repository. Read it before making changes.

## Project Identity

- **Project name:** NaaB Security Checklist
- **Repository name:** `naab-security-checklist`
- **Mission:** A comprehensive, open-source security checklist repository covering
  20 security domains. Each checklist provides verifiable security requirements
  with assessment procedures, evidence requirements, and remediation guidance.
- **Documentation language:** English
- **Intended users:** Security engineers, auditors, developers, and AI agents
  performing security assessments.
- **Open-source objectives:** Freely available, community-contributable,
  traceable to authoritative standards (OWASP, NIST, IETF, CIS).

## Repository Architecture

```text
docs/           Documentation and checklists
  00-overview/  Project overview, architecture, contributing guide, handover docs
  01-governance-risk/   Domain 01 (12 checklists, 72 controls)
  02-network-security/  Domain 02 checklists (17 checklists, 163 controls)
  03-server-os-security/ Domain 03 checklists (30 checklists, 231 controls)
  04-web-application-security/ Domain 04 checklists (38 checklists, 312 controls)
  05-api-web-services-security/ Domain 05 checklists (20 checklists, 140 controls)
  06-database-security/ Domain 06 (15 checklists + 6 profiles, 147 controls)
  07-cloud-security/    Domain 07 (14 checklists + 3 profiles, 119 controls)
  08-container-orchestration-security/ Domain 08 (17 checklists, 119 controls)
  09-devsecops-security/ Domain 09 (17 checklists, 119 controls)
  10-identity-access-security/ Domain 10 (12 checklists, 72 controls)
  11-data-privacy-security/ Domain 11 (10 checklists, 60 controls)
  12-cryptography-secrets/ Domain 12 (10 checklists, 60 controls)
  13-logging-monitoring/ Domain 13 (12 checklists, 72 controls)
  14-backup-disaster-recovery/ Domain 14 (11 checklists, 66 controls)
  15-incident-response/ Domain 15 (12 checklists, 72 controls)
  16-email-dns-domain-security/ Domain 16 (13 checklists, 77 controls)
  17-endpoint-security/ Domain 17 (11 checklists, 66 controls)
  18-mobile-security/   Domain 18 (11 checklists, 66 controls)
  19-physical-security/ Domain 19 (9 checklists, 54 controls)
  20-ai-security/       Domain 20 (13 checklists, 78 controls)
  mappings/     Standards mapping CSVs (ASVS, OWASP Top 10/API/WSTG/MASVS/LLM, CSF, 800-53, SSDF)
  profiles/     Environment profiles (13) + the Cisco technology profile here;
                6 database and 3 cloud technology profiles live in Domains 06/07
                (23 profiles in total — see Current State below)
  references/   Control registry, source registry, vendor ASVS data
templates/      Checklist and document templates
scripts/        Validation and build tools
tests/          Automated tests
.github/        GitHub Actions workflows
LICENSES/       License files
```

## Mandatory Development Rules

1. **Control ID scheme:** `<DOMAIN-CODE>-<TOPIC-CODE>-<NNN>` (e.g., `WEB-AUTH-001`).
   Topic codes are 2-15 uppercase letters or digits.
2. **Append-only registry:** Control IDs are never reused, renamed, or deleted.
3. **Checklist document ID:** Domain and topic code without numeric suffix
   (e.g., `WEB-AUTH`).
4. **Four-axis assessment model:** Priority (Required/Recommended/Advanced),
   Risk (free text), Applicability (free text), and Assessment Status
   (PASS/FAIL/PARTIAL/NOT-TESTED/N/A), with Verification Type
   (Manual/Automated/Hybrid) and Review State (Authoring In Progress/Authoring
   Complete/Technical Review/Published).
5. **Reference verification:** Every URL cited must be registered in
   `docs/references/source-registry.csv`. ASVS citations are verified against
   the vendored requirement list.
6. **External licensing:** CC BY-SA 4.0 for documentation, Apache 2.0 for scripts.
   Third-party materials retain their original licenses.
7. **ASVS mapping:** ASVS 5.0.0 is the primary source for web application
   security requirements. Every ASVS citation must name a real requirement ID.
8. **Publication lifecycle:** Draft → Authoring Complete → Technical Review →
   Published. Passing automated validation does not promote a checklist.
9. **Technical review:** Required before publication. Automated tests are not
   a substitute.
10. **Validation:** Run all gates after every meaningful change.

## Development Commands

### Windows

```bash
py -3 scripts/validate-checklists.py --strict
py -3 -m pytest tests -q
py -3 -m mkdocs build --strict
py -3 scripts/check-markdown.py
py -3 scripts/check-links.py
py -3 scripts/build-registry.py --check
py -3 scripts/build-nav.py --check
py -3 scripts/check-workflows.py
```

### Linux / macOS

```bash
python3 scripts/validate-checklists.py --strict
python3 -m pytest tests -q
python3 -m mkdocs build --strict
python3 scripts/check-markdown.py
python3 scripts/check-links.py
python3 scripts/build-registry.py --check
python3 scripts/build-nav.py --check
python3 scripts/check-workflows.py
```

### Dependencies

- Python 3.11+ (tested on 3.14; the floor is set by mkdocs-material 9.8.2, which requires >=3.11)
- Install: `pip install -r requirements-dev.txt`
- MkDocs with Material theme
- Node.js/`npx` for markdownlint-cli2 (for Markdown lint; fetched at run time at the
  pinned version in `scripts/check-markdown.py`)

## Agent Operating Rules

1. Read `AGENTS.md` before making changes.
2. Read `docs/00-overview/project-status.md` and `project-handover.md`.
3. Inspect current Git state (`git status`, `git log`).
4. Understand the control registry before allocating IDs.
5. Verify sources before creating security recommendations.
6. Preserve existing control identifiers.
7. Run validation after every meaningful change.
8. Never silently lower validation standards.
9. Never mark a checklist Published merely because automated tests pass.
10. Request approval before major architectural changes.
11. Never assume previous conversation context is available.
12. All 20 domains (`01`–`20`) are authored at `Draft / Authoring Complete`. Present a
    completion report before major next phases (independent technical review / publication).

## Current State

- **Branch:** `main`
- **Domains complete:** All 20 of 20 (`01`–`20`, all at Draft/Authoring Complete)
- **Domain in progress:** None (all 20 domains authored)
- **Total security documents:** 327 (304 checklists + 23 profiles: 13 environment, 10 technology)
- **Total controls:** 2165 defined (2165 registered in append-only registry)
- **Reserved identifiers:** 0
- **Next task:** Independent technical review (`Authoring Complete` → `Technical Review` → `Published`) and CIS member-gated mappings
