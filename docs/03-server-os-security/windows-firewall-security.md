# Windows Firewall Security

## Metadata

- **Checklist ID:** WND-FW
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows servers and workstations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The Windows Firewall is the host's enforcement point for the network policy: it decides
which inbound and outbound connections are permitted, on which profile, and on which
interface. A firewall that is disabled, that defaults to allow, or whose rules have never
been reviewed is a firewall that enforces nothing.

This checklist states the requirements for the configuration and operation of the Windows
Firewall with Advanced Security, including the default posture, the profile configuration,
the rule set, the logging, the connection security rules and the IPsec policy.

## 2. Scope

**In scope**

- The default inbound and outbound action
- The configuration of the domain, private and public profiles
- The review of the inbound and outbound rules
- The firewall logging
- The connection security rules
- The IPsec policy
- The monitoring of the firewall

**Out of scope**

- The network path to the host — see
  [02 · Network Security](../02-network-security/index.md)
- The host hardening baseline — see
  [General Server Hardening](server-hardening.md)
- The remote administration protocol — see
  [Server Remote Administration](server-remote-administration.md)

## 3. Applicability

Every control applies to every Windows host in the environment. A host that is a member of
a domain receives its firewall policy through Group Policy; a standalone host receives it
through the local firewall policy. The effective settings are read from the host.

## 4. Prerequisites

- **Access required:** the effective firewall policy, the Group Policy objects that apply
  to the host, the firewall rule set, the IPsec policy, and the firewall logs.
- **Permissions:** administrative privilege on every in-scope host.
- **Preparation:** record the operating system version and the network profile in use on
  each host.
- **Authorisation:** all verification procedures are passive. Where a control requires a
  test connection, it is marked active and requires written authorisation.

### Verification safety

All controls are passive. No control changes a configuration value or restarts a service.

## 5. Security Checklist

### WND-FW-001 The Default Action Is Deny Inbound and Allow Outbound

- **Requirement:** The default inbound action is block, and the default outbound action
  is allow, for all three profiles, and no profile defaults to allow inbound.
- **Security Objective:** A connection that is not explicitly permitted is not
  established.
- **Risk:** A default inbound action of allow means that every port that is not blocked
  is reachable, and the host's exposure is defined by what has been forgotten rather than
  by what has been chosen. The default deny posture is the single most important
  setting in the firewall.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective firewall profile settings from the local firewall policy or the
     Group Policy result.
  2. Confirm that the default inbound action is block for the domain, private and public
     profiles.
  3. Confirm that the default outbound action is allow for all three profiles, or that
     outbound is restricted where the organisation's policy requires it.
  4. Record the effective values and the source of the policy.
- **Expected Result:** The default inbound action is block for all three profiles.
- **Evidence:** The firewall profile listing and the policy source.
- **Remediation:** Set the default inbound action to block for all three profiles, and
  apply the change through Group Policy or the local firewall policy.
- **References:** NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; CIS Benchmarks, Microsoft Windows
  Server, Windows Firewall — <https://www.cisecurity.org/cis-benchmarks>

### WND-FW-002 The Firewall Is Enabled on All Profiles

- **Requirement:** The Windows Firewall is enabled for the domain, private and public
  profiles, and no profile is disabled.
- **Security Objective:** The host is protected by the firewall regardless of the network
  it is attached to.
- **Risk:** A firewall that is disabled on one profile is disabled on the network that
  uses that profile, and a host that is moved to a different network is protected only
  if the firewall follows it. A disabled profile is usually the result of a
  troubleshooting step that was never reversed.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective firewall state from the local firewall policy or the Group Policy
     result.
  2. Confirm that the firewall is enabled for the domain, private and public profiles.
  3. Confirm that the profile assigned to the active network connection is one on which
     the firewall is enabled.
  4. Record the effective state and the active profile.
- **Expected Result:** The firewall is enabled on all three profiles, and the active
  profile is protected.
- **Evidence:** The firewall state listing and the active profile.
- **Remediation:** Enable the firewall on the disabled profile, and apply the change
  through Group Policy or the local firewall policy.
- **References:** NIST SP 800-53 Rev. 5, SC-7, Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Benchmarks, Microsoft Windows
  Server, Windows Firewall — <https://www.cisecurity.org/cis-benchmarks>

