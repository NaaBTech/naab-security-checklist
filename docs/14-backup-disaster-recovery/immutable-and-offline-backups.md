# Immutable and Offline Backups Checklist

## Metadata

- **Checklist ID:** BDR-IMMUTABLE
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Object storage vaults, immutable backup appliances, air-gapped cloud vaults, and offline media facilities
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Even with strong IAM separation and MFA, administrative credentials can be compromised through social engineering, zero-day exploits,
or malicious insiders. If backup storage allows authorized administrators to delete files or reduce retention periods immediately,
adversaries can erase an organization's recovery capability prior to launching ransomware or destructive wipers.

This checklist specifies controls for compliance-mode Write Once Read Many (WORM) retention locks, logically air-gapped vault isolation,
physical offline media vaulting, protection of retention clocks against manipulation, negative deletion testing, and multi-provider
diversity.

## 2. Scope

**In scope**

- Compliance-mode WORM object lock enforcement (`BDR-IMMUTABLE-001`)
- Logically air-gapped vault network isolation (`BDR-IMMUTABLE-002`)
- Physical offline or cold media vaulting (`BDR-IMMUTABLE-003`)
- Clock skew and time-source protection on immutable storage (`BDR-IMMUTABLE-004`)
- Retention-lock negative deletion verification (`BDR-IMMUTABLE-005`)
- Multi-provider and multi-region vault diversity (`BDR-IMMUTABLE-006`)

**Out of scope**

- Backup encryption algorithms and key escrow (see [Backup Encryption](backup-encryption.md)).
- IAM separation, MFA, and dual-authorization workflows (see [Backup Access Control](backup-access-control.md)).
- Clean-room ransomware recovery execution (see [Ransomware Recovery](ransomware-recovery.md)).

## 3. Applicability

This checklist applies to all primary and offsite backup repositories holding critical enterprise, identity, financial, or regulated
datasets. Controls bind wherever resilience against destructive administrative compromise or ransomware is required.

## 4. Prerequisites

- **Access required:** Read-only access to object lock / vault lock policies, storage appliance retention settings, NTP/NTS configs,
  offsite tape/media logs, and replication architectures.
- **Permissions:** Security auditor or read-only storage/cloud reviewer permissions, plus authorization for controlled negative deletion
  testing on designated non-production canary objects.
- **Preparation:** Identify all immutable backup vaults, retention bounds, and designated canary test repositories prior to assessment.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the infrastructure and backup owners, and
  must not extend beyond the agreed scope.

### Verification safety

- Inspecting vault lock configurations, retention policies, replication architectures, and NTP/NTS settings is passive and safe.
- Retention-lock negative deletion tests MUST be performed exclusively on designated non-production canary objects or test vaults with
  short retention windows so production data and capacity quotas are never impacted.

## 5. Security Checklist

### BDR-IMMUTABLE-001 Compliance-Mode WORM Object Lock Enforcement

- **Requirement:** Primary and offsite backup repositories MUST enforce Write Once Read Many (WORM) immutability in strict compliance
  mode (such as S3 Object Lock Compliance or Azure Immutable Blob Storage in locked state), prohibiting deletion or retention
  reduction by any user including root or global administrators until retention expires. Filesystem immutability such as Linux
  `chattr +i` on XFS is a useful supplement but is removable by root and is not a compliance-mode equivalent.
- **Security Objective:** Guarantee stored backup objects cannot be overwritten, encrypted in place, or prematurely purged even under
  full administrative or root account compromise.
- **Risk:** Governance-mode locks or mutable repositories allow an attacker who escalates to root or global admin to unlock and delete
  all backups immediately.
- **Applicability:** All Tier-1 and Tier-2 backup vaults, object storage repositories, and hardened backup appliances.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query object lock and vault lock metadata on cloud and on-premises backup targets:

     ```bash
     aws s3api get-object-lock-configuration --bucket prod-immutable-backups
     aws backup describe-backup-vault --backup-vault-name prod-locked-vault
     ```

  2. Verify that lock mode is set to `COMPLIANCE` (not `GOVERNANCE` or unlocked), default retention periods are populated, and vault
     locks have completed any cooling-off window.
  3. On on-premises hardened repositories, verify immutable file flags (`lsattr`) and confirm SSH/root remote management is disabled.
- **Expected Result:** Every in-scope backup vault enforces finalized Compliance-mode WORM locking with configured retention bounds that
  cannot be overridden by root or administrative accounts.
- **Evidence:** Cloud object-lock/vault-lock JSON outputs, hardened repository attribute listings, and immutability policy configurations.
- **Remediation:** Enable Compliance-mode Object Lock or finalize Vault Lock on all backup repositories and migrate existing backups to
  locked vaults.
