# Secure Equipment Disposal Checklist

## Metadata

- **Checklist ID:** PHY-DISPOSAL
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Decommissioning, reuse, lease return, donation, recycling, and
  physical destruction of servers, drives (HDD/SSD/NVMe), network gear, mobile devices, backup
  tapes, HSMs, and sensitive paper media
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Decommissioned hardware and discarded paper are major sources of preventable data breaches when
drives are sold on secondary markets, lease returns skip sanitization, or destruction certificates
are accepted blindly without verifying chain-of-custody. Security requires evidence at **every
stage**: pre-disposal staging, risk-tiered sanitization (`Clear`/`Purge`/`Destroy`), independent
verification, secured transport, and witnessed final destruction.

This checklist specifies verifiable physical disposal controls aligned with **NIST SP 800-88 Rev. 2**
(September 2025) and **NIST SP 800-53 Rev. 5** (`MP-6`, `MP-5`, `MP-4`, `PE-16`).

## 2. Scope

**In scope**

- Pre-disposal media classification and locked quarantine staging (`PHY-DISPOSAL-001`)
- Risk-tiered sanitization matching media type per NIST SP 800-88 Rev. 2 (`PHY-DISPOSAL-002`)
- Independent sanitization verification prior to release (`PHY-DISPOSAL-003`)
- Chain-of-custody tracking from asset removal through destruction (`PHY-DISPOSAL-004`)
- Certified e-waste vendor vetting and witnessed destruction (`PHY-DISPOSAL-005`)
- Cross-cut paper shredding, disposal records, and CMDB retirement (`PHY-DISPOSAL-006`)

**Out of scope**

- Logical/cloud data retention schedules and cryptographic erasure policies — see
  [Data Disposal & Sanitization](../11-data-privacy-security/index.md) (`DPB-DISPOSAL`)
- Hardware warranty RMA and active off-site transit — see
  [Hardware Protection](hardware-protection.md) (`PHY-HARDWARE`)

## 3. Applicability

- Controls `PHY-DISPOSAL-001` through `PHY-DISPOSAL-006` apply to every asset, drive, appliance,
  removable medium, mobile device, and hard-copy record leaving organizational control for reuse,
  recycling, resale, lease return, or destruction.

## 4. Prerequisites

- **Access required:** Media sanitization SOP, asset retirement tickets, sample sanitization
  verification logs, certified destruction vendor contracts (e.g., NAID AAA / R2v3 / e-Stewards),
  and destruction certificates linked to serial numbers.
- **Permissions:** Written approval from IT asset management, information security, and legal/
  privacy leads before inspecting locked staging bins or witnessing destruction runs.
- **Preparation:** Obtain the last 12 months of retired storage-bearing asset serial numbers to
  test end-to-end chain-of-custody traceability.
- **Authorisation:** Passive record review and escorted staging inspection require written approval.

### Verification safety

- Physical shredding, degaussing, and battery-containing e-waste crushing carry severe physical and
  chemical hazards; never operate destruction machinery during audits.

## 5. Security Checklist

### PHY-DISPOSAL-001 Pre-Disposal Media Classification & Locked Quarantine Staging

- **Requirement:** Retired or failed IT assets awaiting sanitization or destruction must be
  classified by highest data sensitivity held, stripped of unauthorized reuse labels, and held
  inside **locked, access-controlled, camera-monitored quarantine cages or bins** (`MP-4`) rather
  than left stacked in unlocked hallways, loading docks, or open recycling pallets.
- **Security Objective:** Prevent pilferage or accidental resale of readable storage media during
  the gap between system decommission and final sanitization.
- **Risk:** Decommissioned servers piled outside loading docks are easily raided for intact hard
  drives, SSDs, and cached credentials before disposal vendors arrive.
- **Applicability:** All offices, server rooms, and data centers staging retired IT hardware.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Visually inspect e-waste staging areas verifying storage-bearing assets sit inside locked
     cages/cabinets with restricted access logs and camera coverage.
  2. Sample staged items confirming asset serials are recorded on pending disposal tickets with
     status clearly separated (`Awaiting Sanitization` vs `Sanitized / Cleared`).
- **Expected Result:** All retired storage media remain locked in monitored staging until
  sanitized or destroyed, with clear segregation from cleared equipment.
- **Evidence:** Staging-area inspection checklist and pending disposal queue extract.
- **Remediation:** Install locked disposal cages/bins under CCTV, assign custody to asset
  management, and prohibit stacking retired drives in hallways or open trash rooms.
