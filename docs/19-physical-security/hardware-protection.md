# Hardware Protection Checklist

## Metadata

- **Checklist ID:** PHY-HARDWARE
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Servers, cryptographic HSMs, network appliances, backup media,
  corporate laptops/workstations in offices, alternate/remote work sites, and physical hardware
  moving through maintenance or RMA workflows
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Even inside secured buildings, individual hardware assets face theft, chassis tampering, rogue USB
implants, unauthorized disk removal, unmonitored maintenance swaps, and risks at alternate/remote
work sites. Hardware protection layers asset marking, tamper-evident seals, physical port blockers,
media storage vaults, and off-premises controls beneath facility access controls.

This checklist specifies verifiable physical hardware protection controls aligned with NIST SP
800-53 Rev. 5 (`PE-16`, `PE-17`, `PE-20`, `PE-22`, `MP-2`, `MP-4`, `MP-5`) and CIS Controls v8.1.

## 2. Scope

**In scope**

- Physical asset inventory, tracking, and component marking (`PHY-HARDWARE-001`)
- Tamper-evident seals, chassis intrusion sensors, and port locks (`PHY-HARDWARE-002`)
- Secure physical storage of backup tapes, keys, and sensitive media (`PHY-HARDWARE-003`)
- Hardware theft deterrence and physical workstation locks (`PHY-HARDWARE-004`)
- Alternate/remote work-site physical security guidance (`PHY-HARDWARE-005`)
- Hardware transit, courier chain-of-custody, and vendor RMA controls (`PHY-HARDWARE-006`)

**Out of scope**

- Disk encryption, BIOS/UEFI Secure Boot, and endpoint EDR — see
  [17 · Endpoint Security](../17-endpoint-security/index.md)
- Permanent decommissioning and sanitization at end-of-life — see
  [Secure Equipment Disposal](secure-equipment-disposal.md) (`PHY-DISPOSAL`)
- Facility perimeter and room-level access — see `PHY-DATACENTER` and `PHY-SERVERROOM`

## 3. Applicability

- Controls `PHY-HARDWARE-001` through `PHY-HARDWARE-004` and `PHY-HARDWARE-006` apply to all
  production infrastructure, removable media, HSMs, and corporate computing assets.
- Control `PHY-HARDWARE-005` applies to organizations authorizing remote, home, or travel work.

## 4. Prerequisites

- **Access required:** Hardware CMDB/asset register, tamper-seal issuance log, RMA/shipping records,
  media vault logs, and remote-work security policy.
- **Permissions:** Written approval from IT asset management and facilities before inspecting rack
  rear panels, chassis locks, or media safes.
- **Preparation:** Identify high-value assets (HSMs, root CA hardware, backup appliances, database
  servers, executive laptops) and confirm tagging/marking standards.
- **Authorisation:** Passive visual checks and register reconciliation require owner approval.

### Verification safety

- Do not break active tamper-evident seals or open chassis intrusion switches on live production
  HSMs or servers (which may trigger automatic key zeroization or tamper lockouts).

## 5. Security Checklist

### PHY-HARDWARE-001 Physical Asset Inventory, Tracking & Component Marking

- **Requirement:** Organizations must maintain an accurate physical asset inventory linking every
  server, network appliance, HSM, storage enclosure, backup tape/drive, and managed workstation to
  a unique serial number, owner, classification, and physical location (rack/U/room or assignee),
  applying durable **component marking** (`PE-22`) where required for ownership/sensitivity while
  avoiding exposing secret hostnames or credentials on external tags, and deploying **asset
  monitoring/tracking** (`PE-20`) for high-value portable or restricted gear.
- **Security Objective:** Detect missing, swapped, or unauthorized hardware rapidly and preserve
  accountability throughout each asset's physical lifecycle.
- **Risk:** Untracked spare drives, legacy servers, or unmarked backup media can disappear from
  racks or offices unnoticed for months.
- **Applicability:** All production IT hardware, removable media, and corporate endpoint assets.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Perform a bidirectional sample audit comparing physical rack/shelf assets (serial numbers and
     asset tags) against the authoritative CMDB/asset register and vice versa.
  2. Verify high-value assets and sensitive removable media carry classification markings (`MP-3` /
     `PE-22`) and periodic physical inventory reconciliation occurs at least annually.
- **Expected Result:** Asset records reconcile cleanly to physical equipment with owner, location,
  and sensitivity labels intact and no unrecorded rogue hardware present.
- **Evidence:** Bidirectional sample inventory reconciliation table and annual count sign-off.
- **Remediation:** Tag unmarked assets, update stale rack/assignee locations, investigate missing
  serial numbers immediately, and institute annual physical cycle counts.
