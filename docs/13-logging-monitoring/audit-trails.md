# Audit Trails Checklist

## Metadata

- **Checklist ID:** LOG-AUDIT
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Identity providers, cloud control planes, databases, network appliances, and server platforms
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Audit trails record high-consequence administrative actions, identity lifecycle changes, security policy modifications, and unexpected
control failures in a form that supports non-repudiation and forensic accountability. Unlike general operational telemetry, audit trails
must
attribute privileged actions to an individual authenticated human or workload identity—even when shared accounts, sudo elevation, or
break-glass
roles are invoked—and must remain resilient when audit buffers approach capacity.

This checklist defines verifiable controls for privileged action auditing, identity and policy change tracking, actor attribution, audit
failure handling, and security bypass logging. It aligns with NIST SP 800-53 Rev. 5 (AU-2, AU-3, AU-5, AU-12), OWASP ASVS v5.0.0 V16.3, and
NIST SP 800-92.

## 2. Scope

**In scope**

- Privileged Account and Administrative Action Auditing (`LOG-AUDIT-001`)
- Identity Lifecycle and Entitlement Change Recording (`LOG-AUDIT-002`)
- Security Policy and Configuration Modification Tracking (`LOG-AUDIT-003`)
- Audit Trail Completeness and Unrepudiated Actor Attribution (`LOG-AUDIT-004`)
- Audit Daemon Failure Handling and Capacity Thresholds (`LOG-AUDIT-005`)
- Security Control Bypass and Unexpected Error Recording (`LOG-AUDIT-006`)

**Out of scope**

