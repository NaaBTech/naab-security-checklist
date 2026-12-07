# Identity and Access Management Checklist

## Metadata

- **Checklist ID:** IAM-CORE
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise identity providers, cloud control planes, internal applications, SaaS tenants, and APIs
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Identity and Access Management (IAM) establishes the foundational trust plane governing how digital principals are
uniquely identified, authenticated, authorized, and audited across enterprise infrastructure and applications.
Weaknesses in core IAM architecture—such as fragmented identity silos, shared accounts, inconsistent authentication
pathways, or silent authorization failures—enable lateral movement, privilege escalation, and unattributable adversary
activity across every downstream domain.

This checklist defines baseline architectural controls required across all identity systems, aligned with NIST SP
800-63-4, NIST SP 800-53 Rev. 5, NIST SP 800-207 Zero Trust Architecture, and OWASP ASVS v5.0.0. Passing these controls
establishes the authoritative identity foundation upon which specialized MFA, SSO, PAM, and lifecycle controls rely.

## 2. Scope

**In scope**

- Centralized Identity Directory and Authoritative Source of Truth (`IAM-CORE-001`)
- Unique Non-Shared Principal Identifiers Across All Systems (`IAM-CORE-002`)
- Multi-Pathway Authentication Consistency and Default-Deny Policy (`IAM-CORE-003`)
- Authentication Failure Rate Limiting and Enumeration Resistance (`IAM-CORE-004`)
- Continuous Session Evaluation and Context-Aware Access Policy (`IAM-CORE-005`)
- Authentication Event Telemetry and Suspicious Activity Alerting (`IAM-CORE-006`)

**Out of scope**

- Detailed MFA factor mechanics and phishing resistance (see
  [Multi-Factor Authentication](multi-factor-authentication.md))
