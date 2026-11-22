# 09 · DevSecOps & Software Development Security

**Status:** Draft

## Scope

This domain covers the practices that make software secure *before* it is exposed: the
secure development lifecycle, secure coding and architectural practice, source code and
repository hygiene, CI/CD pipeline integrity, the static and dynamic analysis that runs
inside the pipeline, dependency and software composition analysis, secrets scanning, the
software bill of materials, artefact integrity, build environment security, release and
deployment controls, and the software supply chain as a whole.

It is written against **NIST SP 800-218 (SSDF v1.1)** as the primary source, which gives a
versioned, verifiable practice set across the four practice families — Prepare the
Organization (PO), Protect the Software (PW), Produce Well-Secured Software (PS) and Provide
Responses (PP) — plus the Respond to Vulnerabilities (RV) family for disclosure handling.

This domain describes the *process* that produces secure software. The security
requirements of the resulting artefact are specified in
[04 · Web Application Security](../04-web-application-security/index.md) and
[05 · API & Web Services Security](../05-api-web-services-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| [Secure Software Development Lifecycle (SSDLC)](secure-software-development-lifecycle.md) | `DEV-SDLC` | Draft / Authoring Complete |
| [Secure Coding](secure-coding.md) | `DEV-CODING` | Draft / Authoring Complete |
| [Source Code Security](source-code-security.md) | `DEV-SOURCE` | Draft / Authoring Complete |
| [Git Repository Security](git-repository-security.md) | `DEV-GIT` | Draft / Authoring Complete |
| [Code Review Security](code-review-security.md) | `DEV-REVIEW` | Draft / Authoring Complete |
| [Secrets Scanning](secrets-scanning.md) | `DEV-SECRETS` | Draft / Authoring Complete |
| [CI/CD Pipeline Security](ci-cd-pipeline-security.md) | `DEV-CICD` | Draft / Authoring Complete |
| [Build Environment Security](build-environment-security.md) | `DEV-BUILD` | Draft / Authoring Complete |
| [Infrastructure as Code Security](infrastructure-as-code-security.md) | `DEV-IAC` | Draft / Authoring Complete |
| [Static Application Security Testing (SAST)](static-application-security-testing.md) | `DEV-SAST` | Draft / Authoring Complete |
| [Dynamic Application Security Testing (DAST)](dynamic-application-security-testing.md) | `DEV-DAST` | Draft / Authoring Complete |
| [Software Composition Analysis (SCA)](software-composition-analysis.md) | `DEV-SCA` | Draft / Authoring Complete |
| [Dependency Security](dependency-security.md) | `DEV-DEPS` | Draft / Authoring Complete |
| [Software Bill of Materials (SBOM)](software-bill-of-materials.md) | `DEV-SBOM` | Draft / Authoring Complete |
| [Artifact Integrity](artifact-integrity.md) | `DEV-ARTIFACT` | Draft / Authoring Complete |
| [Release and Deployment Security](release-deployment-security.md) | `DEV-RELEASE` | Draft / Authoring Complete |
| [Software Supply Chain Security](software-supply-chain-security.md) | `DEV-SUPPLY` | Draft / Authoring Complete |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-218 (SSDF) | 1.1 | PO, PW, PS, PP and RV practice families — the organising structure for this domain. |
| NIST SP 800-218A | Rev. 1 | SSDF practices for cyber-AI enabled development. |
| NIST SP 800-161 | Rev. 1 | Cybersecurity supply chain risk management practices. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | SA, SR, CM, SI and RA families as applied to development and build environments. |
| OWASP ASVS | v5.0.0 | V15 Secure Coding and Architecture; V13 Configuration. |
| OWASP Top 10 | 2025 | A03 Software Supply Chain Failures and A08 Software or Data Integrity Failures. |
| OWASP Cheat Sheet Series | — | Secure Coding, Code Review, Dependency Management, Secrets Management, CI/CD and Docker cheat sheets. |
| CIS Controls | v8.1 | Software supply chain and development safeguards. |
| CISA Secure Software Development Practices | — | Secure by Design guidance referenced alongside the SSDF. |
| SLSA | current | Build provenance and artefact integrity levels. |
| CycloneDX / SPDX | current | SBOM formats referenced by the SBOM checklist. |

## Development Notes

- **Pipeline controls are the focus.** A scanner that runs only on a developer's laptop
  provides no assurance. Each analysis checklist verifies that the check runs in the
  pipeline, that the pipeline trigger is enforced rather than advisory, and that findings
  block the release.
- **Supply chain integrity is treated as a chain.** The `DEV-SUPPLY` checklist follows a
  source commit through build, publication, signing and deployment, and identifies for each
  control which link of the chain it protects and what an attacker would need to compromise.
- **Secrets scanning is complemented by prevention.** Detection alone leaves credentials in
  history. The checklist covers push protection, pre-commit hooks, repository history
  remediation and rotation of any exposed value.
- **CI/CD execution safety.** Commands that execute repository-supplied content — including
  pull-request-triggered workflows — are assessed with the untrusted-input risk in mind.

## Related Domains

- [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md) —
  images produced by this pipeline run there.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — signing
  keys and CI secrets.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — third-party
  dependency and vendor risk.
- [20 · Artificial Intelligence Security](../20-ai-security/index.md) — model and dataset
  supply chain.
