# Linux Production Server — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to production Linux hosts (such as RHEL, AlmaLinux, Ubuntu LTS and Debian)
operating as application servers, web/API backends or infrastructure nodes.

This profile does **not** cover:

- OS-agnostic server governance baselines on their own, which are summarised in
  [Production Server](production-server.md).
- Windows Server hosts and Active Directory infrastructure, covered in
  [Windows Production Server](windows-production-server.md).
- Container daemon, namespace and image runtime policies, covered in
  [Docker Host](docker-host.md).
- Database engine configuration and query-layer controls, covered in
  [Production Database](production-database.md).
- End-user Linux workstation endpoint controls, covered separately in
  [17 · Endpoint Security](../17-endpoint-security/index.md), alongside organisational
  governance in [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) and
  physical console security in [19 · Physical Security](../19-physical-security/index.md).

Requirements live in their defining checklists across the authored domains. **This
profile never restates control text.** It links back to each authoritative control and
records how Linux host hardening integrates with IAM, cryptography, logging, backup and
incident response.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| 02 · Network Security | Authored | Default-deny network segmentation around Linux workload tiers. |
| 03 · Server OS Security | Authored | Linux kernel, MAC, SSH, nftables/firewalld, sudo, package and permission controls. |
| 10 · Identity & Access Management | Authored | Just-in-time elevation and hardware-backed machine identity protection. |
| 12 · Cryptography & Secrets | Authored | Vault-backed secrets, CAA enforcement and TLS privacy protections. |
| 13 · Logging, Monitoring & SIEM | Authored | Centralised syslog/auditd forwarding and cryptographic log integrity. |
| 14 · Backup & Disaster Recovery | Authored | Compliance-mode WORM backups and rebuild-from-code recovery. |
| 15 · Incident Response | Authored | Clean-image rebuild enforcement and forensic timeline reconstruction. |
| 17 · Endpoint Security | Authored | End-user Linux EDR/desktop hardening covered separately in Domain `17`. |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Authored | Policy exception tracking and risk acceptances (`GRC-POL-005`, `GRC-TREAT`). |
| [19 · Physical Security](../19-physical-security/index.md) | Authored | Rack/console locks and hardware tamper protections (`PHY-SERVERROOM`, `PHY-HARDWARE`). |

