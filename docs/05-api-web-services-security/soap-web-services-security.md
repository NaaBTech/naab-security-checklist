# SOAP Web Services Security

## Metadata

- **Checklist ID:** API-SOAP
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every SOAP/XML web service in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

SOAP web services use XML envelopes for structured message exchange and remain prevalent
in enterprise integrations, banking interfaces, and legacy telecommunication systems.
XML processing introduces distinct parsing vulnerabilities, including XML External Entity
(XXE) injection, entity expansion denial-of-service, and SOAPAction spoofing. This checklist
specifies security requirements for XML parser hardening, schema validation, WS-Security,
and metadata exposure controls.

## 2. Scope

**In scope**

- XML parser configuration and External Entity (XXE) mitigation
- XML entity expansion (billion laughs) and payload size controls
- WS-Security (WSS) message signing, encryption, and timestamp verification
- XML Schema Definition (XSD) validation
- WSDL discovery and metadata exposure controls
- SOAPAction header verification and routing integrity
- SOAP Fault sanitization and error disclosure prevention

**Out of scope**

- Transport-layer TLS configuration — see [API Gateway Security](api-gateway-security.md)
- REST-specific media negotiation — see [REST API Security](rest-api-security.md)
- General operating system cryptographic key storage — covered in Cryptography & Secrets Management

## 3. Applicability

This checklist applies to all SOAP 1.1 and SOAP 1.2 web services and XML-based RPC endpoints
deployed across the organisation. Internal and external SOAP services must satisfy all
Required controls.

## 4. Prerequisites

- **Access required:** Web service descriptor files (WSDL), XML parser configurations, WS-Security
  policy configurations, and application source code.
- **Permissions:** Read access to source code and non-production testing endpoints.
- **Preparation:** Identify all active SOAP endpoints and their respective WSDL definitions.
- **Authorisation:** Active testing must be executed with written authorization and confined to dedicated
  testing or staging instances.

### Verification safety

- Configuration inspection and WSDL reviews are passive and carry zero operational risk.
- Active verification involving malformed XML envelopes or schema violation tests must only be
  performed in test environments to avoid triggering denial-of-service or lockouts.

## 5. Security Checklist

### API-SOAP-001 XML External Entity (XXE) and DTD Processing Are Disabled

- **Requirement:** XML parsers and document builders processing SOAP envelopes MUST explicitly disable
  Document Type Definitions (DTDs) and external entity resolution. Parsers MUST configure features to
  disallow `DOCTYPE` declarations completely (e.g., `disallow-doctype-decl = true`) or set external general
  and parameter entity resolution to false.
- **Security Objective:** Prevent local file disclosure, internal Server-Side Request Forgery (SSRF),
  port scanning, and denial-of-service caused by XML External Entity (XXE) injection.
- **Risk:** If external entities are resolved, an unauthenticated attacker can submit a crafted SOAP envelope
  referencing internal server files (e.g., `/etc/passwd` or configuration secrets) or internal network URLs,
  leading to full server compromise.
- **Applicability:** Every XML parser processing SOAP requests across all frameworks and languages.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect XML parser initialization code across SOAP endpoints (e.g., `DocumentBuilderFactory`, `SAXParserFactory`,
     or framework deserializers).
  2. Verify that secure parsing features such as `disallow-doctype-decl` (or language-specific parser equivalents)
     are set to `true`.
  3. Send a test SOAP request containing an inline `<!DOCTYPE>` with an external entity pointing to a safe test probe.
  4. Verify that the parser rejects the request with an XML parsing exception and does not resolve the external resource.
- **Expected Result:** DTDs and external entities are rejected by the XML parser before envelope parsing.
- **Evidence:** Source code parser configuration excerpts and test logs demonstrating rejection of DTD payloads.
- **Remediation:** Configure all XML parsers to disallow `DOCTYPE` declarations and disable external entity resolution
  globally within application startup configurations.
- **References:** OWASP ASVS v5.0.0, V1.5.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-SOAP-002 XML Entity Expansion and Quadratic Blowup Defenses Are Enforced

- **Requirement:** XML parsers MUST enforce strict limits on entity expansion depth, total entity counts, and
  maximum payload sizes to prevent XML recursive entity expansion attacks ("Billion Laughs") and quadratic blowup
  denial-of-service.
- **Security Objective:** Protect application server CPU and memory resources from exhaustion caused by maliciously
  amplified XML payloads.
- **Risk:** Without entity limits, a small XML envelope of less than 1 kilobyte can expand into gigabytes of memory
  during DOM parsing, causing complete thread exhaustion and server process crashes.
- **Applicability:** All SOAP web service endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect parser configuration for entity expansion limits (e.g., `XMLConstants.FEATURE_SECURE_PROCESSING`,
     `ENTITY_EXPANSION_LIMIT`).
  2. Send a non-disruptive test payload with shallow recursive entity definitions against a dedicated staging instance.
  3. Verify that the parser terminates processing upon exceeding configured expansion thresholds and releases resources.
