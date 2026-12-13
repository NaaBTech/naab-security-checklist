# Security Event Logging

## Metadata

- **Checklist ID:** WEB-SECEVTLOG
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Web applications and APIs that handle authentication,
  authorisation or sensitive data
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A security event that is not logged is a security event that did not happen, as
far as the defender is concerned. An attacker who probes authentication,
authorisation and the application's security controls learns the system's
behaviour without leaving a trace, and the defender never sees the pattern until
the breach is reported by someone else. This checklist states the requirements
that every application must satisfy for security event logging: the events are
defined and documented, authentication events are logged, authorisation failures
are logged, the audit trail is protected from modification, the logs are
centralised and tamper-protected, retention is defined, the logs are readable
and correlated, and the logging feeds security monitoring. The requirements are
drawn from OWASP ASVS V16 Security Logging and Error Handling, with OWASP Top
10:2025 category A09 providing the risk framing.

## 2. Scope

**In scope**

- The definition and documentation of the security events the application logs
- Authentication and authorisation event logging
- The integrity and protection of the audit trail
- The centralisation, retention and correlation of logs
- The integration of logging with security monitoring

**Out of scope**

- Error handling and exception management — see
  [Error Handling](web-error-handling.md)
- Input validation and output encoding — see Input Validation and Output Encoding
- Transport and TLS configuration — see Secure Communication
- Identity provider configuration — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)

## 3. Applicability

Every control applies to every web application and API that handles
authentication, authorisation or sensitive data. A component that cannot satisfy
a control records it as not applicable with a written justification, and the
residual risk is recorded.

## 4. Prerequisites

- **Access required:** the application source, the log inventory, the log
  storage configuration, and the security monitoring configuration.
- **Permissions:** read access to the logs and the monitoring configuration,
  and authenticated access sufficient to exercise authentication and
  authorisation paths.
- **Preparation:** record the log destination, the log format, the defined
  retention period, and the list of security events the application is expected
  to log.
- **Authorisation:** verification procedures that submit authentication
  attempts are active checks. They require written authorisation for the
  environment under test and a defined test account. The cleanup step removes
  any data created during the test.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-SECEVTLOG-001 … WEB-SECEVTLOG-009 | Passive configuration and record review, plus active authentication tests against a test account | No — tests are confined to a test account |

No control in this checklist modifies production data. Active authentication
tests are performed against a test account only.

## 5. Security Checklist

### WEB-SECEVTLOG-001 Security Events Are Defined and Documented

- **Requirement:** The application maintains an inventory that documents the
  logging performed at each layer of the technology stack: what events are
  logged, the log format, where the logging is stored, how it is used, how
  access to it is controlled, and for how long logs are kept.
- **Security Objective:** The set of security events the application is
  responsible for is known and bounded, so that a missing event is detectable.
- **Risk:** An undocumented logging contract is one that no one has reviewed,
  and the implementation drifts from whatever the original author intended. A
  new feature ships without logging, a log field is removed without anyone
  noticing, and the defender discovers the gap only when an incident cannot be
  investigated. The absence of an inventory is the absence of every logging
  control.
- **Applicability:** Applies to every application. The inventory is
  organisation-specific and must be referenced by location.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Locate the log inventory for the application.
  2. Confirm that it documents, for each layer of the stack, the events
     logged, the format, the storage location, the use, the access control and
     the retention period.
  3. Compare the inventory against the events the application actually logs,
     by exercising the application and inspecting the logs.
  4. Record the events that are logged but not inventoried, and the events
     that are inventoried but not logged.
  5. Confirm that the inventory is owned and reviewed at a defined interval.
- **Expected Result:** The inventory exists, is complete for every layer, and
  matches the application's actual logging.
- **Evidence:** The log inventory and the comparison result.
- **Remediation:** Create or update the log inventory to cover every layer of
  the stack, and bring the application's logging into line with it. Where the
  application logs more than the inventory states, update the inventory;
  where it logs less, add the logging.
- **References:** OWASP ASVS v5.0.0, V16.1.1 —
  <https://asvs.owasp.org/>; NIST SP 800-92, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WEB-SECEVTLOG-002 Security Event Logging Captures Authentication Outcomes

- **Requirement:** The application logs all authentication operations,
  including successful and unsuccessful attempts, and collects additional
  metadata such as the type of authentication and the factors used.
- **Security Objective:** Every authentication attempt leaves an evidence trail
  that can be correlated and investigated.
