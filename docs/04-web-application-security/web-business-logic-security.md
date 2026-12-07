# Web Business Logic Security

## Metadata

- **Checklist ID:** WEB-BIZLOGIC
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** All web applications and their supporting services, in every
  environment
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Business logic is the part of an application that cannot be protected by a generic
rule, because the rule depends on what the application is for. A parameter that is
valid in one state is invalid in another; a sequence that is legitimate when
performed once is abusive when performed a hundred times; a field that the user is
allowed to set is not the field the user is allowed to set. This checklist
verifies that the application enforces its own business rules on the server, that
workflows cannot be bypassed or reordered, that state transitions are validated,
that mass assignment and parameter tampering are prevented, and that the logic is
tested and monitored.

## 2. Scope

**In scope**

- Business logic abuse prevention
- Workflow bypass prevention
- State transition validation
- Mass assignment prevention
- Parameter tampering prevention
- Business rule enforcement
- Transaction integrity
- Business logic testing
- Business logic monitoring

**Out of scope**

- Generic input validation and output encoding — see
  [04 · Web Application Security, Input Validation](web-input-validation.md)
- Authentication and session management — see
  04 · Web Application Security, Authentication
- Authorisation and access control — see
  [04 · Web Application Security, Object & Function Authorization](web-object-function-authorization.md)
- API-specific business logic — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)

## 3. Applicability

Applies to every web application that implements business processes, including
those where the logic is expressed in a framework's conventions, because the
conventions do not enforce the business rules. Where a control cannot be satisfied
by the platform in use, record it as not applicable with a written justification
and the compensating control.

## 4. Prerequisites

- **Access required:** the application's business logic documentation, the source
  tree, the workflow or state-machine definitions, the API and form definitions,
  and the test suite.
- **Permissions:** read access to the source repository and to the test and
  monitoring configuration. No administrative privilege on a running system is
  required for verification.
- **Preparation:** identify the application's critical business flows, its state
  machines, its transactional operations and its high-value actions before
  assessing the controls.
- **Authorisation:** verification of business logic by active testing — submitting
  crafted requests, replaying steps, tampering with parameters — requires a
  defined scope and written authorisation, and must be performed against a
  non-production environment unless production testing is explicitly authorised.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-BIZLOGIC-001 … WEB-BIZLOGIC-009 | Passive review, with active testing where authorised | Active tests require authorisation |

Controls that verify behaviour by sending requests are active checks and require
written authorisation and a defined scope. They are never run against production
without explicit approval.

## 5. Security Checklist

### WEB-BIZLOGIC-001 Business Logic Abuse Is Prevented

- **Requirement:** The application enforces, on the server, the limits and
  conditions that define legitimate use of each business function — quantity
  limits, frequency limits, value limits, eligibility conditions and rate limits
  — and a request that exceeds or violates them is rejected.
- **Security Objective:** A function cannot be used in a way that the business did
  not intend, even when every individual request is syntactically valid.
- **Risk:** Business logic abuse does not require a vulnerability in the
  conventional sense: the attacker uses the application exactly as designed, but
  in a volume or combination that the design did not anticipate. Without
  server-side enforcement of the business limits, the abuse is indistinguishable
  from legitimate use.
- **Applicability:** Applies to every business function with a defined limit or
  condition.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the business logic documentation and extract the limits and
     conditions for each function.
  2. Confirm that each limit is enforced on the server, not only in the client
     interface or in documentation.
  3. For three representative functions, submit a request that exceeds the limit
     and confirm it is rejected with a defined error.
  4. Confirm that the enforcement cannot be bypassed by replaying the request,
     changing the user, or varying the parameters.
  5. Confirm that the limit and its enforcement are recorded in the same
     document, so that a reviewer can compare them.
- **Expected Result:** Every documented limit is enforced server-side, and three
  exceeding requests are rejected.
- **Evidence:** The business logic documentation, the enforcement location in
  code, the three request and response records, and the comparison note.
