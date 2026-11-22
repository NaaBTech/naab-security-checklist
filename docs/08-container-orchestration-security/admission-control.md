# Admission Control Checklist

**Checklist ID:** CTR-ADMISSION
**Domain:** 08 · Container & Orchestration Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Kubernetes Dynamic Admission Control intercepts, validates, and potentially mutates API requests prior to
persistence in etcd, serving as the definitive policy gatekeeper for all cluster workloads. Admission
controllers operate as webhook callbacks invoked by the kube-apiserver, enabling organizations to enforce
declarative, context-aware security policies that go beyond static schema validation and RBAC checks.

Modern cluster security relies on Policy-as-Code engines such as Kyverno or Open Policy Agent (OPA)
Gatekeeper deployed as validating and mutating admission webhooks. These engines enforce image signature
verification, forbid unapproved registries, prevent ingress host collisions, mandate resource quotas, and
block privilege escalations. However, misconfigured admission controllers can inadvertently destabilize the
cluster, cause catastrophic control plane deadlocks, or introduce silent bypass vulnerabilities.

This checklist establishes mandatory controls for configuring, governing, and operating admission control
webhooks. Assessment procedures verify that policy engines are deployed and active, security webhooks enforce
a fail-closed posture, webhook endpoints enforce mutual TLS with valid CA bundles, request timeouts prevent
API server latency spikes, namespace exemptions are strictly governed, admission decisions are fully audited,
and webhook deployments maintain high availability through PodDisruptionBudgets.

## Controls

### CTR-ADMISSION-001 Policy Engine and ValidatingAdmissionPolicy Binding Deployment

- **Requirement:** Kubernetes clusters MUST deploy declarative admission control governance using either native in-tree Common
  Expression Language (CEL) ValidatingAdmissionPolicies or out-of-tree Policy-as-Code engines (such as Kyverno or OPA Gatekeeper).
  Every defined ValidatingAdmissionPolicy MUST have an active ValidatingAdmissionPolicyBinding explicitly specifying
  validationActions including 'Deny' for security enforcement, alongside 'Warn' or 'Audit' during staged rollout.
- **Security Objective:** Enforce automated, declarative security governance across all incoming cluster resource manifests before
  persistence in etcd.
- **Risk:** Unbound ValidatingAdmissionPolicies remain completely inactive, failing to intercept resources. Missing policy engines
  leave clusters reliant solely on basic schema validation and unable to enforce custom security rules.
- **Applicability:** All production and multi-tenant Kubernetes clusters (Kubernetes 1.28+ for ValidatingAdmissionPolicy).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for active in-tree ValidatingAdmissionPolicies and their associated bindings:
     `kubectl get validatingadmissionpolicies,validatingadmissionpolicybindings -o wide`
  2. For every ValidatingAdmissionPolicy, verify a corresponding ValidatingAdmissionPolicyBinding exists with Deny in validationActions:
     `kubectl get validatingadmissionpolicybindings -o custom-columns=NAME:.metadata.name,ACTIONS:.spec.validationActions`
  3. Where out-of-tree webhook engines (Kyverno or Gatekeeper) are used, verify active webhooks and healthy controller pods:
     `kubectl get validatingwebhookconfigurations; kubectl get pods -A -l 'app.kubernetes.io/name in (kyverno, gatekeeper)'`
- **Expected Result:** Validating admission policies are actively deployed; every ValidatingAdmissionPolicy has a corresponding
  ValidatingAdmissionPolicyBinding with validationActions including Deny; webhook engines maintain running, healthy replicas.
- **Evidence:** Command transcripts demonstrating active ValidatingAdmissionPolicyBindings and running policy controller pods.
- **Remediation:** Create missing ValidatingAdmissionPolicyBinding resources referencing policies with validationActions: Deny.
  Deploy Kyverno or Gatekeeper with redundant controller replicas.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-ADMISSION-002 Fail-Closed Admission Policy and Webhook Enforcement

- **Requirement:** Security-critical admission controls—including ValidatingWebhookConfigurations and native
  ValidatingAdmissionPolicies—MUST specify 'failurePolicy: Fail' (fail-closed). The API server MUST reject resource admission
  requests if the admission webhook service is unreachable or encounters an unhandled CEL expression evaluation error.
- **Security Objective:** Ensure security boundaries cannot be bypassed if the admission controller experiences downtime, network
  partitions, or unhandled evaluation errors.
- **Risk:** If 'failurePolicy: Ignore' (fail-open) is configured on security admission controls, an attacker can intentionally exhaust
  admission controller resources or trigger runtime errors to deploy malicious, unsigned, or privileged workloads undetected.
