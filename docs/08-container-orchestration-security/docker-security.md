# Docker Security Hardening Checklist

## Metadata

- **Checklist ID:** CTR-DOCKER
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

This checklist provides verifiable technical security requirements and assessment procedures for Docker Engine installations and host daemon
configurations. Docker provides lightweight application containerization through Linux namespaces and control groups. However, default
Docker daemon installations expose root-equivalent administrative interfaces via unauthenticated Unix sockets or plaintext TCP listeners,
enable permissive inter-container network bridging, and grant containers extensive default kernel capabilities.

This checklist establishes baseline security controls for securing the Docker daemon (`dockerd`), enforcing mutual TLS for remote daemon
sockets, deploying Docker in rootless mode, restricting default bridge networking, configuring audit log forwarding, and hardening file
permissions across host daemon configuration paths.

## 2. Scope

**In scope**

- Docker Community Edition (CE) and Docker Enterprise / Mirantis Container Runtime daemons running on Linux hosts.
- Docker daemon configuration files (`/etc/docker/daemon.json`) and systemd service unit files.
- Remote Docker API daemon listeners, TCP sockets, and mutual TLS (mTLS) certificate verification.
- Rootless Docker daemon architecture and unprivileged namespace mapping.
- Inter-container network communication (ICC) and iptables integration on default bridge networks.
- File system permissions across `/etc/docker`, `/var/run/docker.sock`, and TLS certificates.

**Out of scope**

- Container image authoring best practices are covered in `container-image-security.md`.
- Kubernetes worker node container runtime configuration is covered in `container-runtime-security.md`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing the Docker engine requires establishing rigid host-level boundaries around the container daemon:

1. **Root-Equivalent Socket:** Access to `/var/run/docker.sock` provides effective root access to the underlying host. Any process or
   user with permission to communicate with the Docker socket can mount the host root filesystem (`-v /:/host`) and achieve immediate
   privilege escalation.
2. **Mutual TLS (mTLS) for Remote APIs:** When the Docker daemon listens on a TCP socket (such as port 2376), it must mandate TLS mutual
   authentication with client and server certificates signed by a trusted certificate authority, prohibiting unencrypted port 2375.
3. **Rootless Daemon Execution:** Rootless Docker executes the `dockerd` daemon and containers entirely inside a user namespace without
   requiring host `root` privileges, mitigating host compromise risks from daemon or runtime breakout vulnerabilities.

## 4. Prerequisites

- **Access required:** Read-only access to Docker daemon / container runtime configuration, OCI
  registries, cluster `kubeconfig` (audit RBAC), and IaC/Helm/GitOps manifests.
- **Permissions:** Cluster read-only RBAC permissions, registry metadata read access, and host runtime
  inspection (`docker info`, `crictl info`).
- **Preparation:** Identify target cluster versions, CNI plugins, admission policy engines, and exempt
  system namespaces prior to assessment.
- **Authorisation:** Verification must be executed with written authorization of platform engineering;
  intrusive pod/admission probes must target staging or isolated test namespaces.

Assessments require authorized administrative or audit access to the Docker host:

1. **CLI Verification:** Verify administrative access to the Docker CLI:
   `docker info`
2. **Daemon Configuration:** Inspect the active daemon configuration file `/etc/docker/daemon.json`.

### Verification safety

- All verification commands are non-destructive diagnostic queries (`docker info`, `docker version`, file
  stats).
- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CTR-DOCKER-001 Docker Daemon TLS Mutual Authentication and TCP Socket Lockdown

- **Requirement:** The Docker daemon MUST NOT expose an unencrypted, unauthenticated TCP socket listener (such as port 2375). Remote
  access to the Docker daemon API MUST be secured using mutual TLS (mTLS) authentication on port 2376 with `tlsverify` enabled. The daemon
  MUST be configured with `tlscacert`, `tlscert`, and `tlskey` parameters pointing to valid, trusted certificates. Client access MUST
  require valid client certificates signed by the dedicated internal container certificate authority.
- **Security Objective:** Prevent unauthorized remote network access, remote code execution, and host takeover via the Docker daemon API.
- **Risk:** Exposing an unauthenticated Docker daemon over TCP allows remote network attackers to execute arbitrary container commands,
  mount the host root filesystem, and achieve full remote root access to the host.
- **Applicability:** All Docker engine deployments exposing remote management endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the Docker daemon configuration `/etc/docker/daemon.json` for `hosts` and TLS parameters:
     `cat /etc/docker/daemon.json`
  2. Verify that zero entries specify `tcp://0.0.0.0:2375` or unencrypted TCP listeners.
  3. If TCP listeners are configured (port 2376), verify that `tlsverify` is set to `true`:
     `docker info --format "{{.SecurityOptions}}"`
  4. Inspect active listening ports using network diagnostics:
     `ss -tulpn | grep dockerd`
  5. Attempt an unauthenticated connection to port 2376; verify immediate TLS handshake rejection.
