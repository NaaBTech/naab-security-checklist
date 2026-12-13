# Incident Recovery Checklist

## Metadata

- **Checklist ID:** IR-RECOVERY
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Production infrastructure, backup restoration pipelines, cloud services, databases, and Kubernetes workloads
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident recovery restores affected systems, data, and business services safely to normal operations after eradication is verified.
Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a CSF 2.0 Community Profile, recovery operationalizes the Recover (`RC.RP` and
`RC.CO`) outcomes in coordination with enterprise continuity and backup capabilities.

Restoring backups from inside the attacker's dwell window or reconnecting rebuilt systems without functional, security, and
integrity checks reintroduces malware or causes cascading service failures. This checklist verifies that clean-backup selection,
staged restoration, security baseline validation, elevated monitoring, cutover authorization, and automated recovery verification
gates operate reliably.

## 2. Scope

**In scope**

- Verified Clean Backup Selection and Pre-Restore Integrity Validation (`IR-RECOVERY-001`)
- Staged Service Restoration and Progressive Traffic Cutover (`IR-RECOVERY-002`)
- Post-Recovery Functional Testing and Security Baseline Verification (`IR-RECOVERY-003`)
- Elevated Post-Incident Monitoring Window for Restored Assets (`IR-RECOVERY-004`)
- Production Cutover Authorization and Normal Operations Transition (`IR-RECOVERY-005`)
- Automated Recovery Validation Pipelines and Canary Health Gates (`IR-RECOVERY-006`)

**Out of scope**

- Routine backup architecture, immutability engineering, and disaster recovery RPO/RTO planning covered in
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md).
- Persistence removal and credential rotation prior to recovery covered in [Incident Eradication](incident-eradication.md).

## 3. Applicability

Controls in this checklist bind across incident recovery teams, SRE/infrastructure engineers, and service owners:

- `IR-RECOVERY-001`, `IR-RECOVERY-002`, `IR-RECOVERY-003`, and `IR-RECOVERY-004` apply to all production incidents requiring
  system restoration, data recovery, or service reconnection.
- `IR-RECOVERY-005` applies to all service transitions returning from incident command to routine operations.
- `IR-RECOVERY-006` applies to organizations operating automated Infrastructure as Code recovery pipelines or canary deployment
  gating.

## 4. Prerequisites

- **Access required:** Read-only access to incident recovery runbooks, backup catalog integrity logs, staging/quarantine restoration
  environments, vulnerability/compliance scanner dashboards, SIEM elevated monitoring rules, and change-management sign-off logs.
- **Permissions:** Incident response auditor, backup operator read-only, and SRE/release reviewer permissions.
- **Preparation:** Identify recent recovery exercises or incident restorations and map dependencies between identity, database, and
  application tiers.
- **Authorisation:** Verification must be performed by, or with written authorization of, the Incident Response Lead and Service
  Owner.

### Verification safety

- Inspecting recovery runbooks, backup integrity scan logs, staging restore test reports, and SIEM monitoring rules is passive and
  safe.
- Do not restore backups over live production volumes or alter production traffic routing during verification; test restoration and
  canary checks exclusively in isolated recovery sandboxes.

## 5. Security Checklist

### IR-RECOVERY-001 Verified Clean Backup Selection and Pre-Restore Integrity Validation

- **Requirement:** Prior to production restoration, responders MUST determine the earliest confirmed compromise timestamp and select
  backup snapshots preceding that timestamp, verifying snapshot cryptographic integrity and executing malware/IOC scans inside an
  isolated staging environment before reattaching data to production.
- **Security Objective:** Prevent restoring corrupted databases, encrypted ransomware files, or dormant attacker payloads back into
  production infrastructure.
- **Risk:** Restoring the most recent backup without timeline validation reintroduces malware or persistence backdoors that existed
  before the incident was detected.
- **Applicability:** All incidents requiring data restoration from backups, snapshots, or object-store versions.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect incident recovery runbooks for mandatory timeline correlation against the earliest observed IOC before selecting a
     restore point.
  2. Confirm backup restoration procedures require staging restores into an isolated quarantine zone for integrity and malware/YARA
     scanning prior to production cutover.
  3. Review past restoration drill logs or recovery tickets to verify pre-restore integrity checksums and clean-scan confirmations
     were recorded.
- **Expected Result:** Recovery workflows mandate pre-compromise snapshot selection, isolated staging validation, and documented
  malware/integrity checks prior to production restore.
- **Evidence:** Recovery runbook timeline-selection procedure, isolated staging scan logs, and backup integrity verification records.
- **Remediation:** Update recovery SOPs to prohibit direct-to-production restores from unverified snapshots and provision an isolated
  clean-room restore environment for malware scanning.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RC.RP-01`, `RC.RP-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, CP-9, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 11 — <https://www.cisecurity.org/controls>

