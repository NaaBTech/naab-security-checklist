# Kubernetes RBAC Checklist

**Checklist ID:** CTR-RBAC
**Domain:** 08 · Container & Orchestration Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Kubernetes Role-Based Access Control (RBAC) regulates authorization decisions across the cluster,
determining which users, automated service accounts, and system daemons are permitted to perform
specific API operations against cluster resources. Because Kubernetes exposes a rich API encompassing
workload execution, persistent storage, and cryptographic secrets, misconfigured RBAC permissions can
allow low-privileged tenant identities to escalate to cluster administrator or compromise cross-tenant
workloads.

A hardened RBAC architecture enforces least-privilege scoping, prohibits wildcard permissions, eliminates
unnecessary cluster-admin bindings, blocks dangerous privilege-escalation verbs (such as bind, escalate,
and impersonate), disables automatic service account token mounting for workloads that do not require API
access, scopes bindings to namespaces rather than cluster-wide domains, and restricts secret reading.

This checklist establishes verifiable security requirements for Kubernetes RBAC governance. Assessment
procedures verify that non-administrative roles omit wildcard definitions, cluster-admin access is restricted
to break-glass identities, privilege escalation verbs are blocked, automountServiceAccountToken is set to
false by default, secret access is scoped by resource name and namespace, and automated tooling audits
permissions periodically for drift.

## Controls

### CTR-RBAC-001 Least-Privilege Role-Based Access Control and Wildcard Prohibition

- **Requirement:** Kubernetes Roles and ClusterRoles MUST explicitly define granular API groups, target resources, and allowed
  verbs. RBAC policy definitions MUST NOT utilize wildcard characters ('*') in 'apiGroups', 'resources', or 'verbs' for
  application workloads, user roles, or automated deployment service accounts.
- **Security Objective:** Enforce the principle of least privilege and prevent unintended granting of powerful API capabilities.
- **Risk:** Granting wildcard permissions allows subjects to perform all current and future API actions (such as deleting
  namespaces, viewing secrets, or creating privileged daemonsets) across all resource types.
- **Applicability:** All Kubernetes Roles, ClusterRoles, and authorization policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for Roles and ClusterRoles containing wildcard characters in verbs or resources:
     `kubectl get roles,clusterroles -A -o json | jq -r '.items[] | select(.rules[]? | (.verbs[]? == "*" or .resources[]? == "*"))
     | .metadata.name'`
  2. Filter out core system roles (such as cluster-admin or system:*) to isolate custom and application-specific roles.
  3. Verify that zero non-system roles contain wildcard definitions in apiGroups, resources, or verbs.
- **Expected Result:** Zero custom Roles or ClusterRoles contain wildcard characters in verbs, resources, or API groups; all
  permissions are explicitly enumerated.
- **Evidence:** JSON query output from cluster RBAC inspection scripts listing evaluated custom roles.
- **Remediation:** Refactor Roles and ClusterRoles to explicitly specify the exact verbs (e.g. 'get', 'list', 'watch') and exact
  resources (e.g. 'deployments', 'services') required for workload functionality.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-RBAC-002 Restriction and Auditing of cluster-admin Role Bindings

- **Requirement:** The built-in 'cluster-admin' superuser ClusterRole MUST be restricted exclusively to emergency break-glass
  administrative accounts and core Kubernetes control plane controllers. Day-to-day human operations, CI/CD deployment pipelines,
  and workload service accounts MUST NOT be bound to cluster-admin.
- **Security Objective:** Eliminate routine superuser access and minimize the blast radius of compromised credentials or
  automation pipelines.
- **Risk:** A service account or human user bound to cluster-admin possesses unrestricted control over the entire cluster, capable
  of destroying nodes, exfiltrating secrets, and disabling audit logging.
- **Applicability:** All Kubernetes ClusterRoleBindings across the environment.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. List all subjects bound to the cluster-admin ClusterRole across the cluster:
     `kubectl get clusterrolebindings -o json | jq -r '.items[] | select(.roleRef.name == "cluster-admin") | {binding:
     .metadata.name, subjects: .subjects}'`
  2. Verify that all listed subjects represent legitimate system components (e.g. system:masters, kubernetes-admin) or documented
     emergency break-glass identities.
  3. Confirm that zero general developers, CI/CD runner service accounts, or application workloads are bound to cluster-admin.
- **Expected Result:** Only authorized system components and approved emergency break-glass accounts are bound to cluster-admin;
  zero workload or CI/CD service accounts hold cluster-admin bindings.
