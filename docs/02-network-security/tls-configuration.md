# TLS Configuration

## Metadata

- **Checklist ID:** NET-TLS
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Semiannual
- **Applicable Environments:** All environments where TLS protects traffic, including web services, APIs, mail and management interfaces
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

TLS is the transport protection on which most of the environment's confidential traffic
depends, and its configuration is where the majority of practical protocol weaknesses
surface. This checklist verifies that the deployment uses a current protocol version and
algorithm set, that the certificate proves the identity the client expects, that the
negotiation cannot be weakened by a peer, and that the deployment's weaknesses are known
and monitored.

The requirements distinguish:

- **Secure default configuration** — settings that should be in place everywhere.
- **Context-dependent configuration** — settings whose correct value depends on the
  environment, such as whether a legacy client must be supported, and which is therefore a
  decision that must be recorded rather than assumed.

## 2. Scope

**In scope**

- Protocol version and cipher suite selection
- Certificate and identity validation, including name matching
- Renegotiation, resumption, session ticket and 0-RTT behaviour
- The failure behaviour of the TLS endpoint on error
- The monitoring of the deployment's configuration and of handshake failures
- The cryptographic agility of the deployment

**Out of scope**

- The web application's own input handling, session management and authorisation — see
  [04 · Web Application Security](../04-web-application-security/index.md)
- The identity lifecycle of the certificates themselves, which is covered by
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)
- IPsec, SSH and other protocols that provide their own transport security — see
  [Secure Network Protocols](secure-network-protocols.md)

## 3. Applicability

Every control applies to any TLS endpoint in scope. Controls that apply to an internet
reachable endpoint state that dependency explicitly, because the exposure changes the
acceptable configuration and the required monitoring.

## 4. Prerequisites

- **Access required:** the TLS endpoint configuration, the certificate chain as served,
  and the network monitoring configuration.
- **Permissions:** read access to the service configuration. Certificate inspection is
  performed from a test host using the endpoint's own public certificate, which needs no
  privilege on the server; retrieving a private key requires administrative privilege and
  must not be performed as part of this checklist.
- **Preparation:** record, for each TLS endpoint, the service, the exposure (internet
  facing or internal), the clients that must be supported, and the owning team.
- **Authorisation:** the handshake and probing checks in NET-TLS-001, NET-TLS-002,
  NET-TLS-003, NET-TLS-004 and NET-TLS-007 — and the scanner option in NET-TLS-006 —
  are **active** checks. They open TLS connections to a service the assessor is
  authorised to test, and require no credentials. They must not be run against
  services that are not in scope.

### Verification safety

| Control | Type | Notes |
|---|---|---|
| NET-TLS-005, NET-TLS-008, NET-TLS-009 | Passive | Configuration, monitoring and assessment-record inspection |
| NET-TLS-001, NET-TLS-002, NET-TLS-003, NET-TLS-004, NET-TLS-007 | Active | Handshake / cipher-suite / certificate / error probing against an in-scope endpoint |
| NET-TLS-006 | Passive or active | Passive by configuration inspection; active when the scanner (testssl.sh) option is used |

The handshake tests are non-destructive: they negotiate a session and close it. They do
not send application data, do not authenticate and do not change server state. They
may generate log entries, which should be expected.

## 5. Security Checklist

### NET-TLS-001 Only TLS 1.2 and TLS 1.3 Are Offered

- **Requirement:** The endpoint negotiates only TLS 1.2 and TLS 1.3, and does not offer
  SSL 2.0, SSL 3.0, TLS 1.0, TLS 1.1, or any vendor-specific variant of them.
- **Security Objective:** The transport uses a protocol version with no publicly known
  weakness in its record protection or handshake.
- **Risk:** TLS 1.0 and TLS 1.1 are deprecated by RFC 8996 because of their known
  weaknesses, and SSLv3 and SSLv2 are broken. An endpoint that still offers them can be
  negotiated down to a vulnerable version by an attacker even when the client is modern.
