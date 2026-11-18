# Linux Firewall Security

## Metadata

- **Checklist ID:** LNX-FW
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Linux servers
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The host firewall is the last network control on the host: it restricts which
services a remote party may reach, and it does so independently of the
network's firewall. A host firewall that is absent or misconfigured leaves
services exposed that the network firewall was never asked to protect, and a
host that is moved between networks carries its exposure with it.

## 2. Scope

**In scope**

- The default policy of the host firewall
- The review of the firewall rules
- Connection tracking and stateful handling
- Zone and interface assignment
- Firewall logging and its forwarding
- IPv4 and IPv6 parity
- Service-specific rules
- Change control and monitoring of the firewall

**Out of scope**

- The network firewall — see the network security domain
- The SSH service's source restriction — see
  [Linux SSH Security](linux-ssh-security.md), control LNX-SSH-007
- The mandatory access control policy — see
  [Linux Mandatory Access Control](linux-mandatory-access-control.md)

## 3. Applicability

Every control applies to every Linux server. Controls that depend on the
firewall implementation state that dependency, because the available commands,
file paths and configuration formats differ between nftables, iptables,
firewalld, ufw and the cloud provider's host agent.

## 4. Prerequisites

- **Access required:** administrative privilege on every in-scope server, and
  read access to the firewall configuration and its rules.
- **Permissions:** read access to the effective ruleset and the configuration
  files; on firewalld systems, read access to the zone and service definitions.
- **Preparation:** record the firewall implementation in use, the distribution
  and version of each server, and the services the host runs.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. No control changes a rule or restarts the firewall.

## 5. Security Checklist

### LNX-FW-001 The Default Policy Is Deny

- **Requirement:** The default policy of the host firewall is to drop inbound
  traffic that is not explicitly permitted, and the default policy is applied to
  every interface and to every zone.
- **Security Objective:** A service that is not explicitly permitted is not
  reachable.
- **Risk:** A default-allow policy permits every service on the host, including
  services that were installed by a package and never intended to be exposed.
  The default policy is the single most important setting of the firewall.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the default policy. On nftables systems, `nft list ruleset` reports
     the chains and their policies; on iptables systems, `iptables -L -n -v`
     reports them; on firewalld systems, `firewall-cmd --get-default-zone` and
     `firewall-cmd --zone=<zone> --list-all` report them. The commands require
     read access to the firewall state.
  2. Confirm that the default policy for the inbound chain is drop or reject,
     and not accept.
  3. Confirm that the default policy is applied to every interface and to every
     zone, and that no interface is assigned to a zone whose default is accept.
  4. Confirm that the default policy survives a reboot, by checking the
     configuration file.
  5. Confirm that the default policy cannot be changed by an unprivileged user.
- **Expected Result:** The default policy is drop, it is applied to every
  interface and zone, and it survives a reboot.
- **Evidence:** The ruleset, the zone assignment and the configuration file.
- **Remediation:** Set the default policy to drop, assign every interface to a
  zone whose default is drop, and persist the configuration. Apply the change
  with a rollback, because a wrong default policy can lock every administrator
  out.
- **References:** NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall
  Policy, Section 4 — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP
  800-53 Rev. 5, SC-7, Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-FW-002 The Firewall Rules Are Reviewed

- **Requirement:** Every firewall rule is required by a documented service, and
  every rule that is not required is removed, and the ruleset is reviewed at a
  defined interval.
- **Security Objective:** The ruleset contains only the rules the host needs.
- **Risk:** A ruleset that is never reviewed accumulates rules that were added
  for a temporary need and never removed, and a rule that is no longer needed
  is a rule that exposes a service that is no longer intended to be exposed.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective ruleset and count the rules.
  2. For each rule, confirm the service it permits, the source and destination
     addresses, the port and the protocol, and the documented requirement.
  3. Record the rules that have no documented requirement, and remove them.
  4. Confirm that the ruleset is versioned, and that a change to it requires
     review.
  5. Confirm that the ruleset is reviewed at a defined interval, and that the
     review is recorded.
- **Expected Result:** Every rule is required and documented, and the ruleset is
  reviewed.
- **Evidence:** The ruleset, the requirement record and the review record.
- **Remediation:** Remove the rules that have no requirement, and document the
  remaining ones. Apply the change with a rollback, because removing a rule can
  interrupt a service.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-53 Rev. 5, CM-6,
  Configuration Settings —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-FW-003 Connection Tracking Is Configured

- **Requirement:** The firewall uses connection tracking to permit the return
  traffic of established connections, and the connection tracking table is sized
  for the host's load, and the tracking is not disabled.
- **Security Objective:** Return traffic is permitted only for connections the
  host initiated.
