# Antivirus and EDR Security Checklist

## Metadata

- **Checklist ID:** END-EDR
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Quarterly
- **Applicable Environments:** Enterprise workstations, laptops, VDI desktops, and supported Linux
  /macOS/Windows endpoints running Endpoint Detection and Response (EDR)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Signature-only antivirus misses fileless malware, living-off-the-land post-exploitation, memory
injection, and rapid ransomware staging. Without active behavioral Endpoint Detection and Response
(EDR) running in prevention mode with tamper protection, attackers or local users can halt security
services, add broad exclusions, or execute LSASS dumping and shadow-copy deletion undetected.

This checklist specifies verifiable requirements for fleet-wide EDR and next-gen AV coverage,
behavioral ransomware and Attack Surface Reduction controls, tamper protection, definition and
sensor health SLAs, remote host containment, and controlled exclusion governance aligned with NIST
SP 800-83 Rev. 1 and NIST SP 800-53 Rev. 5 (`SI-3`).

## 2. Scope

**In scope**

- Enterprise anti-malware and real-time behavioral EDR deployment in blocking mode (`END-EDR-001`)
- Ransomware protection, credential-dump blocking, and Attack Surface Reduction (`END-EDR-002`)
- Cryptographic agent tamper protection and uninstall controls (`END-EDR-003`)
- Automated definition currency and disconnected/stale sensor alerting (`END-EDR-004`)
- Remote network containment and live forensic response capabilities (`END-EDR-005`)
- Exclusion governance, scoped exception tracking, and quarterly audits (`END-EDR-006`)

**Out of scope**

- Host binary allowlisting mechanisms (`WDAC`/`Santa`/`fapolicyd`) — see
  [Application Control](application-control.md) (`END-APPCONTROL`)
- Central SIEM correlation rules and SOC incident triage workflows — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) and
  [15 · Incident Response](../15-incident-response/index.md)
- Server-specific workload container/eBPF sensors — see
  [08 · Container & Orchestration Security](../08-container-orchestration-security/index.md)

## 3. Applicability

Applies universally to every corporate Windows, macOS, and Linux workstation and laptop, including
virtual desktops (VDI) and developer endpoints.

## 4. Prerequisites

- **Access required:** Read-only access to the EDR/AV console (Microsoft Defender for Endpoint,
  CrowdStrike Falcon, SentinelOne, or equivalent), fleet sensor health dashboards, exclusion lists,
  and SOC containment playbooks.
- **Permissions:** Security auditor read permissions on EDR policy groups, sensor inventories, and
  SOC containment audit logs.
- **Preparation:** Compare the authoritative MDM/CMDB endpoint inventory against active EDR sensors
  to measure exact coverage gaps.
- **Authorisation:** Reading EDR policies and fleet telemetry is passive; benign EICAR validation or
  containment drills must run strictly against designated test workstations.

### Verification safety

- Reviewing EDR policies, sensor health tables, and exclusion lists is passive and safe.
- Never trigger host network containment (`isolate host`) on live production endpoints during an
  audit; validate containment workflows against designated QA test endpoints.

## 5. Security Checklist

### END-EDR-001 Enterprise Anti-Malware & Real-Time Behavioral EDR Coverage

- **Requirement:** Every active corporate endpoint (`Windows`, `macOS`, `Linux`) must run a centrally
  managed next-generation anti-malware and behavioral EDR sensor (`NIST SP 800-83r1`) enforced in
  active **prevention/blocking mode** (never permanently parked in `Detect-Only` / `Audit` mode),
  with cloud-delivered protection, real-time on-access scanning, and PUA/adware blocking active.
- **Security Objective:** Detect and terminate both known malware files and novel behavioral post-
  exploitation chains in real time before persistence or lateral spread occurs.
- **Risk:** Leaving EDR in passive audit mode or missing sensors on Mac/Linux workstations grants
  adversaries unchallenged execution windows until an analyst manually notices an alert hours later.
- **Applicability:** 100% of corporate desktops, laptops, and VDI endpoints across all OS families.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Reconcile active MDM/CMDB endpoint counts against online EDR console hosts confirming `>= 99%`
     sensor enrollment across Windows, macOS, and Linux devices (`unregistered hosts flagged`).
  2. Inspect assigned EDR prevention policies confirming real-time protection, cloud protection, and
     automated quarantine/block actions are enabled across all groups (`zero global audit-only groups`).
- **Expected Result:** All active endpoints run healthy EDR sensors configured in active prevention/
  blocking mode across Windows, macOS, and Linux fleets.
- **Evidence:** CMDB-vs-EDR coverage reconciliation table and EDR prevention policy exports.
- **Remediation:** Remediate missing sensors via automated MDM deployment packages and switch any
  audit-only policy groups into active prevention mode after tuning.
- **References:** NIST SP 800-83 Rev. 1, *Guide to Malware Incident Prevention and Handling for
  Desktops and Laptops* — <https://csrc.nist.gov/pubs/sp/800/83/r1/final>; NIST SP 800-53 Rev. 5,
  SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-EDR-002 Ransomware Behavioral Protection, Attack Surface Reduction & Credential Theft Rules

