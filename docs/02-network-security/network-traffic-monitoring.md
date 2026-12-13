# Network Traffic Monitoring

## Metadata

- **Checklist ID:** NET-MON
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Semiannual
- **Applicable Environments:** All environments that operate network devices, gateways or cloud workloads
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Visibility is the precondition for every other control. A firewall rule that is
misconfigured, a segment that is bypassed, an unauthorised device that appears on the
network and a traffic pattern that indicates an attack are all invisible without
collection, and each of them is exactly the kind of defect that is discovered later
through an incident rather than before it through a review.

This checklist verifies the properties of the monitoring capability itself rather than
the detections it produces. It establishes what is collected and where the collection
point sits relative to the traffic being observed, how complete the collection actually
is, what happens to captured content, whether the collected data can be trusted as
evidence, and whether the coverage is reconciled against the estate's inventory so that
an unmonitored path is identified rather than assumed not to exist.

## 2. Scope

**In scope**

- The collection method and the placement of the collection point
- The completeness of the collection, including sampling and export limits
- The treatment of captured content, its retention and the authorisation to view it
- The integrity of the collected data and the separation of the monitoring path from
  the monitored path
- Time synchronisation of the collection devices
- The use of the collected data for detection and the feedback into detection
  engineering
- The protection of the monitoring infrastructure
- The reconciliation of monitoring coverage against the asset and traffic inventory
- The capacity and retention sizing for the collection

**Out of scope**

- The detections themselves and their engineering, which are assessed in
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- The intrusion detection rules and the placement of the sensors, which are assessed in
  [IDS/IPS Security](ids-ips-security.md)
- The firewall and segmentation controls whose operation the monitoring observes — see
  [Firewall Security](firewall-security.md) and
  [Network Segmentation and Isolation](network-segmentation.md)
- The logging of device and host events, which is assessed in
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)

## 3. Applicability

Every control applies to any environment that operates network infrastructure. Controls
that depend on the collection method in use state that dependency, because a flow
collector and a packet capture offer materially different visibility: a flow record
establishes who talked to whom and how much, while a packet capture establishes what
was said.

## 4. Prerequisites

- **Access required:** the monitoring inventory, the collector and exporter
  configuration, the retention and storage configuration, the access control on the
  stored data, the asset and traffic inventory, and the time synchronisation status.
- **Permissions:** read access to the monitoring configuration. Reviewing captured
  content requires the authorisation that the environment applies to that data, and
  is recorded under NET-MON-003.
- **Preparation:** record, for each collector, its position in the network, the method
  it uses, the export rate and the destination it writes to.
- **Authorisation:** all procedures are passive. No control requires generating traffic,
  and no control accesses captured content; where the content access control is
  verified, it is verified from the configuration and the access log rather than by
  opening a capture.

### Verification safety

All controls are read-only. No control starts or stops a capture, changes a sampling
rate, reads packet content, or modifies a retention setting. NET-MON-003 is verified
from the access control configuration and the access log rather than from the content
itself.

## 5. Security Checklist

### NET-MON-001 The Collection Method and the Collection Point Are Chosen to Match the Traffic to Be Observed

- **Requirement:** The environment states, for each monitored segment or boundary, the
  traffic it intends to observe and the method used to observe it — flow records, packet
  capture, or the provider's flow log service — and the collector's position in the
  network topology is such that the traffic it is intended to observe actually reaches
  it, and the observation point is recorded in the network documentation.
- **Security Objective:** The monitoring observes the traffic the controls act on.
- **Risk:** A collector placed on the wrong side of the encryption boundary, on the
  wrong span, or on a segment that does not carry the traffic of interest produces
  complete records of nothing that matters. The result is a monitoring capability that
  is fully operational and blind to the traffic it was deployed to watch.