- **Expected Result:** Recursive and excessive entity expansion triggers immediate parser termination.
- **Evidence:** Application parser configuration settings and automated test execution reports.
- **Remediation:** Enable secure processing features on all XML parser factories and set explicit limits on entity
  expansion counts (e.g., maximum 64,000 entity expansions or disable inline entities entirely).
- **References:** OWASP ASVS v5.0.0, V1.5.1 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023,
  API4:2023 — <https://api-security.owasp.org/>

### API-SOAP-003 WS-Security Signature and Encryption Are Implemented for Sensitive Exchanges

- **Requirement:** SOAP services processing financial, regulatory, or sensitive transactional messages MUST implement
  WS-Security (WSS) standards. Messages MUST utilize XML-Signature to guarantee integrity and non-repudiation, and
  XML-Encryption for payload confidentiality. Signatures MUST bind the SOAP `Body` and `wsu:Timestamp` elements.
  Timestamp validity MUST be enforced within a maximum allowed clock skew window (not exceeding 300 seconds).
- **Security Objective:** Guarantee message integrity, authenticity, and confidentiality at the application layer,
  independent of intermediate transport proxies.
- **Risk:** Without message-level security, untrusted network intermediaries or reverse proxies can intercept, inspect,
  or tamper with SOAP payload contents without detection by the destination service.
- **Applicability:** SOAP services handling sensitive business transactions or traversing untrusted intermediaries.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the WS-SecurityPolicy definitions associated with the web service.
  2. Inspect sample intercepted request envelopes: verify presence of `wsse:Security` header, `ds:Signature`, and `xenc:EncryptedData`.
  3. Verify that the `wsu:Timestamp` element is included in the signed element list.
  4. Submit a request with an expired timestamp (older than 300 seconds) and verify rejection.
  5. Submit a request with a modified `soap:Body` without recalculating the signature and verify signature validation failure.
- **Expected Result:** Unsigned, tampered, or expired SOAP requests are rejected with a WS-Security fault.
- **Evidence:** WS-Security configuration policies, WSDL security assertions, and security test execution logs.
- **Remediation:** Deploy WS-Security policy handlers (such as Apache CXF WSS4J or Metro) configured to enforce
  XML signature and encryption with strict certificate validation.
- **References:** NIST SP 800-53 Rev. 5, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V4.1.5 — <https://asvs.owasp.org/>

### API-SOAP-004 Strict XML Schema (XSD) Validation Is Enforced

- **Requirement:** Incoming SOAP request bodies MUST be strictly validated against authoritative XML Schema Definitions
  (XSD) before application processing or business logic execution. Schema validation MUST reject unexpected elements,
  prohibit undeclared namespaces, and enforce data type and length constraints on all input fields.
- **Security Objective:** Prevent business logic bypass and injection attacks by enforcing a strict data contract on
  every incoming message.
- **Risk:** Bypassing schema validation permits attackers to inject unexpected XML elements or out-of-spec parameters
  that may be processed by downstream components, leading to command injection, database injection, or logic flaws.
- **Applicability:** All SOAP web service operations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the service endpoint configuration to confirm that schema validation is activated on the SOAP message receiver.
  2. Send a SOAP request with an invalid data type (e.g., string in an integer field) and confirm rejection with a schema fault.
  3. Send a SOAP request with an injected unrecognized XML tag inside the `soap:Body` and verify rejection.
- **Expected Result:** Any SOAP payload that deviates from the published XSD schema is rejected before reaching business logic.
- **Evidence:** Application framework configuration verifying active schema validation and test failure logs for invalid schemas.
- **Remediation:** Enable strict schema validation on the SOAP endpoint container (e.g., `@SchemaValidation` in JAX-WS
  or equivalent framework settings).
- **References:** OWASP ASVS v5.0.0, V1.5.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-SOAP-005 WSDL Discovery and Metadata Exposure Are Restricted in Production

- **Requirement:** Web Service Description Language (WSDL) files, XML schemas, and test endpoints (e.g., `?wsdl` or `?disco` queries)
  MUST NOT be publicly accessible without authentication in production environments. Public-facing endpoints MUST disable
  automatic metadata publishing or restrict access to authenticated, authorized client IP addresses. Restricting WSDL discovery
  is an anti-reconnaissance control and MUST NOT be treated as a substitute for enforcing authentication, authorization, and
  schema validation on the underlying SOAP operations.
- **Security Objective:** Minimize reconnaissance attack surfaces by preventing automated discovery of internal data models
  and unpublished operations, while ensuring operational security is maintained independent of metadata visibility.
- **Risk:** Unrestricted WSDL exposure provides attackers with a complete catalog of all operations, parameter data types,
  internal naming conventions, and deprecated methods, significantly simplifying target discovery and exploitation. Relying on
  hidden WSDL files as security-by-obscurity leaves unprotected SOAP endpoints open to direct message dispatch.
- **Applicability:** All production SOAP endpoints.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Send an HTTP `GET` request to the SOAP endpoint appending `?wsdl` and `?xsd=1` from an unauthenticated external client.
  2. Verify that the server returns HTTP `404 Not Found`, HTTP `403 Forbidden`, or prompts for authentication.
  3. Confirm that no automated documentation or service introspection page is exposed publicly.
  4. Verify that direct SOAP requests to backend operations enforce authentication and authorization independently of WSDL availability.
