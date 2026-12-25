# Intrusion Detection and Prevention Security

## Metadata

- **Checklist ID:** NET-IDSIPS
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that operate a network intrusion detection or prevention sensor
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Intrusion detection and prevention is the capability that observes the traffic the
network admits and acts on it. This checklist verifies that the capability is real:
that a monitoring point exists for the traffic that matters, that it is placed where
it can actually observe that traffic, that its rule set is current and appropriate to
the environment, that the sensor itself is not an unprotected way in, and that the
alerts it produces reach a human who can act on them.

The controls distinguish three things that are routinely conflated. A sensor may be
**deployed**, meaning the appliance is installed and powered. It may be **effective**,
meaning the monitoring point observes the traffic it is meant to observe and the rule
set recognises the protocols in use. And the **response** may be **closed-loop**,
meaning an alert reaches a named responder who triages it and feeds the outcome back
into the rule set. A control set that verifies only deployment passes in an environment
where the sensor is fed by the wrong port, the rule set has been disabled by a
false-positive storm, or the alerts are delivered to an unmonitored mailbox.

The controls also distinguish **detection** from **prevention**. An inline device that
is operating in detection-only mode, or that is failing open, provides no prevention
whatsoever while appearing in the architecture diagram to do so. Because an inline
device is in the traffic path, its failure behaviour is an availability risk as well as
a security one, and that risk is assessed explicitly rather than assumed away.

## 2. Scope

**In scope**

- The deployment model of each monitoring point and the traffic it is intended to cover
- Sensor placement relative to the traffic it is meant to observe
- Rule set currency, environment-specific tuning and false-positive management
- Management-plane protection and individual attribution for the sensor and its console
- Detection-only versus inline prevention, and the availability effect of inline placement
- Traffic decryption for inspection and the data handling that follows from it
- Signature and policy update cycles for the sensor
- Alert routing, triage and the feedback loop into rule tuning
- Logging, retention and evidence integrity for the events the sensor produces

**Out of scope**

- The segmentation the sensor observes — see
  [Network Segmentation and Isolation](network-segmentation.md)
- Firewall rule bases, their review and their logging — see
  [Firewall Security](firewall-security.md)
- Hardening of network appliances generally — see
  [Network Device Security](network-device-security.md)
- Host-level detection and response, and endpoint hardening — see
  [17 · Endpoint Security](../17-endpoint-security/index.md)
- General log collection, retention and SIEM operation — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- The security of the applications the sensor inspects — see
  [04 · Web Application Security](../04-web-application-security/index.md)
- Data protection obligations generally, which are assessed in
  [11 · Data Privacy & Protection](../11-data-privacy-security/index.md)

## 3. Applicability

Every control applies wherever the organisation claims an intrusion detection or
prevention capability, including where that capability is delivered as a cloud flow-log
service rather than as an appliance.

Controls that depend on the deployment model state that dependency explicitly. A span
or tap sensor cannot prevent, cannot see traffic that never crosses the mirrored link,
and cannot decrypt content it is not positioned to terminate. An inline device can
prevent but introduces an availability dependency. A flow-log analyser reports
connection metadata only, and any control that depends on payload inspection does not
bind for it.

Three controls bind only in particular circumstances, and are recorded as not
applicable with a written justification where the condition does not hold: the
placement-observation control (NET-IDSIPS-002) where no sensor is deployed, the
privacy control (NET-IDSIPS-005) where the sensor never decrypts or terminates content,
and the inline-availability control (NET-IDSIPS-004) where every sensor operates
detection-only.

## 4. Prerequisites

- **Access required:** the monitoring-point inventory and network diagram, read access
  to the sensor's configuration and rule set, read access to the sensor's console and
  management interfaces, read access to the sensor's event output, and the alert and
  triage records for the review period.
- **Permissions:** read access in a network-operations or security-operations role is
  sufficient for the configuration and record review. Reading the sensor's local log
  directory requires membership of the group that owns it, which on a Suricata
  deployment is the group that owns `/var/log/suricata` and is normally not the
  unprivileged operator account. Any procedure that generates traffic towards a
  monitored service, that replays a capture, or that deliberately induces a fault in an
  inline device requires the additional privileges stated in the relevant control.
- **Preparation:** classify every monitoring point before assessing — passive span or
  tap, inline, or flow-log based — and record the platform and software version of
  each, because the verification commands are version-specific. Where a capture file is
  to be replayed, prepare a sanitised copy under the organisation's data-handling
  procedure before the assessment begins.
- **Authorisation:** the latency and fault-injection step in NET-IDSIPS-004 is an
  **active** check. It requires written authorisation naming the inline device, the
  test window, the maximum acceptable latency and the abort conditions, and it must be
  performed in a maintenance window. Do not run it without that authorisation.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-IDSIPS-001 | Passive documentation and configuration review | No |
| NET-IDSIPS-002 | Passive configuration review, with an optional read-only capture on the sensor's own copy of the traffic | No |
| NET-IDSIPS-003 | Passive configuration and record review | No |
| NET-IDSIPS-004 | Passive configuration review; the latency and fault-injection step in the procedure is active | Yes, if the active step is run — a maintenance window is required |
| NET-IDSIPS-005 | Passive configuration and record review | No |
| NET-IDSIPS-006 | Passive configuration review, plus offline replay of a sanitised capture | No |
| NET-IDSIPS-007 | Passive configuration and file review | No |
| NET-IDSIPS-008 | Passive record review | No |
| NET-IDSIPS-009 | Passive configuration and file review | No |

