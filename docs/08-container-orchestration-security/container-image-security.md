# Container Image Security Checklist

## Metadata

- **Checklist ID:** CTR-IMAGE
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

This checklist provides verifiable technical security requirements and operational assessment procedures for container image construction,
base image selection, and static image hardening. Container images represent the primary deployable artifact in containerized environments.
Insecure image authoring practices—such as embedding secrets, running default root users, utilizing unverified bloated base images, and
leaving build compilers in runtime layers—dramatically expand the container attack surface.

This checklist establishes mandatory controls for container images across all OCI-compliant formats (Docker and OCI image specifications),
mandating minimal and distroless base images, explicit unprivileged `USER` execution, elimination of embedded secrets and setuid binaries,
multi-stage build isolation, and immutable cryptographic digest pinning.

## 2. Scope

**In scope**

- Container image build definitions, including `Dockerfile`, `Containerfile`, and cloud build manifests.
- OCI and Docker image layers, filesystem configurations, and metadata attributes.
- Base image provenance, minimal OS distributions (e.g. Alpine, Distroless, Chainguard), and package manager footprints.
- User identity directives (`USER`) and execution privilege configurations.
- Build-time secret handling, build arguments (`ARG`), and credential leak prevention.
- Multi-stage build architectures separating build-time dependencies from production runtime images.

**Out of scope**

- Container registry access control and artifact vulnerability scanning are covered in `container-registry-security.md` and
- `container-vulnerability-management.md`. Image signing with Cosign is covered in `image-signing-verification.md`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing container images requires adhering to zero-trust artifact design principles:

1. **Attack Surface Minimization:** Full-featured operating system base images (such as standard Ubuntu or Debian images) contain package
   managers, shells, curl, and hundreds of extraneous binaries. If a container is compromised, these utilities provide attackers with
   ready-made tooling for discovery and lateral movement. Distroless and scratch base images eliminate this attack surface.
2. **Explicit Non-Root Execution:** Containers default to running as `root` (UID 0) unless explicitly instructed otherwise. If a process
   escapes a container running as root, it arrives on the host with root privileges. Declaring an explicit unprivileged UID ensures defense
   in depth.
3. **Digest Pinning for Immutability:** Mutable image tags (such as `:latest` or `:v1.0`) can be overwritten, updated, or spoofed in a
   registry. Referencing images by their immutable cryptographic SHA-256 digest (`image@sha256:...`) guarantees that the exact tested
   artifact is deployed without drift.

## 4. Prerequisites

- **Access required:** Read-only access to Docker daemon / container runtime configuration, OCI
  registries, cluster `kubeconfig` (audit RBAC), and IaC/Helm/GitOps manifests.
- **Permissions:** Cluster read-only RBAC permissions, registry metadata read access, and host runtime
  inspection (`docker info`, `crictl info`).
- **Preparation:** Identify target cluster versions, CNI plugins, admission policy engines, and exempt
  system namespaces prior to assessment.
- **Authorisation:** Verification must be executed with written authorization of platform engineering;
  intrusive pod/admission probes must target staging or isolated test namespaces.

Assessments require access to source repositories, build manifests (`Dockerfile`), and image inspection tools (`docker`, `skopeo`, `dive`):

1. **Image Inspection:** Inspect container image metadata using the Docker CLI or Skopeo:
   `docker image inspect <image-name>`
2. **Filesystem Analysis:** Inspect layer composition and file permissions using layer exploration tools.

### Verification safety

- All verification commands are read-only inspections of image metadata and static build files.
- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CTR-IMAGE-001 Container Base Image Minimization and Distroless Construction

- **Requirement:** Container images MUST be constructed on minimal, security-hardened base images. Production runtime images MUST utilize
  distroless images, scratch images, or minimal distributions (such as Alpine Linux or hardened minimal OS baselines). General-purpose,
  full-featured operating system distributions (such as full Ubuntu, Debian, or CentOS images) containing package managers, debuggers,
  compilers, and interactive shells (bash, sh) MUST NOT be deployed into production runtime environments unless explicitly justified.
- **Security Objective:** Minimize the local vulnerability footprint and deny attackers interactive shell environments and
  living-off-the-land utilities within container runtimes.
- **Risk:** Bloated base images contain hundreds of unnecessary packages and binaries with unpatched CVEs, providing attackers with
  package managers and shells to download and execute secondary exploit payloads.
