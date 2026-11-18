# DDoS Protection

## Metadata

- **Checklist ID:** NET-DDOS
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Semiannual
- **Applicable Environments:** All environments that operate any internet-facing service
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Denial of service is the one class of attack where the defender's own capacity is the
target. An attacker does not need to defeat a control; they need only to consume more
than the service can absorb. That makes the assessment of resilience a matter of
measurement and of contractual reality rather than of configuration alone.

This checklist verifies that the environment has determined which kind of denial of
service it is exposed to, that it has contracted and configured the mitigations that
address those kinds, that the mitigations do not remove legitimate traffic, and that
the organisation knows what to do when the mitigation is not enough.

The controls distinguish:

- **Volumetric mitigation** — discarding traffic above a threshold, which is delivered
  upstream or at the network edge and depends on a provider relationship.
- **Application-layer protection** — bounding the work a single client can cause, which
  is delivered by the application and its dependencies.
- **Source-side reduction** — not emitting or accepting traffic that others can use to
  amplify an attack.

## 2. Scope

**In scope**

- The upstream and provider-side mitigation that is contracted, and how it is activated
- The measurement of capacity headroom against a documented baseline
- Application-layer resource controls and their effectiveness
- Open resolvers, open reflectors and other amplification sources
- The effect of mitigation on legitimate traffic and on latency
- Behaviour under attack, including failover, and whether the backup path is equally
  attackable
- Detection, escalation, the runbook and the contact list

**Out of scope**

- The availability and recovery planning of the service itself, which is assessed in
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md)
- The incident handling process during an attack, which is assessed in
  [15 · Incident Response](../15-incident-response/index.md)
- Rate limiting as an API design property, which is assessed in
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)
- The capacity and resilience of the network devices themselves, which is assessed in
  [Network Device Security](network-device-security.md)

## 3. Applicability

Every control applies to any environment that operates an internet-facing service.
Controls that depend on the service's exposure or on the contract with the upstream
provider state that dependency: an environment with no contracted mitigation cannot
satisfy the upstream-mitigation control and records it as not applicable with a
written justification, with the residual risk recorded.

The source-side reduction control binds whenever the environment operates a resolver,
a reflector or a service that can be induced to send traffic on behalf of a forged
source address. Where the environment operates no such service, the control is recorded
as not applicable with a justification.

## 4. Prerequisites

- **Access required:** the internet-facing service inventory, the upstream provider
  contract and the mitigation service configuration, the capacity measurements and the
  baseline, the network device traffic records, and the runbook.
- **Permissions:** read access to the mitigation configuration and to the provider
  portal. Reading traffic records requires access to the monitoring system's
  historical data rather than to the devices themselves.
- **Preparation:** identify the internet-facing services and classify each by the
  resource it consumes — bandwidth, connection count, computation, database work or
  memory — because the mitigation for each is different.
- **Authorisation:** all procedures are passive. Any control that requires generating
  load against a service is an **active** check and requires written authorisation
  naming the service, the load profile and the test window; such a test is
  potentially disruptive to production and is not part of this checklist's
  verification procedures.

### Verification safety

No control in this checklist generates load, triggers mitigation, or modifies the
provider's configuration. The controls are verified from contracts, configuration,
historical measurement records and the runbook. Where the organisation's own practice
includes a load test, that is an operational activity governed by its own change
procedure and is not performed as part of this assessment.

## 5. Security Checklist

### NET-DDOS-001 Upstream Volumetric Mitigation Is Contracted, and Its Activation Path Is Known and Timed

- **Requirement:** Where the environment operates an internet-facing service, a
  mitigation provider is contracted that can discard traffic above a defined threshold
  before it reaches the environment, the contract states the mitigation's capacity, the
  traffic threshold at which it activates, how activation is requested, how long it
  takes to take effect, and what the provider will not do, and the organisation has
  measured the time between the request and the mitigation taking effect.
- **Security Objective:** A traffic flood beyond the environment's capacity is
  discarded upstream, where the provider has the bandwidth to absorb it.
