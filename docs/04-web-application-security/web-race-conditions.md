# Race Conditions and Concurrency Abuse

## Metadata

- **Checklist ID:** WEB-RACE
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A race condition is a defect in which the outcome of an operation depends on the
timing or interleaving of concurrent execution. In a web application, two
requests arriving milliseconds apart can both observe the same state, both
decide they are permitted to act, and both act — leaving the system in a state
that neither request alone could have produced. The most damaging cases are
time-of-check-to-time-of-use (TOCTOU) gaps, in which an authorisation or
availability decision is made at one instant and the privileged action is
performed at another, and resource-consumption races, in which a limited
quantity (a seat, a balance, a coupon, a quota) is consumed more than once
because the consumption was not atomic.

This checklist states the requirements for identifying race-prone operations,
closing TOCTOU gaps, making consumption atomic, enforcing concurrency and
resource limits, handling races across distributed instances, and testing for
them. Each control is one independently verifiable requirement.

## 2. Scope

**In scope**

- Identification of operations that are exposed to race conditions
- TOCTOU prevention between check and use
- Atomic operations and transactional consumption
- Resource consumption limits and quotas
- Concurrency control, locking and idempotency
- Distributed race conditions across instances, regions and caches
- Race condition testing methodology

**Out of scope**

- Authentication and session management — see Web Application Authentication Security
- Authorization model and policy — see Web Application Authorization and Access Control
- Input validation and output encoding — see Web Application Input Validation and Output Encoding
- API rate limiting as a transport control — see 05 · API & Web Services Security
- Database transaction isolation — see 06 · Database Security

## 3. Applicability

Every control applies to every web application and to every API it exposes. A
single-process application satisfies the distributed controls by treating its
single instance as the only participant, but the requirement to identify
race-prone operations and to make consumption atomic applies regardless of
deployment topology. Where an operation cannot be made atomic — for example,
because it spans an external system that does not support transactions — the
requirement is satisfied by an explicit compensating control and a documented
residual risk, not by omission.

## 4. Prerequisites

- **Access required:** the application source code, the data model and transaction
  boundaries, the deployment topology, the concurrency and locking primitives
  in use, and the rate and quota configuration.
- **Permissions:** read access to source and configuration; authorisation to run
  load and concurrency tests against a non-production environment.
- **Preparation:** a non-production environment that mirrors production
  concurrency, a test harness capable of issuing concurrent requests, and an
  inventory of the business operations that change state.
- **Authorisation:** verification that sends concurrent or duplicate requests is
  an active test. It requires written authorisation, a defined scope and a
  rollback plan, and must not be run against production without a maintenance
  window.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-RACE-001 … WEB-RACE-007 | Source and configuration review, plus active concurrency testing in a non-production environment | Active checks generate load and duplicate state changes; they are not run against production |

No control in this checklist is passive against a live production system. The
concurrency and load tests are run only against a non-production environment
that mirrors production.

## 5. Security Checklist

### WEB-RACE-001 Race-Prone Operations Are Identified and Classified

- **Requirement:** Every operation that reads state, makes a decision based on
  that state, and then writes state — a read-modify-write sequence — is
  identified, recorded in an inventory, and classified by the quantity it
  consumes, the privilege it exercises and the concurrency it must tolerate.
- **Security Objective:** The set of operations that can be raced is known and
  bounded, so that a race-prone operation cannot be introduced without review.
- **Risk:** An operation that is not recognised as race-prone is not protected,
  and the absence of protection is invisible until two requests arrive at once.
  Most double-spending, double-booking and duplicate-redemption defects are not
  found by functional testing because functional testing issues one request at a
  time.
- **Applicability:** Applies to every state-changing operation, including those
  exposed only through internal or administrative interfaces.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate every endpoint, handler, job and background task that writes state,
     and record the state it reads before writing.
  2. For each, identify the read-modify-write sequence and the quantity or
     privilege it consumes: a balance, a seat, a coupon, an entitlement, a quota,
     an authorisation decision.
  3. Classify each as single-step (read then write with no decision in between),
     decision-gated (read, decide, write), or multi-resource (read and write
     across more than one store).
  4. Confirm that the inventory is reviewed when a new operation is added, and
     that an operation that is not in the inventory cannot be deployed.
- **Expected Result:** Every state-changing operation is in the inventory with its
  read-modify-write sequence, its consumed quantity or privilege, and its
  classification, and the inventory is reviewed on change.
- **Evidence:** The operation inventory, the review record, and the deployment
  gate that prevents an uninventory operation from shipping.