- **Risk:** An authentication attempt that is not logged is an attempt the
  defender never sees. The attacker who brute-forces credentials, sprays
  passwords or replays tokens does so invisibly, and the defender learns of
  the compromise only when the account is used for something else. The absence
  of authentication logging means the most common attack vector is the one
  with no telemetry.
- **Applicability:** Applies to every application that authenticates users.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate successfully and confirm that a log entry is written with
     the event type, the time, the source address, the account, and the
     authentication method and factors used.
  2. Submit an incorrect credential and confirm that a log entry is written
     for the failed attempt, with the same metadata.
  3. Confirm that both events are distinguishable in the log.
  4. Confirm that the log entry does not contain the credential itself.
  5. Confirm that the logging covers every authentication path the
     application supports (password, token, single sign-on, multi-factor).
- **Expected Result:** Every authentication attempt, successful or not,
  produces a log entry with the required metadata and no credential.
- **Evidence:** The log entries for the successful and failed attempts.
- **Remediation:** Add logging to every authentication path, covering success
  and failure, and include the event type, the time, the source, the account
  and the method and factors used. Ensure that credentials are never logged.
- **References:** OWASP ASVS v5.0.0, V16.3.1 —
  <https://asvs.owasp.org/>; OWASP Top 10:2025, A07 —
  <https://top10.owasp.org/>

### WEB-SECEVTLOG-003 Failed Authorisation Attempts Are Logged

- **Requirement:** The application logs failed authorisation attempts, and at
  the highest verification level logs all authorisation decisions, including
  when sensitive data is accessed, without logging the sensitive data itself.
- **Security Objective:** An authorisation failure or a sensitive access leaves
  an evidence trail.
- **Risk:** An authorisation failure that is not logged is a probe the
  defender never sees. The attacker who enumerates object identifiers or
  attempts to access resources they do not own learns which requests fail and
  which succeed, and the defender sees neither. The absence of
  authorisation-failure logging means the most common access-control attack
  is invisible.
- **Applicability:** Applies to every application that enforces authorisation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. As an authenticated user, request a resource the user is not authorised
     to access and confirm that the request is denied.
  2. Confirm that a log entry is written for the denial, with the time, the
     source, the account, the resource and the action attempted.
  3. Confirm that the log entry does not contain the sensitive data of the
     resource.
  4. Confirm that the logging covers every authorisation decision point in
     the application, not only the ones that fail.
  5. Confirm that the log format is consistent with the common format used
     by the log processor.
- **Expected Result:** Every failed authorisation attempt produces a log entry
  with the required metadata and no sensitive data.
- **Evidence:** The log entries for the denied requests.
- **Remediation:** Add logging to every authorisation decision point, and
  include the time, the source, the account, the resource and the action. Log
  sensitive-data access without logging the data itself. Use the common log
  format.
- **References:** OWASP ASVS v5.0.0, V16.3.2 —
  <https://asvs.owasp.org/>; OWASP Top 10:2025, A01 —
  <https://top10.owasp.org/>

### WEB-SECEVTLOG-004 Attempts to Bypass Security Controls Are Logged

- **Requirement:** The application logs the security events defined in the
  documentation and also logs attempts to bypass security controls, such as
  input validation, business logic and anti-automation controls.
- **Security Objective:** A probe against a security control leaves an evidence
  trail.
- **Risk:** An attacker who tests an input validation rule, a business logic
  check or an anti-automation control learns the rule's behaviour from the
  response. If the probe is not logged, the attacker can refine the attack
  without the defender ever seeing the attempts. The absence of
  bypass-attempt logging means the attacker has unlimited attempts with no
  consequence.
- **Applicability:** Applies to every application that enforces security
  controls.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the security controls the application enforces: input
     validation, business logic, anti-automation.
  2. Submit a request that violates each control and confirm that the request
     is rejected.
  3. Confirm that a log entry is written for each rejection, with the
     control, the time, the source and the account.
  4. Confirm that the log entry does not contain the malicious payload in a
     form that could be replayed.
  5. Confirm that the logging covers every control listed in the
     documentation.
- **Expected Result:** Every bypass attempt produces a log entry with the
  required metadata.
- **Evidence:** The log entries for the rejected requests.
- **Remediation:** Add logging to every security control failure, and include
  the control, the time, the source and the account. Ensure that the logging
  cannot be bypassed by a code path that handles the failure without
  logging.
- **References:** OWASP ASVS v5.0.0, V16.3.3 —
  <https://asvs.owasp.org/>; OWASP Top 10:2025, A09 —
  <https://top10.owasp.org/>

