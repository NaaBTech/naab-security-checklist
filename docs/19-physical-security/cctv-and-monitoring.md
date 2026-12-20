# CCTV and Monitoring Checklist

## Metadata

- **Checklist ID:** PHY-CCTV
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise IP video surveillance (CCTV/VMS), intrusion detection
  sensors, motion detectors, perimeter monitoring, and alarm response operations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Video surveillance and physical intrusion sensors detect unauthorized entry, verify alarm alerts,
deter insider tampering, and provide forensic evidence during physical security investigations.
However, neglected camera systems often suffer from blind spots, dead drives, drifted clocks,
unencrypted RTSP streams, default camera passwords, or flat corporate LAN exposure.

This checklist specifies verifiable CCTV and physical monitoring controls aligned with NIST SP
800-53 Rev. 5 (`PE-6`, `PE-20`, `AU-8`, `AU-9` concepts) and NIST CSF 2.0 (`PR.AA-06`).

## 2. Scope

**In scope**

- Strategic camera placement and blind-spot coverage (`PHY-CCTV-001`)
- Tamper-resistant video retention, integrity, and NTP time sync (`PHY-CCTV-002`)
- IP camera/NVR network segmentation, encryption, and hardening (`PHY-CCTV-003`)
- Intrusion detection sensors and 24/7 alarm response SLAs (`PHY-CCTV-004`)
- Camera health monitoring and fault-alerting (`PHY-CCTV-005`)
- Surveillance privacy scoping, signage, and RBAC viewing logs (`PHY-CCTV-006`)

**Out of scope**

- Physical door badge access logs — see
  [Physical Access Logging](physical-access-logging.md) (`PHY-ACCESSLOG`)
- IT SIEM log pipelines and cyber detection rules — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- Data protection/legal compliance for biometric/CCTV privacy — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)

## 3. Applicability

- Controls `PHY-CCTV-001` through `PHY-CCTV-006` apply to all enterprise facilities, data centers,
  server rooms, and restricted vaults operating video surveillance or intrusion alarms.

## 4. Prerequisites

- **Access required:** Read-only access to the Video Management System (VMS) camera map, retention
  policies, health dashboard, NTP settings, camera VLAN firewall ACLs, and viewing audit logs.
- **Permissions:** Written approval from legal/privacy and physical security leads before viewing
  or exporting live/recorded surveillance footage during an audit.
- **Preparation:** Obtain facility floor plans showing entry/exit doors, cage aisles, loading docks,
  and camera fields of view alongside retention mandates (`e.g., 30–90 days`).
- **Authorisation:** Passive VMS inspection requires written owner approval; never record/retain
  employee video outside encrypted approved audit storage.

### Verification safety

- Do not disable motion sensors, mask cameras, or pause NVR recording pipelines on active sites.
- Redact faces and unrelated bystander details when preserving sample audit evidence.

## 5. Security Checklist

### PHY-CCTV-001 Strategic Camera Coverage & Elimination of Blind Spots

- **Requirement:** IP surveillance cameras must cover **all** critical ingress/egress points —
  exterior perimeters, lobby entrances, loading docks, mantraps, data-hall entry/exit doors, cage
  aisles, server room doors, and utility/telecom rooms — mounted high or inside vandal-resistant
  domes with sufficient resolution and low-light capability to identify faces and actions, avoiding
  blind spots and ensuring cameras do **not** capture sensitive screens or keypad PIN entries.
- **Security Objective:** Provide usable visual identification of every approach and entry to
  restricted areas without creating inadvertent shoulder-surfing risks.
- **Risk:** Missing coverage at rear doors or cage ends hides unauthorized access, while zooming a
  camera onto a door keypad or monitor exposes PINs and credentials to VMS viewers.
- **Applicability:** All monitored enterprise offices, server rooms, and data centers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Overlay camera positions and viewing cones on facility floor plans verifying every perimeter
     door, dock, server room door, and cage corridor is observed without unobstructed blind spots.
  2. Sample live feeds (with privacy approval) confirming sharp focus, clear lighting, accurate
     framing, and privacy masks blocking PIN keypads, server screens, or neighboring properties.
- **Expected Result:** All critical portals and aisles have unobstructed, legible coverage with
  sensitive displays/keypads properly masked.
- **Evidence:** Redacted camera-coverage map and sampled legibility/masking review sheet.
- **Remediation:** Relocate or add cameras for blind spots, replace degraded lenses/IR illuminators,
  install vandal-resistant housings, and apply digital privacy masks over keypads/screens.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-CCTV-002 Video Retention, Integrity Protection & Time Synchronization