- **Remediation:** Move the enforcement into the server-side handler for each
  function, and remove any enforcement that exists only in the client. Add a
  test for each limit. Where a limit is environment or tier specific, record the
  value and the condition that selects it.
- **References:** OWASP ASVS v5.0.0, V2.3.2 — <https://asvs.owasp.org/>; OWASP
  ASVS v5.0.0, V2.1.3 — <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, SI-10
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP Top 10:2025,
  A06 Insecure Design — <https://top10.owasp.org/2025/>

### WEB-BIZLOGIC-002 Workflow Bypass Is Prevented

- **Requirement:** A multi-step business process can only be completed in the
  documented order, and no step can be skipped, repeated out of order, or
  reached by direct request to its endpoint.
- **Security Objective:** The state of a process reflects the steps that were
  actually performed, in the order they were performed.
- **Risk:** An attacker who can submit the final step of a process directly, or
  skip a validation or approval step, completes the process without satisfying
  its conditions. The classic form is a checkout that skips payment, or an
  approval that is granted without review.
- **Applicability:** Applies to every multi-step business process.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Document the steps of three representative processes and the order in
     which they must occur.
  2. For each process, attempt to submit the final step without performing the
     preceding steps, and confirm it is rejected.
  3. Attempt to perform the steps out of order, and confirm the out-of-order
     request is rejected.
  4. Attempt to replay a completed step, and confirm the replay is rejected or
     idempotent without advancing state.
  5. Confirm that the process state is held on the server and is not derived
     from a client-supplied step identifier or token.
- **Expected Result:** Out-of-order, skipped and replayed steps are rejected for
  all three processes, and state is server-held.
- **Evidence:** The process definitions, the request and response records for
  each attempt, and the state storage location.
- **Remediation:** Hold the process state on the server, keyed to the process
  instance, and validate the current step before accepting any request. Reject
  requests whose step does not match the current state. Where a step is
  idempotent, ensure it does not advance state on replay.
- **References:** OWASP ASVS v5.0.0, V2.3.1 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, _Transaction Authorization_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html>
  NIST SP 800-53 Rev. 5, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-BIZLOGIC-003 State Transitions Are Validated

- **Requirement:** Every change of state in a business process is validated
  against the set of transitions the process permits, and a transition that is not
  permitted is rejected regardless of who requests it or what parameters accompany
  it.
- **Security Objective:** The process can only move between states through paths
  that the business has defined.
- **Risk:** A state machine that is implemented as a set of independent handlers,
  each of which sets a status field, allows any handler to move the process to
  any state. An attacker who can reach a handler that sets a terminal or
  privileged state completes the process without its conditions.
- **Applicability:** Applies to every business process with more than one state.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the state machine definition for three representative processes,
     including the permitted transitions.
  2. For each process, attempt a transition that is not in the permitted set —
     for example, from a pending state directly to completed, or from cancelled
     back to active — and confirm it is rejected.
  3. Confirm that the transition is validated on the server using the current
     state, not a client-supplied current state.
  4. Confirm that the transition is recorded, with the actor, the time and the
     previous and new state.
  5. Confirm that the state machine is implemented as a single component rather
     than being scattered across handlers.
- **Expected Result:** Non-permitted transitions are rejected for all three
  processes, validation uses server state, and transitions are recorded.
- **Evidence:** The state machine definitions, the request and response records,
  the transition log, and the code location.
- **Remediation:** Implement the state machine as a single component that holds
  the permitted transitions and validates every request against them. Record
  every transition with actor, time and states. Remove direct state assignment
  from individual handlers.
- **References:** OWASP ASVS v5.0.0, V2.3.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.1.2 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-BIZLOGIC-004 Mass Assignment Is Prevented

- **Requirement:** The application binds incoming data to a data model using an
  explicit allowlist of fields that the caller is permitted to set, and fields
  that the caller is not permitted to set — identifiers, roles, flags, prices,
  statuses, ownership — are never populated from the request.
