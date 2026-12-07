# Machine Identities Checklist

## Metadata

- **Checklist ID:** IAM-MACHINE
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Cloud workloads, Kubernetes pods, CI/CD runners, service meshes, and mTLS microservices
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Machine identities—workload certificates, SPIFFE IDs, cloud managed identities, and OIDC federated workload tokens—
outnumber human identities across modern cloud-native and microservice infrastructures. Relying on long-lived static
API keys, shared client secrets, or unvalidated workload trust policies turns minor repository leaks or pod compromises
into cross-environment lateral movement.

This checklist specifies controls for cryptographic workload identity federation, short-lived ephemeral credentials,
mutual TLS (mTLS) verification, platform attestation, strict OIDC claim constraints, and hardware-backed private key
protection aligned with NIST SP 800-207, NIST SP 800-53 Rev. 5, IETF RFC 9700, RFC 8725, and OWASP ASVS v5.0.0.

## 2. Scope

**In scope**

- Cryptographic Workload Identity Federation Eliminating Static Secrets (`IAM-MACHINE-001`)
- Short-Lived Ephemeral Machine Credentials and Automated Rotation Lifecycles (`IAM-MACHINE-002`)
- Mutual TLS Service-to-Service Authentication and Certificate Pinning Verification (`IAM-MACHINE-003`)
- Platform Attestation and Cryptographic Node Identity Binding (`IAM-MACHINE-004`)
- Strict Audience and Subject Claim Constraints on Federated Machine Tokens (`IAM-MACHINE-005`)
- Hardware-Backed Private Key Protection for Critical Machine Identities (`IAM-MACHINE-006`)

**Out of scope**

