# SSRF, Header Injection, Parameter Pollution and Path Traversal

## Metadata

- **Checklist ID:** WEB-SSRFHPP
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All web applications and services that perform outbound requests,
  process HTTP headers, parse query or body parameters, or resolve file paths from user input
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Server-side request forgery (SSRF), HTTP header injection, HTTP parameter pollution (HPP) and
path traversal are four distinct ways in which an attacker influences the structure of a request
or a file operation that the application performs on their behalf. Each turns a feature that
accepts a URL, a header value, a parameter or a path into a primitive for reading internal
resources, pivoting into internal networks, injecting commands into downstream protocols or
escaping the intended file root.

This checklist states the verifiable requirements for URL validation on outbound requests,
allowlisting of outbound destinations, DNS rebinding protection, header injection prevention,
CRLF injection prevention, HPP prevention, path traversal prevention, canonicalisation and the
testing of all of the above.

## 2. Scope

**In scope**

- Validation of URLs used in server-side outbound requests
- Allowlisting of outbound destinations (protocol, host, port, path)
- DNS rebinding protection for outbound requests
- HTTP header injection prevention (request and response)
- CRLF injection prevention in headers and in generated HTTP messages
- HTTP parameter pollution prevention in query strings and request bodies
- Path traversal prevention in file path construction
- Canonicalisation of user-supplied input before validation
- Verification and testing of all of the above

**Out of scope**

- The injection of content into SQL, OS commands, LDAP or other interpreters — see
  [04 · Web Application Security, Input Validation](web-input-validation.md)
- Cross-site scripting and output encoding — see
  [Output Encoding and XSS Prevention](web-output-encoding-xss.md)
- File upload handling and content validation — see
  [04 · Web Application Security, File Upload Security](web-file-upload-security.md)
- File download handling — see
  04 · Web Application Security, File Download Security
- API authentication and authorisation — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)

## 3. Applicability

Every control applies to every web application and service in scope. A control that the
platform satisfies by construction — for example, a framework that rejects CRLF in header
values at the API boundary — is recorded as `N/A` with the justification that the framework
provides the control by default, and the justification names the framework and version.

Controls that depend on a specific framework, language or deployment model state that
dependency in the control body. The outbound-destination controls bind only to code paths
that perform outbound requests; an application with no outbound requests records them as
`N/A` with that justification.

## 4. Prerequisites

- **Access required:** read access to the application source code, the routing and request
  handling configuration, the outbound HTTP client configuration, the DNS resolver
  configuration and the file path construction code.
- **Permissions:** administrative access to the application and its runtime for the testing
  procedures, and written authorisation for any active testing.
- **Preparation:** a list of the code paths that perform outbound requests, construct file
  paths or accept header and parameter values; an approved test window for active SSRF and
  injection testing against a non-production instance.
- **Authorisation:** passive checks (source review, configuration inspection) may run at any
  time. Active checks (sending crafted payloads, attempting SSRF, header injection or path
  traversal) require written authorisation from the system owner and a defined scope, and
  must be performed against a designated test instance unless the system owner explicitly
  authorises production testing.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-SSRFHPP-001 … WEB-SSRFHPP-009 | Source review, configuration inspection, and authorised active testing | No (passive); active testing requires authorisation and a defined scope |

No control modifies application code, server configuration or data. Active testing sends
crafted requests only; it does not alter state on the target.

## 5. Security Checklist

### WEB-SSRFHPP-001 Untrusted Input Is Canonicalised Before Validation

- **Requirement:** Untrusted input that influences a URL, a file path, a header value or a
  parameter is decoded or unescaped into its canonical form exactly once, only when data in
  that form is expected, and only before the input is processed further — never after input
  validation or sanitisation.
- **Security Objective:** Validation operates on the same representation of the input that
  the downstream interpreter uses, so that an encoded or escaped variant cannot bypass a
  check that would catch the decoded form.
