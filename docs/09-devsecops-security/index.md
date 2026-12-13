---
title: 09 DevSecOps and Software Development Security
---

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
versioned, verifiable practice set across the four practice groups — Prepare the
Organization (PO), Protect the Software (PS), Produce Well-Secured Software (PW) and
Respond to Vulnerabilities (RV).

This domain describes the *process* that produces secure software. The security
requirements of the resulting artefact are specified in
[04 · Web Application Security](../04-web-application-security/index.md) and
[05 · API & Web Services Security](../05-api-web-services-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Secure Software Development Lifecycle (SSDLC) | `DEV-SDLC` | Draft | Authoring Complete | 7 | [View](secure-software-development-lifecycle.md) |
| Secure Coding | `DEV-CODING` | Draft | Authoring Complete | 7 | [View](secure-coding.md) |
| Source Code Security | `DEV-SOURCE` | Draft | Authoring Complete | 7 | [View](source-code-security.md) |
| Git Repository Security | `DEV-GIT` | Draft | Authoring Complete | 7 | [View](git-repository-security.md) |
| Code Review Security | `DEV-REVIEW` | Draft | Authoring Complete | 7 | [View](code-review-security.md) |
| Secrets Scanning | `DEV-SECRETS` | Draft | Authoring Complete | 7 | [View](secrets-scanning.md) |
| CI/CD Pipeline Security | `DEV-CICD` | Draft | Authoring Complete | 7 | [View](ci-cd-pipeline-security.md) |
| Build Environment Security | `DEV-BUILD` | Draft | Authoring Complete | 7 | [View](build-environment-security.md) |
| Infrastructure as Code Security | `DEV-IAC` | Draft | Authoring Complete | 7 | [View](infrastructure-as-code-security.md) |
| Static Application Security Testing (SAST) | `DEV-SAST` | Draft | Authoring Complete | 7 | [View](static-application-security-testing.md) |
| Dynamic Application Security Testing (DAST) | `DEV-DAST` | Draft | Authoring Complete | 7 | [View](dynamic-application-security-testing.md) |
| Software Composition Analysis (SCA) | `DEV-SCA` | Draft | Authoring Complete | 7 | [View](software-composition-analysis.md) |
| Dependency Security | `DEV-DEPS` | Draft | Authoring Complete | 7 | [View](dependency-security.md) |
| Software Bill of Materials (SBOM) | `DEV-SBOM` | Draft | Authoring Complete | 7 | [View](software-bill-of-materials.md) |
| Artifact Integrity | `DEV-ARTIFACT` | Draft | Authoring Complete | 7 | [View](artifact-integrity.md) |
| Release and Deployment Security | `DEV-RELEASE` | Draft | Authoring Complete | 7 | [View](release-deployment-security.md) |
| Software Supply Chain Security | `DEV-SUPPLY` | Draft | Authoring Complete | 7 | [View](software-supply-chain-security.md) |
| **Total** | | | | **119** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 17 security documents · 119 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 93 · `Recommended`: 25 · `Advanced`: 1 |
| **Verification types** | `Automated`: 101 · `Hybrid`: 0 · `Manual`: 18 |
| **Related environment profiles** | [`cicd-environment.md`](../profiles/cicd-environment.md), [`public-api-service.md`](../profiles/public-api-service.md) |
| **Standards mappings** | [`nist-ssdf.csv`](../mappings/nist-ssdf.csv), [`owasp-top10.csv`](../mappings/owasp-top10.csv), [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-218 (SSDF) | 1.1 | PO, PS, PW and RV practice groups — the organising structure for this domain. |
| NIST SP 800-218A | Jul 2024 | SSDF practices for generative AI and dual-use foundation models. |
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
