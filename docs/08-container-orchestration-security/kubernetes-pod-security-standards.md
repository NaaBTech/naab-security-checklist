# Kubernetes Pod Security Standards Checklist

## Metadata

- **Checklist ID:** CTR-PSS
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

Kubernetes Pod Security Standards (PSS) define three distinct security profiles (Privileged, Baseline,
and Restricted) that govern the security configuration of pods running across cluster nodes. Enforced
natively through the built-in Pod Security Admission (PSA) controller introduced to replace deprecated
PodSecurityPolicies (PSP), Pod Security Standards prevent workloads from escaping container isolation
boundaries, accessing host namespaces, or modifying node kernel parameters.

The three PSS profiles provide clear separation of privilege boundaries:

- **Privileged:** Completely unconstrained; permits full host-level access, raw devices, and arbitrary capabilities.
  Restricted strictly to core cluster system daemons (such as CNI plugins and storage provisioners).
- **Baseline:** Blocks known privilege escalations with minimal friction for infrastructure workloads. Disallows
  privileged containers, host namespaces (hostPID, hostIPC, hostNetwork), hostPath volume mounts, and dangerous
  capabilities, but allows execution as root (UID 0), writable root filesystems, and default seccomp profiles.
- **Restricted:** Enforces defense-in-depth hardening for all application workloads. Mandates rootless execution
  (runAsNonRoot: true, runAsUser > 0), drops ALL Linux capabilities (permitting only NET_BIND_SERVICE), enforces
  read-only root filesystems, disallows privilege escalation, mandates RuntimeDefault or Localhost seccomp profiles,
  and restricts volume types strictly to emptyDir, configMap, secret, downwardAPI, PVC, projected, and CSI.

This checklist establishes mandatory controls for implementing Pod Security Standards across Kubernetes
namespaces. Assessment procedures verify that application namespaces enforce the Restricted profile,
system namespaces enforce at least Baseline, rootless container execution is required, Linux capabilities
are systematically dropped, host namespaces are isolated, root filesystems operate read-only, exemptions
are strictly scoped within PodSecurityConfiguration, and PSA version pinning maintains stability across upgrades.

## 2. Scope

**In scope**