- **Expected Result:** Unencrypted port 2375 is closed; TCP listeners mandate `tlsverify: true` with valid certificates.
- **Evidence:** File content of `/etc/docker/daemon.json`, socket listings from `ss`, and TLS handshake rejection logs.
- **Remediation:** Remove `tcp://0.0.0.0:2375` from `daemon.json` and systemd unit files. Configure `tlsverify: true`, `tlscacert`,
  `tlscert`, and `tlskey` in `/etc/docker/daemon.json` for secure remote access.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-DOCKER-002 Docker Daemon Rootless Mode Execution and Daemon Privilege Minimization

- **Requirement:** Where technically supported by application workloads, the Docker daemon and containers MUST run in rootless mode
  (`dockerd-rootless.sh`). In rootless mode, the daemon and container runtime execute inside a dedicated unprivileged user namespace,
  ensuring that the daemon operates as an unprivileged host UID. Host systems MUST satisfy rootless prerequisites (Docker Engine 20.10+,
  Linux kernel 5.11+, shadow-utils with subordinate UID/GID allocations in `/etc/subuid` and `/etc/subgid`, and systemd user session).
  If rootless mode is not technically feasible due to host kernel constraints, user namespace remapping (`userns-remap`) MUST be enforced.
- **Security Objective:** Mitigate the risk of complete host takeover resulting from container breakout vulnerabilities or daemon exploits.
- **Risk:** Standard Docker daemons execute as host `root`. Any container escape vulnerability allows the attacker to execute arbitrary
  code with full root privileges on the underlying host operating system.
- **Applicability:** All standalone Docker host deployments and development environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the active Docker execution mode:
     `docker info --format "{{.SecurityOptions}}"`
  2. Confirm that `rootless` appears in the reported security options.
  3. Verify host kernel version (>= 5.11) and subordinate user mapping files:
     `uname -r; cat /etc/subuid /etc/subgid`
  4. Inspect the running daemon process identity to confirm execution under an unprivileged UID:
     `ps -ef | grep dockerd`
- **Expected Result:** Docker runs in rootless mode or enforces active `userns-remap` isolation; daemon runs under a non-root UID.
- **Evidence:** Command output from `docker info` showing rootless security options, `/etc/subuid` extracts, and process listings.
- **Remediation:** Install and configure Docker rootless mode using the official `dockerd-rootless-setuptool.sh` script, disabling the
  system-wide root `dockerd` service. Ensure subordinate UIDs/GIDs are allocated in `/etc/subuid` and `/etc/subgid`.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-DOCKER-003 Container Image Signature Enforcement and Verification

- **Requirement:** Docker hosts and their deployment pipelines MUST enforce container image signature verification with a
  current signing system (for example Cosign/Sigstore or Notation with registry/content-trust policies), so that images are
  cryptographically verified — signature, publisher identity, and digest — before they are pulled or run, and unsigned,
  unverified, or tampered images are rejected. Docker Content Trust itself MUST NOT be relied upon: Docker retired it and
  shut down the Notary v1 service at `notary.docker.io` on 8 December 2026, so `DOCKER_CONTENT_TRUST=1` no longer provides
  verification and must not be presented as a control.
- **Security Objective:** Prevent the execution of malicious, tampered, or untrusted container images on production Docker hosts.
- **Risk:** Without image signature verification, developers and automated scripts can inadvertently pull spoofed, backdoored, or outdated
  container images from public registries. A control built on the retired Docker Content Trust service fails open in
  appearance only: the verification backend no longer exists.
- **Applicability:** All Docker CLI clients, CI/CD runners, and production Docker deployment hosts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the enforcement configuration in use (for example the Cosign policy controller / Sigstore policy, or Notation
     trust policies in `trustpolicy.json`, or registry signing enforcement) and confirm which publishers/identities are trusted.
  2. Verify a known-signed production image: `cosign verify <image>@<digest>` (or the equivalent `notation verify` command)
     succeeds for the expected publisher identity.
  3. Attempt to pull or run an unsigned test image from an external repository.
  4. Verify that the operation is blocked (pull/admission rejection) when an unsigned or wrongly signed tag is requested,
     and confirm `DOCKER_CONTENT_TRUST` is not being relied upon as the verification mechanism.
- **Expected Result:** Signature verification is enforced by a current signing system; pulling unsigned images is actively blocked.
- **Evidence:** Enforcement configuration inspection output and command transcripts showing blocked unsigned image pull and
  successful verification of a signed image.
