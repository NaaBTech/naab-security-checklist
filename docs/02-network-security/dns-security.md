# DNS Security

## Metadata

- **Checklist ID:** NET-DNS
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Semiannual
- **Applicable Environments:** All environments that resolve names, including internal, DMZ and public zones
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Name resolution is the most depended-upon function in the network, and it is the one
most often left with its defaults. The same software answers authoritative queries for
the organisation's public domains and recursive queries for internal clients, the same
process runs the authoritative servers and the caching resolvers, and the same resolver
answers questions for clients that are not on the network at all.

This checklist verifies the properties that make name resolution trustworthy: that
resolution is not open to the world, that it does not become a route around the
environment's segmentation policy, that the answers are authenticated where the
technology allows, that the zone data and the keys that sign it are protected, and that
the resolution activity is visible.

## 2. Scope

**In scope**

- The separation of the authoritative and recursive roles, and the restriction of
  recursion
- The DNSSEC validation state of the resolvers that serve the environment
- Zone transfer and dynamic update restrictions
- The confidentiality of resolution traffic and the handling of the trust anchors
- The protection of zone data, signing keys and the change process
- Logging, monitoring and detection of anomalous resolution behaviour
- The hygiene of the name space: delegations, split-horizon records and stale entries

**Out of scope**

- The DNSSEC signing of the organisation's own public domains for email, which is
  assessed in [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md)
- The TLS configuration of DNS over TLS and DNS over HTTPS endpoints, which is assessed
  in [TLS Configuration](tls-configuration.md)
- The address assignment function of DHCP, which is assessed in
  [DHCP Security](dhcp-security.md)
- Name resolution as a component of application behaviour, which is assessed in
  [04 · Web Application Security](../04-web-application-security/index.md)

## 3. Applicability

Every control applies to any environment that resolves names. Controls that depend on
the role of the resolver state that dependency: an authoritative-only server, a
forwarding resolver, a caching resolver and a validating resolver have different
exposures and different requirements.

Controls that bind only in particular circumstances are recorded as not applicable with
a written justification: the transport-confidentiality control where the environment
does not use encrypted resolution, and the DNSSEC-validation control where the
environment resolves only names for which no signed delegation exists.

## 4. Prerequisites

- **Access required:** the DNS server inventory, the role and configuration of each
  server, the zone list, the resolver configuration of the clients, and the resolution
  logs.
- **Permissions:** read access to the DNS server configuration. Where the configuration
  is held in a zone file or in a management database, read access to that store is
  required; the signing keys are held separately and are assessed under
  NET-DNS-007 rather than read as part of this checklist.
- **Preparation:** classify each DNS server by role before assessing — authoritative
  only, recursive caching, forwarding, or a mixture — and record the platform and
  version, because the configuration commands are platform specific.
- **Authorisation:** all procedures are passive. The DNSSEC validation check and the
  open-resolver check in NET-DNS-001 and NET-DNS-002 may be confirmed by issuing
  queries against a resolver; those queries are read-only, generate no traffic on any
  monitored segment, and are marked as active only where the query is sent to a
  resolver outside the environment.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-DNS-001, NET-DNS-002 | Passive configuration review; an optional confirming query | No |
| NET-DNS-003 | Passive configuration review | No |
| NET-DNS-004, NET-DNS-005 | Passive configuration review | No |
| NET-DNS-006 | Passive configuration review | No |
| NET-DNS-007, NET-DNS-008 | Passive configuration and record review | No |
| NET-DNS-009 | Passive configuration and record review | No |

No control in this checklist changes DNS state, reloads a zone, restarts a service or
alters a resolver's cache. The optional confirming query in NET-DNS-001 and
NET-DNS-002 is a single lookup of a name the assessor is authorised to resolve, and it
has no effect beyond populating a cache entry that any normal client would populate.

## 5. Security Checklist

### NET-DNS-001 Authoritative and Recursive Roles Are Separated and Recursion Is Disabled Where It Is Not Required

- **Requirement:** Each DNS server in the environment performs only the role it is
  required to perform, and any server that is authoritative for a zone does not also
  recurse on behalf of clients; where a server performs both roles, the recursive
  function is restricted to the addresses the environment authorises and the
  configuration makes that restriction explicit.
