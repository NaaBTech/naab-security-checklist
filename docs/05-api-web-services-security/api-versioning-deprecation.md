# API Versioning and Deprecation Security Checklist

## Metadata

- **Checklist ID:** API-VERSION
- **Domain:** 05 · API & Web Services Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Public, partner, and internal APIs and web services
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

APIs evolve continuously to meet changing business requirements, introduce security improvements, and deprecate vulnerable or
inefficient patterns. However, uncontrolled or uncoordinated API updates introduce severe operational and security risks: breaking changes
can disrupt client integrations, while maintaining legacy endpoints indefinitely leads to "zombie" APIs that run vulnerable, unpatched code
without security monitoring. Establishing a structured, predictable API versioning and deprecation lifecycle is essential for sustaining
both service stability and security posture.

Standardized HTTP lifecycle signaling enables machine-readable communication of deprecation and sunset schedules. Using RFC 9745
(The Deprecation HTTP Response Header Field) and RFC 8594 (The Sunset HTTP Header Field), API providers can programmatically signal to
clients that an endpoint is slated for retirement and advertise its precise decommissioning date. Combined with immutable versioning
contracts, clear consumer SLAs, automated backward compatibility checks, and clean HTTP 410 retirement, organizations maintain modern,
defensible API ecosystems.

This checklist establishes mandatory and recommended controls for designing, managing, deprecating, and retiring API versions. It aligns
with OWASP API Security Top 10 (2023) API9:2023 (Improper Inventory Management), OWASP ASVS v5.0.0, and authoritative IETF standards
including RFC 8594, RFC 9745, and RFC 9110.

## 2. Scope

**In scope**

- Selection and enforcement of an explicit, immutable API versioning scheme.
- Machine-readable deprecation signaling using RFC 9745 `Deprecation` and `Link` headers.
- Structured sunset date notification using RFC 8594 `Sunset` headers.
- Deprecation governance, migration window SLAs, and consumer notification workflows.
- Definitive decommissioning and routing retirement with HTTP `410 Gone`.
- Automated backward compatibility testing and breaking change detection in CI/CD.

**Out of scope**

- General API inventory management and shadow API discovery are addressed in
- [`api-inventory-exposure.md`](api-inventory-exposure.md).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

A secure API versioning lifecycle consists of distinct architectural stages:

1. **Version Immutability:** Once an API version (e.g., `/v1`) is published in production, its contract is immutable. Non-breaking
   additions (e.g., adding an optional response property) are permissible within a version, but breaking changes (e.g., removing a field,
   changing a property type, altering authentication requirements) mandate publishing a new major version (e.g., `/v2`).
2. **Deprecation Phase (RFC 9745):** When an API version is superseded, it enters the deprecation phase. The endpoint continues to
   operate normally but emits the `Deprecation` header and related `Link` headers pointing to migration documentation.
3. **Sunset Phase (RFC 8594):** The API provider advertises the scheduled retirement date via the `Sunset` header. This allows client
   systems to monitor sunset timelines and automate alerts before service cutoff.
4. **Retirement and Decommissioning:** On the announced sunset date, traffic routing to the legacy backend is terminated.
   The gateway returns HTTP `410 Gone`, ensuring clients receive notice that the resource is permanently unavailable.

## 4. Prerequisites

- **Access required:** Read access to API gateway definitions, service configuration,
  authentication/validation middleware, and OpenAPI/GraphQL schemas.
- **Permissions:** Read-only access to staging or test API endpoints and configuration repositories.
- **Preparation:** Confirm endpoint inventory and coordinate test traffic windows with API service
  owners.
- **Authorisation:** Verification must be executed by, or with written authorization of, the API and
  platform owners within agreed scope.

Evaluating API versioning and deprecation controls combines static contract analysis and automated header verification:

- **Version Contract Verification:** Audit OpenAPI specifications across git history to ensure published versions never introduced
  breaking schema modifications without a version bump.
- **Header Conformance Testing:** Query deprecated endpoints and inspect HTTP response headers for exact RFC 9745 `Deprecation` and
  RFC 8594 `Sunset` syntax and valid date formats.
- **Documentation Link Validation:** Verify that `Link` headers with `rel="deprecation"` resolve to active, authenticated migration
  guidance.
- **Retirement Probing:** Query retired endpoints to confirm they return HTTP `410 Gone` and that underlying backend containers or
  routes have been completely decommissioned.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### API-VERSION-001 Explicit and Immutable API Versioning Strategy

