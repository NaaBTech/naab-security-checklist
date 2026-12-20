# Endpoint Monitoring Checklist

## Metadata

- **Checklist ID:** END-MONITOR
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Quarterly
- **Applicable Environments:** Enterprise workstations, laptops, VDI endpoints, EDR/XDR telemetry
  pipelines, OS audit logs, and SOC SIEM correlation platforms
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Workstations are the primary initial-access beachhead in modern intrusions, yet default endpoint OS
logging omits command-line process arguments, PowerShell script blocks, persistence mechanism changes,
and off-network DNS/network connections. Without consistent endpoint telemetry reaching SIEM/XDR off
and on corporate networks—paired with credential-argument redaction and silent-sensor alerting—SOC
analysts cannot reconstruct patient-zero activity or hunt lateral movement.

This checklist specifies verifiable requirements for comprehensive endpoint OS/EDR audit policies,
out-of-band roaming telemetry shipping, host software/driver/extension asset telemetry, credential-
access and discovery detection rules, command-line secret sanitization, and clock-sync/silent-sensor
monitoring aligned with NIST SP 800-92 and Domain 13 logging standards.

## 2. Scope

**In scope**

- Endpoint OS and EDR audit policies covering processes, PowerShell, and persistence (`END-MONITOR-001`)
- Continuous TLS telemetry shipping across roaming off-VPN endpoints (`END-MONITOR-002`)
- Real-time software, kernel driver, browser extension, and peripheral inventory (`END-MONITOR-003`)
- Endpoint credential-access, discovery, and lateral-movement detection rules (`END-MONITOR-004`)
- Sensitive command-line secret and PII hygiene in endpoint log pipelines (`END-MONITOR-005`)
- Endpoint time synchronization and sensor heartbeat silent-failure alerting (`END-MONITOR-006`)

**Out of scope**

- Central SIEM storage architecture, retention tiers, and log signing — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) (`LOG-CENTRAL`, `LOG-RETENTION`)
- Active behavioral EDR malware blocking and tamper protection — see
  [Antivirus and EDR](antivirus-and-edr.md) (`END-EDR`)
