# Ransomware Recovery Checklist

## Metadata

- **Checklist ID:** BDR-RANSOMWARE
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise identity infrastructure, clean-room recovery zones, immutable vaults, endpoints, and workloads
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Recovering from a ransomware attack differs fundamentally from recovering from a hardware failure or natural disaster. During ransomware
intrusions, the adversary typically held administrative access prior to encryption, may have implanted persistence backdoors across systems
and backups, and actively targets primary identity directories and backup consoles. Restoring unvetted snapshots directly back onto a
live network risks re-encryption, credential theft, and preservation destruction.

This checklist specifies controls for the adversarial recovery path: Tier-0 identity clean-room recovery, quarantined staging and
eradication, forensic selection of pre-compromise clean snapshots, full credential resets and persistence purging before reconnection,
rebuilding ephemeral workloads from signed code, and ransomware-specific simulation exercises.

## 2. Scope

**In scope**

- Tier-0 identity and directory forest clean-room recovery (`BDR-RANSOMWARE-001`)
- Quarantined clean-room staging and malware eradication (`BDR-RANSOMWARE-002`)
- Clean point-in-time snapshot identification and verification (`BDR-RANSOMWARE-003`)
- Credential reset and persistence purge before reconnection (`BDR-RANSOMWARE-004`)
- Rebuild-from-code preference for ephemeral infrastructure (`BDR-RANSOMWARE-005`)
- Tabletop and technical ransomware recovery simulation (`BDR-RANSOMWARE-006`)

**Out of scope**

- WORM immutability and offline vault architecture (see [Immutable and Offline Backups](immutable-and-offline-backups.md)).
- Out-of-band malware scanning of backups during steady state (see [Backup Integrity Verification](backup-integrity-verification.md)).
- Incident triage, containment, and forensic investigation procedures (see [15 · Incident Response](../15-incident-response/index.md)).

## 3. Applicability

This checklist applies to all organizations operating enterprise identity directories, production servers, endpoints, and cloud workloads
subject to ransomware or destructive wiper threats.

## 4. Prerequisites

- **Access required:** Read-only access to ransomware recovery playbooks, Active Directory/IdP forest recovery plans, clean-room
  network architecture, forensic snapshot-selection procedures, and past exercise reports.
- **Permissions:** Security auditor or incident readiness reviewer permissions; verification procedures are read-only by default.
- **Preparation:** Obtain the Tier-0 dependency recovery runbook, clean-room isolation topology, and recent ransomware tabletop or
  technical drill reports.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the CISO, infrastructure owners, and
  incident response leads, and must not extend beyond the agreed scope.

### Verification safety

- All verification procedures in this checklist are read-only by default (inspecting runbooks, clean-room network segmentation, IaC rebuild
  pipelines, and exercise reports).
- Live ransomware recovery drills MUST occur solely inside an air-gapped or non-routable clean-room sandbox using synthetic or
  non-production datasets, never against live production identity forests.

## 5. Security Checklist

### BDR-RANSOMWARE-001 Tier-Zero Identity and Directory Forest Clean-Room Recovery

- **Requirement:** Organizations MUST maintain a tested, isolated clean-room recovery procedure and immutable offline backups for Tier-0
  identity infrastructure—including Active Directory forests, enterprise IdP configurations, internal PKI CAs, and authoritative DNS—prior
  to restoring any downstream workload.
- **Security Objective:** Re-establish a trustworthy authentication and name-resolution root before bringing applications online.
- **Risk:** Restoring application servers against a compromised Active Directory or poisoned PKI allows attackers holding forged Golden
  Tickets or rogue certificates to re-compromise restored systems immediately.
- **Applicability:** All environments utilizing Active Directory, enterprise SSO/IdPs, internal PKI, or internal DNS.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect the Tier-0 identity recovery runbook covering Active Directory forest recovery, IdP configuration restoration, and DNS/PKI
     restoration order.
  2. Verify immutable or offline backups exist for system state, AD snapshots, CA private keys/databases, and IdP configuration-as-code
     exports.
  3. Review the last clean-room forest recovery exercise report confirming domain controllers can be restored into an isolated enclave
     with non-authoritative sysvol/replication safeguards.
- **Expected Result:** Current, tested clean-room recovery runbooks and immutable backups exist for all Tier-0 identity, PKI, and DNS
  services.
- **Evidence:** Tier-0 forest recovery playbook, immutable backup inventory for AD/IdP/PKI, and clean-room AD recovery test report.
- **Remediation:** Document and rehearse an isolated AD/IdP/PKI forest recovery runbook using immutable backups and execute it annually
  inside a clean-room sandbox.
- **References:** NIST SP 800-53 Rev. 5, CP-10, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-RANSOMWARE-002 Quarantined Clean-Room Staging and Malware Eradication