- **Risk:** A mitigation that is contracted but not activated, or activated too slowly,
  provides no protection during the interval that matters most. The activation path
  commonly runs through a portal that is unreachable during an incident, a telephone
  queue that is answered after the service has already failed, or a shared-secret
  mechanism whose credential has expired.
- **Applicability:** Applies to every internet-facing service. An environment with no
  contracted mitigation records this control as not applicable with a written
  justification, and the residual risk is recorded.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the contract exists, and record the mitigation's capacity, the activation
     threshold, the activation mechanism, the contractual time to mitigate, the
     escalation path and the exclusions.
  2. Confirm that the mitigation applies to every internet-facing service's address
     space and protocol, and record any service or region that is not covered.
  3. Confirm that the activation mechanism is usable without depending on a service
     that the attack itself could take down — confirm that the mitigation provider's
     portal and contact details are reachable by a method that does not traverse the
     environment's own network, or that the provider's automatic trigger applies.
  4. Confirm the measured time from activation request to mitigation taking effect,
     from the provider's report or from the organisation's own exercise record.
  5. Confirm that the activation credentials are current, are stored under the
     organisation's secret management procedure, and are available to the on-call
     responder without requiring an account that may be inaccessible during an
     incident.
- **Expected Result:** A contracted mitigation with a documented capacity, an
  activation path that works during an attack, and a measured activation time.
- **Evidence:** The contract extract, the mitigation service configuration, the
  activation procedure, and the activation-time measurement.
- **Remediation:** Complete the contract with the required terms, establish a
  secondary activation path that does not depend on the environment's own network, and
  exercise the activation with the provider to measure the time. Where the mitigation
  does not cover a service, extend the contract or place the service behind a
  provider-fronted entry point.
- **References:** IETF RFC 4732, Internet Denial-of-Service Considerations, Section 3 —
  <https://www.rfc-editor.org/info/rfc4732>; IETF RFC 8782, Distributed Denial-of-Service
  Open Threat Signaling (DOTS) Signal Channel Specification —
  <https://www.rfc-editor.org/info/rfc8782>

### NET-DDOS-002 Capacity Headroom Is Measured Against a Documented Baseline

- **Requirement:** The environment has a documented baseline of its normal resource
  consumption for each internet-facing service — bandwidth, concurrent connections,
  request rate, processor time and database work — measured over a stated period, and
  the maximum observed consumption during that period remains below the level at which
  the service's own protection engages or the upstream mitigation threshold is
  reached.
- **Security Objective:** The organisation knows how much load it can absorb before it
  degrades, and has margin in reserve.
- **Risk:** Mitigation thresholds cannot be set without a baseline. A threshold set
  too low discards legitimate traffic during a busy period; a threshold set too high
  leaves the environment exposed. Without a baseline, neither failure is detectable in
  advance.
- **Applicability:** Applies to every internet-facing service. The baseline period and
  the metric are context dependent and must be stated rather than assumed.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a baseline record exists for each internet-facing service, and that
     it states the period measured, the metric, the value and the date.
  2. Confirm that the peak observed consumption during the baseline period is
     recorded, and not only the mean.
  3. Compare the peak against two thresholds: the point at which the service's own
     rate limiting or resource control engages, and the upstream mitigation
     threshold. Record the margin for each.
  4. Confirm that the baseline is refreshed on a defined cycle and after a material
     change in the service's capacity, its traffic profile or its upstream path.
- **Expected Result:** Each internet-facing service has a documented baseline with a
  recorded peak, a stated margin to both protection thresholds, and a refresh cycle.
- **Evidence:** The baseline records, the comparison against the two thresholds, and
  the refresh schedule.
- **Remediation:** Establish and record the baseline, and set the mitigation threshold
  and the application's rate limit with reference to it. Re-measure after a capacity
  change rather than leaving the threshold inherited from a previous capacity.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; IETF RFC 4732, Section 3 —
  <https://www.rfc-editor.org/info/rfc4732>

### NET-DDOS-003 Application-Layer Resource Consumption Is Bounded at the Application