- **Applicability:** All admission webhooks and ValidatingAdmissionPolicies enforcing security policies in production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all validating webhook configurations across the cluster for their failurePolicy setting:
     `kubectl get validatingwebhookconfigurations -o json | jq -r '.items[].webhooks[] | "\(.name): \(.failurePolicy)"'`
  2. Query all native ValidatingAdmissionPolicies for their failurePolicy setting:
     `kubectl get validatingadmissionpolicies -o json | jq -r '.items[] | "\(.metadata.name): \(.spec.failurePolicy)"'`
  3. Verify that all admission gates governing workload security, image signing, and pod isolation enforce 'failurePolicy: Fail'.
- **Expected Result:** Security-critical validating webhooks and ValidatingAdmissionPolicies explicitly specify failurePolicy: Fail;
  zero security admission gates fail open.
- **Evidence:** JSON query output inspecting failurePolicy values across validatingwebhookconfigurations and validatingadmissionpolicies.
- **Remediation:** Update validatingwebhookconfiguration and validatingadmissionpolicy manifests to set 'failurePolicy: Fail' on all
  security-critical gates. Ensure webhook controllers run with multiple replicas to handle API traffic reliably.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-ADMISSION-003 Mutual TLS Authentication and CA Bundle Verification for Webhook Endpoints

- **Requirement:** All admission webhook endpoints MUST communicate over HTTPS enforcing TLS 1.3 or TLS 1.2. Webhook
  configurations in the API server MUST provide a valid, base64-encoded 'caBundle' containing the certificate authority chain that
  issued the webhook server's certificate. Self-signed or unverified certificates MUST NOT be accepted by the API server.
- **Security Objective:** Prevent man-in-the-middle attacks, webhook spoofing, and tampering of admission review payloads
  traversing cluster networks.
- **Risk:** If the API server does not verify the webhook CA bundle, an attacker on the internal network can spoof the admission
  controller service, intercept sensitive admission review requests, and approve unauthorized workload deployments.
- **Applicability:** All Kubernetes admission webhook configurations (Validating and Mutating).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all webhook configurations to verify that caBundle is populated and non-empty:
     `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations -o json | jq -r '.items[].webhooks[] | {name:
     .name, caBundleLen: (.clientConfig.caBundle | length)}'`
  2. Verify that clientConfig.url uses 'https://' or clientConfig.service points to port 443.
  3. Validate the certificate chain of the webhook server using cert-manager or openssl to confirm it has not expired and matches
     the caBundle.
- **Expected Result:** All webhook configurations specify non-empty caBundle parameters; communication uses HTTPS over port 443;
  webhook TLS certificates are valid and unexpired.
- **Evidence:** JSON query output demonstrating populated caBundle fields and TLS certificate inspection command transcripts.
- **Remediation:** Deploy cert-manager with a CA injector to automatically generate, rotate, and inject valid CA bundles into
  validating and mutating webhook configurations.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.2.1 — <https://asvs.owasp.org/>

### CTR-ADMISSION-004 Webhook Request Timeout and Resource Limitation Tuning

- **Requirement:** Admission webhook configurations MUST configure strict request timeouts ('timeoutSeconds' <= 5). Policy engine
  pods MUST define explicit CPU and memory resource requests and limits to prevent admission evaluation latencies from degrading
  Kubernetes API server throughput or triggering API request timeouts.
- **Security Objective:** Prevent slow or unresponsive admission controllers from blocking API operations or causing cascading
  control plane failures.
- **Risk:** Default webhook timeouts (which can reach 30 seconds) allow slow webhook callbacks to saturate API server worker
  threads, leading to cluster-wide API unresponsiveness and failure of automated control loops.
- **Applicability:** All validating and mutating webhook configurations and policy controller pods.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect timeoutSeconds settings across all validating and mutating webhooks:
     `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations -o json | jq -r '.items[].webhooks[] | {name:
     .name, timeout: .timeoutSeconds}'`
  2. Verify that all webhooks report a timeout value of 5 seconds or less.
  3. Inspect policy engine pods (Kyverno or Gatekeeper) to confirm explicit CPU and memory limits are defined:
     `kubectl get pods -A -l 'app.kubernetes.io/name in (kyverno, gatekeeper)' -o json | jq -r '.items[].spec.containers[] |
     {name: .name, resources: .resources}'`
- **Expected Result:** All admission webhooks specify timeoutSeconds <= 5; policy engine pods configure explicit CPU and memory
  requests and limits.
- **Evidence:** JSON query transcripts of webhook timeout parameters and pod container resource definitions.
- **Remediation:** Set 'timeoutSeconds: 3' in webhook configurations. Configure appropriate CPU and memory limits in the Helm
  values for the policy engine deployment.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.2 — <https://asvs.owasp.org/>

### CTR-ADMISSION-005 System Namespace Exemption Governance and Webhook Bypass Protection

- **Requirement:** Admission webhook configurations MUST strictly govern namespace selector exemptions ('namespaceSelector'),
  restricting bypass exemptions exclusively to designated core system namespaces ('kube-system', 'kube-node-lease'). Application,
  developer, or tenant namespaces MUST NOT be exempted from security admission validation.
