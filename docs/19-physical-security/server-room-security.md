# Server Room Security Checklist

## Metadata

- **Checklist ID:** PHY-SERVERROOM
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** On-premises office server rooms, branch IDF/MDF network wiring
  closets, telecom closets, and edge compute enclosures outside full Tiered data centers
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Branch offices and corporate headquarters frequently house critical servers, firewalls, switches,
patch panels, and backup appliances inside converted offices or wiring closets. These rooms lack
full data-center perimeter defenses and are routinely undermined by drop ceilings, hollow doors,
shared janitor keys, unlocked rack cabinets, exposed wall jacks, or water pipes overhead.

This checklist specifies verifiable physical security requirements for server rooms and IDF/MDF
wiring closets aligned with NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `PE-4`, `PE-5`, `PE-18`),
NIST CSF 2.0 (`PR.AA-06`), and CIS Controls v8.1 alignment.

## 2. Scope

**In scope**

- Dedicated room construction, solid doors, and ceiling/floor slabs (`PHY-SERVERROOM-001`)
- Dedicated lock/key separation and restricted access authorization (`PHY-SERVERROOM-002`)
- Locked server racks, patch panels, and branch closet cabinets (`PHY-SERVERROOM-003`)
- Window concealment, blind-spot avoidance, and unmarked labeling (`PHY-SERVERROOM-004`)
- Separation from custodial, storage, and general utility use (`PHY-SERVERROOM-005`)
- Control of shared output devices, consoles, and wall jacks (`PHY-SERVERROOM-006`)

**Out of scope**

- Full production data centers and colocation cages — see
  [Data Center Physical Security](data-center-physical-security.md) (`PHY-DATACENTER`)
- Electronic badge readers and anti-passback systems — see
  [Access Control Systems](access-control-systems.md) (`PHY-ACS`)
- Dedicated HVAC/UPS/fire suppression specs — see
  [Environmental Controls](environmental-controls.md) (`PHY-ENV`)

## 3. Applicability

- Controls `PHY-SERVERROOM-001` through `PHY-SERVERROOM-005` apply to every corporate server room,
  MDF, and IDF wiring closet housing active network, compute, or security infrastructure.
- Control `PHY-SERVERROOM-006` applies to rooms/offices hosting local KVM consoles, secure printers,
  or publicly reachable Ethernet ports outside locked closets.

## 4. Prerequisites

- **Access required:** Office floor plans identifying all MDF/IDF closets and server rooms, key/
  badge assignment rosters, rack inventories, and maintenance tickets.
- **Permissions:** Written approval from site facilities and IT infrastructure owners prior to
  opening closets or cabinets during inspection.
- **Preparation:** Build a complete room roster covering HQ, branch offices, remote labs, and
  leased executive suites (include forgotten closets housing legacy switches or ISP routers).
- **Authorisation:** Passive visual inspection and roster audit require written site-owner approval.

### Verification safety

- Never disconnect live patch cables, power down rack PDUs, or block cooling intakes during closet
  inspections.

## 5. Security Checklist

### PHY-SERVERROOM-001 Dedicated Construction, Solid-Core Doors & Full-Height Walls

- **Requirement:** Server rooms and MDF/IDF closets must be constructed with solid-core or
  reinforced doors (no hollow-core wood or glass panels), tamper-resistant frames with protected
  hinge pins (facing inward or pinned), automatic self-closing hardware, and interior partition
  walls extending **slab-to-slab** (or fortified with anti-crawl mesh above suspended drop
  ceilings and beneath raised floors) to block over-ceiling entry.
- **Security Objective:** Prevent low-effort physical bypass through adjacent offices, suspended
  ceiling tiles, exposed door hinges, or propped-open doors.
- **Risk:** Drop-ceiling tiles above partial-height walls let anyone step from an unlocked conference
  room directly into a locked server closet in seconds without touching the door lock.
- **Applicability:** All HQ and branch server rooms and primary MDF/IDF wiring closets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Visually inspect doors, locks, hinges (confirm pins cannot be tapped out externally), and
     self-closing latches confirming rooms latch shut cleanly when released.
  2. Lift an adjacent drop-ceiling tile (safely, with facilities approval) verifying walls extend
     continuously to the structural slab or are closed with anchored security mesh.
- **Expected Result:** Doors are reinforced with inward/non-removable hinges and self-closers, and
  walls physically seal above ceiling grids and under raised floors.
