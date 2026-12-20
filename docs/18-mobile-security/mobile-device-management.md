# Mobile Device Management Checklist

## Metadata

- **Checklist ID:** MOB-MDM
- **Domain:** 18 · Mobile Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Semiannual
- **Applicable Environments:** Enterprise-managed corporate-owned (COBO/COPE/Supervised) and
  bring-your-own-device (BYOD) Android and iOS/iPadOS mobile fleets using MDM/UEM/MAM platforms
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Enterprise smartphones and tablets carry corporate email, chat, SSO tokens, cloud files, VPN access,
and MFA authenticators beyond the physical office. Managing these devices requires balancing strong
security with employee privacy — separating corporate-owned Supervised/Fully Managed devices from
BYOD Work Profiles and Apple User Enrollment — while linking real-time posture directly to
Conditional Access, managed app configuration, remote wipe SLAs, and mobile threat defense (MTD).

This checklist specifies verifiable enterprise MDM/UEM/MAM controls aligned with NIST SP 800-124
Rev. 2, NIST SP 800-207 (Zero Trust), Apple Platform Security, and Android Enterprise guidance.

## 2. Scope

**In scope**

- Enrollment governance and COBO/COPE vs BYOD profile separation (`MOB-MDM-001`)
- Device passcode, encryption, auto-lock, and OS compliance policies (`MOB-MDM-002`)
- Managed app configuration, store restrictions, and sideloading blocks (`MOB-MDM-003`)
- Per-app VPN, Zero Trust posture, and Conditional Access integration (`MOB-MDM-004`)
- Remote lock, selective corporate wipe, and full erasure SLAs (`MOB-MDM-005`)
- Mobile telemetry, MTD integration, and incident readiness (`MOB-MDM-006`)

**Out of scope**

- Desktop/laptop endpoint management and compliance — see
  [Device Compliance](../17-endpoint-security/device-compliance.md) (`END-COMPLIANCE`) and
  [Laptop Security](../17-endpoint-security/laptop-security.md) (`END-LAPTOP`)
- App-level Android/iOS source hardening — see `MOB-ANDROID` and `MOB-IOS`
- Core enterprise IdP/SSO architecture — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)

## 3. Applicability

- Controls `MOB-MDM-001` through `MOB-MDM-005` apply to all organizations granting mobile devices
  access to corporate email, documents, SSO sessions, or internal networks.
- Control `MOB-MDM-006` applies as a `Recommended` capability for mature SOCs and regulated
  environments running Mobile Threat Defense (MTD) platforms.

## 4. Prerequisites

- **Access required:** Read-only access to the MDM/UEM/MAM console (e.g., Intune, Jamf Pro,
  Workspace ONE, Kandji, Google Endpoint Management), IdP Conditional Access policies, and mobile
  enrollment inventories.
- **Permissions:** Auditor read access to compliance profiles, app-protection policies, wipe logs,
  and MTD alert integrations.
- **Preparation:** Identify ownership tiers (COBO, COPE, BYOD), supported OS versions/SPL floors,
  and approved enterprise mobile applications.
- **Authorisation:** Read-only policy export requires IT/endpoint engineering owner approval.

### Verification safety

- Never initiate remote lock, selective wipe, or full factory-reset commands on live employee
  devices during an audit; test wipe workflows solely on dedicated QA test devices.

## 5. Security Checklist

### MOB-MDM-001 Enrollment Governance, Supervised/COBO vs BYOD Profile Separation

- **Requirement:** Organizations must enroll corporate-owned devices via automated zero-touch
  platforms (**Apple Business Manager / Automated Device Enrollment with Supervision** on iOS;
  **Android Enterprise Zero-Touch / Fully Managed or Dedicated** on Android) preventing MDM removal
  by users, and must enforce cryptographically isolated **BYOD** boundaries (**Android Enterprise
  Work Profile**; **Apple User Enrollment / MAM App Protection**) keeping personal data strictly
  separated from corporate data (`NIST SP 800-124 Rev. 2`).
