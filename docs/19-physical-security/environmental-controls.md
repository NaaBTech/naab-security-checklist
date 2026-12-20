# Environmental Controls Checklist

## Metadata

- **Checklist ID:** PHY-ENV
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Data centers, server rooms, MDF/IDF wiring closets, and critical
  on-premises facilities housing production compute, storage, or telecom infrastructure
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Environmental failures — power outages, overheating, humidity extremes, fire, or water leaks —
threaten the availability and integrity of the systems every logical control protects. Treating
environmental controls as core security requirements ensures infrastructure survives utility faults,
cooling losses, and facility emergencies without unrecoverable data corruption or extended downtime.

This checklist specifies verifiable environmental security controls aligned with NIST SP 800-53
Rev. 5 (`PE-9` through `PE-15`), NIST SP 800-34 Rev. 1 (contingency planning), and NIST CSF 2.0
(`PR.IR-02`).

## 2. Scope

**In scope**

- Redundant power feeds, UPS battery systems, and generators (`PHY-ENV-001`)
- Power cabling protection and protected emergency shutoff (`PHY-ENV-002`)
- Fire detection, clean-agent suppression, and inspection records (`PHY-ENV-003`)
- Precision HVAC, temperature/humidity envelopes, and alerting (`PHY-ENV-004`)
- Water-damage prevention, drainage, and leak sensors (`PHY-ENV-005`)
- Emergency lighting and environmental telemetry continuity (`PHY-ENV-006`)

**Out of scope**

- General workplace occupational health and non-IT building codes
- Data center site-hazard selection (`PE-23`) — see
  [Data Center Physical Security](data-center-physical-security.md) (`PHY-DATACENTER`)
- Off-site backup replication and DR failover testing — see
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md)

## 3. Applicability

- Controls `PHY-ENV-001` through `PHY-ENV-006` apply to organization-operated data centers and
  critical server rooms; colocation tenants verify equivalent controls via annual assurance reports.
- Branch wiring closets may apply scaled controls (e.g., rack-mount UPS, local smoke/temp probes)
  proportionate to business impact.

## 4. Prerequisites

- **Access required:** Facilities maintenance schedules, UPS/generator load-test logs, fire-system
  inspection certificates, BMS/environmental sensor alert histories, and colocation SLA reports.
- **Permissions:** Written approval from facilities engineering before entering electrical, HVAC,
  or generator enclosures; escorted walkthroughs required around high-voltage/suppression zones.
- **Preparation:** Identify power-feed topology (`A`/`B` utility/PDU paths), suppression agent
  type, safe temperature/humidity thresholds, and overhead plumbing maps.
- **Authorisation:** Never press Emergency Power Off (EPO) buttons or manually discharge fire
  suppression during audits; inspect inspection tags and recorded test logs instead.

### Verification safety

- High-voltage switchgear, battery rooms, and clean-agent fire tanks carry severe physical hazard.
  Perform inspections strictly alongside qualified facility engineers wearing required PPE.

## 5. Security Checklist

### PHY-ENV-001 Redundant Power, UPS Backup & Standby Generator Testing

- **Requirement:** Critical data centers and server rooms must supply conditioned power via
  Uninterruptible Power Supplies (`UPS`) sized to bridge outages safely until standby generators
  stabilize (or execute automated graceful shutdown on smaller closets), using redundant `A`/`B`
  power paths and dual-PSU racks for high-availability systems, with **regular scheduled load tests**
  and battery-health inspections (`NIST SP 800-53 PE-11`, `NIST SP 800-34`).
- **Security Objective:** Prevent sudden power loss, voltage spikes, and brownouts from corrupting
  databases, storage arrays, or security appliances and causing prolonged service outages.
- **Risk:** Untested UPS batteries or failed generator transfer switches collapse seconds into a
  grid outage, knocking entire production environments offline unpredictably.
- **Applicability:** All production data centers and critical server rooms (scaled rack UPS for
  branch MDF/IDF closets).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review UPS load-capacity metrics, battery replacement dates, and dual-feed (`A`/`B`) rack PDU
     utilization confirming neither path exceeds failover capacity (`<= 80%` combined threshold).
  2. Inspect generator maintenance records, fuel-contract/reserve duration logs, and latest
     automatic transfer switch (`ATS`) load-test report (at least quarterly/semiannual per site).
- **Expected Result:** Power capacity tolerates single-feed loss, batteries are within lifecycle,
  and scheduled UPS/generator load tests pass without unresolved defects.
- **Evidence:** Power topology summary, latest UPS/generator load-test report, and fuel log.
- **Remediation:** Replace aged UPS batteries, rebalance overloaded `A`/`B` rack circuits, schedule
  recurring load/transfer tests, and verify fuel-resupply SLAs for extended regional outages.
