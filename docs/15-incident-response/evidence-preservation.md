# Evidence Preservation Checklist

## Metadata

- **Checklist ID:** IR-EVIDENCE
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Forensic vaults, WORM object buckets, SIEM archives, physical evidence lockers, and legal-hold workflows
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Evidence preservation protects the integrity, authenticity, confidentiality, and legal admissibility of logs, disk images, memory
captures, and physical media collected during incident response. Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a CSF 2.0
Community Profile alongside NIST SP 800-86, evidence preservation satisfies `RS.AN-07` (preserving incident data and metadata) and
supports `GV.OC-03` (legal and regulatory requirements).

The collection, preservation, retention, and disclosure of evidence may be subject to legal, privacy, discovery, and regulatory
constraints requiring counsel coordination. Without cryptographic hashing, unbroken chain-of-custody logs, immutable off-host
storage, and formal legal-hold enforcement, critical evidence can be overwritten by log rotation, tampered with by adversaries, or
excluded during litigation and regulatory audits.

## 2. Scope

**In scope**

- Cryptographic Hashing and Tamper-Evident Evidence Sealing (`IR-EVIDENCE-001`)
- End-to-End Chain-of-Custody Logging and Custody Transfer Records (`IR-EVIDENCE-002`)
- Immutable Write-Once Evidence Vault and Restricted Access Controls (`IR-EVIDENCE-003`)
- Legal Hold Enforcement and Regulatory Preservation Compliance (`IR-EVIDENCE-004`)
- Segregated Log Preservation Off-Host for Compromised Applications (`IR-EVIDENCE-005`)
- Controlled Evidence Retention Expiry and Sanitized Disposal (`IR-EVIDENCE-006`)

**Out of scope**

- Technical disk, RAM, cloud snapshot, and mobile acquisition methods covered in [Digital Forensics](digital-forensics.md).
- Routine operational log retention architecture covered in [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md).

## 3. Applicability

Controls in this checklist bind across DFIR teams, IT/cloud storage administrators, legal/compliance teams, and application owners:

- `IR-EVIDENCE-001`, `IR-EVIDENCE-002`, `IR-EVIDENCE-003`, `IR-EVIDENCE-004`, and `IR-EVIDENCE-005` apply to all organizations
  collecting or preserving incident artifacts and application logs.
- `IR-EVIDENCE-006` applies to all organizations managing evidence lifecycle expiration and media sanitization.

## 4. Prerequisites

- **Access required:** Read-only access to evidence handling SOPs, chain-of-custody registers, cloud WORM/Object-Lock vault
  configurations, IAM access policies, legal-hold runbooks, and off-host log transmission policies.
- **Permissions:** Security auditor and read-only storage/IAM administrator permissions.
- **Preparation:** Identify active digital and physical evidence storage locations, legal-hold tooling, and key incident artifact
  repositories in scope.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Lead and Legal
  Compliance Officer; do not inspect restricted raw evidence payloads containing sensitive personal or privileged data.

### Verification safety

- Auditing storage lock policies, IAM permissions, chain-of-custody templates, and hash-verification logs is passive and safe.
- Never alter retention lock timers, overwrite evidence buckets, or inspect sensitive unredacted case files unrelated to control
  verification; verify bucket lock and access controls via read-only metadata queries.

## 5. Security Checklist

### IR-EVIDENCE-001 Cryptographic Hashing and Tamper-Evident Evidence Sealing

- **Requirement:** Every digital evidence artifact (disk images, memory dumps, exported log bundles, and triage packages) MUST be
  hashed using a collision-resistant cryptographic algorithm (SHA-256 or SHA-512) immediately upon acquisition, with hash manifests
  stored separately from the artifact and re-verified before examination or transfer. Physical media MUST be sealed in
  tamper-evident packaging.
- **Security Objective:** Provide mathematical and physical proof that acquired evidence has not been modified or corrupted after
  collection.
- **Risk:** Unhashed artifacts or missing manifest checks allow undetected file corruption or tampering claims that undermine
  incident findings and legal proceedings.
- **Applicability:** All digital and physical forensic evidence acquired during incident response.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review evidence handling SOPs to confirm SHA-256 or stronger hashing is mandatory at acquisition time and legacy MD5/SHA-1 is
     never used as the sole integrity proof.
  2. Verify hash manifests are stored independently (for example, signed ticket attachments or separate append-only log store) from the
     raw evidence files.
  3. Test or review recent evidence intake records confirming hash re-verification before forensic analysis and tamper-evident bag
     sealing for physical media.
- **Expected Result:** SHA-256+ hashing at acquisition, independent manifest storage, pre-analysis hash re-verification, and physical
  tamper-evident seals are enforced.
- **Evidence:** Evidence handling SOP, sample redacted hash manifest, independent manifest storage record, and physical seal log.
- **Remediation:** Update acquisition scripts to emit SHA-256 manifests automatically, store manifests separately in the case record,
  and stock tamper-evident bags for physical media.
