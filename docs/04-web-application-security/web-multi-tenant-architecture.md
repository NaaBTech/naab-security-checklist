# Multi-Tenant Application Architecture

## Metadata

- **Checklist ID:** WEB-MTARCH
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Multi-tenant web applications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A multi-tenant application serves several distinct tenants from a single deployed
instance. The convenience of that model — one codebase, one deployment, shared
infrastructure — is also its principal risk: a tenant's data, configuration and
runtime state must never be reachable by another tenant, and the boundary between
tenants must be enforced by the application rather than assumed from the
deployment topology.

This checklist defines the verifiable requirements for establishing, propagating
and enforcing tenant context across the request lifecycle, for isolating tenant
data and configuration, and for securing the provisioning and deprovisioning of
tenants. It is written against OWASP ASVS v5.0.0 as the primary source of
verifiable requirements, with NIST SP 800-53 supplying the supporting control
families.

## 2. Scope

**In scope**

- Tenant resolution and the placement of tenant context in the request lifecycle
- The tenant isolation model and its documentation
- Shared versus dedicated resources and their isolation properties
- Tenant-aware data access and query scoping
- Tenant configuration storage and protection
- Tenant onboarding and offboarding, including data deletion
- Cross-tenant boundary enforcement and verification

**Out of scope**

- API-only surface and token formats — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)
- The data layer below the application — see
  [06 · Database Security](../06-database-security/index.md)
- Identity provider configuration — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Network segmentation between tenants — see
  [02 · Network Security](../02-network-security/index.md)

## 3. Applicability

Applies to every web application that serves more than one tenant from a shared
deployed instance. An application that is single-tenant, or that achieves
isolation purely through separate deployments per tenant, records the controls
that do not bind as not applicable with a written justification.

## 4. Prerequisites

- **Access required:** the application source, the routing and middleware
  configuration, the data access layer, the tenant provisioning records and the
  architecture documentation.
- **Permissions:** read access to the application repository and to the
  deployment configuration; the ability to issue test requests against a
  non-production tenant.
- **Preparation:** identify the tenant resolution mechanism in use (subdomain,
  path prefix, header, token claim) and the list of tenants in scope.
- **Authorisation:** verification that sends requests bearing a tenant
  identifier other than the caller's own is an active test and requires written
  authorisation and a defined scope. Passive inspection of code and
  configuration is safe at any time.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-MTARCH-001 … WEB-MTARCH-005 | Passive configuration and code review | No |
| WEB-MTARCH-006 … WEB-MTARCH-008 | Active request testing (cross-tenant probes) | Requires written authorisation |

No control restarts a service or changes a configuration value. Active probes
must run against a non-production environment with test tenants only.

## 5. Security Checklist

### WEB-MTARCH-001 Tenant Context Is Established Early and Propagated Through the Request Lifecycle

- **Requirement:** The tenant to which a request belongs is resolved once, at
  the outermost boundary of the request (edge router, gateway or the first
  application middleware), and the resulting tenant context is attached to the
  request and propagated to every downstream component — controllers, services,
  data access, background jobs and audit events — for the remainder of the
  request. No component re-resolves the tenant from the request.
- **Security Objective:** There is a single, authoritative source of tenant
  context for a request, so that a component cannot disagree with another about
  which tenant it is acting on behalf of.
- **Risk:** When tenant context is resolved in more than one place, or resolved
  lazily inside a service, the resolutions can disagree — particularly under
  routing changes, header rewriting or cache hits — and the disagreement is
  resolved in favour of whichever component writes last. A request that is
  attributed to tenant A at the edge and to tenant B in the data layer is a
  cross-tenant data exposure.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the request pipeline and confirm that tenant resolution occurs in
     exactly one place, before any controller or service runs.
  2. Confirm that the resolved tenant identifier is carried on a request-scoped
     context object (request context, async local storage, or equivalent) and
     not on a global or static variable.
  3. Trace a request through the stack and confirm that no controller, service
     or repository re-reads the tenant from the `Host` header, a query
     parameter, a cookie or the request body.
  4. Confirm that background jobs and queued tasks receive the tenant
     identifier explicitly and do not inherit it from ambient state.
  5. Confirm that audit and log events emitted during the request carry the
     tenant identifier.