- **Security Objective:** The organisation's published name space cannot be used as a
  general-purpose resolver by anyone who can reach it.
- **Risk:** An authoritative server that also recurses is an open resolver if the
  recursion restriction is missing or too broad. Open resolvers are used for
  amplification attacks against third parties, are abused for cache-poisoning and
  credential-phishing campaigns, and are commonly listed on public blocklists, which
  causes the organisation's own mail and services to be refused.
- **Applicability:** Applies to every DNS server in the environment, public and
  internal.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Record the role of each server from the inventory. On BIND 9.x, `named -V`
     prints the build version and the `allow-recursion` statement in
     `/etc/bind/named.conf` or the included files determines the permitted recursive
     clients; on Windows DNS Server, `Get-DnsServerRecursion` displays the recursion
     scope. These commands require administrative privilege on the server.
  2. Confirm that each authoritative-only server has recursion disabled — for BIND,
     `recursion no;` — and that each server that must recurse has `allow-recursion`
     set to a named list of address ranges rather than to `any`.
  3. Confirm that the authorised recursion list contains only the addresses that are
     intended to use the server as a resolver, and that it excludes any address range
     that is not under the environment's control.
  4. Optional confirming query, from an authorised host outside the environment: run
     `dig @<resolver-address> <example-name> A +short` against a resolver that should
     not resolve for external clients. A response indicates the resolver is answering
     queries for a source it should not serve. The command requires no privilege on the
     server and no credentials.
- **Expected Result:** Every server performs only its assigned role, and every server
  that recurses restricts recursion to a named list of client ranges.
- **Evidence:** The DNS server inventory with roles, the recursion configuration of each
  server, and the output of the confirming query where it was run.
- **Remediation:** Disable recursion on authoritative-only servers. On servers that must
  recurse, replace a permissive recursion list with the specific ranges that are
  intended to use the resolver. Apply the change during a maintenance window and
  confirm that internal clients still resolve, because restricting recursion removes
  resolution for any client that was relying on it.
- **References:** NIST SP 800-81-2, Secure Domain Name System (DNS) Deployment Guide,
  Section 4 — <https://csrc.nist.gov/pubs/sp/800/81/2/final>; IETF RFC 8499, DNS
  Terminology, Section 10 — <https://www.rfc-editor.org/info/rfc8499>

### NET-DNS-002 Recursive Resolution Is Available Only to Authorised Clients

- **Requirement:** Clients reach a recursive resolver through a designated path, and
  clients that are not authorised to use the environment's resolvers cannot reach one
  by other means, including by using the environment's external-facing addresses as
  resolvers.
- **Security Objective:** The environment's resolution capacity and its cache are not
  available to the internet, and internal clients cannot be induced to resolve through
  an unintended path.
- **Risk:** Internal clients that are permitted to send queries to arbitrary external
  resolvers leak internal names and traffic metadata to a third party and can be
  poisoned by an attacker who controls the path to that resolver. Internal clients
  permitted to reach the organisation's own authoritative servers directly bypass the
  caching and any validation the caching resolver performs.
- **Applicability:** Applies to every environment in which clients use the
  organisation's resolvers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the client DNS configuration points only at the designated
     resolvers. On Linux with `systemd-resolved`, `resolvectl status` lists the DNS
     servers per link and the DNS domain per link; the command requires no
     administrative privilege. On Windows, `Get-DnsClientServerAddress -AddressFamily
     IPv4` lists the configured servers per interface and requires no administrative
     privilege.
  2. Confirm that the enforcement point between the client segments and the resolver
     segment permits DNS only on the port and protocol the environment uses, and that
     no client segment can reach the organisation's external-facing addresses on the
     DNS port.
  3. Confirm that the resolvers do not forward internal naming zones to an external
     resolver, and that the external forwarder configuration excludes the internal
     zones.
  4. Confirm that no unmanaged device on the network can configure itself to use an
     external resolver in place of the designated one, by checking whether the
     enforcement point permits DNS to arbitrary external addresses.
- **Expected Result:** Clients resolve only through the designated resolvers, the
  resolvers are reachable only from authorised client segments, and internal naming
  zones are never forwarded externally.
