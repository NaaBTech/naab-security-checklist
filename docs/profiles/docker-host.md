# Docker Host — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to Linux production hosts running Docker Engine (`dockerd`) and `containerd` for
standalone or single-host containerised workloads — covering daemon socket protection,
Linux host kernel/MAC/firewall baselines, user-namespace mapping, container resource and
capability isolation, bridge network restrictions, image hygiene, signing, vulnerability
pipelines and runtime syscall threat detection.

This profile does **not** cover:

- Multi-node Kubernetes control planes, kubelet APIs, etcd, RBAC and Pod Security
  Admission (`CTR-K8S`, `CTR-RBAC`, `CTR-PSS`, `CTR-NETPOL`), covered separately in
  [Kubernetes Cluster](kubernetes-cluster.md).
- General non-container Linux host baselines on their own, covered in
  [Linux Production Server](linux-production-server.md).
- Application-layer vulnerabilities inside containerised code (`04` and `05`).
- End-user workstation EDR, covered separately in
  [17 · Endpoint Security](../17-endpoint-security/index.md), alongside organisational
  governance in [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) and
  physical host security in [19 · Physical Security](../19-physical-security/index.md).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
coordinates host OS, Docker daemon, container isolation, supply-chain and runtime security.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 03 · Server OS Security | Authored | Underlying Linux MAC, kernel module restrictions and host firewall baselines. |
| 08 · Container & Orchestration Security | Authored | Docker daemon, image hygiene, cgroups/namespace isolation, networking, seccomp and Falco/Tetragon. |
| 09 · DevSecOps Security | Authored | Hermetic build verification for critical containerised releases. |
| 10 · Identity & Access Management | Authored | Hardware-backed private keys for critical host/workload machine identities. |
| 12 · Cryptography & Secrets | Authored | Secure runtime secret injection avoiding plaintext environment variables. |
| 13 · Logging, Monitoring & SIEM | Authored | Cryptographic chaining and signing for host and container audit logs. |
| 15 · Incident Response | Authored | Containment blast-radius guardrails and cross-artifact forensic timelines. |
| 17 · Endpoint Security | Authored | End-user workstation EDR covered separately in Domain `17`; host container telemetry relies on Domain `08`/`03`. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Container exception governance and waivers (`GRC-POL-005`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | Physical server hardware and local console tamper protections (`PHY-SERVERROOM`, `PHY-HARDWARE`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`LNX-HARDEN-004`](../03-server-os-security/linux-server-hardening.md) | 03 · `LNX-HARDEN` | Enable and enforce Mandatory Access Control | Keep host SELinux or AppArmor enforcing so container confinement profiles load and bind. |
| [`LNX-KERNEL-001`](../03-server-os-security/linux-kernel-security.md) | 03 · `LNX-KERNEL` | Restrict kernel module loading | Prevent containers or compromised host accounts from loading arbitrary kernel modules. |
| [`LNX-FW-001`](../03-server-os-security/linux-firewall-security.md) | 03 · `LNX-FW` | Set host firewall default policy to deny | Control `DOCKER-USER` chain rules explicitly because Docker bypasses naive `INPUT` rules. |
| [`CTR-DOCKER-001`](../08-container-orchestration-security/docker-security.md) | 08 · `CTR-DOCKER` | Lock down Docker daemon socket and enforce mTLS | Never expose unauthenticated TCP `2375`; restrict `/var/run/docker.sock` and use mTLS if remote. |
| [`CTR-DOCKER-004`](../08-container-orchestration-security/docker-security.md) | 08 · `CTR-DOCKER` | Configure Docker daemon logging driver and forwarding | Forward daemon, container stdout/stderr and host `auditd` socket events to the SIEM. |
| [`CTR-DOCKER-006`](../08-container-orchestration-security/docker-security.md) | 08 · `CTR-DOCKER` | Harden Docker host file and directory permissions | Lock ownership and permissions on `/etc/docker`, `daemon.json`, TLS certs and systemd units. |
| [`CTR-DOCKER-007`](../08-container-orchestration-security/docker-security.md) | 08 · `CTR-DOCKER` | Enable Docker user namespace mapping (`userns-remap`) | Remap container UID 0 to an unprivileged host UID range to mitigate breakout impact. |
| [`CTR-IMAGE-002`](../08-container-orchestration-security/container-image-security.md) | 08 · `CTR-IMAGE` | Declare explicit non-root `USER` in container images | Require non-zero UID execution in Dockerfiles and runtime `--user` overrides. |
| [`CTR-IMAGE-003`](../08-container-orchestration-security/container-image-security.md) | 08 · `CTR-IMAGE` | Eliminate embedded secrets and tokens in images | Scan image layers to ensure no API keys, SSH keys or build secrets reside in image history. |
| [`CTR-ISOLATION-001`](../08-container-orchestration-security/container-isolation.md) | 08 · `CTR-ISOLATION` | Enforce cgroups v2 memory and CPU limits | Set explicit `--memory` and `--cpus` bounds on every container to prevent host starvation. |
| [`CTR-ISOLATION-006`](../08-container-orchestration-security/container-isolation.md) | 08 · `CTR-ISOLATION` | Drop Linux kernel capabilities to least privilege | Configure `--cap-drop=ALL` and add back only strictly justified minimal capabilities. |
| [`CTR-ISOLATION-007`](../08-container-orchestration-security/container-isolation.md) | 08 · `CTR-ISOLATION` | Enforce `no-new-privileges` security option | Set `--security-opt=no-new-privileges:true` to block setuid/file-capability escalation. |
| [`CTR-NETWORK-001`](../08-container-orchestration-security/container-network-security.md) | 08 · `CTR-NETWORK` | Disable inter-container communication on default bridge | Set `"icc": false` in `daemon.json` and isolate apps onto dedicated user-defined bridge networks. |
| [`CTR-RUNTIME-004`](../08-container-orchestration-security/container-runtime-security.md) | 08 · `CTR-RUNTIME` | Enforce Seccomp system call filtering profiles | Never run `--security-opt seccomp=unconfined`; apply default or tighter per-service profiles. |
| [`CTR-RUNTIME-006`](../08-container-orchestration-security/container-runtime-security.md) | 08 · `CTR-RUNTIME` | Prohibit privileged container execution | Block `--privileged` containers and prohibit mounting `/var/run/docker.sock` into workloads. |
| [`CTR-THREAT-001`](../08-container-orchestration-security/runtime-threat-detection.md) | 08 · `CTR-THREAT` | Deploy kernel-level runtime threat detection | Run Falco or Tetragon eBPF sensors on the Docker host to alert on shell spawns and escapes. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`CTR-DOCKER-002`](../08-container-orchestration-security/docker-security.md) | 08 · `CTR-DOCKER` | Run Docker daemon in rootless mode where supported | Evaluate rootless Docker for build or edge hosts where privileged ports/overlays are unneeded. |
| [`CTR-IMAGE-007`](../08-container-orchestration-security/container-image-security.md) | 08 · `CTR-IMAGE` | Remove package managers and build artifacts from images | Strip `apk`/`apt`/`curl` from production images to hinder post-exploitation tool downloads. |
| [`CTR-NETWORK-007`](../08-container-orchestration-security/container-network-security.md) | 08 · `CTR-NETWORK` | Prevent container interface spoofing and ARP poisoning | Isolate bridge segments and drop `CAP_NET_RAW` via `CTR-ISOLATION-006` to block packet crafting. |
| [`CTR-RUNTIME-001`](../08-container-orchestration-security/container-runtime-security.md) | 08 · `CTR-RUNTIME` | Sandbox untrusted workloads with gVisor or Kata | Isolate multi-tenant or high-risk untrusted containers using a user-space kernel or microVM. |
| [`CTR-SIGNING-004`](../08-container-orchestration-security/image-signing-verification.md) | 08 · `CTR-SIGNING` | Use keyless OIDC image signing in pipelines | Sign images with Cosign/Sigstore and verify signatures before `docker pull` / `docker run`. |
| [`CTR-VULN-005`](../08-container-orchestration-security/container-vulnerability-management.md) | 08 · `CTR-VULN` | Automate upstream base-image patching and rebuilds | Rebuild and redeploy containers rapidly on base-image CVEs rather than patching running layers. |
| [`CRY-SECRETS-004`](../12-cryptography-secrets/secrets-management.md) | 12 · `CRY-SECRETS` | Minimise runtime secret exposure in container memory | Mount secrets into `tmpfs` files rather than passing credentials in `ENV` or `docker inspect`. |
| [`IR-CONTAINMENT-005`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Verify containment blast radius and continuity guardrails | Confirm pausing/disconnecting a container network preserves forensic capture and peer health. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`DEV-SUPPLY-006`](../09-devsecops-security/software-supply-chain-security.md) | 09 · `DEV-SUPPLY` | Enforce hermetic build verification for critical releases | Require offline, reproducible builds with SLSA provenance for sensitive containerised services. |
| [`IAM-MACHINE-006`](../10-identity-access-security/machine-identities.md) | 10 · `IAM-MACHINE` | Protect critical machine private keys in hardware | Back host registry/mTLS daemon identity keys with TPM 2.0 or HSM hardware binding. |
| [`LOG-INTEGRITY-002`](../13-logging-monitoring/log-integrity.md) | 13 · `LOG-INTEGRITY` | Apply cryptographic log chaining and hash signing | Sign forwarded Docker daemon, `auditd` and Falco streams to preserve container event integrity. |
| [`IR-FORENSICS-006`](../15-incident-response/digital-forensics.md) | 15 · `IR-FORENSICS` | Reconstruct cross-artifact forensic timelines | Correlate overlayfs diffs, eBPF syscall alerts, `dockerd` API calls and host network flows. |

