# Sensitive Data Exposure

## Metadata

- **Checklist ID:** WEB-SENSDATA
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application, API and service that processes,
  stores or transmits sensitive data, including personal data, credentials, payment
  data and health data
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Sensitive data exposure occurs when an application fails to protect data that is
confidential, personal or regulated, and that data becomes readable by parties who
are not authorised to see it. The defect is rarely a single missing control: it is
the accumulation of small decisions — returning more than was asked for, logging a
token, putting a session identifier in a URL, caching a response that should not
be cached — each of which is harmless on its own and each of which is sufficient
to leak the data.

This checklist states the requirements for keeping sensitive data out of responses,
URLs, logs, caches and error messages, for minimising the data the application
handles, and for protecting data at rest and in transit at the application layer.

## 2. Scope

**In scope**

- Sensitive data in HTTP responses and API payloads
- Data minimisation in responses and processing
- Handling of personally identifiable information
- Sensitive data in URLs and query strings
- Sensitive data in application and access logs
- Application-level encryption of data at rest
- Application-level protection of data in transit
- Caching of responses containing sensitive data
- Sensitive data in error messages and stack traces

**Out of scope**

- Transport-layer TLS configuration and certificate management — see
  [03 · Server & OS Security](../03-server-os-security/index.md) and
  [02 · Network Security, TLS Configuration](../02-network-security/tls-configuration.md)
- Storage-layer and database-level encryption — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)
- Identity, authentication and session management — see
  [Web Session Management](web-session-management.md) and
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Data retention and deletion policy — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)

## 3. Applicability

Every control applies to every application that processes sensitive data, which in
practice is every application that has users. An application that processes no
sensitive data at all records the controls as `N/A` with a written justification
stating the data classification that excludes it. Controls that depend on a
specific deployment model, such as a cache or a load balancer, bind only where
that component is present and are recorded as `N/A` with justification where it
is not.

## 4. Prerequisites

- **Access required:** read access to the application source, the API contract, the
  logging configuration, the cache configuration and the deployed response headers.
- **Permissions:** the ability to issue authenticated and unauthenticated requests
  against the in-scope endpoints and to inspect the responses, and read access to
  the application logs in a non-production environment.
- **Preparation:** a data classification that identifies which fields are sensitive,
  and an inventory of endpoints with the data each returns.
- **Authorisation:** passive inspection of responses, configuration and logs is
  permitted at any time. Access to production logs requires authorisation from the
  system owner and must be performed under the organisation's access process.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-SENSDATA-001 … WEB-SENSDATA-009 | Passive inspection of responses, configuration, logs and code | No |

No control sends a payload, modifies data or changes configuration. All checks are
read-only.

## 5. Security Checklist

### WEB-SENSDATA-001 Responses Contain Only the Data the Caller Needs

- **Requirement:** Every response contains only the fields the caller requires for
  the function being performed, and no endpoint returns a full record, an internal
  object or a database row when a projection or a subset suffices.
- **Security Objective:** The amount of sensitive data in transit and in the client
  is limited to what the function requires, so that a compromised client or a
  leaked response exposes less.
- **Risk:** APIs that serialise a model or a database row wholesale return every
  field, including ones the client never uses and ones that are sensitive, such
  as password hashes, internal identifiers, email addresses and administrative
  flags. A client that only needs a display name receives the entire user record,
  and a leak of that response exposes everything.
- **Applicability:** Applies to every endpoint that returns data, including those
  that return a single object, a list or a nested graph. Applies to GraphQL and
  similar query languages, where the client selects the fields.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the API contract or the serialisation code for each in-scope endpoint
     and list the fields it can return.
  2. Compare the returned fields against the function the endpoint performs and
     identify any field that is not required by that function.
  3. Issue a request as a normal user and inspect the response for fields that are
     sensitive or internal, such as password hashes, tokens, internal identifiers,
     email addresses, phone numbers, dates of birth, or administrative flags.
  4. Confirm that list endpoints return a projection rather than a full record, and
     that detail endpoints return only the fields the view requires.
  5. For GraphQL, confirm that the schema does not expose sensitive fields and that
     query depth and breadth are limited.
- **Expected Result:** No response contains a field that the function does not
  require, and no sensitive field is returned to a caller who does not need it.
- **Evidence:** The API contract, the serialisation code, and captured responses
  with sensitive fields highlighted or confirmed absent.
