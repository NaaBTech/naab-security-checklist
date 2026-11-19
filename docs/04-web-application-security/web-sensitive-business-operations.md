# Sensitive Business Operation Protection

## Metadata

- **Checklist ID:** WEB-SENSBIZOP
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

Some operations are not merely state changes: they move money, grant entitlements,
change who controls an account, or alter the security posture of the system. These
operations are the ones an attacker targets when they have a foothold, and they
are the ones a legitimate user triggers by mistake. A sensitive operation that is
not explicitly identified, that is not protected against replay and double-spend,
that can be enumerated by an attacker probing for valid accounts or resources, or
that leaves no audit trail, is a control that exists on paper only.

This checklist states the requirements for identifying sensitive operations,
protecting financial transaction integrity, preventing double-spend, preventing
account and resource enumeration at the business level, authorising every
operation, logging every operation for audit, and monitoring operations for
abuse. Each control is one independently verifiable requirement.

## 2. Scope

**In scope**

- Identification of sensitive business operations
- Financial transaction integrity and double-spend prevention
- Account enumeration prevention at the business level
- Resource enumeration prevention
- Operation authorisation
- Operation audit logging
- Operation monitoring

**Out of scope**

- Authentication and session management — see Web Application Authentication Security
- Authorization model and policy — see Web Application Authorization and Access Control
- Input validation and output encoding — see Web Application Input Validation and Output Encoding
- API rate limiting as a transport control — see 05 · API & Web Services Security
- Database transaction isolation — see 06 · Database Security

## 3. Applicability

Every control applies to every web application that exposes a business
operation with financial, entitlement or security impact. An operation that is
internal or administrative is in scope if it can be reached by an authenticated
user or by an attacker who has gained a foothold. An operation that is public
and anonymous is in scope if it has a cost or an impact. Where an operation
cannot be protected to the level required — for example, an operation that
spans an external system that does not support idempotency — the requirement is
satisfied by an explicit compensating control and a documented residual risk.

## 4. Prerequisites

- **Access required:** the application source code, the business operation
  inventory, the transaction and ledger model, the authorisation model, the
  audit log configuration, and the monitoring configuration.
- **Permissions:** read access to source and configuration; authorisation to run
  active tests against a non-production environment.
- **Preparation:** a non-production environment that mirrors production, a test
  harness capable of issuing concurrent and sequential requests, and an
  inventory of the business operations that change state.
- **Authorisation:** verification that sends requests, probes for valid accounts
  or resources, or generates transactions is an active test. It requires written
  authorisation, a defined scope and a rollback plan, and must not be run against
  production without a maintenance window.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-SENSBIZOP-001 … WEB-SENSBIZOP-008 | Source and configuration review, plus active testing in a non-production environment | Active checks send requests and probe for valid accounts and resources; they are not run against production |

No control in this checklist is passive against a live production system. The
enumeration probes and transaction tests are run only against a non-production
environment.

## 5. Security Checklist

### WEB-SENSBIZOP-001 Sensitive Business Operations Are Identified and Classified

- **Requirement:** Every business operation that moves money, grants or revokes an
  entitlement, changes account control, or alters the security posture of the
  system is identified, recorded in an inventory, and classified by its impact,
  its reversibility and the approval it requires.
- **Security Objective:** The set of operations that matter is known and bounded,
  so that a sensitive operation cannot be introduced without review and
  protection.
- **Risk:** An operation that is not recognised as sensitive is not protected,
  authorised or audited to the level its impact requires. Most financial and
  entitlement fraud is enabled by an operation that was added as a routine
  feature and never classified.
- **Applicability:** Applies to every business operation, including those exposed
  only through internal or administrative interfaces and background jobs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate every operation that changes state and record the business effect
     of each.
  2. Classify each as routine (no financial, entitlement or security impact),
     sensitive (financial or entitlement impact), or critical (security posture
     or account control).
  3. For each sensitive or critical operation, record the impact, the
     reversibility and the approval required.
  4. Confirm that the inventory is reviewed when a new operation is added, and
     that an operation that is not in the inventory cannot be deployed.
- **Expected Result:** Every operation is classified, and every sensitive or
  critical operation has its impact, reversibility and approval recorded.
- **Evidence:** The operation inventory, the classification record, and the
  deployment gate.
- **Remediation:** Add the missing operations to the inventory and classify them,
  then apply the controls in this checklist to each sensitive or critical
  operation according to its classification.
