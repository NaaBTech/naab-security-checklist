# Certificate Transparency Monitoring Checklist

## Metadata

- **Checklist ID:** EDM-CT
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Public WebPKI-trusted organizational domains, wildcard certificate
  trees, ACME issuance pipelines, and SOC threat-monitoring integrations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Certificate Transparency (`RFC 9162`, Experimental Protocol obsoleting `RFC 6962`) ensures every
publicly trusted WebPKI TLS certificate is logged in append-only cryptographic Merkle logs before
browsers trust it. Because attackers who compromise DNS control, hijack a domain, or exploit a
dangling subdomain routinely request valid ACME certificates—and because CA mis-issuances occur—
continuous Certificate Transparency (CT) monitoring provides near-real-time early warning of
unauthorized certificate creation, shadow deployments, and wildcard issuance anomalies.

Building upon baseline domain log-check obligations in [Certificate Management](../12-cryptography-secrets/certificate-management.md)
(`CRY-CERT-006`) and DNS `CAA` constraints (`CRY-CERT-004`, `NET-DNS-009`), this checklist specifies
domain-centric CT controls covering precertificate ingestion across domain trees, endpoint SCT
policy verification, unauthorized SAN/CA alert triage, shadow subdomain discovery, and rapid
revocation/CAA response playbooks.

## 2. Scope

**In scope**

- Continuous CT log ingestion covering precertificates and final certs across domain trees (`EDM-CT-001`)
- Public endpoint Signed Certificate Timestamp (SCT) delivery and CT policy compliance (`EDM-CT-002`)
- Unauthorized SAN, wildcard, and unapproved CA mis-issuance alert triage (`EDM-CT-003`)
- CT-based shadow subdomain discovery reconciled against external asset inventories (`EDM-CT-004`)
- Rapid CA revocation and `CAA` tightening response playbook on CT mis-issuance (`EDM-CT-005`)

**Out of scope**

- Core certificate lifecycle renewal (`ACME`), TLS ciphers, and baseline `CAA` setup — see
  [Certificate Management](../12-cryptography-secrets/certificate-management.md) (`CRY-CERT`)
- Private internal PKI CAs intentionally omitted from public CT logs — see
  [Public Key Infrastructure](../12-cryptography-secrets/public-key-infrastructure.md) (`CRY-PKI`)
- Lookalike cousin-domain CT brand monitoring — see
  [Phishing Protection](phishing-protection.md) (`EDM-PHISHING-004`)

## 3. Applicability

Applies universally to every organizational public domain (`example.com`, subsidiaries, and active
customer/service trees) using publicly trusted TLS certificates (`OWASP ASVS V12.2.2`). Private
internal CAs issuing non-publicly-trusted certificates are excluded from public CT ingestion.

## 4. Prerequisites

- **Access required:** CT monitoring feeds (`crt.sh` / Certstream / commercial CT monitor APIs),
  authorized CA/`ACME` issuance inventory, DNS `CAA` records, public TLS endpoint probe tools
  (`openssl s_client`), and SOC alert routing configs.
- **Permissions:** Unprivileged queries against public CT logs and external HTTPS endpoints; auditor
  read access to authorized certificate inventories and SIEM alerts.
- **Preparation:** Export the list of every owned organizational apex domain (`EDM-DOMAIN-001`) and
  approved public Certificate Authorities (`CAA` `issue`/`issuewild` tags).
- **Authorisation:** Querying public CT logs and reading public endpoint SCT extensions are passive
  and safe within authorized assessment scope.

### Verification safety

- Polling public CT log monitors and inspecting TLS SCT handshakes on public endpoints is passive
  and completely non-disruptive.

## 5. Security Checklist

### EDM-CT-001 Continuous CT Log Monitoring for Precertificates & Final Certificates Across Domain Trees

- **Requirement:** Organizations must monitor public Certificate Transparency logs (`RFC 9162`,
  Experimental Protocol; legacy `RFC 6962` obsolete) continuously across all owned apex domains and
  subtree wildcards (`%.domain`)—ingesting **precertificates** (`SCT` pre-issuance entries) as well
  as final leaf certificates—rather than checking CT records only during annual renewals
  (`CRY-CERT-006`).
- **Security Objective:** Detect unexpected certificate issuance for any owned domain or subdomain
  within hours of precertificate submission before attackers deploy intercepted endpoints.
- **Risk:** Monitoring only manually or polling leaf certificates weeks late allows attackers who
  exploited a brief DNS/HTTP hijack to mint and operate trusted certificates undetected.
- **Applicability:** All owned public domains (`EDM-DOMAIN-001`).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit CT monitoring platform subscriptions confirming 100% of active and defensive apex domains
     from the corporate domain inventory (`EDM-DOMAIN-001`) are monitored via wildcard domain matching.
  2. Verify the monitor ingests precertificates continuously (daily or real-time CT stream polling)
     across multiple qualified CT logs (`RFC 9162`) with verified ingestion health telemetry.
- **Expected Result:** Every owned apex domain is enrolled in continuous precertificate + final CT
  log monitoring covering multiple trusted log operators.
