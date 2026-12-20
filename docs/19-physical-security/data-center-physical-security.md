# Data Center Physical Security Checklist

## Metadata

- **Checklist ID:** PHY-DATACENTER
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise-owned data centers, colocation cages/suites, and
  third-party managed facility hosting sites supporting production IT infrastructure
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Production data centers concentrate core compute, storage, cryptographic hardware, and WAN peering
inside shared or dedicated physical facilities. Perimeter breaches, unverified colocation vendor
access, unmonitored loading docks, or exposed utility feeds can bypass logical hardening entirely
through physical theft, cabling taps, or service disruption.

This checklist specifies verifiable physical security requirements for enterprise-owned and
third-party colocation data centers aligned with NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `PE-4`,
`PE-16`, `PE-23`), NIST CSF 2.0 (`PR.AA-06`, `PR.IR-02`), and facility design references (TIA-942,
EN 50600, ISO/IEC 27001/27002 — referenced by name only).

## 2. Scope

**In scope**

- Site hazard selection, exterior perimeter, and standoff defense (`PHY-DATACENTER-001`)
- Layered security zones and dedicated cage/suite isolation (`PHY-DATACENTER-002`)
- Loading dock, shipping/receiving, and equipment delivery controls (`PHY-DATACENTER-003`)
- Protected transmission pathways, fiber vaults, and demarcation rooms (`PHY-DATACENTER-004`)
- Colocation and third-party facility assurance and contract audits (`PHY-DATACENTER-005`)
- Unmarked exterior signage and facility-entry physical screening (`PHY-DATACENTER-006`)

**Out of scope**

- Small office IDF/MDF closets and local server rooms — see
  [Server Room Security](server-room-security.md) (`PHY-SERVERROOM`)
- Badge readers, mantraps, and biometric access devices — see
  [Access Control Systems](access-control-systems.md) (`PHY-ACS`)
- HVAC, fire suppression, UPS, and flood sensors — see
  [Environmental Controls](environmental-controls.md) (`PHY-ENV`)

## 3. Applicability

- Controls `PHY-DATACENTER-001` through `PHY-DATACENTER-004` and `PHY-DATACENTER-006` apply to
  organization-operated data centers and are verified contractually or via audit reports for
  colocation providers.
- Control `PHY-DATACENTER-005` applies to every organization leasing colocation racks, cages, or
  hosting services from third-party facility operators.

## 4. Prerequisites

- **Access required:** Facility floor plans (zone diagrams), physical security policy, colocation
  MSA/SLAs, recent third-party audit reports (e.g., SOC 2 Type II, ISO/IEC 27001 physical scope),
  and loading-dock/delivery logs.
- **Permissions:** Written approval from facilities management and legal/vendor management before
  conducting onsite walkthroughs or photographing sensitive areas.
- **Preparation:** Identify all active data center locations, owned vs leased cages, carrier
  demarcation points, and critical equipment racks.
- **Authorisation:** Onsite physical testing (e.g., attempting unescorted entry) requires explicit
  written authorization from facility leadership and security operations.

### Verification safety

- Never pull fiber cables, test emergency power off (EPO) switches, or disable door alarms during
  physical security walkthroughs.
- Redact sensitive floor plans, camera angles, and cage numbers in shared audit evidence.

## 5. Security Checklist

### PHY-DATACENTER-001 Facility Site Selection & Exterior Perimeter Defense

- **Requirement:** Data center facilities must undergo documented environmental and man-made hazard
  assessment prior to occupancy and on major changes (flood plains, seismic zones, flight paths,
  adjacent industrial hazards, civil-unrest exposure per `NIST SP 800-53 PE-23`), supported by
  exterior perimeter barriers (fencing, bollards/vehicle barriers, controlled gates, exterior
  lighting) sized to risk against forced entry and vehicle impact.
- **Security Objective:** Prevent catastrophic facility loss or perimeter intrusion arising from
  avoidable geographic hazards or unprotected exterior approaches.
- **Risk:** Siting core infrastructure in high-flood or unbuffered roadside structures leaves
  critical systems vulnerable to prolonged outage or ram-raid breaches.
- **Applicability:** Enterprise-owned data centers and colocation site selection/renewal reviews.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the site risk assessment verifying flood, seismic, severe-weather, and neighboring-hazard
     evaluations were completed and accepted for each production facility (`PE-23`).
  2. Perform an exterior walkthrough (or inspect colocation attestation) confirming perimeter
     fencing, bollards/barriers, controlled vehicle gates, and adequate exterior lighting exist.
- **Expected Result:** Documented hazard assessments cover every active facility, and physical
  perimeter barriers restrict unauthorized vehicle and foot approach.
- **Evidence:** Facility risk assessment summary and redacted perimeter inspection checklist.
- **Remediation:** Install vehicle-rated barriers and lighting upgrades at owned sites, update
  hazard assessments, or plan workload migration/geo-redundancy away from high-hazard locations.