- **Remediation:** Add the missing operations to the inventory and classify them,
  then protect each according to its classification. A decision-gated operation
  requires a TOCTOU review; a multi-resource operation requires a transactional
  boundary; a single-step operation requires an atomic write.
- **References:** OWASP ASVS v5.0.0, V2.3.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.3.4 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, SI-10,
  Information Input Validation — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-RACE-002 TOCTOU Gaps Between Check and Use Are Eliminated

- **Requirement:** Where an operation checks a condition before acting on it —
  authorisation, availability, ownership, quota — the check and the action are
  performed as a single atomic step, or the action re-verifies the condition at
  the moment it is applied, and the condition cannot change between the check
  and the use without the action failing safely.
- **Security Objective:** The decision to act and the act itself cannot be
  separated by a change in state.
- **Risk:** A TOCTOU gap is the most common race condition in access control: a
  request is authorised against a permission that is revoked between the check
  and the use, or a resource is reserved on the basis of availability that no
  longer holds when the reservation is written. The gap is exploited by sending
  two requests whose processing overlaps the gap.
- **Applicability:** Applies to every operation that gates an action on a
  condition that can change between request receipt and state write.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation in the inventory, locate the check and the use in the
     source and record the statements between them.
  2. Confirm that no state-changing work occurs between the check and the use,
     and that the use re-validates the condition or is performed inside the same
     transaction as the check.
  3. For an operation that cannot be made atomic, confirm that a compensating
     control exists — a version check, an optimistic concurrency token, or a
     post-write audit — and that it fails the operation safely.
  4. Issue two concurrent requests whose processing overlaps the gap and confirm
     that at most one succeeds and the other fails with a defined error.
- **Expected Result:** The check and the use are atomic or re-verified, and two
  concurrent requests cannot both succeed through the gap.
- **Evidence:** The source review record, the compensating control where one is
  used, and the concurrent request test result.
- **Remediation:** Collapse the check and the use into one statement, move the
  check inside the transaction that performs the use, or add an optimistic
  concurrency token that is verified at write time. Where the gap spans an
  external system, add a re-verification call immediately before the write and
  fail the operation if the re-verification disagrees.
- **References:** OWASP ASVS v5.0.0, V2.3.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.3.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4,
  Information Flow Enforcement — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  OWASP Cheat Sheet Series, Race Condition —
  <https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html>

### WEB-RACE-003 Consumption of Limited Resources Is Atomic

- **Requirement:** Where an operation consumes a limited quantity — a balance, a
  credit, a seat, a coupon, a quota, a token — the consumption is performed as
  a single atomic operation that succeeds only if the quantity is available at
  the moment of consumption, and a consumption that cannot be satisfied fails
  without partial effect.
- **Security Objective:** A limited quantity cannot be consumed more than once
  by concurrent requests.
- **Risk:** Non-atomic consumption is the classic double-spend: two requests
  both read a balance of one, both decide they may spend, and both write a
  balance of zero, having spent twice. The same pattern applies to seats,
  coupons, quotas and entitlements. The defect is silent under serial testing
  and produces financial loss or oversubscription in production.
- **Applicability:** Applies to every operation that decrements, reserves or
  redeems a quantity that is bounded.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each consumption operation, inspect the read and the write and confirm
     that they are not separate statements that can be interleaved.
  2. Confirm that the consumption uses an atomic primitive: a conditional update
     with a predicate on the available quantity, a transactional decrement with a
     constraint, or a compare-and-swap on a versioned record.
  3. Confirm that a failed consumption leaves no partial state: no reservation
     row, no pending transaction, no decremented counter.
  4. Issue N concurrent requests for a quantity of one and confirm that exactly
     one succeeds and N-1 fail with a defined insufficient-quantity error, and
     that the final quantity is zero.
- **Expected Result:** Exactly one concurrent request succeeds per unit of
  quantity, and the final quantity matches the number of successful
  consumptions.
- **Evidence:** The source review record, the database or store primitive in
  use, and the concurrent consumption test result.
- **Remediation:** Replace the read-then-write sequence with a conditional
  update that includes the availability predicate in the write, or with a
  transactional decrement that fails when the constraint is violated. Where the
  store does not support conditional writes, introduce a lock or a queue that
  serialises consumption per resource.
- **References:** OWASP ASVS v5.0.0, V2.3.3 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.3.4 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, SC-5,
  Denial of Service Protection — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  OWASP Top 10:2025, A06 Insecure Design — <https://top10.owasp.org/2025/>