- **Applicability:** Applies to every TLS endpoint in scope. Where a legacy client
  requires an older version, the exception must be recorded with its own expiry and a
  compensating control.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. From an authorised test host, run `openssl s_client -connect <host>:<port>
     -tls1_1 </dev/null` and confirm the handshake fails. Repeat with `-tls1` for TLS 1.0.
     The command requires no privilege on the server and no credentials.
  2. Inspect the service configuration and confirm the enabled protocol list contains only
     TLS 1.2 and TLS 1.3. For nginx, `nginx -T` prints the effective configuration and
     requires read access to the configuration files; for Apache httpd, `apachectl -S -t
     -D DUMP_VHOSTS` prints the virtual host configuration.
  3. Confirm that a downgrade to a legacy version is not possible by any other means,
     including a separate listener or an alternate port.
- **Expected Result:** Only TLS 1.2 and TLS 1.3 are offered, and a handshake attempt
  with TLS 1.0 or TLS 1.1 fails.
- **Evidence:** The failed handshake output, the effective protocol configuration, and the
  exception register where an older version is retained.
- **Remediation:** Remove the deprecated versions from the protocol list. Apply the change
  during a maintenance window with the previous configuration retained, and confirm that
  the clients in use still connect — a legacy client that can no longer negotiate will
  fail visibly, which is the intended behaviour, but it must be discovered during a
  controlled window rather than in production.
- **References:** IETF RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3,
  Section 9.1 — <https://www.rfc-editor.org/info/rfc9846>; IETF RFC 8996, Deprecating TLS 1.0
  and TLS 1.1 — <https://www.rfc-editor.org/info/rfc8996>; NIST SP 800-52 Rev. 2 (under review), Section 3.1
  — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-TLS-002 Only Strong Cipher Suites Are Offered

- **Requirement:** The endpoint's cipher suite list contains only suites that provide
  forward secrecy and authenticated encryption with a contemporary key exchange, and
  contains no suite using a fixed or RSA key exchange, CBC-mode encryption, or a legacy
  hash.
- **Security Objective:** The negotiated session provides forward secrecy and
  authenticated encryption.
- **Risk:** A suite that offers no forward secrecy means that the compromise of the
  server's private key at any later point exposes all traffic recorded before the
  compromise. A CBC-mode suite reintroduces a class of padding oracle and timing attacks.
- **Applicability:** Applies to every TLS endpoint in scope. For TLS 1.3 the applicable
  suites are fixed by the protocol; the requirement therefore applies in practice to the
  TLS 1.2 suite list.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. From an authorised test host, enumerate the suites the server accepts. A
     single handshake negotiates exactly one suite, so repeat the probe per
     candidate cipher — `openssl s_client -connect <host>:<port> -tls1_2 -cipher
     <suite> -brief </dev/null` for each suite of interest — or use a scanner such
     as testssl.sh or `nmap --script ssl-enum-ciphers`. Record which handshakes
     complete. The probes need no privilege on the server.
  2. Inspect the configured cipher list and confirm every entry uses ECDHE or DHE key
     exchange with an AEAD cipher such as AES-GCM or ChaCha20-Poly1305.
  3. Confirm that no entry uses a fixed RSA key exchange, CBC mode, RC4, 3DES, or a
     non-forward-secret suite.
- **Expected Result:** The accepted suite list contains only forward-secret AEAD suites.
- **Evidence:** The handshake output listing the accepted suites and the configured cipher
  list.
- **Remediation:** Replace the cipher list with the organisation's approved set. Apply the
  change in a maintenance window, and confirm the affected clients still negotiate —
  remove suites one at a time, starting with the weakest, and observe the handshake
  failure rate.
- **References:** NIST SP 800-52 Rev. 2 (under review), Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>; IETF RFC 9846, Section 9.1 —
  <https://www.rfc-editor.org/info/rfc9846>; NIST SP 800-131A Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>

### NET-TLS-003 The Certificate Chain Is Complete and the Private Key Is Protected

- **Requirement:** The endpoint presents a complete chain to a trusted root, the
  certificate is within its validity period, the private key is stored where it cannot be
  read by the service account alone, and the key algorithm and key length are current.
- **Security Objective:** The service identity the client validates corresponds to an
  identity the organisation controls, and the key cannot be extracted from a running
  process or a routine file read.
