# Software Bill of Materials (SBOM) Checklist

## Metadata

- **Checklist ID:** DEV-SBOM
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

A Software Bill of Materials (SBOM) provides an exhaustive, machine-readable inventory of all software components, direct and transitive
libraries, operating system packages, compiler toolchains, and proprietary modules that comprise a software release artifact. Driven by
regulatory compliance directives (including US Executive Order 14028, EU Cyber Resilience Act, and NIST SP 800-218), generating and
maintaining accurate SBOMs has transitioned from an optional operational convenience into a mandatory software supply chain security
imperative. An accurate SBOM enables immediate, automated vulnerability impact assessment whenever new zero-day vulnerabilities emerge.

Modern enterprise SBOM management requires standardized, interoperable data formats, continuous integration automation, cryptographic
provenance, and active vulnerability exploitability exchange. Release pipelines must automatically generate SBOMs using authoritative
specifications—principally OWASP CycloneDX (v1.6) or System Package Data Exchange (SPDX v2.3 / ISO/IEC 5962:2021). Furthermore, generated
SBOMs must be cryptographically signed using tools like Sigstore Cosign, paired with Vulnerability Exploitability eXchange (VEX) statements
to communicate true runtime exploitability, and continuously ingested into security data lakes for retrospective vulnerability scanning.

This checklist establishes mandatory technical security requirements for SBOM generation, signing, validation, and lifecycle management.
Assessment procedures verify that SBOMs are generated automatically during CI builds, component cataloging is complete across all layers,
SBOMs are cryptographically signed with tamper-evident attestations, VEX statements clarify vulnerability relevance, distribution
channels provide secure access to authorized consumers, published SBOMs undergo retrospective monitoring, and complex systems maintain
hierarchical SBOM aggregation.

## 2. Scope

**In scope**

