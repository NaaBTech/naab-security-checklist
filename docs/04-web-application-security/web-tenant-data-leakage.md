# Tenant Data Leakage Prevention

## Metadata

- **Checklist ID:** WEB-TENANTLEAK
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-18
- **Last Reviewed:** 2026-11-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A tenant's data is the asset the application exists to protect, and in a
multi-tenant deployment the application is the boundary that separates one
tenant's data from another. A failure in that boundary does not require an
attacker: a shared cache key, a missing tenant filter on a query, a search index
that spans tenants, or a backup that is restored to the wrong tenant is enough
to expose one tenant's records to another. This checklist states the verifiable
requirements for preventing tenant data leakage, for isolating sessions and
caches across tenants, for testing the tenant boundary, and for isolating data
export, backup, search and reporting — so that tenant isolation is a property
that can be demonstrated rather than a claim that is assumed.

## 2. Scope

**In scope**

- Tenant data leakage prevention at the record and response level
- Cross-tenant session isolation
- Cross-tenant cache isolation
- Tenant boundary testing methodology
- Data export isolation per tenant
- Backup isolation per tenant
- Search isolation per tenant
- Reporting isolation per tenant
- Tenant leakage monitoring and detection

**Out of scope**

- Tenant resource quotas, file storage and configuration isolation — see
  [Web Tenant Resource Isolation](web-tenant-resource-isolation.md)
- Object-level and function-level authorisation — see
  [Object-Level and Function-Level Authorization](web-object-function-authorization.md)
- Authentication of the consumer — see Web Authentication Security (WEB-AUTH)
- Session token handling for single-tenant applications — see Web Session
  Management (WEB-SESS)
