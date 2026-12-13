# Image Signing and Verification Checklist

## Metadata

- **Checklist ID:** CTR-SIGNING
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

Container image signing and cryptographic verification guarantee the authenticity, provenance, and
integrity of container artifacts throughout their lifecycle from build time to runtime deployment.
Without cryptographic verification, container environments operate under an implicit trust model
vulnerable to man-in-the-middle attacks, registry poisoning, tag hijacking, and insider tampering.

Modern image signing utilizes open standards such as Sigstore (Cosign, Fulcio, Rekor) and the Notary
Project (Notation) to affix cryptographic digital signatures and attestations directly to container
images within OCI registries. These signatures link the exact immutable SHA-256 digest of the image
layers to trusted workload identities or managed cryptographic keys.

This checklist establishes mandatory controls for signing container images in CI/CD pipelines,
enforcing admission verification in Kubernetes clusters, logging signing events to append-only
transparency logs, implementing keyless signing architectures, ensuring signature immutability,
and governing signing key lifecycles.

## 2. Scope

**In scope**

- Cryptographic Container Image Signing in CI/CD Pipelines (`CTR-SIGNING-001`)
- Automated Signature Verification at Cluster Admission (`CTR-SIGNING-002`)
- Transparency Log Verification and Inclusion Proof Checking (`CTR-SIGNING-003`)
- Keyless Identity-Based Signing with Ephemeral OIDC Workload Identity (`CTR-SIGNING-004`)
- OCI Signature and Attestation Digest Immutability (`CTR-SIGNING-005`)
- Segregation of Signing Credentials from Developer and General CI Environments (`CTR-SIGNING-006`)
- Cryptographic Signing Key Lifecycle, Rotation, and Revocation Governance (`CTR-SIGNING-007`)

**Out of scope**

- Adjacent controls in other checklists within 08 · Container & Orchestration Security and cross-cutting
  host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All container images deployed into production and staging environments.
- All Kubernetes clusters and container orchestration environments.
- All container signing and verification architectures.
- All automated CI/CD container build and release pipelines.
- All container registries supporting OCI artifact storage.
- All environments utilizing private key or KMS-based image signing.
- All organizations using persistent cryptographic keys for container signing.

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

### CTR-SIGNING-001 Cryptographic Container Image Signing in CI/CD Pipelines

- **Requirement:** CI/CD release pipelines MUST cryptographically sign all produced container images upon successful build,
  automated testing, and security scanning, before the image is promoted to production deployment. Digital signatures
  MUST be generated using industry-standard tooling (such as Sigstore Cosign or Notary Project Notation) bound immutably to the
  image SHA-256 digest; signatures attach to the pushed digest in the registry, so signing follows the push to the
  pipeline's repository and precedes any production promotion/admission.
- **Security Objective:** Guarantee that deployed container images originated from authorized build systems and have not undergone
  post-build alteration.
- **Risk:** Unsigned container images permit unauthorized, modified, or malicious images to be injected into registries and
  executed in production clusters without triggering integrity warnings.
- **Applicability:** All container images deployed into production and staging environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the CI/CD pipeline definition for automated image signing execution steps (such as cosign sign or notation sign):
     `grep -rn 'cosign sign' .github/workflows/`
  2. Query the container registry to verify the presence of cryptographic signatures attached to the target image digest:
     `cosign verify --key <public-key-path> <registry-domain>/<repo-name>@sha256:<digest>`
  3. Verify that the signature verification completes successfully with zero validation errors.
- **Expected Result:** CI/CD workflows contain mandatory signing steps; cosign verify confirms valid cryptographic signatures
  bound to the image digest.
- **Evidence:** CI/CD build pipeline configuration manifests and cosign verify output transcripts confirming valid signature
  validation.
- **Remediation:** Integrate Cosign or Notation into the CI/CD pipeline immediately following image build and push. Require valid
  signing before release triggers complete.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>; Supply-chain Levels for Software
  Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SIGNING-002 Automated Signature Verification at Cluster Admission

