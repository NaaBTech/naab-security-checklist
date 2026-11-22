# Kubernetes Audit Logging Checklist

**Checklist ID:** CTR-AUDIT
**Domain:** 08 · Container & Orchestration Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Kubernetes API server audit logging provides a chronological, tamper-evident record of all operations
executed against the cluster control plane. Audit logs document the identity of actors requesting actions,
the source IP addresses, the timestamps, the requested resources, the evaluation stages, and the execution
results. Because the Kubernetes API server processes all administrative interventions, deployment updates,
credential retrievals, and admission decisions, comprehensive audit logging represents an indispensable
requirement for threat detection and compliance.

An effective audit logging architecture defines a granular AuditPolicy that captures security-critical
actions at the RequestResponse level while omitting high-volume non-sensitive system chatter, sanitizes
sensitive Secret request payloads to prevent credential logging, streams audit events off-cluster in real
time to an immutable SIEM platform, configures real-time detection for anomalous administrative behaviors,
enforces 365-day retention, and activates native control plane logging in managed cloud clusters.

This checklist establishes mandatory controls for Kubernetes audit logging. Assessment procedures verify
that an AuditPolicy file is active on the API server, security-critical resources are audited at appropriate
stages, secrets data is masked at Metadata level, audit streams reach centralized SIEM collectors, alerts
fire on privilege escalations and exec calls, logs are retained immutably, and managed cloud control plane
logging is activated.

## Controls

### CTR-AUDIT-001 API Server Audit Logging Enablement and AuditPolicy Configuration

- **Requirement:** Kubernetes API servers MUST enable audit logging by specifying '--audit-policy-file' with an approved, hardened
  AuditPolicy. Audit logging MUST NOT be disabled, and the audit policy MUST capture all administrative, authentication,
  authorization, and resource modification events across all cluster namespaces.
- **Security Objective:** Ensure complete chronological visibility into all administrative actions and workload modifications
  executed against the cluster.
- **Risk:** Operating a cluster without audit logging leaves security teams entirely blind to unauthorized access, malicious
  configuration changes, credential abuse, and data exfiltration.
- **Applicability:** All Kubernetes control planes across self-hosted and cloud-managed environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In self-hosted clusters, inspect API server execution arguments in /etc/kubernetes/manifests/kube-apiserver.yaml:
     `grep -E '(--audit-policy-file|--audit-log-path)' /etc/kubernetes/manifests/kube-apiserver.yaml`
  2. Verify that the AuditPolicy file exists and is populated with valid YAML rules:
     `cat /etc/kubernetes/audit-policy.yaml | head -n 30`
  3. In managed clusters, verify that control plane audit logging is enabled via cloud provider CLI (e.g. AWS EKS, AKS, GKE).
- **Expected Result:** API server specifies --audit-policy-file; audit log path is configured; audit policy rules actively
  evaluate API requests.
- **Evidence:** API server manifest inspection transcript and audit policy YAML configuration document.
- **Remediation:** Enable '--audit-policy-file=/etc/kubernetes/audit-policy.yaml' and '--audit-log-
  path=/var/log/kubernetes/audit.log' in the API server static pod manifest. Restart kube-apiserver.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-AUDIT-002 Audit Stage and Level Granularity for Security-Critical Operations

- **Requirement:** The Kubernetes AuditPolicy MUST capture security-critical resource operations (authentication, authorization,
  roles, rolebindings, pod exec, and webhook configurations) at the 'RequestResponse' or 'Request' level at the 'ResponseComplete'
  stage, while capturing routine high-volume read operations (e.g. node heartbeats, endpointslices) at 'Metadata' or 'None'.
- **Security Objective:** Capture full contextual detail for high-risk operations while filtering out uninformative noise to
  manage log volume.
- **Risk:** Logging all cluster events at RequestResponse overwhelms log storage with gigabytes of repetitive node status updates,
  while logging high-risk events at Metadata omits the command arguments and user payloads needed to investigate breaches.
- **Applicability:** All Kubernetes AuditPolicy configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the cluster AuditPolicy rules governing RBAC and pod execution resources:
     `grep -A 10 -E 'resources:.*(roles|rolebindings|pods/exec)' /etc/kubernetes/audit-policy.yaml`
  2. Verify that rules targeting roles, rolebindings, and pods/exec specify 'level: RequestResponse' or 'level: Request'.
  3. Verify that high-volume read endpoints (e.g. /healthz, /readyz, node status) are configured with 'level: None'.