## Implementation notes

### Docker and Linux firewall interaction (`LNX-FW-001`, `CTR-NETWORK-001`)

Docker inserts its own `iptables`/`nftables` NAT and `DOCKER` forwarding chains directly,
which bypass standard host `INPUT` rules for published container ports (`-p`). Enforce
`LNX-FW-001` in the `DOCKER-USER` chain, bind published ports explicitly to `127.0.0.1` or
internal interfaces rather than `0.0.0.0`, and disable default bridge `icc` (`CTR-NETWORK-001`).

### Daemon access equals root (`CTR-DOCKER-001`, `CTR-DOCKER-007`, `CTR-RUNTIME-006`)

Any user or container granted access to `/var/run/docker.sock` can mount `/` from the host
and escalate to root immediately. Lock down socket permissions (`CTR-DOCKER-001`,
`CTR-DOCKER-006`), prohibit mounting the Docker socket into workload containers
(`CTR-RUNTIME-006`), and enable `userns-remap` (`CTR-DOCKER-007`) or rootless mode
(`CTR-DOCKER-002`) for defence in depth.

### Layered runtime containment (`CTR-ISOLATION-006`, `CTR-RUNTIME-004`, `LNX-HARDEN-004`, `CTR-THREAT-001`)

Seccomp syscall filtering (`CTR-RUNTIME-004`), dropped capabilities (`CTR-ISOLATION-006`),
`no-new-privileges` (`CTR-ISOLATION-007`) and host MAC profiles (`LNX-HARDEN-004`) block
known escape primitives, while eBPF runtime sensors (`CTR-THREAT-001`) detect anomalous
shell spawns or namespace probes in real time.