- **Applicability:** All container images built for production deployment across all application stacks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the base image declaration in the `Dockerfile`:
     `cat Dockerfile | grep -i "^FROM"`
  2. Inspect the built image's filesystem (entrypoint-independent — a bare
     `docker run <image> which bash` passes `which bash` to the image ENTRYPOINT
     and executes nothing on entrypoint/shell-less images):

     ```bash
     docker create --name ctr-inspect <image-name>
     docker export ctr-inspect | tar -tf - | grep -E '(^|/)(bash|apt-get)$'
     docker rm ctr-inspect
     ```

     Where the image does contain a shell, `docker run --rm --entrypoint /bin/sh <image-name> -c 'which bash apt-get || true'`
     is an acceptable equivalent.
  3. Verify that the image does not contain standard package managers (`apt`, `yum`, `apk`) or interactive shells in distroless builds.
  4. Measure image size and layer count:
     `docker image inspect <image-name> --format "{{.Size}} bytes, {{len .RootFS.Layers}} layers"`
- **Expected Result:** Base image is minimal or distroless; package managers and extraneous shells are absent in runtime layers.
- **Evidence:** Build manifest `FROM` directives and command transcripts confirming absence of package management binaries.
- **Remediation:** Refactor Dockerfiles to utilize distroless runtime base images (`gcr.io/distroless/static` or language-specific
  distroless runtimes) using multi-stage builds.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, CM-7, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-IMAGE-002 Explicit Non-Root User Declaration in Container Images

- **Requirement:** Container images MUST explicitly declare a dedicated, unprivileged non-root user via the `USER` instruction in the
  `Dockerfile`. Container execution as `root` (UID 0) MUST be prohibited. The designated user MUST specify an explicit numeric UID and
  GID (e.g., `USER 10001:10001`) rather than a symbolic username, ensuring deterministic authorization across different host systems and
  container runtimes. System files and application binaries MUST NOT be writable by this application runtime user.
- **Security Objective:** Prevent container processes from possessing root capabilities, limiting blast radius in the event of application
  compromise or container breakout.
- **Risk:** If an application running as root is compromised via remote code execution, the attacker possesses root access within the
  container and can exploit kernel vulnerabilities or host mounts to take over the node.
- **Applicability:** All container images and workloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the image configuration metadata for the declared `User`:
     `docker image inspect <image-name> --format "{{.Config.User}}"`
  2. Verify that the `User` field is populated with a non-zero numeric UID (e.g. `10001` or `1000:1000`).
  3. Verify that the user is not `root`, `0`, or empty.
  4. Where the image contains a shell, verify the runtime user ID with an
     entrypoint override: `docker run --rm --entrypoint /bin/sh <image-name> -c id`.
     (A bare `docker run <image-name> id` passes `id` to the ENTRYPOINT and
     proves nothing; on shell-less images the `Config.User` evidence in steps
     1–3 is the verification.)
  5. Confirm that the effective UID (`euid`) is non-zero.
- **Expected Result:** `Config.User` is non-empty and non-zero; the container process executes with an unprivileged numeric UID.
- **Evidence:** Image inspection JSON output showing `.Config.User` and `id` command output transcript.
- **Remediation:** Add `RUN groupadd -g 10001 appgroup && useradd -u 10001 -g appgroup -s /sbin/nologin appuser` and declare
  `USER 10001:10001` at the end of the `Dockerfile`.
- **References:** Docker Documentation — <https://docs.docker.com/>; CIS Docker Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-2, AC-3, AC-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-IMAGE-003 Elimination of Embedded Secrets, Private Keys, and Build Tokens

- **Requirement:** Container images MUST NOT contain embedded secrets, API keys, database credentials, TLS private keys, SSH keys, or
  personal access tokens in any filesystem layer or image metadata. Build-time secrets required during compilation or package retrieval
  MUST be supplied exclusively using secure build secret mounts (such as `docker build --secret id=mysecret`) that do not persist data into
  intermediate or final image layers. Build arguments (`ARG`) MUST NOT be used to transmit sensitive credentials.
- **Security Objective:** Prevent permanent exposure of sensitive cryptographic and access credentials within distributed container image
  registries and layers.
- **Risk:** Anyone with pull access to an image registry can extract embedded credentials from image layer archives (`tar`), compromising
  backend systems, databases, and third-party APIs.
- **Applicability:** All container images, build manifests, and CI/CD pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run automated secret scanning tools (such as Trivy, Trufflehog, or GitLeaks) against the built container image:
     `trivy image --scanners secret <image-name>`
  2. Inspect the image history for suspicious build arguments:
     `docker history --no-trunc <image-name> | grep -E -i "(key|password|secret|token)"`
  3. Inspect environment variables defined in image metadata:
     `docker image inspect <image-name> --format "{{.Config.Env}}"`
  4. Verify that zero secrets or tokens are stored in environment variables or historical layer commands.
- **Expected Result:** Secret scanner detects zero high or critical credentials; image history contains no secrets in layer metadata.
- **Evidence:** Automated scanner JSON reports and `docker history` inspection logs.
- **Remediation:** Remove hardcoded credentials from Dockerfiles. Refactor build pipelines to utilize Docker BuildKit secret mounts
  (`RUN --mount=type=secret,id=npmrc ...`) and pass runtime credentials via Kubernetes Secrets or KMS.
