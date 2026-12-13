# Cloud Workload Protection Checklist

## Metadata

- **Checklist ID:** CLD-WORKLOAD
- **Domain:** 07 · Cloud Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-21
- **Last Reviewed:** 2026-11-21
- **Review Frequency:** Annual
- **Applicable Environments:** Public, private, and hybrid cloud environments (AWS, Azure, GCP, and SaaS)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Cloud workloads—spanning virtual machines, managed Kubernetes clusters (AWS EKS, Azure AKS, Google Cloud GKE), standalone containers,
and serverless microservices—constitute the core execution engines of enterprise cloud applications. Traditional perimeter defenses
and static pre-deployment vulnerability scans are insufficient to protect active workloads against in-memory exploitation, zero-day
remote code execution (RCE), container breakouts, and unauthorized crypto-mining or data exfiltration. Attackers who compromise a
workload container frequently attempt privilege escalation to the underlying host kernel, lateral movement across the internal cluster
network, or access to cloud provider API credentials.
This checklist provides verifiable technical security requirements and assessment procedures for Cloud Workload Protection Platforms
(CWPP) and runtime defense across AWS, Azure, and Google Cloud Platform. It covers runtime behavioral threat detection, minimal
container base images, container registry vulnerability scanning, cryptographic image signing (Cosign/Sigstore), service mesh network
micro-segmentation, host-level File Integrity Monitoring (FIM), automated quarantine responses, and software supply chain security.

## 2. Scope

**In scope**

- Cloud Workload Protection Platforms (CWPP) across virtual machines, managed container clusters (EKS, AKS, GKE), and serverless.
- Container runtime isolation, Linux security profiles (seccomp, AppArmor), capabilities dropping, and non-root execution.
- Container image registries (AWS ECR, Azure Container Registry, GCP Artifact Registry) and continuous image scanning.
- Cryptographic provenance attestation, digital signatures (Cosign, Notation), and Kubernetes admission controller enforcement.
- Pod-to-pod and service-to-service micro-segmentation, Zero Trust service meshes (mTLS), and Kubernetes NetworkPolicies.
- Continuous File Integrity Monitoring (FIM) on system binaries, configuration paths, and container runtimes.
- Automated event-driven workload isolation, forensic memory capture, and rapid quarantine automation.
- Application dependency vulnerability management and Software Bill of Materials (SBOM) generation.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Effective cloud workload protection combines continuous runtime behavioral monitoring with preventative admission guardrails:

1. **Runtime Threat Detection (CWPP):** Continuous kernel-level telemetry (e.g., via eBPF or lightweight OS sensors) monitors process
   executions, socket connections, and system calls. CWPP solutions (AWS GuardDuty Runtime Monitoring, Microsoft Defender for Containers,
   GCP Security Command Center Event Threat Detection) detect anomalous activity such as reverse shells, unauthorized privilege
   escalation, or cryptocurrency miners.
2. **Hardened Minimal Container Profiles:** Workloads execute using minimal base images (distroless or scratch) lacking shell binaries
   (`/bin/sh`), package managers, or compilers. Container specifications enforce `runAsNonRoot: true`, drop all default Linux
   capabilities (`cap-drop: ALL`), and mount root filesystems as read-only.
3. **Cryptographic Supply Chain Admission:** Container images pushed to enterprise registries are scanned for CVEs, signed with
   cryptographic keys (Cosign/Sigstore), and accompanied by an SBOM. Admission controllers (OPA Gatekeeper, Kyverno, GCP Binary
   Authorization) strictly deny running unsigned or un-scanned images in production clusters.
4. **Zero Trust Workload Micro-Segmentation:** Inter-service communications require mutual TLS (mTLS) with cryptographically validated
   identities (SPIFFE/SPIRE). Default-deny network policies prevent east-west lateral movement between unrelated microservices.
5. **Automated Forensic Containment:** High-severity runtime threat detections trigger automated event-driven workflows that detach
   network interfaces, apply quarantine security groups, preserve memory dumps for forensic analysis, and terminate suspect containers.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud workload protection MUST:

1. **Verify CWPP Sensor Coverage:** Confirm that runtime threat detection sensors are deployed across 100% of compute nodes, EKS/AKS/GKE
   clusters, and supported serverless runtimes.
2. **Audit Container Manifests and Pod Security Standards:** Inspect Kubernetes workloads to verify enforcement of the Restricted
   Pod Security Standard (non-root users, capabilities dropped, read-only root filesystems).
