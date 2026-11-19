# CORS Security

## Metadata

- **Checklist ID:** WEB-CORS
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application, API and service that responds to
  browser-originated cross-origin requests, including single-page applications, mobile
  backends exposed to web clients, and embedded widget endpoints
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Cross-Origin Resource Sharing is the mechanism by which a browser permits a web page
hosted on one origin to read responses from another origin. Because the same-origin
policy is the foundation of browser security, any relaxation of it must be deliberate,
narrow and verifiable. CORS misconfiguration is one of the most common and
consequential defects in web applications: an origin reflected without validation, a
wildcard combined with credentials, or a null origin trusted silently can each turn an
otherwise protected API into a readable endpoint for any attacker-controlled site.

This checklist states the requirements for configuring, validating and testing CORS so
that cross-origin access is granted only to origins that are explicitly trusted and
only to the extent the application requires.

## 2. Scope

**In scope**

- Configuration of the CORS response headers on every endpoint
- Validation of the `Origin` request header against an allowlist
- Credentialed cross-origin requests and the credentials flag
- Preflight (`OPTIONS`) request handling and caching
- Wildcard origin usage and its restrictions
- Dynamic reflection of the `Origin` header
- Trusting of the `null` origin
- Testing of the CORS configuration for misconfiguration

**Out of scope**

- Transport-layer encryption and certificate handling — see
  [03 · Server & OS Security](../03-server-os-security/index.md) and
  04 · Web Application Security, TLS
- CSRF protection and origin separation for state-changing requests — see
  04 · Web Application Security, CSRF
- Authentication and session management — see
  04 · Web Application Security, Session Management
- Browser content security policy — see
  04 · Web Application Security, CSP

## 3. Applicability

Every control applies to every web-facing endpoint that emits or could emit a CORS
response header, including API gateways, reverse proxies, application servers and
static asset hosts. An endpoint that does not intend to support cross-origin access
must still be assessed, because the default configuration of many frameworks and
proxies adds permissive CORS headers automatically. Where an endpoint is internal
only and is not reachable by a browser, the control is recorded as `N/A` with a
written justification stating the network boundary that excludes browser access.

## 4. Prerequisites

- **Access required:** read access to the application and gateway configuration, the
  source code of the CORS middleware, and the deployed response headers for every
  in-scope endpoint.
- **Permissions:** the ability to issue HTTP requests with a chosen `Origin` header
  value against the in-scope endpoints, and to inspect the response headers. Active
  checks that send crafted origins require written authorisation from the system
  owner and must not extend beyond the agreed scope.
- **Preparation:** an inventory of in-scope endpoints and the origins the application
  legitimately serves, so that the allowlist can be compared against reality.
- **Authorisation:** passive inspection of configuration and responses is permitted
  at any time. Active probing with attacker-controlled `Origin` values is an active
  check and requires written authorisation and a defined scope.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-CORS-001 … WEB-CORS-009 | Passive configuration and response inspection; active probing with crafted `Origin` values requires authorisation | No — passive checks are read-only. Active probing sends requests but does not modify state |

No control restarts a service, changes a configuration value, or modifies persisted
data. Active probing must be performed only with written authorisation and within
the agreed scope.

## 5. Security Checklist

### WEB-CORS-001 CORS Is Explicitly Configured and Defaults to Deny

- **Requirement:** Every in-scope endpoint declares an explicit CORS policy, and the
  default behaviour in the absence of a match is to emit no CORS headers at all, so
  that a browser treats the response as same-origin only.
- **Security Objective:** Cross-origin access is a deliberate decision per endpoint
  rather than an inherited framework or proxy default.
- **Risk:** Frameworks and gateways commonly ship with permissive CORS defaults, such
  as reflecting any `Origin` or emitting `Access-Control-Allow-Origin: *`. An
  application that never configured CORS but inherits such a default exposes every
  endpoint to cross-origin reads without anyone having decided that was acceptable.
  The absence of an explicit policy is itself a finding.