- **Remediation:** Adopt Cosign/Sigstore or Notation, sign release images in CI, publish trust policies that pin approved
  publisher identities, and enforce verification at pull/admission time. Remove any reliance on `DOCKER_CONTENT_TRUST`.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SI-7, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-DOCKER-004 Docker Daemon Logging Driver Configuration and Audit Log Forwarding

- **Requirement:** The Docker daemon MUST NOT utilize unbounded or non-forwarded default logging configurations. The daemon MUST be
  configured with an enterprise logging driver (such as `journald`, `syslog`, `fluentd`, or `json-file` with strict log rotation limits).
  When `json-file` or `local` is used, `max-size` MUST NOT exceed 50m and `max-file` MUST NOT exceed 5. Docker daemon audit logs, container
  lifecycle events (create, start, die, destroy), and administrative API operations MUST forward continuously to the centralized SIEM.
- **Security Objective:** Ensure non-repudiable audit trails of container lifecycle events and prevent host disk exhaustion from unbounded
  container stdout/stderr logs.
- **Risk:** Unbounded container logs can consume 100% of host disk space, causing denial of service; local-only logs prevent forensic
  investigation if a container or host is destroyed.
- **Applicability:** All Docker daemon hosts and production container workloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the default logging driver in `/etc/docker/daemon.json`:
     `docker info --format "{{.LoggingDriver}}"`
  2. Inspect logging options configured in `/etc/docker/daemon.json`:
     `cat /etc/docker/daemon.json`
  3. Verify that `log-driver` is set to an approved driver (e.g. `journald` or `json-file`).
  4. If `json-file` is configured, verify that `max-size` and `max-file` parameters are explicitly defined.
  5. Verify that host system log forwarders (e.g. Fluent Bit, Promtail) actively monitor `/var/lib/docker/containers` or journald.
- **Expected Result:** Approved logging driver is configured; rotation bounds (`max-size`, `max-file`) are defined; logs stream to SIEM.
- **Evidence:** JSON excerpt from `/etc/docker/daemon.json` and active log collector configuration files.
- **Remediation:** Configure `log-driver`, `log-opts: {"max-size": "50m", "max-file": "5"}` in `/etc/docker/daemon.json` and reload the
  Docker daemon service (`systemctl reload docker`).
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-6, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-DOCKER-005 Docker Default Bridge Network Restriction and Inter-Container Communication (ICC)

- **Requirement:** The Docker daemon default bridge network (`bridge`) MUST disable unauthenticated inter-container communication by
  configuring `"icc": false` in `/etc/docker/daemon.json`. Production containers MUST NOT attach to the default bridge network; containers
  MUST be attached exclusively to user-defined bridge networks or custom overlay networks with explicit network segmentation. The daemon
  MUST maintain `iptables: true` to prevent unauthorized packet forwarding between container interfaces.
- **Security Objective:** Restrict unauthorized lateral network communication between co-located containers on the same Docker host.
- **Risk:** With default inter-container communication enabled (`icc: true`), a compromised container can scan, intercept, and exploit
  all other containers residing on the default bridge network.
- **Applicability:** All Docker host network bridge configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the ICC setting in `/etc/docker/daemon.json`:
     `docker network inspect bridge --format "{{.Options}}"`
  2. Verify that `com.docker.network.bridge.enable_icc` is set to `false`.
  3. Inspect running containers to verify that production workloads do not attach to the default `bridge` network:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: {{range .NetworkSettings.Networks}}{{.NetworkID}}{{end}}"`
  4. Confirm that production containers attach exclusively to user-defined custom networks.
- **Expected Result:** `icc` is disabled on the default bridge; production containers utilize custom isolated networks.
- **Evidence:** Output from `docker network inspect bridge` and container network mapping reports.
- **Remediation:** Set `"icc": false` in `/etc/docker/daemon.json`. Migrate existing containers to dedicated custom user-defined networks
  using `docker network create`.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-DOCKER-006 Docker Host File and Directory Permission Hardening

- **Requirement:** Host directories and configuration files governing Docker daemon operation MUST be protected with restrictive file
  permissions. Specifically: (1) `/etc/docker/daemon.json` MUST be owned by `root:root` with permissions `0644` or more restrictive;
  (2) `/var/run/docker.sock` MUST be owned by `root:docker` (or rootless user) with permissions `0660`; (3) `/etc/docker` directory MUST
  be owned by `root:root` with permissions `0755`; and (4) TLS private key files (`tlskey`) MUST have permissions `0400` owned by `root`.
- **Security Objective:** Prevent unauthorized local users from modifying Docker daemon configuration or accessing the root-equivalent
  Unix socket.