- **Risk:** An incomplete chain causes validation to fail for clients that do not
  complete the chain, which produces an availability problem and a temptation to disable
  validation. A key readable by the service account is readable by anything that can
  compromise that account.
- **Applicability:** Applies to every TLS endpoint in scope.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. From an authorised test host, run `openssl s_client -connect <host>:<port> -showcerts
     </dev/null` and confirm the chain is presented in order, ending at a root the
     client trusts. The command requires no privilege on the server.
  2. Run `openssl x509 -noout -dates -issuer -subject -text` on the presented leaf and
     confirm the validity period covers the intended service lifetime.
  3. Inspect the key type and size from the same output and confirm they meet the
     organisation's cryptographic policy.
  4. Confirm the private key is not readable as a file by the service account alone —
     for a file-based key, check the file permissions; for a hardware or cloud key
     service, confirm the application retrieves the key through the provider's API and
     that the provider's access policy limits it.
- **Expected Result:** A complete, trusted chain is served, the certificate is in date,
  the key meets the cryptographic policy, and the private key is not exposed as a readable
  file to the service account.
- **Evidence:** The handshake output showing the chain, the certificate details, and the
  key storage configuration.
- **Remediation:** Serve the intermediate certificates with the leaf, renew the
  certificate through the documented renewal path, and move the private key to a
  protected store — a hardware module or a managed key service with a narrowly scoped
  access policy — if it is currently stored as a file readable by the service account.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Key Management —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>; NIST SP 800-131A Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>; IETF RFC 9525, Service Identity in TLS —
  <https://www.rfc-editor.org/info/rfc9525>

### NET-TLS-004 The Client Validates the Server Identity Against the Expected Name

- **Requirement:** Clients that connect to the endpoint validate that the certificate
  matches the expected identity, using the `subjectAltName` `dNSName` entry, and do not
  rely on the certificate's Common Name for service identity.
- **Security Objective:** A valid certificate issued for a different name is not
  accepted as proof of this service's identity.
- **Risk:** A certificate issued by a trusted authority for an attacker-controlled name
  passes every other check. Name validation is the control that prevents it, and clients
  that ignore it are vulnerable regardless of how strong the cipher suite is.
- **Applicability:** Applies to every client that establishes a TLS connection, including
  service-to-service connections, monitoring agents and administrative tooling. This is an
  **active** check when verified by connecting.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm from the client configuration that peer verification is enabled and that the
     expected name is pinned or derived from a trusted source rather than accepted as
     whatever the server presents. For an OpenSSL client, the configuration is visible in
     the `SSL_CTX_set_verify` call or the equivalent application setting; for curl,
     confirm that no `--insecure` or `-k` option is used and that `--cacert` or the system
     trust store is used.
  2. Active check: from an authorised test host, run `openssl s_client -connect
     <host>:<port> -verify_hostname <expected-name> </dev/null` and confirm the verification
     succeeds. The command requires no privilege on the server and sends no application
     data.
  3. Confirm that no component in the estate is configured with certificate verification
     disabled — search the configuration and the deployment definitions for insecure
     options and for the absence of a trust configuration where one is required.
- **Expected Result:** Every client validates the expected server identity, and no
  component disables verification.
- **Evidence:** The client configuration and the successful verified handshake output.
- **Remediation:** Enable verification in the affected client and pin the expected name.
  Where a client cannot validate because the chain is incomplete, fix the chain rather
  than disabling the check.
- **References:** IETF RFC 9525, Service Identity in TLS, Sections 6 and 7 —
  <https://www.rfc-editor.org/info/rfc9525>; NIST SP 800-52 Rev. 2 (under review), Section 3.4 —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-TLS-005 The Server Does Not Accept an Arbitrary Client Certificate or Hostname

- **Requirement:** Where a server requests a client certificate, it validates it against
  a defined trust anchor and it validates the requested name against a permitted list, and
  it does not accept an arbitrary certificate presented by the client.
- **Security Objective:** Mutual authentication cannot be satisfied by any certificate the
  client happens to hold.
