# Build Environment Security Checklist

## Metadata

- **Checklist ID:** DEV-BUILD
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

The build environment serves as the critical bridge where untrusted source code and third-party dependencies are compiled, packaged, and
transformed into deployable software artifacts. If an adversary compromises the build runner infrastructure, they can inject malicious
payloads directly into binaries, steal ambient deployment credentials, contaminate shared build caches, or establish persistent backdoors
across multiple software releases. Securing build environments is therefore a cornerstone of software supply chain security, directly
addressed by frameworks such as SLSA (Supply-chain Levels for Software Artifacts) and NIST SP 800-218 (SSDF).

A robust build environment architecture enforces strict physical and logical isolation. Build runners must be ephemeral and disposable,
ensuring that each job executes in a pristine container or virtual machine that is completely destroyed immediately upon completion.
Network egress from runners must be strictly filtered to prevent data exfiltration and restrict dependency downloads to trusted internal
proxies, while access to cloud instance metadata services (`169.254.169.254`) must be blocked. Furthermore, build toolchains must be
hermetic and deterministic, build caches must be cryptographically partitioned by branch, runner hosts must be hardened with non-root
execution, and runner workspaces must undergo automated sanitization.

This checklist establishes mandatory security controls for build runner infrastructure, container runners, and compiler toolchains.
Assessment procedures verify that runners operate ephemerally, network egress is tightly restricted, self-hosted runners are isolated from
public repositories, compilation toolchains are hermetic and digest-pinned, build caches are protected against cross-branch poisoning, host
operating systems are hardened, and workspace data is thoroughly sanitized between jobs.

## 2. Scope

**In scope**

