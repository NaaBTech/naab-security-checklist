# Device Compliance Security Checklist

## Metadata

- **Checklist ID:** END-COMPLIANCE
- **Domain:** 17 · Endpoint Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Quarterly
- **Applicable Environments:** Enterprise Unified Endpoint Management (`UEM/MDM`), Identity Provider
  Conditional Access engines, ZTNA/802.1X Policy Enforcement Points, and corporate device fleets
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Static security policies deteriorate quickly if non-compliant, unencrypted, unpatched, or unmanaged
personal laptops continue authenticating freely to enterprise SaaS portals, VPNs, and git
repositories. Zero Trust Architecture (`NIST SP 800-207`) requires measuring actual live endpoint
posture (`not merely asserting compliance at onboarding`) and binding real-time compliance signals to
access decisions with deterministic remediation paths.

This checklist defines verifiable requirements for mandatory MDM/UEM hardware-bound enrollment, real-
time IdP Conditional Access gating, automated grace-period and remediation workflows, anti-spoofing
cryptographic device attestation, cross-engine MDM/EDR/ZTNA signal sync, and clean endpoint
retirement lifecycles aligned with NIST SP 800-207 and NIST SP 800-124 Rev. 2.

## 2. Scope

**In scope**

- Mandatory MDM/UEM enrollment and hardware-bound device identity (`END-COMPLIANCE-001`)
- Real-time device posture evaluation bound to Conditional Access / ZTNA (`END-COMPLIANCE-002`)
- Non-compliance grace windows, self-remediation prompts, and access quarantine (`END-COMPLIANCE-003`)
- Cryptographic attestation preventing spoofed posture/User-Agent claims (`END-COMPLIANCE-004`)
- Posture synchronization across MDM, EDR risk scoring, 802.1X, and ZTNA (`END-COMPLIANCE-005`)
- Device offboarding, certificate revocation, wipe confirmation, and record cleanup (`END-COMPLIANCE-006`)

**Out of scope**

- Disk encryption, firewall, EDR, and patch mechanics evaluated as posture inputs — see
  [Disk Encryption](disk-encryption.md), [Endpoint Firewall](endpoint-firewall.md),
  [Antivirus and EDR](antivirus-and-edr.md), and [Patch Management](endpoint-patch-management.md)
- User authentication, SSO federation, and phishing-resistant MFA rules — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- BYOD smartphone/tablet MAM and mobile jailbreak checks — see
  [18 · Mobile Security](../18-mobile-security/index.md)

## 3. Applicability

Applies universally to every corporate workstation and laptop accessing enterprise cloud SaaS,
source control, internal web applications, VPNs, or corporate Wi-Fi/wired 802.1X networks.

## 4. Prerequisites

- **Access required:** Read-only access to MDM/UEM compliance policies (`Intune`, `Jamf Pro`,
  `Workspace ONE`), IdP Conditional Access rules (`Entra ID`, `Okta`), ZTNA/802.1X posture policies,
  and device offboarding/decommissioning tickets.
- **Permissions:** Security auditor read permissions across IdP Conditional Access, MDM compliance
  dashboards, and EDR risk-connector integrations.
- **Preparation:** Obtain the exact corporate compliance baseline thresholds (disk encryption, OS floor,
  firewall, EDR risk score) and permitted grace-period durations.
- **Authorisation:** Passive policy inspection is safe; never flip broad Conditional Access policies
  from `Report-only` to `Enforce` or retire live production devices without change approval.

### Verification safety

- Inspecting Conditional Access rules, MDM compliance thresholds, and fleet non-compliance telemetry
  is passive and safe.
- Validate Conditional Access blocks strictly on non-production test identities and QA test laptops.

## 5. Security Checklist

### END-COMPLIANCE-001 Mandatory MDM / UEM Enrollment & Hardware-Bound Device Identity

- **Requirement:** Every organization-owned workstation and laptop MUST enroll into centralized
  Unified Endpoint Management (`MDM`/`UEM`) via automated corporate provisioning (`Autopilot`, `Apple
  ADE`, `Linux UEM`) backed by a hardware-bound identity certificate/key (`TPM 2.0`/Secure Enclave),
  and unmanaged personal endpoints (`BYOD`) MUST NOT register corporate desktop certificates or gain
  unisolated access to internal enterprise resources (`NIST SP 800-207`, `SP 800-124r2`).
