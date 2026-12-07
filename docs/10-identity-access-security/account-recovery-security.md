# Account Recovery Security Checklist

## Metadata

- **Checklist ID:** IAM-RECOVERY
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise self-service password/MFA reset portals, IT service desks, and web applications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Account recovery is an authentication pathway—and frequently the weakest link in an organization's identity perimeter.
Attackers routinely bypass phishing-resistant FIDO2 keys and strong passphrases by targeting self-service password
resets that skip MFA, exploiting weak knowledge-based security questions, or socially engineering IT helpdesk staff
into issuing recovery tokens without identity proofing parity.

This checklist specifies controls treating recovery as a full-assurance authentication path aligned with NIST SP
800-63-4, NIST SP 800-63B-4, OWASP ASVS v5.0.0 V6.4 and V7.5, and the OWASP Forgot Password Cheat Sheet.

## 2. Scope

**In scope**

- Equivalence of Identity Proofing Assurance During Credential Recovery (`IAM-RECOVERY-001`)
- Prohibition of Password Hints and Knowledge-Based Security Questions (`IAM-RECOVERY-002`)
- Enforcement of MFA Continuity Across Password Reset Flows (`IAM-RECOVERY-003`)
- Helpdesk Social Engineering Defenses and Admin Reset Isolation (`IAM-RECOVERY-004`)
- Cryptographic Single-Use Recovery Codes and Short-Lived Reset Tokens (`IAM-RECOVERY-005`)
- Post-Recovery Session Invalidation and Out-of-Band Security Notifications (`IAM-RECOVERY-006`)

**Out of scope**

- Routine multi-factor authentication policy enforcement (see
  [Multi-Factor Authentication](multi-factor-authentication.md))
