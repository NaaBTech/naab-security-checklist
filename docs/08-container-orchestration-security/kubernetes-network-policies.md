# Kubernetes Network Policies Checklist

## Metadata

- **Checklist ID:** CTR-NETPOL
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

Kubernetes NetworkPolicies regulate packet-level traffic flows between pods, namespaces, and external
network endpoints. By default, Kubernetes operates a flat, non-isolated network model: every pod can
communicate with every other pod across all namespaces without restriction. Unless explicit NetworkPolicy
resources are configured and backed by a policy-enforcing Container Network Interface (CNI), any compromised
workload can execute unrestricted lateral movement, probe internal services, and exfiltrate sensitive data.

A comprehensive network policy architecture establishes a default-deny security baseline for both inbound
(ingress) and outbound (egress) traffic across all application namespaces. Additive, least-privilege policies
then explicitly open required communication paths between cooperating microservices, constrain DNS resolution
to cluster resolvers, restrict external database connections to known CIDR ranges, and prevent cross-tenant
eavesdropping.

This checklist establishes mandatory controls for Kubernetes network segmentation. Assessment procedures
verify that an enforcing CNI plugin is deployed, default-deny ingress and egress policies protect every
namespace, DNS traffic is scoped to cluster resolvers, pod-to-pod communication enforces granular selector
filtering, external egress is constrained to authorized CIDRs, and network policies undergo continuous
auditing.

## 2. Scope

**In scope**

- CNI NetworkPolicy Enforcement Engine Deployment (`CTR-NETPOL-001`)
- Default-Deny Ingress NetworkPolicy Enforcement (`CTR-NETPOL-002`)
- Default-Deny Egress NetworkPolicy Enforcement (`CTR-NETPOL-003`)
- Explicit Cluster DNS Egress Permission Scoping (`CTR-NETPOL-004`)
- Intra-Namespace and Cross-Namespace Pod Selector Segmentation (`CTR-NETPOL-005`)
- External Egress CIDR and Port Filtering (`CTR-NETPOL-006`)
- Automated Continuous Network Policy Validation and Connectivity Auditing (`CTR-NETPOL-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All Kubernetes clusters across self-hosted and cloud-managed environments.
- All application and tenant Kubernetes namespaces.
- All application namespaces enforcing default-deny egress.
- All multi-tier application deployments in Kubernetes.
- All container workloads requiring external network egress.
- All production Kubernetes clusters.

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

### CTR-NETPOL-001 CNI NetworkPolicy Enforcement Engine Deployment

- **Requirement:** Kubernetes clusters MUST deploy a Container Network Interface (CNI) plugin that actively supports and enforces
  NetworkPolicy specifications (such as Cilium v1.12+, Calico v3.20+, or cloud-managed policy controllers). Clusters MUST NOT utilize
  non-enforcing networking plugins (such as unaugmented Flannel or basic AWS VPC CNI prior to v1.14 without policy controllers enabled).
  Cloud-managed clusters MUST satisfy provider CNI prerequisites (AWS VPC CNI v1.14+ with ENABLE_NETWORK_POLICY=true, Azure CNI Powered
  by Cilium or Azure NPM, or GKE Dataplane V2).
- **Security Objective:** Ensure that configured NetworkPolicy resources are actively enforced at the packet filtering layer
  across all cluster nodes.
- **Risk:** If a cluster runs a CNI that does not support NetworkPolicy enforcement, NetworkPolicy manifests are accepted by the
  API server but completely ignored by nodes, providing a false sense of security while leaving all traffic unconstrained.
- **Applicability:** All Kubernetes clusters across self-hosted and cloud-managed environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify the active CNI daemonset deployed in the kube-system namespace:
     `kubectl get daemonsets -n kube-system -o custom-columns=NAME:.metadata.name`
  2. In cloud-managed clusters, verify that the network policy controller is active (e.g. AWS VPC CNI network policy add-on,
     Azure NPM/Cilium, or GKE Dataplane V2):
     `aws eks describe-addon --cluster-name <cluster-name> --addon-name vpc-cni`
  3. Verify that the CNI daemonset pods report healthy running status on all worker nodes.
- **Expected Result:** An enforcing CNI plugin satisfying provider version prerequisites (Cilium, Calico, or AWS VPC CNI v1.14+ with
  policy controller) is active and running across all nodes.
- **Evidence:** Kubectl daemonset listings and cloud provider CNI add-on configuration manifests.
- **Remediation:** Deploy a policy-enforcing CNI plugin (such as Cilium via Helm or Calico operator). In managed cloud clusters,
  enable the native network policy add-on (e.g. update AWS VPC CNI to v1.14+ with ENABLE_NETWORK_POLICY=true or enable GKE Dataplane V2).
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-NETPOL-002 Default-Deny Ingress NetworkPolicy Enforcement

- **Requirement:** Every application namespace MUST deploy a default-deny ingress NetworkPolicy selecting all pods in the
  namespace ('podSelector: {}') with 'policyTypes: ("Ingress")' and an empty ingress rule list. All inbound traffic to pods MUST
  be dropped by default unless explicitly permitted by an additive NetworkPolicy.
- **Security Objective:** Prevent unsolicited or unauthorized network traffic from reaching application pods.
- **Risk:** In the absence of a default-deny ingress policy, pods accept incoming connections from any pod in the cluster,
  permitting compromised workloads in separate namespaces to initiate lateral network attacks.
- **Applicability:** All application and tenant Kubernetes namespaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all application namespaces for default-deny ingress NetworkPolicy resources:
     `kubectl get networkpolicies -A -o json | jq -r '.items[] | select(.spec.podSelector.matchLabels == null and
     (.spec.policyTypes | index("Ingress")) and .spec.ingress == null) | .metadata.namespace'`
  2. Identify any tenant or application namespace lacking a default-deny ingress policy.
  3. Test connectivity by deploying an unapproved pod in another namespace and verifying that connection attempts to target pods
     are dropped.
