# Software Supply Chain Security Checklist

## Metadata

- **Checklist ID:** DEV-SUPPLY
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

Software supply chain security addresses the integrity, authenticity, and resilience of the entire software production chain, spanning
source code authoring, third-party library dependencies, developer tooling, version control systems, continuous integration pipelines,
compiler toolchains, artifact repositories, and deployment runtime environments. High-profile supply chain compromises (such as SolarWinds,
Codecov, and XZ Utils) have demonstrated that sophisticated adversaries exploit the weakest link in this chain to inject subtle,
untraceable backdoors into trusted software products. Protecting against these threats requires treating the software delivery pipeline as
an auditable, cryptographically verifiable chain of trust.

Securing the modern software supply chain requires adopting authoritative industry frameworks, principally Supply-chain Levels for
Software Artifacts (SLSA v1.0), the OpenSSF (Open Source Security Foundation) Scorecard, and the in-toto metadata framework. Every
production build must generate authenticated, non-forgeable SLSA provenance attestations binding release artifacts to their origin commit.
Supply chain step policies must cryptographically verify that required pipeline steps—such as multi-party peer review, automated security
scans, hermetic compilation, and artifact signing—were executed in authorized environments without unauthorized intervention.

This checklist establishes comprehensive, overarching security controls for governing and verifying the end-to-end software supply chain.
Assessment procedures verify that SLSA provenance is generated and validated, OpenSSF Scorecard benchmarks evaluate repository health,
in-toto supply chain layouts enforce step verification, two-party reviews govern state transitions, compromise detection monitors pipeline
integrity, hermetic compilation ensures reproducible builds, and upstream open-source engagements are responsibly governed.

## 2. Scope

**In scope**

