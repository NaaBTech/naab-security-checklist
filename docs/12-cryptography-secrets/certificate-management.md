# Certificate Management Checklist

## Metadata

- **Checklist ID:** CRY-CERT
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** External web services, internal service meshes, API gateways, ingress controllers, and mTLS endpoints
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

X.509 digital certificates bind service identities to public keys, enabling clients and peers to authenticate endpoints without shared
secrets. Expired certificates cause high-severity production outages, while manual certificate operations, overly permissive issuing CAs,
legacy Common Name reliance, or delayed revocation after private key compromise undermine transport authentication and enable
adversary-in-the-middle impersonation.

This checklist establishes verifiable requirements for certificate identity encoding, automated issuance and renewal via ACME, continuous
expiration alerting, DNS CAA issuance restrictions, timely key-compromise revocation, and Certificate Transparency monitoring aligned with
IETF RFC 5280, RFC 8555, RFC 9525, NIST SP 800-53 Rev. 5, and OWASP ASVS v5.0.0 V12.

## 2. Scope

**In scope**

- Public Trust and Subject Alternative Name Validation (`CRY-CERT-001`)
- Automated Certificate Lifecycle Renewal via ACME (`CRY-CERT-002`)
- Certificate Expiration Monitoring and Renewal Alerting (`CRY-CERT-003`)
- DNS Certification Authority Authorization Record Enforcement (`CRY-CERT-004`)
- Timely Certificate Revocation on Key Compromise (`CRY-CERT-005`)
- Certificate Transparency Log Monitoring for Domains (`CRY-CERT-006`)

**Out of scope**

- Root/subordinate CA hierarchy operation and CRL/OCSP hosting infrastructure — see
  [Public Key Infrastructure (PKI)](public-key-infrastructure.md)
