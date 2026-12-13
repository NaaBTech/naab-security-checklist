# Sensitive Data Protection Checklist

## Metadata

- **Checklist ID:** DPB-SENSITIVE
- **Domain:** 11 · Data Protection & Privacy
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-13
- **Last Reviewed:** 2026-12-13
- **Review Frequency:** Annual
- **Applicable Environments:** Web applications, APIs, microservices, mobile backends, caches, CDNs,
  and file-processing pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Sensitive application data—credentials, session tokens, payment instruments, national identifiers,
and confidential business records—is routinely exposed not through cryptanalysis, but through
everyday handling mistakes: placing secrets in URL query parameters, caching authenticated responses
on shared proxies, leaking telemetry to third-party scripts, retaining sensitive EXIF/document
metadata in user uploads, or writing unredacted payloads into error logs.

This checklist specifies technical requirements for protecting sensitive data across request/response
paths, caches, client storage, third-party integrations, file metadata, and logging streams, aligned
with OWASP ASVS v5.0.0 (`V14.1.2`, `V14.2`, `V14.3`), NIST SP 800-122, and NIST SP 800-53 Rev. 5.

## 2. Scope

**In scope**

- Mapping classified protection levels to documented technical safeguard baselines (`DPB-SENSITIVE-001`)
- Prohibition of sensitive data in URLs, query strings, and `Referer` leaks (`DPB-SENSITIVE-002`)
- Server-side, CDN, and reverse-proxy cache exclusion for sensitive responses (`DPB-SENSITIVE-003`)
- Client-side anti-caching headers, browser storage limits, and logout cleanup (`DPB-SENSITIVE-004`)
- Exclusion of sensitive data from third-party analytics and tracking scripts (`DPB-SENSITIVE-005`)
- Stripping sensitive metadata from user-submitted files (`DPB-SENSITIVE-006`)
- Sensitive data redaction and access isolation in application logs and error traces (`DPB-SENSITIVE-007`)

**Out of scope**

- Cryptographic primitives, key rotation, and HSM storage — see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)
- Data classification taxonomy and automated repository scanning — see
  [Data Classification](data-classification.md) (`DPB-CLASS`)
- Presentation-layer field truncation and UI/DB masking engines — see
  [Data Masking](data-masking.md) (`DPB-MASKING`) and
  [API Output Filtering](../05-api-web-services-security/output-filtering.md) (`API-OUTPUT`)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All applications and services processing Confidential or Restricted data (`DPB-SENSITIVE-001`,
  `DPB-SENSITIVE-007`).
- HTTP web applications, APIs, reverse proxies, and CDN layers (`DPB-SENSITIVE-002`,
  `DPB-SENSITIVE-003`, `DPB-SENSITIVE-004`).
- Client-facing web and mobile applications integrating third-party analytics or session-replay
  SDKs (`DPB-SENSITIVE-005`).
- Services accepting user-submitted images, PDFs, or office documents (`DPB-SENSITIVE-006`).

## 4. Prerequisites

- **Access required:** Read-only access to application source code, reverse-proxy/CDN caching rules,
  HTTP response captures, file-upload sanitization handlers, third-party script configurations, and
  logging pipelines.
- **Permissions:** Security auditor read permissions across source repositories, WAF/CDN settings,
  and log aggregation indexes.
- **Preparation:** Identify sensitive data protection levels defined under `DPB-CLASS-001` and prepare
  dedicated staging test accounts for observing HTTP responses and client storage behavior.
- **Authorisation:** Verification must be performed by, or with written authorisation from, the system
  and application owners within the agreed scope.

### Verification safety

- Source code, CDN rule, and header inspections are passive and safe in all environments.
- Active probes for Web Cache Deception, client storage inspection, and synthetic metadata-bearing
  file uploads MUST use test accounts in staging or approved test windows so real user data is never
  cached or exposed.

## 5. Security Checklist

### DPB-SENSITIVE-001 Protection Level Baseline Mapping and Technical Safeguard Enforcement

