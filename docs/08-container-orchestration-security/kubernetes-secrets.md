# Kubernetes Secrets Checklist

**Checklist ID:** CTR-SECRETS
**Domain:** 08 · Container & Orchestration Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Kubernetes Secret objects store and manage sensitive data such as API tokens, passwords, cryptographic
keys, and certificates required by cluster workloads. In native Kubernetes, Secrets are merely base64-encoded
rather than cryptographically encrypted by default. Storing plaintext secrets in etcd or passing them
insecurely into application containers exposes an organization's most critical credentials to cluster
operators, backup archives, process inspection tools, and log aggregators.

A robust Kubernetes secret management architecture enforces envelope encryption at rest in etcd using
customer-managed cloud KMS keys, integrates with external secrets managers (such as HashiCorp Vault, AWS
Secrets Manager, or Azure Key Vault) via the Secrets Store CSI Driver or External Secrets Operator, mounts
secrets as memory-backed filesystem volumes rather than environment variables, protects static credentials
with immutability, governs automated rotation, and prevents secrets from entering Git repositories.

This checklist establishes mandatory controls for Kubernetes secret management. Assessment procedures
verify that etcd envelope encryption is active with customer KMS keys, external secret vaults are integrated,
workload credentials are provided via tmpfs-backed volume mounts rather than environment variables, static
secrets enforce immutability, rotation schedules are documented, and automated pipeline scanners block
unencrypted secret commits.

## Controls

### CTR-SECRETS-001 etcd Secret Encryption at Rest with Customer-Managed KMS Keys

- **Requirement:** Kubernetes API servers MUST configure envelope encryption for Secret resources stored in etcd by specifying an
  'EncryptionConfiguration' file utilizing cloud KMS providers (AWS KMS, Azure Key Vault, Google Cloud KMS) or an AES-GCM
  provider. Unencrypted or raw base64-encoded secret storage in etcd MUST NOT be permitted.
- **Security Objective:** Protect sensitive application credentials and cryptographic keys against unauthorized extraction from
  raw etcd backups or disks.
- **Risk:** If secrets in etcd are unencrypted, an attacker who obtains a snapshot of the etcd database, accesses the underlying
  storage volume, or compromises the etcd process can extract all passwords, tokens, and certificates in plaintext.
- **Applicability:** All Kubernetes control planes across self-hosted and cloud-managed environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In self-hosted clusters, inspect API server encryption provider configuration in /etc/kubernetes/manifests/kube-
     apiserver.yaml:
     `grep -E '--encryption-provider-config' /etc/kubernetes/manifests/kube-apiserver.yaml`
  2. Inspect the EncryptionConfiguration file to verify that 'kms' or 'aescbc'/'aesgcm' is listed before the 'identity' provider
     under resources for 'secrets':
     `grep -A 10 'resources:' /etc/kubernetes/encryption-config.yaml`
  3. In managed clusters (EKS, AKS, GKE), verify customer-managed KMS envelope encryption status via cloud CLI:
     `aws eks describe-cluster --name <cluster-name> --query 'cluster.encryptionConfig'`
- **Expected Result:** API server specifies an encryption provider configuration; KMS or AES-GCM is active for secrets; cloud CLI
  confirms customer-managed key encryption is enabled.
- **Evidence:** EncryptionConfiguration YAML manifest excerpt or cloud provider cluster encryption API response.
- **Remediation:** Configure an EncryptionConfiguration with KMS or AES-GCM and restart kube-apiserver. In managed clusters,
  enable secret envelope encryption with a customer KMS key during cluster provisioning.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>

### CTR-SECRETS-002 External Secrets Integration via Secrets Store CSI Driver or ESO

- **Requirement:** Production workloads MUST retrieve sensitive credentials, database passwords, and API tokens from dedicated
  enterprise secrets vaults (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, Google Secret Manager) via the Secrets Store
  CSI Driver or External Secrets Operator (ESO), rather than storing static secrets manually in Kubernetes manifests.
- **Security Objective:** Centralize secrets management, enforce organizational access policies, and avoid duplicating credentials
  across static cluster manifests.
- **Risk:** Manually managing secrets in Kubernetes manifests leads to configuration drift, stale credentials, lack of centralized
  rotation, and increased risk of secret leakage in git repositories.
- **Applicability:** All production Kubernetes workloads consuming external service credentials.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for active Secrets Store CSI Driver or External Secrets Operator deployments:
     `kubectl get pods -A -l 'app.kubernetes.io/name in (secrets-store-csi-driver, external-secrets)'`
  2. Verify that application namespaces utilize SecretProviderClass or ExternalSecret resources:
     `kubectl get secretproviderclasses,externalsecrets -A`
  3. Confirm that credentials synchronize dynamically from the external vault without requiring hardcoded values in Helm values.