- **Requirement:** Kubernetes admission controllers (such as Kyverno, Open Policy Agent Gatekeeper, or Sigstore Policy Controller)
  MUST enforce policies that cryptographically verify container image signatures and certificates against trusted public keys or
  certificate authorities prior to permitting pod scheduling in production namespaces. Workloads lacking valid signatures MUST be
  rejected.
- **Security Objective:** Prevent unsigned, unauthorized, or tampered container workloads from executing within cluster
  environments.
- **Risk:** Without cluster-level admission enforcement, image signing remains merely advisory; developers or attackers with
  cluster access can bypass CI pipelines and deploy arbitrary unsigned images directly to Kubernetes nodes.
- **Applicability:** All Kubernetes clusters and container orchestration environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the cluster for active image verification admission policies:
     `kubectl get clusterpolicies,validatingwebhookconfigurations | grep -i -E '(sign|verify|policy-controller)'`
  2. Inspect the policy definition to verify it requires valid signatures for workload images:
     `kubectl get clusterpolicy check-image-signature -o yaml`
  3. Attempt to deploy a test pod referencing an unsigned image — in a staging or isolated test namespace only, never
     production (see Prerequisites): `kubectl run test-unsigned --image=alpine:latest --namespace=staging-signing-test 2>&1`.
     If the policy is in audit/monitor mode or misconfigured, a pod admitted by this test must be deleted immediately.
  4. Verify that the admission webhook intercepts and blocks the pod deployment with an admission rejection error.
- **Expected Result:** Admission policy is active in Enforce mode; pod creation referencing unsigned images is denied by the
  admission controller.
- **Evidence:** YAML manifests of cluster admission policies and command transcript demonstrating rejected pod creation for
  unsigned images.
- **Remediation:** Deploy Kyverno or Sigstore Policy Controller and configure a ClusterPolicy requiring valid cryptographic
  signatures on all container images matching production repository prefixes.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AC-3, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-SIGNING-003 Transparency Log Verification and Inclusion Proof Checking

- **Requirement:** Container image signing and verification workflows MUST record all signature events into an append-only,
  tamper-evident transparency log (such as Sigstore Rekor) and cryptographically verify inclusion proofs (Signed Entry Timestamps)
  during admission verification.
- **Security Objective:** Ensure non-repudiation of signing actions and provide tamper-evident public auditing of all issued
  container signatures.
- **Risk:** Signatures without transparency logging can be forged if a private key is secretly compromised, leaving no auditable
  trace of when or where the signature was generated.
- **Applicability:** All container signing and verification architectures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify that signing commands include transparency log publication (Rekor):
     `cosign verify --rekor-url <rekor-transparency-url> <image-reference>`
  2. Inspect the verification output for log entry index and inclusion verification confirmation:
     `rekor-cli search --sha <image-digest>`
  3. Verify that the admission policy enforces Rekor inclusion checking as part of admission verification rules.
- **Expected Result:** Verification output confirms that the signature is logged in Rekor with valid inclusion proof and signed
  entry timestamp.
- **Evidence:** Transcript of cosign verify and rekor-cli query output showing valid transparency log entries.
- **Remediation:** Configure Cosign and admission controllers with transparency log enforcement enabled (e.g., verifying
  'rekor.url' in policy controller definitions).
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>; Supply-chain Levels for Software
  Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, AU-2, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-SIGNING-004 Keyless Identity-Based Signing with Ephemeral OIDC Workload Identity

- **Requirement:** Image signing pipelines SHOULD implement keyless signing architectures utilizing short-lived cryptographic
  certificates issued by an automated certificate authority (such as Sigstore Fulcio) backed by ephemeral OIDC workload identity
  tokens issued by the CI/CD platform (e.g. GitHub Actions, GitLab CI, or Cloud Build), eliminating the risk of long-lived private
  key compromise.
- **Security Objective:** Eliminate persistent private signing keys, preventing key theft, leakage, or unauthorized reuse.
- **Risk:** Static private keys stored in CI secrets or on developer workstations can be leaked, exfiltrated via compromised build
  dependencies, or misused without expiration controls.
