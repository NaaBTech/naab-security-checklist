# Container Runtime Security Checklist

## Metadata

- **Checklist ID:** CTR-RUNTIME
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

This checklist provides technical security requirements and assessment procedures for container runtime daemons and low-level OCI runtime
engines, including `containerd`, `CRI-O`, and runc. Container runtimes are the foundational software components responsible for launching,
running, and monitoring containers on host nodes. Runtimes interface directly with host Linux kernel features (namespaces, control groups,
seccomp, AppArmor, SELinux) to enforce workload boundaries.

This checklist establishes mandatory controls for container runtime hardening, detailing configuration baselines for containerd and CRI-O,
mandatory seccomp and AppArmor/SELinux security profiles, isolation sandboxing with gVisor or Kata Containers for untrusted workloads,
prohibition of privileged containers (`--privileged`), and enforcement of read-only root filesystems.

## 2. Scope

**In scope**

- Container runtime daemons, specifically `containerd` and `CRI-O` operating in Kubernetes and standalone environments.
- Low-level OCI container runtime engines, including `runc`, `crun`, `gVisor` (`runsc`), and `Kata Containers`.
- Linux kernel security module integrations (AppArmor, SELinux, and Seccomp syscall filtering).
- Container capability bounding sets and runtime privilege flags (`--privileged`, `--cap-add`).
- Filesystem mount configurations, including read-only root filesystems (`--read-only`) and tmpfs mounts.
- Container runtime socket security (`/run/containerd/containerd.sock`, `/var/run/crio/crio.sock`).

**Out of scope**

- Higher-level Kubernetes pod specification security is covered in `kubernetes-pod-security-standards.md`.
- Host operating system kernel hardening is covered in `03 · Server & OS Security`.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Securing the container runtime requires enforcing layered defense-in-depth across the kernel-runtime interface:

1. **The Shared Kernel Boundary:** Unlike virtual machines that run isolated guest kernels on a hypervisor, containers share the host
   operating system kernel. Any vulnerability in a kernel system call exposed to a container can potentially be leveraged for a host
   escape unless restricted by Seccomp, AppArmor, or SELinux.
2. **Runtime Sandboxing (gVisor & Kata):** For high-risk, multi-tenant, or untrusted workloads, standard runc containers do not provide
   sufficient security boundaries. Sandboxed runtimes like gVisor (which intercepts syscalls in user space) or Kata Containers (which
   launches lightweight microVMs per pod) provide true hardware-assisted or user-space kernel virtualization.
3. **The Danger of Privileged Execution:** Running a container with `--privileged` disables all AppArmor, Seccomp, and cgroup restrictions
   and exposes all host devices (`/dev/*`) to the container, effectively negating all container isolation.

## 4. Prerequisites

- **Access required:** Read-only access to Docker daemon / container runtime configuration, OCI
  registries, cluster `kubeconfig` (audit RBAC), and IaC/Helm/GitOps manifests.
- **Permissions:** Cluster read-only RBAC permissions, registry metadata read access, and host runtime
  inspection (`docker info`, `crictl info`).
- **Preparation:** Identify target cluster versions, CNI plugins, admission policy engines, and exempt
  system namespaces prior to assessment.
- **Authorisation:** Verification must be executed with written authorization of platform engineering;
  intrusive pod/admission probes must target staging or isolated test namespaces.

Assessments require authorized root or sudo access to the container host or Kubernetes worker node:

1. **Runtime Verification:** Determine the active container runtime:
   `crictl info` or `containerd --version` or `crio --version`
2. **Configuration Inspection:** Inspect runtime configuration files:
   `/etc/containerd/config.toml` or `/etc/crio/crio.conf`

### Verification safety

- All verification commands are non-destructive queries and process inspections.
- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CTR-RUNTIME-001 OCI Runtime Hardening and gVisor / Kata Containers Sandboxing

