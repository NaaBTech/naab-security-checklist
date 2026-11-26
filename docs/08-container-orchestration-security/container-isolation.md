# Container Isolation Security Checklist

## Metadata

- **Checklist ID:** CTR-ISOLATION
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

This checklist provides verifiable technical security requirements and assessment procedures for container isolation boundaries on Linux
hosts. Container isolation relies on kernel namespaces (PID, IPC, UTS, Mount, Network, User), control groups (cgroups v2), and capability
bounding sets. When these isolation primitives are improperly configured, containers can share host namespaces, exhaust host resources,
interfere with host inter-process communication, or elevate privileges through setuid binaries.

This checklist establishes mandatory controls for enforcing strict container isolation, detailing requirements for cgroups v2 resource
limits (CPU, memory, swap), prohibition of host namespaces (`hostPID`, `hostIPC`, `hostUTS`), process limit enforcement (`pids-limit`) to
prevent fork bombs, dropping all default Linux capabilities (`CAP_DROP=ALL`), and enforcing the `no-new-privileges` execution flag.

## 2. Scope

**In scope**

- Linux kernel namespace isolation across all containerized workloads (Docker, containerd, CRI-O, Kubernetes).
- Host namespace sharing prevention (`--pid=host`, `--ipc=host`, `--uts=host`, `--net=host`).
- Control groups (cgroups v1 and cgroups v2) resource quotas and out-of-memory (OOM) handling.
- Linux kernel capabilities bounding sets and drop lists (`--cap-drop=ALL`).
- Process execution limits (`pids-limit`) preventing exhaustion attacks.
- Kernel security flags, specifically `no-new-privileges`.

**Out of scope**

- Container network driver isolation is covered in `container-network-security.md`.
- Kubernetes pod security admission standards are covered in `kubernetes-pod-security-standards.md`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing container isolation requires eliminating shared state between the container and host operating system:

1. **Host Namespace Leakage:** Sharing host namespaces (`--pid=host` or `--ipc=host`) effectively removes the barrier between container
   processes and the host. With host PID sharing, a container can see and signal processes on the host. With host IPC sharing, a container
   can read and write shared memory segments used by host daemons.
2. **Control Groups v2:** Cgroups enforce resource quotas. Without memory and PID limits, a single misbehaving or compromised container
   can trigger a fork bomb or exhaust host RAM, causing the Linux kernel OOM killer to terminate critical host system services.
3. **No-New-Privileges:** The `PR_SET_NO_NEW_PRIVS` kernel flag guarantees that a process and all its children cannot gain additional
   privileges via setuid or setgid binaries, completely neutralizing setuid-based local privilege escalation.

## 4. Prerequisites

- **Access required:** Read-only access to Docker daemon / container runtime configuration, OCI
  registries, cluster `kubeconfig` (audit RBAC), and IaC/Helm/GitOps manifests.
- **Permissions:** Cluster read-only RBAC permissions, registry metadata read access, and host runtime
  inspection (`docker info`, `crictl info`).
- **Preparation:** Identify target cluster versions, CNI plugins, admission policy engines, and exempt
  system namespaces prior to assessment.
- **Authorisation:** Verification must be executed with written authorization of platform engineering;
  intrusive pod/admission probes must target staging or isolated test namespaces.

Assessments require authorized administrative access to the container host or Kubernetes cluster:

1. **Host Kernel Verification:** Verify cgroups v2 support on the host:
   `stat -fc %T /sys/fs/cgroup/` (returns `cgroup2fs`).
2. **Container Inspection:** Inspect runtime container namespace bindings:
   `docker inspect <container-name>` or `crictl inspect <container-id>`

### Verification safety

- All verification commands are non-destructive queries and process inspections.
- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CTR-ISOLATION-001 Linux Kernel Control Groups (cgroups v2) Memory and CPU Limits

- **Requirement:** All container hosts MUST satisfy cgroups v2 prerequisites (Linux kernel 5.8+ with unified cgroup hierarchy enabled,
  containerd 1.4+ or CRI-O 1.20+, and Kubernetes 1.25+). All containers MUST be configured with explicit, bounded resource constraints
  enforced via cgroups v2. Containers MUST define explicit memory limits (`--memory` or `resources.limits.memory`) and CPU quotas (`--cpus`
  or `resources.limits.cpu`). Memory swap MUST be disabled (`--memory-swap` equal to `--memory`) to prevent paging sensitive data to disk.
  Containers running without resource limits MUST be prohibited by policy and admission control.