- **Applicability:** Applies to every monitored segment and every monitoring point.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each monitoring point, record the traffic it is intended to observe and the
     method it uses.
  2. Confirm the collector's position against the network diagram. On a Cisco device,
     `show monitor session all` displays the configured switch port analysers, their
     source ports and the destination ports they forward to; read access in an
     operational role is sufficient.
  3. Confirm that the traffic of interest traverses the collector. For a flow
     collector, confirm that the interface exports flow records — on a Cisco device,
     `show flow monitor <monitor>` displays the monitored interfaces and the sampling
     rate.
  4. For a cloud environment, confirm that the flow log service is enabled for every
     subnet the environment intends to observe, and record the subnets that are not
     covered.
  5. Record the residual blind spots — the traffic the environment's controls act on
     that the monitoring does not observe.
- **Expected Result:** Every monitoring point observes the traffic it is intended to
  observe, and the residual blind spots are recorded.
- **Evidence:** The monitoring inventory, the collector configuration, the network
  diagram showing the collector's position, and the blind-spot record.
- **Remediation:** Move or re-scope the collector so that it observes the intended
  traffic, or record the traffic as unobserved and raise it as a finding. Where the
  observation requires traffic to be visible to the collector, confirm that the
  encryption boundary does not place the collector after the point where the traffic
  becomes opaque.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-115, Technical Guide to
  Information Security Testing and Assessment —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-MON-002 Collection Completeness Is Quantified and the Sampling or Export Limit Is Recorded

- **Requirement:** For every collector, the export or sampling rate is recorded
  together with the traffic volume it observes, the ratio of the observed traffic to the
  total traffic on the observed segment is stated, and where sampling is used the
  rationale and the effect on the ability to detect a low-volume event are documented.
- **Security Objective:** The organisation knows what it is not seeing.
- **Risk:** Flow collection is normally sampled, and the sampling rate is usually
  chosen for cost. At one per thousand, an event that generates a hundred flows is
  likely to be missed entirely. A monitoring capability whose completeness is unknown
  cannot support a claim that a period was free of a given activity.
- **Applicability:** Applies to every collector. A collector that exports every record
  records the rate as one in one.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the export configuration for each collector. On a Cisco device, `show flow
     monitor <monitor>` displays the sampling rate, the cache timeout and the
     exporters; read access in an operational role is sufficient.
  2. Compare the exported record count against the traffic volume observed on the same
     segment over the same period, and state the ratio.
  3. Confirm that the sampling rate is sufficient for the detections the environment
     depends on, and that the determination is recorded. A detection whose required
     event volume falls below the sampling threshold is not a detection.
  4. Confirm that the ratio is reviewed after a change to the traffic volume, since a
     rate chosen for a quiet segment becomes inadequate on a busy one.
  5. Where packet capture is used, confirm the capture buffer size and the drop
     statistic, and that the drop rate is monitored rather than merely configured.
- **Expected Result:** Each collector's completeness is quantified, the sampling rate
  is documented with its rationale, and the detections are consistent with it.
- **Evidence:** The export configuration, the observed-to-total ratio, the sampling
  determination, and the packet capture drop statistics where capture is used.
- **Remediation:** Raise the sampling rate for the segments and traffic classes where
  the detections require it, and document the effect of the rate on the detections the
  environment relies on. Where a higher rate is not affordable, narrow the claim that
  the environment makes about what it could detect.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-115, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-MON-003 Captured Content Is Minimised, Retained and Access-Controlled

- **Requirement:** Where the collection captures packet content rather than connection
  metadata, the content is minimised — the collection excludes the traffic it has no
  requirement to inspect — the retention period is shorter than the period applied to
  metadata and is recorded, the authorisation to view the content is restricted to a
  named group, every access to the content is logged, and the content is handled under
  the organisation's data protection procedure.
- **Security Objective:** The monitoring does not become a more sensitive data store
  than the systems it monitors.
- **Risk:** Full packet capture retains the content of every transaction the
  environment carries, including credentials that were transmitted in the clear,
  personal data, and the contents of communications. The capture store then requires
  the protection of a data store of the highest sensitivity in the environment, and
  its access becomes a question of who has been reading other people's traffic.