- **Evidence:** JSON dump of all clusterrolebindings referencing cluster-admin and their associated subjects.
- **Remediation:** Delete unauthorized ClusterRoleBindings to cluster-admin. Replace with scoped Roles and RoleBindings granting
  strictly the permissions required for application deployment.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-2, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-RBAC-003 Prevention of Dangerous RBAC Permissions and Privilege Escalation Verbs

- **Requirement:** Non-administrative RBAC Roles and ClusterRoles MUST NOT be granted dangerous verbs that facilitate privilege
  escalation or cluster takeover. Specifically, roles MUST NOT grant 'bind' or 'escalate' on roles or clusterroles, 'impersonate'
  on users, groups, or serviceaccounts, or 'create' on pods/exec, pods/portforward, or webhook configurations.
- **Security Objective:** Block subtle RBAC privilege escalation vectors that allow unprivileged identities to grant themselves
  administrative privileges.
- **Risk:** An identity with 'bind' or 'escalate' permissions can modify existing roles to grant itself cluster-admin privileges,
  completely circumventing standard access review workflows.
- **Applicability:** All Kubernetes Roles, ClusterRoles, and admission policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for any role granting 'bind', 'escalate', or 'impersonate' verbs:
     `kubectl get roles,clusterroles -A -o json | jq -r '.items[] |
     select(.rules[]? | .verbs[]? | test("bind|escalate|impersonate")) | .metadata.name'`
  2. Query for roles permitting exec into pods across namespaces:
     `kubectl get roles,clusterroles -A -o json | jq -r '.items[] | select(.rules[]? | (.resources[]? == "pods/exec" and .verbs[]?
     == "create")) | .metadata.name'`
  3. Verify that zero unauthorized custom roles or service accounts possess these escalation verbs.
- **Expected Result:** Zero non-administrative custom roles grant 'bind', 'escalate', 'impersonate', or unauthorized 'pods/exec'
  capabilities.
- **Evidence:** Command output transcript from RBAC privilege escalation evaluation scripts.
- **Remediation:** Remove 'bind', 'escalate', and 'impersonate' verbs from custom role definitions. Use Kubernetes admission
  policies (Kyverno or Gatekeeper) to block creation of roles containing escalation verbs.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.2.5 — <https://asvs.owasp.org/>

### CTR-RBAC-004 Default Service Account Token Auto-Mount Disabling

- **Requirement:** Kubernetes workloads and namespace ServiceAccount configurations MUST disable automatic mounting of API
  credentials by explicitly setting 'automountServiceAccountToken: false'. Service account tokens MUST only be mounted into pods
  that have a documented, architectural requirement to interact directly with the Kubernetes API server.
- **Security Objective:** Prevent unnecessary exposure of Kubernetes API credentials to container filesystems where they can be
  stolen via container compromise.
- **Risk:** By default, Kubernetes mounts an API token into every pod at /var/run/secrets/kubernetes.io/serviceaccount/. If a web
  application is compromised, an attacker can extract this token and query the API server.
- **Applicability:** All Kubernetes ServiceAccounts and pod specifications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all default ServiceAccounts across namespaces to verify that automountServiceAccountToken is set to false:
     `kubectl get serviceaccounts -A -o json | jq -r '.items[] | select(.metadata.name == "default" and
     .automountServiceAccountToken != false) | .metadata.namespace'`
  2. Query all running application pods to identify pods mounting service account tokens without explicit authorization:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.automountServiceAccountToken != false) |
     "\(.metadata.namespace)/\(.metadata.name)"'`
  3. Verify that all default ServiceAccounts report automountServiceAccountToken: false.
- **Expected Result:** Default ServiceAccounts explicitly set automountServiceAccountToken to false; application pods omit API
  token mounts unless explicitly required.
- **Evidence:** Command output of ServiceAccount and Pod manifest evaluations inspecting automountServiceAccountToken values.
- **Remediation:** Patch default ServiceAccounts across all namespaces: 'kubectl patch serviceaccount default -p
  '{"automountServiceAccountToken": false}''. Set 'automountServiceAccountToken: false' in pod specifications.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-6, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### CTR-RBAC-005 Namespace-Scoped Role Bindings Over Cluster-Wide Bindings

- **Requirement:** User permissions, application deployments, and service account authorizations MUST be bound using namespace-
  scoped 'RoleBinding' resources rather than cluster-wide 'ClusterRoleBinding' resources wherever the subject's operational scope
  is confined to specific application namespaces.
- **Security Objective:** Enforce tenant boundary isolation and prevent localized application permissions from impacting cluster-
  wide operations.
