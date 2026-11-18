# Windows Authentication

## Metadata

- **Checklist ID:** WND-AUTH
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Windows hosts and Active Directory domains
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Windows authentication governs how a user or a service proves its identity to a host or to
the domain, and the strength of that proof determines the security of everything that
depends on it. The requirements here are Windows authentication-specific; the universal
server requirements are in [General Server Hardening](server-hardening.md).

## 2. Scope

**In scope**

- NTLM restrictions and hardening
- Kerberos configuration
- Password policy
- Account lockout
- Credential caching
- LSA protection
- Authentication protocols and configuration
- Multi-factor authentication for interactive logon

**Out of scope**

- The universal server requirements — see [General Server Hardening](server-hardening.md)
- Active Directory security — see [Active Directory Security](windows-active-directory.md)
- Group Policy — see [Group Policy Security](windows-group-policy.md)
- Windows Server hardening — see [Windows Server Hardening](windows-server-hardening.md)

## 3. Applicability

Every control applies to every Windows host and Active Directory domain. Controls that
depend on the domain functional level or the client version state that dependency.

## 4. Prerequisites

- **Access required:** administrative privilege on the domain controllers and on the
  in-scope hosts, and read access to the directory.
- **Preparation:** record the domain functional level, the client versions in use, and
  the authentication protocols in use.
- **Authorisation:** all verification procedures are passive. Remediation that changes the
  authentication configuration requires a change window and a tested rollback.

### Verification safety

All controls are read-only. No control modifies the authentication configuration or
restarts a service.

## 5. Security Checklist

### WND-AUTH-001 NTLM Is Restricted

- **Requirement:** NTLM authentication is restricted to the minimum required, and NTLMv1
  is disabled, and the use of NTLM is audited.
- **Security Objective:** The weakest authentication protocol in the environment is not
  available, and the use of the next weakest is visible.
- **Risk:** NTLMv1 can be attacked offline to recover the account password. NTLMv2 is
  stronger but is still vulnerable to relay attacks when it is not protected by signing
  and channel binding.
- **Applicability:** Applies to every Windows host and Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the NTLM policy. The registry value
     `HKLM\SYSTEM\CurrentControlSet\Control\Lsa\LMCompatibilityLevel` and the NTLM
     settings in the local security policy are reviewed and require administrative
     privilege.
  2. Confirm that NTLMv1 is disabled, and that the LMCompatibilityLevel is set to the
     organisation's standard.
  3. Confirm that the use of NTLM is audited, and that the audit is forwarded to a
     central log store.
  4. Confirm that no client in the environment requires NTLMv1.
- **Expected Result:** NTLMv1 is disabled, NTLM is restricted, and its use is audited.
- **Evidence:** The NTLM policy, the audit configuration, and the client inventory.
- **Remediation:** Disable NTLMv1 and restrict NTLM through the security baseline, and
  enable auditing. Apply the change with a rollback, because restricting NTLM can
  interrupt legacy clients.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-002 Kerberos Is Configured Securely

- **Requirement:** Kerberos is configured with secure settings: the ticket lifetime is
  limited, weak encryption types are disabled, and the Key Distribution Center is
  protected.
- **Security Objective:** Kerberos tickets cannot be used for an extended period, and
  weak cryptography cannot be negotiated.
- **Risk:** A long ticket lifetime extends the window in which a stolen ticket is
  usable. Weak encryption types, such as RC4, can be attacked offline to recover the
  account password.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the Kerberos policy. The default domain policy and the Kerberos settings
     are reviewed and require administrative privilege.
  2. Confirm that the maximum ticket lifetime and the maximum renewal lifetime are set
     to the organisation's standard.
  3. Confirm that weak encryption types are disabled, and that only AES-based
     encryption types are permitted.
  4. Confirm that the Key Distribution Center is protected, and that its service account
     is not used for any other purpose.
  5. Confirm that the Kerberos settings are applied through Group Policy and are not
     overridden locally.
- **Expected Result:** Kerberos is configured with limited ticket lifetimes, weak
  encryption types are disabled, and the KDC is protected.
- **Evidence:** The Kerberos policy, the encryption type configuration, and the KDC
  configuration.
- **Remediation:** Set the Kerberos policy through Group Policy, disable weak
  encryption types, and protect the KDC. Apply the change with a rollback, because
  disabling an encryption type can interrupt legacy clients.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  RFC 4120, The Kerberos Network Authentication Service (V5) —
  <https://www.rfc-editor.org/info/rfc4120>; SRC-VENDOR-WINDOWS, Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-003 Password Policy Meets the Organisation's Standard

