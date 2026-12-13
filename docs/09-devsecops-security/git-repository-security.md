# Git Repository Security Checklist

## Metadata

- **Checklist ID:** DEV-GIT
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

Distributed version control systems—principally Git and managed platforms such as GitHub, GitLab, and Bitbucket—
serve as the authoritative source of truth and the central orchestration hub for modern software development.
Securing Git repositories requires establishing rigid administrative governance, fine-grained access control,
strict branch protections, non-repudiable cryptographic commit verification, automated token lifecycle
management, and boundary isolation between trusted internal repositories and external pull request forks.
Aligned with NIST SP 800-218 (SSDF v1.1, Practice PS.1.1) and OpenSSF Scorecard recommendations, repository
hardening protects the integrity of the code origin against insider threats, credential compromises, and
unauthorized code tampering.

Default Git repository settings prioritize developer convenience over defense-in-depth, permitting direct
pushes to main branches, unsigned commits with arbitrary author identities, long-lived overprivileged personal
access tokens, and uncontrolled execution of CI workflows on untrusted pull requests. These weaknesses create
critical avenues for attackers to inject malicious backdoors directly into release branches, bypass peer
reviews, and extract pipeline deployment secrets.

This checklist establishes mandatory controls for configuring and governing Git repositories. Assessment
procedures verify that branch protections guard all production branches against direct pushes and force pushes,
cryptographic commit signing guarantees non-repudiation, role-based access control enforces least privilege,
linear history prevents covert merge backdoors, personal access tokens are strictly fine-grained and time-bounded,
repository audit logs stream to centralized SIEM systems, and fork workflows execute in isolated sandboxes.

## 2. Scope

**In scope**

