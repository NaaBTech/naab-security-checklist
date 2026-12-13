# CI/CD Pipeline Security Checklist

## Metadata

- **Checklist ID:** DEV-CICD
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

Continuous Integration and Continuous Deployment (CI/CD) pipelines serve as the operational engine of modern software delivery, automating
testing, building, packaging, and production infrastructure deployments. Because CI/CD orchestrators execute arbitrary code, manage highly
privileged deployment credentials, and interface directly with production environments, they represent high-value targets for software
supply chain attacks. Vulnerabilities in workflow configurations—such as overprivileged tokens, unpinned third-party actions, script
injections, and untrusted trigger execution—can be weaponized to exfiltrate secrets, tamper with release artifacts, and compromise cloud
infrastructure.

Securing CI/CD pipelines requires establishing defense-in-depth across the entire automation workflow. Default pipeline tokens must follow
the principle of least privilege, restricting ambient access to read-only scopes. Third-party automation steps and reusable actions must be
pinned to immutable commit digests rather than mutable version tags that can be hijacked upstream. Workflow scripts must be protected
against shell injection when processing untrusted pull request context, and sensitive cloud deployments must utilize short-lived OpenID
Connect (OIDC) federated identities instead of persistent long-lived API keys. Aligning pipeline controls with NIST SP 800-218 (SSDF) and
the OWASP Top 10 CI/CD Security Risks mitigates pipeline poisoning and lateral privilege escalation.

This checklist establishes mandatory security requirements for CI/CD workflow definitions and automation orchestrators. Assessment
procedures verify that pipeline tokens operate with minimal permissions, third-party actions are pinned to full commit SHAs, shell
scripts avoid direct context interpolation, deployment environments enforce multi-party approval gates, cloud deployments utilize OIDC
identity federation, workflow definitions are protected against tampering, and execution logs maintain comprehensive audit traceability.

## 2. Scope

**In scope**