### WND-FW-003 Inbound and Outbound Rules Are Reviewed and Justified

- **Requirement:** Every inbound and outbound firewall rule is reviewed, and each rule
  permits only the traffic that the host's role requires, and the rule set is reconciled
  against the service inventory.
- **Security Objective:** The host's exposure is defined by deliberate decisions rather
  than by accumulated rules.
- **Risk:** A rule set that is never reviewed accumulates rules that no longer
  correspond to a service, and a rule that permits a port that no service uses is a rule
  that permits an attacker who arrives on that port. A rule that permits a port to
  everyone when it should be restricted to a source is a rule that exposes the service
  to the entire network.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Export the firewall rule set from the local firewall policy or the Group Policy
     result.
  2. Review each inbound rule and confirm that it corresponds to a service in the
     service inventory, and that the permitted source, destination and port match the
     service's requirement.
  3. Review each outbound rule and confirm that it is required.
  4. Confirm that no rule permits all ports or all addresses where a narrower rule
     would suffice.
  5. Record the review result, including the rules that are removed or narrowed.
- **Expected Result:** Every rule is justified, and the rule set matches the service
  inventory.
- **Evidence:** The rule set export and the review record.
- **Remediation:** Remove or narrow the rules that are not justified, and apply the
  change through Group Policy or the local firewall policy. Apply the change with a
  tested rollback.
- **References:** NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; CIS Benchmarks, Microsoft Windows
  Server, Windows Firewall — <https://www.cisecurity.org/cis-benchmarks>

### WND-FW-004 Firewall Logging Is Enabled and Reviewed

- **Requirement:** Firewall logging is enabled for dropped and allowed packets on all
  three profiles, the log is stored in a location with sufficient capacity, and the log
  is reviewed at a defined interval.
- **Security Objective:** The firewall produces a record of the traffic it has handled.
- **Risk:** A firewall with no logging enforces a policy that cannot be verified, and an
  incident on a host with no firewall log cannot be reconstructed. A log that is never
  reviewed is a log that does not detect.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the effective firewall logging configuration from the local firewall policy
     or the Group Policy result.
  2. Confirm that logging is enabled for dropped and allowed packets on all three
     profiles.
  3. Confirm that the log file path, size limit and location are adequate for the
     organisation's retention period.
  4. Confirm that the log is reviewed at a defined interval, and review the review
     records for the period.
- **Expected Result:** Firewall logging is enabled on all profiles, and the log is
  reviewed.
- **Evidence:** The logging configuration and the review records.
- **Remediation:** Enable logging on the profiles where it is disabled, and adjust the
  log size and location. Schedule the review with a named owner.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WND-FW-005 Connection Security Rules Enforce Authentication and Encryption

- **Requirement:** Connection security rules require authentication and, where the
  organisation's policy requires it, encryption for the traffic classes that the
  baseline identifies, and the rules are applied to the profiles in scope.
- **Security Objective:** Traffic between hosts is authenticated and protected in
  transit.
- **Risk:** A connection security rule that is not configured leaves the traffic
  unauthenticated, and an attacker who can position themselves on the network can
  intercept or modify it. A rule that authenticates but does not encrypt protects
  against impersonation but not against eavesdropping.
- **Applicability:** Applies to every Windows host where the organisation's policy
  requires connection security.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the connection security rules from the local firewall policy or the Group
     Policy result.
  2. Confirm that the rules cover the traffic classes identified in the baseline.
  3. Confirm that each rule requires authentication, and that encryption is required
     where the policy requires it.
  4. Confirm that the rules are applied to the profiles in scope, and that the
     authentication method is recorded.
- **Expected Result:** Connection security rules enforce authentication and encryption
  for the required traffic classes.
- **Evidence:** The connection security rule listing and the baseline.
- **Remediation:** Create or modify the connection security rules to require
  authentication and encryption, and apply them through Group Policy.
- **References:** NIST SP 800-53 Rev. 5, SC-8, Transmission Confidentiality and
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-77 Rev. 1,
  Guide to IPsec VPNs — <https://csrc.nist.gov/pubs/sp/800/77/r1/final>

