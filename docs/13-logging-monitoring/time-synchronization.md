# Time Synchronization Checklist

## Metadata

- **Checklist ID:** LOG-TIME
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise servers, network devices, identity providers, containers, cloud VMs, and SIEM collectors
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A security record whose clock is inaccurate cannot support cross-system correlation, cannot establish an authoritative forensic
sequence, and
may be challenged or excluded in legal and regulatory proceedings. Time synchronization is therefore a foundational logging security control
rather than purely an operational utility: attackers and misconfigurations alike can disrupt authentication tickets, certificate checks, and
timeline reconstruction when system clocks drift or synchronize against unauthenticated sources.

This checklist specifies controls for authoritative redundant time hierarchies, authenticated time synchronization via Network Time Security
(NTS), UTC timestamp standardization, clock drift alerting, time daemon hardening, and dual event/ingestion timestamp recording. It aligns
with NIST SP 800-53 Rev. 5 AU-8, OWASP ASVS v5.0.0 V16.2.2, IETF RFC 5905 (NTPv4), IETF RFC 8915 (NTS), and NIST SP 800-92.

## 2. Scope

**In scope**

- Authoritative Stratum Time Source Hierarchy and Redundancy (`LOG-TIME-001`)
- Authenticated Time Synchronization via Network Time Security (`LOG-TIME-002`)
- UTC Timestamp Standardization Across All Log Producers (`LOG-TIME-003`)
- Clock Drift Thresholds and Synchronization Failure Alerting (`LOG-TIME-004`)
- Time Daemon Configuration Hardening and Rogue Peer Blocking (`LOG-TIME-005`)
- Ingestion vs Event Generation Timestamp Dual Recording (`LOG-TIME-006`)

**Out of scope**