- Least Privilege CI/CD Execution Tokens (`DEV-CICD-001`)
- Pinned Third-Party Action Commit SHAs (`DEV-CICD-002`)
- Workflow Script Injection Prevention (`DEV-CICD-003`)
- Protected Pipeline Execution Environments (`DEV-CICD-004`)
- OIDC Workload Identity Federation (`DEV-CICD-005`)
- Pipeline Tampering and Modification Controls (`DEV-CICD-006`)
- CI/CD Audit Logging and Execution Traceability (`DEV-CICD-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All automated CI/CD workflows and repository automation jobs.
- All CI/CD workflows referencing third-party or external actions.
- All workflow files containing shell execution steps (`run:`).
- All deployment workflows targeting production, staging, or sensitive cloud infrastructure.
- All workflows deploying resources to cloud service providers (AWS, Azure, GCP).
- All repository workflow directories and automated build scripts.
- All CI/CD build orchestrators, runner environments, and repository automation workflows.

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

### DEV-CICD-001 Least Privilege CI/CD Execution Tokens

- **Requirement:** CI/CD pipeline execution tokens (such as `GITHUB_TOKEN` or equivalent pipeline credentials) MUST have default
  permissions restricted to read-only access (`contents: read`). Workflows requiring write privileges or elevated capabilities MUST
  explicitly declare minimal scoped permissions at the job or workflow level, prohibiting broad write permissions across the repository.
- **Security Objective:** Restrict the blast radius of compromised CI/CD workflow steps by enforcing least privilege on default execution
  tokens.
- **Risk:** Overprivileged default tokens (e.g., read/write access to code, issues, pull requests, and packages) allow attackers executing
  code via compromised actions or dependencies to push malicious commits, alter releases, or tamper with repository settings.
- **Applicability:** All automated CI/CD workflows and repository automation jobs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository default workflow permissions via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/actions/permissions/workflow`
  2. Verify that 'default_workflow_permissions' is set to 'read'.
  3. Verify that 'can_approve_pull_request_reviews' is set to false.
  4. Inspect all workflow YAML files in `.github/workflows/` to ensure top-level or job-level `permissions:` blocks explicitly declare
     only the required scopes (e.g., `contents: read`, `pull-requests: write`).
- **Expected Result:** Repository defaults restrict tokens to read-only; all workflows explicitly declare fine-grained permissions; tokens
  cannot approve pull request reviews.
- **Evidence:** Repository workflow permissions API output and workflow YAML files showing explicit minimal permissions blocks.
- **Remediation:** In repository Actions settings, change default workflow permissions to 'Read repository contents and packages
  permissions'. Add explicit `permissions:` definitions to all workflow files requiring write access.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-6, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-CICD-002 Pinned Third-Party Action Commit SHAs

- **Requirement:** All third-party actions, plugins, and reusable workflow modules referenced in CI/CD pipelines MUST be pinned to full
  immutable 40-character commit SHAs rather than mutable semantic tags or branch names (e.g., `@actions/checkout@v4` is prohibited;
  `@actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` is required). Dependency bots (such as Dependabot or Renovate) SHOULD be
  used to manage SHA updates.
- **Security Objective:** Guarantee that external workflow dependencies are immutable and protected against upstream supply chain
  compromise or tag mutability attacks.
- **Risk:** Git tags are mutable pointers; an upstream maintainer account takeover or malicious repository transfer allows an attacker to
  retag `@v2` or `@main` with malicious code, executing arbitrary payloads across downstream build pipelines immediately.
- **Applicability:** All CI/CD workflows referencing third-party or external actions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan all workflow YAML files in `.github/workflows/` for external action references (`uses:`).
  2. Verify that all external action references use a full 40-character hexadecimal commit hash (e.g., `@<commit-sha>`).
  3. Confirm that each pinned action includes an inline comment indicating the intended semantic version tag.
  4. Verify that Dependabot (with the `github-actions` ecosystem) or Renovate is configured so SHA-pinned actions receive
     automated update pull requests. (Dependabot maintains full-SHA pins automatically; there is no Dependabot `pin-digests`
     option — `pinDigests` is a Renovate setting, applicable only when Renovate is the bot in use.)
- **Expected Result:** All external actions are pinned to 40-character commit SHAs; zero mutable tags or branch references exist in
  workflow files; automated update bots track new releases.
- **Evidence:** Workflow linting report or grep command output confirming all `uses:` directives reference full commit hashes.
- **Remediation:** Replace all mutable tags (`@v1`, `@main`) with immutable 40-character commit SHAs. Configure Dependabot
  (`github-actions` ecosystem) or Renovate in `.github/dependabot.yml` (or `renovate.json`) so pinned actions receive update
  pull requests.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-CICD-003 Workflow Script Injection Prevention

- **Requirement:** Pipeline workflows MUST NEVER interpolate untrusted external context expressions (such as pull request titles, issue
  bodies, commit messages, or branch names like `${{ github.event.issue.title }}`) directly into inline `run:` shell script strings.
  Untrusted expressions MUST be passed safely through environment variables (`env:`) to eliminate shell injection vulnerabilities.
- **Security Objective:** Eliminate command and script injection vulnerabilities within CI/CD runner execution environments.
- **Risk:** Direct interpolation of untrusted expressions into shell scripts allows an attacker to craft a pull request title or issue body
  containing shell metacharacters (e.g., command separator tokens or arbitrary shell pipes) that executes arbitrary commands on the runner.
- **Applicability:** All workflow files containing shell execution steps (`run:`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan all `.github/workflows/*.yml` files for instances of `${{ github.event... }}` or `${{ github.head_ref }}` within `run:` blocks.
  2. Verify that all dynamic event parameters are assigned to explicit environment variables in the step `env:` section.
  3. Confirm that shell scripts reference the parameters as shell variables (e.g., `"$TITLE"` or `"$BODY"`) with proper quoting.
  4. Run automated static analysis tools (such as CodeQL or zizmor) to detect workflow expression injection flaws.
- **Expected Result:** Untrusted event expressions are strictly passed via environment variables; static analysis reports zero workflow
  script injection findings.
- **Evidence:** Static analysis report and grep output demonstrating absence of untrusted `${{ github.event... }}` expressions inside
  `run:` blocks.
- **Remediation:** Refactor workflow steps to map untrusted expressions to environment variables under `env:` and access them via shell
  environment syntax (`"$VAR"`) rather than direct expression expansion.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-10, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-CICD-004 Protected Pipeline Execution Environments

- **Requirement:** Deployments to production, staging, and sensitive cloud environments MUST target protected pipeline environments that
  enforce mandatory deployment protection rules. Protection rules MUST require manual approval from designated environment reviewers,
  deployment wait timers, and branch restriction policies allowing only authorized release branches to trigger deployments.
- **Security Objective:** Enforce strict human authorization and change control gates before deployment workflows execute against
  production environments.
- **Risk:** Without protected environments, any developer who merges a commit or triggers a workflow can automatically initiate a
  production deployment, bypassing change management and staging verification.
- **Applicability:** All deployment workflows targeting production, staging, or sensitive cloud infrastructure.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository environments API for deployment targets:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/environments/production`
  2. Verify that 'protection_rules' includes 'required_reviewers' with designated operations or security leads.
  3. Verify that 'deployment_branch_policy' restricts deployment triggers strictly to protected branches (e.g., `main` or `release/*`).
  4. Verify that sensitive production secrets are scoped exclusively to the protected environment.
- **Expected Result:** Production deployments require explicit review from designated approvers; only protected branches can trigger runs;
  production secrets are inaccessible to unauthorized feature branches.
- **Evidence:** Environment API configuration JSON showing required reviewers and deployment branch restrictions.
- **Remediation:** Configure deployment environments in repository settings. Enable required reviewers, deployment wait timers, and
  restricted deployment branches.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-CICD-005 OIDC Workload Identity Federation

- **Requirement:** CI/CD pipelines deploying to cloud platforms (AWS, Azure, Google Cloud) MUST authenticate using OpenID Connect (OIDC)
  workload identity federation. Long-lived static cloud credentials, IAM user access keys, and service account JSON keys stored in
  repository secrets MUST be eliminated in favor of short-lived, dynamically requested federated identity tokens.
- **Security Objective:** Eliminate long-lived static cloud credentials in CI/CD repositories, preventing credential theft and lateral
  movement.
- **Risk:** Static cloud access keys stored in CI/CD secrets have no expiration date; if exfiltrated via compromised pipeline steps,
  attackers gain persistent, direct access to cloud infrastructure.
- **Applicability:** All workflows deploying resources to cloud service providers (AWS, Azure, GCP).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect deployment workflow definitions for cloud authentication steps.
  2. Verify that workflows use OIDC authentication actions (e.g., `aws-actions/configure-aws-credentials`, `google-github-actions/auth`)
     configured with `permissions: id-token: write`.
  3. Verify that the cloud IAM role trust policy restricts access to explicit subject claims (matching organization,
     repository, and branch).
  4. Query repository secrets via API to confirm that static cloud credentials (e.g., `AWS_ACCESS_KEY_ID`, `GCP_SA_KEY`) are absent.
- **Expected Result:** Workflows request short-lived OIDC tokens; cloud IAM roles enforce strict subject claim trust policies; zero static
  cloud credentials exist in repository secrets.
- **Evidence:** Workflow YAML files showing OIDC role assumption and repository secret inventory confirming absence of static cloud keys.
- **Remediation:** Configure cloud IAM workload identity federation with subject claim conditions. Update deployment workflows to exchange
  OIDC JWTs for temporary cloud credentials and delete static keys.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-63-4 — <https://csrc.nist.gov/pubs/sp/800/63/4/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-CICD-006 Pipeline Tampering and Modification Controls

- **Requirement:** CI/CD workflow definitions, build scripts, and pipeline configuration files (`.github/workflows/`, build manifests)
  MUST be protected against unauthorized modification. Modifications MUST require mandatory review and approval from designated DevOps
  or security engineers via `CODEOWNERS`, and untrusted pull requests from external forks MUST be prevented from executing pipeline secrets.
- **Security Objective:** Protect pipeline logic and automation scripts from unauthorized tampering, backdoor injection, and credential
  harvesting.
- **Risk:** Without strict modification controls, an attacker or compromised committer can edit a workflow YAML file to exfiltrate secrets,
  disable security testing gates, or publish backdoored build artifacts.
- **Applicability:** All repository workflow directories and automated build scripts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that `.github/workflows/` is mapped to designated DevOps or AppSec teams in `.github/CODEOWNERS`.
  2. Inspect repository Actions settings to verify that fork pull request workflows require approval before running.
  3. Verify that fork pull requests are technically prohibited from accessing repository secrets.
  4. Confirm that branch protection on baseline branches requires passing status checks before workflow edits can merge.
- **Expected Result:** Workflow files require approval from designated owners; fork pull requests cannot access repository secrets or run
  without explicit maintainer authorization.
- **Evidence:** `.github/CODEOWNERS` configuration, repository Actions permission API output, and branch protection settings.
- **Remediation:** Add `.github/workflows/` to `CODEOWNERS` with required DevOps approvers. In repository settings, set fork pull request
  workflow execution to 'Require approval for all outside collaborators'.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-CICD-007 CI/CD Audit Logging and Execution Traceability

- **Requirement:** All CI/CD pipeline executions, workflow dispatch triggers, secret access events, and runner allocation records MUST be
  permanently logged in tamper-evident audit logs. Audit logs MUST capture the triggering actor, commit SHA, workflow version, execution
  duration, and status, and MUST be retained for at least 90 days.
- **Security Objective:** Ensure complete forensic traceability and compliance accountability for all automated build and deployment
  operations.
- **Risk:** Lack of immutable execution logs prevents security teams from identifying who triggered a malicious pipeline, determining which
  secrets were accessed, or establishing the timeline of a supply chain compromise.
- **Applicability:** All CI/CD build orchestrators, runner environments, and repository automation workflows.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query organizational audit log APIs for workflow execution events:
     `curl -s -H "Authorization: token <token>" "https://<vcs-api-endpoint>/orgs/<org>/audit-log?phrase=action:workflows.run"`
  2. Verify that audit records capture user identity, commit SHA, workflow name, event trigger, and timestamp.
  3. Verify that audit log streaming is active, exporting events to a centralized SIEM or immutable cloud storage archive.
  4. Confirm that audit log retention is configured for a minimum of 90 days (recommended 365 days).
- **Expected Result:** Workflow executions and secret accesses generate tamper-evident audit records; logs stream to central SIEM;
  retention satisfies enterprise compliance requirements.
- **Evidence:** VCS audit log exports, SIEM ingestion dashboards, and retention policy documentation.
- **Remediation:** Configure audit log streaming from the VCS platform to an external security data lake or SIEM. Establish automated
  alerts on anomalous workflow trigger spikes or unusual execution patterns.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-CICD-001 | Least Privilege CI/CD Execution Tokens | Required | NOT-TESTED | | | | |
| DEV-CICD-002 | Pinned Third-Party Action Commit SHAs | Required | NOT-TESTED | | | | |
| DEV-CICD-003 | Workflow Script Injection Prevention | Required | NOT-TESTED | | | | |
| DEV-CICD-004 | Protected Pipeline Execution Environments | Required | NOT-TESTED | | | | |
| DEV-CICD-005 | OIDC Workload Identity Federation | Required | NOT-TESTED | | | | |
| DEV-CICD-006 | Pipeline Tampering and Modification Controls | Required | NOT-TESTED | | | | |
| DEV-CICD-007 | CI/CD Audit Logging and Execution Traceability | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- NIST SP 800-63-4 Digital Identity Guidelines (4) — <https://csrc.nist.gov/pubs/sp/800/63/4/final> —
  US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
