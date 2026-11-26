# VPN Security

## Metadata

- **Checklist ID:** NET-VPN
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All environments that provide encrypted remote or site-to-site connectivity
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A VPN concentrates external connectivity into a single authenticated path into the
environment. That concentration is what makes it valuable to an attacker: a single
compromised credential, a weak authentication method or an over-broad tunnel split
removes the boundary for every user who connects.

This checklist verifies the properties of the VPN service itself: how identities are
authenticated, what a connected session can reach, how the tunnel is protected, and how
the VPN's own management and logs are handled.

## 2. Scope

**In scope**

- Remote access and site-to-site VPN authentication
- Per-user and per-group authorisation of tunneled resources
- Tunnel protocol selection and cryptographic parameters
- Split tunnelling policy and DNS behaviour for remote clients
- VPN concentrator management, logging and configuration management
- VPN client and concentrator software currency

**Out of scope**

- The security of the resources a VPN session reaches, which are covered by their own
  domain checklists
- Application-layer remote access such as web-based administration portals, which is
  covered by [04 · Web Application Security](../04-web-application-security/index.md)
- Zero Trust policy design as a whole — see
  [Zero Trust Network Architecture](zero-trust-network-architecture.md)

## 3. Applicability

Every control applies to any VPN service in scope. Controls that depend on the VPN's
purpose — user access, site-to-site, or partner — state that dependency, because the
correct per-session authorisation is different for a workforce user and a site-to-site
tunnel.

## 4. Prerequisites

- **Access required:** the VPN configuration, the user and group assignment record, the
  concentrator's log configuration, and the client deployment record.
- **Permissions:** read access to the concentrator configuration and the authentication
  and authorisation policy. Reviewing the session log may require access to the
  central log store rather than to the concentrator.
- **Preparation:** establish which VPN instance is in scope and whether it serves
  employees, partners, third-party suppliers or a combination, because the
  authorisation requirements differ.
- **Authorisation:** all procedures are passive. The controls are verified from
  configuration and records. No control requires connecting a test client.

### Verification safety

All controls are read-only. Where the remediation changes the tunnel's reach, the
procedure requires a pilot group and a rollback, because the VPN's reach is often
discovered only when a user cannot reach something.

## 5. Security Checklist

### NET-VPN-001 Remote Users Are Authenticated With Multi-Factor Authentication

- **Requirement:** Every remote access VPN session is authenticated with a second
  factor in addition to the user's credential, and the second factor is enforced for
  all users without an exception that is recorded, approved and time-bounded.
- **Security Objective:** Possession of a user password is not sufficient to obtain
  remote access into the environment.
- **Risk:** A remote access VPN concentrates the largest external attack surface in
  the environment. Where the only factor is a password, a credential obtained from a
  phishing campaign or a breach of another service yields direct access to internal
  resources.
- **Applicability:** Applies to every remote access VPN serving workforce users.
  Site-to-site and partner tunnels are assessed under NET-VPN-004 and NET-VPN-005.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the VPN authentication policy and the identity provider it delegates to.
     Confirm the required authentication methods and the enforcement point.
  2. Confirm the number of distinct methods actually enforced, and whether any is
     password-only.
  3. Confirm whether the second factor is resistant to phishing — a hardware token or a
     passkey with origin binding is resistant; an SMS or voice code delivered to the
     same device is not.
  4. Confirm that any exception — a break-glass account, a legacy protocol, a vendor
     integration — is individually named with an approver and a review date.
- **Expected Result:** Every remote access session requires a second factor, the
  strongest practically available factor is enforced, and every exception is named and
  time-bounded.
- **Evidence:** The authentication policy, the method configuration, the exception
  register, and sample authentication events showing the factor used.
- **Remediation:** Enforce multi-factor authentication on the VPN's identity provider
  and remove the password-only path. Roll out in stages with a pilot group and a
  rollback plan, because a blanket enforcement change locks out users whose second
  factor is not yet enrolled.
- **References:** NIST SP 800-63B-4, Section 2 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-VPN-002 VPN Access Is Granted Per User and Revoked When It Is No Longer Required

- **Requirement:** Every remote access VPN account is issued to an individual named
  user, is provisioned through the organisation's joiner, mover and leaver process, and
  is disabled when the user's employment or assignment ends.
- **Security Objective:** No VPN access exists for a person who no longer requires it, and
  every VPN session is attributable to a person rather than to a group account.
