# Error Handling

## Metadata

- **Checklist ID:** WEB-ERRLOG
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Web applications and APIs that render responses to untrusted clients
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

An unhandled exception is not only an availability problem; it is an information
disclosure and, frequently, a control bypass. When a request fails and the
application responds with a stack trace, a query, a file path or a secret, the
attacker learns the internals of the system for free. When a request fails and
the application continues processing as though it had succeeded, the attacker
gets the transaction anyway. This checklist states the requirements that every
application must satisfy for error handling: a single global handler that catches
what nothing else catches, exceptions managed so that the application fails
securely, no internal detail in the response, no stack trace, no sensitive data
in logs, customised error pages, debug mode absent from production, fail-secure
defaults, and every error recorded. The requirements are drawn from OWASP ASVS
V16 Security Logging and Error Handling, with OWASP Top 10:2025 categories A09
and A10 providing the risk framing.

## 2. Scope

**In scope**

- The global exception handler and the per-request error handling path
- The shape of every error response returned to a client
- The content of the application's logs as it relates to errors
- The production configuration of debug and diagnostic features
- The default behaviour of the application when a component fails

**Out of scope**

- Security event logging of authentication, authorisation and audit events — see
  [Security Event Logging](web-security-event-logging.md)
- Input validation and output encoding — see Input Validation and Output Encoding
- Transport and TLS configuration — see Secure Communication
- Configuration management of the deployment — see Web Application Configuration

## 3. Applicability

Every control applies to every web application and API in the environment. A
component that cannot satisfy a control (for example, a third-party framework
that cannot be made to suppress its default error page) records it as not
applicable with a written justification, and the residual risk is recorded. The
application's framework and language determine how each control is implemented,
but not whether it applies.

## 4. Prerequisites

- **Access required:** the application source, the production configuration, the
  reverse proxy configuration, and the application's logs.
- **Permissions:** authenticated access sufficient to exercise the application,
  read access to the logs, and read access to the configuration.
- **Preparation:** record the framework and version, the production hostname, the
  log destination, and the current error response for a deliberately failing
  request.
- **Authorisation:** verification procedures that send crafted requests to an
  endpoint are active checks. They require written authorisation for the
  environment under test and a defined test account. The cleanup step removes
  any data created during the test.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-ERRLOG-001 … WEB-ERRLOG-009 | Passive configuration and record review, plus active requests against a test account | No — requests are confined to a test account and create no persistent state |

No control in this checklist modifies production data. Active requests are
performed against a test account only.

## 5. Security Checklist

### WEB-ERRLOG-001 A Global Error Handler Catches All Unhandled Exceptions

- **Requirement:** The application defines a single last-resort error handler that
  catches every exception not handled by a more specific handler, so that no
  exception propagates uncaught to the runtime or the web server.
- **Security Objective:** No request can reach the runtime's default error
  behaviour, which would otherwise expose internal detail and terminate the
  process.
- **Risk:** An exception that escapes the application lands on the runtime's
  default handler, which prints a stack trace, a query or a file path to the
  client and may terminate the process. The attacker who supplies an input that
  triggers an unhandled exception learns the internals of the system and, in
  some runtimes, gains a denial of service. The absence of a global handler
  means every code path is a potential disclosure.
- **Applicability:** Applies to every application. The mechanism is
  framework-specific (middleware, filter, interceptor, exception handler) but
  the requirement is not.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the application source for a global exception handler registered at
     the outermost layer of the request pipeline.
  2. Confirm that the handler is registered for every route and every HTTP
     method, not only for a subset.
  3. Trigger an unhandled exception by submitting an input that the application
     cannot process (for example, a malformed body or an out-of-range
     identifier) and confirm that the response is the handler's generic page
     rather than the runtime's default.
  4. Inspect the logs to confirm that the exception was recorded with its full
     detail.
  5. Confirm that the handler cannot be bypassed by a request that targets a
     static file or a non-existent route.
- **Expected Result:** Every unhandled exception is caught by the global handler,
  and the client receives the generic error page.
- **Evidence:** The handler registration excerpt, the response to the crafted
  request, and the log entry.
- **Remediation:** Register a global exception handler at the outermost layer of
  the request pipeline, covering every route and method. Ensure it delegates to
  a logging call before rendering the generic response. Confirm that the
  handler is not shadowed by a more specific handler that does not log.
- **References:** OWASP ASVS v5.0.0, V16.5.4 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SI-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ERRLOG-002 Exceptions Are Managed So the Application Fails Securely

- **Requirement:** When an external resource the application depends on (a
  database, a cache, a downstream service, a file system) becomes unavailable,
  the application continues to operate securely or fails gracefully, using
  patterns such as circuit breakers, retries with backoff, and graceful
  degradation, and never processes a transaction despite an error in its
  validation or authorisation logic.
