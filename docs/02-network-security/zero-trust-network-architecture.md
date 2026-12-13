# Zero Trust Network Architecture

## Metadata

- **Checklist ID:** NET-ZTNA
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Annual
- **Applicable Environments:** Environments that have adopted, or are adopting, a Zero Trust architecture
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Zero Trust is a set of architectural principles, not a product. NIST SP 800-207 defines it
as removing the implicit trust based on network location, and requires that authentication
and authorisation be performed explicitly for every access request.

This checklist verifies that the environment has actually adopted those principles in its
network design. It is deliberately separate from
[Network Architecture Security](network-architecture.md), which verifies the general
architecture, because a Zero Trust environment is assessed against a different and
stricter set of properties.

The checklist does not require the use of any particular product or protocol. It verifies
the properties that the architecture is intended to deliver.

## 2. Scope

**In scope**

- Explicit authentication and authorisation for every access request
- The removal of implicit trust based on network location
- Micro-segmentation and per-resource policy
- The policy decision and policy enforcement architecture
- Continuous evaluation of session context and re-evaluation on change
- The management plane's own trust model
- Telemetry and analytics that support the policy decisions

**Out of scope**

- The general network design and zone model — see
  [Network Architecture Security](network-architecture.md)
- The configuration of individual enforcement points — see
  [Firewall Security](firewall-security.md) and
  [Network Device Security](network-device-security.md)
- Identity management in detail, including factor selection and lifecycle — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- The data protection properties the policy protects — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)

## 3. Applicability

Every control applies to an environment that has adopted Zero Trust. An environment that
has not adopted it is assessed under this checklist as a gap analysis, and the finding is
recorded against the controls that would apply. The controls state the property each one
verifies so that the gap is specific rather than general.

## 4. Prerequisites

- **Access required:** the security architecture document, the policy decision and
  policy enforcement point inventory, the resource catalogue and the telemetry
  configuration.
- **Permissions:** read access to the architecture documentation and to the policy
  configuration. Access to the analytics data is needed for the telemetry controls.
- **Preparation:** confirm whether the environment claims a Zero Trust architecture and
  which of the properties in NIST SP 800-207 it asserts, so that each control is
  assessed against a stated claim rather than an assumption.
- **Authorisation:** mostly passive configuration/telemetry review; NET-ZTNA-006
  verifies separation by active connection tests, which require authorisation
  naming the source workload and test window.

### Verification safety

Most controls are passive configuration and documentation review. NET-ZTNA-006 is
the exception: it verifies the effect of a policy decision by generating test
traffic (connection attempts from an authorised source workload, expected to be
blocked) — perform it only with written authorisation, inside the agreed test
window, and record the test matrix.

## 5. Security Checklist

### NET-ZTNA-001 No Access Is Granted on the Basis of Network Location

- **Requirement:** No resource is accessible solely because the request originates from
  a particular network segment, and the policy for every protected resource makes an
  explicit authorisation decision based on the subject and the context of the request.
- **Security Objective:** Network position carries no privilege, so the compromise of a
  segment does not confer reach.
- **Risk:** Zero Trust is often declared while the underlying segmentation continues to
  grant access by source address. The declared architecture and the enforced behaviour then
  diverge, and the assurance derived from the declaration is false.
- **Applicability:** Applies to every resource reachable within the environment.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Select the protected resources named in the architecture document and identify the
     policy that governs access to each.
  2. Confirm that each policy makes a decision on the subject identity and the request
     context, and that no policy's only condition is the source address or the source
     zone.
  3. Confirm that the resource catalogue records, for each protected resource, the
     policy that governs it and the enforcement point that applies that policy.
  4. Record any resource reachable without an explicit decision.
- **Expected Result:** Every protected resource is governed by a policy that makes an
  explicit decision, and no resource is reachable by network location alone.
- **Evidence:** The resource-to-policy mapping and the policy conditions for a sample of
  resources.
- **Remediation:** Replace the source-based policy with a policy that evaluates the
  subject and the context. Where a source-based rule must remain — for example for a
  device with no identity — document it as a compensating control with a named owner and
  a review date rather than leaving it as an undocumented rule.
