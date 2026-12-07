# Incident Eradication Checklist

## Metadata

- **Checklist ID:** IR-ERADICATION
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise servers, workstations, cloud infrastructure, CI/CD pipelines, identity systems, and object storage
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident eradication eliminates all adversary artifacts, persistence mechanisms, compromised credentials, and root-cause
vulnerabilities from affected systems before production restoration begins. Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a
CSF 2.0 Community Profile, eradication advances `RS.MI` (incident mitigation) and bridges directly into `RC.RP` (incident recovery
plan execution).

Simply deleting an observed malware binary without patching the initial entry vector, rotating exposed secrets, or rebuilding
tampered hosts almost guarantees rapid re-compromise. This checklist verifies that eradication workflows remediate root causes,
hunt persistence, enforce clean rebuilds, rotate secrets comprehensively, sweep shared storage, and verify eradication completeness.

## 2. Scope

**In scope**

- Root-Cause Vulnerability Remediation Before System Rebuilding (`IR-ERADICATION-001`)
- Persistence Mechanism Hunting and Scheduled Task Removal (`IR-ERADICATION-002`)
- Clean-Image Rebuild Enforcement for Compromised Compute Nodes (`IR-ERADICATION-003`)
- Enterprise Credential, Certificate, and Secret Rotation After Exposure (`IR-ERADICATION-004`)
- Malicious Artifact Sweeping Across Repositories and Object Storage (`IR-ERADICATION-005`)
- Eradication Completeness Sign-Off and Re-Infection Monitoring (`IR-ERADICATION-006`)

**Out of scope**

- Initial network/identity quarantine covered in [Incident Containment](incident-containment.md).
- Forensic imaging prior to rebuild covered in [Digital Forensics](digital-forensics.md) and
  [Evidence Preservation](evidence-preservation.md).
- Staged production restoration and backup validation covered in [Incident Recovery](incident-recovery.md) and
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md).

## 3. Applicability

Controls in this checklist apply whenever an incident confirms unauthorized execution, persistence, credential exposure, or
system tampering:

- `IR-ERADICATION-001`, `IR-ERADICATION-002`, `IR-ERADICATION-003`, and `IR-ERADICATION-004` apply to all compromised compute,
  identity, and application environments.
- `IR-ERADICATION-005` applies to environments utilizing shared object storage, source repositories, CI/CD artifact stores, or network
  file shares.
- `IR-ERADICATION-006` applies to all incidents transitioning from eradication to service recovery.

## 4. Prerequisites

- **Access required:** Read-only access to eradication runbooks, vulnerability remediation tracking, immutable image/golden-AMI
  pipelines, secrets manager rotation logs, AV/YARA sweep reports, and closed incident sign-off records.
- **Permissions:** Incident response auditor, platform engineering read-only, and secrets-management audit viewer privileges.
- **Preparation:** Identify recent incidents involving confirmed host compromise or credential exposure to validate that eradication
  procedures were executed end-to-end.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Lead and platform
  owners.

### Verification safety

- Reviewing eradication checklists, golden-image build provenance, secrets rotation timestamps, and completed incident sign-offs is
  passive and safe.
- Do not delete production artifacts, initiate emergency secret rotations, or rebuild live servers during audit verification; inspect
  rotation capability logs and test procedures in non-production environments instead.

## 5. Security Checklist

### IR-ERADICATION-001 Root-Cause Vulnerability Remediation Before System Rebuilding

- **Requirement:** Eradication procedures MUST require identifying and remediating the initial entry vector (such as an unpatched
  vulnerability, exposed management port, misconfigured IAM trust policy, or leaked credential) before rebuilt or cleaned systems
  are reconnected to production networks.
- **Security Objective:** Prevent adversaries from immediately re-exploiting the exact same weakness as soon as services return online.
- **Risk:** Rebuilding servers from clean images without closing the initial exploitation vector results in rapid re-compromise,
  often within hours of restoration.
- **Applicability:** All incidents involving external exploitation, misconfiguration, or unauthorized access.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect eradication playbooks for a mandatory pre-recovery gate verifying root-cause remediation.
  2. Review vulnerability scan or configuration-check records on closed compromise incidents to confirm the exploited flaw or
     misconfiguration was patched and verified before production cutover.
  3. Confirm change-management tickets link the remediation patch or config fix directly to the incident record.
- **Expected Result:** Playbooks enforce root-cause remediation prior to reconnection, and closed incident records show verified
  closure of the initial attack vector.
- **Evidence:** Eradication playbook gate definition, pre-restore vulnerability scan verification, and linked remediation tickets.
- **Remediation:** Add a mandatory root-cause remediation verification gate to eradication workflows and block recovery authorization
  until the entry vector is confirmed closed.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-02`, `RS.AN-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-ERADICATION-002 Persistence Mechanism Hunting and Scheduled Task Removal