- **Risk:** A server that accepts any client certificate, or that matches the requested
  hostname loosely, treats the connection as mutually authenticated when it is not. The
  client then believes it is talking to an authorised peer.
- **Applicability:** Applies to every TLS endpoint that requests a client certificate.
  Endpoints that do not request one record this control as N/A with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the client certificate trust list contains only the organisation's own
     issuing authority and is not left empty or set to accept any issuer.
  2. Confirm that the server validates the requested name against a defined list, for
     example a subject alternative name or a fully qualified domain name list, and does not
     match on a suffix or a wildcard pattern that admits unrelated domains.
  3. Where the endpoint does not require a client certificate, confirm that a
     certificate request is not made in a way that reveals internal trust information
     unnecessarily.
- **Expected Result:** Client certificates are validated against a defined trust anchor
  and a permitted name list.
- **Evidence:** The client authentication configuration, the trust anchor list and the
  name matching rule.
- **Remediation:** Populate the trust anchor list with the organisation's issuing authority
  only, and configure the name validation rule to match the exact permitted identifiers.
  Apply the change with a rollback, because an over-strict rule breaks existing mutually
  authenticated clients.
- **References:** IETF RFC 9525, Service Identity in TLS —
  <https://www.rfc-editor.org/info/rfc9525>; NIST SP 800-52 Rev. 2 (under review), Section 3.5 —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-TLS-006 Renegotiation Is Restricted and Session Resumption Is Controlled

- **Requirement:** Secure renegotiation is required, insecure renegotiation is refused,
  session resumption and session tickets are either disabled or protected so that a
  session ticket cannot be used to resume a session whose identity has changed, and
  0-RTT data is either not accepted or is accepted only for requests that are safe to
  replay.
- **Security Objective:** A resumed or renegotiated session carries the same
  authentication guarantees as a full handshake, and a replayed early-data request cannot
  cause a state change.
- **Risk:** Insecure renegotiation permits a man-in-the-middle to strip the client
  certificate from a renegotiated session. Weak session ticket keys allow an attacker
  who obtains the key to decrypt recorded traffic. 0-RTT data is replayable by
  construction, so accepting it for a state-changing request allows an attacker to
  duplicate a transaction.
- **Applicability:** Applies to every TLS endpoint in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the server requires secure renegotiation (RFC 5746) and refuses the
     insecure variant. Inspect the server configuration (for example
     `SSL_OP_NO_RENEGOTIATION` where renegotiation is not required, or a
     library/version that enforces RFC 5746), or use a scanner such as testssl.sh
     (renegotiation check) against the endpoint. Note that
     `openssl s_client -legacy_renegotiation` only loosens the _client's_ own
     behaviour; it is not by itself evidence about the server.
  2. Confirm the session ticket key is not the vendor default, is stored with the same
     protection as the private key, and is rotated on a defined interval.
  3. Confirm that 0-RTT is disabled, or that the application rejects any state-changing
     request that arrives as early data.
  4. Confirm that the resumption mechanism does not allow a session to be resumed with
     different authorisation than the original session.
- **Expected Result:** Insecure renegotiation is refused, the ticket key is protected and
  rotated, and early data cannot carry a state-changing request.
- **Evidence:** The renegotiation refusal output, the ticket key configuration and
  rotation record, and the early-data handling configuration.
- **Remediation:** Enable the secure renegotiation requirement and refuse the insecure
  extension, generate a unique ticket key with the same storage protection as the private
  key, and disable 0-RTT unless the application can safely replay state-changing requests.
- **References:** IETF RFC 9846, Section 4.1.2 and Section 8 —
  <https://www.rfc-editor.org/info/rfc9846>; NIST SP 800-52 Rev. 2 (under review), Section 3.3 —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### NET-TLS-007 TLS Errors Do Not Disclose Diagnostic Information

- **Requirement:** The endpoint's error responses to a failed handshake do not include
  the negotiated protocol version, the cipher suite, certificate details, internal
  hostnames, software versions or stack traces, and the organisation's error pages do not
  display them either.
- **Security Objective:** A failed handshake returns as little information as possible
  about the server's configuration and software.