- **Requirement:** The password policy meets the organisation's standard, including
  minimum length, complexity, age, and history, and the policy is applied through
  Group Policy.
- **Security Objective:** Accounts are protected by passwords that are long enough,
  complex enough, and changed often enough to resist guessing and offline attack.
- **Risk:** A password policy that is too weak allows passwords that can be guessed or
  cracked. A policy that is not applied through Group Policy can be overridden locally.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the password policy. The default domain policy is reviewed and requires
     administrative privilege.
  2. Confirm that the minimum password length, complexity, maximum age, and history meet
     the organisation's standard.
  3. Confirm that the policy is applied through Group Policy and is not overridden
     locally.
  4. Confirm that the policy is reviewed at a defined interval.
- **Expected Result:** The password policy meets the standard and is applied through
  Group Policy.
- **Evidence:** The password policy, the Group Policy configuration, and the review
  record.
- **Remediation:** Set the password policy through Group Policy to meet the
  organisation's standard, and review it at a defined interval. Apply the change with
  a rollback, because increasing the minimum length can interrupt users whose passwords
  do not meet the new requirement.
- **References:** NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-63 Rev. 3, Digital
  Identity Guidelines — <https://csrc.nist.gov/pubs/sp/800/63/3/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-004 Account Lockout Is Configured

- **Requirement:** Account lockout is configured, so that repeated failed authentication
  attempts lock the account, and the lockout threshold, duration and reset counter are
  set to the organisation's standard.
- **Security Objective:** An attacker cannot guess a password through repeated attempts
  without the account being locked.
- **Risk:** Without account lockout, an attacker can attempt passwords indefinitely. A
  lockout threshold that is too low can be used to deny service to legitimate users.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the account lockout policy. The default domain policy is reviewed and
     requires administrative privilege.
  2. Confirm that the lockout threshold, lockout duration, and reset counter meet the
     organisation's standard.
  3. Confirm that the policy is applied through Group Policy and is not overridden
     locally.
  4. Confirm that the lockout events are audited and forwarded to a central log store.
- **Expected Result:** Account lockout is configured and applied through Group Policy,
  and lockout events are audited.
- **Evidence:** The account lockout policy, the Group Policy configuration, and the audit
  record.
- **Remediation:** Set the account lockout policy through Group Policy to meet the
  organisation's standard, and enable auditing of lockout events. Apply the change with
  a rollback, because a threshold that is too low can lock out legitimate users.
- **References:** NIST SP 800-53 Rev. 5, AC-7, Unsuccessful Logon Attempts —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-005 Credential Caching Is Restricted

- **Requirement:** The number of cached credentials is limited, and cached credentials
  are cleared when the host is no longer in the domain or is decommissioned.
- **Security Objective:** A host that is lost or stolen does not expose the credentials
  of users who have logged in to it.
- **Risk:** Cached credentials allow a user to log in to a host when the domain
  controller is not reachable. A host that caches many credentials exposes the
  credentials of every user who has logged in.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the cached credentials setting. The registry value
     `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\CachedLogonsCount` is
     reviewed and requires administrative privilege.
  2. Confirm that the value is set to the organisation's standard, and that it is not
     higher than required.
  3. Confirm that cached credentials are cleared when a host is decommissioned or is
     removed from the domain.
  4. Confirm that the setting is applied through Group Policy and is not overridden
     locally.
- **Expected Result:** Credential caching is restricted and cleared on decommissioning.
- **Evidence:** The registry value, the Group Policy configuration, and the
  decommissioning procedure.
- **Remediation:** Set the cached credentials count to the organisation's standard
  through Group Policy, and add the clearing of cached credentials to the
  decommissioning procedure. Apply the change with a rollback, because reducing the
  count can affect users who rely on cached logon.
- **References:** NIST SP 800-53 Rev. 5, IA-5, Authenticator Management —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-006 LSA Protection Is Enabled

- **Requirement:** Local Security Authority (LSA) protection is enabled, so that LSA
  cannot be accessed by a process that is not a trusted system process.
- **Security Objective:** Credentials stored in LSA cannot be extracted by a process
  running on the host.
- **Risk:** Without LSA protection, a process with administrative privilege can read
  the credentials stored in LSA, including the credentials of users who have logged in
  to the host.