- **Requirement:** Every classified sensitive data protection level MUST have documented and
  implemented technical protection requirements covering encryption at rest and in transit, integrity
  verification, retention period, allowed logging rules, log access restrictions, database-level
  controls, and privacy-enhancing technologies.
- **Security Objective:** Bridge high-level classification tiers with concrete, verifiable engineering
  safeguards throughout the application stack.
- **Risk:** Classification without binding technical baselines leaves developers guessing which controls
  apply to specific fields, leading to omitted encryption, excessive retention, or plaintext logging.
- **Applicability:** All applications, data pipelines, and services handling classified sensitive
  data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect architecture security standards and system design documents to confirm each protection
     level specifies mandatory encryption, integrity, retention, logging/redaction, and access rules.
  2. Sample two high-sensitivity data flows (such as authentication credentials and payment/identity
     records) end-to-end across transit, storage, caches, and logs.
  3. Confirm implemented controls match every safeguard required by the assigned protection level.
- **Expected Result:** Documented protection-level baselines exist and sampled sensitive data flows
  enforce every required technical safeguard.
- **Evidence:** Protection baseline specification, data-flow review records, and sampled storage/log
  verification transcripts.
- **Remediation:** Publish explicit protection-level implementation matrices and remediate any gap
  between required baseline safeguards and runtime configuration.
- **References:** OWASP ASVS v5.0.0-V14.1.2, v5.0.0-V14.2.4 — <https://asvs.owasp.org/>;
  NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>;
  NIST SP 800-53 Rev. 5, SC-28, PL-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-SENSITIVE-002 Prohibition of Sensitive Data in URLs, Query Strings, and Referer Leaks

- **Requirement:** Applications MUST transmit sensitive data (such as session identifiers, API keys,
  password-reset tokens, national IDs, or personal identifiers) exclusively in HTTP message bodies
  or authorization headers—never in URL path segments or query strings—and SHOULD set a restrictive
  `Referrer-Policy` header (`no-referrer` or `strict-origin-when-cross-origin`) to block cross-origin
  path/query leakage.
- **Security Objective:** Prevent sensitive parameters from leaking through browser history, server
  access logs, proxy caches, and `Referer` headers sent to third parties.
- **Risk:** URLs and query parameters are written unredacted to web-server access logs, CDN analytics,
  browser bookmarks, and external `Referer` headers, exposing tokens and personal data widely.
- **Applicability:** All web applications, REST/RPC APIs, and email verification or reset links.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect API routes, OpenAPI specifications, and authentication/reset handlers to verify tokens,
     keys, and sensitive identifiers are accepted in `POST` bodies or `Authorization` headers rather
     than query strings (`?token=`, `?api_key=`, `?ssn=`).
  2. Inspect HTTP response headers from representative endpoints for `Referrer-Policy`.
  3. Review web server and reverse proxy access logs for accidental query-string recording of secrets
     or PII.
- **Expected Result:** Zero endpoints require or embed secrets or sensitive PII in URL paths or query
  parameters, and `Referrer-Policy` restricts cross-origin path leakage.
- **Evidence:** Route/OpenAPI audit output, HTTP header captures, and access-log inspection confirming
  absence of sensitive query parameters.
- **Remediation:** Refactor endpoints and password/magic links to transmit secrets via `POST` bodies
  or short-lived opaque exchange codes where GET redirects are unavoidable, and configure
  `Referrer-Policy: no-referrer` (or `strict-origin-when-cross-origin`).
- **References:** OWASP ASVS v5.0.0-V14.2.1 — <https://asvs.owasp.org/>;
  IETF RFC 9110 — <https://www.rfc-editor.org/info/rfc9110>; NIST SP 800-53 Rev. 5, SC-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-SENSITIVE-003 Server-Side and Reverse-Proxy Cache Exclusion for Sensitive Responses

