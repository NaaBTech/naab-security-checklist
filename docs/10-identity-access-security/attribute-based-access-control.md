# Attribute-Based Access Control Checklist

## Metadata

- **Checklist ID:** IAM-ABAC
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Policy engines (OPA, Cedar, XACML), Zero Trust Conditional Access, APIs, and microservices
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Attribute-Based Access Control (ABAC) evaluates dynamic relationships between subject attributes, resource
classifications, action semantics, and environmental context—such as device posture, network origin, and risk score—to
render fine-grained Zero Trust authorization decisions. When policy engines trust unverified client headers, fail open
on unreachable decision services, or lose originating user context across microservice hops, ABAC policies can be
silently bypassed.

This checklist defines verifiable controls for PDP/PEP separation, trusted attribute provenance, fine-grained resource
and field policies, contextual risk evaluation, policy-as-code testing, and subject propagation aligned with NIST SP
800-207, NIST SP 800-53 Rev. 5, OWASP ASVS v5.0.0, and IETF RFC 9700.

## 2. Scope

**In scope**

- Authoritative Policy Decision Point and Policy Enforcement Point Architecture (`IAM-ABAC-001`)
- Cryptographically Verified Subject, Resource, and Environment Attributes (`IAM-ABAC-002`)
- Fine-Grained Data Classification and Field-Level Policy Enforcement (`IAM-ABAC-003`)
- Contextual Risk and Device Posture Conditional Access Policies (`IAM-ABAC-004`)
- Policy-as-Code Version Control, Automated Unit Testing, and Peer Review (`IAM-ABAC-005`)
- Originating Subject Identity Preservation Across Multi-Hop Service Calls (`IAM-ABAC-006`)

**Out of scope**

- Static functional role catalogs and Segregation of Duties (see
  [Role-Based Access Control](role-based-access-control.md))
- Initial authentication factor verification (see
  [Multi-Factor Authentication](multi-factor-authentication.md))
