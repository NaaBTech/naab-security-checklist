# Dependency Security Checklist

## Metadata

- **Checklist ID:** DEV-DEPS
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

Software dependencies form the bedrock of modern application architectures, yet they simultaneously represent one of the most volatile
and vulnerable links in the software supply chain. Attackers routinely exploit weaknesses in package resolution logic—such as dependency
confusion, typosquatting, unpinned floating versions, and hijacked maintainer accounts—to trick package managers into downloading and
executing malicious code. Because package installation hooks frequently execute with full developer or CI runner privileges, a single
compromised package can lead to complete infrastructure compromise.

Securing third-party dependencies requires establishing rigorous controls over package resolution, provenance, and storage. Organizations
must deploy authenticated private package registries that enforce scoped namespaces, reserve proprietary internal package names on public
registries to defeat dependency confusion, and enforce strict cryptographic integrity checks against immutable lockfiles. Furthermore,
unpinned floating version ranges must be prohibited in favor of exact version digests, candidate libraries must undergo automated security
evaluation prior to intake, and critical dependencies must be mirrored locally to protect against upstream deletion. Aligning dependency
governance with NIST SP 800-218 (SSDF) and OpenSSF Scorecard guarantees robust supply chain resilience.

This checklist establishes mandatory security requirements for dependency acquisition, resolution, and lifecycle governance. Assessment
procedures verify that dependency confusion defenses protect internal namespaces, private registries enforce authentication and scoping,
lockfiles cryptographically verify package integrity hashes, unpinned version wildcards are eliminated, new packages undergo automated
quarantine evaluation, local mirrors guard against upstream unavailability, and advisory monitoring tracks emerging threats.

## 2. Scope

**In scope**