- **Expected Result:** External secrets operator or CSI driver is deployed and healthy; workloads sync credentials dynamically
  from enterprise vaults.
- **Evidence:** Kubectl get outputs demonstrating running secrets operators and active SecretProviderClass/ExternalSecret
  resources.
- **Remediation:** Deploy the Secrets Store CSI Driver or External Secrets Operator via Helm. Configure SecretProviderClass
  resources pointing to enterprise cloud vaults.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, IA-2, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### CTR-SECRETS-003 Secret Volume Mounting Over Insecure Environment Variable Injection

- **Requirement:** Secrets provided to container workloads MUST be mounted as temporary filesystem volumes rather than injected as
  plaintext environment variables ('env' or 'envFrom'). Container pod specifications MUST NOT pass sensitive credentials through
  environment variables.
- **Security Objective:** Prevent accidental disclosure of secrets through process table inspection, crash dump reports,
  application error logs, and child process inheritance.
- **Risk:** Environment variables are visible in plaintext to all processes running in the container, appear in
  '/proc/<pid>/environ', are inherited by untrusted child processes, and frequently leak into application crash dumps and
  centralized log aggregators.
- **Applicability:** All Kubernetes workloads consuming sensitive credentials.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query running application pods for secrets injected via environment variables:
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.containers[].env[]?.valueFrom.secretKeyRef != null or
     .spec.containers[].envFrom[]?.secretRef != null) | "\(.metadata.namespace)/\(.metadata.name)"'`
  2. Verify that application workloads mount secrets as volumes under 'volumes[].secret' instead of environment variables.
  3. Inspect container volume mounts to confirm secret files are read directly from mount paths by the application.
- **Expected Result:** Workload credentials are provided exclusively via volume mounts; zero sensitive credentials appear in
  container environment variables.
- **Evidence:** JSON query output inspecting env and volumeMount definitions across application pods.
- **Remediation:** Refactor deployment manifests to remove 'env.valueFrom.secretKeyRef'. Mount the secret as a volume
  ('volumeMounts: [ { name: secret-vol, mountPath: /etc/secrets, readOnly: true } ]') and configure applications to read
  credentials from the filesystem.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### CTR-SECRETS-004 Memory-Backed Storage (tmpfs) for Mounted Secret Volumes

- **Requirement:** Mounted secret volumes containing sensitive cryptographic keys, certificates, or passwords MUST be backed by
  memory ('medium: Memory') rather than persistent node disk storage. Worker node kubelet configurations MUST ensure that secret
  volumes are mounted on tmpfs filesystems.
- **Security Objective:** Prevent secret residues from remaining on unencrypted node storage media after container termination.
- **Risk:** If secrets are written to persistent disk volumes, unencrypted fragments can persist across reboots and remain
  recoverable via physical disk forensics or snapshot inspection.
- **Applicability:** All Kubernetes worker nodes and secret volume configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that secret volumes on worker nodes are mounted on tmpfs (in-memory) filesystems:
     `df -hT | grep -E '(tmpfs.*secrets|secrets-store)'`
  2. Verify that pod emptyDir volumes used for temporary secret caching explicitly specify 'medium: Memory':
     `kubectl get pods -A -o json | jq -r '.items[] | select(.spec.volumes[]?.emptyDir != null and .spec.volumes[].emptyDir.medium
     != "Memory") | "\(.metadata.namespace)/\(.metadata.name)"'`
  3. Confirm that node storage disks do not retain secret volume artifacts post-pod eviction.
- **Expected Result:** Secret volumes are mounted exclusively on tmpfs (in-memory) filesystems; zero secret volume data is
  committed to physical node disks.
- **Evidence:** Node mount table dumps and pod manifest inspection logs confirming tmpfs backing for secret volumes.
- **Remediation:** Configure emptyDir volumes with 'medium: Memory' when used for secret staging. Ensure kubelet mounts standard
  Secret volumes on tmpfs.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SC-28, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V14.1.1 — <https://asvs.owasp.org/>

### CTR-SECRETS-005 Secret Immutability for Static Configuration Credentials

- **Requirement:** Static configuration secrets (such as TLS certificates, root CA bundles, and immutable service tokens) MUST be
  configured with the 'immutable: true' property. Immutable secrets MUST NOT be modified in place; credential updates MUST be
  published under new secret names accompanied by controlled workload rollouts.
