---
title: 17 Endpoint Security
---

# 17 · Endpoint Security

**Status:** Planned

## Scope

This domain covers the security of the devices that people and systems use directly:
desktops and laptops, workstation hardening, antivirus and endpoint detection and response,
the host firewall on the endpoint, disk encryption, USB and removable media, application
control and allowlisting, endpoint patch management, endpoint monitoring and device
compliance.

Endpoints are where most of an organisation's data actually sits, and where the majority of
successful intrusions begin. This domain therefore treats the endpoint as the primary
control point that limits the blast radius of a compromised web session, a malicious
document or a stolen device.

It does **not** cover server operating systems, which are
[03 · Server & OS Security](../03-server-os-security/index.md), nor mobile devices, which
are [18 · Mobile Security](../18-mobile-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status |
|---|---|---|
| Desktop Security | `END-DESKTOP` | Planned |
| Laptop Security | `END-LAPTOP` | Planned |
| Workstation Hardening | `END-HARDEN` | Planned |
| Antivirus and EDR | `END-EDR` | Planned |
| Endpoint Firewall | `END-FIREWALL` | Planned |
| Disk Encryption | `END-ENCRYPT` | Planned |
| USB and Removable Media Security | `END-USB` | Planned |
| Application Control | `END-APPCONTROL` | Planned |
| Patch Management | `END-PATCH` | Planned |
| Endpoint Monitoring | `END-MONITOR` | Planned |
| Device Compliance | `END-COMPLIANCE` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | MP (Media Protection), CM (Configuration Management), SI (System and Information Integrity), SC (System and Communications Protection) families applied to endpoints. |
| NIST SP 800-40 Rev. 4 | 2022 | Enterprise patch management. |
| NIST SP 800-124 Rev. 2 | — | Guidelines for Managing the Security of Mobile Devices in the Enterprise. |
| CIS Controls | v8.1 | Endpoint protection, data loss prevention and controlled use of removable media safeguards. |
| CIS Benchmarks | per product | Desktop and server operating system configuration baselines — referenced as **alignment** only. |
| Microsoft / Apple / Linux vendor security guidance | per release | Platform-specific hardening, management and compliance configuration. |
| NIST SP 800-111 | — | Guide to Storage Encryption Technologies for End User Devices. |

## Development Notes

- **Encryption is verified by boot behaviour, not by configuration.** The disk encryption
  checklist requires evidence that the volume is actually encrypted, that the pre-boot
  authentication is enforced, and that recovery keys are escrowed under a control that does
  not reduce the protection below the platform's design intent.
- **Application control is distinguished from endpoint protection.** Blocking an executable
  by hash, by path, by publisher or by policy are four different mechanisms with different
  bypass characteristics. The checklist states which mechanism is required for which threat.
- **Compliance is measured, not asserted.** The device compliance checklist requires the
  actual posture state to be retrievable per device, and states the remediation path for a
  non-compliant device rather than only the measurement.
- **Removable media is treated as an exfiltration path.** The controls cover both the
  introduction of untrusted media and the copying of data to untrusted media, because a
  control that only blocks one direction is trivially bypassed.

## Related Domains

- [03 · Server & OS Security](../03-server-os-security/index.md) — the same configuration
  principles applied to servers.
- [10 · Identity & Access Management](../10-identity-access-security/index.md) — device
  identity and the binding of credentials to a device.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — endpoint telemetry
  and detection.
- [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) — data
  protection on the endpoint.