- **References:** NIST SP 800-53 Rev. 5, CP-9(8), SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 11.4 — <https://www.cisecurity.org/controls>

### BDR-IMMUTABLE-002 Logically Air-Gapped Vault Network Isolation

- **Requirement:** Organizations MUST replicate critical recovery points into a logically air-gapped vault whose storage network paths
  are unreachable from production hosts and whose synchronization uses pull-based replication or a tightly scoped unidirectional transfer
  gateway.
- **Security Objective:** Prevent network-borne malware or compromised backup orchestrators from reaching or flooding the isolated
  recovery vault directly.
- **Risk:** Push-only replication over persistent management network links allows an attacker who compromises the primary backup server
  to pivot into the secondary vault or exhaust its storage with garbage writes.
- **Applicability:** All Tier-0 and Tier-1 production workloads and critical identity/configuration repositories.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review network topology and firewall rules separating production backup servers from the air-gapped recovery vault.
  2. Verify that the air-gapped vault initiates pull replication or operates behind a time-windowed proxy/data-diode rule that blocks
     inbound administrative connections from production.
  3. Confirm that recovery vault access requires explicit temporary activation or separate out-of-band bastion controls.
- **Expected Result:** The recovery vault cannot be reached directly from production subnets and uses pull-based or gated unidirectional
  synchronization.
- **Evidence:** Network firewall policies, cloud air-gapped vault configurations, and replication direction architecture diagrams.
- **Remediation:** Re-architect offsite replication to use pull-based synchronization from an isolated recovery account or gate vault
  network interfaces behind scheduled, unidirectional transfer windows.
- **References:** NIST SP 800-53 Rev. 5, CP-9(3), SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-03 — <https://www.nist.gov/cyberframework>

### BDR-IMMUTABLE-003 Physical Offline or Cold Media Vaulting

- **Requirement:** Tier-0 assets (including identity directory exports, PKI root backups, and core financial ledgers) MUST maintain
  periodic offline backups on physically disconnected media (such as ejected LTO tapes, disconnected encrypted drives, or physical vault
  media) stored at a secure offsite facility.
- **Security Objective:** Preserve a truly offline recovery copy immune to software bugs, cloud control-plane failures, and network-level
  attacks.
- **Risk:** Purely online or cloud-connected immutability remains exposed to vendor control-plane defects, billing suspension, or
  unforeseen API vulnerabilities.
- **Applicability:** Tier-0 infrastructure, PKI/HSM backups, and regulatory archival datasets requiring physical air-gapping.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the offline media rotation schedule and confirm Tier-0 backups are written to removable media and physically ejected.
  2. Inspect chain-of-custody logs, courier manifests, and offsite vault storage receipts for the past 90 days.
  3. Verify that offline media is encrypted at rest and stored in climate-controlled, access-logged physical security facilities.
- **Expected Result:** Tier-0 offline media backups are created on schedule, encrypted, ejected from drives/libraries, and tracked via
  verifiable offsite chain-of-custody records.
- **Evidence:** Media rotation schedule, offsite vault inventory receipts, and tamper-evident transport manifests.
- **Remediation:** Implement periodic offline tape or encrypted disk export jobs for Tier-0 assets and contract a certified offsite
  media vaulting service with chain-of-custody tracking.
- **References:** NIST SP 800-53 Rev. 5, CP-9(3), MP-4, MP-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-IMMUTABLE-004 Clock Skew and Time-Source Protection on Immutable Storage

- **Requirement:** On-premises immutable backup appliances and hardened repositories MUST enforce tamper-resistant time synchronization
  (such as authenticated NTP/NTS or monotonic hardware clocks) and prohibit administrators from advancing system time to prematurely
  expire retention locks.
- **Security Objective:** Prevent attackers from bypassing time-based WORM retention locks by jumping system clocks forward.
- **Risk:** If an attacker with OS or hypervisor access shifts the storage appliance clock forward by 30 days, time-based retention locks
  evaluate as expired and allow immediate backup deletion.
- **Applicability:** All on-premises immutable storage appliances, hardened Linux backup repositories, and hypervisor-hosted vaults.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect NTP/NTS client configurations on immutable backup appliances and hardened repositories:

     ```bash
     chronyc sources -v
     timedatectl status
     ```

  2. Verify whether the storage platform enforces monotonic retention clocks or blocks manual `date`/`timedatectl` time jumps while
     immutable locks are active.
  3. Review hypervisor host-time synchronization settings to verify VM guest clocks cannot be manipulated from compromised hypervisor
     management tools.