- API gateway rate limiting and schema validation (see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-ABAC-001, IAM-ABAC-002, IAM-ABAC-004:** Apply across Zero Trust Conditional Access engines, cloud ABAC tag
  policies, and API/microservice authorization layers implementing attribute-driven decisions.
- **IAM-ABAC-003:** Applies to applications handling multi-classification records or field-level privacy/confidentiality
  rules.
- **IAM-ABAC-005:** Applies wherever ABAC policies are authored in Rego, Cedar, XACML, or declarative Conditional Access
  code.
- **IAM-ABAC-006:** Applies to distributed microservice architectures and APIs performing multi-hop downstream calls on
  behalf of an authenticated user.

## 4. Prerequisites

- **Access required:** Read-only access to PDP policy repositories (OPA Rego, Cedar, Conditional Access JSON), PEP
  gateway/sidecar configurations, and CI/CD policy test pipelines.
- **Permissions:** Security Reader, Policy Repository Read, and staging test execution permissions.
- **Preparation:** Obtain the authorization architecture diagram documenting all Policy Information Points (PIPs), PDPs,
  and PEPs, plus the documented attribute taxonomy.
- **Authorisation:** Verification must be performed with written authorization of system and application owners within
  the agreed assessment boundary.

### Verification safety

- Policy repository reviews, CI test log inspections, and PDP/PEP configuration checks are passive read-only tasks.
- Fail-closed probes, spoofed-header tests, and simulated untrusted-device tests MUST run solely in staging or
  non-production environments.

## 5. Security Checklist

### IAM-ABAC-001 Authoritative Policy Decision Point and Policy Enforcement Point Architecture

- **Requirement:** Environments implementing ABAC MUST separate Policy Decision Points (PDPs, such as OPA, Cedar, or
  centralized authorization engines) from service-layer Policy Enforcement Points (PEPs). Every PEP MUST enforce a
  strict default-deny posture and MUST fail closed (denying access) if the PDP is unreachable, times out, or returns an
  indeterminate policy error.
- **Security Objective:** Ensure consistent, auditable authorization evaluation across heterogeneous services with zero
  fail-open bypasses during policy-engine outages.
- **Risk:** Fail-open PEP fallback logic or fragmented authorization logic duplicated across services permits silent
  access during transient PDP failures or policy drift.
- **Applicability:** All ABAC-protected APIs, service meshes, cloud resource planes, and Zero Trust gateways.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the authorization architecture diagram and PEP middleware/sidecar configurations (Envoy ext_authz, OPA
     middleware, API gateway authorizers) to confirm explicit PDP integration.
  2. Inspect PEP configuration flags for fail-closed behavior (`failure_mode_allow: false` in Envoy ext_authz or
     equivalent):

     ```bash
     kubectl get envoyfilters -A -o yaml | Select-String -Pattern "failure_mode_allow"
     ```

  3. In staging, temporarily block PEP connectivity to the PDP (or inject a policy evaluation error) and verify requests
     return HTTP 403 or 503 denial rather than passing through.
- **Expected Result:** PEPs enforce explicit default-deny decisions from authoritative PDPs and fail closed during
  decision-engine outages or evaluation errors.
- **Evidence:** Authorization architecture diagram, PEP fail-closed configuration excerpt, and staging failure-mode
  denial test output.
- **Remediation:** Configure `failure_mode_allow: false` (or equivalent strict deny-on-error) across all PEPs, remove
  bypassable fallback code paths, and deploy resilient local PDP sidecars with signed bundle caching.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V8.3.1 — <https://asvs.owasp.org/>

### IAM-ABAC-002 Cryptographically Verified Subject, Resource, and Environment Attributes

- **Requirement:** All subject, resource, and environmental attributes evaluated by ABAC policies (such as `department`,
  `clearance`, `tenant_id`, `owner_id`, resource classification tags, and device posture) MUST originate from
  cryptographically signed tokens or trusted backend Policy Information Points (PIPs). Client-supplied HTTP headers,
  query parameters, or mutable resource tags modifiable by untrusted subjects MUST NEVER be trusted in policy decisions.
- **Security Objective:** Prevent attribute spoofing and tag-manipulation privilege escalation against ABAC policies.
- **Risk:** If a policy grants access when `resource.owner == request.headers.get("X-User-Dept")` or trusts tags
  editable by developers, attackers trivially forge headers or re-tag resources to bypass authorization.
- **Applicability:** All ABAC policy engines, cloud tag-based IAM policies, and microservice authorization filters.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review documented attribute sources in the ABAC specification and trace every policy input variable to its Policy
     Information Point or signed token claim.
  2. Inspect cloud IAM tag-based ABAC policies (`aws:ResourceTag`, `aws:PrincipalTag`) to confirm non-admin principals
     lack permission to modify authorization-relevant tags on themselves or restricted resources.
  3. Inspect API gateway and PEP header-sanitization rules to confirm internal identity/attribute headers (e.g.,
     `X-User-Attributes`) are stripped at ingress and populated solely from verified tokens.
- **Expected Result:** All ABAC decision inputs derive from verified IdP claims, authoritative directories, or
  protected resource metadata; untrusted principals cannot forge attributes or tags.
- **Evidence:** Attribute provenance matrix, cloud tag-modification IAM restriction check, and ingress header-stripping
  configuration.
- **Remediation:** Strip untrusted identity/attribute headers at ingress gateways, restrict `TagResource`/`UntagResource`
  permissions via SCPs or IAM boundaries, and resolve sensitive subject attributes strictly from authoritative PIPs.
- **References:** OWASP ASVS v5.0.0-V8.1.1, v5.0.0-V8.1.3, v5.0.0-V8.3.1 — <https://asvs.owasp.org/>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  NIST SP 800-53 Rev. 5, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-ABAC-003 Fine-Grained Data Classification and Field-Level Policy Enforcement

- **Requirement:** Applications handling mixed-sensitivity data MUST document and enforce ABAC rules covering both
  record-level access and field-level read/write restrictions based on resource classification, ownership, and workflow
  state (e.g., preventing modification of approved records or hiding PII fields from support roles).
- **Security Objective:** Prevent unauthorized data disclosure or tampering across individual objects and sensitive fields
  within an otherwise accessible API resource.
- **Risk:** Coarse endpoint-level authorization exposes sensitive attributes (compensation, PII, approval status) to
  partially authorized roles or permits unauthorized state transitions on locked records.
- **Applicability:** Applications managing regulated, confidential, or multi-state business records.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review authorization documentation to verify field-level and state-dependent rules are explicitly specified for
     sensitive resources.
  2. Inspect ABAC policy rules (OPA partial evaluation, Cedar schema/policies, or GraphQL/ORM field resolvers) to verify
     sensitive fields are masked or denied unless subject attributes satisfy policy conditions.
  3. In staging, query and attempt to patch restricted fields and locked-state records with a standard user token; verify
     redaction on read and rejection on write.
- **Expected Result:** Record-level and field-level ABAC rules accurately restrict read and write operations according to
  classification, ownership, and object state.
- **Evidence:** Authorization rule specification, policy engine field-filtering rules, and staging read/write test logs.
- **Remediation:** Implement field-level policy enforcement in the PDP/serialization layer and add state-transition
  guards checking both resource state and subject attributes prior to persistence.
- **References:** OWASP ASVS v5.0.0-V8.1.2, v5.0.0-V8.2.2, v5.0.0-V8.2.3 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-3, AC-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-ABAC-004 Contextual Risk and Device Posture Conditional Access Policies

- **Requirement:** Authorization and Conditional Access policies MUST evaluate documented environmental and contextual
  attributes—including device compliance/EDR posture, network risk, impossible travel, and session risk level—to
  dynamically allow, require step-up authentication, or deny access both at session establishment and during active
  sessions.
- **Security Objective:** Enforce Zero Trust adaptive access so compromised endpoints or anomalous sessions cannot access
  enterprise resources even with valid credentials.
- **Risk:** Credential-only access policies allow attackers operating from unmanaged devices or anomalous infrastructure
  to exfiltrate data freely once initial login succeeds.
- **Applicability:** Enterprise Conditional Access planes, Zero Trust Network Access (ZTNA), and sensitive applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review documented contextual authorization policies specifying evaluated environmental attributes, risk thresholds,
     and resulting actions (allow, MFA step-up, block).
  2. Query IdP Conditional Access policies to verify rules enforce device compliance (`compliantDevice` / EDR health) and
     session/user risk thresholds across enterprise applications:

     ```powershell
     Get-MgIdentityConditionalAccessPolicy -All |
       Select-Object DisplayName,State,@{N='Grant';E={$_.GrantControls.BuiltInControls}},
       @{N='SignInRisk';E={$_.Conditions.SignInRiskLevels}}
     ```

  3. Verify ZTNA/PEP gateways re-evaluate device posture continuously rather than trusting stale login-time posture.
- **Expected Result:** Contextual Conditional Access policies actively block non-compliant devices and high-risk
  sessions and trigger step-up authentication on medium-risk events.
- **Evidence:** Conditional Access policy export, contextual risk matrix documentation, and MDM/EDR posture signal sync
  check.
- **Remediation:** Enable IdP risk-based Conditional Access, integrate MDM/EDR device compliance telemetry into access
  policies, and configure ZTNA gateways to challenge or terminate sessions when posture degrades.
- **References:** OWASP ASVS v5.0.0-V8.1.4, v5.0.0-V8.2.4, v5.0.0-V8.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### IAM-ABAC-005 Policy-as-Code Version Control, Automated Unit Testing, and Peer Review

- **Requirement:** ABAC policies (including Rego, Cedar, XACML, and Conditional Access JSON) MUST be managed as
  version-controlled code with mandatory peer review and automated CI unit tests covering both positive (expected allow)
  and negative (expected deny) authorization scenarios prior to production deployment.
- **Security Objective:** Prevent unintended policy regressions, syntax bugs, or overly permissive logic changes from
  exposing protected resources.
- **Risk:** Unreviewed manual edits in production policy consoles frequently introduce subtle logic inversions (such as
  unintended allow-all rules) that go unnoticed until exploited.
- **Applicability:** All teams authoring Rego, Cedar, XACML, or declarative Conditional Access policies.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the policy repository and branch protection rules to verify policy bundles require pull-request peer review
     (including security review for high-impact policies) before merge.
  2. Inspect CI/CD workflows to confirm automated policy unit tests execute on every change:

     ```bash
     opa test policies/ --verbose
     ```

  3. Verify the test suite includes explicit negative test cases confirming unauthorized subjects, wrong tenants, and
     missing attributes are denied.
- **Expected Result:** Policy definitions reside in version control under peer-reviewed protected branches, and CI blocks
  merges if any positive or negative authorization test fails.
- **Evidence:** Branch protection settings, CI workflow YAML excerpt, and recent `opa test` or Cedar validation run log.
- **Remediation:** Store all ABAC and Conditional Access policies in Git, implement comprehensive positive/negative test
  fixtures, and enforce automated CI test gates before bundle publication.
- **References:** NIST SP 800-53 Rev. 5, CM-3, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V8.1.1 — <https://asvs.owasp.org/>

### IAM-ABAC-006 Originating Subject Identity Preservation Across Multi-Hop Service Calls

- **Requirement:** When a backend service calls downstream services on behalf of an end user, authorization at downstream
  resource servers SHOULD evaluate the originating subject's verified identity and permissions (via user-scoped token
  exchange or cryptographically attested delegation claims) rather than relying solely on a broad machine-to-machine
  service account token.
