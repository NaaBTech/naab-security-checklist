# Runtime Threat Detection Checklist

## Metadata

- **Checklist ID:** CTR-THREAT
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

Runtime threat detection provides the final defensive layer for containerised workloads, detecting and
intercepting malicious activity that bypasses build-time image scanning, admission control policies, and
network boundaries. Because container processes share the underlying host Linux kernel, runtime monitoring
engines leverage extended Berkeley Packet Filter (eBPF) programs or kernel tracepoints to inspect system
calls (syscalls) in real time with near-zero performance overhead.

A mature container runtime security program deploys CNCF-graduated or enterprise engines such as Falco or
Tetragon to detect anomalies in process execution, file integrity, network sockets, and container isolation
primitives. Key detections identify interactive shell spawning in production pods, outbound reverse shells,
unexpected package manager invocations, container escape maneuvers, tampering with sensitive host paths
(such as /etc/shadow or node certificates), and automated incident containment workflows.

This checklist establishes mandatory controls for Kubernetes and container runtime threat detection.
Assessment procedures verify that an eBPF or kernel tracepoint monitoring agent runs across all worker
nodes, rules detect shell spawning and reverse connections, foreign binary execution is intercepted,
container breakout attempts trigger immediate alerts, file integrity monitoring protects node paths,
automated response mechanisms isolate compromised pods, and rules undergo attack simulation testing.

## 2. Scope

**In scope**