## Required baseline controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`NET-SEG-002`](../02-network-security/network-segmentation.md) | 02 · `NET-SEG` | Enforce default-deny policy between zones | Align perimeter security groups with host `nftables` or `firewalld` rules. |
| [`SRV-HARDEN-003`](../03-server-os-security/server-hardening.md) | 03 · `SRV-HARDEN` | Apply and verify security baseline against running state | Continuously verify CIS-aligned baseline settings via configuration management. |
| [`LNX-HARDEN-001`](../03-server-os-security/linux-server-hardening.md) | 03 · `LNX-HARDEN` | Keep Linux distribution and kernel supported and current | Run LTS or enterprise releases receiving active security backports and kernel livepatching. |
| [`LNX-HARDEN-002`](../03-server-os-security/linux-server-hardening.md) | 03 · `LNX-HARDEN` | Protect the bootloader against tampering | Set a GRUB2 password and restrict `/boot/grub2` permissions to prevent single-user bypass. |
| [`LNX-KERNEL-001`](../03-server-os-security/linux-kernel-security.md) | 03 · `LNX-KERNEL` | Restrict kernel module loading | Disable uncommon filesystems/protocols via `modprobe` blacklists and `kernel.modules_disabled` where fixed. |
| [`LNX-MAC-001`](../03-server-os-security/linux-mandatory-access-control.md) | 03 · `LNX-MAC` | Enforce Mandatory Access Control policy | Run SELinux in `enforcing` mode or AppArmor in `enforce` mode; never leave hosts `permissive`. |
| [`LNX-SSH-002`](../03-server-os-security/linux-ssh-security.md) | 03 · `LNX-SSH` | Restrict SSH authentication methods | Disable password authentication and `PermitRootLogin`; require SSH certificates or keys plus MFA. |
| [`LNX-FW-001`](../03-server-os-security/linux-firewall-security.md) | 03 · `LNX-FW` | Set host firewall default policy to deny | Configure `nftables` or `firewalld` input chain policy to drop unsolicited traffic. |
| [`LNX-SUDO-001`](../03-server-os-security/linux-sudo-security.md) | 03 · `LNX-SUDO` | Protect sudoers files and drop-ins | Enforce `0440` root-owned permissions on `/etc/sudoers` and `/etc/sudoers.d/` and validate syntax. |
| [`LNX-PKG-002`](../03-server-os-security/linux-package-management.md) | 03 · `LNX-PKG` | Verify cryptographic package signatures | Enforce `gpgcheck=1` on RPM repositories or `Signed-By` keyrings on APT sources. |
| [`LNX-FS-001`](../03-server-os-security/linux-filesystem-permissions.md) | 03 · `LNX-FS` | Enforce restrictive modes on sensitive host files | Lock down `/etc/shadow`, `/etc/gshadow`, SSH private host keys and cron directories. |
| [`IAM-PAM-002`](../10-identity-access-security/privileged-access-management.md) | 10 · `IAM-PAM` | Enforce just-in-time privilege elevation | Replace permanent `sudo ALL` grants with time-bounded SSH certificates or PAM JIT elevation. |
| [`CRY-SECRETS-001`](../12-cryptography-secrets/secrets-management.md) | 12 · `CRY-SECRETS` | Store secrets in a centralised vault with access control | Retrieve host and daemon credentials from a secrets manager instead of static files in `/etc`. |
| [`LOG-CENTRAL-001`](../13-logging-monitoring/centralized-logging.md) | 13 · `LOG-CENTRAL` | Stream OS and audit logs to central collectors | Forward `auditd`, `journald` and `auth.log` events via `rsyslog` or `Vector` over TLS. |
| [`BDR-IMMUTABLE-001`](../14-backup-disaster-recovery/immutable-and-offline-backups.md) | 14 · `BDR-IMMUTABLE` | Enforce compliance-mode WORM backup storage | Protect host state and configuration backups against root-level deletion by ransomware. |
| [`IR-ERADICATION-003`](../15-incident-response/incident-eradication.md) | 15 · `IR-ERADICATION` | Enforce clean-image rebuilds for compromised nodes | Terminate and re-provision compromised Linux instances rather than cleaning them in place. |

## Recommended additional controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`LNX-SSH-008`](../03-server-os-security/linux-ssh-security.md) | 03 · `LNX-SSH` | Restrict outbound SSH client configuration | Disable `ForwardAgent` and legacy ciphers in `/etc/ssh/ssh_config` to block lateral pivot abuse. |
| [`LNX-FS-007`](../03-server-os-security/linux-filesystem-permissions.md) | 03 · `LNX-FS` | Protect critical files with immutable attributes | Apply `chattr +i` where operationally safe on static security-critical scripts and keys. |
| [`SRV-REMOTE-008`](../03-server-os-security/server-remote-administration.md) | 03 · `SRV-REMOTE` | Monitor remote administration for anomalies | Alert on `sudo` spikes, SSH key additions in `authorized_keys` and non-bastion logins. |
| [`IAM-MACHINE-004`](../10-identity-access-security/machine-identities.md) | 10 · `IAM-MACHINE` | Bind node identity via platform attestation | Pair TPM 2.0 or cloud instance identity documents with SSH host certificate issuance. |
| [`CRY-CERT-004`](../12-cryptography-secrets/certificate-management.md) | 12 · `CRY-CERT` | Enforce DNS CAA records for hosted domains | Restrict external CAs allowed to issue certificates for Linux-hosted public endpoints. |
| [`LOG-INTEGRITY-003`](../13-logging-monitoring/log-integrity.md) | 13 · `LOG-INTEGRITY` | Detect missing log gaps via sequence numbering | Monitor `auditd` and syslog sequence IDs to spot agent kills or dropped kernel events. |
| [`BDR-RANSOMWARE-005`](../14-backup-disaster-recovery/ransomware-recovery.md) | 14 · `BDR-RANSOMWARE` | Prefer rebuild-from-code for ephemeral infrastructure | Restore OS and services via declarative Ansible/Terraform pipelines onto fresh images. |
| [`IR-TRIAGE-005`](../15-incident-response/incident-triage.md) | 15 · `IR-TRIAGE` | Assign incident commander and handoff protocol | Define escalation handoffs between Linux SREs and SOC responders during live alerts. |