3. **Inspect Registry Scanning and Signing Policies:** Verify that container registries perform automated vulnerability scans on image
   push and that admission controllers enforce image signatures before pod scheduling.
4. **Audit Service Mesh and Network Policies:** Verify that default-deny network policies are active in every Kubernetes namespace
   and that inter-service traffic is encrypted via mTLS.
5. **Inspect File Integrity Monitoring (FIM) Agents:** Verify that critical operating system directories (`/etc`, `/bin`, `/usr/bin`)
   are monitored for unauthorized modifications with real-time alerting.
6. **Evaluate Automated Quarantine Capabilities:** Test that security incident alerts trigger automated containment actions to
   isolate compromised workloads within established response time targets.
7. **Audit SBOM and Dependency Ingestion Gates:** Confirm that CI/CD pipelines generate SBOMs for every build artifact and enforce
   automated blocking of high-severity vulnerabilities.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-WORKLOAD-001 Cloud Workload Protection Platform (CWPP) Runtime Threat Detection

- **Requirement:** Organizations MUST deploy an enterprise Cloud Workload Protection Platform (CWPP) across 100% of virtual machine
  fleets, managed container clusters (AWS EKS, Azure AKS, GCP GKE), and serverless execution environments. The CWPP platform (AWS
  GuardDuty Runtime Monitoring, Microsoft Defender for Servers and Containers, Google Cloud Security Command Center Event Threat
  Detection, or approved third-party eBPF-based agent) MUST continuously monitor process execution trees, system calls, network sockets,
  and user sessions to detect runtime anomalies—including execution of reverse shells, unauthorized privilege escalation, cryptocurrency
  mining, container escapes, and sensitive credential file tampering.
- **Security Objective:** Provide real-time detection and alerting for active, in-flight security compromises occurring within running
  cloud compute workloads.
- **Risk:** Without runtime workload protection, attackers who successfully exploit an application vulnerability operate undetected
  within compute instances, establishing persistent backdoors and scraping cloud credentials without triggering perimeter alerts.
- **Applicability:** All virtual machines, container nodes, Kubernetes clusters, and serverless runtimes across all cloud accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify GuardDuty status and EKS/EC2 Runtime Monitoring:
     `aws guardduty list-detectors` and `aws guardduty get-detector --detector-id <id>`.
  2. Verify that `Features` includes `RUNTIME_MONITORING` with status `ENABLED` across all accounts.
  3. In Azure, verify Microsoft Defender for Containers and Servers enrollment: `az security assessment list`.
  4. In GCP, verify Security Command Center Event Threat Detection status: `gcloud scc sources list --organization=<org-id>`.
  5. Inspect central SIEM integration; verify that high-severity CWPP alerts trigger immediate SOC notifications within 5 minutes.
- **Expected Result:** CWPP runtime threat detection is active across 100% of compute assets and container clusters.
- **Evidence:** CWPP detector configuration exports, sensor daemonset status reports, and active threat alert integration logs.
- **Remediation:** Enable AWS GuardDuty Runtime Monitoring, Microsoft Defender for Containers, or GCP SCC Premium organization-wide
  (planning migration away from the deprecated SCC Enterprise tier ahead of its May 21, 2027 shutdown); automate sensor installation
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SI-4, IR-4, RA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-WORKLOAD-002 Container Workload Security and Minimal Base Image Governance

- **Requirement:** Containerized workloads running in cloud environments MUST be built from minimal, hardened base images (distroless,
  minimal Alpine, or scratch) stripped of package managers, interactive shells (`/bin/sh`, `/bin/bash`), and development utilities.
  Container specifications MUST enforce runtime security constraints aligned with the Kubernetes Restricted Pod Security Standard:
  (1) `runAsNonRoot: true` with an explicit non-zero UID/GID; (2) `allowPrivilegeEscalation: false`; (3) `readOnlyRootFilesystem: true`
  (using ephemeral emptyDir mounts for necessary temporary files); (4) drop all default Linux capabilities (`capabilities.drop: ALL`)
  permitting only strictly justified additions; and (5) default seccomp profile `RuntimeDefault`.
- **Security Objective:** Minimize the local container attack surface, prevent privilege escalation to root, and prevent attackers
  from writing malicious binaries or executing interactive shells inside compromised containers.
- **Risk:** Running containers as root with full capabilities and writeable root filesystems allows attackers exploiting an application
  vulnerability to easily execute package managers, install rootkits, and escalate privileges to escape the container onto the host.