- **Risk:** An attacker supplies a value that is encoded, escaped or otherwise transformed
  before it reaches the interpreter — `%2e%2e%2f`, double URL encoding, Unicode
  normalisation, overlong UTF-8. A validator that checks the raw string passes the check;
  the interpreter that decodes the string performs the traversal, the injection or the
  SSRF. The defect is the gap between the representation the validator sees and the
  representation the interpreter uses.
- **Applicability:** Applies to every code path that accepts untrusted input and uses it in
  a URL, a file path, a header value or a parameter.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every code path that accepts untrusted input and uses it in a URL, a file
     path, a header value or a parameter.
  2. For each path, trace the input from entry to use and record every transformation —
     URL decoding, HTML entity decoding, Unicode normalisation, base64 decoding, JSON
     parsing — and the order in which they occur.
  3. Confirm that decoding happens at most once, and that it happens before validation and
     sanitisation, not after.
  4. Confirm that the validation operates on the canonical form, and that the canonical
     form is the form passed to the downstream interpreter.
  5. Test with a double-encoded traversal sequence such as `%252e%252e%252f` and confirm
     that the application rejects it rather than decoding it twice.
- **Expected Result:** Every untrusted input is canonicalised once, before validation, and
  the validator and the interpreter operate on the same representation.
- **Evidence:** The source review record listing each code path, its transformation
  sequence and the test result for double-encoded input.
- **Remediation:** Move decoding to the earliest point in the request handling, before
  validation, and perform it exactly once. Where the application must accept encoded data
  in a specific form, document the expected form and reject any other form at the boundary.
  OWASP ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0,
  V1.5.3 — <https://asvs.owasp.org/>; OWASP Cheat Sheet Series, Input Validation —
  <https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html>

### WEB-SSRFHPP-002 Outbound Requests Use an Allowlist of Protocols, Hosts, Ports and Paths

- **Requirement:** Every outbound request that is constructed from untrusted input is
  validated against an allowlist of permitted protocols, hosts, ports and paths before it
  is issued, and the allowlist is the only mechanism by which an outbound destination is
  accepted.
- **Security Objective:** The application cannot be induced to make a request to an
  attacker-chosen destination, including internal hosts, loopback addresses, link-local
  addresses and cloud metadata endpoints.
- **Risk:** Without an allowlist, an attacker supplies a URL such as
  `169.254.169.254/latest/meta-data/` or `localhost:6379/` and the
  application fetches it, returning the response to the attacker. The impact ranges from
  credential theft from cloud metadata services to full control of internal services that
  trust the application's network position.
- **Applicability:** Applies to every code path that performs an outbound HTTP or HTTPS
  request using a URL or host derived from untrusted input. An application with no such
  code path records this control as `N/A` with that justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every code path that performs an outbound request using a URL or host
     derived from untrusted input.
  2. For each path, confirm that the destination is validated against an allowlist of
     permitted protocols, hosts, ports and paths before the request is issued.
  3. Confirm that the allowlist is defined in configuration or code and is not derived from
     the request itself, and that it defaults to deny.
  4. Test with the following destinations and confirm that each is rejected:
     - `127.0.0.1/`, `localhost/`, `::1/`
     - `169.254.169.254/` (cloud metadata)
     - `10.0.0.1/`, `172.16.0.1/`, `192.168.0.1/`
     - `file:///etc/passwd`, `gopher://`, `dict://`, `ftp://`
  5. Confirm that a request to a permitted destination succeeds, so that the allowlist
     does not deny legitimate traffic.
- **Expected Result:** Every outbound request is validated against an allowlist before it
  is issued, and every test destination is rejected while permitted destinations succeed.
- **Evidence:** The source review record, the allowlist configuration, and the test results
  for each destination.
- **Remediation:** Implement the allowlist at the point where the URL is resolved, before
  the request is issued. Parse the URL, extract the protocol, host, port and path, and
  compare each against the allowlist. Reject any URL that cannot be parsed. Do not rely on
  string matching or substring checks on the raw URL. OWASP ASVS v5.0.0, V1.3.6 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V5.3.2 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0,
  V5.3.2 — <https://asvs.owasp.org/>; OWASP Cheat Sheet Series, SSRF Prevention —
  <https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html>