- **Requirement:** EDR prevention policies must enable active behavioral ransomware defense
  (blocking unauthorized volume shadow-copy deletion `vssadmin`/`wbadmin`, rapid mass-file
  encryption heuristics, and Controlled Folder Access/ransomware rollbacks where supported) alongside
  credential-theft rules blocking unauthorized LSASS/memory inspection (`END-DESKTOP-002`) and
  suspicious child-process spawning from Office/PDF/browser applications (`ASR rules`).
- **Security Objective:** Intercept ransomware encryption routines and in-memory credential harvesting
  mechanisms immediately at behavioral trigger points.
- **Risk:** Signature-evading ransomware binaries or Living-off-the-Land tools delete backups and
  dump domain credentials within seconds unless behavioral containment kills the process tree.
- **Applicability:** All corporate workstations and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect EDR prevention policies confirming active ransomware/shadow-copy protection, LSASS
     credential protection, and Office/Adobe/email child-process blocking (`ASR` / behavioral rules).
  2. Verify recent detection/prevention validation tests (atomic/purple-team exercises in staging)
     confirming behavioral alerts block simulated LSASS read and shadow-copy deletion attempts.
- **Expected Result:** Behavioral ransomware protection, credential-theft blocking, and Office child-
  process rules are active in block mode and verified in staging exercises.
- **Evidence:** EDR behavioral policy screenshots/JSON exports and staging purple-team validation logs.
- **Remediation:** Enable ransomware protection, LSASS protection, and critical Attack Surface
  Reduction rules in EDR policy (`moving audited rules to Block after validation`).
- **References:** NIST SP 800-83 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/83/r1/final>;
  Microsoft Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### END-EDR-003 EDR Agent Tamper Protection & Uninstall Safeguards

- **Requirement:** All EDR/AV agents must enable vendor **Tamper Protection** (`cloud-managed
  anti-tampering`) preventing even local OS administrators from disabling real-time protection,
  unloading kernel/system extensions, deleting quarantine configurations, or uninstalling the agent
  without a central cryptographic uninstall token or MDM authorization (`Apple System Extension lock`).
- **Security Objective:** Stop attackers or compromised admin sessions from blinding endpoint sensors
  before launching ransomware or lateral tools.
- **Risk:** Without tamper protection, any malware elevating to local SYSTEM/root terminates the EDR
  service (`sc stop` / `uninstall`) before executing payloads cleanly in total darkness.
- **Applicability:** All corporate workstations and laptops running EDR/AV software.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit EDR console settings and MDM device profiles confirming Tamper Protection (`MDE Tamper
     Protection`, CrowdStrike/SentinelOne anti-tamper, macOS `AllowNonAdminSystemExtension` blocked +
     MDM removable-lock) is enforced fleet-wide.
  2. Verify on a staging endpoint that local admin attempts to stop/uninstall the EDR service without
     the central maintenance token are blocked and generate a tamper alert in the SOC console.
- **Expected Result:** Tamper Protection is globally enforced and local administrative attempts to
  stop or uninstall the agent fail while raising tamper telemetry.
- **Evidence:** Fleet Tamper Protection policy export and staging tamper-resistance test alert log.
- **Remediation:** Enable Tamper Protection globally via cloud EDR/MDM consoles, deploy uninstall
  protection tokens/passwords rotated quarterly, and alert immediately on tamper attempts.
- **References:** NIST SP 800-53 Rev. 5, SI-3, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-83 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/83/r1/final>

### END-EDR-004 Automated Definition Currency & Agent Health SLA

- **Requirement:** Endpoints must fetch malware intelligence/definition updates automatically multiple
  times daily (`<= 8h` cloud/signature update cadence) directly over HTTPS even while roaming off-
  network, and EDR monitoring must automatically alert on and trigger MDM remediation when any active
  endpoint's sensor enters `Impaired`/`Unhealthy` state or falls behind `> 72 hours` without check-in.
- **Security Objective:** Ensure endpoint protection never silently degrades due to corrupt sensor
  states, crashed services, or stale signature databases.
- **Risk:** Disabled security centers or wedged kernel drivers leave active users running unprotected
  for weeks unless sensor health and update currency are actively monitored.
- **Applicability:** All enrolled corporate workstations and laptops.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit EDR fleet health dashboards verifying update currency (`<= 24h` signatures/cloud sync for
     online hosts) and total count of `Impaired` / `Degraded` / `Outdated Sensor` machines.
  2. Confirm automated ticketing/MDM healing runs flag or quarantine endpoints failing EDR health
     checks (`END-COMPLIANCE-005`).
- **Expected Result:** Online endpoints run current signatures/sensor versions (`> 98%` fleet SLA),
  and unhealthy/disconnected sensors trigger automated alerting and conditional-access remediation.
