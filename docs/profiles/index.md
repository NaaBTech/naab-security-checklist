# Technology & Environment Profiles

**Status:** In progress — one profile is published (Cisco Catalyst switching).

## What a profile is

A **profile** assembles controls from multiple security domains for a specific target
environment. It answers the question *"what do I need to check for this thing?"* without
duplicating anything.

Every profile states:

| Element | Content |
|---|---|
| **Target environment** | What the profile applies to, and what it explicitly does not cover. |
| **Applicable domains** | The security domains the profile draws controls from. |
| **Required baseline controls** | The `Required` controls, referenced by identifier. |
| **Recommended additional controls** | The `Recommended` controls, referenced by identifier. |
| **Advanced controls** | The `Advanced` controls, referenced by identifier. |
| **Important dependencies** | Controls that only work when another control is also implemented, and the order in which they must be applied. |
| **Control references** | The original control identifiers, linked back to their defining checklist. |

## The reuse rule

A profile **never restates control text**. If a profile says `NET-FW-002`, the requirement
for that control lives in exactly one place — the network firewall checklist — and the
profile links to it.

This is enforced by review and by the validator, which rejects a control identifier that is
referenced but not defined. It matters because a requirement that exists in two places
eventually exists in two versions, and the reader cannot tell which one was assessed.

## Planned profiles

| Profile | Covers | Primary domains | Status |
|---|---|---|---|
| `production-server` | A general-purpose production server | 02, 03, 06, 12, 13 | Planned |
| `internet-facing-web-application` | A web application reachable from the internet | 02, 04, 05, 10, 12, 13 | Planned |
| `public-api-service` | A documented, publicly consumed API | 02, 05, 10, 12, 13 | Planned |
| `linux-production-server` | A Linux production host | 03 (LNX, SRV), 06, 12, 13 | Planned |
| `windows-production-server` | A Windows Server production host | 03 (WND, SRV), 06, 12, 13 | Planned |
| `enterprise-network` | An enterprise internal network | 02, 10, 13, 19 | Planned |
| `cloud-environment` | A public cloud environment | 02, 07, 10, 12, 13 | Planned |
| `saas-multi-tenant-platform` | A multi-tenant SaaS platform | 04, 05, 07, 10, 11 | Planned |
| `docker-host` | A host running Docker workloads | 03, 08, 12 | Planned |
| `kubernetes-cluster` | A Kubernetes cluster | 08, 10, 12, 13 | Planned |

## Published profiles

| Profile | Covers | Primary domains | Status |
|---|---|---|---|
| [`cisco-catalyst-switching.md`](cisco-catalyst-switching.md) | Catalyst 9000 / 9200 / 9300 switches running Cisco IOS XE | 02 (NET-DEV), 10, 13 | Published |
| `production-database` | A production database platform | 06, 12, 13, 14 | Planned |
| `cicd-environment` | A CI/CD environment | 09, 10, 12, 13 | Planned |
| `security-operations-environment` | A SOC or security operations platform | 13, 15, 19 | Planned |

Profiles are written in **Phase 4**, after the Phase 2 checklists they reference exist.
Writing a profile before its controls do would produce dangling references and a profile
that cannot be assessed.

## How profiles will handle dependencies

Some controls only protect a system if another control is also in place. A profile states
these dependencies explicitly, in the form:

```text
- **Depends on:** `NET-SEG-003` — network segmentation must be in place before
  `NET-FW-004` can be verified, because the firewall's effectiveness depends on the
  segmentation being correct.
- **Apply in order:** `IAM-PAM-001` → `IAM-PRIV-002` → `SRV-PRIV-003`. Removing the
  standing privilege before deploying the just-in-time mechanism leaves the
  administrative path unprotected.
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
