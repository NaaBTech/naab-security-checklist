# Digital Forensics Checklist

## Metadata

- **Checklist ID:** IR-FORENSICS
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Endpoints, servers, cloud virtual machines, containers, mobile devices, and forensic workstations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Digital forensics provides the repeatable technical capability to acquire volatile memory, disk images, cloud snapshots,
container layers, and mobile device artifacts in a forensically sound manner during security investigations. Aligned with NIST SP
800-61 Rev. 3 (April 2025) as a CSF 2.0 Community Profile alongside NIST SP 800-86 and NIST SP 800-101 Rev. 1, forensic
operations support `RS.AN-06` and `RS.AN-07` (performing investigative actions and preserving artifact integrity).

Forensic readiness must be verified in controlled exercises before an incident occurs, rather than assumed on the night of a
breach. Note that the collection, examination, and disclosure of forensic artifacts may be subject to applicable legal,
employment, privacy, and regulatory constraints requiring legal counsel guidance. This checklist verifies pre-staged forensic
tooling, volatile acquisition order, write-blocked disk imaging, cloud/container snapshot procedures, mobile acquisition standards,
and timeline reconstruction discipline.

## 2. Scope

**In scope**

- Verified Forensic Acquisition Tooling and Pre-Incident Readiness (`IR-FORENSICS-001`)
- Live Memory Capture and Volatile Artifact Collection Order (`IR-FORENSICS-002`)
- Write-Blocked Disk Imaging and Bitstream Verification (`IR-FORENSICS-003`)
- Cloud, Container, and Ephemeral Workload Forensic Snapshot Capture (`IR-FORENSICS-004`)
- Mobile Device Forensic Extraction and Isolation Standards (`IR-FORENSICS-005`)
- Forensic Timeline Reconstruction and Cross-Artifact Correlation (`IR-FORENSICS-006`)

**Out of scope**

- Cryptographic hashing, chain-of-custody forms, immutable storage vaults, and legal hold governance covered in
  [Evidence Preservation](evidence-preservation.md).
- Pre-containment trade-off decisions covered in [Incident Triage](incident-triage.md).

## 3. Applicability

Controls in this checklist apply across DFIR personnel, internal SOC/CSIRT engineers, and cloud/endpoint platform owners:

- `IR-FORENSICS-001`, `IR-FORENSICS-002`, and `IR-FORENSICS-003` apply to all organizations performing or authorizing host-level
  incident investigations.
- `IR-FORENSICS-004` applies to all organizations operating cloud IaaS/PaaS workloads, Kubernetes clusters, or serverless/ephemeral
  containers.
- `IR-FORENSICS-005` applies where corporate-managed or BYOD mobile devices fall within incident investigation scope.
- `IR-FORENSICS-006` applies to advanced investigations requiring super-timeline correlation across disparate artifact sources.

## 4. Prerequisites

- **Access required:** Read-only access to DFIR runbooks, forensic workstation builds, EDR live-response/memory-acquisition
  policies, cloud forensic staging account configurations, MDM forensic guidelines, and past forensic readiness drill reports.
- **Permissions:** DFIR Lead or security auditor read access to tooling configurations and forensic exercise logs.
- **Preparation:** Inventory supported OS families (Windows, Linux, macOS), cloud platforms, container runtimes, and mobile MDM
  deployments covered by the forensic capability.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Lead and Legal
  Counsel where employee-device or privacy boundaries apply.

### Verification safety

- Reviewing forensic runbooks, hardware write-blocker inventories, cloud snapshot permissions, and past drill results is passive.
- Never run live memory dumps or disk acquisition tests against production databases or latency-sensitive production servers during
  an audit; validate acquisition tools and scripts strictly on dedicated non-production test hosts inside an approved exercise.

## 5. Security Checklist

### IR-FORENSICS-001 Verified Forensic Acquisition Tooling and Pre-Incident Readiness