- **Expected Result:** Every application namespace contains an active default-deny ingress NetworkPolicy; unsolicited inbound
  packets are dropped.
- **Evidence:** Command output of cluster networkpolicy queries demonstrating default-deny coverage across all tenant namespaces.
- **Remediation:** Deploy a default-deny ingress manifest in every namespace with 'podSelector: {}', 'policyTypes: ("Ingress")', and
  no ingress rules.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-NETPOL-003 Default-Deny Egress NetworkPolicy Enforcement

- **Requirement:** Every application namespace MUST deploy a default-deny egress NetworkPolicy selecting all pods in the namespace
  ('podSelector: {}') with 'policyTypes: ("Egress")' and an empty egress rule list. Workload pods MUST NOT be permitted to
  initiate outbound connections unless explicitly authorized by an additive policy.
- **Security Objective:** Prevent unauthorized data exfiltration, command-and-control callbacks, and internal network scanning by
  compromised pods.
- **Risk:** Default egress allows compromised pods to connect freely to external attacker servers, download exploit tooling, or
  scan internal corporate subnets.
- **Applicability:** All application and tenant Kubernetes namespaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all application namespaces for default-deny egress NetworkPolicy resources:
     `kubectl get networkpolicies -A -o json | jq -r '.items[] | select(.spec.podSelector.matchLabels == null and
     (.spec.policyTypes | index("Egress")) and .spec.egress == null) | .metadata.namespace'`
  2. Identify any application namespace that lacks a default-deny egress policy.
  3. Verify that outbound traffic from pods is blocked until explicit egress policies are applied.
- **Expected Result:** Every application namespace enforces a default-deny egress policy; unauthorized outbound connection
  attempts are dropped.