- **Requirement:** Backups recovered during a cyber incident MUST be staged first into a dedicated, firewall-isolated clean-room network
  equipped with EDR, YARA/AV scanners, and forensic tooling for malware detection and eradication before any restored host connects to
  production networks.
- **Security Objective:** Prevent latent ransomware payloads, Cobalt Strike beacons, or webshells embedded in snapshots from spreading
  into clean recovery networks.
- **Risk:** Restoring pre-encryption backups straight onto production subnets frequently re-launches adversary remote-access tools that
  were already present days or weeks before encryption began.
- **Applicability:** All persistent VMs, file servers, and stateful systems restored following ransomware or destructive cyber incidents.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect clean-room staging zone architecture diagrams, firewall isolation policies, and cloud security group templates.
  2. Verify the clean-room blocks all lateral and outbound production connectivity while permitting security tooling telemetry to a clean
     SOC collector.
  3. Review eradication sign-off checklists requiring clean EDR/YARA scans and forensic review prior to promotion out of quarantine.
- **Expected Result:** An isolated clean-room staging architecture and mandatory malware-clearance gate exist before restored workloads
  can enter production zones.
- **Evidence:** Clean-room network architecture and firewall rules, quarantine clearance checklist, and staging drill execution logs.
- **Remediation:** Provision an isolated clean-room VPC/VLAN template with pre-deployed forensic/EDR inspection tooling and mandate
  quarantine sign-off in incident recovery playbooks.
- **References:** NIST SP 800-53 Rev. 5, CP-10, IR-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-02, RC.RP-04 — <https://www.nist.gov/cyberframework>

### BDR-RANSOMWARE-003 Clean Point-in-Time Snapshot Identification and Verification

- **Requirement:** Incident recovery playbooks MUST define a structured forensic workflow combining SIEM intrusion timelines, EDR
  dwell-time evidence, and backup anomaly scans to identify the latest uncompromised recovery point without guessing or overwriting
  forensic evidence.
- **Security Objective:** Select recovery points that predate initial adversary persistence or contain verified clean data payloads while
  preserving forensic artifacts for investigation.
- **Risk:** Selecting the most recent pre-encryption snapshot blindly often restores active attacker backdoors, while jumping arbitrarily
  far back causes unnecessary multi-week data loss.
- **Applicability:** All incident response and backup recovery operations handling cyber intrusions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the incident recovery playbook for explicit procedures mapping adversary dwell-time timestamps against backup snapshot
     catalogs.
  2. Verify that clean-point validation steps cross-check snapshot integrity, malware scan results, and absence of newly created accounts
     or scheduled tasks inside the candidate snapshot.
  3. Confirm procedures require preserving compromised production snapshots under legal/forensic hold rather than overwriting them during
     recovery.
- **Expected Result:** Documented forensic snapshot-selection criteria correlate dwell-time timelines with backup scans and preserve
  compromised evidence.
- **Evidence:** Clean-point selection SOP, forensic evidence preservation checklist, and tabletop walkthrough decision logs.
- **Remediation:** Codify a joint SOC-and-backup clean-snapshot identification workflow and ensure recovery procedures preserve
  compromised environments for forensic analysis.
- **References:** NIST SP 800-53 Rev. 5, IR-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-02 — <https://www.nist.gov/cyberframework>

### BDR-RANSOMWARE-004 Credential Reset and Persistence Purge Before Reconnection

- **Requirement:** Prior to reconnecting any restored identity forest or workload to production networks, operators MUST rotate all
  privileged and service credentials, reset Active Directory `krbtgt` twice, revoke active OAuth/API tokens, and strip unauthorized
  scheduled tasks, startup scripts, and SSH keys inside the clean-room environment.
- **Security Objective:** Neutralize stolen credentials and hidden persistence mechanisms carried over from the pre-encryption backup
  snapshot.
- **Risk:** Adversaries who exfiltrated password hashes, `krbtgt` keys, or cloud API tokens prior to encryption immediately regain access
  to restored systems if credentials are not rotated inside quarantine.
- **Applicability:** All restored identity directories, servers, cloud accounts, and application service credentials after intrusion.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the post-restore hardening and credential-reset checklist within the ransomware recovery playbook.
  2. Verify explicit steps mandate double `krbtgt` rotation, service account and API key regeneration, certificate/token revocation, and
     persistence inspection (scheduled tasks, `systemd` units, authorized SSH keys, IAM keys).
  3. Confirm network firewall cutover gates require verified completion of credential reset and persistence purge before enabling ingress.
- **Expected Result:** Mandatory credential rotation, double `krbtgt` reset, token revocation, and persistence-purge gates are enforced
  before clean-room promotion.