- **Expected Result:** AuditPolicy specifies RequestResponse or Request for security-critical resources; high-volume health checks
  and status heartbeats are suppressed or logged at Metadata.
- **Evidence:** AuditPolicy YAML manifest excerpt demonstrating rule stratification by resource criticality.
- **Remediation:** Update /etc/kubernetes/audit-policy.yaml to configure high-level audit rules for RBAC and exec resources, and
  Metadata/None rules for node status and health checks. Restart the API server.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-AUDIT-003 Sensitive Data Sanitization in Audit Records

- **Requirement:** Audit policies MUST configure explicit rules to sanitize and protect sensitive Secret and ConfigMap request and
  response bodies by logging them strictly at the 'Metadata' level ('level: Metadata'). Audit policies MUST NOT record plaintext
  password, token, or private key payloads in audit log files.
- **Security Objective:** Prevent sensitive credentials and cryptographic keys from leaking into audit log streams and centralized
  SIEM repositories.
- **Risk:** Logging Secret resources at RequestResponse level records full base64-encoded secret payloads in audit logs, exposing
  passwords and private keys to anyone with log read access.
- **Applicability:** All Kubernetes AuditPolicy configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the AuditPolicy file for rules governing 'secrets' and 'configmaps':
     `grep -B 2 -A 5 'resources:.*secrets' /etc/kubernetes/audit-policy.yaml`
  2. Verify that the rule for 'secrets' explicitly specifies 'level: Metadata'.
  3. Inspect recent audit log entries recording secret access to confirm that request and response bodies are omitted:
     `grep -i '"resource":"secrets"' /var/log/kubernetes/audit.log | grep -v '"requestObject":null'`
- **Expected Result:** AuditPolicy rules explicitly assign level: Metadata to Secret resources; audit log records for secrets
  contain metadata only with omitted requestObject payloads.
- **Evidence:** AuditPolicy configuration extract and sample audit log entries confirming absent secret payloads.
- **Remediation:** Add a rule to /etc/kubernetes/audit-policy.yaml specifying 'level: Metadata' for 'resources: ["secrets",
  "configmaps"]' prior to broader catch-all rules.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-3, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.1.1 — <https://asvs.owasp.org/>

### CTR-AUDIT-004 Tamper-Resistant Centralized Audit Log Streaming

- **Requirement:** Kubernetes audit logs MUST be streamed in real time to an off-cluster, centralized, tamper-resistant logging
  platform (such as an enterprise SIEM, Elasticsearch, or cloud log analytics) using the audit webhook backend or a dedicated log
  forwarding agent. Local host-only storage MUST NOT be the sole audit repository.
- **Security Objective:** Ensure log survivability and protect audit trails against local tampering or deletion by an attacker who
  compromises a master node.
- **Risk:** If audit logs remain stored solely on local node filesystems, an adversary who achieves root access on a control plane
  node can alter or delete the audit logs to erase evidence of the intrusion.
- **Applicability:** All Kubernetes clusters across self-hosted and cloud environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API server configuration for audit webhook backend or log shipper daemonsets:
     `grep -E '(--audit-webhook-config-file|--audit-webhook-mode)' /etc/kubernetes/manifests/kube-apiserver.yaml`
  2. Query the cluster for active log forwarding agents (such as Fluentbit, Vector, or Logstash):
     `kubectl get daemonsets -A -l 'app.kubernetes.io/name in (fluent-bit, vector, promtail)'`
  3. Query the central logging platform API to confirm active ingestion of Kubernetes audit events.
- **Expected Result:** Audit logs are actively forwarded to an off-cluster SIEM or log repository; local audit log retention is
  supplemented by centralized immutable storage.
- **Evidence:** Audit webhook configuration manifests, log shipper daemonset listings, and central log ingestion verification
  transcripts.
- **Remediation:** Configure '--audit-webhook-config-file' pointing to an external logging endpoint or deploy Fluent Bit as a
  DaemonSet to tail and ship /var/log/kubernetes/audit.log to the central SIEM.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-9, AU-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-AUDIT-005 Real-Time Detection and Alerting on High-Risk API Operations

- **Requirement:** The centralized security monitoring system MUST configure real-time alert rules for anomalous or high-risk
  Kubernetes API operations, including unauthorized pod exec commands ('pods/exec'), anonymous API requests, modifications to
  cluster-admin role bindings, deletion of audit configurations, and admission webhook mutations.
- **Security Objective:** Provide immediate notification to security operations teams upon detection of active exploitation or
  unauthorized control plane tampering.