All controls other than step 4 of NET-IDSIPS-004 are passive: they read
configuration, files and records, and they change nothing. The capture taken on the
sensor's own interface in NET-IDSIPS-002 is read-only and observes a copy of traffic
the sensor already receives; it generates nothing on any monitored segment. The replay
in NET-IDSIPS-006 is performed offline against a capture file and never touches the
network.

Step 4 of NET-IDSIPS-004 is the exception. It measures the latency an inline device
adds and, in a maintenance window, induces a fault to confirm the device's failure
behaviour. The fault-injection step degrades availability of the traffic passing
through the device and must have a defined abort condition and a rollback that restores
the device within the window. Notify the monitoring team and the system owner before
the window so that the resulting alert is attributed rather than escalated as an
incident.

## 5. Security Checklist

### NET-IDSIPS-001 The Deployment Model and the Monitoring Scope Are Defined and Documented

- **Requirement:** The organisation records, for every monitoring point, whether it
  operates as a passive span or tap sensor, as an inline device in the traffic path,
  or as a cloud flow-log analyser, and records the traffic scope each point covers —
  the segments, VLANs or uplinks for a span sensor, the link for an inline device, the
  address space and subnets for a flow-log analyser. Every segment in the environment
  is either covered by a named monitoring point or recorded as an accepted, justified
  gap.
- **Security Objective:** The visibility the organisation believes it has corresponds to
  a monitoring point that observes that traffic, so that coverage can be reasoned
  about rather than assumed.
- **Risk:** A sensor is installed and reported as covering the network while it
  observes a single VLAN or a single uplink. A flow-log analyser is treated as a full
  intrusion detection system when it reports connection metadata and no payload at
  all. Both failures produce an accurate-looking coverage claim and no detection
  capability behind it.
- **Applicability:** Applies to every environment with a declared intrusion detection
  or prevention capability.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the monitoring-point inventory and the network diagram. For each entry,
     record the device type, the platform and the software version, and the deployment
     model. On a Suricata 6.x or later host, `suricata -V` prints the build information
     and version and requires no privilege beyond read access to the binary.
  2. Record the traffic scope of each point: for a span sensor the source interfaces
     and VLANs mirrored to it, for an inline device the link it is inserted into, for a
     flow-log analyser the virtual private cloud, the subnets and the network
     interfaces from which records are delivered.
  3. Confirm that the recorded scope matches the device configuration. On Cisco IOS,
     IOS-XE and NX-OS, `show monitor session all` lists each switching port analyzer
     session with its source interface, its source VLAN filter, its direction and its
     destination interface; the command requires read access in an operational role
     and is not disruptive. On a cloud platform, `aws ec2 describe-flow-logs
     --flow-log-ids <identifier>` returns the traffic type, the filter and the record
     destination, and needs read access on the flow-logs action only.
  4. Compare the union of the recorded scopes against the segment list for the
     environment. Record every segment with no coverage, together with the reason it
     is not covered and the compensating control, if any.
  5. Confirm that each recorded classification matches the device's present
     behaviour. A device in the traffic path that is running in detection-only mode is
     not providing prevention, and a span sensor cannot prevent regardless of its
     configuration.
- **Expected Result:** Every monitoring point is classified as passive, inline or
  flow-log based; each has a named traffic scope that matches its configuration; every
  segment is either covered or recorded as a justified gap; and no point is credited
  with a capability it is not providing.
- **Evidence:** The monitoring-point inventory, the network diagram, the
  `show monitor session all` output or the `describe-flow-logs` output for each point,
  and the coverage-gap register.
- **Remediation:** Add a monitoring point for each uncovered segment, or record the
  gap with the compensating control that covers it. Where a flow-log analyser is
  credited with detection capability it cannot deliver, either move the claim to the
  metadata it actually provides or deploy a sensor in the path. Correcting the
  inventory is a documentation change and carries no availability risk.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 (Firewall Policy) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-115, Technical Guide
  to Information Security Testing and Assessment —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-IDSIPS-002 The Sensor Is Placed So That It Observes the Traffic It Is Intended to Observe

- **Requirement:** The sensor is attached so that it receives the traffic it is
  intended to monitor. The mirrored port carries the correct source VLANs and
  directions, the inline device sits on the path rather than beside it, and the
  flow-log path covers the address space in scope. This is confirmed by observing
  traffic at the sensor rather than by reading a diagram, and the traffic classes the
  sensor still cannot observe are recorded.
- **Security Objective:** The sensor's coverage is demonstrated, so that a change to
  the mirroring configuration, the cabling or the routing that removes traffic from
  the sensor's view is detected rather than absorbed silently.
- **Risk:** A mirror session configured for ingress only does not see responses. A
  span source list that omits one uplink leaves one segment unobserved. An inline
  device cabled in parallel rather than in series, or whose bypass relay has failed
  open, produces a sensor that is installed, healthy, reporting statistics and blind.
  Each of these is invisible in a diagram and in the sensor's own status.