- **Requirement:** Incident eradication MUST systematically inspect affected hosts, directories, and cloud accounts for hidden
  persistence mechanisms — including scheduled tasks/cron jobs, systemd units, WMI subscriptions, unauthorized SSH keys, rogue IAM
  roles/federation trusts, malicious OAuth app consents, and web shells — and document verified removal of each artifact.
- **Security Objective:** Eliminate hidden secondary footholds that attackers establish to survive primary malware removal.
- **Risk:** Overlooking a rogue OAuth application consent, backdoor SSH key, or hidden cloud trust policy allows the adversary to
  regain entry weeks after the visible payload was deleted.
- **Applicability:** All compromised endpoints, servers, identity tenants, and cloud accounts.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review eradication persistence-hunting checklists to confirm coverage across OS persistence (cron, systemd, Run keys, WMI),
     identity persistence (MFA devices, OAuth apps, federation trusts), and cloud persistence (IAM roles, Lambda triggers, VM
     extensions).
  2. Verify automated host/cloud persistence inspection scripts exist and test them on a non-production baseline host:

     ```bash
     ls -la /etc/cron.d /etc/systemd/system ~/.ssh/authorized_keys
     ```

  3. Audit past incident records to verify persistence sweep results were logged before eradication sign-off.
- **Expected Result:** Comprehensive OS, identity, and cloud persistence checks are codified in playbooks and evidenced in completed
  eradication records.
- **Evidence:** Persistence-hunting checklist, automated enumeration script output from staging, and past incident sweep logs.
- **Remediation:** Expand eradication runbooks to cover identity and cloud persistence vectors alongside OS artifacts, and automate
  persistence baseline diffs across endpoints and cloud accounts.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-02`, `RS.AN-06`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, CM-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-ERADICATION-003 Clean-Image Rebuild Enforcement for Compromised Compute Nodes

- **Requirement:** Compute hosts, containers, and virtual machines that experienced confirmed root/SYSTEM-level compromise, kernel
  tampering, or widespread binary modification MUST be rebuilt from verified, trusted golden images or immutable Infrastructure as Code
  (IaC) templates after forensic acquisition rather than cleaned in place.
- **Security Objective:** Guarantee complete removal of rootkits, trojanized system binaries, and undetectable OS-level tampering.
- **Risk:** Attempting in-place cleanup on a root-compromised server frequently leaves behind modified libraries or kernel-level
  implants that evade antivirus detection.
- **Applicability:** All compromised virtual machines, bare-metal servers, containers, and end-user workstations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review eradication policy criteria distinguishing when clean-image rebuild is mandatory (root/SYSTEM access, kernel implant,
     unknown dwell time) versus when targeted cleanup is acceptable.
  2. Verify golden OS images, container base images, and IaC repositories are integrity-verified (signed or checksummed) and stored
     outside the compromised environment.
  3. Inspect recent system-compromise incident records to confirm compromised hosts were decommissioned and rebuilt rather than
     rejoined in place.
- **Expected Result:** Policy mandates clean-image rebuilds for privileged compromises, trusted golden images are verified, and
  historical compromise records reflect full host replacement.
- **Evidence:** Rebuild policy thresholds, signed golden-image/IaC inventory, and decommission/rebuild tickets from past incidents.
- **Remediation:** Establish a mandatory rebuild standard for privileged compromises and maintain automated, cryptographically
  verified golden-image and IaC rebuild pipelines.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-02`, `RC.RP-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 17 — <https://www.cisecurity.org/controls>

### IR-ERADICATION-004 Enterprise Credential, Certificate, and Secret Rotation After Exposure

- **Requirement:** Following any incident with confirmed or suspected credential access, responders MUST rotate all potentially
  exposed secrets — including user passwords, service-account credentials, cloud access keys, API tokens, database passwords,
  TLS/signing private keys, and Active Directory KRBTGT keys (twice when domain compromise is suspected) — and verify old credentials
  are invalidated.
- **Security Objective:** Render harvested credentials, Golden Tickets, and exfiltrated API secrets useless across all environments.
- **Risk:** Failing to rotate downstream database passwords, signing keys, or KRBTGT twice after domain compromise allows attackers
  to re-enter systems cleanly using previously stolen cryptographic material.
- **Applicability:** All incidents involving host memory dumping, secrets-manager access, repository exposure, or directory compromise.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect eradication secret-rotation checklists to verify coverage for user credentials, service accounts, CI/CD secrets, cloud
     keys, TLS/code-signing certificates, and directory KRBTGT double-rotation procedures.
  2. Check secrets-manager platforms for automated rotation capability and audit trails confirming old secret versions are disabled or
     destroyed immediately upon rotation.
  3. Review past credential-exposure incidents to verify rotation completeness and zero post-rotation logins using invalidated keys.
- **Expected Result:** Comprehensive secret and certificate rotation runbooks cover all credential types, old versions are actively
  invalidated, and historical incidents confirm full rotation.
- **Evidence:** Secret rotation checklist, secrets-manager rotation logs, and post-rotation authentication audit queries.
- **Remediation:** Document dependency inventories for all secrets and certificates, enable automated secrets-manager rotation, and
  verify old credential revocation in every credential-exposure incident.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-02`, `PR.AA-05`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IA-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-ERADICATION-005 Malicious Artifact Sweeping Across Repositories and Object Storage