- **Expected Result:** Tenant resolution occurs once, at the boundary, and the
  tenant identifier is propagated on a request-scoped context to every
  downstream component, with no re-resolution.
- **Evidence:** The middleware or gateway configuration, the request context
  definition, and a trace of one request through the stack.
- **Remediation:** Move tenant resolution into a single outermost middleware or
  gateway plugin, attach the result to a request-scoped context, and remove
  every downstream call that re-resolves the tenant. Where a component must
  act on behalf of a tenant other than the request's, pass the tenant
  identifier explicitly as a parameter rather than reading it from ambient
  state.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V8.3.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-002 Tenant Resolution Is Authoritative and Not Controlled by the Client

- **Requirement:** The tenant for a request is determined from a source the
  client cannot influence — the authenticated session or token, a
  server-verified subdomain or path prefix, or a gateway-validated header — and
  never from a client-supplied query parameter, request body field, cookie value
  or unvalidated header. Where the tenant is carried in a token claim, the
  signature and issuer of the token are verified before the claim is trusted.
- **Security Objective:** A client cannot select the tenant it acts on behalf of.
- **Risk:** A tenant identifier that the client can set — `?tenant=`, an
  `X-Tenant-ID` header, a body field — is a tenant selector that any
  authenticated user can point at any other tenant. The most common form is a
  multi-tenant API that trusts a header because the gateway is assumed to set
  it, while the application is reachable directly and the header is absent or
  spoofed.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Identify the tenant resolution source in the code and configuration.
  2. Confirm that no request parameter, body field, cookie or unvalidated
     header is used as the tenant selector.
  3. Where a header is used, confirm that it is set by a trusted gateway and
     that the application is not reachable without that gateway (network
     policy, mTLS or equivalent).
  4. Where a token claim is used, confirm that the token signature and issuer
     are verified and that the claim is read only after verification.
  5. Active test: submit a request bearing a tenant identifier for a tenant the
     caller does not belong to (for example `?tenant=<other>` or
     `X-Tenant-ID: <other>`) and confirm that the request is rejected or
     attributed to the caller's own tenant, never to the supplied value.

```text
     GET /api/profile?tenant=tenant-b HTTP/1.1
     Host: app.example.com
     Authorization: Bearer <token-for-tenant-a>
```

  Expected: `403 Forbidden` or a response scoped to tenant A. A response
  scoped to tenant B is a failure.

- **Expected Result:** The tenant is resolved from a trusted source, client
  attempts to override it are ignored or rejected, and the token's signature
  and issuer are verified before its tenant claim is trusted.
- **Evidence:** The resolution code, the gateway configuration, and the
  request/response pairs for the override attempts.
- **Remediation:** Remove every code path that reads the tenant from
  client-controlled input. Where a gateway sets the tenant header, enforce
  network isolation and mTLS so the application cannot be reached without the
  gateway. Verify token signatures and issuers with a library, not by hand.
- **References:** OWASP ASVS v5.0.0, V8.2.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V8.3.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-003 The Tenant Isolation Model Is Documented and Enforced

- **Requirement:** The application documents its tenant isolation model —
  whether data is separated by row (shared schema with a tenant column), by
  schema, or by database — and the documented model is the model the code
  implements. Every data store, cache, queue and search index that holds
  tenant data uses the same model, and no store holds tenant data without a
  tenant discriminator.
- **Security Objective:** The isolation boundary is stated and consistent
  across every component, so that a component cannot be assumed isolated when
  it is not.