- **Evidence:** The client resolver configuration, the enforcement point policy for the
  DNS ports, and the forwarding configuration of each resolver.
- **Remediation:** Correct the client resolver configuration, restrict the DNS port at
  the enforcement point to the designated resolvers, and remove any forward path for
  the internal naming zones. Apply the enforcement-point change with a rollback,
  because a policy that is too narrow removes name resolution for every affected
  client.
- **References:** NIST SP 800-81-2, Section 4 — <https://csrc.nist.gov/pubs/sp/800/81/2/final>;
  NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-DNS-003 Resolution Does Not Become a Route Around the Segmentation Policy

- **Requirement:** The enforcement points that govern traffic between zones decide
  access on the destination address and the port, and not on the name the destination
  resolves to, and no protected resource is made reachable solely by a name that
  resolves to it.
- **Security Objective:** A name cannot be used to reach a resource that the network
  policy would otherwise refuse.
- **Risk:** Policies written in terms of names, or host-based allow lists that are
  populated from DNS, permit an attacker who controls a DNS record to redirect a
  permitted flow to an address the policy was intended to protect. The name resolves
  and the connection succeeds, and the enforcement point has no view of the
  substitution.
- **Applicability:** Applies to every environment that enforces segmentation and
  resolves names.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the enforcement point policies in scope and confirm that access decisions
     are expressed in terms of address ranges and ports, and that no policy references
     a hostname as its matching criterion.
  2. Confirm that host-based access control lists and host firewalls are populated
     with address ranges, and that they are not regenerated automatically from DNS
     records.
  3. Confirm that any application, proxy or gateway that resolves a name on the
     client's behalf and then connects is treated as a proxy whose own access control
     applies, rather than as a pass-through.
  4. Confirm that the certificate presented by any such proxy is validated against the
     name the client asked for, so that a substituted destination does not receive a
     valid session.
- **Expected Result:** Access decisions are made on address and port, and any component
  that resolves on a client's behalf validates the identity it presents.
- **Evidence:** The enforcement point policies, the host access control configuration,
  and the validation configuration of any name-resolving proxy.
- **Remediation:** Rewrite the policy criterion in terms of the address range and port
  the requirement actually needs. Where a proxy resolves on the client's behalf, enable
  validation of the expected name so that the substitution is detected. Apply the
  change with a rollback, because narrowing an address list can remove access that an
  application depends on.
- **References:** NIST SP 800-41 Rev. 1, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; IETF RFC 9525, Service Identity in
  TLS, Section 6 — <https://www.rfc-editor.org/info/rfc9525>

### NET-DNS-004 DNSSEC Validation Is Performed by the Resolvers That Serve the Environment, and Validation Failures Are Handled Deliberately

- **Requirement:** The resolvers that serve the environment are validating resolvers for
  the signed delegations they can reach, the trust anchor is configured from a controlled
  source, and the behaviour on a validation failure — whether the answer is refused, or
  returned without the validation indication — is defined and applied consistently.
- **Security Objective:** A forged answer for a signed domain is detected rather than
  accepted.
- **Risk:** Without validation, a spoofed answer reaches the client and the client
  cannot distinguish it. Without a deliberate failure behaviour, a validation failure
  either breaks resolution for every signed domain or is silently downgraded to an
  unvalidated answer, so the protection exists in name only.
