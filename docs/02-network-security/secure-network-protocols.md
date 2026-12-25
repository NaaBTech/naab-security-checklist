# Secure Network Protocols

## Metadata

- **Checklist ID:** NET-PROTO
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Semiannual
- **Applicable Environments:** All environments that operate network management, directory, authentication or time protocols
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The protocols that carry management, directory, authentication, time and policy traffic
are the ones that carry the environment's own control plane. They are also the ones
that are usually configured once, by whoever built the device or the application, and
left alone for years.

This checklist verifies the configuration of those protocols: that the obsolete and
cleartext versions are not offered, that the secure versions are configured with
current algorithms rather than with defaults that were acceptable when the protocol was
written, that access to each protocol is restricted to the principals that need it, and
that the credentials and keys each protocol depends on are protected.

It is deliberately separate from [TLS Configuration](tls-configuration.md), which covers
the application-facing use of TLS, and from
[Network Device Security](network-device-security.md), which covers the general
hardening of the devices that run these protocols. This checklist covers the protocol
configuration itself.

## 2. Scope

**In scope**

- The cleartext and obsolete versions of management and support protocols
- SNMPv3 authentication and privacy, and SNMP access restriction
- The SSH algorithm set, authentication methods and account restrictions
- IPsec security association parameters, algorithms and anti-replay
- RADIUS and TACACS+ shared secrets and their transport
- Kerberos principals, keys and service identity
- LDAP bind protection and referral handling
- Time synchronisation source restriction and authentication
- The transport used for forwarding security-relevant events

**Out of scope**

- The TLS configuration of application endpoints — see
  [TLS Configuration](tls-configuration.md)
- The routing protocol authentication of network devices — see
  [Network Device Security](network-device-security.md)
- The name resolution protocols — see [DNS Security](dns-security.md) and
  [DHCP Security](dhcp-security.md)
- The authentication and authorisation model of the directory service itself, which is
  assessed in [10 · Identity & Access Management](../10-identity-access-security/index.md)

## 3. Applicability

Every control applies to any environment that operates the protocol in question.
Controls that depend on the protocol being present state that dependency: an
environment with no Kerberos deployment records the Kerberos control as not applicable
with a written justification.

Two controls are context dependent in their acceptance criteria: the cipher and
algorithm sets, where a peer that cannot be upgraded may constrain the configuration,
and the shared secret strength, where the secret's protection depends on the transport.
Both require the constraint and its compensating control to be recorded.

## 4. Prerequisites

- **Access required:** the configuration of each protocol in use, the peer inventory
  for each protocol, and the key and credential management records.
- **Permissions:** read access to the configuration. Shared secrets, private keys and
  ticket-granting keys are not read during this assessment; the controls are verified
  from the configuration that references them and from the key management records.
- **Preparation:** record, for each protocol, the implementation in use and its
  version, the peers it communicates with, and the protocol's role — what it is used
  for and by whom.
- **Authorisation:** all procedures are passive. No control sends a protocol message
  to a peer, and no control attempts an authentication.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-PROTO-001 … NET-PROTO-010 | Passive configuration and record review | No |

No control in this checklist changes a protocol configuration, restarts a service,
rotates a secret, or attempts a connection to a peer. Where a control's remediation
would require an algorithm change, the procedure notes the maintenance window and the
rollback that the change requires.

## 5. Security Checklist

### NET-PROTO-001 Cleartext and Obsolete Management Protocols Are Not Offered

- **Requirement:** The devices and servers in scope do not offer Telnet, rsh, rexec,
  TFTP, FTP for configuration transfer, unencrypted HTTP for management, or SNMP
  version 1 or 2c, and any service that offers one of them listens only on an interface
  that no untrusted path can reach, with the exception recorded and justified.
- **Security Objective:** No protocol carries a credential or a configuration in
  cleartext, and no obsolete protocol with a known weakness is reachable.
- **Risk:** Telnet and SNMP version 1 transmit community strings and passwords in
  cleartext, so any attacker with network position recovers them. SNMP version 1 and 2c
  additionally have no notion of a user, so a single community string grants access to
  the whole management information base. TFTP has no authentication at all, so an
  attacker can replace a device's configuration file.