- **Evidence:** EDR sensor health compliance report and auto-remediation / compliance policy links.
- **Remediation:** Configure frequent HTTPS cloud/signature update intervals, deploy automated sensor
  repair scripts via MDM, and tie `Sensor Healthy` state into Conditional Access (`END-COMPLIANCE`).
- **References:** NIST SP 800-83 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/83/r1/final>; NIST SP
  800-53 Rev. 5, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-EDR-005 Host Network Containment & Live Forensic Triage Capability

- **Requirement:** Deployed EDR tooling must provide rapid SOC-triggered **host network containment**
  (`isolating compromised endpoints from all LAN/internet traffic except the EDR/SOC cloud control
  plane`) alongside authorized remote forensic triage (`collecting process trees, volatile artifacts,
  and quarantined payloads` per `IR-FORENSICS`) under RBAC + audit-logged analyst permissions.
- **Security Objective:** Empower SOC responders to halt active ransomware or lateral attacker C2
  within minutes regardless of whether the laptop sits in an office, home Wi-Fi, or overseas hotel.
- **Risk:** Waiting to locate a laptop physically or ask an employee to unplug Ethernet during an
  active intrusion lets malware spread across shared servers and encrypt network shares.
- **Applicability:** All corporate workstations and laptops under SOC monitoring.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify EDR console RBAC restricts `Isolate Host` and `Live Response` actions strictly to vetted
     SOC/IR roles with MFA (`IAM-PAM`) and immutable audit logging.
  2. Verify recent containment drill or live-triage records demonstrating an isolated test laptop
     drops SMB/SSH/outbound web connectivity while maintaining SOC live-triage reachability.
- **Expected Result:** Role-gated EDR host isolation and live-response tools function reliably off-
  and on-network and are exercised within SOC containment playbooks (`IR-CONTAINMENT`).
- **Evidence:** EDR RBAC policy export and test-host containment verification log.
- **Remediation:** Enable EDR network containment and live response capabilities, bind them to Tier-2/
  SOC RBAC roles with full session logging, and include host containment in IR tabletop drills.
- **References:** NIST SP 800-83 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/83/r1/final>; NIST SP
  800-61 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### END-EDR-006 Exclusion Governance, Scheduled Exception Review & False-Positive Controls

- **Requirement:** EDR/AV path, folder, and process exclusions must prohibit sweeping wildcards
  (`C:\*`, `/Users/*`, `/tmp/*`, `*.exe`), prohibit local users or standard admins from adding local
  exclusions (`DisableLocalConfig = true`), require security review + expiration dates for legitimate
  build/developer exclusions, and undergo quarterly security review to purge stale entries.
- **Security Objective:** Prevent attackers or poorly scoped IT tickets from creating unmonitored
  malware staging paths (`Downloads`, `Temp`, root folders) via broad AV exclusions.
- **Risk:** A single lazy exclusion on `C:\Users\` or `/tmp` allows any adversary dropping payloads
  there to execute undetected right alongside real-time EDR.
- **Applicability:** All EDR policy groups, including specialized engineering/build workstations.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Export 100% of active EDR/AV path, extension, and process exclusions across all policy groups
     and scan for broad user-writable paths (`/tmp`, `AppData`, `Downloads`, drive roots).
  2. Verify local exclusion merging is blocked via MDM/GPO and inspect quarterly exclusion review
     sign-offs confirming business justification for every remaining exclusion.
- **Expected Result:** Zero risky wildcard or user-writable exclusions exist, local exclusion overrides
  are blocked, and all scoped exclusions carry security approval and quarterly review dates.
- **Evidence:** Complete exported EDR exclusion table, local-merge block policy, and quarterly review
  sign-off record.
- **Remediation:** Remove overly broad exclusions immediately, lock local policy merge settings, scope
  developer build exclusions narrowly to dedicated verified directories (`Dev Drive` / signed tools),
  and enforce quarterly expiration reviews.
- **References:** NIST SP 800-83 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/83/r1/final>; NIST SP
  800-53 Rev. 5, CM-6, SI-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-EDR-001 | Enterprise Anti-Malware & Real-Time Behavioral EDR Coverage | Required | `NOT-TESTED` | | | | |
| END-EDR-002 | Ransomware Behavioral Protection, Attack Surface Reduction & Credential Theft Rules | Required | `NOT-TESTED` | | | | |
| END-EDR-003 | EDR Agent Tamper Protection & Uninstall Safeguards | Required | `NOT-TESTED` | | | | |
| END-EDR-004 | Automated Definition Currency & Agent Health SLA | Required | `NOT-TESTED` | | | | |
| END-EDR-005 | Host Network Containment & Live Forensic Triage Capability | Required | `NOT-TESTED` | | | | |
| END-EDR-006 | Exclusion Governance, Scheduled Exception Review & False-Positive Controls | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the EDR consoles, sensor fleets,
behavioral prevention policies, and exclusion lists actually in scope, and excluded assets.

## 7. References

- NIST SP 800-83 Rev. 1, *Guide to Malware Incident Prevention and Handling for Desktops and
  Laptops* (2013) — <https://csrc.nist.gov/pubs/sp/800/83/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3 (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