- **Requirement:** All public, partner, and internal APIs MUST adopt an explicit, documented versioning strategy (such as URI path
  versioning `/v1/`, custom media type negotiation `application/vnd.company.v1+json`, or custom request headers). Once an API version
  is published to production, its schema contract MUST be immutable. Breaking changes (including removing fields, renaming properties,
  changing data types, adding required request parameters, or tightening validation rules) MUST NOT be introduced into an existing version;
  breaking changes MUST be released exclusively under a new major version identifier.
- **Security Objective:** Guarantee contract predictability and prevent breaking changes from crashing client applications or bypassing
  client-side security validations.
- **Risk:** Introducing unversioned breaking changes causes widespread client outages and forces developers into rushed emergency fixes
  that frequently bypass standard code review, testing, and security checks.
- **Applicability:** All public, partner, and internal APIs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the API architecture documentation and endpoint URLs to identify the versioning mechanism.
  2. Review Git commit history for published API versions to check for schema modifications.
  3. Run automated contract diff tools to ensure that no existing fields were deleted or types modified within a single version.
  4. Send requests to endpoints without version identifiers and verify that the gateway enforces version specification.
- **Expected Result:** API endpoints implement explicit versioning, and published versions remain strictly immutable.
- **Evidence:** OpenAPI contract version diff logs and architectural API guidelines.
- **Remediation:** Enforce URI path or content-negotiation versioning globally, and configure CI/CD contract linting to block any pull
  request that introduces breaking changes to existing version contracts.
- **References:** OpenAPI Specification v3.1.0 — <https://spec.openapis.org/oas/v3.1.0>

### API-VERSION-002 Standardized Deprecation Signaling via RFC 9745

- **Requirement:** When an API version, endpoint, or resource representation is marked for deprecation, the API gateway or backend
  service MUST include the standardized `Deprecation` HTTP response header (RFC 9745) on all responses from that endpoint. The
  header value MUST be a Date Structured Field (RFC 8941): an `@` followed by Unix epoch seconds (e.g.,
  `Deprecation: @1688169599`) indicating the date of deprecation. An HTTP-date or a bare boolean is not valid RFC 9745 syntax.
  Responses containing a `Deprecation` header SHOULD also include an accompanying `Link` header with `rel="deprecation"`
  (and optionally `rel="successor-version"`) referencing human-readable or machine-readable migration documentation.
- **Security Objective:** Provide standardized, machine-readable notification of API deprecation, enabling automated client tooling
  to detect obsolete dependencies and initiate migration workflows.
- **Risk:** Without standardized deprecation headers, API consumers remain unaware that they are integrating against deprecated endpoints
  until unexpected service termination occurs, or until unmaintained code paths develop security vulnerabilities.
- **Applicability:** All deprecated API versions, endpoints, or features.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query an endpoint officially marked as deprecated in the API catalog.
  2. Inspect HTTP response headers to confirm the presence of `Deprecation` in valid RFC 9745 format (an `@` followed by
     Unix epoch seconds).
  3. Where a `Link` header with `rel="deprecation"` is present, verify the URL resolves to migration documentation.
  4. Confirm that the response body continues to return valid business data without functional degradation during the deprecation window.
- **Expected Result:** Deprecated endpoints return RFC 9745 `Deprecation` headers and valid migration links on every response.
- **Evidence:** HTTP response transcripts showing RFC 9745 headers on deprecated endpoints.
- **Remediation:** Configure API gateway routing policies to inject `Deprecation` and `Link` headers dynamically on all routes matching
  deprecated API version paths.
- **References:** IETF RFC 9745 — <https://www.rfc-editor.org/info/rfc9745>; IETF RFC 9110 —
  <https://www.rfc-editor.org/info/rfc9110>

### API-VERSION-003 Standardized Sunset Date Signaling via RFC 8594

- **Requirement:** When a definitive decommission date is established for a deprecated API version or endpoint, the API platform MUST
  include the standardized `Sunset` HTTP response header (RFC 8594) on all responses from that endpoint. The `Sunset` header value
  MUST be formatted as an HTTP-date in GMT (e.g., `Sunset: Wed, 31 Dec 2026 23:59:59 GMT`). API providers MUST ensure the advertised
  sunset date provides adequate lead time in accordance with established organizational service level agreements (SLAs).