- **Applicability:** All automated CI/CD container build and release pipelines.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the CI pipeline workflow configuration for OIDC identity permission requests:
     `grep -E '(id-token: write|permissions:)' .github/workflows/*.yml`
  2. Inspect image verification parameters to verify validation of certificate identity and OIDC issuer rather than static public
     keys:
     `cosign verify --certificate-identity-regexp '<workload-identity-uri>' --certificate-oidc-issuer
     <oidc-issuer-url> <image-reference>`
  3. Verify that zero persistent private signing keys are stored in CI secrets.
- **Expected Result:** Signing operates without static private keys; certificates are issued ephemerally and validated against
  authorized repository OIDC identities.
- **Evidence:** CI/CD workflow definitions demonstrating keyless Cosign execution and verification command output.
- **Remediation:** Adopt Sigstore keyless signing in CI workflows by granting 'id-token: write' permissions and verifying images
  using '--certificate-identity' and '--certificate-oidc-issuer'.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>; Supply-chain Levels for Software
  Artifacts (SLSA) — <https://slsa.dev/spec/v1.0/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, IA-2, SC-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SIGNING-005 OCI Signature and Attestation Digest Immutability

- **Requirement:** Digital signatures, cryptographic certificates, and attestations pushed to container registries as OCI
  companion artifacts (.sig, .att) MUST be linked immutably to the specific image SHA-256 digest and protected from
  overwriting by repository tag immutability and from deletion by IAM/repository policy (tag immutability alone does
  not prevent deletion).
- **Security Objective:** Prevent malicious actors from detaching, overwriting, or deleting valid signatures associated with
  published images.
- **Risk:** If signature artifacts can be deleted or overwritten in the registry, an attacker can trigger denial of service in
  admission controllers by removing signatures or swap genuine signatures with invalid payloads.
- **Applicability:** All container registries supporting OCI artifact storage.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repository tag immutability policies to verify that companion signature tags (`*.sig`, `*.att`) are covered under
     immutability protections:
     `aws ecr describe-repositories --repository-names <repo-name> --query 'repositories[*].imageTagMutability'`
  2. On a disposable companion artifact in a non-production repository, attempt an authorized remote **overwrite** of the
     existing signature tag (for example `oras push` of a new artifact under the same tag): tag immutability must reject
     the overwrite (`ImageTagAlreadyExistsException`-style error). Note that tag immutability prevents overwriting —
     it does **not** prevent deletion: `batch-delete-image` and lifecycle policies can still delete immutable-tagged
     artifacts, so deletion must be separately restricted by IAM/repository policy.
  3. Verify that deletion of a production companion signature artifact is denied for deployment roles by IAM/repository
     policy (perform any destructive deletion test only on the disposable non-production artifact, never on a production
     signature).
- **Expected Result:** Signature artifacts cannot be overwritten under immutable tags post-publication, and their deletion
  is restricted by IAM/repository policy independently of tag immutability.
- **Evidence:** Repository immutability configuration settings and rejected artifact deletion logs.
- **Remediation:** Ensure repository tag immutability rules apply across all tags, including companion artifact suffixes (`*.sig`
  and `*.att`), and restrict artifact deletion to a break-glass registry-admin role via IAM/repository policy.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>; NIST SP 800-190 —
  <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CTR-SIGNING-006 Segregation of Signing Credentials from Developer and General CI Environments

- **Requirement:** Where persistent cryptographic signing keys or cloud KMS keys are utilized, the keys MUST be isolated within
  dedicated hardware security modules (HSM) or managed cloud KMS instances. Signing operations MUST only be executable by
  dedicated, hardened CI release runners with restricted network access, never by general build runners or individual developers.
- **Security Objective:** Prevent unauthorized image signing by segregating signing privileges to trusted release pipeline
  environments.
- **Risk:** If developers or general build stages hold signing permissions, a compromise in early build stages or developer
  workstations allows malicious images to be signed as trusted production releases.
