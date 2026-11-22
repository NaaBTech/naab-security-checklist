# Code Review Security Checklist

**Checklist ID:** DEV-REVIEW
**Domain:** 09 · DevSecOps & Software Development Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Peer code review represents one of the most effective and foundational controls within a Secure Software Development Lifecycle.
By requiring independent human inspection of source code changes before integration into baseline branches, code reviews systematically
uncover business logic flaws, authorization bypasses, unvalidated input handling, cryptographic misuse, and accidental secret exposures
that automated scanning tools often fail to recognize. When codified with strict organizational policies, code reviews enforce collective
ownership and prevent both well-intentioned developer mistakes and malicious insider tampering.

Without enforced technical review gates, software repositories remain exposed to direct unilateral modifications, hasty emergency hotfixes
that bypass quality assurance, and unvetted third-party bot contributions. Modern branch governance platforms enable automated enforcement
of multi-party approval thresholds, granular code ownership routing (`CODEOWNERS`), automatic review dismissal upon commit changes, and
auditable approval tracking. Aligning code review procedures with NIST SP 800-218 (SSDF Practice PW.7) and OpenSSF Scorecard standards
ensures that every code change undergoes verifiable, independent scrutiny.

This checklist establishes mandatory technical security requirements for code review workflows. Assessment procedures verify that
independent peer review is non-bypassable, code owners are automatically required for sensitive paths, bot-generated pull requests are
rigorously validated, approvals invalidate upon subsequent pushes, structured security review guidelines are applied, high-risk
architectural changes escalate to specialized security personnel, and tamper-evident audit trails record every review decision.

## Controls

### DEV-REVIEW-001 Mandatory Independent Peer Review

- **Requirement:** Every code change targeted to protected baseline branches (such as `main` or release branches) MUST receive at least
  one independent, qualified peer review approval prior to merging. The author of a change MUST be technically blocked from approving
  or merging their own pull request.
- **Security Objective:** Guarantee that all production-bound source code undergoes independent technical inspection, eliminating unilateral
  modifications and author self-approval.
- **Risk:** Permitting developers to merge their own changes without independent peer review allows unvetted bugs, unauthorized backdoors,
  and deliberate tampering to enter production baselines undetected.
- **Applicability:** All protected branches across all organizational repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository branch protection rules via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection`
  2. Verify that 'required_pull_request_reviews' is configured with 'required_approving_review_count' >= 1.
  3. Verify that author self-approval is prohibited in repository pull request settings.
  4. Attempt to create and merge a pull request using the author identity without peer approval; verify that the merge button is disabled.
- **Expected Result:** Pull requests require at least one approving review from an independent collaborator; author self-approval is
  blocked; merges without required approvals are technically prohibited.
- **Evidence:** JSON query output of branch protection settings and pull request interface screenshot showing blocked merge state.
- **Remediation:** Configure branch protection rules or repository rulesets to require at least one approving pull request review and
  enforce review requirements on repository administrators.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-REVIEW-002 Code Ownership Enforcement (CODEOWNERS)

- **Requirement:** Repositories MUST define an authoritative code ownership configuration file (`.github/CODEOWNERS` or equivalent) that
  maps sensitive architectural paths—such as cryptographic implementations, authentication and authorization handlers, database migrations,
  and CI/CD workflow configurations—to designated engineering teams or security specialists. Branch protection MUST mandate approvals from
  the designated code owners before modifications to these paths can merge.
- **Security Objective:** Ensure that changes to critical security controls and infrastructure definitions are reviewed and approved by
  qualified domain experts.
- **Risk:** Without enforced code ownership, non-expert contributors can inadvertently alter cryptographic primitives, disable
  authentication checks, or modify deployment pipelines without the awareness of responsible domain leads.
- **Applicability:** All repositories maintaining security-sensitive components or CI/CD workflow definitions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the repository root, `.github/`, or `docs/` directories for the presence of a valid `CODEOWNERS` file.
  2. Verify that sensitive directory paths (e.g., `.github/workflows/`, `security/`, `auth/`, `crypto/`) are mapped to specific owner teams.
  3. Query branch protection configuration via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection`
  4. Verify that 'require_code_owner_reviews' is set to true.