## Advanced controls

| Control | Domain & checklist | Requirement summary | Profile application note |
|---|---|---|---|
| [`IAM-MACHINE-006`](../10-identity-access-security/machine-identities.md) | 10 · `IAM-MACHINE` | Protect critical machine private keys in hardware | Seal host TLS and SSH CA/client keys inside a discrete TPM 2.0 or HSM module. |
| [`CRY-TLS-006`](../12-cryptography-secrets/tls-configuration.md) | 12 · `CRY-TLS` | Adopt Encrypted Client Hello and SNI protection | Enable ECH on edge-facing Linux TLS terminators where clients and DNS HTTPS records support it. |
| [`LOG-INTEGRITY-002`](../13-logging-monitoring/log-integrity.md) | 13 · `LOG-INTEGRITY` | Apply cryptographic log chaining and hash signing | Enable `systemd-journald` Forward Secure Sealing (FSS) alongside signed remote forwarding. |
| [`IR-FORENSICS-006`](../15-incident-response/digital-forensics.md) | 15 · `IR-FORENSICS` | Reconstruct forensic timelines across correlated artifacts | Correlate `auditd` syscalls, `/proc` memory captures, journal logs and network flows. |

## Implementation notes

### Mandatory Access Control and systemd confinement (`LNX-MAC-001`, `LNX-KERNEL-001`)

SELinux or AppArmor enforcement (`LNX-MAC-001`) provides critical containment when a
network-facing daemon is exploited, blocking arbitrary writes to `/etc` or `/usr`. Pair
MAC profiles with `systemd` unit sandboxing (`ProtectSystem=strict`, `NoNewPrivileges=yes`,
`PrivateTmp=yes`) and restricted kernel module loading (`LNX-KERNEL-001`).

### SSH hardening and privilege boundaries (`LNX-SSH-002`, `LNX-SUDO-001`, `IAM-PAM-002`)

Disable password logins and direct root SSH access (`LNX-SSH-002`), enforce short-lived
signed SSH certificates or PAM JIT elevation (`IAM-PAM-002`), and audit `sudoers` rules
(`LNX-SUDO-001`) so administrative commands never run through `NOPASSWD: ALL` or editor
shell escapes.

### Package integrity and rebuild-based eradication (`LNX-PKG-002`, `IR-ERADICATION-003`)

Signed repositories (`LNX-PKG-002`) ensure vendor patches have not been tampered with in
transit. If kernel rootkits or persistence mechanisms are suspected, in-place cleaning is
unreliable; rebuild from verified base images and declarative IaC (`IR-ERADICATION-003`,
`BDR-RANSOMWARE-005`).

## Important dependencies

- **Depends on:** `LNX-PKG-002` — cryptographic repository verification must be active
  before automated security patching or baseline verification (`SRV-HARDEN-003`) can
  trust installed binaries.
- **Depends on:** `LNX-MAC-001` — MAC policies must be compiled and validated in enforcing
  mode before deploying public listeners so daemons do not run in unconfined domains.