- **Applicability:** Applies where content capture is performed. An environment that
  collects connection metadata only records this control as not applicable with a
  justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm what the capture collects. A flow record contains addresses, ports,
     protocol, packet and byte counts and timestamps; a packet capture contains the
     content as well.
  2. Confirm that the capture excludes the traffic the organisation has no requirement
     to inspect, and that the exclusion is enforced by the collector's configuration
     rather than by a later filtering step.
  3. Confirm the retention period for the content store and for the metadata store,
     and that the content period is shorter.
  4. Confirm the access control on the content store, that it names a group rather
     than granting access to all operators, and that the access to the content is
     logged with the operator identity.
  5. Confirm that the content handling is covered by the organisation's data
     protection procedure, and record who owns that decision.
- **Expected Result:** Content capture is minimised, retained for a shorter defined
  period, access-controlled to a named group, and access-logged.
- **Evidence:** The collector configuration and its exclusions, the retention
  settings, the access control and access log, and the data protection reference.
- **Remediation:** Restrict the capture to the traffic the organisation must inspect,
  shorten the content retention, restrict the access control to the named group and
  confirm that access is logged. Where content capture is not required, replace it
  with connection metadata collection.
- **References:** NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-61 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### NET-MON-004 The Collected Data Is Integrity-Protected and Held Independently of the Monitored Path

- **Requirement:** The collection system is managed from a separate network path from
  the one it observes, the forwarding of collected data uses an authenticated and
  encrypted channel, the account used to write the collected data has no
  administrative privilege on the monitored devices, and the collected records carry
  enough provenance to establish when and where they were collected.
- **Security Objective:** The record of what happened is not in the hands of the party
  the record concerns.
- **Risk:** If the collector is administered from the network it monitors, an attacker
  who compromises that network can stop the collection, alter what is collected, or
  delete what has already been collected, and the absence of records is
  indistinguishable from an absence of events. Collection over an unprotected channel
  allows the records to be modified in transit.
- **Applicability:** Applies to every collector.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the collector's management interface is on the management network and that
     the network it observes is not a path to it. On a Cisco device, `show ip
     interface brief` lists the interface addresses and states; read access in an
     operational role is sufficient.
  2. Confirm the transport to the central store. A SPAN/ERSPAN session display
     (`show monitor session all`) shows ports and encapsulation — it does not
     evidence an authenticated/encrypted forwarding channel. Verify the flow
     exporter/monitor configuration (`show flow exporter`, `show flow monitor`)
     and confirm the collector transport is authenticated and encrypted (for
     example TLS-protected IPFIX/NetFlowv9 or an encrypted tunnel).
  3. Confirm that the account used to write the collected data has no administrative
     privilege on the monitored devices, and that it cannot alter the collection
     configuration.
  4. Confirm that the collected records carry the collector identity, the collection
     point and the timestamp, and that these fields cannot be set by the forwarding
     device.
  5. Confirm that the central store's access control separates the operators of the
     monitored estate from the administrators of the stored data, and that the
     retention and deletion of the stored data is itself logged.
- **Expected Result:** The collection is managed and forwarded independently of the
  monitored path, over a protected channel, with provenance on each record.
- **Evidence:** The collector's interface and administrative configuration, the
  forwarding configuration, the forwarding account's privilege, a sample record
  showing its provenance fields, and the store's access control.
- **Remediation:** Move the collector's management onto the management network,
  protect the forwarding channel, replace any shared credential on the monitored
  devices with a dedicated non-administrative account, and add the provenance fields
  to the collected records.
- **References:** NIST SP 800-92, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; IETF RFC 3414, User-based Security
  Model (USM) for SNMPv3, Section 3 —
  <https://www.rfc-editor.org/info/rfc3414>

### NET-MON-005 Time Synchronisation of the Collection Devices Is Verified