- **Remediation:** Replace wholesale serialisation with an explicit projection or
  a data transfer object that names only the required fields. Remove sensitive
  fields from the schema or the response model. For GraphQL, remove sensitive
  fields from the schema and enforce query complexity limits. Verify the change
  against every endpoint and against the client that consumes it.
- **References:** OWASP ASVS v5.0.0, V14.2.6 — <https://asvs.owasp.org/>;
  SRC-OWASP-TOP10, A01 Broken Access Control —
  <https://top10.owasp.org/2025/>

### WEB-SENSDATA-002 Sensitive Data Is Minimised in Processing and Storage

- **Requirement:** The application collects, processes and retains only the
  sensitive data that the function requires, and does not store sensitive data that
  is not needed, such as full payment card numbers, full national identifiers or
  passwords in recoverable form.
- **Security Objective:** The quantity of sensitive data the application holds is
  as small as the function permits, so that a breach exposes less.
- **Risk:** An application that collects more than it needs, or that retains data
  beyond the function's need, increases the impact of every other defect. A form
  that asks for a date of birth when only an age bracket is needed, or a log that
  stores a full card number when only the last four digits are needed, turns a
  routine incident into a regulated breach.
- **Applicability:** Applies to every application that collects or processes
  sensitive data. The specific fields that are sensitive are defined by the data
  classification and by the regulations that apply to the organisation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the data classification and the list of sensitive fields the
     application collects.
  2. For each sensitive field, confirm that the function cannot be performed with
     less data, and record the justification.
  3. Confirm that no sensitive field is stored in recoverable form where a
     non-recoverable form suffices, such as storing a password hash rather than
     the password, or a tokenised card reference rather than the card number.
  4. Confirm that sensitive fields that are only needed transiently are not
     persisted, and that any persisted copy is encrypted and access-controlled.
  5. Confirm that the data classification is reviewed when the function changes.
- **Expected Result:** Every sensitive field has a recorded justification, and no
  sensitive data is stored in recoverable form without justification.
- **Evidence:** The data classification, the field inventory with justifications,
  and the storage schema.
- **Remediation:** Remove the collection of any sensitive field that is not
  required, replace recoverable storage with a non-recoverable or tokenised form
  where the function permits, and encrypt and access-control any persisted
  sensitive data. Update the data classification and the privacy notice when the
  set of collected fields changes.
- **References:** OWASP ASVS v5.0.0, V14.1.1, V14.2.1 — <https://asvs.owasp.org/>;
  SRC-NIST-SP800-53, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSDATA-003 PII Is Handled According to Its Classification

- **Requirement:** Personally identifiable information is identified, classified
  and handled according to the organisation's data classification and the
  applicable regulation, including access control, masking in the user interface,
  and separation from non-personal data.
- **Security Objective:** Personal data is not exposed to parties who are not
  authorised to see it, and its handling is consistent with the regulation that
  governs it.
- **Risk:** An application that does not know which of its fields are personal
  data cannot protect them. Personal data that is mixed with non-personal data in
  the same response, log or cache is exposed whenever any part of that response,
  log or cache is exposed. Masking that is applied inconsistently leaves the data
  readable in some views and not others.
- **Applicability:** Applies to every application that processes personal data.
  Where no personal data is processed, the control is `N/A` with a written
  justification stating the data classification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the data classification and confirm that personal data fields are
     identified and assigned a protection level.
  2. Confirm that personal data is masked in the user interface unless the user
     specifically views it, and that the full value is not returned in list or
     summary views.
  3. Confirm that personal data is not mixed with non-personal data in responses,
     logs or caches that are exposed to a broader audience.
  4. Confirm that access to personal data is restricted to roles that require it,
     and that the restriction is enforced server-side.
  5. Confirm that the handling is reviewed when a regulation or the data
     classification changes.
- **Expected Result:** Personal data is identified, masked in list and summary
  views, access-controlled server-side, and separated from non-personal data.
- **Evidence:** The data classification, the access control configuration, and
  captured responses showing masking.
- **Remediation:** Add personal data fields to the data classification, implement
  server-side masking in list and summary views, enforce role-based access server-side,
  and separate personal data from non-personal data in responses and logs. Update
  the privacy notice and the data protection impact assessment when the set of
  personal data changes.
