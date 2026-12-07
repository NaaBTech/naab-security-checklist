# Secrets Management Checklist

## Metadata

- **Checklist ID:** CRY-SECRETS
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Application runtimes, Kubernetes clusters, CI/CD pipelines, secrets vaults, and API authentication backends
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Operational secrets—database credentials, API tokens, webhook HMAC keys, JWT signing secrets, and third-party service keys—differ in
lifecycle and failure mode from bulk encryption keys, yet they frequently leak through hardcoded configuration files, container images,
environment dumps, and verbose logs. Compromising a single unrotated secret can provide direct administrative access across databases and
cloud accounts.

This checklist defines verifiable controls for centralized secrets vaulting, eliminating plaintext secrets from source and static configs,
issuing dynamic short-lived credentials, minimizing runtime secret exposure, enforcing JWT cryptographic hygiene, and auditing secret access
aligned with NIST SP 800-53 Rev. 5, IETF RFC 8725, RFC 7515/7516/7518, and the OWASP Secrets Management Cheat Sheet.

## 2. Scope

**In scope**

- Centralized Secrets Vault Storage and Access Control (`CRY-SECRETS-001`)
- Prohibition of Plaintext Secrets in Environment Configs and Source (`CRY-SECRETS-002`)
- Dynamic Short-Lived Credentials and Workload Identity Federation (`CRY-SECRETS-003`)
- Secure Runtime Secret Injection and Memory Exposure Minimization (`CRY-SECRETS-004`)
- JWT Signing Key Hygiene and Algorithm Allowlisting (`CRY-SECRETS-005`)
- Secrets Access Audit Logging and Anomaly Alerting (`CRY-SECRETS-006`)

**Out of scope**

- Repository pre-commit scanning and Git history purging — see
  [09 · DevSecOps Secrets Scanning](../09-devsecops-security/secrets-scanning.md)