- **References:** NIST SP 800-86, Section 3 — <https://csrc.nist.gov/pubs/sp/800/86/final>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5, IR-4, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-EVIDENCE-002 End-to-End Chain-of-Custody Logging and Custody Transfer Records

- **Requirement:** Organizations MUST maintain a continuous chain-of-custody record for all physical and digital incident evidence
  from initial acquisition through storage, internal transfers, external counsel/DFIR handoff, and final disposal, capturing unique
  evidence ID, collector identity, UTC timestamp, source system, purpose, and dual-party transfer signatures.
- **Security Objective:** Establish verifiable accountability for every person and system that possessed or accessed incident
  evidence.
- **Risk:** Unlogged custody gaps or informal file sharing over chat/email can render evidence inadmissible in legal, insurance, or
  regulatory proceedings and expose sensitive breach data.
- **Applicability:** All formal cybersecurity investigations and retained incident artifacts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the chain-of-custody form or case-management module for required fields (unique asset/evidence ID, UTC acquisition time,
     collector, hash, storage location, transfer signatures, and access reason).
  2. Audit at least two closed investigations involving external DFIR or legal handoff to confirm unbroken custody logs without
     unexplained gaps.
  3. Confirm evidence handling policy prohibits transmitting raw evidence artifacts via unencrypted email, public file shares, or
     standard team chat channels.
- **Expected Result:** Complete chain-of-custody forms track every acquisition and transfer with UTC timestamps and verified dual
  sign-offs, and informal transfer channels are prohibited.
- **Evidence:** Chain-of-custody template, case-management audit trail, and audited redacted custody logs from closed cases.
- **Remediation:** Standardize digital and physical chain-of-custody forms inside the incident case system and enforce secure portal
  transfers for external counsel or DFIR partners.
- **References:** NIST SP 800-86, Section 3 — <https://csrc.nist.gov/pubs/sp/800/86/final>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5, IR-4, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-EVIDENCE-003 Immutable Write-Once Evidence Vault and Restricted Access Controls

- **Requirement:** Digital evidence MUST be stored in a dedicated, encrypted evidence repository configured with Write-Once-Read-Many
  (WORM) immutability controls (such as S3 Object Lock in Compliance mode or Azure immutable storage) and strict least-privilege
  access separating evidence collectors from administrators capable of altering retention policies.
- **Security Objective:** Protect preserved forensic artifacts against ransomware encryption, insider tampering, accidental deletion,
  and unauthorized disclosure.
- **Risk:** Storing evidence on general-purpose network shares or inside the compromised production cloud account exposes forensic
  files to adversary deletion or unauthorized staff access.
- **Applicability:** All cloud and on-premises forensic evidence vaults.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the evidence vault configuration to confirm encryption at rest with dedicated KMS keys and active WORM/Object Lock
     immutability:

     ```bash
     aws s3api get-object-lock-configuration --bucket <evidence-vault-bucket>
     ```

  2. Review IAM and ACL policies on the evidence vault to verify write/upload roles cannot delete or overwrite existing objects,
     and general IT/cloud admins lack read access to stored case evidence.
  3. Verify all read, download, and policy-view events on the evidence vault generate immutable audit logs forwarded to a separate
     monitoring store.
- **Expected Result:** Evidence vaults enforce WORM immutability, KMS encryption, strict least-privilege separation from production
  administrators, and full access audit logging.
- **Evidence:** Object Lock/WORM configuration output, evidence vault IAM policy export, and vault access audit log configuration.
- **Remediation:** Migrate evidence storage to a segregated security account with WORM/Object Lock enabled, restrict read/list access
  strictly to authorized DFIR personnel, and enable data-plane access logging.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-07`, `PR.DS-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, AU-9, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-EVIDENCE-004 Legal Hold Enforcement and Regulatory Preservation Compliance

- **Requirement:** Incident response and evidence preservation workflows MUST provide a formal legal-hold mechanism triggered in
  coordination with Legal Counsel that suspends automated log rotation, mailbox/chat auto-deletion, cloud snapshot pruning, and device
  re-imaging for in-scope custodians and systems. Collection, preservation, and disclosure MUST respect applicable legal and
  regulatory constraints.
- **Security Objective:** Prevent routine automated data-lifecycle purges from destroying relevant artifacts while ensuring evidence
  handling complies with jurisdictional and privacy rules.
- **Risk:** Automatic 7-day or 30-day log pruning and device re-imaging erase critical evidence during ongoing investigations,
  creating spoliation exposure and regulatory non-compliance.
- **Applicability:** All enterprise email/chat suites, SIEM archives, cloud snapshots, and endpoint fleets subject to incidents.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect legal-hold SOPs to confirm clear escalation triggers between Incident Command and Legal Counsel to initiate holds
     rapidly when litigation, regulatory inquiry, or serious breach is plausible.
  2. Verify technical procedures exist to freeze auto-deletion across SIEM indices, M365/Google Workspace mailboxes and chat, cloud
     snapshots, and endpoint MDM wipe/re-image queues.
  3. Confirm evidence handling policy documents legal/privacy consultation steps prior to cross-border transfer or external
     disclosure of preserved evidence.