- **Applicability:** Applies to every passive sensor and every inline device in
  scope. Does not bind to a flow-log analyser, whose coverage is determined by the
  recording configuration rather than by a physical tap.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Identify the traffic the sensor is expected to observe and the tap or mirror that
     feeds it.
  2. Confirm the mirroring configuration. On Cisco IOS, IOS-XE and NX-OS,
     `show monitor session all` displays the source interface, the source VLAN
     filter, the direction and the destination interface for each session; read
     access in an operational role is sufficient. Confirm that the direction matches
     the traffic being monitored and that every intended source VLAN appears in the
     session.
  3. Confirm that traffic actually arrives at the sensor by capturing on the sensor's
     own interface. On Linux, `tcpdump -i <tap-interface> -c 50 -nn -e` reads the
     first 50 frames and exits without modifying them; it requires read access to the
     interface, which in practice means membership of the capture group or root on
     the sensor host. On Windows, `pktmon start --capture --pkt-size 0 --file-name
     sensor.etl` followed by `pktmon stop` captures on the host and requires
     administrator privilege in the local Administrators group. Both captures are
     read-only and neither generates traffic.
  4. Confirm that the sensor's own counters advance over the same period. On
     Suricata 6.x or later, `suricata -T -c /etc/suricata/suricata.yaml` validates
     the configuration, prints the number of rules that loaded successfully and the
     enabled protocol decoders, and exits without starting the sensor; it requires
     read access to the configuration and rule files and no privilege beyond that.
  5. For an inline device, confirm it is in the path. On Cisco IOS, IOS-XE and NX-OS,
     `show interfaces <interface> | include line protocol|rate|drop` displays the
     interface state and the rate and drop counters; an interface that is
     administratively down, or a device whose bypass relay has failed open, shows no
     traffic counters. Read access in an operational role is sufficient.
  6. Record the traffic classes the sensor still cannot observe, including traffic
     that never crosses the mirrored link, content it cannot decrypt, and traffic
     routed around the inline device.
- **Expected Result:** Traffic generated on each monitored segment is observed at the
  sensor in the expected direction; the mirror configuration names every intended
  source; an inline device shows traffic counters on the interfaces it is supposed
  to carry; and the residual blind spots are recorded.
- **Evidence:** The `show monitor session all` output, the capture file or its
  summary, the `suricata -T` output, the interface counter output for inline
  devices, and the blind-spot record.
- **Remediation:** Correct the mirror session's source list and direction, or move
  the sensor to a link that carries the traffic. An inline device that is not in the
  path is re-cabled under change control in a maintenance window, because inserting a
  device into a live path is itself an availability risk. Record any traffic class
  that cannot be covered with the compensating control that covers it.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-115, Technical Guide
  to Information Security Testing and Assessment —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-IDSIPS-003 The Management Plane of the Sensor Is Protected and Administrative Actions Are Attributable

- **Requirement:** The sensor's console and management interfaces are reachable only
  from a designated administrative network segment over an encrypted channel, individual
  named accounts are used with role-based privilege and no shared or default
  administrator account remains enabled, and every administrative action — login,
  session, rule or policy change, configuration export — is logged with the account,
  the time and the source address, and those records are written to a store that the
  sensor's own administrative accounts cannot alter.
- **Security Objective:** The sensor cannot be used as a foothold, and the actions taken
  on it during and after an incident are attributable to a named individual.
- **Risk:** A sensor console reachable from a general user network is a privileged
  system: it can usually see all traffic, and on an inline device it can be placed in
  detection-only mode or have its rule set emptied. A shared administrator account
  removes attribution, so a change made during an incident cannot be attributed and an
  insider cannot be identified. Audit records written to the sensor's own disk and
  deleted by the same account that made the change provide no assurance.
- **Applicability:** Applies to every sensor and every sensor management interface,
  including the console, the management API and the update agent.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the management interfaces are not exposed beyond the administrative
     segment. On Cisco IOS, IOS-XE and NX-OS, `show ip access-lists` shows the list
     applied to the management interface and `show running-config | include aaa` shows
     the authentication configuration; both require read access in an operational
     role. On a Suricata 6.x or later host, capture interfaces are set in the
     `af-packet` section and log/management outputs in the `outputs` sections of
     `/etc/suricata/suricata.yaml`; confirm the
     file's mode and owner with `stat -c '%a %U %G' /etc/suricata/suricata.yaml`,
     which prints the octal mode and the owning user and group and requires read
     access to the file's directory.
  2. Confirm that administrative access is encrypted and that the transport is
     protected end to end. On a Suricata host, `grep -E '^\\s*host_key' -A2
     /etc/suricata/suricata.yaml` shows the configured SSH host key path; the
     corresponding private key must be readable only by the account that owns the
     sensor service.
  3. Confirm that individual accounts are used. `last -n 50` lists the most recent
     logins with the account name and the source address, and distinguishes a console
     login from a remote one; read access to the accounting database is required. On
     Cisco IOS, IOS-XE and NX-OS, `show users` displays the connected administrative
     users with their usernames and source addresses and requires read access in an
     operational role.
  4. Confirm that no default, shared or emergency administrator account remains
     enabled. Review the account list on the sensor and on any network device that
     forwards to it.
  5. Confirm that administrative actions are logged. On a Linux sensor the operating
     system records interactive logins and privilege transitions in
     `/var/log/auth.log` on Debian-family distributions and in `/var/log/secure` on
     Red Hat-family distributions; `sudo tail -n 200 /var/log/auth.log` displays the
     most recent entries and requires root or membership of the `adm` group.
     Confirm that rule updates, configuration changes and console sessions appear in
     that record, and that the operating system's audit subsystem is enabled with
     `auditctl -l`, which lists the loaded rules and requires administrative
     privilege.
  6. Confirm that the administrative audit trail is not stored only on the sensor. The
     record must be shipped to the central log store described in NET-IDSIPS-009,
     and the shipping configuration must be verifiable — on Suricata 6.x or later, the
     `outputs` section of `/etc/suricata/suricata.yaml` names the destinations.
- **Expected Result:** The management interfaces are restricted to the administrative
  segment and reachable only over an encrypted channel; every administrative session
  is attributable to a named account and is recorded with a source address and a
  timestamp; no shared or default account is enabled; and the administrative record
  is shipped to a store the sensor's own accounts cannot alter.