- **Applicability:** Applies to every resolver that serves the environment. Where the
  environment resolves only names for which no signed delegation exists, the validation
  requirement is recorded as not applicable with a justification, and the DNSSEC
  deployment of the organisation's own domains is assessed in
  [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the validating resolvers are the ones that serve the environment.
     On BIND 9.16 or later, `dig @<resolver-address> +dnssec <signed-domain>` returns
     the `ad` flag in the response header when the answer validated; the command
     requires no privilege on the server and no credentials. On Unbound 1.13 or later,
     `unbound-control status` reports the module and the number of queries that
     failed validation, and requires read access to the control socket.
  2. Confirm the trust anchor configuration. On BIND, `named-checkconf` reports a
     misconfiguration in the `trust-anchors` or `managed-keys` block; the trust anchor
     must be the IANA root key from an authenticated source, not one copied from an
     unverified document.
  3. Confirm that the failure behaviour is deliberate. On Unbound, `unbound-control
     list_insecure` lists the zones served without validation and `unbound-control
     list_local_data` the locally served zones; the second must be empty for the
     environment's internal zones so that the resolver does not silently authorise
     data it did not validate.
  4. Record the domains for which validation fails and the resulting user-visible
     behaviour.
- **Expected Result:** The environment's resolvers validate signed delegations from a
  controlled trust anchor, and the behaviour on validation failure is defined and
  applied consistently.
- **Evidence:** The resolver configuration and trust anchor source, the validating
  query output, and the list of insecure or locally served zones.
- **Remediation:** Configure the resolver as a validating resolver with the IANA root
  trust anchor installed from an authenticated source, and define the failure
  behaviour explicitly. Where a domain's validation fails for a reason the organisation
  does not control, record it and monitor it rather than disabling validation for the
  resolver as a whole.
- **References:** NIST SP 800-81-2, Section 5 —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final>; IETF RFC 4033, DNS Security
  Introduction and Requirements — <https://www.rfc-editor.org/info/rfc4033>; IETF RFC
  4035, Protocol Modifications for the DNS Security Extensions —
  <https://www.rfc-editor.org/info/rfc4035>

### NET-DNS-005 Zone Transfers Are Restricted, Authenticated and Logged

- **Requirement:** Zone transfers are refused to any server that is not on the
  environment's list of authorised secondaries, the transfer uses an authenticated and
  encrypted channel, and the credentials are unique to the transfer and are not the
  same secret as the one used for dynamic updates, and every transfer attempt is
  logged.
- **Security Objective:** The complete zone data — including every internal hostname
  and, where the zone contains service records, details that assist an attacker — is
  disclosed only to the servers that need it.
- **Risk:** An unrestricted AXFR hands a third party the organisation's entire name
  space in one request. The revealed hostnames are a ready-made target list, and
  internal names that follow a predictable convention are mapped in full. Dynamic
  update credentials that are shared with the transfer credentials extend the risk to
  write access.
- **Applicability:** Applies to every zone for which a secondary server exists.
  Single-server zones record this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the transfer policy. On BIND 9.x, `named-checkconf` validates the
     configuration and the `allow-transfer { ... };` statement in the zone
     definition names the permitted secondaries; read access to the configuration
     directory is required. On Windows DNS Server, `Get-DnsServerZoneTransfer` shows
     the permitted servers for each zone and requires administrative privilege.
  2. Confirm that the transfer is refused to any other address. From an authorised
     test host, run `dig @<authoritative-server> <zone> AXFR` and confirm the server
     refuses the transfer. The command requires no privilege on the server and no
     credentials, and the request is refused without transferring any records.
  3. Confirm that the transfer runs over an authenticated channel — TSIG, or DNS over
     TLS for the session — and that the shared secret is unique to this transfer.
  4. Confirm that transfer attempts are logged and that the log is forwarded to the
     central store, and distinguish a refused attempt from a successful transfer.
- **Expected Result:** Zone transfers are refused to any server not on the authorised
  list, use a dedicated authenticated channel, and are logged.
- **Evidence:** The transfer configuration, the refused transfer output, the transfer
  authentication configuration, and the log entries.
- **Remediation:** Restrict the transfer list to the authorised secondaries, replace
  the shared secret with a TSIG key unique to the transfer, and enable transfer logging
  with forwarding to the central store. Apply the change with a rollback, because a
  misconfigured transfer list breaks the secondary's synchronisation.
- **References:** NIST SP 800-81-2, Section 4 — <https://csrc.nist.gov/pubs/sp/800/81/2/final>;
  IETF RFC 8499, DNS Terminology, Section 8 — <https://www.rfc-editor.org/info/rfc8499>

### NET-DNS-006 Resolution Traffic Is Protected in Transit Where the Environment Controls the Path

- **Requirement:** Where the environment operates its own encrypted resolution — DNS
  over TLS or DNS over HTTPS — the transport is configured to the current protocol
  baseline, the server certificate is validated against the expected name, and the
  configuration does not offer a fallback to cleartext resolution on the same client
  configuration.
- **Security Objective:** The content of the environment's name resolution is not
  disclosed or altered on the network path the organisation controls.
- **Risk:** Cleartext DNS reveals the names the environment resolves and permits
  modification of the answer in transit. A configuration that offers both encrypted and
  cleartext resolution allows a downgrade, so the protection exists only until an
  attacker interferes with the first query.
- **Applicability:** This control binds where the environment operates encrypted
  resolution. Where it relies on the upstream provider's resolver and the path to that
  resolver is not under the environment's control, the control is recorded as not
  applicable with a justification. The requirement is context dependent: whether
  cleartext fallback is acceptable depends on whether the path is trusted, which is a
  decision that must be recorded rather than assumed.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the encrypted resolution configuration. On Unbound 1.13 or later, the
     `tls-cert-bundle` and `forward-tls-upstream` statements in
     `/etc/unbound/unbound.conf` configure the transport; `unbound-control status` shows
     the running configuration and requires read access to the control socket.
  2. Confirm that the resolver's server certificate is validated against the expected
     name, and that no option disables verification.
  3. Confirm that the client configuration does not fall back to cleartext for a
     failure. On Linux with `systemd-resolved`, `resolvectl status` shows the protocol
     used per link, and a DNS-over-TLS link reports `Protocols: +CurrentStub +DNSOverTLS`;
     the command requires no administrative privilege.
  4. Confirm the fallback behaviour, and record the decision and its justification.
- **Expected Result:** Encrypted resolution is used where the organisation controls the
  path, the certificate is validated, and the fallback behaviour is a recorded decision.
- **Evidence:** The resolver and client configuration, the transport status output, and
  the fallback decision record.
- **Remediation:** Configure the encrypted transport with certificate validation, and
  remove the cleartext fallback where the path is under the organisation's control.
  Where a cleartext fallback is deliberately retained, record the decision, the path
  on which it applies, and the review date.
- **References:** IETF RFC 7858, Specification for DNS over Transport Layer Security
  (TLS) — <https://www.rfc-editor.org/info/rfc7858>; IETF RFC 8484, DNS Queries over
  HTTPS (DoH) — <https://www.rfc-editor.org/info/rfc8484>; NIST SP 800-52 Rev. 2 (under review) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-DNS-007 Zone Data, Signing Keys and Zone Changes Are Protected and Attributable

- **Requirement:** The authoritative zone data and the DNSSEC signing keys are stored
  where they cannot be read or used by an unprivileged party, the keys are protected by
  the organisation's key management controls, every change to the zone is made through
  a controlled process that identifies the person who made it, and the change history
  is retained independently of the server that serves the zone.
- **Security Objective:** A compromise of the environment's administrative accounts does
  not yield the ability to rewrite the organisation's public name space or to forge
  signed answers for it.
- **Risk:** The signing key is the highest-value secret the environment holds for the
  public name space: with it, an attacker can sign any record and defeat validation
  for every relying party. Zone data held in a shared directory with weak permissions
  is equally valuable, because a single record change redirects traffic.
- **Applicability:** Applies to every zone the environment serves and to every signing
  key it holds.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the zone data store's access control. On a BIND installation with a
     separate `bind` user, `stat -c '%a %U %G' /etc/bind/zones` prints the octal mode
     and the owning user and group and requires read access to the directory.
  2. Confirm that the signing keys are stored in a key management system, or in files
     that are not readable by the service account alone, and that the key rollover
     procedure is documented. The keys themselves are not read during this assessment.
  3. Confirm that the zone is changed through a controlled process — a change ticket
     or a repository pull request — and that the change is attributable to an
     individual and reviewed by a second authorised person for changes to records that
     affect name resolution.
  4. Confirm that the change history is stored outside the DNS server, so that a
     compromise of the server does not also remove the record of what was changed.
- **Expected Result:** The zone data and the signing keys are protected against
  unprivileged access, changes are attributable and reviewed, and the change history
  survives a compromise of the server.
- **Evidence:** The file permissions or key store configuration, the change procedure,
  a sample of recent changes with their author and reviewer, and the off-server
  change history.
- **Remediation:** Correct the ownership and permissions of the zone store, move the
  signing keys into the key management system, and route zone changes through the
  controlled process with independent retention of the history.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Recommendation for Key Management:
  Part 1 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>; NIST SP 800-81-2,
  Section 5 — <https://csrc.nist.gov/pubs/sp/800/81/2/final>

### NET-DNS-008 Resolution Activity Is Logged and Retained, and Anomalous Behaviour Is Detected

- **Requirement:** The resolvers log the queries they answer, with the source address,
  the queried name and the type of record, and the logs are forwarded to the central log
  store with a retention period matched to the investigation requirement, and detection
  rules exist for the resolution behaviour that indicates misuse — a sudden increase in
  unique names resolved, repeated resolution of names that do not exist, and
  resolution of a name immediately followed by a connection to a different address.
- **Security Objective:** Misuse of the environment's resolution capacity and
  attempted redirection of traffic are detected.
- **Risk:** An open or abused resolver is usually visible in the logs long before it is
  visible elsewhere. Without the query record, the amplification traffic the
  environment emits cannot be attributed, and the DNS rebinding pattern — resolve, then
  connect elsewhere — cannot be recognised.
- **Applicability:** Applies to every resolver in the environment.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that query logging is enabled and what it records. On BIND 9.x, the
     `logging` statement and the `category` and `channel` definitions determine what is
     written; `named-checkconf` validates the configuration and read access to the
     configuration directory is required.
  2. Confirm that the logs are forwarded to the central store, that the forwarding
     account has no administrative privilege on the resolver, and that the retention
     setting matches the organisation's log retention policy.
  3. Confirm that the log records the source address and the queried name, and not
     only the outcome — a resolver that logs only failures cannot support an
     investigation.
  4. Confirm that the detection rules exist for the three behaviours in the requirement,
     record their names, and confirm the alerts reached a named destination and were
     triaged during the review period.
- **Expected Result:** Query activity is logged with sufficient detail, retained, and
  the specified detection rules are in place and producing triaged alerts.
- **Evidence:** The logging configuration, the forwarding configuration, the retention
  setting, the detection rule list and the triage records.
- **Remediation:** Enable query logging with the source address and the queried name,
  forward the log to the central store using a dedicated non-administrative account,
  and implement the missing detection rules. Where the query volume makes full logging
  impractical, record the sampling rate and the duration of the retention window, and
  ensure the detection rules operate on the sampled stream.
- **References:** NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-61 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; IETF RFC 8499, DNS Terminology —
  <https://www.rfc-editor.org/info/rfc8499>

### NET-DNS-009 The Name Space Is Complete, Accurate and Reviewed, and Authoritative Zones Constrain Certificate Issuance

- **Requirement:** The environment's delegations and records are reviewed at a defined
  interval, stale records and dangling references are removed, split-horizon records are
  consistent with the addressing and routing design, and every zone for which the
  organisation holds a registration publishes a Certification Authority Authorization
  record that restricts which certificate authorities may issue for it.
- **Security Objective:** The name space reflects only services the organisation intends
  to expose, and a certificate authority that the organisation does not trust cannot
  issue for its domains.
- **Risk:** A stale record that points at a decommissioned server, or one whose address
  has been reassigned inside the environment's own infrastructure, hands the name to
  whoever now holds that address. Dangling references in a delegation or a CNAME expose
  internal names and create a takeover path. Without a CAA record, any of the hundreds
  of certificate authorities can issue a certificate for the organisation's domain, and
  a mis-issued certificate is trusted by clients.
- **Applicability:** Applies to every zone the environment serves. The CAA requirement
  applies to every domain for which the organisation holds the registration; where the
  organisation does not control the registration, the control is recorded as not
  applicable with a justification.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a zone review is performed at the defined interval and produces a
     dated record. From an authorised host, `dig @<authoritative-server> <zone> NS +short`
     lists the delegation's authoritative servers and `dig @<authoritative-server>
     <zone> SOA +short` shows the serial; the commands require no privilege on the
     server.
  2. Compare the records in the zone against the asset inventory and confirm that every
     record points to a service the organisation still operates, and that no record
     points to a decommissioned server or an address that has been reassigned.
  3. Confirm that no record references a name that does not resolve, and that the
     delegations in the zone are all intended.
  4. Confirm the CAA record. Run `dig CAA <domain> +short` against the zone's
     authoritative server and confirm that at least one `issue` parameter names the
     certificate authorities the organisation intends to use, and that no `issue` entry
     permits a public authority the organisation does not use. The command requires no
     privilege on the server.
  5. Where the environment uses split-horizon DNS, confirm that the internal records
     match the address plan and that the external records do not disclose internal
     addresses.
- **Expected Result:** The name space contains only intended services, the delegations
  are all intended, split-horizon records match the addressing design, and a CAA record
  restricts issuance to the intended certificate authorities.
- **Evidence:** The zone review record, the comparison against the asset inventory, the
  record listing, and the CAA query output.
- **Remediation:** Remove the stale and dangling records, correct the split-horizon
  records to match the address plan, and publish a CAA record. Where a certificate
  authority must be added, add it deliberately with a review date rather than removing
  the CAA record entirely, because an absent CAA record permits any authority.
- **References:** IETF RFC 8659, DNS Certification Authority Authorization (CAA)
  Resource Record — <https://www.rfc-editor.org/info/rfc8659>; IETF RFC 8499, DNS
  Terminology — <https://www.rfc-editor.org/info/rfc8499>; NIST SP 800-81-2, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-DNS-001 | Authoritative and Recursive Roles Are Separated and Recursion Is Disabled Where It Is Not Required | Required | NOT-TESTED | | | | |
| NET-DNS-002 | Recursive Resolution Is Available Only to Authorised Clients | Required | NOT-TESTED | | | | |
| NET-DNS-003 | Resolution Does Not Become a Route Around the Segmentation Policy | Required | NOT-TESTED | | | | |
| NET-DNS-004 | DNSSEC Validation Is Performed by the Resolvers That Serve the Environment, and Validation Failures Are Handled Deliberately | Recommended | NOT-TESTED | | | | |
| NET-DNS-005 | Zone Transfers Are Restricted, Authenticated and Logged | Required | NOT-TESTED | | | | |
| NET-DNS-006 | Resolution Traffic Is Protected in Transit Where the Environment Controls the Path | Recommended | NOT-TESTED | | | | |
| NET-DNS-007 | Zone Data, Signing Keys and Zone Changes Are Protected and Attributable | Required | NOT-TESTED | | | | |
| NET-DNS-008 | Resolution Activity Is Logged and Retained, and Anomalous Behaviour Is Detected | Recommended | NOT-TESTED | | | | |
| NET-DNS-009 | The Name Space Is Complete, Accurate and Reviewed, and Authoritative Zones Constrain Certificate Issuance | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-52 Rev. 2 (under review), _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security Implementations_ (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-81-2, _Secure Domain Name System (DNS) Deployment Guide_ (2021) —
  <https://csrc.nist.gov/pubs/sp/800/81/2/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- IETF RFC 4033, _DNS Security Introduction and Requirements_ (2005) —
  <https://www.rfc-editor.org/info/rfc4033> — IETF Trust legal provisions
- IETF RFC 4035, _Protocol Modifications for the DNS Security Extensions_ (2005) —
  <https://www.rfc-editor.org/info/rfc4035> — IETF Trust legal provisions
- IETF RFC 7858, _Specification for DNS over Transport Layer Security (TLS)_ (2016) —
  <https://www.rfc-editor.org/info/rfc7858> — IETF Trust legal provisions
- IETF RFC 8484, _DNS Queries over HTTPS (DoH)_ (2018) —
  <https://www.rfc-editor.org/info/rfc8484> — IETF Trust legal provisions
- IETF RFC 8499, _DNS Terminology_ (2018) —
  <https://www.rfc-editor.org/info/rfc8499> — IETF Trust legal provisions
- IETF RFC 8659, _DNS Certification Authority Authorization (CAA) Resource Record_
  (2019) — <https://www.rfc-editor.org/info/rfc8659> — IETF Trust legal provisions
- IETF RFC 9525, _Service Identity in TLS_ (2023) —
  <https://www.rfc-editor.org/info/rfc9525> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
