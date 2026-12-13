# Active Directory Security

## Metadata

- **Checklist ID:** WND-AD
- **Domain:** 03 · Server & OS Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Quarterly
- **Applicable Environments:** Active Directory domains
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Active Directory is the identity backbone of a Windows environment: a compromise of a
domain controller compromises every account, host and resource in the domain. The
requirements here are Active Directory-specific; the universal server requirements are in
[General Server Hardening](server-hardening.md) and the Windows Server requirements are in
[Windows Server Hardening](windows-server-hardening.md).

## 2. Scope

**In scope**

- Domain controller protection and hardening
- Privileged account hygiene and management
- Delegation of control and permission management
- Replication security and monitoring
- Kerberos hardening and configuration
- LDAP signing and channel binding
- Active Directory audit and logging
- Trust relationships and forest topology
- Tiered administration model

**Out of scope**

- The universal server requirements — see [General Server Hardening](server-hardening.md)
- Windows Server hardening — see [Windows Server Hardening](windows-server-hardening.md)
- Group Policy — see [Group Policy Security](windows-group-policy.md)
- Windows authentication protocols — see [Windows Authentication](windows-authentication.md)
- The identity that logs in — see [10 · Identity & Access Management](../10-identity-access-security/index.md)

## 3. Applicability

Every control applies to every Active Directory domain. Controls that depend on the forest
topology or the functional level state that dependency.

## 4. Prerequisites

- **Access required:** administrative privilege on the domain controllers and read access
  to the directory.
- **Preparation:** record the forest and domain functional levels, the domain controller
  list, and the trust relationships.
- **Authorisation:** all verification procedures are passive. Remediation that changes the
  directory configuration requires a change window and a tested rollback.

### Verification safety

All controls are read-only. No control modifies the directory or restarts a service.

## 5. Security Checklist

### WND-AD-001 Domain Controllers Are Protected and Hardened

- **Requirement:** Domain controllers run on dedicated hardware or virtual machines, are
  not used for any other role, and are hardened to the Windows Server baseline, and
  administrative access to them is restricted.
- **Security Objective:** The most privileged systems in the environment are not exposed
  through a secondary role or an uncontrolled access path.
- **Risk:** A domain controller that also runs another role inherits that role's attack
  surface. Administrative access that is not restricted turns a single compromised
  workstation into a domain compromise.
- **Applicability:** Applies to every domain controller in every domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the domain controllers. `Get-ADDomainController -Filter *` lists them and
     requires read access to the directory.
  2. Confirm that each domain controller performs no other role, and that no non-
     administrative software is installed on it.
  3. Confirm that each domain controller is hardened to the Windows Server baseline.
  4. Confirm that administrative access to each domain controller is restricted to a
     defined set of accounts and that the access is audited.
  5. Confirm that the domain controllers are located in a protected physical or
     virtualisation environment.
- **Expected Result:** Domain controllers are dedicated, hardened, and access to them is
  restricted and audited.
- **Evidence:** The domain controller list, the role inventory, the baseline verification,
  and the access control record.
- **Remediation:** Remove non-essential roles and software from each domain controller,
  apply the baseline, and restrict administrative access. Apply the change with a
  rollback, because removing a role can affect dependent services.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-002 Privileged Accounts Are Managed and Protected

- **Requirement:** Privileged accounts — Domain Admins, Enterprise Admins, Schema
  Admins, and equivalent — are limited in number, are not used for routine work, are
  protected by strong authentication, and their use is audited.
- **Security Objective:** The accounts with the greatest privilege are not exposed through
  routine use or weak authentication.
- **Risk:** A privileged account that is used for routine work is exposed to every
  threat that routine work encounters. A privileged account without strong authentication
  can be compromised by a single credential theft.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the members of the privileged groups. `Get-ADGroupMember -Identity
     "Domain Admins"` and equivalent commands list the members.
  2. Confirm that the number of members is justified by the role of the domain, and that
     no account is a member of more than one privileged group without a written
     justification.
  3. Confirm that privileged accounts are not used for routine work, and that separate
     accounts exist for routine and administrative use.
  4. Confirm that privileged accounts are protected by strong authentication, and that
     their use is audited.
  5. Confirm that the privileged account inventory is reviewed at a defined interval.
- **Expected Result:** Privileged accounts are limited, separated from routine work,
  protected by strong authentication, and audited.