- **Applicability:** Applies to every in-scope endpoint, including those served by
  a reverse proxy or API gateway that may add CORS headers independently of the
  application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the component responsible for CORS on each in-scope endpoint: the
     application middleware, the framework, the gateway or the reverse proxy.
  2. Confirm that a CORS configuration exists for that component and is version
     controlled, and record its location.
  3. Confirm that the configuration is an allowlist or a fixed value rather than a
     wildcard or a reflector, and that an endpoint with no matching origin emits
     no `Access-Control-Allow-Origin` header.
  4. Issue a request with an `Origin` value that is not on the allowlist and confirm
     that the response contains no CORS headers.
  5. Confirm that the configuration is applied consistently across all instances
     and environments, including staging and production.
- **Expected Result:** Every endpoint has an explicit, version-controlled CORS
  policy, and a request bearing an untrusted origin receives no CORS headers.
- **Evidence:** The CORS configuration source, a response capture for a trusted
  origin and a response capture for an untrusted origin, stored with the assessment
  record.
- **Remediation:** Replace inherited or default CORS behaviour with an explicit
  configuration in the application or gateway, and set the default to emit no CORS
  headers. Where the configuration is split between the application and a proxy,
  consolidate it in one place so that a single change cannot leave the other
  permissive. Verify the change against both a trusted and an untrusted origin.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-CHEATSHEETS, CORS — <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Origin_Resource_Sharing_Cheat_Sheet.html>

### WEB-CORS-002 Allowed Origins Are Validated Against an Explicit Allowlist

- **Requirement:** The set of origins permitted to read cross-origin responses is
  an explicit, minimal allowlist, and the `Origin` request header is matched against
  it by exact string comparison before any CORS header is emitted.
- **Security Objective:** Only origins the organisation owns and has approved can
  read cross-origin responses.
- **Risk:** An allowlist that is implicit, derived from a pattern, or matched by
  substring is effectively a denylist that an attacker can satisfy with a crafted
  origin. A pattern such as `*.example.com` also accepts `evil.example.com` if the
  attacker can register a subdomain, and a suffix match accepts
  `example.com.evil.com`.
- **Applicability:** Applies to every endpoint that supports credentialed or
  sensitive cross-origin reads. An endpoint that legitimately serves public,
  non-sensitive data to any origin is exempt from the allowlist requirement but must
  still satisfy WEB-CORS-005.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the configured allowlist and confirm that every entry names a specific
     origin including scheme and port.
  2. Confirm that the matching logic performs an exact string comparison, or a
     comparison against a compiled regular expression that is anchored at both ends
     and allows no wildcards in the host.
  3. Confirm that the allowlist is minimal: every entry has a stated business
     justification and an accountable owner.
  4. Issue requests with the following `Origin` values and confirm that none is
     accepted: `evil.example.com`, `example.com.evil.com`,
     `example.com@evil.com`, and an origin differing only in scheme or port.
  5. Confirm that the allowlist is reviewed when an application is added or removed
     and at a defined interval.
- **Expected Result:** The allowlist contains only exact, justified origins, and
  every crafted origin in step 4 is rejected.
- **Evidence:** The allowlist with justifications, the matching code, and the
  response captures for the crafted origins.
- **Remediation:** Replace pattern or substring matching with exact comparison
  against a version-controlled allowlist, and add every new origin through a change
  process that records the justification. Remove entries that are no longer in use.
  Where a subdomain must be permitted, enumerate the specific subdomains rather
  than using a wildcard.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-CHEATSHEETS — <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Origin_Resource_Sharing_Cheat_Sheet.html>

### WEB-CORS-003 Credentialed Cross-Origin Requests Are Restricted

- **Requirement:** An endpoint that returns `Access-Control-Allow-Credentials: true`
  must set `Access-Control-Allow-Origin` to a single, validated origin from the
  allowlist, and never to `*`, and the `Access-Control-Allow-Methods` and
  `Access-Control-Allow-Headers` values must be the minimal set required.