- **Requirement:** Each internet-facing service bounds the work a single client can
  cause: the request rate, the concurrency, the size of the request body, the cost of
  the database work each request triggers, and the time and memory each request may
  consume, and the bounds are enforced at the point where the resource is consumed
  rather than only at the network edge.
- **Security Objective:** A single client cannot exhaust the service's computation,
  its connection pool or its database by issuing requests that are individually valid.
- **Risk:** Volumetric mitigation operates above the transport and does not help
  against a low-volume, high-cost attack: a request that triggers an expensive
  database query, or a client that opens thousands of connections that are held open
  but idle, consumes the resource the service depends on without generating enough
  traffic for a threshold to trigger.
- **Applicability:** Applies to every internet-facing service. The specific bounds
  depend on the service's design and the organisation's capacity and are context
  dependent; the requirement is that a bound exists and is enforced.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the resource each internet-facing request consumes and confirm that a
     bound exists for each: request rate, concurrent connections, body size, query
     count, response size, execution time and memory.
  2. Confirm that the bound is enforced at the point of consumption. On nginx, the
     `limit_req` and `limit_conn` directives in `http` and `server` blocks bound the
     request rate and the connection count, and `client_max_body_size` bounds the
     request body; `nginx -T` prints the effective configuration and requires read
     access to the configuration files.
  3. Confirm that the enforcement is per client identity or per source address, and
     not only global, so that one client cannot consume the whole allowance.
  4. Confirm that a request which exceeds a bound is rejected promptly with a status
     that a client can distinguish from a server fault, and that the rejection does
     not itself consume the resource the bound was intended to protect.
  5. Confirm that expensive operations — report generation, bulk export, search across
     an unbounded result set — have their own bound that is tighter than the general
     request bound.
- **Expected Result:** Every resource an internet-facing request consumes is bounded
  at the point of consumption, per client where the platform supports it.
- **Evidence:** The effective application and proxy configuration, the bound-to-resource
  mapping, and the rejection behaviour.
- **Remediation:** Add the missing bounds at the point of consumption, and ensure the
  rejection path is cheap relative to the operation it protects. Where the platform
  cannot enforce a bound, place a rate-limiting proxy in front of the service and
  record the limitation.
- **References:** IETF RFC 4732, Section 3.3 —
  <https://www.rfc-editor.org/info/rfc4732>; NIST SP 800-115, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-DDOS-004 The Environment Does Not Operate an Open Resolver or Another Amplifier

- **Requirement:** No server in the environment answers recursive queries for a source
  outside the environment's authorised client ranges, no service forwards a request to
  a third party on behalf of a forged source address in a way that amplifies the
  response, and the ports that could serve as amplifiers are restricted at the
  environment's edge.
- **Security Objective:** The environment cannot be used as a tool to attack a third
  party, and is not turned into one involuntarily.
- **Risk:** An open resolver turns a small request into a large response sent to a
  forged address. A significant proportion of the traffic seen on the internet is
  generated this way, and an organisation whose address space is used as an amplifier
  is placed on public blocklists, which stops its own mail and services from being
  delivered or reached.
- **Applicability:** Applies to every environment that operates a resolver, a
  reflector, a time service, a memory-cache service or a protocol with an
  amplification characteristic.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the recursion restriction on every resolver in the environment, using the
     configuration and procedure in NET-DNS-001 of
     [DNS Security](dns-security.md).
  2. Confirm that the environment's edge restricts the ports that are commonly used as
     amplifiers: UDP 53 for DNS, UDP 123 for the network time protocol, and UDP 11211
     for the memcached protocol. On Cisco IOS, `show ip access-lists` displays the
     applied lists and read access in an operational role is sufficient.
  3. Confirm that no service in the environment reflects a request to a third-party
     address in a larger response than it received, and that no UDP service answers
     requests from any source without authenticating or rate-limiting them.
  4. Confirm that the environment's public addresses are not listed on a recognised
     open-resolver or open-amplifier list, and record the date of the most recent
     check.