- **Evidence:** The privileged group membership, the account separation record, the
  authentication configuration, and the audit record.
- **Remediation:** Remove unnecessary members from the privileged groups, create
  separate accounts for routine and administrative use, and enforce strong
  authentication. Apply the change with a rollback, because removing a member can
  interrupt an administrative process.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-63B-4, Digital
  Identity Guidelines — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-003 Delegation of Control Is Minimal and Reviewed

- **Requirement:** Delegation of control in the directory is limited to the minimum
  required, is documented, and is reviewed at a defined interval.
- **Security Objective:** No account holds a permission in the directory that its role
  does not require.
- **Risk:** A delegation that is granted and forgotten accumulates over time, and the
  accumulated permissions are the path through which an attacker escalates privilege
  without creating a new account.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the delegated permissions in the directory. The access control lists on
     the directory objects are reviewed, and the review requires administrative
     privilege.
  2. Confirm that every delegation is documented with the grantee, the permission, the
     scope, and the date it was granted.
  3. Confirm that every delegation is still required, and that no delegation exists
     that is not documented.
  4. Confirm that the delegation inventory is reviewed at a defined interval, and that
     a delegation that is no longer required is removed.
- **Expected Result:** Delegations are minimal, documented, and reviewed.
- **Evidence:** The delegation inventory, the documentation, and the review record.
- **Remediation:** Remove the delegations that are not required, and document the
  remainder. Apply the change with a rollback, because removing a delegation can
  interrupt an administrative process.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-004 Replication Is Secured and Monitored

- **Requirement:** Active Directory replication is secured by encryption and by
  authenticated connections, and replication failures and anomalies are monitored and
  alerted.
- **Security Objective:** Directory data in transit between domain controllers cannot be
  read or modified, and a failure of replication is detected before it becomes an
  outage.
- **Risk:** Unencrypted replication exposes directory data, including credentials, to
  anyone who can observe the network path between domain controllers. A replication
  failure that is not detected produces an inconsistent directory.
- **Applicability:** Applies to every Active Directory domain with more than one domain
  controller.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that replication uses encrypted connections. The replication configuration
     is reviewed and requires administrative privilege.
  2. Confirm that replication is operating, and that no replication failure has
     persisted beyond the defined threshold.
  3. Confirm that replication anomalies are monitored and alerted, and that the alert
     is delivered to a person who can act on it.
  4. Confirm that the replication topology is documented and reviewed.
- **Expected Result:** Replication is encrypted and operating, and anomalies are
  monitored and alerted.
- **Evidence:** The replication configuration, the replication status, the monitoring
  configuration, and the topology document.
- **Remediation:** Enable encryption for replication, remediate any replication failure,
  and configure monitoring. Apply the change with a rollback, because changing the
  replication configuration can interrupt replication.
- **References:** NIST SP 800-53 Rev. 5, SC-8, Transmission Confidentiality and
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SRC-VENDOR-WINDOWS, Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-005 Kerberos Is Hardened

- **Requirement:** The Active Directory Key Distribution Center (KDC) and Kerberos delegation
  boundaries are hardened: the `krbtgt` account key is rotated cleanly, unconstrained
  Kerberos delegation is prohibited, sensitive accounts are excluded from delegation, and
  SID history filtering is enforced across domain and forest trusts.
- **Security Objective:** Prevent Golden Ticket persistence, Kerberoasting of privileged
  service principals, unconstrained delegation credential theft, and privilege escalation
  across trust boundaries.
- **Risk:** A stale `krbtgt` secret allows Golden Tickets to remain valid indefinitely.
  Unconstrained delegation caches caller TGTs in server memory, allowing lateral privilege
  escalation to any impersonated identity including Domain Admins.
- **Applicability:** Applies to every Active Directory domain and trust boundary.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect `krbtgt` `PasswordLastSet` metadata with Read-Only Domain Controller and
     domain controller read permissions; confirm the key has been double-rotated on schedule
     and after any Tier 0 security incident.
  2. Query computer and service objects for `TrustedForDelegation` (unconstrained
     delegation) and confirm only Domain Controllers retain that flag.
  3. Confirm Tier 0 and administrative accounts have `Account is sensitive and cannot be
     delegated` enabled, and Protected Users group membership is enforced where supported.
  4. Verify service accounts registering SPNs use Group Managed Service Accounts (gMSA) or
     AES256 keys to mitigate offline Kerberoasting, and confirm `SIDFiltering` is enabled
     on external and forest trusts.