- **Security Objective:** Prevent accidental or malicious modification of production secrets and reduce kube-apiserver watch
  overhead.
- **Risk:** Mutable secrets allow unauthorized users or automated processes to overwrite active secrets in place, potentially
  causing sudden production outages or silently swapping genuine TLS certificates with attacker-controlled certificates.
- **Applicability:** All static and configuration Secret resources.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query static Secret resources across the cluster to verify immutable setting:
     `kubectl get secrets -A -o json | jq -r '.items[] | select(.immutable == true) | "\(.metadata.namespace)/\(.metadata.name)"'`
  2. Attempt to patch or modify an immutable secret in place to verify API rejection:
     `kubectl patch secret <immutable-secret> -p '{"data":{"key":"newValue"}}' 2>&1`
  3. Verify that the API server rejects the modification with an immutability violation error.
- **Expected Result:** Static secrets configure immutable: true; in-place modification attempts are rejected by the Kubernetes API
  server.
- **Evidence:** Secret resource definitions and command output demonstrating rejected patch attempts on immutable secrets.
- **Remediation:** Add 'immutable: true' to the metadata specification of static Secret resources upon creation. Deploy updates
  using blue-green secret versioning.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, CM-3, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### CTR-SECRETS-006 Automated Cryptographic Secret Lifecycle and Rotation Governance

- **Requirement:** Organizations MUST enforce automated lifecycle and rotation schedules for all credentials and secrets consumed
  by Kubernetes workloads. Operational credentials (such as database passwords and API tokens) MUST be rotated at least every 90
  days. Application workloads MUST dynamically reload updated secret volumes without requiring pod restarts where supported.
- **Security Objective:** Limit the operational lifetime of compromised credentials and ensure seamless credential renewal across
  distributed workloads.
- **Risk:** Stale, unrotated credentials increase the window of vulnerability following secret leakage and complicate incident
  remediation if an emergency revocation is required.
- **Applicability:** All secrets and application credentials.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review secret rotation policy documentation to verify mandatory rotation intervals (<= 90 days for operational credentials).
  2. Inspect the secret management system or vault audit log to verify that automated rotation has executed for target database
     credentials within the previous 90 days.
  3. Verify that workloads consuming Secrets Store CSI Driver or ESO have rotation polling enabled (e.g. '--rotation-poll-
     interval=2m') and reload credentials without service interruption.
- **Expected Result:** Documented rotation policy mandates <= 90 day intervals; external vault audit logs demonstrate regular
  rotation; CSI driver dynamically updates secret files.
- **Evidence:** Secrets management audit logs, rotation policy documents, and application credential reload verification records.
- **Remediation:** Configure automated rotation schedules in external secrets vaults. Enable autorotation in Secrets Store CSI
  Driver ('--enable-secret-rotation=true') and configure application reload triggers.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, IA-5, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### CTR-SECRETS-007 Elimination of Secrets from Version Control and Manifest Repositories

- **Requirement:** Organizations MUST enforce automated pre-commit hooks and CI pipeline secret scanning (using tools such as
  Gitleaks, Trufflehog, or GitGuardian) to prevent unencrypted Kubernetes Secret manifests, raw base64 tokens, passwords, or
  private keys from being committed to source control repositories or packaged into Helm charts.
- **Security Objective:** Prevent sensitive credentials from entering Git version control where they persist indefinitely in
  repository history.
- **Risk:** Committing raw secrets to version control exposes them to all repository collaborators, CI runners, and potential
  source code leak incidents, requiring immediate revocation and replacement.
- **Applicability:** All source code repositories, Helm charts, and GitOps configuration repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions for automated secret scanning steps:
     `grep -rn -E '(gitleaks|trufflehog|gitguardian)' .github/workflows/`
  2. Run a full repository secret scan across all git branches and commit history:
     `gitleaks detect --source . --verbose`
  3. Verify that zero plaintext passwords, tokens, or unencrypted Secret manifests are committed in the repository.
- **Expected Result:** CI pipelines enforce secret scanning on all pull requests; repository git history scan returns zero
  unencrypted secret findings.
- **Evidence:** CI/CD workflow definitions and secret scanner execution output reports demonstrating clean repository history.
- **Remediation:** Implement pre-commit secret detection hooks. Remove any accidentally committed secrets from git history using
  'git-filter-repo', rotate the exposed credentials immediately, and use Sealed Secrets or External Secrets.
- **References:** Kubernetes Documentation — <https://kubernetes.io/docs/home/>;
  CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>;
  NIST SP 800-53 Rev. 5, SA-11, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>