- **Security Objective:** Prevent unauthorized bypass of admission security gates through improper namespace labeling or rogue
  namespace exemptions.
- **Risk:** If admission webhooks exempt namespaces based on mutable labels (e.g. 'admission-ignore: true') that unprivileged
  developers can apply, users can bypass all cluster security policies simply by relabeling their namespaces.
- **Applicability:** All admission webhook configurations governing cluster security policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect namespaceSelector rules across all validating webhook configurations:
     `kubectl get validatingwebhookconfigurations -o json | jq -r '.items[].webhooks[] | {name: .name, selector:
     .namespaceSelector}'`
  2. Verify that exemptions do not rely on developer-controlled labels.
  3. Verify that only core system namespaces ('kube-system') are excluded to prevent webhook circular dependency deadlocks.
- **Expected Result:** Namespace exemptions are restricted strictly to kube-system and kube-node-lease; application namespaces
  cannot self-exempt from admission policies.
- **Evidence:** JSON query output demonstrating strict namespaceSelector rules across all validating webhook configurations.
- **Remediation:** Refactor webhook namespaceSelectors to strictly match on immutable system namespace names rather than arbitrary
  user-mutable labels.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AC-3, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-ADMISSION-006 Auditing and Monitoring of Admission Controller Decisions

- **Requirement:** Admission controllers MUST generate structured audit log events for all admission evaluation decisions
  (including allowed, denied, and mutated requests). Admission metrics (including evaluation latency, rejection counters, and
  webhook error rates) MUST be exported to Prometheus and streamed to a central SIEM with alerting on rejection spikes.
- **Security Objective:** Provide operational visibility into policy enforcement actions and detect policy violations and denial-
  of-service attempts in real time.
- **Risk:** Without admission logging and metrics, policy violations occur silently, preventing security teams from detecting
  probing activities or identifying misconfigured application deployments.
- **Applicability:** All deployed admission controllers and policy engines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the policy engine metrics endpoint for admission decision counters:
     `kubectl get --raw /api/v1/namespaces/kyverno/services/kyverno-svc-metrics:metrics-port/proxy/metrics | grep -E
     '(admission_requests_total|admission_review_duration_seconds)'`
  2. Verify that Prometheus or central monitoring is scraping admission controller metrics.
  3. Inspect cluster audit logs to verify that admission webhook decisions are recorded with full request contexts and rejection
     rationales.
- **Expected Result:** Admission metrics are actively generated and scraped by Prometheus; rejection counters are tracked; audit
  logs record all webhook evaluations.
- **Evidence:** Prometheus scrape target configurations, metric query results, and sample SIEM admission audit log extracts.
- **Remediation:** Enable metrics export in the policy engine deployment configuration. Configure alerting rules for elevated
  admission rejection rates or webhook evaluation latencies.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-6, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-ADMISSION-007 Admission Webhook High Availability and Disruption Budget Protection

- **Requirement:** Admission webhook deployments MUST run with a minimum of 3 replicas distributed across distinct availability
  zones and worker nodes using pod anti-affinity. Webhook deployments MUST be protected by a 'PodDisruptionBudget' ('minAvailable:
  1' or 'maxUnavailable: 1') to prevent cluster maintenance or node draining from causing total admission outages.
- **Security Objective:** Guarantee continuous availability of admission control webhooks and prevent control plane deadlocks
  during cluster upgrades.
- **Risk:** If an admission webhook running with a single replica becomes unavailable while configured with 'failurePolicy: Fail',
  all pod scheduling across the cluster halts, preventing even emergency remediation pods from being deployed.
- **Applicability:** All production admission webhook controller deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect replica counts for admission controller deployments:
     `kubectl get deployments -A -l 'app.kubernetes.io/name in (kyverno, gatekeeper)' -o custom-
     columns=NAME:.metadata.name,REPLICAS:.spec.replicas,READY:.status.readyReplicas`
  2. Verify that ready replicas evaluate to 3 or more.
  3. Inspect PodDisruptionBudgets protecting admission controller pods:
     `kubectl get pdb -A -l 'app.kubernetes.io/name in (kyverno, gatekeeper)'`
  4. Verify that pod anti-affinity is configured to distribute replicas across availability zones.
- **Expected Result:** Admission controllers maintain >= 3 ready replicas; a PodDisruptionBudget protects the deployment; replicas
  span multiple nodes and availability zones.
- **Evidence:** Kubectl get deployment, PDB, and pod anti-affinity YAML configuration extracts for admission controllers.
- **Remediation:** Scale policy controller deployments to 3 replicas with podAntiAffinity configured. Deploy a PodDisruptionBudget
  with 'minAvailable: 2' or 'maxUnavailable: 1'.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, CP-2, SC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.2 — <https://asvs.owasp.org/>
