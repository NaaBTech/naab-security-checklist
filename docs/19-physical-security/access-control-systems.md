# Access Control Systems Checklist

## Metadata

- **Checklist ID:** PHY-ACS
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise Physical Access Control Systems (PACS), smart-card/mobile
  badge infrastructure, biometric portals, mantraps, turnstiles, and restricted-zone doors
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Physical Access Control Systems (PACS) enforce who may enter buildings, server rooms, and data
halls. Legacy unencrypted proximity cards (`125 kHz` Prox), weak Wiegand wiring, missing
anti-passback rules, tailgating through propped doors, and delayed badge revocation after staff
termination turn electronic access control into security theater.

This checklist specifies verifiable PACS requirements aligned with NIST SP 800-53 Rev. 5 (`PE-2`,
`PE-3`, `PE-6`) and NIST CSF 2.0 (`PR.AA-06`), explicitly separating tailgating defense from
badge credential persistence and anti-passback controls.

## 2. Scope

**In scope**

- Encrypted smart-card/mobile credentials and OSDP reader links (`PHY-ACS-001`)
- Multi-factor physical authentication for high-security zones (`PHY-ACS-002`)
- Tailgating prevention, mantraps, and escort enforcement (`PHY-ACS-003`)
- Badge anti-passback and credential persistence controls (`PHY-ACS-004`)
- Forced-entry, door-held-open alarms, and fail-safe/secure logic (`PHY-ACS-005`)
- PACS controller network isolation and rapid termination revocation (`PHY-ACS-006`)

**Out of scope**

- Visitor check-in desks and temporary badge workflows — see
  [Visitor Management](visitor-management.md) (`PHY-VISITOR`)
- Retention and SIEM correlation of access logs — see
  [Physical Access Logging](physical-access-logging.md) (`PHY-ACCESSLOG`)
- Video camera retention and analytics — see
  [CCTV and Monitoring](cctv-and-monitoring.md) (`PHY-CCTV`)

## 3. Applicability

- Controls `PHY-ACS-001`, `PHY-ACS-003`, `PHY-ACS-005`, and `PHY-ACS-006` apply to all
  electronically controlled enterprise buildings and restricted rooms.
- Controls `PHY-ACS-002` and `PHY-ACS-004` apply specifically to data halls, server rooms,
  evidence lockers, and regulated restricted zones.

## 4. Prerequisites

- **Access required:** Read-only access to the PACS administration console, door/reader hardware
  inventory, credential technology specs, HR-to-PACS deprovisioning integration docs, and alarm
  escalation rules.
- **Permissions:** Written approval from physical security management and facilities before testing
  alarms, doors, or backup power behavior.
- **Preparation:** Inventory all badge formats in circulation (flagging legacy `125 kHz` Prox or
  unencrypted MIFARE Classic), door types, emergency exits, and PACS network VLANs.
- **Authorisation:** Never test tailgating, door-forcing, or badge-cloning simulations without
  written Rules of Engagement from physical security leadership.

### Verification safety

- Never defeat fire-egress fail-safe releases or prop emergency exits open during audits; verify
  fail-safe/fail-secure settings from wiring diagrams and supervised tests only.

## 5. Security Checklist

### PHY-ACS-001 Encrypted Smart-Card Credentials & Secure Reader-to-Panel Links

- **Requirement:** Enterprise PACS must phase out easily cloned legacy `125 kHz` proximity cards
  and unencrypted MIFARE Classic credentials in favor of cryptographically authenticated smart cards
  (e.g., `DESFire EV2/EV3`, `iCLASS Seos`, or PIV/CAC) or OS-backed mobile NFC credentials, and
  connect readers to controllers using **encrypted supervised serial links** (e.g., **OSDP v2
  Secure Channel**) rather than plaintext unauthenticated Wiegand cabling.
- **Security Objective:** Prevent rapid wireless badge cloning in public spaces and stop inline
  wiring taps or reader-replay devices from unlocking controlled doors.
- **Risk:** Legacy `125 kHz` badges can be cloned in seconds from a pocket reader, and plaintext
  Wiegand lines exposed in corridor ceilings allow trivial replay unlocks.
- **Applicability:** All enterprise PACS deployments and restricted-zone doors (`Required` for new
  builds and high-security zones; planned migration for legacy office perimeters).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit the PACS credential specification and reader inventory identifying any remaining
     `125 kHz` Prox, MIFARE Classic, or unencrypted Wiegand reader links.
  2. Inspect representative controller settings confirming OSDP Secure Channel encryption is
     active with unique installation keys (not factory default keys) and tamper switches enabled.
- **Expected Result:** High-security zones use encrypted smart-card/mobile credentials over OSDP
  Secure Channel with active reader-tamper alarms; legacy badge sunsets are tracked.