- **Security Objective:** Prevent noisy neighbor effects, starvation of host daemons, and denial of service from runaway
  container processes.
- **Risk:** An unbounded container that experiences a memory leak or denial-of-service attack consumes all available host physical RAM,
  triggering kernel OOM crashes across host daemons and other containers.
- **Applicability:** All container workloads running in production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Confirm that the host kernel and filesystem enforce cgroups v2:
     `stat -fc %T /sys/fs/cgroup/` (must return 'cgroup2fs')
  2. Inspect running containers for memory and CPU resource limits:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: Memory={{.HostConfig.Memory}}, NanoCpus={{.HostConfig.NanoCpus}}"`
  3. Verify that `Memory` is non-zero and properly configured.
  4. In Kubernetes, inspect resource limits across all pods:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,LIMITS:.spec.containers..resources.limits`
  5. Verify that zero production containers report empty limits.
- **Expected Result:** Explicit memory and CPU limits are defined for all containers; cgroups v2 is active ('cgroup2fs'); memory limits
  are non-zero across all production workloads.
- **Evidence:** Filesystem type output from `stat` and JSON query outputs from `docker inspect` and `kubectl` confirming active limits.
- **Remediation:** Enable cgroups v2 at boot (`systemd.unified_cgroup_hierarchy=1`). Configure `resources: {limits: {memory: "512Mi",
  cpu: "500m"}, requests: {memory: "256Mi", cpu: "250m"}}` in pod specs or specify `--memory="512m" --cpus="1.0"` in docker run.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-5, SC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-ISOLATION-002 Host PID Namespace Isolation Prohibition

- **Requirement:** Containers MUST NOT share the host process ID namespace (`--pid=host` or `hostPID: true` in Kubernetes). Container
  processes MUST be isolated within their own private PID namespace. Sharing the host PID namespace MUST be prohibited by admission
  controllers and security policies, except for authorized low-level node debugging tools executed under temporary break-glass procedures.
- **Security Objective:** Prevent container processes from inspecting, tracing, or terminating processes running on the host or in other
  containers.
- **Risk:** A container with access to the host PID namespace can see all host processes, inspect environment variables containing secrets,
  send kill signals to host daemons, and use `ptrace` to attach to host processes.
- **Applicability:** All container workloads and pod configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running Docker containers for host PID mode:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: PidMode={{.HostConfig.PidMode}}"`
  2. Verify that zero application containers return `PidMode=host`.
  3. In Kubernetes, query all pods for `hostPID`:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,HOSTPID:.spec.hostPID`
  4. Verify that zero application pods report `hostPID=true`.
- **Expected Result:** `PidMode` is empty or default; zero application workloads share the host PID namespace.
- **Evidence:** CLI output from `docker inspect` and `kubectl get pods` filtering on `hostPID`.
- **Remediation:** Remove `--pid=host` from container launch scripts and `hostPID: true` from Kubernetes pod specifications.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7, SC-39 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-ISOLATION-003 Host IPC Namespace Isolation Prohibition

- **Requirement:** Containers MUST NOT share the host inter-process communication (IPC) namespace (`--ipc=host` or `hostIPC: true` in
  Kubernetes). All containers MUST operate within their own isolated IPC namespace, isolating shared memory segments (POSIX and SysV),
  message queues, and semaphores from the host and other containers.
- **Security Objective:** Prevent unauthorized access to shared memory segments and inter-process message queues used by host daemons and
  co-located workloads.
- **Risk:** Access to the host IPC namespace allows a compromised container to read sensitive data stored in host shared memory (such as
  database cache or cryptographic keys) and disrupt inter-process communication.
- **Applicability:** All container workloads and pod configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running Docker containers for host IPC mode:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: IpcMode={{.HostConfig.IpcMode}}"`
  2. Verify that zero application containers return `IpcMode=host`.
  3. In Kubernetes, query all pods for `hostIPC`:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,HOSTIPC:.spec.hostIPC`
  4. Verify that zero application pods report `hostIPC=true`.
- **Expected Result:** `IpcMode` is private or shareable; `host` IPC mode is completely absent.
- **Evidence:** CLI query output from `docker inspect` and `kubectl` confirming absence of `hostIPC`.
- **Remediation:** Remove `--ipc=host` from container run flags and `hostIPC: true` from Kubernetes pod specifications.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-ISOLATION-004 Host UTS Namespace Isolation Prohibition

- **Requirement:** Containers MUST NOT share the host UTS (UNIX Timesharing System) namespace (`--uts=host` or `hostUTS: true` in
  Kubernetes). Each container MUST maintain an independent UTS namespace with its own hostname and domain name. Changing the container
  hostname MUST NOT affect the host system hostname.
- **Security Objective:** Prevent container processes from modifying the host system hostname or domain identity.
- **Risk:** Modifying the host hostname from within a compromised container can disrupt host identity, break Kerberos and TLS certificates,
  and obscure security audit logs.
- **Applicability:** All container workloads and pod configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running Docker containers for UTS mode:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: UTSMode={{.HostConfig.UTSMode}}"`
  2. Verify that zero application containers return `UTSMode=host`.
  3. In Kubernetes, query all pods for `hostUTS`:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,HOSTUTS:.spec.hostUTS`
  4. Verify that zero application pods report `hostUTS=true`.
- **Expected Result:** `UTSMode` is default or empty; zero application containers share the host UTS namespace.
- **Evidence:** Query output from `docker inspect` and `kubectl` confirming absence of host UTS sharing.
- **Remediation:** Remove `--uts=host` from container launch commands and `hostUTS: true` from Kubernetes pod specifications.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-ISOLATION-005 Process Limit and Fork Bomb Prevention

- **Requirement:** Container runtimes MUST enforce a maximum process limit (`--pids-limit` in Docker or `podPidsLimit` in Kubernetes kubelet
  configuration) on all containers. The process limit MUST be set to an appropriate threshold based on application concurrency requirements
  (typically 100 to 1024 processes per container) and MUST NOT be unlimited (`-1`).
- **Security Objective:** Prevent a runaway process or malicious fork bomb inside a container from exhausting host process
  table slots (PIDs).
- **Risk:** Without a PID limit, a compromised container can spawn an unbounded number of processes in a fraction of a second (fork bomb),
  exhausting the host kernel PID table and crashing the host operating system.
- **Applicability:** All container runtimes and Kubernetes worker nodes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the PID limit on running Docker containers:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: PidsLimit={{.HostConfig.PidsLimit}}"`
  2. Verify that `PidsLimit` is greater than 0 and not unlimited.
  3. In Kubernetes, inspect the kubelet configuration for `podPidsLimit`:
     `cat /var/lib/kubelet/config.yaml | grep podPidsLimit`
  4. Verify that `podPidsLimit` is configured (default recommendation is 4096 or lower per pod).