- End-to-End SLSA Provenance Generation (`DEV-SUPPLY-001`)
- OpenSSF Scorecard Compliance and Supply Chain Posture (`DEV-SUPPLY-002`)
- In-Toto Supply Chain Layout and Step Verification (`DEV-SUPPLY-003`)
- Two-Party Review Enforcement Across All Supply Chain Links (`DEV-SUPPLY-004`)
- Supply Chain Compromise Detection and Canary Monitoring (`DEV-SUPPLY-005`)
- Hermetic Build Verification for Critical Releases (`DEV-SUPPLY-006`)
- Upstream Open-Source Contribution and Sponsorship Governance (`DEV-SUPPLY-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All production software releases, binary packages, and container images.
- All internal and open-source software repositories maintained by the organization.
- All high-assurance software applications, core infrastructure components, and regulated software
  releases.
- All software engineering pipelines, production repositories, and deployment environments.
- All version control systems, CI/CD runner pools, and developer identity systems.
- Critical infrastructure software, cryptographic libraries, and core operating system components.
- All enterprises with significant consumption of open-source software components.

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

### DEV-SUPPLY-001 End-to-End SLSA Provenance Generation

- **Requirement:** Build systems MUST automatically generate authenticated, non-forgeable SLSA (Supply-chain Levels for Software Artifacts)
  v1.0 provenance attestations for all production release artifacts. Provenance MUST be generated on isolated, hosted builders (achieving
  SLSA Build Level 2 as a baseline, and SLSA Build Level 3 for critical workloads), capturing the source repository, commit SHA, build
  entry point, workflow inputs, and environment digests.
- **Security Objective:** Provide cryptographic proof connecting built software artifacts back to the exact audited source commit,
  preventing build tampering and unverified code injection.
- **Risk:** Without tamper-proof build provenance, attackers who compromise build runners or artifact repositories can substitute release
  binaries with trojanized payloads that appear authentic to downstream consumers.
- **Applicability:** All production software releases, binary packages, and container images.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect release build workflows for SLSA provenance generation actions (e.g., `slsa-framework/slsa-github-generator`).
  2. Verify that provenance is generated by an isolated trusted builder workflow that cannot be influenced by the build script itself.
  3. Verify the cryptographic signature and format of the generated provenance attestation using `slsa-verifier`:
     `slsa-verifier verify-artifact <artifact> --provenance-path <attestation> --source-uri <repo> --source-tag <tag>`
  4. Confirm that the verification succeeds, validating builder identity, source repository, and commit SHA.
- **Expected Result:** SLSA provenance is generated automatically on trusted builders; `slsa-verifier` validates signature authenticity,
  source repository URI, and commit SHA.
- **Evidence:** Cryptographically signed SLSA provenance JSON documents and `slsa-verifier` execution transcripts.
- **Remediation:** Integrate `slsa-github-generator` or trusted builder runners into release workflows to generate authenticated SLSA
  v1.0 provenance for all release artifacts.
- **References:** SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  in-toto Supply Chain Security Framework — <https://in-toto.io/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-SUPPLY-002 OpenSSF Scorecard Compliance and Supply Chain Posture

- **Requirement:** Organizations MUST continuously monitor and benchmark repository supply chain security posture against the OpenSSF
  Scorecard framework. Repositories MUST achieve and maintain an OpenSSF Scorecard composite score of at least 7.0 out of 10.0, satisfying
  mandatory checks for branch protections, code review, pinned dependencies, token permissions, signed releases, and absence of binaries.
- **Security Objective:** Establish measurable, automated supply chain security baselines aligned with industry consensus standards.
- **Risk:** Repositories with poor supply chain hygiene—such as unpinned dependencies, write-all token permissions, and missing branch
  protections—provide trivial avenues for supply chain infiltration.
- **Applicability:** All internal and open-source software repositories maintained by the organization.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD workflows for automated OpenSSF Scorecard scanning steps (e.g., `ossf/scorecard-action`).
  2. Query the OpenSSF Scorecard API or inspect generated SARIF results for current check scores:
     `curl -s "https://<scorecard-api-endpoint>/projects/<platform>/<org>/<repo>"`
  3. Verify that the overall repository score meets or exceeds the minimum threshold of 7.0/10.0.
  4. Verify that critical individual checks (Branch-Protection, Pinned-Dependencies, Token-Permissions) receive passing scores.
- **Expected Result:** OpenSSF Scorecard action runs continuously in CI; overall repository score is >= 7.0/10.0; critical supply chain
  safeguards pass cleanly.
- **Evidence:** Scorecard action workflow definitions, generated SARIF analysis reports, and Scorecard API query outputs.
- **Remediation:** Remediate failing Scorecard checks by pinning third-party actions to commit SHAs, enforcing branch protections,
  restricting default token permissions to read-only, and removing unvetted compiled binaries from Git history.
- **References:** OpenSSF Scorecard — <https://securityscorecards.dev/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-SUPPLY-003 In-Toto Supply Chain Layout and Step Verification

- **Requirement:** For mission-critical releases and high-assurance software systems, organizations SHOULD implement the in-toto metadata
  framework. Release processes MUST define an authorized supply chain layout signed by project owners, specifying required pipeline steps
  (e.g., author, review, build, scan, package), authorized step function keys, and expected input/output artifact hash bindings.
- **Security Objective:** Enforce cryptographic step-by-step verification of the entire software manufacturing chain, guaranteeing that no
  unauthorized steps or intermediate artifact tampering occurred.
- **Risk:** Provenance alone verifies where a build ran; it cannot verify whether intermediate test suites were bypassed or whether files
  were modified between the review step and the compilation step.
- **Applicability:** All high-assurance software applications, core infrastructure components, and regulated software releases.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect release governance documentation for an approved in-toto layout definition (`root.layout`).
  2. Verify that each pipeline step generates in-toto link metadata capturing input artifact hashes, output hashes, and step commands.
  3. Execute `in-toto-verify` against the release artifacts, layout file, and step link metadata:
     `in-toto-verify --layout root.layout --layout-keys owner.pub`
  4. Confirm that verification succeeds, validating that all required steps executed in sequence with authorized cryptographic keys.
- **Expected Result:** `in-toto-verify` completes with zero errors; all required pipeline steps, reviewer signatures, and artifact hash
  transitions match the approved layout.
- **Evidence:** Signed in-toto layout files, collected link metadata files, and `in-toto-verify` execution transcripts.
- **Remediation:** Model pipeline steps using the in-toto framework. Instrument CI/CD jobs with `in-toto-run` to capture step link metadata
  and enforce verification prior to final artifact release.
- **References:** in-toto Supply Chain Security Framework — <https://in-toto.io/>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>

### DEV-SUPPLY-004 Two-Party Review Enforcement Across All Supply Chain Links

- **Requirement:** Every state transition and modification throughout the software supply chain—including source code commits, build
  workflow modifications, release gate approvals, and production deployment requests—MUST enforce mandatory two-party (four-eyes) review.
  No single human identity MUST possess the capability to unilaterally introduce, build, and deploy software to production.
- **Security Objective:** Eliminate single points of trust and insider threat risks across all stages of the software delivery lifecycle.
- **Risk:** If a single engineer can commit code, modify workflow files, and trigger deployments without secondary validation, an account
  compromise or malicious insider can single-handedly inject and release malware to production.
- **Applicability:** All software engineering pipelines, production repositories, and deployment environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that repository branch protections mandate peer reviews and block author self-approval.
  2. Verify that `.github/workflows/` files are protected by `CODEOWNERS` requiring secondary DevOps or security approval.
  3. Verify that production deployment environments require approval from designated release managers distinct from the code author.
  4. Attempt an end-to-end change promotion using a single user identity; verify that the platform blocks unilateral execution.
- **Expected Result:** Two independent qualified identities are technically required to approve each stage from code commit to production
  deployment; unilateral releases are impossible.
- **Evidence:** Branch protection rules, `CODEOWNERS` configurations, environment protection settings,
  and audit logs showing dual approvals.
- **Remediation:** Configure mandatory peer reviews in branch protection. Assign DevOps ownership to workflow files. Require independent
  approvers in production deployment environments.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-SUPPLY-005 Supply Chain Compromise Detection and Canary Monitoring

- **Requirement:** Organizations MUST implement active monitoring and threat detection capabilities across software supply chain
  infrastructure. Monitoring MUST detect anomalous VCS events (such as bulk repository permission changes, off-hours branch force-pushes,
  unusual token generation), unexpected CI runner execution patterns, abnormal dependency installation script behavior, and upstream
  maintainer change alerts.
- **Security Objective:** Provide early detection and rapid response capabilities against supply chain compromise attempts targeting
  developer tools, repositories, and CI infrastructure.
- **Risk:** Supply chain compromises often unfold over weeks or months (e.g., slow maintainer account takeovers or covert CI script
  injection); without behavioral monitoring, compromises remain undetected until public exposure.
- **Applicability:** All version control systems, CI/CD runner pools, and developer identity systems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM integration and audit log alert rules for VCS platforms (e.g., GitHub Enterprise audit log streaming).
  2. Verify that alerts trigger on high-risk events: branch protection modifications, admin additions, PAT creations, or secret exports.
  3. Verify that CI runner behavioral monitoring (e.g., Falco or Tetragon eBPF sensors) detects abnormal outbound connections or unexpected
     child processes spawned during builds.
  4. Review alerting dashboards and incident response procedures for supply chain anomaly events.
- **Expected Result:** High-risk VCS and runner anomalies trigger immediate security alerts; SIEM rules continuously monitor supply
  chain infrastructure events.
- **Evidence:** SIEM detection rule definitions, audit log streaming logs, and alert notification transcripts.
- **Remediation:** Enable enterprise audit log streaming to SIEM with alert rules for administrative changes. Deploy runtime security
  monitoring (e.g., eBPF-based Falco) on self-hosted build runners to detect abnormal build-time execution.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-4, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-SUPPLY-006 Hermetic Build Verification for Critical Releases

- **Requirement:** For mission-critical releases, release pipelines SHOULD verify reproducible build integrity by executing parallel,
  independent builds across distinct, isolated hermetic environments. Release artifacts MUST be verified to be bit-for-bit identical
  regardless of the specific build runner instance, proving that build outputs are strictly deterministic functions of audited source code.
- **Security Objective:** Guarantee that release binaries contain no undeclared, non-deterministic, or runner-injected artifacts.
- **Risk:** Non-deterministic builds allow an attacker with transient control of a single build runner to inject a backdoor that cannot be
  reproduced or verified by other builders, evading post-build detection.
- **Applicability:** Critical infrastructure software, cryptographic libraries, and core operating system components.
- **Priority:** Advanced
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute two independent builds of the same source commit on distinct, ephemeral build runners with network egress disabled.
  2. Compute cryptographic SHA-256 digests of the resulting output binaries from both independent builds:
     `sha256sum build1/output.bin build2/output.bin`
  3. Verify that the computed hashes are bit-for-bit identical.
  4. In the event of hash divergence, use `diffoscope` to analyze and identify non-deterministic factors
     (e.g., embedded timestamps, file ordering).
- **Expected Result:** Independent hermetic builds produce byte-identical binary outputs; cryptographic hashes match exactly.
- **Evidence:** Dual build execution logs, bitwise comparison reports, and diffoscope analysis confirming reproducible outputs.
- **Remediation:** Eliminate non-deterministic factors in compilation scripts: normalize timestamps using `SOURCE_DATE_EPOCH`, sort file
  lists deterministically, and enforce fixed compiler flags across all build environments.
- **References:** SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-SUPPLY-007 Upstream Open-Source Contribution and Sponsorship Governance

- **Requirement:** Organizations consuming critical open-source software MUST establish formal governance for upstream engagement. Policies
  MUST define approved contribution guidelines for internal engineers contributing to open-source dependencies, establish corporate
  sponsorship programs for maintainers of critical infrastructure libraries, and encourage coordinated vulnerability disclosure.
- **Security Objective:** Support the long-term health, maintenance velocity, and security posture of the open-source ecosystem upon which
  the enterprise depends.
- **Risk:** Relying on open-source dependencies without supporting their maintainers leads to burnout, abandoned projects, and vulnerable
  libraries that become susceptible to malicious takeover schemes (e.g., social engineering of overworked maintainers).
- **Applicability:** All enterprises with significant consumption of open-source software components.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review corporate open-source participation policies and employee contribution guidelines.
  2. Verify that the organization maintains an active sponsorship or funding program for critical open-source dependencies.
  3. Verify that internal engineers contributing upstream follow organizational review guidelines and disclose security flaws responsibly.
  4. Confirm that the organization maintains an inventory of top critical dependencies to guide sponsorship allocations.
- **Expected Result:** Open-source contribution policy is formally documented; corporate sponsorship supports maintainers of critical
  dependencies; responsible disclosure guidelines are maintained.
- **Evidence:** Corporate open-source contribution policy documents, Open Source Program Office (OSPO) records, and sponsorship receipts.
- **Remediation:** Establish an Open Source Program Office (OSPO) or steering committee. Allocate annual corporate funding to sponsor
  key open-source foundations (e.g., Linux Foundation, OpenSSF) and maintainers of critical dependencies.
- **References:** OpenSSF Scorecard — <https://securityscorecards.dev/>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SUPPLY-001 | End-to-End SLSA Provenance Generation | Required | NOT-TESTED | | | | |
| DEV-SUPPLY-002 | OpenSSF Scorecard Compliance and Supply Chain Posture | Required | NOT-TESTED | | | | |
| DEV-SUPPLY-003 | In-Toto Supply Chain Layout and Step Verification | Recommended | NOT-TESTED | | | | |
| DEV-SUPPLY-004 | Two-Party Review Enforcement Across All Supply Chain Links | Required | NOT-TESTED | | | | |
| DEV-SUPPLY-005 | Supply Chain Compromise Detection and Canary Monitoring | Recommended | NOT-TESTED | | | | |
| DEV-SUPPLY-006 | Hermetic Build Verification for Critical Releases | Advanced | NOT-TESTED | | | | |
| DEV-SUPPLY-007 | Upstream Open-Source Contribution and Sponsorship Governance | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- in-toto Supply Chain Security Framework (1.0) — <https://in-toto.io/> — Apache-2.0
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