- **References:** NIST SP 800-53 Rev. 5 (`MP-4`, `MP-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-88 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>

### PHY-DISPOSAL-002 Media-Specific Sanitization per NIST SP 800-88 Rev. 2

- **Requirement:** Sanitization methods must match **both** data sensitivity and physical media
  technology following **NIST SP 800-88 Rev. 2** (`Clear`, `Purge`, `Destroy`): e.g., **do not
  rely on legacy magnetic degaussing or simple multi-pass overwrite alone for SSDs/NVMe flash**
  (wear-leveling leaves hidden blocks readable); use cryptographic erase / firmware `Sanitize` /
  `NVMe Format` (`Purge`) or physical shredding/disintegration (`Destroy`) for flash, and appropriate
  purge/destroy procedures for HDDs, magnetic tapes, HSMs, and embedded appliance flash.
- **Security Objective:** Ensure sensitive residual data cannot be reconstructed using laboratory
  or forensic recovery tools after hardware release or disposal.
- **Risk:** Running magnetic degaussers on SSDs leaves 100% of flash data intact; basic OS deletes
  or quick formats expose recoverable raw customer records immediately.
- **Applicability:** All HDDs, SSDs, NVMe drives, backup tapes, optical discs, network/printer
  storage, mobile devices, and retired cryptographic modules.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the media sanitization standard confirming an explicit decision matrix mapping each
     media type (HDD, SSD/NVMe, tape, USB, printer NVRAM, HSM) to approved `Clear`/`Purge`/`Destroy`
     methods aligned with NIST SP 800-88 Rev. 2.
  2. Sample completed sanitization logs confirming flash media were purged via supported firmware
     commands/cryptographic erase or physically destroyed (never degaussed-only).
- **Expected Result:** Sanitization procedures accurately distinguish media technologies and apply
  verified `Clear`/`Purge`/`Destroy` techniques proportional to data sensitivity.
- **Evidence:** Media sanitization decision matrix and sampled sanitization execution logs.
- **Remediation:** Update legacy disposal SOPs to remove degaussing/overwrite-only rules for SSDs,
  adopt NIST SP 800-88 Rev. 2 mappings, and train technicians on failed-drive destruction triggers.
- **References:** NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>;
  NIST SP 800-53 Rev. 5 (`MP-6`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-DISPOSAL-003 Independent Sanitization Verification & Failed-Media Escalation

- **Requirement:** Every sanitization operation must undergo **verification** before hardware
  leaves organizational control — confirming tool exit status, verifying no unreadable/bad sectors
  were skipped, inspecting representative sectors/blocks where `Clear`/`Purge` is used, and
  escalating any **failed or non-responsive drive** automatically to physical **Destroy**
  (shredding/pulverization/incineration per NIST SP 800-88 Rev. 2).
- **Security Objective:** Catch silent sanitization failures, skipped SSD blocks, or dead-controller
  drives before they escape into resale or recycling streams.
- **Risk:** Broken or locked drives routinely abort software wipe tools mid-run while still holding
  readable platter or flash chips recoverable in a lab.
- **Applicability:** All internally and vendor-executed sanitization workflows prior to release.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample completed sanitization reports confirming serial number, tool/version, timestamp,
     operator identity, verification pass result, and zero skipped/errored sectors.
  2. Confirm documented exception workflows route any drive reporting wipe errors directly to
     quarantine and witnessed physical destruction.
- **Expected Result:** Every released drive holds a clean verification record; failed wipes are
  routed exclusively to physical destruction without exception.
- **Evidence:** Sample verified sanitization reports and failed-drive destruction escalation log.
- **Remediation:** Require automated tool verification steps (plus independent random sample
  read-checks) and enforce mandatory physical destruction for any non-verifiable drive.
- **References:** NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>;
  NIST SP 800-53 Rev. 5 (`MP-6`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-DISPOSAL-004 End-to-End Chain-of-Custody Verification

- **Requirement:** Disposing of storage-bearing equipment requires unbroken **chain-of-custody
  documentation** covering **every stage** — (1) rack/desk removal ticket, (2) staging check-in,
  (3) sanitization/verification log, (4) locked transport handoff signature, and (5) final
  destruction certificate listing **individual drive serial numbers** (never accepting a generic
  bulk-weight receipt alone as proof of disposal).
- **Security Objective:** Prove conclusively that every single retired storage device reached
  verified destruction with zero unaccounted gaps or substituted units.
- **Risk:** Generic certificates stating "500 kg electronics recycled" cannot prove a specific
  missing database drive was actually destroyed rather than diverted.
- **Applicability:** All sensitive and regulated storage-bearing equipment disposals.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Select a random sample of retired storage assets from the CMDB and trace each serial number
     forward through removal ticket, staging log, transport receipt, and destruction certificate.
  2. Verify every handoff bears named signatures/IDs, timestamps, tamper-evident bin seal numbers,
     and exact matching serial counts with zero unexplained discrepancies.
- **Expected Result:** Unbroken serial-level custody evidence links asset decommissioning cleanly to
  final verified destruction across every sampled item.
- **Evidence:** Completed serial-traceability audit worksheet and sealed-bin handoff records.
- **Remediation:** Reject bulk-only vendor receipts, require serial-number scanning at every step
  (removal, pickup, shredding), and reconcile counts before closing disposal tickets.
- **References:** NIST SP 800-53 Rev. 5 (`MP-5`, `MP-6`, `PE-16`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-88 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>

### PHY-DISPOSAL-005 Certified Destruction Vendors & Witnessed Onsite Destruction

- **Requirement:** Third-party IT asset disposition (ITAD) and shredding vendors must hold current
  independent security/environmental certifications (e.g., NAID AAA, R2v3, e-Stewards), operate
  under contracts prohibiting unapproved subcontracting and specifying liability/incident SLAs, and
  for **high-sensitivity/regulated media** should perform **onsite witnessed destruction** (or
  recorded video-verified destruction) matching NIST SP 800-88 Rev. 2 shred particle sizes.
- **Security Objective:** Prevent unauthorized downstream resale, offshore dumping, or unverified
  handling of high-risk corporate storage media by external disposal contractors.
- **Risk:** Unvetted recyclers routinely resell functional drives intact on auction markets to
  recover margin, triggering severe regulatory breaches.
- **Applicability:** All third-party ITAD, recycling, and mobile-shredding vendor engagements.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify active vendor certification status directly against accrediting directories, confirm
     contractual no-subcontracting clauses, and review recent vendor audit/compliance files.
  2. For high-sensitivity media, inspect witness logs (named employee witness verifying serial
     scanning into mobile shredder and visually confirming shredded residue particle size).
- **Expected Result:** Disposal vendors hold current verified certifications, prohibit unapproved
  subcontracting, and provide witnessed serial-verified destruction for high-risk media.
- **Evidence:** Vendor certification verification note, contract review, and witness sign-off log.
- **Remediation:** Replace uncertified recyclers, mandate onsite mobile shredding for high-risk
  drives, and require named internal witnesses at destruction events.
- **References:** NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>;
  NIST SP 800-53 Rev. 5 (`MP-6`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-DISPOSAL-006 Cross-Cut Paper Shredding, Disposal Retention & CMDB Retirement

- **Requirement:** Sensitive paper records (network diagrams, printed PII, recovery codes, audit
  reports) must be disposed of solely inside **locked cross-cut shred consoles** (meeting fine
  particle security levels such as DIN P-4+ for confidential data), never open trash or standard
  recycling bins. Disposal certificates and chain-of-custody records must be retained per audit/
  legal schedules, and CMDB/asset status must transition formally to `Retired/Disposed`.
- **Security Objective:** Eliminate dumpster-diving disclosure of hard-copy secrets and maintain
  audit-ready proof of disposal while closing asset-register entries cleanly.
- **Risk:** Sensitive reports dropped in office recycling bins expose credentials and architecture,
  while orphaned `Active` CMDB records hide genuinely missing hardware during audits.
- **Applicability:** All physical office locations, print rooms, and IT asset registries.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect office/print-room shred bins confirming locked tops, adequate service frequency (no
     overflowing paper), and absence of sensitive printouts in open waste/recycling baskets.
  2. Verify disposal certificate archive retention meets policy and sample destroyed serials in
     the CMDB confirming updated `Disposed` status linked to the certificate reference.
- **Expected Result:** Locked cross-cut shredders serve all sensitive print zones, disposal proof
  is archived securely, and CMDB statuses match finalized disposal records.
- **Evidence:** Office shred-bin walkthrough notes, archive sample, and CMDB status verification.
- **Remediation:** Deploy locked shred consoles beside printers, increase vendor pickup cadence,
  centralize certificate retention, and automate CMDB retirement upon ticket closure.
- **References:** NIST SP 800-53 Rev. 5 (`MP-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-88 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-DISPOSAL-001 | Pre-Disposal Media Classification & Locked Quarantine Staging | Required | `NOT-TESTED` | | | | |
| PHY-DISPOSAL-002 | Media-Specific Sanitization per NIST SP 800-88 Rev. 2 | Required | `NOT-TESTED` | | | | |
| PHY-DISPOSAL-003 | Independent Sanitization Verification & Failed-Media Escalation | Required | `NOT-TESTED` | | | | |
| PHY-DISPOSAL-004 | End-to-End Chain-of-Custody Verification | Required | `NOT-TESTED` | | | | |
| PHY-DISPOSAL-005 | Certified Destruction Vendors & Witnessed Onsite Destruction | Required | `NOT-TESTED` | | | | |
| PHY-DISPOSAL-006 | Cross-Cut Paper Shredding, Disposal Retention & CMDB Retirement | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the ITAD vendors, staging cages,
sanitization tools, paper-shredding stations, and retired asset samples actually in scope.

## 7. References

- NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
