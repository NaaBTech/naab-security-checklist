# Role-Based Access Control Checklist

## Metadata

- **Checklist ID:** IAM-RBAC
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise IAM platforms, cloud IAM, Kubernetes, databases, and multi-tenant applications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Role-Based Access Control (RBAC) enforces least privilege by assigning permissions to well-defined functional roles
rather than individual user accounts. Poorly designed RBAC implementations suffer from role explosion, unchecked
wildcard permissions, toxic Segregation of Duties (SoD) combinations, broken object-level enforcement, and stale
permissions lingering in long-lived tokens after role removal.

This checklist specifies verifiable RBAC design, enforcement, tenant-isolation, and revocation controls aligned with
NIST SP 800-53 Rev. 5, OWASP ASVS v5.0.0 V8 (Authorization), and CIS Controls v8.1.

## 2. Scope

**In scope**

- Formal Role Catalog Mapping Job Functions to Minimum Entitlements (`IAM-RBAC-001`)
- Segregation of Duties Constraints Against Toxic Entitlement Combinations (`IAM-RBAC-002`)
- Server-Side Function and Object-Level Authorization Enforcement (`IAM-RBAC-003`)
- Prohibition of Unbounded Wildcard Permissions and Implicit Inheritance (`IAM-RBAC-004`)
- Cross-Tenant Isolation Boundaries in Role Assignments (`IAM-RBAC-005`)
- Near-Real-Time Role Revocation and Downstream Token Propagation Controls (`IAM-RBAC-006`)

**Out of scope**

- Dynamic contextual and attribute-based policies (see
  [Attribute-Based Access Control](attribute-based-access-control.md))
