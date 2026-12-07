# Log Access Control Checklist

## Metadata

- **Checklist ID:** LOG-ACCESS
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SIEM consoles, log analytics workspaces, archive storage buckets, and log-viewing dashboards
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Centralized logs aggregate sensitive operational topology, IP histories, usernames, error diagnostics, and user activity across the entire
enterprise—making the SIEM and log archive a high-value intelligence target for attackers and curious insiders alike. Unrestricted read
access
exposes sensitive organizational activity, while permitting system administrators to modify or delete their own audit trails undermines
non-repudiation.

This checklist establishes verifiable controls for least-privilege RBAC over log repositories, phishing-resistant MFA for SIEM consoles,
separation of duties preventing self-log modification, meta-auditing of log queries and exports, field-level PII segregation, and periodic
privilege recertification. It aligns with NIST SP 800-53 Rev. 5 AU-9, AC-2, AC-5, AC-6, and IA-2, OWASP ASVS v5.0.0 V16.4.2, and NIST SP
800-92.

## 2. Scope

**In scope**

- Least-Privilege Role-Based Access to Log Repositories (`LOG-ACCESS-001`)
- Phishing-Resistant MFA for SIEM and Log Console Access (`LOG-ACCESS-002`)
- Prohibition of System Administrator Self-Log Modification (`LOG-ACCESS-003`)
- Meta-Auditing of Log Queries Exports and Dashboard Views (`LOG-ACCESS-004`)
- Field-Level Masking and PII Segregation in Log Indices (`LOG-ACCESS-005`)
- Periodic Access Recertification for Log Platform Privileges (`LOG-ACCESS-006`)

**Out of scope**