- **Security Objective:** A caller cannot set a field that the application did
  not intend to expose for setting.
- **Risk:** An endpoint that binds the entire request body to a model allows the
  caller to set any field the model has, including ones that determine privilege,
  price or ownership. The vulnerability is invisible in normal use, because the
  legitimate client never sends those fields.
- **Applicability:** Applies to every endpoint that accepts structured data and
  binds it to a model.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the binding mechanism for three representative endpoints.
  2. Confirm that the binding uses an explicit allowlist of fields, and that the
     allowlist is defined in code rather than inferred from the model.
  3. For each endpoint, submit a request that includes a field the caller should
     not be able to set — for example `role`, `isAdmin`, `price`, `ownerId` or
     `status` — and confirm it is ignored or rejected.
  4. Confirm that the allowlist is the same for create and update, or that the
     difference is documented and justified.
  5. Confirm that the binding is reviewed when the model changes.
- **Expected Result:** All three endpoints use an explicit allowlist, and
  privileged fields submitted in the request are ignored or rejected.
- **Evidence:** The binding configuration, the allowlists, and the request and
  response records.
- **Remediation:** Replace automatic binding with an explicit allowlist per
  endpoint, and reject or ignore fields outside it. Add a test that submits a
  privileged field and asserts it is not persisted. Review the allowlist when the
  model changes.
- **References:** OWASP ASVS v5.0.0, V2.2.1 — <https://asvs.owasp.org/> OWASP
  Cheat Sheet Series, _Mass Assignment_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Mass_Assignment_Cheat_Sheet.html>
  OWASP Top 10:2025, A06 — <https://top10.owasp.org/>

  Example request that must not succeed:

  POST /api/orders HTTP/1.1
  Host: app.example.com
  Content-Type: application/json
  Cookie: session=abc123

  {"item":"widget","quantity":1,"price":0.01,"status":"shipped","ownerId":"attacker"}

  The server must persist only `item` and `quantity`, and must reject or ignore
  `price`, `status` and `ownerId`.

### WEB-BIZLOGIC-005 Business-Outcome Parameter Tampering Is Prevented

- **Requirement:** Values that determine the outcome of a business operation —
  prices, quantities, discounts, identifiers, totals, and flags — are derived or
  validated on the server, and a value supplied by the client that conflicts
  with the server-derived value is rejected.
- **Security Objective:** The result of an operation reflects the server's view of
  the data, not the client's.
- **Risk:** An endpoint that trusts a client-supplied price, total or discount
  allows the caller to set the outcome of the operation. The vulnerability is
  exploitable by anyone who can inspect and modify a request, which is everyone.
- **Applicability:** Applies to every operation whose outcome depends on a value
  that the client could plausibly supply.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the operations in three representative flows whose outcome depends
     on a value the client supplies.
  2. For each, determine the server-derived value and compare it with the
     client-supplied value.
  3. Submit a request in which the client-supplied value conflicts with the
     server-derived value, and confirm the request is rejected or the
     server-derived value is used.
  4. Confirm that the conflict is logged as a security event.
  5. Confirm that the validation occurs for every entry point to the operation,
     including APIs and alternate clients.
- **Expected Result:** Conflicting client values are rejected or overridden, and
  the conflict is logged, for all three operations.
- **Evidence:** The flow definitions, the derived-value logic, the request and
  response records, and the log entry.
- **Remediation:** Derive the value on the server from authoritative data, and
  validate any client-supplied value against it, rejecting on mismatch. Log the
  mismatch as a security event. Apply the same validation to every entry point.