- **Evidence:** CT monitor domain watchlist reconciled against `EDM-DOMAIN-001` and recent ingestion logs.
- **Remediation:** Add missing apex/defensive domains into automated CT log monitoring feeding SIEM
  and ensure precertificate log entries trigger evaluation alongside leaf certificates.
- **References:** IETF RFC 9162, *Certificate Transparency Version 2.0* (Experimental) —
  <https://www.rfc-editor.org/info/rfc9162>; IETF RFC 6962 (obsolete) —
  <https://www.rfc-editor.org/info/rfc6962>; OWASP ASVS v5.0.0-V12.2.2 — <https://asvs.owasp.org/>

### EDM-CT-002 SCT Delivery & Policy Compliance Verification on Public Endpoints

- **Requirement:** Publicly trusted HTTPS and TLS service endpoints MUST serve valid Signed Certificate
  Timestamps (`SCTs`)—via embedded X.509v3 certificate extensions (`RFC 9162`), TLS `signed_certificate
  _timestamp` extension, or stapled OCSP responses—satisfying current multi-log diversity requirements
  of major client CT policies so browsers and API clients never reject valid endpoints.
- **Security Objective:** Ensure every customer-facing TLS endpoint complies with client CT
  enforcement rules without intermittent trust errors.
- **Risk:** Serving a certificate logged in fewer distinct CT logs than browser CT policies require,
  or from a retired CT log, triggers sudden client connection blocks across browsers.
- **Applicability:** All public HTTPS/TLS endpoints serving publicly trusted certificates.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Connect to representative public endpoints (`openssl s_client -connect <host>:443 -tlsextdebug
     -status` or `openssl x509 -text`) and extract embedded X.509/TLS/OCSP `SCT` extensions.
  2. Verify `>= 2` valid SCTs from distinct active qualified CT log operators matching current
     certificate lifetime/policy rules.
- **Expected Result:** Every tested public TLS endpoint presents valid multi-log SCTs passing modern
  client CT policy checks.
- **Evidence:** Automated TLS/SCT inspection outputs across public web and API endpoints.
- **Remediation:** Re-issue non-compliant certificates through current ACME/CA pipelines embedding
  qualified multi-operator SCTs or enable TLS/OCSP SCT stapling on edge proxies.
- **References:** IETF RFC 9162 — <https://www.rfc-editor.org/info/rfc9162>; OWASP ASVS
  v5.0.0-V12.2.2 — <https://asvs.owasp.org/>; IETF RFC 5280 —
  <https://www.rfc-editor.org/info/rfc5280>

### EDM-CT-003 Unexpected Certificate Alert Triage & Unauthorized SAN/Wildcard Detection

- **Requirement:** CT monitoring alerts must correlate every observed precertificate and certificate
  against an authorized issuance allowlist (expected issuing CAs matching `CAA` records per
  `RFC 8659` / `CRY-CERT-004`, approved ACME accounts, and authorized wildcard domains), escalating
  unapproved CAs, unexpected `*.domain` wildcards, or unknown SANs to SOC triage within SLA.
- **Security Objective:** Catch CA mis-issuance, compromised ACME accounts, or subdomain/DNS hijack
  cert minting immediately upon log publication.
- **Risk:** Logging CT events without comparing Issuer CA and SAN fields against approved inventories
  creates alert fatigue while missing unauthorized wildcard certificates.
- **Applicability:** All CT-monitored organizational domains.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review CT alert rules confirming detection logic triggers on issuer mismatch against `CAA`
     allowlist, unexpected wildcard (`*.`) issuance, or unrecognized SAN hostnames.
  2. Audit recent CT alert triage tickets confirming security analysts verify legitimacy against ACME/
     provisioning logs before closing alerts.
- **Expected Result:** Unapproved issuers, unexpected wildcards, and unknown SANs generate high-
  priority alerts triaged against authorized issuance records.
- **Evidence:** CT alert rule definitions, `CAA` correlation policy, and sample triage tickets.
- **Remediation:** Enforce tight `CAA` `issue`/`issuewild` records (`CRY-CERT-004`), tag expected CAs
  in the CT monitor, and route unapproved issuer/wildcard detections directly to SOC paging.
- **References:** IETF RFC 8659, *DNS Certification Authority Authorization (CAA) Resource Record* —
  <https://www.rfc-editor.org/info/rfc8659>; IETF RFC 9162 —
  <https://www.rfc-editor.org/info/rfc9162>; NIST SP 800-53 Rev. 5, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### EDM-CT-004 CT Discovery Reconciliation Against Shadow Subdomains & Asset Inventory

- **Requirement:** Security operations and attack-surface management workflows should reconcile newly
  discovered SAN DNS names appearing in public CT logs at least monthly against CMDB/asset
  inventories and domain DNS manifests to uncover shadow cloud deployments, dev/staging endpoints
  accidentally exposed externally, and residual subdomain takeover candidates (`EDM-HIJACK-003`).
- **Security Objective:** Leverage CT as an un-spoofable external discovery signal identifying
  forgotten or unapproved internet-exposed services.