- Mandatory Branch Protection Rules on Default and Release Branches (`DEV-GIT-001`)
- Cryptographically Enforced Commit and Tag Signing (`DEV-GIT-002`)
- Least Privilege Repository Access and RBAC Administration (`DEV-GIT-003`)
- Linear History Enforcement and Fast-Forward Merge Policies (`DEV-GIT-004`)
- Scoped Personal Access Tokens (PATs) and Automated Credential Expiry (`DEV-GIT-005`)
- Repository Audit Logging, Anomaly Detection, and SIEM Streaming (`DEV-GIT-006`)
- Fork and Pull Request Execution Boundary Isolation (`DEV-GIT-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All primary, production, and release branches across all repositories.
- All commits and tags pushed to production repositories.
- All enterprise repository management platforms and organizational accounts.
- All primary and release branches in Git repositories.
- All developer credentials, automation accounts, and API access tokens.
- All enterprise version control platforms (GitHub Enterprise, GitLab, Bitbucket Server).
- All public repositories, open-source projects, and multi-tenant enterprise repositories.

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

### DEV-GIT-001 Mandatory Branch Protection Rules on Default and Release Branches

- **Requirement:** Default branches (e.g., main, master) and release branches (e.g., release/*) MUST enforce
  strict branch protection rules (or repository rulesets). Branch protection MUST prohibit direct pushes by any user
  (including administrators), require pull request reviews prior to merging, enforce passing status checks (CI tests,
  SAST, linter gates), and strictly prohibit force pushes and branch deletions.
- **Security Objective:** Guarantee that no code enters primary production branches without passing automated
  quality checks and documented peer review.
- **Risk:** Unprotected branches allow any collaborator with write access to push untested, broken, or malicious
  code directly into production, or rewrite history to conceal unauthorized modifications.
- **Applicability:** All primary, production, and release branches across all repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository branch protection settings via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection`
  2. Verify that 'required_pull_request_reviews' is configured with required approvals >= 1.
  3. Verify that 'required_status_checks.strict' is enabled, requiring branches to be up-to-date before merging.
  4. Verify that 'allow_force_pushes.enabled' is false and 'allow_deletions.enabled' is false.
  5. Verify that 'enforce_admins.enabled' is true, preventing administrative override.
- **Expected Result:** Branch protection is active; direct pushes are blocked; force pushes are disabled; required
  status checks and peer reviews must pass before merge; rules apply to administrators.
- **Evidence:** JSON query outputs of branch protection configurations and failed direct push terminal transcripts.
- **Remediation:** Configure branch protection rules or GitHub Rulesets on default and release branches. Enable
  mandatory pull requests, required status checks, and admin enforcement.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-GIT-002 Cryptographically Enforced Commit and Tag Signing

- **Requirement:** Version control platforms MUST enforce cryptographic signature verification on all commits and
  tags pushed to protected branches. Commits MUST be signed using verified GPG keys, SSH signing keys, or Sigstore
  Gitsign (OIDC-based keyless signing). The platform MUST display a 'Verified' badge and reject unsigned commits
  at push time via server-side pre-receive hooks or branch rulesets.
- **Security Objective:** Guarantee the true author identity and cryptographic authenticity of every commit,
  preventing author identity spoofing.
- **Risk:** In standard Git, the author name and email in commit metadata are entirely arbitrary and trivially spoofed;
  attackers can commit malicious code under a lead engineer's or executive's name undetected.
- **Applicability:** All commits and tags pushed to production repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the branch protection API response to verify commit signing enforcement:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection/required_signatures`
  2. Verify that 'enabled: true' is returned.
  3. Negative test, safely scoped: in a disposable test repository (or a scratch branch in a fork) protected by an
     equivalent ruleset, attempt `git commit -m "test unsigned" && git push origin <protected-test-branch> 2>&1` from an
     unsigned test client. Never push a junk unsigned commit to a real protected branch: on a non-compliant repository
     such a push would land on the production branch, and on any branch other than the protected one it proves nothing
     about the protected branch's rule.
  4. Confirm that the remote repository rejects unsigned pushes to the protected branch with an explicit signature
     requirement error.
- **Expected Result:** Required signature rule is enabled on the remote platform; unsigned commits are rejected
  at push time; verified commits display valid GPG/SSH/Sigstore badges.
- **Evidence:** Branch protection signature API query outputs and rejected push execution transcripts.
- **Remediation:** Enable 'Require signed commits' in branch protection settings. Instruct developers to configure
  local GPG or SSH commit signing ('git config --global commit.gpgsign true').
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-7, AU-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Git Documentation — <https://git-scm.com/doc>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-GIT-003 Least Privilege Repository Access and RBAC Administration

- **Requirement:** Repository access permissions MUST adhere to the principle of least privilege. Individual users
  MUST NOT be granted direct collaborator permissions; access MUST be managed through centralized IdP-synced team
  groups (RBAC). Write access MUST be restricted to active development team members, administrative privileges MUST
  be limited to designated repository custodians, and outside collaborators MUST be subject to explicit approvals.
- **Security Objective:** Prevent overprivileged access to source repositories and minimize the attack surface
  resulting from compromised user credentials.
- **Risk:** Granting broad write or administrative access allows compromised developer accounts to alter security
  settings, delete repositories, disable branch protections, or leak proprietary IP.
- **Applicability:** All enterprise repository management platforms and organizational accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository collaborator permissions via platform API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/collaborators?affiliation=direct`
  2. Verify that direct individual collaborator assignments are zero (or minimal and documented).
  3. Verify that repository permissions are inherited through IdP-synchronized teams (e.g., Engineering-Core: triage/write).
  4. Confirm that administrative permissions are limited to fewer than 3 designated owners.
- **Expected Result:** Repository permissions are managed exclusively via team mappings; administrative roles are
  strictly minimized; unauthenticated or excessive write access is eliminated.
- **Evidence:** Collaborator API query reports and organization team permission mappings.
- **Remediation:** Remove direct user permissions. Group developers into functional teams linked to SAML/SCIM
  identity providers. Downgrade unnecessary administrative roles to Write or Maintain.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-GIT-004 Linear History Enforcement and Fast-Forward Merge Policies

- **Requirement:** Protected branches MUST enforce a linear commit history by mandating Squash Merging or Rebase
  Merging for all pull requests. Merge commits ('git merge --no-ff') that introduce non-linear branching topologies
  and complex multi-parent graphs MUST be prohibited in repository pull request settings.
- **Security Objective:** Ensure a clean, auditable, and easily traceable commit timeline where every commit corresponds
  to an atomic, reviewed change set.
- **Risk:** Non-linear merge graphs obscure commit order, make automated bisecting and security auditing difficult,
  and can be exploited by attackers to conceal unauthorized changes within tangled merge nodes.
- **Applicability:** All primary and release branches in Git repositories.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository merge configuration settings via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo> | jq '.allow_merge_commit'`
  2. Verify that 'allow_merge_commit' is false, or that branch protection explicitly requires linear history:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection`
  3. Inspect recent commit logs on the main branch to verify linear commit topology:
     `git log --graph --oneline -n 20`
- **Expected Result:** Repository settings enforce linear history; merge commits are disabled in favor of squash or
  rebase merging; Git history graph presents a single linear progression.
- **Evidence:** Repository settings API response and linear Git graph terminal transcripts.
- **Remediation:** Enable 'Require linear history' in branch protection rules. Disable merge commits in repository
  pull request settings, permitting only Squash and Rebase merges.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Git Documentation — <https://git-scm.com/doc>

### DEV-GIT-005 Scoped Personal Access Tokens (PATs) and Automated Credential Expiry

- **Requirement:** Access to repository APIs and Git over HTTPS MUST utilize fine-grained, repository-scoped Personal
  Access Tokens (PATs) or short-lived OAuth access tokens. Classic, unscoped personal access tokens MUST be prohibited
  by organizational policy. Tokens MUST define explicit expiration dates (maximum lifetime <= 90 days, recommended 30 days)
  and least-privilege resource permissions (e.g. read-only contents, pull requests write).
- **Security Objective:** Prevent overprivileged API credentials from persisting indefinitely and restrict the blast
  radius of compromised developer tokens.
- **Risk:** Classic, unexpired tokens with broad organizational scopes allow attackers who harvest a single token
  to read and alter all repositories across the entire enterprise indefinitely.
- **Applicability:** All developer credentials, automation accounts, and API access tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit organizational personal access token policy settings via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/orgs/<org>/personal-access-token-requests`
  2. Verify that fine-grained PATs require administrator approval.
  3. Verify that organizational policy restricts or completely disables classic PAT usage across enterprise members.
  4. Inspect active token lifetimes to confirm zero tokens exceed 90 days validity without expiration.
- **Expected Result:** Organization enforces fine-grained, repository-scoped PATs with mandatory expiration dates;
  classic unscoped tokens are blocked.
- **Evidence:** Organization PAT governance settings manifests and token policy configuration exports.
- **Remediation:** Enforce fine-grained PAT policies in organization settings. Require developers to regenerate
  tokens with specific repository scopes and 30-day expiration windows.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-2, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-GIT-006 Repository Audit Logging, Anomaly Detection, and SIEM Streaming

- **Requirement:** Version control platforms MUST generate comprehensive, tamper-evident audit logs capturing all
  administrative and developer events (including repository creation, deletion, visibility changes, collaborator
  modifications, branch protection alterations, SSH key additions, and deploy key usage). Audit logs MUST be streamed
  in real time to a central SIEM platform with automated alerting on anomalous actions.
- **Security Objective:** Provide forensic accountability and rapid detection of unauthorized administrative changes
  or credential misuse across repository assets.
- **Risk:** Without centralized audit log streaming, unauthorized changes to security controls (such as temporarily
  disabling branch protections to force-push malicious code) occur silently without detection.
- **Applicability:** All enterprise version control platforms (GitHub Enterprise, GitLab, Bitbucket Server).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify active audit log streaming configuration from the VCS platform to SIEM (Splunk, Datadog, AWS S3, or Sentinel):
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/orgs/<org>/audit-log/streams`
  2. Confirm that audit log streaming is active and reports healthy delivery status.
  3. Query recent audit log events to verify capture of security-critical actions (e.g., repo.create, protected_branch.destroy):
     `curl -s -H "Authorization: token <token>" "https://<vcs-api-endpoint>/orgs/<org>/audit-log?phrase=action:protected_branch"`
- **Expected Result:** Audit log streaming is active and healthy; security events are streamed to external SIEM;
  alert rules trigger on branch protection or permission alterations.
- **Evidence:** Audit log streaming endpoint configuration manifests and SIEM ingestion query transcripts.
- **Remediation:** Configure real-time audit log streaming to enterprise SIEM via webhook or cloud storage integration.
  Implement high-priority alert rules for repository permission and branch protection modifications.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-6, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-GIT-007 Fork and Pull Request Execution Boundary Isolation

- **Requirement:** CI/CD workflows triggered by external pull requests or repository forks MUST execute within
  isolated, unprivileged runtime boundaries. Workflows triggered by 'pull_request_target' or unreviewed external
  forks MUST NOT be granted repository write tokens ('GITHUB_TOKEN: write') or access to production secrets and
  deployment credentials. Untrusted fork pull requests MUST require mandatory manual approval by an authorized
  maintainer prior to executing CI workflow runs.
- **Security Objective:** Prevent external pull requests from executing arbitrary malicious code within privileged
  CI/CD runner contexts or exfiltrating repository secrets.
- **Risk:** Workflows that check out untrusted pull request code with write access or secret access (the 'pwn-request'
  vulnerability) allow attackers to submit malicious PRs that steal production keys or compromise internal build runners.
- **Applicability:** All public repositories, open-source projects, and multi-tenant enterprise repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the fork pull request contributor approval setting (this is a distinct
     setting from `actions/permissions/access`, which governs reusable-workflow access
     for private repositories and proves nothing about fork PR approvals):

     ```bash
     curl -s -H "Authorization: token <token>" \
       https://<vcs-api-endpoint>/repos/<org>/<repo>/actions/permissions/fork-pr-contributor-approval
     ```

  2. Verify that fork pull requests from outside collaborators require approval before running workflows.
  3. Inspect CI workflow files for dangerous usage of 'pull_request_target' combined with 'actions/checkout' of head refs:
     `grep -rn -B 5 -A 10 'pull_request_target' .github/workflows/ | grep -E 'ref:.*head'`
  4. Verify that workflow permissions default to 'contents: read' with zero secrets accessible to fork triggers.
- **Expected Result:** Fork pull requests require maintainer approval before workflow execution; workflow permissions
  default to read-only; secrets are completely unavailable to pull request runs from forks.
- **Evidence:** Repository Actions workflow permissions API settings and workflow YAML definition files.
- **Remediation:** Configure repository settings to require maintainer approval for all outside collaborator workflow runs.
  Refactor workflows using 'pull_request_target' to never check out or execute untrusted code in a privileged context.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-GIT-001 | Mandatory Branch Protection Rules on Default and Release Branches | Required | NOT-TESTED | | | | |
| DEV-GIT-002 | Cryptographically Enforced Commit and Tag Signing | Required | NOT-TESTED | | | | |
| DEV-GIT-003 | Least Privilege Repository Access and RBAC Administration | Required | NOT-TESTED | | | | |
| DEV-GIT-004 | Linear History Enforcement and Fast-Forward Merge Policies | Recommended | NOT-TESTED | | | | |
| DEV-GIT-005 | Scoped Personal Access Tokens (PATs) and Automated Credential Expiry | Required | NOT-TESTED | | | | |
| DEV-GIT-006 | Repository Audit Logging, Anomaly Detection, and SIEM Streaming | Required | NOT-TESTED | | | | |
| DEV-GIT-007 | Fork and Pull Request Execution Boundary Isolation | Required | NOT-TESTED | | | | |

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
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- Git Documentation — <https://git-scm.com/doc> — GPLv2

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