- **Security Objective:** A failure in a dependency does not become a control
  bypass or a data integrity failure.
- **Risk:** An application that assumes its dependencies are always available
  fails open when they are not: a validation service that times out is treated
  as success, a cache miss is treated as authorised, and a database error is
  treated as a completed write. The attacker who can make a dependency slow or
  unavailable triggers the fail-open path and gets the transaction or the
  access. The absence of a fail-secure default means every dependency is a
  control that can be switched off.
- **Applicability:** Applies to every application that depends on an external
  resource.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the external resources the application depends on.
  2. For each resource, confirm that the application has a defined behaviour
     when the resource is unavailable, and that the behaviour is fail-secure.
  3. Inspect the code for circuit breaker, retry and timeout configuration on
     each dependency call.
  4. Where safe to do so in a test environment, make a dependency unavailable
     and confirm that the application returns an error rather than a success.
  5. Confirm that an exception in validation or authorisation logic does not
     allow the request to proceed.
- **Expected Result:** Every dependency failure results in a secure failure or a
  graceful degradation, and no transaction is processed on a validation error.
- **Evidence:** The dependency configuration excerpt, the test result, and the
  code excerpt showing the fail-secure path.
- **Remediation:** Add timeouts, retries with backoff and circuit breakers to
  each dependency call, and ensure that a failure results in an error response
  rather than a success. Review every validation and authorisation path to
  confirm that an exception aborts the request. Do not catch an exception and
  continue.
- **References:** OWASP ASVS v5.0.0, V16.5.2 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V16.5.3 —
  <https://asvs.owasp.org/>

### WEB-ERRLOG-003 Error Responses Disclose No Internal System Data

- **Requirement:** When an unexpected or security-sensitive error occurs, the
  application returns a generic message to the client and discloses no
  sensitive internal system data, such as stack traces, queries, secret keys,
  tokens, file paths, or configuration values.
- **Security Objective:** An attacker who triggers an error learns nothing about
  the system's internals.
- **Risk:** A detailed error response is a free reconnaissance report: the
  stack trace names the framework, the query reveals the schema, the file path
  reveals the directory layout, and the secret key reveals the credential. Each
  piece is useful on its own and devastating in combination. The attacker who
  can trigger an error on demand collects all of them without authentication.
- **Applicability:** Applies to every response, including error responses,
  redirect responses and responses to malformed requests.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a request that triggers an application error (a malformed body,
     an out-of-range identifier, a type mismatch) and capture the response.
  2. Inspect the response body and headers for stack traces, SQL queries, file
     paths, secret keys, tokens, or configuration values.
  3. Submit a request that triggers a database error and confirm that the
     response is generic.
  4. Submit a request that triggers an authorisation failure and confirm that
     the response does not reveal whether the resource exists.
  5. Confirm that the generic message is the same for every class of error, so
     that the response does not itself disclose the error class.
- **Expected Result:** Every error response is generic and contains no internal
  system data.
- **Evidence:** The captured responses for the crafted requests.
- **Remediation:** Configure the framework to render a generic error response
  for every exception class, and ensure that no exception's detail reaches the
  response. Review the response templates and the error middleware. Remove any
  debug output from the response path.
- **References:** OWASP ASVS v5.0.0, V16.5.1 —
  <https://asvs.owasp.org/>; OWASP Top 10:2025, A10 —
  <https://top10.owasp.org/>

### WEB-ERRLOG-004 Stack Traces Are Suppressed in All Responses

- **Requirement:** No response returned to a client contains a stack trace, a
  source file name and line number, or a runtime diagnostic, in any
  environment reachable by an untrusted client.
- **Security Objective:** The runtime's diagnostic output never reaches a
  client.
- **Risk:** A stack trace is the single most common information disclosure in
  web applications, and it is also the most useful to an attacker: it names
  the framework and version, the application's file layout, the libraries in
  use and the exact line that failed. It is produced by default by almost
  every runtime and must be suppressed deliberately.
- **Applicability:** Applies to every environment reachable by an untrusted
  client, including staging and preview environments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a request that triggers an unhandled exception and capture the
     full response, including headers.
  2. Search the response for the words "at ", "Traceback", "Exception", "Caused
     by", file extensions and line numbers.
  3. Repeat for a request that triggers a 404, a 405 and a 500.
  4. Inspect the reverse proxy and application server configuration for any
     setting that would inject a server signature or a debug header into the
     response.
  5. Confirm that the suppression holds for every content type the application
     returns (HTML, JSON, XML).
- **Expected Result:** No response contains a stack trace or a runtime
  diagnostic.
