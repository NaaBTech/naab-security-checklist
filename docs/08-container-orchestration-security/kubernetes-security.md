# Kubernetes Security Checklist

## Metadata

- **Checklist ID:** CTR-K8S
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

Kubernetes is the leading open-source container orchestration platform, coordinating compute, networking,
and storage resources across distributed clusters. Because Kubernetes controls the execution of all
containerised applications, the cluster control plane and its constituent components represent high-value
targets for threat actors. Compromise of the Kubernetes API server, the etcd datastore, or node kubelet
agents grants adversaries full control over all hosted tenant workloads and persistent volumes.

Securing a Kubernetes environment requires a layered defensive posture addressing the API server, etcd,
kubelet daemons, node operating systems, and inter-component communication channels. Furthermore, in managed
Kubernetes offerings (including AWS EKS, Microsoft Azure AKS, and Google Kubernetes Engine GKE), organizations
must navigate a shared responsibility boundary distinguishing cloud-provider-managed control plane
primitives from customer-managed node configurations, network policies, and admission controls.

This checklist establishes foundational requirements for Kubernetes cluster infrastructure security.
Assessment procedures verify that API server access is restricted to private endpoints or authorized CIDRs,
kubelet authentication rejects anonymous requests, etcd enforces mutual TLS, worker node operating systems
are hardened, the NodeRestriction admission plugin limits node privilege escalation, and managed cluster
responsibilities are audited.

## 2. Scope

**In scope**

- Kubernetes API Server Network Access Restriction and Private Endpoint Isolation (`CTR-K8S-001`)
- Kubelet API Authentication and Authorization Hardening (`CTR-K8S-002`)
- etcd Datastore Cryptographic Protection and Mutual TLS Authentication (`CTR-K8S-003`)
- Kubernetes Node Operating System Hardening and Kernel Parameter Configuration (`CTR-K8S-004`)
- Node Authorization and NodeRestriction Admission Plugin Enforcement (`CTR-K8S-005`)
- Managed Kubernetes Shared Responsibility Boundary Definition (EKS, AKS, GKE) (`CTR-K8S-006`)
- Control Plane Component Communication Encryption and Token Isolation (`CTR-K8S-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All self-hosted and managed Kubernetes clusters (EKS, AKS, GKE).
- All Kubernetes worker nodes across self-hosted and customer-managed node pools.
- All Kubernetes control planes across self-hosted and cloud-managed environments.
- All Kubernetes worker node operating systems.
- All Kubernetes API server configurations across self-hosted and managed clusters.
- All organizations utilizing managed Kubernetes platforms.
- All Kubernetes control planes and cluster PKI deployments.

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

### CTR-K8S-001 Kubernetes API Server Network Access Restriction and Private Endpoint Isolation

- **Requirement:** Kubernetes API server endpoints (port 6443) MUST be restricted to authorized administrative source IP CIDR
  ranges or configured exclusively through private network endpoints (such as AWS EKS private endpoint access, Azure AKS private
  cluster mode, or GKE private cluster architecture). Public, unrestricted internet access to the cluster API server endpoint MUST
  be disabled.
- **Security Objective:** Prevent remote exploitation, brute-force credential attacks, and unauthorized probing of the Kubernetes
  control plane from the public internet.
- **Risk:** Exposing the API server publicly to 0.0.0.0/0 invites credential stuffing, distributed denial-of-service, and remote
  exploitation of unpatched API server vulnerabilities.
- **Applicability:** All self-hosted and managed Kubernetes clusters (EKS, AKS, GKE).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. For managed cloud clusters, query the API server endpoint exposure configuration:
     `aws eks describe-cluster --name <cluster-name> --query 'cluster.resourcesVpcConfig.endpointPublicAccess'`
  2. In Azure AKS, verify private cluster enablement or authorized IP ranges:
     `az aks show --resource-group <rg> --name <cluster-name> --query 'apiServerAccessProfile'`
  3. In self-hosted clusters, inspect API server firewall rules and load balancer listener CIDRs to verify that port 6443 is
     blocked from external networks.
- **Expected Result:** API server public endpoint access is disabled, or restricted strictly to authorized corporate CIDR blocks;
  unauthorized external connections are dropped.
- **Evidence:** Cloud CLI cluster endpoint configuration outputs and firewall rule dump manifests.
- **Remediation:** Disable public API server endpoint access in cluster settings (e.g. set endpointPublicAccess to false in EKS,
  or enable private cluster mode in AKS/GKE). Connect via corporate VPN or bastion host.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-K8S-002 Kubelet API Authentication and Authorization Hardening

- **Requirement:** Kubelet daemon endpoints (port 10250) on all worker nodes MUST enforce authentication by setting '--anonymous-
  auth=false' and MUST enforce authorization by setting '--authorization-mode=Webhook'. The read-only kubelet port (port 10255)
  MUST be disabled ('--read-only-port=0') across all cluster nodes.
- **Security Objective:** Prevent unauthenticated or unprivileged access to node-level execution commands and container logs via
  the kubelet API.
- **Risk:** If anonymous authentication is enabled or authorization defaults to AlwaysAllow, an attacker on the node network can
  execute commands inside arbitrary containers via the kubelet API without traversing API server RBAC controls.
- **Applicability:** All Kubernetes worker nodes across self-hosted and customer-managed node pools.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active kubelet configuration on worker nodes or via the kubelet configuration API:
     `kubectl get --raw /api/v1/nodes/<node-name>/proxy/configz | jq '{anonymous: .authentication.anonymous.enabled, authz:
     .authorization.mode, readOnlyPort: .readOnlyPort}'`
  2. Verify that authentication.anonymous.enabled evaluates to false.
  3. Verify that authorization.mode is set to Webhook.
  4. Verify that readOnlyPort evaluates to 0.