- **Evidence:** Kubectl networkpolicy inspection output demonstrating default-deny egress policies across namespaces.
- **Remediation:** Deploy a default-deny egress NetworkPolicy in each namespace with 'podSelector: {}', 'policyTypes: ("Egress")',
  and no egress rules.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-NETPOL-004 Explicit Cluster DNS Egress Permission Scoping

- **Requirement:** Where default-deny egress is enforced, egress policies permitting DNS resolution MUST strictly restrict
  outbound UDP and TCP port 53 traffic to designated cluster DNS pods (kube-dns or CoreDNS in kube-system). Workloads MUST NOT be
  permitted to perform arbitrary outbound DNS queries to external public resolvers.
- **Security Objective:** Allow necessary internal name resolution while preventing DNS tunneling and unauthorized external
  communication channels.
- **Risk:** Permitting unrestricted outbound port 53 traffic to any IP allows attackers to exfiltrate stolen data via DNS
  tunneling to attacker-controlled authoritative nameservers.
- **Applicability:** All application namespaces enforcing default-deny egress.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect DNS egress NetworkPolicy manifests in application namespaces:
     `kubectl get networkpolicies -A -o json | jq -r '.items[] | select(.spec.egress[]?.ports[]?.port == 53) | {namespace:
     .metadata.namespace, policy: .metadata.name}'`
  2. Verify that the egress rule explicitly specifies a namespaceSelector targeting 'kube-system' and a podSelector targeting
     CoreDNS labels (e.g. 'k8s-app: kube-dns'):
     `kubectl get networkpolicies allow-dns-egress -n <app-namespace> -o yaml`
  3. Verify that port 53 egress to 0.0.0.0/0 is omitted.
- **Expected Result:** DNS egress policies restrict port 53 traffic strictly to CoreDNS pods in the kube-system namespace; broad
  CIDR egress to external DNS is prohibited.
- **Evidence:** YAML manifests of DNS egress NetworkPolicies from representative tenant namespaces.
- **Remediation:** Refactor DNS egress rules to target CoreDNS explicitly using 'namespaceSelector: { matchLabels: {
  kubernetes.io/metadata.name: kube-system } }' and 'podSelector: { matchLabels: { k8s-app: kube-dns } }' on port 53.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-NETPOL-005 Intra-Namespace and Cross-Namespace Pod Selector Segmentation

- **Requirement:** Additive NetworkPolicies permitting pod-to-pod communication MUST combine granular 'podSelector' and
  'namespaceSelector' criteria with explicit destination port definitions. Workloads MUST only permit ingress from specific
  microservice pods that require connectivity, preventing flat inter-pod access within the same namespace.
- **Security Objective:** Enforce microsegmentation and prevent lateral movement between distinct components of the same
  application stack.
- **Risk:** Allowing all pods within a namespace to communicate freely allows a compromised frontend pod to directly attack
  internal databases or backend caches without traversing API boundaries.
- **Applicability:** All multi-tier application deployments in Kubernetes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application NetworkPolicies to verify granular podSelector scoping on ingress rules:
     `kubectl get networkpolicies -n <app-namespace> -o json | jq -r '.items[] | {name: .metadata.name, ingress: .spec.ingress}'`
  2. Verify that database and backend pods specify ingress rules restricted to frontend pod labels and specific listening ports.
  3. Attempt an unauthorized HTTP or TCP connection from an unapproved pod within the same namespace; verify that the connection
     times out.
- **Expected Result:** Ingress rules specify exact source pod selectors and target ports; unauthorized inter-pod traffic within
  the namespace is dropped.
- **Evidence:** NetworkPolicy manifest definitions and connectivity test transcripts verifying pod isolation.
- **Remediation:** Define additive NetworkPolicies for backend tiers specifying 'ingress.from.podSelector.matchLabels: { app:
  frontend }' with explicit port numbers.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-NETPOL-006 External Egress CIDR and Port Filtering

