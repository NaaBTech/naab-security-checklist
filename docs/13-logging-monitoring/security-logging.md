# Security Logging Checklist

## Metadata

- **Checklist ID:** LOG-SECURITY
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise applications, APIs, identity providers, operating systems, and cloud workloads
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Security logging provides the primary evidentiary record for detecting unauthorized activity, reconstructing attack timelines, and
demonstrating control effectiveness during audits. When applications and infrastructure omit critical authentication, authorization, or
error
events—or emit unstructured, unencoded text containing raw credentials—security operations teams lose visibility and logs themselves become
an attack vector or data leakage liability.

This checklist establishes verifiable requirements for what security events must be captured, how log schemas and inventories must be
governed, and how sensitive data and injection payloads must be handled before records leave the producer. It aligns with OWASP ASVS
v5.0.0 Chapter V16, OWASP Top 10:2025 A09, NIST SP 800-92, and NIST SP 800-53 Rev. 5 AU-2 and AU-3 controls.

## 2. Scope

**In scope**

- Enterprise Security Logging Inventory and Coverage (`LOG-SECURITY-001`)
- Authentication Success and Failure Event Capture (`LOG-SECURITY-002`)
- Authorization Denials and Sensitive Data Access Logging (`LOG-SECURITY-003`)
- Standardized Structured Event Schema and Metadata (`LOG-SECURITY-004`)
- Sensitive Credential and Token Redaction in Logs (`LOG-SECURITY-005`)
- Log Injection Output Encoding and Neutralization (`LOG-SECURITY-006`)

**Out of scope**

- Privileged administrative audit trails and OS-level audit daemon configuration (see [Audit Trails](audit-trails.md) and
  [03 · Server & OS Security](../03-server-os-security/index.md)).