- **Evidence:** Ransomware recovery credential-reset runbook, persistence audit script/checklist, and promotion gate sign-off template.
- **Remediation:** Embed automated persistence scanning and mandatory credential/token rotation checklists as hard preconditions in the
  clean-room promotion gate.
- **References:** NIST SP 800-53 Rev. 5, CP-10, IR-4, IA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-04 — <https://www.nist.gov/cyberframework>

### BDR-RANSOMWARE-005 Rebuild-from-Code Preference for Ephemeral Infrastructure

- **Requirement:** Operating system layers, container images, Kubernetes nodes, and stateless application tiers MUST be rebuilt cleanly
  from signed golden images and version-controlled Infrastructure as Code (IaC) during ransomware recovery, restoring only validated
  persistent data payloads rather than OS-level disk snapshots.
- **Security Objective:** Eliminate OS-level rootkits, modified system binaries, and host persistence by replacing compute layers from
  trusted immutable build pipelines.
- **Risk:** Restoring full VM OS disk images after a prolonged intrusion drags unknown host-level tampering and vulnerable unpatched
  software forward into the recovered environment.
- **Applicability:** Cloud infrastructure, Kubernetes clusters, containerized workloads, and automated server fleets.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect recovery runbooks and IaC repositories to confirm compute and OS layers can be provisioned cleanly from verified code and
     signed base images independently of VM OS backups.
  2. Verify clean separation between immutable stateless deployment artifacts and persistent data-only backups (databases, object stores):

     ```bash
     git log -n 5 --show-signature -- terraform/
     ```

  3. Review exercise records demonstrating clean-slate compute rebuild combined with sanitized persistent data attachment.
- **Expected Result:** Compute and orchestration tiers rebuild cleanly from signed IaC and golden images, limiting backup restoration to
  verified persistent data.
- **Evidence:** Signed IaC/golden-image build pipelines, clean-rebuild runbooks, and exercise logs showing data-only attachment.
- **Remediation:** Decouple persistent data backups from OS/application binaries and establish automated IaC rebuild pipelines from signed
  repositories and golden images.
- **References:** NIST SP 800-53 Rev. 5, CP-10, CM-2, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-05 — <https://www.nist.gov/cyberframework>

### BDR-RANSOMWARE-006 Tabletop and Technical Ransomware Recovery Simulation

- **Requirement:** Organizations MUST conduct at least annual ransomware-specific recovery simulations involving IT, security operations,
  legal, and executive leadership—specifically testing scenarios where primary domain admins and mutable backups are compromised.
- **Security Objective:** Validate coordination, decision velocity, clean-room tooling, and break-glass recovery capabilities under
  adversarial ransomware conditions before an actual attack strikes.
- **Risk:** Standard hardware-failover DR drills assume healthy production identity and intact mutable snapshots, leaving teams unprepared
  when both are simultaneously hostile or destroyed.
- **Applicability:** Executive crisis teams, SOC/IR, identity administrators, backup engineers, and legal/communications leads.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review incident and continuity exercise records over the past 12 months for a dedicated ransomware recovery scenario.
  2. Verify the scenario tested hostile identity compromise, primary backup tampering attempts, immutable/offline retrieval, clean-room
     eradication, and executive extortion/disclosure decisions.
  3. Confirm an after-action report tracked technical and process findings to remediation owners.
- **Expected Result:** At least one formal ransomware-specific recovery exercise occurred in the past 12 months with cross-functional
  participation and tracked improvements.
- **Evidence:** Ransomware simulation scenario brief, exercise attendance and timeline logs, and after-action remediation tracker.
- **Remediation:** Schedule an annual cross-functional ransomware tabletop and technical clean-room exercise modeling compromised admin
  credentials and immutable backup retrieval.
- **References:** NIST SP 800-53 Rev. 5, CP-4, IR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, ID.IM-02, RC.RP-01 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-RANSOMWARE-001 | Tier-Zero Identity and Directory Forest Clean-Room Recovery | Required | `NOT-TESTED` | | | | |
| BDR-RANSOMWARE-002 | Quarantined Clean-Room Staging and Malware Eradication | Required | `NOT-TESTED` | | | | |
| BDR-RANSOMWARE-003 | Clean Point-in-Time Snapshot Identification and Verification | Required | `NOT-TESTED` | | | | |
| BDR-RANSOMWARE-004 | Credential Reset and Persistence Purge Before Reconnection | Required | `NOT-TESTED` | | | | |
| BDR-RANSOMWARE-005 | Rebuild-from-Code Preference for Ephemeral Infrastructure | Recommended | `NOT-TESTED` | | | | |
| BDR-RANSOMWARE-006 | Tabletop and Technical Ransomware Recovery Simulation | Required | `NOT-TESTED` | | | | |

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

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Security and Privacy Controls (5.2.0), CM-2, CP-4, CP-9, CP-10, IA-5, IR-3, IR-4, SC-7, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