- **Requirement:** High-risk, untrusted, or multi-tenant container workloads MUST NOT utilize standard un-sandboxed runtimes (`runc`).
  Host nodes running untrusted code or tenant-submitted containers MUST configure and enforce sandboxed container runtimes, specifically
  gVisor (`runsc`) or Kata Containers (`kata-runtime`). Nodes MUST satisfy runtime prerequisites: gVisor requires Linux kernel 4.14+
  (x86_64 or arm64) with ptrace or KVM; Kata Containers requires hardware virtualization (Intel VT-x, AMD-V, or nested virtualization on
  cloud VMs) and Linux kernel 5.4+ with accessible `/dev/kvm`. The container runtime daemon (`containerd` 1.4+ or `CRI-O` 1.20+) MUST
  register these runtimes under dedicated runtime classes, and workloads MUST specify `runtimeClassName` in pod specifications.
- **Security Objective:** Provide strong virtualization or user-space syscall interception boundaries that prevent kernel exploits from
  compromising the host node.
- **Risk:** Standard runc containers share the host kernel. An unpatched kernel vulnerability allows untrusted container code to break out
  of the container and achieve complete host node compromise.
- **Applicability:** All nodes running untrusted, tenant-provided, or high-risk container workloads.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect registered runtimes in `/etc/containerd/config.toml`:
     `grep -A 10 "plugins."io.containerd.grpc.v1.cri".containerd.runtimes" /etc/containerd/config.toml`
  2. Verify that `runsc` (gVisor) or `kata` is registered alongside `runc`.
  3. Verify hardware virtualization and `/dev/kvm` presence on Kata worker nodes:
     `ls -l /dev/kvm; egrep -c '(vmx|svm)' /proc/cpuinfo`
  4. In Kubernetes, verify registered RuntimeClass resources:
     `kubectl get runtimeclass`
  5. Inspect untrusted workload pods to confirm that `spec.runtimeClassName` specifies `gvisor` or `kata`:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,CLASS:.spec.runtimeClassName`
- **Expected Result:** Sandboxed runtimes are registered in runtime configs; hardware virtualization prerequisites are satisfied;
  high-risk workloads specify sandboxed RuntimeClasses.
- **Evidence:** Runtime configuration excerpts from `/etc/containerd/config.toml`, `/dev/kvm` status, and
  `kubectl get runtimeclass` outputs.
- **Remediation:** Install gVisor (`runsc`) or Kata Containers on worker nodes. Ensure hardware virtualization or cloud nested
  virtualization is active. Register the runtime handler in `config.toml` and create a `RuntimeClass` resource for workload assignment.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-7, SC-39 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-RUNTIME-002 containerd Daemon Socket Permissions and NRI Plugin Hardening

- **Requirement:** The `containerd` runtime daemon socket (`/run/containerd/containerd.sock`) MUST be protected with strict filesystem
  permissions. The socket MUST be owned by `root:root` with permissions `0660` or `0600`. Unprivileged host users MUST NOT have read or
  write access to the containerd socket. Node Resource Interface (NRI) plugins and custom runtime extensions enabled in `config.toml` MUST
  be cryptographically verified, owned by `root`, and stored in write-protected system directories.
- **Security Objective:** Prevent unprivileged host users and compromised processes from interacting with the containerd API to launch
  privileged containers or compromise the host.
- **Risk:** Read/write access to `containerd.sock` allows an unprivileged local user to execute arbitrary commands as root on the host
  via the containerd CRI API.
- **Applicability:** All Linux hosts running containerd as the primary container runtime.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect permissions and ownership of the containerd socket:
     `stat -c "%a %U:%G %n" /run/containerd/containerd.sock`
  2. Verify that permissions are `660` or `600`, owned by `root:root`.
  3. Inspect NRI plugin directory permissions:
     `ls -ld /opt/nri/plugins 2>/dev/null || true`
  4. Verify that `/etc/containerd/config.toml` is owned by `root:root` with permissions `0644` or `0600`:
     `stat -c "%a %U:%G %n" /etc/containerd/config.toml`
- **Expected Result:** Socket is owned by `root:root` with `0660` or `0600` permissions; config file is write-protected.
- **Evidence:** File stat outputs for `/run/containerd/containerd.sock` and `/etc/containerd/config.toml`.
- **Remediation:** Configure `chmod 0660 /run/containerd/containerd.sock` and `chown root:root /run/containerd/containerd.sock`. Ensure
  systemd unit enforces restrictive socket ownership.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, MP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-RUNTIME-003 CRI-O Runtime Configuration and Drop-in Capability Restrictions

- **Requirement:** Hosts utilizing `CRI-O` as the container runtime MUST configure `/etc/crio/crio.conf` to enforce a restrictive baseline.
  The `default_capabilities` setting MUST be stripped of dangerous capabilities, retaining only minimal operational capabilities (such as
  `CHOWN`, `DAC_OVERRIDE`, `FOWNER`, `SETGID`, `SETUID`). Dangerous capabilities (specifically `CAP_SYS_ADMIN`, `CAP_NET_ADMIN`,
  `CAP_SYS_PTRACE`, `CAP_SYS_RAWIO`) MUST be excluded from defaults. The `crio.sock` socket MUST be owned by `root:root` with `0660`
  permissions.
- **Security Objective:** Ensure that all containers launched by CRI-O inherit a strictly limited kernel capability bounding set by default.
- **Risk:** Permissive default capability sets in CRI-O allow containers to perform dangerous network reconfiguration, load kernel modules,
  or inspect host memory if compromised.
- **Applicability:** All Linux hosts and Kubernetes worker nodes running CRI-O.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the `default_capabilities` array in CRI-O configuration:
     `crio status config` (or read `/etc/crio/crio.conf` and `/etc/crio/crio.conf.d/`).
     (`crictl info` does not expose `default_capabilities`; grepping it finds nothing.)
  2. Verify that `SYS_ADMIN`, `NET_ADMIN`, and `SYS_PTRACE` are absent from `default_capabilities`.
  3. Inspect CRI-O socket permissions:
     `stat -c "%a %U:%G %n" /var/run/crio/crio.sock`
  4. Confirm that the socket is owned by `root:root` with permissions `660` or `600`.
- **Expected Result:** CRI-O default capabilities exclude all administrative capabilities; socket permissions are strictly restricted.
- **Evidence:** JSON excerpt from `crictl info` and socket stat output.
- **Remediation:** Edit `/etc/crio/crio.conf` to define a minimal `default_capabilities` list. Restart the `crio` service via systemctl.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-RUNTIME-004 Linux Kernel Security Profiles: Seccomp System Call Filtering

- **Requirement:** All containers executed by the runtime MUST operate with an active Seccomp (Secure Computing Mode) profile enabled.
  Containers MUST NOT disable Seccomp (e.g. running with `seccomp=unconfined`). At a minimum, runtimes MUST enforce the default container
  runtime seccomp profile (which blocks over 50 dangerous syscalls, including `clone3`, `kexec_load`, `ptrace`, `bpf`, `mount`). For
  high-assurance workloads, custom least-privilege Seccomp profiles audited via eBPF or strace MUST be deployed.
- **Security Objective:** Restrict the Linux kernel system call surface available to container processes, preventing the exploitation of
  kernel vulnerabilities.
- **Risk:** Running containers without Seccomp (`unconfined`) exposes hundreds of raw kernel system calls, allowing an attacker to exploit
  unpatched kernel flaws, inspect host memory, or mount filesystems.
- **Applicability:** All container runtimes, Kubernetes pods, and Docker containers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running container security options:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: {{.HostConfig.SecurityOpt}}"`
  2. Verify that zero running containers or pods report `seccomp=unconfined`.
  3. In Kubernetes, verify that pod security profiles enforce `RuntimeDefault` or `Localhost`:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,SECCOMP:.spec.securityContext.seccompProfile.type`
  4. Confirm that `RuntimeDefault` is enforced across all workloads.
- **Expected Result:** All containers run with `RuntimeDefault` or custom Seccomp profiles; `unconfined` is absent.
- **Evidence:** Output from `docker inspect` or `kubectl` querying seccomp security context properties.
- **Remediation:** Configure `seccompProfile: {type: RuntimeDefault}` in pod security contexts or ensure the runtime daemon enables
  the default seccomp profile globally.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-7, SC-7, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-RUNTIME-005 Linux Kernel Security Profiles: AppArmor and SELinux Mandatory Access Control

- **Requirement:** Linux container hosts MUST enforce Mandatory Access Control (MAC) utilizing AppArmor or SELinux at the container runtime
  layer. Containers MUST NOT execute with MAC profiles disabled (e.g., `apparmor=unconfined` or `spc_t` super-privileged container domain
  in SELinux). Runtimes MUST automatically apply the default runtime profile (such as `docker-default` or `container-default`) to all
  containers, restricting write access to critical kernel filesystems (`/proc/sys`, `/sys`).
- **Security Objective:** Provide mandatory access control enforcement at the kernel level, blocking unauthorized file, capability, and
  network operations even if a process possesses root privileges.
- **Risk:** Without MAC enforcement, container processes can write to sensitive pseudo-filesystems (`/proc`, `/sys`), overwrite host
  kernel parameters, and manipulate host device nodes.
- **Applicability:** All Linux container hosts supporting AppArmor or SELinux.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. On AppArmor-enabled hosts (e.g. Debian, Ubuntu), check AppArmor status:
     `aa-status`
  2. Verify that the default container profile (`docker-default` or `cri-containerd.apparmor.d`) is loaded in `enforce` mode.
  3. On SELinux-enabled hosts (e.g. RHEL, Fedora), check SELinux status:
     `getenforce`
  4. Verify that SELinux is set to `Enforcing` and containers run in the `container_t` domain:
     `ps -eZ | grep -E "(dockerd|containerd|crio)"`
  5. Inspect running container AppArmor/SELinux profiles:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: {{.AppArmorProfile}}"`