- Automated Build-Time SBOM Generation (`DEV-SBOM-001`)
- Comprehensive Component and Toolchain Cataloging (`DEV-SBOM-002`)
- Cryptographic SBOM Signing and Attestation (`DEV-SBOM-003`)
- Vulnerability Exploitability eXchange (VEX) Integration (`DEV-SBOM-004`)
- SBOM Publication and Secure Distribution (`DEV-SBOM-005`)
- Continuous SBOM Ingestion and Retrospective Monitoring (`DEV-SBOM-006`)
- Multi-Tier and Hierarchical SBOM Aggregation (`DEV-SBOM-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All production software build and release packaging pipelines.
- All generated SBOMs across all software packaging ecosystems.
- All production releases, container images, and distributed software packages.
- All production software products and microservices distributed to customers or internal teams.
- All commercial software products, APIs, and enterprise internal systems.
- All deployed production applications, firmware, and customer-facing releases.
- All containerized workloads, distributed microservice architectures, and composite software systems.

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

### DEV-SBOM-001 Automated Build-Time SBOM Generation

- **Requirement:** CI/CD build pipelines MUST automatically generate machine-readable Software Bill of Materials (SBOM) documents for
  every production release artifact (including binaries, container images, firmware, and software packages). SBOMs MUST be produced in
  conformance with recognized open standards: either OWASP CycloneDX (version 1.5 or 1.6) or SPDX (version 2.3 or 3.0).
- **Security Objective:** Ensure that every deployed software artifact is accompanied by a standardized, machine-readable inventory of its
  constituent components generated at build time.
- **Risk:** Without automated build-time SBOM generation, organizations cannot determine which applications contain vulnerable components
  when new zero-day vulnerabilities (e.g., Log4Shell) are publicly disclosed, delaying remediation for weeks or months.
- **Applicability:** All production software build and release packaging pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD build workflows for automated SBOM generation steps (e.g., using Syft, Trivy, or CycloneDX CLI).
  2. Verify that SBOM generation executes as part of the release packaging job prior to artifact publication.
  3. Validate the generated SBOM file syntax against authoritative CycloneDX or SPDX JSON schema validators.
  4. Verify that generated SBOM files are archived and published alongside release artifacts.
- **Expected Result:** Valid CycloneDX or SPDX SBOM files are automatically generated during release builds; SBOM syntax validates
  cleanly against official schemas.
- **Evidence:** Pipeline workflow YAML files, build execution transcripts, and validated release SBOM JSON files.
- **Remediation:** Integrate SBOM generator tools (such as Syft or CycloneDX plugins) into release build workflows. Configure pipelines to
  validate the generated SBOM output against official JSON schemas before publishing.
- **References:** CycloneDX Specification — <https://cyclonedx.org/specification/overview/>;
  SPDX Specification — <https://spdx.github.io/spdx-spec/v2.3/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-SBOM-002 Comprehensive Component and Toolchain Cataloging

- **Requirement:** Generated SBOMs MUST capture comprehensive metadata for all components across the entire artifact hierarchy. Metadata
  MUST include exact package names, component versions, package URL identifiers (purl), cryptographic SHA-256 or SHA-512 hashes,
  declared open-source licenses, supplier/author identities, and the compiler or build environment toolchain utilized during construction.
- **Security Objective:** Provide granular, non-ambiguous component identification necessary for automated vulnerability matching and
  licensing compliance.
- **Risk:** Incomplete or ambiguous SBOMs lacking package URLs (purl) or cryptographic hashes prevent automated scanners from accurately
  matching components to vulnerability databases, generating severe false positives or missing critical flaws.
- **Applicability:** All generated SBOMs across all software packaging ecosystems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect generated SBOM JSON files using jq or automated SBOM linters.
  2. Verify that every component entry contains a valid Package URL (`purl`) string conforming to the purl specification.
  3. Verify that cryptographic checksums (SHA-256 or SHA-512) are recorded for all listed binary files and dependency archives.
  4. Verify that component entries record declared licenses (SPDX license expression) and supplier details.
  5. Check metadata blocks to confirm that compiler versions and build toolchain dependencies are documented.
- **Expected Result:** SBOM contains complete component metadata, valid purl strings, cryptographic hashes, and build toolchain details.
- **Evidence:** Query outputs of parsed SBOM JSON files confirming presence of required metadata fields across all components.
- **Remediation:** Configure SBOM generation tools with deep inspection flags (e.g., enabling OS package scanning and file hashing in
  Syft). Ensure build toolchain metadata is captured in the SBOM metadata header.
- **References:** CycloneDX Specification — <https://cyclonedx.org/specification/overview/>;
  SPDX Specification — <https://spdx.github.io/spdx-spec/v2.3/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OWASP ASVS v5.0.0, V15.1.2 — <https://asvs.owasp.org/>

### DEV-SBOM-003 Cryptographic SBOM Signing and Attestation

- **Requirement:** All generated SBOM documents MUST be cryptographically signed using established code-signing keys or Sigstore Cosign
  keyless signing mechanisms. The signature and associated in-toto attestation MUST be published alongside the SBOM, binding the bill of
  materials immutably to the specific binary or container image digest it describes.
- **Security Objective:** Guarantee the authenticity, origin integrity, and non-repudiation of published SBOMs, preventing tampering or
  fraudulent component claims.
- **Risk:** Unsigned SBOMs can be modified or forged by malicious actors or compromised intermediaries to conceal vulnerable components
  or inject fraudulent compliance assertions.
- **Applicability:** All production releases, container images, and distributed software packages.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect release pipeline workflows for cryptographic signing steps following SBOM generation.
  2. For container images, verify that Cosign attaches the signed SBOM as an in-toto attestation (`cosign attest --type cyclonedx`).
  3. Verify the cryptographic signature using Cosign or public key verification tools:
     `cosign verify-attestation --type cyclonedx --certificate-identity <id> --certificate-oidc-issuer <issuer> <image-digest>`
  4. Confirm that signature verification succeeds and confirms provenance against the authorized build identity.
- **Expected Result:** SBOM is cryptographically signed and attached as an immutable attestation; signature verification validates the
  authorized builder identity and image digest.
- **Evidence:** Cosign verification transcripts, public certificate transparency log entries (Rekor), and attached in-toto attestation JSON.
- **Remediation:** Add a signing step to CI workflows using `cosign attest` or internal PKI tooling to sign generated SBOMs before
  publishing to artifact registries.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>;
  in-toto Supply Chain Security Framework — <https://in-toto.io/>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>

### DEV-SBOM-004 Vulnerability Exploitability eXchange (VEX) Integration

- **Requirement:** Organizations MUST support Vulnerability Exploitability eXchange (VEX) companion statements (conforming to CycloneDX VEX
  or CSAF 2.0 standards) alongside published SBOMs. VEX statements MUST document whether identified vulnerabilities are genuinely
  exploitable in the context of the running application or whether they are non-exploitable due to uninvoked code paths, architectural
  isolation, or compensating controls.
- **Security Objective:** Eliminate false-alarm fatigue and communicate true vulnerability exploitability context to downstream consumers
  and security auditors.
- **Risk:** Without VEX statements, downstream consumers are forced to manually investigate hundreds of theoretical vulnerabilities in
  dormant or uncalled library code, creating massive remediation friction and distracting from genuinely exploitable risks.
- **Applicability:** All production software products and microservices distributed to customers or internal teams.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect release documentation and artifact repositories for VEX statement files (`vex.json`).
  2. Verify that VEX statements adhere to CycloneDX VEX schema or OASIS CSAF 2.0 format.
  3. Verify that non-exploitable findings provide standard machine-readable justification codes (e.g., `code_not_reachable`,
     `inline_mitigation_already_exists`).
  4. Confirm that VEX assertions are authored or reviewed by qualified application security engineers.
- **Expected Result:** VEX companion documents accompany release SBOMs; non-exploitable vulnerabilities include formal machine-readable
  justifications; exploitability context reduces consumer triage overhead.
- **Evidence:** Published VEX JSON documents and AppSec justification sign-off records.
- **Remediation:** Integrate VEX authoring tools (such as OpenVEX or CycloneDX VEX generators) into vulnerability triage workflows.
  Publish VEX metadata alongside release SBOMs to communicate verified non-exploitability status.
- **References:** CycloneDX Specification — <https://cyclonedx.org/specification/overview/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>
  (ASVS 5.0.0 has no VEX requirement; V15.2.4 covers dependency-confusion resistance.)

### DEV-SBOM-005 SBOM Publication and Secure Distribution

- **Requirement:** Generated SBOMs and VEX statements MUST be published through secure, authenticated distribution channels alongside
  software release assets. For container images, SBOMs MUST be published directly to OCI registries as discoverable artifacts; for software
  packages, SBOMs MUST be accessible via authenticated customer portals or secure API endpoints enforcing authorization.
- **Security Objective:** Provide authorized customers, auditors, and internal stakeholders with frictionless, reliable access to accurate
  software supply chain inventories.
- **Risk:** Failure to provide accessible SBOMs impairs customer compliance with federal and industry cybersecurity mandates, creating
  commercial barriers and delaying security assessments.
- **Applicability:** All commercial software products, APIs, and enterprise internal systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. For container images, verify that SBOMs are pushed to OCI registries and queryable via Cosign (`cosign download attestation <image>`).
  2. For software releases, verify that release asset downloads include corresponding `.cyclonedx.json` or `.spdx.json` files.
  3. Verify that access to proprietary application SBOMs requires valid customer authentication and role-based authorization.
  4. Confirm that public open-source releases make SBOMs freely available in release asset attachments.
- **Expected Result:** SBOMs are reliably published to OCI registries and release download channels; authenticated access controls protect
  proprietary architectures.
- **Evidence:** Terminal transcripts demonstrating successful SBOM downloads from OCI registries and release portal URLs.
- **Remediation:** Configure CI/CD release workflows to automatically push SBOM attestations to container registries and upload SBOM JSON
  files as GitHub/GitLab release assets.
- **References:** CycloneDX Specification — <https://cyclonedx.org/specification/overview/>;
  SPDX Specification — <https://spdx.github.io/spdx-spec/v2.3/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-SBOM-006 Continuous SBOM Ingestion and Retrospective Monitoring

- **Requirement:** Organizations MUST ingest all published release SBOMs into a centralized vulnerability management platform or SBOM
  repository (such as Dependency-Track, Guac, or enterprise ASPM tools). The platform MUST continuously monitor the static SBOM inventory
  against newly published CVE feeds, generating immediate security alerts whenever a newly disclosed vulnerability affects any deployed
  release.
- **Security Objective:** Provide ongoing retrospective vulnerability monitoring for software releases throughout their operational
  lifecycle, without requiring active rebuilds or code re-scans.
- **Risk:** Vulnerabilities are frequently discovered in components months or years after a release is deployed; without retrospective
  SBOM monitoring, organizations remain unaware that deployed production software has become vulnerable.
- **Applicability:** All deployed production applications, firmware, and customer-facing releases.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the centralized SBOM management platform (e.g., OWASP Dependency-Track).
  2. Verify that release pipelines automatically upload generated SBOMs to the platform via API.
  3. Verify that the platform synchronizes with vulnerability databases (NVD, GitHub Advisories, OSV) on a daily schedule.
  4. Confirm that newly published vulnerabilities matching ingested SBOM components trigger real-time alerts to the AppSec team.
- **Expected Result:** Centralized platform tracks all production SBOMs; continuous vulnerability feed matching triggers automated alerts
  on newly published CVEs affecting deployed versions.
- **Evidence:** Centralized SBOM repository dashboard screenshots, API ingestion logs, and retrospective alert notification records.
- **Remediation:** Deploy OWASP Dependency-Track or an equivalent ASPM solution. Configure CI release pipelines to push generated SBOMs
  to the platform API immediately upon release creation.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, RA-5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CycloneDX Specification — <https://cyclonedx.org/specification/overview/>

### DEV-SBOM-007 Multi-Tier and Hierarchical SBOM Aggregation

- **Requirement:** For complex distributed architectures, container images, and multi-service platforms, organizations MUST generate
  hierarchical (nested) SBOMs that aggregate component inventories across all tiers—including the base operating system image, runtime
  dependencies, microservices, and third-party commercial plugins—into a unified, navigable composite bill of materials.
- **Security Objective:** Ensure complete end-to-end supply chain visibility across multi-component platforms, container layers, and
  microservice architectures.
- **Risk:** Generating SBOMs for application code alone while omitting base container operating systems (e.g., glibc, OpenSSL, curl) blinds
  security teams to severe infrastructure vulnerabilities present in container base images.
- **Applicability:** All containerized workloads, distributed microservice architectures, and composite software systems.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the composite release SBOM for a representative containerized application.
  2. Verify that the SBOM contains components from both the base operating system (e.g., Debian/Alpine packages) and the application layer
     (e.g., npm or Python packages).
  3. Verify that component relationships (e.g., `depends-on`, `contains`, `built-from`) are properly articulated using standard schema
     relationship syntax.
  4. Confirm that composite platform releases link child microservice SBOMs into a master bill of materials.
- **Expected Result:** Hierarchical SBOMs capture both OS packages and application dependencies; component relationships are formally
  modeled; composite platforms provide full stack visibility.
- **Evidence:** Parsed multi-tier SBOM JSON demonstrating distinct component groupings for OS layers and application runtimes.
- **Remediation:** Configure SBOM tools (such as Syft or Trivy) to analyze container filesystems comprehensively, capturing both package
  manager dependencies and system-level OS packages. Use CycloneDX composition syntax to structure multi-tier architectures.
- **References:** CycloneDX Specification — <https://cyclonedx.org/specification/overview/>;
  SPDX Specification — <https://spdx.github.io/spdx-spec/v2.3/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OWASP ASVS v5.0.0, V15.1.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SBOM-001 | Automated Build-Time SBOM Generation | Required | NOT-TESTED | | | | |
| DEV-SBOM-002 | Comprehensive Component and Toolchain Cataloging | Required | NOT-TESTED | | | | |
| DEV-SBOM-003 | Cryptographic SBOM Signing and Attestation | Required | NOT-TESTED | | | | |
| DEV-SBOM-004 | Vulnerability Exploitability eXchange (VEX) Integration | Recommended | NOT-TESTED | | | | |
| DEV-SBOM-005 | SBOM Publication and Secure Distribution | Required | NOT-TESTED | | | | |
| DEV-SBOM-006 | Continuous SBOM Ingestion and Retrospective Monitoring | Required | NOT-TESTED | | | | |
| DEV-SBOM-007 | Multi-Tier and Hierarchical SBOM Aggregation | Recommended | NOT-TESTED | | | | |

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

- CycloneDX Specification (1.6) — <https://cyclonedx.org/specification/overview/> — Apache-2.0
- System Package Data Exchange (SPDX) Specification (2.3) — <https://spdx.github.io/spdx-spec/v2.3/> —
  CC-BY-3.0
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- Sigstore Documentation — <https://docs.sigstore.dev/> — APACHE-2.0
- in-toto Supply Chain Security Framework (1.0) — <https://in-toto.io/> — Apache-2.0
- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
