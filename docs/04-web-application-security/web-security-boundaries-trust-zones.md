# Web Security Boundaries and Trust Zones

## Metadata

- **Checklist ID:** WEB-BOUNDARY
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A trust boundary is the line between data the application controls and data it does not.
Every vulnerability that crosses this line — injection, XSS, SSRF, path traversal — does so
because the boundary was not enforced. This checklist states the requirements for defining
and enforcing trust boundaries in a web application.

## 2. Scope

**In scope**

- The definition of trust zones
- The enforcement of zone boundaries
- The validation of data crossing zones
- The handling of untrusted input at boundaries
- The serialisation and deserialisation boundaries
- The API gateway as a boundary
- The monitoring of boundary crossings

**Out of scope**

- The network segmentation between zones — see
  [02 · Network Security](../02-network-security/index.md)
- The application architecture — see
  [Web Application Architecture Security](web-application-architecture-security.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's architecture documentation, the source code
  repository, and the deployment configuration.
- **Permissions:** read access to the source code.
- **Preparation:** record the application's framework and trust zone model.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-BOUNDARY-001 Trust Zones Are Defined and Documented

- **Requirement:** The application defines its trust zones — the browser, the
  application server, the database, and external services — and the zones are
  documented in the architecture.
- **Security Objective:** The trust model is explicit rather than implicit.
- **Risk:** An application that does not define its trust zones cannot enforce them.
  Data that is trusted in one zone and untrusted in another is the source of
  injection and deserialisation vulnerabilities.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the architecture documentation.
  2. Confirm that the trust zones are defined and that each zone's trust level is
     stated.
  3. Confirm that the data that flows between zones is identified.
  4. Confirm that the zones are reviewed when the architecture changes.
- **Expected Result:** Trust zones are defined and documented.
- **Evidence:** The architecture documentation.
- **Remediation:** Create an architecture diagram and trust-boundary inventory labeling
  each zone (browser/client, edge/API gateway, app tier, database, third-party services),
  storing it under version control alongside the repository docs.
- **References:** NIST SP 800-53 Rev. 5, SA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V13.1.1 — <https://asvs.owasp.org/>

### WEB-BOUNDARY-002 Data Crossing a Trust Boundary Is Validated

- **Requirement:** Every piece of data that crosses a trust boundary — from the
  browser to the server, from the server to the database, from the server to an
  external service — is validated at the boundary.
- **Security Objective:** Untrusted data is never processed without validation.
- **Risk:** Data that crosses a boundary without validation carries whatever an
  attacker placed in it. The validation must happen at the boundary, not
  downstream, because downstream code assumes the data has already been validated.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the trust boundaries in the application.
  2. For each boundary, confirm that validation is performed on the data that
     crosses it.
  3. Confirm that the validation happens at the boundary and not downstream.
  4. Confirm that the validation covers type, length, format, and range.
- **Expected Result:** Every trust boundary validates the data that crosses it.
- **Evidence:** The source code and the validation configuration.
- **Remediation:** Place strict schema, type, authn/authz, and integrity checks at every
  boundary crossing (client→server, server→DB, server→third-party API), refusing malformed
  or unverified payloads before they enter a higher-trust tier.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.1.1, V2.2.2 — <https://asvs.owasp.org/>

### WEB-BOUNDARY-003 Untrusted Input Is Identified at the Point of Entry

- **Requirement:** The application identifies untrusted input at the point of entry —
  the HTTP request, the deserialization point, the file upload, the external API
  response — and marks it as untrusted for the remainder of its lifecycle.
- **Security Objective:** Untrusted data is never mistaken for trusted data.
- **Risk:** Input that is not marked as untrusted is treated as trusted by
  downstream code. The trust decision is made implicitly, and it is usually wrong.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the input points in the application.
  2. Confirm that each input point is marked as untrusted.
  3. Confirm that the untrusted marking is preserved through the data flow.
  4. Confirm that trusted and untrusted data are not mixed in the same variable.
- **Expected Result:** Untrusted input is identified and marked at entry.
- **Evidence:** Entry-point parser/controller code, typed DTO definitions, and SAST taint-tracking
  configuration distinguishing untrusted inputs.
- **Remediation:** Wrap or type-tag external inputs at entry points (HTTP requests,
  uploads, deserializers, external API responses) so downstream code and SAST taint rules
  clearly distinguish untrusted values from validated domain objects.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V2.1.1, V2.2.1 — <https://asvs.owasp.org/>

### WEB-BOUNDARY-004 Deserialization Boundaries Are Enforced

- **Requirement:** The application enforces a trust boundary at every deserialization
  point, and deserializes only data from trusted sources, and validates the
  deserialized object before use.
- **Security Objective:** Untrusted data cannot be deserialized into an object that
  executes code.
- **Risk:** Deserialization of untrusted data can lead to remote code execution,
  depending on the deserializer and the classes available. The vulnerability is in
  the trust decision, not the deserializer.
- **Applicability:** Applies to every web application that deserializes data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the deserialization points in the application.
  2. Confirm that each deserializes only data from trusted sources.
  3. Confirm that the deserialized object is validated before use.
  4. Confirm that the deserializer is configured to reject unknown types.
- **Expected Result:** Deserialization is restricted to trusted sources and
  validated.
- **Evidence:** The source code and the deserializer configuration.
- **Remediation:** Replace native unsafe deserializers with safe data formats (JSON/Protobuf)
  validated against strict allowlist schemas; where deserialization is required, enforce
  integrity signatures (HMAC) and class/type allowlists before constructing objects.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.5.1, V1.5.2 — <https://asvs.owasp.org/>

### WEB-BOUNDARY-005 The API Gateway Enforces the Trust Boundary

- **Requirement:** Where an API gateway sits between the browser and the application,
  the gateway enforces the trust boundary: it validates input, terminates TLS, and
  applies the authentication and rate-limiting controls before the request reaches
  the application.
- **Security Objective:** The application does not receive untrusted input that has
  not been validated.
- **Risk:** An application that receives raw requests from the browser, without a
  gateway enforcing the boundary, is exposed to every input the browser can send.
- **Applicability:** Applies to every web application that uses an API gateway.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that an API gateway is in use.
  2. Confirm that the gateway validates input before forwarding.
  3. Confirm that the gateway terminates TLS.
  4. Confirm that the gateway applies authentication and rate limiting.
  5. Confirm that the application is not reachable except through the gateway.
- **Expected Result:** The gateway enforces the trust boundary.
- **Evidence:** The gateway configuration and the network configuration.
- **Remediation:** Configure the gateway to enforce the boundary, and restrict
  direct access to the application.
- **References:** NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V4.1.3, V8.3.1, V15.3.4 — <https://asvs.owasp.org/>

### WEB-BOUNDARY-006 Cross-Zone Data Flow Is Minimised

- **Requirement:** The data that flows between trust zones is the minimum required,
  and no data flows from a less trusted zone to a more trusted zone without
  validation.
- **Security Objective:** The attack surface of each zone is limited to the data it
  needs.
- **Risk:** Data that flows unnecessarily between zones expands the attack surface
  of the receiving zone. Data that flows from a less trusted zone to a more trusted
  zone without validation is the path of every injection attack.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Map the data flows between trust zones.
  2. Confirm that each flow carries only the data the receiving zone needs.
  3. Confirm that data flowing from a less trusted zone to a more trusted zone is
     validated at the boundary.
  4. Confirm that the data flow map is reviewed when the architecture changes.
- **Expected Result:** Data flows are minimised and validated.
- **Evidence:** The data flow map and the review record.
- **Remediation:** Strip unnecessary fields using explicit DTOs/serializers between zones
  and validate every payload entering a higher-trust zone against strict schemas, ensuring
  sensitive internal records never propagate outward unintentionally.
- **References:** NIST SP 800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V13.2.4, V14.2.3 — <https://asvs.owasp.org/>

### WEB-BOUNDARY-007 Boundary Crossings Are Logged

- **Requirement:** Every crossing of a trust boundary is logged, including the source
  zone, the destination zone, the data type, and the outcome.
- **Security Objective:** A boundary crossing that is suspicious can be detected.
- **Risk:** A boundary that is not logged cannot be monitored. An attacker who
  crosses a boundary leaves no trace that the crossing happened.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that boundary crossings are logged.
  2. Confirm that the log entry includes the source zone, the destination zone, the
     data type, and the outcome.
  3. Confirm that the log is forwarded to the central store.
  4. Confirm that the log is reviewed.
- **Expected Result:** Boundary crossings are logged and reviewed.
- **Evidence:** The logging configuration and the log entries.
- **Remediation:** Emit structured boundary-crossing logs at API gateways, auth
  middleware, egress proxies, and data layers capturing source zone, destination zone,
  data/event category, correlation ID, and allow/deny outcome (excluding sensitive payloads).
- **References:** OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-BOUNDARY-008 The Trust Boundary Model Is Reviewed

- **Requirement:** The trust boundary model is reviewed when the application's
  architecture changes, and the review covers the zones, the boundaries, and the
  data flows.
- **Security Objective:** The trust model stays current with the application.
- **Risk:** An application that changes without a review of its trust boundaries
  accumulates boundaries that are no longer enforced. The gap is invisible until it
  is exploited.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a review of the trust boundary model is part of the change
     process.
  2. Confirm that the review covers the zones, the boundaries, and the data flows.
  3. Confirm that the review produces a recorded outcome.
  4. Confirm that the review is performed before the change is deployed.
- **Expected Result:** The trust boundary model is reviewed on change.
- **Evidence:** The change process and the review records.
- **Remediation:** Require a trust-boundary review gate in architecture decision records
  (ADRs) and pull requests whenever new external integrations, endpoints, queues, or data
  stores are introduced, recording reviewer approval and updated diagrams.
- **References:** NIST SP 800-53 Rev. 5, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-BOUNDARY-001 | Trust Zones Are Defined and Documented | Required | NOT-TESTED | | | | |
| WEB-BOUNDARY-002 | Data Crossing a Trust Boundary Is Validated | Required | NOT-TESTED | | | | |
| WEB-BOUNDARY-003 | Untrusted Input Is Identified at the Point of Entry | Required | NOT-TESTED | | | | |
| WEB-BOUNDARY-004 | Deserialization Boundaries Are Enforced | Required | NOT-TESTED | | | | |
| WEB-BOUNDARY-005 | The API Gateway Enforces the Trust Boundary | Required | NOT-TESTED | | | | |
| WEB-BOUNDARY-006 | Cross-Zone Data Flow Is Minimised | Required | NOT-TESTED | | | | |
| WEB-BOUNDARY-007 | Boundary Crossings Are Logged | Recommended | NOT-TESTED | | | | |
| WEB-BOUNDARY-008 | The Trust Boundary Model Is Reviewed | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