- **Security Objective:** Prevent unauthorized personal machines or uninventoried rogue hosts from
  accessing corporate applications and caching enterprise data.
- **Risk:** Allowing personal user registration (`Join` / unmanaged laptops) into corporate SSO without
  MDM gating lets unpatched, unencrypted personal computers pull full corporate repositories and mail.
- **Applicability:** All corporate workstation/laptop fleets (`Windows`, `macOS`, `Linux`) and IdP
  device-registration rules.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit IdP/MDM enrollment restriction settings confirming personal/unmanaged desktop OS enrollment
     is blocked (`Allow personally owned Windows/macOS = Block` unless explicit isolated BYOD VDI
     policy applies) and corporate serial numbers validate via Autopilot/ADE/TPM attestation.
  2. Reconcile corporate asset procurement inventory against MDM enrolled devices verifying zero
     unmanaged company laptops operate outside MDM governance.
- **Expected Result:** Only hardware-verified corporate devices enroll in enterprise MDM, blocking
  arbitrary personal desktop registrations.
- **Evidence:** MDM enrollment restriction configs, Autopilot/ADE profile list, and procurement-vs-MDM
  reconciliation check.
- **Remediation:** Block personal desktop enrollment in Intune/MDM, onboard un-enrolled corporate
  devices via Autopilot/ADE re-provisioning, and route any valid contractors strictly through isolated
  VDI/browser portals.
- **References:** NIST SP 800-207, *Zero Trust Architecture* —
  <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-124 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/124/r2/final>

### END-COMPLIANCE-002 Real-Time Device Posture Evaluation Tied to Identity Conditional Access

- **Requirement:** Identity Provider Conditional Access (`IAM-CONDITIONAL`) and ZTNA Policy
  Decision Points (`NET-ZTNA-005`) MUST evaluate **live measured device compliance state** before
  issuing tokens or session access to corporate apps, requiring all core posture checks to pass:
  FDE active (`END-ENCRYPT-001`), supported OS minimum build (`END-PATCH-004`), active host firewall
  (`END-FIREWALL-001`), active healthy EDR with low/clean risk score (`END-EDR`), and intact system
  integrity (`Secure Boot`/`SIP`).
- **Security Objective:** Bind corporate identity access continuously to real-time endpoint health
  rather than trusting stale onboarding checks.
- **Risk:** Compromised, decrypted, or out-of-date laptops retain full corporate cloud access if IdP
  authentication checks user passwords/MFA without verifying live device health.
- **Applicability:** All enterprise SaaS, source code, cloud console, and internal ZTNA access paths.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Audit MDM Compliance Policies verifying explicit enforcement of BitLocker/FileVault/LUKS2,
     minimum OS build, Firewall Active, Defender/EDR healthy & risk threshold, and Secure Boot/SIP.
  2. Audit IdP Conditional Access policies verifying `Require device to be marked as compliant` (with
     zero permanent wildcard bypasses across standard corporate apps) and validate block behavior on a
     non-compliant staging test device.
- **Expected Result:** Live MDM compliance baselines verify encryption, OS build, firewall, EDR, and
  boot integrity, and Conditional Access enforces `Compliant` status at authentication.
- **Evidence:** MDM compliance rule exports, Conditional Access policy list, and staging block test
  sign-in log.
- **Remediation:** Enable required posture checks in MDM compliance policies, close unmanaged-device
  Conditional Access gaps, and enforce compliant-device access rules across corporate SSO apps.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>; Microsoft
  Windows Security Documentation — <https://learn.microsoft.com/en-us/windows/security/>

### END-COMPLIANCE-003 Automated Non-Compliance Grace Periods, User Self-Remediation & Access Quarantine

- **Requirement:** MDM compliance policies must define automated **Actions for Noncompliance** pairing
  immediate user self-remediation notifications (`identifying exact failing checks such as pending OS
  reboot or disabled firewall`) with strict bounded grace periods (`e.g., 24–72 hours` for minor
  updates; `0 hours / immediate block` for disabled EDR, high EDR risk, or unencrypted disk),
  automatically marking devices `Noncompliant` and revoking active SSO/ZTNA access once deadlines lapse.
- **Security Objective:** Give users a fast self-service remediation path without letting unresolved
  security failures linger indefinitely.
