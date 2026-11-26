# Static Application Security Testing (SAST) Checklist

## Metadata

- **Checklist ID:** DEV-SAST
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

Static Application Security Testing (SAST) is a foundational automated security analysis discipline that inspects source code,
configuration manifests, and application dependencies for known vulnerability patterns, syntactic weaknesses, and insecure architectural
constructs without executing the code. By integrating automated SAST tools (such as GitHub CodeQL, Semgrep, SonarQube, or Checkmarx)
directly into continuous integration pipelines, engineering teams can detect critical vulnerabilities—including SQL injection, cross-site
scripting (XSS), command injection, insecure deserialization, path traversal, and cryptographic misuse—at the earliest possible moment in
the development lifecycle.

To be genuinely effective, SAST must move beyond advisory scanning and serve as an enforceable release quality gate. Pipeline scanners
must be configured with deterministic failure thresholds that automatically block pull request merging upon discovering unresolved
critical or high-severity vulnerabilities. Furthermore, scan results must be standardized into universal formats like OASIS SARIF (Static
Analysis Results Interchange Format) to support centralized vulnerability tracking, while custom organizational query rules must be
developed to enforce internal API guardrails. Aligning SAST practices with NIST SP 800-218 (SSDF Practice PW.7) and OWASP ASVS ensures
rigorous static code assurance.

This checklist establishes mandatory security requirements for the design, integration, and governance of static application security
testing pipelines. Assessment procedures verify that SAST executes automatically on every code change, release quality gates block
unacceptable flaws, findings are reported via standardized SARIF schemas, custom queries cover proprietary frameworks, analysis spans all
in-scope languages and layers, false positives are managed via audited baselines, and incremental diff scans provide rapid feedback.

## 2. Scope

**In scope**