- **Expected Result:** `krbtgt` keys follow controlled rotation, unconstrained delegation is
  disabled on member hosts, privileged accounts block delegation, and trust SID filtering is
  active.
- **Evidence:** PowerShell output of `Get-ADUser krbtgt`, delegation attribute queries,
  Protected Users membership lists, and `netdom trust` SID filtering settings.
- **Remediation:** Perform staged double rotation of `krbtgt` separated by more than the
  maximum TGT lifetime (at least 10 hours), replace unconstrained delegation with
  constrained or resource-based constrained delegation, migrate SPN accounts to gMSAs, and
  enforce `SIDFiltering` on trusts.
- **References:** NIST SP 800-53 Rev. 5, IA-2, Identification and Authentication
  (Organizational Users) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  RFC 4120, The Kerberos Network Authentication Service (V5) —
  <https://www.rfc-editor.org/info/rfc4120>; SRC-VENDOR-WINDOWS, Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-006 LDAP Signing and Channel Binding Are Required

- **Requirement:** LDAP signing is required and LDAP channel binding is required, so
  that LDAP traffic cannot be intercepted or modified.
- **Security Objective:** LDAP credentials and queries are protected in transit.
- **Risk:** LDAP without signing and channel binding is vulnerable to man-in-the-middle
  attacks, in which an attacker can capture credentials or modify directory queries.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the LDAP signing setting. The registry value
     `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters\LDAPServerIntegrity` must
     require signing; read access requires administrative privilege.
  2. Confirm the LDAP channel binding setting. The registry value
     `HKLM\SYSTEM\CurrentControlSet\Services\NTDS\Parameters\LdapEnforceChannelBinding`
     must require channel binding.
  3. Confirm that the settings are applied through Group Policy and are not overridden
     locally.
  4. Confirm that no client in the environment fails to connect after the settings are
     applied.
- **Expected Result:** LDAP signing and channel binding are required, and no client
  fails to connect.
- **Evidence:** The registry values, the Group Policy configuration, and the client
  connectivity record.
- **Remediation:** Require LDAP signing and channel binding through Group Policy, and
  confirm that all clients support them. Apply the change with a rollback, because
  requiring signing or channel binding can interrupt legacy clients.
- **References:** NIST SP 800-53 Rev. 5, SC-8, Transmission Confidentiality and
  Integrity — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; RFC 4511,
  Lightweight Directory Access Protocol (LDAP): The Protocol —
  <https://www.rfc-editor.org/info/rfc4511>; SRC-VENDOR-WINDOWS, Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-007 Active Directory Audit and Logging Are Configured

- **Requirement:** Active Directory audit and logging are configured, and the audit
  events are forwarded to a central log store and reviewed.
- **Security Objective:** Changes to the directory and the use of privileged accounts are
  recorded and detectable.
- **Risk:** Without audit and logging, a change to the directory — including the
  creation of a privileged account or the modification of a delegation — leaves no
  record, and a compromise is discovered only by its effects.
- **Applicability:** Applies to every Active Directory domain.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the audit policy. The advanced audit policy for account management, DS
     access, and directory service changes is reviewed and requires administrative
     privilege.
  2. Confirm that the audit events are forwarded to a central log store.
  3. Confirm that the audit events are reviewed, and that the review is recorded.
  4. Confirm that the audit configuration is applied through Group Policy and is not
     overridden locally.
- **Expected Result:** Active Directory audit and logging are configured, events are
  forwarded centrally, and they are reviewed.
- **Evidence:** The audit policy, the forwarding configuration, and the review record.
- **Remediation:** Configure the advanced audit policy, forward the events to a central
  log store, and define the review process. Apply the change with a rollback, because
  enabling audit can increase the volume of log data.