- **Security Objective:** Prevent "confused deputy" privilege escalation where an intermediate microservice accesses data
  the calling user is not authorized to view.
- **Risk:** If Service A calls Service B using Service A's privileged machine token without preserving the end user's
  `sub` and scopes, any user able to trigger Service A inherits Service A's full data access.
- **Applicability:** Multi-hop microservice topologies, API aggregators, and agentic/workflow backends acting for users.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review service-to-service architecture diagrams and token-propagation patterns across multi-hop API calls.
  2. Inspect downstream service authorization logic to verify access decisions evaluate the originating user's `sub`,
     `scope`, or OAuth Token Exchange (`act` / `may_act`) claims rather than only the caller service's identity.
  3. In staging, send a request through an upstream service using a low-privilege user token targeting a restricted
     downstream record and verify the downstream service denies access.
- **Expected Result:** Downstream services evaluate originating end-user authorization context across multi-hop calls and
  prevent confused-deputy privilege escalation.
- **Evidence:** Token propagation architecture specification, downstream authorization code excerpt, and staging
  confused-deputy denial test log.
- **Remediation:** Adopt OAuth 2.0 Token Exchange (RFC 8693 pattern) or signed user-context propagation alongside mTLS
  service identity, and update downstream PDPs to authorize against the originating user claims.