- **Expected Result:** Immutable storage appliances use authenticated, locked time sources and protect retention evaluation against
  manual or hypervisor-driven clock advancement.
- **Evidence:** NTP/NTS configuration exports, appliance clock-protection documentation/settings, and hypervisor time-sync policy logs.
- **Remediation:** Disable hypervisor host-to-guest time sync on immutable VMs, configure authenticated NTP/NTS servers, and enable
  appliance monotonic clock or dual-approval time-change protection.
- **References:** NIST SP 800-53 Rev. 5, AU-8, CP-9(8) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.PT-01 — <https://www.nist.gov/cyberframework>

### BDR-IMMUTABLE-005 Retention-Lock Negative Deletion Verification

- **Requirement:** Organizations MUST verify immutability empirically in non-production or via designated canary objects by attempting
  early deletion, overwrite, and retention-period reduction, confirming the storage plane refuses every unauthorized mutation.
- **Security Objective:** Prove that WORM retention locks actually block deletion rather than assuming policy checkboxes are enforced.
- **Risk:** Misconfigured governance locks, missing legal/object versioning, or unlocked cooling-off states leave organizations believing
  backups are immutable when they can actually be deleted.
- **Applicability:** All immutable cloud backup vaults, S3 Object Lock buckets, and hardened on-premises repositories.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Write a designated non-production canary object or test recovery point into the target immutable repository with a short test
     retention lock (for example, 1 day).
  2. Attempt to delete the canary object, overwrite it, and shorten its `RetainUntilDate` via privileged administrative CLI credentials:

     ```bash
     aws s3api delete-object --bucket canary-immutable-test --key canary.txt --version-id <ver>
     ```

  3. Verify the API or filesystem returns an explicit `AccessDenied` or `OperationNotPermitted` refusal and emits a SIEM audit event.
- **Expected Result:** Every early deletion, overwrite, or retention-reduction attempt against the locked canary object is denied and
  logged.
- **Evidence:** Terminal transcript showing refused deletion/overwrite API errors and corresponding SIEM audit log entries.
- **Remediation:** Correct object lock modes from Governance to Compliance, finalize pending vault locks, and re-run canary negative
  deletion verification.
- **References:** NIST SP 800-53 Rev. 5, CP-9(8), CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-03 — <https://www.nist.gov/cyberframework>

### BDR-IMMUTABLE-006 Multi-Provider and Multi-Region Vault Diversity

- **Requirement:** Mission-critical workloads MUST retain at least one immutable recovery copy in a geographically distant region or
  independent cloud/storage provider separated from the primary infrastructure vendor and billing control plane.
- **Security Objective:** Ensure survival against catastrophic single-provider outages, region-wide failures, or compromised vendor root
  billing accounts.
- **Risk:** Keeping both production and immutable backups inside a single cloud provider organization exposes the business to tenant-wide
  account termination, billing compromise, or correlated provider control-plane incidents.
- **Applicability:** Tier-0 and mission-critical production workloads where single-provider dependency poses unacceptable business risk.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect offsite replication targets for Tier-0 and Tier-1 systems to verify physical region distance and provider or account
     separation.
  2. Confirm secondary immutable vaults operate under independent root/billing credentials and separate legal/account boundaries.
  3. Verify cross-provider or cross-region restore paths have been validated in the past 12 months.
- **Expected Result:** At least one immutable recovery copy resides in a distant region or independent provider with separate billing
  and root control planes.
- **Evidence:** Multi-region/multi-provider topology records, separate billing/root ownership documentation, and cross-region restore logs.
- **Remediation:** Establish an immutable recovery vault in a secondary geographic region or independent storage provider with separate
  billing and root authentication.
- **References:** NIST SP 800-53 Rev. 5, CP-9(3), CP-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-IMMUTABLE-001 | Compliance-Mode WORM Object Lock Enforcement | Required | `NOT-TESTED` | | | | |
| BDR-IMMUTABLE-002 | Logically Air-Gapped Vault Network Isolation | Required | `NOT-TESTED` | | | | |
| BDR-IMMUTABLE-003 | Physical Offline or Cold Media Vaulting | Recommended | `NOT-TESTED` | | | | |
| BDR-IMMUTABLE-004 | Clock Skew and Time-Source Protection on Immutable Storage | Required | `NOT-TESTED` | | | | |
| BDR-IMMUTABLE-005 | Retention-Lock Negative Deletion Verification | Required | `NOT-TESTED` | | | | |
| BDR-IMMUTABLE-006 | Multi-Provider and Multi-Region Vault Diversity | Advanced | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0), AU-8, CA-7, CP-7, CP-9, MP-4, MP-5, SC-7, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
