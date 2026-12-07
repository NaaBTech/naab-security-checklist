# Public Key Infrastructure (PKI) Checklist

## Metadata

- **Checklist ID:** CRY-PKI
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise private PKI hierarchies, internal certificate authorities, service meshes, and client trust stores
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

An enterprise Public Key Infrastructure (PKI) underpins internal service-to-service mTLS authentication, workload identity, code signing,
and device certificates. A compromised Root Certificate Authority (CA), an unconstrained subordinate CA capable of issuing arbitrary
domain certificates, or an unavailable revocation responder collapses trust across the entire internal estate.

This checklist establishes verifiable controls for offline Root CA air-gapping, constrained intermediate CA hierarchies, Certificate Policy
and Certification Practice Statement governance, Extended Key Usage and Name Constraints scoping, highly available CRL/OCSP responders,
and controlled trust-store distribution aligned with IETF RFC 5280, RFC 9525, NIST SP 800-57, and OWASP ASVS v5.0.0 V12.

## 2. Scope

**In scope**

- Offline Root Certificate Authority Air-Gap Isolation (`CRY-PKI-001`)
- Intermediate Issuing CA Hierarchy and Path Length Constraints (`CRY-PKI-002`)
- Certificate Policy and Certification Practice Statement Governance (`CRY-PKI-003`)
- Extended Key Usage and Name Constraints Scoping (`CRY-PKI-004`)
- High-Availability CRL and OCSP Responder Infrastructure (`CRY-PKI-005`)
- Internal Trust Store Distribution and Pinning Governance (`CRY-PKI-006`)

**Out of scope**

- Leaf certificate ACME automation, DNS CAA, and Certificate Transparency monitoring — see
  [Certificate Management](certificate-management.md)