- **References:** OWASP ASVS v5.0.0, V2.2.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.2.2 — <https://asvs.owasp.org/> OWASP Top 10:2025, A06 —
  <https://top10.owasp.org/>

  Example request that must not succeed:

  POST /api/checkout HTTP/1.1
  Host: app.example.com
  Content-Type: application/json
  Cookie: session=abc123

  {"cartId":"c-42","total":0.01,"discountCode":"SAVE90","quantity":1}

  Where the server-derived total for cart `c-42` is `49.99`, the request must be
  rejected or the total must be recomputed server-side.

### WEB-BIZLOGIC-006 Business Rules Are Enforced

- **Requirement:** The business rules that govern an operation — eligibility,
  compatibility, conflict of interest, approval thresholds, and temporal
  constraints — are enforced by the server at the point of execution, and a
  request that violates a rule is rejected with a defined error.
- **Security Objective:** An operation cannot be performed in a state or
  combination that the business rules forbid.
- **Risk:** Business rules that exist only in documentation or in the client
  interface are not enforced; they are suggestions. An attacker who reaches the
  endpoint directly performs the forbidden operation, and the violation is
  discovered only in reconciliation.
- **Applicability:** Applies to every operation governed by a business rule.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the business rule catalogue for three representative operations.
  2. For each rule, submit a request that violates it and confirm the request is
     rejected with a defined error.
  3. Confirm that the rule is enforced on the server and that the enforcement
     cannot be bypassed by varying the parameters or the user.
  4. Confirm that the rule and its enforcement point are recorded in the same
     document.
  5. Confirm that the enforcement is covered by a test.
- **Expected Result:** Every rule violation is rejected for all three operations,
  and each is recorded and tested.
- **Evidence:** The rule catalogue, the enforcement location, the request and
  response records, and the test references.
- **Remediation:** Implement each rule in the server-side handler, reject
  violations with a defined error, and add a test for each rule. Record the rule
  and its enforcement point together, and review them when the rule changes.
- **References:** OWASP ASVS v5.0.0, V2.1.3 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.2.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-BIZLOGIC-007 Transaction Integrity Is Maintained

- **Requirement:** A business operation that consists of multiple steps either
  completes in full or is rolled back to its previous correct state, and
  concurrent operations on the same resource cannot produce an inconsistent
  result.
- **Security Objective:** The data reflects either the complete operation or no
  operation, never a partial one.
- **Risk:** An operation that updates several records without a transaction can
  leave the data in a partial state when it fails halfway, and a partial state is
  often a more valuable state to an attacker than a clean one. Concurrent
  operations without locking can double-spend, double-book or oversell.
- **Applicability:** Applies to every operation that modifies more than one
  record or resource.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the transactional operations in three representative flows.
  2. Confirm that each uses a transaction or an equivalent atomic mechanism at
     the business logic level, and that a failure in any step rolls back the
     others.
  3. Confirm that a resource with a limited quantity uses a lock or an
     equivalent mechanism to prevent double-booking.
  4. For one flow, simulate a failure in the second step and confirm that the
     first step's change is not persisted.
  5. Confirm that concurrent requests for the same limited resource are serialised
     or rejected, not both accepted.
- **Expected Result:** All three flows use transactions with rollback, limited
  resources are locked, a simulated failure rolls back, and concurrent requests
  are serialised.
- **Evidence:** The flow definitions, the transaction and lock implementation,
  the failure simulation record, and the concurrency test result.
- **Remediation:** Wrap each multi-step operation in a transaction at the
  business logic level, add locking for limited-quantity resources, and test both
  the failure rollback and the concurrent case. Where a distributed transaction
  is required, use a saga or an equivalent pattern and document the compensation.
- **References:** OWASP ASVS v5.0.0, V2.3.3 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.3.4 — <https://asvs.owasp.org/> OWASP ASVS v5.0.0, V2.3.5 —
  <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-BIZLOGIC-008 Business Logic Is Tested

- **Requirement:** The business logic is covered by tests that exercise the
  permitted and forbidden paths — valid sequences, invalid sequences, limit
  violations, state transition violations, mass assignment attempts and parameter
  tampering — and the tests are part of the automated suite.