- **Requirement:** Organizations MUST maintain pre-validated, license-verified forensic acquisition toolkits (memory dumpers, live
  triage collectors, write-blockers, and disk imaging tools) tested across all supported operating systems in a controlled readiness
  exercise at least annually, with legal-review checkpoints confirming collection authority before deployment.
- **Security Objective:** Ensure forensic collection tools work reliably on current OS kernels and cloud environments before an
  actual incident forces untested troubleshooting.
- **Risk:** Untested memory or disk tools frequently crash modern kernels, fail on FileVault/BitLocker volumes, or lack cloud
  snapshot permissions when needed during a live breach.
- **Applicability:** All internal CSIRT/DFIR teams and organizations contracting external DFIR retainers.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory forensic acquisition tools and confirm version compatibility against all active production OS versions (for example,
     current Linux kernel versions, Windows Server, macOS).
  2. Verify forensic runbooks include a legal/privacy authorization checkpoint before collecting employee workstations or personal
     communications.
  3. Inspect records of controlled forensic readiness exercises performed within the past 12 months demonstrating successful
     end-to-end acquisition on non-production test systems.
- **Expected Result:** Validated acquisition tools cover every supported OS/platform, legal authorization gates are documented, and
  readiness drills succeeded within the past 12 months.
- **Evidence:** Forensic toolkit inventory with supported OS matrix, legal review checkpoint SOP, and annual readiness drill report.
- **Remediation:** Update incompatible forensic binaries, document legal authorization criteria in acquisition SOPs, and schedule a
  controlled acquisition drill against representative non-production targets.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-06`, `ID.IM-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-86, Section 2 —
  <https://csrc.nist.gov/pubs/sp/800/86/final>; NIST SP 800-53 Rev. 5, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-FORENSICS-002 Live Memory Capture and Volatile Artifact Collection Order

- **Requirement:** Forensic collection SOPs MUST prescribe an explicit order of volatility — acquiring live RAM, network socket
  tables, running process lists, kernel module states, and unencrypted filesystem/key state prior to disk imaging or system shutdown
  — using tools that minimize memory footprint and write artifacts to external or network forensic destinations rather than the
  compromised disk.
- **Security Objective:** Capture ephemeral attack artifacts (fileless malware, injected code, decrypted secrets, and C2 socket state)
  before they vanish or are overwritten on the target host.
- **Risk:** Writing large memory dumps onto the suspect system's local disk overwrites deleted file slack space and destroys
  critical disk artifacts, while skipping RAM capture loses fileless payloads permanently.
- **Applicability:** All endpoint and server forensic acquisitions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect DFIR collection runbooks for a documented order of volatility prioritizing RAM and live network/process state before
     non-volatile storage.
  2. Verify memory acquisition scripts stream output to an isolated forensic network share or dedicated external media rather than the
     target host's root volume.
  3. Review non-production test capture logs confirming memory dumps parse cleanly in memory analysis tools without kernel panic or
     local disk overwrite.
- **Expected Result:** Collection SOPs enforce order of volatility, output streams off-host, and test memory acquisitions parse
  successfully on representative OS images.
- **Evidence:** Order-of-volatility SOP, memory collection script configuration, and non-production test parse verification report.
- **Remediation:** Codify order-of-volatility steps into live-response scripts configured to stream directly to segregated forensic
  storage and validate on test VMs.
- **References:** NIST SP 800-86, Section 3 and Section 4 — <https://csrc.nist.gov/pubs/sp/800/86/final>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-06`, `RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### IR-FORENSICS-003 Write-Blocked Disk Imaging and Bitstream Verification

- **Requirement:** Physical and block-storage forensic acquisitions MUST use verified hardware or software write-blockers (or
  immutable cloud volume snapshots) to prevent alteration of source media, capture full bitstream or forensically sound logical
  images, and verify image integrity immediately via cryptographic hash comparison.