- **Risk:** A firewall without connection tracking must permit all return
  traffic, which widens the exposure. A tracking table that is too small drops
  legitimate connections under load, and a tracking table that is disabled
  removes the stateful behaviour entirely.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the ruleset uses connection tracking. On nftables systems,
     `ct state` appears in the rules; on iptables systems, `-m state` or
     `-m conntrack` appears.
  2. Confirm that the tracking table is sized for the host's load, by checking
     the configured maximum against the expected connection count.
  3. Confirm that the tracking is not disabled, and that no rule bypasses it.
  4. Confirm that the tracking parameters are applied at boot.
  5. Confirm that the tracking table is monitored for exhaustion.
- **Expected Result:** Connection tracking is in use, sized for the load, and
  monitored.
- **Evidence:** The ruleset, the tracking configuration and the monitoring.
- **Remediation:** Enable connection tracking, size the table for the load, and
  monitor it. Apply the change with a rollback, because a tracking change can
  affect every connection.
- **References:** NIST SP 800-41 Rev. 1, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-53 Rev. 5, SC-7,
  Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-FW-004 Interfaces Are Assigned to the Correct Zone

- **Requirement:** Every network interface is assigned to a zone whose policy
  matches the trust level of the network it connects to, and no interface is
  left in the default zone by accident.
- **Security Objective:** The policy applied to an interface matches the network.
- **Risk:** An interface that is assigned to the wrong zone applies the wrong
  policy, and an interface that is left in the default zone applies a policy
  that was chosen for a different network. The most common case is a management
  interface that is left in the public zone.
- **Applicability:** Applies to every Linux server that uses zones, and to every
  server that does not, by recording the equivalent interface grouping.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. List the interfaces and their zone assignment. On firewalld systems,
     `firewall-cmd --get-active-zones` reports them; on other systems, the
     equivalent interface grouping is recorded.
  2. Confirm that every interface is assigned to a zone, and that no interface
     is left unassigned.
  3. Confirm that the zone's policy matches the trust level of the network the
     interface connects to.
  4. Confirm that the assignment survives a reboot.
  5. Confirm that a change to the assignment requires review.
- **Expected Result:** Every interface is assigned to the correct zone, and the
  assignment survives a reboot.
- **Evidence:** The zone assignment, the interface inventory and the
  configuration.
- **Remediation:** Assign each interface to the correct zone, and persist the
  assignment. Apply the change with a rollback, because a zone change can
  affect every connection on the interface.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-53 Rev. 5, SC-7,
  Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-FW-005 Firewall Events Are Logged and Forwarded

- **Requirement:** The firewall logs dropped and rejected packets, and the log
  is forwarded to the central store, and the forwarding is verified to be
  operating.
- **Security Objective:** A network event that the firewall blocks is detected.
- **Risk:** A firewall that does not log produces no evidence of the traffic it
  blocked, and a log that is not forwarded is lost when the host is
  compromised. The log is the only record of the traffic the firewall saw.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that logging is enabled for dropped and rejected packets, by
     checking the ruleset for a logging rule or a log target.
  2. Confirm that the log is forwarded to the central store, and that the
     forwarding is verified to be operating.
  3. Confirm that the log records the source and destination addresses, the
     port, the protocol and the action.
  4. Confirm that the log is protected from modification by an unprivileged
     user.
  5. Confirm that the log is reviewed at a defined interval.
- **Expected Result:** Firewall events are logged, forwarded and reviewed.
- **Evidence:** The ruleset, the log configuration and the forwarding
  verification.
- **Remediation:** Enable logging, forward the log to the central store, and
  schedule the review. Where forwarding is not available, review the local log
  at a shorter interval and record the reason.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-53 Rev. 5, AU-6,
  Audit Review, Analysis, and Reporting —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-FW-006 IPv6 Rules Match IPv4 Rules

- **Requirement:** The firewall applies the same policy to IPv6 as it does to
  IPv4, and every rule that exists for IPv4 has an equivalent for IPv6, and
  ICMPv6 is permitted only as required by RFC 4890.
- **Security Objective:** A service that is not reachable over IPv4 is not
  reachable over IPv6.
- **Risk:** A firewall that is configured for IPv4 only leaves IPv6 open, and
  a host that has an IPv6 address is reachable over IPv6 by any attacker who
  knows it. The most common case is a service that is protected over IPv4 and
  exposed over IPv6.
- **Applicability:** Applies to every Linux server that has an IPv6 address.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm whether the host has an IPv6 address. `ip -6 addr` reports the
     addresses and requires no administrative privilege.
  2. Where the host has an IPv6 address, read the IPv6 ruleset. On nftables
     systems, `nft list ruleset` includes the `ip6` family; on iptables systems,
     `ip6tables -L -n -v` reports them.
  3. Confirm that the default policy for IPv6 matches the default policy for
     IPv4.
  4. Confirm that every rule that exists for IPv4 has an equivalent for IPv6.
  5. Confirm that ICMPv6 is permitted only as required by RFC 4890, and that
     no other ICMPv6 traffic is permitted.
