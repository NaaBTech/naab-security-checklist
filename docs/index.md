# NaaB Security Checklist

**A research-backed, verifiable cybersecurity checklist knowledge base.**

This is the documentation site. It covers twenty security domains, the controls planned
for each, the technology and environment profiles that assemble those controls, the
standards mappings that trace them, and the reference registry that records where every
standard stands.

The repository's front door — the project introduction, the contribution process, the code
of conduct, the security policy, the changelog and the licence notices — is in the
repository root, not here.

## Where to start

| If you want to… | Go to |
|---|---|
| Understand the model, the priorities and the assessment statuses | [Overview](00-overview/index.md) |
| Filter controls by domain, priority or type | [Control Explorer](00-overview/control-explorer.md) |
| Find the controls for a system or environment | [Profiles](profiles/index.md) |
| Find the controls for a technology area | [Security Domains](00-overview/index.md) |
| Trace a control to an external standard | [Standards Mappings](mappings/index.md) |
| Check which version of a standard is current | [References](references/index.md) |
| Write a checklist or a control | [Authoring a Checklist](00-overview/contributing-checklist.md) |
| See what is planned and what is published | [Roadmap](00-overview/roadmap.md) |

## The shape of a control

Every control in this knowledge base states a testable requirement, the exact procedure to
verify it, the expected result, the evidence to collect, how to remediate a failure, and
the authoritative source it comes from — with the version and the exact requirement
identifier.

The four axes are kept separate on purpose:

| Axis | Values |
|---|---|
| **Priority** | `Required` · `Recommended` · `Advanced` |
| **Risk** | The consequence of not meeting the requirement |
| **Applicability** | When the control binds |
| **Assessment status** | `PASS` · `FAIL` · `PARTIAL` · `NOT-TESTED` · `N/A` |

## Current state

The knowledge base has **all 20 authored domains** (`01`–`20`) at `Draft / Authoring
Complete`, **13 composite environment profiles**, **10 technology profiles**, and **9 standards
mapping CSVs** (`808` traceability rows), totalling **327 security documents** and **2,165
defined controls**. All domains await independent technical review prior to `Published` release.

### Knowledge base summary

| Metric | Value | Breakdown |
|---|---|---|
| Authored security domains | 20 of 20 | Domains 01–20 (`Draft / Authoring Complete`) |
| Security documents | 327 | 304 checklists + 23 profiles (13 environment + 10 technology) |
| Defined controls | 2,165 | `Required`: 1,786 · `Recommended`: 348 · `Advanced`: 31 |
| Verification coverage | 2,165 | `Manual`: 1,020 · `Automated`: 902 · `Hybrid`: 243 |
| Authoritative sources | 255 | Tracked in [source registry](references/source-registry.csv) |
| Standards mapping rows | 808 | Across OWASP ASVS, Top 10, API, WSTG, MASVS, LLM Top 10, NIST CSF, SP 800-53, SSDF |

### Quick navigation matrix by role

| Practitioner role | Primary domains | Recommended profiles | Mappings |
|---|---|---|---|
| System / Infrastructure SRE | [03 Server & OS](03-server-os-security/index.md), [14 Backup & DR](14-backup-disaster-recovery/index.md) | [`production-server.md`](profiles/production-server.md), [`linux-production-server.md`](profiles/linux-production-server.md), [`windows-production-server.md`](profiles/windows-production-server.md) | [NIST SP 800-53](mappings/index.md) |
| Network Security Engineer | [02 Network Security](02-network-security/index.md), [12 Cryptography](12-cryptography-secrets/index.md) | [`enterprise-network.md`](profiles/enterprise-network.md), [`cisco-catalyst-switching.md`](profiles/cisco-catalyst-switching.md) | [NIST CSF](mappings/index.md), [NIST SP 800-53](mappings/index.md) |
| Application / API Developer | [04 Web App](04-web-application-security/index.md), [05 API](05-api-web-services-security/index.md), [12 Cryptography](12-cryptography-secrets/index.md) | [`internet-facing-web-application.md`](profiles/internet-facing-web-application.md), [`public-api-service.md`](profiles/public-api-service.md) | [OWASP ASVS / Top 10 / API / WSTG](mappings/index.md) |
| Cloud / Kubernetes / DevSecOps | [07 Cloud](07-cloud-security/index.md), [08 Containers](08-container-orchestration-security/index.md), [09 DevSecOps](09-devsecops-security/index.md) | [`cloud-environment.md`](profiles/cloud-environment.md), [`kubernetes-cluster.md`](profiles/kubernetes-cluster.md), [`cicd-environment.md`](profiles/cicd-environment.md) | [NIST SSDF](mappings/index.md), [NIST CSF](mappings/index.md) |
| Identity / Database Administrator | [10 IAM](10-identity-access-security/index.md), [06 Database](06-database-security/index.md) | [`saas-multi-tenant-platform.md`](profiles/saas-multi-tenant-platform.md), [`production-database.md`](profiles/production-database.md) | [OWASP ASVS](mappings/index.md), [NIST SP 800-53](mappings/index.md) |
| SOC Analyst / Incident Responder | [13 Logging & SIEM](13-logging-monitoring/index.md), [15 Incident Response](15-incident-response/index.md) | [`security-operations-environment.md`](profiles/security-operations-environment.md) | [NIST CSF](mappings/index.md), [NIST SP 800-53](mappings/index.md) |

Every domain index records its honest development status, and no checklist is marked `Published`
before independent technical review. See the [Roadmap](00-overview/roadmap.md) and
[Phase 0 architecture report](00-overview/phase-0-architecture.md) for details.

---

*NaaB Security Checklist. Project-authored documentation under CC BY-SA 4.0; the
validation tooling under Apache-2.0; third-party material retains its original licence.
See `LICENSE` and `THIRD_PARTY_NOTICES.md` in the repository root.*