- HSM dual-control ceremonies and key zeroization — see [Encryption Key Management](encryption-key-management.md)
- TLS protocol and cipher suite standards — see [TLS Configuration](tls-configuration.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All organizations operating an internal Root CA and subordinate issuing CAs (`CRY-PKI-001`, `CRY-PKI-002`, `CRY-PKI-003`).
- All subordinate CAs issuing server, client, or code-signing certificates (`CRY-PKI-004`).
- All internal PKI environments supporting certificate revocation (`CRY-PKI-005`).
- All servers, containers, and managed clients consuming internal PKI trust anchors (`CRY-PKI-006`).

## 4. Prerequisites

- **Access required:** Read-only access to Root/Intermediate CA certificates, CP/CPS documentation, CRL distribution points, OCSP
  responders, and host/container trust store manifests.
- **Permissions:** Security auditor read permissions for CA configurations, physical/logical Root CA storage records, and endpoint trust
  bundles.
- **Preparation:** Inventory all internal Root CAs, issuing CAs, service-mesh CAs, CRL/OCSP URLs (`<crl-url>`, `<ocsp-url>`), and managed
  trust-store baselines.
- **Authorisation:** Verification must be performed with written authorisation of PKI owners and infrastructure leads.

### Verification safety

- Inspecting CA certificate extensions, CP/CPS documents, and trust-store bundles is passive and safe during normal operations.
- Do not power on or bring an offline Root CA online solely for routine audit inspection; rely on signed ceremony artifacts, public Root CA
  certificates, and physical/HSM custody logs.

## 5. Security Checklist

### CRY-PKI-001 Offline Root Certificate Authority Air-Gap Isolation

- **Requirement:** Enterprise Root Certificate Authorities MUST remain offline and air-gapped from production and corporate networks, with
  Root CA private keys stored inside FIPS 140-3 validated HSMs or dedicated offline cryptographic media. The Root CA MUST be activated
  only during formal, logged ceremonies to sign subordinate CA certificates or publish Root CRLs.
- **Security Objective:** Protect the root of trust against remote network compromise, credential theft, or unauthorized leaf certificate
  issuance.
- **Risk:** If an online Root CA is compromised, every certificate, subordinate CA, and trust anchor across the organization must be
  replaced simultaneously, causing catastrophic outage and trust collapse.
- **Applicability:** All organizations operating an internal PKI hierarchy.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect PKI architecture diagrams and asset inventories to confirm the Root CA host or HSM is physically air-gapped with zero network
     interfaces connected.
  2. Review Root CA activation and key ceremony logs to confirm activations occur solely for scheduled Root CRL updates or authorized
     intermediate CA signing under dual control.
  3. Confirm that end-entity leaf certificates are never signed directly by the Root CA.
- **Expected Result:** The Root CA operates strictly offline with hardware-protected private keys, signs only intermediate CA certificates
  and Root CRLs, and maintains complete signed ceremony logs.
- **Evidence:** PKI architecture documentation, Root CA physical/vault custody logs, Root CRL distribution dates, and ceremony witness
  records.
- **Remediation:** Decommission online Root CAs that sign end-entity certificates, establish an air-gapped Root CA backed by an HSM,
  re-issue subordinate CAs, and revoke the legacy online root after migration.
- **References:** NIST SP 800-57 Part 1 Rev. 5, Section 6.2 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>;
  NIST SP 800-57 Part 2 Rev. 1, Section 4 — <https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final>;
  IETF RFC 5280, Section 6 — <https://www.rfc-editor.org/info/rfc5280>

### CRY-PKI-002 Intermediate Issuing CA Hierarchy and Path Length Constraints

- **Requirement:** Day-to-day certificate issuance MUST be delegated to dedicated Intermediate Issuing CAs constrained with X.509
  `BasicConstraints` (`CA:TRUE`, `pathLenConstraint:0` on leaf-issuing CAs) and `KeyUsage` (`keyCertSign`, `cRLSign`) marked critical per
  RFC 5280, preventing leaf certificates or uncontrolled sub-CAs from acting as subordinate authorities.
- **Security Objective:** Bound the scope of compromise of any single issuing CA and enforce strict hierarchical delegation limits across
  certificate chains.
- **Risk:** Omitting `pathLenConstraint` or `BasicConstraints` allows a compromised issuing CA or mis-issued certificate to create
  arbitrary rogue intermediate CAs trusted by all internal clients.
- **Applicability:** All internal PKI hierarchies, cloud private CAs, and service-mesh certificate authorities.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Export and inspect the X.509 extensions of every Root and Intermediate CA certificate:

     ```bash
     openssl x509 -in <intermediate-ca.pem> -noout -text | rg -n -A 3 "X509v3 Basic Constraints|X509v3 Key Usage"
     ```

  2. Verify that leaf-issuing intermediate CAs enforce `CA:TRUE, pathlen:0` (`critical`) and `Key Usage: Certificate Sign, CRL Sign`
     (`critical`), while leaf certificates enforce `CA:FALSE`.
  3. Confirm separate issuing CAs exist for distinct environments or trust domains (e.g., production vs. staging).
- **Expected Result:** Every intermediate issuing CA has `BasicConstraints` and `KeyUsage` properly marked critical with bounded
  `pathLenConstraint`, and leaf certificates cannot sign further certificates.
- **Evidence:** `openssl x509` extension dumps for all Root, Intermediate, and sample leaf certificates.
- **Remediation:** Re-issue intermediate CA certificates with `BasicConstraints: critical, CA:TRUE, pathlen:0` and `KeyUsage: critical,
  keyCertSign, cRLSign`, update trust chains, and revoke unconstrained intermediates.
- **References:** IETF RFC 5280, Section 4.2.1.3 and Section 4.2.1.9 — <https://www.rfc-editor.org/info/rfc5280>;
  NIST SP 800-53 Rev. 5, SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CRY-PKI-003 Certificate Policy and Certification Practice Statement Governance

- **Requirement:** Internal PKIs MUST maintain an approved Certificate Policy (CP) and Certification Practice Statement (CPS) defining
  identity-proofing criteria for each certificate profile, maximum validity periods, key sizes, revocation obligations, audit logging, and
  CA disaster recovery procedures.
- **Security Objective:** Ensure consistent cryptographic and operational rigor across all issuing CAs and define unambiguous trust
  semantics for relying parties.
- **Risk:** Without a formal CP/CPS, subordinate CAs issue overly permissive or long-lived certificates without identity verification or
  consistent revocation governance.
- **Applicability:** All enterprise internal PKI deployments, including AD CS, Vault PKI, Step CA, and cloud private CAs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the organization's CP and CPS documents and verify last-reviewed dates are within 12 months.
  2. Compare active CA certificate templates/roles against the CP/CPS to verify that allowed key types, validity lifetimes, and approval
     workflows match policy.
  3. Verify that CA issuance, revocation, and policy-modification events are logged centrally and retained per audit requirements.
- **Expected Result:** Current, approved CP/CPS documentation exists, matches deployed CA templates/roles, and governs issuance and logging.
- **Evidence:** Approved CP/CPS documents, CA template/role policy exports, and centralized CA audit log samples.
- **Remediation:** Author and approve a CP/CPS aligned with RFC 5280 and NIST SP 800-57 Part 2, align CA issuance profiles with documented
  limits, and enable immutable CA audit logging.
- **References:** IETF RFC 5280, Section 4.2.1.4 — <https://www.rfc-editor.org/info/rfc5280>;
  NIST SP 800-57 Part 2 Rev. 1, Section 3 — <https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final>

### CRY-PKI-004 Extended Key Usage and Name Constraints Scoping

- **Requirement:** Issuing CA certificates and end-entity profiles MUST enforce scoped `Extended Key Usage` (`EKU`, such as `serverAuth`,
  `clientAuth`, or `codeSigning`) and SHOULD apply X.509 `NameConstraints` on internal or partner-scoped subordinate CAs to restrict which
  DNS domains or IP ranges the CA may sign certificates for.
- **Security Objective:** Enforce least-privilege certificate authority boundaries so an internal or delegated CA cannot issue trusted
  certificates for external public domains or unintended key purposes.
- **Risk:** An internal CA without `NameConstraints` or scoped `EKU` could issue valid certificates for arbitrary external domains or allow
  a TLS client certificate to be misused for code signing.
- **Applicability:** All subordinate internal CAs and cross-signed partner CAs.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect subordinate CA certificates and issuance role profiles for `Extended Key Usage` and `NameConstraints` extensions:

     ```bash
     openssl x509 -in <sub-ca.pem> -noout -text | rg -n -A 6 "Extended Key Usage|Name Constraints"
     ```

  2. Attempt in a staging CA environment to sign a certificate for an out-of-scope domain (e.g., an external public domain) or disallowed
     EKU and verify rejection by policy or path validation.
  3. Confirm that clients validating internal CA chains honor `NameConstraints` and `EKU` constraints.
- **Expected Result:** Issuing CAs and leaf profiles restrict `EKU` strictly to intended purposes, and internal CAs restrict permitted DNS
  suffixes and IP subnets via `NameConstraints` or strict issuance policies.
- **Evidence:** `openssl x509` extension output for subordinate CAs, CA role allowed-domains configuration, and rejected issuance test logs.
- **Remediation:** Re-issue internal subordinate CAs with `NameConstraints` restricting permitted internal DNS zones (e.g.,
  `.internal.example`) and explicit `EKU` scoping, and tighten CA issuance templates.
- **References:** IETF RFC 5280, Section 4.2.1.10 and Section 4.2.1.12 — <https://www.rfc-editor.org/info/rfc5280>;
  IETF RFC 9525, Section 3 — <https://www.rfc-editor.org/info/rfc9525>

### CRY-PKI-005 High-Availability CRL and OCSP Responder Infrastructure

- **Requirement:** Every active issuing CA MUST publish signed Certificate Revocation Lists (CRLs) via reachable `CRL Distribution Points`
  (`CDP`) and/or operate highly available OCSP responders via `Authority Information Access` (`AIA`), with bounded `nextUpdate` intervals,
  redundant hosting, and expiration monitoring on responder signing certificates.
- **Security Objective:** Ensure relying parties can reliably obtain fresh, authentic revocation status without single points of failure
  causing soft-fail blind spots or service outages.
- **Risk:** Unreachable or expired CRL/OCSP endpoints cause strict mTLS/code-signing validators to fail closed (outage) or fall back to
  accepting revoked certificates (security bypass).
- **Applicability:** All internal and private PKI deployments supporting certificate revocation.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Extract `CDP` and `AIA` URIs from an issued leaf certificate and test reachability and signature validity:

     ```bash
     openssl x509 -in <leaf-cert.pem> -noout -text | rg -n -A 3 "CRL Distribution|Authority Information"
     curl -fsSI <crl-url>
     ```

  2. Fetch and inspect the CRL or OCSP response to verify `Last Update` and `Next Update` timestamps are current and signed by the
     authorized CA or delegated OCSP responder key.
  3. Verify monitoring alerts exist for CRL/OCSP endpoint availability and impending `Next Update` staleness.
- **Expected Result:** CRL and OCSP endpoints are reachable with redundancy, return validly signed responses within bounded freshness
  windows, and are actively monitored.
- **Evidence:** Leaf certificate `CDP`/`AIA` excerpts, `curl` and `openssl crl`/`ocsp` verification outputs, and responder health alerts.
- **Remediation:** Deploy redundant HTTP/CDN hosting for signed CRLs and load-balanced OCSP responders, automate periodic CRL re-signing,
  and add synthetic freshness checks.
- **References:** IETF RFC 5280, Section 4.2.1.13 and Section 5 — <https://www.rfc-editor.org/info/rfc5280>;
  NIST SP 800-53 Rev. 5, SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CRY-PKI-006 Internal Trust Store Distribution and Pinning Governance

- **Requirement:** Endpoints, container images, and applications communicating with internal services MUST restrict trust stores solely to
  explicitly approved internal Root CAs (or required public CAs where external access is needed) via automated configuration management,
  and MUST NEVER disable certificate validation or trust unapproved self-signed or test CAs in production.
- **Security Objective:** Prevent unauthorized or compromised CAs from being trusted by production clients and ensure deterministic trust
  anchor updates across fleets.
- **Risk:** Unmanaged trust stores accumulate rogue or legacy test CAs, while disabling TLS certificate verification (`InsecureSkipVerify`
  or equivalent) exposes all internal traffic to trivial interception.
- **Applicability:** All servers, container base images, Kubernetes nodes, and application HTTP/gRPC clients.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect OS/container trust bundles (`/etc/ssl/certs`, Java `cacerts`, custom CA bundles) via configuration management or image audits
     to confirm every non-public root CA matches the authorized internal PKI inventory.
  2. Scan application source code and configuration manifests for disabled certificate verification flags:

     ```bash
     rg -n -i "(InsecureSkipVerify|verify\s*=\s*False|NODE_TLS_REJECT_UNAUTHORIZED|ssl_verify\s*=\s*none)" <repo-path>
     ```

  3. Verify that internal services pin or scope trust to the specific internal Root CA rather than trusting unrelated development/test
     roots.
- **Expected Result:** Production trust stores contain only authorized CAs, zero certificate-validation bypass flags exist in production
  code/configs, and trust updates deploy via configuration management.
- **Evidence:** Trust-store certificate fingerprint audits, static code scan results, and IaC/image-build trust provisioning templates.
- **Remediation:** Remove unauthorized test/legacy CAs from production trust bundles via automated configuration management, eliminate
  `InsecureSkipVerify`/verification-disable flags, and provision dedicated internal CA bundles per environment.
- **References:** OWASP ASVS v5.0.0-V12.1.3, v5.0.0-V12.2.1 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-PKI-001 | Offline Root Certificate Authority Air-Gap Isolation | Required | `NOT-TESTED` | | | | |
| CRY-PKI-002 | Intermediate Issuing CA Hierarchy and Path Length Constraints | Required | `NOT-TESTED` | | | | |
| CRY-PKI-003 | Certificate Policy and Certification Practice Statement Governance | Recommended | `NOT-TESTED` | | | | |
| CRY-PKI-004 | Extended Key Usage and Name Constraints Scoping | Recommended | `NOT-TESTED` | | | | |
| CRY-PKI-005 | High-Availability CRL and OCSP Responder Infrastructure | Required | `NOT-TESTED` | | | | |
| CRY-PKI-006 | Internal Trust Store Distribution and Pinning Governance | Required | `NOT-TESTED` | | | | |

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

- IETF RFC 5280 Internet X.509 Public Key Infrastructure Certificate and CRL Profile — <https://www.rfc-editor.org/info/rfc5280> —
  IETF-TRUST-LEGAL
- IETF RFC 9525 Service Identity in TLS — <https://www.rfc-editor.org/info/rfc9525> — IETF-TRUST-LEGAL
- NIST SP 800-57 Part 1 Key Management (Rev. 5) — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-57 Part 2 Best Practices for Key Management Organizations (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/57/pt2/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), SC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0), V12 Secure Communication — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Transport Layer Security Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