- **Security Objective:** A browser will not send cookies or credentials to an
  attacker-controlled origin, and will not accept a response that combines a wildcard
  origin with credentials.
- **Risk:** Combining `Access-Control-Allow-Credentials: true` with
  `Access-Control-Allow-Origin: *` is rejected by browsers, but combining it with
  a reflected and unvalidated origin is not: the browser sends the user's cookies
  and the attacker reads the response. This is the most common CORS
  misconfiguration that leads to account takeover.
- **Applicability:** Applies to every endpoint that emits
  `Access-Control-Allow-Credentials: true`. An endpoint that does not need
  cross-origin credentials must not emit that header.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the deployed responses and the configuration for
     `Access-Control-Allow-Credentials: true` and record every endpoint that emits
     it.
  2. For each such endpoint, confirm that `Access-Control-Allow-Origin` is a single
     origin and not `*`, and that the origin is validated against the allowlist
     before it is emitted.
  3. Confirm that `Access-Control-Allow-Methods` lists only the methods the endpoint
     requires, and that `Access-Control-Allow-Headers` lists only the headers the
     endpoint requires.
  4. Confirm that `Access-Control-Expose-Headers` does not expose headers that
     contain sensitive data.
  5. Issue a credentialed request with an untrusted `Origin` and confirm that no
     credentials-bearing CORS headers are returned.
- **Expected Result:** No endpoint combines a wildcard origin with credentials, and
  every credentials-bearing endpoint returns a validated single origin with minimal
  methods and headers.
- **Evidence:** The list of endpoints emitting the credentials header, the
  configuration, and the response captures for trusted and untrusted origins.
- **Remediation:** Remove `Access-Control-Allow-Credentials: true` from every
  endpoint that does not require cross-origin cookies, and where it is required
  ensure that the origin is validated against the allowlist before emission. Reduce
  the method and header lists to the minimum. Where credentials are not needed at
  all, prefer token-based authorisation in the `Authorization` header, which is not
  sent automatically by the browser.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-TOP10, A01 Broken Access Control —
  <https://top10.owasp.org/A01_2021-Broken_Access_Control/>

### WEB-CORS-004 Preflight Requests Are Handled and Cached Safely

- **Requirement:** Preflight (`OPTIONS`) requests are answered by the application or
  gateway with the CORS headers it legitimately returns, the preflight response
  carries a `Access-Control-Max-Age` value no greater than 600 seconds, and the
  preflight endpoint does not perform a state change or return sensitive data.
- **Security Objective:** Preflight caching does not extend the window in which a
  misconfiguration is exploitable, and the preflight response itself is not an
  attack surface.
- **Risk:** A very long `Access-Control-Max-Age` caches a permissive preflight
  response for hours or days, so a misconfiguration that is later corrected
  continues to be exploitable until the cache expires. An `OPTIONS` handler that
  performs a state change or returns data can be invoked cross-origin without a
  preflight for simple requests, bypassing the intended protection.
- **Applicability:** Applies to every endpoint that supports non-simple
  cross-origin requests, meaning requests that use methods other than GET, HEAD or
  POST, or that carry headers outside the CORS-safelisted set, or that use a
  `Content-Type` other than the three safelisted values.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the endpoints that support non-simple cross-origin requests and
     issue an `OPTIONS` request with `Access-Control-Request-Method` and
     `Access-Control-Request-Headers` set.
  2. Confirm that the response is `204 No Content` or `200 OK` and contains the
     CORS headers the endpoint legitimately returns.
  3. Record the `Access-Control-Max-Age` value and confirm it is 600 seconds or
     less.
  4. Confirm that the `OPTIONS` handler performs no state change and returns no
     response body.
  5. Confirm that the preflight response does not include
     `Access-Control-Allow-Credentials: true` unless the actual request requires
     credentials.
- **Expected Result:** Preflight responses carry no more than 600 seconds of cache
  lifetime, perform no state change, and return no body.