- Backup infrastructure and disaster recovery — see
  [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Every control applies to every multi-tenant web application in scope, including
applications that share a database schema, a cache, a search index, a backup set
or a reporting plane across tenants. A control that cannot be satisfied for a
specific tenant tier or deployment model is recorded as `N/A` with a written
justification, together with the compensating isolation mechanism that applies
in its place. Controls that depend on a specific database, cache, search or
backup technology state the dependency in the control's Applicability field.

## 4. Prerequisites

- **Access required:** an inventory of the tenants in scope with their tier and
  isolation model; the application's tenant resolution logic and data model; the
  database schema and query layer; the cache, search and backup configuration;
  the reporting and export interfaces; and the ability to intercept and modify
  HTTP requests.
- **Permissions:** written authorisation from the system owner before any active
  testing, including cross-tenant data access attempts, cache key probing, search
  probing and export manipulation.
- **Preparation:** a test tenant set with at least two tenants on the same tier
  and one tenant on a higher tier, with synthetic data, synthetic files and
  synthetic search content, so that isolation can be verified without
  contaminating production data.
- **Authorisation:** all verification procedures that send modified requests or
  probe for data are active checks and require written authorisation and a
  defined scope. Passive checks read configuration and documentation only.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-TENANTLEAK-001 .. WEB-TENANTLEAK-009 | Active and passive tenant isolation testing against a non-production instance | Cache key probing (WEB-TENANTLEAK-003) and search probing (WEB-TENANTLEAK-007) generate load and must run against a non-production instance; data access, export, backup and reporting checks (WEB-TENANTLEAK-001, WEB-TENANTLEAK-005, WEB-TENANTLEAK-006, WEB-TENANTLEAK-008) must not run against production without written authorisation |

No control in this checklist modifies tenant data. All probing is performed
against a non-production instance with synthetic data unless a production
authorisation is on file.

## 5. Security Checklist

### WEB-TENANTLEAK-001 Tenant Data Leakage Prevention

- **Requirement:** Every query, cache lookup, file retrieval and response that
  returns tenant data is scoped to the authenticated tenant on the server, and a
  request that would return data belonging to another tenant returns no data
  rather than an authorisation error that reveals existence.
- **Security Objective:** No tenant can read another tenant's data through any
  interface the application exposes, including direct requests, indirect
  references and error responses.
- **Risk:** A missing tenant filter on a single query exposes every record in
  the table to every tenant. A tenant filter applied in the presentation layer
  but not the data layer is bypassed by any request that reaches the data layer
  directly. Leakage that returns an authorisation error rather than an empty
  result lets a tenant enumerate another tenant's data existence.
- **Applicability:** Applies to every endpoint, background job, report, export
  and internal service that reads tenant data. Applies whether the data is
  stored in a relational database, a document store, a cache or a file.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as tenant A and create records R_A1 and R_A2, recording their
     identifiers.
  2. Authenticate as tenant B and attempt to read R_A1 and R_A2 by direct
     request, by identifier substitution, by enumeration, and by any indirect
     reference (related object, aggregate, summary).
  3. Confirm that every attempt returns an empty result or a uniform
     authorisation failure, and that no data belonging to tenant A is returned.
  4. Confirm that the response does not distinguish "not found" from "not
     authorised" in a way that reveals whether the record exists.
  5. Confirm that the tenant filter is applied in the data access layer, by
     reviewing the query construction and by confirming that a request that
     bypasses the presentation layer still returns no cross-tenant data.
  6. Repeat for every data-bearing endpoint and for every background job and
     report that reads tenant data.
- **Expected Result:** No record belonging to tenant A is returned to tenant B
  through any request, indirect reference or error response.
- **Evidence:** The test data identifiers, the captured request and response for
  each attempt, and the data access layer review note.
- **Remediation:** Apply the tenant filter in the trusted data access layer for
  every query, and derive the tenant from the authenticated session. Return a
  uniform, non-leaking response for any request that would cross the tenant
  boundary. Review the data access layer whenever a new query or endpoint is
  added.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V8.2.2 — <https://asvs.owasp.org/> OWASP Top 10:2025, A01 Broken
  Access Control — <https://top10.owasp.org/2025/> NIST SP 800-53 Rev. 5, AC-3
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-002 Cross-Tenant Session Isolation

- **Requirement:** A session established for one tenant cannot be used to access
  another tenant's data or interface, session tokens are scoped to the tenant
  they were issued for, and a session that is valid for one tenant is rejected
  when presented against another tenant's scope.
- **Security Objective:** Sessions are bound to a single tenant, and no session
  token can be reused across tenants.
- **Risk:** A session token that is valid across tenants lets a consumer who
  holds a token for tenant A present it against tenant B and, if tenant B's data
  is reachable with that token, read or alter it. A session that is not bound to
  a tenant at issuance is bound to nothing, and the application resolves the
  tenant from the request rather than from the session.
- **Applicability:** Applies to every application that authenticates consumers
  and maintains session state. Applies whether the session is a cookie, a bearer
  token, a JWT or a server-side session record.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as tenant A and record the session token issued.
  2. Present the tenant A session token against tenant B's scope (a tenant B
     URL, a tenant B API path, a tenant B identifier in the request) and
     confirm that the request is rejected.
  3. Confirm that the session record carries the tenant identifier it was
     issued for, and that the application resolves the tenant from the session,
     not from a request parameter or host header.
  4. Attempt to change the tenant scope of an active session by modifying the
     tenant identifier in the request, the host header or the path, and confirm
     that the session is not re-scoped.
  5. Confirm that a session issued for a higher-privilege tenant context cannot
     be downgraded or re-scoped to a lower-privilege one by consumer input.
  6. Confirm that session revocation for a tenant removes all sessions for that
     tenant and does not affect other tenants.
- **Expected Result:** Every session is bound to a single tenant, no session
  token is accepted against another tenant's scope, and revocation is
  tenant-scoped.
- **Evidence:** The session tokens issued to each tenant, the captured request
  and response for each cross-tenant presentation, and the session record
  showing the tenant binding.