- **Expected Result:** Kubelet configuration confirms anonymous authentication is false, authorization mode is Webhook, and read-
  only port is 0.
- **Evidence:** JSON configuration extract from kubelet configz API endpoint for cluster worker nodes.
- **Remediation:** Update /var/lib/kubelet/config.yaml or the node pool kubelet configuration to set
  'authentication.anonymous.enabled: false', 'authorization.mode: Webhook', and 'readOnlyPort: 0'. Restart the kubelet service.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, IA-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-K8S-003 etcd Datastore Cryptographic Protection and Mutual TLS Authentication

- **Requirement:** The etcd cluster datastore MUST enforce mutual TLS (mTLS) for all client-to-server and peer-to-peer
  communications with dedicated certificate authorities. In self-hosted architectures, etcd endpoints MUST bind to localhost or
  private cluster interfaces and remain strictly inaccessible from worker nodes. In managed architectures, customer-managed KMS
  keys MUST be configured to encrypt etcd secrets.
- **Security Objective:** Protect cluster configuration state, secrets, and metadata stored within etcd against tampering and
  unauthorized extraction.
- **Risk:** If etcd communication is unencrypted or lacks mutual authentication, an attacker with network access can query or
  overwrite the entire cluster state, creating rogue administrative users or extracting raw cryptographic secrets.
- **Applicability:** All Kubernetes control planes across self-hosted and cloud-managed environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. For self-hosted clusters, inspect etcd process execution parameters in /etc/kubernetes/manifests/etcd.yaml:
     `grep -E '(--client-cert-auth|--cert-file|--key-file|--trusted-ca-file)' /etc/kubernetes/manifests/etcd.yaml`
  2. Verify that '--client-cert-auth=true' and '--peer-client-cert-auth=true' are explicitly configured.
  3. For managed clusters (EKS, AKS, GKE), verify that customer-managed envelope encryption using cloud KMS is enabled for
     Kubernetes secrets in etcd:
     `aws eks describe-cluster --name <cluster-name> --query 'cluster.encryptionConfig'`
- **Expected Result:** Self-hosted etcd enforces mTLS with client certificate authentication; managed clusters confirm active
  envelope encryption using customer KMS keys.
- **Evidence:** YAML manifest extract from etcd static pod definition or cloud CLI encryption configuration output.
- **Remediation:** Enable '--client-cert-auth=true' and provide dedicated TLS certificate paths in etcd manifests. In managed
  clusters, enable envelope encryption with a customer-managed KMS key upon cluster creation.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SC-8, SC-13, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-K8S-004 Kubernetes Node Operating System Hardening and Kernel Parameter Configuration