- **Expected Result:** The environment operates no amplifier, and the amplifier ports
  are restricted at the edge.
- **Evidence:** The recursion configuration, the edge policy for the amplifier ports,
  the source port check, and the blocklist check result with its date.
- **Remediation:** Restrict recursion to the authorised client ranges, and restrict the
  amplifier ports at the edge so that no source address outside the environment can
  reach them. Where a blocklist entry exists, identify the cause, correct it and
  request the listing's removal.
- **References:** IETF RFC 4732, Section 3.4 —
  <https://www.rfc-editor.org/info/rfc4732>; NIST SP 800-81-2, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final>; IETF RFC 8499, DNS Terminology —
  <https://www.rfc-editor.org/info/rfc8499>

### NET-DDOS-005 Amplification Sources Are Monitored, and Outbound Traffic Volume Is Detected

- **Requirement:** The environment monitors its outbound traffic volume and the
  distribution of traffic across protocols, with an alert on an abnormal increase in
  outbound volume that is not explained by a known activity, and the alert identifies
  the internal source of the increase.
- **Security Objective:** An amplification attack launched from the environment is
  detected quickly, and the environment is not used as a launch platform for an
  extended period.
- **Risk:** A compromised host that begins reflecting traffic on behalf of forged
  sources produces an outbound volume pattern that differs markedly from the normal
  one. Without an alert, the organisation becomes an unwitting participant and its
  address space is blocklisted.
- **Applicability:** Applies to every environment with internet connectivity.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that outbound traffic volume is collected per source host and per
     protocol, and that the collection point is inside the environment's edge. See
     [Network Traffic Monitoring](network-traffic-monitoring.md) for the collection
     requirements.
  2. Confirm the alert rules exist for an abnormal increase in outbound volume and for
     an unusual ratio of outbound to inbound traffic, and record their names and
     thresholds.
  3. Confirm that the alerts identify the internal source, so that the responder can
     act on the host rather than only on the aggregate.
  4. Confirm that a baseline for the normal outbound profile exists, and that the
     thresholds are expressed relative to it rather than as absolute rates, because an
     absolute rate that suits a quiet segment is meaningless on a busy one.
  5. Review the alert records for the review period and confirm the alerts were
     triaged.
- **Expected Result:** Outbound traffic is monitored per source with baseline-relative
  alerts that identify the source, and the alerts are triaged.
- **Evidence:** The collection configuration, the alert rules with their thresholds,
  the baseline, and the triage records.
- **Remediation:** Implement the missing alerts relative to the documented baseline,
  and confirm that the alert carries the source identity. Where the collection point
  aggregates by segment rather than by host, raise the granularity for the segments
  that host internet-facing services.
- **References:** IETF RFC 4732, Section 3 —
  <https://www.rfc-editor.org/info/rfc4732>; NIST SP 800-92, Guide to Computer Security
  Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-DDOS-006 The Mitigation Path Does Not Remove Legitimate Traffic, and Its Effect Is Measured

- **Requirement:** The mitigation's behaviour on legitimate traffic is measured under
  attack-like conditions, the measured effect on legitimate users — the request
  success rate, the latency and the error rate — is recorded, and the mitigation is
  configured so that the effect falls within the organisation's stated tolerance.
- **Security Objective:** The mitigation preserves service for legitimate users while
  the attack continues.
- **Risk:** Mitigation that discards traffic by source or by signature blocks the
  legitimate users whose traffic resembles the attack's. A mitigation that reduces
  latency for some and increases it for others makes the service's own monitoring
  unreliable, and a mitigation that triggers on a threshold set from a single peak
  discards legitimate traffic during the busiest period of the day.
- **Applicability:** Applies to every environment that contracts or operates
  mitigation. The tolerance for the effect on legitimate traffic is a business
  decision that must be recorded.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the effect of the mitigation on legitimate traffic has been measured
     — during an exercise, a game day, or a provider report — and that the record
     states the conditions, the measured success rate, the latency and the error rate.
  2. Confirm that the organisation has stated its tolerance for the degradation, and
     that the measured effect is within it.
  3. Confirm the mitigation's thresholds are not based on a single observed peak, and
     that they are reviewed when the baseline changes.
  4. Confirm that the mitigation's exclusions are documented, and that they do not
     create a permanent hole through which the protected service can be attacked at
     full volume.