- **Risk:** Orphaned VPN accounts are a standing entry point that no one is watching,
  because no one owns them. Group or shared accounts additionally destroy attribution,
  so a session cannot be tied to the person who used it.
- **Applicability:** Applies to every remote access VPN serving workforce users.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the list of VPN accounts and reconcile it against the human resources
     leavers record for the period since the last reconciliation.
  2. Confirm each account maps to an individual named user and to a current role.
  3. Confirm the deprovisioning path — the identity provider's disable action —
     propagates to the VPN, and record the observed propagation time.
  4. Confirm that a sampled leaver's VPN account no longer authenticates, by inspecting
     the authentication log rather than attempting a login.
- **Expected Result:** Every VPN account maps to a current individual, and leavers'
  accounts are disabled through an automated path with a recorded propagation time.
- **Evidence:** The account-to-user reconciliation, the deprovisioning configuration and
  the authentication log entries showing the leaver's account disabled.
- **Remediation:** Reconcile the account list, disable the orphaned accounts, and
  connect the VPN account lifecycle to the identity provider so that deprovisioning is
  automatic rather than a separate list. Treat an account that cannot be reconciled as
  a suspected credential and disable it immediately rather than investigating it in
  place.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-63B-4, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### NET-VPN-003 A VPN Session Cannot Reach Resources That Are Not Required For The User's Role

- **Requirement:** Access to the resources available through a remote access VPN is
  bound to the user's role through a group or policy, and the resource set for each
  group is the minimum required for that group's function, with no group receiving a
  route or access-control entry that grants reachability of the whole internal address
  space.
- **Security Objective:** The reach of a compromised remote session is bounded by the
  privileges of the account that established it.
- **Risk:** The most common VPN configuration grants the remote access pool a route to
  the entire internal network. A single compromised remote session then reaches every
  host that the internal network can reach, including the management plane and the
  hypervisor and storage backends.
- **Applicability:** Applies to every remote access VPN serving workforce users.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the address pools, the group-to-pool mapping and the access-control entries
     that apply to each pool.
  2. For each remote access group, record the set of destination subnets and internal
     services the group's policy permits.
  3. Confirm that no group's permitted set is the entire internal address space, or a
     superset of another group's permitted set without a stated reason.
  4. Confirm that the management plane, the hypervisor management interfaces and the
     backup infrastructure are not reachable from any remote access group unless that
     group's function requires it.
- **Expected Result:** Each remote access group's reachable set is minimal for its
  function, and no group can reach the whole internal address space.
- **Evidence:** The group-to-pool mapping, the per-group access control, and the
  resulting reachable-subnet table.
- **Remediation:** Create a distinct pool and policy per function, and populate each
  with only the required destinations. Move the groups with broad reach to narrow pools
  first, then retire the broad pool. Roll out with a pilot group and a rollback, because
  removing a route breaks every session using that pool.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-VPN-004 Site-to-Site Tunnels Authenticate the Peer and Restrict the Reachable Subnets

- **Requirement:** Every site-to-site VPN tunnel authenticates the peer device with a
  cryptographic identity, and each direction of the tunnel permits only the specific
  subnets that the two sites' traffic exchange requires.
- **Security Objective:** A tunnel carries the traffic the two sites need and nothing
  else, and the peer at the other end is the device it claims to be.
- **Risk:** A site-to-site tunnel frequently carries a summary route for the whole
  site, so a compromise at one site yields access to everything at the other, including
  the other site's management plane.
- **Applicability:** Applies to every site-to-site tunnel in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each tunnel, record the peer authentication method, the local and remote
     identity, and the permitted subnets in each direction.
  2. Confirm the peer identity is a cryptographic identity — a pre-shared key of
     adequate length, a certificate, or a key exchange — and is not merely a static IP
     address or a tunnel ID.
  3. Confirm that the permitted subnet list in each direction matches the documented
     requirement, and that no direction carries a summary route beyond the requirement.
  4. Confirm that the tunnel's rekeying and key lifetime settings are defined.
- **Expected Result:** Every tunnel authenticates its peer cryptographically and carries
  only the required subnets in each direction.
- **Evidence:** The tunnel configuration for each peer, the subnet list, and the
  documented requirement behind each entry.