- Ephemeral Disposable Build Runners (`DEV-BUILD-001`)
- Runner Network Egress and Metadata Isolation (`DEV-BUILD-002`)
- Self-Hosted Runner Isolation and Scoping (`DEV-BUILD-003`)
- Hermetic and Deterministic Build Toolchains (`DEV-BUILD-004`)
- Build Cache Cryptographic Integrity and Isolation (`DEV-BUILD-005`)
- Dedicated Runner Host Hardening (`DEV-BUILD-006`)
- Workspace and Secret Sanitization (`DEV-BUILD-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All CI/CD build, test, and release packaging jobs.
- All self-hosted build runners and dedicated runner subnets.
- All self-hosted build runners operating within corporate infrastructure.
- All production software compilation and artifact packaging pipelines.
- All CI/CD pipelines utilizing caching mechanisms (e.g., GitHub Actions cache, remote Bazel cache,
  Docker buildx cache).
- All self-hosted runner virtual machines, bare-metal servers, and containerized runner pods.
- All build runner hosts and execution workspaces.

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

### DEV-BUILD-001 Ephemeral Disposable Build Runners

- **Requirement:** Build runners MUST be strictly ephemeral and disposable. Each build or test job MUST execute within a freshly
  provisioned, clean container or virtual machine that is completely destroyed immediately upon job completion, preventing any persistent
  state, cached credentials, or malicious artifacts from surviving across job executions.
- **Security Objective:** Eliminate state persistence and cross-job contamination on build runners, guaranteeing a pristine environment for
  every build.
- **Risk:** Persistent build runners allow an attacker executing code in one job to drop hidden backdoors, tamper with installed compilers,
  or harvest credentials used by subsequent build jobs executed on the same host.
- **Applicability:** All CI/CD build, test, and release packaging jobs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the runner infrastructure provisioning architecture (e.g., Kubernetes Actions Runner Controller, ephemeral VM scale sets).
  2. Verify that runner manifests configure single-job execution (e.g., `ephemeral: true` in ARC runner deployments).
  3. Verify that runner instances unregister and terminate immediately upon workflow job completion.
  4. Query runner pool APIs during job execution to observe instance lifecycle and destruction behavior.
- **Expected Result:** Build runners execute exactly one job and terminate; subsequent jobs receive freshly provisioned instances with no
  retained filesystem or process state.
- **Evidence:** Runner controller configuration files (e.g., ARC runner deployments) and runner lifecycle termination logs.
- **Remediation:** Deploy self-hosted runners using ephemeral container pools (such as GitHub Actions Runner Controller with ephemeral
  runners enabled) or use cloud-hosted runners that automatically provide single-use environments.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SC-2, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-BUILD-002 Runner Network Egress and Metadata Isolation

- **Requirement:** Build runners MUST operate within restricted network segments with strictly controlled outbound network egress.
  Unrestricted internet access MUST be prohibited; runners MUST route dependency requests through authenticated internal caching proxies.
  Access to cloud instance metadata services (such as `169.254.169.254`) MUST be explicitly blocked via firewall rules or IMDSv2 hop limits.
- **Security Objective:** Prevent build-time secret exfiltration, malicious external command-and-control communication, and cloud credential
  theft from instance metadata endpoints.
- **Risk:** Unrestricted outbound egress allows compromised build scripts or malicious dependencies to exfiltrate environment secrets or
  query cloud instance metadata endpoints to steal host IAM roles.
- **Applicability:** All self-hosted build runners and dedicated runner subnets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect network security groups, firewall policies, or Kubernetes egress network policies applied to runner subnets.
  2. Verify that egress is restricted to corporate package repositories, VCS endpoints, and authorized container registries.
  3. Execute a connection test from within a runner container to `169.254.169.254`; verify that the connection times out or is rejected.
  4. On cloud VM hosts (e.g., AWS EC2), verify that IMDSv2 is enforced with response hop limit set to 1.
- **Expected Result:** Outbound traffic to unauthorized external destinations is blocked; requests to `169.254.169.254` fail immediately.
- **Evidence:** Network security group rules, Kubernetes egress NetworkPolicy manifests, and terminal transcripts of blocked metadata
  requests.
- **Remediation:** Apply firewall rules blocking unapproved egress from runner subnets. Restrict cloud metadata access using local iptables
  or set `HttpPutResponseHopLimit=1` on EC2 runner hosts to prevent containerized workloads from accessing host metadata.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SC-7, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-BUILD-003 Self-Hosted Runner Isolation and Scoping

- **Requirement:** Self-hosted runners with access to internal network resources or production deployment environments MUST NEVER be
  assigned to public repositories or shared across untrusted organization boundaries. Self-hosted runners MUST be scoped strictly to
  dedicated private repositories and isolated runner groups with restricted access policies.
- **Security Objective:** Protect internal networks and sensitive infrastructure from unauthorized access via public or unvetted pull
  requests.
- **Risk:** Assigning self-hosted runners to public repositories allows any external user to submit a pull request containing malicious code
  that executes on the self-hosted runner, granting attackers internal network access and lateral movement capability.
- **Applicability:** All self-hosted build runners operating within corporate infrastructure.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query organizational runner group configurations via VCS API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/orgs/<org>/actions/runner-groups`
  2. Verify that runner groups have 'visibility' set to 'selected' (restricted to explicit repositories).
  3. Verify that 'allows_public_repositories' is set to false for all self-hosted runner groups.
  4. Confirm that repository Actions settings prohibit external fork workflows from executing on self-hosted runners without manual
     approval.
- **Expected Result:** Self-hosted runner groups are scoped exclusively to authorized private repositories; public repository assignment is
  disabled; external fork workflows cannot run on self-hosted runners.
- **Evidence:** VCS runner group API response showing repository assignments and public repository restrictions.
- **Remediation:** Change runner group visibility to 'Selected repositories' in organizational settings. Prohibit self-hosted runner
  assignment to any public repository.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-BUILD-004 Hermetic and Deterministic Build Toolchains

- **Requirement:** Production compilation and packaging steps MUST execute in hermetic build environments where all build inputs,
  compilers, and dependencies are declared upfront and pinned to explicit cryptographic digests. Build processes MUST operate in offline
  mode during compilation, preventing dynamic fetching of unverified remote code or unpinned tools during execution.
- **Security Objective:** Guarantee that build outputs are strictly reproducible and isolated from external tampering or unpinned
  dependencies.
- **Risk:** Non-hermetic builds dynamically download dependencies or tools during compilation; if an external package registry or repository
  is modified or compromised, the build output becomes contaminated without any code change in the repository.
- **Applicability:** All production software compilation and artifact packaging pipelines.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect build configuration files (e.g., Dockerfiles, Maven POMs, Bazel WORKSPACE manifests).
  2. Verify that build container base images and compilers are pinned to cryptographic digests (`image@sha256:...`).
  3. Verify that build commands enforce offline execution flags (e.g., `mvn --offline`, `cargo build --offline`).
  4. Test build execution with external network egress disabled; verify that the compilation completes successfully using pre-fetched
     assets.
- **Expected Result:** Compilers and tools are pinned by cryptographic hash; compilation operates in offline mode without network calls;
  builds produce identical output bits across identical inputs.
- **Evidence:** Build manifests specifying pinned toolchain digests and verification logs demonstrating successful offline builds.
- **Remediation:** Migrate build workflows to containerized hermetic toolchains with pinned image digests. Configure build tools to enforce
  offline compilation modes and pre-populate dependencies.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-BUILD-005 Build Cache Cryptographic Integrity and Isolation

- **Requirement:** Build caches (such as compiler object caches, package caches, or Docker layer caches) MUST be cryptographically
  isolated by repository and target branch. Caches generated on untrusted feature branches or pull requests MUST NEVER be writable to
  or shared with protected production baseline branches, preventing cache poisoning attacks from injecting malicious build artifacts.
- **Security Objective:** Protect production build caches against poisoning, unauthorized modification, and malicious artifact injection.
- **Risk:** If build caches are shared across branches with write permissions, an attacker can open a pull request that writes a backdoored
  binary or modified compilation object into the shared cache, which is subsequently linked into production releases.
- **Applicability:** All CI/CD pipelines utilizing caching mechanisms (e.g., GitHub Actions cache, remote Bazel cache, Docker buildx cache).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cache action configurations in workflow files (e.g., `actions/cache`).
  2. Verify that cache keys incorporate cryptographic content hashes of lockfiles (e.g., `hashFiles('**/package-lock.json')`).
  3. Verify that the CI/CD platform enforces branch cache boundaries, prohibiting pull request branches from overwriting base branch caches.
  4. For shared remote cache servers, verify that write permissions are restricted strictly to authenticated baseline CI builders.
- **Expected Result:** Cache keys use file content hashes; feature branches have read-only access to base caches; cache write permissions
  are strictly restricted to protected branches.
- **Evidence:** Workflow cache configuration YAML files and CI/CD platform cache access policy documentation.
- **Remediation:** Structure cache keys with cryptographic file hashes and branch prefixes. Rely on CI platform native cache scoping
  that restricts pull request branches from writing to baseline caches.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, SC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-BUILD-006 Dedicated Runner Host Hardening

- **Requirement:** Self-hosted runner host operating systems MUST be hardened in accordance with established server security baselines.
  Runner daemon processes MUST execute under dedicated, unprivileged system accounts without `sudo` access, and exposure of the host
  Docker daemon socket (`/var/run/docker.sock`) into build containers MUST be prohibited to prevent container escape and host compromise.
- **Security Objective:** Prevent build job processes from breaking out of containers, escalating privileges, or compromising underlying
  runner host operating systems.
- **Risk:** Mounting the host Docker daemon socket into build containers grants full root access over the host system, enabling
  containerized jobs to compromise the host kernel, install rootkits, or access other runners.
- **Applicability:** All self-hosted runner virtual machines, bare-metal servers, and containerized runner pods.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect runner host process listings to verify the runner daemon executes under a non-root account (e.g., `actions-runner`).
  2. Verify that the runner user account has no entries in `/etc/sudoers` or `sudo` groups.
  3. Inspect container runtime mounts to confirm that `/var/run/docker.sock` is not mounted into build job containers.
  4. For containerized builds, verify that rootless build engines (such as Podman, Kaniko, or Buildah) are deployed.
- **Expected Result:** Runner daemon runs under an unprivileged user; host Docker socket is not exposed to containers; container builds use
  rootless isolation mechanisms.
- **Evidence:** Host process listing (`ps aux`), `/etc/sudoers` configuration inspection, and container mount inspection logs.
- **Remediation:** Reconfigure runner services to execute under dedicated non-root accounts. Prohibit Docker socket mounting; adopt Kaniko
  or rootless Podman for building container images within CI jobs.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-6, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Linux Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-BUILD-007 Workspace and Secret Sanitization

- **Requirement:** Build runner workspaces MUST undergo automated disk and memory sanitization immediately upon workflow job completion.
  Temporary working directories, decrypted secrets, temporary credentials, and intermediate build artifacts MUST be securely shredded
  and unmounted to prevent forensic recovery by subsequent processes or co-located containers.
- **Security Objective:** Prevent remnant data, cached tokens, and intermediate binaries from leaking to subsequent jobs or unauthorized
  users.
- **Risk:** Uncleaned workspaces leave decrypted private keys, API credentials, and proprietary source code on disk, where they can be
  recovered by malicious processes running on the host or inspectable in unreleased disk snapshots.
- **Applicability:** All build runner hosts and execution workspaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review runner cleanup hooks and post-job script configurations (e.g., `ACTIONS_RUNNER_HOOK_JOB_COMPLETED`).
  2. Verify that workspace working directories are completely deleted upon job completion, regardless of success, failure, or cancellation.
  3. Check host swap configurations to verify that swap memory is either disabled or encrypted.
  4. Verify that temporary filesystems (`/tmp`, `/dev/shm`) use in-memory `tmpfs` mounts that are flushed upon job termination.
- **Expected Result:** Workspace directories are completely deleted upon job exit; swap is disabled or encrypted; intermediate secrets
  cannot be recovered from disk.
- **Evidence:** Runner post-job script logs demonstrating directory deletion, and host memory configuration inspection (`swapon --show`).
- **Remediation:** Implement post-job cleanup scripts that delete workspace directories upon job completion. Disable swap on runner hosts
  using `swapoff -a` and configure `tmpfs` mounts for temporary scratch directories.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, MP-6, SC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-BUILD-001 | Ephemeral Disposable Build Runners | Required | NOT-TESTED | | | | |
| DEV-BUILD-002 | Runner Network Egress and Metadata Isolation | Required | NOT-TESTED | | | | |
| DEV-BUILD-003 | Self-Hosted Runner Isolation and Scoping | Required | NOT-TESTED | | | | |
| DEV-BUILD-004 | Hermetic and Deterministic Build Toolchains | Recommended | NOT-TESTED | | | | |
| DEV-BUILD-005 | Build Cache Cryptographic Integrity and Isolation | Required | NOT-TESTED | | | | |
| DEV-BUILD-006 | Dedicated Runner Host Hardening | Required | NOT-TESTED | | | | |
| DEV-BUILD-007 | Workspace and Secret Sanitization | Required | NOT-TESTED | | | | |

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
- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
