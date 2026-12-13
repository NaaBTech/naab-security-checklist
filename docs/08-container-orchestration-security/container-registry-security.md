# Container Registry Security Checklist

## Metadata

- **Checklist ID:** CTR-REGISTRY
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

Container image registries represent the central distribution hub and trust anchor for containerised
software artifacts. Registries store application images, base OS layers, configuration metadata, and
associated OCI artifacts such as signatures and software bills of materials. Compromise of a container
registry directly undermines the integrity of all downstream environments where images are pulled and
executed.

A secure registry architecture enforces robust access governance, restricts network exposure, guarantees
the cryptographic immutability of published image tags, scans image contents for vulnerabilities upon
arrival, maintains comprehensive audit trails of access events, and protects underlying storage volumes
with customer-managed encryption keys.

This checklist specifies security requirements for enterprise container registries across self-hosted
systems (such as CNCF Harbor) and managed cloud provider registries (including AWS Elastic Container
Registry, Azure Container Registry, and Google Artifact Registry). Assessment procedures verify that
anonymous access is disabled, least-privilege RBAC is enforced, image tag immutability prevents overwrite
attacks, network ingress is restricted to private endpoints, automatic vulnerability scanning executes
on push, audit logs capture distribution activities, and underlying storage is encrypted at rest.

## 2. Scope

**In scope**