- Cryptographic TLS protocol versions, cipher suites, and OCSP stapling policy — see [TLS Configuration](tls-configuration.md)
- Endpoint-level TLS handshake verification — see [02 · Network Security](../02-network-security/index.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All internet-facing HTTPS, API, and mail services (`CRY-CERT-001`, `CRY-CERT-004`, `CRY-CERT-006`).
- All managed TLS and internal mTLS endpoints supporting automated enrollment (`CRY-CERT-002`).
- All production certificates across load balancers, ingress controllers, hosts, and service meshes (`CRY-CERT-003`, `CRY-CERT-005`).

## 4. Prerequisites

- **Access required:** Read-only access to certificate inventories, ACME/cert-manager configurations, DNS zone records, monitoring/alerting
  dashboards, and CA revocation logs.
- **Permissions:** Unprivileged network access to inspect public endpoints and read-only permissions on DNS, ingress controllers, and
  certificate management platforms.
- **Preparation:** Compile a list of in-scope domains (`<domain>`), public/internal TLS endpoints (`<host>:<port>`), and issuing CAs.
- **Authorisation:** Verification must be performed with written authorisation of the system and domain owners within the agreed scope.

### Verification safety

- Inspecting served X.509 certificates, DNS CAA records, and ACME configuration manifests is passive or non-destructive.
- Active certificate revocation tests MUST ONLY be executed against dedicated test certificates in non-production environments.

## 5. Security Checklist

### CRY-CERT-001 Public Trust and Subject Alternative Name Validation

- **Requirement:** External-facing services MUST present valid certificates issued by a publicly trusted Certificate Authority, and all
  DNS hostnames or IP addresses MUST be encoded in the X.509 `subjectAltName` (`SAN`) extension per RFC 9525. Legacy Common Name (`CN`)
  fallback MUST NOT be relied upon for service identity, and overly broad wildcard certificates across trust boundaries MUST be avoided.
- **Security Objective:** Ensure clients authenticate external services using standardized public trust anchors and unambiguous `SAN`
  identity bindings.
- **Risk:** Self-signed or privately signed certificates on public endpoints force users to bypass trust warnings, while missing `SAN`
  entries cause strict modern clients to reject connections or enable ambiguous hostname matching.
- **Applicability:** All internet-facing web applications, APIs, and TLS-protected external endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Connect to each in-scope external endpoint and inspect the issuer and `subjectAltName` extension:

     ```bash
     openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
       | openssl x509 -noout -issuer -dates -ext subjectAltName
     ```

  2. Verify that the issuing chain traces to a recognized public root store (e.g., Mozilla/OS trust store) and contains the complete
     intermediate chain.
  3. Verify that every served hostname matches an explicit `DNS:` entry in `subjectAltName` and that wildcard scopes do not span unrelated
     security tiers.
- **Expected Result:** Every external endpoint presents a complete, publicly trusted certificate chain with all active hostnames present in
  `subjectAltName`.
- **Evidence:** `openssl x509` inspection outputs for external endpoints and trust-chain verification transcripts.
- **Remediation:** Replace self-signed, private-CA, or `CN`-only certificates on external endpoints with publicly trusted certificates
  containing explicit `subjectAltName` entries matching served hostnames.
- **References:** IETF RFC 9525, Section 3 — <https://www.rfc-editor.org/info/rfc9525>;
  IETF RFC 5280, Section 4.2.1.6 — <https://www.rfc-editor.org/info/rfc5280>;
  OWASP ASVS v5.0.0-V12.2.2 — <https://asvs.owasp.org/>

### CRY-CERT-002 Automated Certificate Lifecycle Renewal via ACME

- **Requirement:** Server and workload certificates MUST be issued and renewed automatically via standardized protocols such as ACME (RFC
  8555) or native cloud/service-mesh certificate controllers (e.g., `cert-manager`, cloud ACM) well before expiration (typically at
  two-thirds of certificate lifetime), eliminating manual CSR generation and key copying where technically supported.
- **Security Objective:** Prevent certificate expiration outages and reduce human handling of private keys through deterministic,
  short-lived automated certificate lifecycles.
- **Risk:** Manual certificate renewal leads to missed deadlines, service downtime, insecure private key distribution over email or chat,
  and reluctance to rotate compromised or long-lived certificates.
- **Applicability:** All web servers, Kubernetes ingress controllers, API gateways, and internal microservices supporting automated PKI
  clients.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect certificate orchestration configurations (such as `cert-manager` `Certificate` manifests, `certbot` systemd timers, or managed
     ACM/cloud certificates) to confirm automated issuance and renewal jobs are active:

     ```bash
     kubectl get certificates -A -o json | jq -r '.items[] | "\(.metadata.namespace)/\(.metadata.name) READY=\((.status.conditions[] | select(.type=="Ready") | .status) // "<none>") RENEW=\(.status.renewalTime // "<none>")"'
     ```

     (Select the `Ready` condition by type — condition ordering in `status.conditions` is not guaranteed, so
     `conditions[0]` can be a different condition.)

  2. Verify that renewal thresholds occur prior to expiry (for example, 30 days before expiry for 90-day certificates) and that service
     reloads occur automatically upon renewal without manual intervention.
  3. Confirm that any static certificate exempt from automation is recorded with its manual renewal runbook and owner.
- **Expected Result:** Automated renewal agents are active, scheduled well ahead of expiration, and automatically propagate renewed
  certificates to serving workloads.
- **Evidence:** ACME client timers, `cert-manager` status output, or managed certificate service renewal logs.
- **Remediation:** Deploy ACME automation (`certbot`, `acme.sh`, or `cert-manager`) or cloud-managed certificates with automated DNS-01 or
  HTTP-01 validation, and verify zero-downtime reload hooks.
- **References:** IETF RFC 8555, Section 7 — <https://www.rfc-editor.org/info/rfc8555>;
  NIST SP 800-53 Rev. 5, SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-CERT-003 Certificate Expiration Monitoring and Renewal Alerting

- **Requirement:** Organizations MUST maintain continuous automated monitoring of all production public and internal certificates,
  triggering tiered operational alerts (such as warning at 30 days, urgent at 14 days, and critical at 7 days remaining) whenever
  automated renewal fails or an unmonitored certificate approaches expiry.
- **Security Objective:** Detect stalled renewal pipelines and impending certificate expirations early enough to remediate without service
  outage or emergency bypasses.
- **Risk:** Silent ACME validation failures or forgotten appliance certificates cause sudden TLS trust failures across APIs, databases, and
  customer portals.
- **Applicability:** All production TLS, mTLS, and service-to-service certificates, including third-party appliances and non-ACME endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect monitoring probes (e.g., Prometheus `blackbox_exporter`, cloud certificate health alerts, or synthetic endpoint checks) to
     confirm every production TLS endpoint is covered.
  2. Review alerting rules to verify tiered thresholds exist well before expiry and route to active on-call or owning teams:

     ```bash
     openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
       | openssl x509 -noout -checkend 2592000
     ```

  3. Verify recent alert-routing tests or synthetic expiry drill records confirming notifications deliver to on-call channels.
- **Expected Result:** All production certificates are inventoried in active expiration monitoring with verified tiered alert thresholds
  and functional notification routing.
- **Evidence:** Monitoring rule configurations, certificate inventory coverage reports, and alert-delivery test records.
- **Remediation:** Add all TLS endpoints and internal PKI leaf certificates to synthetic expiry probes, configure 30/14/7-day alert
  thresholds, and bind alerts to responsible service owners.
- **References:** NIST SP 800-53 Rev. 5, SC-17, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-CERT-004 DNS Certification Authority Authorization Record Enforcement

- **Requirement:** Public DNS zones for organizational domains MUST publish DNS Certification Authority Authorization (`CAA`) resource
  records explicitly naming the authorized Certificate Authorities permitted to issue certificates (`issue` and `issuewild` tags), and
  configuring `iodef` reporting where supported by the DNS provider.
- **Security Objective:** Reduce the risk of unauthorized or mis-issued public certificates by constraining which CAs are allowed to
  validate and sign certificates for organizational domains.
- **Risk:** Without `CAA` restrictions, any publicly trusted CA worldwide can issue valid certificates for the domain if domain validation
  is transiently subverted via BGP or DNS hijacking.
- **Applicability:** All publicly resolvable organizational domains and subdomains hosting external services.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query authoritative DNS records for `CAA` entries across primary domains and sensitive subdomains:

     ```bash
     dig +short CAA <domain>
     ```

  2. Verify that returned `CAA` records list only currently approved issuing CAs in `issue` and `issuewild` tags (with `issuewild ";"`
     where wildcard issuance is prohibited).
  3. Confirm that `CAA` records align with the CAs used by active ACME/certificate issuance automation so renewals are not blocked.
- **Expected Result:** Every in-scope public domain publishes accurate `CAA` records authorizing only approved CAs and explicitly
  restricting wildcard issuance where unneeded.
- **Evidence:** Authoritative `dig` query outputs and DNS zone configuration exports showing `CAA` records.
- **Remediation:** Publish `CAA` records (`0 issue "<ca-domain>"`, `0 issuewild ";"`) in authoritative DNS zones for all public domains
  after confirming active CA identifiers with platform teams.
- **References:** NIST SP 800-53 Rev. 5, SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  IETF RFC 5280, Section 4 — <https://www.rfc-editor.org/info/rfc5280>;
  OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/>

### CRY-CERT-005 Timely Certificate Revocation on Key Compromise

- **Requirement:** Organizations MUST maintain a documented and tested procedure to revoke compromised, mis-issued, or decommissioned
  certificates with the issuing CA within defined incident SLAs, rotate the underlying private key pair, and publish updated CRL/OCSP
  revocation status immediately.
- **Security Objective:** Invalidate compromised certificates rapidly so relying parties and clients reject impersonation attempts using
  stolen private keys.
- **Risk:** Delayed revocation allows attackers possessing a leaked private key to impersonate production services and decrypt or intercept
  client connections until natural certificate expiration.
- **Applicability:** All public and internal TLS, mTLS, and code-signing certificates.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the certificate compromise response runbook and verify it defines clear escalation contacts, CA account credentials, revocation
     reason codes (`keyCompromise`), and SLA timelines.
  2. Verify that operators possess authenticated access and documented commands/API workflows to revoke certificates at both public CAs and
     internal issuing CAs.
  3. Inspect recent revocation records or non-production tabletop/revocation drill logs to verify CRL/OCSP updates propagate within target
     SLAs.
- **Expected Result:** A documented revocation runbook defines SLAs and authorized procedures, and revocation execution against public and
  internal CAs has been validated.
- **Evidence:** Incident revocation runbook, CA authorization roster, and non-production revocation drill or historical revocation ticket
  logs.
- **Remediation:** Establish a certificate revocation SOP covering public and internal CAs, assign delegated revocation authority to on-call
  security responders, and validate revocation via a staging test certificate.
- **References:** IETF RFC 5280, Section 5 — <https://www.rfc-editor.org/info/rfc5280>;
  NIST SP 800-57 Part 1 Rev. 5, Section 8.2 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### CRY-CERT-006 Certificate Transparency Log Monitoring for Domains

- **Requirement:** Organizations MUST continuously monitor public Certificate Transparency (CT) logs for certificates issued under
  organizational domains and alert security operations teams whenever an unexpected, unauthorized, or unknown-CA certificate is observed.
- **Security Objective:** Provide independent external visibility into all publicly trusted certificates issued for organizational domains,
  detecting mis-issuance, shadow IT endpoints, or domain validation compromises.
- **Risk:** Without CT monitoring, an attacker or misconfigured third-party vendor can obtain and use valid public certificates for an
  organizational subdomain unnoticed.
- **Applicability:** All internet-facing organizational domains.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CT log monitoring tooling or external attack-surface monitoring configurations to confirm all root organizational domains are
     enrolled.
  2. Verify that alerts trigger when certificates are issued by unexpected CAs or for uninventoried subdomains.
  3. Review recent CT alert triage tickets to confirm findings are investigated and correlated with approved certificate issuance requests.
- **Expected Result:** CT monitoring covers all primary organizational domains, alerts route to security operations, and newly observed
  certificates are reconciled against authorized inventories.
- **Evidence:** CT monitoring subscription configuration, domain watchlists, and sample alert triage logs.
- **Remediation:** Configure automated CT log monitoring (via cloud security posture tools, DNS provider CT feeds, or dedicated CT monitors)
  for all owned domains and route alerts to the security operations queue.
- **References:** NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  IETF RFC 5280 — <https://www.rfc-editor.org/info/rfc5280>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-CERT-001 | Public Trust and Subject Alternative Name Validation | Required | `NOT-TESTED` | | | | |
| CRY-CERT-002 | Automated Certificate Lifecycle Renewal via ACME | Required | `NOT-TESTED` | | | | |
| CRY-CERT-003 | Certificate Expiration Monitoring and Renewal Alerting | Required | `NOT-TESTED` | | | | |
| CRY-CERT-004 | DNS Certification Authority Authorization Record Enforcement | Recommended | `NOT-TESTED` | | | | |
| CRY-CERT-005 | Timely Certificate Revocation on Key Compromise | Required | `NOT-TESTED` | | | | |
| CRY-CERT-006 | Certificate Transparency Log Monitoring for Domains | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 9525 Service Identity in TLS — <https://www.rfc-editor.org/info/rfc9525> — IETF-TRUST-LEGAL
- IETF RFC 8555 Automatic Certificate Management Environment (ACME) — <https://www.rfc-editor.org/info/rfc8555> — IETF-TRUST-LEGAL
- IETF RFC 5280 Internet X.509 Public Key Infrastructure Certificate and CRL Profile — <https://www.rfc-editor.org/info/rfc5280> —
  IETF-TRUST-LEGAL
- NIST SP 800-53 Security and Privacy Controls (5.2.0), SC-17, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 1 Key Management (Rev. 5) — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V12 Secure Communication — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