- **Applicability:** Applies to every managed device and server in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the enabled services. On Cisco IOS, `show ip access-lists` does not show
     this; the relevant statements are the `transport input` directive under
     `line vty` and the `snmp-server community` directive, both visible in
     `show running-config | include line vty|snmp-server community`; read access in an
     operational role is sufficient.
  2. On Juniper Junos, `show configuration system services` displays the enabled
     services including Telnet, and `show configuration system snmp` displays the
     community strings.
  3. Confirm that SNMP version 1 or 2c is not configured alongside SNMP version 3, or
     that it is bound to a management interface that no untrusted path reaches. On a
     Cisco device, `show snmp user` displays the configured users and their versions.
  4. Confirm that no configuration transfer uses FTP or TFTP. On Cisco IOS, `copy
     tftp:` and `copy ftp:` are the transfer mechanisms, and their use is visible in
     the change history.
  5. Confirm that any exception is recorded with the interface it binds to, the reason
     it is retained and the review date.
- **Expected Result:** No cleartext or obsolete management protocol is reachable from
  an untrusted path, and every exception is individually recorded.
- **Evidence:** The service configuration for each device class, the SNMP user list,
  the change history for configuration transfers, and the exception register.
- **Remediation:** Disable the obsolete services, retaining only the encrypted
  protocol. Where a device cannot be reconfigured immediately, restrict its access to
  the management network at the enforcement point and record the exception with a
  review date. Apply the change in a maintenance window with a tested rollback, because
  disabling Telnet while the only configured path to the device is a Telnet session
  locks the administrator out.
- **References:** IETF RFC 4253, The Secure Shell (SSH) Transport Layer Protocol —
  <https://www.rfc-editor.org/info/rfc4253>; IETF RFC 3411, An Architecture for Describing
  SNMP Management Frameworks, Section 4 —
  <https://www.rfc-editor.org/info/rfc3411>; NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-PROTO-002 SNMPv3 Authentication and Privacy Are Configured With Current Algorithms

- **Requirement:** Every SNMPv3 user is configured with both an authentication
  protocol and a privacy protocol, using the current HMAC-SHA-2 authentication
  protocol identifiers and a supported encryption algorithm, and no user is configured
  with the `noAuthNoPriv` or `authNoPriv` security level.
- **Security Objective:** Management queries are authenticated, so that only a
  party possessing the key can read or modify the management information, and the
  content of a management query is not exposed in cleartext on the network.
- **Risk:** The `noAuthNoPriv` level provides no protection at all: any party with
  network position can read the management information base and, where the
  configuration permits, modify it. `authNoPriv` authenticates but leaves the content
  visible. The older HMAC-MD5 and HMAC-SHA-1 authentication protocols are weaker than
  their successors and should not be offered.
- **Applicability:** Applies wherever SNMP is used. An environment that does not use
  SNMP records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the users and their security levels. On Cisco IOS, `show snmp user`
     displays each user with the authentication and privacy protocols and the security
     level; read access in an operational role is sufficient.
  2. Confirm that the authentication protocol is one of the HMAC-SHA-2 identifiers
     rather than HMAC-MD5 or HMAC-SHA-1, and that the privacy protocol is a supported
     encryption algorithm.
  3. On Juniper Junos, `show configuration system snmp` displays the `user` entries
     with their `authentication-type`, `privacy-type` and `security-level`.
  4. Confirm that the user names are individual and that no user is shared between
     systems or between sites.
  5. Confirm that the keys are stored through the key management procedure and are
     not written into the configuration in cleartext.
- **Expected Result:** Every SNMPv3 user has both authentication and privacy with
  current algorithms, and no user operates at a security level that provides neither
  or only authentication.
- **Evidence:** The SNMP user listing, the configuration, and the key management
  record for each user key.
- **Remediation:** Reconfigure each user with the current authentication and privacy
  protocols and the `authPriv` security level. Where a monitoring platform supports
  only an older algorithm, constrain the platform's access to the management network,
  record the constraint and its compensating control, and schedule the upgrade.
- **References:** IETF RFC 7860, HMAC-SHA-2 Authentication Protocols in User-Based
  Security Model (USM) for SNMPv3, Section 5 —
  <https://www.rfc-editor.org/info/rfc7860>; IETF RFC 3414, User-based Security Model
  (USM) for SNMPv3, Section 5 —
  <https://www.rfc-editor.org/info/rfc3414>

### NET-PROTO-003 SNMP Access Is Restricted by View Definition and by Transport Source

- **Requirement:** SNMP access is restricted to named users by a view that limits
  each user to the management objects its function requires, the transport source is
  restricted to the designated management sources, and the write access granted to a
  user is limited to the objects the user must change.
- **Security Objective:** A management credential grants access to the objects its
  function needs and nothing more.