- **Remediation:** Replace shared secrets that are short, reused across peers or
  shared with other systems with per-peer keys or certificates. Replace summary routes
  with the specific required subnets. Apply the change one tunnel at a time, with a
  maintenance window, because a mistyped subnet list breaks inter-site traffic that may
  be business critical.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; IETF RFC 6980, Security Implications of
  IPv6 Fragmentation with IPv6 Neighbor Discovery —
  <https://www.rfc-editor.org/info/rfc6980>

### NET-VPN-005 Partner and Third-Party Tunnels Are Time-Bounded and Individually Scoped

- **Requirement:** A VPN tunnel provided to a partner or third party permits only the
  specific resources that the relationship requires, is associated with a named business
  owner, and either has an expiry date or is reviewed at a defined interval to confirm
  the relationship and the requirement still exist.
- **Security Objective:** Third-party connectivity does not outlive or exceed the
  relationship that justified it.
- **Risk:** Supplier tunnels are created to solve a specific problem and are rarely
  removed. They accumulate, they are not re-authorised, and each one is a standing path
  into the environment for a party whose own security posture is unknown.
- **Applicability:** Applies to every partner, supplier and customer tunnel in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the tunnel inventory with the peer organisation, the business owner, the
     permitted subnets and the creation date.
  2. Confirm each tunnel has a named owner in the business, not merely a technical
     contact.
  3. Confirm each tunnel has an expiry date, or that it appears in the periodic review
     record confirming the relationship is current.
  4. Confirm the permitted subnets match the current requirement rather than the
     original one.
  5. Confirm each tunnel's authentication is a per-peer credential.
- **Expected Result:** Every third-party tunnel is scoped to a named owner, has an
  expiry or a current review, and carries only the currently required subnets.
- **Evidence:** The tunnel inventory, the expiry register, the review record and the
  documented requirement per tunnel.
- **Remediation:** Assign an owner and an expiry date to every third-party tunnel, and
  review the subnets against the current requirement rather than the original one.
  Remove tunnels whose relationship has ended. Where a relationship must persist, place
  the connection behind a dedicated firewall with the narrowest policy that works.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-VPN-006 The Tunnel Protocol and Its Cryptographic Parameters Are Current

- **Requirement:** VPN tunnels use a protocol version and cryptographic algorithms that
  are not deprecated, and the configuration does not negotiate a legacy protocol version
  or a weak algorithm even where the peer supports a stronger one.
- **Security Objective:** The tunnel is not vulnerable to a weakness in a deprecated
  protocol version or a broken algorithm.
- **Risk:** VPN concentrators commonly negotiate downwards, and the older protocol
  versions have well-documented weaknesses. A configuration that permits the older version
  is exploitable by an adversary who can influence negotiation.
- **Applicability:** Applies to every tunnel in scope. The protocol version that is
  acceptable depends on the peer and on whether the peer can be upgraded.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the protocol version and the algorithm suite the concentrator offers and
     prefers, and confirm the accepted set contains no deprecated version or weak
     algorithm.
  2. Confirm the preferred algorithm suite is the strongest available, and that
     negotiation cannot be forced downwards by the peer.
  3. Confirm that key lifetimes and rekey thresholds are defined, and that the
     implementation applies them.
  4. Record the peer systems that constrain the configuration, with a plan to upgrade
     them.
- **Expected Result:** The tunnel offers only current protocol versions and algorithms,
  and cannot be negotiated downwards by a peer.
- **Evidence:** The protocol and algorithm configuration, and the peer constraint
  register.
- **Remediation:** Remove the deprecated protocol versions and weak algorithms from the
  offered set, and set the strongest suite as preferred. Where a peer cannot be upgraded,
  place the tunnel behind a control that confines it to the minimum required traffic and
  record the residual risk with a review date.
- **References:** IETF RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3 —
  <https://www.rfc-editor.org/info/rfc9846>; NIST SP 800-52 Rev. 2, Guidelines for the
  Selection, Configuration, and Use of Transport Layer Security Implementations —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>; NIST SP 800-131A Rev. 2, Transitioning
  Cryptographic Technologies — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>

### NET-VPN-007 Split Tunnelling Is Disabled or Explicitly Justified Per Group

- **Requirement:** Split tunnelling is disabled for all remote access groups, or for
  each group where it is enabled, the necessity is documented, the traffic permitted to
  bypass the tunnel is restricted to named destinations, and the residual risk of the
  decision is accepted and recorded.
- **Security Objective:** Traffic for internal destinations traverses the inspected
  tunnel, so that the controls applied inside the environment apply to it.