- **Evidence:** The captured responses and the configuration excerpt.
- **Remediation:** Disable the runtime's debug and developer exception pages,
  set the application to production mode, and configure the reverse proxy to
  strip server signatures and diagnostic headers. Verify against every content
  type.
- **References:** OWASP ASVS v5.0.0, V16.5.1 —
  <https://asvs.owasp.org/>; OWASP Cheat Sheet Series, _Error Handling Cheat
  Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html>

### WEB-ERRLOG-005 Sensitive Data Is Not Written to Logs

- **Requirement:** The application enforces, for each category of data it
  handles, whether that data may be logged: credentials, payment details and
  other prohibited data are never logged; data such as session tokens is
  logged only in hashed or masked form; and the application logs only to the
  destinations documented in the log inventory.
- **Security Objective:** The logs do not become a store of secrets.
- **Risk:** Logs are read by more people and systems than the application
  itself, and they are retained for longer. A password or a payment card
  number written to a log is available to every operator with log access and
  survives in backups. The attacker who compromises the log store gets the
  secrets without compromising the application. The absence of a data
  classification for logging means every field is logged by default.
- **Applicability:** Applies to every application that writes logs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the log inventory and the data classification that applies to
     logging.
  2. Search the logs for credentials, payment details, session tokens, and
     personal data, using a sample of recent entries.
  3. Submit a request containing a known secret value in a parameter and
     confirm that the value does not appear in the logs in plaintext.
  4. Confirm that session tokens, where logged, appear only in hashed or
     masked form.
  5. Confirm that logs are written only to the destinations documented in the
     inventory.
- **Expected Result:** No prohibited data appears in the logs, and tokens
  appear only in hashed or masked form.
- **Evidence:** The log inventory, the data classification, and the log search
  result.
- **Remediation:** Define a data classification for logging and apply it to
  every log statement. Remove or mask prohibited fields. Hash or mask tokens
  before logging. Restrict log destinations to those in the inventory. Review
  the logging code for fields added since the last review.
- **References:** OWASP ASVS v5.0.0, V16.2.5 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V16.2.3 —
  <https://asvs.owasp.org/>

### WEB-ERRLOG-006 Error Pages Are Customised and Contain No Default Content

- **Requirement:** The application serves custom error pages for every error
  status it can return, and the pages contain no framework, server or
  technology identifier, no version number, and no diagnostic detail.
- **Security Objective:** An error response reveals nothing about the
  technology stack.
- **Risk:** A default error page names the framework, the server and often the
  version, which is the first input to a targeted exploit. A page that says
  "Apache Tomcat/9.0.31" or "Express" tells the attacker which known
  vulnerabilities to try. The default page is also a sign that the application
  was deployed without being hardened.
- **Applicability:** Applies to every application, including the reverse proxy
  and the application server in front of it.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Request a non-existent path and confirm that the 404 response is the
     application's custom page.
  2. Trigger a 500 and confirm that the response is the custom error page.
  3. Inspect the response headers for a server signature and confirm it is
     absent or generic.
  4. Inspect the response body for framework names, version numbers, or
     diagnostic text.
  5. Confirm that the custom pages are served for every content type the
     application returns.
- **Expected Result:** Every error status returns a custom page with no
  technology identifier or diagnostic detail.
- **Evidence:** The captured responses for the 404 and 500 cases.
- **Remediation:** Configure custom error pages for every status code the
  application can return, in both the application and the reverse proxy. Strip
  server signatures from the response headers. Review the pages for any
  technology identifier.
- **References:** OWASP ASVS v5.0.0, V16.5.1 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SI-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ERRLOG-007 Debug Mode Is Disabled in Production

- **Requirement:** Debug mode, developer mode, verbose logging and any
  diagnostic endpoint are disabled in every environment reachable by an
  untrusted client, and the production configuration is verified to differ
  from the development configuration.
- **Security Objective:** The production build exposes no diagnostic surface.
- **Risk:** Debug mode changes the behaviour of the application in ways that
  are useful to an attacker: it enables verbose errors, interactive consoles,
  source maps, diagnostic endpoints and sometimes authentication bypasses.
  A framework's debug mode is often left enabled because the production
  deployment reused the development configuration. The attacker who finds a
  debug endpoint has a shell.
- **Applicability:** Applies to every environment reachable by an untrusted
  client.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the production configuration for a debug or developer flag and
     confirm it is disabled.
  2. Request common diagnostic paths (for example, `/debug`, `/console`,
     `/actuator`, `/_profiler`) and confirm that none is reachable.
  3. Inspect the response for source maps and confirm that none is served.
  4. Confirm that the production configuration is distinct from the
     development configuration and is not derived from it by default.
  5. Review the deployment pipeline to confirm that debug mode is not enabled
     by an environment variable that defaults to on.