## Important dependencies

- **Depends on:** `LNX-HARDEN-004` — host SELinux or AppArmor must be enabled and in
  enforcing mode before Docker containers rely on `label=` or `apparmor=` confinement
  profiles.
- **Depends on:** `CTR-DOCKER-001` and `CTR-DOCKER-006` — securing `daemon.json` and the
  daemon socket must precede container policy enforcement, because unauthenticated socket
  access allows overriding `--cap-drop`, `--security-opt` and logging flags.
- **Apply in order:** `LNX-KERNEL-001` → `LNX-HARDEN-004` → `LNX-FW-001` → `CTR-DOCKER-001`
  → `CTR-DOCKER-007` → `CTR-NETWORK-001` → `CTR-THREAT-001`. Host kernel, MAC, firewall
  and user-namespace configuration must be established before deploying production images.
- **Operational interplay:** `CTR-DOCKER-007` (`userns-remap`) and `CTR-DOCKER-002`
  (rootless mode) alter bind-mount UID ownership on host volumes and affect privileged
  port binding; validate volume permissions and eBPF sensor privileges (`CTR-THREAT-001`)
  together before enabling either mode in production.

## Control references

- [`LNX-HARDEN`](../03-server-os-security/linux-server-hardening.md) — Linux MAC
  enforcement.
- [`LNX-KERNEL`](../03-server-os-security/linux-kernel-security.md) — kernel module
  restrictions.
- [`LNX-FW`](../03-server-os-security/linux-firewall-security.md) — default-deny host
  firewall and `DOCKER-USER` filtering.
- [`CTR-DOCKER`](../08-container-orchestration-security/docker-security.md) — Docker
  daemon socket, rootless mode, logging, permissions and `userns-remap`.
- [`CTR-IMAGE`](../08-container-orchestration-security/container-image-security.md) —
  non-root users, secret hygiene and minimal image cleanup.
- [`CTR-ISOLATION`](../08-container-orchestration-security/container-isolation.md) —
  cgroups limits, capability dropping and `no-new-privileges`.
- [`CTR-NETWORK`](../08-container-orchestration-security/container-network-security.md) —
  bridge `icc` disabling and spoofing prevention.
- [`CTR-RUNTIME`](../08-container-orchestration-security/container-runtime-security.md) —
  seccomp profiles, privileged prohibition and gVisor/Kata sandboxing.
- [`CTR-SIGNING`](../08-container-orchestration-security/image-signing-verification.md) —
  keyless OIDC image signing.
- [`CTR-VULN`](../08-container-orchestration-security/container-vulnerability-management.md) —
  automated upstream base-image rebuilds.
- [`CTR-THREAT`](../08-container-orchestration-security/runtime-threat-detection.md) —
  eBPF runtime threat detection.
- [`DEV-SUPPLY`](../09-devsecops-security/software-supply-chain-security.md) — hermetic
  build verification.
- [`IAM-MACHINE`](../10-identity-access-security/machine-identities.md) — hardware-backed
  machine private keys.
- [`CRY-SECRETS`](../12-cryptography-secrets/secrets-management.md) — runtime secret
  injection minimisation.
- [`LOG-INTEGRITY`](../13-logging-monitoring/log-integrity.md) — cryptographic log
  chaining.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) — containment
  blast-radius guardrails.
- [`IR-FORENSICS`](../15-incident-response/digital-forensics.md) — cross-artifact
  forensic timeline reconstruction.

## Sources

- NIST SP 800-190, Application Container Security Guide —
  <https://csrc.nist.gov/pubs/sp/800/190/final>
- Docker Documentation —
  <https://docs.docker.com/>
- Falco Documentation —
  <https://falco.org/docs/>
- Sigstore Documentation —
  <https://docs.sigstore.dev/>
- SLSA Specification v1.0 —
  <https://slsa.dev/spec/v1.0/>
- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>
- CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