- **References:** OWASP ASVS v5.0.0, V2.3.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.1.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, CM-6,
  Configuration Settings — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSBIZOP-002 Financial Transaction Integrity Is Enforced

- **Requirement:** Every transaction that moves money or value is recorded as a
  single, complete, consistent unit that either succeeds in its entirety or is
  rolled back to the previous correct state, and a partial success is never
  visible to the user or to the ledger.
- **Security Objective:** The ledger is always in a consistent state, and a
  transaction cannot leave a partial effect.
- **Risk:** A transaction that is recorded in two steps — debit here, credit
  there — can be observed or interrupted between the steps, leaving the system in
  an inconsistent state and enabling double-spend or loss. The defect is
  invisible under happy-path testing.
- **Applicability:** Applies to every operation that moves money or value,
  including refunds, credits, rewards and internal transfers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each financial operation, identify the steps that write to the ledger
     and confirm that they are wrapped in a single transactional boundary.
  2. Confirm that a failure at any step rolls back all preceding writes within
     the boundary.
  3. Confirm that a partial success is never committed and never visible to the
     user or to a subsequent read.
  4. Interrupt a transaction between steps in a non-production environment and
     confirm that the ledger is unchanged.
- **Expected Result:** Every financial transaction is atomic, and an interrupted
  transaction leaves no trace.
- **Evidence:** The transaction boundary in the source, the rollback test result,
  and the ledger state after interruption.
- **Remediation:** Wrap the ledger writes in a single transaction with rollback
  on failure, and ensure that no intermediate state is committed or returned to
  the user. Where the transaction spans an external system, use a saga or an
  outbox pattern with compensating actions and a reconciliation job.
- **References:** OWASP ASVS v5.0.0, V2.3.3 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AU-9, Protection of Audit Information —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> OWASP Top 10:2025, A04
  Insecure Design — <https://top10.owasp.org/2025/>

### WEB-SENSBIZOP-003 Double-Spend and Duplicate Redemption Are Prevented

- **Requirement:** Where an operation redeems, spends or consumes a unit of
  value — a payment, a coupon, a credit, a voucher, a gift card — a second
  attempt with the same reference is detected and rejected, and the rejection
  does not create a new side effect.
- **Security Objective:** A unit of value cannot be consumed more than once,
  even under replay, retry or concurrency.
- **Risk:** A double-spend occurs when the same payment reference, coupon code
  or voucher is accepted twice because the consumption was not idempotent. The
  attacker replays a captured request, retries after a timeout, or sends two
  concurrent requests, and the system honours both. The loss is direct and
  immediate.
- **Applicability:** Applies to every operation that consumes a unit of value,
  including partial redemptions and refunds.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each redemption operation, confirm that a unique reference is required
     and recorded at consumption time.
  2. Confirm that a second request with the same reference returns the stored
     result without re-executing the consumption.
  3. Replay a captured redemption request and confirm that it is rejected or
     returns the stored result.
  4. Issue two concurrent redemption requests with the same reference and confirm
     that exactly one succeeds.
- **Expected Result:** A repeated reference is detected and rejected or returns
  the stored result, with no new side effect.
- **Evidence:** The idempotency mechanism, the replay test result, and the
  concurrent test result.
- **Remediation:** Require a unique reference on every redemption, store the
  reference with the result in a unique-constrained column, and return the stored
  result on a repeat. Combine with the atomic consumption control in
  WEB-RACE-003 so that a concurrent replay cannot slip through.
- **References:** OWASP ASVS v5.0.0, V2.3.4 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.3.3 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-4,
  Information Flow Enforcement — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSBIZOP-004 Account Enumeration Is Prevented at the Business Level

- **Requirement:** Where an operation's behaviour reveals whether an account
  exists — a registration that says "email already in use", a password reset
  that says "no account with that email", a login that says "account not found" —
  the response is made indistinguishable for existing and non-existing accounts,
  or the operation is gated behind an authenticated session that already
  establishes the account.
- **Security Objective:** An attacker cannot determine which accounts exist by
  observing the application's responses.
- **Risk:** Account enumeration enables credential stuffing, targeted phishing
  and social engineering. A response that differs by a few bytes or a few
  milliseconds between an existing and a non-existing account is enough to
  enumerate the user base, and the difference is often in the timing rather than
  the body.