- **Requirement:** Where application pods must connect to external databases, payment processors, or third-party APIs outside the
  cluster, NetworkPolicies MUST constrain egress traffic to explicit destination IP CIDRs and designated destination ports using
  'ipBlock' rules with appropriate 'except' CIDRs.
- **Security Objective:** Prevent compromised pods from contacting arbitrary internet endpoints or internal non-cluster networks.
- **Risk:** Allowing unrestricted external egress permits compromised pods to communicate with arbitrary external servers or
  exploit unhardened internal management networks.
- **Applicability:** All container workloads requiring external network egress.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query NetworkPolicies across application namespaces for external egress rules:
     `kubectl get networkpolicies -A -o json | jq -r '.items[] | select(.spec.egress[]?.to[]?.ipBlock != null) | {namespace:
     .metadata.namespace, policy: .metadata.name, ipBlock: .spec.egress[].to[].ipBlock}'`
  2. Verify that ipBlock definitions specify explicit CIDR masks rather than 0.0.0.0/0.
  3. Verify that egress rules designate explicit destination port and protocol numbers.
- **Expected Result:** External egress rules specify constrained IP CIDRs and explicit destination ports; wildcard external egress
  (0.0.0.0/0) is absent.
- **Evidence:** NetworkPolicy manifests containing scoped ipBlock egress rules.
- **Remediation:** Scope egress rules to exact external service CIDRs and ports. For dynamic external domain endpoints, leverage
  CNI FQDN-based egress policies (e.g. CiliumNetworkPolicy).
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-NETPOL-007 Automated Continuous Network Policy Validation and Connectivity Auditing

- **Requirement:** Organizations MUST implement automated continuous network policy auditing and testing tools (such as Cyclonus,
  Cilium NetworkPolicy Editor, or kube-bench) to verify that zero pods remain unprotected by network policies and detect policy
  regressions or shadow connectivity gaps.
- **Security Objective:** Ensure network policies remain comprehensive, functioning, and resilient against configuration drift.
- **Risk:** As new services and pods are deployed, missing or mismatched labels can leave new workloads completely unprotected by
  existing network policies without generating error alerts.
- **Applicability:** All production Kubernetes clusters.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute an automated network policy audit tool against the cluster:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.metadata.namespace | startswith("kube-") | not) |
     .metadata.namespace + "/" + .metadata.name'`
  2. Correlate running pods against active NetworkPolicy podSelectors to identify unprotected workloads.
  3. Verify that automated network policy validation is integrated into CI/CD release verification tests.
- **Expected Result:** Automated audit confirms 100 percent of application pods are selected by active ingress and egress network
  policies; zero unprotected pods exist.
- **Evidence:** Audit scan reports and CI/CD network policy validation test execution transcripts.
- **Remediation:** Integrate Cyclonus or automated policy linting into pipeline verification steps. Configure alerts for newly
  created pods that do not match existing NetworkPolicy selectors.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CA-7, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-NETPOL-001 | CNI NetworkPolicy Enforcement Engine Deployment | Required | NOT-TESTED | | | | |
| CTR-NETPOL-002 | Default-Deny Ingress NetworkPolicy Enforcement | Required | NOT-TESTED | | | | |
| CTR-NETPOL-003 | Default-Deny Egress NetworkPolicy Enforcement | Required | NOT-TESTED | | | | |
| CTR-NETPOL-004 | Explicit Cluster DNS Egress Permission Scoping | Required | NOT-TESTED | | | | |
| CTR-NETPOL-005 | Intra-Namespace and Cross-Namespace Pod Selector Segmentation | Required | NOT-TESTED | | | | |
| CTR-NETPOL-006 | External Egress CIDR and Port Filtering | Required | NOT-TESTED | | | | |
| CTR-NETPOL-007 | Automated Continuous Network Policy Validation and Connectivity Auditing | Recommended | NOT-TESTED | | | | |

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