### WEB-SSRFHPP-003 DNS Rebinding Is Prevented for Outbound Requests

- **Requirement:** The application resolves the hostname of an outbound request once,
  validates the resolved address against the allowlist, and uses the resolved address for
  the connection, so that a hostname that resolves to an internal address after the
  validation check cannot be used.
- **Security Objective:** An attacker cannot bypass the allowlist by making a hostname
  resolve to a permitted address during validation and to an internal address during the
  connection.
- **Risk:** A naive allowlist validates the hostname string but lets the HTTP client
  resolve it again at connection time. An attacker controls a DNS record with a short TTL
  that returns a permitted address for the first query and an internal address for the
  second. The validation passes; the connection goes to the internal address. This is DNS
  rebinding, and it defeats every allowlist that does not pin the resolved address.
- **Applicability:** Applies to every code path that performs an outbound request to a
  hostname resolved at runtime.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every code path that performs an outbound request to a hostname resolved at
     runtime.
  2. For each path, confirm that the hostname is resolved to an IP address before
     validation, and that the resolved address is validated against the allowlist.
  3. Confirm that the connection is made to the resolved address, not to the hostname,
     so that the resolver is not consulted a second time.
  4. Confirm that the HTTP client does not follow redirects to a different host without
     re-validating the destination against the allowlist.
  5. Where the platform supports it, confirm that the DNS resolver is configured to
     reject responses that resolve to private, loopback or link-local addresses for
     external hostnames.
- **Expected Result:** The resolved address is validated and pinned, and redirects are
  re-validated, so that DNS rebinding cannot bypass the allowlist.
- **Evidence:** The source review record and the DNS resolver configuration.
- **Remediation:** Resolve the hostname to an address, validate the address, and connect
  to the address directly with the original hostname passed as the Host header — and, for
  HTTPS, with SNI set to the original hostname and certificate name validation performed
  against that hostname (connecting to a pinned IP without SNI/certificate checks breaks
  or bypasses TLS authentication). Disable or restrict redirect following, or re-validate
  every redirect target. OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>; OWASP Cheat Sheet
  Series, SSRF Prevention —
  <https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html>

### WEB-SSRFHPP-004 HTTP Header Values Are Validated to Prevent Header Injection

- **Requirement:** Every value that is placed into an HTTP request or response header is
  validated to contain no carriage return (`\r`), line feed (`\n`) or CRLF (`\r\n`)
  sequence, and the application rejects any value that contains one.
- **Security Objective:** An attacker cannot inject additional headers, split a response
  into multiple responses, or terminate a header prematurely by supplying a value that
  contains control characters.
- **Risk:** An application that copies untrusted input into a header value allows an
  attacker to inject `\r\n` and append arbitrary headers or a second HTTP response. In a
  request, this injects headers into the outbound call. In a response, this splits the
  response and enables cache poisoning, session fixation and cross-site scripting through
  injected headers such as `Set-Cookie` or `Location`.
- **Applicability:** Applies to every code path that sets an HTTP header value from
  untrusted input, including application code, framework code and reverse proxies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every code path that sets an HTTP header value from untrusted input.
  2. For each path, confirm that the value is validated to contain no `\r`, `\n` or
     `\r\n` sequence before it is placed in the header.
  3. Test with the value `test\r\nX-Injected: true` and confirm that the application
     rejects it or strips the control characters, and that no `X-Injected` header appears
     in the resulting request or response.
  4. Where the application is behind a reverse proxy, confirm that the proxy also rejects
     CRLF in header values and that the application does not rely solely on the proxy for
     this control.
  5. Confirm that the framework or HTTP library in use rejects CRLF in header values by
     default, and that the application does not bypass this by constructing raw HTTP.
- **Expected Result:** Every header value is validated for CRLF, and no injected header
  appears in any test.