- Password composition, blocklisting, and storage hashing (see [Password Policies](password-policies.md))
- Break-glass emergency administrator accounts (see
  [Privileged Access Management](privileged-access-management.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-RECOVERY-001 through IAM-RECOVERY-006:** Mandatory across all enterprise IdP self-service recovery portals,
  IT service desk reset procedures, and custom web/mobile applications offering account or MFA recovery.

## 4. Prerequisites

- **Access required:** Read-only access to IdP Self-Service Password Reset (SSPR) policies, MFA reset/re-registration
  workflows, helpdesk SOPs, and application forgot-password codebases.
- **Permissions:** Security Reader, Authentication Policy Reader, and service-desk process audit permissions.
- **Preparation:** Obtain helpdesk identity-verification SOPs, SSPR method settings, and sample recovery notification
  templates.
- **Authorisation:** Verification must be performed with written authorization of the identity platform and service-desk
  owners within the agreed assessment scope.

### Verification safety

- Policy inspection, SOP reviews, and codebase audits are passive read-only operations.
- Testing password reset tokens, MFA bypass resistance, and enumeration protection MUST execute only against synthetic
  test accounts in staging or non-production environments.

## 5. Security Checklist

### IAM-RECOVERY-001 Equivalence of Identity Proofing Assurance During Credential Recovery

- **Requirement:** Lost-credential and lost-MFA recovery workflows MUST enforce identity proofing and authentication
  assurance at least equivalent to the assurance level required at initial enrollment (IAL/AAL parity). Recovery MUST
  NEVER accept a weaker fallback channel (such as an unverified personal email or basic biographical data) to replace
  lost high-assurance authenticators.
- **Security Objective:** Prevent attackers from downgrading an account's strong authentication posture through
  low-assurance recovery paths.
- **Risk:** Requiring a hardware FIDO2 key at login becomes ineffective if an attacker can reset MFA via a weaker
  SMS code, helpdesk phone call, or unverified recovery email.
- **Applicability:** All enterprise IdPs, helpdesk recovery procedures, and high-assurance customer/workforce apps.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review enterprise IdP SSPR and MFA-loss recovery policies to map every permitted recovery path against the user
     population's target Authenticator Assurance Level (AAL2/AAL3).
  2. Query IdP self-service recovery settings to verify the number and strength of required verification gates:

     ```powershell
     Get-MgPolicyAuthenticationMethodPolicy | ConvertTo-Json -Depth 6
     ```

  3. Verify lost-FIDO2/device recovery requires either a registered backup phishing-resistant authenticator, verified
     enterprise identity proofing (e.g., government ID + live video/in-person verification), or manager-co-signed
     Temporary Access Pass—never SMS or personal email alone for privileged roles.
- **Expected Result:** Every recovery workflow enforces proofing and authentication assurance equal to initial
  enrollment, with zero low-assurance downgrade paths for privileged or AAL2/AAL3 users.
- **Evidence:** SSPR/recovery policy export, lost-MFA recovery assurance matrix, and helpdesk proofing SOP.
- **Remediation:** Issue backup FIDO2 hardware keys during onboarding, disable weak self-service MFA reset methods for
  privileged users, and mandate live video/in-person or authoritative supervisor proofing for lost-device recovery.
- **References:** NIST SP 800-63-4 — <https://csrc.nist.gov/pubs/sp/800/63/4/final>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP ASVS v5.0.0-V6.4.4 — <https://asvs.owasp.org/>

### IAM-RECOVERY-002 Prohibition of Password Hints and Knowledge-Based Security Questions

- **Requirement:** Password hints and knowledge-based authentication (KBA / "secret questions" such as mother's maiden
  name, favorite pet, or first school) MUST be completely prohibited across all self-service password reset, MFA
  recovery, and helpdesk verification workflows.
- **Security Objective:** Eliminate easily researched, socially engineered, or leaked biographical questions from
  authentication recovery paths.
- **Risk:** Answers to KBA questions are frequently public on social media, shared across breached websites, or
  trivially guessed, providing attackers reliable one-step account recovery.
- **Applicability:** All enterprise IdPs, IT helpdesks, and custom web/mobile applications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IdP SSPR authentication method configurations to confirm `Security questions` are disabled globally across
     all user groups.
  2. Inspect custom application registration, profile, and forgot-password schemas/APIs to verify no password hint or
     secret-question fields exist.
  3. Review IT service desk identity-verification scripts to confirm agents do not rely on static HR biographical data
     (date of birth, hire date, address) as sole verification for credential resets.
- **Expected Result:** Password hints and KBA security questions are disabled across all IdPs, applications, and
  helpdesk verification workflows.
- **Evidence:** IdP SSPR method export confirming security questions disabled, application schema check, and helpdesk
  verification script audit.
- **Remediation:** Disable security questions in IdP SSPR settings, drop password-hint and KBA columns from application
  databases, and replace helpdesk static-knowledge checks with verified out-of-band push/video proofing.
- **References:** NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  OWASP ASVS v5.0.0-V6.4.2 — <https://asvs.owasp.org/>;
  OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>

### IAM-RECOVERY-003 Enforcement of MFA Continuity Across Password Reset Flows

- **Requirement:** Completing a forgotten-password reset workflow MUST NOT bypass, suspend, or unenroll any active
  Multi-Factor Authentication factors on the account. Accessing the account after a password reset MUST still satisfy
  active MFA requirements, and modifying recovery channels or MFA settings within an active session MUST require fresh
  full re-authentication.
- **Security Objective:** Ensure password recovery cannot be abused to strip MFA protections or gain direct MFA-free
  authenticated sessions.
- **Risk:** Applications that automatically sign users in immediately after clicking an email reset link—or let users
  reset both password and MFA simultaneously—allow mailbox compromise to defeat MFA completely.
- **Applicability:** All applications, enterprise IdPs, and self-service account management portals.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect forgot-password handler logic in IdP and custom applications to verify password reset completion requires
     explicit MFA challenge before issuing a session token (never auto-logging in solely via reset token).
  2. Verify modifying recovery email, phone number, or MFA authenticators in account settings requires fresh
     re-authentication with active MFA (`V7.5.1`).
  3. In staging, complete a password reset flow on an MFA-enrolled test account and confirm login still prompts for MFA
     and preserves all enrolled MFA methods.
- **Expected Result:** Password reset preserves enrolled MFA factors, enforces MFA prior to session issuance, and
  requires full re-authentication before altering recovery attributes.
- **Evidence:** Forgot-password workflow inspection notes, account-settings re-auth check, and staging MFA-continuity
  test transcript.
- **Remediation:** Require full MFA satisfaction before establishing a session post-password-reset, block reset flows
  from disabling MFA, and enforce step-up re-authentication on all recovery-attribute edits.
- **References:** OWASP ASVS v5.0.0-V6.4.3, v5.0.0-V7.5.1 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-RECOVERY-004 Helpdesk Social Engineering Defenses and Admin Reset Isolation

- **Requirement:** Helpdesk personnel MUST follow strict identity-proofing verification procedures (such as live video
  with government ID, callback to HR-verified contact, or manager-approved out-of-band Temporary Access Pass) before
  initiating recovery. Administrative staff MUST NOT be able to view, choose, or set a user's permanent password—only
  initiate a single-use reset link or time-bounded activation secret—and privileged-account resets MUST require
  multi-party supervisor approval.
- **Security Objective:** Defeat helpdesk voice/chat social engineering (vishing) and prevent administrators from
  acquiring knowledge of user credentials.
- **Risk:** Helpdesk agents tricked by spoofed caller IDs or impersonated urgency routinely issue MFA bypasses or
  known temporary passwords, enabling immediate attacker entry into high-value accounts.
- **Applicability:** Enterprise IT service desks, IAM support teams, and administrative user-management portals.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IdP administrative RBAC roles assigned to helpdesk staff (`Helpdesk Administrator`, `Authentication
     Administrator`) to confirm least-privilege scoping excludes modifying Tier-0/privileged admins:

     ```powershell
     Get-MgRoleManagementDirectoryRoleAssignment -All |
       Select-Object PrincipalId,RoleDefinitionId,DirectoryScopeId
     ```

  2. Verify administrative password-reset functions issue single-use reset links or force-change Temporary Access Passes
     rather than allowing admins to assign reusable user passwords without forced change.
  3. Audit service-desk recovery tickets over the past 90 days to verify documented adherence to multi-step identity
     proofing before MFA resets or TAP issuance.
- **Expected Result:** Helpdesk roles cannot reset privileged accounts, admins never choose persistent user passwords,
  and documented proofing checks precede every assisted recovery action.
- **Evidence:** Helpdesk RBAC scope export, TAP/reset workflow configuration, and sampled 90-day ticket audit.
- **Remediation:** Restrict helpdesk admin roles from touching privileged accounts via administrative units, replace
  manual temporary passwords with short-lived single-use TAPs, and enforce video/manager proofing SOPs.
- **References:** OWASP ASVS v5.0.0-V6.4.6 — <https://asvs.owasp.org/>;
  NIST SP 800-63-4 — <https://csrc.nist.gov/pubs/sp/800/63/4/final>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-RECOVERY-005 Cryptographic Single-Use Recovery Codes and Short-Lived Reset Tokens

- **Requirement:** Backup recovery codes (lookup secrets) and password-reset tokens MUST be generated via CSPRNG.
  Recovery codes below 112 bits of entropy MUST be salted and hashed with an approved password-hashing KDF (or >=112
  bits with a standard cryptographic hash), and MUST be single-use only. Reset tokens MUST expire within <=15 minutes,
  invalidate immediately upon use, and preserve uniform responses preventing account enumeration.
- **Security Objective:** Prevent guessing, offline cracking, reuse, or user harvesting across recovery tokens and
  backup codes.
- **Risk:** Predictable or plaintext-stored recovery codes, long-lived reset links, or distinct error messages enable
  offline token cracking, replay from browser/email history, and user enumeration.
- **Applicability:** All custom recovery implementations, enterprise IdPs, and backup-code MFA recovery stores.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application recovery token and backup-code generation code to confirm CSPRNG generation, >=128-bit token
     entropy, <=15-minute reset link TTL, and hashed backend storage.
  2. In staging, generate a password-reset token, consume it once, and verify a second submission of the same token
     (or submission after expiry) fails cleanly.
  3. Submit forgot-password requests for registered and unregistered addresses and verify identical HTTP status codes,
     response messages, and timing behavior.
- **Expected Result:** Reset tokens and backup codes are CSPRNG-generated, securely hashed in storage, strictly
  single-use and short-lived, and resistant to enumeration.
- **Evidence:** Token/backup-code generation code review, schema hashing check, and staging replay/enumeration logs.
- **Remediation:** Generate tokens with >=128-bit CSPRNG, store only salted cryptographic hashes (or KDF hashes for
  shorter backup codes), enforce single-use invalidation upon consumption, and normalize forgot-password responses.
- **References:** OWASP ASVS v5.0.0-V6.3.8, v5.0.0-V6.5.1, v5.0.0-V6.5.2, v5.0.0-V6.5.3 —
  <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### IAM-RECOVERY-006 Post-Recovery Session Invalidation and Out-of-Band Security Notifications

- **Requirement:** Immediately upon successful password recovery, MFA factor replacement, or recovery-attribute
  modification, systems MUST invalidate all existing active sessions and refresh tokens across all devices (or provide
  automatic global revocation) and MUST dispatch out-of-band security notifications to all previously verified user
  contact channels.
- **Security Objective:** Immediately evict any attacker holding hijacked sessions prior to recovery and alert the
  legitimate owner if recovery was initiated fraudulently.
- **Risk:** Leaving pre-recovery sessions or OAuth refresh tokens valid allows an attacker to maintain persistent access
  after a victim recovers their account, while silent recovery hides account takeover from the legitimate user.
- **Applicability:** All enterprise IdPs, web applications, and API authentication backends.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IdP and application recovery completion handlers to verify global session and refresh-token revocation
     executes automatically upon password reset or MFA recovery.
  2. Verify security notification triggers dispatch alerts to the user's pre-existing verified email/mobile channel
     whenever a password reset, MFA addition, or recovery contact change occurs.
  3. In staging, hold an active session on Browser A, execute account recovery on Browser B, and verify Browser A's
     session and refresh tokens are rejected on the next request.
- **Expected Result:** Completing account or factor recovery immediately invalidates all prior sessions and refresh
  tokens and delivers out-of-band notifications to pre-registered channels.
- **Evidence:** Recovery handler session-revocation code/config, notification template samples, and staging cross-session
  invalidation test log.
- **Remediation:** Hook global session/refresh-token revocation into all recovery and factor-update endpoints, and
  dispatch immediate out-of-band alerts to prior verified contact addresses before updating contact attributes.
- **References:** OWASP ASVS v5.0.0-V6.3.7, v5.0.0-V7.4.3, v5.0.0-V7.5.1 — <https://asvs.owasp.org/>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-RECOVERY-001 | Equivalence of Identity Proofing Assurance During Credential Recovery | Required | `NOT-TESTED` | | | | |
| IAM-RECOVERY-002 | Prohibition of Password Hints and Knowledge-Based Security Questions | Required | `NOT-TESTED` | | | | |
| IAM-RECOVERY-003 | Enforcement of MFA Continuity Across Password Reset Flows | Required | `NOT-TESTED` | | | | |
| IAM-RECOVERY-004 | Helpdesk Social Engineering Defenses and Admin Reset Isolation | Required | `NOT-TESTED` | | | | |
| IAM-RECOVERY-005 | Cryptographic Single-Use Recovery Codes and Short-Lived Reset Tokens | Required | `NOT-TESTED` | | | | |
| IAM-RECOVERY-006 | Post-Recovery Session Invalidation and Out-of-Band Security Notifications | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-63-4 Digital Identity Guidelines (4) — <https://csrc.nist.gov/pubs/sp/800/63/4/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-63B-4 Authentication and Authenticator Management (4) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Cheat Sheet Series — <https://cheatsheetseries.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