- **Requirement:** Eradication procedures MUST sweep shared file shares, object storage buckets, code repositories, CI/CD caches, and
  artifact registries using updated YARA rules, malware signatures, and file-integrity checks when lateral spreading malware, web
  shells, or supply-chain tampering is detected.
- **Security Objective:** Prevent dormant malicious payloads or tampered packages residing in shared storage from re-infecting clean
  hosts or downstream builds.
- **Risk:** Cleaning compute hosts while leaving malicious installers or trojanized dependencies inside S3 buckets, NAS shares, or
  artifact registries causes re-infection upon normal workflow execution.
- **Applicability:** Environments operating shared storage, NAS/SMB shares, object buckets, source repos, or artifact registries.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify security tooling supports on-demand YARA or malware scanning across shared file systems, object storage, and artifact
     registries.
  2. Inspect CI/CD and storage eradication runbooks for procedures to purge compromised caches, rebuild tampered artifacts, and verify
     package checksums.
  3. Review non-production scan logs showing successful execution of custom YARA rules across a test storage bucket or repository.
- **Expected Result:** Automated YARA/malware sweeping and artifact integrity verification tools are operational across shared
  storage and build repositories.
- **Evidence:** Storage/repository sweep runbook, YARA scan configuration, and staging sweep execution log.
- **Remediation:** Deploy malware and YARA scanning connectors for object storage and artifact registries, and incorporate storage
  and CI/CD cache purging into eradication playbooks.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-02`, `DE.CM-09`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-ERADICATION-006 Eradication Completeness Sign-Off and Re-Infection Monitoring

- **Requirement:** Transitioning from eradication to production recovery MUST require formal sign-off from the Incident Commander
  confirming all identified malware, persistence mechanisms, compromised accounts, and entry vectors have been eliminated, paired
  with deployment of custom detection rules for all observed incident indicators of compromise (IOCs).
- **Security Objective:** Establish formal verification accountability before returning systems to service and ensure immediate
  visibility if any residual foothold attempts to reactivate.
- **Risk:** Prematurely declaring eradication complete without IOC monitoring leaves responders blind if a missed persistence script
  attempts to phone home during recovery.
- **Applicability:** All confirmed cybersecurity incidents entering recovery.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect incident closure/recovery-transition gates for a formal Eradication Sign-Off checklist requiring IC approval.
  2. Verify the checklist confirms custom SIEM/EDR detection rules or IOC watchlists were deployed for newly discovered hashes,
     domains, and attacker commands prior to recovery.
  3. Audit closed confirmed incidents to confirm eradication sign-off and IOC rule deployment were recorded before service cutover.
- **Expected Result:** Eradication transitions require documented IC sign-off and verified deployment of incident-specific IOC
  monitoring rules.
- **Evidence:** Eradication sign-off checklist template, SIEM/EDR IOC watchlist deployment records, and audited incident tickets.
- **Remediation:** Institute a mandatory Eradication Sign-Off gate in the incident workflow requiring IC review of root-cause closure,
  secret rotation, and active IOC watchlist deployment.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-02`, `RC.RP-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-ERADICATION-001 | Root-Cause Vulnerability Remediation Before System Rebuilding | Required | `NOT-TESTED` | | | | |
| IR-ERADICATION-002 | Persistence Mechanism Hunting and Scheduled Task Removal | Required | `NOT-TESTED` | | | | |
| IR-ERADICATION-003 | Clean-Image Rebuild Enforcement for Compromised Compute Nodes | Required | `NOT-TESTED` | | | | |
| IR-ERADICATION-004 | Enterprise Credential, Certificate, and Secret Rotation After Exposure | Required | `NOT-TESTED` | | | | |
| IR-ERADICATION-005 | Malicious Artifact Sweeping Across Repositories and Object Storage | Recommended | `NOT-TESTED` | | | | |
| IR-ERADICATION-006 | Eradication Completeness Sign-Off and Re-Infection Monitoring | Recommended | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