### IR-RECOVERY-002 Staged Service Restoration and Progressive Traffic Cutover

- **Requirement:** Multi-tier services recovering from a major incident MUST follow a documented dependency restoration sequence
  (core identity and secrets planes first, followed by data stores, internal APIs, and public ingress) using progressive traffic
  cutover rather than immediate full production exposure.
- **Security Objective:** Prevent fragile, newly restored dependencies from failing under load or exposing partially hardened
  endpoints during cutover.
- **Risk:** Restoring public ingress before identity, logging, or database dependencies are stabilized causes cascading outages or
  unmonitored exposure during the vulnerable recovery window.
- **Applicability:** Multi-service applications, enterprise directories, and customer-facing platforms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review recovery plans for an explicit dependency-ordered restoration sequence prioritizing IdP, DNS, SIEM logging, and data
     tiers ahead of public ingress.
  2. Verify cutover runbooks specify progressive traffic shifting (internal validation, limited canary users, then full traffic) with
     defined rollback thresholds.
  3. Inspect recent recovery test or major incident restoration logs to verify staged sequence adherence.
- **Expected Result:** Documented dependency restoration ordering and progressive cutover gates exist and were followed during recent
  recovery tests or incidents.
- **Evidence:** Dependency recovery runbook, staged traffic-cutover checklist, and recovery exercise execution log.
- **Remediation:** Map critical service dependency graphs into the recovery playbook and enforce progressive ingress enablement only
  after core logging and identity controls confirm healthy status.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RC.RP-01`, `RC.RP-02`, `RC.RP-05`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, CP-2, IR-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-RECOVERY-003 Post-Recovery Functional Testing and Security Baseline Verification

- **Requirement:** Every rebuilt or restored system MUST pass automated security baseline verification (OS hardening compliance,
  vulnerability scan confirmation that exploited CVEs are patched, EDR agent check-in, active SIEM log forwarding, and application
  security/error-handling verification) alongside functional smoke tests before receiving production traffic.
- **Security Objective:** Guarantee that emergency recovery builds do not accidentally omit security controls, patches, or logging
  agents under restoration pressure.
- **Risk:** Emergency manual rebuilds often deploy with default credentials, disabled firewalls, missing EDR agents, or unpatched
  software, inviting immediate secondary exploitation.
- **Applicability:** All restored servers, containers, cloud accounts, and applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect pre-cutover verification checklists for mandatory checks covering EDR enrollment, SIEM log ingestion, vulnerability
     patch level, and application error-handling/logging behavior.
  2. Verify automated health/compliance checks confirm restored hosts actively transmit telemetry to the SIEM prior to DNS or
     load-balancer enablement:

     ```bash
     systemctl is-active auditd rsyslog falcon-sensor
     ```

     (The CrowdStrike Falcon sensor service unit is `falcon-sensor`; note that
     `systemctl is-active` with multiple units or an `|| true` suffix can mask an
     inactive service — check each unit's state individually and fail the gate on
     any inactive result.)

  3. Audit closed recovery records to confirm both functional smoke tests and security baseline gates passed before traffic cutover.
- **Expected Result:** Pre-cutover checklists and automated baseline verification confirm restored systems are patched, hardened,
  EDR-protected, and actively logging before rejoining production.
- **Evidence:** Pre-cutover security verification checklist, automated scanner/EDR check-in report, and smoke-test sign-off logs.
- **Remediation:** Embed automated security agent, patch, and logging checks into recovery provisioning scripts so unhardened nodes
  cannot pass readiness probes.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RC.RP-04`, `RC.RP-05`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; OWASP ASVS v5.0.0-V16.4.3, v5.0.0-V16.5.2, v5.0.0-V16.5.3 —
  <https://asvs.owasp.org/>; NIST SP 800-53 Rev. 5, CM-6, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-RECOVERY-004 Elevated Post-Incident Monitoring Window for Restored Assets

- **Requirement:** Restored and rebuilt systems MUST enter a defined elevated-monitoring period (for example, 14 to 30 days) with
  heightened SIEM/EDR alerting sensitivity, specific IOC watchlists from the incident, and scheduled review checks before returning
  to standard baseline alerting thresholds.
- **Security Objective:** Detect any missed attacker persistence, delayed re-activation beacons, or follow-on targeting immediately
  after production restoration.
- **Risk:** Returning restored infrastructure directly to standard alert thresholds masks subtle adversary re-entry attempts during
  the high-risk post-recovery period.