- **Security Objective:** Maintain strong administrative control over corporate hardware while
  protecting employee personal privacy on BYOD handsets and preventing shadow unmanaged access.
- **Risk:** Unsupervised corporate phones let users remove MDM profiles easily, while intrusive
  full-device BYOD policies reduce adoption and create employee privacy and legal friction.
- **Applicability:** All enterprise mobile fleets supporting corporate-owned and/or BYOD devices.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM enrollment records verifying corporate-owned devices show `Supervised` (iOS) or
     `Device Owner` / `Work Profile on Company-Owned` (Android) status with un-removable profiles.
  2. Verify BYOD enrollment profiles restrict corporate IT access to work container/managed apps
     only and block corporate email/file sync on unenrolled devices.
- **Expected Result:** Corporate devices are strictly supervised/fully managed, BYOD devices use
  isolated work containers or MAM, and unenrolled devices cannot sync corporate resources.
- **Evidence:** MDM enrollment-type breakdown export and BYOD container policy screenshot.
- **Remediation:** Register corporate serials/IMEIs in ABM/Zero-Touch, migrate legacy device-admin
  Android enrollments to Android Enterprise, and deploy Work Profile / User Enrollment for BYOD.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web>;
  Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>

### MOB-MDM-002 Device Passcode, Encryption, Auto-Lock & OS Version Compliance

- **Requirement:** MDM compliance profiles must enforce device lock passcodes (minimum 6-digit
  alphanumeric/complex PIN where risk requires, avoiding simple repeated/sequential codes), idle
  auto-lock (`<= 5 minutes` for high-risk/corporate devices; `<= 2 minutes` preferred where policy
  allows), failed-unlock wipe/backoff limits, hardware-backed device encryption (`FBE`/iOS Data
  Protection), and minimum supported iOS version / Android Security Patch Level (SPL) floors.
- **Security Objective:** Protect lost or stolen phones against offline guessing, physical browsing,
  and known unpatched OS exploits.
- **Risk:** Unprotected passcodes, long lock timeouts, or outdated OS versions expose corporate
  mail, MFA apps, and cached documents to immediate opportunistic compromise.
- **Applicability:** All MDM-managed corporate devices and BYOD Work Profiles.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export active MDM passcode, lock-screen, encryption, and minimum OS/SPL compliance policies
     across both iOS and Android device groups.
  2. Verify fleet compliance dashboard reporting accurately flags non-compliant devices (outdated OS,
     weak passcode, or disabled encryption) and applies defined grace-period escalation.
- **Expected Result:** Passcode, auto-lock, encryption, and OS/SPL policies are enforced uniformly
  across managed fleets with automated non-compliance flagging.
- **Evidence:** MDM compliance policy JSON/export and current fleet compliance ratio report.
- **Remediation:** Tighten passcode/auto-lock templates, enforce hardware encryption verification,
  and enable automated OS update deferrals/deadlines (e.g., Apple DDM Software Updates / Android
  Enterprise system update policies).
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  CIS Controls v8.1 (alignment — Control 4 Secure Configuration) —
  <https://www.cisecurity.org/controls>

### MOB-MDM-003 Managed App Configuration, Store Restrictions & Sideloading Blocks

- **Requirement:** Corporate-owned devices must prohibit untrusted sideloading (`Install Unknown
  Apps` blocked on Android; unmanaged enterprise/ad-hoc app installation restricted on iOS), deploy
  vetted apps via managed stores (`Managed Google Play` / `Apple Business Manager`), push security
  defaults through Managed App Configuration (AppConfig / MAM policies), and enforce corporate
  copy/paste, save-as, backup, and screenshot DLP rules inside managed work containers.
- **Security Objective:** Prevent malware sideloading and stop sensitive corporate files from
  spilling into unmanaged consumer apps or cloud storage.