- **Risk:** Development teams spinning up temporary cloud services with automatic Let's Encrypt
  certs leave unhardened staging endpoints running undetected unless CT SANs feed asset inventory.
- **Applicability:** Organizations operating cloud/dev environments and external web services.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review attack-surface/asset-inventory workflows confirming CT log SAN ingestion feeds shadow-
     subdomain discovery (`NET-EXPOSE`) and `EDM-HIJACK-003` takeover scans.
  2. Sample newly observed CT hostnames from the last 30 days confirming each maps to an inventoried
     owner or spawned an investigation/cleanup ticket.
- **Expected Result:** New SANs observed in CT logs reconcile automatically against asset inventories,
  flagging unapproved cloud deployments and stale records.
- **Evidence:** Asset discovery CT connector logs and sample shadow-subdomain remediation tickets.
- **Remediation:** Integrate CT SAN feeds into external attack-surface discovery pipelines and mandate
  owner tagging or teardown for unrecognized internet-facing subdomains.
- **References:** NIST SP 800-53 Rev. 5, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  IETF RFC 9162 — <https://www.rfc-editor.org/info/rfc9162>

### EDM-CT-005 Rapid CA Revocation & CAA Tightening Playbook on CT Mis-Issuance Alert

- **Requirement:** Incident response and PKI teams should maintain a tested CT mis-issuance playbook
  storing current problem-reporting contacts for all trusted CAs (and publishing `iodef` URIs in
  `CAA` records per `RFC 8659` §4.4 where supported by issuers), enabling immediate revocation
  requests, ACME account key/DNS-token rotation, and emergency `CAA` restriction updates upon
  confirming an unauthorized certificate (`CRY-CERT-005`).
- **Security Objective:** Cut the usable window of a fraudulently issued public certificate from weeks
  down to hours through rapid CA revocation and issuance-path lockdown.
- **Risk:** Even when CT detects an unauthorized certificate promptly, lacking tested CA revocation
  escalation channels delays revocation beyond CA baseline SLAs.
- **Applicability:** Organizations with public domains and SOC/PKI incident response teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the CT/PKI incident playbook verifying up-to-date CA problem-reporting URLs/emails,
     evidence templates (PEM + SCT + log index), and ACME/DNS credential rotation steps.
  2. Inspect public `CAA` records verifying `iodef` reporting URIs where supported and confirm annual
     tabletop or revocation drill evidence (`CRY-CERT-005`).
- **Expected Result:** A documented, drilled CA mis-issuance escalation playbook and `CAA` `iodef`
  contacts enable prompt certificate revocation and credential lockdown.
- **Evidence:** CT mis-issuance playbook, `CAA` `iodef` check output, and revocation drill records.
- **Remediation:** Add `iodef` contact tags to `CAA` records, document CA problem-reporting contacts
  for all allowlisted CAs, and exercise revocation/DNS-rotation response annually.
- **References:** IETF RFC 8659, Section 4.4 — <https://www.rfc-editor.org/info/rfc8659>; IETF RFC
  5280 — <https://www.rfc-editor.org/info/rfc5280>; NIST SP 800-61 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-CT-001 | Continuous CT Log Monitoring for Precertificates & Final Certificates Across Domain Trees | Required | `NOT-TESTED` | | | | |
| EDM-CT-002 | SCT Delivery & Policy Compliance Verification on Public Endpoints | Required | `NOT-TESTED` | | | | |
| EDM-CT-003 | Unexpected Certificate Alert Triage & Unauthorized SAN/Wildcard Detection | Required | `NOT-TESTED` | | | | |
| EDM-CT-004 | CT Discovery Reconciliation Against Shadow Subdomains & Asset Inventory | Recommended | `NOT-TESTED` | | | | |
| EDM-CT-005 | Rapid CA Revocation & CAA Tightening Playbook on CT Mis-Issuance Alert | Recommended | `NOT-TESTED` | | | | |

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
| Total controls | 5 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the CT-monitored apex domains,
SCT-verified public endpoints, SAN asset feeds, and CA revocation playbooks actually in scope, and
those explicitly excluded.

## 7. References

- IETF RFC 9162, *Certificate Transparency Version 2.0* (2021, Experimental) —
  <https://www.rfc-editor.org/info/rfc9162> — IETF-TRUST-LEGAL
- IETF RFC 6962, *Certificate Transparency* (2013, obsolete — historical comparison only) —
  <https://www.rfc-editor.org/info/rfc6962> — IETF-TRUST-LEGAL
- IETF RFC 8659, *DNS Certification Authority Authorization (CAA) Resource Record* (2019) —
  <https://www.rfc-editor.org/info/rfc8659> — IETF-TRUST-LEGAL
- IETF RFC 5280, *Internet X.509 Public Key Infrastructure Certificate and CRL Profile* (2008) —
  <https://www.rfc-editor.org/info/rfc5280> — IETF-TRUST-LEGAL
- OWASP Application Security Verification Standard (ASVS) v5.0.0 —
  <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity
  Risk Management* (2025) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