- **Remediation:** Bind the tenant to the session at issuance and store it in
  the session record, and resolve the tenant from the session on every request.
  Reject any request whose presented tenant scope does not match the session's
  tenant. Never accept a tenant identifier from the request as an override.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, Session Management —
  <https://cheatsheetseries.owasp.org/> NIST SP 800-53 Rev. 5, AC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-003 Cross-Tenant Cache Isolation

- **Requirement:** Every cache key that stores tenant data includes the tenant
  identifier, no cached value is served to a tenant other than the one it was
  cached for, and cached responses carrying tenant data are not shared across
  tenants through a shared cache.
- **Security Objective:** Tenant data stored in a cache is reachable only by the
  tenant it belongs to, and no cache key collision or cache poisoning exposes
  one tenant's data to another.
- **Risk:** A cache key that omits the tenant identifier serves one tenant's
  cached response to every other tenant. A shared reverse proxy or CDN cache
  that keys only on URL serves tenant A's authenticated response to tenant B.
  Cache poisoning through a request parameter or header lets an attacker place
  another tenant's data or a malicious payload in a cache entry served to
  others.
- **Applicability:** Applies to every application that caches responses or data
  carrying tenant content, whether in an application cache, a shared cache, a
  reverse proxy or a CDN. Applies regardless of the cache technology.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every cache layer the application uses and obtain its key
     construction.
  2. Confirm that every cache key that stores tenant data includes the tenant
     identifier resolved from the session, not from the request.
  3. Authenticate as tenant A and request a tenant-specific resource, then
     authenticate as tenant B and request the same resource, and confirm that
     tenant B receives tenant B's data and not tenant A's cached response.
  4. Confirm that authenticated responses are not cached by a shared cache or
     CDN, by inspecting the `Cache-Control` header (`no-store` for sensitive
     responses) and by probing the shared cache directly.
  5. Attempt cache key manipulation: vary a request parameter, header or cookie
     that is not part of the tenant identity and confirm that the cache key is
     not poisoned or split in a way that serves another tenant's data.
  6. Confirm that cache invalidation for a tenant removes only that tenant's
     entries and does not remove or expose another tenant's entries.
- **Expected Result:** No cached value is served to a tenant other than the one
  it was cached for, authenticated responses are not cached by shared caches,
  and cache keys cannot be poisoned across tenants.
- **Evidence:** The cache key construction, the `Cache-Control` headers for
  tenant-specific responses, and the captured request and response for each
  cross-tenant cache attempt.
- **Remediation:** Include the tenant identifier in every cache key that stores
  tenant data, and set `Cache-Control: no-store` on responses carrying
  sensitive tenant data. Do not cache authenticated responses in a shared
  cache. Validate cache key inputs and reject untrusted values that would
  affect the key.
- **References:** OWASP ASVS v5.0.0, V14.2.2 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.2.5 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0,
  V14.3.2 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-004 Tenant Boundary Testing

- **Requirement:** The application's tenant boundary is tested on a defined
  cycle using a documented methodology that covers horizontal, vertical and
  context-based cross-tenant access, and any bypass found is remediated and
  re-tested.
- **Security Objective:** Tenant isolation defects are found by the
  organisation before they are found by a consumer or an attacker.
- **Risk:** An application that is never tested for tenant boundary bypasses
  retains defects that are invisible to functional testing, because functional
  tests exercise only the paths the application presents to a single tenant.
  Bypasses are found in production by consumers.
- **Applicability:** Applies to every multi-tenant application, with the depth
  of testing scaled to the application's risk and to the sensitivity of the
  tenant data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a tenant boundary test plan exists, covering horizontal
     (same tier, different tenants), vertical (different tiers) and
     context-based (shared resources, indirect references) cross-tenant access.
  2. Confirm that the test plan includes at least: identifier substitution,
     enumeration, direct URL access, cache probing, search probing, export
     manipulation and backup access.
  3. Confirm that the test plan is executed at least once per release, and that
     the results are reviewed.
  4. Review the most recent execution report and confirm that every finding was
     remediated and re-tested.
  5. Confirm that the test plan is updated when new endpoints, data types or
     tenants are added.