- **Risk:** A documented isolation model that is not the implemented one is a
  design document, not a control. The common failure is a shared database with
  per-tenant schemas for the primary store and a shared index or cache that
  carries no tenant discriminator, so that the boundary holds for the database
  and fails for the cache.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the architecture documentation and confirm that the isolation model
     is stated for each data store, cache, queue, search index and file
     storage component.
  2. Inspect each component and confirm that the implementation matches the
     documented model.
  3. Confirm that every table, collection, index, cache key, queue and object
     path that holds tenant data carries a tenant discriminator or a
     tenant-scoped namespace.
  4. Confirm that the model is reviewed when a new data store or component is
     added.
- **Expected Result:** The isolation model is documented for every component
  that holds tenant data, and every such component implements it.
- **Evidence:** The architecture document, the component configurations and
  the review record.
- **Remediation:** Document the isolation model for each component, and add a
  tenant discriminator or namespace to any component that holds tenant data
  without one. Where a component cannot carry a discriminator, isolate it per
  tenant or remove tenant data from it.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.1.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-004 Shared and Dedicated Resources Are Classified and Isolated

- **Requirement:** Resources are classified as shared (one instance serves
  multiple tenants) or dedicated (one instance per tenant), the classification
  is documented, and shared resources enforce tenant isolation at the
  application layer while dedicated resources are provisioned and
  deprovisioned per tenant with no shared state between instances.
- **Security Objective:** The isolation properties of each resource are known
  and match its classification, so that a shared resource is not treated as
  isolated by deployment.
- **Risk:** A resource that is shared in practice but assumed dedicated — a
  shared cache, a shared search index, a shared message broker topic —
  inherits no isolation from the deployment, and tenant data mixes in it. The
  reverse failure is a dedicated resource that retains state from a previous
  tenant and is handed to a new tenant without sanitisation.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the resources the application uses: databases, caches, search
     indexes, queues, object storage, file systems and external services.
  2. Classify each as shared or dedicated, and record the classification.
  3. For each shared resource, confirm that tenant isolation is enforced at
     the application layer and that the resource carries a tenant discriminator.
  4. For each dedicated resource, confirm that provisioning and deprovisioning
     are per tenant and that no state survives deprovisioning.
  5. Confirm that the classification is reviewed when a resource is added or
     changed.
- **Expected Result:** Every resource is classified, shared resources enforce
  tenant isolation, and dedicated resources are clean between tenants.
- **Evidence:** The resource inventory with classification, the isolation
  configuration for each shared resource, and the provisioning records for
  dedicated resources.
- **Remediation:** Classify the resources, add tenant discriminators to shared
  resources, and add sanitisation to the deprovisioning of dedicated
  resources. Where a resource's classification is ambiguous, treat it as
  shared and enforce isolation.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> NIST
  SP 800-53 Rev. 5, SC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-005 Data Access Is Tenant-Scoped by Construction

- **Requirement:** The data access layer applies a tenant filter to every
  query, insert, update and delete against tenant-scoped data, by construction
  — through a base repository, an ORM global filter, a row-level security
  policy, or an equivalent mechanism that cannot be bypassed by an individual
  query. A query that does not carry a tenant filter fails closed or fails to
  compile.
- **Security Objective:** No query can reach tenant data without a tenant
  filter, so that an omission in one query cannot expose another tenant's
  data.
- **Risk:** A data access layer that relies on each developer remembering to
  add `WHERE tenant_id = ?` is a data access layer that will eventually
  omit it, and the omission is found by the tenant whose data is exposed. The
  failure is silent: the query returns rows it should not, and nothing logs
  the missing filter.
- **Applicability:** Applies to every multi-tenant web application that stores
  tenant data.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect the data access layer and confirm that tenant scoping is applied
     by a mechanism that wraps or intercepts every query, not by convention.
  2. Confirm that raw query escape hatches (raw SQL, unscoped ORM calls) are
     either unavailable or themselves scoped.
  3. Confirm that a query without a tenant filter cannot be constructed, or
     fails at runtime.
  4. Active test: as a user of tenant A, request an object identifier known
     to belong to tenant B and confirm that the response is `404 Not Found`
     rather than the object.