- **Risk:** Sideloaded APKs and unrestricted save-as/backup actions bypass enterprise DLP controls
  and introduce banking trojans or spyware alongside corporate SSO sessions.
- **Applicability:** All MDM-managed COBO/COPE devices; MAM DLP settings apply to BYOD apps.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect MDM device-restriction profiles confirming untrusted app installs/sideloading are
     blocked on corporate devices and USB debugging / Developer Options are restricted on COBO units.
  2. Review MAM/App Protection policies verifying blocked backup to personal clouds, restricted
     open-in/cut-copy-paste to unmanaged apps, and enforced in-app PIN/biometric gates.
- **Expected Result:** Only approved managed apps run inside corporate containers, sideloading is
  blocked on COBO devices, and DLP boundaries block unmanaged exfiltration.
- **Evidence:** MDM restriction policy export and MAM DLP policy verification checklist.
- **Remediation:** Disable unknown-source installs on corporate Android profiles, restrict
  unmanaged app provisioning on Supervised iOS devices, and deploy standardized MAM DLP policies.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security>; Apple Platform Security Guide —
  <https://support.apple.com/guide/security/welcome/web>

### MOB-MDM-004 Per-App VPN, Zero Trust Posture & Conditional Access Enforcement

- **Requirement:** Access to internal corporate applications, SaaS suites, and email from mobile
  devices must be gated through IdP **Conditional Access / Zero Trust policy** (`NIST SP 800-207`)
  verifying live MDM compliance and device certificate/attestation posture — using **Per-App VPN** or
  ZTNA tunnels rather than full-device split-less routing on BYOD — so jailbroken, rooted, stale,
  or non-compliant devices lose corporate access automatically until remediated.
- **Security Objective:** Ensure compromised or unmanaged mobile devices cannot authenticate to
  corporate data even when the user holds valid SSO credentials.
- **Risk:** Static password-plus-MFA access without device-posture gating lets stolen or infected
  unmanaged phones sync corporate email and SharePoint/Drive content freely.
- **Applicability:** All organizations granting mobile access to enterprise cloud/on-prem apps.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review IdP Conditional Access policies confirming mobile platform rules require compliant/managed
     device posture (or approved MAM policy for BYOD) before issuing access tokens.
  2. Mark a dedicated QA test device non-compliant (e.g., disabled lock or simulated MTD alert) and
     verify corporate app/email access is blocked automatically within policy SLA.
- **Expected Result:** Non-compliant or unenrolled mobile devices are automatically blocked from
  corporate resources, and BYOD tunnels scope strictly to approved work apps.
- **Evidence:** Conditional Access policy export and QA non-compliant block test log.
- **Remediation:** Bind MDM compliance status to IdP Conditional Access, deploy Per-App VPN/ZTNA
  for private mobile apps, and enforce approved client app rules for BYOD email/chat.
- **References:** NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>; NIST SP
  800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>

### MOB-MDM-005 Remote Lock, Selective Corporate Wipe & Full Device Erasure SLAs

- **Requirement:** Organizations must maintain tested, authorized workflows for lost, stolen, or
  offboarded mobile devices supporting immediate **IdP token revocation**, **remote lock**
  (`Activation Lock` / FRP recovery keys escrowed in MDM), **selective corporate wipe** (removing
  work profile / managed apps on BYOD without touching personal photos), and **full factory wipe**
  (on corporate-owned devices), governed by documented response SLAs (`<= 1 hour` for lost/stolen
  alerts) and audit logging.
- **Security Objective:** Terminate corporate data exposure rapidly on lost, stolen, or offboarded
  handsets while preserving employee personal data on BYOD devices and hardware anti-theft locks.
- **Risk:** Delayed offboarding or un-escrowed Activation Lock leaves corporate data exposed on
  missing phones or bricks company-owned hardware when employees depart.
