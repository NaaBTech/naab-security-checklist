# Software Composition Analysis (SCA) Checklist

## Metadata

- **Checklist ID:** DEV-SCA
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

Modern software development relies extensively on open-source libraries, third-party frameworks, and public package registries (such as
npm, PyPI, Maven Central, crates.io, and NuGet), with third-party code commonly accounting for over 80 percent of a production codebase.
While open-source dependencies accelerate delivery, they simultaneously introduce critical supply chain vulnerabilities, including
unpatched security defects, transitive vulnerabilities deep within nested dependency trees, restrictive open-source license obligations,
and malicious packages introduced via typosquatting or account compromises. Software Composition Analysis (SCA) provides automated
detection, inventory management, and policy enforcement across all open-source components.

An enterprise SCA program must operate continuously within CI/CD pipelines to intercept vulnerable components before code merges. Tools
(such as Snyk, Trivy, Dependabot, Grype, or Mend) must analyze both direct and transitive dependencies, evaluate lockfile integrity,
detect non-compliant open-source licenses (such as AGPL or SSPL), and evaluate package health metrics using OpenSSF Scorecard.
Furthermore, vulnerable dependency remediation must be governed by strict service level agreements (SLAs), supported by Vulnerability
Exploitability eXchange (VEX) documentation, and accelerated through automated dependency patching. Aligning SCA practices with NIST
SP 800-218 (SSDF Practice PW.4) and OWASP ASVS ensures robust software supply chain integrity.

This checklist establishes mandatory security controls for software composition analysis across the software development lifecycle.
Assessment procedures verify that SCA runs automatically in CI/CD pipelines, transitive dependency trees are resolved and evaluated,
automated patch pull requests maintain currency, open-source licenses comply with organizational legal policies, package health ratings
are assessed, remediation SLAs are strictly enforced, and malicious package indicators are intercepted.

## 2. Scope

**In scope**