```text
     GET /api/orders/ord_tenantB_123 HTTP/1.1
     Host: app.example.com
     Authorization: Bearer <token-for-tenant-a>
```

  Expected: `404 Not Found`. A `200 OK` with tenant B's data is a failure.

- **Expected Result:** Every data access path is tenant-scoped by
  construction, and a cross-tenant object request returns `404 Not Found`.
- **Evidence:** The data access layer code, the scoping mechanism, and the
  request/response pairs for the cross-tenant probes.
- **Remediation:** Introduce a tenant-scoped base repository or ORM global
  filter, remove unscoped query paths, and make the tenant identifier a
  required parameter of every data access method. Where raw queries are
  unavoidable, centralise them behind the scoped layer.
- **References:** OWASP ASVS v5.0.0, V8.2.2 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V8.3.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-006 Tenant Configuration Is Isolated and Protected

- **Requirement:** Each tenant's configuration — feature flags, settings,
  secrets, branding and integration credentials — is stored in a
  tenant-scoped namespace, is not readable or writable by another tenant, and
  tenant secrets are stored in a secrets manager rather than in the tenant's
  configuration record or in source control.
- **Security Objective:** Tenant configuration cannot be read or altered
  across tenants, and tenant secrets are protected at rest.
- **Risk:** Configuration that is keyed only by a setting name, with the
  tenant implied by the caller, leaks between tenants the moment two tenants
  share a setting name. Secrets stored in configuration records are readable
  by anyone with read access to the configuration store, including other
  tenants' administrators in shared stores.
- **Applicability:** Applies to every multi-tenant web application that
  supports per-tenant configuration.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the configuration store and confirm that every record is keyed
     by tenant in addition to setting name.
  2. Confirm that read and write access to a tenant's configuration is
     authorised against that tenant.
  3. Confirm that secrets and integration credentials are stored in a secrets
     manager with per-tenant paths, and that the configuration record holds a
     reference rather than the value.
  4. Confirm that configuration changes are audited with the tenant, the
     actor and the time.
  5. Confirm that no tenant secret appears in source control, build
     artefacts or logs.
- **Expected Result:** Configuration is tenant-scoped, access is
  tenant-authorised, secrets live in a secrets manager, and changes are
  audited.
- **Evidence:** The configuration schema, the access control configuration,
  the secrets manager paths and the audit log.
- **Remediation:** Re-key the configuration store by tenant, move secrets to
  a secrets manager with per-tenant paths, and add tenant authorisation and
  auditing to the configuration endpoints.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.1.2 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-007 Tenant Onboarding and Offboarding Are Secured

- **Requirement:** Provisioning a tenant creates the tenant's isolation
  artefacts (schema, namespace, dedicated resources) and a first administrator
  through a controlled, audited process, and deprovisioning removes the
  tenant's data, credentials and resources within a defined period, with
  verification that no tenant data remains in shared stores, caches, queues or
  backups beyond the retention period.
- **Security Objective:** A tenant that is removed leaves no data, credentials
  or resources behind, and a tenant that is added is isolated from the start.
- **Risk:** Offboarding that deletes the tenant record but leaves the data
  behind is a latent cross-tenant exposure: the next tenant to reuse an
  identifier, or an administrator with cross-tenant access, reaches the
  previous tenant's data. Onboarding that provisions a shared resource without
  a tenant discriminator starts the tenant's life with a boundary failure.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the onboarding procedure and confirm that isolation artefacts and
     the first administrator are created before the tenant is usable.
  2. Review the offboarding procedure and confirm that data, credentials,
     configuration and resources are removed or anonymised within the defined
     period.
  3. Confirm that offboarding is verified by checking shared stores, caches,
     queues, search indexes and object storage for residual tenant data.
  4. Confirm that backups are subject to the same retention period and that
     restored backups do not resurrect a deprovisioned tenant.
  5. Confirm that onboarding and offboarding actions are audited.
