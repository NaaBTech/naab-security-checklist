# Container Supply Chain Security Checklist

## Metadata

- **Checklist ID:** CTR-SUPPLY
- **Domain:** 08 · Container & Orchestration Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-22
- **Last Reviewed:** 2026-11-22
- **Review Frequency:** Annual
- **Applicable Environments:** Container hosts, OCI images, container registries, and Kubernetes clusters
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Container supply chain security addresses the integrity, authenticity, and provenance of the entire
pipeline that produces, packages, and deploys container images. In modern cloud-native architectures,
containers assemble hundreds of third-party open-source components, operating system utilities, and
build-time dependencies. Compromise of any step in the build lifecycle can introduce severe backdoors
or vulnerabilities into production workloads.

Securing the container supply chain requires an end-to-end framework aligned with authoritative standards
including the Supply-chain Levels for Software Artifacts (SLSA) framework, NIST SP 800-218 (SSDF), and
NIST SP 800-190. Core controls include generating machine-readable Software Bills of Materials (SBOM),
producing cryptographic build provenance attestations, executing builds within hermetic isolated environments,
verifying upstream base image signatures, enforcing admission gates in Kubernetes, isolating pipeline
secrets, and continuously detecting supply chain drift.

This checklist establishes mandatory controls for container supply chain integrity. Assessment procedures
verify that every container image carries an attached, cryptographically signed SBOM and SLSA provenance
predicate, build environments prevent unauthorized network egress and cross-build contamination, cluster
admission controllers reject unattested workloads, and running containers remain synchronized with approved
supply chain build records.

## 2. Scope

**In scope**