- **Evidence:** The access list and authentication configuration for the management
  interface, the account list, the `last` output, the authentication log excerpt, the
  `auditctl -l` output, and the shipping configuration for the administrative record.
- **Remediation:** Apply an access list that permits the management interface only
  from the administrative segment, and confirm the rule order places the deny before
  any broad permit. Replace shared accounts with individually named accounts and
  remove default and emergency accounts. Ship the administrative record to the central
  store and verify by correlating a test administrative session in the central store
  against the sensor's own log. The changes affect only the management path, but a
  mistake in the access list locks administrators out; apply them with a tested
  rollback and from a management session that is already established.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-92, Guide to Computer
  Security Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-IDSIPS-004 Detection and Prevention Modes Are Selected Deliberately and the Availability Effect of Inline Inspection Is Assessed

- **Requirement:** For every sensor the organisation records whether it operates in
  detection-only mode or in prevention mode, the mode is enforced by configuration
  rather than by operator assumption, and for any inline device the behaviour on
  sensor overload, on sensor failure and on power loss is defined and recorded. The
  latency and the effect on legitimate traffic of the inline device are measured
  before the device is relied upon for prevention.
- **Security Objective:** The organisation knows whether it can stop an attack or only
  observe it, and does not rely on a prevention device whose failure removes the
  availability of the traffic it inspects.
- **Risk:** An inline device configured in detection-only mode is believed to block
  attacks and does not. A device that fails closed converts a network event into a
  total outage for the traffic it carries. A device that fails open provides no
  prevention at all while appearing in the architecture to provide it. An inline
  device that adds unacceptable latency is bypassed by applications, which restores
  the blind spot the device was deployed to remove.
- **Applicability:** Applies to every sensor. The failure-behaviour and latency
  requirements bind to inline devices; for a detection-only sensor only the mode
  declaration and the enforcement of that mode bind.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Record the operating mode of each sensor. In a Suricata 6.x or later deployment,
     a rule with the action `alert` generates an event and takes no action, whereas
     the actions `drop` and `reject` require inline operation to have any effect; a
     rule set containing blocking actions that is loaded by a passive sensor produces
     alerts and no enforcement. Inspect the merged rule set at
     `/var/lib/suricata/rules/suricata.rules` and count the rules by action;
     `suricata --list-app-layer-protos` prints the application-layer parsers
     compiled into the running binary and requires read access to the binary only.
  2. Confirm that the mode is enforced by configuration and not by operator practice.
     On a Cisco ASA in inline intrusion prevention mode, `show running-config |
     include fail-open` returns the configured behaviour when the inspection engine
     cannot process traffic; the command requires read access in an operational role
     and is not disruptive. Where the device is deployed through a bypass relay,
     confirm the relay's state on loss of power from the relay's own configuration or
     its physical design.
  3. Establish the latency baseline from outside the environment. On Linux,
     `curl -o /dev/null -s -w 'connect=%{time_connect} ttfb=%{time_starttransfer}
     total=%{time_total}\n' https://<endpoint>/` prints the connection, first-byte
     and total times for one request and needs no privilege beyond outbound network
     access; on Windows PowerShell,
     `Measure-Command { Invoke-WebRequest -Uri https://<endpoint>/ -UseBasicParsing }`
     returns the elapsed time for one request.
  4. **Active step, maintenance window only.** Repeat the measurement above with the
     inline device in the path, then place the inline device into its defined fault
     state using the procedure in the manufacturer's documentation and observe the
     effect on the same requests. Record the latency added, the error rate observed
     and the behaviour on fault. Abort the test and restore the device if the
     latency exceeds the authorised bound or the traffic fails to recover. Rollback
     is the device's own bypass or maintenance mode followed by a re-run of step 3.
  5. Confirm what the device can and cannot inspect over TLS. TLS 1.3 as specified
     in RFC 9846 removes static RSA and static Diffie-Hellman key exchange and
     encrypts the server's certificate message, so a sensor that merely observes the
     traffic cannot derive the session keys and cannot decrypt the content; only a
     device that terminates the session can inspect the plaintext, and it must then
     present a certificate the client accepts. Determine the negotiated version and
     cipher suite of a representative connection with `openssl s_client -connect
     <host>:<port> -servername <name> -tls1_3`, which prints `Protocol : TLSv1.3` and
     the negotiated cipher, and with `-tls1_2`, which prints `Protocol : TLSv1.2`.
     The `s_client` utility is part of OpenSSL 1.1.1 and later; it opens a connection
     and reads the handshake without completing a request.
  6. Confirm that the inspection device does not reintroduce the weaknesses catalogued
     in RFC 7457. Confirm that the certificate the client validates still satisfies
     the service identity rules in RFC 9525, and that the client-side deployment
     complies with the TLS implementation guidance in NIST SP 800-52 Rev. 2 (under review), which
     requires TLS 1.2 with approved cipher suites and requires TLS 1.3 support.
- **Expected Result:** Each sensor's mode is recorded and enforced by configuration;
  each inline device has a defined and recorded failure behaviour that has been
  observed under test; the latency the inline device adds is measured against a
  defined bound; and the set of protocols the device can inspect is documented,
  including the fact that observed TLS 1.3 traffic cannot be decrypted without
  terminating the session.
- **Evidence:** The mode record and the rule set action counts, the failure-behaviour
  configuration, the latency measurements before and after, the fault-injection
  record with the authorisation reference, and the `openssl s_client` output for the
  representative connections.