- **Risk:** The default SNMP view exposes the entire management information base. A
  monitoring credential that holds the default view can therefore read the
  configuration of every device through SNMP, and where the write view is also the
  default, it can change it. Reading the configuration discloses the device's
  community strings, its keys and its addresses in a single query.
- **Applicability:** Applies wherever SNMP is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the view definitions and the view each user is associated with. On Cisco
     IOS, `show snmp view` displays the view names and the object trees they include;
     read access in an operational role is sufficient.
  2. Confirm that no user is associated with a view that includes the whole tree, and
     that the monitoring users' views are limited to the object identifiers they
     poll.
  3. Confirm the write access. On Cisco IOS, `show snmp user` displays the access mode
     for each user; confirm that read-write access is granted only to the users that
     must change configuration, and that no monitoring user holds it.
  4. Confirm the source restriction — that the SNMP service is reachable only from the
     designated management sources, at the device and at the enforcement point.
  5. Confirm that the transport restriction is enforced in the configuration rather
     than only at the network layer.
- **Expected Result:** Each SNMP user is restricted to a defined view and to the
  sources from which it is permitted to connect, and write access is limited.
- **Evidence:** The view definitions, the user-to-view mapping, the access modes, and
  the source restriction configuration.
- **Remediation:** Create the views the monitoring platforms require, associate each
  user with the narrowest view that meets its function, and remove read-write access
  from the users that do not need it. Apply the change with a rollback, because a view
  that omits an object the monitoring platform polls causes the monitoring to fail.
- **References:** IETF RFC 3415, View-based Access Control Model (VACM) for SNMP,
  Section 3 — <https://www.rfc-editor.org/info/rfc3415>; NIST SP 800-41 Rev. 1, Section 4
  — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-PROTO-004 SSH Is Configured With Current Algorithms and With Restricted Authentication

- **Requirement:** The SSH implementation offers only the current key exchange,
  cipher, message authentication and host key algorithms, password authentication is
  disabled for network access, direct root login is disabled, and forwarding and other
  optional features that are not required are disabled.
- **Security Objective:** The administrative channel is protected by algorithms with no
  known weakness and is not reachable by a password alone.
- **Risk:** SSH implementations offer a wide set of algorithms, and the default
  configuration commonly still includes key exchange methods and ciphers that are
  deprecated, along with the RSA signature algorithm that uses SHA-1. The
  `ssh-rsa` and `ssh-dss` public key algorithms are withdrawn in practice even where
  the specification has not removed them, and the `ssh-rsa` signature format is
  distinct from the `rsa-sha2` family that replaces it. Forwarding features, where
  enabled, permit a client to tunnel traffic through the server or to reach services on
  the server's own network.
- **Applicability:** Applies to every host and device in scope that offers SSH.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the algorithm configuration. On an OpenSSH server, the `KexAlgorithms`,
     `Ciphers`, `MACs`, `HostKeyAlgorithms` and `PubkeyAcceptedAlgorithms` directives in
     `/etc/ssh/sshd_config` set the offered set; `sshd -T` prints the effective
     configuration, including the values in effect from any included files, and
     requires read access to the configuration and to the host keys.
  2. Confirm that no deprecated algorithm is offered: the `ssh-rsa` and `ssh-dss`
     public key algorithms, `diffie-hellman-group1-sha1`, the CBC-mode ciphers and the
     HMAC-SHA-1 message authentication algorithms.
  3. Confirm the authentication configuration. `sshd -T` reports `passwordauthentication
     no` and `permitrootlogin no` when they are set; confirm that the `PermitRootLogin`
     value is `no` or `prohibit-password`.
  4. Confirm that `AllowTcpForwarding`, `AllowAgentForwarding` and `X11Forwarding` are
     disabled, or that each is required and recorded.
  5. Confirm that the maximum authentication attempts and the login grace time are set,
     and that a password-based attempt cannot be made indefinitely.
- **Expected Result:** Only current algorithms are offered, network password
  authentication is disabled, direct root login is disabled, and the optional
  forwarding features are disabled unless required.
- **Evidence:** The effective SSH configuration and the algorithm directives.
- **Remediation:** Restrict the algorithm sets to the current ones, disable password
  authentication and direct root login, and disable the forwarding features. Apply the
  change with a tested rollback and verify that a second administrator can still
  connect before removing the previous method, since an algorithm change that excludes
  the client in use locks every administrator out.
