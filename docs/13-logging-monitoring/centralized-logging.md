# Centralized Logging Checklist

## Metadata

- **Checklist ID:** LOG-CENTRAL
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise servers, Kubernetes clusters, cloud workloads, network appliances, and log collection pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Logs stored solely on the host or application instance that generated them can be altered, deleted, or destroyed by an attacker immediately
after host compromise, and cannot be correlated across distributed infrastructure. Centralizing security telemetry to a logically separate,
hardened aggregation tier ensures evidence survives endpoint compromise and supports real-time analysis.

This checklist specifies controls for out-of-band log aggregation architecture, encrypted and mutually authenticated log transport,
destination
alignment with inventory, disk-backed outage spooling, ingestion normalization, and collector drop monitoring. It aligns with OWASP ASVS
v5.0.0
V16.4.3 and V16.2.3, IETF RFC 5424 and RFC 5425, NIST SP 800-92, and NIST SP 800-53 Rev. 5 AU-4 and AU-9.

## 2. Scope

**In scope**

- Out-of-Band Central Log Aggregation Architecture (`LOG-CENTRAL-001`)
- Encrypted and Authenticated Log Transport Channels (`LOG-CENTRAL-002`)
- Authorized Log Destination Enforcement and Inventory Alignment (`LOG-CENTRAL-003`)
- Agent Buffering and Network Outage Spool Resilience (`LOG-CENTRAL-004`)
- Collector Ingestion Pipeline Parsing and Normalization (`LOG-CENTRAL-005`)
- Telemetry Ingestion Drop and Collector Health Monitoring (`LOG-CENTRAL-006`)

**Out of scope**

