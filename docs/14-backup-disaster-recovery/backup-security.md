# Backup Security Checklist

## Metadata

- **Checklist ID:** BDR-SECURITY
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Backup management servers, proxies, storage appliances, agents, and network transport paths
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Backup servers, storage appliances, and agent channels hold consolidated copies of an organization's most sensitive data and command
broad network reach across production subnets. If backup infrastructure is exposed on general corporate networks, left unpatched, or
operated over unencrypted transport, adversaries can pivot through the backup plane to steal credentials, exfiltrate entire enterprise
datasets, or tamper with recovery catalogs.

This checklist defines security controls for hardening the backup infrastructure itself: network segmentation, OS and agent hardening,
authenticated TLS transport, catalog tamper protection, centralized security logging, and data minimization during non-production
restores.

## 2. Scope

**In scope**

- Dedicated backup infrastructure network segmentation (`BDR-SECURITY-001`)
- Backup server and agent hardening baseline (`BDR-SECURITY-002`)
- Authenticated TLS transport for backup data streams (`BDR-SECURITY-003`)
- Backup catalog and metadata tamper protection (`BDR-SECURITY-004`)
- Backup infrastructure security logging and telemetry (`BDR-SECURITY-005`)
- Sensitive data minimization in non-production restores (`BDR-SECURITY-006`)

**Out of scope**

- Cryptographic encryption at rest and key management (see [Backup Encryption](backup-encryption.md)).
- Backup identity separation, MFA, and RBAC policies (see [Backup Access Control](backup-access-control.md)).
- Immutability and offline media vaulting (see [Immutable and Offline Backups](immutable-and-offline-backups.md)).

## 3. Applicability

This checklist applies to all backup orchestration servers, media agents, backup proxies, NAS/SAN backup targets, cloud backup endpoints,
and endpoint/server backup agents operating in enterprise or cloud environments.

## 4. Prerequisites

- **Access required:** Read-only access to network firewall rules, backup server OS and service configurations, TLS/certificate settings,
  SIEM ingestion pipelines, and non-production refresh workflows.
- **Permissions:** Security auditor and read-only infrastructure/network viewer permissions on backup appliances and hypervisors.
- **Preparation:** Identify all backup management hosts, storage targets, agent ports, and SIEM log indices before inspection.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the infrastructure and security owners,
  and must not extend beyond the agreed scope.

### Verification safety

- Inspecting firewall policies, listening ports, TLS configurations, catalog replication settings, and SIEM logs is passive and safe
  during normal operating windows.
- Active vulnerability scans or negative connection probes against backup servers MUST be coordinated with operations or executed in
  staging to avoid interrupting active backup windows.

## 5. Security Checklist

### BDR-SECURITY-001 Dedicated Backup Infrastructure Network Segmentation

- **Requirement:** Backup management servers, storage repositories, and out-of-band appliance interfaces MUST reside in a dedicated,
  firewalled network segment with default-deny ingress and explicit allowlists permitting only required backup agent ports and authorized
  bastion administration hosts.
- **Security Objective:** Prevent lateral movement from user workstations or compromised application hosts into the backup control plane
  and storage repositories.
- **Risk:** Placing backup consoles and storage targets on flat corporate or server VLANs enables attackers to exploit backup software
  vulnerabilities or SMB/NFS shares directly from compromised endpoints.
- **Applicability:** All on-premises, colocation, and VPC/VNet-hosted backup servers and appliances.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect network architecture diagrams, VLAN assignments, and cloud security groups hosting backup servers and storage targets.
  2. Verify that backup management consoles (HTTP/HTTPS, SSH, IPMI/iDRAC) are unreachable from general user or workload subnets.
  3. Confirm firewall rules restrict backup data-plane traffic exclusively to authorized backup proxies and designated agent ports.
- **Expected Result:** Backup management and storage components sit on isolated segments enforcing default-deny policies with explicit
  host and port allowlists.
- **Evidence:** Firewall policy exports, VPC security group rules, and network segmentation diagrams for the backup zone.
- **Remediation:** Move backup servers and storage management interfaces to a dedicated security zone and restrict ingress via stateful
  firewalls and bastion jump hosts.
- **References:** NIST SP 800-53 Rev. 5, SC-7, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.IR-01 — <https://www.nist.gov/cyberframework>

### BDR-SECURITY-002 Backup Server and Agent Hardening Baseline