- **Evidence:** The source review record and the test results for CRLF injection.
- **Remediation:** Validate header values at the boundary where they are set, rejecting
  any value that contains `\r`, `\n` or `\r\n`. Use the framework's header-setting API
  rather than string concatenation, and confirm that the framework rejects control
  characters by default. OWASP ASVS v5.0.0, V4.2.3 — <https://asvs.owasp.org/>; OWASP
  ASVS v5.0.0, V4.2.4 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V4.2.3 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0,
  V4.2.4 — <https://asvs.owasp.org/>; OWASP Cheat Sheet Series, HTTP Headers —
  <https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html>

### WEB-SSRFHPP-005 CRLF Injection in HTTP Messages Is Prevented

- **Requirement:** The application and its intermediaries accept and generate HTTP messages
  whose header fields and values contain no CR, LF or CRLF sequence, and the framing of
  every generated message is consistent with its Content-Length.
- **Security Objective:** HTTP request smuggling, response splitting and header injection
  through malformed message framing are not possible.
- **Risk:** Inconsistent framing — a Content-Length that disagrees with the body, or a
  Transfer-Encoding header on an HTTP/2 connection — allows an attacker to desynchronise
  the front-end and back-end parsers. The attacker smuggles a second request inside the
  body of the first, bypassing access controls and poisoning caches. CRLF in header values
  on HTTP/2 or HTTP/3 connections enables the same injection through a different path.
- **Applicability:** Applies to every component that generates or parses HTTP messages:
  the application, its reverse proxy, its load balancer and its application server.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that every component in the request path uses the framing mechanism
     appropriate to its HTTP version: Content-Length or Transfer-Encoding for HTTP/1.x,
     DATA frames for HTTP/2 and HTTP/3.
  2. Confirm that when Transfer-Encoding is present on an HTTP/1.x message,
     Content-Length is ignored, per RFC 9112.
  3. Confirm that HTTP/2 and HTTP/3 messages reject header fields and values containing
     CR, LF or CRLF.
  4. Confirm that the Content-Length of every generated message matches the actual body
     length.
  5. Test for request smuggling using the standard CL.TE and TE.CL probe sequences against
     the application and its intermediaries, and confirm that every probe is rejected or
     does not produce a desynchronisation.
- **Expected Result:** Framing is consistent across all components, CRLF is rejected in
  HTTP/2 and HTTP/3 headers, and no smuggling probe succeeds.
- **Evidence:** The configuration of each component in the request path and the test
  results for the smuggling probes.
- **Remediation:** Configure the reverse proxy and application server to reject malformed
  framing, disable HTTP/1.x request smuggling by normalising requests at the edge, and
  ensure the application uses the framework's HTTP API rather than raw socket writes.
  OWASP ASVS v5.0.0, V4.2.1 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V4.2.2 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V4.2.3 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V4.2.4 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V4.2.1 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0,
  V4.2.2 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V4.2.3 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V4.2.4 — <https://asvs.owasp.org/>;
  PortSwigger, HTTP Request Smuggling —
  <https://top10.owasp.org/>

### WEB-SSRFHPP-006 HTTP Parameter Pollution Is Prevented

- **Requirement:** When the same parameter name appears more than once in a query string or
  request body, the application either rejects the request or resolves the duplicate
  deterministically according to a documented rule, and the resolved value is the one the
  application uses for every downstream decision.
- **Security Objective:** An attacker cannot cause different components of the application
  to see different values for the same parameter, and cannot use a duplicate parameter to
  bypass a validation that checks only the first value.
- **Risk:** Different frameworks resolve duplicate parameters differently — first wins,
  last wins, or all values are concatenated into an array. An attacker supplies
  `?id=1&id=2` where the validation checks the first value (`1`) and the business logic
  uses the last (`2`). The validation passes; the logic operates on the attacker's value.
  The same applies to body parameters in `application/x-www-form-urlencoded` payloads.