- **Requirement:** The devices that timestamp the collected data synchronise their
  clocks to the organisation's approved time source, the synchronisation is monitored
  and an alert is raised when a device's offset exceeds the threshold at which the
  correlation of records can no longer be relied upon, and the offset tolerance that
  the organisation's correlation requirement implies is recorded.
- **Security Objective:** Records from different collection points can be correlated
  with each other and with the rest of the estate's records.
- **Risk:** An investigation that correlates a firewall record, a flow record and an
  authentication log depends on those records sharing a clock. A collector whose clock
  drifts by minutes produces a correlation that is confidently wrong, and the
  conclusion drawn from it is wrong in a way that is not detectable afterwards.
- **Applicability:** Applies to every device that timestamps collected data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the time source configured for each collection device and that it is the
     organisation's approved source. On a Cisco device, `show ntp status` displays
     the association state and the reference clock, and `show ntp associations`
     displays the peers with their offsets; read access in an operational role is
     sufficient.
  2. Confirm the recorded offset for each device and compare it with the tolerance the
     organisation's correlation requirement implies. The tolerance is context
     dependent and must be stated rather than assumed.
  3. Confirm that an alert exists for an offset beyond the tolerance, and that the
     alert reaches a named destination.
  4. Confirm that the time service the collectors use is itself protected, and that
     the source of the synchronisation is not derived from the network the collectors
     observe.
- **Expected Result:** Every collection device is synchronised to the approved source
  within the recorded tolerance, and a breach of that tolerance is alerted.
- **Evidence:** The time configuration and status of each collection device, the
  recorded tolerance, the alert configuration, and the time service's own protection.
- **Remediation:** Configure the collection devices to use the approved time source,
  establish and record the tolerance, and implement the offset alert. Where the
  collectors derive their time from the observed network, configure an independent
  source.
- **References:** IETF RFC 5905, Network Time Protocol Version 4: Protocol and
  Algorithms Specification, Section 4 —
  <https://www.rfc-editor.org/info/rfc5905>; NIST SP 800-92, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-MON-006 The Collected Data Is Used for Detection, and the Detections Feed the Engineering Cycle

- **Requirement:** The collected data is consumed by at least one detection capability
  that operates on it, the detections built on it are reviewed at a defined interval,
  and the review produces changes to the detection rules or to the collection, and the
  outcome of each detection is recorded so that its value can be assessed.
- **Security Objective:** The monitoring produces actionable output rather than a
  store of records.
- **Risk:** A collection capability with no detection on it is a cost centre. It
  produces volume that nobody reads, and it creates the impression that the
  environment is monitored because the data exists somewhere.
- **Applicability:** Applies to every environment that collects network data.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the collected data reaches the detection platform and identify the
     detections that consume it.
  2. Confirm that the detections are reviewed at a defined interval and that the
     review produces a recorded outcome — a rule change, a collection change, or a
     decision that no change is required.
  3. Confirm that the outcome of each detection is recorded, so that a detection that
     never fires and a detection that fires constantly can be distinguished from one
     that fires usefully.
  4. Confirm the false-positive handling: that the volume of false positives is
     tracked and that a rule producing an unmanageable volume is tuned or disabled
     deliberately rather than by a responder muting it.
  5. Record the coverage the collection enables and the coverage it does not.
- **Expected Result:** The collected data is consumed by detections, the detections
  are reviewed and tuned, and their outcomes are recorded.
- **Evidence:** The detection rule list, the review records, the detection outcome
  records, and the false-positive volume record.
- **Remediation:** Implement detections on the collected data, establish the review
  cycle and the outcome recording, and tune or remove the rules that produce
  unmanageable volume.
- **References:** NIST SP 800-61 Rev. 3, Incident Response Recommendations and
  Considerations for Cybersecurity Risk Management —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-MON-007 The Monitoring Infrastructure Is Protected as an Asset in Its Own Right

- **Requirement:** The collectors, the analysis platform and the stored data are
  registered in the asset inventory with the same rigour as any other production
  system, their administrative access uses encrypted protocols with individual
  accounts, and the access is restricted to the operational and investigative roles
  that require it.
