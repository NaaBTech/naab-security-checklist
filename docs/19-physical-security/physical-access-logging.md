# Physical Access Logging Checklist

## Metadata

- **Checklist ID:** PHY-ACCESSLOG
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Physical Access Control System (PACS) event logs, visitor logs,
  key/safe checkout registers, server-room entry records, and SIEM correlation pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Physical access logs prove who entered critical spaces, when they arrived and departed, which
entries were denied or forced, and whether physical anomalies coincide with logical cyber events
(e.g., an admin login from a remote country while their badge swiped inside headquarters — "impossible
travel"). Incomplete logging, unmonitored denied-access bursts, local-only modifiable databases, or
missing retention undermine both incident detection and legal accountability.

This checklist specifies verifiable physical access logging controls aligned with NIST SP 800-53
Rev. 5 (`PE-6`, `PE-8`, `AU-2`, `AU-8`, `AU-9` concepts) and NIST CSF 2.0 (`PR.AA-06`, `PR.PS-04`).

## 2. Scope

**In scope**

- Required PACS and visitor event log fields (`PHY-ACCESSLOG-001`)
- Tamper-resistant centralized storage and retention periods (`PHY-ACCESSLOG-002`)
- Authoritative NTP clock synchronization across systems (`PHY-ACCESSLOG-003`)
- SIEM forwarding and physical-cyber anomaly correlation (`PHY-ACCESSLOG-004`)
- Periodic physical access log and exception review (`PHY-ACCESSLOG-005`)
- Administrative override, door-unlock, and audit-change logging (`PHY-ACCESSLOG-006`)

**Out of scope**

- General IT server/cloud/network SIEM architecture — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- Video camera footage retention and viewing permissions — see
  [CCTV and Monitoring](cctv-and-monitoring.md) (`PHY-CCTV`)
- Badge readers and mantrap hardware — see
  [Access Control Systems](access-control-systems.md) (`PHY-ACS`)

## 3. Applicability

- Controls `PHY-ACCESSLOG-001` through `PHY-ACCESSLOG-006` apply to all enterprise facilities,
  data centers, server rooms, and colocation cages generating physical access telemetry.

## 4. Prerequisites

- **Access required:** Read-only access to PACS event log exports, SIEM ingestion dashboards,
  physical-log retention settings, NTP configuration, and periodic review sign-off records.
- **Permissions:** Written approval from physical security, privacy, and SOC leads before querying
  employee movement logs or correlating badge events with HR/IAM records.
- **Preparation:** Identify all log sources (PACS panels, colocation cage portals, visitor kiosks,
  smart key cabinets, safe logs) and confirm regulatory/privacy retention windows.
- **Authorisation:** Passive read-only log and configuration review requires written owner approval.

### Verification safety

- Never alter, truncate, or stop PACS-to-SIEM event forwarding during audits; inspect redacted
  historical exports so employee movement PII remains protected.

## 5. Security Checklist

### PHY-ACCESSLOG-001 Comprehensive Physical Access Event Capture

- **Requirement:** PACS and visitor management systems must record complete, structured events for
  **valid entries/exits**, **access-denied attempts** (unknown badge, wrong zone, wrong schedule,
  expired pass), **anti-passback violations**, **door-forced-open (DFO)**, **door-held-open (DHO)**,
  **reader/panel tamper**, and **manual key/override checkouts**, capturing unique credential ID,
  resolved user name/type, exact door/zone, reader direction, timestamp, and event outcome (`PE-6`,
  `PE-8`).
- **Security Objective:** Ensure sufficient detail exists to reconstruct any physical entry, failed
  intrusion probe, or forced-door event unambiguously.
- **Risk:** Logging only successful entries misses repeated denied badge probes, expired-pass
  attempts, and forced doors indicating active reconnaissance or breach.
- **Applicability:** All PACS-controlled doors, colocation cages, visitor systems, and smart safes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export a sample schema/event slice from PACS and visitor logs verifying each required event
     category populates unique identity, door/zone, direction, timestamp, and result code.
  2. For third-party colocation cages, confirm provider delivers equivalent entry/denial logs via
     portal export or API feed on request and/or continuous stream.
- **Expected Result:** All physical access event categories generate complete structured records
  across owned sites and leased colocation cages.
- **Evidence:** Redacted sample log export covering granted, denied, and alarm event types.
- **Remediation:** Enable suppressed denial/tamper/DHO event logging in PACS, standardize door
  naming conventions, and request automated log feeds from colocation operators.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `PE-8`, `AU-2` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-ACCESSLOG-002 Tamper-Resistant Centralized Storage & Retention Policy

- **Requirement:** Physical access and visitor logs must be forwarded continuously off the local
  door panel/server to centralized, access-controlled, **append-only / tamper-resistant storage**
  (preventing facilities or PACS admins from silently deleting their own entries), retained for a
  documented risk- and law-aligned period (commonly `>= 1 year` for restricted IT/data-hall logs;
  longer for regulated sites, bounded by employee privacy law where applicable), with legal-hold
  support.
- **Security Objective:** Preserve evidentiary integrity against insider deletion and ensure
  historical records survive physical theft or damage of the local PACS controller.
- **Risk:** Local-only PACS SQL databases can be wiped by rogue insiders or lost in facility fires,
  destroying the only trail proving physical intrusion.
- **Applicability:** All enterprise PACS, visitor management, and colocation access log archives.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect PACS database/archive permissions and SIEM immutability/WORM policies confirming PACS
     operators cannot edit or purge centralized historical access logs.
  2. Query the oldest retained access log timestamp verifying compliance with the documented
     retention schedule (and legal-hold locking capability).
- **Expected Result:** Physical access logs reside off-box in tamper-resistant centralized storage
  meeting retention targets with strict separation of deletion duties.
- **Evidence:** Retention configuration export, RBAC separation review, and oldest-record check.
- **Remediation:** Stream PACS/visitor logs to central SIEM/WORM storage, revoke log-delete rights
  from daily PACS operators, and align retention with legal/privacy requirements.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `PE-8`, `AU-9` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-ACCESSLOG-003 Authoritative NTP Clock Synchronization

- **Requirement:** All PACS servers, IP door controllers, visitor check-in kiosks, key cabinets,
  and CCTV/VMS recorders must synchronize clocks automatically via authenticated/redundant internal
  **NTP** servers referencing UTC (`<= 1 second` target skew), logging timezone metadata explicitly
  so physical events align accurately with IAM, VPN, firewall, and SIEM timelines.
- **Security Objective:** Enable trustworthy cross-system timeline reconstruction correlating badge
  swipes, camera frames, and logical logins during investigations.
- **Risk:** Clock drift of even minutes across doors, cameras, and servers ruins forensic timelines
  and undermines admissibility of physical evidence during disputes or breach inquiries.
- **Applicability:** All PACS, VMS, visitor, and smart-cabinet time sources.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query NTP sync status and measured clock offset across PACS servers, sample controllers,
     visitor systems, and SIEM collectors confirming alignment with UTC (`<= 1s` offset).
  2. Verify Daylight Saving Time transitions and regional site timezones do not introduce ambiguous
     duplicate or shifted timestamps in archived records.
- **Expected Result:** All physical-security systems synchronize to enterprise UTC NTP within
  tolerance with unambiguous timezone tagging.
- **Evidence:** NTP offset/status output from PACS, visitor server, and SIEM collector.
- **Remediation:** Point isolated OT/security VLAN devices to internal NTP relays, monitor clock
  drift alerts in SOC tooling, and standardize stored log timestamps in UTC ISO-8601 format.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `AU-8` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-ACCESSLOG-004 SIEM Forwarding & Physical-Cyber Anomaly Correlation

- **Requirement:** Physical access logs from critical zones (data halls, server rooms, HSM cages,
  SOC, exterior after-hours doors) should forward in near real time into the central **SIEM**
  (`13 · LOG-CENTRAL`) to enable automated correlation rules — such as **badge + VPN impossible
  travel**, terminated/revoked badge usage attempts, repeated access-denied bursts, off-hours
  server-room entry without an active change ticket, and concurrent logical admin actions.
- **Security Objective:** Unify physical and logical telemetry so the SOC detects insider misuse,
  cloned-badge reuse, and blended physical-cyber attacks rapidly.
- **Risk:** Siloed physical logs reviewed only by facilities leave cloned badges, impossible-travel
  anomalies, and unauthorized night visits invisible to the cyber SOC.
- **Applicability:** Enterprise SOCs, data centers, and regulated organizations (`Recommended`;
  cross-reference `LOG-CENTRAL` and `LOG-CORRELATION`).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SIEM ingestion connectors confirming active near-real-time event delivery from PACS
     and visitor systems with heartbeat alerts on feed interruption.
  2. Review enabled correlation rules covering revoked-badge attempts, repeated denials, off-hours
     restricted entry, and physical/VPN impossible-travel checks.
- **Expected Result:** Critical physical logs stream reliably into the SIEM with active, tuned
  physical-cyber detection rules routed to SOC triage.
- **Evidence:** SIEM connector health screenshot and correlation-rule inventory.
- **Remediation:** Deploy syslog/API forwarders from PACS to the SIEM, add feed-loss monitoring,
  and author high-signal correlation rules tuned with physical security stakeholders.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `SI-4` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.PS-04`) —
  <https://www.nist.gov/cyberframework>

### PHY-ACCESSLOG-005 Periodic Physical Access Log & Exception Review

- **Requirement:** Security and facilities owners must conduct **documented periodic reviews**
  (`at least monthly` for data centers, server rooms, and HSM/PKI cages; `quarterly` for general
  restricted areas) examining off-hours entries, repeated denied attempts, DFO/DHO exceptions,
  anti-passback overrides, emergency break-glass key uses, and colocation cage entries — mapping
  anomalies to approved tickets or escalating unresolved events to incident response.
- **Security Objective:** Detect subtle unauthorized access patterns, policy drift, or unlogged
  maintenance shortcuts that automated single-event thresholds miss.
- **Risk:** Collecting logs without reviewing them provides post-breach forensics only while
  missing ongoing unauthorized night visits or repeated bypasses.
- **Applicability:** All production data centers, server rooms, and high-security restricted rooms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the last 3–6 periodic physical-log review reports verifying reviewer identity, review
     date, exceptions investigated, ticket correlations, and closed remediation actions.
  2. Confirm exception findings feed back into badge-permission cleanup or security awareness.
- **Expected Result:** Documented, recurring reviews evaluate restricted-zone access exceptions
  with traceable ticket resolution and management sign-off.
- **Evidence:** Signed periodic review reports and sample resolved exception tickets.
- **Remediation:** Establish automated monthly exception digests sent to physical/cyber owners,
  track sign-off completion, and escalate unexplained entries directly to IR (`15-incident-response`).
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `PE-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-ACCESSLOG-006 Administrative Override, Door-Unlock & Audit-Change Logging

- **Requirement:** All privileged actions inside the PACS and visitor systems — remote software
  door unlocks, temporary schedule overrides ("unlock for event"), badge privilege grants, anti-
  passback resets, alarm silences, user-role edits, and logging-policy changes — must generate
  **high-priority immutable audit records** capturing administrator ID, target door/credential,
  reason/ticket reference, timestamp, and before/after state.
- **Security Objective:** Hold PACS administrators accountable and detect unauthorized remote
  door releases, silent alarm suppression, or secret badge minting.
- **Risk:** Without admin-action auditing, a compromised or malicious operator can grant themselves
  data-center access, unlock a rear door remotely, or silence alarms with zero accountability.
- **Applicability:** All enterprise PACS, VMS, and electronic visitor-management consoles.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify PACS admin audit logging captures credential creation/edits, schedule overrides, remote
     unlocks, alarm acknowledgements/silences, and permission changes.
  2. Sample recent remote-unlock and privilege-grant audit records confirming each links to an
     authorized change/incident ticket and alerts the SOC on unexpected policy disabling.
- **Expected Result:** Every PACS administrative and override action produces immutable, attributed
  audit records routed to monitoring and tied to authorized tickets.
- **Evidence:** Sample PACS admin-audit export and override-to-ticket reconciliation.
- **Remediation:** Enable full admin-audit logging in PACS, eliminate shared administrator logins,
  require ticket references for remote unlocks, and alert SOC on logging/alarm-disable events.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `AU-2`, `AU-9` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-ACCESSLOG-001 | Comprehensive Physical Access Event Capture | Required | `NOT-TESTED` | | | | |
| PHY-ACCESSLOG-002 | Tamper-Resistant Centralized Storage & Retention Policy | Required | `NOT-TESTED` | | | | |
| PHY-ACCESSLOG-003 | Authoritative NTP Clock Synchronization | Required | `NOT-TESTED` | | | | |
| PHY-ACCESSLOG-004 | SIEM Forwarding & Physical-Cyber Anomaly Correlation | Recommended | `NOT-TESTED` | | | | |
| PHY-ACCESSLOG-005 | Periodic Physical Access Log & Exception Review | Required | `NOT-TESTED` | | | | |
| PHY-ACCESSLOG-006 | Administrative Override, Door-Unlock & Audit-Change Logging | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the PACS event feeds, colocation
logs, NTP sources, SIEM connectors, and audit-review cadences actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