- **Requirement:** Shared server-side caches, CDNs, API gateways, and application caches MUST be
  configured to cache only responses matching expected static content types and never store
  authenticated or sensitive dynamic content (returning `404` or `302` rather than serving a
  different valid resource for nonexistent static-looking paths to defeat Web Cache Deception). Any
  transient server-side caching required for processing MUST purge sensitive items immediately upon
  completion.
- **Security Objective:** Prevent cross-user leakage of authenticated accounts or personal records via
  shared CDN, proxy, or application caches.
- **Risk:** Misconfigured CDN rules or Web Cache Deception attacks (`/account/profile/nonexistent.css`)
  allow unauthenticated attackers to retrieve another user's cached sensitive payload.
- **Applicability:** Reverse proxies, CDNs, load balancers, API gateways, and in-memory application
  caches.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect CDN and reverse-proxy cache rules to confirm caching is restricted by origin
     `Cache-Control` and content-type match rather than blanket URL extension matching.
  2. In staging, issue an authenticated request appending a nonexistent static extension (e.g.,
     `/api/profile/test.css`) and confirm the origin returns `404`/`302` and the CDN does not cache
     sensitive body content (`X-Cache: MISS` / uncacheable).
  3. Inspect application caches (e.g., Redis) to verify transient sensitive records carry explicit TTLs
     and are invalidated on logout or task completion.
- **Expected Result:** Shared proxies and CDNs never cache authenticated or dynamic sensitive
  responses, nonexistent static-suffixed subpaths return `404`/`302`, and transient application cache
  entries purge promptly.
- **Evidence:** CDN/proxy cache policy configuration, staging Web Cache Deception test transcript, and
  application cache TTL/eviction settings.
- **Remediation:** Enforce strict `Cache-Control: no-store` on authenticated routes, require origin
  `Content-Type` verification in CDN cache rules, and return `404` for unknown subpaths rather than
  falling through to parent dynamic handlers.
- **References:** OWASP ASVS v5.0.0-V14.2.2, v5.0.0-V14.2.5 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, SC-4, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-SENSITIVE-004 Anti-Caching Headers and Client-Side Storage Hygiene

- **Requirement:** Sensitive responses MUST carry `Cache-Control: no-store` (not relying solely on
  deprecated headers), browsers MUST NOT store sensitive data in `localStorage`, `sessionStorage`,
  `IndexedDB`, or unencrypted client caches (except valid session tokens per cookie/token security
  controls), and client state MUST be cleared upon session termination (including `Clear-Site-Data`
  headers and client-side cleanup when offline).
- **Security Objective:** Prevent sensitive data exposure from shared browsers, disk caches, browser
  extensions, or post-logout local storage inspection.
- **Risk:** Sensitive user data persisted in browser caches or `localStorage` survives logout and
  can be recovered by subsequent device users or injected scripts.
- **Applicability:** Browser-based web applications and hybrid/PWA clients handling authenticated or
  personal data.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Capture HTTP headers on authenticated sensitive endpoints and confirm `Cache-Control: no-store`
     is present without permissive directives (`public`, positive `max-age`).
  2. In a staging browser session, inspect `localStorage`, `sessionStorage`, `IndexedDB`, and
     non-session cookies to confirm no PII, financial data, or secret credentials are persisted.
  3. Trigger logout (both online and with network throttled/offline) and verify client storage and
     sensitive DOM state clear cleanly, and the server sends `Clear-Site-Data` on online logout.
- **Expected Result:** Sensitive HTTP responses carry `Cache-Control: no-store`, browser storage holds
  no unapproved sensitive data, and client-side state clears reliably on session end.
- **Evidence:** Captured HTTP response headers (authenticated and logout), browser DevTools storage
  audit, and client-side logout handler excerpt.
- **Remediation:** Configure middleware to emit `Cache-Control: no-store` on authenticated responses
  and `Clear-Site-Data` on logout, migrate sensitive client state to server memory, and implement
  client-side store clearing on session termination.