### WEB-SECEVTLOG-005 Logs Are Protected from Unauthorised Access and Modification

- **Requirement:** Logs are protected from unauthorised access and cannot be
  modified, and access to them is controlled according to the log inventory.
- **Security Objective:** An attacker who compromises the application cannot
  read or alter the audit trail.
- **Risk:** Logs that can be read by an attacker reveal the application's
  behaviour and the defender's detection logic. Logs that can be modified
  by an attacker are no longer evidence: the attacker deletes the entries
  that describe the attack and the incident investigation fails. The absence
  of log protection means the audit trail is as trustworthy as the
  application that writes it.
- **Applicability:** Applies to every application that writes logs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the permissions on the log storage and confirm that only the
     authorised identities can read or write it.
  2. Attempt to read the logs as an unauthorised identity and confirm that
     access is denied.
  3. Attempt to modify a log entry as an unauthorised identity and confirm
     that modification is denied.
  4. Confirm that the application's runtime identity cannot modify logs
     after they are written.
  5. Confirm that access to the logs is reviewed at a defined interval.
- **Expected Result:** Logs are readable and writable only by authorised
  identities, and the application cannot modify them after writing.
- **Evidence:** The permission configuration and the access review record.
- **Remediation:** Restrict log access to the authorised identities defined in
  the inventory, and ensure that the application writes logs but cannot
  modify them. Use append-only storage or a separate log account where the
  platform supports it.
- **References:** OWASP ASVS v5.0.0, V16.4.2 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, AU-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SECEVTLOG-006 Logs Are Transmitted to a Logically Separate System

- **Requirement:** Logs are securely transmitted to a logically separate system
  for analysis, detection, alerting and escalation, so that a breach of the
  application does not compromise the logs.
- **Security Objective:** The audit trail survives a compromise of the
  application.
- **Risk:** Logs stored on the same host as the application are logs the
  attacker can delete. A breach that gives the attacker host access gives
  them the logs, and the incident investigation has no evidence. The absence
  of log centralisation means the defender's evidence is only as safe as the
  system that was breached.
- **Applicability:** Applies to every application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the log forwarding configuration and confirm that logs are
     transmitted to a separate system.
  2. Confirm that the transmission is encrypted in transit.
  3. Confirm that the destination system is not the same host or account as
     the application.
  4. Confirm that a failure to forward is detected and alerted.
  5. Confirm that the application continues to log locally when forwarding
     fails, so that no event is lost.
- **Expected Result:** Logs are forwarded encrypted to a separate system, and
  a forwarding failure is detected.
- **Evidence:** The forwarding configuration and the destination system
  record.
- **Remediation:** Configure log forwarding to a separate system over an
  encrypted channel, and alert on forwarding failure. Ensure that the
  destination is not reachable from the application's identity.
- **References:** OWASP ASVS v5.0.0, V16.4.3 —
  <https://asvs.owasp.org/>; NIST SP 800-92, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/92/final>

### WEB-SECEVTLOG-007 Log Injection Is Prevented

- **Requirement:** All logging components appropriately encode data to prevent
  log injection, so that an attacker cannot forge log entries or break the
  log format by supplying crafted input.
- **Security Objective:** A log entry cannot be forged or split by
  attacker-controlled input.
- **Risk:** An attacker who can inject a newline or a control character into a
  logged value can forge a log entry, hide an event inside another entry, or
  break the parser that reads the log. The defender reading the log sees a
  fabricated event or misses a real one. The absence of encoding means the
  log format is attacker-controllable.
- **Applicability:** Applies to every application that logs
  attacker-influenced data.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Submit a request whose parameter contains a newline and a forged log
     entry.
  2. Inspect the resulting log and confirm that the injected content is
     encoded or rejected, and that no new log entry was created.
  3. Inspect the logging code to confirm that values are encoded before
     being written.
  4. Confirm that the log format uses a structured format (such as JSON) that
     is resistant to injection.
  5. Confirm that the encoding covers every field that can contain
     attacker-influenced data.
- **Expected Result:** No injected newline or control character creates a new
  log entry.
- **Evidence:** The test request and the resulting log entry.
- **Remediation:** Encode every logged value before writing, and use a
  structured log format that is resistant to injection. Validate that the
  encoding covers every field that can contain attacker-influenced data.
- **References:** OWASP ASVS v5.0.0, V16.4.1 —
  <https://asvs.owasp.org/>; OWASP Cheat Sheet Series, _Logging Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html>

