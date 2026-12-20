# Endpoint Firewall Security Checklist

## Metadata

- **Checklist ID:** END-FIREWALL
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Windows, macOS, and Linux desktops and laptops across Domain, Private,
  Public, and VPN interfaces
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Workstations frequently connect to untrusted coffee-shop Wi-Fi, home networks alongside IoT devices,
and flat corporate user VLANs where neighboring hosts may already be compromised. Without an active,
MDM-locked host firewall enforcing default-deny inbound rules and blocking local user rule merges,
malware spreads workstation-to-workstation over SMB/WinRM/RPC or exploits exposed local developer
services.

This checklist specifies verifiable requirements for active multi-profile host firewalls, default-deny
inbound peer isolation, local-rule-merge prohibition, application-aware outbound controls, central
drop logging, and stealth/VPN-interface enforcement aligned with NIST SP 800-53 Rev. 5 (`SC-7`) and
vendor platform security baselines.

## 2. Scope

**In scope**

- Active stateful host firewall across Domain, Private, and Public profiles (`END-FIREWALL-001`)
- Default-deny inbound rules preventing peer-to-peer workstation lateral movement (`END-FIREWALL-002`)
- Prohibition of local policy merges and user firewall-prompt bypasses (`END-FIREWALL-003`)
- Outbound binary/protocol filtering restricting legacy and LOLBin egress (`END-FIREWALL-004`)
- Host firewall drop/connection logging forwarded to central monitoring (`END-FIREWALL-005`)
- Stealth mode and multi-interface / VPN tunnel binding verification (`END-FIREWALL-006`)

**Out of scope**

- Perimeter and campus data-center firewall policies — see
  [Firewall Security](../02-network-security/firewall-security.md) (`NET-FW`)
- Server OS host firewalls (`iptables`/`nftables`/Windows Server) — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- EDR runtime host network quarantine (`isolate host`) — see
  [Antivirus and EDR](antivirus-and-edr.md) (`END-EDR-005`)

## 3. Applicability

Applies universally to all corporate Windows, macOS, and Linux desktops and laptops across every
network profile (`Domain`, `Private`, `Public`, and virtual VPN/ZTNA adapters).

## 4. Prerequisites

- **Access required:** Read-only access to MDM/GPO firewall policy configs (Windows Defender Firewall
  profiles, macOS `SocketFilterFW` / `PF` MDM profiles, Linux `ufw`/`nftables`/`firewalld` configs)
  and central log indices.
- **Permissions:** Security auditor read permissions on MDM policy consoles and sample host rule
  exports (`netsh advfirewall show allprofiles`, `socketfilterfw`, `nft list ruleset`).
- **Preparation:** Identify any legitimate remote-management or local development daemon exceptions
  approved for engineering workstations.
- **Authorisation:** Passive configuration review and non-intrusive localhost socket checks require
  written scope approval from endpoint operations.

### Verification safety

- Auditing host firewall configurations and reviewing dropped-packet logs is passive and safe.
- Do not flush rules or toggle firewall states (`ufw disable`, `netsh set allprofiles state off`)
  during verification on live user endpoints.

## 5. Security Checklist

### END-FIREWALL-001 Host-Based Firewall Active Across All Network Profiles

- **Requirement:** Every managed endpoint must enable its native stateful host firewall (`Windows
  Defender Firewall` across Domain, Private, and Public profiles; `macOS Application Firewall` / `PF`;
  `Linux nftables`/`ufw`/`firewalld`) enforced continuously via MDM/GPO/config-management with local
  administrative disablement prevented.
- **Security Objective:** Maintain an active host-level packet/socket filter at every device boundary
  regardless of office, home, or travel network location.
- **Risk:** Users or third-party installers disabling host firewalls for troubleshooting leave every
  listening workstation daemon exposed directly to neighboring hosts.
- **Applicability:** 100% of corporate desktops and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM/GPO policies and EDR/compliance telemetry (`END-COMPLIANCE-002`) confirming host
     firewalls report `Enabled = True` across Domain, Private, and Public profiles on Windows,
     enabled on macOS (`globalstate >= 1`), and active on Linux desktops.
  2. Verify on a sample host (`Get-NetFirewallProfile` / `/usr/libexec/ApplicationFirewall/socketfilterfw
     --getglobalstate`) that standard users and unapproved overrides cannot toggle the firewall off.
- **Expected Result:** Stateful host firewalls are enabled and MDM-locked across 100% of network
  profiles on all endpoints.
- **Evidence:** Fleet firewall compliance export and sample `Get-NetFirewallProfile` / `socketfilterfw`
  state outputs.
- **Remediation:** Deploy MDM/GPO enforcing firewall state `ON` across Domain, Private, and Public
  profiles, and gate conditional access (`END-COMPLIANCE-002`) on active firewall posture.
- **References:** NIST SP 800-53 Rev. 5, SC-7, CM-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### END-FIREWALL-002 Default-Deny Inbound Policy Blocking Peer-to-Peer Lateral Movement

