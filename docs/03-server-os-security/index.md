---
title: 03 Server and OS Security
---

# 03 · Server & OS Security

**Status:** Draft

## Scope

This domain covers the configuration and hardening of the operating systems on which
workloads run: the Linux and Windows server platforms, their remote-access protocols, the
permission and privilege model, mandatory access control, the host firewall, service
minimisation, patch management, filesystem protection, configuration auditing and endpoint
detection and response.

This domain is subdivided into three control families because Linux and Windows hardening
are genuinely different disciplines, not variants of one checklist:

| Family | Code | Covers |
|---|---|---|
| `SRV` | `SRV` | Requirements that apply to both platforms. |
| `LNX` | `LNX` | Linux-specific implementation: distribution packaging, systemd, SELinux or AppArmor, PAM, SSH daemon configuration, kernel parameters. |
| `WND` | `WND` | Windows-specific implementation: Group Policy, Windows Defender, BitLocker, RDP, Windows event logging, security baselines. |

Splitting the families keeps control identifiers meaningful: a reader asking "do we satisfy
`LNX-SSH-002`?" knows exactly which artefact to consult, and the universal controls are not
duplicated per platform.

This domain does **not** cover the network path to the host, which is
[02 · Network Security](../02-network-security/index.md), nor the identity that logs in, which
is [10 · Identity & Access Management](../10-identity-access-security/index.md).

## Planned Checklists

Thirty checklists cover this domain: five general server checklists, eleven Linux-specific
checklists and fourteen Windows-specific checklists. Every control carries all eleven required
fields, and every control identifier is registered in the append-only
[control registry](../references/control-registry.csv).

### General server (`SRV`)

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| General Server Hardening | `SRV-HARDEN` | Draft | Authoring Complete | 9 | [server-hardening.md](server-hardening.md) |
| Server Logging and Auditing | `SRV-AUDIT` | Draft | Authoring Complete | 8 | [server-logging-auditing.md](server-logging-auditing.md) |
| Server Time Synchronisation | `SRV-TIME` | Draft | Authoring Complete | 6 | [server-time-synchronisation.md](server-time-synchronisation.md) |
| Server Remote Administration | `SRV-REMOTE` | Draft | Authoring Complete | 8 | [server-remote-administration.md](server-remote-administration.md) |
| Server Backup Security | `SRV-BACKUP` | Draft | Authoring Complete | 7 | [server-backup-security.md](server-backup-security.md) |

### Linux (`LNX`)

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Linux Server Hardening | `LNX-HARDEN` | Draft | Authoring Complete | 9 | [linux-server-hardening.md](linux-server-hardening.md) |
| Linux SSH Security | `LNX-SSH` | Draft | Authoring Complete | 9 | [linux-ssh-security.md](linux-ssh-security.md) |
| Linux User and Group Management | `LNX-USERS` | Draft | Authoring Complete | 8 | [linux-user-group-management.md](linux-user-group-management.md) |
| Linux Privilege Management | `LNX-PRIV` | Draft | Authoring Complete | 7 | [linux-privilege-management.md](linux-privilege-management.md) |
| Linux sudo Security | `LNX-SUDO` | Draft | Authoring Complete | 8 | [linux-sudo-security.md](linux-sudo-security.md) |
| Linux Mandatory Access Control | `LNX-MAC` | Draft | Authoring Complete | 8 | [linux-mandatory-access-control.md](linux-mandatory-access-control.md) |
| Linux Firewall Security | `LNX-FW` | Draft | Authoring Complete | 8 | [linux-firewall-security.md](linux-firewall-security.md) |
| Linux Filesystem Permissions | `LNX-FS` | Draft | Authoring Complete | 8 | [linux-filesystem-permissions.md](linux-filesystem-permissions.md) |
| Linux System Services | `LNX-SVC` | Draft | Authoring Complete | 8 | [linux-system-services.md](linux-system-services.md) |
| Linux Kernel Security | `LNX-KERNEL` | Draft | Authoring Complete | 8 | [linux-kernel-security.md](linux-kernel-security.md) |
| Linux Package Management and Updates | `LNX-PKG` | Draft | Authoring Complete | 7 | [linux-package-management.md](linux-package-management.md) |