- **Expected Result:** `CODEOWNERS` file defines explicit ownership for critical security and workflow directories; branch protection
  strictly enforces approval from designated owners prior to merging.
- **Evidence:** Repository `CODEOWNERS` file content and API response confirming `require_code_owner_reviews: true`.
- **Remediation:** Create a `.github/CODEOWNERS` file mapping critical security directories and workflow files to expert teams. Enable
  `Require review from Code Owners` in branch protection settings.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-REVIEW-003 Automated and Bot-Generated Pull Request Verification

- **Requirement:** Pull requests generated by automated tools and bots (such as Dependabot, Renovate, or internal automation services)
  MUST NOT be automatically merged into production branches without either explicit human review or verifiable cryptographic attestation
  and automated passing test suites. Unrestricted auto-merge of third-party dependency bumps MUST be prohibited.
- **Security Objective:** Prevent compromised automated services or malicious dependency updates from silently entering production
  baselines without validation.
- **Risk:** Fully automated merge workflows without rigorous constraints allow malicious dependency versions (e.g., compromised npm or PyPI
  packages) to bypass security oversight and compromise production environments immediately upon publication.
- **Applicability:** All repositories utilizing automated dependency update tools or automation bots.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review repository auto-merge settings and workflow automation configurations:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>`
  2. Confirm whether 'allow_auto_merge' is enabled; if enabled, inspect associated workflow rules governing automated merges.
  3. Verify that auto-merge rules require all status checks (CI tests, vulnerability scans, integration suites) to pass.
  4. Confirm that auto-merge is prohibited for major version updates, workflow file changes, and unverified bot actors.
- **Expected Result:** Automated bot pull requests require passing status checks and human review, or are strictly restricted to verified
  patch-level updates with cryptographic provenance.
- **Evidence:** Repository auto-merge configuration settings and workflow policy files governing bot pull request approvals.
- **Remediation:** Disable unrestricted auto-merge in repository settings. Require human sign-off on automated pull requests or enforce
  strict policy checks verifying package reputation, passing CI suites, and absence of known vulnerabilities before merging.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-REVIEW-004 Review Invalidation on New Commits

- **Requirement:** Existing pull request review approvals MUST be automatically dismissed whenever new commits are pushed to the pull
  request branch. This prevents reviewers from approving benign code that is subsequently modified with unreviewed or malicious changes
  prior to merge.
- **Security Objective:** Guarantee that the final state of code merged into baseline branches reflects precisely what was reviewed and
  approved, eliminating post-approval tampering.
- **Risk:** If approvals persist across new commits, an attacker or contributor can push benign code, obtain approval, and then push
  malicious code that gets merged immediately without requiring renewed review.
- **Applicability:** All protected baseline and release branches.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query branch protection settings for the target branch via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/branches/main/protection`
  2. Verify that 'dismiss_stale_reviews' within 'required_pull_request_reviews' is set to true.
  3. In a test pull request, obtain an approval, push a new commit to the branch, and verify that the approval state resets to pending.
- **Expected Result:** Pushing a new commit immediately dismisses prior pull request approvals and blocks merging until fresh approval
  is recorded.
- **Evidence:** Branch protection API output showing `dismiss_stale_reviews: true` and pull request event timeline showing dismissed
  reviews.
- **Remediation:** Enable `Dismiss stale pull request approvals when new commits are pushed` in the repository branch protection settings
  or repository ruleset.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-REVIEW-005 Structured Security Review Criteria

- **Requirement:** Engineering teams MUST utilize a standardized pull request template and structured review checklist that explicitly
  prompts reviewers to evaluate security considerations, including input validation, output encoding, authentication and authorization
  enforcement, secure secret handling, error handling, and sensitive data logging.
- **Security Objective:** Provide reviewers with consistent, actionable guidance to systematically identify security flaws during peer
  inspection.
- **Risk:** Without structured review criteria, reviewers focus primarily on code style, formatting, or basic functionality while
  overlooking subtle security flaws and architectural vulnerabilities.