- **Risk:** Passive logging without automated alerting allows attacker actions (such as interactive shell execution inside
  sensitive pods or granting cluster-admin to a compromised identity) to go unnoticed during an active incident.
- **Applicability:** All security monitoring and SIEM integrations with Kubernetes audit streams.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review SIEM alert rule configurations for Kubernetes audit events:
     `curl -s -H 'Authorization: Bearer <token>' https://<siem-api>/rules | jq '.[] | select(.name | test("Kubernetes Pod
     Exec|ClusterAdmin Binding"))'`
  2. Trigger a simulated high-risk event (e.g. executing a command in a non-production test pod):
     `kubectl exec -n test-namespace test-pod -- ls`
  3. Verify that the SIEM generates an alert corresponding to the executed event within 5 minutes.
- **Expected Result:** SIEM maintains active alert rules for high-risk Kubernetes API events; simulated test actions trigger
  alerts within SLA timeframes.
- **Evidence:** SIEM detection rule export manifests and alert notification transcripts from validation tests.
- **Remediation:** Configure alert rules in the central SIEM or Falco/Prometheus for high-risk verbs (e.g., 'create' on
  'pods/exec', modifications to 'clusterrolebindings', and requests from 'system:anonymous').
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-AUDIT-006 Audit Log Retention and Immutability Governance

- **Requirement:** Centralized Kubernetes audit logs MUST be retained for a minimum of 365 days in write-once-read-many (WORM) or
  immutable cloud storage buckets (such as AWS S3 Object Lock, Azure Blob Immutable Storage, or Google Cloud Storage bucket
  retention policies) to support retrospective forensic analysis and regulatory compliance.
- **Security Objective:** Protect audit history against premature deletion or retroactive tampering, satisfying compliance and
  forensic requirements.
- **Risk:** Without immutable retention, attackers who compromise administrative accounts can purge historical audit logs to
  conceal their initial entry point or persistence mechanisms.
- **Applicability:** All centralized audit log archives.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the cloud storage retention configuration for the audit log archive bucket:
     `aws s3api get-object-lock-configuration --bucket <audit-log-bucket>`
  2. Verify that Object Lock is enabled in Compliance mode with a retention duration of at least 365 days.
  3. Verify that lifecycle expiration policies do not delete audit archives prior to the 365-day threshold.
- **Expected Result:** Audit storage bucket enforces Object Lock or immutability with a retention duration >= 365 days; deletion
  by administrators is cryptographically prohibited.
- **Evidence:** Cloud storage bucket retention configuration documents and compliance archive audit records.
- **Remediation:** Enable S3 Object Lock in Compliance mode or Azure Blob immutability on the central audit log bucket,
  configuring a default retention period of 365 days.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-9, AU-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-AUDIT-007 Managed Kubernetes Audit Logging Architecture (EKS, AKS, GKE)

- **Requirement:** In managed cloud Kubernetes environments (AWS EKS, Azure AKS, Google GKE), control plane audit logging MUST be
  explicitly enabled across all available log categories (including API server, authenticator, controller manager, and scheduler
  logs) and routed to managed cloud log analytics workspaces with diagnostic streaming.
- **Security Objective:** Ensure complete control plane audit visibility in managed cloud clusters where customer access to master
  nodes is restricted.
- **Risk:** In managed clusters, master node logging is disabled by default to save costs; failing to enable it leaves
  organizations with zero visibility into control plane operations.
- **Applicability:** All managed cloud Kubernetes clusters (EKS, AKS, GKE).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS EKS, verify that control plane logging is enabled for all types (api, audit, authenticator, controllerManager,
     scheduler):
     `aws eks describe-cluster --name <cluster-name> --query 'cluster.logging.clusterLogging[*].types'`
  2. In Azure AKS, verify diagnostic settings streaming cluster audit logs to Log Analytics:
     `az monitor diagnostic-settings list --resource <aks-resource-id> | grep -i "kube-audit"`
  3. In Google GKE, verify that Cloud Audit Logs for Kubernetes are enabled in the Google Cloud console.
- **Expected Result:** Managed cluster configuration confirms all control plane logging categories (specifically audit and
  authenticator) are enabled ('true').
- **Evidence:** Cloud CLI command output demonstrating enabled cluster logging categories for the managed cluster.
- **Remediation:** Enable control plane logging via cloud CLI: 'aws eks update-cluster-config --name <cluster> --logging
  file://cluster-logging.json' or enable AKS diagnostic settings streaming kube-audit logs.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>