- Write-once storage locks and cryptographic tamper verification (see [Log Integrity](log-integrity.md)).
- Redaction of cleartext credentials before log emission (see [Security Logging](security-logging.md)).
- Enterprise-wide SSO and workforce MFA lifecycle controls (see [10 · Identity & Access Security](../10-identity-access-security/index.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All SIEM web consoles, log analytics APIs, dashboarding tools (Kibana, OpenSearch Dashboards, Splunk, Grafana, Sentinel), and archive
  storage buckets.
- All SOC analysts, platform engineers, developers, auditors, and automated service principals querying log data.
- Environments storing regulated PII, healthcare data, financial logs, or sensitive HR/security investigation telemetry.

## 4. Prerequisites

- **Access required:** Read-only access to SIEM RBAC role definitions, SSO/IdP conditional access policies for the SIEM application, SIEM
  meta-audit logs, index-level field permissions, and access review records.
- **Permissions:** IAM/SIEM security auditor read permissions.
- **Preparation:** Obtain the SIEM RBAC role matrix and list of personnel authorized for Tier-1/Tier-2/Admin log access.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting RBAC mappings, IdP conditional access policies, meta-audit logs, and access review sign-offs is passive and safe in production.
- Testing unauthorized query denial or masked-field rendering MUST use a dedicated non-privileged test account without disrupting active SOC
  analysts.

## 5. Security Checklist

### LOG-ACCESS-001 Least-Privilege Role-Based Access to Log Repositories

- **Requirement:** Access to log indices, SIEM consoles, and raw log archives MUST be governed by SSO-backed, least-privilege role-based
  access control (RBAC) that restricts users and service accounts strictly to the indices and actions (`read`, `manage_rules`, `admin`)
  required by their job role.
- **Security Objective:** Prevent lateral intelligence gathering and accidental or malicious modification of log indices and detection
  rules.
- **Risk:** Granting broad read or admin permissions across all log indices lets any developer or compromised operator inspect HR, finance,
  or security-investigation logs and tamper with detection rules.
- **Applicability:** All SIEM platforms, dashboard portals, and raw log archive repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export SIEM RBAC role definitions and group mappings across all users and API tokens.

     ```bash
     curl -s -X GET "https://siem.example.internal/_security/role?pretty" \
       -H "Authorization: Bearer ${SIEM_READ_TOKEN}"
     ```

  2. Verify developer and application-team roles are scoped solely to their application indices (`app-*`) and cannot read security, IAM, or
     audit indices.
  3. Confirm no wildcard `*` cluster or index permissions are assigned outside break-glass platform administrator roles.
- **Expected Result:** RBAC roles enforce index-level and capability-level separation, with zero broad wildcard grants outside strictly
  bounded break-glass admin roles.
- **Evidence:** Exported SIEM RBAC role matrix and group membership listings.
- **Remediation:** Refactor monolithic SIEM roles into granular index-scoped read roles, separate rule-authoring from cluster
  administration,
  and remove wildcard index privileges.
- **References:** OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V16.1.1 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-ACCESS-002 Phishing-Resistant MFA for SIEM and Log Console Access

- **Requirement:** All interactive human logins to SIEM consoles, log analytics portals, and cloud log archive accounts MUST
  authenticate via
  centralized SSO enforcing phishing-resistant multi-factor authentication (FIDO2/WebAuthn or certificate-backed MFA), prohibiting local
  username/password bypass accounts outside emergency break-glass procedures.
- **Security Objective:** Protect the organization's central security telemetry plane from credential-phishing and password-spray attacks.
- **Risk:** Compromising a single SIEM account gives an attacker full visibility into active defenses, blind spots, and internal
  architecture
  while enabling alert suppression.
- **Applicability:** All SIEM web UIs, log dashboard portals, and dedicated log-archive cloud accounts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect SIEM authentication configuration and IdP conditional access policy bound to the SIEM SAML/OIDC application.
  2. Verify phishing-resistant MFA (FIDO2/WebAuthn or hardware-backed smartcard) is mandatory for all human roles, especially SIEM and
     security admins.
  3. Confirm local built-in database users are disabled or restricted to vaulted break-glass accounts with immediate usage alerting.
- **Expected Result:** SIEM console logins require SSO with phishing-resistant MFA, and local fallback accounts are disabled or vaulted with
  instant alerting.
- **Evidence:** IdP conditional access policy screenshot/JSON and SIEM SSO configuration excerpt.
- **Remediation:** Bind SIEM console authentication to enterprise SSO with phishing-resistant MFA policy enforcement, and vault/alert on any
  required local break-glass credential.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, IA-2, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.AA-03 — <https://www.nist.gov/cyberframework>

### LOG-ACCESS-003 Prohibition of System Administrator Self-Log Modification

- **Requirement:** System, database, network, and cloud workload administrators MUST NOT possess permissions to delete, overwrite, disable,
  or alter centralized audit records covering their own administrative domains, enforcing separation of duties between system administration
  and audit log custody.
- **Security Objective:** Preserve independent audit accountability even when an infrastructure administrator account is compromised or
  compromised by an insider.
- **Risk:** If system administrators also control the SIEM or archive bucket storing their own audit records, they can erase evidence of
  unauthorized changes or privilege abuse.
- **Applicability:** All production infrastructure administrators, cloud platform teams, and SIEM custody boundaries.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare membership lists between production infrastructure admin groups (domain admins, cloud admins, DBAs, K8s cluster-admins) and
     SIEM/log-archive administrative roles.
  2. Verify infrastructure admins cannot invoke SIEM delete-by-query, index deletion, ILM shortening, or archive object deletion APIs.
  3. Confirm local root/admin accounts cannot suppress centralized logs retroactively once transmitted off-host.
- **Expected Result:** Zero overlap exists between infrastructure operational admins and audit-storage custodians with delete/modify rights;
  self-log tampering is technically blocked.
- **Evidence:** Cross-platform privileged group membership comparison and SIEM/archive deny-delete policy excerpts.
- **Remediation:** Remove SIEM and log-archive administrative privileges from general infrastructure teams, assign custody exclusively to a
  segregated security platform team, and enforce dual-party approval for maintenance deletions.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-9, AC-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-ACCESS-004 Meta-Auditing of Log Queries Exports and Dashboard Views

- **Requirement:** The SIEM and log archive platforms MUST record meta-audit logs capturing every user query, raw log export/download,
  dashboard access, RBAC change, and detection rule edit—retaining meta-audit records in an isolated immutable index monitored for bulk
  exfiltration or unauthorized surveillance.
- **Security Objective:** Detect insider snooping, unauthorized bulk log exports, and tampering attempts against the SIEM itself.
- **Risk:** Without query and export auditing, a malicious insider or compromised analyst account can silently harvest sensitive logs across
  the organization without leaving any trace.
- **Applicability:** All SIEM platforms, log search APIs, and archive object-storage buckets (server access / data event logging).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM audit-logging settings (`xpack.security.audit.enabled`, Splunk `_audit`, Sentinel `AuditLogs`, S3 Data Events) to verify
     query, export, and admin actions are logged.
  2. Execute a benign read query from a test account and verify a corresponding meta-audit event records the user, query string/filter,
     timestamp, and source IP.
  3. Confirm automated alerts exist for bulk log exports, unauthorized access denials, and SIEM RBAC modifications.
- **Expected Result:** All SIEM queries, exports, and administrative edits generate immutable meta-audit records monitored by dedicated
  alerts.
- **Evidence:** SIEM meta-audit configuration excerpt, sample query audit event, and bulk-export alert rule.
- **Remediation:** Enable full query, export, and admin meta-auditing on SIEM and archive buckets, forward meta-logs to a separate protected
  index, and add bulk-export anomaly alerts.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AU-2, AU-6, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-92, Section 3 — <https://csrc.nist.gov/pubs/sp/800/92/final>

### LOG-ACCESS-005 Field-Level Masking and PII Segregation in Log Indices

- **Requirement:** Where operational or compliance logs contain sensitive personal identifiers (PII, health, financial, or customer fields),
  SIEM platforms MUST enforce field-level security (FLS), document-level security (DLS), or pseudonymized/masked views so general
  analysts and
  developers access only non-sensitive attributes unless elevated under ticketed authorization.
- **Security Objective:** Minimize exposure of personal and regulated data during routine troubleshooting and Tier-1 triage.
- **Risk:** Broad visibility into unmasked PII fields across log indices expands privacy compliance scope and increases insider data-leakage
  exposure.
- **Applicability:** All log platforms ingesting regulated customer, employee, healthcare, or payment-adjacent telemetry.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect SIEM index templates and field-level security / masking role definitions for indices containing PII or sensitive metadata.
  2. Query a sample record containing user email, national ID, or IP/device PII using a standard developer or Tier-1 triage role.
  3. Confirm restricted fields are either excluded or masked/pseudonymized while unmasked views remain restricted to authorized
     Tier-2/privacy
     roles.
- **Expected Result:** Sensitive PII fields are masked or hidden via FLS/DLS for standard roles and accessible unmasked only to authorized
  elevated roles.
- **Evidence:** SIEM FLS/field-masking configuration and comparative query output between standard and elevated roles.
- **Remediation:** Segregate PII-heavy logs into dedicated restricted indices or configure field-level masking/anonymization in SIEM role
  policies, gating unmasked access behind ticketed JIT elevation.
- **References:** OWASP ASVS v5.0.0, V16.2.5 — <https://asvs.owasp.org/>;
  OWASP ASVS v5.0.0, V16.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, AC-3, SI-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-ACCESS-006 Periodic Access Recertification for Log Platform Privileges

- **Requirement:** All human and service-account access grants to SIEM consoles, log indices, and raw log archives MUST undergo documented
  access recertification at least quarterly (and immediate revocation upon role change or offboarding), removing unused or stale accounts.
- **Security Objective:** Prevent privilege creep and dormant account accumulation across the organization's most sensitive telemetry store.
- **Risk:** Analysts who transfer to non-security teams or contractors whose engagements end retain broad access to enterprise-wide logs
  unless periodic recertification enforces timely revocation.
- **Applicability:** All SIEM workspaces, log analytics platforms, and archive storage accounts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect completed SIEM and log-archive user access review records from the past two quarters.
  2. Cross-reference current SIEM privileged/read user lists against active HR rosters and recent 90-day login timestamps.
  3. Verify dormant accounts (> 90 days inactive) or departed/transferred staff have been revoked promptly.
- **Expected Result:** Quarterly access recertifications are documented with manager/security sign-off, and zero stale or offboarded
  accounts
  retain active log access.
- **Evidence:** Signed quarterly access review artifacts and active-account vs. HR/last-login reconciliation table.
- **Remediation:** Integrate SIEM groups into automated IGA quarterly recertification campaigns, enforce 90-day inactivity deactivation, and
  tie SIEM access strictly to IdP SCIM lifecycle deprovisioning.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, AC-2, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.AA-05 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-ACCESS-001 | Least-Privilege Role-Based Access to Log Repositories | Required | `NOT-TESTED` | | | | |
| LOG-ACCESS-002 | Phishing-Resistant MFA for SIEM and Log Console Access | Required | `NOT-TESTED` | | | | |
| LOG-ACCESS-003 | Prohibition of System Administrator Self-Log Modification | Required | `NOT-TESTED` | | | | |
| LOG-ACCESS-004 | Meta-Auditing of Log Queries Exports and Dashboard Views | Recommended | `NOT-TESTED` | | | | |
| LOG-ACCESS-005 | Field-Level Masking and PII Segregation in Log Indices | Recommended | `NOT-TESTED` | | | | |
| LOG-ACCESS-006 | Periodic Access Recertification for Log Platform Privileges | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (v5.0.0), V16 — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-53 Rev. 5 (Release 5.2.0), AC-2, AC-3, AC-5, AC-6, AU-2, AU-6, AU-9, IA-2, SI-12 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (CSF) 2.0, PR.AA — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, Guide to Computer Security Log Management (2006) — <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
