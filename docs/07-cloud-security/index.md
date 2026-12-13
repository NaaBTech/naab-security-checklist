---
title: 07 Cloud Security
---

# 07 · Cloud Security

**Status:** Draft

## Scope

This domain covers security in public cloud environments: how identity and access is
managed, how networks are segmented, how storage and compute are configured, how
configuration is governed across the estate, how logging and monitoring are enabled, how
encryption is applied, how backups and recovery work, how cloud resources are exposed to the
internet unintentionally, how SaaS applications are governed, and how responsibility is
divided between the cloud provider and the customer.

It contains universal cloud controls plus provider profiles for AWS, Microsoft Azure and
Google Cloud Platform. As in the database domain, provider-specific material uses the
provider as the topic segment (`CLD-AWS-001`, `CLD-AZURE-001`, `CLD-GCP-001`) so that an AWS
control is never read as an Azure or GCP control.

This domain does **not** cover the virtual machines running inside the cloud; their operating
system configuration is [03 · Server & OS Security](../03-server-os-security/index.md), and
their containerised form is [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md).

## Planned Checklists

This domain consists of 14 universal cloud security checklists (98 controls) and 3 provider technology profiles (21 controls),
totaling 17 security documents and 119 controls:

### Universal Cloud Security Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Cloud Architecture Security | `CLD-ARCH` | Draft | Authoring Complete | 7 | [View](cloud-architecture-security.md) |
| Cloud Backup and Recovery | `CLD-BACKUP` | Draft | Authoring Complete | 7 | [View](cloud-backup-recovery.md) |
| Cloud Compute Security | `CLD-COMPUTE` | Draft | Authoring Complete | 7 | [View](cloud-compute-security.md) |
| Cloud Configuration Management | `CLD-CONFIG` | Draft | Authoring Complete | 7 | [View](cloud-configuration-management.md) |
| Cloud Encryption | `CLD-ENCRYPTION` | Draft | Authoring Complete | 7 | [View](cloud-encryption.md) |
| Cloud Identity and Access Management | `CLD-IAM` | Draft | Authoring Complete | 7 | [View](cloud-iam.md) |
| Cloud Logging and Monitoring | `CLD-LOGGING` | Draft | Authoring Complete | 7 | [View](cloud-logging-monitoring.md) |
| Cloud Network Security | `CLD-NETWORK` | Draft | Authoring Complete | 7 | [View](cloud-network-security.md) |
| Cloud Resource Exposure | `CLD-EXPOSURE` | Draft | Authoring Complete | 7 | [View](cloud-resource-exposure.md) |
| Cloud Shared Responsibility Model | `CLD-SHARED` | Draft | Authoring Complete | 7 | [View](cloud-shared-responsibility-model.md) |
| Cloud Storage Security | `CLD-STORAGE` | Draft | Authoring Complete | 7 | [View](cloud-storage-security.md) |
| Cloud Workload Protection | `CLD-WORKLOAD` | Draft | Authoring Complete | 7 | [View](cloud-workload-protection.md) |
| Multi-Tenant Cloud Security | `CLD-MULTITENANT` | Draft | Authoring Complete | 7 | [View](multi-tenant-cloud-security.md) |
| SaaS Security | `CLD-SAAS` | Draft | Authoring Complete | 7 | [View](saas-security.md) |

### Cloud Provider Technology Profiles

| Technology Profile | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Amazon Web Services Profile | `CLD-AWS` | Draft | Authoring Complete | 7 | [View](aws-profile.md) |
| Microsoft Azure Profile | `CLD-AZURE` | Draft | Authoring Complete | 7 | [View](azure-profile.md) |
| Google Cloud Platform Profile | `CLD-GCP` | Draft | Authoring Complete | 7 | [View](gcp-profile.md) |
| **Domain Total** | | | | **119** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 17 security documents · 119 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 109 · `Recommended`: 10 · `Advanced`: 0 |
| **Verification types** | `Automated`: 116 · `Hybrid`: 0 · `Manual`: 3 |
| **Related environment profiles** | [`cloud-environment.md`](../profiles/cloud-environment.md), [`saas-multi-tenant-platform.md`](../profiles/saas-multi-tenant-platform.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-145 | — | Cloud computing definitions and the shared responsibility model. |
| NIST SP 800-207 | Aug 2020 | Zero Trust Architecture — the basis for cloud identity and network controls. |
| NIST SP 800-190 | — | Application container security. |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | Control families applied to cloud workloads. |
| NIST CSF 2.0 | — | Organising framework, with the CSF 2.0 Informative References providing provider mappings. |
| CIS Controls | v8.1 | Cloud and data centre protection safeguards. |
| CIS Benchmarks | per provider | Cloud provider configuration baselines — referenced as **alignment** only. |
| Provider documentation | current | AWS, Azure and Google Cloud official security, IAM and logging documentation, cited per page. |

## Development Notes

- **The shared responsibility model is a control, not a disclaimer.** The `CLD-SHARED`
  checklist verifies that responsibility boundaries are documented per workload, that the
  customer's responsibilities are actually implemented, and that misattribution of the model
  ("the provider handles it") is identified as a finding.
- **Service-specific capability is version-pinned.** A provider feature — for example an
  organisation-level policy or a key management service — is cited with the service and the
  provider documentation page date at the time of verification.
- **Public exposure is checked continuously.** The `CLD-EXPOSURE` checklist covers internet
  reachable resources, public storage buckets, permissive ingress rules, and unused public
  addresses, with the verification framed as repeatable discovery rather than a one-off audit.

## Related Domains

- [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md) —
  container platforms operate inside the cloud constructs specified here.
- [10 · Identity & Access Management](../10-identity-access-security/index.md) — cloud IAM is
  the largest identity estate in most organisations.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — cloud audit logs
  are a primary detection source.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — supplier risk for
  cloud providers and SaaS vendors.