- Default Enforcement of Restricted Pod Security Standard in Application Namespaces (`CTR-PSS-001`)
- Baseline Standard Enforcement and Scoped Admission Exemptions (`CTR-PSS-002`)
- Rootless Container Workload Execution Enforcement via PSA (`CTR-PSS-003`)
- Linux Capability Dropping and Privilege Escalation Disabling (`CTR-PSS-004`)
- Host Namespace Isolation (HostPID, HostIPC, HostNetwork) (`CTR-PSS-005`)
- Read-Only Root Filesystem Enforcement for Workload Containers (`CTR-PSS-006`)
- Pod Security Admission Version Pinning, Audit, and Warn Modes (`CTR-PSS-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All application, tenant, and non-infrastructure Kubernetes namespaces.
- All infrastructure, system, and monitoring namespaces.
- All application containers and pods.
- All application workloads across Kubernetes clusters.
- All application and tenant pod specifications.
- All application workloads in production Kubernetes clusters.
- All Kubernetes namespaces enforcing Pod Security Standards.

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

### CTR-PSS-001 Default Enforcement of Restricted Pod Security Standard in Application Namespaces

- **Requirement:** All application namespaces MUST enforce the 'Restricted' Pod Security Standard by applying the label 'pod-
  security.kubernetes.io/enforce: restricted' to the Namespace resource. Pods that fail to comply with Restricted security
  requirements MUST be rejected at admission by the built-in Pod Security Admission controller.
- **Security Objective:** Enforce the highest standard of pod hardening, ensuring workloads operate with hardened security
  contexts and minimal privileges.
- **Risk:** Without the Restricted standard, application pods can run as root, retain dangerous Linux capabilities, share host
  namespaces, and mount sensitive host filesystems, enabling container breakouts.
- **Applicability:** All application, tenant, and non-infrastructure Kubernetes namespaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all cluster namespaces for the presence and value of the Pod Security Admission enforce label:
     `kubectl get namespaces -o custom-columns=NAME:.metadata.name,ENFORCE:.metadata.labels.pod-security\.kubernetes\.io/enforce`
  2. Identify any application or tenant namespaces that lack the label or specify 'baseline' or 'privileged'.
  3. Verify that all application namespaces display 'restricted' under the ENFORCE column.
- **Expected Result:** All application namespaces have the label 'pod-security.kubernetes.io/enforce: restricted'; non-compliant
  pod manifests are rejected by the admission controller.
- **Evidence:** Namespace resource listings showing pod-security admission labels across all cluster namespaces.
- **Remediation:** Label application namespaces with the Restricted standard: 'kubectl label namespace <namespace-name> pod-
  security.kubernetes.io/enforce=restricted --overwrite'. Remediate workload security contexts to meet Restricted requirements.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, CM-6, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-PSS-002 Baseline Standard Enforcement and Scoped Admission Exemptions

- **Requirement:** Infrastructure and cluster management namespaces requiring low-level node access (such as ingress controllers,
  monitoring agents, or logging daemons) MUST enforce at minimum the 'Baseline' Pod Security Standard ('pod-
  security.kubernetes.io/enforce: baseline'). The 'Privileged' level MUST NOT be granted to any namespace without formal
  architectural exception approval. Cluster-level PodSecurityConfiguration exemptions (exemptions.usernames, exemptions.namespaces,
  exemptions.runtimeClasses) MUST be explicitly scoped, documented with justification, and subject to periodic re-certification.
- **Security Objective:** Prevent known privilege escalation paths for infrastructure components that cannot meet the full
  Restricted standard, while ensuring admission exemptions cannot be exploited as persistent cluster backdoors.
- **Risk:** Granting unconstrained 'privileged' access allows any pod deployed into the namespace to run with host-level root
  privileges, bypass cgroups, and access raw host storage devices. Unscoped cluster-level exemptions allow rogue users to deploy
  privileged containers bypassing PSA entirely.
- **Applicability:** All infrastructure, system, and monitoring namespaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect labels on infrastructure and monitoring namespaces (such as ingress-nginx, monitoring, logging):
     `kubectl get ns -l kubernetes.io/metadata.name=ingress-nginx -o yaml | grep 'pod-security.kubernetes.io'`
  2. Inspect the cluster-wide Pod Security admission configuration for exemptions. On self-managed clusters this is the
     file named by `--admission-control-config-file` on the kube-apiserver (the path is administrator-defined — do not assume
     a fixed location), for example `grep -A 10 'exemptions:' <admission-config-file>`. On managed clusters (EKS, GKE, AKS)
     the control-plane file is not directly readable; review the equivalent provider configuration and audit logs instead.
  3. Verify that exemptions do not use broad wildcards and that all listed usernames and namespaces are formally documented.
  4. Verify that any namespace using 'privileged' possesses documented architectural approval and compensating monitoring
     controls.
- **Expected Result:** Infrastructure namespaces enforce at least 'baseline'; cluster PodSecurityConfiguration exemptions are strictly
  scoped and documented; zero unapproved namespaces operate with 'privileged' enforcement.
- **Evidence:** Namespace manifest exports, admission configuration manifests, and architecture exception records for privileged system
  workloads.
- **Remediation:** Label infrastructure namespaces with the Baseline standard: 'kubectl label namespace <name> pod-
  security.kubernetes.io/enforce=baseline'. Restrict cluster-wide PodSecurityConfiguration exemptions strictly to essential system
  components. Restructure workloads to eliminate full privileged access requirements.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, CM-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-PSS-003 Rootless Container Workload Execution Enforcement via PSA

- **Requirement:** Workload pod specifications MUST enforce non-root execution by setting 'runAsNonRoot: true' in the pod or
  container securityContext, with explicit unprivileged user and group IDs ('runAsUser: > 0' and 'runAsGroup: > 0'). Container
  images MUST NOT execute as UID 0 (root), and admission policies MUST reject pods omitting non-root enforcement.
- **Security Objective:** Ensure that application processes run as unprivileged users inside the container, mitigating the impact
  of container escapes.
- **Risk:** Processes running as UID 0 inside a container possess root user privileges if a kernel flaw or mount escape allows the
  process to break out of the container namespace, immediately compromising the host.
- **Applicability:** All application containers and pods.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query running application pods across the cluster to verify securityContext non-root settings:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.securityContext.runAsNonRoot != true and
     (.spec.containers[].securityContext.runAsNonRoot != true)) | "\(.metadata.namespace)/\(.metadata.name)"'`
  2. Verify that application workloads explicitly specify 'runAsNonRoot: true' and non-zero 'runAsUser' values.
  3. Attempt to deploy a test pod configured with 'runAsUser: 0' into a Restricted namespace to confirm admission rejection.
- **Expected Result:** All application workloads configure runAsNonRoot: true; pods attempting to execute as UID 0 are rejected by
  the admission controller.
- **Evidence:** Kubectl JSON query output demonstrating runAsNonRoot compliance across all application pods.
- **Remediation:** Update deployment manifests to add 'securityContext: { runAsNonRoot: true, runAsUser: 10001, runAsGroup: 10001
  }' to pod and container specs. Ensure container images define an unprivileged USER instruction in Dockerfiles.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-6, CM-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-PSS-004 Linux Capability Dropping and Privilege Escalation Disabling