- **Expected Result:** AppArmor or SELinux is in Enforcing mode; all containers run under enforced MAC profiles; `unconfined` is absent.
- **Evidence:** Output from `aa-status` or `getenforce` and container MAC profile inspection outputs.
- **Remediation:** Enable AppArmor or SELinux on the host kernel (`systemctl enable apparmor` or `setenforce 1`). Configure runtimes to
  assign the default MAC profile to all containers.
- **References:** Docker Documentation — <https://docs.docker.com/>;
  CIS Kubernetes Benchmark — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-RUNTIME-006 Prohibition of Privileged Container Execution

- **Requirement:** Running containers with the privileged execution flag (`--privileged` or `privileged: true` in Kubernetes) MUST be
  strictly prohibited in production environments. If a specific infrastructure pod (such as a CNI plugin or storage CSI driver) requires
  advanced privileges, it MUST be granted only specific, individually justified Linux capabilities (`cap-add`) rather than full privileged
  execution. Admission controllers and runtime policies MUST actively reject any request to launch a privileged container.
- **Security Objective:** Eliminate the most common and direct mechanism of host node takeover from container workloads.
- **Risk:** Privileged containers disable all Seccomp, AppArmor, and namespace protections and expose all host block devices (`/dev/*`).
  Any root user inside a privileged container can mount host disks, modify kernel memory, and achieve immediate, complete host takeover.