- **Applicability:** Applies to every code path that reads parameters from query strings
  or request bodies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every code path that reads parameters from query strings or request bodies.
  2. For each path, confirm that duplicate parameter names are either rejected or resolved
     according to a documented rule, and that the resolved value is used consistently.
  3. Test with a duplicate parameter such as `?id=1&id=2` and confirm that the
     application rejects the request or uses a single, documented value, and that the
     value used by validation matches the value used by business logic.
  4. Test with a duplicate parameter in a POST body with
     `Content-Type: application/x-www-form-urlencoded` and confirm the same behaviour.
  5. Confirm that any reverse proxy or WAF in the path resolves duplicate parameters the
     same way as the application, or that it normalises them before forwarding.
- **Expected Result:** Duplicate parameters are rejected or resolved deterministically, and
  the same value is used for validation and for business logic.
- **Evidence:** The source review record and the test results for duplicate parameters.
- **Remediation:** Resolve parameters explicitly and reject duplicates at the boundary, or
  document the resolution rule and apply it consistently. Ensure that validation and
  business logic read from the same resolved value. OWASP ASVS v5.0.0, V1.1.1 —
  <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/>; OWASP Cheat Sheet
  Series, Input Validation —
  <https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html>

### WEB-SSRFHPP-007 Path Traversal Is Prevented in File Path Construction

- **Requirement:** Every file path constructed from untrusted input is resolved to an
  absolute path and confirmed to lie within the intended base directory before any file
  operation is performed, and the application rejects any input that resolves outside the
  base directory.
- **Security Objective:** An attacker cannot read, write or delete a file outside the
  directory the application intends to operate in.
- **Risk:** An application that concatenates untrusted input onto a base path allows an
  attacker to supply `../../etc/passwd` and escape the base directory. The impact ranges
  from reading arbitrary files to writing executable code into a web root. Variants include
  encoded sequences (`%2e%2e%2f`), backslashes on Windows, null bytes, and overlong
  sequences, all of which must be caught by canonicalisation before the boundary check.
- **Applicability:** Applies to every code path that constructs a file path from
  untrusted input.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every code path that constructs a file path from untrusted input.
  2. For each path, confirm that the input is canonicalised before the boundary check,
     and that the resolved absolute path is confirmed to lie within the intended base
     directory.
  3. Test with the following sequences and confirm that each is rejected:
     - `../../../etc/passwd` and `..\..\..\windows\win.ini`
     - `%2e%2e%2f%2e%2e%2fetc%2fpasswd`
     - `....//....//etc/passwd`
     - An absolute path such as `/etc/passwd` or `C:\windows\win.ini`
  4. Confirm that a legitimate file within the base directory is still accessible, so
     that the check does not deny valid requests.
  5. Confirm that the check is performed on the canonical form, after all decoding, and
     that it uses a path-resolution function rather than string comparison.
- **Expected Result:** Every traversal sequence is rejected and legitimate files remain
  accessible.
- **Evidence:** The source review record and the test results for each traversal sequence.
- **Remediation:** Resolve the input to an absolute path using the platform's path
  resolution function, confirm that the resolved path starts with the base directory, and
  reject any input that does not. Perform the check after canonicalisation. OWASP ASVS
  v5.0.0, V5.3.2 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V5.3.2 — <https://asvs.owasp.org/>; OWASP ASVS v5.0.0,
  V1.1.1 — <https://asvs.owasp.org/>; OWASP Cheat Sheet Series, Path Traversal —
  <https://cheatsheetseries.owasp.org/cheatsheets/Path_Traversal_Prevention_Cheat_Sheet.html>

### WEB-SSRFHPP-008 Outbound Request and Injection Controls Are Tested

- **Requirement:** The application's outbound request validation, header injection
  prevention, HPP prevention and path traversal prevention are exercised by automated
  tests that include both permitted and malicious inputs, and the tests run in the
  continuous integration pipeline.
- **Security Objective:** A regression that weakens any of these controls is detected
  before it reaches production.
- **Risk:** A control that is implemented but not tested is a control that can be removed
  by a refactor without anyone noticing. The absence of tests is the most common reason
  that a previously fixed SSRF, injection or traversal vulnerability returns.
