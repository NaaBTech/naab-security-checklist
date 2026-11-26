# Source Code Security Checklist

## Metadata

- **Checklist ID:** DEV-SOURCE
- **Domain:** 09 · DevSecOps & Software Development Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-22
- **Last Reviewed:** 2026-11-22
- **Review Frequency:** Annual
- **Applicable Environments:** CI/CD pipelines, source repositories, build environments, and SDLC workflows
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Source code represents an organization's core intellectual property and the foundational blueprint of its
deployed systems. Source code security encompasses repository hygiene, the systematic exclusion of sensitive
credentials, the prevention of binary bloat, the sanitization of debug comments, compliance with open-source
licensing terms, and the cryptographic verification of repository integrity. In alignment with NIST SP 800-218
(SSDF v1.1, Practice Family PW: Protect the Software) and OWASP ASVS v5.0.0, securing source code ensures that
the development environment does not become a conduit for data leakage or supply chain subversion.

Neglected source trees frequently accumulate accidental commits of private keys, hardcoded API tokens, internal
system topology notes, unapproved third-party binaries, and proprietary algorithm leaks. Furthermore, when
developer workstations or continuous integration pipelines ingest unverified source changes without tamper
detection, malicious commits can be silently introduced into release builds.

This checklist establishes mandatory controls for safeguarding source code assets. Assessment procedures verify
that comprehensive ignore files prevent accidental commit of sensitive artifacts, credentials and encryption
keys are barred from version control, compiled binaries are excluded in favor of package managers, internal
debug notes and development flags are stripped before release, open-source licenses are audited for legal
compliance, Git commit hashes and tree states are cryptographically verified, and automated DLP protections
guard against intellectual property exfiltration.

## 2. Scope

**In scope**