- **Applicability:** All MDM/MAM-managed corporate and BYOD mobile devices.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify MDM stores escrowed iOS Activation Lock bypass codes and Android Factory Reset
     Protection (FRP) admin accounts for corporate-owned devices.
  2. Execute a dry-run remote lock, token revocation, and selective/full wipe on a dedicated QA
     device verifying completion timing, corporate container removal, and SIEM audit log emission.
- **Expected Result:** Lost-device wipe/lock SLAs are documented, bypass/FRP recovery is escrowed,
  and QA wipe drills remove corporate data cleanly with full audit trails.
- **Evidence:** Wipe SLA runbook, Activation Lock/FRP escrow verification, and QA drill log.
- **Remediation:** Automate IdP token revocation alongside MDM wipe tickets, enable MDM escrow of
  Activation Lock bypass codes, and rehearse lost-device response quarterly.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  NIST SP 800-88 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final>

### MOB-MDM-006 Mobile Telemetry, Threat Defense Integration & Incident Readiness

- **Requirement:** Enterprise mobile programs should integrate **Mobile Threat Defense (MTD)**
  signals (malicious apps, phishing SMS/links, rogue Wi-Fi, OS tampering/jailbreak/root, and zero-day
  OS risk) directly into MDM compliance engines and central SIEM/SOC alerting with clear incident
  playbooks, minimizing collection of personal browsing history or private content on BYOD devices.
- **Security Objective:** Provide early detection and automated containment for mobile phishing,
  spyware, and network attacks that traditional desktop EDR does not observe.
- **Risk:** Mobile devices frequently serve as the initial phishing and MFA-interception vector;
  without MTD telemetry, compromised handsets go undetected inside the corporate SOC.
- **Applicability:** Enterprise fleets, executive devices, and regulated organizations (`Recommended`
  defense-in-depth).
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify MDM-to-MTD connector health, risk-tier mapping (e.g., high-risk MTD verdict marks device
     non-compliant for Conditional Access), and alert forwarding to the SIEM.
  2. Review privacy scoping confirming BYOD MTD profiles disclose exactly what metadata is shared
     and exclude private user messages or personal media.
- **Expected Result:** Active MTD alerts feed MDM compliance and SIEM response workflows cleanly
  while honoring BYOD privacy boundaries.
- **Evidence:** MTD connector status screenshot, sample forwarded SIEM alert, and privacy notice.
- **Remediation:** Deploy privacy-respecting MTD connectors linked to MDM/Conditional Access,
  route high-severity mobile alerts to SOC queues, and add mobile containment steps to IR playbooks.
- **References:** NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final>;
  NIST SP 800-61 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| MOB-MDM-001 | Enrollment Governance, Supervised/COBO vs BYOD Profile Separation | Required | `NOT-TESTED` | | | | |
| MOB-MDM-002 | Device Passcode, Encryption, Auto-Lock & OS Version Compliance | Required | `NOT-TESTED` | | | | |
| MOB-MDM-003 | Managed App Configuration, Store Restrictions & Sideloading Blocks | Required | `NOT-TESTED` | | | | |
| MOB-MDM-004 | Per-App VPN, Zero Trust Posture & Conditional Access Enforcement | Required | `NOT-TESTED` | | | | |
| MOB-MDM-005 | Remote Lock, Selective Corporate Wipe & Full Device Erasure SLAs | Required | `NOT-TESTED` | | | | |
| MOB-MDM-006 | Mobile Telemetry, Threat Defense Integration & Incident Readiness | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the MDM/UEM/MAM platforms,
COBO/BYOD populations, Conditional Access rules, and MTD connectors actually in scope.

## 7. References

- NIST SP 800-124 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/124/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-88 — <https://csrc.nist.gov/pubs/sp/800/88/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- CIS Controls v8.1 (alignment) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED
- Apple Platform Security Guide — <https://support.apple.com/guide/security/welcome/web> —
  APPLE-PROPRIETARY
- Android Developers Security and Privacy Documentation —
  <https://developer.android.com/privacy-and-security> — ANDROID-PROPRIETARY

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