- **Risk:** Permissive permissions on `daemon.json` or `docker.sock` permit unprivileged local attackers to reconfigure the daemon,
  inject malicious flags, or take over the host operating system.
- **Applicability:** All Docker host file systems and daemon configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect permissions and ownership of critical Docker files:
     `stat -c "%a %U:%G %n" /etc/docker/daemon.json`
     `stat -c "%a %U:%G %n" /var/run/docker.sock`
     `stat -c "%a %U:%G %n" /etc/docker`
  2. Verify that `/etc/docker/daemon.json` permissions are `644` or `600`, owned by `root:root`.
  3. Verify that `/var/run/docker.sock` permissions are `660`, owned by `root:docker`.
  4. Verify that TLS certificates and private keys under `/etc/docker/certs.d` or daemon paths are restricted (`400` or `600`).
- **Expected Result:** All critical Docker files and sockets conform to least-privilege ownership and permission standards.
- **Evidence:** File stat outputs showing permissions and ownership for `/etc/docker/daemon.json` and `/var/run/docker.sock`.
- **Remediation:** Execute `chown root:root /etc/docker/daemon.json && chmod 0644 /etc/docker/daemon.json`.
  Set `chmod 0660 /var/run/docker.sock` and `chown root:docker /var/run/docker.sock`.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, MP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-DOCKER-007 Docker User Namespace Mapping (userns-remap) and Host UID Isolation

- **Requirement:** When running Docker in standard system mode (non-rootless), the Docker daemon MUST configure user namespace remapping
  (`userns-remap`) in `/etc/docker/daemon.json`. User namespace remapping MUST map the container root user (UID 0 inside the container) to
  an unprivileged, subordinate host UID range (such as `dockremap` defined in `/etc/subuid` and `/etc/subgid`). Container processes MUST
  NOT share host UID 0 under any circumstance.
- **Security Objective:** Neutralize the impact of container breakout vulnerabilities by ensuring the container root user has zero
  privileges on the host system.
- **Risk:** Without user namespace mapping, a container process executing as root (UID 0) that accesses the host filesystem or breaks out
  of container containment executes with full root permissions on the host.
- **Applicability:** All standard (non-rootless) Docker daemon deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `daemon.json` for the `userns-remap` setting:
     `cat /etc/docker/daemon.json | grep userns-remap`
  2. Verify that `docker info` confirms user namespace security option:
     `docker info --format "{{.SecurityOptions}}"`
  3. Check active subordinate UID allocations:
     `cat /etc/subuid | grep dockremap`
     `cat /etc/subgid | grep dockremap`
  4. Launch a test container and inspect the host UID of the running process:
     `docker run -d --name test-userns alpine sleep 30`
     `ps -eo uid,gid,args | grep "sleep 30"`
  5. Verify that the host UID is mapped to the subordinate range (e.g. UID 165536+) rather than host UID 0.
- **Expected Result:** `userns-remap` is enabled; container processes execute under subordinate unprivileged host UIDs.
- **Evidence:** JSON excerpt from `daemon.json`, `docker info` security options, and host process UID table.
- **Remediation:** Configure `"userns-remap": "default"` in `/etc/docker/daemon.json`, provision `/etc/subuid` and `/etc/subgid` entries
  for `dockremap`, and restart the Docker daemon.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Docker Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-DOCKER-001 | Docker Daemon TLS Mutual Authentication and TCP Socket Lockdown | Required | NOT-TESTED | | | | |
| CTR-DOCKER-002 | Docker Daemon Rootless Mode Execution and Daemon Privilege Minimization | Recommended | NOT-TESTED | | | | |
| CTR-DOCKER-003 | Container Image Signature Enforcement and Verification | Required | NOT-TESTED | | | | |
| CTR-DOCKER-004 | Docker Daemon Logging Driver Configuration and Audit Log Forwarding | Required | NOT-TESTED | | | | |
| CTR-DOCKER-005 | Docker Default Bridge Network Restriction and Inter-Container Communication (ICC) | Required | NOT-TESTED | | | | |
| CTR-DOCKER-006 | Docker Host File and Directory Permission Hardening | Required | NOT-TESTED | | | | |
| CTR-DOCKER-007 | Docker User Namespace Mapping (userns-remap) and Host UID Isolation | Required | NOT-TESTED | | | | |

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

- [container-image-security.md](container-image-security.md) (`CTR-IMAGE`)
- [container-runtime-security.md](container-runtime-security.md) (`CTR-RUNTIME`)
- [container-isolation.md](container-isolation.md) (`CTR-ISOLATION`)
- [container-network-security.md](container-network-security.md) (`CTR-NETWORK`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