- **Risk:** Binding a role via ClusterRoleBinding grants permissions across every namespace in the cluster, including sensitive
  system namespaces (such as kube-system) and other tenant workspaces.
- **Applicability:** All non-infrastructure user access and application deployment authorizations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active ClusterRoleBindings to identify any bindings referencing non-system, application-specific service accounts:
     `kubectl get clusterrolebindings -o json | jq -r '.items[] | select(.subjects[]? | .kind == "ServiceAccount" and (.namespace
     | startswith("kube-") | not)) | {binding: .metadata.name, sa: .subjects}'`
  2. Verify that each identified service account has an architectural justification for cluster-wide scope.
  3. Confirm that general application workloads and tenant deployment pipelines use namespace-scoped RoleBindings.
- **Expected Result:** Zero application-level service accounts or tenant developers hold ClusterRoleBindings; all application
  access is scoped strictly to designated namespaces.
- **Evidence:** JSON query transcripts of ClusterRoleBindings filtered by application service accounts.
- **Remediation:** Replace ClusterRoleBindings with namespace-scoped RoleBindings within the target application namespace.
  ClusterRole definitions may be reused via RoleBinding references to maintain standardized role templates.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-RBAC-006 Workload Secret Access Restriction Across Namespaces

- **Requirement:** Workload service accounts MUST NOT be granted broad 'get', 'list', or 'watch' permissions on 'secrets'
  resources across all namespaces. Where an application requires access to a Kubernetes Secret via the API, the permission MUST be
  scoped to the pod's specific namespace and MUST restrict access to designated secret names using 'resourceNames' scoping.
- **Security Objective:** Prevent unauthorized extraction of cryptographic keys, database passwords, and API credentials by
  compromised workloads.
- **Risk:** Granting a service account list permissions on secrets allows it to harvest all secrets in the namespace, including
  credentials belonging to other services.
- **Applicability:** All Kubernetes Roles and ClusterRoles referencing secrets resources.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all Roles and ClusterRoles granting permissions on 'secrets':
     `kubectl get roles,clusterroles -A -o json | jq -r '.items[] | select(.rules[]? | .resources[]? == "secrets") | {name:
     .metadata.name, rules: .rules}'`
  2. Inspect the rules to verify that non-administrative roles include explicit
     'resourceNames' restrictions scoped to designated secret names.
  3. Verify that zero application service accounts hold 'list' or 'watch' permissions on secrets without resource name
     constraints.
- **Expected Result:** Roles granting secret access explicitly constrain permissions using 'resourceNames' and are bound strictly
  within the workload namespace.
- **Evidence:** RBAC policy rules JSON extract demonstrating resourceNames scoping on secrets resources.
- **Remediation:** Refactor RBAC roles accessing secrets to include explicit 'resourceNames' scoping and restrict verbs to
  'get'. Avoid granting 'list' or 'watch' on secrets to workload service accounts.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### CTR-RBAC-007 Automated Periodic RBAC Permission Auditing and Stale Binding Removal

- **Requirement:** Organizations MUST execute automated periodic audits of all RBAC permissions and bindings using automated
  analysis tools (such as kubectl-who-can, rakkess, or Krane). Audits MUST identify over-permissioned service accounts, orphaned
  role bindings pointing to deleted subjects, and unused service accounts, removing stale bindings within 30 days.
- **Security Objective:** Maintain a clean, auditable access posture and eliminate privilege accumulation and orphaned access
  paths.
- **Risk:** Orphaned or stale RBAC bindings accumulate over time, leaving forgotten access vectors that attackers can exploit if
  an abandoned service account or user identity is reactivated or spoofed.
- **Applicability:** All enterprise Kubernetes clusters.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Execute an automated RBAC audit scan across the cluster to identify unused or orphaned bindings:
     `kubectl get rolebindings,clusterrolebindings -A -o json | jq -r '.items[] | select(.subjects == null or .subjects == []) |
     .metadata.name'`
  2. Audit who can perform high-risk operations across the cluster (e.g. creating pods or reading secrets):
     `kubectl-who-can create pods --all-namespaces`
  3. Verify that all identified subjects and bindings are actively tracked, documented, and reviewed within the preceding 90 days.
- **Expected Result:** Automated RBAC audit executes regularly; zero orphaned or unreferenced role bindings exist; high-risk
  operations are held exclusively by authorized identities.
- **Evidence:** RBAC audit scan reports and change management records demonstrating pruning of stale bindings.
- **Remediation:** Incorporate automated RBAC auditing into CI/CD pipelines or cluster security operations. Remove orphaned
  RoleBindings and decommission unused ServiceAccounts.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-2, CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>