- **Remediation:** Where the recorded mode does not match the intent, change the
  configuration and record the change; moving a sensor from detection-only to
  prevention changes its behaviour on every alert and must be agreed with the
  service owner first. Where an inline device fails closed on a condition that can be
  triggered by an attacker, change it to fail open or add a narrowly scoped bypass
  for the affected traffic, and record the resulting residual risk. Where the device
  adds unacceptable latency, reduce the inspection depth or exclude the affected
  traffic, and record the exclusion.
- **References:** IETF RFC 9846, TLS 1.3 —
  <https://www.rfc-editor.org/info/rfc9846>; IETF RFC 7457, Summarizing Known
  Attacks on TLS and DTLS — <https://www.rfc-editor.org/info/rfc7457>; NIST SP 800-52
  Rev. 2 (under review), Guidelines for TLS Implementations —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-IDSIPS-005 Traffic Decrypted for Inspection Is Handled Under an Explicit Privacy and Retention Policy

- **Requirement:** Where the sensor decrypts or terminates traffic content, or captures
  payload, the organisation documents what is decrypted, on which traffic, on what
  basis, who may access the decrypted content, how long it is retained and whether it
  is written to persistent storage at all. The sensor is configured so that decrypted
  content is not persisted beyond that documented requirement, and the inspection
  trust anchor is issued from an organisation-controlled authority and is scoped to
  the hosts that require it.
- **Security Objective:** Content that the organisation intercepts for security
  purposes is handled no less carefully than the content it was protecting, and the
  inspection capability does not become a concentration of sensitive data.
- **Risk:** An inline inspection appliance that decrypts every TLS session and stores
  the plaintext creates a copy of the organisation's most sensitive traffic in a place
  that is usually less protected than the applications that produced it. The
  inspection trust anchor, once issued and installed on clients, can be used by any
  holder of it to impersonate any service to any client. Content retained beyond the
  documented period becomes an asset for an attacker who compromises the sensor.
- **Applicability:** Binds to any sensor that decrypts, terminates or captures payload.
  Where the sensor performs no content decryption, the control is recorded as not
  applicable with a written justification. The wider data-protection obligations are
  assessed in
  [11 · Data Privacy & Protection](../11-data-privacy-security/index.md).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify whether the sensor decrypts, terminates or captures payload, and record
     the traffic classes involved. On a Suricata 6.x or later host, the `libhtp`
     section of `/etc/suricata/suricata.yaml` controls HTTP parsing and logging
     behaviour, and the `outputs` section controls what is written; read access to
     the configuration is sufficient and no privilege beyond that is needed.
  2. Confirm that the inspection trust anchor is issued from an organisation-
     controlled authority and is not a certificate issued by a public certification
     authority. `openssl x509 -in <certificate-file> -noout -issuer -subject -dates`
     prints the issuer, the subject and the validity period of the certificate and
     needs read access to the file only. Confirm that the anchor is installed only on
     the hosts that require inspection, and that its private key is readable only by
     the inspection service account.
  3. Confirm that decrypted content is not persisted beyond the documented
     requirement. In the `outputs` section of the Suricata configuration, confirm
     that the event log output lists only the record types the policy permits — the
     `types` list under the `eve-log` output — and that request body logging is not
     enabled beyond the agreed scope. The default event log is written to
     `/var/log/suricata/eve.json`.
  4. Confirm the access path to any stored content is restricted and audited. On
     Linux, `ls -ld /var/log/suricata` shows the mode and owner of the directory and
     `getfacl /var/log/suricata/eve.json` reports the effective access control list;
     the latter requires the `acl` package to be installed and read access to the
     file.
  5. Confirm that any raw packet capture is held on a separate encrypted store with
     its own retention period, and that the capture files used for offline replay are
     sanitised before they are copied to an assessment workstation.
  6. Confirm that the documented policy states the categories of content decrypted,
     the legal or contractual basis for each, the individuals or roles with access,
     the retention period, and the deletion mechanism, and that it is dated and
     approved.
- **Expected Result:** The organisation holds an approved policy that names what is
  decrypted and on what basis; the inspection anchor is organisation-controlled and
  scoped; the sensor writes only the record types the policy permits; and stored
  content has a defined retention period and a restricted, audited access path.
- **Evidence:** The approved decryption and retention policy, the certificate chain
  output from `openssl x509`, the `outputs` and `libhtp` configuration excerpts, the
  directory and access-control listing for the log store, and the inventory of
  capture files with their locations and retention.
- **Remediation:** Where content is persisted without a documented basis, stop
  persisting it, restrict the existing store to the minimum privileged group and
  delete the material that falls outside the retention period under the approved
  procedure. Where the inspection anchor has been issued to hosts that do not need
  it, withdraw it from those hosts. Re-issuing an inspection anchor is disruptive
  to every client that trusts it and must be coordinated with the service owners,
  because clients that validate certificate identity strictly will reject the
  replacement.
- **References:** IETF RFC 9846, TLS 1.3 —
  <https://www.rfc-editor.org/info/rfc9846>; IETF RFC 7457, Summarizing Known
  Attacks on TLS and DTLS — <https://www.rfc-editor.org/info/rfc7457>; IETF RFC 9525,
  Service Identity in TLS — <https://www.rfc-editor.org/info/rfc9525>

### NET-IDSIPS-006 The Rule Set Reflects the Environment's Protocols and Applications, and False Positives Are Managed by a Defined Process