- **Requirement:** Recorded video must be retained for a documented risk- and compliance-driven
  period (commonly `>= 30 days` for standard offices and `>= 90 days` for data centers/high-risk
  zones, or longer under legal hold), stored inside access-controlled NVR enclosures or immutable/
  off-site encrypted storage with write-once/audit protection against premature deletion, and
  **NTP-synchronized** to UTC/authoritative clocks so video timestamps align accurately with PACS
  badge events and SIEM logs.
- **Security Objective:** Ensure surveillance footage remains available, untampered, and
  forensically correlatable during post-incident investigations.
- **Risk:** Short retention windows overwrite footage before breaches are noticed, local NVRs in
  unlocked rooms are stolen with the servers, and unsynchronized clocks ruin legal timelines.
- **Applicability:** All CCTV/VMS installations protecting IT facilities.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect VMS storage configuration verifying oldest retained clip meets policy target across
     all critical cameras (not silently truncated by storage pressure or motion-only gaps).
  2. Verify NTP synchronization status (`<= 1s` skew against enterprise NTP) and confirm deletion
     or retention-edit actions require elevated separate permissions and write immutable audit logs.
- **Expected Result:** All critical cameras meet retention targets on protected storage with
  accurate synchronized timestamps and deletion controls.
- **Evidence:** VMS retention-summary export, oldest-clip date check, and NTP status output.
- **Remediation:** Expand NVR/cloud-tiered storage, protect recorders inside locked cages or
  replicate critical feeds off-site, configure enterprise NTP, and enable legal-hold locking.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `AU-8`, `AU-9` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-CCTV-003 IP Camera & VMS Network Isolation, Encryption & Hardening

- **Requirement:** IP cameras, encoders, and NVR/VMS appliances must operate on a **dedicated,
  segmented security VLAN** with zero direct inbound/outbound internet exposure (remote viewing
  routed solely through MFA-protected VPN/ZTNA or hardened VMS gateway), enforce unique rotated
  credentials (eliminating default vendor passwords), disable unused protocols (`Telnet`, `UPnP`,
  plaintext `HTTP`/anonymous `RTSP`), use `HTTPS`/`SRTP`/`RTSPS` encryption, and track firmware
  patches against vendor advisories.
- **Security Objective:** Prevent compromised IoT cameras from becoming pivot hosts into corporate
  networks or exposing live internal facility feeds to eavesdroppers.
- **Risk:** Unpatched cameras with default passwords on flat LANs are routinely hijacked for
  lateral movement, ransomware staging, botnets, or covert spying on offices and server halls.
- **Applicability:** All networked IP CCTV cameras and NVR/VMS systems.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review firewall ACLs confirming the camera VLAN blocks direct user-LAN initiation and egress
     internet access, and verify external port-exposure scans show zero exposed RTSP/camera UIs.
  2. Sample camera and VMS configs checking default passwords removed, `HTTPS`/encrypted streams
     enabled, unused services off, and firmware versions within supported vendor patch levels.
- **Expected Result:** Cameras and VMS sit inside isolated VLANs with encrypted traffic, strong
  unique credentials, minimal exposed ports, and maintained firmware.
- **Evidence:** Camera VLAN ACL export, vulnerability/firmware scan summary, and protocol config.
- **Remediation:** Isolate cameras on a dedicated ACL-restricted VLAN, rotate credentials via VMS
  vaulting, enable TLS/SRTPS where supported, and schedule routine firmware patching.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `CM-6`, `SC-7` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-CCTV-004 Intrusion Detection Sensors & 24/7 Alarm Monitoring Response

- **Requirement:** Data centers, server rooms, and high-value storage areas must deploy layered
  physical intrusion detection — door-contact switches, glass-break sensors (where applicable), and
  PIR/dual-tech motion detectors covering off-hours zones — wired with tamper loops and **dual-path
  communications** (e.g., Ethernet + cellular backup) reporting 24/7 to a staffed SOC/central
  monitoring station with documented verification and dispatch SLAs.
- **Security Objective:** Trigger rapid human or guard response during after-hours physical
  intrusion attempts even if primary power or broadband is cut.
- **Risk:** Passive recorded video without active intrusion alarms merely documents theft after the
  fact rather than stopping intruders during the act.
- **Applicability:** All unattended server rooms, branch closets, and data-center perimeters.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review alarm-panel zone schedules confirming door contacts and motion detectors cover critical
     rooms, arm/disarm schedules align with occupancy, and cellular backup signaling is healthy.
  2. Inspect recent supervised alarm test logs verifying monitoring-station receipt within SLA,
     video verification integration, and documented escalation/dispatch actions.