- **Expected Result:** Onboarding creates isolated artefacts before use, and
  offboarding removes all tenant data and resources within the defined period
  with verification.
- **Evidence:** The onboarding and offboarding procedures, the verification
  records and the audit log.
- **Remediation:** Add isolation artefact creation to onboarding, add a
  verified deletion step to offboarding covering every store and cache, and
  define and enforce the retention period for backups.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V14.2.7 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-MTARCH-008 Tenant Boundaries Are Enforced and Verified by Test

- **Requirement:** Cross-tenant access is prevented by an enforcement point
  that is exercised by an automated test suite covering read, write, update,
  delete and search operations across tenant boundaries, and the suite runs in
  continuous integration. A cross-tenant request returns `404 Not Found` or
  `403 Forbidden`, never the other tenant's data, and never a difference in
  response shape that discloses existence.
- **Security Objective:** The tenant boundary is proven by test, not by
  inspection, and a regression is caught before release.
- **Risk:** A boundary that is enforced but not tested is a boundary that
  holds until the next refactor. The more subtle failure is an enforcement
  that returns `403` for a present object and `404` for an absent one, which
  discloses existence to a tenant that should not know the object exists.
- **Applicability:** Applies to every multi-tenant web application.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Confirm that an automated test suite exercises cross-tenant read,
     write, update, delete and search operations.
  2. Confirm that the suite runs in continuous integration on every change.
  3. Confirm that a cross-tenant request returns `404 Not Found` (preferred)
     or `403 Forbidden` consistently, regardless of whether the object
     exists.
  4. Confirm that the response body, status code and timing do not disclose
     the existence of an object in another tenant.
  5. Confirm that the test suite is reviewed when a new tenant-scoped
     endpoint or data type is added.
- **Expected Result:** Cross-tenant operations are covered by automated tests
  in continuous integration, and a cross-tenant request returns a uniform
  `404 Not Found` or `403 Forbidden` with no existence disclosure.
- **Evidence:** The test suite, the continuous integration configuration and
  the test results.
- **Remediation:** Add cross-tenant tests for every tenant-scoped operation,
  run them in continuous integration, and normalise the response to `404 Not
  Found` (or `403 Forbidden`) with a uniform body and timing. Add a test
  review step to the change process for new tenant-scoped endpoints.
- **References:** OWASP ASVS v5.0.0, V8.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V8.3.2 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5,
  CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-MTARCH-001 | Tenant Context Is Established Early and Propagated Through the Request Lifecycle | Required | NOT-TESTED | | | | |
| WEB-MTARCH-002 | Tenant Resolution Is Authoritative and Not Controlled by the Client | Required | NOT-TESTED | | | | |
| WEB-MTARCH-003 | The Tenant Isolation Model Is Documented and Enforced | Required | NOT-TESTED | | | | |
| WEB-MTARCH-004 | Shared and Dedicated Resources Are Classified and Isolated | Required | NOT-TESTED | | | | |
| WEB-MTARCH-005 | Data Access Is Tenant-Scoped by Construction | Required | NOT-TESTED | | | | |
| WEB-MTARCH-006 | Tenant Configuration Is Isolated and Protected | Required | NOT-TESTED | | | | |
| WEB-MTARCH-007 | Tenant Onboarding and Offboarding Are Secured | Required | NOT-TESTED | | | | |
| WEB-MTARCH-008 | Tenant Boundaries Are Enforced and Verified by Test | Required | NOT-TESTED | | | | |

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

- OWASP Application Security Verification Standard v5.0.0 —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10 2025 — <https://top10.owasp.org/> — CC BY-SA 4.0
- NIST SP 800-53 Rev. 5 Release 5.2.0 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-63 Digital Identity Guidelines Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/63/3/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
