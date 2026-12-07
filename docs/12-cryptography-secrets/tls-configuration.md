# TLS Configuration Checklist

## Metadata

- **Checklist ID:** CRY-TLS
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise TLS cryptographic policies, reverse proxies, ingress controllers, API gateways, and mTLS services
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Transport Layer Security (TLS) protects confidentiality, integrity, and server/client authenticity for networked applications, but
cryptographic safety depends on organizational policy baselines governing protocol versions, forward-secret AEAD cipher suites, key-exchange
curves, handshake signature schemes, session ticket key rotation, and revocation checking.

This checklist addresses TLS at the **cryptographic policy and primitive governance level**, complementing the endpoint-level transport
controls in [02 · Network Security TLS Configuration](../02-network-security/tls-configuration.md). It aligns with IETF RFC 9846 (TLS 1.3),
RFC 8996, NIST SP 800-52 Rev. 2 (note: currently under review), NIST SP 800-56A Rev. 3, and OWASP ASVS v5.0.0 V12.

## 2. Scope

**In scope**

- Organizational TLS Protocol Version Baseline and Legacy Deprecation Policy (`CRY-TLS-001`)
- Forward-Secrecy Cipher Suite and AEAD Policy Standard (`CRY-TLS-002`)
- Approved Key Exchange Groups and Handshake Signature Algorithms (`CRY-TLS-003`)
- Session Ticket Encryption Key Rotation and Resumption Policy (`CRY-TLS-004`)
- OCSP Stapling and Revocation Checking Policy (`CRY-TLS-005`)
- Encrypted Client Hello Adoption and SNI Metadata Protection (`CRY-TLS-006`)

**Out of scope**

- Endpoint listener verification, hostname matching, renegotiation, and handshake drift monitoring — see
  [02 · Network Security TLS Configuration](../02-network-security/tls-configuration.md)