- Mandatory Automated Pipeline SAST Execution (`DEV-SAST-001`)
- Quality Gate and Build Failure Thresholds (`DEV-SAST-002`)
- Standardized SARIF Reporting and Integration (`DEV-SAST-003`)
- Custom Organization Security Query Rules (`DEV-SAST-004`)
- Comprehensive Language and Framework Coverage (`DEV-SAST-005`)
- False Positive Triage and Cryptographic Baselines (`DEV-SAST-006`)
- Incremental Diff Scanning and PR Feedback (`DEV-SAST-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All software development repositories containing application source code.
- All repositories with automated CI/CD security pipelines.
- All SAST tooling deployed within CI/CD pipelines.
- All organizations maintaining internal frameworks, shared service libraries, or custom authentication
  components.
- All multi-tier and multi-language software applications.
- All repositories utilizing SAST pipelines.
- All high-frequency pull request and continuous integration workflows.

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

### DEV-SAST-001 Mandatory Automated Pipeline SAST Execution

- **Requirement:** Static Application Security Testing (SAST) scanners MUST execute automatically as a non-bypassable status check on
  every pull request targeting protected baseline branches, as well as on a scheduled basis (at least weekly) across all active codebases.
  Scanners MUST analyze the complete compiled and uncompiled application source code across all committed branches.
- **Security Objective:** Guarantee that all proposed source code modifications are systematically evaluated for security flaws prior to
  merging into baseline repositories.
- **Risk:** Manual or ad-hoc security scanning results in long periods where undetected vulnerabilities accumulate in production code,
  dramatically increasing the cost and complexity of remediation.
- **Applicability:** All software development repositories containing application source code.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repository CI workflow configurations (e.g., `.github/workflows/codeql.yml` or `.github/workflows/semgrep.yml`).
  2. Verify that the workflow is triggered by `pull_request` events targeting default and release branches.
  3. Verify that a scheduled cron trigger (e.g., weekly) is configured for ongoing full-repository analysis.
  4. Query repository branch protection rules to confirm that the SAST job is registered as a required passing status check.
- **Expected Result:** SAST workflows trigger automatically on all pull requests; full repository scans run on a weekly schedule; pull
  request merges are blocked if SAST fails.
- **Evidence:** CI/CD workflow YAML files and repository branch protection API output listing SAST as a required check.
- **Remediation:** Configure automated SAST workflows (such as CodeQL or Semgrep) in `.github/workflows/`. Register the resulting analysis
  job as a required status check in repository branch protection settings.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-11, RA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OpenSSF Scorecard —
  <https://securityscorecards.dev/>

### DEV-SAST-002 Quality Gate and Build Failure Thresholds

- **Requirement:** CI/CD pipeline SAST jobs MUST enforce strict, objective quality gates. Pull requests introducing new Critical or High
  severity vulnerabilities MUST automatically fail the pipeline and be blocked from merging until the findings are resolved or formally
  remediated. Medium and Low severity findings MUST have documented remediation service level agreements (SLAs) and tracking tickets.
- **Security Objective:** Prevent high-severity security defects from being introduced into production branches by enforcing automated
  blocking gates.
- **Risk:** Advisory or non-blocking SAST scanners produce reports that are routinely ignored by developers under release pressure,
  allowing critical vulnerabilities to flow directly into production.
- **Applicability:** All repositories with automated CI/CD security pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review SAST scanner configuration files and command flags for failure threshold settings (e.g., `--error` or `--severity ERROR`).
  2. In a test branch, introduce a known static vulnerability pattern (e.g., raw SQL string concatenation); open a test pull request.
  3. Verify that the SAST pipeline job fails with a non-zero exit code and marks the pull request status check as failed.
  4. Verify that the VCS platform prohibits merging while the status check is in a failed state.
- **Expected Result:** SAST scanner fails immediately on Critical and High findings; pull request interface displays a failing check;
  merge capability is disabled.
- **Evidence:** Scanner configuration files and test pull request transcripts demonstrating blocked merge on introduced flaw.
- **Remediation:** Configure SAST tools with strict exit thresholds (e.g., `semgrep ci --error` or CodeQL security-extended query suites).
  Ensure branch protection treats SAST failures as non-overrideable blockers.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-11, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP Top 10 CI/CD Security Risks —
  <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-SAST-003 Standardized SARIF Reporting and Integration

- **Requirement:** SAST tools MUST output analysis results in standardized OASIS Static Analysis Results Interchange Format (SARIF v2.1.0)
  JSON schema. Scan outputs MUST be uploaded to centralized code scanning dashboards (such as GitHub Code Scanning, GitLab Security
  Dashboard, or enterprise SIEMs) to provide inline pull request annotations, unified reporting, and historical trend tracking.
- **Security Objective:** Provide interoperable, standardized vulnerability data that integrates natively into developer workflows and
  enterprise vulnerability management systems.
- **Risk:** Proprietary, disparate scanner output formats prevent unified reporting, create tooling silos, and hinder automated triage
  and compliance verification.
- **Applicability:** All SAST tooling deployed within CI/CD pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD workflow steps for SARIF output generation and upload actions (e.g., `github/codeql-action/upload-sarif`).
  2. Verify that generated SARIF files conform to the OASIS SARIF v2.1.0 specification.
  3. Inspect the repository code scanning alert dashboard to verify that findings appear with precise file paths, line numbers,
     and rule metadata.
  4. Verify that inline annotations are displayed directly on pull request file diff views.
- **Expected Result:** SAST tools export valid SARIF v2.1.0 reports; alerts appear natively on pull request diffs and in centralized
  dashboards.
- **Evidence:** Uploaded SARIF artifact files and screenshot or API export of repository code scanning alert records.
- **Remediation:** Configure SAST analyzers to emit SARIF formatted results (e.g., `--sarif-output=results.sarif`). Add an automated
  upload step to transmit the file to the repository's code scanning API.
- **References:** OASIS SARIF v2.1.0 — <https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-SAST-004 Custom Organization Security Query Rules

- **Requirement:** In addition to standard vendor rulesets, organizations MUST author and maintain custom static analysis queries (using
  Semgrep rules, CodeQL queries, or linter plugins) tailored to proprietary internal frameworks, organization-specific data handling
  APIs, prohibited internal functions, and domain-specific business logic constraints.
- **Security Objective:** Extend static analysis coverage to detect misuse of proprietary APIs and enforce organization-specific secure
  coding standards.
- **Risk:** Off-the-shelf scanner rulesets have no visibility into custom internal authentication wrappers, proprietary cryptographic
  utilities, or internal data sanitizers, leaving custom logic flaws undetected.
- **Applicability:** All organizations maintaining internal frameworks, shared service libraries, or custom authentication components.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the repository or central security rules repository for custom rule directories (e.g., `.github/semgrep/` or `.ql` packs).
  2. Review custom rule definitions to verify that they test for proprietary API misuse, deprecated functions, and internal security
     guidelines.
  3. Verify that custom rules execute alongside default suites in automated CI pipelines.
  4. Test custom rules against a synthetic codebase containing targeted pattern violations; verify detection.
- **Expected Result:** Custom security rules are version-controlled, executed automatically in CI pipelines, and reliably detect violations
  of internal security guidelines.
- **Evidence:** Custom rule configuration files (e.g., `.yaml` or `.ql` files) and CI scan logs showing execution of organizational
  rulesets.
- **Remediation:** Author Semgrep or CodeQL rules codifying internal secure coding guidelines (such as mandating internal sanitizer calls
  before database operations). Include custom rulesets in standard CI scanning commands.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-11, PL-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SAST-005 Comprehensive Language and Framework Coverage

- **Requirement:** Static analysis tooling MUST provide comprehensive coverage across all languages, frameworks, and templating engines
  utilized within the application codebase. Coverage MUST encompass backend server code, frontend JavaScript and TypeScript client
  scripts, SQL database schemas and stored procedures, Infrastructure as Code templates, and mobile client codebases where applicable.
- **Security Objective:** Eliminate blind spots in static analysis by ensuring all architectural layers of the application are subject to
  automated code inspection.
- **Risk:** Scanning only backend server languages while neglecting frontend client code, database stored procedures, or configuration
  templates allows severe vulnerabilities (such as DOM-based XSS, injection in procedures, or template injections) to evade detection.
- **Applicability:** All multi-tier and multi-language software applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compile an inventory of all programming languages, frameworks, and template engines present in the repository.
  2. Review the list of enabled SAST tools and configured analysis engines.
  3. Verify that dedicated analyzer modules or rulesets are active for each identified language (e.g., Python, Go, Java, TypeScript, SQL).
  4. Confirm that configuration files, infrastructure manifests, and database migration scripts are included in scan scopes.
- **Expected Result:** All in-scope languages and application layers are evaluated by compatible SAST analyzers; zero application tiers
  are omitted from automated analysis.
- **Evidence:** Repository language breakdown metrics and CI/CD workflow definitions demonstrating multi-language scanner configurations.
- **Remediation:** Deploy multi-language scanning platforms (such as CodeQL multi-language matrices or Semgrep) or configure specialized
  linter and SAST tools for each language utilized in the repository.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-11, RA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SAST-006 False Positive Triage and Cryptographic Baselines

- **Requirement:** Verified false positives and formally accepted risks MUST be managed through cryptographically fingerprinted baseline
  files or structured inline suppression annotations with required justifications and author attribution. Broad wildcard file suppressions
  MUST be prohibited. All suppressed findings MUST undergo mandatory security team review and quarterly re-evaluation.
- **Security Objective:** Ensure that false-positive management remains transparent, auditable, and incapable of silently suppressing real
  production vulnerabilities.
- **Risk:** Uncontrolled suppression mechanisms allow developers under release deadlines to blanket-suppress entire directories or file
  types, hiding critical security defects from future scanning iterations.
- **Applicability:** All repositories utilizing SAST pipelines.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect repository SAST suppression configurations (e.g., `.semgrepignore`, CodeQL suppression comments, or baseline JSON files).
  2. Verify that suppressions reference specific rule IDs, cryptographic line fingerprints, and include documented business justifications.
  3. Verify that broad directory wildcards (`src/*`, `app/*`) are absent from scanner exclusion lists.
  4. Review the quarterly audit schedule and records verifying that active suppressions are reviewed by application security leads.
- **Expected Result:** Suppressions are granular and hash-fingerprinted; justifications are mandatory; broad directory exclusions are
  prohibited; quarterly audits review all active exemptions.
- **Evidence:** Repository scanner ignore files, inline suppression comments with justifications, and quarterly AppSec review sign-off
  records.
- **Remediation:** Enforce structured inline suppression formats (e.g., `# nosec: <RULE_ID> - Reason: <justification>`). Require AppSec
  review on pull requests modifying scanner ignore lists and conduct quarterly audits.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-11, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SAST-007 Incremental Diff Scanning and PR Feedback

- **Requirement:** SAST pipelines executed during pull request evaluation SHOULD utilize incremental diff scanning to analyze only
  modified files and their direct dependencies. The scan MUST complete within acceptable developer workflow timeframes (ideally under 5
  minutes) and post actionable, inline diagnostic feedback directly on the pull request review conversation.
- **Security Objective:** Minimize developer friction and accelerate remediation by delivering rapid, contextual security feedback directly
  within the pull request authoring interface.
- **Risk:** Slow, monolithic full-codebase scans that take hours to run on every commit cause developer fatigue, pipeline timeouts, and
  pressure to disable security gates to maintain release velocity.
- **Applicability:** All high-frequency pull request and continuous integration workflows.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect pull request CI workflow run durations for SAST analysis steps.
  2. Verify that the scanner supports incremental diff scanning (e.g., `semgrep ci --baseline-ref origin/main`).
  3. Confirm that average scan execution time on pull requests is under 5 minutes.
  4. Verify that findings post automated inline review comments on the exact source lines introducing the flaw.
- **Expected Result:** Pull request SAST scans complete rapidly using incremental diff analysis; actionable inline feedback is posted
  directly on the pull request conversation.
- **Evidence:** CI execution time metrics, workflow configuration files demonstrating baseline-ref parameters, and sample pull request
  review comments generated by the scanner.
- **Remediation:** Configure SAST analyzers with differential scanning flags (e.g., Semgrep CI with baseline references or CodeQL PR
  delta analysis). Reserve full monolithic codebase scans for nightly or weekly scheduled runs.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SAST-001 | Mandatory Automated Pipeline SAST Execution | Required | NOT-TESTED | | | | |
| DEV-SAST-002 | Quality Gate and Build Failure Thresholds | Required | NOT-TESTED | | | | |
| DEV-SAST-003 | Standardized SARIF Reporting and Integration | Required | NOT-TESTED | | | | |
| DEV-SAST-004 | Custom Organization Security Query Rules | Recommended | NOT-TESTED | | | | |
| DEV-SAST-005 | Comprehensive Language and Framework Coverage | Required | NOT-TESTED | | | | |
| DEV-SAST-006 | False Positive Triage and Cryptographic Baselines | Recommended | NOT-TESTED | | | | |
| DEV-SAST-007 | Incremental Diff Scanning and PR Feedback | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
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
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- OASIS Static Analysis Results Interchange Format (SARIF) (2.1.0) —
  <https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html> — OASIS IPR Policy
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
