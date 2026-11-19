# Tenant Resource Isolation

## Metadata

- **Checklist ID:** WEB-TENANTRES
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

In a multi-tenant application a single shared runtime serves many tenants, and the
only thing that keeps one tenant's resources, files and configuration from being
read or altered by another is the correctness of the isolation logic. A defect in
that logic does not merely leak data — it lets one tenant consume another tenant's
compute, overwrite another tenant's configuration, or reach another tenant's
administrative surface. This checklist states the verifiable requirements for
tenant resource quotas, tenant-specific file storage, tenant configuration
isolation, tenant-level administrative access, tenant resource monitoring, tenant
resource cleanup, tenant resource provisioning and tenant resource auditing, so
that isolation is a property the application can be tested for rather than an
assumption it is built on.

## 2. Scope

**In scope**

- Tenant resource quotas and enforcement
- Tenant-specific file storage and access
- Tenant configuration isolation
- Tenant-level administrative access control
- Tenant resource monitoring and metering
- Tenant resource cleanup on termination or offboarding
- Tenant resource provisioning and deprovisioning
- Tenant resource auditing and review

**Out of scope**

- Tenant data isolation at the record level and cross-tenant data leakage
  prevention — see [Web Tenant Data Leakage](web-tenant-data-leakage.md)
- Object-level and function-level authorisation — see
  [Object-Level and Function-Level Authorization](web-object-function-authorization.md)
- Authentication of the consumer — see Web Authentication Security (WEB-AUTH)
- Tenant onboarding and billing workflow — see the application's tenant lifecycle
  documentation