- **Expected Result:** `PidsLimit` is non-zero and finite across all running containers and kubelet configurations.
- **Evidence:** Output from `docker inspect` and kubelet `config.yaml` settings.
- **Remediation:** Set `--pids-limit 512` in Docker run commands or configure `"default-pids-limit": 512` in `/etc/docker/daemon.json`.
  Configure `podPidsLimit: 4096` in kubelet configuration.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-5, SC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-ISOLATION-006 Linux Kernel Capabilities Dropping and Least Privilege

- **Requirement:** Containers MUST drop all default Linux capabilities by specifying `--cap-drop=ALL` (or dropping `ALL` in Kubernetes pod
  security contexts) and explicitly add back ONLY the minimal capabilities strictly required for application operation. High-privilege
  capabilities—including `CAP_SYS_ADMIN`, `CAP_NET_ADMIN`, `CAP_SYS_RAWIO`, `CAP_SYS_PTRACE`, `CAP_SYS_MODULE`, and `CAP_DAC_OVERRIDE`—
  MUST be strictly prohibited for all standard application containers.
- **Security Objective:** Strip unneeded kernel privileges from container processes, mitigating exploit vectors that rely on raw kernel
  capability primitives.
- **Risk:** Default container runtimes grant 14+ capabilities (such as `CHOWN`, `SETUID`, `NET_RAW`), enabling attackers to craft raw
  packets, spoof network identities, or leverage setuid binaries.
