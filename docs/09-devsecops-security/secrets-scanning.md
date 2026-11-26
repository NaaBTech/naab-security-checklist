# Secrets Scanning Checklist

## Metadata

- **Checklist ID:** DEV-SECRETS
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

Hardcoded credentials, cryptographic private keys, cloud access tokens, database passwords, and API keys embedded in version-controlled
repositories constitute one of the most critical and pervasive attack vectors in modern software engineering. Once committed to a Git
repository, secrets persist in commit blobs, reflogs, and cloned developer copies even if removed in subsequent commits. Public exposure or
unauthorized internal access to these secrets frequently leads to catastrophic account takeovers, lateral network penetration, and massive
data exfiltration.

Remediating hardcoded secrets requires a comprehensive defense-in-depth architecture combining preventative client-side checks, server-side
push protection gates, continuous historical repository scanning, and rapid automated revocation. While client-side hooks intercept
credentials before they leave developer machines, centralized push protection provides an un-bypassable server-side barrier that prevents
unverified tokens from entering remote repositories. Aligning secret scanning with NIST SP 800-218 (SSDF Practices PO.3 and RV.1) and
OWASP ASVS standards ensures that sensitive credentials are systematically detected and mitigated.

This checklist establishes mandatory controls for secrets scanning across the software development lifecycle. Assessment procedures verify
that client-side pre-commit hooks intercept local secrets, server-side push protection blocks incoming leaks, full repository histories
undergo periodic deep analysis, detected leaks trigger automated revocation and alerting, custom regexes detect proprietary token formats,
compromised secrets are safely purged from Git history, and allowlisted baselines undergo periodic security review.

## 2. Scope

**In scope**

