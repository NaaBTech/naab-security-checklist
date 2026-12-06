# Artifact Integrity Checklist

## Metadata

- **Checklist ID:** DEV-ARTIFACT
- **Domain:** 09 · DevSecOps & Software Development Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-22
- **Last Reviewed:** 2026-11-22
- **Review Frequency:** Annual
- **Applicable Environments:** CI/CD pipelines, source repositories, build environments, and SDLC workflows
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Software release artifacts—including compiled binaries, container images, virtual machine images, package archives, and installation
installers—represent the culmination of the software engineering lifecycle and the actual code executed in production and customer
environments. If an adversary compromises artifact repositories or tampers with binaries post-build, they can distribute malicious
payloads under trusted brand identities without needing to modify source code repositories or alter version control histories. Ensuring
absolute artifact integrity is therefore a foundational requirement for software supply chain security.

A robust artifact integrity architecture enforces non-repudiable provenance, cryptographic immutability, tamper-evident checksums, and
rigorous access governance across the artifact lifecycle. Artifact storage backends must enforce write-once, read-many (WORM) immutability
to prevent released binaries or container tags from being overwritten. Released artifacts must be cryptographically signed using Sigstore
Cosign or enterprise PKI, accompanied by published SHA-256/SHA-512 checksum manifests, bound immutably to source commit metadata, and
scanned for malware in quarantine buffers prior to promotion. Aligning artifact governance with NIST SP 800-218 (SSDF Practice PS.1) and
SLSA v1.0 guarantees artifact authenticity.

This checklist establishes mandatory security requirements for artifact storage, signing, verification, and lifecycle management.
Assessment procedures verify that artifact repositories enforce immutability policies, release binaries are cryptographically signed,
checksums are verifiable and tamper-evident, repository access enforces least privilege, build metadata binds artifacts to source origins,
quarantine scanning inspects published assets, and decommissioning policies govern artifact deprecation.

## 2. Scope

**In scope**