- Human-operated legacy or team-owned service accounts (see [Service Accounts](service-accounts.md))
- CI/CD pipeline build artifact signing and secrets scanning (see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md))
- Workload PKI algorithms and KMS key policy internals (see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-MACHINE-001, IAM-MACHINE-002, IAM-MACHINE-003, IAM-MACHINE-005:** Mandatory across cloud-native workloads,
  container orchestrators, CI/CD OIDC pipelines, and microservice-to-microservice APIs.
- **IAM-MACHINE-004:** Applies to environments running SPIFFE/SPIRE, Kubernetes projected tokens, or cloud instance
  metadata attestation planes.
- **IAM-MACHINE-006:** Applies to workload certificate authorities, high-trust edge gateways, and critical signing
  nodes requiring hardware key non-exportability.

## 4. Prerequisites

- **Access required:** Read-only access to cloud workload identity pools, Kubernetes ServiceAccount/mesh configurations,
  SPIRE server trust bundles, and CI/CD OIDC federation trust policies.
- **Permissions:** Cloud IAM Reader, Kubernetes cluster-viewer, and PKI/mesh read-only audit roles.
- **Preparation:** Inventory all compute workloads, CI/CD runners, service mesh meshes (Istio/Linkerd), and workload
  certificate issuers in scope.
- **Authorisation:** Verification must be performed with written authorization of platform engineering and security
  owners strictly within the agreed scope.

### Verification safety

- Listing federated identity credentials, checking certificate TTLs, and inspecting SPIRE/mesh configurations are
  passive read-only checks.
- Testing untrusted certificate rejection or forged OIDC subject claims MUST execute only in staging or non-production
  clusters.

## 5. Security Checklist

### IAM-MACHINE-001 Cryptographic Workload Identity Federation Eliminating Static Secrets

- **Requirement:** Compute workloads, Kubernetes pods, serverless functions, and CI/CD pipelines MUST authenticate to
  cloud APIs and internal services using cryptographic workload identity mechanisms—such as Cloud Managed Identities,
  AWS IRSA/Pod Identity, GCP Workload Identity Federation, OIDC token exchange, or SPIFFE SVIDs—rather than static
  long-lived API keys or client secrets.
- **Security Objective:** Eliminate static machine secrets from environment variables, container images, and CI/CD secret
  stores.
- **Risk:** Static cloud access keys and client secrets embedded in runtime environments or CI runners are frequently
  exfiltrated via SSRF, log exposure, or supply-chain compromise.
- **Applicability:** All cloud compute workloads, Kubernetes clusters, serverless functions, and CI/CD automation.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud workload identity configurations across AWS, Azure, and GCP to verify workloads bind to federated
     roles or managed identities rather than static key pairs:

     ```bash
     az identity federated-credential list --resource-group <rg> --identity-name <workload-identity>
     ```

  2. Inspect Kubernetes pod specs and CI/CD workflow definitions to verify usage of projected ServiceAccount OIDC tokens
     or `id-token: write` federation instead of static cloud access key secrets.
  3. Scan cluster secrets and pipeline variables for residual static cloud API key pairs (`AWS_ACCESS_KEY_ID`,
     long-lived client secrets).
- **Expected Result:** Workloads and CI pipelines authenticate exclusively via cryptographic workload identity or OIDC
  federation; zero static long-lived cloud keys exist in workload configs.
- **Evidence:** Federated credential configuration outputs, Kubernetes ServiceAccount annotation audit, and static-secret
  scan results.
- **Remediation:** Enable IRSA/Pod Identity, Azure Workload Identity, or GCP WIF, configure OIDC federation for CI/CD
  workflows, and revoke all replaced static machine credentials.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, IA-3, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V7.2.2, v5.0.0-V10.4.16 — <https://asvs.owasp.org/>

### IAM-MACHINE-002 Short-Lived Ephemeral Machine Credentials and Automated Rotation Lifecycles

- **Requirement:** Workload X.509 identity certificates (such as SPIFFE SVIDs or service-mesh leaf certs) MUST have a
  maximum validity lifetime of <=24 hours (<=1 hour for federated JWT/STS workload tokens) and MUST rotate automatically
  without service restarts or human intervention. Certificate and token lifetimes (`exp`, `nbf`) MUST be enforced
  strictly by every verifier.
- **Security Objective:** Minimize exposure windows for compromised workload memory or intercepted machine tokens and
  eliminate manual certificate expiration outages.
- **Risk:** Multi-month or multi-year workload certificates remain valid long after a pod is terminated or compromised,
  and manual rotation frequently causes catastrophic outages or skipped renewals.
- **Applicability:** All SPIFFE/SPIRE issuers, service meshes, cloud STS/OIDC workload issuers, and internal mTLS PKIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect workload CA, SPIRE server, and service-mesh issuer configurations (`default_x509_svid_ttl`, `jwt_svid_ttl`,
     cert-manager duration) to confirm short TTL enforcement:

     ```bash
     spire-server entry show | Select-String -Pattern "TTL|SPIFFE ID"
     ```

  2. Inspect active workload leaf certificates in staging or production pods to verify `NotAfter - NotBefore <= 24h` and
     confirm automated rotation timestamps update before half-life.
  3. Verify STS/OIDC token exchange endpoints cap issued workload access tokens at <=1 hour.
- **Expected Result:** Issued machine certificates expire within <=24 hours, workload JWTs expire within <=1 hour, and
  automated rotation completes seamlessly without downtime.
- **Evidence:** SPIRE/mesh TTL configuration excerpt, live leaf certificate validity inspection, and rotation telemetry.
- **Remediation:** Reduce workload SVID and mesh certificate TTLs to <=24 hours, configure automated SDS/CSI secret
  delivery for zero-downtime rotation, and shorten cloud STS token session durations.
- **References:** NIST SP 800-53 Rev. 5, IA-5(1), IA-5(2) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  OWASP ASVS v5.0.0-V9.2.1 — <https://asvs.owasp.org/>

### IAM-MACHINE-003 Mutual TLS Service-to-Service Authentication and Certificate Pinning Verification

- **Requirement:** Service-to-service communication across internal networks, service meshes, and B2B machine APIs MUST
  enforce Mutual TLS (mTLS) in strict mode rather than permissive/plaintext fallback. Peers MUST validate the full CA
  trust chain, expiration, revocation/short-lived trust bundle currency, and exact Subject Alternative Name (SAN) or
  SPIFFE URI identity before authorizing requests.
- **Security Objective:** Prevent unauthorized rogue workloads or network-adjacent attackers from spoofing internal
  services or sniffing east-west traffic.
- **Risk:** Permissive mTLS or missing SAN identity verification allows any workload holding a valid certificate from
  the same CA (or plaintext traffic on the cluster network) to impersonate privileged backend services.
- **Applicability:** All internal microservice meshes, backend APIs, control planes, and B2B machine integrations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect service-mesh `PeerAuthentication` policies and gateway TLS settings to verify `STRICT` mTLS mode across all
     production namespaces:

     ```bash
     kubectl get peerauthentication -A -o json |
       jq '.items[] | {ns:.metadata.namespace, name:.metadata.name, mode:.spec.mtls.mode}'
     ```

  2. Inspect `AuthorizationPolicy` or service TLS verification middleware to confirm peer SAN/SPIFFE IDs are explicitly
     matched to authorized caller workloads rather than accepting any CA-signed certificate.
  3. In staging, attempt a plaintext connection and a connection presenting a valid certificate belonging to an
     unauthorized workload identity; verify both fail TLS/authorization handshake.
- **Expected Result:** All east-west service communication enforces strict mTLS with explicit SAN/SPIFFE identity
  verification; plaintext and unauthorized peer certificates are rejected.
- **Evidence:** Service-mesh `PeerAuthentication` and `AuthorizationPolicy` exports plus staging rejection test output.
- **Remediation:** Transition mesh namespaces from `PERMISSIVE` to `STRICT` mTLS mode and enforce explicit peer
  SPIFFE ID / SAN allowlists at service boundaries.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, IA-3, SC-8, SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V10.3.5 — <https://asvs.owasp.org/>

### IAM-MACHINE-004 Platform Attestation and Cryptographic Node Identity Binding

- **Requirement:** Workload identity issuers SHOULD verify cryptographic platform or node attestation (such as TPM 2.0
  attestation, cloud instance identity documents, or Kubernetes bound ServiceAccount token projection) combined with
  workload selector checks (namespace, service account, container image digest/UID) prior to minting machine
  credentials.
- **Security Objective:** Ensure workload credentials are issued solely to cryptographically verified compute nodes and
  authorized workload processes.
- **Risk:** Weak or unverified node-to-workload attestation allows compromised hosts or unapproved containers on shared
  nodes to claim high-privilege workload identities.
- **Applicability:** SPIFFE/SPIRE deployments, Kubernetes workload identity infrastructures, and zero-trust compute.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SPIRE server/agent or workload identity issuer configurations to verify node attestor plugins (e.g.,
     `aws_iid`, `azure_msi`, `gcp_iit`, `k8s_psat`, or `tpm`) and workload attestor selectors are enabled.
  2. Inspect Kubernetes workload pod specs to confirm bound projected ServiceAccount tokens (`audience`, short
     `expirationSeconds`) are used rather than legacy non-expiring ServiceAccount secret tokens.
  3. Verify `automountServiceAccountToken: false` is configured on pods that do not require Kubernetes API or identity
     tokens.
- **Expected Result:** Node and workload attestation plugins cryptographically validate host and workload selectors
  before issuing credentials; legacy static pod secret tokens are disabled.
- **Evidence:** Attestor configuration excerpt, Kubernetes ServiceAccount token projection audit, and pod token
  automount check.
- **Remediation:** Enable cryptographic node and workload attestation in the identity broker, replace legacy static
  ServiceAccount tokens with bound projected tokens, and disable unnecessary token automounting.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, IA-3, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-MACHINE-005 Strict Audience and Subject Claim Constraints on Federated Machine Tokens

- **Requirement:** Federated trust policies for CI/CD runners and workloads (such as GitHub Actions OIDC, GitLab OIDC,
  or Kubernetes IRSA/WIF) MUST bind exact `iss`, `aud`, and granular `sub` (repository, branch/environment, or
  namespace/service-account) claim conditions. Wildcard subject trusts permitting any repository in an organization or
  any branch to assume production roles MUST be prohibited.
- **Security Objective:** Prevent cross-repository, cross-branch, and cross-namespace impersonation via overly broad
  federated workload trust policies.
- **Risk:** A wildcard `sub` condition such as `repo:my-org/*` allows any developer or forked PR workflow in an
  unrelated sandbox repository to mint production cloud credentials.
- **Applicability:** All cloud IAM OIDC trust policies, CI/CD workload federations, and machine token verifiers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query all cloud IAM role trust policies and federated identity credentials for OIDC `StringLike` / `sub` / `aud`
     conditions:

     ```bash
     aws iam list-roles --query 'Roles[].{Name:RoleName,Policy:AssumeRolePolicyDocument}' --output json
     ```

  2. Flag any production trust policy matching `*` across an entire GitHub/GitLab organization, unpinned branches, or
     missing explicit `aud` validation.
  3. Verify resource servers validating machine JWTs reject tokens lacking matching `aud`, `iss`, and `exp` claims.
- **Expected Result:** Every production federated machine trust policy binds exact `iss`, `aud`, and pinned repository,
  environment, or namespace/service-account `sub` claims with zero org-wide wildcards.
- **Evidence:** Cloud IAM trust policy export, federated credential condition audit, and JWT audience validation check.
- **Remediation:** Tighten federated OIDC `sub` conditions to exact repository and protected environment/branch claims,
  enforce specific `aud` values per target environment, and block wildcard trust policies in CI/CD IaC linters.
- **References:** IETF OAuth 2.0 Security BCP (RFC 9700) — <https://www.rfc-editor.org/info/rfc9700>;
  IETF JWT Best Current Practices (RFC 8725) — <https://www.rfc-editor.org/info/rfc8725>;
  OWASP ASVS v5.0.0-V9.2.3, v5.0.0-V9.2.4, v5.0.0-V10.3.1 — <https://asvs.owasp.org/>

### IAM-MACHINE-006 Hardware-Backed Private Key Protection for Critical Machine Identities

- **Requirement:** Private keys protecting root and intermediate workload certificate authorities, critical signing
  nodes, and high-trust edge proxies SHOULD be generated and retained inside FIPS 140-3 / HSM or TPM 2.0 hardware
  boundaries so raw private key material cannot be exported from memory or disk.
- **Security Objective:** Prevent extraction and cloning of high-value machine identity keys even if host storage or
  operating system memory is compromised.
- **Risk:** Compromise of a software-stored workload CA private key allows an attacker to mint arbitrary forged
  certificates across every microservice in the trust domain.
- **Applicability:** Workload PKI root/intermediate CAs, SPIRE upstream authorities, and high-trust edge infrastructure.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the workload PKI and SPIRE upstream authority architecture to identify where CA and high-trust node private
     keys are generated and stored.
  2. Verify KMS/HSM or TPM key policies confirm `exportable = false` / `NonExportable` attributes and restrict signing
     operations to authorized workload identities.
  3. Inspect host filesystems on workload CA/proxy nodes to verify no plaintext PEM private key files exist on disk for
     root or intermediate authorities.
- **Expected Result:** Workload CA and high-trust node signing keys reside inside non-exportable HSM or TPM boundaries
  with zero plaintext key material stored on host disks.
- **Evidence:** HSM/KMS non-exportable key policy output, TPM binding configuration, and CA host filesystem audit.
- **Remediation:** Migrate software-stored workload CA keys to HSM-backed cloud KMS or physical HSMs and bind critical
  node identities to hardware TPM 2.0 keys.
- **References:** NIST SP 800-53 Rev. 5, IA-5(2), SC-12, SC-17 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-MACHINE-001 | Cryptographic Workload Identity Federation Eliminating Static Secrets | Required | `NOT-TESTED` | | | | |
| IAM-MACHINE-002 | Short-Lived Ephemeral Machine Credentials and Automated Rotation Lifecycles | Required | `NOT-TESTED` | | | | |
| IAM-MACHINE-003 | Mutual TLS Service-to-Service Authentication and Certificate Pinning Verification | Required | `NOT-TESTED` | | | | |
| IAM-MACHINE-004 | Platform Attestation and Cryptographic Node Identity Binding | Recommended | `NOT-TESTED` | | | | |
| IAM-MACHINE-005 | Strict Audience and Subject Claim Constraints on Federated Machine Tokens | Required | `NOT-TESTED` | | | | |
| IAM-MACHINE-006 | Hardware-Backed Private Key Protection for Critical Machine Identities | Advanced | `NOT-TESTED` | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-207 Zero Trust Architecture — <https://csrc.nist.gov/pubs/sp/800/207/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- IETF OAuth 2.0 Security Best Current Practice (RFC 9700 / BCP 240) — <https://www.rfc-editor.org/info/rfc9700> —
  IETF Trust Legal Provisions
- IETF JSON Web Token (JWT) Best Current Practices (RFC 8725 / BCP 225) —
  <https://www.rfc-editor.org/info/rfc8725> — IETF Trust Legal Provisions
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