- **References:** OWASP ASVS v5.0.0-V8.3.3 — <https://asvs.owasp.org/>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  IETF OAuth 2.0 Security BCP (RFC 9700) — <https://www.rfc-editor.org/info/rfc9700>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-ABAC-001 | Authoritative Policy Decision Point and Policy Enforcement Point Architecture | Required | `NOT-TESTED` | | | | |
| IAM-ABAC-002 | Cryptographically Verified Subject, Resource, and Environment Attributes | Required | `NOT-TESTED` | | | | |
| IAM-ABAC-003 | Fine-Grained Data Classification and Field-Level Policy Enforcement | Recommended | `NOT-TESTED` | | | | |
| IAM-ABAC-004 | Contextual Risk and Device Posture Conditional Access Policies | Required | `NOT-TESTED` | | | | |
| IAM-ABAC-005 | Policy-as-Code Version Control, Automated Unit Testing, and Peer Review | Recommended | `NOT-TESTED` | | | | |
| IAM-ABAC-006 | Originating Subject Identity Preservation Across Multi-Hop Service Calls | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-207 Zero Trust Architecture — <https://csrc.nist.gov/pubs/sp/800/207/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- IETF OAuth 2.0 Security Best Current Practice (RFC 9700 / BCP 240) — <https://www.rfc-editor.org/info/rfc9700> —
  IETF Trust Legal Provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
