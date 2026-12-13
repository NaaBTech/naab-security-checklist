# Kubernetes Cluster — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to managed and self-managed Kubernetes clusters (control plane nodes,
etcd, kubelet worker nodes, CNI networking, admission controllers, workload
identities, and cluster-level runtime detection) running containerized
workloads.

This profile does **not** cover:

- Application-layer logic inside containers, covered by
  [Internet-Facing Web Application](internet-facing-web-application.md) and
  [Public API Service](public-api-service.md).
- Upstream Git repositories and CI build runners that produce container images,
  covered by [CI/CD Environment](cicd-environment.md).
- Underlying cloud provider account landing zones and IAM organization policies,
  covered by [07 · Cloud Security](../07-cloud-security/index.md).
- Host OS kernel hardening outside container-node specifics, covered by
  [03 · Server & OS Security](../03-server-os-security/index.md).
- Physical server room and hardware rack protections for self-hosted bare-metal
  nodes in [19 · Physical Security](../19-physical-security/index.md) (planned)
  and enterprise governance in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)
  (planned), whose controls are not yet authored.

The authoritative requirement, verification procedure, evidence, and remediation
for each control live in its defining checklist. **This profile never restates
control text.** It maps which controls secure a Kubernetes cluster across
control plane, admission, network policy, secrets, identity, and runtime layers.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md) | Authored | Control plane, RBAC, Pod Security Admission, NetworkPolicies, admission webhooks, image signing, secrets, audit, and runtime (`CTR-*`). |
| [02 · Network Security](../02-network-security/index.md) | Authored | Workload micro-segmentation and zero-trust verification (`NET-ZTNA`). |
| [10 · Identity & Access Management](../10-identity-access-security/index.md) | Authored | Workload identity federation, node attestation, and hardware-backed machine keys (`IAM-MACHINE`). |
| [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) | Authored | Continuous health testing of cryptographic RNG modules (`CRY-RANDOM`). |
| [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Authored | Collector buffering and outage spool resilience for cluster telemetry (`LOG-CENTRAL`). |
| [15 · Incident Response](../15-incident-response/index.md) | Authored | Automated containment playbooks and canary recovery validation (`IR-CONTAINMENT`, `IR-RECOVERY`). |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Planned | Cluster risk governance, compliance mapping, and exception workflows (controls not yet authored). |
| [19 · Physical Security](../19-physical-security/index.md) | Planned | Physical datacenter and hardware controls for on-premises cluster nodes (controls not yet authored). |

## Required baseline controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`CTR-K8S-001`](../08-container-orchestration-security/kubernetes-security.md) | Isolate Kubernetes API server network access | Bind the API server to private endpoints or strict CIDR allowlists; never expose anonymously. |
| [`CTR-K8S-002`](../08-container-orchestration-security/kubernetes-security.md) | Harden kubelet authentication and authorization | Disable anonymous kubelet access and enforce webhook authorization mode. |
| [`CTR-K8S-003`](../08-container-orchestration-security/kubernetes-security.md) | Protect etcd with mutual TLS authentication | Require client-cert mTLS for etcd peers and API server connections on isolated subnets. |
| [`CTR-K8S-005`](../08-container-orchestration-security/kubernetes-security.md) | Enforce `Node` authorizer and `NodeRestriction` | Prevent compromised worker kubelets from modifying objects outside their own scheduled pods. |
| [`CTR-RBAC-001`](../08-container-orchestration-security/kubernetes-rbac.md) | Enforce least-privilege RBAC without wildcards | Prohibit `*` verbs/resources in cluster roles and bind least-privilege namespaces only. |
| [`CTR-RBAC-004`](../08-container-orchestration-security/kubernetes-rbac.md) | Disable default service account token auto-mounting | Set `automountServiceAccountToken: false` on default ServiceAccounts and non-API pods. |
| [`CTR-PSS-001`](../08-container-orchestration-security/kubernetes-pod-security-standards.md) | Enforce `restricted` Pod Security Standard by default | Require non-root execution, dropped capabilities, and seccomp profiles in app namespaces. |
| [`CTR-NETPOL-002`](../08-container-orchestration-security/kubernetes-network-policies.md) | Enforce default-deny ingress NetworkPolicies | Deny pod-to-pod ingress by default per namespace and allow only explicit service ports. |
| [`CTR-NETPOL-003`](../08-container-orchestration-security/kubernetes-network-policies.md) | Enforce default-deny egress NetworkPolicies | Restrict pod egress to cluster DNS, required services, and approved external CIDRs. |
| [`CTR-ADMISSION-002`](../08-container-orchestration-security/admission-control.md) | Enforce fail-closed admission policies and webhooks | Configure `failurePolicy: Fail` for security-critical policy engines and admission webhooks. |
| [`CTR-SIGNING-002`](../08-container-orchestration-security/image-signing-verification.md) | Verify container image signatures at admission | Reject unsigned or unverified-digest container images before pod scheduling. |
| [`CTR-SECRETS-001`](../08-container-orchestration-security/kubernetes-secrets.md) | Encrypt etcd Secrets at rest with KMS keys | Configure Kubernetes `EncryptionConfiguration` using an external KMS provider. |
| [`CTR-AUDIT-001`](../08-container-orchestration-security/kubernetes-audit-logging.md) | Enable API server audit logging with an AuditPolicy | Capture authentication, RBAC changes, exec/attach, and Secret reads centrally. |
| [`CTR-THREAT-001`](../08-container-orchestration-security/runtime-threat-detection.md) | Deploy kernel-level runtime threat detection | Run eBPF/syscall sensors (such as Falco or Tetragon) across every cluster worker node. |
| [`IAM-MACHINE-001`](../10-identity-access-security/machine-identities.md) | Federate workload identities without static secrets | Exchange projected Kubernetes ServiceAccount tokens via OIDC for cloud/vault access. |
| [`NET-ZTNA-006`](../02-network-security/zero-trust-network-architecture.md) | Apply and verify workload micro-segmentation | Pair NetworkPolicies with service mesh mTLS where cross-service identity verification is needed. |

## Recommended additional controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`CTR-RUNTIME-001`](../08-container-orchestration-security/container-runtime-security.md) | Sandbox untrusted workloads with gVisor or Kata | Isolate multi-tenant or internet-exposed parser pods using a microVM or user-space kernel. |
| [`CTR-PSS-007`](../08-container-orchestration-security/kubernetes-pod-security-standards.md) | Pin Pod Security Admission versions and audit modes | Test `restricted` enforcement with `audit` and `warn` labels before blocking rollouts. |
| [`CTR-RBAC-007`](../08-container-orchestration-security/kubernetes-rbac.md) | Audit RBAC permissions and stale bindings periodically | Review `cluster-admin` bindings and unused ServiceAccounts on an automated schedule. |
| [`CTR-NETPOL-007`](../08-container-orchestration-security/kubernetes-network-policies.md) | Continuously validate NetworkPolicy enforcement | Run automated connectivity probes verifying that blocked cross-namespace paths fail. |
| [`CTR-SECRETS-005`](../08-container-orchestration-security/kubernetes-secrets.md) | Mark static configuration Secrets as immutable | Use `immutable: true` where possible to reduce API server watch load and silent edits. |
| [`CTR-THREAT-006`](../08-container-orchestration-security/runtime-threat-detection.md) | Automate real-time incident workload isolation | Taint, cordon, or quarantine pods triggering high-confidence container escape alerts. |
| [`IAM-MACHINE-004`](../10-identity-access-security/machine-identities.md) | Enforce platform attestation for node identities | Bind worker node certificates and join tokens to cloud instance or TPM attestation. |
| [`LOG-CENTRAL-004`](../13-logging-monitoring/centralized-logging.md) | Buffer log agents across collector/network outages | Configure persistent DaemonSet spooling so pod crashes do not lose forensic logs. |

## Advanced controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`IAM-MACHINE-006`](../10-identity-access-security/machine-identities.md) | Protect critical machine keys in hardware modules | Back cluster CA, signing, and service-mesh root keys with HSM or cloud KMS hardware keys. |
| [`CRY-RANDOM-006`](../12-cryptography-secrets/secure-random-number-generation.md) | Run continuous health testing on cryptographic RNGs | Verify FIPS/SP 800-90B entropy readiness on host nodes before TLS and key generation. |
| [`IR-CONTAINMENT-006`](../15-incident-response/incident-containment.md) | Automate SOAR containment with human approval gates | Orchestrate pod network quarantine and token revocation while preserving live pod memory. |
| [`IR-RECOVERY-006`](../15-incident-response/incident-recovery.md) | Validate recovery with automated canary health gates | Require image signature, PSS, and telemetry verification before shifting traffic to rebuilt pods. |

## Implementation notes

### Control plane isolation before workload hardening

Workload controls such as `CTR-PSS-001` and `CTR-NETPOL-002` cannot compensate
for an exposed API server (`CTR-K8S-001`), unauthenticated kubelets
(`CTR-K8S-002`), or permissive `cluster-admin` RBAC (`CTR-RBAC-001`). Always
lock down API server network reachability, etcd mTLS (`CTR-K8S-003`), node
authorization (`CTR-K8S-005`), and KMS secret encryption (`CTR-SECRETS-001`)
before onboarding application teams.

### CNI capability and admission policy guardrails

Kubernetes `NetworkPolicy` objects (`CTR-NETPOL-002`, `CTR-NETPOL-003`) are
silently ignored if the cluster's CNI plugin does not implement policy
enforcement. Likewise, fail-closed admission webhooks (`CTR-ADMISSION-002`) can
deadlock control-plane upgrades if system namespaces are not carefully scoped
and paired with PodDisruptionBudgets and webhook timeouts.

### Ephemeral workloads and runtime telemetry

Because pods scale up and terminate rapidly, host-level eBPF runtime detection
(`CTR-THREAT-001`), API server audit logs (`CTR-AUDIT-001`), and buffered
off-node log shipping (`LOG-CENTRAL-004`) are essential so post-compromise
investigations survive pod deletion.

## Important dependencies

- **Depends on:** `CTR-K8S-001` and `CTR-RBAC-001` — namespace Pod Security
  Admission (`CTR-PSS-001`) and admission webhooks (`CTR-ADMISSION-002`) can
  be bypassed if unauthenticated callers reach the API server or hold wildcard
  cluster roles that modify namespace labels or webhook configurations.
- **Depends on:** `CTR-SECRETS-001` and `CTR-AUDIT-001` — storing Kubernetes
  Secrets securely requires KMS envelope encryption in etcd alongside API
  server audit logging so unauthorized Secret reads are detected immediately.
- **Apply in order:** `CTR-K8S-001` → `CTR-K8S-003` → `CTR-K8S-005` →
  `CTR-SECRETS-001` → `CTR-RBAC-001` → `CTR-PSS-001` → `CTR-ADMISSION-002` →
  `CTR-SIGNING-002`. Securing control plane infrastructure and RBAC before
  enabling fail-closed admission and signature gates prevents cluster lockouts
  and policy bypass.
- **Operational interplay:** `CTR-SIGNING-002`, `CTR-PSS-001`, and
  `CTR-THREAT-001` form a continuous defense chain: admission verifies signed
  provenance, Pod Security Admission restricts kernel attack surface at launch,
  and kernel runtime sensors detect anomalous execution inside running pods.

## Control references

- [`CTR-K8S`](../08-container-orchestration-security/kubernetes-security.md) —
  API server, kubelet, etcd, and node authorization controls.
- [`CTR-RBAC`](../08-container-orchestration-security/kubernetes-rbac.md) —
  least-privilege RBAC and ServiceAccount token controls.
- [`CTR-PSS`](../08-container-orchestration-security/kubernetes-pod-security-standards.md)
  — Pod Security Standards and admission enforcement.
- [`CTR-NETPOL`](../08-container-orchestration-security/kubernetes-network-policies.md)
  — default-deny ingress/egress and CNI policy validation.
- [`CTR-ADMISSION`](../08-container-orchestration-security/admission-control.md)
  — fail-closed admission policy engines and webhooks.
- [`CTR-SIGNING`](../08-container-orchestration-security/image-signing-verification.md)
  — container image signing and admission verification.
- [`CTR-SECRETS`](../08-container-orchestration-security/kubernetes-secrets.md)
  — etcd KMS encryption and Secret lifecycle.
- [`CTR-AUDIT`](../08-container-orchestration-security/kubernetes-audit-logging.md)
  — Kubernetes API server audit logging.
- [`CTR-THREAT`](../08-container-orchestration-security/runtime-threat-detection.md)
  — kernel-level runtime threat detection and isolation.
- [`CTR-RUNTIME`](../08-container-orchestration-security/container-runtime-security.md)
  — runtime sandboxing and OCI hardening.
- [`IAM-MACHINE`](../10-identity-access-security/machine-identities.md) —
  workload identity federation, node attestation, and HSM keys.
- [`NET-ZTNA`](../02-network-security/zero-trust-network-architecture.md) —
  workload micro-segmentation verification.
- [`CRY-RANDOM`](../12-cryptography-secrets/secure-random-number-generation.md)
  — CSPRNG continuous health testing.
- [`LOG-CENTRAL`](../13-logging-monitoring/centralized-logging.md) — log
  agent buffering and outage resilience.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) —
  automated SOAR containment playbooks.
- [`IR-RECOVERY`](../15-incident-response/incident-recovery.md) — automated
  recovery validation pipelines.

## Sources

- NIST SP 800-190, Application Container Security Guide —
  <https://csrc.nist.gov/pubs/sp/800/190/final>
- Kubernetes Documentation —
  <https://kubernetes.io/docs/home/>
- NIST SP 800-53 Rev. 5 (Release 5.2.0), Security and Privacy Controls —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-207, Zero Trust Architecture —
  <https://csrc.nist.gov/pubs/sp/800/207/final>
- Sigstore Documentation —
  <https://docs.sigstore.dev/>
- Falco Documentation —
  <https://falco.org/docs/>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