- **Applicability:** All assets and identity tenants restored following confirmed security compromises.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM and EDR operational procedures for a defined elevated-monitoring watchlist or high-priority asset group assigned to
     recently recovered systems.
  2. Verify automated alerts trigger immediate Tier-2/CSIRT review for any anomalous outbound connections, privileged logins, or IOC
     hits on assets tagged in post-incident monitoring.
  3. Confirm monitoring runbooks specify explicit duration criteria and sign-off before removing the elevated-monitoring tag.
- **Expected Result:** Recovered assets remain under documented elevated monitoring with incident-specific IOC watchlists for the
  defined post-recovery window.
- **Evidence:** SIEM elevated-monitoring watchlist policy, alert rules for recovered asset tags, and sample monitoring review logs.
- **Remediation:** Create an automated SIEM/EDR watchlist group for recovered assets with lowered alerting thresholds and mandatory
  30-day review expiration.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`DE.CM-09`, `RC.RP-05`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-RECOVERY-005 Production Cutover Authorization and Normal Operations Transition

- **Requirement:** Formal transition from incident recovery back to normal business operations MUST require documented declaration
  from the Incident Commander and affected Business/Service Owner verifying eradication completion, security baseline pass, restored
  SLA stability, and internal/external recovery communications.
- **Security Objective:** Ensure clear governance handoff and confirm both technical security and business readiness before closing
  active incident command.
- **Risk:** Disbanding the incident command team prematurely while intermittent degradation or unverified temporary workarounds
  remain active leaves systems exposed and operationally unstable.
- **Applicability:** All high-severity or service-impacting security incidents.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review incident closure procedures for a formal Return-to-Normal-Operations (RTNO) sign-off form requiring dual approval from
     the Incident Commander and Service Owner.
  2. Verify the RTNO checklist captures temporary emergency exceptions (such as temporary firewall rules or relaxed timeouts) with
     scheduled cleanup dates.
  3. Audit past major incident records to verify formal recovery declaration and stakeholder notification occurred before closing the
     incident war room.
- **Expected Result:** Formal dual-approval cutover sign-offs and temporary workaround cleanup tracking are completed before
  incident command stands down.
- **Evidence:** RTNO authorization checklist, temporary workaround tracking tickets, and closed major incident declaration logs.
- **Remediation:** Implement a mandatory RTNO approval workflow in the incident platform requiring dual IC/Service Owner sign-off and
  tracking tickets for any temporary recovery exceptions.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RC.RP-06`, `RC.CO-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, CP-10 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-RECOVERY-006 Automated Recovery Validation Pipelines and Canary Health Gates

- **Requirement:** Cloud and containerized production platforms SHOULD maintain automated Infrastructure as Code recovery pipelines
  and pre-cutover canary verification gates that programmatically validate cryptographic image signatures, network isolation posture,
  and synthetic transaction health prior to re-enabling external load balancers.
- **Security Objective:** Eliminate manual configuration drift and human error during stressful multi-host incident recovery.
- **Risk:** Manual console clicking during urgent disaster recovery introduces subtle IAM, firewall, and TLS misconfigurations that
  expose rebuilt environments.
- **Applicability:** Cloud-native, Kubernetes, and IaC-managed production infrastructures.
- **Priority:** Advanced
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IaC recovery pipelines (Terraform, Pulumi, GitOps) to verify repeatable clean-environment rebuild capability from version
     control.
  2. Verify automated pipeline validation stages check artifact signatures, security group baselines, and synthetic health probes
     before shifting ingress weights.
  3. Review results of an automated recovery drill executed in non-production within the past 12 months.
- **Expected Result:** Automated IaC recovery pipelines and pre-cutover verification gates are version-controlled, enforce security
  checks, and pass periodic non-production drills.
- **Evidence:** IaC recovery pipeline definitions, automated gate test assertions, and non-production recovery drill report.
- **Remediation:** Codify clean-room recovery builds in version-controlled IaC templates with automated security and canary health
  gates, and validate execution biannually.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RC.RP-01`, `RC.RP-04`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, CP-10, CM-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-RECOVERY-001 | Verified Clean Backup Selection and Pre-Restore Integrity Validation | Required | `NOT-TESTED` | | | | |
| IR-RECOVERY-002 | Staged Service Restoration and Progressive Traffic Cutover | Required | `NOT-TESTED` | | | | |
| IR-RECOVERY-003 | Post-Recovery Functional Testing and Security Baseline Verification | Required | `NOT-TESTED` | | | | |
| IR-RECOVERY-004 | Elevated Post-Incident Monitoring Window for Restored Assets | Required | `NOT-TESTED` | | | | |
| IR-RECOVERY-005 | Production Cutover Authorization and Normal Operations Transition | Recommended | `NOT-TESTED` | | | | |
| IR-RECOVERY-006 | Automated Recovery Validation Pipelines and Canary Health Gates | Advanced | `NOT-TESTED` | | | | |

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

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