### WND-FW-006 IPsec Policy Is Configured and Consistent

- **Requirement:** The IPsec policy is configured with a defined key exchange method,
  a defined authentication method, and a defined set of cryptographic algorithms, and
  the policy is consistent across the hosts that communicate using it.
- **Security Objective:** IPsec provides a consistent and verifiable level of
  protection.
- **Risk:** An IPsec policy that is inconsistent between hosts fails to establish a
  security association, and the traffic falls back to plaintext. A policy that permits
  weak algorithms provides the appearance of protection without the substance.
- **Applicability:** Applies to every Windows host where IPsec is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Read the IPsec policy from the local firewall policy or the Group Policy result.
  2. Confirm that the key exchange method, the authentication method and the
     cryptographic algorithms are defined and meet the organisation's cryptographic
     standard.
  3. Confirm that the policy is consistent across the hosts that communicate using it,
     by comparing the effective policy on representative hosts.
  4. Confirm that weak algorithms are not permitted.
- **Expected Result:** The IPsec policy is configured, consistent and meets the
  cryptographic standard.
- **Evidence:** The IPsec policy listing and the comparison result.
- **Remediation:** Configure the IPsec policy to meet the cryptographic standard, and
  ensure consistency across the hosts. Apply the change through Group Policy.
- **References:** NIST SP 800-77 Rev. 1, Guide to IPsec VPNs —
  <https://csrc.nist.gov/pubs/sp/800/77/r1/final>; RFC 4301, Security Architecture for the
  Internet Protocol — <https://www.rfc-editor.org/info/rfc4301>

### WND-FW-007 Firewall Configuration and Activity Are Monitored

- **Requirement:** Changes to the firewall configuration and anomalous firewall activity
  are monitored, and the monitoring produces an alert that reaches a named destination.
- **Security Objective:** A change to the firewall or an attack against it is detected.
- **Risk:** A firewall whose configuration changes are not monitored can be disabled
  or weakened without anyone knowing, and a firewall whose activity is not monitored
  cannot be used to detect an attack.
- **Applicability:** Applies to every Windows host.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that monitoring exists for changes to the firewall configuration, and
     record the rule names and thresholds.
  2. Confirm that monitoring exists for anomalous firewall activity, including a high
     rate of dropped packets and connections to unexpected destinations.
  3. Confirm that the alerts reach a named destination, and review the alert records
     for the period.
  4. Confirm that the time source for the host is synchronised.
- **Expected Result:** Firewall configuration and activity are monitored with alerts
  that are triaged.
- **Evidence:** The monitoring rule list, the alert records, and the time
  synchronisation status.
- **Remediation:** Implement the missing monitoring rules, and add a review of the
  monitoring coverage to the change procedure for the firewall.
- **References:** NIST SP 800-53 Rev. 5, SI-4, System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-61 Rev. 3, Incident
  Response Recommendations and Considerations for Cybersecurity Risk Management —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-FW-001 | The Default Action Is Deny Inbound and Allow Outbound | Required | NOT-TESTED | | | | |
| WND-FW-002 | The Firewall Is Enabled on All Profiles | Required | NOT-TESTED | | | | |
| WND-FW-003 | Inbound and Outbound Rules Are Reviewed and Justified | Required | NOT-TESTED | | | | |
| WND-FW-004 | Firewall Logging Is Enabled and Reviewed | Required | NOT-TESTED | | | | |
| WND-FW-005 | Connection Security Rules Enforce Authentication and Encryption | Required | NOT-TESTED | | | | |
| WND-FW-006 | IPsec Policy Is Configured and Consistent | Required | NOT-TESTED | | | | |
| WND-FW-007 | Firewall Configuration and Activity Are Monitored | Recommended | NOT-TESTED | | | | |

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
| Total controls | 7 |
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
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-77 Rev. 1, _Guide to IPsec VPNs_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/77/r1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- CIS Benchmarks, _Microsoft Windows Server_ —
  <https://www.cisecurity.org/cis-benchmarks> — proprietary member-gated
- RFC 4301, _Security Architecture for the Internet Protocol_ —
  <https://www.rfc-editor.org/info/rfc4301> — IETF Trust legal provisions
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