- **References:** NIST SP 800-53 Rev. 5 (`PE-20`, `PE-22`, `MP-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1 (alignment — Control 1) —
  <https://www.cisecurity.org/controls>

### PHY-HARDWARE-002 Tamper-Evident Seals, Chassis Intrusion & Physical Port Locks

- **Requirement:** High-sensitivity infrastructure — HSMs, offline root CA hosts, firewall/IDS
  appliances, and production database servers — must use **serialized tamper-evident chassis/drive
  seals** (or hardware chassis-intrusion sensors logging openings to BMC/SIEM), locking drive-bay
  bezels, and physical blockers or BIOS disablement for unused USB, serial, and RJ45 ports where
  unauthorized physical insertion poses elevated risk.
- **Security Objective:** Reveal unauthorized physical opening, component substitution, drive
  swaps, or hardware keylogger/implant insertion.
- **Risk:** Without tamper evidence, a brief unauthorized visit allows BIOS implants, RAM swaps,
  or silent hard-drive cloning that leaves zero visual clue afterward.
- **Applicability:** Critical production servers, HSMs, PKI hardware, and remote branch appliances.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect sampled high-sensitivity chassis verifying intact serialized tamper-evident seals (or
     confirmed BMC intrusion telemetry) and reconcile seal serial numbers against the change log.
  2. Verify unused front/rear USB and console ports on restricted appliances are locked with
     mechanical port blockers or disabled in firmware/UEFI.
- **Expected Result:** Seals match recorded serials without signs of tampering, intrusion sensors
  report cleanly, and unused physical ports are restricted.
- **Evidence:** Seal serial verification log and sample chassis/port inspection sheet.
- **Remediation:** Apply serialized tamper-evident seals post-provisioning, store spare seals under
  dual custody, enable BMC chassis-intrusion alerting, and install mechanical port blockers.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-20`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-HARDWARE-003 Secure Storage of Backup Media, HSM Tokens & Sensitive Keys

- **Requirement:** Digital and non-digital sensitive media — offline backup tapes/drives, HSM
  smart-card quorums, BitLocker/LUKS paper recovery keys, and sensitive hard-copy records — must
  be stored inside **locked, fire-rated safes or controlled vaults** (`MP-4`) restricted solely to
  authorized custodians (`MP-2`) with tamper-evident custody logs tracking every check-out and
  check-in (supporting dual custody for master cryptographic/recovery tokens).
- **Security Objective:** Protect offline data archives and root recovery credentials from theft,
  unauthorized copying, fire, or water destruction.
- **Risk:** Storing backup drives or root HSM quorum cards in unlocked desk drawers nullifies
  encryption separation and exposes entire historical archives to silent physical theft.
- **Applicability:** All organizations holding offline backup media, hardware crypto tokens,
  recovery codes, or classified paper records.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect media safes/vaults verifying locking integrity, appropriate fire/environmental rating,
     absence of shared default combinations, and strict access-list restrictions.
  2. Review check-out/check-in custody logs confirming named individuals, timestamps, purpose, and
     dual-person witness signatures for master key tokens.
- **Expected Result:** Sensitive offline media and quorum tokens stay locked in rated safes under
  strict custody logs with no unrecorded removals.
- **Evidence:** Safe inspection record, authorized custodian list, and sample custody log extract.
- **Remediation:** Procure rated locked media safes, rotate combinations upon staff departure,
  separate quorum shares across distinct custodians, and enforce signed checkout logs.
- **References:** NIST SP 800-53 Rev. 5 (`MP-2`, `MP-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-HARDWARE-004 Theft Deterrence & Physical Locks for Open-Area Hardware

- **Requirement:** Laptops, point-of-sale terminals, conference-room PCs, and diagnostic hardware
  deployed in publicly accessible or shared office areas must be secured with **physical cable
  locks, bolted enclosures, or locked docking stations** when unattended, and employees must follow
  a clean-desk policy storing portable devices and sensitive documents in locked drawers or lockers
  overnight.
- **Security Objective:** Deter opportunistic grab-and-go hardware theft and shoulder-surfing of
  unattended corporate devices or paper credentials.
- **Risk:** Unsecured devices left in lobbies, shared desks, or unlocked cabinets are rapidly stolen
  along with cached credentials, local files, or hardware security keys.
- **Applicability:** Open-plan offices, reception desks, retail/kiosk sites, and shared labs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Conduct an after-hours or scheduled floor walkthrough inspecting open-area terminals, unattended
     desks, and storage cabinets for unsecured laptops, unlocked drawers, or exposed documents/PINs.
  2. Verify high-theft shared devices (conference PCs, lobby kiosks) use anchored brackets or
     physical cable locks.
- **Expected Result:** Shared/public terminals are physically anchored, and clean-desk checks show
  sensitive hardware and papers secured when unattended.
- **Evidence:** Clean-desk walkthrough summary and anchored-terminal audit count.
- **Remediation:** Deploy locked brackets/cable locks on public-area hardware, provide personal
  lockers for hot-desk environments, and reinforce clean-desk expectations via awareness checks.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-5`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-HARDWARE-005 Alternate & Remote Work-Site Physical Security

- **Requirement:** Organizations permitting remote, home, or traveling work must publish and enforce
  physical security expectations for **alternate work sites** (`PE-17`): positioning screens away
  from windows/passersby (privacy filters during travel), securing corporate laptops and printed
  records out of sight from household guests/public view, prohibiting leaving devices unattended in
  vehicles, and reporting theft or loss immediately (paired with technical controls in Domain 17
  `END-ENCRYPT` and `END-LAPTOP`).
- **Security Objective:** Extend baseline physical safeguarding to corporate equipment and data
  operating outside organization-controlled building perimeters.
- **Risk:** Stolen laptops from parked cars or shoulder-surfed documents in cafés/trains represent
  one of the highest-frequency real-world breach vectors.
- **Applicability:** All remote, hybrid, field, and traveling personnel handling corporate assets.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the remote/travel security policy verifying explicit physical safeguards (privacy
     screens, no unattended vehicle storage, locked home workspace, immediate theft reporting SLA).
  2. Confirm personnel acknowledge policy requirements during onboarding and annual security
     awareness training, and verify privacy filters are issued to high-risk traveling staff.
- **Expected Result:** Documented alternate-work-site physical rules exist, staff acknowledge them
  regularly, and traveling roles receive privacy screens and reporting contacts.
- **Evidence:** Remote-work physical security policy excerpt and training-completion metrics.
- **Remediation:** Publish clear remote/travel physical rules, supply privacy filters, and ensure
  24/7 lost/stolen reporting hotlines link directly to MDM wipe workflows (`END-LAPTOP-004`).
- **References:** NIST SP 800-53 Rev. 5 (`PE-17`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-HARDWARE-006 Hardware Transit, Courier Chain-of-Custody & Vendor RMA Controls

- **Requirement:** Sensitive hardware and storage media transported outside controlled facilities
  (`MP-5`) — including off-site backup rotation, site relocations, and **vendor warranty/RMA
  returns** — must use **locked or tamper-evident sealed containers**, approved tracked couriers,
  and documented **chain-of-custody handoff records**. Failed storage drives leaving under RMA must
  be cryptographically sanitized or physically retained under **defective-media-retention (DMR)**
  contracts rather than shipped containing plaintext data.
- **Security Objective:** Prevent interception, loss, substitution, or third-party data recovery
  when equipment moves outside trusted facility walls.
- **Risk:** Unencrypted RMA drives shipped to third-party repair depots regularly leak confidential
  customer data, and unsealed shipments invite covert tampering in transit.
- **Applicability:** All hardware shipping, inter-site moves, off-site media transport, and RMAs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample recent hardware transfers and vendor RMA tickets verifying tracked couriers, tamper-
     evident packaging, signed chain-of-custody receipts, and encryption/sanitization status.
  2. Confirm support contracts for servers/storage arrays include Defective Media Retention (DMR)
     clauses (or mandate physical destruction prior to replacement claim).
- **Expected Result:** Every external hardware/media move has documented custody tracking, sealed
  packaging, and protection against sending readable customer data to repair vendors.
- **Evidence:** Sample `MP-5` shipping/custody log and vendor DMR contract verification note.
- **Remediation:** Add DMR clauses to hardware support renewals, enforce tamper-evident cases for
  media transport, and mandate sanitization sign-off before issuing any RMA return label.
- **References:** NIST SP 800-53 Rev. 5 (`MP-5`, `PE-16`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-88 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-HARDWARE-001 | Physical Asset Inventory, Tracking & Component Marking | Required | `NOT-TESTED` | | | | |
| PHY-HARDWARE-002 | Tamper-Evident Seals, Chassis Intrusion & Physical Port Locks | Recommended | `NOT-TESTED` | | | | |
| PHY-HARDWARE-003 | Secure Storage of Backup Media, HSM Tokens & Sensitive Keys | Required | `NOT-TESTED` | | | | |
| PHY-HARDWARE-004 | Theft Deterrence & Physical Locks for Open-Area Hardware | Recommended | `NOT-TESTED` | | | | |
| PHY-HARDWARE-005 | Alternate & Remote Work-Site Physical Security | Required | `NOT-TESTED` | | | | |
| PHY-HARDWARE-006 | Hardware Transit, Courier Chain-of-Custody & Vendor RMA Controls | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the hardware inventories, seals,
media vaults, remote-work rules, and RMA/transit channels actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- CIS Controls v8.1 (alignment) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