- **Applicability:** All container workloads, Kubernetes pod specifications, and Docker run configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running Docker containers for privileged flags:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: Privileged={{.HostConfig.Privileged}}"`
  2. Verify that zero application containers return `Privileged=true`.
  3. In Kubernetes, query all running pods for privileged containers:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,PRIV:.spec.containers..privileged`
  4. Verify that zero user application pods have `privileged=true`.
- **Expected Result:** Zero application containers execute with `privileged: true`.
- **Evidence:** CLI query output from `docker inspect` and `kubectl` confirming absence of privileged containers.
- **Remediation:** Remove `privileged: true` from deployment manifests. Replace broad privileges with granular capabilities (e.g.
  `CAP_NET_BIND_SERVICE` or `CAP_CHOWN`) and enforce Pod Security Admission `Restricted` policy.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-RUNTIME-007 Read-Only Container Root Filesystem Enforcement

- **Requirement:** Container runtimes MUST enforce read-only root filesystems (`--read-only` or `readOnlyRootFilesystem: true` in
  Kubernetes) for all production workloads. Containers MUST NOT be permitted to modify, create, or delete executable files within their
  root filesystem at runtime. Where temporary file writing is required for application caching or sockets, explicit, size-limited memory
  volumes (`tmpfs`) or ephemeral emptyDir volumes MUST be mounted at specific paths (e.g., `/tmp`, `/var/run`), with `noexec` and `nosuid`
  mount flags.
- **Security Objective:** Prevent malware installation, rootkit persistence, and unauthorized binary modification inside running containers.
- **Risk:** A writable container root filesystem allows an attacker who achieves remote code execution to download malicious scripts,
  replace system binaries, and maintain persistence within the container filesystem.
- **Applicability:** All production container workloads across all runtimes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect running containers for read-only root filesystem enforcement:
     `docker ps -q | xargs -r docker inspect --format "{{.Name}}: ReadonlyRootfs={{.HostConfig.ReadonlyRootfs}}"`
  2. In Kubernetes, query all pod security contexts:
     `kubectl get pods -A -o custom-columns=NAME:.metadata.name,RO:.spec.containers..readOnlyRootFilesystem`
  3. Verify that production application containers report `true`.
  4. Attempt to write a file to the container root filesystem:
     `docker exec <container-name> touch /root/test.txt 2>&1 || true`
  5. Verify that the operation fails with "Read-only file system".
- **Expected Result:** `ReadonlyRootfs` is true for application containers; writes to the root filesystem are blocked.
- **Evidence:** Container inspection outputs and command transcripts confirming read-only error responses.
- **Remediation:** Configure `securityContext: {readOnlyRootFilesystem: true}` in pod specifications. Provision dedicated `emptyDir` or
  `tmpfs` volumes for paths requiring write access.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, CM-7, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-RUNTIME-001 | OCI Runtime Hardening and gVisor / Kata Containers Sandboxing | Recommended | NOT-TESTED | | | | |
| CTR-RUNTIME-002 | containerd Daemon Socket Permissions and NRI Plugin Hardening | Required | NOT-TESTED | | | | |
| CTR-RUNTIME-003 | CRI-O Runtime Configuration and Drop-in Capability Restrictions | Required | NOT-TESTED | | | | |
| CTR-RUNTIME-004 | Linux Kernel Security Profiles: Seccomp System Call Filtering | Required | NOT-TESTED | | | | |
| CTR-RUNTIME-005 | Linux Kernel Security Profiles: AppArmor and SELinux Mandatory Access Control | Required | NOT-TESTED | | | | |
| CTR-RUNTIME-006 | Prohibition of Privileged Container Execution | Required | NOT-TESTED | | | | |
| CTR-RUNTIME-007 | Read-Only Container Root Filesystem Enforcement | Required | NOT-TESTED | | | | |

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

- Kubernetes Documentation — <https://kubernetes.io/docs/home/> — CC-BY-4.0
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- Docker Documentation — <https://docs.docker.com/> — APACHE-2.0

**Related checklists**

- [docker-security.md](docker-security.md) (`CTR-DOCKER`)
- [container-isolation.md](container-isolation.md) (`CTR-ISOLATION`)
- [kubernetes-security.md](kubernetes-security.md) (`CTR-K8S`)
- [kubernetes-pod-security-standards.md](kubernetes-pod-security-standards.md) (`CTR-PSS`)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