- **References:** OWASP ASVS v5.0.0, V14.1.1, V14.2.6 — <https://asvs.owasp.org/>;
  SRC-NIST-SP800-53, PT-2, PT-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSDATA-004 Sensitive Data Is Not Placed in URLs

- **Requirement:** Sensitive data, including session tokens, API keys, passwords,
  personal data and identifiers that grant access, is transmitted only in the
  HTTP message body or header fields, and never in the URL or query string.
- **Security Objective:** Sensitive data is not leaked through browser history,
  referrer headers, server access logs, proxy logs or shared links.
- **Risk:** A value in a URL is recorded by the browser, by the server's access
  log, by any proxy or load balancer in the path, and by the `Referer` header sent
  to every subsequent site. A session token in a query string is a session token
  in every one of those places, and it is shared whenever the link is shared.
- **Applicability:** Applies to every endpoint and to every redirect, link and
  form action the application generates. Applies to authentication callbacks and
  to any URL that carries an identifier that grants access.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the source code, configuration and logs for sensitive values in URLs,
     including tokens, keys, passwords, personal data and access-granting
     identifiers.
  2. Inspect the authentication and authorisation flows, including OAuth and SAML
     callbacks, for sensitive values in the query string or path.
  3. Issue requests to each in-scope endpoint and confirm that no sensitive value
     appears in the request URL.
  4. Confirm that the application does not generate links or redirects that place
     sensitive values in the URL.
  5. Review the server access logs for sensitive values and confirm their absence.
- **Expected Result:** No sensitive value appears in any URL the application
  generates or accepts, and none appears in the access logs.
- **Evidence:** The search results, captured requests and responses, and log
  excerpts.
- **Remediation:** Move sensitive values from the URL to the request body or to
  a header, and update the receiving endpoint to read them from there. For
  authentication callbacks, use the standard parameter for the token and ensure
  that the token is single-use and short-lived. Remove sensitive values from any
  generated link or redirect.
- **References:** OWASP ASVS v5.0.0, V14.2.1 — <https://asvs.owasp.org/>;
  SRC-OWASP-CHEATSHEETS, Sensitive Data Exposure —
  <https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html>

### WEB-SENSDATA-005 Sensitive Data Is Not Written to Logs

- **Requirement:** Application, access and error logs do not contain sensitive
  data such as passwords, tokens, session identifiers, personal data, payment data
  or secrets, and any field that must be logged is masked or hashed before it is
  written.
- **Security Objective:** A log file is not a secondary store of sensitive data
  that is readable by everyone who can read the log.
- **Risk:** Logging frameworks often capture the entire request, including headers
  and body, and the entire exception, including the variables in scope. A log that
  contains a password, a token or a personal data field turns every log reader,
  every log aggregator and every backup of the log into a holder of that data.
- **Applicability:** Applies to every application and to every component that
  writes logs, including proxies, gateways, middleware and error handlers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the logging configuration and the list of fields each log statement
     writes.
  2. Search the source code for log statements that write request headers, request
     bodies, query strings, cookies, session identifiers or exception variables.
  3. Review a sample of recent log entries from a non-production environment and
     search for sensitive values such as passwords, tokens, email addresses, phone
     numbers, card numbers and secrets.
  4. Confirm that a masking or redaction rule exists for each sensitive field, and
     that the rule is applied before the value is written.
  5. Confirm that the logging configuration is reviewed when a new endpoint or a
     new field is added.
- **Expected Result:** No sensitive value appears in the sampled logs, and every
  log statement that could include sensitive data applies masking or redaction.
- **Evidence:** The logging configuration, the search results, and the sampled log
  entries with sensitive values confirmed absent.
- **Remediation:** Add masking or redaction to every log statement that could
  include sensitive data, and remove statements that log the entire request or
  exception. Configure the logging framework to redact known sensitive headers
  such as `Authorization` and `Cookie` by default. Review the logs after the
  change and confirm that no sensitive value remains.
- **References:** OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>;
  SRC-NIST-SP800-53, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSDATA-006 Sensitive Data Is Protected at Rest at the Application Layer

- **Requirement:** Sensitive data is encrypted or otherwise protected at rest by
  the application, using a key that is managed separately from the data, and the
  protection is applied before the data leaves the application process.
- **Security Objective:** A compromise of the storage layer does not expose
  sensitive data in readable form.