- **Applicability:** All environments utilizing private key or KMS-based image signing.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IAM policies governing access to the container signing KMS key or private key secret:
     `aws kms get-key-policy --key-id <signing-key-id> --policy-name default`
  2. Verify that IAM permissions for kms:Sign are restricted exclusively to the dedicated release runner IAM role:
     `grep -E '(kms:Sign|Principal)' kms-policy.json`
  3. Verify that general build runners and developer IAM roles are denied kms:Sign privileges.
- **Expected Result:** Only dedicated release pipeline identities possess signing privileges; general CI runners and developers
  cannot invoke signing keys.
- **Evidence:** IAM and KMS policy documents demonstrating strict principal segregation for signing operations.
- **Remediation:** Restrict kms:Sign or signing key access to a dedicated release runner role. Separate build and sign stages into
  independent pipeline jobs with distinct credentials.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  AC-6, SC-12, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

### CTR-SIGNING-007 Cryptographic Signing Key Lifecycle, Rotation, and Revocation Governance

- **Requirement:** Organizations utilizing persistent signing keys MUST maintain a documented key lifecycle policy including
  annual key rotation schedules, secure key generation ceremonies, and rapid revocation procedures for suspected key compromises.
  Cluster admission policies MUST support multi-key verification during transition periods.
- **Security Objective:** Ensure the cryptographic strength of signing mechanisms and provide rapid mitigation capabilities in the
  event of key compromise.
- **Risk:** Unrotated keys increase exposure to cryptanalytic attacks and leakage over time; lacking an established revocation
  procedure leaves clusters unable to stop execution of images signed with a compromised key.
- **Applicability:** All organizations using persistent cryptographic keys for container signing.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the key management policy documentation for container signing keys to verify documented rotation schedules and
     revocation procedures.
  2. Verify that rotation actually occurred within the required annual interval. In AWS KMS, automatic rotation
     generates new backing material under the **same** KeyId/ARN, so `KeyMetadata.CreationDate` never evidences
     rotation — instead confirm rotation is enabled with its period
     (`aws kms get-key-rotation-status --key-id <signing-key-id>`) and review CloudTrail `RotateKey` events (or the
     equivalent key-version material dates in the KMS/HSM in use) for the last rotation date.
  3. Review the admission controller configuration to verify that both current and previous public keys are trusted during
     rotation grace periods.
- **Expected Result:** Documented rotation and revocation procedures exist; keys are rotated at least annually; admission policies
  support controlled key transition.
- **Evidence:** Signed key ceremony documentation, KMS key metadata records, and admission policy multi-key configuration files.
- **Remediation:** Establish annual key rotation in cloud KMS or key management tooling. Update cluster admission policies to
  accept the new verification key before retiring the old key.
- **References:** NIST SP 800-190 — <https://csrc.nist.gov/pubs/sp/800/190/final>; NIST SP 800-53 Rev. 5,
  SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-218 —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CTR-SIGNING-001 | Cryptographic Container Image Signing in CI/CD Pipelines | Required | NOT-TESTED | | | | |
| CTR-SIGNING-002 | Automated Signature Verification at Cluster Admission | Required | NOT-TESTED | | | | |
| CTR-SIGNING-003 | Transparency Log Verification and Inclusion Proof Checking | Required | NOT-TESTED | | | | |
| CTR-SIGNING-004 | Keyless Identity-Based Signing with Ephemeral OIDC Workload Identity | Recommended | NOT-TESTED | | | | |
| CTR-SIGNING-005 | OCI Signature and Attestation Digest Immutability | Required | NOT-TESTED | | | | |
| CTR-SIGNING-006 | Segregation of Signing Credentials from Developer and General CI Environments | Required | NOT-TESTED | | | | |
| CTR-SIGNING-007 | Cryptographic Signing Key Lifecycle, Rotation, and Revocation Governance | Required | NOT-TESTED | | | | |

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

- Sigstore Documentation — <https://docs.sigstore.dev/> — APACHE-2.0
- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- NIST SP 800-190 Application Container Security Guide (1) — <https://csrc.nist.gov/pubs/sp/800/190/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