- **Evidence:** Credential technology inventory, controller protocol config, and migration plan.
- **Remediation:** Migrate credentials to DESFire EV3/Seos/PIV or mobile NFC, upgrade reader cabling
  to OSDP v2 Secure Channel, rotate default SCBK keys, and disable legacy read compatibility.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-ACS-002 Multi-Factor Physical Authentication for High-Security Zones

- **Requirement:** Restricted high-impact zones — production data halls, server rooms, root PKI
  vaults, evidence lockers, and main telecom demarcation rooms — must enforce **two-factor physical
  authentication** combining possession (encrypted smart card/mobile credential) with knowledge
  (individual keypad PIN) or inherence (biometric template stored securely with liveness checks
  and encrypted transit), prohibiting shared door PINs.
- **Security Objective:** Prevent a lost, stolen, or borrowed employee badge from granting immediate
  physical entry into critical IT infrastructure rooms.
- **Risk:** Single-factor badge readers let anyone who finds a dropped lanyard walk straight into
  server rooms before the employee notices it missing.
- **Applicability:** Data centers, server rooms, PKI/HSM cages, and sensitive evidence vaults.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify high-security portal reader configurations require both a valid individual badge **and**
     a unique PIN or biometric factor (never PIN-only or badge-only during normal hours).
  2. Confirm biometric readers evaluate presentation/liveness signals, protect templates with
     encryption/non-exportable hashing, and provide accessible privacy-compliant fallback paths.
- **Expected Result:** Every critical zone portal enforces individual two-factor authentication
  with no shared PINs or single-factor bypass schedules.
- **Evidence:** PACS door-authentication policy export and sample reader verification notes.
- **Remediation:** Upgrade badge-only restricted doors to badge+PIN or badge+biometric readers,
  eliminate shared group codes, and integrate biometric privacy/consent notices.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-ACS-003 Tailgating Prevention, Mantraps & Escort Enforcement

- **Requirement:** High-security entrances must deploy physical anti-tailgating controls —
  **interlocking mantraps / security portals** (weight/optical single-person sensors) or full-height
  optical turnstiles — ensuring only one credentialed individual passes per authorization. Where
  standard doors remain, organizations must enforce mandatory **"every person badges"** culture,
  continuous escorting of non-badged personnel, and camera-correlated tailgating review.
- **Security Objective:** Prevent unauthorized individuals from slipping past access readers
  behind authorized employees ("tailgating" or "piggybacking").
- **Risk:** Even strong multi-factor card readers are completely bypassed if polite employees hold
  the door open for unbadged visitors carrying boxes.
- **Applicability:** All controlled building lobbies, data halls, and restricted server rooms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect data-center/high-security entrances confirming interlocking mantraps or optical
     turnstiles enforce single-occupant traversal (inner door stays locked until outer closes).
  2. Review tailgating-prevention signage, staff awareness guidance, and periodic random escort
     or video-audit checks confirming non-compliance triggers coaching/escalation.
- **Expected Result:** High-security portals mechanically prevent tailgating; standard doors enforce
  badge-per-person and active escort rules backed by monitoring.
- **Evidence:** Portal inspection notes, posted escort policy, and periodic audit log sample.
- **Remediation:** Install interlocking mantraps/turnstiles at high-risk entry points, add audible
  tailgating sensors on lobbies, and run regular physical-security awareness reminders.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-ACS-004 Badge Anti-Passback & Credential Persistence Controls

- **Requirement:** High-security access zones must require **badge-in AND badge-out** readers
  enforcing **hard or soft anti-passback** logic — rejecting reuse of a badge to enter a zone
  without a prior matching exit event — preventing credential pass-back sharing between employees
  or unlogged lingering inside restricted zones. Exceptions must require authorized security-desk
  reset with logged reason codes.
- **Security Objective:** Prevent badge sharing ("pass-back") and preserve accurate real-time
  occupancy tracking of who is currently inside critical facilities.
- **Risk:** Free-exit doors without badge-out tracking hide when a person leaves, allow a badge to
  be handed back through a door for a second person's entry, and break emergency mustering logs.
- **Applicability:** Data centers, production server rooms, and regulated restricted zones
  (`Recommended`; ensure emergency life-safety egress always overrides locks mechanically).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect PACS zone definitions confirming paired entry/exit readers enforce anti-passback
     (hard mode for critical vaults/data halls, or alerted soft mode during transition).
  2. Review security-desk anti-passback reset logs verifying overrides require named operator
     approval and justification rather than blanket forgiveness schedules.
- **Expected Result:** Paired in/out readers prevent duplicate sequential entries without recorded
  exit, and overrides remain individually audited.