- **References:** NIST SP 800-53 Rev. 5 (`PE-11`, `PE-9`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-34 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>; NIST CSF 2.0 (`PR.IR-02`) —
  <https://www.nist.gov/cyberframework>

### PHY-ENV-002 Protected Power Cabling & Guarded Emergency Shutoff Controls

- **Requirement:** Power distribution equipment, switchgear, and feeder cables serving IT spaces
  must be physically secured against unauthorized tampering or accidental damage (`PE-9`), clearly
  labeled, and separated from data cabling to prevent interference. **Emergency Power Off (EPO)**
  shutoffs (`PE-10`) must be clearly marked, placed at authorized exit locations, and fitted with
  **tamper-evident lift covers/alarms** preventing accidental bumps or malicious single-motion trips.
- **Security Objective:** Prevent accidental or malicious electrical disconnection of critical
  infrastructure while preserving safe emergency shutoff access for first responders.
- **Risk:** Uncovered EPO buttons bumped by carts or pulled by trespassers instantly drop an entire
  data hall; unlocked electrical panels invite sabotage or catastrophic short circuits.
- **Applicability:** Data centers, server rooms, and dedicated electrical/UPS rooms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Visually inspect electrical rooms, breaker panels, and transfer switches confirming doors and
     panels are locked with restricted authorized-personnel access.
  2. Verify EPO buttons carry hinged/alarmed protective covers, clear signage, and documented
     emergency-shutoff procedures accessible to operators and responders.
- **Expected Result:** Power gear and cabling are locked/protected, and EPO switches are clearly
  labeled yet shielded against accidental or casual unauthorized actuation.
- **Evidence:** Electrical-room lock audit notes and EPO cover/signage inspection checklist.
- **Remediation:** Lock electrical closets/breaker panels, fit alarmed lift covers on EPO switches,
  and separate power trays from low-voltage copper/fiber runs.
- **References:** NIST SP 800-53 Rev. 5 (`PE-9`, `PE-10`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-ENV-003 Fire Detection, Clean-Agent Suppression & Inspection Currency

- **Requirement:** Data centers and server rooms must install automated early-warning smoke/heat
  detection (e.g., VESDA/aspirating or dual-zone smoke detectors) coupled to **IT-safe fire
  suppression** (clean gaseous agents such as FM-200/Novec/inert gas, or double-interlock pre-action
  sprinklers per site engineering — avoiding standard wet-pipe heads directly over live racks where
  feasible), portable IT-rated extinguishers (e.g., CO2/clean agent) near exits, and **current
  annual/semiannual licensed inspection tags** (`PE-13`).
- **Security Objective:** Detect and suppress incipient fires rapidly while minimizing collateral
  water/residue destruction of critical compute and storage hardware.
- **Risk:** Wet-pipe activation over energized racks causes massive short circuits and total data
  loss; expired detectors or uninspected tanks fail silently during real emergencies.
- **Applicability:** All data centers and server rooms (extinguishers and local smoke detection
  scaled for small IDF closets).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review fire-alarm, detector, clean-agent cylinder pressure/hydrotest, and sprinkler inspection
     certificates verifying licensed third-party testing within required cadence.
  2. Verify suppression monitoring connects to 24/7 central station dispatch and exits display
     pre-discharge warning strobes/aborts compliant with local life-safety codes.
- **Expected Result:** Early-warning detection and IT-appropriate suppression are active, centrally
  monitored, and backed by current licensed inspection certificates.
- **Evidence:** Current fire-inspection certificates, cylinder tag dates, and panel monitoring log.
- **Remediation:** Schedule overdue licensed inspections, replace expired portable extinguishers,
  and migrate critical halls from standard wet-pipe protection to clean-agent or pre-action systems.
- **References:** NIST SP 800-53 Rev. 5 (`PE-13`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.IR-02`) —
  <https://www.nist.gov/cyberframework>

### PHY-ENV-004 Temperature & Humidity Controls with Automated Threshold Alerts

- **Requirement:** Server rooms and data halls must maintain continuous environmental conditioning
  (redundant HVAC/CRAC units for critical sites, independent of comfort-only office schedules that
  shut off nights/weekends) keeping temperature and relative humidity inside manufacturer operating
  envelopes (`PE-14`, aligned with ASHRAE thermal guidelines), monitored continuously with **real-time
  remote alerts** before thresholds reach critical hardware shutdown levels.
- **Security Objective:** Prevent thermal runaway, condensation corrosion, electrostatic discharge,
  and emergency host shutdowns triggered by HVAC failure.
- **Risk:** Office air conditioning shutting down on weekends cooks small server rooms within hours,
  permanently damaging drives and triggering unplanned outages.
- **Applicability:** All production data centers, server rooms, and enclosed MDF/IDF closets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review BMS/environmental sensor dashboards confirming live temperature/humidity probes operate
     at rack intake levels (and return ducts where applicable) with historical logs.
  2. Verify alert thresholds trigger automated pages/tickets to on-call teams before critical
     ceilings are reached and confirm HVAC runs 24/7 independently of office hours.
- **Expected Result:** Continuous 24/7 cooling maintains safe operating envelopes with tested
  threshold alerting and redundant HVAC failover on critical sites.
- **Evidence:** 30-day temperature/humidity graph export, alert-rule config, and HVAC PM log.
- **Remediation:** Decouple server-room cooling from building weekend shutdowns, add redundant
  cooling for critical sites, place network-attached sensors per zone, and test alerting channels.
- **References:** NIST SP 800-53 Rev. 5 (`PE-14`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.IR-02`) —
  <https://www.nist.gov/cyberframework>

### PHY-ENV-005 Water-Damage Protection, Plumbing Avoidance & Leak Detection

- **Requirement:** Critical IT equipment rooms must avoid routing overhead domestic water, sewage,
  or chilled-water supply pipes directly above racks where feasible, elevate servers off structural
  slabs (raised floor or rack bottom clearances), seal exterior roof/wall penetrations, and deploy
  **active floor/drip-pan leak-detection ropes or sensors** beneath AC units and near walls wired
  to 24/7 remote alerting (`PE-15`).
- **Security Objective:** Detect and contain plumbing leaks, AC condensate overflows, and storm
  ingress before liquids destroy live electrical and storage infrastructure.
- **Risk:** A single burst pipe or clogged CRAC drain overnight can submerge rack bases and force
  days of hardware replacement and recovery.
- **Applicability:** All data centers, server rooms, and ground/basement-level wiring closets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Visually inspect ceilings and sub-floors in server rooms for unshielded water/drain pipes,
     condensate pans, water-stain evidence, and elevated rack base placement.
  2. Test/verify leak-detection sensor health, master shutoff valve accessibility (`PE-15`), and
     automated alert routing to facilities/on-call responders.
- **Expected Result:** No unprotected water hazards sit directly over racks, equipment rests above
  slab grade, shutoff valves are labeled, and leak sensors actively alert 24/7.
- **Evidence:** Plumbing/leak-sensor walkthrough checklist and recent sensor test ticket.
- **Remediation:** Reroute or install drip trays over unavoidable pipes, deploy monitored leak-rope
  sensors under CRAC units/floors, label main water shutoffs, and avoid basement server placement.
- **References:** NIST SP 800-53 Rev. 5 (`PE-15`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.IR-02`) —
  <https://www.nist.gov/cyberframework>

### PHY-ENV-006 Emergency Lighting & Out-of-Band Environmental Telemetry

- **Requirement:** Critical data centers and server rooms must maintain **battery-backed emergency
  lighting** (`PE-12`) covering exit doors, electrical switchgear, and rack aisles during complete
  power loss, and should transmit environmental/UPS/leak telemetry over an **independent out-of-band
  path** (e.g., separate cellular/LTE sensor gateway) so cooling or flood alerts still arrive when
  primary building network switches lose power.
- **Security Objective:** Enable safe emergency response during blackouts and ensure critical
  facility alerts reach operators even during total LAN/power outages.
- **Risk:** Dark server rooms slow emergency recovery and risk injury; monitoring alerts sent only
  over the affected site's powered-down switches never reach on-call staff.
- **Applicability:** Data centers and critical on-premises server rooms (`Recommended` for
  independent cellular telemetry on smaller remote branch closets).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm emergency exit lights and aisle fixtures hold current battery-test inspection records
     (monthly push-test / annual duration test per site policy).
  2. Verify BMS/UPS/environmental alerting uses battery-backed out-of-band transport (cellular or
     separate management network) delivering test heartbeats reliably.
- **Expected Result:** Emergency lighting passes scheduled battery tests and critical environmental
  alerts transmit independently of primary compute-room power/LAN outages.
- **Evidence:** Emergency-light test log and out-of-band telemetry heartbeat confirmation.
- **Remediation:** Replace failed emergency light batteries, add UPS-backed cellular alert gateways
  for standalone server rooms, and test dead-man's-switch heartbeat monitoring.
- **References:** NIST SP 800-53 Rev. 5 (`PE-12`, `PE-14`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-ENV-001 | Redundant Power, UPS Backup & Standby Generator Testing | Required | `NOT-TESTED` | | | | |
| PHY-ENV-002 | Protected Power Cabling & Guarded Emergency Shutoff Controls | Required | `NOT-TESTED` | | | | |
| PHY-ENV-003 | Fire Detection, Clean-Agent Suppression & Inspection Currency | Required | `NOT-TESTED` | | | | |
| PHY-ENV-004 | Temperature & Humidity Controls with Automated Threshold Alerts | Required | `NOT-TESTED` | | | | |
| PHY-ENV-005 | Water-Damage Protection, Plumbing Avoidance & Leak Detection | Required | `NOT-TESTED` | | | | |
| PHY-ENV-006 | Emergency Lighting & Out-of-Band Environmental Telemetry | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the power, UPS/generator, fire,
HVAC, water-protection, and emergency-lighting systems actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
