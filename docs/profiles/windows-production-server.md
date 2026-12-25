# Windows Production Server — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to production Microsoft Windows Server hosts — domain-joined member servers,
application servers and Active Directory infrastructure — running currently supported
Windows Server releases.

This profile does **not** cover:

- OS-agnostic server baseline controls on their own, covered in
  [Production Server](production-server.md).
- Linux production servers, covered in
  [Linux Production Server](linux-production-server.md).
- Microsoft SQL Server database engine hardening, covered in
  [Production Database](production-database.md).
- End-user Windows workstations and laptop endpoints, covered separately in
  [17 · Endpoint Security](../17-endpoint-security/index.md), alongside organisational
  governance in [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) and
  physical server room controls in [19 · Physical Security](../19-physical-security/index.md).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
records how Windows Server security mechanisms work together with IAM, cryptography,
logging, ransomware recovery and incident containment.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 02 · Network Security | Authored | Zone segmentation and management-plane isolation around Windows tiers. |
| 03 · Server OS Security | Authored | Windows hardening, AD tiering, Defender ASR, PowerShell, RDP, WinRM, GPO and gMSA controls. |
| 10 · Identity & Access Management | Authored | Phishing-resistant MFA, hardened PAWs and dual-control approval workflows. |
| 12 · Cryptography & Secrets | Authored | FIPS-validated key protection and split-knowledge master key governance. |
| 13 · Logging, Monitoring & SIEM | Authored | Behavioural event correlation and cryptographic log integrity. |
| 14 · Backup & Disaster Recovery | Authored | Tier-zero Active Directory forest clean-room recovery readiness. |
| 15 · Incident Response | Authored | Identity suspension, containment guardrails and isolated responder jump hosts. |
| 17 · Endpoint Security | Authored | Dedicated workstation and PAW endpoint posture policies live separately in Domain `17`. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Baseline exceptions and risk acceptance sign-off (`GRC-POL-005`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | Server room access and hardware tamper locks (`PHY-SERVERROOM`, `PHY-HARDWARE`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-SEG-002`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Enforce default-deny policy between zones | Restrict SMB (`445`), WinRM (`5985`/`5986`) and RPC lateral paths between server tiers. |
| [`WND-HARDEN-001`](../03-server-os-security/windows-server-hardening.md) | 03 · `WND-HARDEN` | Keep Windows Server OS supported and current | Run supported LTSC releases within Mainstream or Extended support with timely servicing. |
| [`WND-HARDEN-006`](../03-server-os-security/windows-server-hardening.md) | 03 · `WND-HARDEN` | Enable Virtualization-Based Security and Credential Guard | Protect LSASS NTLM/Kerberos secrets in an isolated VBS container against memory dumping. |
| [`WND-AD-009`](../03-server-os-security/windows-active-directory.md) | 03 · `WND-AD` | Implement a tiered Active Directory administration model | Isolate Tier 0 domain controllers from Tier 1 servers so server admins cannot reach domain admins. |
| [`WND-AUTH-001`](../03-server-os-security/windows-authentication.md) | 03 · `WND-AUTH` | Restrict legacy NTLM authentication | Audit and disable NTLMv1/NTLMv2 where Kerberos is available to stop pass-the-hash and relay attacks. |
| [`WND-DEF-004`](../03-server-os-security/windows-defender-security.md) | 03 · `WND-DEF` | Enable Attack Surface Reduction rules in block mode | Block credential theft from LSASS, malicious script obfuscation and Office/WMI child processes. |
| [`WND-PS-002`](../03-server-os-security/windows-powershell-security.md) | 03 · `WND-PS` | Enable PowerShell Constrained Language Mode | Combine with AppLocker or WDAC so interactive or unapproved scripts cannot invoke arbitrary .NET APIs. |
| [`WND-RDP-001`](../03-server-os-security/windows-rdp-security.md) | 03 · `WND-RDP` | Require Network Level Authentication for RDP | Enforce NLA pre-authentication and disable unrestricted direct RDP from user subnets. |
| [`WND-WRM-002`](../03-server-os-security/windows-remote-management.md) | 03 · `WND-WRM` | Restrict PowerShell Remoting to management network | Bind WinRM HTTPS listeners to management interfaces and block CredSSP delegation. |
| [`WND-FW-002`](../03-server-os-security/windows-firewall-security.md) | 03 · `WND-FW` | Enable Windows Defender Firewall on all profiles | Keep Domain, Private and Public profiles enabled with GPO-enforced inbound block rules. |
| [`WND-EVT-003`](../03-server-os-security/windows-event-logging.md) | 03 · `WND-EVT` | Forward Windows Event Logs to a central store | Stream Security, PowerShell (`4104`), Sysmon and Defender events via WEF or SIEM agents. |
| [`WND-SVC-002`](../03-server-os-security/windows-service-account-security.md) | 03 · `WND-SVC` | Use Group Managed Service Accounts for multi-host services | Replace static domain service passwords with AD-managed gMSA automatic 30-day rotation. |
| [`IAM-MFA-002`](../10-identity-access-security/multi-factor-authentication.md) | 10 · `IAM-MFA` | Require phishing-resistant FIDO2/WebAuthn MFA for admin access | Enforce hardware FIDO2 or smart-card MFA on all privileged server and AD logins. |
| [`CRY-KM-003`](../12-cryptography-secrets/encryption-key-management.md) | 12 · `CRY-KM` | Use FIPS 140-3 validated modules and hardware key protection | Back BitLocker and AD CS keys with TPM 2.0 or FIPS-validated HSMs. |
| [`BDR-RANSOMWARE-001`](../14-backup-disaster-recovery/ransomware-recovery.md) | 14 · `BDR-RANSOMWARE` | Maintain Tier-0 identity and AD forest clean-room recovery | Keep offline, tested AD forest recovery procedures independent of compromised domain controllers. |
| [`IR-CONTAINMENT-002`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Suspend compromised identities and revoke session tokens | Disable AD accounts, rotate `krbtgt` twice when needed and invalidate Kerberos TGTs rapidly. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`WND-DEF-006`](../03-server-os-security/windows-defender-security.md) | 03 · `WND-DEF` | Enable Controlled Folder Access where applicable | Protect critical static data directories from unauthorised encryption after compatibility testing. |
| [`WND-FW-007`](../03-server-os-security/windows-firewall-security.md) | 03 · `WND-FW` | Monitor Windows Firewall configuration and activity | Alert on local firewall policy overrides or unexpected rule additions via GPO drift checks. |
| [`WND-GPO-006`](../03-server-os-security/windows-group-policy.md) | 03 · `WND-GPO` | Use WMI filtering to scope Group Policy Objects | Target server-role baselines accurately to avoid applying workstation or DC settings to app servers. |
| [`WND-PS-007`](../03-server-os-security/windows-powershell-security.md) | 03 · `WND-PS` | Use Just Enough Administration for delegated tasks | Expose constrained JEA PowerShell endpoints instead of granting full local Administrators rights. |
| [`WND-RDP-007`](../03-server-os-security/windows-rdp-security.md) | 03 · `WND-RDP` | Monitor RDP logon and session activity | Alert on anomalous RDP logons (`4624` type 10), lateral movement and RD Gateway anomalies. |
| [`IAM-PAM-003`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Harden Privileged Access Workstations and admin plane | Administer Tier 0 and Tier 1 servers solely from dedicated, application-allowlisted PAWs. |
| [`LOG-CORRELATION-003`](../13-logging-monitoring/security-event-correlation.md) | 13 · `LOG-CORRELATION` | Correlate behavioural anomalies and baseline deviations | Detect abnormal Kerberos TGS requests, DCSync patterns and anomalous `rundll32`/PowerShell trees. |
| [`IR-CONTAINMENT-005`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Verify containment blast radius and continuity guardrails | Confirm isolating a member server does not sever AD replication or DNS for healthy tiers. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`IAM-PAM-006`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Require dual-control approval for high-impact actions | Mandate two-person approval for Tier 0 AD schema edits, GPO changes and forest recovery. |
| [`CRY-KM-005`](../12-cryptography-secrets/encryption-key-management.md) | 12 · `CRY-KM` | Enforce dual-control split knowledge for master keys | Protect root CA and BitLocker recovery master keys with quorum-based HSM key ceremonies. |
| [`LOG-INTEGRITY-002`](../13-logging-monitoring/log-integrity.md) | 13 · `LOG-INTEGRITY` | Apply cryptographic log chaining and periodic hash signing | Sign forwarded Windows event archives at the collector tier to prevent post-collection tampering. |
| [`IR-PLANNING-006`](../15-incident-response/incident-response-planning.md) | 15 · `IR-PLANNING` | Maintain isolated responder tooling and jump hosts | Operate out-of-band responder jump hosts outside the AD domain so responders survive forest compromise. |

## Implementation notes

### Credential theft defence and AD tiering (`WND-HARDEN-006`, `WND-AD-009`, `WND-AUTH-001`)

Windows lateral movement relies heavily on credential caching in LSASS and NTLM relays.
Enabling VBS Credential Guard (`WND-HARDEN-006`), enforcing Kerberos over NTLM
(`WND-AUTH-001`) and separating Tier 0, Tier 1 and Tier 2 accounts (`WND-AD-009`) prevents a
single compromised application server from yielding Domain Admin credentials.

### Script confinement and telemetry (`WND-PS-002`, `WND-DEF-004`, `WND-EVT-003`)

PowerShell Constrained Language Mode (`WND-PS-002`) paired with Defender ASR rules
(`WND-DEF-004`) sharply narrows fileless attack paths. Ensure Script Block Logging (`4104`)
and Windows Event Forwarding (`WND-EVT-003`) run continuously so blocked and permitted
script executions reach the SIEM before local log rollover.

### Out-of-band AD resilience (`BDR-RANSOMWARE-001`, `IR-PLANNING-006`)

If Active Directory is compromised, domain-joined management servers and domain-authenticated
backup consoles become untrusted. Clean-room AD forest recovery (`BDR-RANSOMWARE-001`) and
non-domain-joined responder jump hosts (`IR-PLANNING-006`) must be pre-staged and tested
independently.

## Important dependencies

- **Depends on:** `WND-AD-009` — administrative tiering and Restricted Groups GPOs must be
  established before enforcing PAW-only logon (`IAM-PAM-003`) and gMSA delegation
  (`WND-SVC-002`), because cross-tier group nesting invalidates credential boundaries.
- **Depends on:** `WND-HARDEN-006` — Secure Boot and virtualization prerequisites must be
  verified before Credential Guard can isolate LSASS secrets in hardware-backed memory.
- **Apply in order:** `WND-HARDEN-001` → `WND-HARDEN-006` → `WND-FW-002` → `WND-AD-009` →
  `WND-AUTH-001` → `WND-WRM-002`. OS and host-firewall hardening must precede AD tiering
  and NTLM restriction to avoid breaking domain join and WinRM administrative paths.
- **Operational interplay:** `WND-PS-002` interacts with `WND-PS-007` (JEA): signed JEA
  session configurations remain functional when Constrained Language Mode is enforced
  globally, allowing delegated server operations without exposing full PowerShell language
  primitives.

## Control references

- [`NET-SEG`](../02-network-security/network-segmentation.md) — server tier segmentation.
- [`WND-HARDEN`](../03-server-os-security/windows-server-hardening.md) — Windows OS
  support and Credential Guard.
- [`WND-AD`](../03-server-os-security/windows-active-directory.md) — tiered AD
  administration.
- [`WND-AUTH`](../03-server-os-security/windows-authentication.md) — NTLM restriction and
  Kerberos hardening.
- [`WND-DEF`](../03-server-os-security/windows-defender-security.md) — ASR rules and
  Controlled Folder Access.
- [`WND-PS`](../03-server-os-security/windows-powershell-security.md) — Constrained
  Language Mode and JEA.
- [`WND-RDP`](../03-server-os-security/windows-rdp-security.md) — NLA and RDP monitoring.
- [`WND-WRM`](../03-server-os-security/windows-remote-management.md) — WinRM and
  PSRemoting restrictions.
- [`WND-FW`](../03-server-os-security/windows-firewall-security.md) — Windows Defender
  Firewall profile enforcement.
- [`WND-EVT`](../03-server-os-security/windows-event-logging.md) — centralised Windows
  Event Forwarding.
- [`WND-GPO`](../03-server-os-security/windows-group-policy.md) — WMI-filtered GPO
  scoping.
- [`WND-SVC`](../03-server-os-security/windows-service-account-security.md) — gMSA
  service accounts.
- [`IAM-MFA`](../10-identity-access-security/multi-factor-authentication.md) — FIDO2/
  WebAuthn administrative MFA.
- [`IAM-PAM`](../10-identity-access-security/privileged-access-management.md) — PAWs and
  dual-control approvals.
- [`CRY-KM`](../12-cryptography-secrets/encryption-key-management.md) — FIPS 140-3 key
  modules and split-knowledge master keys.
- [`LOG-CORRELATION`](../13-logging-monitoring/security-event-correlation.md) —
  behavioural anomaly correlation.
- [`LOG-INTEGRITY`](../13-logging-monitoring/log-integrity.md) — cryptographic log
  signing.
- [`BDR-RANSOMWARE`](../14-backup-disaster-recovery/ransomware-recovery.md) — Tier-0
  clean-room forest recovery.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) — identity
  suspension and blast-radius verification.
- [`IR-PLANNING`](../15-incident-response/incident-response-planning.md) — isolated
  responder jump-host infrastructure.

## Sources

- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>
- NIST SP 800-123, Guide to General Server Security —
  <https://csrc.nist.gov/pubs/sp/800/123/final>
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and
  Organizations —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-63-4, Digital Identity Guidelines —
  <https://csrc.nist.gov/pubs/sp/800/63/4/final>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>
- CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