- **Requirement:** The deployed rule set contains the protocol decoders and
  application-layer parsers required to inspect the protocols the environment
  actually uses, the rules that describe the organisation's own traffic reflect that
  traffic rather than a generic default, and every false positive is handled by a
  documented triage, suppression and expiry process rather than by an administrator
  disabling a rule or a rule set.
- **Security Objective:** The rule set distinguishes real hostile activity from the
  organisation's legitimate activity, and does so without being progressively
  disabled by the very noise it generates.
- **Risk:** A rule set that does not decode the protocols in use cannot detect
  attacks carried in them, which produces a confident but empty monitoring capability.
  A rule set tuned for generic traffic produces a high false-positive rate on the
  organisation's own protocols, and the usual response to a high false-positive rate
  is to disable the rules, which removes the detection capability silently and leaves
  no record of the gap.
- **Applicability:** Applies to every sensor with a rule set.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm that the sensor can decode the protocols in use. On Suricata 6.x or
     later, `suricata --list-app-layer-protos` prints the application-layer protocol
     parsers compiled into the running binary, including HTTP, TLS, DNS, SMB, SSH,
     SMTP and FTP where present; the output must cover every application the
     environment runs over cleartext or inspected traffic. The command requires read
     access to the binary only and generates no traffic.
  2. Confirm that the deployed rule set matches the recorded policy. On a Suricata
     deployment, `suricata-update list-enabled-rules` prints the rulesets that are
     enabled for update and `suricata-update list-sources` prints the configured
     sources; both read the updater's state directory and require no privilege beyond
     read access, and neither contacts the network.
  3. Exercise the rule set against known-good traffic without touching the network.
     Replay a sanitised capture through the sensor offline with `suricata -r
     /path/to/capture.pcap -c /etc/suricata/suricata.yaml -l /tmp/sensor-replay`;
     the command reads the capture file, writes its output to the specified log
     directory and never opens a network interface, and it requires read access to
     the capture and write access to the output directory. Review the resulting
     `eve.json` for alerts that would have blocked legitimate traffic.
  4. Count the alerts raised on the known-good traffic and, for each, record the
     signature identifier, the count and whether the rule would have taken a blocking
     action. A rule set that raises many alerts on legitimate traffic is not tuned
     for this environment regardless of its signature content.
  5. Confirm that every suppression is recorded with an owner, a reason and an
     expiry date, in the local rule file under `/etc/suricata/rules/` or in the
     suppression list referenced by the rule set. Confirm that no suppression
     predates the last rule set update without a recorded re-examination.
  6. Confirm that the tuning process has an owner and a review interval, and that
     the rule set is not edited in place on a running sensor without a versioned
     source of truth.
- **Expected Result:** Every protocol in use has a decoder in the running sensor;
  the rule set that is deployed corresponds to the recorded policy; the replay of
  known-good traffic produces a count of false positives that has been reviewed and
  accepted; and every suppression carries an owner, a reason and an expiry.
- **Evidence:** The `suricata --list-app-layer-protos` output, the
  `suricata-update list-enabled-rules` output, the replay output and the false
  positive count, the suppression list with owners and expiry dates, and the tuning
  procedure document.
- **Remediation:** Enable the missing protocol decoders, or deploy a sensor that
  supports them, and confirm that the rules that depend on those decoders now
  evaluate. Where the replay shows that legitimate traffic triggers rules, suppress
  the specific signature with a recorded owner and an expiry date, or narrow the rule
  to the protocol and port actually in use; do not disable the rule set. Re-test with
  a second capture after each change, since a narrow suppression frequently shifts the
  alert to a neighbouring rule.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment — <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-41 Rev. 1,
  Section 3.2 (Firewall Policy) — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-IDSIPS-007 Signatures and Policies Are Current and Applied on a Defined Update Cycle

- **Requirement:** The sensor's signature and policy content is updated from its
  upstream source on a defined interval, each update is validated before it is applied,
  a failed update cannot leave the sensor running an empty or partial rule set, and
  the update history is retained. The interval is set by the organisation with reference
  to the rate at which new attack content is published and to the business tolerance
  for an undetected new attack.
- **Security Objective:** The rule set does not decay into a set of rules that
  describe attacks the organisation already patched, and a failed update is a visible
  event rather than a silent loss of detection.
- **Risk:** A rule set that is never updated, or that is updated by an ad hoc manual
  action that nobody checks, provides a false sense of currency. An update that is
  applied and then fails to load leaves the sensor with no rules and no alerts, which
  is indistinguishable from a quiet week unless the update outcome is checked.
- **Applicability:** Applies to every sensor with an upstream rule feed or a
  locally maintained policy set.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Confirm that the update interval is defined and that the schedule is actually
     running. On a Suricata deployment, the updater writes
     `/var/lib/suricata/update.log`; read the file and confirm the most recent
     successful run against the defined interval. Read access to the updater's state
     directory is sufficient.
  2. Confirm the age of the deployed rule set. `ls -l /var/lib/suricata/rules/`
     displays the timestamp of the merged rule set; a file older than the defined
     interval indicates that the cycle has lapsed. The command requires read access
     to the directory.
  3. Confirm that the update is validated before it is promoted. Fetch and merge the
     new content into a staging directory, then validate it with `suricata -T -c
     <staged-ruleset>`; the command loads the rule set, reports the number of rules
     that loaded successfully and exits with a non-zero status on error, and it does
     not start the sensor.
  4. Confirm that the running sensor still has a working rule set after the update.
     `suricata -T -c /etc/suricata/suricata.yaml` must report the rules as loaded
     successfully and exit with status zero. Run it before the sensor is restarted
     with the new rule set; if it fails, the sensor keeps the previous rule set.
  5. Confirm that the update outcome is monitored. A failed update must raise an
     alert, not merely write a line to a log file that nobody reads. Confirm the
     alert route in the monitoring pipeline and confirm that a test update failure
     raised it.
  6. Confirm that the previous rule set is retained so that the update can be
     reverted, and that the retention period of the update history matches the
     organisation's record-keeping requirement.