- Host-specific `auditd` and Windows Event Log policy tuning (see [03 · Server & OS Security](../03-server-os-security/index.md)).
- Immutability, cryptographic chaining, and access controls over stored audit records (see [Log Integrity](log-integrity.md) and
  [Log Access Control](log-access-control.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All identity providers, cloud control planes, container orchestrators, databases, network devices, and production hosts.
- All administrative interfaces, bastion hosts, CI/CD deployment planes, and break-glass privilege elevation workflows.
- High-assurance systems subject to regulatory audit accountability or strict fail-closed audit enforcement requirements.

## 4. Prerequisites

- **Access required:** Read-only access to cloud audit logs, identity provider audit feeds, host audit configurations, SIEM audit indices,
  and change management records.
- **Permissions:** Auditor read permissions on control-plane audit logs and host configuration management repositories.
- **Preparation:** Identify all privileged administrative portals, break-glass accounts, and audit-capable infrastructure tiers in scope.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting audit configurations, historical cloud/IdP audit records, and capacity alert rules is passive and safe in production.
- Testing audit buffer exhaustion, disk-full behaviors, or deliberate security-bypass probes MUST be conducted exclusively in staging or
  isolated test environments.

## 5. Security Checklist

### LOG-AUDIT-001 Privileged Account and Administrative Action Auditing

- **Requirement:** Systems MUST audit all privileged sessions, privilege-escalation operations (such as `sudo`, `su`, role assumption, and
  break-glass elevation), and administrative commands or control-plane API calls executed across hosts, databases, and cloud accounts.
- **Security Objective:** Maintain full accountability over every action performed with elevated privileges across infrastructure and
  applications.
- **Risk:** Unaudited administrative activity allows attackers or malicious insiders using compromised admin credentials to alter defenses,
  exfiltrate data, or establish persistence without leaving an evidentiary trace.
- **Applicability:** All production servers, databases, network appliances, identity platforms, and cloud management planes.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review cloud audit trail settings (e.g., AWS CloudTrail, Azure Activity Log, GCP Admin Activity) and host privilege-escalation audit
     rules.
  2. Execute a benign read-only administrative command via `sudo` or role assumption in staging.
  3. Query the SIEM audit index to confirm the session start, escalated role, exact command or API operation, and originating identity are
     recorded.

     ```bash
     ausearch -k privileged_cmd -ts recent | tail -n 20
     ```

- **Expected Result:** Cloud management events and host privileged commands produce structured audit entries capturing the invoking user,
  target role or privilege, timestamp, and executed operation.
- **Evidence:** Cloud trail configuration export, host audit rule excerpt, and SIEM query results for the test privileged action.
- **Remediation:** Enable multi-region control-plane audit logging and configure OS/database privileged-command auditing (`auditd`, session
  recording, or database audit plugins) forwarded to the central SIEM.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 2 — <https://csrc.nist.gov/pubs/sp/800/92/final>;
  Alignment — CIS Controls v8.1, Safeguard 8.5 — <https://www.cisecurity.org/controls>

### LOG-AUDIT-002 Identity Lifecycle and Entitlement Change Recording

- **Requirement:** Identity providers, directories, and applications MUST emit audit records for every identity creation, modification,
  suspension, deletion, credential or MFA enrollment/reset, and role or group entitlement assignment.
- **Security Objective:** Detect unauthorized account provisioning, backdoor privilege grants, and MFA bypass modifications immediately.
- **Risk:** Attackers who achieve initial access routinely create shadow accounts, add themselves to administrative groups, or register
  rogue
  MFA devices; missing lifecycle audit records delay detection indefinitely.
- **Applicability:** All directory services, SSO/IdP platforms, cloud IAM systems, and application user management modules.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect identity provider and cloud IAM audit log schemas to confirm lifecycle events (`CreateUser`, `AttachRolePolicy`,
     `UpdateMFADevice`, group membership changes) are enabled and exported.
  2. In staging, add and remove a non-privileged test user from a test group and trigger an MFA device update.
  3. Verify the SIEM captures the actor, target account, previous and new entitlement state, and request source IP.
- **Expected Result:** Every tested identity creation, group change, and credential update appears in the central audit trail with
  before/after
  entitlement context.
- **Evidence:** Identity provider audit export configuration and SIEM event payloads for test lifecycle modifications.
- **Remediation:** Enable directory and application IAM audit event emission, map identity lifecycle events into the SIEM ingestion
  pipeline,
  and create alerts for high-privilege group or MFA changes.
- **References:** OWASP ASVS v5.0.0, V16.3.1 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, AC-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

### LOG-AUDIT-003 Security Policy and Configuration Modification Tracking

- **Requirement:** Systems MUST generate audit records whenever security policies, firewall rules, cryptographic configurations, logging
  rules, or runtime security settings are created, modified, or disabled.
- **Security Objective:** Provide verifiable traceability between security posture changes and approved change-management tickets.
- **Risk:** Silent modifications to firewall rules, TLS settings, or audit policies permit unapproved exposure or defense evasion to persist
  undetected between periodic configuration scans.
- **Applicability:** All firewalls, cloud security groups, WAFs, KMS/HSM platforms, EDR consoles, and logging infrastructure.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review audit policies on network security appliances, cloud IAM/network control planes, and application configuration stores.
  2. Cross-reference three recent approved security configuration changes from the change-management system against SIEM audit records.
  3. Confirm each audit record identifies the initiating account, timestamp, modified policy object, and change action.
- **Expected Result:** All sampled configuration changes correspond to explicit audit events identifying who changed what policy and when.
- **Evidence:** Change-ticket IDs paired with matching SIEM audit event exports showing full configuration change attribution.
- **Remediation:** Enable configuration-change auditing on all security control planes and integrate configuration stores with the central
  audit pipeline.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.CM-01 — <https://www.nist.gov/cyberframework>;
  OWASP ASVS v5.0.0, V16.3.3 — <https://asvs.owasp.org/>

### LOG-AUDIT-004 Audit Trail Completeness and Unrepudiated Actor Attribution

- **Requirement:** Audit records MUST preserve the original authenticated human or service identity across session handoffs, impersonation,
  bastion hops, and privilege elevation so actions cannot be masked behind generic shared accounts such as `root` or `admin`.
- **Security Objective:** Guarantee non-repudiation by linking every audited action back to a uniquely authenticated originating principal.
- **Risk:** Logging only the effective UID (`root`) or shared service role makes it impossible to distinguish legitimate operators from
  compromised users during forensic investigations.
- **Applicability:** All environments supporting privilege elevation, federated role assumption, bastion access, or administrative
  impersonation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect OS audit settings (`pam_loginuid`), SSH bastion configurations, and cloud STS role-assumption logging.
  2. Trace a multi-hop administrative action in the SIEM from SSO login through bastion jump or `AssumeRole` to target resource action.
  3. Verify the original `auid` / `userIdentity.sessionContext` / `impersonator` field remains populated alongside the effective role.

     ```bash
     aureport --login --summary && grep -E "pam_loginuid" /etc/pam.d/*
     ```

- **Expected Result:** Every elevated or delegated audit event retains both the originating authenticated identity and the assumed/effective
  role.
- **Evidence:** PAM/SSH/STS attribution configuration excerpts and a correlated SIEM event chain tracing an elevated session to its human
  originator.
- **Remediation:** Enforce `pam_loginuid.so`, require named `RoleSessionName` propagation on STS assumptions, and prohibit direct shared
  interactive logins where individual attribution is unavailable.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-3, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.2.1 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-AUDIT-005 Audit Daemon Failure Handling and Capacity Thresholds

- **Requirement:** Audit logging subsystems MUST monitor local audit queue and storage capacity, alert administrators at defined warning
  thresholds (e.g., 75% capacity), and implement a documented failure policy (fail-closed halt for high-assurance systems or protected ring
  buffering with immediate alerting) if audit record generation fails.
- **Security Objective:** Prevent silent audit blind spots caused by full audit partitions, daemon crashes, or buffer overflows.
- **Risk:** If an audit daemon stops or runs out of spool space silently, attackers can flood logs to exhaust capacity and then operate
  without
  any audit trail.
- **Applicability:** All hosts, appliances, and applications maintaining local audit queues or subject to fail-closed audit mandates.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect `auditd.conf` (`space_left`, `space_left_action`, `disk_full_action`, `admin_space_left_action`) or equivalent appliance audit
     overflow policies.
  2. Verify warning thresholds trigger immediate alerts to operations and security monitoring before capacity reaches 100%.
  3. In staging, simulate queue or disk-threshold exhaustion to verify the configured warning alert and fallback behavior execute as
     defined.
- **Expected Result:** Capacity warning thresholds are configured well below exhaustion, alerts fire when crossed, and the documented
  failure behavior (`SYSLOG`, `SINGLE`, or `HALT` per system criticality) is enforced.
- **Evidence:** Audit daemon configuration excerpt, alert rule definition, and staging capacity-test log output.
- **Remediation:** Configure dedicated audit partitions, set proactive `space_left` thresholds with automated alerting, and align
  `disk_full_action` / `disk_error_action` with the system's risk classification.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 4 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-AUDIT-006 Security Control Bypass and Unexpected Error Recording

- **Requirement:** Applications and security enforcement layers MUST log attempts to bypass security controls (such as input validation
  rejections, anti-automation triggers, CSRF/signature failures, and business-logic abuse) alongside unexpected errors and security control
  failures such as backend TLS validation errors.
- **Security Objective:** Surface active exploitation attempts, broken security dependencies, and fail-open anomalies before breaches occur.
- **Risk:** Unlogged validation bypass attempts and silent TLS or signature verification failures allow attackers to probe defenses
  repeatedly
  or exploit degraded security controls unnoticed.
- **Applicability:** All web applications, APIs, gateways, and microservices enforcing input validation, rate limits, or cryptographic
  checks.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review application exception handlers, WAF/rate-limiter policies, and TLS client configurations to confirm security control
     failures and
     unexpected exceptions invoke the security logger.
  2. In staging, trigger a synthetic CSRF/signature validation failure and a backend TLS verification failure.
  3. Inspect the SIEM to confirm both control-bypass and unexpected-error events are captured with severity, source IP, endpoint, and
     failure
     reason without exposing stack traces to external callers.
- **Expected Result:** Security control bypass probes and cryptographic/unexpected errors are logged centrally with diagnostic context while
  returning generic responses to clients.
- **Evidence:** Error-handler/WAF logging configuration and staging log records demonstrating capture of bypass and TLS failure events.
- **Remediation:** Register a global last-resort exception logger and hook all validation, rate-limit, and TLS verification failure paths to
  emit structured security events.
- **References:** OWASP ASVS v5.0.0, V16.3.3 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V16.3.4 — <https://asvs.owasp.org/>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-AUDIT-001 | Privileged Account and Administrative Action Auditing | Required | `NOT-TESTED` | | | | |
| LOG-AUDIT-002 | Identity Lifecycle and Entitlement Change Recording | Required | `NOT-TESTED` | | | | |
| LOG-AUDIT-003 | Security Policy and Configuration Modification Tracking | Required | `NOT-TESTED` | | | | |
| LOG-AUDIT-004 | Audit Trail Completeness and Unrepudiated Actor Attribution | Required | `NOT-TESTED` | | | | |
| LOG-AUDIT-005 | Audit Daemon Failure Handling and Capacity Thresholds | Recommended | `NOT-TESTED` | | | | |
| LOG-AUDIT-006 | Security Control Bypass and Unexpected Error Recording | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-2, AU-3, AU-5, AU-12, AC-2, CM-3, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (CSF) 2.0, DE.CM — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OWASP Top 10 (2025), A09 Security Logging and Alerting Failures — <https://top10.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