- **Risk:** Verbose TLS errors tell an attacker the server's software and configuration
  precisely enough to select an exploit, and they distinguish a misconfigured server from
  a correctly configured one.
- **Applicability:** Applies to every TLS endpoint in scope.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. From an authorised test host, connect with an unsupported protocol version and with
     a certificate that fails validation, and record the server's response. The commands
     are the `openssl s_client` invocations used in NET-TLS-001 and NET-TLS-004; the test
     host needs no privilege on the server and no credentials.
  2. Confirm the response contains no software version, no protocol detail beyond the
     negotiated result, and no internal hostname.
  3. Inspect the organisation's error pages and confirm they do not render raw error
     details from the TLS or application layer.
- **Expected Result:** Failed handshakes and error pages disclose no diagnostic detail
  beyond the minimum required to report the failure.
- **Evidence:** The captured error responses and the error page configuration.
- **Remediation:** Configure the endpoint to suppress diagnostic detail in error output,
  and configure the error handler to render a generic message with a correlation
  identifier that an administrator can use to find the detail in the logs.
- **References:** NIST SP 800-52 Rev. 2 (under review), Section 3.6 —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>; NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-TLS-008 The TLS Configuration Is Monitored for Drift and Handshake Failures Are Alerted

- **Requirement:** The effective TLS configuration of each endpoint is recorded and
  compared at a defined interval so that an unintended change is detected, and abnormal
  handshake failure rates, negotiation downgrades and certificate expiry are alerted.
- **Security Objective:** A weakening of the transport configuration is detected before it
  is exploited, and expiry does not become an outage.
- **Risk:** TLS configuration is changed by deployment pipelines, by appliance updates and
  by hand, and each change can weaken the configuration without anyone deciding to. A
  monitor that only reports expiry notices discovers the change when an attacker uses it.
- **Applicability:** Applies to every TLS endpoint in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the effective TLS configuration of each endpoint is captured on a
     defined interval and compared with the recorded baseline.
  2. Confirm that certificate expiry alerting exists, with a lead time sufficient to
     complete the documented renewal path, and record the lead time.
  3. Confirm that handshake failures, negotiation of a deprecated version and abnormal
     handshake latency generate an alert, and confirm the alert reaches a named
     destination.
  4. Confirm that the alert thresholds are recorded and were reviewed in the period.
- **Expected Result:** Configuration drift, expiry and abnormal handshake behaviour all
  produce a monitored signal with a defined response.
- **Evidence:** The configuration capture and comparison records, the expiry alert
  configuration, and the alert rules with their thresholds.
- **Remediation:** Schedule a configuration capture and comparison, configure expiry
  alerting with a lead time matched to the renewal process, and create alert rules for
  handshake failure rate and for the negotiation of a deprecated version.
- **References:** NIST SP 800-52 Rev. 2 (under review), Section 3.7 —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>; NIST SP 800-92 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-61 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### NET-TLS-009 A TLS 1.3 Deployment Is Reviewed Against the Known Weaknesses of Its Version

- **Requirement:** The organisation has assessed the specific TLS 1.3 implementation and
  configuration in use against the publicly documented weaknesses of TLS 1.3 — including
  0-RTT replay, downgrade protection, certificate compression and the behaviour of the
  implementation's own cipher suite handling — and has recorded the outcome and any
  accepted residual risk.
- **Security Objective:** The residual weaknesses of the current protocol version are
  understood and compensated for, rather than assumed away by adopting a modern version.
- **Risk:** TLS 1.3 removes whole classes of weakness but introduces and retains others.
  An organisation that has simply enabled TLS 1.3 has not assessed the properties that
  still matter for its own deployment.
- **Applicability:** Applies to every TLS endpoint in scope.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the organisation holds a current assessment of the TLS 1.3 configuration in
     use, assessed against the current registered TLS sources (IETF RFC 9325
     recommendations for secure TLS/DTLS use, IETF RFC 9846 for TLS 1.3 itself, and
     NIST SP 800-52 Rev. 2). IETF RFC 7457 (2015) summarises attacks known before
     TLS 1.3 existed and is historical context only; it is not evidence about
     TLS 1.3 weaknesses.
  2. Confirm the assessment covers the properties that remain relevant to the
     deployment: 0-RTT replay exposure, downgrade protection, session resumption
     behaviour, certificate compression, and the specific implementation's handling of
     cipher suite negotiation.
  3. Confirm each finding has an outcome — mitigated, accepted with justification, or
     transferred — and that any accepted residual risk has a review date.
