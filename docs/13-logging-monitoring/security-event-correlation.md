# Security Event Correlation Checklist

## Metadata

- **Checklist ID:** LOG-CORRELATION
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SIEM correlation engines, stream analytics pipelines, and multi-source threat detection platforms
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Isolated single-event alerts frequently look benign or produce unmanageable noise, whereas real intrusions unfold as connected sequences
across identity providers, endpoints, networks, and cloud control planes. Security event correlation links disparate telemetry streams into
high-confidence detections of multi-stage compromises, lateral movement, and behavioral deviations that no individual log source could prove
alone.

This checklist defines verifiable controls for cross-source identity/network correlation, multi-stage kill-chain rules, behavioral baseline
anomalies, distributed lateral movement correlation, stateful threshold tuning, and correlation engine lookback validation. It aligns with
NIST CSF 2.0 DE.AE, NIST SP 800-61 Rev. 3, NIST SP 800-53 Rev. 5 AU-6 and SI-4, and OWASP ASVS v5.0.0 V16.2.4.

## 2. Scope

**In scope**

- Cross-Source Identity and Network Session Correlation (`LOG-CORRELATION-001`)
- Multi-Stage Attack Sequence and Kill-Chain Rules (`LOG-CORRELATION-002`)
- Threat Behavioral Anomaly and Baseline Deviation Rules (`LOG-CORRELATION-003`)
- Distributed Lateral Movement and Privilege Escalation Correlation (`LOG-CORRELATION-004`)
- Watchlist Matching and Stateful Threshold Window Tuning (`LOG-CORRELATION-005`)
- Correlation Engine Memory Bounds and Lookback Validation (`LOG-CORRELATION-006`)

**Out of scope**