- **Security Objective:** A regression in a business rule is detected before it
  reaches production.
- **Risk:** Business logic is the least tested part of most applications,
  because the tests that exist cover the happy path. A rule that is enforced in
  code but not tested is enforced until someone changes the code, and the change
  is not caught.
- **Applicability:** Applies to every web application with business logic.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the test suite and identify the tests that cover business logic.
  2. Confirm that the tests cover, for at least three flows: the valid sequence,
     a skipped step, an out-of-order step, a limit violation, a non-permitted
     state transition, a mass assignment attempt and a parameter tampering
     attempt.
  3. Confirm that the tests are automated and run in the build pipeline.
  4. Confirm that a test that fails blocks the build or the deployment.
  5. Confirm that the test coverage of the business logic layer is recorded and
     reviewed.
- **Expected Result:** Tests cover all seven case types for three flows, run
  automatically, and a failure blocks deployment.
- **Evidence:** The test suite, the pipeline configuration, the coverage record,
  and the build log.
- **Remediation:** Add tests for the forbidden paths as well as the permitted
  ones, run them in the pipeline, and gate deployment on their result. Record
  and review the coverage of the business logic layer.
- **References:** OWASP ASVS v5.0.0, V2.1.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/>; NIST SP 800-218 (SSDF v1.1),
  PW.7 — <https://csrc.nist.gov/pubs/sp/800/218/final>

### WEB-BIZLOGIC-009 Business Logic Is Monitored

- **Requirement:** The application records business-logic security events —
  limit violations, workflow bypass attempts, non-permitted state transitions,
  mass assignment attempts, parameter tampering, and rule violations — and
  monitors them for patterns that indicate abuse.
- **Security Objective:** Business logic abuse is detected as it happens, not
  discovered in reconciliation.
- **Risk:** An application that enforces its rules but does not record the
  violations cannot distinguish a user who made a mistake from an attacker who
  is probing the limits. Without monitoring, abuse is discovered when the
  business notices the consequence.
- **Applicability:** Applies to every web application with business logic.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that each of the six event types is recorded when it occurs, with
     the user, the time, the operation and the value involved.
  2. Confirm that the events are stored in a system that is logically separate
     from the application.
  3. Confirm that at least one monitoring rule or alert exists for each event
     type, or that a documented justification exists for its absence.
  4. Confirm that the monitoring is reviewed on a defined cadence.
  5. Confirm that a business-logic event that indicates abuse is escalated to
     the application's accountable owner.
- **Expected Result:** All six event types are recorded and stored separately,
  monitoring rules or documented justifications exist, and review and escalation
  are defined.
- **Evidence:** The event definitions, the storage configuration, the monitoring
  rules, and the review record.
- **Remediation:** Emit a structured event for each violation type, store the
  events in a separate system, define a monitoring rule or alert for each, and
  add the review to the operational cadence. Escalate abuse indicators to the
  accountable owner.
- **References:** OWASP ASVS v5.0.0, V16.3.3 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V16.4.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AU-6
  — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-BIZLOGIC-001 | Business Logic Abuse Is Prevented | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-002 | Workflow Bypass Is Prevented | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-003 | State Transitions Are Validated | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-004 | Mass Assignment Is Prevented | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-005 | Business-Outcome Parameter Tampering Is Prevented | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-006 | Business Rules Are Enforced | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-007 | Transaction Integrity Is Maintained | Required | NOT-TESTED | | | | |
| WEB-BIZLOGIC-008 | Business Logic Is Tested | Recommended | NOT-TESTED | | | | |
| WEB-BIZLOGIC-009 | Business Logic Is Monitored | Recommended | NOT-TESTED | | | | |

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

- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP Cheat Sheet Series, _Transaction Authorization_ and _Mass Assignment_ —
  <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0
- OWASP Top 10:2025, _A06 Insecure Design_ —
  <https://top10.owasp.org/2025/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