- **Requirement:** Container securityContext definitions MUST systematically drop all default Linux capabilities by specifying
  capabilities.drop containing ALL and MUST explicitly disable privilege escalation by setting
  'allowPrivilegeEscalation: false'. Workloads MUST NOT add capabilities beyond explicitly justified exceptions (such as
  NET_BIND_SERVICE).
- **Security Objective:** Strip unnecessary Linux kernel capabilities from containers and prevent setuid binaries from escalating
  process privileges.
- **Risk:** Retaining default capabilities (such as CAP_NET_RAW, CAP_CHOWN, or CAP_DAC_OVERRIDE) allows attackers to perform ARP
  spoofing, bypass file access restrictions, or escalate privileges within the container.
- **Applicability:** All application workloads across Kubernetes clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query application pods for allowPrivilegeEscalation settings:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.allowPrivilegeEscalation != false)
     | "\(.metadata.namespace)/\(.metadata.name)"'`
  2. Query application pods for capability drop configuration:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.capabilities.drop == null) |
     "\(.metadata.namespace)/\(.metadata.name)"'`
  3. Verify that all application containers report allowPrivilegeEscalation: false and explicitly drop capabilities.
- **Expected Result:** All application containers specify allowPrivilegeEscalation: false and drop all default capabilities; zero
  unapproved capabilities are added.
- **Evidence:** Command output of cluster pod security context evaluations for capability dropping and privilege escalation flags.
- **Remediation:** Add `securityContext: { allowPrivilegeEscalation: false, capabilities: { drop: ["ALL"] } }` to container
  definitions in application Helm charts or deployment manifests.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-6, CM-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-PSS-005 Host Namespace Isolation (HostPID, HostIPC, HostNetwork)

- **Requirement:** Application pod specifications MUST NOT share host namespaces. Pods MUST NOT enable 'hostPID: true', 'hostIPC:
  true', or 'hostNetwork: true', and MUST NOT map host paths ('hostPath' volumes) into container filesystems. Host namespace
  sharing MUST be restricted exclusively to approved cluster-level daemonsets.
- **Security Objective:** Preserve process, shared memory, and network namespace isolation between container workloads and the
  underlying host operating system.
- **Risk:** Sharing hostPID allows container processes to view and kill processes on the host; hostIPC permits unauthorized access
  to host shared memory segments; hostPath volumes allow modification of host OS binaries.
- **Applicability:** All application and tenant pod specifications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all pods across the cluster to identify any workloads enabling hostPID or hostIPC:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.hostPID == true or .spec.hostIPC == true) |
     "\(.metadata.namespace)/\(.metadata.name)"'`
  2. Query for application workloads mounting hostPath volumes:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.volumes[]?.hostPath != null) |
     "\(.metadata.namespace)/\(.metadata.name)"'`
  3. Verify that zero application workloads in tenant namespaces utilize host namespaces or hostPath mounts.
- **Expected Result:** Zero application pods enable hostPID, hostIPC, or hostPath mounts; host namespace usage is confined
  strictly to authorized infrastructure daemonsets.
- **Evidence:** JSON query transcripts of pod specifications evaluating hostPID, hostIPC, and hostPath fields.
- **Remediation:** Remove 'hostPID: true', 'hostIPC: true', and hostPath volume mounts from application manifests. Replace
  hostPath storage with persistent volume claims (PVC) using standard CSI storage classes.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, SC-7, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-PSS-006 Read-Only Root Filesystem Enforcement for Workload Containers

- **Requirement:** Application container securityContext definitions MUST configure the container root filesystem as immutable by
  setting 'readOnlyRootFilesystem: true'. Workloads requiring temporary file storage MUST write exclusively to explicitly mounted
  ephemeral 'emptyDir' or memory-backed 'tmpfs' volumes.
