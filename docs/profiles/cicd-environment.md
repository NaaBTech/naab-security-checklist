# CI/CD Environment — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to software delivery pipelines and engineering infrastructure: source
control management platforms (Git repositories), peer code review workflows,
CI/CD workflow definitions, ephemeral and self-hosted build runners, dependency
proxies, artifact registries, and automated deployment gates.

This profile does **not** cover:

- Runtime hardening of production web apps, APIs, or Kubernetes clusters
  receiving the deployed artifacts, covered by
  [Internet-Facing Web Application](internet-facing-web-application.md),
  [Public API Service](public-api-service.md), and
  [Kubernetes Cluster](kubernetes-cluster.md).
- Developer workstation endpoint protection, covered by
  [17 · Endpoint Security](../17-endpoint-security/index.md) (authored independently from
  server-side runners, with compliance and sandbox controls cross-linked below).
- Enterprise SSDLC policy governance, third-party vendor intake approvals, and
  risk acceptance workflows in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)
  (planned), whose controls are not yet authored.

The authoritative requirement, verification procedure, evidence, and remediation
for each control live in its defining checklist. **This profile never restates
control text.** It maps which controls secure the software supply chain from
commit to release gate, and in what order to verify them.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| [09 · DevSecOps & Application Security](../09-devsecops-security/index.md) | Authored | Git branch/tag integrity, peer review, pipeline tokens, ephemeral runners, secret scanning, SBOM/SLSA provenance, and deployment gates (`DEV-*`). |
| [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md) | Authored | Keyless OIDC container image signing in pipelines (`CTR-SIGNING`). |
| [10 · Identity & Access Management](../10-identity-access-security/index.md) | Authored | Privileged session brokering, dual-control approvals, and hardware-backed signing keys (`IAM-PAM`, `IAM-MACHINE`). |
| [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) | Authored | Ephemeral OIDC workload secrets and post-quantum cryptographic agility (`CRY-SECRETS`, `CRY-ALGO`). |
| [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Authored | Privileged and pipeline administrative action auditing (`LOG-AUDIT`). |
| [17 · Endpoint Security](../17-endpoint-security/index.md) | Authored | Developer workstation FDE, isolated compilation sandboxes, and MDM compliance gates (`END-ENCRYPT`, `END-APPCONTROL`, `END-COMPLIANCE`). |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Planned | Organizational SSDLC policy approval, vendor intake governance, and compliance tracking (controls not yet authored). |

## Required baseline controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`DEV-GIT-001`](../09-devsecops-security/git-repository-security.md) | Enforce branch protection on default and release branches | Block force pushes, branch deletion, and unreviewed direct commits to protected branches. |
| [`DEV-GIT-002`](../09-devsecops-security/git-repository-security.md) | Require cryptographically signed commits and tags | Verify developer SSH/GPG/Sigstore signatures before accepting merges or release tags. |
| [`DEV-GIT-007`](../09-devsecops-security/git-repository-security.md) | Isolate fork and pull request execution boundaries | Never expose production secrets or write tokens to workflows triggered by untrusted PRs. |
| [`DEV-REVIEW-001`](../09-devsecops-security/code-review-security.md) | Mandate independent peer review before merge | Require approval from an independent reviewer other than the commit author. |
| [`DEV-CICD-001`](../09-devsecops-security/ci-cd-pipeline-security.md) | Enforce least-privilege CI/CD execution tokens | Default workflow permissions to read-only and grant write scopes per job only. |
| [`DEV-CICD-002`](../09-devsecops-security/ci-cd-pipeline-security.md) | Pin third-party pipeline actions to full commit SHAs | Prohibit mutable branch or major-version tags for external CI actions and templates. |
| [`DEV-CICD-003`](../09-devsecops-security/ci-cd-pipeline-security.md) | Prevent workflow script injection from untrusted context | Sanitize PR titles, branch names, and issue inputs via environment variables, not inline expansion. |
| [`DEV-CICD-005`](../09-devsecops-security/ci-cd-pipeline-security.md) | Use OIDC workload identity federation instead of static keys | Issue short-lived cloud/registry tokens scoped to repository, branch, and environment claims. |
| [`DEV-BUILD-001`](../09-devsecops-security/build-environment-security.md) | Execute builds on ephemeral, disposable runners | Destroy build runners after every job to eliminate cross-build persistence and cache poisoning. |
| [`DEV-BUILD-002`](../09-devsecops-security/build-environment-security.md) | Isolate runner network egress and cloud metadata | Block IMDS access and restrict outbound runner network traffic to approved registries. |
| [`DEV-SECRETS-002`](../09-devsecops-security/secrets-scanning.md) | Enforce server-side secret push protection | Block pushes containing detected API keys, private keys, or credentials at the Git server. |
| [`DEV-SUPPLY-001`](../09-devsecops-security/software-supply-chain-security.md) | Generate end-to-end SLSA provenance attestations | Produce signed SLSA v1.0 provenance inside isolated builder workflows, not developer hosts. |
| [`DEV-ARTIFACT-001`](../09-devsecops-security/artifact-integrity.md) | Store build outputs in immutable artifact repositories | Prevent overwriting or mutating published package versions and container digests. |
| [`DEV-RELEASE-001`](../09-devsecops-security/release-deployment-security.md) | Enforce binary authorization at deployment | Verify artifact signatures and SLSA provenance before permitting production rollout. |
| [`CRY-SECRETS-003`](../12-cryptography-secrets/secrets-management.md) | Use dynamic short-lived credentials and workload federation | Eliminate long-lived deployment PATs and static cloud keys from CI secret stores. |
| [`END-ENCRYPT-001`](../17-endpoint-security/disk-encryption.md) | Verify live FDE across developer workstations | Protect cached source trees, SSH keys, and local signing tokens on developer endpoints. |
| [`END-COMPLIANCE-002`](../17-endpoint-security/device-compliance.md) | Gate repository and pipeline access on live posture | Require compliant encrypted, patched, EDR-healthy endpoints before issuing Git/CI SSO tokens. |
| [`LOG-AUDIT-001`](../13-logging-monitoring/audit-trails.md) | Audit privileged account and administrative actions | Stream Git org, runner pool, secret store, and pipeline admin events to the central SIEM. |

## Recommended additional controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`DEV-BUILD-004`](../09-devsecops-security/build-environment-security.md) | Adopt hermetic and deterministic build toolchains | Reconcile pinned lockfiles and reproducible build outputs to detect build tampering. |
| [`DEV-DEPS-005`](../09-devsecops-security/dependency-security.md) | Automate intake and quarantine for external dependencies | Gate newly published open-source packages through private proxy vetting before build use. |
| [`DEV-IAC-005`](../09-devsecops-security/infrastructure-as-code-security.md) | Enforce policy-as-code checks on IaC pull requests | Block Terraform/Kubernetes manifest merges that violate security guardrails before apply. |
| [`DEV-SBOM-004`](../09-devsecops-security/software-bill-of-materials.md) | Integrate VEX alongside build-time SBOMs | Publish CycloneDX/SPDX SBOMs paired with machine-readable exploitability statements. |
| [`DEV-SUPPLY-003`](../09-devsecops-security/software-supply-chain-security.md) | Verify multi-step supply chain layouts with in-toto | Cryptographically link source, test, build, and packaging steps against a signed layout. |
| [`DEV-SAST-007`](../09-devsecops-security/static-application-security-testing.md) | Run incremental diff SAST with fast PR feedback | Surface high-confidence static findings on changed lines before peer review sign-off. |
| [`CTR-SIGNING-004`](../08-container-orchestration-security/image-signing-verification.md) | Use keyless OIDC signing for container images | Sign container digests using ephemeral Sigstore certificates bound to workflow OIDC claims. |
| [`IAM-PAM-004`](../10-identity-access-security/privileged-access-management.md) | Proxy and record privileged administrative sessions | Broker emergency CI/CD admin and runner-host access through audited session proxies. |
| [`END-APPCONTROL-006`](../17-endpoint-security/application-control.md) | Isolate developer build toolchains in sandboxes | Contain compiler/toolchain execution in signed dev drives or VMs without disabling allowlisting fleet-wide. |

## Advanced controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`DEV-SUPPLY-006`](../09-devsecops-security/software-supply-chain-security.md) | Verify hermetic builds for critical releases | Build sensitive releases with network egress disabled post-fetch and verify reproducible hashes. |
| [`IAM-PAM-006`](../10-identity-access-security/privileged-access-management.md) | Require dual-control approval for high-impact actions | Enforce multi-party sign-off for production environment approvals, key rotations, and branch overrides. |
| [`IAM-MACHINE-006`](../10-identity-access-security/machine-identities.md) | Protect critical signing and machine keys in HSMs | Store long-lived release signing roots and artifact notary keys in hardware-backed modules. |
| [`CRY-ALGO-006`](../12-cryptography-secrets/cryptographic-algorithms.md) | Maintain cryptographic agility and PQC readiness | Abstract signing and attestation formats so algorithms can upgrade without breaking verification. |

## Implementation notes

### Protecting the pipeline from untrusted pull requests

The highest-risk boundary in CI/CD is code execution triggered by external forks
or unreviewed branches (`DEV-GIT-007`, `DEV-CICD-003`). Workflows triggered on
untrusted pull request contexts must never mount deployment credentials
(`DEV-CICD-005`), run with elevated `GITHUB_TOKEN` or pipeline scopes
(`DEV-CICD-001`), or share persistent runners and build caches (`DEV-BUILD-001`)
with protected release jobs.

### Pinned dependencies and runner egress control

Pinning third-party workflow actions by full commit SHA (`DEV-CICD-002`)
prevents upstream tag hijacking, while restricting runner network egress and
cloud metadata access (`DEV-BUILD-002`) contains malicious build scripts or
compromised dependencies (`DEV-DEPS-005`) if they execute during compilation.

### Provenance from commit to production gate

Commit signing (`DEV-GIT-002`), independent peer review (`DEV-REVIEW-001`),
non-falsifiable SLSA provenance (`DEV-SUPPLY-001`), immutable artifact storage
(`DEV-ARTIFACT-001`), and deployment-time binary authorization
(`DEV-RELEASE-001`) only establish end-to-end integrity when every link is
enforced; an unverified deployment target or mutable artifact tag breaks the
entire chain.

## Important dependencies

- **Depends on:** `DEV-GIT-001` and `DEV-REVIEW-001` — pipeline trust rules
  (`DEV-CICD-005`) and SLSA provenance (`DEV-SUPPLY-001`) are meaningless if an
  attacker can push directly to the default branch or bypass peer review.
- **Depends on:** `DEV-BUILD-001` and `DEV-BUILD-002` — non-falsifiable build
  provenance (`DEV-SUPPLY-001`) and keyless OIDC signing (`CTR-SIGNING-004`)
  require isolated, ephemeral builders so prior jobs cannot tamper with the
  signing environment or exfiltrate OIDC tokens.
- **Apply in order:** `DEV-GIT-001` → `DEV-REVIEW-001` → `DEV-SECRETS-002` →
  `DEV-CICD-001` → `DEV-CICD-002` → `DEV-BUILD-001` → `DEV-CICD-005` →
  `DEV-SUPPLY-001` → `DEV-ARTIFACT-001` → `DEV-RELEASE-001`. Source governance
  and runner isolation must precede federated signing and production binary
  authorization.
- **Operational interplay:** `DEV-CICD-005`, `CRY-SECRETS-003`, and
  `DEV-SECRETS-002` work together to eliminate static credentials: push
  protection stops accidental secret commits while OIDC workload federation
  removes the need to store cloud deployment keys inside pipeline settings.

## Control references

- [`DEV-GIT`](../09-devsecops-security/git-repository-security.md) — branch
  protection, commit signing, and PR isolation.
- [`DEV-REVIEW`](../09-devsecops-security/code-review-security.md) — peer
  review enforcement and ownership checks.
- [`DEV-CICD`](../09-devsecops-security/ci-cd-pipeline-security.md) — pipeline
  tokens, SHA pinning, script injection defense, and OIDC federation.
- [`DEV-BUILD`](../09-devsecops-security/build-environment-security.md) —
  ephemeral runners, egress isolation, and deterministic builds.
- [`DEV-SECRETS`](../09-devsecops-security/secrets-scanning.md) — push
  protection and secret scanning.
- [`DEV-DEPS`](../09-devsecops-security/dependency-security.md) — dependency
  quarantine and lockfile integrity.
- [`DEV-IAC`](../09-devsecops-security/infrastructure-as-code-security.md) —
  policy-as-code and IaC scanning.
- [`DEV-SBOM`](../09-devsecops-security/software-bill-of-materials.md) — SBOM
  generation and VEX integration.
- [`DEV-SUPPLY`](../09-devsecops-security/software-supply-chain-security.md) —
  SLSA provenance, in-toto layouts, and hermetic builds.
- [`DEV-SAST`](../09-devsecops-security/static-application-security-testing.md)
  — automated static analysis and PR diff feedback.
- [`DEV-ARTIFACT`](../09-devsecops-security/artifact-integrity.md) — immutable
  artifact storage and signing.
- [`DEV-RELEASE`](../09-devsecops-security/release-deployment-security.md) —
  binary authorization and deployment gates.
- [`CTR-SIGNING`](../08-container-orchestration-security/image-signing-verification.md)
  — keyless OIDC container image signing.
- [`IAM-PAM`](../10-identity-access-security/privileged-access-management.md)
  — session proxying and dual-control approvals.
- [`IAM-MACHINE`](../10-identity-access-security/machine-identities.md) —
  hardware-backed machine and signing keys.
- [`CRY-SECRETS`](../12-cryptography-secrets/secrets-management.md) — dynamic
  credentials and workload identity federation.
- [`CRY-ALGO`](../12-cryptography-secrets/cryptographic-algorithms.md) —
  cryptographic agility and post-quantum readiness.
- [`LOG-AUDIT`](../13-logging-monitoring/audit-trails.md) — administrative and
  pipeline audit trails.
- [`END-ENCRYPT`](../17-endpoint-security/disk-encryption.md) — developer
  workstation full-disk encryption verification.
- [`END-APPCONTROL`](../17-endpoint-security/application-control.md) — isolated
  developer build sandboxes.
- [`END-COMPLIANCE`](../17-endpoint-security/device-compliance.md) — Conditional
  Access endpoint posture gating for Git/CI logins.

## Sources

- NIST SP 800-218 v1.1, Secure Software Development Framework (SSDF) —
  <https://csrc.nist.gov/pubs/sp/800/218/final>
- Supply-chain Levels for Software Artifacts (SLSA) v1.0 —
  <https://slsa.dev/spec/v1.0/>
- OWASP Top 10 CI/CD Security Risks (2022) —
  <https://owasp.org/www-project-top-10-ci-cd-security-risks/>
- Sigstore Documentation —
  <https://docs.sigstore.dev/>
- in-toto Supply Chain Security Framework 1.0 —
  <https://in-toto.io/>
- OWASP CycloneDX Specification 1.6 —
  <https://cyclonedx.org/specification/overview/>
- GitHub Documentation —
  <https://docs.github.com/>
- OpenSSF Scorecard v5.0 —
  <https://securityscorecards.dev/>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