- **Evidence:** Captured preflight request and response for one endpoint per
  application, including headers and status code.
- **Remediation:** Set `Access-Control-Max-Age` to 600 seconds or less, or omit it
  to use the browser default. Implement the `OPTIONS` handler so that it returns
  headers only and performs no processing. Where a framework generates the
  preflight response automatically, confirm its defaults and override them if
  necessary.
- **References:** OWASP ASVS v5.0.0, V3.5.1, V3.5.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-CHEATSHEETS — <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Origin_Resource_Sharing_Cheat_Sheet.html>

### WEB-CORS-005 Wildcard Origins Are Not Used on Sensitive Endpoints

- **Requirement:** `Access-Control-Allow-Origin: *` is used only on endpoints whose
  responses contain no sensitive, user-specific or authenticated data, and every
  endpoint that returns authenticated or user-specific data sets a specific origin.
- **Security Objective:** Public data is available to any origin without exposing
  authenticated data.
- **Risk:** A wildcard origin on an authenticated endpoint allows any site to read
  the response while the browser sends the user's cookies, exposing that user's
  data to any attacker-controlled page. Even on an unauthenticated endpoint, a
  wildcard combined with a later change that adds authentication silently
  becomes a data exposure.
- **Applicability:** Applies to every in-scope endpoint. An endpoint that returns
  only public, non-personalised, non-authenticated data may use a wildcard, provided
  that WEB-CORS-003 is satisfied and no credentials are involved.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate every endpoint that emits `Access-Control-Allow-Origin: *` and
     classify the data it returns as public or sensitive.
  2. For each endpoint classified as sensitive, record it as a finding.
  3. Confirm that no endpoint returning authenticated or user-specific data uses a
     wildcard, including endpoints behind authentication that may have been
     overlooked because they are not listed in the CORS configuration.
  4. Confirm that a change process exists so that an endpoint that gains
     authentication also has its CORS policy reviewed.
- **Expected Result:** Every wildcard origin is confined to endpoints returning
  public data, and no authenticated endpoint uses a wildcard.
- **Evidence:** The endpoint inventory with data classification and the list of
  endpoints emitting a wildcard origin.
- **Remediation:** Replace the wildcard with a validated origin on every endpoint
  that returns sensitive data. Where an endpoint must serve both public and
  authenticated responses, split it into two endpoints with distinct CORS policies,
  or return no CORS headers for the authenticated case. Add a review gate so that
  any change adding authentication also reviews CORS.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-TOP10, A01 Broken Access Control —
  <https://top10.owasp.org/A01_2021-Broken_Access_Control/>

### WEB-CORS-006 Origin Validation Is Robust Against Bypass

- **Requirement:** Origin validation rejects every variant of an origin that differs
  from an allowlisted entry, including differences in scheme, port, subdomain,
  case, trailing dot, embedded userinfo, and percent-encoding.
- **Security Objective:** An attacker cannot satisfy the allowlist with a crafted
  origin string.
- **Risk:** Origin validation that compares hostnames only, that is case-insensitive
  in a way that accepts unusual casing, or that strips a trailing dot or port, can
  be bypassed. An attacker who can register `example.com.attacker.com` or who can
  influence DNS resolution can satisfy a weak validator and read authenticated
  responses.
- **Applicability:** Applies to every endpoint that validates the `Origin` header
  against an allowlist.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the validation code and confirm that it parses the `Origin` header as a
     URL rather than comparing substrings.
  2. Confirm that the comparison includes scheme, host and port, and that the
     comparison is case-sensitive on the scheme and host as the browser sends them.
  3. Issue requests with the following `Origin` values and confirm that none is
     accepted: `example.com:444`, `example.com`,
     `EXAMPLE.COM`, `example.com.`, `user@example.com`,
     `example.com%2eattacker.com`, and `attacker.com#example.com`.
  4. Confirm that an origin with no scheme or with an unexpected scheme is
     rejected.
  5. Confirm that the validation fails closed: an exception or a parse error results
     in no CORS headers rather than a permissive default.