- **Risk:** A split-tunnelled session sends some traffic outside the tunnel, where it is
  no longer subject to the environment's inspection, and the client decides which. Where
  the client is compromised, the split is the attacker's choice rather than the
  administrator's.
- **Applicability:** Applies to every remote access VPN serving workforce users.
  Whether split tunnelling is required depends on the endpoint security posture; where
  the endpoint is managed, fully-monitored and enforced, a documented split can be
  acceptable.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the per-group split tunnelling configuration and the DNS behaviour for
     each split group.
  2. For each group with split tunnelling enabled, confirm a documented necessity
     statement exists and that the bypassed destinations are restricted.
  3. Confirm that name resolution for the internal namespace is not handled by the local
     client when split tunnelling is enabled, since local resolution of internal names
     combined with a bypass route can direct internal traffic outside the tunnel.
  4. Confirm the endpoint is managed, encrypted and monitored to a standard at least
     equivalent to the one applied to internal hosts.
- **Expected Result:** Split tunnelling is disabled, or every enabled instance is
  justified, narrowly scoped and paired with managed endpoints and controlled name
  resolution.
- **Evidence:** The per-group configuration, the justification record, and the endpoint
  management and compliance state.
- **Remediation:** Disable split tunnelling where the endpoint management standard does
  not justify it. Where split tunnelling is required, define the bypassed destinations
  explicitly, ensure internal name resolution still uses the internal resolver, and apply
  endpoint management and monitoring equivalent to internal hosts.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-VPN-008 VPN Authentication and Session Events Are Logged and Retained

- **Requirement:** The VPN records authentication attempts with their outcome, the
  session start and end, the user and source address, the assigned address, the group,
  and the resources the session was permitted to reach, and forwards these records to a
  log store the VPN administrator cannot silently alter.
- **Security Objective:** VPN activity is attributable, and the record survives the
  compromise of the VPN service itself.
- **Risk:** The VPN log is the primary evidence of remote access to the environment.
  Without it, a stolen credential used from an unfamiliar address is indistinguishable
  from a legitimate session, and it cannot be established after the fact.
- **Applicability:** Applies to every VPN in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the event types the VPN is configured to log, and that the log is
     forwarded to the central store over an authenticated, encrypted channel.
  2. Confirm the forwarded account has no administrative privilege on the VPN.
  3. Confirm the retention setting on the central store matches the organisation's log
     retention policy.
  4. Confirm that a session's assigned address and group are recorded, so that a
     session can be traced to the resources it was permitted to reach.
  5. Confirm that the clock on the VPN device is synchronised, so that log timestamps are
     comparable with the rest of the estate's records.
- **Expected Result:** Authentication and session events are logged with the detail
  needed for attribution, forwarded off the device, and retained for the defined period.
- **Evidence:** The logging configuration, the forwarding account's privilege, sample
  events in the central store, and the time synchronisation status.
- **Remediation:** Enable the missing event types, forward the log to the central store
  using a dedicated non-administrative account, and align the retention with the
  organisation's policy. Confirm time synchronisation on the device.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; IETF RFC 5905, Network Time Protocol
  Version 4 — <https://www.rfc-editor.org/info/rfc5905>

### NET-VPN-009 The VPN Concentrator Is Managed From the Management Network Only

- **Requirement:** The VPN concentrator's management interface is bound to the
  management network, its administrative access is permitted only from the designated
  administrative sources, and no user-facing interface accepts management sessions.
- **Security Objective:** A remote session cannot administer the VPN that carried it.
- **Risk:** If the concentrator's management interface is reachable from the tunnel's
  own address pool, a user who compromises their own client gains administrative
  control of the VPN and can then alter the policy for every other user.
- **Applicability:** Applies to every VPN concentrator in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the concentrator's management interface and address, and the interfaces
     on which it terminates tunnels.
  2. Confirm the management interface is on the management network and that
     administrative access classes or equivalent restrictions permit only the designated
     sources.
  3. Confirm that no access control entry permits the concentrator's management
     addresses to be reached from a tunnel pool.
  4. Confirm the concentrator's administrative protocol is encrypted and uses
     public-key or certificate authentication.
- **Expected Result:** The concentrator is administered only from the management
  network, and no tunneled client can reach its management interface.
- **Evidence:** The interface listing, the management access control, and the pool
  address ranges compared with the management addresses.