- **Expected Result:** A defined interval exists, the most recent successful update
  falls within it, updates are validated before promotion, a failed validation
  leaves the previous rule set in place, and a failed update raises an alert.
- **Evidence:** The update log, the timestamp and size of the merged rule set, the
  `suricata -T` output before and after the update, the alert raised by the test
  update failure, and the retained previous rule sets.
- **Remediation:** Schedule the update as a recurring operational task with a named
  owner, and add a check that compares the age of the deployed rule set against the
  interval. Where an update breaks the rule set, restore the previous merged rule
  set from the retained copy and restart the sensor, then raise the failure for
  analysis. Where an update introduces a large increase in false positives, revert
  first and adjust afterwards, because a rule set that stops the sensor delivering
  alerts is worse than one that is a week old.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment — <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-41 Rev. 1,
  Section 3.2 (Firewall Policy) — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-IDSIPS-008 Alerts Are Routed, Triaged and Feed Back Into Rule Tuning

- **Requirement:** Every event the sensor raises is delivered to the monitoring
  pipeline, alerts are triaged against a documented priority and severity scheme in
  which every priority has a named responder and a target acknowledgement time, each
  triage decision is recorded, and recurring false positives are fed back into the
  rule set through the suppression process in NET-IDSIPS-006 rather than being
  closed without a recorded cause.
- **Security Objective:** An alert results in a decision by a person, and the pattern
  across those decisions improves the detection capability instead of being lost.
- **Risk:** An alert that reaches a mailbox nobody watches is the same as no sensor
  at all. An alert that reaches the responder but has no severity scheme produces
  alert fatigue, and the fatigue appears first as the highest-severity alerts being
  ignored. A false positive closed without a recorded cause is a detection gap that
  will be rediscovered during the next incident.
- **Applicability:** Applies to every sensor that produces alerts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the routing path and that it is delivering. On a Suricata 6.x or later
     deployment, the `outputs` section of `/etc/suricata/suricata.yaml` names the
     destinations and the default event log is written to `/var/log/suricata/eve.json`;
     each event record carries an `alert` object with the `signature`, the
     `signature_id` and a `severity`. `tail -n 1 /var/log/suricata/eve.json` prints
     the most recent record and requires read access to the log file and to the
     directory, which on a hardened deployment is not granted to the unprivileged
     operator account. Confirm that the forwarding agent is running and that records
     appear in the central store for the same sensor and the same period.
  2. Confirm that the severity mapping from the sensor's own severity values to the
     organisation's priority scheme is documented, that every priority has a named
     responder and a target acknowledgement time, and that the responder is able to
     reach the sensor's configuration and to issue a suppression.
  3. Confirm that triage decisions are recorded. Select a sample of alerts from the
     review period and confirm that each has a recorded classification, a recorded
     disposition and a named analyst, and that the disposition is one of the defined
     values.
  4. Confirm the feedback loop. Count the alerts closed as false positive over the
     review interval and confirm that each one produced either a suppression with an
     owner and an expiry, a change to the rule set, or a recorded decision not to act
     with the reason. An alert closed as a false positive with no downstream entry is
     a gap in the control.
  5. Confirm that at least one alert that was actionable during the period was
     escalated and that the escalation reached the responder within the target
     acknowledgement time.
  6. Confirm that the volume of alerts the sensor produces is within the range the
     responder can process. Record the daily alert count and compare it with the
     responder's stated capacity; a daily count that exceeds capacity is a tuning
     failure under NET-IDSIPS-006, not a responder failure.
- **Expected Result:** Every sensor event reaches the monitoring pipeline; every
  priority has a named responder and an acknowledgement target; every triaged alert
  has a recorded classification and disposition; every false positive has a
  downstream entry in the suppression or rule set; and the alert volume is
  compatible with the responder's capacity.
- **Evidence:** The routing configuration, an `eve.json` excerpt, a sample of triage
  records with their dispositions, the count of false positives closed without a
  downstream entry, the daily alert volume against the responder's capacity, and the
  record of the actionable alert and its escalation time.
- **Remediation:** Route the sensor's output to a queue with a monitored consumer
  rather than to a mailbox, and alert when the queue age or depth exceeds the
  threshold. Where the false-positive count is high, work the suppression backlog
  rather than raising the threshold. Where the volume exceeds capacity, treat it as
  a tuning defect and return it to NET-IDSIPS-006; the capacity number is a
  consequence of the rule set, not a reason to widen the severity threshold.
- **References:** NIST SP 800-61 Rev. 3, Incident Response Recommendations —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-92, Guide to Computer
  Security Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-IDSIPS-009 Sensor Events Are Logged with Defined Retention and Evidence Integrity

- **Requirement:** Sensor events are written to a store that is separate from the
  sensor, retained for a period that is defined and at least as long as the
  incident-response and legal requirements that apply, timestamped from a trusted
  time source, and protected so that the record cannot be altered or deleted without
  detection. Where the sensor's events may be relied on as evidence in a formal
  investigation, the store is write-once and its integrity is verified on a defined
  cycle.
- **Security Objective:** The events survive the compromise or the replacement of the
  sensor, and their integrity and timestamp can be demonstrated afterwards.