- **Requirement:** Kubernetes worker node operating systems MUST be hardened according to the CIS Linux Benchmark. Nodes MUST
  utilize container-optimized operating system distributions (such as Bottlerocket, Talos, or CoreOS), disable unneeded network
  services and daemons, enforce kernel security flags (including vm.max_map_count, fs.protected_symlinks=1, and rp_filter=1), and
  maintain immutable root filesystems.
- **Security Objective:** Minimize the host attack surface and eliminate local privilege escalation paths available to container
  escape attacks.
- **Risk:** A generic, unhardened host operating system contains extraneous utilities, compilers, and insecure default kernel
  parameters that simplify lateral movement and host takeover following a container breakout.
- **Applicability:** All Kubernetes worker node operating systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query worker node operating system images across the cluster:
     `kubectl get nodes -o custom-columns=NAME:.metadata.name,OS-
     IMAGE:.status.nodeInfo.osImage,KERNEL:.status.nodeInfo.kernelVersion`
  2. Inspect critical kernel parameters on representative worker nodes:
     `sysctl fs.protected_symlinks fs.protected_hardlinks net.ipv4.conf.all.rp_filter`
  3. Verify that security-focused kernel parameters evaluate to 1.
  4. Confirm that unneeded services (such as telnet, rsh, or legacy rpcbind) are inactive.
- **Expected Result:** Nodes run approved container-optimized OS images; kernel protection parameters evaluate to 1; unneeded host
  services are absent.
- **Evidence:** Kubectl node info output and sysctl verification command transcripts from cluster worker nodes.
- **Remediation:** Deploy nodes using hardened container-optimized operating systems (e.g. AWS Bottlerocket or Azure Linux). Apply
  CIS kernel hardening profiles via node initialization scripts (cloud-init or daemonsets).
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-6, CM-7, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-K8S-005 Node Authorization and NodeRestriction Admission Plugin Enforcement

- **Requirement:** Kubernetes API servers MUST enable the 'NodeRestriction' admission plugin and enforce 'Node' authorization
  mode. The NodeRestriction plugin MUST restrict kubelet permissions to modify only their own Node and Pod status objects,
  strictly preventing a compromised node from altering cluster-wide labels, taints, or pods residing on other nodes.
- **Security Objective:** Contain the blast radius of a compromised worker node, preventing it from masquerading as other nodes or
  escalating cluster-wide privileges.
- **Risk:** Without NodeRestriction, a compromised kubelet credential can modify labels on other nodes, add taints, or manipulate
  pod scheduling to force sensitive workloads onto the compromised host.
- **Applicability:** All Kubernetes API server configurations across self-hosted and managed clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In self-hosted clusters, inspect API server admission plugin parameters in /etc/kubernetes/manifests/kube-apiserver.yaml:
     `grep -E '(--enable-admission-plugins|--authorization-mode)' /etc/kubernetes/manifests/kube-apiserver.yaml`
  2. Verify that '--enable-admission-plugins' includes 'NodeRestriction'.
  3. Verify that '--authorization-mode' includes 'Node,RBAC'.
  4. In managed clusters, verify through provider documentation and API checks that NodeRestriction is enforced by default.
- **Expected Result:** API server configuration confirms 'NodeRestriction' is in the admission plugin list and 'Node'
  authorization mode is active.
- **Evidence:** API server manifest inspection transcript or cloud provider control plane configuration compliance verification
  report.
- **Remediation:** Add 'NodeRestriction' to the '--enable-admission-plugins' argument and include 'Node' in '--authorization-mode'
  within the API server static pod manifest. Restart the API server.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, AC-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-K8S-006 Managed Kubernetes Shared Responsibility Boundary Definition (EKS, AKS, GKE)

- **Requirement:** Organizations deploying managed Kubernetes services (AWS EKS, Azure AKS, Google GKE) MUST formally document and
  audit customer-managed security responsibilities (including node operating system patching, cluster network policies, workload
  admission standards, and KMS secret encryption) versus cloud provider responsibilities (control plane availability, master
  component patching, and underlying hypervisor isolation).