- **Expected Result:** A tenant boundary test plan exists, runs per release, and
  all findings are remediated and re-tested.
- **Evidence:** The test plan, the most recent execution report, and the
  remediation and re-test records.
- **Remediation:** Adopt a defined tenant boundary testing methodology,
  integrate it into the release process, and require a clean result before
  release. Update the plan whenever the tenant surface changes.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/> OWASP
  Web Security Testing Guide v4.2, WSTG-ATHZ-04 —
  <https://wstg.owasp.org/> NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### WEB-TENANTLEAK-005 Data Export Isolation

- **Requirement:** An export of tenant data contains only the requesting
  tenant's data, the export is authorised against the authenticated tenant on
  the server, and an export reference issued to one tenant cannot be used by
  another tenant to retrieve the exported file.
- **Security Objective:** A tenant can export only their own data, and no
  exported file can be reached by another tenant.
- **Risk:** An export endpoint that filters by a client-supplied tenant
  identifier, or that returns an export reference that is not scoped to the
  tenant, lets a tenant receive another tenant's full data set. Export files
  stored in a shared location without a tenant scope are exposed to path
  traversal and identifier substitution.
- **Applicability:** Applies to every application that provides data export,
  whether as a file download, an asynchronous export job, an API response or a
  scheduled report. Applies regardless of the export format.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as tenant A and request an export of tenant A's data,
     recording the export reference returned.
  2. Inspect the exported content and confirm that it contains only tenant A's
     records and no records belonging to any other tenant.
  3. Authenticate as tenant B and attempt to retrieve tenant A's export using
     the reference issued to tenant A, including by substituting the tenant
     identifier in the reference.
  4. Confirm that every attempt returns an authorisation failure (HTTP 403 or
     404) and that no export content is returned.
  5. Attempt to manipulate the export request (change the tenant identifier, the
     date range, the object set or the format parameter) and confirm that the
     server rejects any value that conflicts with the authenticated tenant.
  6. Confirm that the export file is stored under a server-derived tenant scope
     and that the reference cannot be enumerated.
- **Expected Result:** Every export contains only the requesting tenant's data,
  and no export file is retrievable by another tenant.
- **Evidence:** The captured export requests and responses, the export file
  contents, and the storage key or reference for each export.
- **Remediation:** Scope every export to the tenant resolved from the session,
  and authorise every retrieval against that tenant. Store export files under a
  server-derived tenant scope and reject consumer-supplied storage keys. Never
  trust a client-supplied tenant identifier in an export request.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.2.6 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-006 Backup Isolation Per Tenant

- **Requirement:** Backups are segregated so that a tenant's data can be
  restored only to that tenant, access to a backup or a restore operation is
  authorised against the tenant it covers, and a restore performed for one
  tenant does not expose or overwrite another tenant's data.
- **Security Objective:** Tenant data in a backup is as isolated as tenant data
  in the live system, and no restore operation crosses the tenant boundary.
- **Risk:** A backup that spans tenants and is restored without a tenant filter
  overwrites or exposes data across tenants. A restore operation that is
  authorised only by "is an administrator" lets a tenant administrator restore
  another tenant's backup. A backup stored in a shared location without a tenant
  scope is exposed to the same substitution and traversal risks as live data.
- **Applicability:** Applies to every application whose data is backed up,
  whether by the application itself or by the platform it runs on. Applies
  regardless of the backup technology.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the backup and restore procedure and the backup storage layout.
  2. Confirm that backups are segregated per tenant, or that a tenant filter is
     applied at restore time, and that the segregation or filter is documented.
  3. Confirm that access to a backup and to a restore operation requires an
     explicit authorisation scoped to the tenant the backup covers.
  4. Attempt to restore tenant A's backup into tenant B's scope, or to
     retrieve tenant A's backup as tenant B, and confirm that the operation is
     denied.
  5. Confirm that a restore performed for one tenant affects only that tenant's
     data and does not expose or overwrite another tenant's data.
  6. Confirm that backup storage is access-controlled and that a backup
     reference issued to one tenant cannot be used by another.