- Mandatory '.gitignore' Hygiene and Sensitive Asset Exclusion (`DEV-SOURCE-001`)
- Prohibition of Committed Secrets, Credentials, and Private Keys (`DEV-SOURCE-002`)
- Exclusion of Compiled Binaries, Archives, and External Artifacts (`DEV-SOURCE-003`)
- Source Code Comment, Test Stub, and Debug Flag Sanitization (`DEV-SOURCE-004`)
- Open Source License Compliance and Header Attribution (`DEV-SOURCE-005`)
- Source Code Tamper Detection and Git Commit Hash Integrity (`DEV-SOURCE-006`)
- Intellectual Property Protection and Data Loss Prevention (DLP) for Repositories (`DEV-SOURCE-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All source code repositories across all programming languages and environments.
- All source code repositories and historical commit logs.
- All source code repositories.
- All production software applications, client-side bundles, and public APIs.
- All software codebases, open-source releases, and commercial products.
- All version control systems and active Git repositories.
- All private enterprise source code repositories and version control management platforms.

## 4. Prerequisites

- **Access required:** Read-only access to SCM repository settings, branch protection rules, CI/CD
  workflow YAML, SAST/SCA/DAST consoles, artifact registries, and SDLC policy artifacts.
- **Permissions:** Repository/organization security auditor and pipeline configuration read permissions.
- **Preparation:** Inventory in-scope repositories, CI runners, build pipelines, artifact feeds, and
  deployment gates before inspection.
- **Authorisation:** Verification must be performed with written authorization of engineering and
  DevSecOps leads; active DAST/exploit validation must run exclusively in non-production environments.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DEV-SOURCE-001 Mandatory '.gitignore' Hygiene and Sensitive Asset Exclusion

- **Requirement:** Every repository MUST maintain a comprehensive, well-maintained root '.gitignore' file (and
  associated global ignore configurations) that strictly excludes local configuration files (e.g., .env,
  `*.local`), credential stores (e.g., `*.pem`, `*.key`, id_rsa), IDE metadata (e.g., .idea/, .vscode/), local build
  artifacts, temporary files, and OS metadata files (e.g., .DS_Store, Thumbs.db) from tracking.
- **Security Objective:** Prevent developers from accidentally staging and committing confidential local files,
  temporary secrets, or environment-specific configurations into shared version control.
- **Risk:** Committing local environment files (.env) or private keys immediately exposes sensitive development
  credentials to all repository collaborators and clone locations.
- **Applicability:** All source code repositories across all programming languages and environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the repository root for the presence of a '.gitignore' file:
     `test -f .gitignore && echo "Found .gitignore" || echo "Missing .gitignore"`
  2. Verify that '.gitignore' contains exclusion rules for environment and secret file patterns:
     `grep -E '(\.env|\*\.pem|\*\.key|id_rsa|\.DS_Store|\.idea)' .gitignore`
  3. Verify that tracked files in the Git index do not contain ignored file patterns:
     `git ls-files -i --exclude-standard`
- **Expected Result:** A valid '.gitignore' file exists at repository root; exclusion rules cover all standard
  sensitive file extensions; zero ignored files are actively tracked in the Git index.
- **Evidence:** Repository '.gitignore' file contents and output from 'git ls-files -i --exclude-standard'.
- **Remediation:** Add standardized language- and platform-specific ignore rules using community templates
  (e.g., gitignore.io). Untrack inadvertently committed files using 'git rm --cached <file>'.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-2, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.4.1 — <https://asvs.owasp.org/>;
  Git Documentation — <https://git-scm.com/doc>

### DEV-SOURCE-002 Prohibition of Committed Secrets, Credentials, and Private Keys

- **Requirement:** Source code files, commit messages, and repository histories MUST NOT contain plaintext secrets,
  API tokens, passwords, database credentials, or cryptographic private keys. All required runtime secrets MUST
  be injected dynamically via external secret stores (such as HashiCorp Vault, AWS Secrets Manager) or encrypted
  environment variables at execution time.
- **Security Objective:** Ensure that source code repositories contain zero sensitive credentials, preventing
  credential exposure during repository cloning, fork operations, or public leaks.
- **Risk:** Embedded secrets committed to version control are permanently recorded in Git history. Even if removed
  in subsequent commits, credentials remain retrievable by any party with read access to the repository.
- **Applicability:** All source code repositories and historical commit logs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute a local secret detection tool (such as Gitleaks or Trufflehog) across the complete Git commit history:
     `gitleaks detect --source=. --verbose --no-git=false`
  2. Verify that the scanner reports zero active secret leaks or unmitigated credentials in repository history.
  3. In automated CI, inspect workflow logs to confirm that secret scanning runs on all commits and pull requests.
- **Expected Result:** Secret scanning tools report zero findings; no API keys, private keys, or passwords exist
  in active files or historical Git commits.
- **Evidence:** Secret scanner execution report (e.g. gitleaks-report.json) and CI workflow execution logs.
- **Remediation:** Immediately revoke and rotate any exposed secret. Purge the secret from Git history using tools
  like 'git-filter-repo' or BFG Repo-Cleaner, and force-push updated branch references.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, IA-5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### DEV-SOURCE-003 Exclusion of Compiled Binaries, Archives, and External Artifacts

- **Requirement:** Source code repositories MUST NOT commit compiled binary executables, object files, shared
  libraries (`*.so`, `*.dll`, `*.dylib`), compressed archives (`*.zip`, `*.tar.gz`), or external vendor packages. All binary
  dependencies MUST be declared in standard dependency manifests and retrieved dynamically from authenticated
  package repositories during the build phase.
- **Security Objective:** Prevent untracked, unverifiable binary blobs from entering source control, maintaining
  complete auditability of all codebase components.
- **Risk:** Committing binary blobs bypasses source code review, hides potential trojan payloads or backdoors,
  bloats repository clone times, and prevents vulnerability scanners from analyzing underlying component source.
- **Applicability:** All source code repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Search the repository for compiled binary formats, libraries, and archive files:
     `git ls-files | grep -E '\.(exe|dll|so|dylib|bin|jar|war|zip|tar\.gz|7z)$'`
  2. Verify that zero binary files are tracked in the repository, with exceptions only for necessary test fixtures
     formally approved and documented.
  3. Verify that CI rules reject pull requests attempting to introduce new binary files.
- **Expected Result:** Zero compiled binaries or external archive packages are tracked in source version control.
- **Evidence:** Command output listing tracked repository files matching binary and archive extensions.
- **Remediation:** Remove binary files from the repository using 'git rm'. Replace binary dependencies with package
  manager declarations (e.g., in package.json, pom.xml, go.mod, Cargo.toml).
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-2, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.2.3 — <https://asvs.owasp.org/>

### DEV-SOURCE-004 Source Code Comment, Test Stub, and Debug Flag Sanitization

- **Requirement:** Application source code intended for production builds MUST NOT expose sensitive architectural
  notes, internal credentials, security bypass comments (e.g., informal development notes describing security flaws),
  or development mock endpoints. Build packaging pipelines MUST strip internal source maps, debug flags, and test
  stubs before promoting code to production.
- **Security Objective:** Eliminate unnecessary reconnaissance data and inadvertent security bypass stubs from
  production deployments.
- **Risk:** Informational comments describing security flaws or test endpoints left active in production code provide
  attackers with direct vulnerability roadmaps and unauthorized backdoors.
- **Applicability:** All production software applications, client-side bundles, and public APIs.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Search source code for high-risk comment annotations and security bypass tags:
     `grep -rn -i -E '(bypass|hack|disable_auth|temp_fix)' src/`
  2. Inspect production build outputs to verify that debug flags (e.g. DEBUG=true) are disabled.
  3. Verify that client-side JavaScript or mobile bundles strip source maps and internal comments in release mode:
     `find dist/ -name '*.map' -o -name '*.js' | head -n 10`
- **Expected Result:** Production builds disable debug flags; test stubs are excluded from release packages;
  sensitive development comments are stripped.
- **Evidence:** Build configuration files, code search transcripts, and production artifact asset listings.
- **Remediation:** Configure build minifiers (e.g., Terser, Webpack) to drop console logs and comments. Refactor
  temporary bypass flags and test endpoints into separate test suites outside production trees.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-6, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.2.3 — <https://asvs.owasp.org/>

### DEV-SOURCE-005 Open Source License Compliance and Header Attribution

- **Requirement:** All source code files authored by the organization MUST carry standardized copyright and license
  headers. Third-party open-source components incorporated into the codebase MUST be audited for license compatibility
  with organizational policies, strictly preventing viral copyleft contamination (e.g., GPLv3 in proprietary
  commercial distributions) unless explicitly intended.
- **Security Objective:** Maintain legal and intellectual property compliance while verifying the provenance and
  permitted use of all codebase components.
- **Risk:** Inadvertent incorporation of restrictive copyleft licenses can force legal disclosure of proprietary
  commercial source code or expose the organization to copyright infringement litigation.
- **Applicability:** All software codebases, open-source releases, and commercial products.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run an automated license scanning tool (such as FOSSA, LicenseFinder, or reuse-tool) across the repository:
     `license-checker --summary || reuse lint`
  2. Verify that all source files include approved license headers.
  3. Verify that third-party dependency licenses comply with the organization's approved license allowlist.
- **Expected Result:** License scanner validates 100% compliance; all third-party licenses match organizational
  allowlists; proprietary files carry required copyright headers.
- **Evidence:** License scanning summary reports and CI license compliance check logs.
- **Remediation:** Add missing license headers using automated tooling (e.g., 'reuse annotate'). Replace incompatible
  copyleft dependencies with permissively licensed alternatives (Apache-2.0, MIT, BSD-3-Clause).
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  CM-10, SA-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SOURCE-006 Source Code Tamper Detection and Git Commit Hash Integrity

- **Requirement:** Source code repositories MUST enforce cryptographic commit integrity. Developers and release
  automation MUST sign all Git commits and tags using GPG, SSH, or Sigstore Gitsign. Repositories MUST enforce
  tag protection and prohibit history rewrites (force pushes) on protected branches to guarantee tamper-evident
  audit trails.
- **Security Objective:** Guarantee the authenticity, non-repudiation, and cryptographic integrity of every change
  introduced into the codebase.
- **Risk:** Without commit signing and protected history, an attacker compromising developer credentials or local
  workstations can forge commits under trusted colleague identities, injecting stealthy backdoors.
- **Applicability:** All version control systems and active Git repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect recent commit logs on default branches to verify cryptographic signature verification status:
     `git log --show-signature -n 10`
  2. Verify that commits display 'Good signature' verified against trusted developer public keys.
  3. Verify repository branch protection settings via API or platform UI:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection`
  4. Confirm that 'required_signatures' is enabled and 'allow_force_pushes' is disabled.
- **Expected Result:** All commits on protected branches possess verified cryptographic signatures; force pushes
  are strictly blocked.
- **Evidence:** Git log signature output and repository branch protection API query responses.
- **Remediation:** Configure commit signing locally ('git config commit.gpgsign true'). Enable mandatory commit
  signing in repository settings ('Require signed commits' in branch protection rules).
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SI-7, AU-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Git Documentation —
  <https://git-scm.com/doc>

### DEV-SOURCE-007 Intellectual Property Protection and Data Loss Prevention (DLP) for Repositories

- **Requirement:** Organizations MUST enforce technical data loss prevention (DLP) controls and access monitoring
  over source code repositories. Controls MUST include restrictions on repository visibility changes (public vs.
  private), automated alerting on mass code cloning or downloading events, watermarking or audit logging of code
  exports, and disabling unauthenticated anonymous read access.
- **Security Objective:** Prevent unauthorized exfiltration, accidental public exposure, or theft of proprietary
  software assets.
- **Risk:** Unmonitored repositories can be cloned en masse by departing employees or converted to public visibility
  by compromised administrative credentials, resulting in total loss of intellectual property.
- **Applicability:** All private enterprise source code repositories and version control management platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository settings to confirm private visibility and restricted permission to change visibility:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo> | jq '.private'`
  2. Verify that organization policies restrict repository creation and visibility alteration exclusively to
     designated organization owners.
  3. Inspect audit logs for anomalous repository cloning volume or sudden mass download events:
     `curl -s -H "Authorization: token <token>" "https://<vcs-api-endpoint>/orgs/<org>/audit-log?phrase=action:repo.download"`
- **Expected Result:** Repositories are private; visibility modification permissions are locked to organization
  administrators; audit logs capture and alert on mass export activities.
- **Evidence:** Organization policy settings, repository metadata API query outputs, and audit logging transcripts.
- **Remediation:** Restrict repository visibility changes to security administrators. Configure DLP alerts in GitHub
  Enterprise, GitLab, or CASB platforms to flag bulk repository cloning.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-28, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SOURCE-001 | Mandatory '.gitignore' Hygiene and Sensitive Asset Exclusion | Required | NOT-TESTED | | | | |
| DEV-SOURCE-002 | Prohibition of Committed Secrets, Credentials, and Private Keys | Required | NOT-TESTED | | | | |
| DEV-SOURCE-003 | Exclusion of Compiled Binaries, Archives, and External Artifacts | Required | NOT-TESTED | | | | |
| DEV-SOURCE-004 | Source Code Comment, Test Stub, and Debug Flag Sanitization | Recommended | NOT-TESTED | | | | |
| DEV-SOURCE-005 | Open Source License Compliance and Header Attribution | Recommended | NOT-TESTED | | | | |
| DEV-SOURCE-006 | Source Code Tamper Detection and Git Commit Hash Integrity | Required | NOT-TESTED | | | | |
| DEV-SOURCE-007 | Intellectual Property Protection and Data Loss Prevention (DLP) for Repositories | Required | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- Git Documentation — <https://git-scm.com/doc> — GPLv2
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