- **Requirement:** Host firewalls MUST enforce `DefaultInboundAction = Block` across all network
  profiles (`Public`, `Private`, and `Domain`) on standard workstations, denying unsolicited inbound
  SMB (`445`), RDP (`3389`), WinRM (`5985`/`5986`), RPC (`135`), SSH (`22`), and arbitrary developer
  port bindings from peer workstations on the same VLAN or untrusted Wi-Fi.
- **Security Objective:** Isolate endpoints laterally from neighboring infected machines even inside
  flat office Wi-Fi, conference venues, or home LANs.
- **Risk:** Permitting default-allow or broad `Domain`-profile inbound rules lets a single compromised
  laptop pivot horizontally via SMB/WinRM across dozens of nearby user workstations.
- **Applicability:** All corporate desktops and laptops; narrow inbound exceptions require documented
  security sign-off scoped solely to verified corporate management IP ranges.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM/GPO firewall profile defaults verifying `DefaultInboundAction = Block` across Domain,
     Private, and Public profiles (`macOS BlockAllIncoming` / Linux default `DROP` input).
  2. Audit active inbound allow rules verifying absence of broad `Any` source rules exposing SMB,
     WinRM, RDP, or local web servers (`localhost`-only bind enforced for local dev tools).
- **Expected Result:** All profiles enforce `Block` inbound by default, and peer workstation ports
  (`445`, `3389`, `5985`, `22`) are blocked to external/peer hosts.
- **Evidence:** Host firewall profile policy dumps and inbound allow-rule audit table.
- **Remediation:** Set `DefaultInboundAction = Block` across all profiles, delete broad legacy allow
  rules, bind local dev servers to `127.0.0.1`/`::1`, and restrict approved IT tooling strictly to
  management server IP ranges.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-53 Rev. 5, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-FIREWALL-003 Profile-Aware Policy Tightening & Local Rule Merge Prohibition

- **Requirement:** Centrally managed endpoints must disable local firewall rule merging (`Windows
  AllowLocalPolicyMerge = False` / `AllowLocalIPsecPolicyMerge = False` especially on Public and Domain
  profiles) and prohibit interactive user firewall-allow prompts (`DisplayNotifications` suppressed or
  non-actionable), ensuring software installers or compromised user processes cannot bypass corporate
  firewall blocks.
- **Security Objective:** Prevent user-mode installers and "Allow access on Public network?" click-
  through prompts from opening persistent firewall holes.
- **Risk:** If `AllowLocalPolicyMerge` remains enabled, any downloaded executable or local admin tool
  silently inserts persistent Windows Firewall allow rules on port `0.0.0.0/0` bypassing MDM defaults.
- **Applicability:** Managed Windows and macOS workstations (`macOS allow-signed-enabled` disabled
  where strict block-all applies).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM/GPO firewall policy settings verifying `AllowLocalPolicyMerge = 0` (`False`) across
     Public and Private/Domain profiles (`macOS EnableAutoAllowSigned = false` on strict profiles).
  2. Test or inspect sample endpoint active rules confirming user/installer-created local rules are
     ignored (`Not merged`) and `InboundNotifications` prompts do not grant allowlist overrides.
- **Expected Result:** Local rule merging is disabled by centralized policy and user prompts cannot
  authorize unapproved inbound firewall exceptions.
- **Evidence:** MDM/GPO `AllowLocalPolicyMerge` setting exports and sample host `Get-NetFirewallProfile`
  verification.
- **Remediation:** Enforce `AllowLocalPolicyMerge = False` in Intune/GPO firewall policies and manage
  all legitimate exception rules centrally via MDM.
- **References:** Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>; NIST SP 800-53 Rev. 5, CM-6, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-FIREWALL-004 Outbound Binary & Protocol Egress Controls for LOLBins

- **Requirement:** Endpoint firewall policies (and paired EDR/network controls) should block or alert
  on unexpected outbound network connections initiated by high-risk native dual-use binaries
  (`mshta.exe`, `wscript.exe`, `cscript.exe`, `regsvr32.exe`, `rundll32.exe`, `certutil.exe`) and
  deprecated cleartext protocols (`Telnet`, `FTP`, unencrypted `SMB 445` outbound to the internet).
- **Security Objective:** Disrupt reverse shells, LOLBin payload downloads (`Living-off-the-Land`),
  and accidental SMB NTLM hash leakage (`TCP 445` outbound over the internet).
- **Risk:** Compromised links or `.lnk`/Office shortcuts invoking `mshta` or `certutil` download
  second-stage payloads cleanly over HTTP/HTTPS, while outbound port 445 leaks Net-NTLMv2 hashes to
  internet attacker shares.
- **Applicability:** Corporate Windows, macOS, and Linux workstations.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit endpoint firewall and EDR outbound rules confirming explicit blocks on outbound `TCP 445`
     (`SMB` to external/Public destinations) and LOLBin network egress restrictions.
  2. Verify alerts/blocks trigger in staging when `certutil -urlcache` or `mshta` attempts external
     HTTP connections.
- **Expected Result:** Outbound internet `SMB 445` is denied on endpoints and dual-use LOLBin network
  connections are blocked or tightly alerted.