- **Requirement:** Backup orchestrators, media proxies, and endpoint agents MUST adhere to a hardened OS and application baseline with
  unnecessary services disabled, host firewalls active, and critical security patches applied within organizational vulnerability SLAs.
- **Security Objective:** Minimize the attack surface of privileged backup infrastructure and prevent known software flaws from exposing
  backup control planes.
- **Risk:** Unpatched backup software or exposed management services routinely serve as high-impact initial access or privilege escalation
  vectors in enterprise intrusions.
- **Applicability:** All backup servers, repositories, proxy appliances, and protected host agents.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Enumerate listening network services and patch status on backup servers and proxies:

     ```bash
     ss -tulnp
     rpm -qa --last | head -n 20
     ```

  2. Compare installed backup server and agent versions against vendor security advisories and verify no critical unpatched CVEs exist.
  3. Confirm that host-based firewalls and endpoint detection agents are active without broad blanket exclusions on backup binaries.
- **Expected Result:** Only required backup services listen on network interfaces, OS and backup software versions are patched within SLA,
  and host protections are active.
- **Evidence:** Patch compliance reports, listening port inventories, and vulnerability scan results for backup infrastructure.
- **Remediation:** Apply vendor security updates, disable unused protocols (such as SMBv1, SNMPv1/v2c, or unauthenticated RPC), and
  enforce host hardening templates.
- **References:** NIST SP 800-53 Rev. 5, CM-6, CM-7, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Control 4 — <https://www.cisecurity.org/controls>

### BDR-SECURITY-003 Authenticated TLS Transport for Backup Data Streams

- **Requirement:** All backup data transfers, agent-to-server control connections, management UI sessions, and offsite replication streams
  MUST use TLS 1.2 or TLS 1.3 with verified certificates and mutual authentication where supported, rejecting plaintext protocols.
- **Security Objective:** Protect backup payloads and control credentials from network eavesdropping, tampering, and adversary-in-the-middle
  interception in transit.
- **Risk:** Plaintext agent streams or unverified self-signed TLS connections allow network attackers to capture sensitive backup contents
  or inject rogue backup proxies.
- **Applicability:** All client-to-server, proxy-to-repository, and site-to-site backup communications.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backup server and replication link settings to confirm TLS 1.2 or TLS 1.3 transport encryption is mandated.
  2. Probe backup console and data mover TLS endpoints from an authorized audit host to verify strong cipher suites and certificate
     trust:

     ```bash
     openssl s_client -connect backup-core.internal:443 -tls1_2 </dev/null
     ```

  3. Verify that mutual TLS or pinned agent certificates authenticate agents to backup servers and legacy TLS 1.0/1.1 or unencrypted
     modes are disabled.
- **Expected Result:** All backup control and data channels negotiate TLS 1.2 or TLS 1.3 with valid certificates and reject plaintext or
  deprecated protocol versions.
- **Evidence:** TLS endpoint scan output, backup transport encryption settings, and certificate trust verification logs.
- **Remediation:** Enable strict TLS 1.2/1.3 transport encryption, deploy internal PKI or pinned agent certificates, and disable unencrypted
  fallback transport options.
- **References:** NIST SP 800-53 Rev. 5, SC-8, CP-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V11.3.2 — <https://asvs.owasp.org/>

### BDR-SECURITY-004 Backup Catalog and Metadata Tamper Protection

- **Requirement:** Backup catalogs, index databases, job definitions, and retention metadata MUST be backed up to isolated locations
  independently of the primary orchestrator and protected against unauthorized modification.
- **Security Objective:** Ensure recovery remains possible even if the primary backup server or its local catalog database is destroyed
  or corrupted.
- **Risk:** If the backup catalog resides solely on the backup server and is wiped or altered during an attack, locating and decrypting
  stored recovery points becomes slow or impossible.
- **Applicability:** All centralized backup orchestrators and catalog-dependent backup platforms.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the backup platform architecture to locate where the catalog database and configuration backups are stored.
  2. Confirm automated configuration and catalog exports execute after every backup cycle to a separate immutable or offsite vault.
  3. Verify file permissions and database access controls on the catalog restrict direct read/write access to the backup service account.
- **Expected Result:** Backup catalog and configuration exports are automatically replicated to an isolated destination and protected
  against local tampering.