- **Expected Result:** The effect on legitimate traffic has been measured, is within
  the stated tolerance, and the thresholds are baseline-derived.
- **Evidence:** The measurement record, the stated tolerance, the threshold
  configuration and its derivation, and the exclusions documentation.
- **Remediation:** Perform the measurement through the provider's exercise capability
  or an agreed load-test window, record the result, and set the thresholds from the
  baseline rather than from a single peak. Where the measured effect exceeds the
  tolerance, narrow the mitigation's scope or move the burden to the application.
- **References:** IETF RFC 4732, Section 3.2 —
  <https://www.rfc-editor.org/info/rfc4732>; NIST SP 800-115, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-DDOS-007 Behaviour Under Attack and Under Failover Is Defined, and the Backup Path Is Not Equally Attackable

- **Requirement:** The environment's behaviour during an active attack is defined for
  each internet-facing service — whether it fails open to the upstream mitigation, fails
  closed to an error response, or degrades — and where a backup path exists, that path
  is reached over an uplink that is not subject to the same attack, and the failover
  behaviour under attack is documented and has been exercised.
- **Security Objective:** An attack on the primary path does not remove the
  organisation's ability to serve its users or to recover.
- **Risk:** A backup path that shares the primary's uplink, the same provider or the
  same address block is attacked at the same time. A failover that has been exercised
  only under normal conditions fails under attack conditions, because the control
  plane that performs the failover is itself saturated or because the shared dependency
  is unavailable.
- **Applicability:** Applies to every environment with a documented availability
  requirement and a backup path. An environment with no backup path records the
  failover element of this control as not applicable with a justification.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the behaviour under attack is defined for each service, and that the
     definition states what the service does while the mitigation is engaged and how
     the organisation knows which state it is in.
  2. For each backup path, record the uplink, the provider, the address block and the
     path to the control plane, and identify any element shared with the primary.
  3. Confirm that the shared elements are protected as critical assets and monitored
     explicitly, or that the backup path is genuinely independent.
  4. Confirm that a failover exercise has been performed with the mitigation engaged,
     or that the organisation has recorded why this was not performed and the residual
     risk that carries.
  5. Confirm that the organisation's decision about accepting a degraded service in
     exchange for continued availability is recorded with the accountable owner.
- **Expected Result:** The behaviour under attack is defined, the shared elements
  between the primary and backup paths are identified and controlled, and the failover
  behaviour under attack has been exercised or the residual risk is recorded.
- **Evidence:** The behaviour definition, the path dependency analysis, the exercise
  record, and the accepted-risk record where applicable.
- **Remediation:** Define the behaviour under attack per service and record it as an
  operational decision. For each shared element, either remove the dependency or
  protect and monitor it explicitly. Where the environment cannot afford a genuinely
  independent path, record the residual risk with an owner and a review date.
- **References:** NIST SP 800-34 Rev. 1, Contingency Planning Guide for Federal
  Information Systems, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>; IETF RFC 4732, Section 3.5 —
  <https://www.rfc-editor.org/info/rfc4732>

### NET-DDOS-008 Attack Conditions Are Detected, Escalated and Documented in a Runbook With a Named Contact List

- **Requirement:** The environment detects the conditions that indicate an active
  attack — an abnormal rise in inbound traffic, a rise in error rates, a rise in
  latency, or the exhaustion of a resource — and raises an alert; a runbook states the
  steps to follow, the decision to escalate, and the contacts for the upstream provider,
  the hosting provider and the relevant national computer emergency response team; the
  runbook is exercised at a defined interval; and the contacts are verified as current.
- **Security Objective:** The response to an attack begins within a known interval, by a
  person who knows what to do and whom to call.