- **Applicability:** All container workloads across all runtimes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the capability configuration of running containers:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: CapDrop={{.HostConfig.CapDrop}}, CapAdd={{.HostConfig.CapAdd}}"`
  2. In Kubernetes, query pod specifications for dropped capabilities:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,DROP:.spec.containers..capabilities.drop`
  3. Verify that `DROP` includes `ALL`.
  4. Query for explicitly added capabilities:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,ADD:.spec.containers..capabilities.add`
  5. Verify that `ADD` contains zero dangerous capabilities (such as `SYS_ADMIN`).
- **Expected Result:** All containers drop `ALL` capabilities; only verified minimal capabilities are explicitly added.
- **Evidence:** Query output from `docker inspect` or `kubectl` displaying capability lists.
- **Remediation:** Configure `securityContext` to drop all capabilities (`capabilities.drop` containing ALL) and add back only strictly
  necessary capabilities in deployment manifests.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-ISOLATION-007 No-New-Privileges Flag Enforcement

- **Requirement:** Container runtimes MUST enforce the `no-new-privileges` flag (`--security-opt=no-new-privileges:true` in Docker or
  `allowPrivilegeEscalation: false` in Kubernetes) for all production containers. This flag MUST prevent container processes and child
  processes from acquiring new privileges through setuid, setgid, or file capability execution. Admission controllers MUST actively block
  the creation of containers that permit privilege escalation.
- **Security Objective:** Prevent local privilege escalation inside the container via setuid binaries or Linux capability transitions.
- **Risk:** Without `no-new-privileges`, an attacker who compromises an unprivileged container process can execute a local setuid binary
  (e.g., `su`, `sudo`, or an unpatched utility) to escalate to container root.
- **Applicability:** All container workloads and Kubernetes pod specifications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running Docker containers for `no-new-privileges`:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: {{.HostConfig.SecurityOpt}}"`
  2. Verify that `no-new-privileges` is present.
  3. In Kubernetes, query all pods for `allowPrivilegeEscalation`:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,ESC:.spec.containers..allowPrivilegeEscalation`
  4. Verify that `allowPrivilegeEscalation` is set to `false` for all application containers.
- **Expected Result:** `allowPrivilegeEscalation` is `false`; Docker specifies `no-new-privileges:true`.
- **Evidence:** CLI query output from `docker inspect` and `kubectl` confirming privilege escalation prevention.
- **Remediation:** Configure `securityContext: {allowPrivilegeEscalation: false}` in Kubernetes pod manifests or add
  `--security-opt=no-new-privileges:true` to Docker launch configurations.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-ISOLATION-001 | Linux Kernel Control Groups (cgroups v2) Memory and CPU Limits | Required | NOT-TESTED | | | | |
| CTR-ISOLATION-002 | Host PID Namespace Isolation Prohibition | Required | NOT-TESTED | | | | |
| CTR-ISOLATION-003 | Host IPC Namespace Isolation Prohibition | Required | NOT-TESTED | | | | |
| CTR-ISOLATION-004 | Host UTS Namespace Isolation Prohibition | Required | NOT-TESTED | | | | |
| CTR-ISOLATION-005 | Process Limit and Fork Bomb Prevention | Required | NOT-TESTED | | | | |
| CTR-ISOLATION-006 | Linux Kernel Capabilities Dropping and Least Privilege | Required | NOT-TESTED | | | | |
| CTR-ISOLATION-007 | No-New-Privileges Flag Enforcement | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- Kubernetes Documentation — <https://kubernetes.io/docs/home/> — CC-BY-4.0
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- Docker Documentation — <https://docs.docker.com/> — APACHE-2.0

**Related checklists**

- [docker-security.md](docker-security.md) (`CTR-DOCKER`)
- [container-runtime-security.md](container-runtime-security.md) (`CTR-RUNTIME`)
- [kubernetes-pod-security-standards.md](kubernetes-pod-security-standards.md) (`CTR-PSS`)
- [runtime-threat-detection.md](runtime-threat-detection.md) (`CTR-THREAT`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