- **References:** Docker Documentation — <https://docs.docker.com/>; CIS Docker Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, IA-5, SC-12, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-IMAGE-004 Multi-Stage Build Optimization and Build Tool Elimination

- **Requirement:** Container build processes MUST implement multi-stage builds (`Dockerfile` containing multiple `FROM` instructions) to
  strictly isolate build-time dependencies from the final production runtime artifact. Compilers, SDKs, development header files, test
  harnesses, and source code control files (`.git`) MUST reside exclusively in temporary build stages and MUST NOT be copied into the final
  runtime stage. Only compiled binary artifacts and necessary runtime dependencies MUST be copied into the final minimal image.
- **Security Objective:** Minimize the size and complexity of the production container image, ensuring zero compilation tooling exists in
  production containers.
- **Risk:** Build tools (gcc, make, git) left in production containers enable attackers who achieve remote code execution to compile
  custom kernel exploits and malware directly inside the container.
- **Applicability:** All compiled or packaged container workloads (Go, Rust, Java, Node.js, Python, C++).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the `Dockerfile` to confirm multi-stage structure:
     `cat Dockerfile | grep -c -i "^FROM "`
  2. Verify that at least two build stages exist (e.g. `FROM golang:1.24 AS builder` and `FROM gcr.io/distroless/static:nonroot`).
  3. Verify that the final stage copies only the built application binary:
     `cat Dockerfile | grep -i "COPY --from="`
  4. Inspect the final image filesystem to verify that compilers and development tools are absent, using an
     entrypoint-independent method (export the rootfs and list it):

     ```bash
     docker create --name ctr-inspect <image-name>
     docker export ctr-inspect | tar -tf - | grep -E '(^|/)(gcc|g\+\+|make|cc)$'
     docker rm ctr-inspect
     ```

- **Expected Result:** Multi-stage build is implemented; compilers and build SDKs are absent from the runtime image.
- **Evidence:** Build manifest structure and command output confirming absence of build utilities.
- **Remediation:** Refactor Dockerfile to use multi-stage builds, compiling in a heavy build image and copying only runtime artifacts to a
  minimal base image.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, CM-7, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-IMAGE-005 Immutable Tagging and Digest-Based Image Pinning

- **Requirement:** Production deployment manifests, Kubernetes pod definitions, and Docker Compose configurations MUST reference container
  images by their immutable cryptographic digest (e.g., `image@sha256:7b5...`) or unique, immutable semantic release tags. Deploying
  images using mutable, generic tags (such as `:latest`, `:master`, `:dev`, or floating major version tags like `:v1`) MUST be prohibited
  in production environments. Base images declared in `Dockerfile` `FROM` instructions MUST also be pinned to specific digests or verified
  immutable versions.
- **Security Objective:** Ensure reproducibility, prevent supply chain image replacement attacks, and guarantee deterministic deployments.
- **Risk:** Mutable tags can be overwritten maliciously in the registry or updated unexpectedly, causing untested code or malicious
  modifications to deploy automatically without audit notice.
- **Applicability:** All container deployment manifests, Kubernetes manifests, and base image declarations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Kubernetes deployment manifests or compose files for image references:
     `grep -rn "image:" k8s/`
  2. Verify that zero references utilize `:latest` or omit tags entirely.
  3. Verify that production manifests specify explicit `@sha256:` digest hashes or immutable release hashes.
  4. Inspect Dockerfile `FROM` lines to verify base image version or digest pinning:
     `cat Dockerfile | grep -i "^FROM "`
- **Expected Result:** All image references specify explicit immutable digests or unique release tags; `:latest` is absent.
- **Evidence:** Manifest inspection grep outputs and build configuration references.
- **Remediation:** Update deployment manifests and Dockerfiles to specify explicit SHA-256 digests (`image@sha256:<digest>`). Configure
  admission controllers (Kyverno or Gatekeeper) to reject pods using mutable tags.
- **References:** Docker Documentation — <https://docs.docker.com/>; CIS Docker Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-2, CM-3, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-IMAGE-006 Setuid and Setgid Binary Elimination in Container File Systems

- **Requirement:** Container images MUST eliminate all setuid (`suid`) and setgid (`sgid`) executable permissions from the container
  filesystem unless an explicit binary is strictly required for application functionality. During image construction, Dockerfiles MUST
  execute a defanging command (such as `find / -perm /6000 -type f -exec chmod a-s {} + 2>/dev/null`) to strip suid and sgid bits from
  standard utilities (such as `su`, `sudo`, `mount`, `umount`, `passwd`, and `chsh`).