- **References:** IETF RFC 8332, Use of RSA Keys with SHA-256 and SHA-512 in the
  Secure Shell (SSH) Protocol, Section 3 —
  <https://www.rfc-editor.org/info/rfc8332>; IETF RFC 4253, Section 7 —
  <https://www.rfc-editor.org/info/rfc4253>; IETF RFC 4252, Section 4 —
  <https://www.rfc-editor.org/info/rfc4252>

### NET-PROTO-005 IPsec Security Associations Use Current Algorithms, Enforce Anti-Replay and Rekey

- **Requirement:** Every IPsec security association uses an integrity or encryption
  algorithm from the current approved set, the anti-replay window is enabled and sized
  in proportion to the traffic rate, the security association has a bounded lifetime
  and is rekeyed before it expires, and perfect forward secrecy is provided by the key
  exchange in use.
- **Security Objective:** The protected traffic cannot be decrypted after the key is
  compromised, and a captured packet cannot be replayed into the protected zone.
- **Risk:** An IPsec deployment without perfect forward secrecy means that a
  compromise of the long-term key exposes every recorded session. Without anti-replay,
  a captured packet is accepted again. A security association with no bounded lifetime
  holds the same key for the lifetime of the relationship, which enlarges the period
  during which a key compromise is useful.
- **Applicability:** Applies wherever IPsec is used for site-to-site tunnels or for
  transport protection. A deployment that relies on IPsec only through a managed VPN
  service records the equivalent mechanism applied by the service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the algorithms configured for the protected traffic. On a Linux host with
     strongSwan, `ipsec status` and `ipsec pki --print` display the current
     configuration, including the proposal list and the installed keys; the command
     requires root privilege. On Cisco IOS, `show crypto ipsec sa` and `show crypto
     ipsec profile` display the active security associations and the proposal;
     read access in an operational role is sufficient.
  2. Confirm that the encryption and integrity algorithms are from the current
     approved set, and that the key exchange provides perfect forward secrecy.
  3. Confirm that the anti-replay window is enabled, that its size is recorded, and
     that it is proportionate to the traffic rate of the protected flow.
  4. Confirm that the security association lifetime and rekey threshold are set and
     bounded, and that the key material is rotated before the lifetime expires.
  5. Confirm that the key material is stored through the key management procedure and
     is not readable by the service account alone.
- **Expected Result:** The protected traffic uses current algorithms with perfect
  forward secrecy, anti-replay is enabled with a recorded window size, and the keys
  are rotated on a bounded lifetime.
- **Evidence:** The proposal configuration, the active security association listing,
  the recorded anti-replay window, the lifetime settings, and the key management
  record.
- **Remediation:** Replace the algorithms in the proposal list with the current ones,
  enable anti-replay with a window sized for the flow rate, and set a bounded
  lifetime. Apply the change to one security association at a time in a maintenance
  window, because a proposal that is not accepted by the peer drops the protected
  traffic entirely.
- **References:** IETF RFC 4301, Security Architecture for the Internet Protocol,
  Section 3 — <https://www.rfc-editor.org/info/rfc4301>; IETF RFC 4303, IP Encapsulating
  Security Payload (ESP), Section 3.4 —
  <https://www.rfc-editor.org/info/rfc4303>; IETF RFC 4868, Using HMAC-SHA-256,
  HMAC-SHA-384, and HMAC-SHA-512 with IPsec —
  <https://www.rfc-editor.org/info/rfc4868>

### NET-PROTO-006 RADIUS and TACACS+ Shared Secrets Are Protected, Unique and Transmitted Securely

- **Requirement:** The shared secret used by each network access server and each
  backend server is unique to that pairing, is not a vendor default, is stored through
  the secret management procedure, and the protocol's transport protects the secret
  and the credentials it carries, and where the protocol offers stronger separation of
  the authentication, authorisation and accounting functions, that separation is used.
- **Security Objective:** Possession of one backend secret does not yield access to
  another, and the credentials are not exposed to anyone with network position.
- **Risk:** The RADIUS shared secret is a single symmetric secret that both
  authenticates the server and protects every credential in the exchange. It is
  commonly stored in the configuration in a form that can be recovered, it is often
  shared between servers, and a single secret compromised yields the credentials of
  every user who authenticates through it.