- **Security Objective:** Prevent runtime malware persistence, unauthorized binary replacement, and local payload dropping by
  attackers.
- **Risk:** A writable container root filesystem allows an attacker who achieves command execution via an application
  vulnerability to download external binaries, modify web scripts, or install rootkits inside the container.
- **Applicability:** All application workloads in production Kubernetes clusters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query running application pods for readOnlyRootFilesystem configuration:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.containers[].securityContext.readOnlyRootFilesystem != true) |
     "\(.metadata.namespace)/\(.metadata.name)"'`
  2. Verify that application workloads set readOnlyRootFilesystem to true.
  3. For workloads requiring write locations (such as /tmp or /var/log), verify that dedicated emptyDir volumes are mounted at
     those paths.
- **Expected Result:** Application containers configure readOnlyRootFilesystem: true; attempts to write to unmounted root
  directories are blocked by the kernel with a read-only filesystem error.
- **Evidence:** JSON query output inspecting readOnlyRootFilesystem values across all tenant namespaces.
- **Remediation:** Add 'securityContext.readOnlyRootFilesystem: true' to container specifications in deployment templates. Mount
  an 'emptyDir: {}' volume at '/tmp' and other required write locations.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-6, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-PSS-007 Pod Security Admission Version Pinning, Audit, and Warn Modes

- **Requirement:** Namespaces enforcing Pod Security Standards MUST explicitly pin the PSA policy version to a specific major.minor
  Kubernetes release (e.g., 'pod-security.kubernetes.io/enforce-version: "v1.30"') and MUST NOT leave enforce-version unset or
  configured to 'latest'. Namespaces MUST configure 'warn' and 'audit' mode labels alongside enforce mode, optionally evaluating a
  future release version to detect upcoming breaking changes.
- **Security Objective:** Maintain deterministic admission behavior across cluster upgrades and detect emerging policy violations in
  audit logs without breaking operational workloads.
- **Risk:** If version labels are omitted or set to 'latest', PSA defaults to the floating cluster version, causing routine Kubernetes
  control plane minor upgrades to suddenly block previously compliant workloads when upstream standard definitions tighten.
- **Applicability:** All Kubernetes namespaces enforcing Pod Security Standards.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect namespace labels across the cluster for PSA version pinning and multi-mode labels:
     `kubectl get namespaces -o custom-columns=NAME:.metadata.name,VER:.metadata.labels.pod-security\.kubernetes\.io/enforce-
     version,WARN:.metadata.labels.pod-security\.kubernetes\.io/warn,AUDIT:.metadata.labels.pod-security\.kubernetes\.io/audit`
  2. Verify that enforce-version explicitly designates a pinned minor release (such as 'v1.30') and is never set to 'latest'
     or left empty.
  3. Confirm that warn and audit labels are configured to alert developers to emerging policy drift prior to version advancement.
- **Expected Result:** Namespaces pin PSA enforce versions to explicit minor releases; warn and audit labels are active; zero
  namespaces use unpinned floating versions for enforcement.
- **Evidence:** Namespace resource YAML manifests displaying enforce-version, warn, and audit label definitions.
- **Remediation:** Label namespaces with version pinning: 'kubectl label namespace <name> pod-security.kubernetes.io/enforce-
  version=v1.30 pod-security.kubernetes.io/warn=restricted pod-security.kubernetes.io/audit=restricted'.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-2, CM-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-PSS-001 | Default Enforcement of Restricted Pod Security Standard in Application Namespaces | Required | NOT-TESTED | | | | |
| CTR-PSS-002 | Baseline Standard Enforcement and Scoped Admission Exemptions | Required | NOT-TESTED | | | | |
| CTR-PSS-003 | Rootless Container Workload Execution Enforcement via PSA | Required | NOT-TESTED | | | | |
| CTR-PSS-004 | Linux Capability Dropping and Privilege Escalation Disabling | Required | NOT-TESTED | | | | |
| CTR-PSS-005 | Host Namespace Isolation (HostPID, HostIPC, HostNetwork) | Required | NOT-TESTED | | | | |
| CTR-PSS-006 | Read-Only Root Filesystem Enforcement for Workload Containers | Required | NOT-TESTED | | | | |
| CTR-PSS-007 | Pod Security Admission Version Pinning, Audit, and Warn Modes | Recommended | NOT-TESTED | | | | |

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

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