- **Security Objective:** Ensure complete operational coverage of security controls by clarifying ownership boundaries between the
  cloud provider and the tenant.
- **Risk:** Assuming the cloud provider handles all cluster security leads to unmanaged vulnerabilities, such as unpatched worker
  nodes, missing network policies, and unencrypted secrets in etcd.
- **Applicability:** All organizations utilizing managed Kubernetes platforms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the organizational Kubernetes shared responsibility matrix to verify explicit division between provider-managed and
     customer-managed responsibilities.
  2. Audit active node pool configurations to confirm customer-managed patching workflows are active:
     `aws eks describe-nodegroup --cluster-name <cluster-name> --nodegroup-name <ng-name> --query 'nodegroup.releaseVersion'`
  3. Verify that customer-managed security controls (network policies, admission controllers, and audit logging) are implemented
     across the managed cluster.
- **Expected Result:** A formal shared responsibility document exists; customer-managed components are actively patched and
  audited in alignment with provider guidelines.
- **Evidence:** Shared responsibility matrix document and cluster node pool configuration audit reports.
- **Remediation:** Draft and maintain an explicit Kubernetes shared responsibility matrix. Automate node group rolling updates to
  maintain alignment with current patched provider AMI/VHD releases.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-2, SA-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-K8S-007 Control Plane Component Communication Encryption and Token Isolation

- **Requirement:** All inter-component control plane communications (between API server, kube-controller-manager, kube-scheduler,
  and kubelet) MUST enforce TLS 1.3 or TLS 1.2 with mutual certificate verification. Service account signing private keys ('--
  service-account-key-file') MUST be strictly segregated from the cluster root CA private key, and service account tokens MUST be
  bounded by time and audience.
- **Security Objective:** Protect internal control plane control messages against interception and prevent forged service account
  tokens from compromising the cluster.
- **Risk:** Using the cluster root CA key to sign service account tokens allows anyone with token signing access to forge
  arbitrary certificates, compromising the entire cluster PKI infrastructure.
- **Applicability:** All Kubernetes control planes and cluster PKI deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API server service account signing key parameters in /etc/kubernetes/manifests/kube-apiserver.yaml:
     `grep -E '(--service-account-key-file|--service-account-signing-key-file)' /etc/kubernetes/manifests/kube-apiserver.yaml`
  2. Verify that the service account signing key path differs from the cluster CA key path ('--tls-private-key-file' and '--
     client-ca-file'):
     `grep -E '(--tls-private-key-file|--client-ca-file)' /etc/kubernetes/manifests/kube-apiserver.yaml`
  3. Verify that BoundServiceAccountTokenVolume feature is active, issuing short-lived audience-bound tokens to pods.
- **Expected Result:** Service account signing keys are cryptographically distinct from cluster CA keys; control plane component
  communication enforces mutual TLS with strong cipher suites.
- **Evidence:** API server manifest excerpts and PKI certificate inspection logs.
- **Remediation:** Generate dedicated, distinct private keys for service account token signing (e.g. sa.key and sa.pub). Ensure
  kube-apiserver uses distinct flags for CA and service account signing.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SC-8, SC-12, SC-13 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-K8S-001 | Kubernetes API Server Network Access Restriction and Private Endpoint Isolation | Required | NOT-TESTED | | | | |
| CTR-K8S-002 | Kubelet API Authentication and Authorization Hardening | Required | NOT-TESTED | | | | |
| CTR-K8S-003 | etcd Datastore Cryptographic Protection and Mutual TLS Authentication | Required | NOT-TESTED | | | | |
| CTR-K8S-004 | Kubernetes Node Operating System Hardening and Kernel Parameter Configuration | Required | NOT-TESTED | | | | |
| CTR-K8S-005 | Node Authorization and NodeRestriction Admission Plugin Enforcement | Required | NOT-TESTED | | | | |
| CTR-K8S-006 | Managed Kubernetes Shared Responsibility Boundary Definition (EKS, AKS, GKE) | Required | NOT-TESTED | | | | |
| CTR-K8S-007 | Control Plane Component Communication Encryption and Token Isolation | Required | NOT-TESTED | | | | |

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

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