- **Applicability:** Applies wherever RADIUS or TACACS+ is used.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the shared secret inventory — which servers share which secret, and
     whether any secret is used by more than one pairing.
  2. Confirm the secrets are not written into the configuration as recoverable
     plaintext. On Cisco IOS, the `key` string in the `radius server` stanza
     references a key stored in the key store rather than embedding the secret; the
     running configuration does not display it.
  3. Confirm the transport protection. RADIUS over TLS, defined by the radsec
     specification, protects the exchange; TACACS+ over TLS protects it in the same
     way. Confirm the configured transport for each pairing and record any pairing
     that is not protected, with the compensating control.
  4. Confirm that TACACS+ is used where the separation of the authentication,
     authorisation and accounting functions matters, and that the RADIUS dynamic
     authorisation extension is enabled where a session must be able to be terminated
     after it is established.
  5. Confirm the secret rotation interval is defined and that the rotation procedure
     accounts for the coordination between the peers.
- **Expected Result:** Every shared secret is unique to its pairing, stored under the
  secret management procedure, and transmitted over a protected channel.
- **Evidence:** The shared secret inventory, the configuration showing the key
  references, the transport configuration, and the rotation schedule.
- **Remediation:** Replace any shared, default or recoverable secret with a unique
  secret stored in the key store, and enable the protected transport for each pairing.
  Plan the rotation as a coordinated change with a rollback, because a mismatch during
  the rotation causes an authentication outage.
- **References:** IETF RFC 2865, Remote Authentication Dial-In User Service (RADIUS),
  Section 3 — <https://www.rfc-editor.org/info/rfc2865>; IETF RFC 6614, Transport Layer
  Security (TLS) Encryption for RADIUS —
  <https://www.rfc-editor.org/info/rfc6614>; IETF RFC 8907, The Terminal Access
  Controller Access-Control System Plus (TACACS+) Protocol —
  <https://www.rfc-editor.org/info/rfc8907>; IETF RFC 5176, Dynamic Authorization
  Extensions to RADIUS — <https://www.rfc-editor.org/info/rfc5176>

### NET-PROTO-007 Kerberos Principals and Keys Are Protected and the Service Identity Is Correct

- **Requirement:** Each Kerberos principal has a key that meets the organisation's
  cryptographic policy and is stored so that it cannot be read by an unprivileged
  party, the password policy for principal passwords is enforced, the service
  principal name registered for each service matches the name clients actually
  request, and the ticket lifetime and renewal policy are bounded.
- **Security Objective:** A ticket is issued only to a party that holds the right key,
  and it is accepted only by the service it was issued for.
- **Risk:** A service principal that is registered under a name the client does not
  request causes the client to fail, which creates pressure to disable the name check
  or to introduce a wildcard principal. A principal whose key is readable from the
  host filesystem can be impersonated by anyone who obtains that file. A password
  policy that permits a long-lived password on a privileged principal defeats the
  ticket's advantage over a shared secret.
- **Applicability:** Applies wherever Kerberos is used. An environment without Kerberos
  records this control as not applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the principal and key policy for each principal, and that the key meets
     the organisation's cryptographic policy. On a Linux host, `klist -k` displays the
     local keyring and requires read access to the keytab file, which is normally
     restricted to the service account.
  2. Confirm that the keytab file permissions are restricted to the service account
     that requires it, and that the file is not in a directory served by a web server
     or a file share.
  3. Confirm the service principal names registered for each service. On a Linux
     host, `klist -k` lists the principals held in the local keytab; in Active
     Directory, `setspn -L <host>` (or `setspn -Q <serviceclass>/<host>`) lists the
     service principal names registered in the directory. (`klist -s` only tests
     ticket-cache validity silently; it lists nothing.)
  4. Confirm the password policy for principal passwords and that the password
     lifetime is bounded relative to the ticket lifetime.
  5. Confirm the ticket lifetime and the renewal policy, and that the maximum
     renewable lifetime is bounded.
- **Expected Result:** The principal keys are protected and meet the cryptographic
  policy, the service principal names match what the clients request, and the ticket
  lifetimes are bounded.
- **Evidence:** The keytab permissions, the principal list, the password and ticket
  policy configuration, and the key algorithm used.
- **Remediation:** Correct the keytab permissions, replace keys that do not meet the
  cryptographic policy, correct the service principal registrations to match the names
  the clients request, and bound the ticket lifetimes. Where a principal name is
  currently registered as a wildcard, replace it with the specific name.
- **References:** IETF RFC 4120, The Kerberos Network Authentication Service (V5),
  Section 3 — <https://www.rfc-editor.org/info/rfc4120>; NIST SP 800-57 Part 1 Rev. 5,
  Recommendation for Key Management: Part 1 —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### NET-PROTO-008 Directory Protocols Do Not Transmit Credentials in Cleartext and Referrals Are Controlled

