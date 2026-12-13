---
title: 19 Physical Security
---

# 19 · Physical Security

**Status:** Planned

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

| Checklist | Checklist ID | Status |
|---|---|---|
| Data Center Physical Security | `PHY-DATACENTER` | Planned |
| Server Room Security | `PHY-SERVERROOM` | Planned |
| Access Control Systems | `PHY-ACS` | Planned |
| CCTV and Monitoring | `PHY-CCTV` | Planned |
| Environmental Controls | `PHY-ENV` | Planned |
| Hardware Protection | `PHY-HARDWARE` | Planned |
| Secure Equipment Disposal | `PHY-DISPOSAL` | Planned |
| Visitor Management | `PHY-VISITOR` | Planned |
| Physical Access Logging | `PHY-ACCESSLOG` | Planned |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | PE (Physical and Environmental Protection) family: PE-1 Physical Access Control, PE-2 Physical Access Authorizations, PE-3 Access Control, PE-5 Non-Standard Entry Points, PE-6 Monitoring Physical Entry, PE-8 Access After Separation, PE-20 Tamper Protection, PE-22 Co-located Equipment; and the MP (Media Protection) family for equipment disposal. |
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
