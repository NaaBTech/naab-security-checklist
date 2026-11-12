# 03 · Server & OS Security

**Status:** In Progress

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

| Checklist | Checklist ID | Status |
|---|---|---|
| Linux Server Security | `LNX-SERVER` | Planned |
| Windows Server Security | `WND-SERVER` | Planned |
| SSH Security | `LNX-SSH` | Planned |
| RDP Security | `WND-RDP` | Planned |
| User and Group Permissions | `SRV-PERM` | Planned |
| Privilege Management | `SRV-PRIV` | Planned |
| Kernel and OS Hardening | `SRV-HARDEN` | Planned |
| System Services Hardening | `SRV-SVC` | Planned |
| Patch and Update Management | `SRV-PATCH` | Planned |
| Filesystem Security | `SRV-FS` | Planned |
| SELinux and AppArmor | `SRV-MAC` | Planned |
| Host Firewall Security | `SRV-HFW` | Planned |
| Endpoint Detection and Response | `SRV-EDR` | Planned |
| Server Configuration Auditing | `SRV-AUDIT` | Planned |
| Server Remote Management Security | `SRV-REMOTE` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | Access control, audit and accountability, configuration management, identification and authentication, maintenance, system and information integrity, and media protection control families. |
| NIST SP 800-123 | Rev. 1 | Guide to general security hardening of standard operating systems. |
| NIST SP 800-190 | — | Application container security guidance; relevant to the container isolation requirements that apply to hosts. |
| NIST SP 800-61 Rev. 3 | Apr 2025 | Host-level incident response and evidence handling, referenced by the EDR and configuration auditing checklists. |
| CIS Benchmarks | per product | Configuration hardening baselines for the specific distribution or operating system version under assessment. Referenced as **alignment** only; benchmark text is member-gated and is not reproduced. |
| Red Hat / AlmaLinux / Ubuntu / Debian security documentation | per release | Distribution-specific guidance for `sshd`, PAM, systemd, SELinux and AppArmor, and the distribution's own hardening profiles. |
| Microsoft Windows security baselines and guidance | per release | Group Policy, Defender, BitLocker, RDP and Windows event logging configuration. |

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
  reads the *effective* configuration, not the file alone.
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