- Clock alignment required for cross-source event ordering (see [Time Synchronization](time-synchronization.md)).
- Detection rule repository governance, synthetic testing, and rollout gates (see [Detection Engineering](detection-engineering.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All SIEM correlation engines, streaming analytics tools (Flink, Spark, Sigma/EQL/KQL/SPL engines), and XDR correlation layers.
- All organizations ingesting multiple security telemetry planes (identity, endpoint, network, and cloud control plane).

## 4. Prerequisites

- **Access required:** Read-only access to SIEM correlation rule definitions, entity-resolution lookup tables, stateful window configs,
  and correlation engine execution metrics.
- **Permissions:** Security engineering / SIEM read-only auditor role.
- **Preparation:** Obtain the list of canonical join keys (`user.id`, `host.id`, `source.ip`, `session.id`, `trace.id`) and active
  correlation rule catalog.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Reviewing correlation rules, join-key mappings, entity tables, and engine state metrics is passive and safe in production.
- Synthetic multi-stage attack correlation tests MUST run against staging pipelines or isolated synthetic test indices without polluting
  live production SOC queues.

## 5. Security Checklist

### LOG-CORRELATION-001 Cross-Source Identity and Network Session Correlation

- **Requirement:** Correlation pipelines MUST link events across identity, endpoint, proxy/DNS, and cloud telemetry using normalized
  join keys (canonical user ID, host ID, DHCP/VPN IP-to-user session lease, and distributed trace IDs) so multi-source actions resolve to a
  single actor and host.
- **Security Objective:** Enable accurate end-to-end investigation and cross-domain alerting despite dynamic IP addresses and federated
  logins.
- **Risk:** Without reliable IP-to-identity and host-to-account join keys, dynamic VPN/DHCP addresses prevent linking malicious network
  flows
  back to the originating authenticated user.
- **Applicability:** All SIEM workspaces correlating network, endpoint, application, and identity logs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM entity-resolution lookup tables and ingest enrichment jobs mapping VPN/DHCP/NAT IP leases and cloud session IDs to
     canonical `user.id` and `host.id` attributes.
  2. Run a cross-source join query in the SIEM linking an authentication event to subsequent proxy/firewall and endpoint activity.
  3. Verify join key coverage across primary identity and network sources exceeds documented completeness targets.
- **Expected Result:** Cross-source correlation reliably joins identity, endpoint, and network logs onto canonical user and host entities.
- **Evidence:** Entity-resolution pipeline config and sample cross-source correlated query output.
- **Remediation:** Normalize identity and host identifiers across parsers, ingest DHCP/VPN/NAT lease events, and maintain real-time
  session-to-identity lookup tables.
- **References:** OWASP ASVS v5.0.0, V16.2.4 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST CSF 2.0, DE.AE-02 — <https://www.nist.gov/cyberframework>

### LOG-CORRELATION-002 Multi-Stage Attack Sequence and Kill-Chain Rules

- **Requirement:** The SIEM MUST maintain stateful sequence correlation rules that detect ordered multi-step attack patterns across distinct
  telemetry planes (such as phishing click followed by anomalous MFA push, impossible travel followed by mailbox rule creation, or web
  exploit
  followed by outbound shell).
- **Security Objective:** Surface active multi-stage intrusions with high confidence even when individual steps produce low-severity
  signals.
- **Risk:** Relying solely on stateless single-event thresholds misses chained compromises where each isolated action appears plausible
  on its
  own.
- **Applicability:** All SIEM correlation platforms supporting sequence/EQL/join rules across identity, endpoint, and network sources.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect the SIEM correlation catalog for stateful multi-stage sequence rules spanning at least identity-to-cloud and
     endpoint-to-network
     chains.
  2. Verify sequence rules specify ordered event steps, correlation join keys, and realistic inter-step time windows.
  3. Replay a synthetic two-stage event sequence in staging and confirm the sequence rule emits a consolidated high-confidence alert.
- **Expected Result:** Ordered multi-stage correlation rules exist across key attack chains and fire reliably on synthetic sequence tests.
- **Evidence:** Stateful sequence rule definitions and staging synthetic sequence alert output.
- **Remediation:** Implement sequence correlation rules (EQL/SPL/KQL joins) covering common multi-stage intrusion chains and validate each
  rule with synthetic test sequences.
- **References:** NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST CSF 2.0, DE.AE-02, DE.AE-03 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-CORRELATION-003 Threat Behavioral Anomaly and Baseline Deviation Rules

- **Requirement:** Security monitoring MUST incorporate behavioral baseline correlation rules that detect statistically anomalous deviations
  from historical entity norms—such as unusual service account login hours, first-time ASN/country access, sudden archive-staging volumes,
  or abnormal process parent-child spawns.
- **Security Objective:** Detect compromised valid credentials and novel attack techniques that do not match static signatures.
- **Risk:** Attackers operating with valid stolen credentials and built-in administrative tools trigger zero static malware signatures
  unless
  behavioral deviations are correlated against entity baselines.
- **Applicability:** All enterprise identity, endpoint, and cloud data-plane monitoring environments.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review behavioral and UEBA/baseline rule definitions in the SIEM (e.g., new-entity baselines, rare process/parent pairs, volumetric
     data-access spikes).
  2. Verify baseline lookback periods (at least 14–30 days) exclude known maintenance windows or compromised historical intervals.
  3. Confirm behavioral anomalies feed risk-scoring accumulators or high-context correlation alerts rather than raw uncontextualized pages.
- **Expected Result:** Behavioral baseline rules monitor identity, process, and volume deviations using vetted historical windows and
  risk-aggregated alerting.
- **Evidence:** Behavioral rule definitions, baseline window configurations, and sample risk-scoring correlation output.
- **Remediation:** Deploy entity-behavioral baseline rules (rare parent-child processes, anomalous authentication geos/ASNs,
  off-baseline egress
  volumes) and aggregate weak signals into risk-based alerts.
- **References:** NIST CSF 2.0, DE.AE-03, DE.AE-04 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-CORRELATION-004 Distributed Lateral Movement and Privilege Escalation Correlation

- **Requirement:** Correlation rules MUST track cross-host authentication fan-out, remote execution protocols (SMB, WinRM, WMI, SSH, RDP,
  Kubernetes `exec`), and subsequent privilege-escalation events across multiple endpoints within sliding time windows.
- **Security Objective:** Detect internal reconnaissance, pass-the-hash/ticket movement, and multi-host ransomware staging early.
- **Risk:** Single-host authentication logs cannot distinguish normal administrative activity from rapid automated lateral scanning across
  dozens of servers.
- **Applicability:** All corporate networks, server fleets, Active Directory/IdP estates, and container orchestration clusters.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SIEM correlation rules detecting distinct-destination authentication fan-out (`dc(destination.host) >= N`), anomalous RDP/SSH
     pivots, and remote service creation followed by privilege elevation.
  2. Verify administrative jump hosts and vulnerability scanners are explicitly profiled or excluded via verified service identities rather
     than broad IP exemptions.
  3. Review recent test or tabletop validation confirming lateral-movement rules correlate events across at least three target hosts.
- **Expected Result:** Lateral-movement correlation rules aggregate cross-host pivots accurately with narrowly scoped scanner/bastion
  profiles.
- **Evidence:** Lateral-movement rule logic, authorized scanner profile list, and validation test results.
- **Remediation:** Author cross-host distinct-target correlation rules over SMB/WinRM/SSH/RDP/K8s-exec telemetry and maintain an audited
  allowlist of authorized admin jump hosts.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, DE.CM, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### LOG-CORRELATION-005 Watchlist Matching and Stateful Threshold Window Tuning

- **Requirement:** Correlation rules utilizing dynamic watchlists (privileged accounts, terminated employees, honey-tokens, critical assets)
  and sliding threshold windows MUST refresh watchlists on an automated schedule and periodically calibrate thresholds against observed
  baseline distributions.
- **Security Objective:** Maintain correlation precision as organizational rosters, assets, and traffic patterns evolve.
- **Risk:** Stale HR/privileged watchlists or uncalibrated static thresholds either miss recently escalated accounts or trigger constant
  false alerts after normal traffic growth.
- **Applicability:** All SIEM environments operating dynamic watchlists, risk-entity tables, or threshold-based correlation rules.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect automation jobs populating SIEM watchlists (privileged users, leavers, high-value servers, honey-accounts) for sync frequency
     (<= 24 hours) and error alerting.
  2. Query watchlist last-updated timestamps to confirm no list is stale.
  3. Review threshold calibration records showing periodic tuning of sliding window counts against production traffic baselines.
- **Expected Result:** Watchlists synchronize automatically within 24 hours with sync-failure alerts, and threshold windows undergo periodic
  empirical calibration.
- **Evidence:** Watchlist sync job status logs, last-updated timestamps, and threshold tuning review records.
- **Remediation:** Automate daily/hourly watchlist syncs from IdP, HRIS, and CMDB APIs, alert on empty or failed syncs, and schedule
  quarterly threshold calibration reviews.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.AE-02 — <https://www.nist.gov/cyberframework>

### LOG-CORRELATION-006 Correlation Engine Memory Bounds and Lookback Validation

- **Requirement:** Stateful correlation engines MUST account for ingestion lag via explicit lookback overlap windows (e.g., querying
  `now-15m`
  every `5m` or event-time watermarks) and enforce bounded state-table memory limits so late-arriving logs or high-cardinality bursts do not
  cause missed correlations or OOM crashes.
- **Security Objective:** Ensure deterministic correlation accuracy despite network buffering delays, cloud audit lag, and burst traffic.
- **Risk:** Cloud audit logs (frequently delayed 5–15 minutes) miss fixed 5-minute processing-time windows unless lookback overlaps or
  event-time watermarks are configured; unbounded state tables crash the correlation engine during floods.
- **Applicability:** All scheduled SIEM correlation queries and streaming stateful detection engines.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Measure typical ingestion latency (`@timestamp` vs. `event.ingested`) across cloud, SaaS, and endpoint sources.

     ```bash
     curl -s -X GET "https://siem.example.internal/api/v1/sources/latency-p95" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

  2. Compare each scheduled correlation rule's lookback window and interval against the p95 ingestion lag of its source tables.
  3. Inspect correlation engine state-store memory limits, TTL eviction policies, and OOM/dropped-state error logs over the last 30 days.
- **Expected Result:** Rule lookback windows exceed p95 source ingestion lag with deduplication overlap, and correlation state memory
  remains
  bounded with zero OOM evictions.
- **Evidence:** Source ingestion-lag report, rule schedule/lookback audit, and 30-day correlation engine resource logs.
- **Remediation:** Extend rule lookback windows beyond p95 ingestion lag (or switch scheduled queries to filter on ingestion time with
  event-time correlation), and set strict state TTLs and memory caps.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-4, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-CORRELATION-001 | Cross-Source Identity and Network Session Correlation | Required | `NOT-TESTED` | | | | |
| LOG-CORRELATION-002 | Multi-Stage Attack Sequence and Kill-Chain Rules | Required | `NOT-TESTED` | | | | |
| LOG-CORRELATION-003 | Threat Behavioral Anomaly and Baseline Deviation Rules | Recommended | `NOT-TESTED` | | | | |
| LOG-CORRELATION-004 | Distributed Lateral Movement and Privilege Escalation Correlation | Required | `NOT-TESTED` | | | | |
| LOG-CORRELATION-005 | Watchlist Matching and Stateful Threshold Window Tuning | Recommended | `NOT-TESTED` | | | | |
| LOG-CORRELATION-006 | Correlation Engine Memory Bounds and Lookback Validation | Recommended | `NOT-TESTED` | | | | |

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

- NIST Cybersecurity Framework (CSF) 2.0, DE.AE — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-4, AU-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