- **Applicability:** Applies to every operation that accepts an account
  identifier from an unauthenticated or partially authenticated caller,
  including registration, password reset, account recovery and invitation flows.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation, submit a request for an account that is known to exist
     and one for an account that is known not to exist.
  2. Compare the response status code, body, headers and timing.
  3. Confirm that the responses are indistinguishable, or that the operation is
     gated behind an authenticated session.
  4. Where a response must differ — for example, a password reset that sends an
     email — confirm that the difference is in the side effect and not in the
     response to the caller.
- **Expected Result:** The responses for existing and non-existing accounts are
  indistinguishable, or the operation requires an authenticated session.
- **Evidence:** The paired request and response excerpts, the timing
  measurement, and the session gate where one applies.
- **Remediation:** Return a generic response for both cases, perform the same
  work regardless of whether the account exists, and send any notification
  asynchronously. Where timing differs, add a constant-time delay or process
  both paths through the same code.
- **References:** OWASP ASVS v5.0.0, V2.2.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AC-7, Unsuccessful Logon Attempts —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> OWASP Cheat Sheet Series,
  Authentication —
  <https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html>

### WEB-SENSBIZOP-005 Resource Enumeration Is Prevented

- **Requirement:** Where an operation accepts a resource identifier, the
  response does not reveal whether the resource exists, and an identifier that
  does not resolve returns the same response as an identifier that resolves but
  is not accessible to the caller.
- **Security Objective:** An attacker cannot enumerate resources by observing the
  application's responses.
- **Risk:** Resource enumeration — probing for valid order numbers, invoice IDs,
  document tokens or account numbers — reveals the existence and often the
  volume of a resource, and enables targeted access attempts. A 404 for a
  non-existent resource and a 403 for a forbidden one is enough to enumerate.
- **Applicability:** Applies to every operation that accepts a resource
  identifier from a caller, including those that return a redirect or a
  download.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation, submit a request with an identifier that is known to
     exist and one with an identifier that is known not to exist, and compare
     the responses.
  2. Confirm that both return the same status code and body, or that both return
     a generic not-found response.
  3. Confirm that the response does not leak existence through headers, timing,
     redirects or error messages.
  4. Where resources are identified by a sequential or predictable identifier,
     confirm that the identifier is replaced with an unguessable value.
- **Expected Result:** A non-existent resource and an inaccessible resource are
  indistinguishable to the caller.
- **Evidence:** The paired request and response excerpts, the timing
  measurement, and the identifier scheme.
- **Remediation:** Return a single generic not-found response for both cases,
  process both through the same code path, and replace sequential identifiers
  with unguessable values. Where a redirect or download is involved, return the
  same redirect target or error for both.
- **References:** OWASP ASVS v5.0.0, V4.1.1 — <https://asvs.owasp.org/> OWASP
  ASVS v5.0.0, V2.2.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, AC-3,
  Access Enforcement — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSBIZOP-006 Every Sensitive Operation Is Authorised at the Point of Execution

- **Requirement:** Every sensitive operation verifies, at the moment it is
  executed, that the caller is authorised to perform it against the specific
  resource and in the specific context, and the authorisation is not cached from
  an earlier request or assumed from the caller's role alone.
- **Security Objective:** An operation cannot be performed by a caller who is not
  authorised for it at the moment of execution.
- **Risk:** An authorisation check that runs at request receipt but not at
  execution, or that checks only the caller's role, allows an operation to be
  performed after the permission has been revoked or against a resource the role
  does not cover. The gap is exploited by holding a session open across a
  permission change, or by substituting a resource identifier.
- **Applicability:** Applies to every sensitive or critical operation, including
  those performed by background jobs and integrations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation, locate the authorisation check and confirm that it runs
     immediately before the state write.
  2. Confirm that the check evaluates the caller against the specific resource
     and context, not only the caller's role.
  3. Revoke the permission between the check and the write in a non-production
     environment and confirm that the operation fails.
  4. Substitute a resource identifier the caller is not authorised for and
     confirm that the operation fails with a defined error.
- **Expected Result:** The authorisation is evaluated at execution time against
  the specific resource, and both a revoked permission and a substituted
  resource fail the operation.
- **Evidence:** The authorisation check in the source, the revoked-permission test
  result, and the substituted-resource test result.
- **Remediation:** Move the authorisation check to immediately before the state
  write, evaluate it against the specific resource and context, and fail the
  operation with a defined error if it does not pass. Do not cache an
  authorisation decision across requests.
- **References:** OWASP ASVS v5.0.0, V4.1.3 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AC-3, Access Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> OWASP Top 10:2025, A01
  Broken Access Control — <https://top10.owasp.org/2025/>