- **Evidence:** Site inspection checklist noting door/hinge/ceiling-slab status per closet.
- **Remediation:** Replace hollow doors with solid-core/steel doors, install non-removable hinge
  pins and hydraulic door closers, and extend drywall or security mesh slab-to-slab.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-18`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-SERVERROOM-002 Dedicated Key/Access Separation & Least-Privilege Roster

- **Requirement:** Server room and wiring-closet access must be separated from general office,
  custodial, and building-master keys (never share standard building-maintenance master keys unless
  accompanied by documented escort and secondary tamper/alarm monitoring), restricted strictly to
  authorized IT/security staff (`PE-2`), and reviewed **at least quarterly** with immediate
  revocation on role change or termination.
- **Security Objective:** Eliminate broad unauthorized closet entry by cleaning crews, general
  contractors, departed employees, or building tenants.
- **Risk:** Sharing server-room access with master custodial keys creates unlogged exposure to
  network taps, stolen backup drives, or accidental unplugging during after-hours cleaning.
- **Applicability:** All corporate server rooms, MDF, and IDF closets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Reconcile the server-room access roster / physical key register against active HR headcount
     and job roles; flag any departed staff, generic shared keys, or unauthorized custodial access.
  2. Confirm physical backup override keys (if electronic badges are primary) are sealed in
     tamper-evident envelopes inside a locked security safe with documented checkout logs.
- **Expected Result:** Access is restricted to current authorized staff, master-key bypass is
  isolated or alarmed/logged, and quarterly reviews are documented.
- **Evidence:** Reconciled access/key roster, quarterly review sign-off, and safe checkout log.
- **Remediation:** Re-key rooms off the general master-key hierarchy, restrict access lists to named
  IT/security personnel, seal override keys, and automate termination revocations.
- **References:** NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-SERVERROOM-003 Locked Rack Cabinets & Compact Wall-Mount Enclosures

- **Requirement:** Servers, switches, firewalls, storage arrays, and telecom patch panels inside
  server rooms and branch offices must reside in **locked steel cabinets or wall-mount enclosures**
  (avoiding open two-post racks inside shared closets or public hallways), keeping cabinet doors
  locked when unattended and changing default manufacturer cabinet keys (`e.g., CH751`/common
  universal rack keys) to keyed-different or electronic locks.
- **Security Objective:** Provide defense-in-depth inside shared utility closets and deter rapid
  USB insertion, drive theft, or console port tampering.
- **Risk:** Universal default cabinet keys cost a few dollars online and open thousands of racks;
  unlocked open frames allow instant cable tapping or disk removal.
- **Applicability:** All server rooms, shared telecom closets, and branch/edge rack installations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect representative racks and wall cabinets across HQ and branch sites verifying doors are
     latched and locked with non-default keys/combination/badge handles.
  2. Confirm cabinet keys are never left hanging in the lock or taped inside adjacent cable trays.
- **Expected Result:** Equipment racks are enclosed, locked, keyed off vendor defaults, and free
  of keys left in locks.
- **Evidence:** Rack lock audit table covering inspected sites and cabinet key types.
- **Remediation:** Replace open frames in shared areas with locking enclosures, re-key cabinets
  away from default vendor cores, and enforce lock-after-work checks.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1 (alignment — Control 4) —
  <https://www.cisecurity.org/controls>

### PHY-SERVERROOM-004 Window Concealment & Neutral Room Labeling

- **Requirement:** Server rooms and MDF/IDF closets must have **no exterior-facing windows** (or
  must permanently block/opaque-film any existing glazing against visual observation, solar heat
  gain, and break-in entry) and must avoid overt door signage (e.g., label rooms neutrally with
  room numbers such as `Utility 204` rather than `Server Room` or `Domain Controllers`).
- **Security Objective:** Prevent visual reconnaissance, solar overheating, and glass-break physical
  entry into equipment rooms.
- **Risk:** Windows allow passersby to photograph rack gear, status LEDs, and lock types — and
  represent a far weaker barrier than reinforced walls.
- **Applicability:** All office server rooms and ground-floor or exterior-wall wiring closets.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect server room doors and perimeters for glass vision panels, exterior windows, and overt
     informational labels advertising IT infrastructure contents.
  2. Confirm any legacy glazing is covered with opaque security film and reinforced bars/mesh where
     accessible from ground level or fire escapes.
- **Expected Result:** Rooms are visually opaque, free of exposed glass weaknesses, and labeled
  neutrally without exposing asset roles.
- **Evidence:** Room inspection log noting glazing protection and door labeling status.
- **Remediation:** Apply opaque shatter-resistant security film or drywall over interior/exterior
  windows, and replace descriptive IT signs with neutral room codes.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-18`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-SERVERROOM-005 Exclusion of Non-IT Storage, Combustibles & Shared Utility Use