- **Expected Result:** The IPv6 policy matches the IPv4 policy, and ICMPv6 is
  permitted only as required.
- **Evidence:** The IPv4 and IPv6 rulesets.
- **Remediation:** Replicate the IPv4 ruleset for IPv6, and restrict ICMPv6 to
  the types RFC 4890 requires. Apply the change with a rollback, because an
  IPv6 rule change can affect every connection.
- **References:** NIST SP 800-119, Guidelines for the Secure Deployment of IPv6 —
  <https://csrc.nist.gov/pubs/sp/800/119/final>; IETF RFC 4890,
  Recommendations for Filtering ICMPv6 Messages in Firewalls —
  <https://www.rfc-editor.org/info/rfc4890>

### LNX-FW-007 Service-Specific Rules Are Scoped

- **Requirement:** Every rule that permits a service restricts the source
  addresses to those that need the service, and the destination port is the
  service's own port, and the rule is not broader than the service requires.
- **Security Objective:** A service is reachable only from the parties that
  need it.
- **Risk:** A rule that permits a service from any source permits it from
  every host on every network the host is attached to, and a rule that permits
  a range of ports permits services that were never intended to be exposed.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective ruleset and identify the rules that permit a service.
  2. For each rule, confirm the source addresses, the destination port and the
     protocol, and the service it permits.
  3. Confirm that the source addresses are restricted to those that need the
     service, and that no rule permits a service from any source.
  4. Confirm that the destination port is the service's own port, and that no
     rule permits a range of ports.
  5. Confirm that the rule is not broader than the service requires.
- **Expected Result:** Every service rule is scoped to the required sources and
  ports.
- **Evidence:** The ruleset and the service inventory.
- **Remediation:** Restrict the source addresses and the ports to those the
  service requires. Apply the change with a rollback, because a rule change can
  interrupt a service.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-53 Rev. 5, AC-4,
  Information Flow Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LNX-FW-008 Firewall Changes Are Authorised and Monitored

- **Requirement:** Every change to the firewall is made through a process that
  identifies the person who made it and can be reversed, and the effective
  ruleset is compared against the baseline at a defined interval.
- **Security Objective:** A change to the firewall is attributable, reversible
  and detected.
- **Risk:** A firewall that is changed directly on the host leaves no history
  that can be reconstructed and cannot be reversed quickly during an incident,
  and a change that is not detected becomes the new baseline.
- **Applicability:** Applies to every Linux server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a change process exists for the firewall, and that it
     identifies the person who made the change and the person who reviewed it.
  2. Select three changes from the period and confirm that each has an author,
     a reviewer and a deployment record.
  3. Confirm that the deployed ruleset matches the recorded source, by
     comparing the running ruleset with the configuration management system's
     record.
  4. Confirm that a comparison runs at a defined interval, and that the result
     is delivered to a person who can act on it.
  5. Confirm that a change to the ruleset is detected, and that the detection
     produces a review.
- **Expected Result:** Every change is authorised and monitored, and a change is
  detected and reviewed.
- **Evidence:** The change process, the change record, the configuration
  comparison and the review record.
- **Remediation:** Move the firewall configuration under a change process with
  authorisation and review, and schedule the comparison. Where a change is made
  during an incident, record it retrospectively with the reason and the approver.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-53 Rev. 5, CM-3,
  Configuration Change Control —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LNX-FW-001 | The Default Policy Is Deny | Required | NOT-TESTED | | | | |
| LNX-FW-002 | The Firewall Rules Are Reviewed | Required | NOT-TESTED | | | | |
| LNX-FW-003 | Connection Tracking Is Configured | Required | NOT-TESTED | | | | |
| LNX-FW-004 | Interfaces Are Assigned to the Correct Zone | Required | NOT-TESTED | | | | |
| LNX-FW-005 | Firewall Events Are Logged and Forwarded | Required | NOT-TESTED | | | | |
| LNX-FW-006 | IPv6 Rules Match IPv4 Rules | Required | NOT-TESTED | | | | |
| LNX-FW-007 | Service-Specific Rules Are Scoped | Required | NOT-TESTED | | | | |
| LNX-FW-008 | Firewall Changes Are Authorised and Monitored | Required | NOT-TESTED | | | | |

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

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-119, _Guidelines for the Secure Deployment of IPv6_ (2011) —
  <https://csrc.nist.gov/pubs/sp/800/119/final> — US Government public domain
- IETF RFC 4890, _Recommendations for Filtering ICMPv6 Messages in Firewalls_ (2007) —
  <https://www.rfc-editor.org/info/rfc4890> — IETF Trust legal provisions

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