- Server-specific Linux `auditd` and Windows AD Domain Controller logs — see
  [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Applies universally to every corporate workstation and laptop (`Windows`, `macOS`, `Linux`) enrolled
under enterprise SOC monitoring.

## 4. Prerequisites

- **Access required:** Read-only access to GPO/MDM OS audit policies, EDR/Sysmon/Endpoint Security/
  `auditd` collection schemas, SIEM endpoint log indices, detection rule catalogs, and log ingestion
  filters.
- **Permissions:** Security auditor read permissions across MDM audit profiles and SIEM/XDR detection
  consoles (`LOG-CENTRAL`).
- **Preparation:** Verify log volume quotas, retention alignments (`LOG-RETENTION`), and sensitive-data
  filtering locations (`edge collector vs. SIEM ingest`).
- **Authorisation:** Passive audit-policy review and read-only SIEM index queries require written scope
  approval from SOC and system owners.

### Verification safety

- Auditing OS event-log schemas, reviewing SIEM ingestion dashboards, and running read-only queries
  over past telemetry is passive and safe.
- Do not enable verbose debug-level file-read auditing on every directory across endpoints without
  volume testing, as excessive IOPS/event volume saturates local event logs and SIEM ingestion queues.

## 5. Security Checklist

### END-MONITOR-001 Comprehensive Endpoint Audit Policy (Process Creation, Auth, PowerShell & Persistence)

- **Requirement:** Endpoints must enable structured OS/EDR event logging covering **Process Creation
  with full command-line arguments** (`Windows Event 4688 + Include command line` / `Sysmon 1` /
  macOS Endpoint Security `ES_EVENT_TYPE_NOTIFY_EXEC` / Linux `auditd` `execve`), PowerShell Script
  Block Logging (`Event 4104`), local/network logon events (`4624`/`4625`/`4648`), privilege-use/
  group changes, and persistence creations (`Services 7045/4697`, `Scheduled Tasks 4698`, `LaunchDaemons`,
  `systemd` units, `WMI` subscriptions).
- **Security Objective:** Capture complete forensic process lineage (`parent -> child -> command line`)
  necessary for patient-zero reconstruction and threat hunting.
- **Risk:** Default OS logs lack command-line strings (`4688` disabled or stripped) and PowerShell
  script blocks, blinding SOC analysts to base64-encoded downloaders and LOLBin command flags.
- **Applicability:** 100% of corporate desktops and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM/GPO audit policies (`Audit Process Creation = Success` + `Include command line in
     process creation events = Enabled`, `PowerShell Script Block Logging = Enabled`, `Service/Task`
     auditing) alongside EDR/Sysmon/macOS ES/Linux `auditd` schemas.
  2. Query the SIEM/XDR store for sample Windows/macOS/Linux endpoint telemetry from the past 24 hours
     verifying parent process IDs, full command lines, user context, and file hashes appear cleanly.
- **Expected Result:** Process creation with command lines, PowerShell ScriptBlock logs, authentication
  events, and persistence changes are captured across all endpoint OS families.
- **Evidence:** MDM/GPO audit configs, `auditpol /get /category:*` sample, and SIEM telemetry sample.
- **Remediation:** Enable Process Creation Command-Line auditing, PowerShell 4104 ScriptBlock logging,
  and Task/Service auditing via MDM/GPO alongside EDR/Sysmon/ES sensor telemetry collection.
- **References:** NIST SP 800-92, *Guide to Computer Security Log Management* —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-MONITOR-002 Continuous Out-of-Band Telemetry Shipping Across Off-Network Roaming Endpoints

- **Requirement:** Endpoint security telemetry (`EDR events`, host firewall drops, compliance posture,
  and critical OS security logs) must stream over mutually authenticated TLS (`CRY-TLS`) directly to
  cloud-accessible SIEM/XDR collectors (`LOG-CENTRAL-001`) regardless of corporate VPN status,
  utilizing local disk ring-buffering during brief offline/flight periods with automatic backfill upon
  reconnection.
- **Security Objective:** Eliminate telemetry blackouts when remote laptops travel offline, operate
  off-VPN at home, or disconnect from corporate tunnels during an attack.
- **Risk:** Forwarding logs solely to internal on-premises Windows Event Collectors (`WEC`) leaves
  roaming remote laptops silent for weeks whenever users work primarily against cloud SaaS apps.
- **Applicability:** All enterprise workstations and roaming laptops (`END-LAPTOP`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit endpoint telemetry forwarder/EDR cloud connectivity confirming TLS ingestion endpoints sit
     outside corporate VPN boundaries (accessible over public HTTPS/TLS 1.2+) with valid cert
     verification.
  2. Query SIEM/XDR telemetry verifying an active roaming off-VPN laptop delivered fresh events within
     SLA (`< 15 minutes` while online) and test offline queue backfill after brief network loss.
- **Expected Result:** Endpoint telemetry ships reliably to SIEM/XDR both on-premises and off-VPN via
  TLS with local offline buffering and automatic backfill.
- **Evidence:** Cloud ingestion endpoint config, offline buffer settings, and off-VPN laptop telemetry
  query log.
- **Remediation:** Migrate endpoint telemetry shipping from internal-only WEC/syslog relays to
  internet-accessible authenticated cloud EDR/agent forwarders with local disk spooling.
- **References:** NIST SP 800-92 — <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-53 Rev.
  5, AU-4, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-MONITOR-003 Endpoint Software, Driver, Browser-Extension & Hardware Asset Inventory Telemetry

- **Requirement:** Endpoint monitoring agents (`EDR` / `MDM` / `osquery` / `Fleet`) must collect
  searchable, near-real-time telemetry covering installed applications/versions, kernel drivers/kexts/
  System Extensions, active browser extensions (`END-HARDEN-005`), local scheduled tasks/startup items,
  and USB/hardware descriptors so SOC and vulnerability teams can query fleet exposure rapidly.
- **Security Objective:** Answer "which endpoints have this vulnerable package, rogue Chrome extension,
  or malicious driver installed?" in minutes rather than days of manual ticket outreach.
- **Risk:** Without unified browser-extension and kernel-driver inventory telemetry, supply-chain
  compromises in popular developer packages or browser add-ons linger undetected across the fleet.
- **Applicability:** All corporate workstations (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect EDR/MDM/osquery inventory schemas confirming active continuous collection of installed
     apps, kernel drivers, browser extensions, and startup/autorun persistence items.
  2. Execute a live inventory query for a standard software package or browser extension ID confirming
     accurate fleet-wide results return within minutes.
- **Expected Result:** Live searchable telemetry inventories software packages, drivers, browser
  extensions, and persistence entries across 100% of enrolled endpoints.
- **Evidence:** Telemetry schema export and sample live fleet query output across software and browser
  extension tables.
- **Remediation:** Enable EDR/MDM software & browser-extension inventory modules (or deploy `osquery`/
  `Fleet`) feeding central asset/SOC consoles.
- **References:** NIST SP 800-53 Rev. 5, CM-8, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

### END-MONITOR-004 Credential-Access, Discovery & Lateral-Movement Detection Engineering

- **Requirement:** SOC detection engineering (`LOG-DETECTION`) must maintain, test, and tune
  endpoint behavioral detections targeting high-signal attacker behaviors—including credential access
  (`LSASS access`, SAM/NTDS dumps, Keychain/browser credential store access, `Kerberoasting`),
  automated AD/cloud discovery (`BloodHound`/`SharpHound`, unscheduled `whoami`/`nltest`/`net group`
  sweeps), LOLBin execution (`certutil`, `mshta`, `bitsadmin`), and lateral movement tools (`PsExec`,
  remote WMI/WinRM execution).
- **Security Objective:** Catch active hands-on-keyboard attacker reconnaissance and credential-theft
  stages early between initial access and domain escalation.
- **Risk:** Raw EDR/4688 telemetry sitting unqueried in a SIEM catches zero intrusions unless mapped,
  tested detections turn telemetry into triaged SOC alerts.
- **Applicability:** All endpoints reporting into central SOC SIEM/XDR monitoring.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the SOC endpoint detection rule catalog (`LOG-DETECTION-005`) verifying active coverage
     across credential access, host/AD discovery, LOLBin execution, persistence, and lateral execution.
  2. Verify recent automated purple-team or synthetic detection tests (`Atomic Red Team` in isolated
     staging) confirming rules alert cleanly within SLA with enriched host/user context.
- **Expected Result:** Documented, actively enabled endpoint detection rules cover core credential,
  discovery, LOLBin, and lateral techniques with recent staging verification evidence.
- **Evidence:** Endpoint detection rule coverage matrix (`ATT&CK` mapped) and staging validation logs.
- **Remediation:** Deploy vetted Sigma/XDR detections across missing credential/LOLBin/lateral
  categories, tune baseline noise, and verify rules quarterly via purple-team tests.
- **References:** NIST SP 800-61 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP
  800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-MONITOR-005 Sensitive Command-Line & PII Hygiene in Endpoint Telemetry

- **Requirement:** Endpoint log-collection pipelines must guard against inadvertently hoarding raw
  secrets or sensitive user PII inside central SIEM command-line indices (`DPB-SENSITIVE-007`) by
  applying ingest redaction/masking filters for known CLI secret flags (`--password=`, `--token`,
  `Authorization: Bearer`, `AWS_SECRET`), banning raw user keystroke/clipboard logging outside explicit
  authorized forensics (`IR-FORENSICS`), and restricting SIEM raw-telemetry queries via RBAC (`LOG-ACCESS`).
- **Security Objective:** Prevent endpoint audit pipelines from turning central SIEM indices into a
  plaintext repository of developer API tokens, user passwords, or customer PII.
- **Risk:** Full `4688`/`execve` command-line capture routinely records developer `curl -H "Bearer ..."`
  or DB password flags; unrestricted SOC/IT read access exposes production secrets across teams.
- **Applicability:** Endpoint SIEM/XDR ingestion pipelines and SOC query portals.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect collector/SIEM transform pipelines confirming regex/token redaction masks secret CLI flag
     values prior to broad index retention (`preserving process name while scrubbing secret tokens`),
     and confirm zero indiscriminate user keystroke/screenshot capture runs in normal baselines.
  2. Audit SIEM endpoint-log RBAC (`LOG-ACCESS`) verifying least-privilege access scoped solely to
     authorized SOC/IR personnel with query audit logging.
- **Expected Result:** Ingest pipelines scrub common CLI secret patterns, invasive content capture is
  absent, and raw endpoint telemetry indices enforce audited SOC-only RBAC.
- **Evidence:** SIEM ingest redaction pipeline configs, privacy audit sign-off, and SIEM index ACLs.
- **Remediation:** Add log-ingest regex masking rules for known secret arguments (`Authorization`,
  `password`, `token`, `key=`) and tighten SIEM endpoint-index RBAC (`DPB-SENSITIVE-007`).
- **References:** NIST SP 800-92 — <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-53 Rev.
  5, AU-9, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-MONITOR-006 Endpoint Time Synchronization & Sensor Silent-Failure Alerting

- **Requirement:** Endpoints must maintain synchronized UTC-aligned OS clocks via authenticated NTP/
  vendor time services (`LOG-TIME`, `SRV-TIME`) so log correlation across cloud/IAM/EDR stays accurate,
  and monitoring pipelines must trigger operational alerts whenever an active endpoint's telemetry
  sensor goes silent unexpectedly (`no heartbeat while network-active` / `event-log service stopped`).
- **Security Objective:** Preserve forensic timeline integrity across endpoints and catch attacker
  attempts to blind event logging (`Event 1102` log clear or muted forwarders).
- **Risk:** Clock skew breaks authentication-to-process correlation during incident investigations, and
  attackers disabling `wevtutil cl Security` or firewalling the forwarder remain hidden without dead-
  man heartbeat alerts.
- **Applicability:** 100% of managed endpoints reporting to SIEM/XDR.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify NTP/time-sync status on endpoints (`w32tm /query /status`, `chronyc`, macOS `timed`) and
     confirm SIEM monitors `Event 1102`/`104` (Windows log clear) and `auditd` service-stop events.
  2. Audit sensor-silence alerting verifying alerts fire when active MDM-online devices cease sending
     EDR/SIEM telemetry for `> 24 hours`.
- **Expected Result:** Endpoint clocks stay synchronized within policy drift, log-clearing events trigger
  high-priority SOC alerts, and silent sensors alert operations promptly.
- **Evidence:** Sample endpoint NTP sync check, Event `1102`/`104` alert rules, and silent-sensor
  heartbeat alert configs.
- **Remediation:** Enable standard authenticated NTP/MDM time sync across endpoints, create SIEM
  alerts for Windows Event `1102`/log-service stops, and alert on MDM-online-but-EDR-silent drift.
- **References:** NIST SP 800-92 — <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-53 Rev.
  5, AU-5, AU-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-MONITOR-001 | Comprehensive Endpoint Audit Policy (Process Creation, Auth, PowerShell & Persistence) | Required | `NOT-TESTED` | | | | |
| END-MONITOR-002 | Continuous Out-of-Band Telemetry Shipping Across Off-Network Roaming Endpoints | Required | `NOT-TESTED` | | | | |
| END-MONITOR-003 | Endpoint Software, Driver, Browser-Extension & Hardware Asset Inventory Telemetry | Required | `NOT-TESTED` | | | | |
| END-MONITOR-004 | Credential-Access, Discovery & Lateral-Movement Detection Engineering | Required | `NOT-TESTED` | | | | |
| END-MONITOR-005 | Sensitive Command-Line & PII Hygiene in Endpoint Telemetry | Recommended | `NOT-TESTED` | | | | |
| END-MONITOR-006 | Endpoint Time Synchronization & Sensor Silent-Failure Alerting | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the endpoint OS audit schemas,
cloud ingestion collectors, ATT&CK detection rules, and log sanitization filters actually in scope.

## 7. References

- NIST SP 800-92, *Guide to Computer Security Log Management* (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3 (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- CIS Critical Security Controls v8.1 (identifier alignment only) —
  <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
