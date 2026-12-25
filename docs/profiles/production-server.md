# Production Server — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to general-purpose production servers — physical hosts, virtual machines and
cloud compute instances — hosting business applications, middleware or shared
infrastructure services regardless of operating system family.

This profile does **not** cover:

- Linux-specific kernel, MAC, SSH and package controls, which are assembled in
  [Linux Production Server](linux-production-server.md).
- Windows-specific Active Directory, Defender, PowerShell and WinRM controls, which are
  assembled in [Windows Production Server](windows-production-server.md).
- Database management system engine internals, covered in
  [Production Database](production-database.md).
- Container daemon and runtime isolation controls, covered in
  [Docker Host](docker-host.md).
- Cloud account governance, landing zones and shared-responsibility boundaries, covered
  in [Cloud Environment](cloud-environment.md).
- End-user workstation controls, covered separately in
  [17 · Endpoint Security](../17-endpoint-security/index.md), alongside organisational
  governance in [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) and
  physical facility security in [19 · Physical Security](../19-physical-security/index.md).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
records how the controls combine on a production host.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 02 · Network Security | Authored | Zone segmentation and default-deny boundary enforcement around the host. |
| 03 · Server OS Security | Authored | Core `SRV` baseline hardening, remote administration, auditing, time sync and backup. |
| 10 · Identity & Access Management | Authored | Dedicated privileged accounts, service account restrictions and dual-control gates. |
| 12 · Cryptography & Secrets | Authored | TLS transport baselines, runtime secret handling and cryptographic agility. |
| 13 · Logging, Monitoring & SIEM | Authored | Telemetry coverage, authenticated time sync and cryptographic log chaining. |
| 14 · Backup & Disaster Recovery | Authored | 3-2-1-1-0 backup topology and snapshot anomaly inspection. |
| 15 · Incident Response | Authored | Host containment, artifact sweeping and automated recovery validation. |
| 17 · Endpoint Security | Authored | Endpoint EDR/XDR parity patterns available separately in Domain `17` where server/workstation tooling overlaps. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Risk acceptance, asset criticality tiers, and exceptions (`GRC-ASSET`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | Rack locks, console rooms, and hardware tamper controls (`PHY-SERVERROOM`, `PHY-HARDWARE`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-SEG-001`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Define zones and permitted traffic flows | Place production servers in dedicated application or data tiers with documented ingress/egress flows. |
| [`NET-SEG-002`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Enforce default-deny policy between zones | Deny inter-tier traffic by default at both perimeter firewalls and host-based packet filters. |
| [`SRV-HARDEN-001`](../03-server-os-security/server-hardening.md) | 03 · `SRV-HARDEN` | Maintain server asset inventory with role and owner | Record OS version, business owner, criticality tier and recovery SLA before production admission. |
| [`SRV-HARDEN-002`](../03-server-os-security/server-hardening.md) | 03 · `SRV-HARDEN` | Disable or remove unnecessary services and packages | Strip compilers, legacy daemons, GUI stacks and unused network listeners from the host image. |
| [`SRV-HARDEN-004`](../03-server-os-security/server-hardening.md) | 03 · `SRV-HARDEN` | Keep OS and components within support period | Enforce vendor-supported releases and track end-of-life dates to prevent unpatched kernel exposure. |
| [`SRV-REMOTE-001`](../03-server-os-security/server-remote-administration.md) | 03 · `SRV-REMOTE` | Use encrypted protocol for remote administration | Permit only SSH or WinRM over TLS; prohibit Telnet, unencrypted RPC or cleartext VNC. |
| [`SRV-REMOTE-003`](../03-server-os-security/server-remote-administration.md) | 03 · `SRV-REMOTE` | Require MFA for remote administration | Enforce multi-factor authentication at the bastion, jump host or identity provider before shell entry. |
| [`SRV-AUDIT-001`](../03-server-os-security/server-logging-auditing.md) | 03 · `SRV-AUDIT` | Enable the operating system audit facility | Enable kernel or OS security auditing at boot so privilege escalation and policy changes are captured. |
| [`SRV-AUDIT-003`](../03-server-os-security/server-logging-auditing.md) | 03 · `SRV-AUDIT` | Forward audit records to a central store | Ship logs off-host in real time over authenticated TLS so local root compromise cannot erase trails. |
| [`SRV-TIME-001`](../03-server-os-security/server-time-synchronisation.md) | 03 · `SRV-TIME` | Configure explicit authorised time sources | Sync every host to redundant internal NTP servers to keep certificates and forensic timelines accurate. |
| [`IAM-PAM-001`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Separate administrative accounts from daily identities | Require distinct privileged accounts for server administration rather than daily user logins. |
| [`IAM-SERVICE-002`](../10-identity-access-security/service-accounts.md) | 10 · `IAM-SERVICE` | Prohibit interactive console logon for service accounts | Lock service accounts with `nologin` shells or deny-interactive-logon rights. |
| [`CRY-TLS-001`](../12-cryptography-secrets/tls-configuration.md) | 12 · `CRY-TLS` | Enforce TLS baseline and deprecate legacy protocols | Restrict server listeners to TLS 1.3 and hardened TLS 1.2; disable SSLv3, TLS 1.0 and TLS 1.1. |
| [`LOG-MONITORING-001`](../13-logging-monitoring/security-monitoring.md) | 13 · `LOG-MONITORING` | Maintain continuous telemetry across critical assets | Verify every production server reports health, auth and audit telemetry to the SIEM. |
| [`BDR-STRATEGY-002`](../14-backup-disaster-recovery/backup-strategy.md) | 14 · `BDR-STRATEGY` | Enforce 3-2-1-1-0 backup topology | Keep off-site and immutable backup copies verified by restore testing against ransomware loss. |
| [`IR-CONTAINMENT-003`](../15-incident-response/incident-containment.md) | 15 · `IR-CONTAINMENT` | Execute endpoint host quarantine and cordon | Maintain pre-authorised host firewall or hypervisor isolation scripts for rapid containment. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-SEG-005`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Enforce segmentation at multiple points for critical boundaries | Combine network VLAN/subnet ACLs with host firewall rules for defence in depth. |
| [`SRV-REMOTE-008`](../03-server-os-security/server-remote-administration.md) | 03 · `SRV-REMOTE` | Monitor remote administration for anomalous behaviour | Alert on off-hours sessions, impossible travel or unexpected lateral pivots from jump hosts. |
| [`IAM-PAM-003`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Harden privileged access workstations and admin plane | Restrict administrative SSH/RDP origins to hardened PAWs on the management segment. |
| [`IAM-PAM-004`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Proxy, record and broker ephemeral privileged sessions | Route interactive root or Administrator sessions through a session-recording bastion. |
| [`CRY-SECRETS-004`](../12-cryptography-secrets/secrets-management.md) | 12 · `CRY-SECRETS` | Minimise runtime secret exposure in memory and environment | Deliver daemon secrets via tmpfs files or agent sockets instead of world-readable env files. |
| [`LOG-TIME-002`](../13-logging-monitoring/time-synchronization.md) | 13 · `LOG-TIME` | Authenticate time synchronisation via Network Time Security | Enable NTS where supported to prevent time-spoofing attacks against Kerberos or log order. |
| [`BDR-INTEGRITY-006`](../14-backup-disaster-recovery/backup-integrity-verification.md) | 14 · `BDR-INTEGRITY` | Inspect backup snapshots for malware and anomalies | Scan staged server snapshots before promoting them as clean recovery points. |
| [`IR-ERADICATION-005`](../15-incident-response/incident-eradication.md) | 15 · `IR-ERADICATION` | Sweep repositories and object storage for malicious artifacts | Audit configuration management repos and host startup units after compromise. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`IAM-PAM-006`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Require dual-control approval for high-impact actions | Gate destructive host operations and emergency break-glass elevation on peer approval. |
| [`CRY-ALGO-006`](../12-cryptography-secrets/cryptographic-algorithms.md) | 12 · `CRY-ALGO` | Maintain cryptographic agility and PQC readiness | Use OS crypto policies and TLS stacks capable of hybrid post-quantum key exchange. |
| [`LOG-INTEGRITY-002`](../13-logging-monitoring/log-integrity.md) | 13 · `LOG-INTEGRITY` | Apply cryptographic log chaining and periodic hash signing | Sign forwarded host audit streams to detect silent truncation or replay in transit. |
| [`IR-RECOVERY-006`](../15-incident-response/incident-recovery.md) | 15 · `IR-RECOVERY` | Automate recovery validation pipelines and canary gates | Re-verify hardening baseline compliance automatically before returning rebuilt servers to service. |

## Implementation notes

### Minimising attack surface before exposure (`SRV-HARDEN-002`, `NET-SEG-002`)

A production server built from a general-purpose ISO carries compilers, diagnostic daemons
and permissive local listeners that attackers abuse for living-off-the-land escalation.
Golden images must strip unnecessary packages prior to network attachment, and host
firewalls must enforce default-deny inbound rules aligned with `NET-SEG-001`.

### Separating management and workload planes (`SRV-REMOTE-001`, `IAM-PAM-001`)

Administrative protocols should never share the same reachability as application traffic.
Bind remote management listeners to dedicated management interfaces or restrict source
CIDRs to hardened privileged access workstations (`IAM-PAM-003`) behind MFA
(`SRV-REMOTE-003`) and session recording (`IAM-PAM-004`).

### Tamper-evident telemetry and time integrity (`SRV-AUDIT-003`, `SRV-TIME-001`)

Local audit buffers overwrite quickly under incident load and can be wiped by a root
intruder. Forward logs immediately to a central SIEM (`SRV-AUDIT-003`,
`LOG-MONITORING-001`) using consistent UTC timestamps (`SRV-TIME-001`) so correlation
across network firewalls and host processes stays exact.

## Important dependencies

- **Depends on:** `SRV-HARDEN-001` — asset classification and ownership must exist before
  segmentation zones (`NET-SEG-001`), monitoring coverage (`LOG-MONITORING-001`) and
  backup SLAs (`BDR-STRATEGY-002`) can be verified as complete.
- **Depends on:** `SRV-TIME-001` — accurate, synchronised clocks are a prerequisite for
  reliable TLS certificate validation (`CRY-TLS-001`), MFA token windows and cross-host
  SIEM correlation (`LOG-INTEGRITY-002`).
- **Apply in order:** `NET-SEG-001` → `NET-SEG-002` → `SRV-HARDEN-002` → `SRV-REMOTE-001`
  → `IAM-PAM-001`. Establishing network isolation and removing unnecessary services before
  opening remote administration prevents exposure during initial provisioning.
- **Operational interplay:** `SRV-AUDIT-003` and `IR-CONTAINMENT-003` depend on each
  other during incident containment: isolating a compromised host via network quarantine
  must preserve a narrow egress path or out-of-band log channel until volatile evidence and
  final audit events flush off-host.

## Control references

- [`NET-SEG`](../02-network-security/network-segmentation.md) — network zone boundaries
  and default-deny enforcement.
- [`SRV-HARDEN`](../03-server-os-security/server-hardening.md) — OS-agnostic server
  inventory, attack-surface reduction and support lifecycle.
- [`SRV-REMOTE`](../03-server-os-security/server-remote-administration.md) — encrypted
  administrative channels, MFA and session monitoring.
- [`SRV-AUDIT`](../03-server-os-security/server-logging-auditing.md) — host audit
  capture and off-host forwarding.
- [`SRV-TIME`](../03-server-os-security/server-time-synchronisation.md) — authoritative
  time synchronisation.
- [`IAM-PAM`](../10-identity-access-security/privileged-access-management.md) —
  privileged account separation, PAWs, brokering and dual control.
- [`IAM-SERVICE`](../10-identity-access-security/service-accounts.md) — non-interactive
  service identity restrictions.
- [`CRY-TLS`](../12-cryptography-secrets/tls-configuration.md) — transport encryption
  protocol and cipher baselines.
- [`CRY-ALGO`](../12-cryptography-secrets/cryptographic-algorithms.md) — cryptographic
  agility and post-quantum readiness.
- [`CRY-SECRETS`](../12-cryptography-secrets/secrets-management.md) — runtime secret
  exposure minimisation.
- [`LOG-MONITORING`](../13-logging-monitoring/security-monitoring.md) — continuous asset
  telemetry coverage.
- [`LOG-TIME`](../13-logging-monitoring/time-synchronization.md) — Network Time Security
  authentication.
- [`LOG-INTEGRITY`](../13-logging-monitoring/log-integrity.md) — cryptographic log
  chaining and signing.
- [`BDR-STRATEGY`](../14-backup-disaster-recovery/backup-strategy.md) — 3-2-1-1-0 backup
  topology.
- [`BDR-INTEGRITY`](../14-backup-disaster-recovery/backup-integrity-verification.md) —
  snapshot malware and anomaly inspection.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) — host quarantine
  and isolation execution.
- [`IR-ERADICATION`](../15-incident-response/incident-eradication.md) — artifact
  sweeping across config stores.
- [`IR-RECOVERY`](../15-incident-response/incident-recovery.md) — automated post-rebuild
  baseline validation.

## Sources

- NIST SP 800-123, Guide to General Server Security —
  <https://csrc.nist.gov/pubs/sp/800/123/final>
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and
  Organizations —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>
- NIST SP 800-34 Rev. 1, Contingency Planning Guide for Federal Information Systems —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>
- NIST SP 800-61 Rev. 3, Incident Response Recommendations —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