- Registry Authentication and Role-Based Access Control (`CTR-REGISTRY-001`)
- Immutable Image Tags and Digest Preservation (`CTR-REGISTRY-002`)
- Registry Private Network Isolation and Ingress Restriction (`CTR-REGISTRY-003`)
- Automated Vulnerability and Malware Scanning on Push (`CTR-REGISTRY-004`)
- Image Lifecycle Retention and Automated Garbage Collection (`CTR-REGISTRY-005`)
- Comprehensive Registry Audit Logging and Monitoring (`CTR-REGISTRY-006`)
- Storage Encryption at Rest with Customer-Managed Keys (`CTR-REGISTRY-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All enterprise container registries and image repositories.
- All production and release container image repositories.
- All corporate and enterprise container registries.
- All container registries storing deployment artifacts.
- All container registries.
- All enterprise container registries.
- All container registries storing proprietary or sensitive workload images.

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

### CTR-REGISTRY-001 Registry Authentication and Role-Based Access Control

- **Requirement:** Container registries MUST require mutual authentication for all access requests and strictly prohibit anonymous
  or unauthenticated image pulling, pushing, and querying. Registries MUST integrate with enterprise identity providers (OIDC,
  SAML, or LDAP) for human operators, require multi-factor authentication for interactive sessions, issue short-lived scoped
  tokens for automated CI/CD runners, and assign dedicated read-only pull permissions to cluster node runtime identities.
- **Security Objective:** Prevent unauthorized image pushing, pulling, enumeration, and tampering through strict authentication
  and least-privilege authorization.
- **Risk:** An unauthenticated or improperly permissioned registry permits external adversaries to pull proprietary images
  containing trade secrets or push compromised, backdoored image layers into production application pipelines.
- **Applicability:** All enterprise container registries and image repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Attempt an unauthenticated image pull and catalog query against the registry endpoint:
     `curl -s -o /dev/null -w '%{http_code}' https://<registry-domain>/v2/_catalog`
  2. Verify that the registry returns HTTP 401 Unauthorized or 403 Forbidden.
  3. Review registry user and robot account role assignments to verify that CI accounts possess push-only permissions and cluster
     node service accounts possess pull-only permissions without administrative rights.
- **Expected Result:** Unauthenticated requests receive HTTP 401/403 status codes; anonymous pulling is disabled; cluster pull
  secrets carry strictly read-only permissions.
- **Evidence:** HTTP response headers from registry API probes and IAM role assignment manifests for registry service accounts.
- **Remediation:** Disable anonymous access in registry settings (for example, setting 'public: false' in Harbor project settings
  or disabling anonymous pull in cloud registry policies). Restrict service account IAM roles to 'RepositoryReader' or 'read-
  only'.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-REGISTRY-002 Immutable Image Tags and Digest Preservation

- **Requirement:** Production container image repositories MUST enforce image tag immutability policies preventing existing image
  tags from being overwritten, updated, or re-pushed. Deployments and release automation MUST reference unique release tags and
  immutable cryptographic SHA-256 digests that cannot be modified post-publication.
- **Security Objective:** Prevent tag hijacking, supply chain tampering, and inconsistent deployments resulting from mutable image
  tags.
- **Risk:** If tags can be overwritten, an attacker with write access or a compromised build runner can re-tag a malicious image
  as an existing trusted tag (such as 'v1.4.0'), silently replacing production workloads upon subsequent container pod restarts.
- **Applicability:** All production and release container image repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the repository policy settings for tag immutability rules (in Harbor, ECR, or ACR):
     `aws ecr describe-repositories --repository-names <repo-name> --query 'repositories[*].imageTagMutability'`
  2. Attempt to push an altered image using an already existing tag:
     `docker tag <test-image>:latest <registry-domain>/<repo-name>:<existing-tag>`
     `docker push <registry-domain>/<repo-name>:<existing-tag> 2>&1`
  3. Verify that the registry rejects the push with an image tag immutability violation error.
- **Expected Result:** Repository configuration reports 'IMMUTABLE'; attempts to overwrite existing tags are rejected by the
  registry API with HTTP 400 or 409.
- **Evidence:** CLI command output demonstrating immutable tag configuration and rejected overwrite push attempts.
- **Remediation:** Enable tag immutability in the repository configuration (for example, setting 'imageTagMutability: IMMUTABLE'
  in AWS ECR, enabling Tag Immutability rules in Harbor, or setting write-once policies in ACR).
- **References:** Docker Documentation — <https://docs.docker.com/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, CM-2, CM-3, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-REGISTRY-003 Registry Private Network Isolation and Ingress Restriction

- **Requirement:** Enterprise container image registries MUST be isolated within private internal networks or accessed exclusively
  over private network endpoints (such as AWS PrivateLink VPC Endpoints, Azure Private Endpoints, or Google Private Service
  Connect). Public internet ingress to image repositories MUST be disabled or strictly restricted to verified corporate source IP
  CIDRs.
- **Security Objective:** Prevent exposure of container registry APIs and image layers to the public internet.
- **Risk:** Publicly accessible registries are susceptible to brute-force credential stuffing, API exploitation, zero-day
  vulnerabilities in registry software, and unexpected data transfer bandwidth exhaustion.
- **Applicability:** All corporate and enterprise container registries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the registry endpoint from an external, untrusted internet network:
     `curl -m 5 -s -o /dev/null -w '%{http_code}' https://<registry-domain>/v2/`
  2. Inspect the cloud network access control policy for the registry service (e.g. AWS ECR repository policy, ACR private
     endpoint status, or Harbor firewall configuration):
     `az acr show --name <registry-name> --query 'networkRuleSet'`
  3. Verify that public network access is disabled or restricted to authorized CIDR blocks and private endpoints are active.
- **Expected Result:** Public internet connections to the registry are blocked or time out; the registry is accessible solely via
  private endpoint VPC routes and trusted IP ranges.
- **Evidence:** Network configuration rule dump from registry resource manifests and connection timeout transcripts from external
  probes.
- **Remediation:** Configure private network endpoints for the registry service and set the public network access policy to
  'Disabled' or 'Deny'. Ensure Kubernetes worker nodes route registry traffic over internal private VPC gateways.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-REGISTRY-004 Automated Vulnerability and Malware Scanning on Push

- **Requirement:** Container registries MUST automatically initiate static vulnerability scanning and malware detection for all
  container image layers immediately upon completion of an image push, and registries MUST maintain updated vulnerability
  databases. Images exhibiting unresolved Critical severity vulnerabilities MUST be blocked from deployment by an
  admission/enforcement mechanism consuming the scan results (for example a Kubernetes admission policy or registry
  pull-blocking integration) — scan-on-push alone (for example ECR enhanced scanning) reports findings but does not by
  itself block pulls or deployments.
- **Security Objective:** Detect known security vulnerabilities and malicious binaries immediately upon registry ingestion before
  workloads can be scheduled.
- **Risk:** Distributing unscanned container images permits known, remotely exploitable vulnerabilities to proliferate across
  cluster environments undetected.
- **Applicability:** All container registries storing deployment artifacts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify registry scan-on-push configuration settings:
     `aws ecr describe-repositories --repository-names <repo-name> --query
     'repositories[*].imageScanningConfiguration.scanOnPush'`
  2. Inspect recent image push scan records and vulnerability finding summaries in the registry API:
     `aws ecr describe-image-scan-findings --repository-name <repo-name> --image-id imageTag=<tag>`
  3. Verify that scan results are generated automatically upon push without requiring manual invocation.
- **Expected Result:** Registry scanning configuration confirms scan-on-push is enabled ('true'), and recent image manifests
  display completed vulnerability scan reports.
- **Evidence:** API scan configuration output and vulnerability finding summaries retrieved from the registry.
- **Remediation:** Enable 'scan on push' in repository configuration (for example, setting 'scanOnPush: true' in AWS ECR or
  configuring automatic scan on push in Harbor project settings). Configure automated prevention policies to block pulling images
  with Critical CVEs.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  RA-5, SI-2, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-REGISTRY-005 Image Lifecycle Retention and Automated Garbage Collection

- **Requirement:** Container registries MUST enforce automated lifecycle retention rules to systematically prune untagged image
  layers, transient pull-request images, and expired non-production tags while preserving approved production release digests and
  signed artifacts from premature deletion.
- **Security Objective:** Prevent storage exhaustion, manage cloud storage costs, and eliminate abandoned or obsolete image layers
  from the attack surface.
- **Risk:** Unbounded image accumulation leads to disk exhaustion and performance degradation, while obsolete development images
  left in the registry remain vulnerable to exploitation if pulled unexpectedly.
- **Applicability:** All container registries.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect active repository lifecycle policies governing image retention:
     `aws ecr get-lifecycle-policy --repository-name <repo-name>`
  2. Verify that lifecycle rules define explicit expiration criteria for untagged images (e.g. expire untagged images older than 7
     days):
     `grep -E '(expire|untagged)' lifecycle-policy.json`
  3. Verify that production tags matching release naming conventions are protected from automated expiration.
- **Expected Result:** Automated lifecycle policies are active across all repositories, enforcing retention limits on untagged and
  transient images while safeguarding production release tags.
- **Evidence:** Lifecycle policy JSON configuration documents and registry cleanup execution logs.
- **Remediation:** Deploy automated lifecycle policies across all registry repositories to expire untagged image layers after a
  designated period (such as 7 to 14 days) and limit non-production feature-branch images to recent builds.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  CM-8, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-REGISTRY-006 Comprehensive Registry Audit Logging and Monitoring

- **Requirement:** Container registries MUST generate comprehensive audit log records capturing all user and service account
  interactions, including authentication attempts, image push, image pull, tag deletion, repository creation, and policy
  modification events. Audit logs MUST be streamed in real time to a centralized, tamper-resistant SIEM with alerting configured
  for abnormal access patterns.
- **Security Objective:** Maintain an auditable trail of all image operations to support security investigations and identify
  unauthorized access attempts.
- **Risk:** Without centralized registry auditing, malicious image tampering, unauthorized exfiltration of proprietary images, or
  credential stuffing attacks against registry accounts can occur entirely undetected.
- **Applicability:** All enterprise container registries.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that registry diagnostic and audit logging is enabled and routed to central log analytics:
     `az monitor diagnostic-settings list --resource <registry-resource-id>`
  2. Query the central logging system for recent container pull and push events. For ECR there is no default
     `/aws/events/ecr` log group: registry management/data events are CloudTrail events delivered to the trail's
     chosen S3 bucket/log group (custom name), and image actions surface as EventBridge events — verify via
     `aws cloudtrail lookup-events` (or the SIEM query over the trail destination) for `PutImage`/`InitiateLayerUpload`
     events, and via the EventBridge rule routed to the SIEM for image scan/push notifications.
  3. Verify that audit events record timestamp, caller identity, source IP, repository name, image digest, and operation result.
- **Expected Result:** Audit logging is enabled; push, pull, delete, and policy events are actively ingested by central SIEM;
  alerts trigger on unauthorized actions.
- **Evidence:** Log analytics diagnostic configuration manifests and query output samples of captured registry audit events.
- **Remediation:** Configure diagnostic log streaming to central log destinations (such as CloudWatch, Azure Log Analytics, or
  enterprise SIEM). Configure alerts for failed authentication spikes and unauthorized image pushes.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  AU-2, AU-3, AU-6, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-REGISTRY-007 Storage Encryption at Rest with Customer-Managed Keys

- **Requirement:** Storage backends hosting container image manifests, layers, and configuration blobs MUST enforce cryptographic
  encryption at rest using customer-managed encryption keys (KMS/CMEK). Organizations MUST retain control over key revocation and
  ensure automated annual key rotation is enabled.
- **Security Objective:** Protect stored container images and proprietary intellectual property against unauthorized data access
  at the physical storage layer.
- **Risk:** Default provider-managed encryption does not allow organizations to cryptographically revoke storage access, audit
  individual key access requests, or meet strict regulatory key-governance mandates.
- **Applicability:** All container registries storing proprietary or sensitive workload images.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the registry encryption configuration to verify customer-managed key utilization:
     `aws ecr describe-repositories --repository-names <repo-name> --query 'repositories[*].encryptionConfiguration'`
  2. Verify that the encryption type is set to KMS (customer-managed) rather than default AES-256:
     `az acr show --name <registry-name> --query 'encryption.status'`
  3. Verify that the associated KMS key has automated rotation enabled:
     `aws kms get-key-rotation-status --key-id <kms-key-id>`
- **Expected Result:** Registry encryption configuration confirms customer-managed key (KMS/CMEK) usage, and KMS key rotation
  status reports enabled (true).
- **Evidence:** Encryption configuration settings retrieved from registry API and KMS key rotation status output.
- **Remediation:** Configure the registry repository to utilize customer-managed KMS keys upon creation. Enable automated key
  rotation on the associated KMS key in key management settings.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  SC-12, SC-13, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-REGISTRY-001 | Registry Authentication and Role-Based Access Control | Required | NOT-TESTED | | | | |
| CTR-REGISTRY-002 | Immutable Image Tags and Digest Preservation | Required | NOT-TESTED | | | | |
| CTR-REGISTRY-003 | Registry Private Network Isolation and Ingress Restriction | Required | NOT-TESTED | | | | |
| CTR-REGISTRY-004 | Automated Vulnerability and Malware Scanning on Push | Required | NOT-TESTED | | | | |
| CTR-REGISTRY-005 | Image Lifecycle Retention and Automated Garbage Collection | Recommended | NOT-TESTED | | | | |
| CTR-REGISTRY-006 | Comprehensive Registry Audit Logging and Monitoring | Required | NOT-TESTED | | | | |
| CTR-REGISTRY-007 | Storage Encryption at Rest with Customer-Managed Keys | Required | NOT-TESTED | | | | |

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

- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- Docker Documentation — <https://docs.docker.com/> — APACHE-2.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