- Network firewall segmentation rules for infrastructure management subnets (see [02 · Network Security](../02-network-security/index.md)).
- Host OS service hardening beyond time-daemon synchronization controls (see [03 · Server & OS
  Security](../03-server-os-security/index.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All servers, virtual machines, container hosts, network appliances, domain controllers, identity providers, and SIEM collectors.
- All applications and log forwarders emitting timestamps into centralized logging infrastructure.
- High-assurance and internet-exposed systems traversing untrusted networks where NTP spoofing or MITM clock shifting is a realistic threat.

## 4. Prerequisites

- **Access required:** Read-only access to `chrony.conf` / `ntpd` / `systemd-timesyncd` / `w32tm` configurations, network firewall NTP
  policies, SIEM timestamp samples, and host clock-drift telemetry.
- **Permissions:** Read-only host configuration and monitoring dashboard permissions.
- **Preparation:** Identify internal Stratum 1/2 time servers, cloud hypervisor time sources (e.g., AWS Time Sync, Azure VMICTimeSync), and
  external reference peers.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting time daemon status (`chronyc tracking`, `ntpq -p`, `w32tm /query`), configuration files, and SIEM timestamps is completely
  passive and safe in production.
- Forced time stepping or simulated rogue NTP injection tests MUST NOT be run on production hosts because sudden clock jumps break Kerberos,
  TLS, and database transactions; run active stepping tests only in isolated lab environments.

## 5. Security Checklist

### LOG-TIME-001 Authoritative Stratum Time Source Hierarchy and Redundancy

- **Requirement:** All in-scope hosts, network devices, and collectors MUST synchronize clocks continuously against a documented
  hierarchy of
  at least three (or four for Byzantine quorum tolerance) redundant authoritative internal Stratum 1/2 NTP servers or verified cloud
  link-local time services rather than arbitrary unvetted public pools.
- **Security Objective:** Ensure uniform, fault-tolerant reference time across the entire estate even if an upstream reference source fails.
- **Risk:** Relying on a single NTP server or arbitrary external hosts leaves infrastructure vulnerable to clock drift during server outages
  and inconsistent time references across network segments.
- **Applicability:** All production servers, network devices, identity infrastructure, and SIEM collectors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `chrony.conf`, `ntp.conf`, Windows `w32tm`, or network appliance NTP settings across representative host classes.
  2. Verify at least three independent authoritative upstream sources (or verified cloud link-local/PTP hardware time sources) are active
     and reachable.

     ```bash
     chronyc sources -v
     ```

  3. Confirm internal Stratum 1/2 servers peer with diverse, independent Stratum 0/1 references (GPS/GNSS, PTP, or vetted NTS peers).
- **Expected Result:** Hosts synchronize consistently with >= 3 authoritative redundant sources (or verified cloud hardware time
  service) with
  active quorum selection.
- **Evidence:** Time daemon source configuration excerpts and `chronyc sources` / `ntpq -p` / `w32tm` status outputs.
- **Remediation:** Deploy redundant internal Stratum 2 NTP relays across fault domains, configure all endpoints to use the approved internal
  hierarchy or cloud hardware clock, and remove ad-hoc public pools.
- **References:** IETF RFC 5905, Section 3 — <https://www.rfc-editor.org/info/rfc5905>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.4 — <https://www.cisecurity.org/controls>

### LOG-TIME-002 Authenticated Time Synchronization via Network Time Security

- **Requirement:** Time synchronization traversing untrusted or wide-area networks MUST authenticate time packets using Network Time
  Security
  (NTS, RFC 8915) or symmetric cryptographic NTP authentication (or remain confined to authenticated cloud link-local/VPC hardware time
  interfaces), prohibiting unauthenticated plain NTP over the public internet.
- **Security Objective:** Prevent on-path attackers from spoofing NTP responses to shift system clocks, forge log timelines, or expire TLS
  and Kerberos tokens prematurely.
- **Risk:** Unauthenticated UDP/123 NTP is trivially spoofable by network attackers to shift host clocks backward or forward, breaking
  forensic timelines, invalidating short-lived tokens, or resurrecting expired certificates.
- **Applicability:** External Stratum 1/2 time relays, internet-connected endpoints, and any NTP traffic crossing untrusted network
  segments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect external-facing Stratum 1/2 server configs and remote endpoint configs for `nts` directives (RFC 8915) or symmetric key IDs.
  2. Verify NTS-KE (`4460/tcp`) handshake and authenticated NTP packet counters via `chronyc authdata`.

     ```bash
     chronyc -n authdata
     ```

  3. Confirm no production internal host queries unauthenticated external `pool.ntp.org` servers directly over UDP/123.
- **Expected Result:** External and untrusted-path time synchronization uses verified NTS (RFC 8915) or cryptographic keys with zero
  unauthenticated public NTP peers.
- **Evidence:** `chrony.conf` / `ntp.conf` authentication settings and `chronyc authdata` output confirming active NTS associations.
- **Remediation:** Enable NTS (`nts` in `chrony`) on upstream Stratum 1/2 servers using trusted NTS authorities, or enforce cloud link-local
  hardware time services inside isolated cloud VPCs.
- **References:** IETF RFC 8915, Section 4 — <https://www.rfc-editor.org/info/rfc8915>;
  IETF RFC 5905, Section 7 — <https://www.rfc-editor.org/info/rfc5905>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-8, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-TIME-003 UTC Timestamp Standardization Across All Log Producers

- **Requirement:** All operating systems, applications, containers, network appliances, and SIEM indices MUST emit and store security log
  timestamps in Coordinated Universal Time (UTC) formatted per ISO 8601 / RFC 5424 (or with an explicit numeric timezone offset where UTC
  conversion happens at ingestion) and without daylight-saving ambiguity.
- **Security Objective:** Eliminate timezone translation errors and daylight-saving-time duplicate or missing hours in forensic timelines.
- **Risk:** Local-timezone timestamps without offsets—especially across multi-region clouds or DST transitions—scramble chronological event
  ordering during incident reconstruction.
- **Applicability:** All security log producers, syslog emitters, applications, and SIEM normalization pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Sample security log records across OS, application, container, and network appliance sources in the SIEM.
  2. Verify event timestamps end in `Z` / `+00:00` (UTC) or include explicit numeric offsets normalized deterministically to UTC in
     `@timestamp`.
  3. Confirm host OS hardware/system clocks (`timedatectl`) are configured to `UTC`.
- **Expected Result:** All sampled log events record UTC timestamps (or explicit offsets normalized to UTC) with zero ambiguous local-time
  strings.
- **Evidence:** Sample log records from heterogeneous sources and `timedatectl` status confirming UTC configuration.
- **Remediation:** Configure host OS timezones and application loggers to emit ISO 8601 UTC timestamps (`YYYY-MM-DDTHH:MM:SS.sssZ`), and add
  strict timezone normalization rules at collector ingestion for legacy appliances.
- **References:** OWASP ASVS v5.0.0, V16.2.2 — <https://asvs.owasp.org/>;
  IETF RFC 5424, Section 6.2.3 — <https://www.rfc-editor.org/info/rfc5424>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-TIME-004 Clock Drift Thresholds and Synchronization Failure Alerting

- **Requirement:** Infrastructure monitoring MUST measure clock offset across managed hosts and time servers continuously, alerting
  operations whenever any system's clock drifts beyond policy thresholds (e.g., > 500 ms for servers/collectors, > 100 ms for Stratum
  relays) or when time synchronization fails for more than one polling interval.
- **Security Objective:** Detect stalled time daemons, VM clock skew after live migration, and rogue NTP spoofing before correlation
  degrades.
- **Risk:** Silent daemon crashes or VM clock drift gradually desynchronize timestamps by minutes or hours, breaking correlation rules and
  invalidating Kerberos/JWT authentication.
- **Applicability:** All production hosts, hypervisors, domain controllers, and SIEM nodes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect infrastructure monitoring metrics (`node_timex_offset_seconds`, `chronyc tracking`, Windows W32Time health) and associated
     alert
     rules.
  2. Verify active alerts trigger when offset exceeds policy limits or synchronization status reports unsynchronized (`Leap status: Not
     synchronised`).
  3. Query current clock offset distribution across production hosts to confirm compliance within policy bounds.
- **Expected Result:** Continuous drift metrics and automated alerts cover production hosts, and all sampled systems show offset within
  approved tolerances.
- **Evidence:** Time-drift alert definitions and current fleet clock-offset telemetry summary.
- **Remediation:** Enable host exporter `timex` / `chrony` metrics collection, configure drift and sync-loss alerts, and investigate any
  drifting hosts or hypervisors.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-8, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-TIME-005 Time Daemon Configuration Hardening and Rogue Peer Blocking

- **Requirement:** NTP/chrony daemons MUST restrict client and control queries (`cmdallow`/`restrict nomodify notrap nopeer noquery`),
  disable deprecated mode 6/7 amplification commands (`monlist`), enforce slewing vs. bounded stepping policies, and block unauthorized
  outbound UDP/123 traffic at perimeter firewalls.
- **Security Objective:** Prevent attackers from manipulating local time daemons, launching NTP amplification DDoS attacks, or querying
  rogue
  external time sources.
- **Risk:** Unhardened NTP daemons can be abused for reflection DDoS or remotely queried/modified via unauthenticated control commands,
  while
  unrestricted outbound UDP/123 lets compromised hosts sync to attacker-controlled NTP servers.
- **Applicability:** All internal Stratum 1/2 NTP servers, endpoint time daemons, and perimeter/VPC egress firewalls.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `chrony.conf` or `ntp.conf` on internal Stratum servers and endpoints for `deny all` / `restrict default ... nopeer noquery
     notrap nomodify` and `disable monitor`.
  2. Inspect network firewall rules to confirm outbound UDP/123 is permitted solely from authorized Stratum 1/2 servers (not arbitrary
     workloads).
  3. Verify `chronyc` control port (`323/udp`) binds strictly to localhost (`127.0.0.1` / `::1`).
- **Expected Result:** Time daemons disable amplification/control queries from untrusted hosts, bind management to loopback, and firewalls
  block unauthorized outbound UDP/123.
- **Evidence:** Time daemon configuration excerpts, socket listener output, and egress firewall rule listing.
- **Remediation:** Harden `chrony.conf`/`ntp.conf` access directives, restrict `cmdport` to loopback, and block unauthorized workload
  egress on
  UDP/123.
- **References:** IETF RFC 5905, Section 15 — <https://www.rfc-editor.org/info/rfc5905>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, CM-7, SC-7, AU-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-TIME-006 Ingestion vs Event Generation Timestamp Dual Recording

- **Requirement:** Centralized logging pipelines MUST preserve the original event-generation timestamp (`@timestamp` / `event.created`)
  emitted by the producer alongside a separate trusted collector-assigned ingestion timestamp (`event.ingested`) so clock skew, buffered
  replay, or backdated forged timestamps can be detected during forensic analysis.
- **Security Objective:** Provide an independent trusted time anchor on the central collector even if a compromised producer alters its
  local
  clock.
- **Risk:** Overwriting producer timestamps destroys exact event order for buffered logs, while keeping only producer timestamps lets an
  attacker with local root access backdate or future-date forged logs undetected.
- **Applicability:** All central log collectors, SIEM ingestion pipelines, and forensic log archives.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM ingest pipeline definitions to confirm both source event timestamp and collector ingestion timestamp fields are populated
     independently.
  2. Query 50 recent events across different log sources and inspect the delta between `event.created` / `@timestamp` and `event.ingested`.
  3. Confirm monitoring alerts on anomalous negative deltas (events claiming to originate in the future relative to collector UTC time).
- **Expected Result:** Both producer generation timestamps and trusted collector ingestion timestamps are preserved on every indexed record,
  and future-dated anomalies trigger alerts.
- **Evidence:** Ingestion pipeline processor snippet and sampled SIEM records displaying both timestamp fields.
- **Remediation:** Add an ingestion timestamp processor at the central collector tier (`set event.ingested = now()`), preserve the
  producer's
  UTC timestamp separately, and alert on negative clock deltas.
- **References:** NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-8, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-TIME-001 | Authoritative Stratum Time Source Hierarchy and Redundancy | Required | `NOT-TESTED` | | | | |
| LOG-TIME-002 | Authenticated Time Synchronization via Network Time Security | Recommended | `NOT-TESTED` | | | | |
| LOG-TIME-003 | UTC Timestamp Standardization Across All Log Producers | Required | `NOT-TESTED` | | | | |
| LOG-TIME-004 | Clock Drift Thresholds and Synchronization Failure Alerting | Required | `NOT-TESTED` | | | | |
| LOG-TIME-005 | Time Daemon Configuration Hardening and Rogue Peer Blocking | Recommended | `NOT-TESTED` | | | | |
| LOG-TIME-006 | Ingestion vs Event Generation Timestamp Dual Recording | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 5905, Network Time Protocol Version 4: Protocol and Algorithms Specification (2010) —
  <https://www.rfc-editor.org/info/rfc5905> — IETF-TRUST-LEGAL
- IETF RFC 8915, Network Time Security for the Network Time Protocol (2020) —
  <https://www.rfc-editor.org/info/rfc8915> — IETF-TRUST-LEGAL
- IETF RFC 5424, The Syslog Protocol (2009) — <https://www.rfc-editor.org/info/rfc5424> — IETF-TRUST-LEGAL
- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-8, AU-9, CM-7, SC-7, SC-8, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