- Just-in-Time privileged role elevation (see [Privileged Access Management](privileged-access-management.md))
- Periodic entitlement recertification campaigns (see [Access Reviews](access-reviews.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-RBAC-001, IAM-RBAC-002, IAM-RBAC-003, IAM-RBAC-004:** Apply across all enterprise IAM directories, cloud
  accounts, custom applications, APIs, and internal administrative tools.
- **IAM-RBAC-005:** Applies to all multi-tenant SaaS platforms, multi-organization portals, and shared cloud tenants.
- **IAM-RBAC-006:** Applies to all systems enforcing RBAC via centralized directories, session stores, or JWT claims.

## 4. Prerequisites

- **Access required:** Read-only access to the enterprise role catalog, IAM/cloud policy definitions, application
  authorization middleware, and multi-tenant role-assignment tables.
- **Permissions:** Security Reader, IAM Auditor, and application source/configuration read access.
- **Preparation:** Obtain the documented RBAC role matrix, SoD conflict ruleset, and sample application authorization
  specifications.
- **Authorisation:** Verification must be performed with written authorization of system and application owners within
  the agreed scope.

### Verification safety

- Role catalog reviews, IAM policy exports, and static code/configuration inspections are passive and safe in production.
- Negative authorization tests (IDOR/BOLA probes, cross-tenant requests, and post-revocation token replay) MUST execute
  only in staging or non-production environments using dedicated test principals.

## 5. Security Checklist

### IAM-RBAC-001 Formal Role Catalog Mapping Job Functions to Minimum Entitlements

- **Requirement:** Organizations MUST maintain a formally documented RBAC role catalog mapping each business or
  engineering job function to the minimum set of permissions required to execute its duties. Ad-hoc direct user
  entitlement grants outside defined roles MUST be prohibited or tracked as time-bound exceptions.
- **Security Objective:** Institutionalize least privilege, prevent ad-hoc entitlement sprawl, and simplify onboarding and
  access governance.
- **Risk:** Direct per-user permission grants and undocumented bespoke roles rapidly accumulate unnecessary privileges
  that cannot be reasoned about or audited reliably.
- **Applicability:** All enterprise identity directories, SaaS platforms, cloud environments, and internal applications.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the enterprise RBAC catalog and verify each role documents an owner, business purpose, explicit permission
     list, and risk tier.
  2. Sample five engineering and operational roles across IdP/cloud/app systems and verify granted entitlements match
     documented job duties without legacy or unrelated permissions.
  3. Query cloud and application permission tables for direct user-level policy attachments outside role/group mappings.
- **Expected Result:** Every active role is cataloged with a named owner and minimal documented permissions; direct
  unmanaged user-to-permission bindings are absent or formally tracked as expiring exceptions.
- **Evidence:** Approved RBAC role catalog extract, sampled role-to-duty verification notes, and direct-grant audit.
- **Remediation:** Consolidate ad-hoc direct permissions into structured least-privilege roles, assign owners to all
  roles, and eliminate unused legacy roles.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6(1), AC-6(5) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>

### IAM-RBAC-002 Segregation of Duties Constraints Against Toxic Entitlement Combinations

- **Requirement:** Organizations MUST define and enforce Segregation of Duties (SoD) constraints preventing a single
  principal from holding conflicting entitlements across critical business or engineering workflows (such as initiating
  and approving payments, authoring code and approving production deployment, or administering IAM and deleting audit
  logs). Preventive SoD checks MUST block conflicting assignments at request time, or enforce documented compensating
  detective controls where business constraints prevent separation.
- **Security Objective:** Prevent fraud, unilateral unauthorized changes, and audit-trail tampering by single insiders.
- **Risk:** Toxic role combinations allow a single compromised account or malicious insider to execute and conceal
  fraudulent transactions, malicious releases, or security policy tampering.
- **Applicability:** Financial systems, CI/CD release pipelines, enterprise IAM/logging planes, and ERP platforms.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the documented SoD conflict matrix covering finance, engineering CI/CD, IAM administration, and audit logs.
  2. Inspect IGA/IdP entitlement request rules and directory memberships to check for active principals holding mutually
     exclusive roles:

     ```powershell
     Get-MgGroup -All | Where-Object { $_.DisplayName -match 'Audit|Security|IAM|Deploy' } |
       Select-Object Id,DisplayName
     ```

  3. Verify CI/CD branch protection and IAM logging roles enforce separation (e.g., PR authors cannot approve their own
     releases; IAM administrators lack log-deletion permissions).
- **Expected Result:** Preventive SoD rules block conflicting role assignments, and zero unapproved toxic combinations
  exist across sampled critical workflows.
- **Evidence:** SoD ruleset matrix, IGA preventive policy configuration, and cross-role conflict scan report.
- **Remediation:** Configure automated SoD conflict policies in the identity governance platform, split conflicting
  roles, and document time-bound compensating controls for unavoidable exceptions.
- **References:** NIST SP 800-53 Rev. 5, AC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>;
  OWASP ASVS v5.0.0-V8.2.1 — <https://asvs.owasp.org/>

### IAM-RBAC-003 Server-Side Function and Object-Level Authorization Enforcement

- **Requirement:** Applications and APIs MUST enforce RBAC authorization at a trusted server-side layer across every
  endpoint, enforcing function-level permissions, object-level ownership/ACL checks (mitigating BOLA/IDOR), and
  field-level read/write restrictions (mitigating BOPLA). Client-side UI hiding or client-supplied role parameters MUST
  NOT be relied upon for access decisions.
- **Security Objective:** Prevent horizontal privilege escalation (accessing other users' records) and vertical
  privilege escalation (invoking unauthorized administrative functions).
- **Risk:** Relying on hidden UI elements or unverified resource IDs allows attackers to invoke admin endpoints or
  enumerate arbitrary customer records via trivial HTTP parameter manipulation.
- **Applicability:** All web applications, backend APIs, GraphQL resolvers, and microservices.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backend API route registries and authorization middleware to confirm every non-public endpoint binds an
     explicit role/permission check and server-derived principal identity.
  2. Verify object-access queries scope database lookups by both target resource ID and authorized principal/ownership
     context, and restrict writable DTO/model fields by role.
  3. In staging, run automated API authorization tests attempting to invoke admin functions and read/modify another
     user's object ID using a low-privilege token; verify HTTP 403 rejection.
- **Expected Result:** Server-side authorization enforces function, object, and property restrictions uniformly across
  all endpoints, rejecting unauthorized horizontal and vertical access attempts.
- **Evidence:** Backend authorization middleware configuration, DTO field allowlist excerpt, and staging BOLA/BOPLA test
  results.
- **Remediation:** Enforce central deny-by-default authorization guards on all routes, bind data-layer queries to
  verified ownership/ACL predicates, and separate admin versus user request/response schemas.
- **References:** OWASP ASVS v5.0.0-V8.2.1, v5.0.0-V8.2.2, v5.0.0-V8.2.3, v5.0.0-V8.3.1 —
  <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-RBAC-004 Prohibition of Unbounded Wildcard Permissions and Implicit Inheritance

- **Requirement:** Application roles, cloud IAM policies, and Kubernetes RBAC manifests MUST NOT grant unbounded
  wildcard permissions (`*:*`, `Action: "*"`, `Resource: "*"`, or wildcard `verbs`) outside strictly isolated Tier-0
  break-glass or platform roles. Nested group inheritance chains MUST be explicit, bounded, and audited to prevent
  unintended privilege amplification.
- **Security Objective:** Eliminate hidden over-privileging caused by wildcard actions, unscoped resources, and opaque
  nested group memberships.
- **Risk:** Wildcard actions or deep nested AD/cloud groups silently grant read/write access to secrets, IAM policies,
  and production workloads far beyond a role's intended scope.
- **Applicability:** Cloud IAM policies, Kubernetes RBAC, enterprise directories, and application permission schemas.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan cloud IAM policies and Kubernetes ClusterRoles/Roles for wildcard actions, verbs, or resources on non-system
     roles:

     ```bash
     kubectl get clusterroles,roles -A -o json |
       jq '.items[] | select(.metadata.name | startswith("system:") | not) |
       select(.rules[]? | (.verbs[]? == "*") or (.resources[]? == "*")) | .metadata.name'
     ```

  2. Audit AWS IAM customer-managed policies and Azure custom role definitions for `"Action": "*"` or `"*"` in
     `AssignableScopes` / `Actions`.
  3. Inspect directory group nesting hierarchies for privileged groups to verify no unapproved low-trust groups are
     nested inside privileged parent groups.
- **Expected Result:** Non-system application and workload roles contain zero unbounded wildcards, and privileged
  group inheritance paths are flat, explicit, and audited.
- **Evidence:** Kubernetes and cloud IAM wildcard scan output plus privileged group-nesting tree audit.
- **Remediation:** Replace wildcard actions and resources with explicit verb/resource allowlists, flatten opaque nested
  groups, and block wildcard role creation via CI policy-as-code checks.
- **References:** NIST SP 800-53 Rev. 5, AC-6, AC-6(1) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V8.2.1 — <https://asvs.owasp.org/>

### IAM-RBAC-005 Cross-Tenant Isolation Boundaries in Role Assignments

- **Requirement:** Multi-tenant platforms and shared cloud organizations MUST strictly bind every role assignment to an
  explicit tenant or organization scope and enforce tenant-isolation checks at both the authorization layer and data
  tier. Shared role names or unscoped group claims MUST NEVER grant access across tenant boundaries.
- **Security Objective:** Prevent cross-tenant data leakage and lateral administrative access across customer or
  organizational environments.
- **Risk:** Unscoped role claims (such as `role: admin` without `tenant_id` validation) allow a tenant administrator in
  Tenant A to access or modify resources belonging to Tenant B.
- **Applicability:** Multi-tenant SaaS applications, shared Kubernetes clusters, and multi-org identity architectures.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect role-assignment models and JWT/session claims to verify every role binding pairs role name with an explicit
     verified `tenant_id` or `org_id` claim.
  2. Inspect API authorization middleware and database row-level security / query filters to confirm tenant context is
     enforced from the authenticated session rather than trustable query or path parameters alone.
  3. In staging, replay a valid Tenant A administrator token against Tenant B resource endpoints and confirm HTTP 403
     denial.
- **Expected Result:** Role bindings are strictly scoped per tenant, backend enforcement validates tenant boundaries on
  every operation, and cross-tenant probes fail unconditionally.
- **Evidence:** Role-binding schema excerpt, tenant middleware/RLS configuration, and staging cross-tenant denial log.
- **Remediation:** Refactor authorization models to bind roles to explicit `(principal_id, tenant_id, role_id)` tuples
  and enforce tenant-scoped row-level security or mandatory query predicates.
- **References:** OWASP ASVS v5.0.0-V8.4.1, v5.0.0-V8.2.2 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-RBAC-006 Near-Real-Time Role Revocation and Downstream Token Propagation Controls

- **Requirement:** When a user's role or entitlement is downgraded or revoked, authorization decisions MUST reflect the
  change immediately in stateful services, or within a bounded maximum SLA via short-lived access tokens, token
  revocation lists, or IdP revocation events. Where immediate enforcement in self-contained tokens is constrained,
  compensating alerting and action-reversal controls MUST be documented and active.
- **Security Objective:** Close the privilege-persistence window after role removal, demotion, or emergency suspension.
- **Risk:** Long-lived cached role claims inside JWTs allow a demoted or terminated user to continue exercising revoked
  administrative permissions until token expiration.
- **Applicability:** All RBAC-enforcing applications, microservices using JWT claims, and IdP-federated services.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect access token lifetimes (`exp`) and caching TTLs for services relying on embedded role/group claims in JWTs.
  2. Verify whether sensitive endpoints perform live authorization lookups, token introspection, or consume IdP
     Continuous Access Evaluation / revocation signals upon role removal.
  3. In staging, remove an administrative role from a test user holding an active session and measure elapsed time
     until administrative API requests return HTTP 403.
- **Expected Result:** Role revocations take effect immediately for sensitive operations or within short bounded token
  TTLs (<=5–15 minutes) supported by revocation/CAE signaling.
- **Evidence:** Token lifetime and cache TTL configuration, revocation handler documentation, and staging latency test
  log.
- **Remediation:** Shorten access token lifetimes, query authoritative authorization state for high-risk actions, and
  subscribe resource servers to IdP revocation or Continuous Access Evaluation events.
- **References:** OWASP ASVS v5.0.0-V7.4.2, v5.0.0-V8.3.2 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-2(4), AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-RBAC-001 | Formal Role Catalog Mapping Job Functions to Minimum Entitlements | Required | `NOT-TESTED` | | | | |
| IAM-RBAC-002 | Segregation of Duties Constraints Against Toxic Entitlement Combinations | Required | `NOT-TESTED` | | | | |
| IAM-RBAC-003 | Server-Side Function and Object-Level Authorization Enforcement | Required | `NOT-TESTED` | | | | |
| IAM-RBAC-004 | Prohibition of Unbounded Wildcard Permissions and Implicit Inheritance | Required | `NOT-TESTED` | | | | |
| IAM-RBAC-005 | Cross-Tenant Isolation Boundaries in Role Assignments | Required | `NOT-TESTED` | | | | |
| IAM-RBAC-006 | Near-Real-Time Role Revocation and Downstream Token Propagation Controls | Recommended | `NOT-TESTED` | | | | |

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
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
