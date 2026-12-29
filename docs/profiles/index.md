---
title: Technology and Environment Profiles
---

# Technology & Environment Profiles

**Status:** Draft / Authoring Complete — all 13 composite environment profiles and 10
technology profiles are authored; independent technical review is pending for every profile
(each profile file declares its own `Status` and `Review State`).

## What a profile is

An **environment profile** assembles controls from multiple security domains for a
specific target environment, referencing the original control identifiers. A
**technology profile** is a checklist in its own right: the database and cloud
technology profiles in Domains 06/07 define their own controls, while the Cisco
Catalyst profile references the `NET-DEV` controls and records platform notes. A
profile answers the question *"what do I need to check for this thing?"* without
duplicating anything.

Every environment profile states (technology profiles follow the checklist structure
or, for Cisco Catalyst, the same baseline sections without an Advanced section):

| Element | Content |
|---|---|
| **Target environment** | What the profile applies to, and what it explicitly does not cover. |
| **Applicable domains** | The security domains the profile draws controls from. |
| **Required baseline controls** | The `Required` controls, referenced by identifier. |
| **Recommended additional controls** | The `Recommended` controls, referenced by identifier. |
| **Advanced controls** | The `Advanced` controls, referenced by identifier, where the profile has any (the Cisco Catalyst technology profile has no Advanced section). |
| **Important dependencies** | Controls that only work when another control is also implemented, and the order in which they must be applied. |
| **Control references** | The original control identifiers, linked back to their defining checklist. |

## The reuse rule

A profile **never restates control text**. If a profile says `NET-FW-002`, the requirement
for that control lives in exactly one place — the network firewall checklist — and the
profile links to it.

This is enforced by review and by the validator, which rejects a control identifier that is
referenced but not defined. It matters because a requirement that exists in two places
eventually exists in two versions, and the reader cannot tell which one was assessed.

## Quick navigation by role and stack

| Role or target stack | Start with profile | Supporting profiles |
|---|---|---|
| Infrastructure / Linux & Windows SRE | [`production-server.md`](production-server.md) | [`linux-production-server.md`](linux-production-server.md), [`windows-production-server.md`](windows-production-server.md) |
| Web / API Engineering & AppSec | [`internet-facing-web-application.md`](internet-facing-web-application.md) | [`public-api-service.md`](public-api-service.md), [`saas-multi-tenant-platform.md`](saas-multi-tenant-platform.md) |
| Cloud & Platform Architecture | [`cloud-environment.md`](cloud-environment.md) | [`aws-profile.md`](../07-cloud-security/aws-profile.md), [`azure-profile.md`](../07-cloud-security/azure-profile.md), [`gcp-profile.md`](../07-cloud-security/gcp-profile.md) |
| Containers & Kubernetes | [`kubernetes-cluster.md`](kubernetes-cluster.md) | [`docker-host.md`](docker-host.md), [`cicd-environment.md`](cicd-environment.md) |
| Network Engineering | [`enterprise-network.md`](enterprise-network.md) | [`cisco-catalyst-switching.md`](cisco-catalyst-switching.md) |
| Database Engineering | [`production-database.md`](production-database.md) | [`postgresql-profile.md`](../06-database-security/postgresql-profile.md), [`mysql-profile.md`](../06-database-security/mysql-profile.md), [`mssql-profile.md`](../06-database-security/mssql-profile.md) |
| DevSecOps & Software Supply Chain | [`cicd-environment.md`](cicd-environment.md) | [`kubernetes-cluster.md`](kubernetes-cluster.md), [`cloud-environment.md`](cloud-environment.md) |
| SOC, SIEM & Incident Response | [`security-operations-environment.md`](security-operations-environment.md) | [`enterprise-network.md`](enterprise-network.md), [`cloud-environment.md`](cloud-environment.md) |

## Authored environment profiles

All twenty security domains (`01`–`20`) are authored at `Draft / Authoring Complete`. The
following thirteen composite environment profiles assemble existing controls across their
primary technical domains and cross-reference related domains (such as `01` and `19`):

