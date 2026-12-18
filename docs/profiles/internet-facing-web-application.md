# Internet-Facing Web Application — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to browser-accessed web applications exposed to the public internet,
including server-rendered applications, single-page applications (SPAs), their
supporting backend-for-frontend (BFF) or session gateways, and any public
reverse proxy or Web Application Firewall (WAF) tier.

This profile does **not** cover:

- Underlying host operating system hardening, covered by
  [03 · Server & OS Security](../03-server-os-security/index.md).
- Database engine configuration, covered by
  [06 · Database Security](../06-database-security/index.md).
- Standalone public APIs without browser session flows, covered by
  [Public API Service](public-api-service.md).
- Cloud account landing zones or Kubernetes control planes, covered by
  [07 · Cloud Security](../07-cloud-security/index.md) and
  [Kubernetes Cluster](kubernetes-cluster.md).
- Enterprise governance, policy, and risk acceptance workflows in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) (planned), whose
  controls are not yet authored (broad GDPR/privacy legal governance sits outside this
  technical profile, while technical sensitive-data and masking controls are drawn from
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)).

The authoritative requirement, verification procedure, evidence, and remediation
for each control live in its defining checklist. **This profile never restates
control text.** It maps which controls apply to an internet-facing web
application, how they fit together at runtime, and in what order to verify them.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| [02 · Network Security](../02-network-security/index.md) | Authored | Edge exposure control, DDoS protection, and TLS transport baselines (`NET-EXPOSE`, `NET-DDOS`, `NET-TLS`). |
| [04 · Web Application Security](../04-web-application-security/index.md) | Authored | Browser defenses, authentication, session/cookie security, injection prevention, and authorization (`WEB-*`). |
| [05 · API & Web Services Security](../05-api-web-services-security/index.md) | Authored | Reverse-proxy and API gateway boundary enforcement for SPA/BFF backends (`API-GATEWAY`). |
| [10 · Identity & Access Management](../10-identity-access-security/index.md) | Authored | Federated single sign-on assurance and sender-constrained tokens (`IAM-SSO`). |
| [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) | Authored | Secrets vaulting, credential peppering, and modern TLS privacy extensions (`CRY-*`). |
| [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Authored | Centralized tamper-resistant logging and threat coverage mapping (`LOG-CENTRAL`, `LOG-DETECTION`). |
| [15 · Incident Response](../15-incident-response/index.md) | Authored | Threat intelligence matching and anomaly hunting for exposed web tiers (`IR-DETECTION`). |
| [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md) | Authored | DNSSEC signing, TLD Registry Locks, subdomain takeover prevention, and Certificate Transparency monitoring (`EDM-*`). |
| [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) | Authored | URL/cache sensitive data protection, anti-caching hygiene, UI masking, and file metadata stripping. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Planned | Policy, risk classification, and exception approval governance (controls not yet authored). |

## Required baseline controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`NET-EXPOSE-003`](../02-network-security/network-exposure-management.md) | Terminate internet-facing services at a controlled edge | Front all web origins with a CDN, WAF, or reverse proxy; block direct origin IP access. |
| [`NET-DDOS-001`](../02-network-security/ddos-protection.md) | Contract upstream volumetric mitigation with a timed activation path | Pre-configure BGP/DNS scrubbing activation independent of the application's own network. |
| [`NET-TLS-001`](../02-network-security/tls-configuration.md) | Offer only TLS 1.2 and TLS 1.3 | Terminate TLS at the edge with TLS 1.3 preferred and legacy TLS versions disabled. |
| [`WEB-ARCH-006`](../04-web-application-security/web-application-architecture-security.md) | Define trust boundaries in application code | Separate untrusted edge inputs from internal service calls and privileged admin paths. |
| [`WEB-AUTH-005`](../04-web-application-security/web-authentication-security.md) | Prevent authentication bypass across all paths | Enforce auth middleware uniformly on pages, APIs, and static/dynamic download handlers. |
| [`WEB-MFA-002`](../04-web-application-security/web-multi-factor-authentication.md) | Enforce MFA for sensitive operations | Require MFA for administrative consoles, credential edits, and high-value transactions. |
| [`WEB-SESS-003`](../04-web-application-security/web-session-management.md) | Prevent session fixation | Regenerate session identifiers on every login, privilege elevation, and re-authentication. |
| [`WEB-COOKIE-001`](../04-web-application-security/web-cookie-security.md) | Set the `Secure` attribute on cookies | Pair `Secure` with `HttpOnly` and `SameSite` on all session and CSRF cookies. |
| [`WEB-CSRF-001`](../04-web-application-security/web-csrf-protection.md) | Protect state-changing requests with CSRF tokens | Bind anti-CSRF tokens to the active session for cookie-authenticated endpoints. |
| [`WEB-OUTENC-001`](../04-web-application-security/web-output-encoding-xss.md) | Apply context-aware output encoding | Encode HTML, attribute, JavaScript, and URL contexts to eliminate XSS. |
| [`WEB-SQLI-001`](../04-web-application-security/web-sql-injection-prevention.md) | Use parameterized queries for database access | Enforce bound parameters across ORM and raw SQL paths to prevent injection. |
| [`WEB-OBJAUTHZ-001`](../04-web-application-security/web-object-function-authorization.md) | Enforce object-level authorization checks | Verify caller ownership or entitlement before returning or mutating any record ID. |
| [`WEB-BROWSERSEC-001`](../04-web-application-security/web-browser-security.md) | Configure a restrictive Content Security Policy | Disable `unsafe-inline` scripts and restrict `script-src` and `frame-ancestors`. |
| [`API-GATEWAY-001`](../05-api-web-services-security/api-gateway-security.md) | Enforce centralized gateway policy and ingress routing | Route SPA/BFF API traffic through a single policy point for auth and throttling. |
| [`CRY-SECRETS-001`](../12-cryptography-secrets/secrets-management.md) | Store application secrets in a centralized vault | Keep session signing keys, DB credentials, and API keys out of source and environment files. |
| [`DPB-SENSITIVE-002`](../11-data-privacy-security/sensitive-data-protection.md) | Prohibit sensitive data in URLs and query strings | Prevent session tokens, secrets, and PII from leaking via browser history, server logs, or `Referer` headers. |
| [`DPB-SENSITIVE-003`](../11-data-privacy-security/sensitive-data-protection.md) | Exclude sensitive responses from reverse-proxy caches | Enforce cache-key segregation and Web Cache Deception safeguards on dynamic authenticated routes. |
| [`DPB-SENSITIVE-004`](../11-data-privacy-security/sensitive-data-protection.md) | Enforce anti-caching headers and browser storage hygiene | Set `Cache-Control: no-store` on sensitive views and clear authenticated browser state on logout. |
| [`DPB-MASKING-001`](../11-data-privacy-security/data-masking.md) | Mask and minimize sensitive fields in UI and API responses | Return only needed attributes and mask payment, tax, and national ID fields by default in browser views. |
| [`EDM-DNSSEC-001`](../16-email-dns-domain-security/dnssec-security.md) | Sign public zones with DNSSEC and match parent DS | Authenticate web domain resolution end-to-end against cache poisoning. |
| [`EDM-HIJACK-001`](../16-email-dns-domain-security/domain-hijacking-protection.md) | Enforce EPP client and TLD server Registry Locks | Lock mission-critical web domains against unauthorized NS or registrar transfer edits. |
| [`EDM-HIJACK-003`](../16-email-dns-domain-security/domain-hijacking-protection.md) | Eliminate dangling subdomains and cloud takeover paths | Sweep public CNAME/A/NS records pointing to unclaimed cloud PaaS or storage resources. |
| [`EDM-CT-001`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) | Monitor CT logs continuously across domain trees | Detect unexpected precertificate and WebPKI cert issuance across owned apex trees. |
| [`EDM-CT-002`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) | Serve valid multi-log SCTs on public TLS endpoints | Ensure edge TLS certificates satisfy client Certificate Transparency log diversity policies. |
| [`LOG-CENTRAL-001`](../13-logging-monitoring/centralized-logging.md) | Aggregate logs to an out-of-band central store | Forward edge WAF, proxy, auth, and application security logs off-host in real time. |

## Recommended additional controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`NET-DDOS-006`](../02-network-security/ddos-protection.md) | Verify mitigation does not drop legitimate traffic | Test WAF and scrubbing rules against real user flows during staged load drills. |
| [`NET-TLS-009`](../02-network-security/tls-configuration.md) | Review TLS 1.3 deployment against known weaknesses | Validate 0-RTT anti-replay configuration and session ticket key rotation. |
| [`WEB-ACCTABUSE-007`](../04-web-application-security/web-account-abuse-protection.md) | Deploy bot and automated abuse protection | Gate registration, login, and password reset forms against credential stuffing bots. |
| [`WEB-BROWSERSEC-006`](../04-web-application-security/web-browser-security.md) | Enforce Subresource Integrity for third-party scripts | Pin cryptographic hashes on any external CDN script or stylesheet loaded by browsers. |
| [`WEB-COOKIE-006`](../04-web-application-security/web-cookie-security.md) | Use `__Host-` and `__Secure-` cookie prefixes | Prevent subdomain cookie injection by binding session cookies with `__Host-`. |
| [`WEB-FILEUPLOAD-006`](../04-web-application-security/web-file-upload-security.md) | Guard image decoders against pixel floods | Enforce dimension and memory bounds before decoding user-uploaded images. |
| [`IAM-SSO-004`](../10-identity-access-security/single-sign-on.md) | Enforce assurance level (`acr`) at relying parties | Require verified MFA assurance claims when federating enterprise or customer logins. |
| [`DPB-SENSITIVE-006`](../11-data-privacy-security/sensitive-data-protection.md) | Strip sensitive metadata from user-submitted files | Remove EXIF geolocation and document author metadata from uploaded media before public serving. |
| [`LOG-DETECTION-005`](../13-logging-monitoring/detection-engineering.md) | Map detections to threat techniques and prioritize gaps | Cover OWASP Top 10 attack patterns (XSS, SQLi, IDOR, ATO) in SIEM rules. |

## Advanced controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`CRY-TLS-006`](../12-cryptography-secrets/tls-configuration.md) | Adopt Encrypted Client Hello for SNI metadata protection | Protect target hostname metadata where edge CDN and client ecosystems support ECH. |
| [`CRY-HASHING-004`](../12-cryptography-secrets/password-hashing.md) | Apply keyed peppering to credential databases | Store a vault-backed HMAC pepper outside the database to mitigate offline hash dumps. |
| [`IAM-SSO-005`](../10-identity-access-security/single-sign-on.md) | Require sender-constrained tokens and asymmetric client auth | Bind OAuth tokens with DPoP or mTLS for confidential BFF and partner clients. |
| [`IR-DETECTION-006`](../15-incident-response/incident-detection.md) | Hunt anomalies and match threat intelligence indicators | Correlate edge WAF telemetry with known malicious infrastructure and botnets. |

## Implementation notes

### Edge termination and origin shielding

Public web applications should never expose application servers or admin
interfaces directly on public IP addresses. Terminate TLS and enforce HTTP
header normalization at the controlled edge (`NET-EXPOSE-003`, `API-GATEWAY-001`),
and restrict origin firewall rules to accept traffic only from the edge or WAF
provider's verified address ranges.

### Session, cookie, and browser defense in depth

Browser-facing sessions depend on layered controls working together: TLS-only
transport (`NET-TLS-001`), `Secure`/`HttpOnly`/`SameSite` attributes
(`WEB-COOKIE-001`), `__Host-` prefixing (`WEB-COOKIE-006`), session rotation on
login (`WEB-SESS-003`), anti-CSRF tokens (`WEB-CSRF-001`), context-aware output
encoding (`WEB-OUTENC-001`), and a strict Content Security Policy
(`WEB-BROWSERSEC-001`). Missing any single layer weakens the rest; for example, an
XSS flaw bypasses CSRF tokens and `HttpOnly` protections unless CSP blocks
unauthorized script execution.

### Central logging and abuse visibility

Edge proxies, WAFs, and application code must stream structured security events
to an isolated central store (`LOG-CENTRAL-001`) without logging session tokens
or secrets (`CRY-SECRETS-001`). Without centralized correlation across login
failures and WAF blocks, credential stuffing and IDOR enumeration remain
invisible behind load balancers.

## Important dependencies

- **Depends on:** `NET-EXPOSE-003` and `NET-TLS-001` — application-layer cookie
  (`WEB-COOKIE-001`) and session (`WEB-SESS-003`) confidentiality cannot be
  relied upon until TLS 1.2/1.3 is enforced at a controlled edge and direct
  plaintext origin access is blocked.
- **Depends on:** `WEB-ARCH-006` and `CRY-SECRETS-001` — session signing,
  CSRF token binding (`WEB-CSRF-001`), and keyed password peppering
  (`CRY-HASHING-004`) depend on vault-managed keys separated from application
  code and database storage.
- **Apply in order:** `NET-EXPOSE-003` → `NET-TLS-001` → `API-GATEWAY-001` →
  `WEB-AUTH-005` → `WEB-SESS-003` → `WEB-OBJAUTHZ-001`. Establishing edge
  routing and TLS before validating authentication, session regeneration, and
  object-level authorization ensures untrusted traffic cannot bypass gateway
  controls.
- **Operational interplay:** `WEB-OUTENC-001` and `WEB-BROWSERSEC-001` reinforce
  `WEB-CSRF-001` and `WEB-COOKIE-001`. Context-aware output encoding prevents
  script injection, while CSP (`WEB-BROWSERSEC-001`) limits execution impact if
  an encoding gap occurs, preserving anti-CSRF token integrity.

## Control references

- [`NET-EXPOSE`](../02-network-security/network-exposure-management.md) — edge
  exposure inventory and controlled perimeter termination.
- [`NET-DDOS`](../02-network-security/ddos-protection.md) — upstream
  volumetric mitigation and attack runbooks.
- [`NET-TLS`](../02-network-security/tls-configuration.md) — TLS protocol
  versions, cipher suites, and TLS 1.3 review.
- [`WEB-ARCH`](../04-web-application-security/web-application-architecture-security.md)
  — application layering and trust boundaries.
- [`WEB-AUTH`](../04-web-application-security/web-authentication-security.md)
  — authentication enforcement and bypass prevention.
- [`WEB-MFA`](../04-web-application-security/web-multi-factor-authentication.md)
  — multi-factor authentication requirements.
- [`WEB-SESS`](../04-web-application-security/web-session-management.md) —
  session lifecycle and fixation prevention.
- [`WEB-COOKIE`](../04-web-application-security/web-cookie-security.md) — cookie
  security attributes and prefixes.
- [`WEB-CSRF`](../04-web-application-security/web-csrf-protection.md) — CSRF
  mitigation controls.
- [`WEB-OUTENC`](../04-web-application-security/web-output-encoding-xss.md) —
  context-aware output encoding and XSS defense.
- [`WEB-SQLI`](../04-web-application-security/web-sql-injection-prevention.md)
  — parameterized query and injection prevention.
- [`WEB-OBJAUTHZ`](../04-web-application-security/web-object-function-authorization.md)
  — object-level and function-level authorization.
- [`WEB-BROWSERSEC`](../04-web-application-security/web-browser-security.md) —
  CSP, clickjacking, and browser security headers.
- [`WEB-ACCTABUSE`](../04-web-application-security/web-account-abuse-protection.md)
  — credential stuffing and bot protection.
- [`WEB-FILEUPLOAD`](../04-web-application-security/web-file-upload-security.md)
  — file upload validation and decoder protections.
- [`API-GATEWAY`](../05-api-web-services-security/api-gateway-security.md) —
  gateway routing and ingress policy enforcement.
- [`IAM-SSO`](../10-identity-access-security/single-sign-on.md) — federated SSO
  and sender-constrained tokens.
- [`DPB-SENSITIVE`](../11-data-privacy-security/sensitive-data-protection.md) — URL,
  proxy cache, anti-caching header, and uploaded metadata protections.
- [`DPB-MASKING`](../11-data-privacy-security/data-masking.md) — presentation-layer
  masking and field minimization.
- [`CRY-SECRETS`](../12-cryptography-secrets/secrets-management.md) — secrets
  vaulting and runtime secret protection.
- [`CRY-HASHING`](../12-cryptography-secrets/password-hashing.md) — memory-hard
  password hashing and peppering.
- [`CRY-TLS`](../12-cryptography-secrets/tls-configuration.md) — organizational
  TLS baseline and ECH adoption.
- [`LOG-CENTRAL`](../13-logging-monitoring/centralized-logging.md) — central
  log aggregation and transport security.
- [`LOG-DETECTION`](../13-logging-monitoring/detection-engineering.md) —
  detection rule engineering and threat mapping.
- [`IR-DETECTION`](../15-incident-response/incident-detection.md) — threat
  intelligence matching and anomaly hunting.
- [`EDM-DNSSEC`](../16-email-dns-domain-security/dnssec-security.md) — public DNSSEC
  signing and chain validation.
- [`EDM-HIJACK`](../16-email-dns-domain-security/domain-hijacking-protection.md) — TLD
  Registry Locks and subdomain takeover elimination.
- [`EDM-CT`](../16-email-dns-domain-security/certificate-transparency-monitoring.md) —
  precertificate log monitoring and public SCT compliance.

## Sources

- OWASP Application Security Verification Standard (ASVS) 5.0.0 —
  <https://asvs.owasp.org/>
- OWASP Top 10:2025 —
  <https://top10.owasp.org/>
- NIST SP 800-53 Rev. 5 (Release 5.2.0), Security and Privacy Controls —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-63-4, Digital Identity Guidelines —
  <https://csrc.nist.gov/pubs/sp/800/63/4/final>
- NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>
- IETF RFC 9846, The Transport Layer Security (TLS) Protocol Version 1.3 —
  <https://www.rfc-editor.org/info/rfc9846>
- IETF RFC 9700, Best Current Practice for OAuth 2.0 Security —
  <https://www.rfc-editor.org/info/rfc9700>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