- Dependency Confusion and Namespace Reservation (`DEV-DEPS-001`)
- Authenticated and Scoped Private Package Registries (`DEV-DEPS-002`)
- Cryptographic Lockfile Integrity Verification (`DEV-DEPS-003`)
- Prohibition of Unpinned Floating Dependencies (`DEV-DEPS-004`)
- Automated Dependency Intake and Quarantine Evaluation (`DEV-DEPS-005`)
- Local Mirroring and Fallback Resilience (`DEV-DEPS-006`)
- Dependency Vulnerability Tracking and Upstream Monitoring (`DEV-DEPS-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All organizations maintaining internal, proprietary, or private packages alongside public package
  managers.
- All enterprise software engineering workstations and automated CI build environments.
- All software builds consuming third-party dependencies.
- All manifest files across all software projects.
- All new third-party dependency additions across enterprise development teams.
- All production applications and mission-critical software systems.
- All third-party dependencies deployed in production environments.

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

### DEV-DEPS-001 Dependency Confusion and Namespace Reservation

- **Requirement:** Organizations MUST enforce strict defenses against dependency confusion attacks. Internal proprietary package names
  MUST utilize dedicated organizational scopes (e.g., `@myorg/package` in npm) configured in package managers to resolve exclusively to
  authenticated private registries. Additionally, organizations MUST preemptively claim and register their proprietary package names
  and organizational scopes across all public package registries (npm, PyPI, RubyGems, crates.io).
- **Security Objective:** Prevent package managers from resolving internal proprietary packages to public attacker-controlled registries
  that publish higher version numbers.
- **Risk:** Without namespace scoping and public reservation, an external attacker can register an internal package name on the public
  npm or PyPI registry with an elevated version number (e.g., `99.0.0`), causing build systems to download and execute malicious code.
- **Applicability:** All organizations maintaining internal, proprietary, or private packages alongside public package managers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect package manager configuration files (`.npmrc`, `pip.conf`, `nuget.config`) across all repositories.
  2. Verify that internal packages are strictly referenced under an organizational scope (e.g., `@myorg/`).
  3. Verify that registry routing directives bind the organizational scope exclusively to the internal private repository URL.
  4. Query public registries (e.g., `npm view @myorg/package` or `pip index versions <package>`) to verify that proprietary package
     names are claimed and cannot be registered by unauthorized external actors.
- **Expected Result:** Internal packages use scoped namespaces bound exclusively to private registries; public registry names are claimed
  and protected against external registration.
- **Evidence:** Package manager configuration files demonstrating scoped registry bindings and public registry reservation confirmations.
- **Remediation:** Scope all internal packages under `@org/` prefixes. Configure `.npmrc` with
  `@org:registry=https://<internal-repo>/`. Preemptively register placeholder packages on public registries for all
  internal package names.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-DEPS-002 Authenticated and Scoped Private Package Registries

- **Requirement:** All dependency resolution requests initiated by developer workstations and CI/CD build environments MUST route
  exclusively through authenticated enterprise artifact repositories (such as JFrog Artifactory, Sonatype Nexus, or AWS CodeArtifact).
  Direct unauthenticated access to public package registries MUST be blocked by network firewall boundaries, requiring all public
  packages to be cached, scanned, and authenticated via internal proxies.
- **Security Objective:** Centralize dependency ingestion, enforce governance policies, and ensure non-repudiable access auditing for all
  consumed third-party packages.
- **Risk:** Permitting direct unauthenticated downloads from public registries prevents security teams from tracking which libraries are
  consumed, bypassing malware quarantine and vulnerability scanning gates.
- **Applicability:** All enterprise software engineering workstations and automated CI build environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect developer workstation and CI build environment network egress firewalls; verify that outbound connections to public
     registries (e.g., `registry.npmjs.org`, `pypi.org`) are blocked or redirected.
  2. Verify that package manager configuration files specify internal proxy URLs with mandatory authentication tokens.
  3. Verify that registry access tokens are scoped to minimal necessary permissions (read-only for builds) and rotate automatically.
  4. Test downloading a package without credentials; confirm that the private registry rejects the request with HTTP 401 Unauthorized.
- **Expected Result:** Dependency traffic routes through authenticated internal proxies; direct public registry access is blocked;
  unauthenticated requests are denied.
- **Evidence:** Network firewall egress rules, package manager registry configurations, and registry authentication failure logs.
- **Remediation:** Deploy an internal caching package repository. Configure network firewalls to block direct public registry access.
  Distribute standardized `.npmrc` and `pip.conf` files configuring authenticated internal proxies.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SC-7, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.2.4 — <https://asvs.owasp.org/>

### DEV-DEPS-003 Cryptographic Lockfile Integrity Verification

- **Requirement:** Build and deployment workflows MUST enforce cryptographic integrity verification on all resolved dependencies by
  validating package content hashes against immutable lockfiles (`package-lock.json`, `poetry.lock`, `Cargo.lock`, `go.sum`). Build
  commands MUST operate in strict verification mode (e.g., `npm ci`, `cargo build --locked`), and pipelines MUST abort immediately if a
  downloaded package hash fails to match the lockfile digest.
- **Security Objective:** Guarantee that downloaded dependency packages are byte-identical to the versions evaluated during development
  and have not been altered or tampered with upstream.
- **Risk:** Without cryptographic integrity enforcement, attackers who compromise upstream mirrors or perform man-in-the-middle attacks
  can serve modified, backdoored package archives under existing version numbers.
- **Applicability:** All software builds consuming third-party dependencies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that all repositories commit complete, uncorrupted lockfiles to version control.
  2. Inspect CI workflow build commands; confirm that strict lockfile commands (`npm ci`, `poetry install --no-root`,
     `cargo check --locked`) are used instead of permissive install commands (`npm install`, `pip install`).
  3. Verify that lockfiles record cryptographic SHA-256 or SHA-512 integrity hashes for every direct and transitive dependency.
  4. Test modifying an integrity hash in a test branch; verify that the build command fails with a cryptographic mismatch error.
- **Expected Result:** Build commands strictly enforce lockfile digests; downloaded packages must match recorded cryptographic hashes;
  hash mismatches abort builds immediately.
- **Evidence:** Committed repository lockfiles, CI workflow build scripts demonstrating strict lockfile flags, and error logs from test
  mismatch simulations.
- **Remediation:** Replace permissive install commands with strict lockfile commands (`npm ci`, `pip install --require-hashes`) in all
  build scripts. Ensure lockfiles are tracked in Git and updated only through formal pull requests.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-7, SA-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-DEPS-004 Prohibition of Unpinned Floating Dependencies

- **Requirement:** Manifest files (such as `package.json`, `requirements.txt`, `pom.xml`, `go.mod`) MUST NOT declare unpinned, floating,
  or wildcard version ranges (e.g., `*`, `latest`, `^`, `~`, or unpinned git branch references like `master`). All dependencies MUST
  declare explicit, pinned version numbers, and automated linter gates MUST fail pull requests introducing unconstrained ranges.
- **Security Objective:** Ensure builds are deterministic, reproducible, and immune to unexpected breaking changes or
  malicious version bumps.
- **Risk:** Floating version ranges allow upstream maintainers to automatically push unreviewed code into production builds whenever a
  new minor release or patch is published, creating immediate supply chain vulnerability.
- **Applicability:** All manifest files across all software projects.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan all manifest files for floating range symbols (`*`, `^`, `~`, `>`, `latest`, or branch-based git URLs).
  2. Verify that automated pre-commit linters or CI gates reject pull requests introducing unpinned version ranges.
  3. Verify that build environments configure package managers with `save-exact = true` or equivalent flags.
  4. Confirm that external git references point exclusively to immutable 40-character commit hashes rather than mutable branch names.
- **Expected Result:** Manifest files specify exact, pinned version numbers; zero floating ranges exist; linter checks
  enforce exact pinning.
- **Evidence:** Manifest file contents and automated linter reports verifying strict version pinning.
- **Remediation:** Replace all floating symbols (`^`, `~`, `*`) with exact version strings. Configure `.npmrc` with `save-exact=true`.
  Update Git dependency references to pin immutable commit SHAs.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-DEPS-005 Automated Dependency Intake and Quarantine Evaluation

- **Requirement:** Introduction of new third-party dependencies MUST be governed by an automated intake and quarantine workflow. Newly
  requested packages MUST be placed in an isolated quarantine repository where automated analyzers evaluate package age (quarantining
  packages published < 72 hours ago), author reputation, malware indicators, and OpenSSF Scorecard ratings before releasing
  them to developers.
- **Security Objective:** Prevent zero-day supply chain compromises, typosquatting attacks, and malicious newly published packages from
  immediately contaminating development environments.
- **Risk:** Threat actors publish malicious packages and promote them through rapid social engineering or automated bot networks; without
  quarantine delays, engineers install compromised packages before security researchers detect and revoke them.
- **Applicability:** All new third-party dependency additions across enterprise development teams.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect enterprise artifact repository firewall and quarantine policies (e.g., Nexus Firewall, Artifactory Curation).
  2. Verify that packages published within the preceding 72 hours are automatically quarantined pending security validation.
  3. Verify that automated scanners inspect candidate packages for known malware signatures and install script execution behavior.
  4. Attempt to download a newly published synthetic test package; verify that the repository blocks the download with a quarantine notice.
- **Expected Result:** New packages are held in quarantine for automated evaluation; newly published packages are delayed; malicious or
  unvetted packages cannot be downloaded by developers.
- **Evidence:** Repository curation policy definitions, quarantine logs, and blocked download transcripts.
- **Remediation:** Enable automated dependency quarantine features in internal artifact repositories (e.g., JFrog Curation or Sonatype
  Nexus Firewall). Mandate a 72-hour delay on newly published public package releases.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-DEPS-006 Local Mirroring and Fallback Resilience

- **Requirement:** Organizations MUST maintain local, immutable mirrors and caching proxies for all third-party dependencies utilized in
  production software releases. The internal repository MUST retain cached copies of approved dependencies, ensuring that production
  builds and emergency hotfix deployments can execute successfully even if upstream packages are unpublished, deleted, or registries
  suffer outages.
- **Security Objective:** Protect organizational software build capabilities against upstream package unpublishing, deletions, and
  registry outages.
- **Risk:** Upstream developers can unpublish or delete popular packages without warning (as demonstrated in historical left-pad incidents),
  instantly breaking production builds and preventing emergency security deployments worldwide.
- **Applicability:** All production applications and mission-critical software systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review internal artifact repository caching policies; verify that all resolved third-party packages are permanently cached in local
     storage.
  2. Verify that cached packages are preserved with immutable retention policies, prohibiting automatic cache eviction for active
     dependencies.
  3. Test build execution with external public registry network egress completely disabled; verify that the build succeeds using internal
     mirrors.
  4. Review disaster recovery and backup procedures for internal package mirrors.
- **Expected Result:** All production dependencies are cached locally; builds succeed in complete isolation from external registries;
  local mirrors are backed up and protected against deletion.
- **Evidence:** Artifact repository cache retention policies and verification logs demonstrating successful offline builds using
  internal mirrors.
- **Remediation:** Configure artifact repositories with remote cache repositories that retain packages permanently. Disable automatic
  garbage collection of cached binaries for production dependencies.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  CP-2, SA-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-DEPS-007 Dependency Vulnerability Tracking and Upstream Monitoring

- **Requirement:** Organizations MUST subscribe to authoritative vulnerability intelligence feeds and maintain automated monitoring of
  upstream dependency security advisories. When a new vulnerability or security advisory is published for a consumed dependency, automated
  alerting MUST notify application owners and initiate formal impact assessment within 24 hours.
- **Security Objective:** Ensure immediate organizational awareness and rapid incident response initiation whenever newly discovered
  vulnerabilities affect deployed third-party components.
- **Risk:** Delays in learning about critical upstream zero-day vulnerabilities leave enterprise applications exposed to exploit attacks
  long before scheduled weekly or monthly scanning cycles occur.
- **Applicability:** All third-party dependencies deployed in production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect vulnerability feed subscriptions and alerting integrations (e.g., GitHub Security Advisories, Snyk, or CISA KEV feeds).
  2. Verify that automated webhooks stream newly published advisories affecting repository dependency inventories to AppSec chat channels.
  3. Review vulnerability intake records to confirm that newly published critical advisories trigger impact assessment tickets within
     24 hours.
  4. Confirm that vulnerability notifications include CVSS scores, exploitability status, and recommended remediation versions.
- **Expected Result:** Upstream advisories trigger automated impact assessments within 24 hours; affected application repositories
  receive real-time alerts with actionable remediation guidance.
- **Evidence:** Advisory notification logs, webhook routing configurations, and incident assessment ticketing records.
- **Remediation:** Configure automated security advisory alerts in GitHub, GitLab, or commercial SCA platforms. Establish an AppSec on-call
  rotation responsible for triaging newly disclosed dependency advisories within 24 hours.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  RA-5, SI-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V15.1.1, V15.2.1 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-DEPS-001 | Dependency Confusion and Namespace Reservation | Required | NOT-TESTED | | | | |
| DEV-DEPS-002 | Authenticated and Scoped Private Package Registries | Required | NOT-TESTED | | | | |
| DEV-DEPS-003 | Cryptographic Lockfile Integrity Verification | Required | NOT-TESTED | | | | |
| DEV-DEPS-004 | Prohibition of Unpinned Floating Dependencies | Required | NOT-TESTED | | | | |
| DEV-DEPS-005 | Automated Dependency Intake and Quarantine Evaluation | Recommended | NOT-TESTED | | | | |
| DEV-DEPS-006 | Local Mirroring and Fallback Resilience | Required | NOT-TESTED | | | | |
| DEV-DEPS-007 | Dependency Vulnerability Tracking and Upstream Monitoring | Required | NOT-TESTED | | | | |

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
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