| Profile | Covers | Primary domains | Status |
|---|---|---|---|
| [`production-server.md`](production-server.md) | General-purpose production servers | 02, 03, 10, 12, 13, 14, 15 | Draft / Authoring Complete |
| [`internet-facing-web-application.md`](internet-facing-web-application.md) | Web applications reachable from the internet | 02, 04, 05, 10, 11, 12, 13, 15, 16 | Draft / Authoring Complete |
| [`public-api-service.md`](public-api-service.md) | Documented, publicly consumed APIs | 02, 05, 09, 10, 11, 12, 13, 15, 16 | Draft / Authoring Complete |
| [`linux-production-server.md`](linux-production-server.md) | Linux production hosts | 02, 03 (`LNX`, `SRV`), 10, 12, 13, 14, 15 | Draft / Authoring Complete |
| [`windows-production-server.md`](windows-production-server.md) | Windows Server production hosts | 02, 03 (`WND`), 10, 12, 13, 14, 15 | Draft / Authoring Complete |
| [`enterprise-network.md`](enterprise-network.md) | Enterprise internal and edge networks | 02, 10, 12, 13, 15, 16, 17 | Draft / Authoring Complete |
| [`cloud-environment.md`](cloud-environment.md) | Public cloud landing zones and workloads | 07, 09, 10, 11, 12, 13, 14, 15 | Draft / Authoring Complete |
| [`saas-multi-tenant-platform.md`](saas-multi-tenant-platform.md) | Multi-tenant SaaS applications and platforms | 04, 05, 06, 07, 10, 11, 12, 13, 14, 15, 16 | Draft / Authoring Complete |
| [`docker-host.md`](docker-host.md) | Hosts running Docker Engine containers | 03 (`LNX`), 08, 09, 10, 12, 13, 15 | Draft / Authoring Complete |
| [`kubernetes-cluster.md`](kubernetes-cluster.md) | Managed and self-hosted Kubernetes clusters | 02, 08, 10, 12, 13, 15 | Draft / Authoring Complete |
| [`production-database.md`](production-database.md) | Production relational and NoSQL databases | 02, 03, 06, 10, 11, 12, 13, 14, 15 | Draft / Authoring Complete |
| [`cicd-environment.md`](cicd-environment.md) | Source control, build, and deployment pipelines | 08, 09, 10, 12, 13, 17 | Draft / Authoring Complete |
| [`security-operations-environment.md`](security-operations-environment.md) | SIEM, detection engineering, and IR tooling | 10, 13, 14, 15, 17 | Draft / Authoring Complete |

## Authored technology profiles

The following ten technology profiles are authored at `Draft / Authoring Complete` (awaiting
independent technical review before publication):

| Profile | Covers | Domain(s) | Status |
|---|---|---|---|
| [`cisco-catalyst-switching.md`](cisco-catalyst-switching.md) | Catalyst 9000 / 9200 / 9300 switches running Cisco IOS XE | 02 (`NET-DEV`), 10, 13 | Draft / Authoring Complete |
| [`mysql-profile.md`](../06-database-security/mysql-profile.md) | MySQL 8.0 / 8.4 / 9.x database deployments | 06 (`DB-MYSQL`) | Draft / Authoring Complete |
| [`mariadb-profile.md`](../06-database-security/mariadb-profile.md) | MariaDB 10.11 / 11.4 database deployments | 06 (`DB-MARIADB`) | Draft / Authoring Complete |
| [`postgresql-profile.md`](../06-database-security/postgresql-profile.md) | PostgreSQL database deployments | 06 (`DB-PGSQL`) | Draft / Authoring Complete |
| [`mssql-profile.md`](../06-database-security/mssql-profile.md) | Microsoft SQL Server deployments | 06 (`DB-MSSQL`) | Draft / Authoring Complete |
| [`oracle-profile.md`](../06-database-security/oracle-profile.md) | Oracle Database deployments | 06 (`DB-ORACLE`) | Draft / Authoring Complete |
| [`mongodb-profile.md`](../06-database-security/mongodb-profile.md) | MongoDB deployments | 06 (`DB-MONGODB`) | Draft / Authoring Complete |
| [`aws-profile.md`](../07-cloud-security/aws-profile.md) | Amazon Web Services cloud environments | 07 (`CLD-AWS`) | Draft / Authoring Complete |
| [`azure-profile.md`](../07-cloud-security/azure-profile.md) | Microsoft Azure cloud environments | 07 (`CLD-AZURE`) | Draft / Authoring Complete |
| [`gcp-profile.md`](../07-cloud-security/gcp-profile.md) | Google Cloud Platform environments | 07 (`CLD-GCP`) | Draft / Authoring Complete |

Environment profiles are written after the checklists they reference exist.
Writing one before its controls do would produce dangling references and a profile
that cannot be assessed. Technology profiles that define their own controls are
authored as checklists in their domain instead.

## How profiles will handle dependencies

Some controls only protect a system if another control is also in place. A profile states
these dependencies explicitly, in the form:

```text
- **Depends on:** `NET-SEG-003` (Production, Non-Production and Guest Environments Are
  Separated) — segmentation must be in place before `NET-FW-001` (The Firewall Denies
  Traffic by Default) can be verified, because the firewall's effectiveness depends on
  the segmentation being correct.
- **Apply in order:** `IAM-MFA-001` → `SRV-AUDIT-001`. Enforcing MFA for interactive
  accounts before relying on operating-system audit records ensures authentication
  changes made during enrolment are themselves audited.
```

The order matters. A profile that lists controls without order can produce an assessment
that is internally inconsistent.

## Related documents

- [`../00-overview/index.md`](../00-overview/index.md) — the assessment model and
  identifier scheme.
- `templates/assessment-report-template.md` —
  the report format produced from a profile assessment.
- [`index.md`](../mappings/index.md) — the standards mappings referenced from profile
  baselines.