- **References:** NIST SP 800-207, Section 2 (Zero Trust Basics and Terminology) and
  Section 3.1 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-ZTNA-002 The Policy Decision and Policy Enforcement Architecture Is Defined

- **Requirement:** The environment documents the policy decision point and the policy
  enforcement points, states which decisions are made centrally and which are made
  locally, and states how the components authenticate to each other.
- **Security Objective:** The environment's authorisation behaviour is deliberate,
  comprehensible and auditable rather than an emergent property of independent device
  configurations.
- **Risk:** Without a documented decision and enforcement model, the environment's
  effective policy is the union of every device's local configuration, and it cannot be
  reviewed as a whole, changed coherently or audited for a specific access decision.
- **Applicability:** Applies to every environment that has adopted Zero Trust.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the architecture document names the policy decision points and the policy
     enforcement points, and states the division between central and local decisions.
  2. Confirm the components authenticate to one another using a defined method and that
     the communication is protected.
  3. Confirm that the decision log or the policy's own audit trail records the subject,
     the resource, the decision and the context for each significant decision.
  4. Confirm the model is consistent with the enforcement points actually deployed.
- **Expected Result:** The decision and enforcement model is documented, the
  inter-component authentication is defined, and decisions are attributable.
- **Evidence:** The architecture document's decision and enforcement sections, the
  inter-component authentication configuration, and the decision audit trail.
- **Remediation:** Document the model, including the exceptions where a decision is made
  locally, and enable the decision audit trail. Where decisions are currently made
  independently on each device, record that as a gap and prioritise consolidating the
  decisions that carry the most risk.
- **References:** NIST SP 800-207, Section 3 (Logical Components and Deployment) —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-ZTNA-003 Policy Is Enforced Per Resource, Not Only Per Segment

- **Requirement:** Protected resources are governed by policy that distinguishes
  individual resources, and the enforcement point is located with the resource or is
  otherwise able to make a resource-specific decision.
- **Security Objective:** Access to one resource does not imply access to its
  neighbours, even when they share a segment.
- **Risk:** A perimeter policy that grants access to a segment grants it to every host in
  that segment. The result is that a single vulnerable application in a segment exposes
  every other application in it, and the environment cannot express a policy about an
  individual resource.
- **Applicability:** Applies to every environment that has adopted Zero Trust.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the resource catalogue lists individual resources rather than only
     segments.
  2. For a sample of resources, confirm a policy exists that names the resource
     specifically and that the enforcement point applies it.
  3. Confirm the enforcement point is positioned so that it can make a resource-specific
     decision — a host-based enforcement point, a sidecar, or a centrally enforced
     policy delivered to the enforcement point.
  4. Record the resources that remain governed only by a segment-level policy.
- **Expected Result:** Each protected resource is governed by a resource-specific policy,
  and the resources governed only at segment level are recorded.
- **Evidence:** The resource catalogue, the per-resource policies and the enforcement
  point placement.
- **Remediation:** Extend the resource catalogue and the policies to cover the
  individual resources, prioritising those with the highest data sensitivity. Where the
  platform supports host-based or workload-level enforcement, enable it for the resources
  that carry the greatest consequence.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-ZTNA-004 Authentication and Authorisation Are Performed Explicitly for Every Request

- **Requirement:** Every access request to a protected resource carries an authenticated
  subject, and the authorisation decision is made for that request against the resource
  and the action, with no implicit grant from a prior session's network position.
- **Security Objective:** Each request is authorised on its own merits.
- **Risk:** A design in which the subject is authenticated once at the edge and the
  session is then trusted implicitly to every downstream resource removes the
  authorisation decision from the path of every subsequent request, so a compromised
  session has the same reach as the original.
- **Applicability:** Applies to every environment that has adopted Zero Trust.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the enforcement point requires an authenticated subject for each request to
     a protected resource, and that it rejects a request that carries none.
  2. Confirm the decision is evaluated against the resource and the action, and not
     against the source zone alone.
  3. Confirm that a session established for one resource does not confer access to
     another, by inspecting the policy scope.
  4. Confirm the enforcement point fails closed when the decision service is
     unreachable, and record the configured behaviour.