### WEB-RACE-004 Resource Consumption Is Bounded by Explicit Limits

- **Requirement:** Every operation that consumes a resource with a cost —
  compute, storage, network, an external API call, a database write, a
  message — is subject to an explicit per-user, per-tenant and global limit, and
  the limit is enforced at the trusted service layer and not only in the
  client.
- **Security Objective:** A single user or tenant cannot exhaust a shared
  resource or a costly operation.
- **Risk:** An operation with no bound is a denial-of-service vector and a cost
  vector: a user who can trigger an unbounded number of expensive operations
  can exhaust the resource for everyone, or generate an unbounded bill. The
  absence of a limit is also a race amplifier, because every concurrent request
  that is admitted consumes the resource.
- **Applicability:** Applies to every operation that consumes a resource with a
  cost, including administrative and internal operations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation, identify the resource it consumes and record the
     per-user, per-tenant and global limit.
  2. Confirm that the limit is enforced at the trusted service layer, and that
     the client-side limit, where one exists, is a usability control and not the
     enforcement.
  3. Confirm that the limit is expressed in a unit that matches the cost: requests
     per window, bytes per upload, rows per query, calls per day.
  4. Issue requests up to and beyond the limit and confirm that the limit is
     enforced and that the over-limit request fails with a defined error and no
     partial effect.
- **Expected Result:** Every costly operation has an explicit per-user,
  per-tenant and global limit enforced at the service layer, and the limit is
  verifiable by test.
- **Evidence:** The limit configuration, the enforcement point in the source, and
  the over-limit test result.
- **Remediation:** Add the limit at the trusted service layer, choose a unit
  that matches the cost, and return a defined error with a retry hint when the
  limit is reached. Where the resource is shared across instances, enforce the
  limit in a shared store rather than in process memory.
- **References:** OWASP ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.4.2 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, SC-5,
  Denial of Service Protection — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-RACE-005 Concurrency Is Controlled by Locking, Idempotency or Serialisation

- **Requirement:** Where a resource cannot be consumed atomically by a single
  write, the application uses one of three compensating controls: a lock that
  serialises access to the resource, an idempotency key that makes a repeated
  request a no-op, or a queue that serialises the operations against the
  resource — and the control is chosen and documented per resource.
- **Security Objective:** Concurrent operations against a non-atomic resource
  are ordered or deduplicated rather than interleaved.
- **Risk:** A resource that is consumed by a non-atomic read-modify-write
  sequence without a compensating control is raced by any two concurrent
  requests. The absence of a documented choice of control means that different
  developers make different choices, and some make none.
- **Applicability:** Applies to every resource whose consumption cannot be made
  atomic by a single conditional write.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each resource in the inventory, record whether its consumption is
     atomic or which compensating control applies.
  2. For a lock, confirm that it is acquired before the read and released after
     the write, that it has a timeout, and that a failure to acquire the lock
     fails the operation safely.
  3. For an idempotency key, confirm that the key is required on the request,
     that it is stored with the result, and that a repeated key returns the
     stored result without re-executing the operation.
  4. For a queue, confirm that operations are enqueued and processed in order,
     and that the queue has a defined capacity and backpressure behaviour.
  5. Confirm that the choice of control is recorded per resource and is reviewed
     on change.
- **Expected Result:** Every non-atomic resource has a documented compensating
  control that is implemented and verified.
- **Evidence:** The resource inventory with the control chosen per resource, the
  implementation, and the verification result.
- **Remediation:** Choose the control that matches the operation's semantics:
  a lock for a resource that must be modified in place, an idempotency key for
  an operation that must not be repeated, a queue for an operation that must be
  ordered. Implement the control with a timeout and a safe failure mode, and
  record the choice.
- **References:** OWASP ASVS v5.0.0, V2.3.2 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.3.4 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4,
  Information Flow Enforcement — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-RACE-006 Distributed Race Conditions Across Instances Are Addressed

- **Requirement:** Where the application runs on more than one instance, in more
  than one region, or behind a cache, the controls in this checklist are
  enforced using a shared primitive — a shared store, a distributed lock, or a
  single-writer queue — and a race that is invisible on one instance is not
  possible by routing two requests to different instances.
- **Security Objective:** Concurrency controls hold across the whole deployment,
  not just within a single process.
- **Risk:** A control enforced in process memory is enforced only for requests
  that happen to land on the same instance. A load balancer that distributes
  two concurrent requests to two instances bypasses the control entirely, and
  the defect is invisible in single-instance testing. Caches add a second
  dimension: a value cached on one instance may be stale on another, and a
  decision made on the stale value is a race.