- **Security Objective:** Communicate an immutable, machine-readable cutoff deadline to API consumers, enabling automated tracking of
  upcoming service retirements.
- **Risk:** Without explicit sunset dates, consumers defer migration indefinitely, forcing providers to sustain vulnerable legacy code
  paths or execute abrupt, disruptive shutdowns.
- **Applicability:** All deprecated API endpoints with an established decommissioning timeline.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query an endpoint scheduled for retirement.
  2. Inspect HTTP response headers to verify the presence of the `Sunset` header.
  3. Validate that the date format strictly conforms to IMF-fixdate (RFC 9110, e.g., `Sun, 01 Nov 2026 00:00:00 GMT`).
  4. Verify that the date matches the officially published decommissioning date in developer documentation.
- **Expected Result:** Endpoints scheduled for decommissioning emit valid RFC 8594 `Sunset` headers matching documented retirement plans.
- **Evidence:** HTTP response header captures containing valid `Sunset` headers across scheduled endpoints.
- **Remediation:** Add gateway transformation rules to inject `Sunset: <HTTP-date>` on all endpoints scheduled for retirement.
- **References:** IETF RFC 8594 — <https://www.rfc-editor.org/info/rfc8594>; IETF RFC 9110,
  Section 5.6.7 — <https://www.rfc-editor.org/info/rfc9110>

### API-VERSION-004 Deprecation Governance, SLA, and Consumer Communication

- **Requirement:** Organizations MUST maintain a formal API Deprecation and Lifecycle Policy that governs the timeline and communication
  obligations for deprecating services. The policy MUST define minimum notification windows before sunsetting (recommended: minimum
  6 months for internal APIs, 12 months for partner and public APIs). In addition to HTTP response headers, providers MUST actively notify
  registered API consumers via direct communication channels (email, developer portal notifications, webhook advisories) and track
  consumption telemetry to monitor migration progress.
- **Security Objective:** Ensure structured migration governance, minimizing business disruption and eliminating abandoned, unmonitored
  API dependencies.
- **Risk:** Ad-hoc deprecation without formal SLAs leads to broken integrations, partner disputes, and intense organizational pressure
  to keep unpatched, insecure legacy endpoints alive indefinitely.
- **Applicability:** All API product management and engineering teams publishing shared APIs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the published organizational API Deprecation Policy for defined minimum notification windows and SLA timelines.
  2. Inspect API management analytics to verify that usage of deprecated endpoints is actively tracked by client identity.
  3. Review audit logs to verify that outbound notifications were dispatched to active consumers of deprecated versions.
  4. Confirm that high-volume consumers who have not migrated receive targeted outreach prior to sunset deadlines.
- **Expected Result:** Formal deprecation policies are enforced, migration windows meet minimum SLAs, and consumer outreach is tracked.
- **Evidence:** Published API lifecycle policy documents, consumer notification logs, and deprecation analytics dashboards.
- **Remediation:** Establish and publish an API Deprecation SLA, and configure API gateway analytics to generate monthly reports on
  remaining active clients on deprecated endpoints.
- **References:** NIST SP 800-161, RA-3 — <https://csrc.nist.gov/pubs/sp/800/161/final>

### API-VERSION-005 Definitive Retirement and HTTP 410 Gone Decommissioning

- **Requirement:** Upon reaching the scheduled sunset date, obsolete API versions and endpoints MUST be definitively retired and removed
  from active routing. Requests to retired endpoints MUST return HTTP `410 Gone` (or `404 Not Found` if the endpoint route is completely
  removed from gateway configuration). The response body MUST provide a structured message indicating the version is permanently retired
  and referencing current documentation. Backend microservices, database connections, and compute resources supporting the retired
  version MUST be completely decommissioned to eliminate zombie attack surfaces.
- **Security Objective:** Permanently terminate obsolete code paths, preventing unmaintained and vulnerable legacy versions from remaining
  accessible to attackers.
- **Risk:** Leaving retired endpoints running without maintenance creates "zombie APIs" that lack current security controls, modern
  rate limiting, and authentication patches, serving as easy entry points for attackers.