- **Expected Result:** Debug mode is disabled, no diagnostic endpoint is
  reachable, and no source map is served.
- **Evidence:** The configuration excerpt and the request results.
- **Remediation:** Disable debug mode in the production configuration, remove
  or protect diagnostic endpoints, and serve source maps only from a private
  build artefact store. Make the production configuration explicit rather than
  derived from the development one.
- **References:** OWASP ASVS v5.0.0, V13.1.1 —
  <https://asvs.owasp.org/>; OWASP Top 10:2025, A02 —
  <https://top10.owasp.org/>

### WEB-ERRLOG-008 The Application Fails Secure (Fail-Closed) by Default

- **Requirement:** When the application cannot determine whether an operation
  is permitted, or cannot complete a security-relevant check, it denies the
  operation rather than allowing it, and no code path exists that proceeds on
  an unchecked or unvalidated value.
- **Security Objective:** An indeterminate security decision is a denial.
- **Risk:** A fail-open default turns every error into an authorisation. A
  missing permission check that throws is treated as allowed, a validation
  that cannot run is treated as passed, and a signature that cannot be
  verified is treated as valid. The attacker who can make a check fail gets
  the access. The absence of an explicit fail-closed default means the
  default is fail-open.
- **Applicability:** Applies to every security-relevant decision in the
  application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the security-relevant decisions in the application:
     authentication, authorisation, input validation, signature
     verification, rate limiting.
  2. For each, confirm that an exception or an indeterminate result denies
     the operation.
  3. Inspect the code for catch blocks that log and continue, or that
     return a default value on failure.
  4. Confirm that no default value used in a security check is a permissive
     one.
  5. Review the error handling for any path that proceeds after a failed
     check.
- **Expected Result:** Every security-relevant decision fails closed, and no
  path proceeds on an unchecked value.
- **Evidence:** The code excerpts for the security-relevant decisions.
- **Remediation:** Replace every fail-open path with a fail-closed one, and
  ensure that an exception in a security check aborts the request. Remove
  default values that are permissive. Review the code for catch-and-continue
  patterns.
- **References:** OWASP ASVS v5.0.0, V16.5.3 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SI-10 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ERRLOG-009 Unexpected Errors and Security Control Failures Are Logged

- **Requirement:** The application logs every unexpected error and every
  security control failure, including backend TLS failures and failures of
  input validation, business logic and anti-automation controls, with enough
  metadata to investigate the timeline of the event.
- **Security Objective:** An error or a control failure leaves an evidence
  trail that can be correlated and investigated.
- **Risk:** An error that is not logged is an error that did not happen, as
  far as the defender is concerned. The attacker who probes the application
  and triggers errors learns the error handling behaviour without leaving a
  trace, and the defender never sees the pattern. A security control that
  fails silently is a control that has been removed.
- **Applicability:** Applies to every application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a request that triggers an unexpected error and confirm that a
     log entry is written.
  2. Confirm that the log entry includes the time, the location, the
     identity (where known), and the nature of the error.
  3. Trigger a security control failure (for example, an input validation
     failure on a known-bad value) and confirm that it is logged.
  4. Confirm that backend TLS failures and downstream service failures are
     logged.
  5. Confirm that the log format is consistent with the common format used
     by the log processor.
- **Expected Result:** Every unexpected error and security control failure
  produces a log entry with the required metadata.
- **Evidence:** The log entries for the crafted requests.
- **Remediation:** Add logging to every error path and every security control
  failure, using the common log format. Include the time, the location, the
  identity and the nature of the event. Confirm that the logging cannot be
  bypassed by a code path that handles the error without logging.
- **References:** OWASP ASVS v5.0.0, V16.3.3 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V16.3.4 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V16.2.1 —
  <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-ERRLOG-001 | A Global Error Handler Catches All Unhandled Exceptions | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-002 | Exceptions Are Managed So the Application Fails Securely | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-003 | Error Responses Disclose No Internal System Data | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-004 | Stack Traces Are Suppressed in All Responses | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-005 | Sensitive Data Is Not Written to Logs | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-006 | Error Pages Are Customised and Contain No Default Content | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-007 | Debug Mode Is Disabled in Production | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-008 | The Application Fails Secure (Fail-Closed) by Default | Required | NOT-TESTED | | | | |
| WEB-ERRLOG-009 | Unexpected Errors and Security Control Failures Are Logged | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2024) —
  <https://asvs.owasp.org/> — OWASP Foundation
- OWASP Top 10:2025 — <https://top10.owasp.org/> — OWASP Foundation
- OWASP Cheat Sheet Series, _Error Handling Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html> — OWASP Foundation
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