- **Applicability:** All software engineering teams and active code repositories.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the repository `.github/PULL_REQUEST_TEMPLATE.md` or organizational review templates.
  2. Verify that the template includes explicit prompts for security aspects (input sanitization, auth checks, error handling).
  3. Review a random sample of recent merged pull requests to confirm that reviewers comment on and verify security checklist items.
- **Expected Result:** Pull request templates contain explicit security verification prompts; merged pull request discussions reflect active
  security evaluation.
- **Evidence:** Repository pull request template file and pull request review comment transcripts demonstrating security evaluations.
- **Remediation:** Deploy a standardized `.github/PULL_REQUEST_TEMPLATE.md` across organizational repositories containing an explicit
  security checklist and links to internal secure coding guidelines.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, PL-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.1.1 — <https://asvs.owasp.org/>;
  OWASP Top 10 Proactive Controls — <https://owasp.org/www-project-proactive-controls/>

### DEV-REVIEW-006 High-Risk Architectural Change Elevation

- **Requirement:** Changes involving high-risk components—such as modifications to cryptographic algorithms, public identity and access
  management policies, network ingress configurations, or security filter pipelines—MUST require mandatory review and formal approval
  from an application security engineer or security architecture review board.
- **Security Objective:** Ensure that architectural alterations impacting enterprise security posture receive specialized expert evaluation
  prior to implementation.
- **Risk:** Permitting general software engineers to unilaterally approve architectural changes to cryptography, authentication protocols,
  or network perimeters frequently leads to structural vulnerabilities that cannot be resolved through routine code patching.
- **Applicability:** All core enterprise applications, identity services, and security-critical systems.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review organizational software engineering policies for documented criteria defining high-risk changes.
  2. Verify that `CODEOWNERS` or automated PR routing bots tag designated AppSec teams whenever high-risk files or modules are modified.
  3. Inspect pull request histories for changes to cryptographic libraries or auth modules; confirm that AppSec approval was recorded.
- **Expected Result:** High-risk changes are systematically routed to qualified security engineers; merging requires explicit AppSec
  sign-off.
- **Evidence:** Documented high-risk change policy, `CODEOWNERS` AppSec team assignments, and pull request approval records from AppSec.
- **Remediation:** Define high-risk paths in `CODEOWNERS` assigning a dedicated security team as a required reviewer. Establish a formal
  security architecture review gate for structural design changes.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-8, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.1.3 — <https://asvs.owasp.org/>

### DEV-REVIEW-007 Review Audit Trail and Commit Association

- **Requirement:** The version control platform MUST maintain an immutable, tamper-evident audit record linking every pull request,
  review comment, approval timestamp, reviewer identity, and final merge commit hash. Bypassing pull request requirements or force-merging
  without recorded reviews MUST be technically restricted and alerted upon.
- **Security Objective:** Provide comprehensive, non-repudiable audit evidence of compliance with code review controls for internal
  governance and external regulatory audits.
- **Risk:** Inability to trace production code to specific approved reviews leaves organizations incapable of verifying change
  authorization, investigating security incidents, or satisfying regulatory audit mandates.
- **Applicability:** All production repositories subject to compliance mandates or enterprise change management policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify repository merge configurations to ensure merge or squash commits preserve pull request links and author info.
  2. Query organizational audit log APIs to verify that review approvals and merge events are permanently recorded:
     `curl -s -H "Authorization: token <token>" "https://<vcs-api-endpoint>/orgs/<org>/audit-log?phrase=action:pull_request.review"`
  3. Verify that audit log retention meets or exceeds organizational policy requirements (minimum 90 days, recommended 365 days).
- **Expected Result:** Audit logs record all review submissions, approvals, dismissals, and merges with timestamps and user identities;
  merge commits maintain traceability to corresponding pull requests.
- **Evidence:** Audit log event records and commit history demonstrating consistent PR references in commit metadata.
- **Remediation:** Configure repository merge strategies to include pull request references in commit titles. Enable enterprise audit
  logging and stream audit events to a centralized SIEM or immutable log store.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>