- **Expected Result:** Each request carries an authenticated subject and is authorised
  individually against the resource and the action.
- **Evidence:** The enforcement point configuration, the policy scope, and the recorded
  failure behaviour.
- **Remediation:** Move the authorisation decision into the path of every request to a
  protected resource. Where the platform supports it, use a token or credential that the
  enforcement point can present to the decision service, so that the decision is made
  against the request rather than against the session.
- **References:** NIST SP 800-207, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-ZTNA-005 Session Context Is Evaluated Continuously and Re-Evaluated on Change

- **Requirement:** The environment defines the context signals used in the authorisation
  decision — such as device identity, device posture, location, time of access and the
  resource's sensitivity — and the decision is re-evaluated when a signal changes or when
  the policy requires it, rather than being fixed for the life of the session.
- **Security Objective:** A session that was legitimate when it was established does not
  remain legitimate when its context changes.
- **Risk:** A session established from a managed device on the corporate site remains
  authorised after the device is compromised, after the user's location changes, or after
  the device falls below the required posture. The session becomes a permanent
  credential.
- **Applicability:** Applies to every environment that has adopted Zero Trust. The
  signals actually evaluated are context dependent and must be stated.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the architecture document states which context signals are evaluated in the
     authorisation decision.
  2. Confirm the enforcement point or the decision point re-evaluates when a signal
     changes, and identify the mechanism — a re-authentication trigger, a token with a
     bounded lifetime, or a session revocation event.
  3. Confirm that a change in device posture or in the user's authentication strength
     results in a reduced authorisation rather than in no visible effect.
  4. Record the signals that are documented but not enforced.
- **Expected Result:** The context signals are documented and enforced, and a change in
  context results in a re-evaluation.
- **Evidence:** The signal list, the re-evaluation mechanism configuration, and the
  session revocation path.
- **Remediation:** Implement the missing signal in the decision, or remove it from the
  documented model so that the documentation reflects what is enforced. Where the platform
  supports bounded-lifetime tokens, use them so that re-evaluation happens without a
  new request from the client.
- **References:** NIST SP 800-207, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-ZTNA-006 Micro-Segmentation Is Applied Between Workloads and Its Enforcement Is Verified

- **Requirement:** Workloads that must not reach one another are separated by a policy
  that applies between them, and the separation is verified by test rather than inferred
  from configuration.
- **Security Objective:** The lateral movement path between workloads is closed, and the
  closure is demonstrated.
- **Risk:** Micro-segmentation is frequently deployed as a policy that is applied but
  never tested. A policy that names the wrong interface, a rule shadowed by an earlier
  rule, or a workload's second interface produces a lateral path that the configuration
  review does not reveal.
- **Applicability:** Applies to every environment that has adopted Zero Trust and that
  operates more than one workload.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the micro-segmentation policy exists and names the workload pairs that must
     not communicate.
  2. Confirm the enforcement point that applies it is positioned in the traffic path.
  3. Verify the separation by test: from an authorised source workload, attempt a
     connection to a workload that the policy forbids. On Linux, `nc -vz -w 5 <destination>
     <port>` returns a failure when the connection is blocked; on Windows,
     `Test-NetConnection -ComputerName <destination> -Port <port>` returns
     `TcpTestSucceeded : False`. Neither command requires administrative privilege on the
     source.
  4. Record the test matrix, the results and the authorisation reference for the test
     window.
- **Expected Result:** Every forbidden workload pair is confirmed unreachable, and the
  test is repeatable.
- **Evidence:** The policy configuration, the enforcement point placement, and the test
  matrix with results.
- **Remediation:** Investigate any pair that proved reachable — confirm the enforcement
  point is in the path, check for a shadowing rule, and check for an alternative
  interface. Correct the policy and repeat the test.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-ZTNA-007 The Management Plane Applies the Same Trust Model

- **Requirement:** Administrative access to the decision points, the enforcement points and
  the identity provider is subject to the same explicit authentication, authorisation and
  session evaluation as the resources they govern, and those components are themselves
  registered as protected resources.
- **Security Objective:** The components that make authorisation decisions are not the
  weakest part of the environment.