- Infrastructure-level isolation of tenant compute — see
  [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

Every control applies to every multi-tenant web application in scope, including
applications that share a database schema, a file storage bucket, a cache, or a
compute plane across tenants. A control that cannot be satisfied for a specific
tenant tier or deployment model is recorded as `N/A` with a written
justification, together with the compensating isolation mechanism that applies in
its place. Controls that depend on a specific storage backend or identity
provider state the dependency in the control's Applicability field.

## 4. Prerequisites

- **Access required:** an inventory of the tenants in scope with their tier and
  isolation model; the application's tenant resolution logic and data model; the
  storage backend configuration (object storage, file system, database); the
  administrative interfaces available to tenant and platform operators; and the
  ability to intercept and modify HTTP requests.
- **Permissions:** written authorisation from the system owner before any active
  testing, including quota exhaustion tests, cross-tenant file access attempts and
  administrative surface probing.
- **Preparation:** a test tenant set with at least two tenants on the same tier
  and one tenant on a higher tier, with synthetic data and synthetic files, so
  that isolation can be verified without contaminating production data.
- **Authorisation:** all verification procedures that send modified requests or
  exhaust resources are active checks and require written authorisation and a
  defined scope. Passive checks read configuration and documentation only.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-TENANTRES-001 .. WEB-TENANTRES-008 | Active and passive tenant isolation testing against a non-production instance | Quota exhaustion tests (WEB-TENANTRES-001) generate load and must run against a non-production instance with a maintenance window; file access and configuration probing (WEB-TENANTRES-002, WEB-TENANTRES-003, WEB-TENANTRES-004) must not run against production without written authorisation |

No control in this checklist modifies tenant data or configuration. Quota
exhaustion tests generate load and are performed against a non-production
instance unless a production authorisation is on file.

## 5. Security Checklist

### WEB-TENANTRES-001 Tenant Resource Quotas

- **Requirement:** Every tenant is subject to a defined resource quota for compute,
  storage, requests, connections and concurrent sessions, the quota is enforced
  on the server for every operation, and an operation that would exceed the quota
  is rejected before it consumes the resource.
- **Security Objective:** No tenant can consume resources beyond their allocation,
  and one tenant cannot degrade or deny service to another by exhausting a
  shared resource.
- **Risk:** Without an enforced quota, a single tenant — whether malicious or
  merely busy — can exhaust a shared database connection pool, a storage volume,
  a request queue or a compute budget, and deny service to every other tenant on
  the same plane. Quotas that are documented but not enforced give the
  appearance of protection without any.
- **Applicability:** Applies to every multi-tenant application that shares a
  resource across tenants. The set of metered resources and the threshold values
  are tier and deployment specific and must be stated in the tenant tier
  definition.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the tenant tier definition and record the quota for each metered
     resource for the test tenant's tier.
  2. Authenticate as the test tenant and issue requests that consume the
     resource in increments, recording the response at each step.
  3. Confirm that the application returns a defined rejection (HTTP 429 or 403)
     when the quota is reached, and that the rejection occurs before the resource
     is consumed rather than after.
  4. Confirm that the rejection does not leak another tenant's usage or
     identifier, and that the quota counter is not reset by a request from a
     different tenant.
  5. Confirm that the quota resets according to the documented window (per
     request, per minute, per day, per billing period) and that the reset is
     driven by the server clock, not by a client-supplied value.
  6. Repeat the exhaustion against a second tenant and confirm that the second
     tenant's quota is independent of the first.
- **Expected Result:** Every metered resource is rejected with a defined status
  when the tenant's quota is reached, the rejection occurs before consumption,
  and each tenant's quota is enforced independently.
- **Evidence:** The tenant tier definition, the captured request and response
  sequence for each resource, and the quota counter state before and after
  exhaustion.
- **Remediation:** Implement quota enforcement in the trusted service layer, not
  in the presentation layer or in a client-side check. Meter the resource at the
  point of consumption, reject before the operation commits, and scope the
  counter to the tenant. Define the quota per tier in a versioned configuration
  and review it whenever a tier or a resource changes.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, SC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, AC-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-002 Tenant-Specific File Storage

- **Requirement:** Files belonging to a tenant are stored in a location scoped to
  that tenant, access to a file is authorised against the authenticated tenant's
  ownership of it on the server, and a file reference issued to one tenant cannot
  be used by another tenant to retrieve the file.
- **Security Objective:** A tenant's files are reachable only by that tenant, and
  no file reference or path can be reused across tenants.
- **Risk:** Files stored in a shared location with tenant identifiers in the path
  or filename are exposed to path traversal and to identifier substitution: a
  tenant who changes the tenant identifier in a download URL retrieves another
  tenant's file. Files stored without a tenant scope are exposed to every
  consumer who can guess or enumerate the reference.
- **Applicability:** Applies to every application that stores files on behalf of
  tenants, whether in object storage, a file system, or a database. Applies
  regardless of whether files are served through the application or through a
  signed URL.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate as tenant A and upload a file F_A, recording the reference
     returned (URL, key, identifier or signed URL).
  2. Authenticate as tenant B and attempt to retrieve F_A using the reference
     issued to tenant A, including by substituting the tenant identifier in the
     path or key.
  3. Confirm that every attempt returns an authorisation failure (HTTP 403 or
     404) and that no file content is returned.
  4. Confirm that the storage key or path includes a tenant scope that is not
     supplied by the consumer, and that the application does not accept a
     consumer-supplied storage key.
  5. Where signed URLs are used, confirm that the URL is scoped to the
     authenticated tenant and expires within the documented window, and that a
     URL issued to tenant A cannot be used by tenant B.
  6. Attempt path traversal against the file reference (for example, `../` in
     the filename or key) and confirm that no file outside the tenant's scope is
     returned.
- **Expected Result:** No file belonging to tenant A is retrievable by tenant B
  by any reference, path or signed URL, and path traversal does not escape the
  tenant's storage scope.
- **Evidence:** The captured upload response, the file references issued to each
  tenant, and the captured request and response for each cross-tenant retrieval
  attempt.
- **Remediation:** Store each tenant's files under a server-derived tenant scope
  (a tenant identifier resolved from the session, never from the request), and
  authorise every retrieval against that scope on the server. Reject
  consumer-supplied storage keys and filenames containing path separators or
  traversal sequences. Where signed URLs are used, generate them server-side with
  a short expiry and bind them to the authenticated tenant.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V14.2.2 — <https://asvs.owasp.org/> OWASP Cheat Sheet Series, File
  Upload — <https://cheatsheetseries.owasp.org/> NIST SP 800-53 Rev. 5, AC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-003 Tenant Configuration Isolation

- **Requirement:** Each tenant's configuration — feature flags, settings, branding,
  integrations and limits — is stored scoped to that tenant, is readable and
  writable only by authorised operators for that tenant, and a change made for
  one tenant does not affect any other tenant.
- **Security Objective:** A tenant's configuration is private to that tenant and
  cannot be read or altered by another tenant or by an unauthorised operator.
- **Risk:** Configuration stored in a shared table or namespace without a tenant
  scope lets one tenant read another tenant's settings, API keys, integration
  credentials and feature state, and lets one tenant's change propagate to
  others. Configuration that is cached globally without a tenant key serves one
  tenant's settings to another.
- **Applicability:** Applies to every application that maintains per-tenant
  configuration. Applies whether configuration is stored in a database, a key
  store, a configuration service or a cache.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Obtain the configuration model and confirm that every configuration record
     carries a tenant identifier resolved from the session, not from the request.
  2. Authenticate as tenant A and change a configuration value C_A (for example,
     a feature flag, a branding colour or an integration endpoint).
  3. Authenticate as tenant B and confirm that C_A is not visible in tenant B's
     configuration, and that tenant B's corresponding value is unchanged.
  4. Authenticate as tenant B and change the same configuration key, then confirm
     that tenant A's value remains C_A.
  5. Confirm that a configuration change made through the tenant administrative
     interface is reflected only for that tenant, by checking the effective
     configuration returned to each tenant.
  6. Where configuration is cached, confirm that the cache key includes the
     tenant identifier and that no cached value is served to a different tenant.
- **Expected Result:** Configuration is scoped, isolated and cached per tenant,
  and a change for one tenant has no effect on any other.
- **Evidence:** The configuration model, the captured configuration responses for
  each tenant before and after the change, and the cache key definition.
- **Remediation:** Scope every configuration record and every cache entry to the
  tenant, and resolve the tenant from the authenticated session. Apply
  configuration changes through a tenant-scoped write path that validates the
  operator's permission for that tenant. Never share a configuration cache key
  across tenants.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V14.2.4 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-004 Tenant-Level Administrative Access

- **Requirement:** Administrative functions that operate on a single tenant's data,
  configuration or resources are available only to operators authorised for that
  tenant, and platform-level administrative functions that operate across tenants
  are available only to platform operators, and every administrative action is
  attributed and logged.
- **Security Objective:** No tenant operator can reach another tenant's
  administrative surface, and no platform operator's action is unaccountable.
- **Risk:** Administrative endpoints that check only "is an administrator" rather
  than "is an administrator for this tenant" let a tenant administrator read or
  alter another tenant's data and configuration. Platform administrators with
  cross-tenant access and no attribution create an unaccountable privileged
  surface that is the first target in a compromise.
- **Applicability:** Applies to every application with a tenant administrative
  interface or a platform administrative interface. Applies whether the
  interface is a web UI, an API or a command-line tool.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the role and permission model and identify the tenant administrator
     role and the platform administrator role.
  2. Authenticate as tenant A's administrator and attempt to invoke an
     administrative function scoped to tenant B (read tenant B's data, change
     tenant B's configuration, list tenant B's users).
  3. Confirm that every attempt returns an authorisation failure (HTTP 403 or
     404) and produces no side effect.
  4. Authenticate as a platform administrator and confirm that cross-tenant
     functions are reachable, but that every action is attributed to the
     authenticated operator in the audit log.
  5. Confirm that the platform administrator cannot disable or alter the audit
     logging of their own actions.
  6. Confirm that administrative sessions are subject to the same session
     controls as ordinary sessions, including expiry and revocation.
- **Expected Result:** Tenant administrators reach only their own tenant's
  administrative surface; platform administrators' cross-tenant actions are
  attributed and logged; and audit logging cannot be disabled by the operator
  whose actions it records.
- **Evidence:** The role and permission model, the captured request and response
  for each cross-tenant administrative attempt, and the audit-log entries for
  platform administrator actions.
- **Remediation:** Scope every administrative function to the tenant it operates
  on, and require an explicit tenant-scoped permission in addition to the
  administrative role. Attribute every platform-level action to the authenticated
  operator and write it to an audit log that the operator cannot modify or
  disable. Apply session controls uniformly to administrative sessions.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V8.4.2 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V8.3.3 —
  <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-005 Tenant Resource Monitoring

- **Requirement:** Resource consumption by each tenant is monitored and metered on
  the server, the measurements are attributed to the tenant that consumed them,
  and an anomaly or sustained approach to a quota is reported to an operator
  before the quota is exhausted.
- **Security Objective:** A tenant approaching or exceeding its resource
  allocation is detected and reported, rather than discovered after a
  denial of service.
- **Risk:** Without monitoring, a tenant that is consuming resources abnormally
  — whether because of a runaway process, a compromised account or an
  attack — is not detected until the shared resource is exhausted and other
  tenants are affected. Monitoring that is not attributed to a tenant cannot
  distinguish a busy tenant from an abusive one.
- **Applicability:** Applies to every multi-tenant application. The set of
  monitored resources and the reporting thresholds are tier and deployment
  specific.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm that resource consumption is metered per tenant for each metered
     resource, and that the measurement is taken on the server.
  2. Confirm that the metering data is attributed to the tenant and is not
     attributed to a shared or anonymous bucket.
  3. Confirm that a threshold alert is configured for each metered resource at
     a defined percentage of the quota, and that the alert is delivered to an
     operator who can act on it.
  4. Confirm that the alert fires before the quota is exhausted, by reviewing
     the alert configuration and, where possible, by triggering it in a
     non-production environment.
  5. Confirm that the metering data is retained for a defined period and is
     available for review.
- **Expected Result:** Every metered resource is monitored per tenant, an alert
  fires before quota exhaustion, and the metering data is retained and reviewable.
- **Evidence:** The metering configuration, the alert definitions, a sample of
  metering data attributed to a tenant, and the alert delivery record.
- **Remediation:** Instrument resource consumption at the point of use and
  attribute it to the tenant resolved from the session. Configure threshold
  alerts below the quota and route them to an operator. Retain metering data for
  the defined period and make it available for review.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-006 Tenant Resource Cleanup

- **Requirement:** When a tenant is terminated, suspended or offboarded, all
  resources allocated to that tenant — data, files, configuration, cache entries,
  sessions, scheduled jobs and credentials — are removed or disabled according to
  a defined procedure, and the removal is verified.
- **Security Objective:** No tenant's resources persist after the tenant's
  relationship with the application ends, and no stale resource can be reached by
  a new tenant that reuses an identifier.
- **Risk:** Resources that are not cleaned up on termination remain reachable:
  files, database rows, cache entries and scheduled jobs persist, and a new
  tenant that is assigned a reused identifier inherits the previous tenant's
  data. Incomplete cleanup is the most common cause of cross-tenant data
  exposure after offboarding.
- **Applicability:** Applies to every application that provisions resources per
  tenant. The cleanup procedure and the retention period for any retained data
  are defined by the organisation's data retention policy.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the tenant cleanup procedure and the data retention policy.
  2. Terminate or suspend a test tenant in a non-production environment and
     execute the cleanup procedure.
  3. Confirm that the tenant's data, files, configuration, cache entries,
     sessions, scheduled jobs and credentials are removed or disabled, and that
     no resource remains reachable through any interface.
  4. Confirm that any data retained for legal or regulatory reasons is moved to
     an isolated, access-controlled archive and is not reachable through the
     application.
  5. Confirm that a new tenant assigned the terminated tenant's identifier
     cannot reach any of the previous tenant's resources.
  6. Confirm that the cleanup is recorded with the date, the operator and the
     verification result.
- **Expected Result:** All resources are removed or disabled, retained data is
  isolated and inaccessible through the application, and the cleanup is recorded.
- **Evidence:** The cleanup procedure, the termination record, the verification
  result, and the resource inventory before and after cleanup.
- **Remediation:** Implement the cleanup as a defined, automated procedure
  triggered by termination or suspension, and verify the removal of every
  resource type. Archive retained data outside the application's reach. Record
  the cleanup and its verification.
- **References:** OWASP ASVS v5.0.0, V14.2.7 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, MP-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, AC-2(2) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-007 Tenant Resource Provisioning

- **Requirement:** Tenant resources are provisioned through a defined, authorised
  process that creates only the resources the tenant's tier entitles them to, and
  the process cannot be triggered by an unauthorised consumer, and every
  provisioning action is attributed and logged.
- **Security Objective:** Resources are created only through an authorised path,
  and no consumer can provision resources for themselves or for another tenant
  outside that path.
- **Risk:** A provisioning endpoint that is reachable by a consumer lets that
  consumer create resources — tenants, storage, compute, credentials — without
  authorisation, and lets a consumer provision resources charged to another
  tenant. Provisioning that is not logged cannot be audited or reversed.
- **Applicability:** Applies to every application that provisions resources per
  tenant, whether through self-service onboarding, an administrative interface
  or an API.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify every provisioning path: self-service onboarding, administrative
     interface, API and command-line tool.
  2. For each path, confirm that it requires authentication and an explicit
     authorisation, and that the authorisation is evaluated on the server.
  3. Attempt to invoke a provisioning function as an unauthorised consumer, as a
     consumer of a lower tier, and as a tenant attempting to provision for
     another tenant.
  4. Confirm that every attempt returns an authorisation failure and creates no
     resource.
  5. Confirm that a successful provisioning creates only the resources the
     tenant's tier entitles them to, and no more.
  6. Confirm that every provisioning action is attributed to the authenticated
     operator and recorded in the audit log, and that the log cannot be altered
     by the operator.
- **Expected Result:** No provisioning occurs outside the authorised path, a
  provisioned tenant receives only its tier's resources, and every action is
  attributed and logged.
- **Evidence:** The provisioning path inventory, the captured request and
  response for each attempt, the resource inventory after a successful
  provisioning, and the audit-log entries.
- **Remediation:** Gate every provisioning path on server-side authentication and
  authorisation, and deny by default. Derive the resource set from the tenant's
  tier on the server, not from the request. Attribute and log every provisioning
  action, and make the log tamper-evident.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP ASVS
  v5.0.0, V8.3.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TENANTRES-008 Tenant Resource Auditing

- **Requirement:** A periodic audit reviews each tenant's allocated and consumed
  resources, the permissions granted to tenant and platform operators, and the
  configuration applied to each tenant, and any deviation from the tier definition
  or the isolation baseline is recorded and remediated.
- **Security Objective:** Deviations in tenant resource allocation, access and
  configuration are found and corrected on a defined cycle rather than
  accumulating silently.
- **Risk:** Without a periodic audit, a misallocated resource, an over-privileged
  operator or a drifted configuration persists indefinitely. Audits that are
  performed but not followed up produce reports rather than remediation.
- **Applicability:** Applies to every multi-tenant application. The audit
  frequency and the scope of each audit are defined by the organisation's
  assurance programme.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a tenant resource audit procedure exists and is executed at a
     defined interval, and that the interval and the scope are documented.
  2. Review the most recent audit report and confirm that it covers resource
     allocation against the tier definition, operator permissions against the
     role model, and configuration against the isolation baseline.
  3. Confirm that every deviation identified in the audit was assigned an owner
     and a target date, and that the remediation was verified.
  4. Confirm that the audit is performed by someone other than the operators
     whose access is being audited.
  5. Confirm that the audit results are retained and available for review.
- **Expected Result:** A tenant resource audit runs on a defined cycle, covers
  allocation, access and configuration, and every deviation is remediated and
  verified.
- **Evidence:** The audit procedure, the most recent audit report, the
  remediation and verification records, and the identity of the auditor.
- **Remediation:** Define the audit scope and frequency, assign an independent
  auditor, and require a remediation and verification record for every
  deviation. Retain the audit results.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  NIST SP 800-53 Rev. 5, AU-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-TENANTRES-001 | Tenant Resource Quotas | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-002 | Tenant-Specific File Storage | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-003 | Tenant Configuration Isolation | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-004 | Tenant-Level Administrative Access | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-005 | Tenant Resource Monitoring | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-006 | Tenant Resource Cleanup | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-007 | Tenant Resource Provisioning | Required | NOT-TESTED | | | | |
| WEB-TENANTRES-008 | Tenant Resource Auditing | Recommended | NOT-TESTED | | | | |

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
- OWASP Cheat Sheet Series, _File Upload Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025, _Broken Access Control_ —
  <https://top10.owasp.org/2025/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