- Immutable Artifact Repository Storage (`DEV-ARTIFACT-001`)
- Cryptographic Binary and Package Signing (`DEV-ARTIFACT-002`)
- Tamper-Evident Checksum Verification (`DEV-ARTIFACT-003`)
- Granular Artifact Repository Access Control (`DEV-ARTIFACT-004`)
- Artifact Provenance and Build Metadata Attachment (`DEV-ARTIFACT-005`)
- Quarantine and Automated Malware Scanning on Ingestion (`DEV-ARTIFACT-006`)
- Artifact Lifecycle and Decommissioning Governance (`DEV-ARTIFACT-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All production artifact repositories, container registries, and software distribution channels.
- All software releases, packages, and container images distributed to production or external customers.
- All downloadable binary files, installers, firmware images, and package archives.
- All enterprise artifact repositories, OCI registries, and package distribution servers.
- All production releases, software packages, and container images.
- All artifact ingestion gateways, third-party package mirrors, and binary release staging repositories.
- All artifact repositories, package registries, and storage archives across the enterprise.

## 4. Prerequisites

- **Access required:** Read-only access to SCM repository settings, branch protection rules, CI/CD
  workflow YAML, SAST/SCA/DAST consoles, artifact registries, and SDLC policy artifacts.
- **Permissions:** Repository/organization security auditor and pipeline configuration read permissions.
- **Preparation:** Inventory in-scope repositories, CI runners, build pipelines, artifact feeds, and
  deployment gates before inspection.
- **Authorisation:** Verification must be performed with written authorization of engineering and
  DevSecOps leads; active DAST/exploit validation must run exclusively in non-production environments.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DEV-ARTIFACT-001 Immutable Artifact Repository Storage

- **Requirement:** Enterprise artifact repositories and container registries (such as JFrog Artifactory, AWS ECR, Azure ACR, or Harbor)
  MUST enforce immutable storage policies on all release repositories and tags. Once an artifact or container image tag (e.g., `v1.2.3`) is
  published to a release repository, the repository MUST technically block overwriting, updating, or re-publishing under the same tag or
  filename.
- **Security Objective:** Guarantee that released software artifacts and container image tags cannot be overwritten, modified, or silently
  replaced post-publication.
- **Risk:** Permitting mutable release tags allows an attacker or rogue administrator to overwrite a trusted container image or package
  release with a malicious payload while retaining the original tag name, poisoning downstream deployments without triggering version
  alerts.
- **Applicability:** All production artifact repositories, container registries, and software distribution channels.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repository and container registry settings for immutability configurations (e.g., AWS ECR `imageTagMutability: IMMUTABLE` or
     Artifactory repository layout rules).
  2. Attempt to publish a test artifact or Docker tag with the same identifier as an existing release; verify that the registry rejects the
     upload with a conflict error (HTTP 409 Conflict).
  3. Verify that repository deletion permissions are restricted strictly to designated break-glass administrators and require
     multi-party sign-off.
- **Expected Result:** Release repositories enforce strict immutability; attempting to overwrite existing release tags or binaries fails;
  deletion capabilities are strictly restricted.
- **Evidence:** Registry configuration API outputs showing `imageTagMutability: IMMUTABLE` and failed overwrite terminal transcripts.
- **Remediation:** Configure `imageTagMutability: IMMUTABLE` on all production container registries. In package repositories (Artifactory,
  Nexus), disable the `Allow Redeploy` option on release repositories.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-7, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-ARTIFACT-002 Cryptographic Binary and Package Signing

- **Requirement:** All release artifacts (compiled executables, container images, RPM/Deb packages, Java JARs, and installer binaries)
  MUST be cryptographically signed prior to release. Container images MUST be signed using Sigstore Cosign or Notary; Windows binaries
  MUST be signed with Authenticode certificates; Linux packages MUST be signed with GPG keys. The private signing keys MUST be protected
  within hardware security modules (HSMs) or managed key management services (KMS).
- **Security Objective:** Provide cryptographic proof of software origin, authenticity, and non-repudiation, enabling consumers and runtime
  environments to verify that artifacts have not been modified since creation.
- **Risk:** Unsigned binaries and container images can be tampered with in transit or on mirror servers; consumers have no cryptographic
  means of distinguishing authentic vendor binaries from trojanized malware.
- **Applicability:** All software releases, packages, and container images distributed to production or external customers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect release build workflows for automated signing steps (e.g., `cosign sign`, `signtool.exe`, or `gpg --sign`).
  2. Verify that signing keys are sourced from secure KMS/HSM providers or use Sigstore keyless OIDC identities.
  3. Verify the signature on a release binary or container image using the vendor public key or Cosign verification:
     `cosign verify --certificate-identity <id> --certificate-oidc-issuer <issuer> <image-digest>`
  4. Confirm that signature verification succeeds and confirms signature validity against the official release key.
- **Expected Result:** All release binaries and container images contain valid cryptographic signatures; verification succeeds using
  authorized public keys or identity certificates.
- **Evidence:** Signature verification command transcripts, certificate transparency log entries (Rekor), and public certificate metadata.
- **Remediation:** Implement automated signing in release pipelines using Sigstore Cosign for containers or cloud HSM-backed keys for
  native binaries. Publish public keys and certificate fingerprints in documentation.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-7, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>

### DEV-ARTIFACT-003 Tamper-Evident Checksum Verification

- **Requirement:** Every released software artifact MUST have cryptographic checksums (SHA-256 and SHA-512) published alongside the
  artifact in release portals and download mirrors. Checksum manifest files (e.g., `SHA256SUMS`) MUST themselves be cryptographically
  signed by the release engineering key, enabling automated verification of downloaded files before installation or execution.
- **Security Objective:** Enable downstream consumers and automated deployment scripts to verify the byte-level integrity of downloaded
  files against an authoritative, signed manifest.
- **Risk:** Attackers who compromise content delivery networks (CDNs) or download mirrors can serve backdoored binary files to consumers;
  without signed checksum manifests, users cannot detect corrupted or modified downloads.
- **Applicability:** All downloadable binary files, installers, firmware images, and package archives.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Download a release binary and its corresponding signed checksum file (e.g., `SHA256SUMS` and `SHA256SUMS.sig`).
  2. Verify the cryptographic signature on the checksum file using the release GPG or Cosign public key.
  3. Compute the cryptographic hash of the downloaded binary: `sha256sum <binary-file>`.
  4. Verify that the computed hash exactly matches the hash listed in the signed checksum manifest.
- **Expected Result:** Checksum manifest is cryptographically signed; computed file hashes match the manifest exactly; verification
  commands succeed without mismatch.
- **Evidence:** Downloaded checksum manifests, GPG/Cosign signature verification logs, and sha256sum verification transcripts.
- **Remediation:** Automate checksum generation in release pipelines (`sha256sum * > SHA256SUMS`). Sign the checksum file with the official
  release key and publish both assets alongside downloadable binaries.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-ARTIFACT-004 Granular Artifact Repository Access Control

- **Requirement:** Access to enterprise artifact repositories and container registries MUST enforce strict Role-Based Access Control (RBAC)
  following the principle of least privilege. Publishing permissions to production release repositories MUST be restricted strictly to
  dedicated CI/CD service accounts with short-lived, dynamically requested credentials. Interactive human developer accounts MUST be
  limited to read-only access.
- **Security Objective:** Prevent unauthorized artifact publication, deletion, or tampering by restricting write access to authorized
  automation pipelines.
- **Risk:** Granting broad write permissions to individual developers allows compromised developer workstations or rogue insiders to
  publish unreviewed, malicious binaries directly into production repositories.
- **Applicability:** All enterprise artifact repositories, OCI registries, and package distribution servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit user permissions and access control lists (ACLs) in the artifact repository.
  2. Verify that production release repositories allow write permissions only to designated CI/CD service accounts.
  3. Verify that interactive developer accounts have read-only permissions on release repositories.
  4. Verify that publishing credentials used by CI runners are short-lived tokens or OIDC-federated credentials rather than static API keys.
- **Expected Result:** Only dedicated CI service accounts can publish to release repositories; interactive users have read-only access;
  publishing tokens are short-lived.
- **Evidence:** Artifact repository permission role assignments, user access audits, and service account configuration exports.
- **Remediation:** Restrict release repository write permissions to dedicated CI service accounts. Revoke individual developer write access
  to production repositories. Configure token expiration and OIDC federation for CI publishers.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-ARTIFACT-005 Artifact Provenance and Build Metadata Attachment

- **Requirement:** Release artifacts MUST have authenticated provenance metadata attached that cryptographically binds the artifact to its
  exact source origin. Provenance metadata MUST capture the repository URL, exact source commit SHA, workflow run ID, triggering actor,
  build parameters, and runner environment digest, conforming to SLSA v1.0 Provenance specification.
- **Security Objective:** Provide immutable, verifiable traceability linking every production artifact back to the exact audited source
  code commit that generated it.
- **Risk:** Without cryptographic provenance, organizations cannot verify whether a binary was legitimately produced by an approved CI/CD
  pipeline or built on an unauthorized external machine and injected into the repository.
- **Applicability:** All production releases, software packages, and container images.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the release artifact or container image for attached SLSA provenance attestations.
  2. For container images, verify the SLSA v1.0 provenance attestation using Cosign or SLSA verifier tools:
     `cosign verify-attestation --type slsaprovenance1 <image-digest>`
  3. Inspect the attestation payload JSON; confirm that `externalParameters.source` matches the official repository and commit SHA.
  4. Verify that the builder identity corresponds to the authorized CI/CD orchestrator runner.
- **Expected Result:** Provenance attestation is cryptographically bound to the artifact; metadata accurately reflects the authorized
  source repository, commit SHA, and builder environment.
- **Evidence:** Verified SLSA provenance JSON documents and verification tool output transcripts.
- **Remediation:** Integrate SLSA provenance generators (such as `slsa-github-generator`) into release build workflows. Attach the
  resulting provenance attestation to the artifact during publication.
- **References:** SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  in-toto Supply Chain Security Framework — <https://in-toto.io/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-ARTIFACT-006 Quarantine and Automated Malware Scanning on Ingestion

- **Requirement:** Artifact repositories MUST route newly uploaded binary packages, third-party libraries, and container images through
  an automated quarantine buffer prior to making them available in general consumption repositories. Ingestion pipelines MUST scan assets
  for known malware signatures, suspicious packing, and embedded credential patterns, automatically rejecting assets triggering alerts.
- **Security Objective:** Intercept poisoned or malicious binary assets before they are distributed to runtime environments or developers.
- **Risk:** Malicious packages or compromised build outputs can bypass static source code analysis; without binary-level malware scanning,
  backdoored executables enter release distribution pipelines undetected.
- **Applicability:** All artifact ingestion gateways, third-party package mirrors, and binary release staging repositories.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect artifact repository ingestion workflows for quarantine buffer and malware scanning configurations.
  2. Verify that uploaded artifacts are held in an isolated staging repository while automated anti-malware and dynamic analyzers execute.
  3. Verify that scanning tools evaluate file signatures, binary packers, and known threat indicators.
  4. Test uploading a benign test file containing a standard test signature (EICAR); verify that the repository rejects
     and deletes the file.
- **Expected Result:** Uploaded artifacts enter an automated quarantine buffer; malware scanning executes automatically; assets triggering
  alerts are blocked and deleted.
- **Evidence:** Ingestion pipeline configuration files, malware scanner logs, and quarantine rejection audit transcripts.
- **Remediation:** Deploy automated binary scanning plugins (such as JFrog Xray or ClamAV scanners) on artifact ingestion endpoints.
  Configure staging buffers that promote assets to release status only after clean scan completion.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-3, SA-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-ARTIFACT-007 Artifact Lifecycle and Decommissioning Governance

- **Requirement:** Organizations MUST maintain formal artifact lifecycle and decommissioning policies. Artifact repositories MUST
  enforce documented retention schedules for intermediate build outputs, while maintaining immutable archiving for production releases.
  When an artifact is decommissioned or recalled due to a critical vulnerability, formal revocation procedures MUST mark the artifact
  as deprecated or tombstoned to prevent future deployments.
- **Security Objective:** Ensure old, vulnerable, or unauthorized binaries are systematically decommissioned while preserving necessary
  audit histories and preventing accidental redeployment.
- **Risk:** Unmanaged artifact retention leads to accumulation of ancient, unpatched binary releases that developers or deployment scripts
  can inadvertently pull into production, reintroducing legacy vulnerabilities.
- **Applicability:** All artifact repositories, package registries, and storage archives across the enterprise.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review organizational artifact retention and deprecation policy documentation.
  2. Inspect repository lifecycle cleanup rules; verify that intermediate, non-release build artifacts (e.g., PR builds) are automatically
     purged after defined retention periods (e.g., 30 days).
  3. Verify that production release artifacts are preserved permanently in immutable archive repositories.
  4. Test the artifact revocation workflow; confirm that revoked or recalled artifacts are flagged as deprecated or blocked from download.
- **Expected Result:** Intermediate artifacts are cleaned up automatically; release artifacts are permanently archived; deprecated or
  revoked binaries are blocked from active deployment.
- **Evidence:** Repository cleanup policy rules, artifact lifecycle documentation, and revocation status demonstration records.
- **Remediation:** Configure automated lifecycle management rules in artifact repositories to purge ephemeral build artifacts after 30 days.
  Establish a documented process for deprecating and tombstoning compromised release versions.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SI-2, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-ARTIFACT-001 | Immutable Artifact Repository Storage | Required | NOT-TESTED | | | | |
| DEV-ARTIFACT-002 | Cryptographic Binary and Package Signing | Required | NOT-TESTED | | | | |
| DEV-ARTIFACT-003 | Tamper-Evident Checksum Verification | Required | NOT-TESTED | | | | |
| DEV-ARTIFACT-004 | Granular Artifact Repository Access Control | Required | NOT-TESTED | | | | |
| DEV-ARTIFACT-005 | Artifact Provenance and Build Metadata Attachment | Required | NOT-TESTED | | | | |
| DEV-ARTIFACT-006 | Quarantine and Automated Malware Scanning on Ingestion | Recommended | NOT-TESTED | | | | |
| DEV-ARTIFACT-007 | Artifact Lifecycle and Decommissioning Governance | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- Sigstore Documentation — <https://docs.sigstore.dev/> — APACHE-2.0
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- in-toto Supply Chain Security Framework (1.0) — <https://in-toto.io/> — Apache-2.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