- Certificate issuance, renewal automation, DNS CAA, and CT monitoring — see [Certificate Management](certificate-management.md)
- Internal CA hierarchy and CRL/OCSP responder operations — see
  [Public Key Infrastructure (PKI)](public-key-infrastructure.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All organizational TLS configuration standards, ingress templates, and load balancer profiles (`CRY-TLS-001`, `CRY-TLS-002`,
  `CRY-TLS-003`).
- All TLS servers enabling session resumption via tickets or pre-shared keys (`CRY-TLS-004`).
- All public TLS servers and mTLS-authenticated service endpoints (`CRY-TLS-005`).
- External-facing TLS 1.3 services requiring SNI metadata confidentiality (`CRY-TLS-006`).

## 4. Prerequisites

- **Access required:** Read-only access to enterprise cryptographic policy standards, TLS proxy/ingress baseline templates (nginx, Envoy,
  HAProxy, ALB/cloud TLS policies), and TLS scanner outputs.
- **Permissions:** Unprivileged network access to external endpoints for handshake cipher probing and read-only access to IaC/proxy
  configuration templates.
- **Preparation:** Identify approved TLS security profiles (`<tls-policy-name>`) and in-scope TLS termination points (`<host>:<port>`).
- **Authorisation:** Verification must be performed with written authorisation of system owners and restricted strictly to authorized
  endpoints.

### Verification safety

- Reading IaC templates, TLS policy definitions, and proxy configurations is passive and safe during normal operations.
- Running non-destructive TLS cipher and curve negotiation probes (`openssl s_client`, `testssl.sh`) is active but safe when authorized for
  in-scope targets.

## 5. Security Checklist

### CRY-TLS-001 Organizational TLS Protocol Version Baseline and Legacy Deprecation Policy

- **Requirement:** Cryptographic policy baselines MUST mandate TLS 1.3 (RFC 9846) as the preferred protocol and TLS 1.2 as the minimum
  permitted fallback, explicitly prohibiting SSL 2.0, SSL 3.0, TLS 1.0, and TLS 1.1 across all infrastructure templates, load balancer
  policies, and client SDKs in accordance with RFC 8996.
- **Security Objective:** Eliminate protocol-level downgrade vectors and enforce modern TLS 1.3 handshake protections across all service
  configurations by default.
- **Risk:** Permitting TLS 1.0 or 1.1 in shared baseline profiles reintroduces known protocol flaws (BEAST, POODLE, weak MACs) and weakens
  uniform compliance across services.
- **Applicability:** All organizational TLS server baselines, client HTTP libraries, and load balancer security policies (complementary to
  endpoint verification in `NET-TLS`).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the organizational cryptographic standard and infrastructure-as-code TLS policy modules to verify TLS 1.3 is prioritized and
     TLS 1.0/1.1 and SSLv2/v3 are explicitly disabled.
  2. Inspect cloud load balancer security policies and proxy templates (e.g., `ssl_protocols TLSv1.2 TLSv1.3;` and
     `ssl_prefer_server_ciphers` or TLS 1.3 priority) to verify consistent baseline enforcement.
  3. Confirm that any legacy TLS 1.0/1.1 exception carries a documented expiration date and compensating network isolation.
- **Expected Result:** Enterprise TLS baselines and IaC templates mandate TLS 1.3 preferred and TLS 1.2 minimum, with legacy versions
  prohibited outside approved time-bound exceptions.
- **Evidence:** Approved TLS cryptographic policy document, IaC policy definitions, and cloud load balancer policy configurations.
- **Remediation:** Update shared TLS configuration baselines, cloud ALB/CDN security profiles, and SDK defaults to allow only TLS 1.3 and
  TLS 1.2, prioritizing TLS 1.3 negotiation.
- **References:** IETF RFC 9846, Section 9.1 — <https://www.rfc-editor.org/info/rfc9846>;
  IETF RFC 8996 — <https://www.rfc-editor.org/info/rfc8996>;
  NIST SP 800-52 Rev. 2 (note: publication under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0-V12.1.1 — <https://asvs.owasp.org/>

### CRY-TLS-002 Forward-Secrecy Cipher Suite and AEAD Policy Standard

- **Requirement:** TLS cipher policies MUST permit only cipher suites providing ephemeral forward secrecy (ECDHE or DHE) and
  authenticated encryption with associated data (AEAD: AES-GCM, AES-CCM, or ChaCha20-Poly1305), prioritizing the strongest AEAD suites.
  Static RSA key exchange, CBC-mode ciphers, RC4, 3DES, NULL, and export suites MUST be excluded from standard policies.
- **Security Objective:** Guarantee that compromise of a server private key cannot decrypt past recorded TLS traffic and prevent padding
  oracle and cipher weaknesses in record protection.
- **Risk:** Non-forward-secret RSA key exchange allows retrospective decryption of captured sessions if the server key is leaked, while CBC
  and legacy stream ciphers expose sessions to Lucky13, Sweet32, and RC4 biases.
- **Applicability:** All TLS 1.2 and TLS 1.3 server and client cipher suite policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Probe TLS endpoints or inspect effective cipher suite lists using OpenSSL or a TLS scanner against approved endpoints:

     ```bash
     openssl ciphers -v 'ECDHE+AESGCM:ECDHE+CHACHA20:!aNULL:!MD5:!3DES:!CBC'
     ```

  2. Verify on live endpoints that TLS 1.2 negotiations select only `ECDHE-*-AES*-GCM-SHA*` or `ECDHE-*-CHACHA20-POLY1305` and reject
     `RSA`, `CBC`, `3DES`, and `RC4` suites.
  3. Verify that TLS 1.3 cipher suites include only approved AEAD suites (`TLS_AES_256_GCM_SHA384`, `TLS_CHACHA20_POLY1305_SHA256`,
     `TLS_AES_128_GCM_SHA256`).
- **Expected Result:** All active TLS policies and endpoints negotiate strictly AEAD cipher suites with ephemeral forward secrecy, rejecting
  RSA key transport and CBC/legacy suites.
- **Evidence:** Proxy/load-balancer cipher configuration strings and TLS handshake scan transcripts confirming weak suites are rejected.
- **Remediation:** Restrict TLS cipher lists in shared proxy and cloud profiles to TLS 1.3 AEAD suites and TLS 1.2 `ECDHE` AEAD suites,
  explicitly removing `!CBC`, `!RSA`, `!3DES`, and `!RC4`.
- **References:** IETF RFC 9846, Appendix B.4 — <https://www.rfc-editor.org/info/rfc9846>;
  NIST SP 800-52 Rev. 2 (note: publication under review), Section 3.3 — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP ASVS v5.0.0-V12.1.2 — <https://asvs.owasp.org/>

### CRY-TLS-003 Approved Key Exchange Groups and Handshake Signature Algorithms

- **Requirement:** TLS policies MUST restrict ephemeral key exchange to approved named groups providing at least 128-bit security strength
  (`X25519`, `secp256r1`/P-256, `secp384r1`/P-384, or approved `ffdhe3072+`), and MUST restrict handshake signature schemes to `RSA-PSS`
  with SHA-256+, `ECDSA` with P-256/P-384, or `Ed25519`, rejecting small curves and SHA-1 signature algorithms.
- **Security Objective:** Prevent weak key-establishment parameters and forged handshake transcripts caused by small elliptic curves,
  legacy finite-field DH parameters, or SHA-1 signatures.
- **Risk:** Permitting weak DH groups (<= 1024-bit) or SHA-1 handshake signatures exposes TLS key exchange to Logjam-style downgrade or
  collision forgery attacks.
- **Applicability:** All TLS 1.2 and TLS 1.3 servers, reverse proxies, and TLS client configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect TLS termination configurations (`ssl_ecdh_curve`, `Groups`, `SignatureAlgorithms`) to verify only approved curves (`X25519`,
     `P-256`, `P-384`) and SHA-256+ signature schemes are configured.
  2. Test endpoint key-exchange group negotiation against an authorized endpoint:

     ```bash
     openssl s_client -connect <host>:443 -servername <host> -groups X25519:P-256:P-384 </dev/null 2>/dev/null \
       | rg -n "Server Temp Key|Peer signature|Digest"
     ```

  3. Confirm that legacy small curves (e.g., `secp192r1`) and SHA-1 signature schemes are rejected during negotiation.
- **Expected Result:** Endpoints negotiate approved >= 128-bit security key-exchange groups and SHA-256+ signature schemes; weak groups and
  SHA-1 signatures are rejected.
- **Evidence:** TLS server configuration excerpts and `openssl s_client` negotiation output showing negotiated temp key and signature
  digest.
- **Remediation:** Explicitly configure `ssl_ecdh_curve X25519:prime256v1:secp384r1;` (or equivalent platform setting) and remove weak DHE
  parameters and SHA-1 signature algorithms from TLS profiles.
- **References:** NIST SP 800-56A Rev. 3, Section 5 — <https://csrc.nist.gov/pubs/sp/800/56/a/r3/final>;
  NIST SP 800-52 Rev. 2 (note: publication under review), Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  IETF RFC 9846, Section 4.2.3 — <https://www.rfc-editor.org/info/rfc9846>

### CRY-TLS-004 Session Ticket Encryption Key Rotation and Resumption Policy

- **Requirement:** TLS endpoints supporting stateless session resumption MUST rotate Session Ticket Encryption Keys (STEKs) on a defined
  short interval (no longer than 24 hours, and ideally hourly) and delete expired keys from memory, or disable session tickets if key
  rotation cannot be maintained. Where TLS 1.3 0-RTT early data is enabled, replay protections MUST strictly limit it to idempotent
  requests.
- **Security Objective:** Preserve forward secrecy across resumed TLS sessions and prevent replay attacks against early-data handshakes.
- **Risk:** Static or long-lived STEKs allow an attacker who later compromises a server or load balancer node to decrypt all previously
  recorded sessions resumed under that ticket key, negating ECDHE forward secrecy.
- **Applicability:** All TLS servers, CDN edges, and reverse-proxy fleets terminating resumed TLS sessions.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect reverse proxy or load balancer configuration (`ssl_session_tickets`, `ssl_session_ticket_key`, Envoy SDS ticket key
     rotation) to determine whether session tickets are enabled and how STEKs are rotated.
  2. Verify that STEK rotation scripts or automated controllers rotate and securely purge expired ticket keys at least daily across proxy
     clusters without writing keys to unencrypted world-readable files.
  3. Verify whether TLS 1.3 `0-RTT` (`ssl_early_data`) is disabled by default or restricted strictly to replay-safe idempotent paths.
- **Expected Result:** Either session tickets are disabled, or STEKs rotate automatically on a <= 24-hour schedule with old keys purged;
  0-RTT is disabled or strictly scoped to idempotent requests.
- **Evidence:** Reverse-proxy session ticket configurations, STEK rotation job definitions, and 0-RTT policy settings.
- **Remediation:** Enable automated STEK rotation across ingress clusters (for example via Envoy SDS or synchronized ephemeral memory keys)
  or set `ssl_session_tickets off;`, and keep `ssl_early_data off;` unless replay-safe idempotency is enforced.
- **References:** IETF RFC 9846, Section 2.3 and Section 8 — <https://www.rfc-editor.org/info/rfc9846>;
  NIST SP 800-52 Rev. 2 (note: publication under review), Section 3.5 — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>;
  OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-TLS-005 OCSP Stapling and Revocation Checking Policy

- **Requirement:** Public-facing TLS servers SHOULD enforce OCSP stapling (`status_request`) with verified responder caching so clients
  receive fresh, signed revocation status during the handshake, and mTLS endpoints authenticating client certificates MUST validate trust
  chains and revocation status (via CRL or OCSP) before accepting client identities.
- **Security Objective:** Ensure timely enforcement of revoked certificates without leaking client browsing activity to third-party CA
  responders or failing silently on unavailable responders.
- **Risk:** Without revocation enforcement or OCSP stapling, clients and mTLS servers continue trusting compromised certificates until
  natural expiration.
- **Applicability:** All public TLS termination proxies and all mTLS-enforcing API gateways or service meshes.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Test public TLS endpoints for stapled OCSP responses using OpenSSL:

     ```bash
     openssl s_client -connect <host>:443 -servername <host> -status </dev/null 2>/dev/null \
       | rg -n "OCSP Response Status|Cert Status|Next Update"
     ```

  2. Inspect mTLS gateway and proxy configurations to verify client CA trust pinning and CRL/OCSP revocation verification settings.
  3. Confirm that OCSP responder caches refresh well ahead of `Next Update` expiry and handle transient responder outages cleanly.
- **Expected Result:** Public TLS servers return valid, non-expired stapled OCSP responses (`Cert Status: good`), and mTLS services validate
  trusted CAs and revocation lists before authorizing client certificates.
- **Evidence:** `openssl s_client -status` output and mTLS server revocation validation configurations.
- **Remediation:** Enable `ssl_stapling on;` and `ssl_stapling_verify on;` (with trusted CA chain and reliable DNS resolver) on TLS
  proxies, and configure CRL/OCSP checking on mTLS gateways.
- **References:** OWASP ASVS v5.0.0-V12.1.3, v5.0.0-V12.1.4 — <https://asvs.owasp.org/>;
  IETF RFC 5280, Section 5 — <https://www.rfc-editor.org/info/rfc5280>;
  NIST SP 800-52 Rev. 2 (note: publication under review), Section 3.5 — <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### CRY-TLS-006 Encrypted Client Hello Adoption and SNI Metadata Protection

- **Requirement:** External-facing TLS 1.3 services handling privacy-sensitive domains SHOULD evaluate and enable Encrypted Client Hello
  (ECH) supported by CDN, edge proxy, and DNS HTTPS resource records to encrypt the Server Name Indication (`SNI`) and sensitive handshake
  extensions against passive network observation.
- **Security Objective:** Prevent passive network observers from inspecting target hostnames (`SNI`) and ALPN metadata during TLS
  handshakes.
- **Risk:** Cleartext SNI extensions in standard TLS handshakes expose which sensitive applications or tenants a user connects to, even when
  application traffic is encrypted under TLS 1.3.
- **Applicability:** External-facing web and API services hosted on TLS 1.3 edge platforms supporting ECH and HTTPS DNS records.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Query authoritative DNS `HTTPS` records for external service domains to verify whether ECH configurations (`ech=...`) are published.
  2. Inspect CDN or edge TLS gateway settings to verify ECH termination support and key rotation configuration.
  3. Where edge infrastructure does not yet support ECH, verify a documented compatibility assessment and roadmap entry exist.
- **Expected Result:** External TLS 1.3 edge endpoints enable ECH with published DNS `HTTPS` ECHConfig parameters, or maintain a documented
  readiness plan pending edge platform support.
- **Evidence:** DNS `HTTPS` record query output, edge gateway ECH configuration screenshots/exports, or documented architectural assessment.
- **Remediation:** Enable ECH on compatible TLS 1.3 CDN/edge gateways, ensure DNS `HTTPS` records automatically synchronize ECH public
  keys, and verify client fallback behavior in staging.
- **References:** OWASP ASVS v5.0.0-V12.1.5 — <https://asvs.owasp.org/>;
  IETF RFC 9846, Section 1 — <https://www.rfc-editor.org/info/rfc9846>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-TLS-001 | Organizational TLS Protocol Version Baseline and Legacy Deprecation Policy | Required | `NOT-TESTED` | | | | |
| CRY-TLS-002 | Forward-Secrecy Cipher Suite and AEAD Policy Standard | Required | `NOT-TESTED` | | | | |
| CRY-TLS-003 | Approved Key Exchange Groups and Handshake Signature Algorithms | Required | `NOT-TESTED` | | | | |
| CRY-TLS-004 | Session Ticket Encryption Key Rotation and Resumption Policy | Recommended | `NOT-TESTED` | | | | |
| CRY-TLS-005 | OCSP Stapling and Revocation Checking Policy | Recommended | `NOT-TESTED` | | | | |
| CRY-TLS-006 | Encrypted Client Hello Adoption and SNI Metadata Protection | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 9846 The Transport Layer Security (TLS) Protocol Version 1.3 — <https://www.rfc-editor.org/info/rfc9846> — IETF-TRUST-LEGAL
- IETF RFC 8996 Deprecating TLS 1.0 and TLS 1.1 — <https://www.rfc-editor.org/info/rfc8996> — IETF-TRUST-LEGAL
- IETF RFC 5280 Internet X.509 Public Key Infrastructure Certificate and CRL Profile — <https://www.rfc-editor.org/info/rfc5280> —
  IETF-TRUST-LEGAL
- NIST SP 800-52 Guidelines for TLS Implementations (Rev. 2, under review) — <https://csrc.nist.gov/pubs/sp/800/52/r2/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-56A Key Establishment Schemes (Rev. 3) — <https://csrc.nist.gov/pubs/sp/800/56/a/r3/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V12 Secure Communication — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