- Automated Pipeline SCA Vulnerability Scanning (`DEV-SCA-001`)
- Transitive and Indirect Dependency Analysis (`DEV-SCA-002`)
- Automated Dependency Patching and PR Generation (`DEV-SCA-003`)
- Open-Source License Compliance Scanning (`DEV-SCA-004`)
- Package Health and OpenSSF Scorecard Evaluation (`DEV-SCA-005`)
- Remediation SLAs and Compensating Controls (`DEV-SCA-006`)
- Malicious Package and Typo-Squatting Detection (`DEV-SCA-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All software development projects consuming open-source or third-party dependencies.
- All software projects utilizing package managers with transitive dependency resolution.
- All software repositories consuming third-party packages.
- All commercial software applications and enterprise software development pipelines.
- All software dependencies consumed in production applications.
- All third-party dependencies deployed in production environments.
- All developer workstations, CI build environments, and package manager workflows.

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

### DEV-SCA-001 Automated Pipeline SCA Vulnerability Scanning

- **Requirement:** Software Composition Analysis (SCA) scanners MUST execute automatically within CI/CD pipelines on every pull request
  targeting protected baseline branches, as well as on a scheduled recurring basis (at least daily). Scanners MUST inspect dependency
  manifests and lockfiles, querying authoritative vulnerability databases (such as OSV, NVD, or GitHub Advisory Database) to identify
  known vulnerabilities (CVEs).
- **Security Objective:** Guarantee that all introduced or updated third-party dependencies are evaluated for known vulnerabilities before
  merging into baseline software repositories.
- **Risk:** Without automated SCA gates, engineering teams continuously integrate libraries containing known critical vulnerabilities,
  exposing deployed applications to automated public exploit attacks.
- **Applicability:** All software development projects consuming open-source or third-party dependencies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions for automated SCA scanning steps (e.g., `trivy fs --scanners vuln .` or `snyk test`).
  2. Verify that the workflow is triggered on pull requests modifying package manifests (e.g., `package.json`, `pom.xml`,
     `requirements.txt`).
  3. Verify that the scanner fails the pipeline when Critical or High vulnerabilities with available fixes are detected.
  4. Query repository branch protection rules to verify that the SCA analysis check is registered as a mandatory passing status check.
- **Expected Result:** SCA scanning runs on all pull requests modifying dependencies; pipeline fails on unmitigated Critical/High CVEs;
  merging is blocked until vulnerabilities are resolved.
- **Evidence:** CI workflow YAML files, scanner execution logs displaying dependency CVE analysis, and branch protection API configurations.
- **Remediation:** Configure automated SCA tools (such as Trivy, Snyk, or Dependabot) in repository CI workflows. Require passing SCA checks
  in branch protection settings.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-12, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OpenSSF Scorecard —
  <https://securityscorecards.dev/>; OWASP ASVS v5.0.0, V15.1.2, V15.2.1, V15.2.4 —
  <https://asvs.owasp.org/>

### DEV-SCA-002 Transitive and Indirect Dependency Analysis

- **Requirement:** SCA analysis MUST resolve and evaluate the full nested dependency tree, identifying vulnerabilities in transitive
  (indirect) dependencies. Scanners MUST NOT limit analysis to top-level declared packages, and build workflows MUST utilize deterministic
  lockfiles (such as `package-lock.json`, `poetry.lock`, or `Cargo.lock`) to ensure accurate transitive graph resolution.
- **Security Objective:** Ensure complete visibility into deeply nested sub-dependencies where the majority of software supply chain
  vulnerabilities reside.
- **Risk:** Over 70 percent of open-source vulnerabilities reside in transitive dependencies; scanning only direct dependencies leaves
  critical vulnerabilities in indirect libraries completely undetected.
- **Applicability:** All software projects utilizing package managers with transitive dependency resolution.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify the presence of committed, deterministic dependency lockfiles in the repository root.
  2. Inspect SCA scanner execution logs to confirm that the tool parses lockfiles and constructs a complete dependency graph.
  3. Verify that the scanner reports vulnerabilities originating from indirect (transitive) dependency paths.
  4. Test with a known vulnerable transitive dependency; confirm that the scanner flags the finding and identifies the parent package chain.
- **Expected Result:** SCA scanner analyzes full transitive dependency graphs using committed lockfiles; indirect vulnerabilities are
  flagged with complete dependency path lineage.
- **Evidence:** Repository lockfiles, SCA dependency graph reports, and vulnerability alerts showing parent-to-child dependency lineage.
- **Remediation:** Enforce the use and Git tracking of lockfiles across all package managers. Configure SCA scanners to inspect lockfiles
  rather than top-level manifest files alone.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-12, SR-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V15.1.2, V15.2.1,
  V15.2.4 — <https://asvs.owasp.org/>

### DEV-SCA-003 Automated Dependency Patching and PR Generation

- **Requirement:** Organizations MUST deploy automated dependency maintenance bots (such as Dependabot, Renovate, or Snyk PRs) configured
  to automatically generate targeted pull requests upgrading vulnerable or outdated dependencies. Automated update PRs MUST execute the
  full automated test suite and include vulnerability advisory links, release notes, and changelogs.
- **Security Objective:** Accelerate vulnerability remediation velocity by automating the discovery, version bumping, and testing of
  dependency security patches.
- **Risk:** Manual dependency patching is slow, labor-intensive, and frequently deferred, leaving applications exposed to known public
  vulnerabilities for months after patches become available.
- **Applicability:** All software repositories consuming third-party packages.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repository root or `.github/` for dependency update configuration files (e.g., `.github/dependabot.yml` or `renovate.json`).
  2. Verify that security update configurations are enabled for all package ecosystems utilized in the project.
  3. Inspect open pull requests to verify that automated dependency update pull requests are generated when new advisories are published.
  4. Confirm that automated PRs trigger full CI test suites, linting, and security scans prior to review.
- **Expected Result:** Dependency update automation generates pull requests for vulnerable packages; PRs include release notes and test
  status; security patches are ready for expedited review.
- **Evidence:** Repository `.github/dependabot.yml` configuration and history of automated dependency pull requests.
- **Remediation:** Configure Dependabot or Renovate in `.github/dependabot.yml` with daily or weekly schedules for all active package
  ecosystems. Enable automated security update pull requests.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-2, SA-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-SCA-004 Open-Source License Compliance Scanning

- **Requirement:** SCA tooling MUST perform automated license compliance scanning across all direct and transitive dependencies,
  identifying license types and evaluating them against organizational legal policies. Dependencies with prohibited licenses (such as
  strong copyleft AGPL, GPL v3, or non-commercial licenses like SSPL) MUST fail the pipeline and block integration unless granted
  legal approval.
- **Security Objective:** Protect organizational intellectual property and prevent legal liabilities or forced source code disclosure
  arising from incompatible open-source licenses.
- **Risk:** Inadvertent inclusion of copyleft dependencies (e.g., AGPL) can legally mandate that an organization make its proprietary
  intellectual property and entire application source code publicly available under the same license terms.
- **Applicability:** All commercial software applications and enterprise software development pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review organizational open-source legal license policies defining approved, restricted, and prohibited license categories.
  2. Inspect CI/CD pipeline SCA steps for license scanning configurations (e.g., `trivy fs --scanners license .` or Snyk License).
  3. Verify that the scanner is configured with an allowlist of permitted permissive licenses (e.g., MIT, Apache 2.0, BSD-3-Clause).
  4. Test with a simulated package declaring a prohibited license (e.g., AGPL-3.0); verify that the pipeline fails and blocks merge.
- **Expected Result:** SCA scanner identifies all dependency licenses; prohibited or unapproved licenses fail the CI pipeline and
  block merge.
- **Evidence:** License scanning policy definitions, CI pipeline execution logs, and legal exception sign-off records.
- **Remediation:** Configure license compliance checks in SCA scanning tools. Establish a formal legal review workflow for evaluating
  dependencies with ambiguous or dual licensing terms.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-12, PL-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SCA-005 Package Health and OpenSSF Scorecard Evaluation

- **Requirement:** Organizations SHOULD evaluate package maintenance velocity, community health, and security practices of candidate
  open-source dependencies prior to adoption and during recurring SCA reviews. Dependencies with abandoned maintenance (e.g., no releases
  in > 24 months), single-maintainer risks, or low OpenSSF Scorecard ratings SHOULD be flagged for architectural review or replacement.
- **Security Objective:** Mitigate software supply chain risks associated with abandoned, unmaintained, or poorly governed open-source
  dependencies.
- **Risk:** Unmaintained libraries do not receive security patches when new vulnerabilities are discovered, and single-maintainer packages
  are prime targets for account takeover attacks and malicious transfer schemes.
- **Applicability:** All software dependencies consumed in production applications.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect dependency evaluation tooling or pre-adoption review records.
  2. Query OpenSSF Scorecard ratings for primary application dependencies:
     `curl -s "https://<scorecard-api-endpoint>/projects/<platform>/<org>/<repo>"`
  3. Verify that dependencies with low Scorecard ratings (e.g., < 4/10) or inactive maintenance are flagged for architectural evaluation.
  4. Confirm that new dependency addition pull requests trigger automated package health assessment.
- **Expected Result:** Dependencies undergo health and Scorecard evaluation; unmaintained or high-risk packages are flagged for review.
- **Evidence:** OpenSSF Scorecard query outputs, dependency health assessment reports, and architectural exception records.
- **Remediation:** Integrate OpenSSF Scorecard or package health checks into dependency intake workflows. Prioritize well-maintained,
  multi-contributor libraries over abandoned single-maintainer packages.
- **References:** OpenSSF Scorecard — <https://securityscorecards.dev/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SCA-006 Remediation SLAs and Compensating Controls

- **Requirement:** Organizations MUST enforce strict, binding remediation service level agreements (SLAs) for vulnerable dependencies:
  Critical vulnerabilities with available fixes MUST be remediated within 7 days; High vulnerabilities MUST be remediated within 30 days.
  Where upstream patches are unavailable, formal risk acceptance MUST document compensating controls (e.g., WAF rules, network segmentation)
  and Vulnerability Exploitability eXchange (VEX) documentation.
- **Security Objective:** Ensure that identified open-source vulnerabilities are systematically resolved within defined, risk-appropriate
  timeframes.
- **Risk:** Without enforced remediation deadlines, known vulnerabilities linger in production code indefinitely, providing external
  attackers with expanding windows of opportunity for exploitation.
- **Applicability:** All third-party dependencies deployed in production environments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review organizational vulnerability management policies defining remediation SLAs for third-party dependencies.
  2. Inspect Jira, GitHub Issues, or vulnerability management dashboards for active dependency vulnerability tickets.
  3. Calculate remediation aging across recent closed tickets to confirm compliance with SLA thresholds (Critical <= 7d, High <= 30d).
  4. For unpatched dependencies exceeding SLAs, verify the presence of approved risk acceptances, compensating controls, and VEX statements.
- **Expected Result:** Dependency vulnerabilities are remediated within SLA deadlines; overdue flaws escalate to security leadership;
  unpatchable vulnerabilities are documented with VEX statements and compensating controls.
- **Evidence:** Vulnerability remediation tracking metrics, SLA compliance reports, and formal risk acceptance documentation.
- **Remediation:** Establish automated ticketing for SCA findings with SLA deadline tracking. Implement compensating architectural
  controls (e.g., input sanitization, firewall filtering) when waiting for upstream vendor patches.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  RA-5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V15.1.1, V15.2.1 —
  <https://asvs.owasp.org/>

### DEV-SCA-007 Malicious Package and Typo-Squatting Detection

- **Requirement:** Package installation workflows and developer workstations MUST enforce protections against malicious packages,
  typosquatting, and unvetted newly published packages. Dependency management tools MUST verify package integrity hashes against lockfiles,
  block unapproved pre-install or post-install script execution during package downloads, and utilize package quarantine or scanning
  proxies for newly published packages.
- **Security Objective:** Prevent attackers from executing malicious code on developer machines or CI build runners via poisoned,
  typosquatted, or newly registered malicious packages.
- **Risk:** Malicious package authors publish libraries with names almost identical to popular packages (typosquatting) or hijack dormant
  maintainer accounts, embedding malware in post-install scripts that execute automatically during `npm install` or `pip install`.
- **Applicability:** All developer workstations, CI build environments, and package manager workflows.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect package manager configurations (e.g., `.npmrc`, `pip.conf`) for security flags (e.g., `ignore-scripts = true`).
  2. Verify that package installations enforce lockfile integrity verification (e.g., `npm ci --ignore-scripts` or
     `pip install --require-hashes`).
  3. Confirm that external package requests route through an enterprise artifact repository enforcing malicious package quarantine
     (e.g., Artifactory).
  4. Verify that newly published packages (< 72 hours old) are subject to automated quarantine or security review before installation.
- **Expected Result:** Package installations ignore arbitrary post-install scripts during unprivileged builds; lockfile integrity hashes
  are strictly verified; corporate proxies quarantine unvetted newly published packages.
- **Evidence:** Package manager configuration files, CI build scripts demonstrating `ignore-scripts` usage, and repository proxy policies.
- **Remediation:** Configure build scripts to use `npm ci --ignore-scripts` or equivalent flags preventing arbitrary script execution.
  Route package downloads through an internal artifact proxy enforcing malware scanning and quarantine on newly published packages.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SCA-001 | Automated Pipeline SCA Vulnerability Scanning | Required | NOT-TESTED | | | | |
| DEV-SCA-002 | Transitive and Indirect Dependency Analysis | Required | NOT-TESTED | | | | |
| DEV-SCA-003 | Automated Dependency Patching and PR Generation | Required | NOT-TESTED | | | | |
| DEV-SCA-004 | Open-Source License Compliance Scanning | Required | NOT-TESTED | | | | |
| DEV-SCA-005 | Package Health and OpenSSF Scorecard Evaluation | Recommended | NOT-TESTED | | | | |
| DEV-SCA-006 | Remediation SLAs and Compensating Controls | Required | NOT-TESTED | | | | |
| DEV-SCA-007 | Malicious Package and Typo-Squatting Detection | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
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
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