- **Security Objective:** Guarantee that acquired disk evidence is an exact, unaltered copy of the source storage suitable for root
  cause investigation and legal proceedings.
- **Risk:** Mounting suspect disks read-write modifies file access timestamps, journal entries, and unallocated space, invalidating
  evidentiary admissibility and tainting technical findings.
- **Applicability:** Physical servers, workstations, removable media, and virtual/cloud block volumes.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect physical DFIR kit inventories for calibrated hardware write-blockers and documented test dates confirming write blocking.
  2. Verify acquisition procedures mandate read-only mounting/write-blocking and capture both image creation and source/destination
     hash verification logs.
  3. Confirm examination procedures operate strictly on verified forensic copies rather than original evidence media.
- **Expected Result:** Write-blockers and read-only snapshot procedures are documented, tested, and paired with mandatory bitstream
  hash verification before analysis.
- **Evidence:** Write-blocker calibration/test records, disk imaging SOP, and sample verified acquisition log with matching hashes.
- **Remediation:** Procure and test hardware write-blockers for physical media, enforce read-only forensic mount procedures, and
  mandate analysis exclusively against verified copies.
- **References:** NIST SP 800-86, Section 3 — <https://csrc.nist.gov/pubs/sp/800/86/final>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5, IR-4, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-FORENSICS-004 Cloud, Container, and Ephemeral Workload Forensic Snapshot Capture

- **Requirement:** Cloud and container platforms MUST have tested procedures to snapshot compromised VM block volumes, export
  container writable overlay layers, capture pod stdout/stderr and audit logs, and transfer forensic snapshots cross-account into an
  isolated forensic examination account with KMS re-encryption before terminating ephemeral workloads.
- **Security Objective:** Preserve forensic evidence from auto-scaled VMs and short-lived containers before orchestration controllers
  destroy them.
- **Risk:** Terminating a compromised Kubernetes pod or auto-scaling EC2 instance deletes its ephemeral filesystem and memory state,
  leaving responders unable to inspect dropped binaries or execution history.
- **Applicability:** Public/private cloud IaaS, Kubernetes clusters, and container platforms.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect cloud DFIR runbooks for automated volume snapshot and cross-account forensic copy procedures, including KMS key-sharing
     steps for encrypted volumes.
  2. Check container incident runbooks for capturing running container filesystems and logs prior to pod eviction:

     ```bash
     kubectl get pods -A -o wide
     ```

  3. Verify in a non-production cloud account that a test snapshot transfers cleanly to the isolated forensic account without exposing
     production keys.
- **Expected Result:** Cloud snapshot-and-transfer and container artifact-export runbooks are documented and successfully tested in
  non-production accounts.