- **Risk:** The decision and enforcement components are usually the most privileged
  components in the environment and are frequently the least protected, because they are
  assumed to be reachable only by administrators. Compromising the decision point yields
  the ability to permit any access.
- **Applicability:** Applies to every environment that has adopted Zero Trust.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the decision points, the enforcement points and the identity provider
     appear in the resource catalogue with their own policy.
  2. Confirm that their administrative access uses the same authentication strength and
     session controls as the resources they govern.
  3. Confirm their administrative access is not permitted from the general user network,
     and that the access is individually attributable and logged.
  4. Confirm that the components that hold the policy and the telemetry are protected
     against the workloads they govern.
- **Expected Result:** The management plane is registered, protected and logged to the
  same standard as the resources it governs.
- **Evidence:** The resource catalogue entries, the administrative access configuration and
  the logs.
- **Remediation:** Register the components as protected resources and apply a policy to
  them. Where the components are currently protected only by network position, apply the
  same explicit access control used for the resources.
- **References:** NIST SP 800-207, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>

### NET-ZTNA-008 Telemetry Supports the Policy Decisions and Is Itself Protected

- **Requirement:** The environment collects the telemetry required to make and audit the
  authorisation decisions, including the subject, the resource, the decision and the
  context, retains it for a defined period, and protects the telemetry store from
  modification by the components whose activity it records.
- **Security Objective:** The authorisation behaviour can be reconstructed after the fact,
  and the record cannot be altered by the party whose behaviour it records.
- **Risk:** A Zero Trust environment that cannot answer "who accessed what, under which
  policy decision, with what context" provides no assurance, and an environment whose
  telemetry can be edited by the workload it monitors provides none either.
- **Applicability:** Applies to every environment that has adopted Zero Trust.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the decision log contains, for each significant decision, the subject, the
     resource, the action, the decision, the policy applied and the context signals
     evaluated.
  2. Confirm the log is written to a store the decision and enforcement components cannot
     modify, and that the account used for writing has no administrative privilege on the
     components.
  3. Confirm the retention period matches the organisation's policy and that the volume
     is sufficient for the defined investigation window.
  4. Confirm the log is time-synchronised and that the components' clocks are
     synchronised to the same source.
- **Expected Result:** The decision telemetry is complete, retained and independently
  protected.
- **Evidence:** The decision log schema and a sample of records, the storage access
  control, the retention setting and the time synchronisation status.
- **Remediation:** Extend the decision record to include the missing fields, write to a
  store the components cannot administer, and align retention with the investigation
  window defined by the incident response plan.
- **References:** NIST SP 800-207, Section 3.2 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-92, Guide to Computer
  Security Log Management — <https://csrc.nist.gov/pubs/sp/800/92/final>; IETF RFC 5905,
  Network Time Protocol Version 4 — <https://www.rfc-editor.org/info/rfc5905>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-ZTNA-001 | No Access Is Granted on the Basis of Network Location | Required | NOT-TESTED | | | | |
| NET-ZTNA-002 | The Policy Decision and Policy Enforcement Architecture Is Defined | Required | NOT-TESTED | | | | |
| NET-ZTNA-003 | Policy Is Enforced Per Resource, Not Only Per Segment | Required | NOT-TESTED | | | | |
| NET-ZTNA-004 | Authentication and Authorisation Are Performed Explicitly for Every Request | Required | NOT-TESTED | | | | |
| NET-ZTNA-005 | Session Context Is Evaluated Continuously and Re-Evaluated on Change | Recommended | NOT-TESTED | | | | |
| NET-ZTNA-006 | Micro-Segmentation Is Applied Between Workloads and Its Enforcement Is Verified | Required | NOT-TESTED | | | | |
| NET-ZTNA-007 | The Management Plane Applies the Same Trust Model | Required | NOT-TESTED | | | | |
| NET-ZTNA-008 | Telemetry Supports the Policy Decisions and Is Itself Protected | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain
- IETF RFC 5905, _Network Time Protocol Version 4: Protocol and Algorithms
  Specification_ (2010) — <https://www.rfc-editor.org/info/rfc5905> — IETF Trust legal
  provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