- **Apply in order:** `LNX-HARDEN-001` → `LNX-KERNEL-001` → `LNX-MAC-001` → `LNX-FW-001`
  → `LNX-SSH-002` → `LNX-SUDO-001`. Hardening the kernel, MAC and host firewall before
  exposing SSH ensures the remote administration surface starts locked down.
- **Operational interplay:** `LNX-SSH-002` and `IAM-PAM-002` reinforce `LOG-CENTRAL-001`:
  short-lived SSH certificates carry explicit principal names that `sshd` and `auditd`
  record, enabling deterministic attribution when correlated off-host.

## Control references

- [`NET-SEG`](../02-network-security/network-segmentation.md) — zone isolation and
  default-deny boundaries.
- [`SRV-HARDEN`](../03-server-os-security/server-hardening.md) — baseline compliance
  verification.
- [`SRV-REMOTE`](../03-server-os-security/server-remote-administration.md) — remote
  administration anomaly monitoring.
- [`LNX-HARDEN`](../03-server-os-security/linux-server-hardening.md) — distribution
  currency and bootloader protection.
- [`LNX-KERNEL`](../03-server-os-security/linux-kernel-security.md) — kernel module and
  sysctl protections.
- [`LNX-MAC`](../03-server-os-security/linux-mandatory-access-control.md) — SELinux and
  AppArmor enforcement.
- [`LNX-SSH`](../03-server-os-security/linux-ssh-security.md) — SSH daemon and client
  hardening.
- [`LNX-FW`](../03-server-os-security/linux-firewall-security.md) — host `nftables` and
  `firewalld` policy.
- [`LNX-SUDO`](../03-server-os-security/linux-sudo-security.md) — `sudoers` protection
  and least privilege.
- [`LNX-PKG`](../03-server-os-security/linux-package-management.md) — repository signing
  and package verification.
- [`LNX-FS`](../03-server-os-security/linux-filesystem-permissions.md) — file permissions
  and immutability attributes.
- [`IAM-PAM`](../10-identity-access-security/privileged-access-management.md) — JIT
  privilege elevation.
- [`IAM-MACHINE`](../10-identity-access-security/machine-identities.md) — platform
  attestation and hardware-backed machine keys.
- [`CRY-SECRETS`](../12-cryptography-secrets/secrets-management.md) — centralised vault
  secret retrieval.
- [`CRY-CERT`](../12-cryptography-secrets/certificate-management.md) — DNS CAA records.
- [`CRY-TLS`](../12-cryptography-secrets/tls-configuration.md) — Encrypted Client Hello.
- [`LOG-CENTRAL`](../13-logging-monitoring/centralized-logging.md) — centralised log
  streaming.
- [`LOG-INTEGRITY`](../13-logging-monitoring/log-integrity.md) — sequence verification
  and cryptographic chaining.
- [`BDR-IMMUTABLE`](../14-backup-disaster-recovery/immutable-and-offline-backups.md) —
  WORM backup enforcement.
- [`BDR-RANSOMWARE`](../14-backup-disaster-recovery/ransomware-recovery.md) —
  rebuild-from-code recovery preference.
- [`IR-ERADICATION`](../15-incident-response/incident-eradication.md) — clean-image
  rebuild enforcement.
- [`IR-TRIAGE`](../15-incident-response/incident-triage.md) — incident commander triage
  protocols.
- [`IR-FORENSICS`](../15-incident-response/digital-forensics.md) — forensic timeline
  reconstruction.

## Sources

- Kernel.org and Linux Distribution Security Documentation —
  <https://www.kernel.org/doc/html/latest/>
- NIST SP 800-123, Guide to General Server Security —
  <https://csrc.nist.gov/pubs/sp/800/123/final>
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and
  Organizations —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>
- CIS Critical Security Controls v8.1 —
  <https://www.cisecurity.org/controls>
- CIS Benchmarks —
  <https://www.cisecurity.org/cis-benchmarks>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