- **Expected Result:** A current assessment exists covering the weaknesses that remain
  relevant to the deployment, with each finding dispositioned.
- **Evidence:** The assessment document, the findings and their dispositions, and the
  review date.
- **Remediation:** Perform or refresh the assessment for the implementation in use, and
  disposition each finding. Where the implementation has a known weakness that the
  configuration can avoid — for example by disabling 0-RTT — apply the configuration
  change rather than accepting the risk.
- **References:** IETF RFC 9325, Recommendations for Secure Use of TLS and DTLS —
  <https://www.rfc-editor.org/info/rfc9325>; IETF RFC 9846 —
  <https://www.rfc-editor.org/info/rfc9846>; NIST SP 800-52 Rev. 2 (under review) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> (IETF RFC 7457, 2015, is a
  pre-TLS-1.3 summary of known attacks, cited for historical context only)

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-TLS-001 | Only TLS 1.2 and TLS 1.3 Are Offered | Required | NOT-TESTED | | | | |
| NET-TLS-002 | Only Strong Cipher Suites Are Offered | Required | NOT-TESTED | | | | |
| NET-TLS-003 | The Certificate Chain Is Complete and the Private Key Is Protected | Required | NOT-TESTED | | | | |
| NET-TLS-004 | The Client Validates the Server Identity Against the Expected Name | Required | NOT-TESTED | | | | |
| NET-TLS-005 | The Server Does Not Accept an Arbitrary Client Certificate or Hostname | Required | NOT-TESTED | | | | |
| NET-TLS-006 | Renegotiation Is Restricted and Session Resumption Is Controlled | Required | NOT-TESTED | | | | |
| NET-TLS-007 | TLS Errors Do Not Disclose Diagnostic Information | Recommended | NOT-TESTED | | | | |
| NET-TLS-008 | The TLS Configuration Is Monitored for Drift and Handshake Failures Are Alerted | Required | NOT-TESTED | | | | |
| NET-TLS-009 | A TLS 1.3 Deployment Is Reviewed Against the Known Weaknesses of Its Version | Recommended | NOT-TESTED | | | | |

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

- NIST SP 800-52 Rev. 2 (under review), _Guidelines for the Selection, Configuration, and Use of
  Transport Layer Security Implementations_ (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US Government public domain
- NIST SP 800-57 Part 1 Rev. 5, _Recommendation for Key Management: Part 1_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US Government public domain
- NIST SP 800-61 Rev. 3, _Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management_ (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-131A Rev. 2, _Transitioning Cryptographic Technologies_ (2018) —
  <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> — US Government public domain
- IETF RFC 7457, _Summarizing Known Attacks on Transport Layer Security (TLS) and
  Datagram TLS (DTLS)_ (2015) — <https://www.rfc-editor.org/info/rfc7457> — IETF Trust legal
  provisions (pre-TLS-1.3; historical context only)
- IETF RFC 9325, _Recommendations for Secure Use of Transport Layer Security (TLS) and
  Datagram Transport Layer Security (DTLS)_ (2022) —
  <https://www.rfc-editor.org/info/rfc9325> — IETF Trust legal provisions
- IETF RFC 8996, _Deprecating TLS 1.0 and TLS 1.1_ (2021) —
  <https://www.rfc-editor.org/info/rfc8996> — IETF Trust legal provisions
- IETF RFC 9525, _Service Identity in TLS_ (2023) —
  <https://www.rfc-editor.org/info/rfc9525> — IETF Trust legal provisions
- IETF RFC 9846, _The Transport Layer Security (TLS) Protocol Version 1.3_ (2026) —
  <https://www.rfc-editor.org/info/rfc9846> — IETF Trust legal provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