- **Risk:** Storage-level encryption protects against physical theft of media but
  not against a compromised database account, a SQL injection or a backup that is
  restored to an untrusted host. Application-level protection ensures that the
  data is unreadable even when the storage is fully accessible.
- **Applicability:** Applies to every application that persists sensitive data.
  The specific fields and the encryption algorithm are defined by the data
  classification. An application that stores no sensitive data is `N/A` with
  justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the data classification and the list of sensitive fields that are
     persisted.
  2. For each such field, confirm that the application encrypts or protects it
     before writing it to storage, and record the algorithm and the key
     management.
  3. Confirm that the encryption key is not stored alongside the data, and that it
     is retrieved from a key management service or a hardware security module
     rather than from a configuration file.
  4. Confirm that the protection is applied in the application process and not
     delegated to the storage layer alone.
  5. Confirm that key rotation is defined and that a rotated key does not render
     existing data unreadable without a migration plan.
- **Expected Result:** Every persisted sensitive field is protected by the
  application before it is written, and the key is managed separately from the
  data.
- **Evidence:** The data classification, the storage schema, the encryption code,
  and the key management configuration.
- **Remediation:** Implement application-level encryption or protection for each
  persisted sensitive field, using a key retrieved from a key management service.
  Ensure that the key is not stored with the data and that rotation is planned.
  Where encryption is not feasible for a field, document the compensating control
  and the residual risk.
- **References:** OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>;
  SRC-NIST-SP800-53, SC-28, SC-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSDATA-007 Sensitive Data Is Protected in Transit at the Application Layer

- **Requirement:** Sensitive data is protected in transit by the application, in
  addition to transport-layer encryption, where the data crosses a trust boundary
  that transport-layer encryption alone does not cover, such as a message queue, a
  third-party service or a client-side storage.
- **Security Objective:** Sensitive data remains confidential even where the
  transport is terminated or re-encrypted by an intermediary.
- **Risk:** Transport-layer encryption protects data between two endpoints, but in
  many architectures the data is terminated and re-encrypted at a load balancer,
  an API gateway or a message broker. Where the trust boundary does not align with
  the TLS endpoints, the data is readable by the intermediary. Application-level
  protection closes that gap.
- **Applicability:** Applies to every application that sends sensitive data across
  a trust boundary that is not end-to-end covered by TLS, such as a message queue,
  a third-party API, a client-side store or a backup target. An application whose
  sensitive data never crosses such a boundary is `N/A` with justification.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Map the data flows for sensitive data and identify every point where the data
     crosses a trust boundary.
  2. For each boundary, confirm whether TLS is end-to-end between the application
     and the final consumer.
  3. Where TLS is terminated by an intermediary, confirm that the application
     applies an additional protection, such as field-level encryption or a signed
     and encrypted payload, before sending.
  4. Confirm that the protection is applied in the application process and that
     the key is managed separately.
  5. Confirm that the protection is verified on the receiving side before the data
     is used.
- **Expected Result:** Every sensitive data flow that crosses a non-end-to-end TLS
  boundary is additionally protected by the application.
- **Evidence:** The data flow map, the protection code, and the key management
  configuration.
- **Remediation:** Apply field-level encryption or signed and encrypted payloads
  to sensitive data before it crosses a boundary that TLS does not cover
  end-to-end. Verify the protection on the receiving side before use. Document
  the trust boundaries and the protection applied at each.
- **References:** OWASP ASVS v5.0.0, V12.1.1, V12.3.3 — <https://asvs.owasp.org/>;
  SRC-NIST-SP800-53, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSDATA-008 Sensitive Responses Are Not Cached

- **Requirement:** Responses containing sensitive data carry
  `Cache-Control: no-store` and are not stored by browsers, proxies, load
  balancers or application caches, and the cache is invalidated when the session
  ends.
- **Security Objective:** Sensitive data is not retained in a cache that is
  readable by a subsequent user or by an attacker who gains access to the cache.
- **Risk:** A cache that stores a response containing personal data, a token or a
  payment reference serves that response to the next user who requests the same
  URL, or retains it after the session ends. A shared cache on a proxy or load
  balancer is readable by anyone who can request the same resource.