- Client-Side Pre-Commit Secret Scanning (`DEV-SECRETS-001`)
- Server-Side Push Protection (`DEV-SECRETS-002`)
- Historical Repository and Reflog Scanning (`DEV-SECRETS-003`)
- Automated Secret Revocation and Alerting (`DEV-SECRETS-004`)
- Custom Token Patterns and High-Entropy Rules (`DEV-SECRETS-005`)
- Safe Historical Secret Purging (`DEV-SECRETS-006`)
- Structured Allowlisting and Baseline Management (`DEV-SECRETS-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All developer workstations and local development repositories.
- All organizational repositories hosted on managed or self-hosted VCS platforms.
- All repositories, particularly those with long development histories or transitioning from private to
  public visibility.
- All production secrets, cloud provider IAM credentials, and third-party SaaS tokens.
- All organizations maintaining proprietary token formats or internal authentication services.
- All incident responses involving secrets committed to version control.
- All repositories utilizing automated secrets scanning pipelines.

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

### DEV-SECRETS-001 Client-Side Pre-Commit Secret Scanning

- **Requirement:** Development environments MUST enforce automated pre-commit and pre-push hooks (utilizing tools such as Gitleaks,
  TruffleHog, or framework-native linters) that scan staged changes for high-entropy strings, private keys, and credential patterns before
  commits are created or pushed to remote repositories.
- **Security Objective:** Intercept and prevent credentials from being committed to local Git histories, stopping leaks at the source.
- **Risk:** Without local pre-commit scanning, developers routinely commit temporary testing tokens, API keys, and environment files, which
  are subsequently pushed to remote repositories and exposed to collaborators or public networks.
- **Applicability:** All developer workstations and local development repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the repository root for pre-commit configuration files: `.pre-commit-config.yaml` or `.gitleaks.toml`.
  2. Verify that secret scanning hooks are registered and set to execute on the `pre-commit` or `pre-push` stage.
  3. Attempt to stage and commit a dummy synthetic secret pattern (e.g., an AWS test key pattern); verify that the hook aborts the commit.
- **Expected Result:** Pre-commit hooks run automatically upon commit creation; commits containing high-entropy strings or secret patterns
  are rejected with clear remediation instructions.
- **Evidence:** Repository `.pre-commit-config.yaml` configuration and terminal transcript of pre-commit hook rejecting a simulated secret.
- **Remediation:** Configure `.pre-commit-config.yaml` with Gitleaks or TruffleHog hooks. Mandate hook installation across developer setups
  via onboarding scripts and repository setup documentation.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, IA-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-SECRETS-002 Server-Side Push Protection

- **Requirement:** Version control platforms MUST enforce server-side push protection across all repositories. Commits containing detected
  secrets (including cloud provider keys, API tokens, and private certificates) MUST be automatically blocked at push time, requiring the
  committer to remove the secret or obtain an approved security bypass before the push is accepted.
- **Security Objective:** Provide an authoritative, server-enforced security barrier that prevents secrets from entering remote
  repositories even if client-side hooks are bypassed or absent.
- **Risk:** Client-side hooks can be disabled or bypassed by developers; without server-side push protection, leaked secrets enter the
  central repository where they trigger alerts only after the exposure has already occurred.
- **Applicability:** All organizational repositories hosted on managed or self-hosted VCS platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository security settings via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>`
  2. Verify that 'security_and_analysis.secret_scanning.status' is enabled.
  3. Verify that 'security_and_analysis.secret_scanning_push_protection.status' is enabled.
  4. Confirm that push protection bypass permissions are restricted to repository administrators or require formal justification.
- **Expected Result:** Push protection is globally active; remote pushes containing detected secrets are blocked at the network transport
  level; bypass actions generate security audit logs.
- **Evidence:** API output confirming secret scanning and push protection enablement, and push rejection logs for test credential pushes.
- **Remediation:** Enable Secret Scanning and Push Protection in repository or organization-level security settings. Restrict bypass
  privileges and establish alerts on bypass events.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### DEV-SECRETS-003 Historical Repository and Reflog Scanning

- **Requirement:** Repositories MUST undergo periodic automated full-history scans across all historical commits, stashes, tags, branches,
  and pull request histories to identify previously committed secrets that may remain embedded in git objects even after being deleted
  from the working directory.
- **Security Objective:** Identify dormant or legacy secrets lingering in repository commit histories, branches, and orphaned git blobs.
- **Risk:** Developers often delete hardcoded secrets in subsequent commits without sanitizing Git history; attackers scanning cloned
  repositories or public forks can easily extract these historical credentials.
- **Applicability:** All repositories, particularly those with long development histories or transitioning from private to
  public visibility.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Clone the full repository with all branches and tags: `git clone --mirror <repo-url>`
  2. Execute a deep history scan using Gitleaks:
     `gitleaks detect --source . --verbose --report-format json --report-path gitleaks-history.json`
  3. Review the generated report to confirm zero unmitigated or active secrets are embedded in the Git history.
  4. Verify that historical scans run automatically on a scheduled basis (e.g., weekly CI schedule).
- **Expected Result:** Full history scan runs across all commits, tags, and branches; all historical findings are either verified as
  revoked/purged or validated as false positives.
- **Evidence:** Gitleaks or TruffleHog scan execution reports and scheduled CI workflow definition files.
- **Remediation:** Run historical scans across all repositories. Immediately revoke and rotate any discovered active secrets, and purge the
  sensitive blobs from Git history.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, RA-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-SECRETS-004 Automated Secret Revocation and Alerting

- **Requirement:** When a secret leak is detected by VCS scanning or partner notification networks, an automated alerting pipeline MUST
  immediately notify the security operations team and trigger automated credential revocation or rotation workflows with the credential
  issuer.
- **Security Objective:** Minimize the exposure window of compromised credentials by automating revocation and incident response actions.
- **Risk:** Delays in manual credential revocation allow attackers who monitor public repositories or compromised VCS platforms to exploit
  leaked tokens within seconds of publication.
- **Applicability:** All production secrets, cloud provider IAM credentials, and third-party SaaS tokens.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query active secret scanning alerts via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/secret-scanning/alerts`
  2. Inspect webhook configurations for secret scanning alert triggers (`secret_scanning_alert` events).
  3. Verify that secret alerts automatically create high-priority incident tickets in Jira or PagerDuty.
  4. Confirm that partner revocation programs (e.g., GitHub Secret Scanning Partner Program) are enabled for supported cloud providers.
- **Expected Result:** Secret scanning alerts trigger real-time security notifications; cloud provider partner integrations automatically
  revoke compromised keys upon public exposure.
- **Evidence:** Webhook delivery logs, incident ticketing audit records, and partner revocation confirmation notices.
- **Remediation:** Configure VCS webhooks to stream secret scanning alerts to SOAR pipelines or SIEM. Enable partner revocation programs
  for AWS, Azure, GCP, Slack, and other supported credential providers.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, IR-4, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP ASVS v5.0.0, V13.3.4 — <https://asvs.owasp.org/>

### DEV-SECRETS-005 Custom Token Patterns and High-Entropy Rules

- **Requirement:** Organizations MUST define custom regular expressions, Shannon entropy thresholds, and keyword matching rules for
  internal credentials, including proprietary authentication tokens, database connection strings, internal service tokens, and private
  cryptographic key headers that are not covered by generic vendor rule sets.
- **Security Objective:** Extend secrets detection capabilities to encompass proprietary, internal, and domain-specific credential formats.
- **Risk:** Generic scanner rulesets only detect well-known vendor tokens (e.g., AWS, GitHub, Stripe); proprietary JWTs, internal API keys,
  and custom database connection strings bypass detection and remain exposed.
- **Applicability:** All organizations maintaining proprietary token formats or internal authentication services.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `.gitleaks.toml` or organizational VCS custom pattern configurations.
  2. Verify that custom regex rules exist for internal token prefixes, proprietary API keys, and connection strings.
  3. Test custom rules against a synthetic file containing sample internal token strings; confirm that the scanner detects them.
  4. Verify that entropy analysis thresholds are configured to detect high-entropy hex and base64 strings.
- **Expected Result:** Custom token patterns detect internal credential formats; entropy rules identify unformatted cryptographic keys.
- **Evidence:** Repository `.gitleaks.toml` configuration file and test scan output validating custom pattern matches.
- **Remediation:** Author custom pattern definitions in `.gitleaks.toml` matching organizational token schemas (e.g., `corp_` token
  prefixes followed by 32 alphanumeric characters). Deploy the configuration across all organizational repositories.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-4, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### DEV-SECRETS-006 Safe Historical Secret Purging

- **Requirement:** Whenever a secret is committed to repository history, it MUST be treated as compromised and immediately revoked and
  rotated in production. If the repository is public or shared across trust boundaries, the commit history MUST be sanitized using
  dedicated tools (such as `git-filter-repo`) to purge the secret from all git blobs, trees, and tags, followed by coordinated remote
  force-pushes and reflog expiration.
- **Security Objective:** Ensure leaked credentials are functionally neutralized through revocation and completely removed from version
  control metadata.
- **Risk:** Purging Git history without rotating the underlying credential leaves the active secret exposed in external caches, developer
  forks, and backup systems, providing a false sense of security.
- **Applicability:** All incident responses involving secrets committed to version control.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review secret exposure incident response tickets.
  2. Verify that credential revocation and rotation in production was completed prior to git history rewriting.
  3. Verify that `git-filter-repo` was executed to scrub the secret pattern from all commits, branches, and tags.
  4. Execute `git log -S "<purged_pattern>" --all` to verify that the string cannot be retrieved from any repository commit.
  5. Confirm that repository reflogs were expired (`git reflog expire --expire=now --all`) and garbage collection was run
     (`git gc --prune=now`).
- **Expected Result:** Compromised credentials are immediately revoked; git history is sanitized using `git-filter-repo`; no occurrences
  of the secret string remain in any Git tree or blob.
- **Evidence:** Incident ticketing record documenting key rotation and post-purge Git search verification logs.
- **Remediation:** Execute immediate rotation of the leaked credential. Follow documented procedures using `git-filter-repo --replace-text`
  to scrub occurrences, force-push cleaned branches, and expire reflogs.
- **References:** Git Documentation — <https://git-scm.com/doc>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, IR-4, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.4 — <https://asvs.owasp.org/>

### DEV-SECRETS-007 Structured Allowlisting and Baseline Management

- **Requirement:** Legitimate false positives and non-sensitive test strings MUST be managed using structured, cryptographically hashed
  baselines or explicit inline ignore annotations (e.g., `# gitleaks:allow`). Secret scanning suppression lists MUST require security
  team review and be audited quarterly to prevent accidental allowlisting of real production credentials.
- **Security Objective:** Maintain high detection accuracy while providing controlled, auditable mechanisms for exempting benign test
  fixtures and verified false positives.
- **Risk:** Broad wildcard allowlists (such as ignoring entire directories or test files) frequently blind scanners to real production
  credentials accidentally placed in exempted locations.
- **Applicability:** All repositories utilizing automated secrets scanning pipelines.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect `.gitleaksignore` or baseline suppression files in the repository.
  2. Verify that exemptions use specific commit hashes, file paths, and secret fingerprints rather than broad wildcard directory patterns.
  3. Review the repository commit history for modifications to ignore files; confirm that changes required AppSec review.
  4. Conduct quarterly audits of allowlisted entries to verify that exempted strings are non-functional mock data or expired credentials.
- **Expected Result:** Suppression lists contain only granular, hashed entries; no broad directory wildcards exist; modifications require
  peer review and quarterly audit records are maintained.
- **Evidence:** Repository `.gitleaksignore` file content and quarterly audit review sign-off records.
- **Remediation:** Refactor ignore files to use specific fingerprints or inline `# gitleaks:allow` annotations. Prohibit broad wildcard
  exemptions (`test/*`, `fixtures/*`) in scanner configurations.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-4, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SECRETS-001 | Client-Side Pre-Commit Secret Scanning | Required | NOT-TESTED | | | | |
| DEV-SECRETS-002 | Server-Side Push Protection | Required | NOT-TESTED | | | | |
| DEV-SECRETS-003 | Historical Repository and Reflog Scanning | Required | NOT-TESTED | | | | |
| DEV-SECRETS-004 | Automated Secret Revocation and Alerting | Required | NOT-TESTED | | | | |
| DEV-SECRETS-005 | Custom Token Patterns and High-Entropy Rules | Recommended | NOT-TESTED | | | | |
| DEV-SECRETS-006 | Safe Historical Secret Purging | Required | NOT-TESTED | | | | |
| DEV-SECRETS-007 | Structured Allowlisting and Baseline Management | Recommended | NOT-TESTED | | | | |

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
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- Git Documentation — <https://git-scm.com/doc> — GPLv2
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