- **Evidence:** Endpoint outbound firewall/ASR policy exports and staging LOLBin block logs.
- **Remediation:** Add explicit outbound `TCP 445` Public-profile block rules in MDM alongside EDR/ASR
  rules blocking LOLBin child processes and outbound script network calls.
- **References:** NIST SP 800-53 Rev. 5, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-83 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/83/r1/final>

### END-FIREWALL-005 Host Firewall Logging of Dropped Connections to Central Monitoring

- **Requirement:** Host firewalls must log dropped inbound and blocked outbound connection attempts
  with bounded log rotation/size caps (`e.g., 16–32 MB` Windows firewall log or macOS/Linux firewall
  log stream) and ingest connection-failure telemetry into EDR/SIEM correlation (`END-MONITOR`).
- **Security Objective:** Detect lateral scanning from infected peer machines on corporate VLANs and
  blocked C2/LOLBin egress probes on isolated endpoints.
- **Risk:** Without dropped-packet logs, silent port sweeps on corporate user VLANs or local service
  probes go invisible until an interactive exploit succeeds.
- **Applicability:** All managed corporate workstations (`Domain`, `Private`, `Public` profiles).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM/GPO firewall logging settings (`LogDroppedPackets = True`, `LogFileSize`) and
     Linux/macOS firewall log collection agents.
  2. Query the SIEM/EDR telemetry store verifying receipt of endpoint firewall drop events across the
     fleet within the past 24 hours.
- **Expected Result:** Host firewalls log dropped packets within bounded disk limits and forward
  relevant telemetry to SIEM/EDR analytics.
- **Evidence:** MDM logging policy configs and sample SIEM query results showing endpoint drop events.
- **Remediation:** Enable `LogDroppedPackets = True` across all profiles with bounded log sizes and
  onboard host firewall logs into the endpoint telemetry forwarder (`END-MONITOR-002`).
- **References:** NIST SP 800-92, *Guide to Computer Security Log Management* —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-53 Rev. 5, AU-2, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-FIREWALL-006 Stealth Mode & Multi-Interface / VPN Tunnel Binding Verification

- **Requirement:** Host firewalls must enforce macOS **Stealth Mode** (suppressing ICMP echo and
  unsolicited TCP RST/UDP port-unreachable replies on untrusted interfaces) and apply restrictive rules
  uniformly across **all** interface types—including Ethernet, Wi-Fi, cellular USB tethering, and
  virtual VPN/ZTNA tunnel adapters (`NET-VPN`).
- **Security Objective:** Prevent port-scan discovery on untrusted networks and stop secondary network
  interfaces (`dual-homed Wi-Fi + VPN` or mobile tethering) from routing around firewall policy.
- **Risk:** Firewalls scoped only to physical NICs leave virtual VPN/container/tethering adapters wide
  open when dual-homed endpoints straddle public Wi-Fi and corporate tunnels.
- **Applicability:** All corporate workstations and laptops (`Windows`, `macOS`, `Linux`).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify macOS MDM profile sets `EnableStealthMode = True` (`socketfilterfw --getstealthmode`).
  2. Inspect Windows/Linux firewall interface bindings (`InterfaceTypeFilter` / `nftables` chains)
     confirming Domain/Private/Public policies bind to all interface types (`Wired`, `Wireless`,
     `RemoteAccess`/VPN) with zero excluded tunnel adapters.
- **Expected Result:** macOS Stealth Mode is active and Windows/Linux firewalls enforce policies across
  every wired, wireless, tethered, and VPN virtual interface.
- **Evidence:** MDM Stealth Mode profile, interface binding checks, and `socketfilterfw` output.
- **Remediation:** Enable Stealth Mode in macOS MDM firewall policies and ensure `InterfaceTypes =
  All` (no unmonitored virtual-interface exemptions) on Windows/Linux host firewalls.
- **References:** Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>; Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-FIREWALL-001 | Host-Based Firewall Active Across All Network Profiles | Required | `NOT-TESTED` | | | | |
| END-FIREWALL-002 | Default-Deny Inbound Policy Blocking Peer-to-Peer Lateral Movement | Required | `NOT-TESTED` | | | | |
| END-FIREWALL-003 | Profile-Aware Policy Tightening & Local Rule Merge Prohibition | Required | `NOT-TESTED` | | | | |
| END-FIREWALL-004 | Outbound Binary & Protocol Egress Controls for LOLBins | Recommended | `NOT-TESTED` | | | | |
| END-FIREWALL-005 | Host Firewall Logging of Dropped Connections to Central Monitoring | Recommended | `NOT-TESTED` | | | | |
| END-FIREWALL-006 | Stealth Mode & Multi-Interface / VPN Tunnel Binding Verification | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the host firewall profiles,
inbound/outbound policies, drop logging, and interface bindings actually in scope, and excluded items.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-83 Rev. 1, *Guide to Malware Incident Prevention and Handling for Desktops and
  Laptops* (2013) — <https://csrc.nist.gov/pubs/sp/800/83/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, *Guide to Computer Security Log Management* (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY
- Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web> — APPLE-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