- **References:** NIST SP 800-53 Rev. 5 (`PE-23`, `PE-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.IR-02`) —
  <https://www.nist.gov/cyberframework>

### PHY-DATACENTER-002 Layered Security Zones & Dedicated Cage/Suite Isolation

- **Requirement:** Data centers must implement concentric physical security zones separating public
  lobbies, administrative offices, loading docks, utility/MEP rooms, carrier meet-me rooms, and the
  production data hall. Tenant hardware in shared facilities must sit inside dedicated locked cages
  or full-height floor-to-slab enclosures with independent access authentication and anti-crawl
  barriers (no climbable partial-height partitions or shared open racks for regulated workloads).
- **Security Objective:** Contain unauthorized lateral physical movement and prevent neighboring
  tenants or facility staff from physically reaching regulated hardware without authorization.
- **Risk:** Shared open-floor racks or low cage walls allow unauthorized persons to access ports,
  swap drives, or observe console activity without crossing the tenant's access gate.
- **Applicability:** Enterprise data halls and multi-tenant colocation facilities.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect facility zone floor plans confirming progressively stricter access checks from lobby
     through data hall to tenant cage/cabinet.
  2. Verify colocation cage partitions extend securely from raised floor to structural ceiling slab
     (or include mesh tops/under-floor barriers) with tenant-controlled lock/badge access.
- **Expected Result:** Distinct layered zones isolate utility, delivery, carrier, and compute
  areas, and tenant cages prevent physical bypass over or under partitions.
- **Evidence:** Annotated zone diagram (redacted) and cage/cabinet inspection record.
- **Remediation:** Upgrade open racks to locked cabinets or full-height cages with under-floor and
  overhead mesh barriers, and enforce separate zone credentials per job role.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-18`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; TIA-942 / EN 50600 (facility zone design
  reference by name only)

### PHY-DATACENTER-003 Loading Dock, Shipping/Receiving & Delivery Controls

- **Requirement:** Shipping and receiving bays must be physically separated from the main data hall
  by locked buffer zones and access doors, require pre-scheduled delivery authorization, inspect
  inbound/outbound packages and hardware against work orders (`NIST SP 800-53 PE-16`), and prohibit
  unscreened couriers or wooden/cardboard shipping debris inside the raised-floor compute hall.
- **Security Objective:** Block unauthorized walk-ins via delivery bays, prevent concealed device
  drop-ins, and stop unapproved hardware removal or fire-fuel accumulation in server halls.
- **Risk:** Unmonitored loading docks are a primary tailgating and hardware-theft vector, and
  unboxed cardboard introduces dust and severe fire load into data halls.
- **Applicability:** All data centers receiving or dispatching rack hardware and media.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review loading-dock procedures and recent delivery/removal authorization logs verifying
     pre-approval, ID checks, bill-of-lading verification, and asset serial-number tracking.
  2. Observe buffer-zone separation confirming couriers cannot pass directly from dock doors into
     the production data hall without passing secondary access control and escort.
- **Expected Result:** Delivery bays are isolated from compute halls, every hardware move matches
  an approved ticket, and staging/unboxing occurs outside the data hall.
- **Evidence:** Sample `PE-16` delivery/removal log (redacted) and dock inspection notes.
- **Remediation:** Segregate loading docks with interlocking doors and CCTV, require advance change
  tickets for all inbound/outbound hardware, and restrict couriers strictly to receiving lobbies.
- **References:** NIST SP 800-53 Rev. 5 (`PE-16`, `PE-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-DATACENTER-004 Protected Transmission Pathways & Carrier Demarcation Rooms

- **Requirement:** Network cabling, fiber conduits, and telecommunications demarcation/meet-me
  rooms must be physically protected against unauthorized tapping, tampering, or accidental cuts
  (`NIST SP 800-53 PE-4`), using locked conduit trays, tamper-evident cross-connect panels,
  physically diverse carrier entry ducts (separate building penetrations where HA is required), and
  restricted access logs separating carrier technicians from customer cages.
- **Security Objective:** Preserve confidentiality and availability of physical network links and
  prevent single-point fiber cuts or covert optical tapping.
- **Risk:** Unlocked demarcation closets or shared unshielded risers let attackers splice inline
  taps or sever primary and backup WAN circuits simultaneously.
- **Applicability:** Data center carrier meet-me rooms, risers, and inter-building fiber paths.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect meet-me room access rosters and cabinet locks confirming carrier technicians require
     authorized tickets and cannot touch unapproved customer cross-connects.
  2. Review carrier diversity diagrams verifying redundant WAN/ISP fiber paths enter the facility
     via physically separate conduits and building entry points where required by SLA.
- **Expected Result:** Transmission lines and demarcation points are locked, labeled, protected
  from tampering, and physically diverse where availability SLAs demand redundancy.
- **Evidence:** Meet-me room access policy, path-diversity diagram, and visual inspection log.
- **Remediation:** Lock telecom closets/trays, deploy tamper-evident seals on patch panels, label
  circuits neutrally (avoiding sensitive target descriptions), and separate redundant fiber paths.