- **Expected Result:** Every crafted origin in step 3 is rejected and a parse error
  yields no CORS headers.
- **Evidence:** The validation code and the response captures for each crafted
  origin.
- **Remediation:** Parse the `Origin` header with a URL parser and compare the
  full origin string exactly against the allowlist. Ensure that any exception
  results in denial rather than in a default. Add regression tests for each bypass
  variant so that a future change cannot reintroduce the weakness.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-CHEATSHEETS — <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Origin_Resource_Sharing_Cheat_Sheet.html>

### WEB-CORS-007 CORS Misconfiguration Is Tested

- **Requirement:** The CORS configuration is tested at least quarterly and on every
  change to it, using both trusted and untrusted origins, and the test results are
  recorded.
- **Security Objective:** A regression in the CORS configuration is detected before
  it reaches production.
- **Risk:** CORS configuration is frequently changed to unblock a client, and a
  change that is correct for one endpoint is often copied to others without review.
  Without a test, a permissive configuration can persist unnoticed until an
  attacker finds it.
- **Applicability:** Applies to every in-scope endpoint. The test is performed in a
  non-production environment that mirrors production, or against production with
  written authorisation and a scope that excludes state-changing requests.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a documented CORS test exists and that it issues requests with at
     least one trusted origin and at least one untrusted origin per endpoint.
  2. Confirm that the test verifies the presence or absence of the CORS headers and
     the value of `Access-Control-Allow-Credentials`.
  3. Confirm that the test runs in the continuous integration pipeline on every
     change to the CORS configuration, and that a failure blocks deployment.
  4. Review the test results for the most recent run and confirm that all endpoints
     passed.
  5. Confirm that the test is reviewed when a new endpoint is added.
- **Expected Result:** A documented, automated CORS test runs in CI and the most
  recent run passed for every endpoint.
- **Evidence:** The test definition, the CI run record, and the most recent result.
- **Remediation:** Add a CORS test to the CI pipeline that checks both trusted and
  untrusted origins for every endpoint, and gate deployment on its result. Where a
  full automated test is not feasible, perform a manual test on a defined cycle and
  record the result and the tester.
- **References:** OWASP ASVS v5.0.0, V3.4.2, V3.5.1 — <https://asvs.owasp.org/>;
  SRC-OWASP-TOP10, A05 Security Misconfiguration —
  <https://top10.owasp.org/A05_2021-Security_Misconfiguration/>

### WEB-CORS-008 The Null Origin Is Not Trusted

- **Requirement:** The `null` origin is not present in the allowlist and is not
  treated as a trusted origin, and a response that would otherwise be permitted is
  not permitted when the `Origin` header is `null`.
- **Security Objective:** An attacker cannot use a sandboxed iframe, a `file://`
  document or a redirected request to obtain a `null` origin and read a
  cross-origin response.
- **Risk:** The `null` origin is sent by browsers in several situations that an
  attacker can create, including sandboxed iframes, `file://` URLs and certain
  redirects. A configuration that trusts `null` allows any attacker page to embed
  the target in a sandboxed iframe and read the response.
- **Applicability:** Applies to every endpoint that validates the `Origin` header.
  An endpoint that uses a fixed allowlist and does not reflect the origin is
  unaffected but must still confirm that `null` is not in the allowlist.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the allowlist and the configuration for the string `null` and record
     every occurrence.
  2. Confirm that `null` is not an entry in the allowlist.
  3. Issue a request with `Origin: null` and confirm that no CORS headers are
     returned, including on endpoints that use a wildcard or a reflected origin.
  4. Confirm that the validation logic does not treat a missing or unparseable
     `Origin` header as `null` and then as trusted.
- **Expected Result:** No endpoint returns CORS headers for `Origin: null`.
- **Evidence:** The allowlist, the configuration search result, and the response
  capture for `Origin: null`.