- **Remediation:** Bind the concentrator's management interface to the management
  network, remove any access control entry that permits the management addresses from a
  tunnel pool, and restrict administrative access to the designated sources. Apply with a
  rollback, because removing pool-to-management reachability will terminate any
  administrative session originating from the pool.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-VPN-010 VPN Concentrator and Client Software Is Current and the Service Is Monitored

- **Requirement:** The VPN concentrator and the deployed client software run supported
  releases with the relevant security fixes applied, and the service is monitored for
  anomalous session volume, concurrent sessions per account, access from unfamiliar
  locations and repeated authentication failures.
- **Security Objective:** Known weaknesses in the remote access path are corrected, and
  misuse of a valid credential is detected.
- **Risk:** The VPN concentrator and the client are exposed to the internet and parse
  untrusted protocol traffic. Misuse of a legitimate credential — from a compromised
  endpoint, or from a geolocation that does not match the user's pattern — is
  indistinguishable from normal use unless it is detected.
- **Applicability:** Applies to every VPN in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the concentrator and client software versions, and confirm each is within
     the vendor's supported range with the relevant security fixes applied.
  2. Confirm that monitoring rules exist for the four behaviours listed in the
     requirement, and confirm the rule names and their alert destinations.
  3. Confirm that the time source for the VPN device is synchronised, so that a
     location comparison is meaningful.
  4. Review the alert records for the review period and confirm the alerts were
     triaged.
- **Expected Result:** Supported software with current fixes, monitoring rules in place
  and producing triaged alerts.
- **Evidence:** The version inventory, the monitoring rule list, the alert records and
  their triage outcomes.
- **Remediation:** Schedule the upgrade with a retained rollback image, and implement the
  missing monitoring rules. Where a rule is impractical because it would produce
  unacceptable volume, narrow it by named account or group rather than disabling it.
- **References:** NIST SP 800-40 Rev. 4, Guide to Enterprise Patch Management Planning —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final>; IETF RFC 5905, Network Time Protocol
  Version 4 — <https://www.rfc-editor.org/info/rfc5905>; NIST SP 800-92 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-VPN-001 | Remote Users Are Authenticated With Multi-Factor Authentication | Required | NOT-TESTED | | | | |
| NET-VPN-002 | VPN Access Is Granted Per User and Revoked When It Is No Longer Required | Required | NOT-TESTED | | | | |
| NET-VPN-003 | A VPN Session Cannot Reach Resources That Are Not Required For The User's Role | Required | NOT-TESTED | | | | |
| NET-VPN-004 | Site-to-Site Tunnels Authenticate the Peer and Restrict the Reachable Subnets | Required | NOT-TESTED | | | | |
| NET-VPN-005 | Partner and Third-Party Tunnels Are Time-Bounded and Individually Scoped | Required | NOT-TESTED | | | | |
| NET-VPN-006 | The Tunnel Protocol and Its Cryptographic Parameters Are Current | Required | NOT-TESTED | | | | |
| NET-VPN-007 | Split Tunnelling Is Disabled or Explicitly Justified Per Group | Advanced | NOT-TESTED | | | | |
| NET-VPN-008 | VPN Authentication and Session Events Are Logged and Retained | Required | NOT-TESTED | | | | |
| NET-VPN-009 | The VPN Concentrator Is Managed From the Management Network Only | Required | NOT-TESTED | | | | |
| NET-VPN-010 | VPN Concentrator and Client Software Is Current and the Service Is Monitored | Required | NOT-TESTED | | | | |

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
| Total controls | 10 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-34 Rev. 1, _Contingency Planning Guide for Federal Information Systems_ —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US Government public domain
- NIST SP 800-40 Rev. 4, _Guide to Enterprise Patch Management Planning_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/40/r4/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-52 Rev. 2, _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security Implementations_ (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-131A Rev. 2, _Transitioning Cryptographic Technologies_ (2018) —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 5905, _Network Time Protocol Version 4: Protocol and Algorithms
  Specification_ (2010) — <https://www.rfc-editor.org/info/rfc5905> — IETF Trust legal
  provisions
- IETF RFC 6980, _Security Implications of IPv6 Fragmentation with IPv6 Neighbor
  Discovery_ (2013) — <https://www.rfc-editor.org/info/rfc6980> — IETF Trust legal provisions
- IETF RFC 9846, _The Transport Layer Security (TLS) Protocol Version 1.3_ (2026) —
  <https://www.rfc-editor.org/info/rfc9846> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