- **Expected Result:** Backups are segregated or filtered per tenant, restore
  access is tenant-scoped, and no restore crosses the tenant boundary.
- **Evidence:** The backup and restore procedure, the backup storage layout, the
  authorisation model for restore, and the captured request and response for
  each cross-tenant attempt.
- **Remediation:** Segregate backups per tenant in storage, or apply a tenant
  filter at restore time that is enforced on the server. Gate restore
  operations on a tenant-scoped authorisation. Store backups under a
  server-derived tenant scope and audit every restore.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.2.4 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-007 Search Isolation

- **Requirement:** Search results returned to a tenant contain only data that
  tenant is authorised to see, the search query is scoped to the tenant on the
  server, and no search mechanism — full-text, faceted, autocomplete or
  suggest — returns another tenant's records or reveals their existence.
- **Security Objective:** Search is a tenant-scoped view of data, and no
  search query can reach another tenant's records or infer their existence.
- **Risk:** A search index that spans tenants returns another tenant's records
  in response to a query. A search that filters by tenant in the presentation
  layer but queries an unfiltered index is bypassed by any consumer who
  reaches the index directly. Autocomplete and suggest endpoints that are not
  scoped leak record existence through prefix matching. Faceted counts that
  include other tenants' records leak volume and distribution.
- **Applicability:** Applies to every application that provides search over
  tenant data, including full-text search, faceted search, autocomplete and
  typeahead. Applies regardless of the search technology.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as tenant A and create records with distinctive, searchable
     terms.
  2. Authenticate as tenant B and search for tenant A's distinctive terms
     using full-text, faceted, autocomplete and suggest endpoints.
  3. Confirm that no record belonging to tenant A is returned, and that the
     response does not reveal the existence of such a record.
  4. Confirm that faceted counts and aggregations reflect only tenant B's
     data and do not include tenant A's records.
  5. Attempt to query the search index directly or through an alternate
     endpoint, and confirm that the tenant filter is enforced in the search
     layer and not only in the presentation layer.
  6. Confirm that the search query is scoped to the tenant resolved from the
     session, and that a client-supplied tenant identifier does not override
     the scope.
- **Expected Result:** No search mechanism returns or reveals another
  tenant's records, and all search scoping is enforced in the search layer.
- **Evidence:** The test data terms, the captured search requests and
  responses for each search type, and the search layer review note.
- **Remediation:** Scope every search query to the tenant resolved from the
  session in the search layer, and derive the tenant from the session, not
  from the request. Index tenant data with a tenant field and filter on it for
  every query type. Return uniform responses that do not reveal existence.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.2.6 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-008 Reporting Isolation

- **Requirement:** A report generated for a tenant contains only that tenant's
  data, the report is authorised against the authenticated tenant on the
  server, and an aggregate or summary report does not reveal another tenant's
  data through totals, counts, rankings or comparisons.
- **Security Objective:** Reports are a tenant-scoped view of data, and no
  report or aggregate reveals another tenant's records or metrics.
- **Risk:** A report endpoint that filters by a client-supplied tenant
  identifier, or that aggregates without a tenant filter, exposes another
  tenant's records or metrics. A ranking or comparison report that includes all
  tenants lets a tenant infer another tenant's volume and performance. A
  scheduled or emailed report delivered to the wrong tenant exposes data
  without any request at all.