- **Remediation:** Remove `null` from the allowlist if present, and ensure that the
  validation logic rejects it explicitly. Where a framework or proxy adds `null`
  automatically, override the behaviour. Add a regression test for the `null`
  origin.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-CHEATSHEETS — <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Origin_Resource_Sharing_Cheat_Sheet.html>

### WEB-CORS-009 Dynamic Origin Reflection Is Prevented

- **Requirement:** The `Access-Control-Allow-Origin` response header is never set
  to the value of the `Origin` request header unless that value has first been
  validated against the allowlist, and no code path sets it from request input
  without validation.
- **Security Objective:** An attacker cannot cause the application to emit a
  permissive CORS header by supplying an arbitrary `Origin`.
- **Risk:** Reflecting the `Origin` header verbatim is the single most common CORS
  defect and is functionally equivalent to a wildcard for an attacker who can
  choose the origin. It is often introduced to avoid maintaining an allowlist and
  is frequently combined with credentials, which results in full cross-origin
  access to authenticated data.
- **Applicability:** Applies to every in-scope endpoint and to every component that
  sets CORS headers, including application code, middleware, gateways and proxies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the source code, configuration and gateway rules for the patterns that
     set `Access-Control-Allow-Origin` from the request, such as reading the
     `Origin` header and writing it back, or using a variable that holds the
     request origin.
  2. For each occurrence, confirm that the value is validated against the
     allowlist before emission, and record the validation call.
  3. Issue requests with an attacker-controlled `Origin` such as
     `attacker.example` and confirm that the response does not echo it.
  4. Confirm that no fallback path sets the header from the request when validation
     fails or when the origin is absent.
  5. Confirm that a code review gate requires validation for any new use of
     request-derived origin values.
- **Expected Result:** No response echoes an untrusted `Origin`, and every
  reflection is preceded by validation.
- **Evidence:** The search results, the validation code, and the response captures
  for an attacker-controlled origin.
- **Remediation:** Replace reflection with validation against the allowlist, and
  where reflection is genuinely required, perform it only after the origin has
  been validated. Remove any fallback that sets the header from the request.
  Add a static analysis rule or code review check that flags new uses of
  request-derived origin values.
- **References:** OWASP ASVS v5.0.0, V3.4.2 — <https://asvs.owasp.org/>;
  SRC-OWASP-TOP10, A05 Security Misconfiguration —
  <https://top10.owasp.org/A05_2021-Security_Misconfiguration/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-CORS-001 | CORS Is Explicitly Configured and Defaults to Deny | Required | NOT-TESTED | | | | |
| WEB-CORS-002 | Allowed Origins Are Validated Against an Explicit Allowlist | Required | NOT-TESTED | | | | |
| WEB-CORS-003 | Credentialed Cross-Origin Requests Are Restricted | Required | NOT-TESTED | | | | |
| WEB-CORS-004 | Preflight Requests Are Handled and Cached Safely | Recommended | NOT-TESTED | | | | |
| WEB-CORS-005 | Wildcard Origins Are Not Used on Sensitive Endpoints | Required | NOT-TESTED | | | | |
| WEB-CORS-006 | Origin Validation Is Robust Against Bypass | Required | NOT-TESTED | | | | |
| WEB-CORS-007 | CORS Misconfiguration Is Tested | Recommended | NOT-TESTED | | | | |
| WEB-CORS-008 | The Null Origin Is Not Trusted | Required | NOT-TESTED | | | | |
| WEB-CORS-009 | Dynamic Origin Reflection Is Prevented | Required | NOT-TESTED | | | | |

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

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP ASVS v5.0.0, _Application Security Verification Standard_ —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series, _Cross-Origin Resource Sharing Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Origin_Resource_Sharing_Cheat_Sheet.html>
- OWASP Top 10 (2021), A01 Broken Access Control and A05 Security Misconfiguration —
  <https://top10.owasp.org/>

---
_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