- **Evidence:** PACS anti-passback configuration export and sample reset-audit log.
- **Remediation:** Add exit badge readers on critical portals (keeping mechanical free-egress fire
  bars untouched), enable soft anti-passback to resolve edge cases, then promote to hard mode.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-ACS-005 Door-Forced-Open, Door-Held-Open Alarms & Fail-Safe/Secure Design

- **Requirement:** Controlled doors must mount contact sensors and request-to-exit (`REX`) logic
  triggering real-time alerts to security monitoring on **Door Forced Open (DFO)** and **Door Held
  Open (DHO)** events (`e.g., > 30–60s` configurable threshold). Door lock failure modes during
  power loss must be explicitly engineered: **fail-secure** on perimeter/data-hall locks backed by
  mechanical free-egress panic bars or **fail-safe** strictly where life-safety/fire code requires,
  paired with UPS backup power.
- **Security Objective:** Detect propped or pried doors promptly while preserving life safety and
  security integrity during utility power failures.
- **Risk:** Without DFO/DHO alarms, jammed latches leave server rooms unlocked overnight; wrong
  fail-mode wiring either unlocks critical halls during power cuts or traps occupants in fires.
- **Applicability:** All electronically locked exterior, lobby, server-room, and data-hall doors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review PACS alarm rules confirming active DFO/DHO alerts route 24/7 to staffed security or
     on-call monitoring with documented response SLAs.
  2. Review fire-marshal-approved door schedules confirming UPS runtime and fail-safe vs fail-secure
     behavior match both security posture and local life-safety fire codes.
- **Expected Result:** DFO/DHO events generate monitored alerts immediately, and door power-loss
  modes are documented, code-compliant, and UPS-backed.
- **Evidence:** PACS alarm threshold configuration, test-alarm ticket log, and door fail-mode schedule.
- **Remediation:** Install door contacts/local sounders, tighten DHO timers, route alerts to 24/7
  monitoring, and align lock fail-modes with fire-code-approved UPS-backed egress hardware.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-6`, `PE-11`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-ACS-006 PACS Network Isolation & Rapid Termination Badge Revocation

- **Requirement:** PACS servers, management consoles, and IP door controllers must reside on an
  isolated, firewalled OT/building-security VLAN (never on open corporate user or guest subnets),
  enforce MFA and RBAC for PACS administrators, and integrate with HR/IAM offboarding so terminated
  employees' badges are deactivated **immediately** upon involuntary exit (and same business day for
  voluntary departures) alongside quarterly full access-list recertification.
- **Security Objective:** Protect the access-control system itself from cyber tampering and ensure
  departed or transferred staff lose physical entry promptly.
- **Risk:** Unsegmented IP door controllers allow network attackers to unlock building doors
  remotely, and lingering active badges turn former staff into ongoing insider risks.
- **Applicability:** All enterprise IP-based PACS deployments.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify firewall/VLAN rules isolate PACS panels and management servers from user/guest LANs,
     with encrypted admin protocols, patched firmware, and MFA-protected admin accounts.
  2. Sample recent voluntary and involuntary HR terminations comparing HR effective exit timestamps
     against PACS badge deactivation timestamps, plus review latest quarterly recertification.
- **Expected Result:** PACS infrastructure is strictly segmented and hardened; badge revocation
  meets SLA with zero active cards belonging to terminated staff.
- **Evidence:** Network segmentation rule excerpt, termination-to-revocation sample table, and
  quarterly PACS access review sign-off.
- **Remediation:** Move controllers to an isolated OT/security VLAN with ACLs, enforce MFA on PACS
  consoles, integrate automated HR/IAM deprovisioning feeds, and deactivate stale badges (`> 90d`).
- **References:** NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `SC-7` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-ACS-001 | Encrypted Smart-Card Credentials & Secure Reader-to-Panel Links | Required | `NOT-TESTED` | | | | |
| PHY-ACS-002 | Multi-Factor Physical Authentication for High-Security Zones | Required | `NOT-TESTED` | | | | |
| PHY-ACS-003 | Tailgating Prevention, Mantraps & Escort Enforcement | Required | `NOT-TESTED` | | | | |
| PHY-ACS-004 | Badge Anti-Passback & Credential Persistence Controls | Recommended | `NOT-TESTED` | | | | |
| PHY-ACS-005 | Door-Forced-Open, Door-Held-Open Alarms & Fail-Safe/Secure Design | Required | `NOT-TESTED` | | | | |
| PHY-ACS-006 | PACS Network Isolation & Rapid Termination Badge Revocation | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the PACS servers, badge formats,
readers, mantraps, and restricted portals actually in scope, and those excluded.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