- **References:** NIST SP 800-53 Rev. 5 (`PE-4`, `PE-9`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-DATACENTER-005 Colocation & Third-Party Facility Security Assurance

- **Requirement:** Organizations using third-party data centers, colocation providers, or managed
  hosting facilities must maintain executed contracts detailing physical security responsibilities,
  incident notification SLAs, right-to-audit clauses, and shared-responsibility boundaries, and
  must review independent facility assurance reports (e.g., SOC 2 Type II, ISO/IEC 27001 physical
  scope) **annually** — verifying Complementary User Entity Controls (CUECs) owned by the tenant.
- **Security Objective:** Ensure outsourced physical hosting meets organizational risk standards
  rather than assuming third-party compliance without verification.
- **Risk:** Gaps in colocation contracts or unreviewed audit exceptions leave tenant hardware
  exposed to vendor personnel abuse, weak escort practices, or delayed breach notification.
- **Applicability:** All organizations leasing colocation space, cages, or managed hosting.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the latest annual assurance report (SOC 2 Type II / ISO 27001 certificate and SoA) for
     each colocation/hosting provider and verify coverage dates, facility addresses, and exceptions.
  2. Confirm every tenant-side physical CUEC (e.g., cage lock ownership, authorized access list
     updates upon staff departure) is mapped to an internal owner and executed.
- **Expected Result:** Current independent reports verify provider controls for the exact hosted
  sites, and internal CUECs are tracked and reviewed annually.
- **Evidence:** Annual vendor assurance review memo, contract clause checklist, and CUEC tracker.
- **Remediation:** Request missing audit reports, escalate exceptions via vendor risk management,
  amend contracts for physical audit/notification rights, and assign owners to open CUECs.
- **References:** NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `SA-9` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; ISO/IEC 27001/27002 (reference by name only)

### PHY-DATACENTER-006 Unmarked Exterior Signage & Entry Screening Controls

- **Requirement:** Production data centers should minimize exterior branding, public signage, and
  street-view indicators identifying the facility as housing critical IT assets or specific
  high-value tenants, and should apply risk-appropriate entry screening (bag checks, prohibited
  device/camera policies inside data halls, metal detection for high-security sites) alongside
  24/7 staffed security or remote-monitored response.
- **Security Objective:** Reduce target attractiveness to opportunistic adversaries and deter
  unauthorized recording, smuggled media, or concealed tools inside sensitive data halls.
- **Risk:** Publicly labeled buildings and unscreened entry simplify physical reconnaissance and
  allow visitors to photograph rack layouts, asset tags, or security sensors.
- **Applicability:** Dedicated enterprise data centers and high-security colocation sites
  (`Recommended` defense-in-depth).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review exterior signage and public directory listings confirming neutral naming with no
     unnecessary signage advertising "Data Center" or critical customer logos.
  2. Verify posted data-hall rules prohibit unauthorized photography, personal USB media, and
     recording devices, and confirm screening procedures match site risk tier.
- **Expected Result:** Exterior signage stays discreet and data-hall entry rules enforce security
  screening and recording restrictions proportionate to risk.
- **Evidence:** Exterior inspection notes and posted facility entry/photography policy.
- **Remediation:** Replace overt exterior signs with neutral site codes, update public address
  disclosures where feasible, and enforce visitor locker/screening rules for restricted halls.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-DATACENTER-001 | Facility Site Selection & Exterior Perimeter Defense | Required | `NOT-TESTED` | | | | |
| PHY-DATACENTER-002 | Layered Security Zones & Dedicated Cage/Suite Isolation | Required | `NOT-TESTED` | | | | |
| PHY-DATACENTER-003 | Loading Dock, Shipping/Receiving & Delivery Controls | Required | `NOT-TESTED` | | | | |
| PHY-DATACENTER-004 | Protected Transmission Pathways & Carrier Demarcation Rooms | Required | `NOT-TESTED` | | | | |
| PHY-DATACENTER-005 | Colocation & Third-Party Facility Security Assurance | Required | `NOT-TESTED` | | | | |
| PHY-DATACENTER-006 | Unmarked Exterior Signage & Entry Screening Controls | Recommended | `NOT-TESTED` | | | | |

**Status definitions**

| Status | Meaning |
|---|---|
| `PASS` | Requirement is implemented and was verified. |
| `FAIL` | Requirement is not satisfied. |
| `PARTIAL` | Requirement is partially satisfied. |
| `NOT-TESTED` | Requirement has not been assessed. |
| `N/A` | Requirement does not apply. **A written justification is mandatory.** |

**Summary**

| Metric | Count |
|---|---|
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the owned data centers, leased
colocation cages, and carrier demarcation sites actually in scope, and those excluded.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- TIA-942 / EN 50600 — *referenced by name only (licensed standards, not reproduced)*
- ISO/IEC 27001 / 27002 — *referenced by name only (licensed standards, not reproduced)*

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