- Cryptographic log chaining and write-once storage controls (see [Log Integrity](log-integrity.md)).
- SIEM cluster redundancy, index governance, and correlation rules (see [SIEM Configuration](siem-configuration.md) and
  [Security Event Correlation](security-event-correlation.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All production hosts, containers, serverless workloads, network appliances, and cloud services forwarding logs to central collectors.
- All log forwarders (`rsyslog`, `syslog-ng`, Fluent Bit, Vector, OpenTelemetry Collector, cloud log routers) and aggregator tiers.
- High-availability or bandwidth-constrained environments where transient network interruptions must not discard security records.

## 4. Prerequisites

- **Access required:** Read-only access to log shipper configurations, collector/aggregator pipeline definitions, TLS certificates, network
  segmentation diagrams, and collector health dashboards.
- **Permissions:** Read permissions on host/cluster log agent configurations and collector management APIs.
- **Preparation:** Obtain the network topology showing log producers, intermediate relays, and central aggregation endpoints.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting forwarder configurations, TLS certificates, collector metrics, and routing tables is passive and safe in production.
- Simulating collector network isolation or outage spooling tests MUST be performed only in staging or non-production environments.

## 5. Security Checklist

### LOG-CENTRAL-001 Out-of-Band Central Log Aggregation Architecture

- **Requirement:** All in-scope endpoints, applications, and network devices MUST transmit security logs promptly to a logically separate,
  centralized log collection system operating in an isolated management or security trust zone so compromise of a source host cannot
  compromise historical logs.
- **Security Objective:** Isolate evidentiary logs from the operational hosts and applications they monitor.
- **Risk:** Storing logs on the generating host or within the same administrative trust boundary enables attackers with local root or
  workload compromise to erase intrusion evidence.
- **Applicability:** All production workloads, infrastructure hosts, containers, and network appliances.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review network architecture diagrams and IAM/firewall policies separating monitored workloads from the central log aggregation tier.
  2. Verify that monitored workloads hold append-only or write-only ingestion credentials and cannot query, overwrite, or delete stored
     records on the central aggregator.
  3. Confirm local log forwarding latency meets operational targets (near real-time streaming for security-critical sources).
- **Expected Result:** Security logs transmit off-host to a logically isolated central platform whose administrative plane and
  credentials are
  segregated from monitored workloads.
- **Evidence:** Network segmentation rules, IAM policy extracts, and forwarding configuration confirming off-host transmission.
- **Remediation:** Deploy centralized log collectors in a dedicated security/management VPC or account, restrict workload credentials to
  ingestion-only permissions, and configure continuous off-host streaming.
- **References:** OWASP ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.9 — <https://www.cisecurity.org/controls>

### LOG-CENTRAL-002 Encrypted and Authenticated Log Transport Channels

- **Requirement:** Log transmission over untrusted or shared networks MUST use encrypted and mutually authenticated transport—such as
  RFC 5425
  Syslog over TLS 1.2/1.3 or HTTPS with TLS certificate verification—and unencrypted UDP/TCP cleartext syslog MUST be disabled outside
  isolated loopback interfaces.
- **Security Objective:** Protect log confidentiality and prevent eavesdropping, injection, or spoofing of log traffic in transit.
- **Risk:** Cleartext UDP/TCP syslog exposes sensitive operational metadata and session identifiers to passive network sniffing and permits
  unauthenticated attackers to inject forged events into collectors.
- **Applicability:** All log forwarders, syslog relays, cloud ingestion endpoints, and collector listeners.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect forwarder and collector configurations (`rsyslog`, Fluent Bit, Vector, syslog-ng) for TLS parameters (`gtls`/`ossl`, CA
     pinning,
     client certificates, minimum TLS 1.2).
  2. Verify no plaintext syslog ports (`514/udp` or unencrypted `514/tcp`) are listening on non-loopback collector interfaces.

     ```bash
     ss -tulnp | grep -E ":(514|6514)\b"
     ```

  3. Test the collector TLS listener with `openssl s_client` to confirm strong protocol negotiation and certificate verification.
- **Expected Result:** All off-host log transport uses TLS 1.2 or 1.3 with verified certificates (preferably mTLS), and plaintext network
  listeners are disabled.
- **Evidence:** Collector/agent TLS configuration excerpts, socket listener output, and TLS handshake verification output.
- **Remediation:** Migrate all log shippers to RFC 5425 TLS (`6514/tcp`) or TLS-protected HTTPS ingestion with client certificate or token
  authentication, and close cleartext network ports.
- **References:** IETF RFC 5425, Section 4 — <https://www.rfc-editor.org/info/rfc5425>;
  IETF RFC 5424, Section 5 — <https://www.rfc-editor.org/info/rfc5424>;
  OWASP ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SC-8, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-CENTRAL-003 Authorized Log Destination Enforcement and Inventory Alignment

- **Requirement:** Applications and host log shippers MUST only store or transmit logs to files, endpoints, and services explicitly
  documented
  in the approved logging inventory, and egress controls MUST block unauthorized external log destinations.
- **Security Objective:** Prevent unauthorized log exfiltration to rogue endpoints and eliminate unmonitored local log silos.
- **Risk:** Misconfigured or compromised log forwarders can exfiltrate sensitive logs to third-party SaaS endpoints or drop telemetry into
  uncollected local paths.
- **Applicability:** All applications, container workloads, and host log shippers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Extract configured output endpoints (`@target`, Fluent Bit output sections, webhook URLs, S3 buckets) from deployment manifests and
     agent configs.
  2. Diff the discovered destinations against the authorized endpoints recorded in the logging inventory.
  3. Inspect egress firewall or Kubernetes `NetworkPolicy` rules to confirm log-shipping ports are restricted to approved collector IPs.
- **Expected Result:** Every active log destination matches the approved logging inventory, and egress policies prohibit unapproved log
  forwarding targets.
- **Evidence:** Agent output configuration inventory diff and egress firewall or `NetworkPolicy` rule listings.
- **Remediation:** Remove unauthorized output targets from application or shipper configs, restrict egress rules to approved collector
  endpoints, and update the logging inventory for any legitimate new sink.
- **References:** OWASP ASVS v5.0.0, V16.2.3 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-CENTRAL-004 Agent Buffering and Network Outage Spool Resilience

- **Requirement:** Log forwarders and intermediate relays MUST implement bounded disk-backed queuing and retry with exponential backoff so
  security events generated during collector maintenance or transient network outages are preserved and replayed upon reconnection.
- **Security Objective:** Prevent security telemetry loss during network partitions, collector restarts, or ingestion traffic spikes.
- **Risk:** Memory-only log buffers discard security records as soon as a socket disconnects or buffers fill, creating blind spots during
  denial-of-service events or attacker-induced network disruptions.
- **Applicability:** All production log agents, syslog relays, and edge ingestion collectors.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect forwarder configuration for disk-backed queue parameters (e.g., `queue.type="LinkedList"`, `queue.filename`, `storage.type
     filesystem`, `max_disk_size`).
  2. Verify bounded disk quotas prevent the spool directory from exhausting the root filesystem.
  3. In staging, block traffic to the central collector for five minutes, generate test events, unblock traffic, and confirm all buffered
     events arrive intact without duplication errors.
- **Expected Result:** Agents spool events to bounded disk queues during outages and deliver queued records cleanly when connectivity
  resumes.
- **Evidence:** Forwarder queue configuration excerpts and staging outage-replay verification logs.
- **Remediation:** Enable disk-backed persistent queues with explicit max-size caps on all log shippers and place spool directories on a
  dedicated volume where feasible.
- **References:** NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-4, AU-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-CENTRAL-005 Collector Ingestion Pipeline Parsing and Normalization

- **Requirement:** Central log collectors MUST parse incoming heterogeneous telemetry into a documented canonical schema before indexing,
  quarantining or flagging unparseable records in a dead-letter index rather than silently dropping them.
- **Security Objective:** Ensure logs from disparate platforms remain queryable, correlatable, and free from silent parsing failures.
- **Risk:** Unparsed or misparsed records fail to match detection rules, while silent parser errors discard malicious payloads that violate
  expected formats.
- **Applicability:** All central log aggregators, Logstash/Vector/Cribl pipelines, and cloud log ingestion transformers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect ingestion pipeline definitions to verify parser rules map source formats into the canonical enterprise schema.
  2. Query the dead-letter or parser-error tag/index (`_grokparsefailure`, `parse_error`, `dlq`) over the past seven days.

     ```bash
     curl -s "https://siem.example.internal/api/v1/search?q=tags:parse_failure+AND+@timestamp:[now-7d+TO+now]" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

  3. Confirm malformed test messages are routed to the dead-letter store with raw payload preserved rather than discarded.
- **Expected Result:** Ingestion pipelines normalize valid events into canonical fields and preserve unparseable events in an alerting
  dead-letter queue with zero silent drops.
- **Evidence:** Pipeline parser configuration and dead-letter index metrics showing raw preservation and active error alerting.
- **Remediation:** Add fallback dead-letter routing for parser failures, fix broken regex or schema mappings, and alert when parse failure
  rates exceed baseline thresholds.
- **References:** OWASP ASVS v5.0.0, V16.2.4 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-CENTRAL-006 Telemetry Ingestion Drop and Collector Health Monitoring

- **Requirement:** Central collection infrastructure MUST expose internal telemetry metrics—tracking queue depth, rejected batches, dropped
  events, CPU/memory saturation, and TLS handshake errors—and generate operational alerts whenever events are dropped or collector health
  degrades.
- **Security Objective:** Detect pipeline bottlenecks, backpressure drops, and collector failures before significant telemetry loss occurs.
- **Risk:** Overloaded collectors or expired ingestion certificates silently discard incoming security logs while appearing operational to
  down-stream analysts.
- **Applicability:** All central log collectors, message brokers (Kafka/Event Hubs), and forwarder fleets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect collector internal monitoring endpoints (Prometheus metrics, pipeline stats APIs) and alert definitions.
  2. Verify active alert rules monitor `dropped_events_total > 0`, queue saturation > 80%, and TLS certificate expiry (< 30 days).
  3. Review the last 30 days of collector health alerts and verify any drop incidents triggered documented remediation.
- **Expected Result:** Collector drop counters, queue utilization, and certificate health are continuously monitored with automated alerts
  routed to platform engineering and SOC operations.
- **Evidence:** Collector monitoring dashboard export, alert rule definitions, and recent incident/health alert logs.
- **Remediation:** Enable internal telemetry exporters on all collectors, configure alerting on non-zero drop rates and queue backpressure,
  and scale collector capacity to maintain headroom.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.CM-06 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-CENTRAL-001 | Out-of-Band Central Log Aggregation Architecture | Required | `NOT-TESTED` | | | | |
| LOG-CENTRAL-002 | Encrypted and Authenticated Log Transport Channels | Required | `NOT-TESTED` | | | | |
| LOG-CENTRAL-003 | Authorized Log Destination Enforcement and Inventory Alignment | Required | `NOT-TESTED` | | | | |
| LOG-CENTRAL-004 | Agent Buffering and Network Outage Spool Resilience | Recommended | `NOT-TESTED` | | | | |
| LOG-CENTRAL-005 | Collector Ingestion Pipeline Parsing and Normalization | Required | `NOT-TESTED` | | | | |
| LOG-CENTRAL-006 | Telemetry Ingestion Drop and Collector Health Monitoring | Required | `NOT-TESTED` | | | | |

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

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- IETF RFC 5424, The Syslog Protocol (2009) — <https://www.rfc-editor.org/info/rfc5424> — IETF-TRUST-LEGAL
- IETF RFC 5425, Transport Layer Security (TLS) Transport Mapping for Syslog (2009) — <https://www.rfc-editor.org/info/rfc5425> —
  IETF-TRUST-LEGAL
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-2, AU-3, AU-4, AU-5, AU-9, SC-7, SC-8, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (CSF) 2.0, DE.CM — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