- **Requirement:** Server rooms and wiring closets must be dedicated solely to IT/telecom
  infrastructure and must **not** be used for storing cardboard boxes, paper archives, office
  furniture, janitorial chemicals, mop sinks, food/beverages, or unrelated electrical/plumbing
  staging. Rooms must remain clean, unobstructed around airflow/emergency panels, and free of
  combustible clutter.
- **Security Objective:** Eliminate fire fuel, liquid spills, dust contamination, and unnecessary
  foot traffic from non-IT personnel needing stored supplies.
- **Risk:** Using server closets as spare storage invites non-IT staff entry, blocks cooling vents
  and emergency shutoff access, and sharply accelerates fire spread.
- **Applicability:** All server rooms, MDF, and IDF wiring closets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Walk each inspected closet checking for cardboard cartons, paper supplies, cleaning liquids,
     personal items, or obstructed aisles/fire-extinguisher paths.
  2. Verify any necessary spare IT parts are stored in metal antistatic shelving outside primary
     airflow corridors (or in a separate dedicated staging room).
- **Expected Result:** Server rooms hold strictly active IT/telecom gear with clear aisles, zero
  cardboard/combustibles, and zero custodial or beverage storage.
- **Evidence:** Cleanliness/clearance audit notes per inspected server room and closet.
- **Remediation:** Relocate non-IT supplies, cardboard, and chemicals to dedicated storage rooms,
  post dedicated-use reminders inside closets, and institute periodic facilities sweeps.
- **References:** NIST SP 800-53 Rev. 5 (`PE-13`, `PE-15`, `PE-18`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-SERVERROOM-006 Output Device, KVM Console & Exposed Wall-Jack Control

- **Requirement:** Shared output devices (printers, scanners, labelers) handling sensitive reports
  must sit within controlled spaces and enforce badge-release ("follow-me") printing (`PE-5`).
  Local rack KVM consoles must remain locked/logged out with BIOS/console passwords set, and
  unused wall Ethernet jacks in public lobbies, conference rooms, or reception desks must be
  physically disconnected at the patch panel (or logically shut down / 802.1X-restricted).
- **Security Objective:** Prevent sensitive printed output exposure, unauthorized console sessions,
  and rogue drop-box insertion via public Ethernet ports.
- **Risk:** Unattended printers expose PII and financial documents, while live lobby Ethernet
  ports let visitors plug directly into internal corporate VLANs.
- **Applicability:** Office spaces, lobbies, conference rooms, and server room KVM stations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify printers in open areas enforce badge/PIN release with short auto-purge timeouts for
     unclaimed print jobs.
  2. Confirm rack KVMs default to logged-out screens and sample lobby/conference wall jacks are
     patched down or blocked via switchport shutdown / 802.1X NAC (cross-reference `NET-NAC`).
- **Expected Result:** Sensitive print output requires authenticated release, KVM consoles lock
  automatically, and unattended public wall jacks grant no untrusted network access.
- **Evidence:** Printer secure-release configuration export and sample wall-jack test/patch log.
- **Remediation:** Enable PIN/badge pull-printing, configure automatic KVM logout timeouts, and
  unpatch or disable unused switchports in public areas.
- **References:** NIST SP 800-53 Rev. 5 (`PE-5`, `PE-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-SERVERROOM-001 | Dedicated Construction, Solid-Core Doors & Full-Height Walls | Required | `NOT-TESTED` | | | | |
| PHY-SERVERROOM-002 | Dedicated Key/Access Separation & Least-Privilege Roster | Required | `NOT-TESTED` | | | | |
| PHY-SERVERROOM-003 | Locked Rack Cabinets & Compact Wall-Mount Enclosures | Required | `NOT-TESTED` | | | | |
| PHY-SERVERROOM-004 | Window Concealment & Neutral Room Labeling | Recommended | `NOT-TESTED` | | | | |
| PHY-SERVERROOM-005 | Exclusion of Non-IT Storage, Combustibles & Shared Utility Use | Required | `NOT-TESTED` | | | | |
| PHY-SERVERROOM-006 | Output Device, KVM Console & Exposed Wall-Jack Control | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the HQ/branch server rooms,
MDF/IDF closets, cabinets, and public wall-jack zones actually in scope, and those excluded.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Controls v8.1 (alignment) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