- **Evidence:** Cloud/container forensic capture runbook, cross-account KMS sharing policy, and non-production snapshot test log.
- **Remediation:** Pre-provision a dedicated isolated forensic cloud account with automated cross-account snapshot transfer scripts and
  codify container checkpoint/export steps into Kubernetes IR playbooks.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-06`, `RS.AN-07`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-86 — <https://csrc.nist.gov/pubs/sp/800/86/final>

### IR-FORENSICS-005 Mobile Device Forensic Extraction and Isolation Standards

- **Requirement:** Where mobile devices are within incident response scope, procedures MUST define network isolation (such as
  airplane mode, SIM locking, or RF shielding where warranted) to prevent remote wipe commands, preserve device state without
  unintended lockouts, and align logical or physical extraction workflows with NIST SP 800-101 Rev. 1 and privacy constraints.
- **Security Objective:** Prevent remote attacker or MDM wipe commands from destroying mobile device evidence while respecting
  legal and technical extraction boundaries.
- **Risk:** Leaving a compromised mobile device connected to cellular or Wi-Fi networks allows remote-wipe commands to erase
  evidence, while improper rebooting triggers before-first-unlock (BFU) encryption barriers.
- **Applicability:** Organizations issuing corporate mobile devices, supporting BYOD access to enterprise data, or investigating
  mobile-involved incidents.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review mobile incident response SOPs for immediate network isolation guidance (preventing remote wipe without needlessly
     powering off unlocked devices) and MDM preservation controls (pausing automated wipe policies).
  2. Verify collection SOPs reference NIST SP 800-101 Rev. 1 preservation and logical/physical acquisition methods alongside legal
     counsel approval gates.
  3. Confirm internal or retainer forensic specialists maintain validated mobile extraction tooling or transfer workflows.
- **Expected Result:** Mobile forensic procedures address remote-wipe prevention, BFU state preservation, MDM wipe-pause controls,
  and legal authorization aligned with NIST SP 800-101 Rev. 1.
- **Evidence:** Mobile forensic handling SOP, MDM remote-wipe suspension procedure, and legal approval checklist.
- **Remediation:** Author mobile evidence handling guidelines aligned with NIST SP 800-101 Rev. 1, document MDM wipe-hold steps, and
  establish retainer handoff criteria for physical mobile extractions.
- **References:** NIST SP 800-101 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/101/r1/final>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-06`, `RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### IR-FORENSICS-006 Forensic Timeline Reconstruction and Cross-Artifact Correlation

- **Requirement:** Major forensic investigations MUST construct a unified UTC-normalized timeline correlating host filesystem
  timestamps, memory artifacts, authentication logs, cloud API calls, and network telemetry, explicitly distinguishing verified fact
  from analytical hypothesis in investigation reports.
- **Security Objective:** Establish accurate initial access, dwell time, lateral movement, and data-exposure conclusions supported by
  corroborated multi-source artifacts.
- **Risk:** Relying on a single artifact source or mixing unverified hypotheses with confirmed facts misleads containment, eradication,
  and legal breach-notification decisions.
- **Applicability:** Major or complex multi-host and multi-cloud incident investigations.
- **Priority:** Advanced
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect forensic analysis SOPs for UTC normalization standards and timeline-correlation methodology across disk, memory,
     identity, and network sources.
  2. Review redacted forensic investigation templates or completed reports to verify factual findings cite specific artifact paths,
     timestamps, and hashes, separated from analytical inferences.
  3. Verify forensic workstations support automated super-timeline generation tools without altering source evidence copies.
- **Expected Result:** Forensic reporting templates and tools enforce UTC timeline correlation and explicitly separate verified
  artifact facts from investigative hypotheses.
- **Evidence:** Forensic reporting template, timeline analysis SOP, and redacted sample timeline correlation worksheet.
- **Remediation:** Standardize forensic report templates to separate verified artifact citations from hypotheses, and deploy automated
  super-timeline parsing tools on dedicated forensic workstations.
- **References:** NIST SP 800-86, Section 4 — <https://csrc.nist.gov/pubs/sp/800/86/final>;
  NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.AN-03`, `RS.AN-07`) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-FORENSICS-001 | Verified Forensic Acquisition Tooling and Pre-Incident Readiness | Required | `NOT-TESTED` | | | | |
| IR-FORENSICS-002 | Live Memory Capture and Volatile Artifact Collection Order | Required | `NOT-TESTED` | | | | |
| IR-FORENSICS-003 | Write-Blocked Disk Imaging and Bitstream Verification | Required | `NOT-TESTED` | | | | |
| IR-FORENSICS-004 | Cloud, Container, and Ephemeral Workload Forensic Snapshot Capture | Recommended | `NOT-TESTED` | | | | |
| IR-FORENSICS-005 | Mobile Device Forensic Extraction and Isolation Standards | Recommended | `NOT-TESTED` | | | | |
| IR-FORENSICS-006 | Forensic Timeline Reconstruction and Cross-Artifact Correlation | Advanced | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-86 Guide to Integrating Forensic Techniques into Incident Response (2006) —
  <https://csrc.nist.gov/pubs/sp/800/86/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-101 Guidelines on Mobile Device Forensics (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/101/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