- **Expected Result:** Production SOAP endpoints do not expose WSDL files to unauthenticated users, and operational endpoints
  enforce independent access control.
- **Evidence:** HTTP response logs confirming blocked or disabled WSDL queries in production and authentication test reports.
- **Remediation:** Disable metadata publishing in web service deployment descriptors (e.g., set `wsdl-publish-location` to null
  or disable `httpGetEnabled` in configuration) and enforce endpoint authentication policies globally.
- **References:** OWASP API Security Top 10:2023, API9:2023 — <https://api-security.owasp.org/>;
  NIST SP 800-53 Rev. 5, CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### API-SOAP-006 SOAPAction Header Discrepancies Are Prevented

- **Requirement:** For SOAP 1.1 services, the server MUST verify that the operation indicated by the HTTP `SOAPAction` header
  strictly matches the root element within the `soap:Body`. If a mismatch is detected, the request MUST be rejected. For SOAP 1.2,
  the `action` parameter within the `Content-Type: application/soap+xml` header MUST be similarly validated against the payload body.
- **Security Objective:** Prevent SOAPAction spoofing where security gateways make routing or filtering decisions based on
  the HTTP header while the back-end application executes a different operation from the payload body.
- **Risk:** Inconsistent routing between API gateways and backend handlers allows attackers to bypass perimeter access controls
  by specifying an authorized action in the HTTP header while executing a privileged or destructive operation in the XML body.
- **Applicability:** All SOAP 1.1 and 1.2 implementations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify two distinct SOAP operations on the target service (e.g., `GetPublicData` and `TransferFunds`).
  2. Send a request with `SOAPAction: "GetPublicData"` but with the XML body containing `<TransferFunds>`.
  3. Verify that the web service rejects the request with a client fault and does not execute the body operation.
- **Expected Result:** Requests with conflicting action headers and body elements are rejected immediately.
- **Evidence:** Test harness output demonstrating rejection of conflicting SOAPAction payloads.
- **Remediation:** Configure SOAP interceptors to compare the header action with the parsed XML root element prior to dispatching.
- **References:** IETF RFC 9110, Section 9 — <https://www.rfc-editor.org/info/rfc9110>; OWASP ASVS v5.0.0,
  V4.1.4 — <https://asvs.owasp.org/>; OWASP API Security Top 10:2023, API8:2023 — <https://api-security.owasp.org/>

### API-SOAP-007 SOAP Fault Responses Are Sanitized

- **Requirement:** When a processing or security error occurs, the server MUST return a standardized, sanitized SOAP Fault.
  The `faultcode` MUST use standard classifications (`Client`, `Server`, `VersionMismatch`, or `MustUnderstand`). The `faultstring`
  MUST provide a safe, high-level error summary. The `<detail>` element MUST NOT contain Java exception stack traces, database
  connection errors, SQL statements, or server filesystem paths.
- **Security Objective:** Prevent information disclosure through diagnostic error messages.
- **Risk:** Detailed SOAP faults disclose internal software component versions, database table names, SQL syntax errors,
  and server directory structures to potential adversaries.
- **Applicability:** All SOAP web service error handling logic.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Submit malformed XML, unauthenticated requests, and out-of-range parameters to trigger SOAP faults.
  2. Inspect the resulting XML response: check the `<faultstring>` and `<detail>` sub-elements.
  3. Confirm that no technical stack traces, class names, or internal database messages appear in the fault envelope.
- **Expected Result:** SOAP Faults contain only generic fault codes and sanitized client error messages.
- **Evidence:** Captured SOAP Fault responses from error testing.
- **Remediation:** Configure a global SOAP fault interceptor to strip the `<detail>` element and replace technical exceptions
  with user-safe fault messages.
- **References:** OWASP ASVS v5.0.0, V16.5.1 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5,
  SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-SOAP-001 | XML External Entity (XXE) and DTD Processing Are Disabled | Required | NOT-TESTED | | | | |
| API-SOAP-002 | XML Entity Expansion and Quadratic Blowup Defenses Are Enforced | Required | NOT-TESTED | | | | |
| API-SOAP-003 | WS-Security Signature and Encryption Are Implemented for Sensitive Exchanges | Required | NOT-TESTED | | | | |
| API-SOAP-004 | Strict XML Schema (XSD) Validation Is Enforced | Required | NOT-TESTED | | | | |
| API-SOAP-005 | WSDL Discovery and Metadata Exposure Are Restricted in Production | Recommended | NOT-TESTED | | | | |
| API-SOAP-006 | SOAPAction Header Discrepancies Are Prevented | Required | NOT-TESTED | | | | |
| API-SOAP-007 | SOAP Fault Responses Are Sanitized | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- IETF RFC 9110, _HTTP Semantics_ (June 2022) —
  <https://www.rfc-editor.org/info/rfc9110> — IETF Trust Legal Provisions
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP Application Security Verification Standard (ASVS) v5.0.0 (May 2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP API Security Top 10 (2023) —
  <https://api-security.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