- **Applicability:** Applies to every application in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the test suite for the application and confirm that it includes tests for
     outbound request validation, header injection, HPP and path traversal.
  2. Confirm that each test includes both permitted inputs (expected to succeed) and
     malicious inputs (expected to be rejected).
  3. Confirm that the tests run in the continuous integration pipeline and that a failure
     blocks the build.
  4. Confirm that the test coverage includes the specific variants listed in the
     verification procedures of the preceding controls: internal addresses, CRLF
     sequences, duplicate parameters and traversal sequences.
- **Expected Result:** Automated tests cover all four control areas with both permitted
  and malicious inputs, and they run in CI.
- **Evidence:** The test suite, the CI configuration, and a sample test run showing all
  tests passing.
- **Remediation:** Add tests for each control area, covering both permitted and malicious
  inputs, and add them to the CI pipeline. Where a test cannot be automated, document
  the manual test procedure and its frequency. OWASP ASVS v5.0.0, V1.3.6 —
  <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>; OWASP WSTG v4.2,
  WSTG-INPV-19 — <https://wstg.owasp.org/>

### WEB-SSRFHPP-009 SSRF and Injection Vulnerabilities Are Searched For

- **Requirement:** The application is tested for SSRF, header injection, HPP and path
  traversal using both automated scanning and manual testing, with the results recorded
  and remediated, and the testing is repeated on a defined cycle.
- **Security Objective:** Vulnerabilities that the automated controls miss are found
  before an attacker finds them.
- **Risk:** Automated controls catch the known patterns, but novel variants — a
  redirect that bypasses the allowlist, a parser inconsistency that defeats
  canonicalisation, a header injection through a less obvious code path — require
  human testing to find. An application that is never tested for these vulnerabilities
  is an application that contains them.
- **Applicability:** Applies to every application in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the application has been tested for SSRF, header injection, HPP and
     path traversal within the defined testing cycle.
  2. Confirm that the testing included both automated scanning (DAST or SAST) and manual
     testing, and that the manual testing covered the code paths identified in the
     preceding controls.
  3. Review the test results and confirm that every finding was either remediated or
     recorded as an accepted risk with a justification and a review date.
  4. Confirm that the testing is scheduled to repeat and that the schedule is recorded.
- **Expected Result:** Testing for all four vulnerability classes has been performed, all
  findings are remediated or accepted with justification, and the next test is scheduled.
- **Evidence:** The test report, the remediation record, and the testing schedule.
- **Remediation:** Commission the testing, remediate every finding, and schedule the
  next round. Where a finding cannot be remediated immediately, record the residual risk
  and a review date. OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>
- **References:** OWASP ASVS v5.0.0, V1.3.6 — <https://asvs.owasp.org/>; OWASP WSTG v4.2,
  WSTG-INPV-19 — <https://wstg.owasp.org/>; OWASP Top 10
  2025, A01 Broken Access Control — <https://top10.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SSRFHPP-001 | Untrusted Input Is Canonicalised Before Validation | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-002 | Outbound Requests Use an Allowlist of Protocols, Hosts, Ports and Paths | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-003 | DNS Rebinding Is Prevented for Outbound Requests | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-004 | HTTP Header Values Are Validated to Prevent Header Injection | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-005 | CRLF Injection in HTTP Messages Is Prevented | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-006 | HTTP Parameter Pollution Is Prevented | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-007 | Path Traversal Is Prevented in File Path Construction | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-008 | Outbound Request and Injection Controls Are Tested | Required | NOT-TESTED | | | | |
| WEB-SSRFHPP-009 | SSRF and Injection Vulnerabilities Are Searched For | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2025) —
  <https://asvs.owasp.org/> — OWASP
- OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/> — OWASP
- OWASP Top 10 2025 — <https://top10.owasp.org/> — OWASP
- OWASP Web Security Testing Guide v4.2 —
  <https://wstg.owasp.org/> — OWASP
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- PortSwigger, _HTTP Request Smuggling_ —
  <https://top10.owasp.org/> — PortSwigger

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