- **Requirement:** Bind operations that carry a password are performed over a protected
  transport, simple bind is not permitted over an unprotected connection except for
  the specific case of an anonymous or unauthenticated bind that carries no
  credential, and referrals returned by a directory server are either signed and
  validated or not honoured, so that a referral cannot redirect a client to a
  server the organisation does not control.
- **Security Objective:** Directory credentials are not exposed in cleartext, and a
  client is not redirected by an attacker into authenticating to a server of the
  attacker's choosing.
- **Risk:** A simple bind over a cleartext connection transmits the password
  directly. An unsigned referral is a redirection that the client follows
  automatically: an attacker who can modify the referral response in transit causes
  the client to present its credential to a server the attacker controls, and the
  directory protocol's own confidentiality features do not protect against this
  because the referral is honoured before the new connection is secured.
- **Applicability:** Applies wherever the directory service is used by clients.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the connection to the directory server uses a protected transport.
     On Linux with OpenLDAP, `ldapsearch -ZZ -H ldaps://<directory> -b '' -s base
     '(objectClass=*)' namingContexts` confirms that the StartTLS extension is
     available and negotiated; the command requires no privilege on the directory
     server and no credentials to read the root DSE.
  2. Confirm that the client configuration refuses an unencrypted bind that carries a
     credential. Demonstrate it by attempting a simple bind over plaintext
     `ldap://` (for example `ldapsearch -x -H ldap://<dc> -D <user> -W -b '' -s base`
     `(objectClass=*)`, or the Connect/Bind dialogs of the Windows `ldp.exe` GUI
     against port 389) and confirming the server refuses it or requires
     confidentiality; the secure channel requirement is asserted by the domain
     controller's own configuration rather than by each client.
  3. Confirm the referral handling. On an OpenLDAP client, `REFERRALS <on|off>` in
     `ldap.conf` (default on) controls whether referrals are automatically
     followed; confirm that referrals are not followed automatically, or that
     followed referrals are validated (protected transport and trusted targets).
  4. Confirm that the directory server's own administrative operations, and the
     replication traffic between servers, are protected in the same way.
- **Expected Result:** No credential is transmitted in cleartext, and a referral
  cannot direct a client to an unintended server.
- **Evidence:** The client transport configuration, the referral handling
  configuration, and the replication configuration.
- **Remediation:** Require the protected transport for every bind that carries a
  credential, and configure the clients either to refuse unsigned referrals or to
  validate signed ones. Where the referral must be honoured for the directory's own
  operation, restrict the referral targets to the organisation's own servers.
- **References:** IETF RFC 4511, Lightweight Directory Access Protocol (LDAP): The
  Protocol, Sections 4.2 and 5 —
  <https://www.rfc-editor.org/info/rfc4511>; NIST SP 800-52 Rev. 2 (under review) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-PROTO-009 Time Synchronisation Is Restricted to Authorised Sources and Authenticated Where the Protocol Supports It

- **Requirement:** The network devices and servers in scope accept time updates only
  from the organisation's designated time sources, the sources are configured
  explicitly rather than by discovery, the mode and stratum of each source are
  recorded, and where the protocol provides for authenticated time — the network time
  security extension — it is used for the sources from which the organisation depends
  on time accuracy.
- **Security Objective:** A party outside the organisation cannot manipulate the
  environment's clock, and the organisation's own record of time is consistent across
  the estate.
- **Risk:** A device that accepts time updates from an unauthorised source can be
  moved backwards, which invalidates certificates, breaks Kerberos ticket validity
  and expires logged sessions early. An attacker who moves the clock of a
  authentication server can obtain a ticket that remains valid beyond its intended
  lifetime.
- **Applicability:** Applies to every device and server in scope that maintains a
  clock.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the configured time sources and that no other source is accepted. On
     Cisco IOS, `show ntp associations` displays the configured peers with their
     status and stratum, and `show running-config | include ntp` displays the
     configuration; read access in an operational role is sufficient.
  2. Confirm that the sources are configured explicitly and that the device does not
     accept a source that merely announces itself as a time server.
  3. Confirm the stratum of each source and that no source's stratum is worse than the
     organisation's requirement.
  4. Confirm that the time server itself is protected — that its administrative
     access is restricted and that the network time security extension is used where
     the organisation depends on the accuracy of the time.
  5. Confirm that the environment monitors the offset of each device and alerts on a
     breach of the tolerance, as described in
     [Network Traffic Monitoring](network-traffic-monitoring.md).