- **References:** OWASP ASVS v5.0.0-V14.3.1, v5.0.0-V14.3.2, v5.0.0-V14.3.3 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SC-4, AC-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-SENSITIVE-005 Exclusion of Sensitive Data from Third-Party Analytics and Telemetry Scripts

- **Requirement:** Applications MUST NOT transmit defined sensitive data, personal identifiers,
  passwords, or tokens to untrusted or unnecessary third parties (such as third-party analytics, ad
  pixels, A/B testing, or session-replay scripts). Third-party client scripts MUST be excluded or
  masked from sensitive views (authentication, checkout, health/PII forms) and strictly constrained.
- **Security Objective:** Prevent unintended exfiltration of personal or confidential user inputs
  through embedded third-party JavaScript and telemetry SDKs.
- **Risk:** Session-replay, analytics, and tag-manager scripts routinely capture form fields, URLs,
  and DOM text by default, leaking passwords, card numbers, and PII to external vendors.
- **Applicability:** Web and mobile applications loading third-party analytics, tag managers, crash
  reporters, or customer-engagement SDKs.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory all third-party scripts, tag managers, and telemetry SDKs loaded across application
     routes and Content-Security-Policy `script-src` / `connect-src` directives.
  2. Inspect network requests in browser DevTools while exercising login, registration, profile edit,
     and payment/sensitive forms in staging; verify no sensitive form inputs, tokens, or PII appear in
     beacons sent to external analytics hosts.
  3. Confirm sensitive forms enforce input masking (`data-private` / replay exclusion selectors) or
     suppress third-party scripts entirely on sensitive pages.
- **Expected Result:** Sensitive pages exclude or strictly mask sensitive DOM/form values from
  third-party scripts, and outbound telemetry contains zero defined sensitive data.
- **Evidence:** CSP/script inventory, staging outbound network capture transcripts, and SDK
  privacy-masking configurations.
- **Remediation:** Remove third-party tag managers and session-replay scripts from authentication and
  sensitive workflows, apply strict DOM masking attributes, and route essential analytics through a
  first-party scrubbing proxy.
- **References:** OWASP ASVS v5.0.0-V14.2.3 — <https://asvs.owasp.org/>;
  NIST Privacy Framework v1.1 (CT.DM-P, CM.PO-P) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final>;
  NIST SP 800-53 Rev. 5, SA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-SENSITIVE-006 Stripping Sensitive Metadata from User-Submitted Files

- **Requirement:** Applications accepting user-uploaded files (images, PDFs, Office documents, audio,
  video) MUST strip embedded hidden metadata (such as EXIF GPS coordinates, camera serial numbers,
  author usernames, revision history, and local filesystem paths) upon ingestion unless storage of
  that metadata is explicitly required and consented to by the user.
- **Security Objective:** Prevent accidental disclosure of users' physical locations, internal network
  identities, and document editing history when files are served or shared.
- **Risk:** Photographs and Office files commonly carry precise GPS coordinates, employee names, and
  deleted comments that expose users to stalking, doxxing, or organizational reconnaissance.
- **Applicability:** Services allowing upload and subsequent download, preview, or sharing of user
  media or documents (avatars, support attachments, public documents).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect upload processing pipelines to verify server-side metadata sanitization (e.g., ImageMagick
     `-strip`, `libvips`/Pillow re-encoding without EXIF/XMP/IPTC, or document property scrubbing).
  2. In staging, upload a synthetic test image containing dummy GPS/Author EXIF tags and download the
     served/stored derivative.
  3. Inspect the downloaded file with `exiftool` (read-only) and verify GPS, author, and software
     tags are absent.
- **Expected Result:** Downloaded derivatives of user-uploaded files contain zero unconsented EXIF,
  XMP, GPS, or author metadata.
- **Evidence:** Ingestion sanitization code excerpts and `exiftool` before/after comparison on a
  synthetic test file.
- **Remediation:** Add server-side re-encoding or metadata stripping in the ingestion worker before
  persisting uploaded objects to storage, retaining only orientation/color profile tags where needed.
