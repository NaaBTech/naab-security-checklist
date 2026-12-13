---
title: 08 Container and Orchestration Security
---

# 08 · Container & Orchestration Security

**Status:** Draft

## Scope

This domain covers the security of containerised workloads: the Docker engine and its
configuration, how images are built and trusted, the runtime isolation boundary, container
networking, the Kubernetes control plane and its workload configuration, cluster RBAC,
network policy, secret handling, admission control, registry security, image signing and
verification, vulnerability scanning, resource isolation and the container supply chain.

Container and orchestration security is a distinct discipline because the trust model
differs from a virtual machine. A container shares the host kernel. A container image is
executed wherever it is pulled, so the image itself is the supply-chain artefact rather than
the host. And orchestration platforms create a control plane that is itself a high-value
target and a place where a single misconfiguration can expose the whole cluster.

This domain does **not** cover the general cloud constructs the platform runs inside, which
are [07 · Cloud Security](../07-cloud-security/index.md), nor the software supply chain
process that produces the images, which is
[09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Docker Security | CTR-DOCKER | Draft | Authoring Complete | 7 | [View](docker-security.md) |
| Container Image Security | CTR-IMAGE | Draft | Authoring Complete | 7 | [View](container-image-security.md) |
| Container Runtime Security | CTR-RUNTIME | Draft | Authoring Complete | 7 | [View](container-runtime-security.md) |
| Container Isolation | CTR-ISOLATION | Draft | Authoring Complete | 7 | [View](container-isolation.md) |
| Container Network Security | CTR-NETWORK | Draft | Authoring Complete | 7 | [View](container-network-security.md) |
| Container Registry Security | CTR-REGISTRY | Draft | Authoring Complete | 7 | [View](container-registry-security.md) |
| Image Signing and Verification | CTR-SIGNING | Draft | Authoring Complete | 7 | [View](image-signing-verification.md) |
| Container Vulnerability Management | CTR-VULN | Draft | Authoring Complete | 7 | [View](container-vulnerability-management.md) |
| Container Supply Chain Security | CTR-SUPPLY | Draft | Authoring Complete | 7 | [View](container-supply-chain-security.md) |
| Kubernetes Security | CTR-K8S | Draft | Authoring Complete | 7 | [View](kubernetes-security.md) |
| Kubernetes RBAC | CTR-RBAC | Draft | Authoring Complete | 7 | [View](kubernetes-rbac.md) |
| Kubernetes Network Policies | CTR-NETPOL | Draft | Authoring Complete | 7 | [View](kubernetes-network-policies.md) |
| Kubernetes Pod Security Standards | CTR-PSS | Draft | Authoring Complete | 7 | [View](kubernetes-pod-security-standards.md) |
| Kubernetes Secrets | CTR-SECRETS | Draft | Authoring Complete | 7 | [View](kubernetes-secrets.md) |
| Admission Control | CTR-ADMISSION | Draft | Authoring Complete | 7 | [View](admission-control.md) |
| Kubernetes Audit Logging | CTR-AUDIT | Draft | Authoring Complete | 7 | [View](kubernetes-audit-logging.md) |
| Runtime Threat Detection | CTR-THREAT | Draft | Authoring Complete | 7 | [View](runtime-threat-detection.md) |
| **Total** | | | | **119** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 17 security documents · 119 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 104 · `Recommended`: 15 · `Advanced`: 0 |
| **Verification types** | `Automated`: 113 · `Hybrid`: 0 · `Manual`: 6 |
| **Related environment profiles** | [`kubernetes-cluster.md`](../profiles/kubernetes-cluster.md), [`docker-host.md`](../profiles/docker-host.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-190 | — | Application Container Security Guide — the primary container baseline. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | CM, SA, AC, SC and SI families as applied to container platforms. |
| NIST SP 800-218 | SSDF v1.1 | Secure software development practices and build-pipeline integrity. |
| CIS Controls | v8.1 | Application and system software controls, and software supply chain safeguards. |
| CIS Docker Benchmark / Kubernetes Benchmark | per version | Configuration baselines — referenced as **alignment** only. |
| Docker documentation | current | Engine configuration reference, and Docker Hardened Images where applicable. |
| Kubernetes documentation | current | Feature-specific guidance cited with the version of the referenced feature. |
| SLSA | current | Build provenance and artifact integrity model for the supply chain checklist. |

## Development Notes

- **Runtime and orchestrator are separated.** Docker runtime isolation
  (`CTR-ISOLATION`, `CTR-RUNTIME`) and Kubernetes policy (`CTR-RBAC`, `CTR-NETPOL`,
  `CTR-ADMISSION`) are assessed against different threats and use different primitives. A
  cluster-level network policy does nothing for a container on a standalone Docker host.
- **Privilege and capability are separated.** Running as root *inside* a container, running
  with `privileged: true`, and running with host namespaces are three distinct
  requirements with distinct remediations.
- **Admission control is where prevention happens.** The `CTR-ADMISSION` checklist covers
  policy engines and the failure mode that matters most in practice — an admission webhook
  that fails open and silently allows everything.
- **Supply chain is traced end to end.** The `CTR-SUPPLY` checklist follows the artefact
  from source commit through build, registry, signing and deployment, and states which link
  in that chain each control protects.

## Related Domains

- [07 · Cloud Security](../07-cloud-security/index.md) — the cloud environment hosting the
  cluster.
- [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md) —
  CI/CD pipeline security and image provenance.
- [03 · Server & OS Security](../03-server-os-security/index.md) — the container hosts.
- [06 · Database Security](../06-database-security/index.md) — persistent storage and
  database operator credentials used by workloads.