- **Applicability:** Applies to every response that contains sensitive data,
  including authenticated pages, API responses and error responses. Applies to
  browsers, proxies, load balancers and application caches.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every endpoint that returns sensitive data.
  2. Issue an authenticated request to each and confirm that the response carries
     `Cache-Control: no-store`, and `Pragma: no-cache` where HTTP/1.0 clients
     are supported.
  3. Confirm that the response carries no permissive caching directives (`public`,
     a future `Expires`, a positive `max-age`). (An `ETag` is inert under
     `no-store`, and `Vary` — for example `Vary: Authorization` — prevents shared-cache
     mixing rather than permitting caching; neither is a finding by itself.)
  4. Confirm that the application cache, if present, does not store responses for
     sensitive endpoints, and that any stored entry is purged on session end.
  5. Confirm that the `Clear-Site-Data` header is sent on logout where the
     browser supports it.
- **Expected Result:** Every sensitive response carries `Cache-Control: no-store`
  and is not stored by any cache.
- **Evidence:** Captured responses for sensitive endpoints, the cache
  configuration, and the logout response.
- **Remediation:** Add `Cache-Control: no-store` to every response that contains
  sensitive data, and remove headers that invite caching. Configure the application
  cache to skip sensitive endpoints and to purge on session end. Send
  `Clear-Site-Data` on logout. Verify the change against every sensitive endpoint
  and against the browser's developer tools.
- **References:** OWASP ASVS v5.0.0, V14.2.2, V14.3.1, V14.3.2 —
  <https://asvs.owasp.org/>; SRC-NIST-SP800-53, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSDATA-009 Sensitive Data Is Not Disclosed in Error Messages

- **Requirement:** Error messages returned to the client contain no sensitive data,
  no internal detail and no stack trace, and the same generic message is returned
  for all failures of a given class regardless of the underlying cause.
- **Security Objective:** An attacker cannot use error responses to learn about
  the data, the schema, the configuration or the internal state of the
  application.
- **Risk:** A verbose error message reveals the database schema, the file path, the
  query that failed, the variable values in scope or the user's existence. An
  attacker who can trigger an error and read the response learns the structure of
  the application and can refine further attacks. Different messages for different
  causes also enable user enumeration.
- **Applicability:** Applies to every endpoint and to every error handler, including
  those in middleware, gateways and frameworks. Applies to production and to any
  environment reachable by an untrusted party.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the error handling configuration and confirm that a global handler
     returns a generic message for unhandled exceptions.
  2. Trigger an error on each in-scope endpoint by sending malformed input, an
     invalid identifier, a missing required field and an out-of-range value, and
     record the response.
  3. Confirm that no response contains a stack trace, a file path, a SQL query, a
     variable value, a schema name or a version number.
  4. Confirm that the same class of failure returns the same message regardless
     of the underlying cause, so that an attacker cannot distinguish cases.
  5. Confirm that the detailed error is written to the server-side log and is not
     returned to the client.
- **Expected Result:** Every error response is generic, contains no internal
  detail, and is consistent for a given class of failure.
- **Evidence:** The error handling configuration, the captured error responses,
  and the server-side log entries.
- **Remediation:** Replace verbose error responses with a generic message and an
  error reference that can be correlated with the server-side log. Ensure that
  the global exception handler catches all unhandled exceptions and that
  framework debug modes are disabled in production. Verify the change by
  triggering errors on every endpoint and confirming that no internal detail is
  returned.
- **References:** OWASP ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/>;
  SRC-OWASP-TOP10, A04 Insecure Design and A05 Security Misconfiguration —
  <https://top10.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SENSDATA-001 | Responses Contain Only the Data the Caller Needs | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-002 | Sensitive Data Is Minimised in Processing and Storage | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-003 | PII Is Handled According to Its Classification | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-004 | Sensitive Data Is Not Placed in URLs | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-005 | Sensitive Data Is Not Written to Logs | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-006 | Sensitive Data Is Protected at Rest at the Application Layer | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-007 | Sensitive Data Is Protected in Transit at the Application Layer | Recommended | NOT-TESTED | | | | |
| WEB-SENSDATA-008 | Sensitive Responses Are Not Cached | Required | NOT-TESTED | | | | |
| WEB-SENSDATA-009 | Sensitive Data Is Not Disclosed in Error Messages | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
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
- OWASP ASVS v5.0.0, _Application Security Verification Standard_ —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series, _Cryptographic Storage Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html>
- OWASP Top 10:2025, A01 Broken Access Control, A02 Security Misconfiguration,
  A04 Cryptographic Failures and A06 Insecure Design — <https://top10.owasp.org/2025/>

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