- **References:** OWASP ASVS v5.0.0-V14.2.8 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, SI-10, MP-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DPB-SENSITIVE-007 Sensitive Data Protection in Application Logs and Error Telemetry

- **Requirement:** Application logs, structured telemetry, crash dumps, and error trackers MUST
  exclude or deterministically redact secrets, authentication tokens, full payment card numbers, and
  sensitive PII prior to log emission or SIEM ingestion, and log indexes holding necessary pseudonymous
  or audit identifiers MUST enforce least-privilege access controls matching the data's protection
  level.
- **Security Objective:** Prevent logs and observability tools from becoming unencrypted, broadly
  accessible mirrors of sensitive user and credential data.
- **Risk:** Debug error dumps and verbose HTTP request logging regularly leak passwords, bearer tokens,
  and PII to engineers, third-party APM vendors, and attackers who gain read access to log stores.
- **Applicability:** All application runtimes, API gateways, crash reporting tools, and SIEM logging
  pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect structured logger serializers, HTTP middleware, and APM SDKs (e.g., Sentry `before_send`
     scrubbers, OpenTelemetry attribute filters) to confirm allowlist logging and field redaction for
     passwords, `Authorization` headers, cookies, tokens, and PII fields.
  2. Query recent application logs and error events in the central log store using regex searches for
     bearer tokens, authorization headers, credit-card patterns, and password JSON keys.
  3. Verify RBAC roles on log indexes restrict PII/audit event queries to authorized personnel.
- **Expected Result:** Redaction filters strip sensitive fields before emission, zero credential or raw
  sensitive PII patterns appear in sampled logs, and log store access is restricted by role.
- **Evidence:** Logger scrubber configuration excerpts, log-pattern scan outputs returning zero
  sensitive leaks, and SIEM/APM RBAC role audit.
- **Remediation:** Configure allowlisted log field serializers and pre-ingestion log scrubbing rules,
  disable full HTTP body/header logging in production, and purge contaminated log partitions.
- **References:** OWASP ASVS v5.0.0-V14.1.2, v5.0.0-V14.2.4 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, _Logging Cheat Sheet_ — <https://cheatsheetseries.owasp.org/>;
  NIST SP 800-122, Section 4 — <https://csrc.nist.gov/pubs/sp/800/122/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DPB-SENSITIVE-001 | Protection Level Baseline Mapping and Technical Safeguard Enforcement | Required | NOT-TESTED | | | | |
| DPB-SENSITIVE-002 | Prohibition of Sensitive Data in URLs, Query Strings, and Referer Leaks | Required | NOT-TESTED | | | | |
| DPB-SENSITIVE-003 | Server-Side and Reverse-Proxy Cache Exclusion for Sensitive Responses | Required | NOT-TESTED | | | | |
| DPB-SENSITIVE-004 | Anti-Caching Headers and Client-Side Storage Hygiene | Required | NOT-TESTED | | | | |
| DPB-SENSITIVE-005 | Exclusion of Sensitive Data from Third-Party Analytics and Telemetry Scripts | Required | NOT-TESTED | | | | |
| DPB-SENSITIVE-006 | Stripping Sensitive Metadata from User-Submitted Files | Recommended | NOT-TESTED | | | | |
| DPB-SENSITIVE-007 | Sensitive Data Protection in Application Logs and Error Telemetry | Required | NOT-TESTED | | | | |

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

- OWASP Application Security Verification Standard, v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, _Logging Cheat Sheet_ and _User Privacy Protection Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-122, _Guide to Protecting the Confidentiality of Personally Identifiable Information
  (PII)_ (2010) — <https://csrc.nist.gov/pubs/sp/800/122/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls, Rev. 5 (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Privacy Framework, v1.1 (NIST CSWP 40, Dec 2026) —
  <https://csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 9110, _HTTP Semantics_ (2022) — <https://www.rfc-editor.org/info/rfc9110> —
  IETF-TRUST-LEGAL

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