### WEB-SENSBIZOP-007 Every Sensitive Operation Is Recorded in an Audit Log

- **Requirement:** Every sensitive or critical operation produces an audit record
  that captures who performed it, what was performed, against which resource, when
  it occurred, from where, and with what outcome, and the record is written to a
  store that the application cannot modify or delete.
- **Security Objective:** A sensitive operation can be reconstructed after the
  fact, and the record cannot be tampered with by the party who performed the
  operation.
- **Risk:** An operation that leaves no record cannot be investigated, and a
  record that the application can modify is a record that an attacker can erase.
  The absence of an audit trail is the reason most financial and entitlement
  fraud is discovered late and cannot be attributed.
- **Applicability:** Applies to every sensitive or critical operation, including
  those that fail.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation, trigger it and locate the resulting audit record.
  2. Confirm that the record captures the actor, the action, the resource, the
     timestamp, the source, and the outcome.
  3. Confirm that a failed operation also produces a record.
  4. Confirm that the audit store is separate from the application's data store
     and that the application's credentials do not grant modify or delete
     permission on it.
- **Expected Result:** Every sensitive operation produces a complete, tamper-
  resistant audit record, including failures.
- **Evidence:** The audit record for a successful and a failed operation, and the
  permission configuration of the audit store.
- **Remediation:** Add the audit write to the operation, capture all required
  fields, write to a separate append-only store, and restrict the application's
  credentials to insert only. Where the store cannot be made append-only,
  forward the record to a separate system of record.
- **References:** OWASP ASVS v5.0.0, V2.3.5 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> NIST SP 800-53 Rev. 5,
  AU-9, Protection of Audit Information —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SENSBIZOP-008 Sensitive Operations Are Monitored for Abuse

- **Requirement:** Sensitive operations are monitored against defined thresholds
  for volume, value, velocity and geographic or behavioural anomaly, and an
  alert is raised when a threshold is exceeded, and the alert is delivered to a
  person who can act on it.
- **Security Objective:** Abuse of a sensitive operation is detected while it is
  happening rather than after the damage is done.
- **Risk:** An operation that is not monitored is an operation whose abuse is
  discovered by the customer or the regulator. Monitoring that exists but is not
  alerted on, or that is alerted to a channel no one reads, provides no
  protection.
- **Applicability:** Applies to every sensitive or critical operation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each operation, confirm that a monitoring rule exists with a threshold
     for volume, value, velocity or anomaly.
  2. Confirm that the rule raises an alert when the threshold is exceeded, and
     that the alert is delivered to a named recipient or on-call rotation.
  3. Confirm that the threshold and the recipient are reviewed at a defined
     interval, and that a change to either requires authorisation.
  4. Confirm that the monitoring covers failed operations as well as successful
     ones.
- **Expected Result:** Every sensitive operation is monitored with an alerted
  threshold, and the alert reaches a person who can act on it.
- **Evidence:** The monitoring configuration, the alert definition, and the
  delivery record.
- **Remediation:** Define the threshold from the operation's normal volume and
  value, configure the alert with a recipient and an escalation path, and review
  both at a defined interval. Where monitoring cannot be added to the operation
  directly, monitor the audit log for the operation's event type.
- **References:** OWASP ASVS v5.0.0, V2.4.1 — <https://asvs.owasp.org/> NIST SP
  800-53 Rev. 5, SI-4, Information System Monitoring —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> OWASP Top 10:2025, A09
  Security Logging and Alerting Failures — <https://top10.owasp.org/2025/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SENSBIZOP-001 | Sensitive Business Operations Are Identified and Classified | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-002 | Financial Transaction Integrity Is Enforced | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-003 | Double-Spend and Duplicate Redemption Are Prevented | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-004 | Account Enumeration Is Prevented at the Business Level | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-005 | Resource Enumeration Is Prevented | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-006 | Every Sensitive Operation Is Authorised at the Point of Execution | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-007 | Every Sensitive Operation Is Recorded in an Audit Log | Required | NOT-TESTED | | | | |
| WEB-SENSBIZOP-008 | Sensitive Operations Are Monitored for Abuse | Required | NOT-TESTED | | | | |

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

- OWASP ASVS v5.0.0, _Application Security Verification Standard_ —
  <https://asvs.owasp.org/> — OWASP Foundation
- OWASP Cheat Sheet Series, _Authentication Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html>
- OWASP Top 10:2025 — <https://top10.owasp.org/2025/>
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