- Kernel-Level Runtime Threat Detection Engine Deployment (Falco or Tetragon) (`CTR-THREAT-001`)
- Detection of Interactive Shell Spawning and Remote Reverse Shells (`CTR-THREAT-002`)
- Detection of Unexpected Binary Execution and Package Manager Invocation (`CTR-THREAT-003`)
- Detection of Container Escape and Kernel Exploitation Behaviors (`CTR-THREAT-004`)
- File Integrity and Sensitive Host File Access Monitoring (`CTR-THREAT-005`)
- Real-Time Incident Response and Automated Workload Isolation (`CTR-THREAT-006`)
- Continuous Threat Rule Tuning, Testing, and Attack Simulation (`CTR-THREAT-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All Kubernetes worker nodes and container runtime hosts.
- All production application containers.
- All running container workloads in production.
- All Kubernetes worker nodes and container runtimes.
- All Kubernetes worker nodes and infrastructure pods.
- All production Kubernetes clusters.
- All container runtime threat detection deployments.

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

### CTR-THREAT-001 Kernel-Level Runtime Threat Detection Engine Deployment (Falco or Tetragon)

- **Requirement:** All Kubernetes worker nodes and standalone container hosts MUST deploy a kernel-level runtime threat detection
  engine (such as CNCF Falco 0.35+ or Tetragon 0.10+) leveraging modern eBPF probe drivers to monitor system calls and container
  activity in real time. Host nodes MUST satisfy eBPF prerequisites (Linux kernel 5.8+ recommended for CO-RE ring buffers, or kernel
  5.2+ with CONFIG_DEBUG_INFO_BTF=y; CONFIG_BPF=y, CONFIG_BPF_SYSCALL=y, and CONFIG_BPF_JIT=y enabled in kernel configuration).
  The runtime security daemon MUST be deployed as a DaemonSet across all nodes.
- **Security Objective:** Achieve real-time visibility into process execution, network connections, and filesystem modifications
  across all running containers.
- **Risk:** Without kernel-level runtime monitoring, in-memory exploits, zero-day container escapes, and post-exploitation command
  execution occur entirely undetected by static security scanners.
- **Applicability:** All Kubernetes worker nodes and container runtime hosts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for active runtime security DaemonSets (e.g. Falco or Tetragon):
     `kubectl get daemonsets -A -l 'app.kubernetes.io/name in (falco, tetragon)' -o custom-
     columns=NAME:.metadata.name,DESIRED:.status.desiredNumberScheduled,READY:.status.numberReady`
  2. Verify that the number of ready runtime agent pods equals the total number of worker nodes in the cluster.
  3. Verify kernel version (>= 5.8) and BTF support on worker nodes:
     `uname -r; ls -l /sys/kernel/btf/vmlinux 2>/dev/null`
  4. Inspect runtime agent pod logs to verify successful eBPF driver initialization without kernel attachment errors:
     `kubectl logs -n falco -l app.kubernetes.io/name=falco --tail=50 | grep -i 'driver'`
- **Expected Result:** Runtime security DaemonSet is active; ready pod count matches worker node count; eBPF BTF and ring buffer
  prerequisites are satisfied; eBPF probe driver is successfully loaded.
- **Evidence:** Kubectl get daemonset output, BTF verification transcripts, and runtime agent startup log records.
- **Remediation:** Deploy Falco or Tetragon via official Helm charts configured with modern eBPF driver mode across all cluster
  nodes. Ensure kernel BTF support is enabled (`CONFIG_DEBUG_INFO_BTF=y`) on host worker node images.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-4, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-THREAT-002 Detection of Interactive Shell Spawning and Remote Reverse Shells

- **Requirement:** Runtime security rules MUST detect and immediately alert on the spawning of interactive shell binaries (such as
  /bin/sh, /bin/bash, /bin/zsh) inside production application containers, and MUST alert on outbound network connections initiated
  by shell or scripting interpreters (reverse shell detection).
- **Security Objective:** Identify active attacker intrusions and command-and-control establishment within production workloads.
- **Risk:** Interactive shells are almost never required for automated microservice execution in production; an interactive shell
  execution indicates remote code execution exploitation or unauthorized operator debugging.
- **Applicability:** All production application containers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that the active Falco or Tetragon rule set includes shell spawning and reverse shell detection rules:
     `kubectl get configmap -n falco falco-rules -o yaml | grep -A 10 'run_shell_in_container'`
  2. Execute a test shell command inside a designated test application container in a non-production namespace:
     `kubectl exec -n test-namespace <test-pod> -- /bin/sh -c 'whoami'`
  3. Verify that the runtime detection agent generates a Critical or Warning alert capturing the container ID, pod name, and
     executed binary.
- **Expected Result:** Runtime security agent logs an alert for the shell execution event; alert output details pod name,
  namespace, process name, and user ID.
- **Evidence:** Falco or Tetragon alert log records demonstrating capture of the test shell spawning event.
- **Remediation:** Enable the default Falco rule 'Run shell in container' and configure notification sinks (Slack, SIEM, or
  PagerDuty) via Falcosidekick.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-THREAT-003 Detection of Unexpected Binary Execution and Package Manager Invocation

- **Requirement:** Runtime threat detection systems MUST alert on the execution of binaries that are foreign to the normal
  application profile, including package management utilities (apt, dpkg, yum, apk), network reconnaissance tools (nmap, netcat,
  tcpdump, curl, wget), and compilation utilities inside running containers.
- **Security Objective:** Detect post-exploitation adversary activity, including downloading external payloads and installing
  unauthorized tools inside containers.
- **Risk:** Attackers compromising a web application frequently use package managers or curl/wget to download backdoors,
  cryptocurrency miners, or network scanners into the container.
- **Applicability:** All running container workloads in production.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect runtime rules governing package manager execution and network tool usage in containers:
     `kubectl get configmap -n falco falco-rules -o yaml | grep -E '(package_mgmt_binaries|network_tool_binaries)'`
  2. Execute a simulated package manager probe inside a test container:
     `kubectl exec -n test-namespace <test-pod> -- which apt-get 2>&1`
  3. Verify that the runtime agent records an alert for package management binary invocation.
- **Expected Result:** Runtime agent generates an alert for package manager execution or reconnaissance tool invocation within
  application containers.
- **Evidence:** Audit log extracts from runtime threat detection engine showing alerts for foreign binary execution.
- **Remediation:** Enable Falco rules 'Package management process launched in container' and 'Network reconnaissance activity
  detected'. Use minimal base images (Distroless) that omit these utilities.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-THREAT-004 Detection of Container Escape and Kernel Exploitation Behaviors

- **Requirement:** Runtime security monitoring MUST detect indicators of container breakout and privilege escalation attempts,
  including unauthorized mounting of host filesystems, modification of cgroup hierarchies, loading of kernel modules
  ('init_module' or 'finit_module'), and manipulation of namespace boundaries via 'setns' or 'unshare'.
- **Security Objective:** Detect and prevent container escape techniques that allow adversaries to breach the container isolation
  boundary and compromise the host node.
- **Risk:** Container breakout exploits (such as exploiting CVEs in runc, containerd, or the Linux kernel) rely on specific system
  calls to escalate to host root.
- **Applicability:** All Kubernetes worker nodes and container runtimes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect runtime security rules for kernel module loading and namespace escape detection:
     `kubectl get configmap -n falco falco-rules -o yaml | grep -E '(load_kernel_module|change_thread_namespace)'`
  2. Verify that rules alert on any container process invoking 'setns', 'unshare', or mounting sensitive host directories (/proc,
     /sys).
  3. Confirm that alert severity is configured as Emergency or Critical for container escape signatures.
- **Expected Result:** Runtime rules specifically detect kernel module loading and namespace manipulation from within container
  boundaries; alerts report at Critical severity.
- **Evidence:** Configuration rules from runtime detection engines and test alert execution transcripts.
- **Remediation:** Activate Falco core rules including 'Kernel module injection detected', 'Namespace change detected', and
  'Sensitive mount attempt'.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-4, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-THREAT-005 File Integrity and Sensitive Host File Access Monitoring

- **Requirement:** Runtime monitoring engines MUST detect unauthorized read, write, or permission change attempts directed at
  sensitive host and container configuration paths, including /etc/shadow, /etc/passwd, /etc/kubernetes, /root/.ssh, and node PKI
  certificate directories.
- **Security Objective:** Protect node credential stores and cluster configuration files against unauthorized tampering and theft.
- **Risk:** An attacker who achieves command execution inside a container or escapes to the host will attempt to harvest
  credentials from /etc/shadow or steal node kubelet tokens from /var/lib/kubelet.
- **Applicability:** All Kubernetes worker nodes and infrastructure pods.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active file integrity rules in Falco or Tetragon configurations:
     `kubectl get configmap -n falco falco-rules -o yaml | grep -E '(read_sensitive_file|modify_binary_dirs)'`
  2. Verify that rules monitor critical paths (/etc/shadow, /etc/kubernetes/pki, /root/.ssh).
  3. Attempt to read /etc/shadow from an unprivileged container process in a test environment to confirm alert generation.
- **Expected Result:** Runtime agent generates immediate alerts upon any unauthorized attempt to read or modify sensitive
  credential or PKI files.
- **Evidence:** Runtime detection rule definitions and test event alert logs for sensitive file access attempts.
- **Remediation:** Enable Falco rules 'Read sensitive file untrusted' and 'Write below etc'. Configure SIEM alerts for any process
  reading host credentials.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-4, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-THREAT-006 Real-Time Incident Response and Automated Workload Isolation

- **Requirement:** Runtime threat detection systems MUST integrate with incident response automation frameworks (such as
  Falcosidekick with response actions, Kubernetes operators, or SOAR playbooks) to execute rapid automated containment actions
  upon high-confidence critical alerts, including isolating compromised pods via quarantine network policies or cordoning affected
  nodes.
- **Security Objective:** Minimize attacker dwell time and contain security breaches automatically before human operators can
  respond.
- **Risk:** Manual incident response often requires tens of minutes or hours, allowing attackers to exfiltrate databases or expand
  laterally across the cluster before containment occurs.
- **Applicability:** All production Kubernetes clusters.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect Falcosidekick or response automation configurations for automated mitigation actions:
     `kubectl get deployment -n falco falcosidekick -o yaml | grep -A 10 'FALCOSIDEKICK_RESPONSE'`
  2. Verify that automated response rules are configured to apply a quarantine NetworkPolicy or terminate pods upon confirmed
     reverse shell alerts.
  3. Review recent incident response audit logs to confirm execution of automated response actions during drills.
- **Expected Result:** Automated response framework is configured; critical alerts trigger automated containment (pod isolation,
  termination, or node cordon).
- **Evidence:** Response framework YAML configuration files and incident containment execution audit logs.
- **Remediation:** Deploy Falcosidekick configured with response actions or integrate runtime alert webhooks with an automated
  incident response workflow to quarantine compromised pods.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-THREAT-007 Continuous Threat Rule Tuning, Testing, and Attack Simulation

- **Requirement:** Runtime security detection rules MUST be continuously tested, validated, and tuned using simulated attack
  scenarios (such as Stratus Red Team or open-source adversary emulation tools). Organizations MUST execute regular simulation
  drills to verify detection coverage, validate alert pipelines, and eliminate false positives.
- **Security Objective:** Ensure runtime detection capabilities remain effective against evolving attack techniques and maintain
  high operational reliability.
- **Risk:** Untested detection rules frequently fail to fire due to subtle rule logic errors or syntax drift, leaving security
  operations unaware of detection blind spots until a real breach occurs.
- **Applicability:** All container runtime threat detection deployments.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review runtime threat detection testing procedures and quarterly attack simulation schedules.
  2. Execute a simulated attack technique against a test cluster node using an adversary simulation tool (e.g. Stratus Red Team):
     `stratus arm --technique k8s.persistence.privileged-daemonset`
  3. Verify that the runtime detection engine successfully detected the simulated activity and generated an alert in the central
     dashboard.
- **Expected Result:** Simulated attacks consistently trigger appropriate runtime security alerts; quarterly testing reports
  document detection coverage and rule tuning.
- **Evidence:** Adversary emulation test reports, rule validation test transcripts, and detection tuning change tickets.
- **Remediation:** Establish a quarterly adversary simulation testing program using Stratus Red Team. Track detection coverage
  against the MITRE ATT&CK for Containers matrix and tune rule logic.
- **References:** Falco Documentation — <https://falco.org/docs/>; CIS Kubernetes Benchmark —
  <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CA-7, IR-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-THREAT-001 | Kernel-Level Runtime Threat Detection Engine Deployment (Falco or Tetragon) | Required | NOT-TESTED | | | | |
| CTR-THREAT-002 | Detection of Interactive Shell Spawning and Remote Reverse Shells | Required | NOT-TESTED | | | | |
| CTR-THREAT-003 | Detection of Unexpected Binary Execution and Package Manager Invocation | Required | NOT-TESTED | | | | |
| CTR-THREAT-004 | Detection of Container Escape and Kernel Exploitation Behaviors | Required | NOT-TESTED | | | | |
| CTR-THREAT-005 | File Integrity and Sensitive Host File Access Monitoring | Required | NOT-TESTED | | | | |
| CTR-THREAT-006 | Real-Time Incident Response and Automated Workload Isolation | Recommended | NOT-TESTED | | | | |
| CTR-THREAT-007 | Continuous Threat Rule Tuning, Testing, and Attack Simulation | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- Falco Documentation — <https://falco.org/docs/> — APACHE-2.0
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