- **Expected Result:** Only the designated sources can set the clock, the sources'
  stratum is recorded and acceptable, and authenticated time is used where the
  organisation depends on it.
- **Evidence:** The time source configuration and the association listing, the
  recorded stratum, the time server's own access control, and the offset monitoring.
- **Remediation:** Configure the designated sources explicitly, restrict the source
  list, and enable authenticated time for the sources on which the organisation's
  authentication and certificate validity depend. Where a peer cannot support
  authenticated time, restrict it to the management network and record the constraint.
- **References:** IETF RFC 5905, Network Time Protocol Version 4: Protocol and
  Algorithms Specification, Section 6 —
  <https://www.rfc-editor.org/info/rfc5905>; IETF RFC 8915, Network Time Security for the
  Network Time Protocol, Section 3 —
  <https://www.rfc-editor.org/info/rfc8915>; NIST SP 800-92 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### NET-PROTO-010 Security-Relevant Event Forwarding Uses an Authenticated and Encrypted Transport

- **Requirement:** The transport used to forward security-relevant events — device
  logs, audit records and alarm notifications — authenticates the sender and the
  receiver and protects the content, the receiving side rejects events that arrive
  without the expected authentication, and the credential used is dedicated to the
  forwarding function.
- **Security Objective:** An event cannot be forged, altered or suppressed by a party
  that can reach the receiving system.
- **Risk:** The classic use of the syslog protocol sends events as cleartext UDP to
  a collector, with the source address used as the only identity. Anyone who can
  reach the collector can inject events that impersonate a device, and anyone on the
  path can alter or suppress the real ones. A monitoring system that accepts an
  unauthenticated event source cannot be relied upon for an investigation.
- **Applicability:** Applies wherever security-relevant events are forwarded off the
  device that produces them.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the forwarding transport. On a Linux host using rsyslog, the
     `omfwd` module's `StreamDriver.Name` and `StreamDriver.Transport` settings in
     `/etc/rsyslog.conf` define the transport; the configuration file is readable
     without privilege on a default installation, and the running configuration is
     shown by `rsyslogd -N1`, which requires no privilege.
  2. Confirm that the transport uses TLS and that the receiver's certificate is
     validated against a trusted anchor and the expected name.
  3. Confirm that the receiving side rejects an event that arrives without the
     expected authentication rather than accepting it with a warning.
  4. Confirm that the forwarding credential is dedicated to the forwarding function
     and is not the credential used for the administrative access to the device.
  5. Confirm that the transport carries the events from the devices whose logs carry
     the greatest evidentiary weight — the network devices, the authentication servers
     and the security platform itself.
- **Expected Result:** Event forwarding is mutually authenticated and encrypted, the
  receiver rejects unauthenticated events, and the forwarding credential is dedicated.
- **Evidence:** The forwarding configuration, the transport and certificate
  configuration, the receiver's rejection behaviour, and the coverage list.
- **Remediation:** Move the forwarding to a transport that authenticates both ends
  and encrypts the content, configure the receiver to reject unauthenticated events,
  and issue a dedicated forwarding credential.
- **References:** IETF RFC 5424, The Syslog Protocol, Section 8.2 —
  <https://www.rfc-editor.org/info/rfc5424>; IETF RFC 5425, Transport Layer Security
  (TLS) Transport Mapping for Syslog —
  <https://www.rfc-editor.org/info/rfc5425>; NIST SP 800-92, Guide to Computer Security
  Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-PROTO-001 | Cleartext and Obsolete Management Protocols Are Not Offered | Required | NOT-TESTED | | | | |