- **Applicability:** Applies to every application that provides reporting,
  whether interactive, scheduled, exported or emailed. Applies to aggregate,
  summary, ranking and comparison reports as well as detail reports.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as tenant A and request every report the application
     provides, including aggregate, summary, ranking and comparison reports.
  2. Confirm that each report contains only tenant A's records and metrics, and
     that no other tenant's data is present.
  3. Confirm that aggregate reports do not reveal another tenant's volume,
     count or ranking through totals or comparisons.
  4. Attempt to change the tenant identifier, the date range, the grouping or
     the comparison parameter in the report request and confirm that the server
     rejects any value that conflicts with the authenticated tenant.
  5. Confirm that a scheduled or emailed report is delivered only to recipients
     authorised for the tenant it covers.
  6. Confirm that the report query is scoped to the tenant in the data layer
     and not only in the presentation layer.
- **Expected Result:** Every report contains only the requesting tenant's data
  and metrics, no aggregate reveals another tenant, and delivery is
  tenant-scoped.
- **Evidence:** The captured report requests and responses, the report
  contents, and the delivery configuration for scheduled reports.
- **Remediation:** Scope every report query to the tenant resolved from the
  session in the data layer, and derive the tenant from the session, not from
  the request. Exclude other tenants from aggregates, rankings and
  comparisons. Gate report delivery on a tenant-scoped authorisation.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.2.6 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTLEAK-009 Tenant Leakage Monitoring

- **Requirement:** Tenant data access is monitored for cross-tenant patterns,
  a request or query that would cross the tenant boundary is logged with
  sufficient context, and an anomaly or a suspected leakage is reported to an
  operator before it is exploited.
- **Security Objective:** A cross-tenant access attempt is detected and
  reported, rather than discovered after a data exposure.
- **Risk:** Without monitoring, a tenant data leakage — whether caused by a
  defect, a misconfiguration or an attack — is not detected until a consumer
  reports it. Monitoring that is not attributed to a tenant cannot distinguish
  a normal access from a cross-tenant one. A leakage that is detected only
  after the fact cannot be contained quickly.
- **Applicability:** Applies to every multi-tenant application. The monitored
  events, the anomaly thresholds and the reporting channels are defined by the
  organisation's monitoring programme.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm that cross-tenant access attempts are logged, including
     timestamp, consumer identity, source tenant, target tenant or resource,
     outcome and a correlation identifier.
  2. Confirm that the log is written by the trusted service layer and cannot be
     disabled or altered by the consumer or by a tenant administrator.
  3. Confirm that an alert is configured for a defined rate of cross-tenant
     denials or for any cross-tenant success, and that the alert is delivered
     to an operator who can act on it.
  4. Confirm that the alert fires before a leakage is exploited, by reviewing
     the alert configuration and, where possible, by triggering it in a
     non-production environment.
  5. Confirm that the monitoring data is retained for a defined period and is
     available for review.
- **Expected Result:** Cross-tenant access attempts are logged and alerted on,
  the alert fires before exploitation, and the monitoring data is retained.
- **Evidence:** The logging configuration, the alert definitions, a sample of
  cross-tenant log entries, and the alert delivery record.
- **Remediation:** Log every cross-tenant access attempt in the trusted
  service layer with full context, and make the log tamper-evident. Configure
  alerts for denial spikes and for any cross-tenant success, and route them to
  an operator. Retain the monitoring data for the defined period.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-TENANTLEAK-001 | Tenant Data Leakage Prevention | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-002 | Cross-Tenant Session Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-003 | Cross-Tenant Cache Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-004 | Tenant Boundary Testing | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-005 | Data Export Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-006 | Backup Isolation Per Tenant | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-007 | Search Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-008 | Reporting Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTLEAK-009 | Tenant Leakage Monitoring | Recommended | NOT-TESTED | | | | |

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
- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series, _Session Management Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025, _Broken Access Control_ —
  <https://top10.owasp.org/2025/> — CC BY-SA 4.0
- OWASP Web Security Testing Guide v4.2, _Authorization Testing_ —
  <https://wstg.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