- **Applicability:** All containerized applications, microservices, and Kubernetes pod deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect container definitions in Kubernetes manifests or Helm charts across all namespaces.
  2. Verify that Pod securityContext enforces `runAsNonRoot: true` and `seccompProfile.type: RuntimeDefault`.
  3. Verify that Container securityContext enforces `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, and
     `capabilities.drop: ALL`.
  4. In AWS EKS, Azure AKS, or GCP GKE, verify admission controller enforcement:
     `kubectl get ns` and inspect pod-security enforcement labels.
  5. Confirm that production namespaces have the enforce label set to `restricted`.
- **Expected Result:** 100% of production workloads enforce the Kubernetes Restricted Pod Security Standard; no root containers execute.
- **Evidence:** Pod Security admission label query outputs, deployment manifest securityContext audits, and admission failure logs.
- **Remediation:** Update container Dockerfiles to use distroless base images and declare `USER nonroot`; update Kubernetes deployment
  templates to include mandatory securityContext blocks; enforce Pod Security Standards via namespace labels.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-WORKLOAD-003 Container Registry Vulnerability Scanning and Cryptographic Image Signing

- **Requirement:** Organizations MUST maintain private container registries (AWS ECR, Azure Container Registry, GCP Artifact Registry)
  with automated vulnerability scanning enabled on image push and continuous scanning for newly published CVEs. Container images MUST
  be cryptographically signed during CI/CD build pipelines using keyless or KMS-backed signing frameworks (Cosign, Sigstore, Notary).
  Kubernetes clusters MUST deploy admission controllers (Open Policy Agent Gatekeeper, Kyverno, or GCP Binary Authorization) configured
  to reject any container image that: (1) originates from an unapproved or public registry; (2) contains unaddressed Critical or High
  vulnerabilities; or (3) lacks a verified cryptographic signature from an authorized corporate signing identity.
- **Security Objective:** Guarantee software supply chain integrity, prevent unauthorized or tampered container images from executing,
  and eliminate known vulnerabilities before deployment.
- **Risk:** Permitting deployment of unsigned images or pulling unvetted images directly from public registries introduces known
  backdoors, vulnerable dependencies, and malicious supply chain implants into production clusters.
- **Applicability:** All container images, registries, and Kubernetes cluster admission controllers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS ECR, verify repository scanning configuration: `aws ecr describe-repositories` confirms `scanOnPush: true` and continuous
     enhanced scanning via AWS Inspector.
  2. In Azure Container Registry, verify image scan status and Microsoft Defender for Containers integration:
     `az acr check-health --name <registry>`.
  3. In GCP, verify Artifact Registry vulnerability scanning and Binary Authorization:
     `gcloud container binauthz policy export`.
  4. Inspect cluster admission controller (e.g., Kyverno or Gatekeeper) cluster policies;
     verify rule requiring Cosign signature verification.
  5. Perform a test deployment of an unsigned container image in a staging cluster; confirm the admission controller blocks pod creation.
- **Expected Result:** Registries continuously scan images; admission controllers strictly deny unsigned or vulnerable container images.
- **Evidence:** Container registry scanning settings, Binary Authorization / Gatekeeper policy manifests, and admission denial logs.
- **Remediation:** Enable continuous vulnerability scanning in ECR/ACR/Artifact Registry; integrate Cosign signing into CI/CD pipelines;
  deploy Kyverno or Binary Authorization to enforce signature verification.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SI-2, SI-7, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-WORKLOAD-004 Workload Network Micro-segmentation and Service Mesh Security

- **Requirement:** Cloud container clusters and microservice architectures MUST implement granular network micro-segmentation at the pod
  and service layer. Clusters MUST: (1) enforce default-deny egress and ingress Kubernetes NetworkPolicies across all namespaces; (2)
  explicitly whitelist required inter-service communication ports and endpoints; and (3) utilize an enterprise service mesh (e.g.,
  Istio, Linkerd, AWS App Mesh) or CNI network policy engine (e.g., Cilium) enforcing mutual TLS (mTLS) with cryptographic identity
  attestation (SPIFFE/SPIRE). Microservices MUST NOT be able to establish arbitrary east-west connections across namespace boundaries.
- **Security Objective:** Prevent lateral movement between microservices in the event of a single container compromise and enforce
  strong cryptographic identity and transport encryption on all internal service-to-service traffic.
- **Risk:** Flat cluster networking allows an attacker who compromises a single front-end container to communicate unimpeded with
  internal databases, sensitive payment microservices, and cluster management APIs across all namespaces.
- **Applicability:** All managed Kubernetes clusters, microservices, and distributed cloud applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active Kubernetes NetworkPolicies: `kubectl get networkpolicies -A`.
  2. Verify that every application namespace contains a default-deny policy for both ingress and egress
     (policyTypes including both Ingress and Egress).
  3. Inspect service mesh configuration (e.g., Istio PeerAuthentication): `kubectl get peerauthentications -A`.
  4. Verify that `mtls.mode` is set to `STRICT` across the root mesh namespace (`istio-system`), requiring mTLS for all pod traffic.
  5. Perform an unauthorized cross-namespace connection test (e.g., `curl` between pods in separate namespaces lacking an allow rule);
     verify that the connection is dropped.
- **Expected Result:** Default-deny network policies are active in all namespaces; service mesh enforces strict mTLS for inter-pod calls.
- **Evidence:** Kubernetes NetworkPolicy manifests, PeerAuthentication configuration exports, and network denial test logs.
- **Remediation:** Deploy baseline default-deny NetworkPolicies across all application namespaces; configure explicit egress/ingress
  allow rules per microservice; enforce strict mTLS in service mesh root settings.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, SC-8, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-WORKLOAD-005 File Integrity Monitoring (FIM) and System Binary Protection

- **Requirement:** Organizations MUST deploy continuous File Integrity Monitoring (FIM) across all cloud virtual machines and container
  host operating systems. The FIM agent (e.g., OSSEC, Wazuh, Tripwire, Microsoft Defender for Servers FIM, or cloud native audit daemons)
  MUST monitor critical system directories—including `/etc`, `/bin`, `/sbin`, `/usr/bin`, `/boot`, and Windows `System32`—for
  unauthorized file modifications, creation of suspicious binaries, alteration of security configuration files, or modification of
  system daemon definitions (`systemd` unit files). FIM alerts MUST be streamed in real time to the centralized SIEM.
- **Security Objective:** Detect unauthorized persistence mechanisms, rootkit installation, trojaned system binaries, and unauthorized
  configuration drift on cloud host operating systems.
- **Risk:** Attackers gaining administrative access to cloud instances frequently modify system binaries or add cron jobs/systemd units
  to establish persistent command-and-control access that survives simple reboots.
- **Applicability:** All cloud virtual machine instances, container host nodes, and persistent compute environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify FIM agent installation and active daemon status across compute instances: `systemctl status wazuh-agent` or `ossec-control`.
  2. In Azure, verify Defender for Servers File Integrity Monitoring configuration:
     `az security assessment list`.
  3. Inspect monitored path definitions; verify that `/etc/pam.d`, `/etc/shadow`, `/etc/ssh`, and `/bin` are actively monitored.
  4. Perform an authorized validation test: create a benign temporary file in `/etc/cron.d/test-fim`.
  5. Verify that the FIM system detects the file creation within 60 seconds and dispatches an alert to the SIEM.
- **Expected Result:** FIM is operational on all compute hosts; unauthorized file changes in system paths trigger immediate alerts.
- **Evidence:** FIM agent configuration files, real-time alert logs, and test file modification incident transcripts.
- **Remediation:** Install and configure standardized FIM agents on all golden images; integrate FIM alert pipelines with enterprise
  SIEM; lock down critical directory permissions using read-only mounts or MAC policies.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SI-7, CM-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-WORKLOAD-006 Automated Threat Remediation and Workload Quarantine Workflows

- **Requirement:** Security engineering teams MUST implement automated, event-driven incident containment workflows for high-severity
  workload compromises. When CWPP or runtime security tooling emits a verified critical alert (e.g., active C2 beaconing, rootkit
  installation, credential harvesting), automated serverless workflows (AWS EventBridge + Systems Manager/Lambda, Azure Logic Apps,
  GCP Eventarc + Cloud Functions) MUST: (1) detach the workload from production network routing by attaching a quarantine security group
  or isolating network policy; (2) capture an automated snapshot of instance memory and attached block storage for forensic analysis;
  (3) revoke associated temporary IAM credentials; and (4) terminate or preserve the container/VM according to incident response policy.
- **Security Objective:** Minimize attacker dwell time by automatically severing compromised workloads from corporate networks within
  seconds, preventing lateral movement and data exfiltration while preserving forensic evidence.
- **Risk:** Manual containment procedures involve significant delays while analysts triage tickets, providing adversaries sufficient time
  to dump credentials, move laterally to adjacent databases, and delete system logs.
- **Applicability:** All cloud compute workloads, virtual machines, and container clusters.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automated incident response event rules in AWS EventBridge, Azure Logic Apps, or GCP Eventarc.
  2. Verify that automated quarantine handlers are mapped to critical CWPP finding types (e.g., `Execution:Runtime/ReverseShell`).
  3. Review the containment automation script; verify that it executes: (a) network isolation, (b) disk/memory snapshot, and
     (c) IAM credential invalidation.
  4. Perform an authorized end-to-end simulation in an isolated staging environment using an approved canary finding.
  5. Confirm that the test instance is isolated and snapshot captured within 90 seconds of finding emission.
- **Expected Result:** Automated quarantine workflows execute successfully upon critical alerts, isolating compromised assets rapidly.
- **Evidence:** EventBridge/Logic App workflow definitions, quarantine automation scripts, and simulation execution audit logs.
- **Remediation:** Deploy automated incident containment playbooks using cloud-native serverless orchestrators; test quarantine security
  groups in staging environments; establish automated forensic snapshot routines.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, IR-4, SI-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-WORKLOAD-007 Serverless Workload Integrity and Dependency Supply Chain Governance

- **Requirement:** Organizations MUST govern serverless application packages and microservice dependencies throughout the CI/CD pipeline.
  Build pipelines MUST: (1) generate a comprehensive Software Bill of Materials (SBOM) in SPDX or CycloneDX format for every application
  release; (2) execute automated Software Composition Analysis (SCA) to identify vulnerable, outdated, or malicious third-party open-source
  dependencies; (3) enforce automated build gates that break deployments upon discovery of unpatched Critical CVEs; (4) pin dependency
  versions using cryptographic checksums (e.g., lockfiles, hashes); and (5) scan serverless deployment zip/container packages prior to
  uploading to cloud runtimes.
- **Security Objective:** Prevent vulnerable, compromised, or malicious third-party dependencies and supply chain attacks from being
  packaged and deployed into production cloud serverless environments.
- **Risk:** Modern cloud applications rely on hundreds of third-party libraries; an unvetted malicious package or critical vulnerability
  (e.g., Log4Shell) in a serverless function grants attackers instantaneous remote access.
- **Applicability:** All serverless functions, containerized microservices, and application deployment pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions for serverless and container builds (e.g., GitHub Actions, GitLab CI).
  2. Verify that build workflows execute automated SCA scanners (e.g., Snyk, Trivy, Dependabot) and generate CycloneDX/SPDX SBOMs.
  3. Verify that CI/CD pipelines enforce automated blocking gates for dependencies with Critical or High severity vulnerabilities.
  4. Inspect package lockfiles (e.g., `package-lock.json`, `poetry.lock`, `go.sum`); verify cryptographic integrity hashes are pinned.
  5. Verify that Lambda/Function code packages deployed to cloud runtimes match the cryptographic hash generated by the approved pipeline.
- **Expected Result:** CI/CD pipelines enforce automated SBOM generation, dependency vulnerability
  blocking, and cryptographic hash verification.
- **Evidence:** CI/CD pipeline configuration files, SBOM artifact archives, and vulnerability scan report outputs.
- **Remediation:** Integrate automated SCA tools into CI/CD build stages; configure pipeline failure thresholds on Critical CVEs; mandate
  cryptographic checksum verification in package managers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SA-10, SA-11, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-WORKLOAD-001 | Cloud Workload Protection Platform (CWPP) Runtime Threat Detection | Required | NOT-TESTED | | | | |
| CLD-WORKLOAD-002 | Container Workload Security and Minimal Base Image Governance | Required | NOT-TESTED | | | | |
| CLD-WORKLOAD-003 | Container Registry Vulnerability Scanning and Cryptographic Image Signing | Required | NOT-TESTED | | | | |
| CLD-WORKLOAD-004 | Workload Network Micro-segmentation and Service Mesh Security | Required | NOT-TESTED | | | | |
| CLD-WORKLOAD-005 | File Integrity Monitoring (FIM) and System Binary Protection | Required | NOT-TESTED | | | | |
| CLD-WORKLOAD-006 | Automated Threat Remediation and Workload Quarantine Workflows | Recommended | NOT-TESTED | | | | |
| CLD-WORKLOAD-007 | Serverless Workload Integrity and Dependency Supply Chain Governance | Required | NOT-TESTED | | | | |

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

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- AWS Security Documentation — <https://docs.aws.amazon.com/security/> — PROPRIETARY
- Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/> —
  MICROSOFT-PROPRIETARY
- Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices> — PROPRIETARY

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