- **Evidence:** Catalog backup policy configuration, offsite catalog replica timestamps, and catalog ACL exports.
- **Remediation:** Enable automated encrypted configuration and catalog backup jobs targeting an independent immutable repository and
  restrict OS-level access to catalog files.
- **References:** NIST SP 800-53 Rev. 5, CP-9, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-SECURITY-005 Backup Infrastructure Security Logging and Telemetry

- **Requirement:** Backup platforms MUST emit immutable audit logs covering authentication events, role changes, policy modifications,
  retention adjustments, restore requests, and deletion attempts, forwarded in real time to a centralized SIEM.
- **Security Objective:** Provide high-fidelity visibility into backup plane activity and detect early adversary reconnaissance or
  sabotage against recovery infrastructure.
- **Risk:** Without centralized backup telemetry, attackers disable backup schedules or attempt retention changes undetected until recovery
  is needed.
- **Applicability:** All backup servers, cloud backup vaults, storage appliances, and KMS systems protecting backup keys.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect syslog, webhook, or cloud audit trail forwarding configurations on backup consoles and vault appliances.
  2. Query the SIEM index for recent backup platform logs confirming login events, policy edits, and restore actions appear within
     minutes:

     ```bash
     curl -sS "https://siem.internal/api/v1/logs?source=backup-core&limit=20"
     ```

  3. Verify high-severity SIEM correlation alerts exist for backup policy tampering, disabled jobs, vault lock edits, and bulk restores.
- **Expected Result:** Real-time audit events from all backup planes arrive in the SIEM and trigger actionable alerts on destructive or
  anomalous operations.
- **Evidence:** SIEM log forwarding configurations, sample ingested audit events, and alert rule definitions.
- **Remediation:** Configure authenticated syslog or cloud audit trail streaming from all backup platforms to the SIEM and deploy
  detection rules for policy and retention changes.
- **References:** NIST SP 800-53 Rev. 5, AU-2, AU-6, AU-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.CM-01 — <https://www.nist.gov/cyberframework>

### BDR-SECURITY-006 Sensitive Data Minimization in Non-Production Restores

- **Requirement:** Production backups containing personal, payment, or regulated data MUST NOT be restored into non-production
  environments unless automated data masking, synthetic substitution, or equivalent production-grade security controls are enforced.
- **Security Objective:** Prevent sensitive production data copied into backups from leaking through lower-trust development, QA, or
  staging environments.
- **Risk:** Restoring unmasked production database backups into loosely controlled test environments exposes regulated customer data to
  excessive user populations and weak controls.
- **Applicability:** All non-production environments refreshed from production backups or snapshots.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review database refresh pipelines and restore request tickets for staging, QA, and development environments.
  2. Verify whether automated PII masking, scrubbing, or tokenization scripts run before non-production access is granted.
  3. Confirm that any unmasked troubleshooting restore is time-bound, isolated in a production-equivalent enclave, and approved by the
     data owner.
- **Expected Result:** Non-production restores use masked or synthetic datasets by default, and rare diagnostic restores enforce full
  production access and encryption controls.
- **Evidence:** Refresh pipeline masking scripts, masking verification logs, and data-owner exception approvals.
- **Remediation:** Insert automated masking and anonymization stages into non-production restore workflows and block direct restores of
  unscrubbed production backups into dev/test zones.
- **References:** NIST SP 800-53 Rev. 5, CP-9, PM-25 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.DS-01 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-SECURITY-001 | Dedicated Backup Infrastructure Network Segmentation | Required | `NOT-TESTED` | | | | |
| BDR-SECURITY-002 | Backup Server and Agent Hardening Baseline | Required | `NOT-TESTED` | | | | |
| BDR-SECURITY-003 | Authenticated TLS Transport for Backup Data Streams | Required | `NOT-TESTED` | | | | |
| BDR-SECURITY-004 | Backup Catalog and Metadata Tamper Protection | Required | `NOT-TESTED` | | | | |
| BDR-SECURITY-005 | Backup Infrastructure Security Logging and Telemetry | Required | `NOT-TESTED` | | | | |
| BDR-SECURITY-006 | Sensitive Data Minimization in Non-Production Restores | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Security and Privacy Controls (5.2.0), AU-2, AU-6, AU-9, CM-6, CM-7, CP-9, SC-7, SC-8, SI-2, SI-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED
- OWASP Application Security Verification Standard (5.0.0), V11.3.2 — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