- Software Bill of Materials Generation and OCI Attestation (`CTR-SUPPLY-001`)
- SLSA Build Provenance Generation and Integrity Verification (`CTR-SUPPLY-002`)
- Isolated and Ephemeral Container Build Environments (`CTR-SUPPLY-003`)
- Upstream Dependency and Base Image Provenance Verification (`CTR-SUPPLY-004`)
- Cluster Admission Enforcement of Cryptographic Supply Chain Attestations (`CTR-SUPPLY-005`)
- Pipeline Secret Isolation and Ephemeral Build Credentials (`CTR-SUPPLY-006`)
- Continuous Supply Chain Drift Detection and Workload Attestation Monitoring (`CTR-SUPPLY-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All container images produced by internal build pipelines.
- All container images deployed into production environments.
- All CI/CD runners and container compilation environments.
- All container build pipelines incorporating external base images and software libraries.
- All production Kubernetes clusters and container orchestration platforms.
- All container build pipelines requiring authentication to private dependencies or registries.
- All production container orchestration clusters.

## 4. Prerequisites

- **Access required:** Read-only access to Docker daemon / container runtime configuration, OCI
  registries, cluster `kubeconfig` (audit RBAC), and IaC/Helm/GitOps manifests.
- **Permissions:** Cluster read-only RBAC permissions, registry metadata read access, and host runtime
  inspection (`docker info`, `crictl info`).
- **Preparation:** Identify target cluster versions, CNI plugins, admission policy engines, and exempt
  system namespaces prior to assessment.
- **Authorisation:** Verification must be executed with written authorization of platform engineering;
  intrusive pod/admission probes must target staging or isolated test namespaces.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CTR-SUPPLY-001 Software Bill of Materials Generation and OCI Attestation

- **Requirement:** Continuous integration build pipelines MUST automatically generate a comprehensive, machine-readable Software
  Bill of Materials (SBOM) in standard SPDX or CycloneDX format for every built container image. The SBOM MUST inventory all
  operating system packages, language runtime dependencies, and application libraries, and MUST be published to the container
  registry as a cryptographically signed OCI attestation bound to the image digest.
- **Security Objective:** Maintain complete visibility into all third-party software components bundled inside container images to
  facilitate rapid vulnerability response and compliance reporting.
- **Risk:** Without an accurate, cryptographically bound SBOM, organizations cannot determine whether a newly disclosed critical
  vulnerability (such as a zero-day dependency flaw) affects running container workloads without performing invasive reverse
  engineering.
- **Applicability:** All container images produced by internal build pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the build pipeline workflow for automated SBOM generation tools (such as Syft or Trivy):
     `grep -rn -E '(syft|trivy sbom)' .github/workflows/`
  2. Query the container registry to verify that a signed SBOM attestation is attached to the target image:
     `cosign verify-attestation --type spdx <registry-domain>/<repo-name>@sha256:<digest>`
  3. Download and inspect the attached SBOM payload to verify that it lists both OS packages and application dependencies:
     `cosign download attestation <image-reference> | jq -r '.payload' | base64 -d | jq .`
- **Expected Result:** CI/CD workflows generate SBOMs automatically; cosign verify-attestation confirms a valid cryptographic SBOM
  attestation bound to the image digest in SPDX or CycloneDX format.
- **Evidence:** CI/CD pipeline workflow definitions and cosign verify-attestation command output showing the validated SBOM
  document.
- **Remediation:** Integrate Syft or Trivy into the build pipeline to generate an SBOM immediately post-build ('syft <image> -o
  spdx-json=sbom.json'). Attach and sign the SBOM using Cosign ('cosign attest --predicate sbom.json --type spdx <image>').
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>;
  Sigstore Documentation — <https://docs.sigstore.dev/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-8, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SUPPLY-002 SLSA Build Provenance Generation and Integrity Verification

- **Requirement:** Container build pipelines MUST generate authenticated build provenance in accordance with the SLSA v1.0
  specification. All production container images MUST meet baseline SLSA Build Level 1 or Level 2 (automated build generating
  verifiable provenance from a hosted build service). Workloads assessed as high-risk or mission-critical MUST enforce SLSA Build
  Level 3 (isolated, ephemeral build runners preventing runner tampering). Provenance attestations MUST cryptographically record
  source repository commit SHA, build entrypoint, and builder identity.
- **Security Objective:** Guarantee that container images were produced by an authorized, untampered build pipeline from an
  identified source repository commit.
- **Risk:** Without verifiable provenance, attackers compromising build credentials can build malicious images on untrusted
  infrastructure and push them into registries under trusted project names.
- **Applicability:** All container images deployed into production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions for SLSA provenance generators (such as slsa-github-generator):
     `grep -rn 'slsa-framework/slsa-github-generator' .github/workflows/`
  2. Query the registry to verify the presence and cryptographic signature of the SLSA v1.0 provenance attestation:
     `cosign verify-attestation --type slsaprovenance1 <registry-domain>/<repo-name>@sha256:<digest>`
  3. Inspect the verified provenance predicate to confirm source repository, commit SHA, and builder identity match expected metadata.
- **Expected Result:** SLSA provenance attestation is present, cryptographically verified, and meets the required SLSA level (L1/L2
  for baseline workloads, L3 for high-risk workloads).
- **Evidence:** CI/CD workflow definitions utilizing SLSA generators and verification command output demonstrating valid
  provenance predicates.
- **Remediation:** Adopt an automated SLSA generator (such as slsa-github-generator or Google Cloud Build SLSA provenance) in the
  container release workflow. Configure SLSA Level 3 runners for high-risk and sensitive workloads.
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>;
  Sigstore Documentation — <https://docs.sigstore.dev/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SA-10, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SUPPLY-003 Isolated and Ephemeral Container Build Environments

- **Requirement:** Container build runners MUST execute within isolated, single-use ephemeral environments (such as ephemeral
  virtual machines or isolated container build pods) that are discarded immediately following build completion. Build environments
  MUST prevent cross-build persistence and restrict network egress during compilation to pre-approved package repositories.
- **Security Objective:** Prevent build runner persistence attacks, cross-tenant cache poisoning, and unauthorized network
  exfiltration during container compilation.
- **Risk:** Long-lived or shared build runners allow compromised dependencies or malicious scripts from one build to persist on
  the host filesystem and compromise subsequent builds executed by other projects.
- **Applicability:** All CI/CD runners and container compilation environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI runner configuration to verify ephemeral provisioning models (such as GitHub Actions larger runners, AWS
     CodeBuild, or Kubernetes ephemeral runner scale sets):
     `kubectl get pods -n arc-runners`
  2. Inspect runner security settings to verify that build workspaces and temporary filesystems are destroyed after each job run.
  3. Review network egress controls on build runners to verify that outbound traffic is restricted to approved source and package
     mirrors during build steps.
- **Expected Result:** Build runners are provisioned as single-use ephemeral instances; storage and memory are destroyed post-job;
  network egress is strictly filtered.
- **Evidence:** Runner architecture documentation, autoscaling runner configuration manifests, and network egress firewall rule
  dumps.
- **Remediation:** Migrate build infrastructure to ephemeral runner architectures (such as Actions Runner Controller ephemeral
  pods or cloud-native container build services). Ensure runner instances terminate after every workflow job.
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>; NIST SP
  800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SA-11, SC-7, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SUPPLY-004 Upstream Dependency and Base Image Provenance Verification

- **Requirement:** Container build pipelines MUST verify the cryptographic signatures, package hashes, and upstream provenance of
  all external dependencies, compiler toolchains, and third-party base images before incorporating them into container builds.
  Builds MUST reject base images that lack verified signatures from upstream vendors.
- **Security Objective:** Prevent dependency confusion, upstream package compromise, and malicious base image injection into
  enterprise containers.
- **Risk:** Pulling unverified base images or unpinned third-party packages allows attackers who compromise an upstream repository
  or DNS route to inject trojanized code directly into enterprise applications.
- **Applicability:** All container build pipelines incorporating external base images and software libraries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Dockerfiles and build automation to verify that base images are verified via Cosign or pinned SHA-256 digests prior
     to build execution:
     `grep -rn 'cosign verify' scripts/build.sh .github/workflows/`
  2. In package managers, verify that package integrity hash checking and lockfiles (package-lock.json, poetry.lock, Cargo.lock)
     are strictly enforced:
     `grep -rn 'npm ci' .github/workflows/`
  3. Verify that builds fail if an upstream dependency signature or package hash fails verification.
- **Expected Result:** Build pipelines verify upstream base image signatures and enforce strict lockfile hash integrity before
  initiating container compilation.
- **Evidence:** Build script excerpts and CI execution logs showing signature verification of upstream base images and package
  hash enforcement.
- **Remediation:** Add signature verification steps for base images (e.g., 'cosign verify <upstream-base-image>') before invoking
  docker build. Use strict package manager commands (such as 'npm ci' or 'pip install --require-hashes').
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>;
  Sigstore Documentation — <https://docs.sigstore.dev/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SA-12, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SUPPLY-005 Cluster Admission Enforcement of Cryptographic Supply Chain Attestations

- **Requirement:** Kubernetes admission controllers (such as Kyverno, Gatekeeper, or Sigstore Policy Controller) MUST enforce
  admission policies requiring valid cryptographic attestations before permitting container pods to be scheduled in production
  clusters. Baseline production workloads MUST require verified digital signatures and build provenance (SLSA Level 1/2), while
  high-risk production workloads MUST mandate SLSA Level 3 provenance and verified SBOM attestations. Pods lacking required
  attestations according to their risk tier MUST be rejected at admission.
- **Security Objective:** Ensure that only workloads with complete, verified supply chain attestations can be deployed into
  runtime environments.
- **Risk:** If admission controllers do not verify supply chain attestations, attacker-modified images or unverified development
  builds can be deployed to production bypassing supply chain security requirements.
- **Applicability:** All production Kubernetes clusters and container orchestration platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for active attestation verification admission policies:
     `kubectl get clusterpolicies -o yaml | grep -i -E '(attestation|slsaprovenance|spdx)'`
  2. Inspect admission policy configurations to confirm tiered enforcement (baseline signatures and provenance across all
     production namespaces; mandatory SLSA L3 provenance and SBOM for high-risk namespaces):
     `kubectl get clusterpolicy check-supply-chain-attestations -o yaml`
  3. Attempt to deploy a pod referencing an image lacking the required SLSA L3 attestation — in a staging or isolated
     test namespace only, never production (see this file's guardrail): if the policy is defective, the unattested pod
     would otherwise run in production. Use a test namespace bound by the same policy tier.
  4. Verify that the admission controller blocks the pod deployment with an attestation requirement failure, and delete
     any test pod that was admitted during the probe.
- **Expected Result:** Admission policies enforce risk-tiered supply chain attestations; workloads lacking required attestations
  are rejected at admission.
- **Evidence:** ClusterPolicy YAML manifests and command execution transcripts demonstrating rejected pod deployments due to
  missing attestations.
- **Remediation:** Deploy admission policies in Kyverno or Sigstore Policy Controller requiring valid attestations of type `spdx`
  and `slsaprovenance1` (SLSA v1.0) matching the approved build repository identity and workload risk tier.
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>;
  Sigstore Documentation — <https://docs.sigstore.dev/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-SUPPLY-006 Pipeline Secret Isolation and Ephemeral Build Credentials

- **Requirement:** CI/CD build pipelines and container build stages MUST utilize short-lived, dynamically generated credentials
  (such as OIDC workload identity federation or cloud IAM assume-role credentials) and MUST NOT inject static secrets into
  container images, layer caches, or build logs. Where build-time secrets are necessary, they MUST be injected via secure mount
  flags ('docker build --secret') that prevent secrets from persisting in image layers.
- **Security Objective:** Prevent credential theft from CI build runners and eliminate hardcoded secrets from container image
  filesystems.
- **Risk:** Static credentials stored in pipeline variables or baked into container layers can be extracted by anyone with pull
  access to the image or compromised during build execution.
- **Applicability:** All container build pipelines requiring authentication to private dependencies or registries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Dockerfiles for insecure ARG or ENV statements passing sensitive tokens or passwords:
     `grep -rn -i -E '(ARG|ENV).*(_KEY|_SECRET|_TOKEN|_PASSWORD)' Dockerfile*`
  2. Verify that build-time secrets utilize Docker BuildKit secret mounts ('--mount=type=secret'):
     `grep -rn -- '--mount=type=secret' Dockerfile*`
  3. Inspect CI workflow files to confirm that cloud interactions use OIDC token federation rather than static long-lived access
     keys:
     `grep -rn 'role-to-assume' .github/workflows/`
- **Expected Result:** Dockerfiles use BuildKit secret mounts; zero static credentials appear in ARG/ENV instructions; CI uses
  short-lived OIDC role assumption.
- **Evidence:** Dockerfile inspection results and CI workflow configuration manifests demonstrating secret mount and OIDC
  federation usage.
- **Remediation:** Refactor Dockerfiles to use 'RUN --mount=type=secret,id=mysecret' and invoke builds with 'docker build --secret
  id=mysecret,src=secret.txt'. Replace static CI secrets with OIDC workload identity federation.
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>; NIST SP
  800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, IA-2, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SUPPLY-007 Continuous Supply Chain Drift Detection and Workload Attestation Monitoring

- **Requirement:** Continuous cluster security monitoring tools MUST actively monitor running container workloads in production
  clusters to detect drift between running container image digests and registered supply chain provenance records, generating
  immediate security alerts if an unverified, out-of-band, or drift-detected container is discovered.
- **Security Objective:** Detect unauthorized container deployments, admission controller bypasses, or manual pod modifications
  that violate supply chain integrity policies.
- **Risk:** An administrator or compromised service account could deploy an unverified container directly via kubectl or modify
  container specs at runtime, bypassing admission webhooks if misconfigured or running in dry-run mode.
- **Applicability:** All production container orchestration clusters.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that cluster drift detection or runtime CSPM monitoring (such as Kyverno background scan, Falco, or cloud runtime
     defenses) is actively monitoring workload provenance:
     `kubectl get policyreports -A -o custom-columns=NAMESPACE:.metadata.namespace,POLICY:.metadata.name,FAIL:.summary.fail`
  2. Review the policy reporting daemon logs to verify continuous background evaluation of running pods against supply chain
     verification rules:
     `kubectl logs -n kyverno -l app.kubernetes.io/name=kyverno --tail=100 | grep -i 'background scan'`
  3. Verify that any pod with invalid or missing attestations produces a high-priority security finding in the cluster policy
     report.
- **Expected Result:** Background drift scanning is active across all namespaces; policy reports reflect continuous evaluation and
  alert on unverified workloads.
- **Evidence:** PolicyReport custom resource listings and background scanner execution log transcripts.
- **Remediation:** Enable background scanning in Kyverno ('background: true' in ClusterPolicy) or configure cloud container
  posture management to alert on deployed images lacking verified provenance attestations.
- **References:** Supply-chain Levels for Software Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>; NIST SP
  800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-8, SI-4, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-SUPPLY-001 | Software Bill of Materials Generation and OCI Attestation | Required | NOT-TESTED | | | | |
| CTR-SUPPLY-002 | SLSA Build Provenance Generation and Integrity Verification | Required | NOT-TESTED | | | | |
| CTR-SUPPLY-003 | Isolated and Ephemeral Container Build Environments | Required | NOT-TESTED | | | | |
| CTR-SUPPLY-004 | Upstream Dependency and Base Image Provenance Verification | Required | NOT-TESTED | | | | |
| CTR-SUPPLY-005 | Cluster Admission Enforcement of Cryptographic Supply Chain Attestations | Required | NOT-TESTED | | | | |
| CTR-SUPPLY-006 | Pipeline Secret Isolation and Ephemeral Build Credentials | Required | NOT-TESTED | | | | |
| CTR-SUPPLY-007 | Continuous Supply Chain Drift Detection and Workload Attestation Monitoring | Recommended | NOT-TESTED | | | | |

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

- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- Sigstore Documentation — <https://docs.sigstore.dev/> — APACHE-2.0
- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
