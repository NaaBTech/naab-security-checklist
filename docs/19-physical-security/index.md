---
title: 19 Physical Security
---

# 19 · Physical Security

**Status:** Draft

*Draft / Authoring Complete — 9 checklists, 54 verifiable controls (awaiting independent technical
review). Last updated: 2026-12-20.*

## Scope

This domain covers the physical protection of facilities, equipment and the people who work
in them: data centre physical security, server room security, physical access control
systems, CCTV and monitoring, environmental controls, hardware protection, secure equipment
disposal, visitor management, and physical access logging.

Physical security is included because the technical controls in every other domain are
ultimately hosted somewhere. A perfectly hardened server in a room that anyone can walk
into is not hardened. This domain is scoped narrowly to the controls that materially affect
information security, and does not cover general building operations, fire safety or
occupational health.

It does **not** cover the technical protections applied to the equipment once it is running,
which are [03 · Server & OS Security](../03-server-os-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Controls | Status |
|---|---|---:|---|
| [Data Center Physical Security](data-center-physical-security.md) | `PHY-DATACENTER` | 6 | Draft / Authoring Complete |
| [Server Room Security](server-room-security.md) | `PHY-SERVERROOM` | 6 | Draft / Authoring Complete |
| [Access Control Systems](access-control-systems.md) | `PHY-ACS` | 6 | Draft / Authoring Complete |
| [CCTV and Monitoring](cctv-and-monitoring.md) | `PHY-CCTV` | 6 | Draft / Authoring Complete |
| [Environmental Controls](environmental-controls.md) | `PHY-ENV` | 6 | Draft / Authoring Complete |
| [Hardware Protection](hardware-protection.md) | `PHY-HARDWARE` | 6 | Draft / Authoring Complete |
| [Secure Equipment Disposal](secure-equipment-disposal.md) | `PHY-DISPOSAL` | 6 | Draft / Authoring Complete |
| [Visitor Management](visitor-management.md) | `PHY-VISITOR` | 6 | Draft / Authoring Complete |
| [Physical Access Logging](physical-access-logging.md) | `PHY-ACCESSLOG` | 6 | Draft / Authoring Complete |

### Summary & Quick Navigation

- **Totals:** 9 checklists · 54 controls (`Required`: 46 · `Recommended`: 8 · `Advanced`: 0)
- **Verification types:** `Manual`: 35 · `Automated`: 11 · `Hybrid`: 8
- **Standards mapping:** Representative Domain 19 rows in [`../mappings/nist-csf.csv`](../mappings/nist-csf.csv)
  (`PR.AA-06`, `PR.IR-02`, `PR.PS-04`) and [`../mappings/nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv)
  (`PE-*`, `MP-6`).
- **Quick start:** Start with `PHY-DATACENTER` / `PHY-SERVERROOM` for facility boundaries,
  `PHY-ACS` / `PHY-VISITOR` / `PHY-CCTV` / `PHY-ACCESSLOG` for entry control and monitoring,
  `PHY-ENV` for power/fire/HVAC/water resilience, and `PHY-HARDWARE` / `PHY-DISPOSAL` for asset
  custody and end-of-life sanitization.

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | PE (Physical and Environmental Protection) family: PE-1 Policy and Procedures, PE-2 Physical Access Authorizations, PE-3 Physical Access Control, PE-4 Access Control for Transmission, PE-5 Access Control for Output Devices, PE-6 Monitoring Physical Access, PE-8 Visitor Access Records, PE-9 Power Equipment and Cabling, PE-10 Emergency Shutoff, PE-11 Emergency Power, PE-12 Emergency Lighting, PE-13 Fire Protection, PE-14 Temperature and Humidity Controls, PE-15 Water Damage Protection, PE-16 Delivery and Removal, PE-17 Alternate Work Site, PE-18 Location of System Components, PE-20 Asset Monitoring and Tracking, PE-22 Component Marking, PE-23 Facility Location; and the MP (Media Protection) family (`MP-2`–`MP-6`) for storage, transport, and equipment disposal. |
| NIST SP 800-88 Rev. 2 | 2025 | Media sanitisation for equipment and media disposal. |
| CIS Controls | v8.1 | Physical access control and media protection safeguards. |
| TIA-942 and EN 50600 | current revision | Data centre facility design and security tiers — referenced by name; the standards themselves are licensed and are not reproduced. |
| ISO/IEC 27001 / 27002 | current revision | Physical and environmental controls. |

## Development Notes

- **Tailgating and credential persistence are addressed explicitly.** The access control
  systems checklist treats escorting and badge anti-passback as distinct controls, because
  a technical access system that permits free exit still permits unauthorised entry.
- **Environmental controls are stated as security controls.** Fire suppression, temperature
  and humidity management, and water protection affect the availability of the systems whose
  confidentiality and integrity the technical controls protect. The requirements state the
  security property and reference the standard for the engineering detail.
- **Disposal is verified through the chain.** The secure equipment disposal checklist
  requires evidence at each stage — sanitisation, verification of sanitisation, transport,
  and final destruction — not merely a disposal certificate.
- **Third-party facilities are in scope.** Data centres, colocation providers and
  managed service providers operate on the organisation's equipment under contract, and the
  requirements state what the organisation must verify about those facilities.

## Related Domains

- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — third-party and
  supplier assessment covering colocation and facilities providers.
- [06 · Database Security](../06-database-security/index.md) — the data that these
  facilities protect.
- [17 · Endpoint Security](../17-endpoint-security/index.md) — hardware protection for
  portable equipment.
- [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) — secure disposal
  of media holding personal data.