- **References:** NIST SP 800-53 Rev. 5, AU-2, Event Logging —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-92, Guide to
  Computer Security Log Management (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; SRC-VENDOR-WINDOWS, Microsoft Windows
  Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-008 Trust Relationships Are Minimal and Secured

- **Requirement:** Trust relationships between domains and forests are limited to those
  the business requires, and each trust is secured by the strongest available
  authentication and is reviewed.
- **Security Objective:** A compromise in one domain or forest cannot be used to
  compromise another without an explicit, auditable path.
- **Risk:** A trust that is granted and forgotten is a permanent path between
  environments. A trust secured by weak authentication can be traversed by an attacker
  who compromises an account in the trusted domain.
- **Applicability:** Applies to every Active Directory forest with a trust relationship.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Enumerate the trust relationships. `Get-ADTrust -Filter *` lists the trusts and
     requires read access to the directory.
  2. Confirm that every trust is required by the business, and that no trust exists
     that is not documented.
  3. Confirm that each trust uses the strongest available authentication, and that
     selective authentication is used where appropriate.
  4. Confirm that the trust inventory is reviewed at a defined interval.
- **Expected Result:** Trusts are minimal, documented, secured, and reviewed.
- **Evidence:** The trust listing, the documentation, and the review record.
- **Remediation:** Remove the trusts that are not required, and secure the remainder.
  Apply the change with a rollback, because removing a trust can interrupt a business
  process that depends on it.
- **References:** NIST SP 800-53 Rev. 5, AC-4, Information Flow Enforcement —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### WND-AD-009 A Tiered Administration Model Is Implemented

- **Requirement:** A tiered administration model is implemented, so that administrative
  access to a tier is not available from a lower tier, and the tiers are documented and
  enforced.
- **Security Objective:** A compromise of a workstation in a lower tier cannot be used to
  compromise a higher tier.
- **Risk:** Without tiered administration, an attacker who compromises a standard
  workstation can move laterally to a domain controller, because the same accounts and
  the same paths are used at every tier.
- **Applicability:** Applies to every Active Directory forest.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a tiered administration model is documented, and that the tiers and
     the boundaries between them are defined.
  2. Confirm that administrative accounts are assigned to a single tier and are not used
     at a lower tier.
  3. Confirm that the access paths between tiers are restricted, and that a higher tier
     cannot be reached from a lower tier.
  4. Confirm that the tiered administration model is reviewed at a defined interval.
- **Expected Result:** A tiered administration model is documented and enforced, and the
  tiers are reviewed.
- **Evidence:** The tiered administration document, the account assignment record, and
  the access control record.
- **Remediation:** Document the tiered administration model, assign accounts to tiers,
  and restrict the access paths between tiers. Apply the change with a rollback, because
  restricting access can interrupt an administrative process.
- **References:** NIST SP 800-53 Rev. 5, AC-6, Least Privilege —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; SRC-VENDOR-WINDOWS, Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WND-AD-001 | Domain Controllers Are Protected and Hardened | Required | NOT-TESTED | | | | |
| WND-AD-002 | Privileged Accounts Are Managed and Protected | Required | NOT-TESTED | | | | |
| WND-AD-003 | Delegation of Control Is Minimal and Reviewed | Required | NOT-TESTED | | | | |
| WND-AD-004 | Replication Is Secured and Monitored | Required | NOT-TESTED | | | | |
| WND-AD-005 | Kerberos Is Hardened | Required | NOT-TESTED | | | | |
| WND-AD-006 | LDAP Signing and Channel Binding Are Required | Required | NOT-TESTED | | | | |
| WND-AD-007 | Active Directory Audit and Logging Are Configured | Required | NOT-TESTED | | | | |
| WND-AD-008 | Trust Relationships Are Minimal and Secured | Required | NOT-TESTED | | | | |
| WND-AD-009 | A Tiered Administration Model Is Implemented | Required | NOT-TESTED | | | | |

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

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-63B-4, _Digital Identity Guidelines: Authentication and Authenticator Management_ (July 2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US Government public domain
- NIST SP 800-92, _Guide to Computer Security Log Management_ (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US Government public domain
- RFC 4120, _The Kerberos Network Authentication Service (V5)_ (2006) —
  <https://www.rfc-editor.org/info/rfc4120> — IETF Trust legal provisions
- RFC 4511, _Lightweight Directory Access Protocol (LDAP): The Protocol_ (2006) —
  <https://www.rfc-editor.org/info/rfc4511> — IETF Trust legal provisions
- SRC-VENDOR-WINDOWS, _Microsoft Windows Security Documentation_ —
  <https://learn.microsoft.com/en-us/windows/security/> — Microsoft proprietary

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