- **Risk:** Setting indefinite `30-day` grace periods or passive "Notify Only" compliance rules
  turns device compliance dashboards into advisory metrics with zero enforcement teeth.
- **Applicability:** All MDM-managed corporate workstations and laptops.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM `Actions for Noncompliance` timelines verifying immediate blocking (`0 days`) for
     critical posture failures (`high EDR risk` / `encryption off`) and bounded `<= 3–7 day` grace
     windows (`with clear self-service notification`) for patch/reboot drift.
  2. Verify Continuous Access Evaluation (`CAE`) or short token lifetimes trigger session revocation
     promptly when a device flips from `Compliant` to `Noncompliant`.
- **Expected Result:** Non-compliance triggers clear user remediation messages, finite short grace
  windows, immediate blocks on critical compromises, and active token revocation.
- **Evidence:** MDM `Actions for Noncompliance` timeline exports and non-compliant session-revocation
  test trace.
- **Remediation:** Shorten excessive compliance grace periods, configure actionable user email/Company-
  Portal self-help links, and enable IdP Continuous Access Evaluation (`CAE`) revocation.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>; NIST
  SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### END-COMPLIANCE-004 Anti-Spoofing Binding of Compliance Signals to Hardware Identity

- **Requirement:** Device compliance and Conditional Access integrations should authenticate posture
  assertions using cryptographically signed, hardware-backed device identities (`TPM-bound Primary
  Refresh Token`, `Apple Secure Enclave Device Key`, `mTLS hardware client cert` per `IAM-SSO-005`)
  supplied directly via verified MDM/EDR connectors rather than relying on spoofable HTTP headers,
  `User-Agent` strings, MAC addresses, or self-reported hostnames.
- **Security Objective:** Prevent adversaries possessing stolen session cookies or phishing credentials
  from spoofing a compliant corporate laptop from an unmanaged attacker host.
- **Risk:** Conditional Access rules inspecting browser `User-Agent` strings or unregistered MACs can
  be bypassed trivially from any attacker terminal using a one-line curl flag.
- **Applicability:** Enterprise Zero Trust Conditional Access, ZTNA, and 802.1X NAC architectures.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect Conditional Access and ZTNA posture rules verifying checks consume signed hardware-bound
     IdP device IDs / MDM compliance claims (`not User-Agent or static hostname rules`).
  2. Verify on a non-enrolled Linux/Windows test VM presenting a cloned corporate `User-Agent` and MAC
     address that corporate SSO still denies access cleanly (`Device ID / PRT missing`).
- **Expected Result:** Access gateways bind device posture strictly to hardware-backed TPM/Secure-
  Enclave device identities immune to header or MAC spoofing.
- **Evidence:** Conditional Access/ZTNA posture source configs and spoofed-header negative test logs.
- **Remediation:** Eliminate legacy `User-Agent` or IP/MAC-only allow exceptions in IdP/ZTNA policies
  and bind posture checks strictly to TPM/Secure Enclave attested device certificates/PRTs.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-63B-4
  — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### END-COMPLIANCE-005 Compliance Signal Synchronization Across MDM, EDR & Network Access Engines

- **Requirement:** Endpoint compliance posture must integrate bidirectionally across MDM, EDR risk
  telemetry, identity Conditional Access (`END-COMPLIANCE-002`), and network Policy Enforcement Points
  (`802.1X NAC` `NET-NAC` and `ZTNA` `NET-ZTNA-005`): an active high-severity EDR risk alert must
  automatically drop device compliance state, revoke IdP access, and trigger dynamic RADIUS CoA
  quarantine or host isolation (`END-EDR-005`).
- **Security Objective:** Unify endpoint, identity, and network containment so a compromised workstation
  is evicted simultaneously across cloud apps, VPN, and corporate LAN.
- **Risk:** Siloed tools let a machine isolated by EDR keep active Office 365/VPN refresh tokens or
  remain attached to privileged internal LAN segments (`uncoordinated containment`).
- **Applicability:** Enterprise organizations operating integrated MDM, EDR, IdP, and ZTNA/NAC stacks.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit MDM-to-EDR connector configurations confirming live EDR `Device Risk Level` (`Low/Medium/
     High`) is ingested directly as a mandatory passing rule inside MDM Compliance Policies.
  2. Audit NAC/ZTNA integration confirming MDM/EDR non-compliant signals quarantine endpoint VLAN/
     ZTNA routes dynamically (`NET-ZTNA-005`).