- Federated OIDC/SAML protocol flows (see [Single Sign-On](single-sign-on.md))
- Password composition, blocklisting, and storage hashing (see [Password Policies](password-policies.md))
- Host-level local OS accounts and sudoers policies (see
  [03 · Server & OS Security](../03-server-os-security/index.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-CORE-001, IAM-CORE-002, IAM-CORE-003, IAM-CORE-004:** Mandatory across all enterprise identity providers,
  custom applications, APIs, and administrative portals handling workforce or customer principals.
- **IAM-CORE-005:** Applies to enterprise environments adopting Zero Trust continuous verification across managed
  devices, cloud control planes, and sensitive internal applications.
- **IAM-CORE-006:** Applies to all production identity providers, authentication services, and security monitoring
  pipelines.

## 4. Prerequisites

- **Access required:** Read-only administrative access to the enterprise IdP (Entra ID, Okta, Keycloak, or LDAP/AD),
  application authentication configurations, API gateway policies, and SIEM authentication logs.
- **Permissions:** Security Reader, Global Reader, or equivalent read-only audit roles across target identity planes.
- **Preparation:** Obtain an inventory of all authoritative directories, application authentication endpoints, and
  documented break-glass or local fallback accounts.
- **Authorisation:** Verification must be performed by, or with the written authorization of, the identity platform and
  system owners, strictly within the agreed scope.

### Verification safety

- Directory queries, policy exports, and log inspections are passive read-only operations safe for production windows.
- Active rate-limit, lockout, and enumeration probes MUST run only in staging environments or against designated test
  accounts during an approved test window to avoid unintended account lockouts.

## 5. Security Checklist

### IAM-CORE-001 Centralized Identity Directory and Authoritative Source of Truth

- **Requirement:** Organizations MUST maintain a centralized enterprise Identity Provider (IdP) or directory service as
  the single authoritative source of truth for human identities. Shadow local user stores in production applications and
  infrastructure platforms MUST be eliminated or strictly constrained to documented break-glass accounts linked to the
  authoritative HR or identity governance system.
- **Security Objective:** Establish unified visibility, consistent authentication policy enforcement, and single-point
  deprovisioning across all enterprise systems.
- **Risk:** Disconnected local user repositories escape centralized offboarding and MFA enforcement, leaving orphaned
  credentials active long after personnel depart or change roles.
- **Applicability:** All production applications, cloud platforms, SaaS tenants, and internal enterprise systems.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the enterprise identity architecture diagram and inventory all active IdP tenants and directory forests.
  2. Query the primary IdP directory for authoritative source synchronization status (HRIS or SCIM sync health):

     ```powershell
     Get-MgUser -All -Property Id,UserPrincipalName,AccountEnabled,OnPremisesSyncEnabled |
       Group-Object OnPremisesSyncEnabled
     ```

  3. Audit critical production applications and SaaS platforms to identify any local password-based user accounts
     operating outside enterprise federation.
  4. Verify that every remaining local account has a documented exception and break-glass justification.
- **Expected Result:** Workforce authentication resolves through the centralized enterprise IdP; zero undocumented local
  user accounts exist in production applications or cloud tenants.
- **Evidence:** Enterprise IdP directory sync status export, SaaS integration inventory, and approved local-account
  exception register.
- **Remediation:** Integrate standalone applications with the centralized IdP using SAML 2.0, OIDC, or SCIM 2.0, and
  decommission redundant local user databases after migration.
- **References:** NIST SP 800-53 Rev. 5, AC-2, IA-1, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-63-4 — <https://csrc.nist.gov/pubs/sp/800/63/4/final>;
  CIS Controls v8.1, Safeguards 5.1, 6.1 — <https://www.cisecurity.org/controls>

### IAM-CORE-002 Unique Non-Shared Principal Identifiers Across All Systems

- **Requirement:** Every human and non-human principal MUST be assigned a unique, immutable identifier (`sub` or object
  GUID) that is never shared across multiple individuals and never reassigned to another principal after account
  deletion. Generic shared logins (`admin`, `ops`, `team`) MUST be disabled or prohibited across interactive systems.
- **Security Objective:** Guarantee unambiguous individual accountability, accurate audit attribution, and freedom from
  cross-user privilege inheritance.
- **Risk:** Shared credentials destroy non-repudiation during incident forensics, while reassigned usernames or subject
  identifiers allow a new user to inherit an earlier user's stored permissions or audit history.
- **Applicability:** All identity providers, applications, databases, and administrative interfaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the IdP and application user stores for generic, shared, or default account names (`admin`, `root`, `support`,
     `shared`, `team`) and verify none are active for interactive human use:

     ```powershell
     Get-MgUser -Filter "accountEnabled eq true" -Property DisplayName,UserPrincipalName,Id |
       Where-Object { $_.UserPrincipalName -match '^(admin|root|ops|shared|team|service)' }
     ```

  2. Inspect application user tables and IdP subject claims to verify that authorization mappings bind to immutable GUIDs
     or `iss` plus `sub` pairs rather than mutable email addresses or display names.
  3. Review account creation scripts to verify deleted principal identifiers are retained in a tombstone or blocklist to
     prevent reuse.
- **Expected Result:** Zero active shared human accounts exist; authorization and audit records bind exclusively to
  immutable, non-reassigned principal identifiers.
- **Evidence:** IdP query output confirming zero enabled shared accounts and database schema or claim-mapping excerpt
  showing immutable subject keys.
- **Remediation:** Disable shared accounts, issue individual federated accounts to each operator, and migrate
  authorization bindings from mutable email or username attributes to immutable subject identifiers.
- **References:** NIST SP 800-53 Rev. 5, IA-4, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V6.3.2, v5.0.0-V10.3.3 — <https://asvs.owasp.org/>;
  CIS Controls v8.1, Safeguard 5.1 — <https://www.cisecurity.org/controls>

### IAM-CORE-003 Multi-Pathway Authentication Consistency and Default-Deny Policy

- **Requirement:** Where an application or platform exposes multiple authentication pathways (such as web UI, mobile API,
  CLI, SSH, or legacy protocols), every pathway MUST be formally documented and MUST enforce equivalent authentication
  strength, MFA requirements, and default-deny authorization posture. Undocumented or legacy bypass pathways MUST be
  disabled.
- **Security Objective:** Prevent attackers from bypassing strong primary login controls by pivoting to weaker secondary
  authentication endpoints or legacy protocols.
- **Risk:** Legacy authentication endpoints (such as IMAP, POP3, basic auth APIs, or unauthenticated internal admin
  routes) allow attackers to bypass MFA and conditional access policies enforced on the main web portal.
- **Applicability:** All multi-channel applications, enterprise IdPs, and API gateways.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the application and IdP authentication architecture documentation to enumerate every supported login pathway
     and protocol.
  2. Inspect IdP Conditional Access or authentication policy rules to verify legacy basic-authentication protocols are
     explicitly blocked:

     ```powershell
     Get-MgIdentityConditionalAccessPolicy -All |
       Select-Object DisplayName,State,@{N='ClientAppTypes';E={$_.Conditions.ClientAppTypes}}
     ```

  3. Audit API gateway, reverse proxy, and application route tables to confirm all non-public endpoints require verified
     authentication and default to deny on missing or unverified credentials.
- **Expected Result:** Every authentication pathway is documented, legacy non-MFA protocols are blocked, and all
  protected endpoints enforce uniform authentication assurance under a default-deny policy.
- **Evidence:** Conditional Access policy export blocking legacy authentication, documented pathway matrix, and API
  gateway route authentication configuration.
- **Remediation:** Disable legacy basic-authentication protocols at the IdP and gateway layers, remove undocumented
  login endpoints, and route all authentication flows through the unified policy engine.
- **References:** OWASP ASVS v5.0.0-V6.1.3, v5.0.0-V6.3.4, v5.0.0-V8.2.1 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AC-3, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-CORE-004 Authentication Failure Rate Limiting and Enumeration Resistance

- **Requirement:** Authentication, registration, and password-recovery endpoints MUST implement rate limiting,
  exponential backoff, or adaptive throttling to mitigate brute-force and credential-stuffing attacks without enabling
  trivial denial-of-service account lockouts. Failed authentication responses MUST NOT disclose whether a username or
  account exists via distinct error messages, HTTP status codes, or measurable response-time differences.
- **Security Objective:** Defeat automated credential-guessing and account-enumeration attacks while preserving service
  availability for legitimate users.
- **Risk:** Unthrottled login endpoints permit high-speed password spraying and credential stuffing, while verbose errors
  or timing side channels allow attackers to harvest valid corporate usernames for targeted phishing.
- **Applicability:** All public and internal authentication, registration, and recovery interfaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IdP smart-lockout, WAF rate-limiting, and application throttling documentation to confirm thresholds and
     anti-lockout-DoS protections are defined.
  2. Query the IdP authentication protection settings (e.g., Entra ID Smart Lockout or Okta threat insight thresholds):

     ```powershell
     Get-MgDirectorySetting | Where-Object { $_.DisplayName -eq 'Password Rule Settings' } |
       Select-Object -ExpandProperty Values
     ```

  3. In a non-production environment, submit failed login, registration, and password-reset requests for both a valid
     test account and a nonexistent account; compare HTTP status codes, JSON/HTML response bodies, and response latency.
- **Expected Result:** Rate limiting engages within documented thresholds, legitimate users are protected from abusive
  permanent lockouts, and responses for valid versus nonexistent principals are indistinguishable.
- **Evidence:** IdP smart-lockout and WAF rate-limit configuration exports plus non-production HTTP response comparison
  logs.
- **Remediation:** Enable IdP smart lockout and WAF IP/credential rate limiting, normalize failure responses across login
  and recovery paths, and ensure password verification executes in constant time for invalid usernames.
- **References:** OWASP ASVS v5.0.0-V6.1.1, v5.0.0-V6.3.1, v5.0.0-V6.3.8 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  NIST SP 800-53 Rev. 5, AC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-CORE-005 Continuous Session Evaluation and Context-Aware Access Policy

- **Requirement:** Identity and access control planes SHOULD implement continuous session evaluation and context-aware
  authorization across active sessions, re-evaluating user risk signals, device compliance posture, network location,
  and session age rather than relying solely on initial login-time checks. Detected risk elevations MUST trigger
  step-up authentication or immediate session revocation.
- **Security Objective:** Limit the dwell time and blast radius of hijacked session tokens or compromised endpoints
  aligned with Zero Trust principles.
- **Risk:** Static login-time trust allows an attacker with a stolen session cookie or newly compromised device to retain
  uninterrupted access until token expiry hours or days later.
- **Applicability:** Enterprise Zero Trust environments, managed endpoints, cloud control planes, and sensitive web apps.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IdP Continuous Access Evaluation (CAE) and risk-based Conditional Access configurations to confirm real-time
     revocation signals (user disabled, password reset, risk elevation, IP shift) are enabled:

     ```powershell
     Get-MgIdentityConditionalAccessPolicy -All |
       Where-Object { $_.Conditions.SignInRiskLevels -or $_.Conditions.UserRiskLevels } |
       Select-Object DisplayName,State
     ```

  2. Verify that Policy Enforcement Points (API gateways, SaaS connectors, proxy layers) enforce device compliance and
     contextual risk rules during active sessions, not solely at initial sign-in.
  3. In staging, trigger a simulated user risk elevation or account disablement and measure the time until active access
     tokens are rejected.
- **Expected Result:** Continuous evaluation and risk-based policies are active; elevated risk or device non-compliance
  triggers step-up challenge or session termination within policy SLA.
- **Evidence:** Conditional Access risk-policy export, CAE configuration status, and staging revocation latency test log.
- **Remediation:** Enable IdP continuous access evaluation and risk-based Conditional Access, integrate EDR device-posture
  signals into the Policy Decision Point, and shorten access token lifetimes where CAE is unsupported.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>;
  OWASP ASVS v5.0.0-V8.2.4, v5.0.0-V8.4.2 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, CA-7, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IAM-CORE-006 Authentication Event Telemetry and Suspicious Activity Alerting

- **Requirement:** Identity providers and authentication services MUST generate immutable, time-synchronized audit logs
  for all authentication successes, failures, MFA challenges, token issuances, and credential or role modifications, and
  MUST forward them to centralized security monitoring. Users MUST be notified promptly of suspicious authentication
  attempts or updates to their authentication details.
- **Security Objective:** Provide high-fidelity visibility for threat detection, forensic reconstruction, and rapid user
  awareness of potential account takeover.
- **Risk:** Missing or unmonitored IAM logs delay detection of credential stuffing, impossible travel, and stealthy MFA
  factor additions until significant data exfiltration has already occurred.
- **Applicability:** All production identity providers, authentication services, and SIEM pipelines.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query IdP diagnostic and log-forwarding settings to verify sign-in, audit, and risk events stream continuously to
     the centralized SIEM:

     ```bash
     az monitor diagnostic-settings list --resource /providers/microsoft.aadiam
     ```

  2. Inspect recent SIEM IAM log records to confirm inclusion of timestamp, source IP, user agent, principal ID, target
     application, authentication method, and failure reason.
  3. Verify alert rules and user-notification templates trigger upon anomalous sign-ins, partial MFA completions, and
     credential or recovery-attribute changes.
- **Expected Result:** Complete IAM audit telemetry streams to the SIEM with synchronized timestamps, and automated
  alerts plus user notifications fire on suspicious authentication activity or factor updates.
- **Evidence:** Diagnostic forwarding configuration export, sanitized SIEM log sample, and active SIEM detection rules.
- **Remediation:** Enable IdP sign-in and audit log streaming to the SIEM, configure detection rules for anomalous logins
  and factor modifications, and enable automated user security notifications.
- **References:** OWASP ASVS v5.0.0-V6.3.5, v5.0.0-V6.3.7 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 8.2 — <https://www.cisecurity.org/controls>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-CORE-001 | Centralized Identity Directory and Authoritative Source of Truth | Required | `NOT-TESTED` | | | | |
| IAM-CORE-002 | Unique Non-Shared Principal Identifiers Across All Systems | Required | `NOT-TESTED` | | | | |
| IAM-CORE-003 | Multi-Pathway Authentication Consistency and Default-Deny Policy | Required | `NOT-TESTED` | | | | |
| IAM-CORE-004 | Authentication Failure Rate Limiting and Enumeration Resistance | Required | `NOT-TESTED` | | | | |
| IAM-CORE-005 | Continuous Session Evaluation and Context-Aware Access Policy | Recommended | `NOT-TESTED` | | | | |
| IAM-CORE-006 | Authentication Event Telemetry and Suspicious Activity Alerting | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-63-4 Digital Identity Guidelines (4) — <https://csrc.nist.gov/pubs/sp/800/63/4/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-63B-4 Authentication and Authenticator Management (4) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-207 Zero Trust Architecture — <https://csrc.nist.gov/pubs/sp/800/207/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