### Windows (`WND`)

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Windows Server Hardening | `WND-HARDEN` | Draft | Authoring Complete | 9 | [windows-server-hardening.md](windows-server-hardening.md) |
| Active Directory Security | `WND-AD` | Draft | Authoring Complete | 9 | [windows-active-directory.md](windows-active-directory.md) |
| Group Policy Security | `WND-GPO` | Draft | Authoring Complete | 7 | [windows-group-policy.md](windows-group-policy.md) |
| Windows Authentication | `WND-AUTH` | Draft | Authoring Complete | 8 | [windows-authentication.md](windows-authentication.md) |
| Windows Local Security Policy | `WND-LSP` | Draft | Authoring Complete | 7 | [windows-local-security-policy.md](windows-local-security-policy.md) |
| Windows Firewall Security | `WND-FW` | Draft | Authoring Complete | 7 | [windows-firewall-security.md](windows-firewall-security.md) |
| PowerShell Security | `WND-PS` | Draft | Authoring Complete | 8 | [windows-powershell-security.md](windows-powershell-security.md) |
| Windows RDP Security | `WND-RDP` | Draft | Authoring Complete | 8 | [windows-rdp-security.md](windows-rdp-security.md) |
| Windows Defender Security | `WND-DEF` | Draft | Authoring Complete | 7 | [windows-defender-security.md](windows-defender-security.md) |
| Windows Event Logging | `WND-EVT` | Draft | Authoring Complete | 7 | [windows-event-logging.md](windows-event-logging.md) |
| Windows Service Account Security | `WND-SVC` | Draft | Authoring Complete | 7 | [windows-service-account-security.md](windows-service-account-security.md) |
| Windows NTFS Permissions | `WND-NTFS` | Draft | Authoring Complete | 7 | [windows-ntfs-permissions.md](windows-ntfs-permissions.md) |
| Windows Patch Management | `WND-PATCH` | Draft | Authoring Complete | 7 | [windows-patch-management.md](windows-patch-management.md) |
| Windows Remote Management | `WND-WRM` | Draft | Authoring Complete | 7 | [windows-remote-management.md](windows-remote-management.md) |
| **Total** | | | | **231** | |

### Status meaning

| Field | Value | Meaning |
|---|---|---|
| `Status` | `Draft` | The document is not released. |
| `Review State` | `Authoring Complete` | The content is complete and passes every automated gate; it awaits independent technical review. |
| `Review State` | `Technical Review` | The document is with a reviewer; findings may be open. |
| `Review State` | `Published` | The independent technical review is complete, its findings are closed, and the document is released. |

The checklists in this domain are at `Draft` / `Authoring Complete`. They are not yet at
`Published`, because publication requires the independent technical review described in
[contributing-checklist.md](../00-overview/contributing-checklist.md), and that review has not
happened yet. Passing the automated validation does not promote a checklist.

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 30 security documents · 231 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 223 · `Recommended`: 8 · `Advanced`: 0 |
| **Verification types** | `Automated`: 0 · `Hybrid`: 0 · `Manual`: 231 |
| **Related environment profiles** | [`production-server.md`](../profiles/production-server.md), [`linux-production-server.md`](../profiles/linux-production-server.md), [`windows-production-server.md`](../profiles/windows-production-server.md) |
| **Standards mappings** | [`nist-csf.csv`](../mappings/nist-csf.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | Access control, audit and accountability, configuration management, identification and authentication, maintenance, system and information integrity, and media protection control families. |
| NIST SP 800-123 | Jul 2008 | Guide to general security hardening of standard operating systems. |
| NIST SP 800-190 | — | Application container security guidance; relevant to the container isolation requirements that apply to hosts. |
| NIST SP 800-61 Rev. 3 | Apr 2025 | Host-level incident response and evidence handling, referenced by the EDR and configuration auditing checklists. |
| CIS Benchmarks | per product | Configuration hardening baselines for the specific distribution or operating system version under assessment. Referenced as **alignment** only; benchmark text is member-gated and is not reproduced. |
| Red Hat / AlmaLinux / Ubuntu / Debian security documentation | per release | Distribution-specific guidance for `sshd`, PAM, systemd, SELinux and AppArmor, and the distribution's own hardening profiles. |
| Microsoft Windows security baselines and guidance | per release | Group Policy, Defender, BitLocker, RDP and Windows event logging configuration. |

Every source cited by a control in this domain is recorded in the
[source registry](../references/source-registry.csv) with its version, publication date,
canonical URL, licence and verification date.

## Development Notes

- **Every configuration value carries its dependency.** A value such as
  `MaxAuthTries 3` is stated together with the SSH daemon version it applies to, the scope
  (per-user versus per-system), and the operational consequence of the change. Where a value
  is a CIS Benchmark recommendation, the citation is an alignment reference and names the
  benchmark and verification date rather than asserting a requirement.
- **Destructive guidance is flagged.** Locking an administrative account out of a host is a
  realistic outcome of tightening `PermitRootLogin`, password policy and firewall rules in
  the wrong order. Every checklist states the required order of operations and the rollback
  procedure.
- **Verification combines configuration inspection with runtime observation.** A correct
  `sshd_config` that is overridden by an included file is a failure; the procedure therefore
  reads the _effective_ configuration, not the file alone.
- **Universal versus platform-specific.** The `SRV` family states the requirement once; the
  `LNX` and `WND` families state the implementation. Neither duplicates the other.

## Related Domains

- [02 · Network Security](../02-network-security/index.md) — host firewall rules interact
  with network policy; both must agree.
- [10 · Identity & Access Management](../10-identity-access-security/index.md) — the
  accounts these checklists administer are managed there.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — host audit records
  are the primary evidence source for several controls here.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — host
  key storage and disk encryption at rest.