- **Risk:** Events held only on the sensor are lost exactly when they are most needed,
  because the sensor is the first thing an attacker with network access will
  disable. A sensor whose clock has drifted produces a record whose ordering cannot
  be relied on during an investigation. A log store that the sensor's administrator
  can edit provides no assurance at all, because the same person could remove the
  record of their own access.
- **Applicability:** Applies to every sensor that produces events. The retention
  period is dictated by the incident-response process and by the legal and
  contractual obligations that apply to the organisation, and is therefore not
  optional. The write-once store, the hash verification and the alerting on
  deletion are required where the sensor's events may be relied on as evidence in a
  formal investigation, and recommended elsewhere.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm the destination store and that the sensor's events are shipped there
     rather than remaining only on the sensor. Confirm the retention setting that
     applies to the destination: for a shipped event log this is the index lifecycle
     policy in the central store, and for a locally retained log it is the rotation
     and deletion configuration.
  2. Confirm time synchronisation. The sensor's events must carry timestamps from a
     trusted source. On a Linux host, `timedatectl status` prints the system clock
     state and whether it is synchronised; on a host running chrony,
     `chronyc tracking` prints the reference time and the last measured offset and
     `chronyc sources -v` prints each time source with its state, where the `^` marker
     identifies the selected source. Both commands require no privilege and neither
     changes the clock. Record the measured offset, which for a sensor feeding a
     correlation system should be a small fraction of a second.
  3. Confirm that the log store's write path is one-way from the sensor's point of
     view and that deletion is detected. Confirm whether file-integrity monitoring
     is enabled with `auditctl -l`, which lists the loaded audit rules and requires
     administrative privilege, and confirm that the rule set covers the event log
     file and its directory.
  4. Confirm that the integrity of the record is verifiable. Compute and store the
     digest of the event log with `sha256sum /var/log/suricata/eve.json`, which
     prints the digest and the file name and requires read access to the file; store
     the digest outside the sensor so that the comparison is meaningful.
  5. Confirm that the retention period is at least as long as the period in which an
     incident may be discovered and investigated, and that the period is recorded
     against the incident-response process rather than against a vendor default.
  6. Confirm that the events the sensor produces are sufficient for the investigations
     the organisation expects to run: confirm that the event record carries the
     source and destination addresses, the ports, the protocol, the timestamp, the
     sensor identity and the rule or signature identifier.
- **Expected Result:** The sensor's events are present in a separate store, the
  retention period is recorded and is at least as long as the investigation window,
  the timestamps come from a synchronised time source with a measured and small
  offset, and the record's integrity can be demonstrated rather than assumed.
- **Evidence:** The shipping configuration and the destination store's retention
  policy, the `timedatectl` or `chronyc` output with the measured offset, the
  `auditctl -l` output, the stored digest and the comparison that verifies it, and
  an event record showing the required fields.
- **Remediation:** Ship the sensor's events to the central store and confirm by
  correlating a test event in both. Configure the retention in the destination
  store to match the recorded period, and raise an alert when the stored volume
  falls below the expected rate, which indicates that logging has stopped rather
  than that the network has been quiet. Synchronise the clock and confirm the offset
  afterwards; on a sensor whose clock drifts, the events can still be correlated
  with other systems by the sensor's own sequence number, but the correlation is
  materially weaker.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-61 Rev. 3, Incident
  Response Recommendations — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-IDSIPS-001 | The Deployment Model and the Monitoring Scope Are Defined and Documented | Required | NOT-TESTED | | | | |
| NET-IDSIPS-002 | The Sensor Is Placed So That It Observes the Traffic It Is Intended to Observe | Required | NOT-TESTED | | | | |
| NET-IDSIPS-003 | The Management Plane of the Sensor Is Protected and Administrative Actions Are Attributable | Required | NOT-TESTED | | | | |
| NET-IDSIPS-004 | Detection and Prevention Modes Are Selected Deliberately and the Availability Effect of Inline Inspection Is Assessed | Required | NOT-TESTED | | | | |
| NET-IDSIPS-005 | Traffic Decrypted for Inspection Is Handled Under an Explicit Privacy and Retention Policy | Required | NOT-TESTED | | | | |
| NET-IDSIPS-006 | The Rule Set Reflects the Environment's Protocols and Applications, and False Positives Are Managed by a Defined Process | Required | NOT-TESTED | | | | |
| NET-IDSIPS-007 | Signatures and Policies Are Current and Applied on a Defined Update Cycle | Required | NOT-TESTED | | | | |
| NET-IDSIPS-008 | Alerts Are Routed, Triaged and Feed Back Into Rule Tuning | Required | NOT-TESTED | | | | |
| NET-IDSIPS-009 | Sensor Events Are Logged with Defined Retention and Evidence Integrity | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the sensors, monitoring
points, management interfaces, rule sets and log stores actually in scope, and those
explicitly excluded.

## 7. References

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-52 Rev. 2 (under review), _Guidelines for TLS Implementations_ (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_
  (2008) — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public
  domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 4732, _Internet Denial-of-Service Considerations_ (2007) —
  <https://www.rfc-editor.org/info/rfc4732> — IETF Trust legal provisions
- IETF RFC 7457, _Summarizing Known Attacks on TLS and DTLS_ (2015) —
  <https://www.rfc-editor.org/info/rfc7457> — IETF Trust legal provisions
- IETF RFC 9525, _Service Identity in TLS_ (2023) —
  <https://www.rfc-editor.org/info/rfc9525> — IETF Trust legal provisions
- IETF RFC 9846, _TLS 1.3_ (2026) —
  <https://www.rfc-editor.org/info/rfc9846> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