- Symmetric/asymmetric key custody and HSM boundaries — see [Encryption Key Management](encryption-key-management.md)
- Scheduled rotation windows for keys and credentials — see [Key Rotation](key-rotation.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All production applications, microservices, and CI/CD pipelines consuming secrets (`CRY-SECRETS-001`, `CRY-SECRETS-002`).
- All cloud-native and database-connected workloads supporting OIDC federation or dynamic credential leases (`CRY-SECRETS-003`,
  `CRY-SECRETS-004`).
- All services issuing or verifying JSON Web Tokens (`CRY-SECRETS-005`).
- All centralized secrets stores and KMS-backed credential vaults (`CRY-SECRETS-006`).

## 4. Prerequisites

- **Access required:** Read-only access to secrets manager policies (`<vault-addr>`), Kubernetes RBAC/CSI secret configurations, application
  deployment manifests, JWT validation middleware, and secrets audit logs.
- **Permissions:** Security auditor read permissions on vault policy metadata and deployment configurations without read permission on
  plaintext secret values (`<secret-value>`).
- **Preparation:** Inventory all secrets vaults, cloud secrets managers, workload identity providers, and applications issuing or validating
  tokens.
- **Authorisation:** Verification must be performed with written authorisation of system owners; auditors MUST NOT retrieve, print, or store
  production `<secret-value>` contents.

### Verification safety

- Auditing vault ACL policies, Kubernetes Secrets Store CSI configs, and JWT validator code is passive and safe during normal operations.
- Never dump or log live environment variables or secret payloads during evidence collection; redact or capture only policy names and
  metadata keys.

## 5. Security Checklist

### CRY-SECRETS-001 Centralized Secrets Vault Storage and Access Control

- **Requirement:** All production application secrets, API keys, and service credentials MUST be stored in a dedicated, encrypted secrets
  management platform (such as HashiCorp Vault or cloud-managed Secrets Manager) enforcing TLS in transit, KMS/HSM encryption at rest, and
  least-privilege RBAC scoped per workload identity.
- **Security Objective:** Eliminate ad-hoc secret sprawl across wikis, shared drives, and host filesystems by enforcing a single governed
  control plane for secret storage and access.
- **Risk:** Secrets scattered in local config files, spreadsheets, or unencrypted object buckets lack uniform access control, auditability,
  or revocation mechanisms.
- **Applicability:** All production workloads, CI/CD runners, and shared infrastructure services.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect secrets manager policy bindings (e.g., Vault policies or cloud Secrets Manager resource policies) to confirm each service
     identity can read only its own dedicated secret paths (`secret/data/<service>/*`):

     ```bash
     vault policy read <workload-policy>
     ```

  2. Verify that the secrets store enforces KMS-backed encryption at rest and TLS 1.2+ on all client/API endpoints (`<vault-addr>`).
  3. Confirm that human operator access to production secrets is restricted to break-glass or explicitly approved roles rather than routine
     read permissions.
- **Expected Result:** Secrets reside in an encrypted centralized vault with strict per-workload least-privilege policies and minimal human
  read access.
- **Evidence:** Vault/cloud secrets manager policy definitions, encryption-at-rest configuration, and IAM role bindings.
- **Remediation:** Provision a centralized secrets management service, migrate scattered credentials into scoped paths, enforce TLS and KMS
  encryption, and remove broad wildcard read policies.
- **References:** NIST SP 800-53 Rev. 5, IA-5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-SECRETS-002 Prohibition of Plaintext Secrets in Environment Configs and Source

- **Requirement:** Plaintext credentials, API tokens, private keys, and connection strings with embedded passwords MUST NOT be stored in
  source repositories, unencrypted `.env` deployment files, Terraform state, Kubernetes `ConfigMap` objects, or container image layers.
  Configuration templates MUST reference vault secret identifiers (`<secret-ref>`) resolved at runtime.
- **Security Objective:** Prevent secret disclosure through source code access, container registry pulls, or infrastructure configuration
  reads.
- **Risk:** Anyone with read access to source repositories, container images, or Kubernetes `ConfigMap` manifests can extract plaintext
  credentials and pivot directly to production backends.
- **Applicability:** All source repositories, container images, Helm charts, IaC modules, and deployment manifests.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan deployment manifests, container Dockerfiles, and `ConfigMap` definitions for embedded credential patterns or hardcoded
     secret keys:

     ```bash
     rg -n -i "(password|secret|api_key|private_key|connection_string)\s*[:=]\s*['\"][^<\s]{8,}" <deploy-manifests-path>
     ```

  2. Inspect running workload specifications (e.g., Kubernetes Pod specs) to confirm sensitive values are referenced from a secrets
     driver or vault injector rather than inline literal `env[].value` strings.
  3. Verify Terraform/IaC state backends are encrypted at rest and configured to avoid leaking sensitive outputs.
- **Expected Result:** Zero plaintext secrets appear in deployment manifests, `ConfigMap` objects, or container build definitions; runtime
  configs reference vault paths exclusively.
- **Evidence:** Automated scan outputs across deployment manifests, sample sanitized Pod/task definitions, and encrypted IaC state backend
  configurations.
- **Remediation:** Replace inline literals with secrets-store references, purge compromised credentials from IaC state or container layers,
  and rotate any exposed secret values immediately.
- **References:** NIST SP 800-53 Rev. 5, IA-5, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-SECRETS-003 Dynamic Short-Lived Credentials and Workload Identity Federation

- **Requirement:** Workloads SHOULD authenticate to cloud APIs, databases, and secrets vaults using short-lived federated workload
  identities (such as OIDC federation, IAM Roles for Service Accounts, or SPIFFE) and dynamic secrets engines that generate per-instance,
  time-bounded credentials (TTL <= 24 hours) automatically revoked upon lease expiration.
- **Security Objective:** Shrink the window of exposure from credential theft and eliminate long-lived static secrets wherever platform
  capabilities support ephemeral authentication.
- **Risk:** Long-lived static service accounts persist indefinitely if stolen from memory or logs and remain valid across container
  restarts and employee offboarding.
- **Applicability:** All cloud workloads, Kubernetes pods, CI/CD pipelines, and database clients supporting dynamic leases or OIDC.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect workload IAM bindings and CI/CD authentication configurations to confirm OIDC or cloud workload identity federation is used
     instead of static access keys.
  2. Query secrets manager dynamic engine lease configurations (e.g., Vault database/cloud engines) to verify short `default_ttl` and
     `max_ttl` values:

     ```bash
     vault read database/roles/<db-role>
     ```

  3. Verify that static credentials exist only for third-party integrations lacking dynamic/OIDC support and are documented as exceptions.
- **Expected Result:** Cloud and database workloads use OIDC federation or dynamic secrets with bounded short TTLs; static long-lived API
  keys are minimized and justified.
- **Evidence:** Workload OIDC trust policy exports, Vault dynamic role TTL configurations, and inventory of remaining static secrets.
- **Remediation:** Enable OIDC workload identity federation for CI/CD and cloud pods, configure Vault dynamic database/cloud credential
  engines, and revoke superseded static service keys.
- **References:** NIST SP 800-53 Rev. 5, IA-5, AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-SECRETS-004 Secure Runtime Secret Injection and Memory Exposure Minimization

- **Requirement:** Secrets retrieved at runtime MUST be injected via memory-backed tmpfs volumes (such as Secrets Store CSI Driver or Vault
  Agent tmpfs mounts) or direct authenticated API calls into application memory, MUST NOT be passed in process command-line arguments, and
  MUST be masked from crash dumps, debug endpoints, and structured application logs.
- **Security Objective:** Protect active secrets from leakage through `/proc` process listings, persistent disk remnants, diagnostic
  endpoints, or centralized log pipelines.
- **Risk:** Passing secrets via CLI arguments exposes them to every local user via `ps`, while writing unencrypted secrets to persistent
  disk or logging environment variables leaks credentials into log aggregators.
- **Applicability:** All containerized and host-based application runtimes receiving secrets at startup or runtime.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect deployment configurations and container entrypoints to verify secrets are never passed as CLI flags and are mounted on `tmpfs`
     or fetched directly over TLS into application memory.
  2. Review application logging filters and diagnostic/actuator endpoint configs (`/env`, `/debug/vars`) to confirm secret fields and
     `Authorization` headers are scrubbed or disabled.
  3. Inspect `ps` output or container mount tables on a staging node to verify tmpfs secret mounts have restrictive permissions (`0400` or
     `0440`) and no credentials appear in `/proc/<pid>/cmdline`.
- **Expected Result:** Runtime secrets are delivered via `tmpfs` or authenticated TLS APIs with restrictive permissions, absent from CLI
  arguments, and redacted from logs and diagnostic endpoints.
- **Evidence:** Deployment CSI/tmpfs mount specs, staging mount permission checks, and log scrubbing configurations.
- **Remediation:** Switch CLI secret flags to tmpfs-mounted files or direct secrets-API SDK calls, enforce `0400` file permissions, disable
  unauthenticated debug environment endpoints, and add log redaction filters.
- **References:** NIST SP 800-53 Rev. 5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-SECRETS-005 JWT Signing Key Hygiene and Algorithm Allowlisting

- **Requirement:** JSON Web Tokens (JWTs) used for authentication or authorization MUST conform to RFC 8725 and RFC 7515/7516/7518:
  symmetric HMAC signing secrets (`HS256`/`HS384`/`HS512`) MUST possess at least 256 bits of CSPRNG entropy; asymmetric keys (`ES256`,
  `EdDSA`, `RS256` with >= 2048-bit or preferably 3072-bit RSA) MUST follow NIST SP 800-56A validation; verifiers MUST enforce an explicit
  algorithm allowlist, rejecting `alg: none` and asymmetric/symmetric key-confusion attacks.
- **Security Objective:** Prevent token forgery via weak HMAC brute-forcing, `alg: none` bypasses, or public-key HMAC confusion.
- **Risk:** Weak HMAC JWT secrets can be cracked offline in minutes, while missing algorithm allowlisting lets attackers forge arbitrary
  administrator tokens signed with the server's public RSA key.
- **Applicability:** All identity providers, API gateways, and backend microservices issuing or validating JWT/JWS/JWE payloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect JWT signing/verification middleware across repositories to confirm explicit `algorithms` allowlists are passed to `verify()`
     calls and `alg: none` is rejected:

     ```bash
     rg -n "(jwt\.decode|jwt\.verify|JsonWebToken|JwtParser)" <repo-path>
     ```

  2. Verify that symmetric JWT secrets stored in vaults are >= 256 bits generated by a CSPRNG, and asymmetric tokens prefer `ES256`/`EdDSA`
     with separate signing (`use: sig`) and encryption (`use: enc`) JWKs.
  3. Confirm verifiers validate `iss`, `aud`, `exp`, and `kid` against trusted key sets without blindly fetching arbitrary `jku`/`x5u` URLs.
- **Expected Result:** JWT validators enforce strict algorithm allowlists and claim validation; signing keys meet minimum entropy and key
  length rules; `jku`/`x5u` remote key fetching is disabled or allowlisted.
- **Evidence:** JWT middleware code excerpts, JWK metadata configuration, and negative unit tests rejecting `alg: none` and mismatched
  algorithms.
- **Remediation:** Configure explicit single-algorithm verification allowlists (e.g., permitting only `ES256`), rotate weak HMAC JWT
  secrets to >= 256-bit CSPRNG keys or migrate to asymmetric `ES256`/`EdDSA`, and disable untrusted `jku`/`x5u` header resolution.
- **References:** IETF RFC 8725, Section 3 — <https://www.rfc-editor.org/info/rfc8725>;
  IETF RFC 7515 — <https://www.rfc-editor.org/info/rfc7515>;
  IETF RFC 7516 — <https://www.rfc-editor.org/info/rfc7516>;
  IETF RFC 7518 — <https://www.rfc-editor.org/info/rfc7518>;
  NIST SP 800-56A Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/56/a/r3/final>

### CRY-SECRETS-006 Secrets Access Audit Logging and Anomaly Alerting

- **Requirement:** Centralized secrets managers MUST emit immutable audit logs recording every authentication attempt, secret read, lease
  issuance/revocation, and policy modification—without logging plaintext secret values—forwarded to a central SIEM with alerts for
  unauthorized access denials, unusual read volumes, or human reads of production secrets.
- **Security Objective:** Maintain forensic traceability over credential access and detect credential harvesting or unauthorized vault
  enumeration rapidly.
- **Risk:** Without secrets-access telemetry, attackers using compromised workload identities can harvest all accessible secrets silently
  without triggering detection or enabling scoped incident containment.
- **Applicability:** All secrets vaults, cloud KMS/secrets managers, and centralized SIEM log pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect secrets manager audit device configuration to confirm audit logging is enabled, fail-closed where supported, and forwarding to
     centralized SIEM storage:

     ```bash
     vault audit list -detailed
     ```

  2. Verify sample audit log entries confirm actor identity, source IP, timestamp, operation, and secret path are logged while secret
     values remain HMAC-hashed or omitted.
  3. Review SIEM alert rules to verify detections exist for repeated permission denials, out-of-hours human reads, and policy changes.
- **Expected Result:** Secrets manager audit logging is enabled, omits plaintext secret values, streams to the SIEM, and triggers alerts on
  anomalous access or policy alterations.
- **Evidence:** Vault/cloud audit logging configuration, sanitized sample audit log entry, and SIEM detection rule definitions.
- **Remediation:** Enable secrets vault audit backends (e.g., Vault file/socket audit device + CloudTrail/Monitor logs), verify HMAC masking
  of secret payloads, and deploy SIEM alerts for anomalous access and policy modifications.
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-SECRETS-001 | Centralized Secrets Vault Storage and Access Control | Required | `NOT-TESTED` | | | | |
| CRY-SECRETS-002 | Prohibition of Plaintext Secrets in Environment Configs and Source | Required | `NOT-TESTED` | | | | |
| CRY-SECRETS-003 | Dynamic Short-Lived Credentials and Workload Identity Federation | Required | `NOT-TESTED` | | | | |
| CRY-SECRETS-004 | Secure Runtime Secret Injection and Memory Exposure Minimization | Recommended | `NOT-TESTED` | | | | |
| CRY-SECRETS-005 | JWT Signing Key Hygiene and Algorithm Allowlisting | Required | `NOT-TESTED` | | | | |
| CRY-SECRETS-006 | Secrets Access Audit Logging and Anomaly Alerting | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0), AC-2, AU-2, AU-12, CM-6, IA-5, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 8725 JSON Web Token Best Current Practices — <https://www.rfc-editor.org/info/rfc8725> — IETF-TRUST-LEGAL
- IETF RFC 7515 JSON Web Signature — <https://www.rfc-editor.org/info/rfc7515> — IETF-TRUST-LEGAL
- IETF RFC 7516 JSON Web Encryption — <https://www.rfc-editor.org/info/rfc7516> — IETF-TRUST-LEGAL
- IETF RFC 7518 JSON Web Algorithms — <https://www.rfc-editor.org/info/rfc7518> — IETF-TRUST-LEGAL
- NIST SP 800-56A Key Establishment Schemes (Rev. 3) — <https://csrc.nist.gov/pubs/sp/800/56/a/r3/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Cheat Sheet Series, Secrets Management Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