- **Security Objective:** Eliminate local privilege escalation vectors that allow unprivileged container users to escalate to container
  root via vulnerable setuid binaries.
- **Risk:** If a container process running as an unprivileged user is compromised, setuid binaries present on the filesystem can be
  exploited to gain root execution inside the container.
- **Applicability:** All container images containing Linux root filesystems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan the container image for setuid and setgid binaries without relying on an
     entrypoint or shell inside the image — export and extract the rootfs, then search it:

     ```bash
     mkdir -p /tmp/rootfs-scan
     docker create --name ctr-inspect <image-name>
     docker export ctr-inspect | tar -xf - -C /tmp/rootfs-scan
     find /tmp/rootfs-scan -xdev -perm /6000 -type f 2>/dev/null
     docker rm ctr-inspect
     ```

     (Where the image does contain a shell, `docker run --rm --entrypoint /bin/sh <image-name> -c 'find / -xdev -perm /6000 -type f'`
     is an equivalent.)
  2. Verify that zero unexpected setuid/setgid binaries exist in the output.
  3. If setuid binaries are present, verify that each binary is documented and strictly necessary.
- **Expected Result:** Zero unapproved setuid or setgid binaries are present on the container filesystem.
- **Evidence:** Command output transcript from `find / -perm /6000` executing against the target image.
- **Remediation:** Add `RUN find / -xdev -perm /6000 -type f -exec chmod a-s {} + 2>/dev/null || true` to the `Dockerfile` during the
  final runtime stage build.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-IMAGE-007 Container Package Management Cleanup and Ephemeral Build Artifact Removal

- **Requirement:** When package managers must be executed in intermediate image layers, package installation MUST be combined with cache
  cleanup in a single `RUN` layer (e.g., `apt-get update && apt-get install -y --no-install-recommends pkg && rm -rf /var/lib/apt/lists/*`).
  Images MUST NOT retain temporary download archives, `.tar.gz` installer files, package manager caches, or history logs in final layers.
  Container filesystems MUST be analyzed with image layer inspection tools (such as `dive`) to verify zero wasted space or leaked temporary
  files across image history.
- **Security Objective:** Ensure small image footprints, eliminate stale cache data, and avoid bloating image registry storage.
- **Risk:** Retaining package manager cache files bloats container images, slows down deployment times, and leaves obsolete package
  metadata that can cause false positives during vulnerability scanning.
- **Applicability:** All container images built with Linux package managers.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the Dockerfile `RUN` commands for package installation:
     `cat Dockerfile | grep -E "(apt-get|apk|yum|dnf)"`
  2. Verify that package cache directories are removed in the same `RUN` instruction (e.g. `rm -rf /var/lib/apt/lists/*` or `--no-cache`).
  3. Inspect image layers for efficiency and wasted space:
     `docker image inspect <image-name> --format "{{range .RootFS.Layers}}{{.}}{{println}}{{end}}"`
  4. Inspect package cache directories inside the container:
     `docker run --rm <image-name> ls -la /var/cache/apt/archives 2>/dev/null || true`
- **Expected Result:** Package manager caches are completely removed; installation commands specify `--no-install-recommends`
  or `--no-cache`.
- **Evidence:** Dockerfile instruction inspection and directory listings inside the built container image.
- **Remediation:** Consolidate package installation and cleanup into single `RUN` commands with
  `rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*`.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, CM-7, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-IMAGE-001 | Container Base Image Minimization and Distroless Construction | Required | NOT-TESTED | | | | |
| CTR-IMAGE-002 | Explicit Non-Root User Declaration in Container Images | Required | NOT-TESTED | | | | |
| CTR-IMAGE-003 | Elimination of Embedded Secrets, Private Keys, and Build Tokens | Required | NOT-TESTED | | | | |
| CTR-IMAGE-004 | Multi-Stage Build Optimization and Build Tool Elimination | Required | NOT-TESTED | | | | |
| CTR-IMAGE-005 | Immutable Tagging and Digest-Based Image Pinning | Required | NOT-TESTED | | | | |
| CTR-IMAGE-006 | Setuid and Setgid Binary Elimination in Container File Systems | Required | NOT-TESTED | | | | |
| CTR-IMAGE-007 | Container Package Management Cleanup and Ephemeral Build Artifact Removal | Recommended | NOT-TESTED | | | | |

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

- Docker Documentation — <https://docs.docker.com/> — APACHE-2.0
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN

**Related checklists**

- [docker-security.md](docker-security.md) (`CTR-DOCKER`)
- [container-registry-security.md](container-registry-security.md) (`CTR-REGISTRY`)
- [image-signing-verification.md](image-signing-verification.md) (`CTR-SIGNING`)
- [container-vulnerability-management.md](container-vulnerability-management.md) (`CTR-VULN`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