- **Security Objective:** The monitoring capability is not the weakest part of the
  environment.
- **Risk:** The analysis platform holds the most complete record of the environment's
  behaviour that exists. It is also frequently a large, heavily privileged system
  whose access is shared, whose administrative interface is exposed and whose
  software is not updated as often as the systems it observes.
- **Applicability:** Applies to every environment that collects network data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the collectors, the analysis platform and the data store appear in
     the asset inventory with an owner and a supported version.
  2. Confirm that the administrative access uses an encrypted protocol with
     individual accounts, and that the accounts are attributable. On a Linux host, `last
     -n 50` lists the recent logins with the account and source address and requires
     read access to the accounting database.
  3. Confirm that the administrative access is restricted to the management network or
     to the designated administrative sources, and that it is not reachable from the
     monitored network.
  4. Confirm the currency of the collector, the platform and the database, and that
     the version record is kept.
  5. Confirm that the monitoring platform's own logs are collected, so that access to
     the monitoring is itself observable.
- **Expected Result:** The monitoring infrastructure is inventoried, hardened and
  access-controlled to the same standard as other production systems, and its own
  access is logged.
- **Evidence:** The asset inventory entries, the administrative access configuration,
  the version inventory and the access log.
- **Remediation:** Add the monitoring systems to the asset inventory with an owner,
  restrict and attribute their administrative access, and collect their own logs.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-92, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; IETF RFC 7860, HMAC-SHA-2 Authentication
  Protocols in User-Based Security Model (USM) for SNMPv3 —
  <https://www.rfc-editor.org/info/rfc7860>

### NET-MON-008 Monitoring Coverage Is Reconciled Against the Asset and Traffic Inventory

- **Requirement:** The environment's asset and traffic inventory records, for every
  segment, boundary and internet-facing service, the monitoring point that observes it,
  and a reconciliation is performed at a defined interval to confirm that every entry
  in the inventory has a monitoring point and that no monitoring point observes a
  segment that no longer exists.
- **Security Objective:** An unmonitored path is identified as a gap rather than
  remaining invisible.
- **Risk:** The monitoring is deployed for the environment as it was designed, and the
  environment changes afterwards. A new internet-facing service, a new segment, a
  new cloud region and a new inter-site link are all unmonitored until the collection
  is extended, and nothing in the operation of the environment reveals the gap.
- **Applicability:** Applies to every environment that collects network data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the inventory records the monitoring point for each segment,
     boundary and internet-facing service, and that the record is not merely a
     placeholder.
  2. Confirm that a reconciliation runs at a defined interval and produces a list of
     inventory entries with no monitoring point, and of monitoring points with no
     corresponding inventory entry.
  3. Review the most recent reconciliation output and confirm each gap was addressed
     or accepted with a recorded decision.
  4. Confirm that the addition of a segment, a boundary, a cloud region or an
     internet-facing service triggers a review of the monitoring coverage, and that
     the trigger exists in the change procedure rather than in practice alone.
  5. Confirm the inventory covers the cloud and the third-party paths as well as the
     internal network, since these are the paths most commonly left unmonitored.
- **Expected Result:** Every entry in the inventory has a monitoring point, the
  reconciliation is performed and reviewed, and a change to the environment triggers a
  coverage review.
- **Evidence:** The inventory with its monitoring point column, the reconciliation
  output for the period, the review of the gaps, and the change procedure.
- **Remediation:** Extend the collection to the unmonitored entries, or record the gap
  with the compensating control and a review date. Add the coverage review to the
  change procedure so that the gap is closed when the change is made rather than at
  the next reconciliation.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-MON-009 Collection Capacity and Retention Are Sized for the Defined Use

- **Requirement:** The collection's storage, throughput and processing capacity are
  sized against the expected record volume derived from the measured baseline and the
  defined retention period, the sizing is recorded, and the environment monitors the
  capacity consumed so that exhaustion is detected before collection fails.