- **Applicability:** All retired or decommissioned API endpoints and services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Identify endpoints that have passed their announced sunset date.
  2. Send requests to the retired endpoints using both valid and invalid credentials.
  3. Verify that the API gateway consistently returns HTTP `410 Gone` (or `404 Not Found`).
  4. Verify that no backend database queries or microservice calls are executed when retired routes are invoked.
  5. Audit cloud infrastructure to confirm that legacy backend containers, virtual machines, and databases have been decommissioned.
- **Expected Result:** Retired endpoints return HTTP 410 Gone; underlying backend infrastructure is decommissioned.
- **Evidence:** HTTP response logs confirming HTTP 410 on retired endpoints, and infrastructure decommissioning change tickets.
- **Remediation:** Remove obsolete routes from API gateway upstreams and configure an edge mock policy returning HTTP 410 with migration
  links, followed by decommissioning backend server instances.
- **References:** IETF RFC 9110, Section 15.5.11 — <https://www.rfc-editor.org/info/rfc9110>; OWASP API
  Security Top 10 (2023), API9:2023 — <https://api-security.owasp.org/>

### API-VERSION-006 Automated Backward Compatibility and Contract Drift Verification

- **Requirement:** Continuous integration (CI/CD) pipelines MUST execute automated contract diffing tools (e.g., OpenAPI diff,
  Optic, or Buf for Protobuf) on every pull request modifying API schemas or controllers. The automated gate MUST assert that modifications
  to an existing API version do not introduce breaking changes (such as field removals, altered response types, newly mandatory request
  parameters, or changed error codes). Pull requests introducing breaking changes without incrementing the major version identifier
  MUST be blocked automatically.
- **Security Objective:** Prevent unintentional breaking changes and schema regressions from reaching staging and production environments.
- **Risk:** Undetected breaking changes cause sudden client failures, data parsing errors, and emergency hotfixes that compromise
  system stability and bypass change management reviews.
- **Applicability:** All software repositories and CI/CD pipelines producing or modifying API endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions for automated schema diffing and backward compatibility test steps.
  2. Create a test pull request introducing a deliberate breaking change (e.g., deleting a field from an existing v1 response schema).
  3. Verify that the CI/CD pipeline flags the breaking change and blocks pull request merge.
  4. Modify the pull request to release the change under a new version (`/v2/`) and verify that the build succeeds.
- **Expected Result:** CI/CD automatically detects and blocks breaking changes to existing version contracts.
- **Evidence:** CI/CD pipeline configuration files and build execution logs demonstrating breaking change rejection.
- **Remediation:** Integrate OpenAPI diff tools (e.g., `oasdiff` or `@openapitools/openapi-diff`) into pull request verification jobs,
  configuring them to fail builds on any breaking change detected within an existing major version.
- **References:** OpenAPI Specification v3.1.0 — <https://spec.openapis.org/oas/v3.1.0>; NIST SP 800-218,
  PW.7 — <https://csrc.nist.gov/pubs/sp/800/218/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| API-VERSION-001 | Explicit and Immutable API Versioning Strategy | Required | NOT-TESTED | | | | |
| API-VERSION-002 | Standardized Deprecation Signaling via RFC 9745 | Required | NOT-TESTED | | | | |
| API-VERSION-003 | Standardized Sunset Date Signaling via RFC 8594 | Required | NOT-TESTED | | | | |
| API-VERSION-004 | Deprecation Governance, SLA, and Consumer Communication | Recommended | NOT-TESTED | | | | |
| API-VERSION-005 | Definitive Retirement and HTTP 410 Gone Decommissioning | Required | NOT-TESTED | | | | |
| API-VERSION-006 | Automated Backward Compatibility and Contract Drift Verification | Required | NOT-TESTED | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- OpenAPI Specification (3.1.0) — <https://spec.openapis.org/oas/v3.1.0> — Apache-2.0
- IETF The Deprecation HTTP Response Header Field (RFC 9745) (RFC 9745) —
  <https://www.rfc-editor.org/info/rfc9745> — IETF-TRUST-LEGAL
- IETF HTTP Semantics (RFC 9110) — <https://www.rfc-editor.org/info/rfc9110> — IETF-TRUST-LEGAL
- IETF The Sunset HTTP Header Field (RFC 8594) (RFC 8594) — <https://www.rfc-editor.org/info/rfc8594> —
  IETF-TRUST-LEGAL
- Cybersecurity Supply Chain Risk Management Practices (1) — <https://csrc.nist.gov/pubs/sp/800/161/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP API Security Top 10 (2023) — <https://api-security.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