- **Risk:** The detection and the response are separate failures. Detection without a
  tested response produces an alert nobody acts on; a runbook without a verified
  contact list produces a delay measured in hours while a provider's telephone queue
  is navigated. Both are common, and both are preventable.
- **Applicability:** Applies to every environment with an internet-facing service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the detection conditions exist as alert rules with named
     destinations. On nginx, the `limit_req_status` and `limit_conn_status`
     directives set the status returned when a limit is reached, and the alert
     configuration that consumes the error log is defined separately; `nginx -T`
     prints the effective configuration and requires read access to the configuration
     files.
  2. Confirm the runbook exists, names the roles rather than individuals where
     possible, and states the decision to escalate, the trigger for that decision and
     the expected mitigation time.
  3. Confirm the contact list includes the upstream provider's escalation path, the
     hosting or network provider's abuse contact, and the national computer emergency
     response team for the jurisdiction the environment operates in.
  4. Confirm the contacts were verified within the defined interval, and that the
     account credentials the runbook requires are current and stored so that the
     on-call responder can obtain them during an incident.
  5. Confirm the runbook has been exercised at the defined interval, and review the
     most recent exercise record for the actions that were slow or missing.
- **Expected Result:** The attack conditions are detected and alerted, the runbook is
  complete and current, its contacts are verified, and it has been exercised
  recently.
- **Evidence:** The alert rule list, the runbook, the contact verification record, the
  credential availability confirmation, and the exercise record.
- **Remediation:** Implement the missing detection rules, complete and exercise the
  runbook, and verify the contact list and the credentials the runbook relies on.
  Where the exercise identified a slow or missing step, correct it and re-exercise
  rather than recording the gap.
- **References:** NIST SP 800-61 Rev. 3, Incident Response Recommendations and
  Considerations for Cybersecurity Risk Management —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-92, Guide to Computer
  Security Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>; IETF RFC
  8782, Distributed Denial-of-Service Open Threat Signaling (DOTS) Signal Channel
  Specification — <https://www.rfc-editor.org/info/rfc8782>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-DDOS-001 | Upstream Volumetric Mitigation Is Contracted, and Its Activation Path Is Known and Timed | Required | NOT-TESTED | | | | |
| NET-DDOS-002 | Capacity Headroom Is Measured Against a Documented Baseline | Required | NOT-TESTED | | | | |
| NET-DDOS-003 | Application-Layer Resource Consumption Is Bounded at the Application | Required | NOT-TESTED | | | | |
| NET-DDOS-004 | The Environment Does Not Operate an Open Resolver or Another Amplifier | Required | NOT-TESTED | | | | |
| NET-DDOS-005 | Amplification Sources Are Monitored, and Outbound Traffic Volume Is Detected | Recommended | NOT-TESTED | | | | |
| NET-DDOS-006 | The Mitigation Path Does Not Remove Legitimate Traffic, and Its Effect Is Measured | Recommended | NOT-TESTED | | | | |
| NET-DDOS-007 | Behaviour Under Attack and Under Failover Is Defined, and the Backup Path Is Not Equally Attackable | Recommended | NOT-TESTED | | | | |
| NET-DDOS-008 | Attack Conditions Are Detected, Escalated and Documented in a Runbook With a Named Contact List | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-34 Rev. 1, _Contingency Planning Guide for Federal Information Systems_
  (2010) — <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-81-2, _Secure Domain Name System (DNS) Deployment Guide_ (2021) —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_
  (2008) — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- IETF RFC 4732, _Internet Denial-of-Service Considerations_ (2007) —
  <https://www.rfc-editor.org/info/rfc4732> — IETF Trust legal provisions
- IETF RFC 8499, _DNS Terminology_ (2018) —
  <https://www.rfc-editor.org/info/rfc8499> — IETF Trust legal provisions
- IETF RFC 8782, _Distributed Denial-of-Service Open Threat Signaling (DOTS) Signal
  Channel Specification_ (2020) —
  <https://www.rfc-editor.org/info/rfc8782> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