- **Applicability:** Applies to every deployment with more than one instance,
  more than one region, or a cache in front of a mutable store.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that every control in this checklist that depends on shared state
     uses a shared primitive rather than process memory.
  2. Confirm that a request routed to any instance observes the same state as a
     request routed to any other, and that no instance caches a mutable value
     beyond the cache's defined freshness window.
  3. Route two concurrent requests for the same resource to two different
     instances and confirm that the controls hold.
  4. Confirm that cache invalidation on a write is synchronous with respect to
     the write, or that the cache's freshness window is short enough that a
     stale read cannot be acted upon.
- **Expected Result:** Concurrency controls hold across all instances and regions,
  and no race is possible by routing requests to different instances.
- **Evidence:** The deployment topology, the shared primitive in use, and the
  cross-instance test result.
- **Remediation:** Move the enforcement from process memory to a shared store or
  a distributed lock, and shorten or invalidate caches on write. Where a
  distributed lock cannot be introduced, route all operations for a given
  resource to a single writer through a queue or a shard.
- **References:** OWASP ASVS v5.0.0, V2.3.4 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, SC-5, Denial of Service Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> OWASP Cheat Sheet Series,
  Race Condition —
  <https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html>

### WEB-RACE-007 Race Conditions Are Tested With Concurrent and Delayed Requests

- **Requirement:** Race-prone operations are tested by issuing concurrent
  requests that overlap the read-modify-write window, and by issuing delayed or
  retried requests that arrive after the first has completed, and the test
  suite asserts the safety properties rather than only the happy path.
- **Security Objective:** A race that exists is found before production.
- **Risk:** A test suite that issues one request at a time cannot detect a race,
  and a race that is not tested is a race that ships. Delayed and retried
  requests are the second common failure mode: a request that arrives after the
  first has completed but before its side effects are visible is a race against
  the system's own latency.
- **Applicability:** Applies to every operation in the race-prone inventory.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation in the inventory, confirm that a test issues at least two
     concurrent requests that overlap the read-modify-write window.
  2. Confirm that the test asserts the safety property: at most one success per
     unit of quantity, no double consumption, no TOCTOU bypass.
  3. Confirm that a test issues a delayed or retried request that arrives after
     the first has completed but within the visibility window of its side
     effects.
  4. Confirm that the tests run in the continuous integration pipeline and that
     a failure blocks the build.
- **Expected Result:** Every race-prone operation has a concurrent test and a
  delayed or retried test that asserts the safety property, and both run in CI.
- **Evidence:** The test suite, the CI configuration, and the test results.
- **Remediation:** Add the concurrent and delayed tests for each operation, assert
  the safety property rather than the happy path, and gate the build on the
  result. Where a test is flaky because it depends on timing, replace the
  timing dependency with a synchronisation primitive that makes the race
  deterministic.
- **References:** OWASP ASVS v5.0.0, V2.3.1 — <https://asvs.owasp.org/> OWASP
  WSTG v4.2, WSTG-BUSL-08 — <https://wstg.owasp.org/>
  NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment — <https://csrc.nist.gov/pubs/sp/800/115/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-RACE-001 | Race-Prone Operations Are Identified and Classified | Required | NOT-TESTED | | | | |
| WEB-RACE-002 | TOCTOU Gaps Between Check and Use Are Eliminated | Required | NOT-TESTED | | | | |
| WEB-RACE-003 | Consumption of Limited Resources Is Atomic | Required | NOT-TESTED | | | | |
| WEB-RACE-004 | Resource Consumption Is Bounded by Explicit Limits | Required | NOT-TESTED | | | | |
| WEB-RACE-005 | Concurrency Is Controlled by Locking, Idempotency or Serialisation | Required | NOT-TESTED | | | | |
| WEB-RACE-006 | Distributed Race Conditions Across Instances Are Addressed | Required | NOT-TESTED | | | | |
| WEB-RACE-007 | Race Conditions Are Tested With Concurrent and Delayed Requests | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP ASVS v5.0.0, _Application Security Verification Standard_ —
  <https://asvs.owasp.org/> — OWASP Foundation
- OWASP Cheat Sheet Series, _Business Logic Security Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Business_Logic_Security_Cheat_Sheet.html>
- OWASP Top 10:2025, _A06 Insecure Design_ — <https://top10.owasp.org/2025/>
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- OWASP Web Security Testing Guide v4.2 —
  <https://wstg.owasp.org/>

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