### WEB-SECEVTLOG-008 Logs Are Readable, Correlated and Retained

- **Requirement:** Logs can be read and correlated by the log processor in use,
  preferably using a common logging format, and each log entry includes the
  necessary metadata (when, where, who, what) to investigate the timeline of
  an event, and logs are retained for the period documented in the inventory.
- **Security Objective:** An event can be reconstructed across components and
  over time.
- **Risk:** Logs that cannot be parsed by the processor are logs that cannot
  be searched, and a log entry without a timestamp, a source and an identity
  cannot be placed in a timeline. The defender who cannot correlate events
  across components cannot reconstruct an attack. Logs retained for too short
  a period are gone before the incident is discovered; logs retained for too
  long are a data-protection liability.
- **Applicability:** Applies to every application that writes logs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the log format is consistent and parseable by the log
     processor.
  2. Inspect a sample of log entries and confirm that each includes the
     time, the source, the identity (where known) and the event.
  3. Confirm that time sources are synchronised and that timestamps use UTC
     or include an explicit offset.
  4. Confirm that the retention period is documented in the inventory and
     matches the configured retention.
  5. Confirm that logs older than the retention period are deleted or
     archived according to the documented policy.
- **Expected Result:** Logs are parseable, contain the required metadata, use
  synchronised UTC timestamps, and are retained for the documented period.
- **Evidence:** The log format documentation, a sample log entry, and the
  retention configuration.
- **Remediation:** Adopt a common log format, and ensure that every entry
  includes the time, the source, the identity and the event. Synchronise time
  sources and use UTC. Configure retention to match the documented period,
  and automate deletion or archival.
- **References:** OWASP ASVS v5.0.0, V16.2.1 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V16.2.2 —
  <https://asvs.owasp.org/>; OWASP ASVS v5.0.0, V16.2.4 —
  <https://asvs.owasp.org/>

### WEB-SECEVTLOG-009 Security Monitoring Consumes and Acts on the Logs

- **Requirement:** Logs are used for analysis, detection, alerting and
  escalation, and the security monitoring integration covers the events
  defined in the inventory, with alerting on the events that require a
  response.
- **Security Objective:** A security event triggers a response, not only a
  record.
- **Risk:** Logs that are written but never read are a write-only audit
  trail. The attacker who triggers a thousand failed authentications gets no
  response, because no one is watching. The absence of monitoring means the
  logging investment produces no security outcome, and the detection time is
  the time it takes someone to notice by accident.
- **Applicability:** Applies to every application in scope of the security
  monitoring programme.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the security monitoring configuration and confirm that the
     application's logs are a monitored source.
  2. Confirm that alerts exist for the events defined in the inventory that
     require a response.
  3. Confirm that the alerts route to a person or team who can act on them.
  4. Trigger a monitored event in a test environment and confirm that the
     alert fires.
  5. Confirm that the monitoring covers both the application logs and the
     forwarded centralised logs.
- **Expected Result:** The application's logs are monitored, alerts fire on
  the defined events, and the alerts route to a responder.
- **Evidence:** The monitoring configuration, the alert definitions, and the
  test alert result.
- **Remediation:** Add the application's logs as a monitored source, define
  alerts for the events that require a response, and route the alerts to a
  responder. Test the alert path end to end.
- **References:** OWASP ASVS v5.0.0, V16.3.3 —
  <https://asvs.owasp.org/>; OWASP Top 10:2025, A09 —
  <https://top10.owasp.org/>; NIST SP 800-53 Rev. 5, AU-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SECEVTLOG-001 | Security Events Are Defined and Documented | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-002 | Security Event Logging Captures Authentication Outcomes | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-003 | Failed Authorisation Attempts Are Logged | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-004 | Attempts to Bypass Security Controls Are Logged | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-005 | Logs Are Protected from Unauthorised Access and Modification | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-006 | Logs Are Transmitted to a Logically Separate System | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-007 | Log Injection Is Prevented | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-008 | Logs Are Readable, Correlated and Retained | Required | NOT-TESTED | | | | |
| WEB-SECEVTLOG-009 | Security Monitoring Consumes and Acts on the Logs | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2024) —
  <https://asvs.owasp.org/> — OWASP Foundation
- OWASP Top 10:2025 — <https://top10.owasp.org/> — OWASP Foundation
- OWASP Cheat Sheet Series, _Logging Cheat Sheet_ —
  <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html> — OWASP Foundation
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