- **Applicability:** Applies to every Windows host.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the LSA protection setting. The registry value
     `HKLM\SYSTEM\CurrentControlSet\Control\Lsa\RunAsPPL` must be set to enable LSA
     protection; read access requires administrative privilege.
  2. Confirm that the setting is applied through the security baseline and survives a
     reboot.
  3. Confirm that no process that is required by the role fails to run with LSA
     protection enabled.
  4. Confirm that the setting is reviewed at a defined interval.
- **Expected Result:** LSA protection is enabled and survives a reboot.
- **Evidence:** The registry value, the security baseline, and the review record.
- **Remediation:** Enable LSA protection through the security baseline and confirm that
  no required process fails. Apply the change in a maintenance window, because
  enabling LSA protection requires a reboot.
- **References:** NIST SP 800-53 Rev. 5, SC-28, Protection of Information at Rest —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-007 Authentication Protocols Are Configured Securely

- **Requirement:** The authentication protocols in use are configured securely, and the
  protocols that are not required are disabled.
- **Security Objective:** Only the strongest available authentication protocol is used,
  and the weaker ones are not available.
- **Risk:** A protocol that is enabled but not required is a protocol that can be
  negotiated by an attacker who can influence the negotiation. The weakest protocol
  that is enabled is the protocol that will be used.
- **Applicability:** Applies to every Windows host and Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the authentication protocols in use. The security policy and the registry
     settings are reviewed and require administrative privilege.
  2. Confirm that only the protocols the organisation requires are enabled, and that
     the protocols that are not required are disabled.
  3. Confirm that the protocol settings are applied through Group Policy and are not
     overridden locally.
  4. Confirm that no client in the environment fails to authenticate after the settings
     are applied.
- **Expected Result:** Only the required authentication protocols are enabled, and no
  client fails to authenticate.
- **Evidence:** The protocol configuration, the Group Policy configuration, and the
  client connectivity record.
- **Remediation:** Disable the protocols that are not required through Group Policy, and
  confirm that all clients support the remaining protocols. Apply the change with a
  rollback, because disabling a protocol can interrupt legacy clients.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-AUTH-008 Multi-Factor Authentication Is Required for Interactive Logon

- **Requirement:** Multi-factor authentication is required for interactive logon to
  privileged and remote access paths, and the MFA configuration is reviewed.
- **Security Objective:** A stolen password alone does not grant access to a host.
- **Risk:** A password that is stolen — through phishing, a breach, or a keylogger —
  grants access to every host that the account can reach. MFA breaks that path by
  requiring a second factor.
- **Applicability:** Applies to every Windows host and Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the MFA configuration. The MFA provider and the policy that requires it
     are reviewed and require administrative privilege.
  2. Confirm that MFA is required for interactive logon to privileged accounts and to
     remote access paths.
  3. Confirm that the MFA configuration is reviewed at a defined interval, and that
     the review is recorded.
  4. Confirm that no account that should require MFA is exempt.
- **Expected Result:** MFA is required for interactive logon and reviewed, and no
  account is exempt.
- **Evidence:** The MFA configuration, the policy, and the review record.
- **Remediation:** Require MFA for interactive logon to privileged and remote access
  paths, and review the configuration at a defined interval. Apply the change with a
  rollback, because requiring MFA can interrupt users who do not have a second factor
  enrolled.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-63 Rev. 3, Digital Identity Guidelines —
  <https://csrc.nist.gov/pubs/sp/800/63/3/final>; SRC-VENDOR-WINDOWS, Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-AUTH-001 | NTLM Is Restricted | Required | NOT-TESTED | | | | |
| WND-AUTH-002 | Kerberos Is Configured Securely | Required | NOT-TESTED | | | | |
| WND-AUTH-003 | Password Policy Meets the Organisation's Standard | Required | NOT-TESTED | | | | |
| WND-AUTH-004 | Account Lockout Is Configured | Required | NOT-TESTED | | | | |
| WND-AUTH-005 | Credential Caching Is Restricted | Required | NOT-TESTED | | | | |
| WND-AUTH-006 | LSA Protection Is Enabled | Required | NOT-TESTED | | | | |
| WND-AUTH-007 | Authentication Protocols Are Configured Securely | Required | NOT-TESTED | | | | |
| WND-AUTH-008 | Multi-Factor Authentication Is Required for Interactive Logon | Required | NOT-TESTED | | | | |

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

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-63 Rev. 3, _Digital Identity Guidelines_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/63/3/final> — US Government public domain
- RFC 4120, _The Kerberos Network Authentication Service (V5)_ (2006) —
  <https://www.rfc-editor.org/info/rfc4120> — IETF Trust legal provisions
- SRC-VENDOR-WINDOWS, _Microsoft Windows Security Documentation_ —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