- **Expected Result:** Rapid legal-hold triggers and verified technical hold procedures prevent automated data purges and document
  legal constraints on transfer and disclosure.
- **Evidence:** Legal-hold activation SOP, technical hold execution checklists per platform, and redacted legal-hold test record.
- **Remediation:** Establish an accelerated Legal Counsel hold-activation workflow and pre-validate retention-freeze commands across
  SIEM, collaboration suites, and cloud snapshot lifecycle policies.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.OC-03`, `RS.AN-07`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, AU-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-EVIDENCE-005 Segregated Log Preservation Off-Host for Compromised Applications

- **Requirement:** Security and diagnostic logs generated by applications and infrastructure MUST be transmitted securely in near
  real time to a logically separate, access-restricted log management system outside the application's trust boundary so a host or
  application breach cannot compromise historical log evidence.
- **Security Objective:** Preserve untampered application and host audit trails even when an attacker achieves administrative control
  over the source system.
- **Risk:** Local-only logs or shared credentials allowing compromised servers to delete central SIEM buckets permit attackers to
  erase every trace of initial access and lateral movement.
- **Applicability:** All production applications, APIs, servers, and cloud accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect log shipping architecture and agent credentials to verify applications transmit logs over authenticated encrypted
     channels (TLS) to a logically separate collector/SIEM account.
  2. Verify source application host identities have write-only/append permissions and cannot query, modify, or delete historical logs
     stored in the central repository.
  3. Confirm SIEM ingestion and application logging inventories cover all critical application tiers without unshipped local-only
     security logs.
- **Expected Result:** Application and system logs stream over encrypted channels to a segregated repository where source hosts have
  append-only permissions and zero delete/modify rights.
- **Evidence:** Log shipping architecture diagram, collector IAM permissions showing append-only access, and ASVS log-protection
  verification records.
- **Remediation:** Configure remote TLS log forwarding to a segregated security account and remove log-deletion or index-modification
  permissions from source workload roles.
- **References:** OWASP ASVS v5.0.0-V16.4.2, v5.0.0-V16.4.3 — <https://asvs.owasp.org/>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`PR.DS-01`, `RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-EVIDENCE-006 Controlled Evidence Retention Expiry and Sanitized Disposal

- **Requirement:** Preserved incident evidence MUST follow defined retention schedules synchronized with legal-hold clearance, and
  upon authorized retention expiry MUST undergo verified cryptographic erasure or media sanitization with disposal events recorded in
  the chain-of-custody log.
- **Security Objective:** Minimize long-term privacy and breach exposure from unnecessarily retained forensic copies once legal and
  investigative needs conclude.
- **Risk:** Indefinitely retaining raw forensic disk images containing employee or customer personal data creates massive liability
  if the evidence store is later breached or violates data-minimization rules.
- **Applicability:** All digital evidence vaults and physical forensic media inventories.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the evidence retention policy for defined default retention windows by incident severity and explicit prerequisite that
     active legal holds must be cleared in writing before expiry disposal.
  2. Verify disposal procedures mandate cryptographic key destruction or secure physical media sanitization for expired artifacts.
  3. Review past disposal records to verify Legal and IR Lead sign-offs and final chain-of-custody closure entries.
- **Expected Result:** Defined retention windows, mandatory legal-hold clearance checks, sanitized disposal methods, and logged
  custody closures are enforced.
- **Evidence:** Evidence retention schedule, legal-hold release form template, and sample redacted certificate of destruction.
- **Remediation:** Define severity-based evidence retention windows, require written legal-hold release prior to purge, and document
  sanitized disposal entries in the chain-of-custody log.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.OC-03`, `PR.DS-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, MP-6, AU-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-EVIDENCE-001 | Cryptographic Hashing and Tamper-Evident Evidence Sealing | Required | `NOT-TESTED` | | | | |
| IR-EVIDENCE-002 | End-to-End Chain-of-Custody Logging and Custody Transfer Records | Required | `NOT-TESTED` | | | | |
| IR-EVIDENCE-003 | Immutable Write-Once Evidence Vault and Restricted Access Controls | Required | `NOT-TESTED` | | | | |
| IR-EVIDENCE-004 | Legal Hold Enforcement and Regulatory Preservation Compliance | Required | `NOT-TESTED` | | | | |
| IR-EVIDENCE-005 | Segregated Log Preservation Off-Host for Compromised Applications | Required | `NOT-TESTED` | | | | |
| IR-EVIDENCE-006 | Controlled Evidence Retention Expiry and Sanitized Disposal | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-86 Guide to Integrating Forensic Techniques into Incident Response (2006) —
  <https://csrc.nist.gov/pubs/sp/800/86/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