- **Expected Result:** Intrusion zones have active dual-path alarm reporting to 24/7 monitoring
  backed by tested verification and dispatch runbooks.
- **Evidence:** Alarm zone schedule, dual-path test confirmation, and recent drill ticket log.
- **Remediation:** Add dual-tech motion and tamper sensors to unprotected rooms, deploy cellular
  alarm backup communicators, and test escalation call trees at least semiannually.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `PE-20`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-CCTV-005 Continuous Camera Health Monitoring & Fault Alerting

- **Requirement:** The VMS must continuously monitor camera online status, recording-write health,
  storage capacity exhaustion, frame-rate drops, tampering/obstruction events (e.g., spray paint,
  defocus, cable cut), and NVR disk SMART errors, automatically generating **immediate alerts** to
  facilities/SOC operations with defined repair SLAs (`<= 24h` for critical entry/data-hall feeds).
- **Security Objective:** Ensure silent camera outages or failed hard drives are caught before an
  incident discovers weeks of missing footage.
- **Risk:** Unmonitored camera failures or dead RAID arrays routinely remain unnoticed until an
  investigation requires the exact missing timeframe.
- **Applicability:** All enterprise VMS/CCTV deployments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect VMS health dashboard and alerting rules confirming automated notifications fire on
     offline camera, storage full, recording stop, and lens-tamper events.
  2. Review recent fault tickets confirming failed critical cameras or disks were remediated
     within documented repair SLAs (or covered by compensating patrols/controls).
- **Expected Result:** Automated health monitoring detects camera/recording/disk faults in real
  time, with tracked ticket remediation inside SLA.
- **Evidence:** VMS alert-rule configuration and sample resolved fault ticket history.
- **Remediation:** Enable SNMP/webhook health alerts to the IT/SOC monitoring stack, add NVR disk
  redundancy (RAID + spares), and track repair SLAs monthly.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-CCTV-006 Surveillance Privacy Notice, Least-Privilege Viewing & Export Auditing

- **Requirement:** CCTV deployments must display clear entry signage notifying personnel and
  visitors of video monitoring where legally required, restrict live viewing and video exports
  strictly to authorized security roles via **RBAC + MFA**, prohibit cameras in private spaces
  (restrooms, locker rooms, nursing rooms), and maintain **immutable audit logs** recording every
  live view, playback query, configuration change, and clip export with documented ticket reason.
- **Security Objective:** Balance legitimate physical security monitoring with employee privacy
  protections and accountability against unauthorized footage leaks.
- **Risk:** Unrestricted VMS access lets insiders stalk colleagues, leak sensitive footage, or
  delete incriminating clips without detection.
- **Applicability:** All enterprise facilities operating video surveillance.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm posted surveillance notices appear at public and employee building entrances and no
     cameras observe prohibited private areas.
  2. Review VMS user-permission roster and audit log verifying least-privilege viewing/export
     roles, individual accounts (no shared `admin`), and logged ticket justifications on exports.
- **Expected Result:** Notice signage is present, viewing/export permissions follow least privilege
  with MFA, and every footage access/export is individually audited.
- **Evidence:** VMS RBAC roster, sample view/export audit log, and signage verification note.
- **Remediation:** Post compliant entry notices, remove excess viewing accounts, disable shared VMS
  logins, require approval workflows for exports, and forward VMS audit logs to the SIEM.
- **References:** NIST SP 800-53 Rev. 5 (`PE-6`, `PT-2` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-CCTV-001 | Strategic Camera Coverage & Elimination of Blind Spots | Required | `NOT-TESTED` | | | | |
| PHY-CCTV-002 | Video Retention, Integrity Protection & Time Synchronization | Required | `NOT-TESTED` | | | | |
| PHY-CCTV-003 | IP Camera & VMS Network Isolation, Encryption & Hardening | Required | `NOT-TESTED` | | | | |
| PHY-CCTV-004 | Intrusion Detection Sensors & 24/7 Alarm Monitoring Response | Required | `NOT-TESTED` | | | | |
| PHY-CCTV-005 | Continuous Camera Health Monitoring & Fault Alerting | Required | `NOT-TESTED` | | | | |
| PHY-CCTV-006 | Surveillance Privacy Notice, Least-Privilege Viewing & Export Auditing | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the CCTV/VMS deployments,
camera VLANs, intrusion alarm zones, and monitoring operations actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