| NET-PROTO-002 | SNMPv3 Authentication and Privacy Are Configured With Current Algorithms | Required | NOT-TESTED | | | | |
| NET-PROTO-003 | SNMP Access Is Restricted by View Definition and by Transport Source | Required | NOT-TESTED | | | | |
| NET-PROTO-004 | SSH Is Configured With Current Algorithms and With Restricted Authentication | Required | NOT-TESTED | | | | |
| NET-PROTO-005 | IPsec Security Associations Use Current Algorithms, Enforce Anti-Replay and Rekey | Required | NOT-TESTED | | | | |
| NET-PROTO-006 | RADIUS and TACACS+ Shared Secrets Are Protected, Unique and Transmitted Securely | Required | NOT-TESTED | | | | |
| NET-PROTO-007 | Kerberos Principals and Keys Are Protected and the Service Identity Is Correct | Required | NOT-TESTED | | | | |
| NET-PROTO-008 | Directory Protocols Do Not Transmit Credentials in Cleartext and Referrals Are Controlled | Required | NOT-TESTED | | | | |
| NET-PROTO-009 | Time Synchronisation Is Restricted to Authorised Sources and Authenticated Where the Protocol Supports It | Required | NOT-TESTED | | | | |
| NET-PROTO-010 | Security-Relevant Event Forwarding Uses an Authenticated and Encrypted Transport | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 10 / 0 |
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
- NIST SP 800-52 Rev. 2 (under review), _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security Implementations_ (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- IETF RFC 2131, _Dynamic Host Configuration Protocol_ (1997) —
  <https://www.rfc-editor.org/info/rfc2131> — IETF Trust legal provisions
- IETF RFC 2865, _Remote Authentication Dial-In User Service (RADIUS)_ (2000) —
  <https://www.rfc-editor.org/info/rfc2865> — IETF Trust legal provisions
- IETF RFC 3411, _An Architecture for Describing SNMP Management Frameworks_ (2002) —
  <https://www.rfc-editor.org/info/rfc3411> — IETF Trust legal provisions
- IETF RFC 3414, _User-based Security Model (USM) for version 3 of the Simple Network
  Management Protocol (SNMPv3)_ (2002) —
  <https://www.rfc-editor.org/info/rfc3414> — IETF Trust legal provisions
- IETF RFC 3415, _View-based Access Control Model (VACM) for the Simple Network
  Management Protocol (SNMP)_ (2002) —
  <https://www.rfc-editor.org/info/rfc3415> — IETF Trust legal provisions
- IETF RFC 4120, _The Kerberos Network Authentication Service (V5)_ (2006) —
  <https://www.rfc-editor.org/info/rfc4120> — IETF Trust legal provisions
- IETF RFC 4252, _The Secure Shell (SSH) Authentication Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4252> — IETF Trust legal provisions
- IETF RFC 4253, _The Secure Shell (SSH) Transport Layer Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4253> — IETF Trust legal provisions
- IETF RFC 4301, _Security Architecture for the Internet Protocol_ (2005) —
  <https://www.rfc-editor.org/info/rfc4301> — IETF Trust legal provisions
- IETF RFC 4303, _IP Encapsulating Security Payload (ESP)_ (2005) —
  <https://www.rfc-editor.org/info/rfc4303> — IETF Trust legal provisions
- IETF RFC 4511, _Lightweight Directory Access Protocol (LDAP): The Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4511> — IETF Trust legal provisions
- IETF RFC 4868, _Using HMAC-SHA-256, HMAC-SHA-384, and HMAC-SHA-512 with IPsec_
  (2007) — <https://www.rfc-editor.org/info/rfc4868> — IETF Trust legal provisions
- IETF RFC 5176, _Dynamic Authorization Extensions to RADIUS_ (2008) —
  <https://www.rfc-editor.org/info/rfc5176> — IETF Trust legal provisions
- IETF RFC 5424, _The Syslog Protocol_ (2009) —
  <https://www.rfc-editor.org/info/rfc5424> — IETF Trust legal provisions
- IETF RFC 5425, _Transport Layer Security (TLS) Transport Mapping for Syslog_ (2009) —
  <https://www.rfc-editor.org/info/rfc5425> — IETF Trust legal provisions
- IETF RFC 5905, _Network Time Protocol Version 4: Protocol and Algorithms
  Specification_ (2010) — <https://www.rfc-editor.org/info/rfc5905> — IETF Trust legal
  provisions
- IETF RFC 6614, _Transport Layer Security (TLS) Encryption for RADIUS_ (2012) —
  <https://www.rfc-editor.org/info/rfc6614> — IETF Trust legal provisions
- IETF RFC 7860, _HMAC-SHA-2 Authentication Protocols in User-Based Security Model
  (USM) for SNMPv3_ (2015) —
  <https://www.rfc-editor.org/info/rfc7860> — IETF Trust legal provisions
- IETF RFC 8332, _Use of RSA Keys with SHA-256 and SHA-512 in the Secure Shell (SSH)
  Protocol_ (2018) — <https://www.rfc-editor.org/info/rfc8332> — IETF Trust legal
  provisions
- IETF RFC 8907, _The Terminal Access Controller Access-Control System Plus (TACACS+)
  Protocol_ (2020) — <https://www.rfc-editor.org/info/rfc8907> — IETF Trust legal
  provisions
- IETF RFC 8915, _Network Time Security for the Network Time Protocol_ (2020) —
  <https://www.rfc-editor.org/info/rfc8915> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