- **Security Objective:** The collection continues to operate for the whole of the
  period it is supposed to cover.
- **Risk:** Collection is sized for the current volume and not for the retention
  period. The storage fills, the exporter stops, and the gap appears at exactly the
  moment the records are needed. Because the failure is silent until the records are
  queried, the gap is not noticed until an investigation depends on it.
- **Applicability:** Applies to every environment that collects network data. The
  retention period is context dependent and is set by the organisation's
  investigation and contractual requirements.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the expected daily record volume, derived from the measured baseline and
     the collection's completeness ratio, and the storage required for the defined
     retention period.
  2. Compare it with the capacity actually provisioned, and record the margin.
  3. Confirm that the consumption of storage, throughput and processing is monitored
     against the provisioned capacity, and that an alert exists for a threshold
     approaching exhaustion.
  4. Confirm that the environment's behaviour when the capacity is reached is
     defined — whether collection drops the oldest records, drops new records, or
     stops — and that the choice is recorded, because each has a different effect on
     the record's completeness.
  5. Confirm that the retention period applied matches the organisation's
     investigation requirement and any contractual or regulatory obligation, and that
     the period is not simply the storage that happens to be available.
- **Expected Result:** The capacity is sized against a measured volume and a defined
  retention period, the margin is recorded, and exhaustion is detected before it
  occurs.
- **Evidence:** The sizing calculation, the provisioned capacity, the capacity
  monitoring configuration, the exhaustion behaviour record, and the retention
  requirement.
- **Remediation:** Increase the provisioned capacity or shorten the retention period
  so that the sizing closes, and implement the capacity alert. Where the exhaustion
  behaviour silently drops data, change it to an explicit, monitored and recorded
  choice.
- **References:** NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; IETF RFC 4732, Internet Denial-of-Service
  Considerations, Section 3 —
  <https://www.rfc-editor.org/info/rfc4732>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-MON-001 | The Collection Method and the Collection Point Are Chosen to Match the Traffic to Be Observed | Required | NOT-TESTED | | | | |
| NET-MON-002 | Collection Completeness Is Quantified and the Sampling or Export Limit Is Recorded | Required | NOT-TESTED | | | | |
| NET-MON-003 | Captured Content Is Minimised, Retained and Access-Controlled | Required | NOT-TESTED | | | | |
| NET-MON-004 | The Collected Data Is Integrity-Protected and Held Independently of the Monitored Path | Required | NOT-TESTED | | | | |
| NET-MON-005 | Time Synchronisation of the Collection Devices Is Verified | Required | NOT-TESTED | | | | |
| NET-MON-006 | The Collected Data Is Used for Detection, and the Detections Feed the Engineering Cycle | Recommended | NOT-TESTED | | | | |
| NET-MON-007 | The Monitoring Infrastructure Is Protected as an Asset in Its Own Right | Required | NOT-TESTED | | | | |
| NET-MON-008 | Monitoring Coverage Is Reconciled Against the Asset and Traffic Inventory | Required | NOT-TESTED | | | | |
| NET-MON-009 | Collection Capacity and Retention Are Sized for the Defined Use | Recommended | NOT-TESTED | | | | |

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
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 3414, _User-based Security Model (USM) for version 3 of the Simple Network
  Management Protocol (SNMPv3)_ (2002) —
  <https://www.rfc-editor.org/info/rfc3414> — IETF Trust legal provisions
- IETF RFC 4732, _Internet Denial-of-Service Considerations_ (2007) —
  <https://www.rfc-editor.org/info/rfc4732> — IETF Trust legal provisions
- IETF RFC 5905, _Network Time Protocol Version 4: Protocol and Algorithms
  Specification_ (2010) — <https://www.rfc-editor.org/info/rfc5905> — IETF Trust legal
  provisions
- IETF RFC 7860, _HMAC-SHA-2 Authentication Protocols in User-Based Security Model
  (USM) for SNMPv3_ (2015) —
  <https://www.rfc-editor.org/info/rfc7860> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