- **Expected Result:** High EDR risk feeds synchronously into MDM non-compliance, IdP token blocks,
  and ZTNA/NAC quarantine enforcement.
- **Evidence:** EDR-to-MDM connector health screenshot, Conditional Access risk-gate config, and NAC/
  ZTNA posture sync policy.
- **Remediation:** Enable Defender/CrowdStrike/SentinelOne MDM Compliance Partner connectors, add
  `Machine Risk Score <= Low` to MDM compliance baselines, and link MDM compliance feeds to NAC/ZTNA.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP 800-53
  Rev. 5, AC-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### END-COMPLIANCE-006 Endpoint Retirement, Wipe Confirmation & Certificate Revocation Lifecycle

- **Requirement:** Upon employee departure, hardware RMA, theft, or lease return, automated/documented
  offboarding workflows must execute MDM device wipe (`or NIST SP 800-88r2 storage Purge/Destroy`
  per `DPB-DISPOSAL-002`/`003`), revoke all machine/user SCEP/802.1X/VPN client certificates
  (`CRY-CERT-005`), delete stale IdP/MDM device objects (`IAM-LIFECYCLE`), and verify clean asset
  retirement completion within SLA.
- **Security Objective:** Prevent returned, recycled, or surplus laptops from retaining valid corporate
  VPN/Wi-Fi machine certificates, escrowed keys, or lingering Entra/AD computer accounts.
- **Risk:** Retired laptops resold with unrevoked SCEP Wi-Fi/VPN certificates or active AD machine
  accounts give unauthorized buyers plug-and-play corporate network access.
- **Applicability:** All corporate workstations and laptops entering retirement, RMA, or reallocation.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit MDM/PKI offboarding logs for a sample of endpoints retired or RMA'd in the past 90 days
     confirming issued machine SCEP/802.1X/VPN certificates appear on the CRL/OCSP revoked list.
  2. Confirm cryptographic wipe/NIST SP 800-88r2 sanitization certificates (`DPB-DISPOSAL-006`) and
     matching Entra ID/AD/MDM object deletions exist for every retired hardware asset.
- **Expected Result:** Decommissioned endpoints undergo verified wipe/sanitization, certificate
  revocation, and IdP/MDM/AD device object cleanup cleanly within SLA.
- **Evidence:** Sample offboarding tickets, CRL/CA certificate revocation logs, wipe confirmations, and
  AD/Entra deletion audit logs.
- **Remediation:** Automate SCEP certificate revocation via MDM `Retire/Wipe` hooks, couple IT asset
  disposal tickets directly to IdP device cleanup, and require sanitization certificates (`DPB-DISPOSAL`).
- **References:** NIST SP 800-88 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>; NIST SP
  800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>; NIST SP 800-53 Rev. 5, IA-4,
  MP-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| END-COMPLIANCE-001 | Mandatory MDM / UEM Enrollment & Hardware-Bound Device Identity | Required | `NOT-TESTED` | | | | |
| END-COMPLIANCE-002 | Real-Time Device Posture Evaluation Tied to Identity Conditional Access | Required | `NOT-TESTED` | | | | |
| END-COMPLIANCE-003 | Automated Non-Compliance Grace Periods, User Self-Remediation & Access Quarantine | Required | `NOT-TESTED` | | | | |
| END-COMPLIANCE-004 | Anti-Spoofing Binding of Compliance Signals to Hardware Identity | Recommended | `NOT-TESTED` | | | | |
| END-COMPLIANCE-005 | Compliance Signal Synchronization Across MDM, EDR & Network Access Engines | Required | `NOT-TESTED` | | | | |
| END-COMPLIANCE-006 | Endpoint Retirement, Wipe Confirmation & Certificate Revocation Lifecycle | Required | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the MDM enrollment scopes, Conditional
Access compliance policies, EDR/NAC connectors, and device retirement workflows actually in scope.

## 7. References

- NIST SP 800-207, *Zero Trust Architecture* (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-124 Rev. 2, *Guidelines for Managing the Security of Mobile Devices in the Enterprise*
  (2023) — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-88 Rev. 2, *Guidelines for Media Sanitization* (2025) —
  <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-63B-4, *Authentication and Authenticator Management* (2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- Microsoft Windows Security Documentation —
  <https://learn.microsoft.com/en-us/windows/security/> — MICROSOFT-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