- Centralized log transport, storage integrity, retention, and SIEM correlation (see [Centralized Logging](centralized-logging.md),
  [Log Integrity](log-integrity.md), and [Security Event Correlation](security-event-correlation.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All internet-facing and internal business applications, APIs, microservices, and identity platforms.
- All logging pipelines, application frameworks, and structured telemetry producers operating in production and pre-production environments.
- High-assurance workloads handling regulated personal data, financial records, or privileged access decisions where full authorization
  auditing is required.

## 4. Prerequisites

- **Access required:** Read-only access to logging inventories, application logging configurations, sample log indices in the SIEM or log
  store, and source code or framework middleware configurations.
- **Permissions:** Security auditor read permissions on log management consoles, code repositories, and staging test environments.
- **Preparation:** Obtain the current system architecture diagram and logging inventory before initiating verification.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Reviewing inventories, configuration files, and historical log records in the SIEM is passive and safe to perform against production.
- Active negative testing—such as submitting crafted newline payloads for log injection or triggering intentional authorization
  failures—MUST
  be executed only in staging or non-production environments during an approved test window.

## 5. Security Checklist

### LOG-SECURITY-001 Enterprise Security Logging Inventory and Coverage

- **Requirement:** Organizations MUST maintain a current logging inventory documenting the logging performed at every layer of each
  application and infrastructure stack, specifying logged event types, formats, storage destinations, access controls, and retention
  periods.
- **Security Objective:** Ensure complete visibility over where security telemetry originates and prevent unmonitored shadow log streams.
- **Risk:** Without an authoritative inventory, critical components silently fail to emit security logs or write sensitive records to
  undocumented local files that never reach security monitoring.
- **Applicability:** All production applications, APIs, identity services, and supporting infrastructure platforms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the logging inventory artifact for the in-scope system and cross-reference it against the current asset and service catalog.
  2. Verify that each application tier, identity provider, API gateway, database, and host OS lists its logged event categories, format,
     destination, access control group, and retention period.
  3. Inspect runtime logging configuration on sampled hosts and services to confirm no undocumented local log files or external sinks exist.

     ```bash
     grep -rn "LogLevel\|appender\|Syslog\|FileHandler" /etc/app/ /opt/service/config/
     ```

- **Expected Result:** Every in-scope component is mapped in the logging inventory with complete attributes, and runtime configurations
  match
  only documented destinations.
- **Evidence:** Approved logging inventory extract, asset-to-inventory reconciliation matrix, and sampled configuration excerpts.
- **Remediation:** Document missing layers, formats, destinations, and retention rules in the central logging inventory, remove undocumented
  log sinks, and update deployment templates to enforce inventory registration.
- **References:** OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V16.2.3 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 2 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-SECURITY-002 Authentication Success and Failure Event Capture

- **Requirement:** Applications, identity providers, and infrastructure services MUST log all authentication operations, including both
  successful and unsuccessful login attempts, multi-factor authentication challenges, token issuance, and session termination events.
- **Security Objective:** Provide reliable visibility into credential stuffing, brute-force attacks, anomalous logins, and account takeover
  campaigns.
- **Risk:** Omitting failed or successful authentication events prevents detection of password spraying, unauthorized token minting, and
  compromised account usage during incident investigation.
- **Applicability:** All systems performing user, service, or workload authentication.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review identity provider and application authentication middleware configurations to confirm logging is enabled for success, failure,
     MFA outcome, and logout events.
  2. Perform one valid and one invalid authentication attempt in a staging environment using a test account.
  3. Query the log repository for the test timestamp and actor identifier to inspect the emitted events.

     ```bash
     curl -s -X GET "https://siem.example.internal/api/v1/search?q=event.category:authentication+AND+user.name:test-audit" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

- **Expected Result:** Both the successful and failed authentication records appear in the log store with timestamp, source IP, target
  identity, authentication method, factor used, and outcome.
- **Evidence:** Authentication middleware configuration excerpt and SIEM query output showing both success and failure records.
- **Remediation:** Enable authentication event hooks in the identity provider and application security middleware to emit structured records
  for every login, MFA, and session lifecycle event, then re-test.
- **References:** OWASP ASVS v5.0.0, V16.3.1 — <https://asvs.owasp.org/>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, AU-14 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.5 — <https://www.cisecurity.org/controls>

### LOG-SECURITY-003 Authorization Denials and Sensitive Data Access Logging

- **Requirement:** Systems MUST log all failed authorization attempts across endpoints and resources, and high-assurance systems handling
  regulated or sensitive data MUST additionally log permitted access decisions to sensitive records without recording the sensitive payload.
- **Security Objective:** Detect horizontal and vertical privilege escalation probes and maintain accountability over sensitive data reads.
- **Risk:** Unlogged authorization denials hide reconnaissance and broken object-level authorization probing, while missing sensitive-access
  logs prevent determining which records an insider or compromised account viewed.
- **Applicability:** All multi-user applications, APIs, and services enforcing role-based or attribute-based access control.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect authorization policy enforcement points and API gateway access logging settings.
  2. In staging, issue a request from an unprivileged test account to a restricted administrative endpoint and confirm HTTP 403 denial.
  3. Verify the log record captures the requesting principal, target resource, required permission, and denial decision without leaking
     sensitive record content.
- **Expected Result:** Authorization failures generate structured audit events containing actor, action, target object identifier, and deny
  reason; sensitive data reads are logged where required without exposing payload values.
- **Evidence:** Policy enforcement configuration and corresponding log entries from staging authorization tests.
- **Remediation:** Instrument authorization middleware and policy decision points (OPA, RBAC filters, API gateways) to emit an audit
  event on
  every deny decision and sensitive resource read.
- **References:** OWASP ASVS v5.0.0, V16.3.2 — <https://asvs.owasp.org/>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-SECURITY-004 Standardized Structured Event Schema and Metadata

- **Requirement:** Every security log entry MUST be emitted in a machine-parseable structured format (such as JSON or RFC 5424 syslog) and
  include mandatory context fields covering when (UTC timestamp), where (host, service, environment), who (actor, session, source IP), and
  what (event type, target resource, outcome).
- **Security Objective:** Enable reliable automated parsing, cross-system timeline reconstruction, and deterministic SIEM field extraction.
- **Risk:** Free-text or inconsistent log messages break SIEM parsers, omit critical attribution fields, and delay incident triage.
- **Applicability:** All application services, APIs, containers, and platform components producing security logs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Sample at least 100 recent security log events across representative producers in the log store.
  2. Validate JSON or RFC 5424 schema conformance and check for non-null `timestamp`, `service`, `actor`, `source_ip`, `action`, and
     `outcome` fields.

     ```bash
     jq -e 'select(.timestamp == null or .event.action == null or .event.outcome == null)' sampled-security-logs.ndjson
     ```

  3. Confirm timestamps include explicit UTC (`Z`) or offset notation.
- **Expected Result:** All sampled events conform to the organizational structured schema with zero missing mandatory who/what/when/where
  attributes.
- **Evidence:** Schema definition document and automated validation output showing zero missing mandatory fields across sampled events.
- **Remediation:** Adopt a shared structured logging library (aligned with OWASP Logging Vocabulary or ECS) and enforce schema validation in
  CI pipeline tests prior to deployment.
- **References:** OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V16.2.4 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Logging Cheat Sheet — <https://cheatsheetseries.owasp.org/>;
  IETF RFC 5424, Section 6 — <https://www.rfc-editor.org/info/rfc5424>

### LOG-SECURITY-005 Sensitive Credential and Token Redaction in Logs

- **Requirement:** Logging components MUST enforce data-classification-driven filtering so that passwords, cryptographic keys, API secrets,
  payment card data, and raw session tokens are never written in cleartext to logs; where correlation requires token traceability, only
  cryptographic hashes or masked prefixes MAY be recorded.
- **Security Objective:** Prevent logs from becoming a secondary credential store or regulatory data exposure vector.
- **Risk:** Cleartext secrets or bearer tokens in log indices allow anyone with log-read privileges—or an attacker who compromises the
  SIEM—to
  impersonate users and escalate privileges across systems.
- **Applicability:** All applications, reverse proxies, API gateways, and log shippers processing authenticated traffic or sensitive
  payloads.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect logging formatter and proxy access-log templates to verify `Authorization`, `Cookie`, `Set-Cookie`, and password fields are
     explicitly excluded or masked.
  2. Execute an automated regex scan across recent log archives in staging and production indices for bearer tokens, private keys, and
     password key-value pairs.

     ```bash
     rg -n -i "(authorization:\s*bearer|x-api-key:|-----BEGIN .* PRIVATE KEY-----|password=)" /var/log/app/
     ```

  3. Verify in staging that submitting a credential in a login or API request produces a masked or redacted log entry.
- **Expected Result:** No cleartext passwords, private keys, payment numbers, or unmasked session tokens appear in application or proxy
  logs.
- **Evidence:** Formatter redaction rules and log-scan output confirming zero cleartext credential matches.
- **Remediation:** Configure framework log scrubbers and reverse-proxy header filters to redact sensitive headers and body fields before
  serialization, and purge any historically exposed credentials from log indices.
- **References:** OWASP ASVS v5.0.0, V16.2.5 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Logging Cheat Sheet — <https://cheatsheetseries.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-3, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-SECURITY-006 Log Injection Output Encoding and Neutralization

- **Requirement:** All logging components MUST encode or neutralize untrusted user-supplied data before writing log records—stripping or
  escaping carriage returns, line feeds, control characters, and delimiter sequences—to prevent log forging and terminal escape injection.
- **Security Objective:** Preserve log record boundaries and protect log viewers and downstream parsers from crafted input manipulation.
- **Risk:** Unencoded CRLF characters allow attackers to forge synthetic log entries, obfuscate malicious actions, corrupt delimiter-based
  parsers, or inject ANSI escape sequences into analyst terminals.
- **Applicability:** All applications, APIs, and middleware logging user-controlled values such as usernames, headers, query parameters, and
  error inputs.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review application logging serializer code or library settings to verify JSON escaping or explicit CR/LF/control-character sanitization
     for untrusted inputs.
  2. In staging, send an HTTP request containing an embedded newline and synthetic log entry (e.g., `user%0d%0aINFO%20forged`) in a logged
     parameter such as `User-Agent` or login username.
  3. Inspect the resulting raw log file or SIEM record to confirm the input remains contained inside a single escaped field rather than
     creating a second log entry.
- **Expected Result:** Untrusted newline and control characters are escaped (e.g., `\r\n` or JSON-encoded) or replaced, and no forged log
  line is created.
- **Evidence:** Logging library configuration and raw staging log output showing safe escaping of the CRLF test payload.
- **Remediation:** Switch from string-concatenated text logging to a structured JSON serializer with strict control-character escaping, or
  apply a centralized sanitization wrapper to all logged user inputs.
- **References:** OWASP ASVS v5.0.0, V16.4.1 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series, Logging Cheat Sheet — <https://cheatsheetseries.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-10, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-SECURITY-001 | Enterprise Security Logging Inventory and Coverage | Required | `NOT-TESTED` | | | | |
| LOG-SECURITY-002 | Authentication Success and Failure Event Capture | Required | `NOT-TESTED` | | | | |
| LOG-SECURITY-003 | Authorization Denials and Sensitive Data Access Logging | Required | `NOT-TESTED` | | | | |
| LOG-SECURITY-004 | Standardized Structured Event Schema and Metadata | Required | `NOT-TESTED` | | | | |
| LOG-SECURITY-005 | Sensitive Credential and Token Redaction in Logs | Required | `NOT-TESTED` | | | | |
| LOG-SECURITY-006 | Log Injection Output Encoding and Neutralization | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Top 10 (2025), A09 Security Logging and Alerting Failures — <https://top10.owasp.org/> — CC-BY-SA-4.0
- OWASP Cheat Sheet Series, Logging Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-2, AU-3, AU-9, AU-14, SI-10, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- IETF RFC 5424, The Syslog Protocol (2009) — <https://www.rfc-editor.org/info/rfc5424> — IETF-TRUST-LEGAL
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
