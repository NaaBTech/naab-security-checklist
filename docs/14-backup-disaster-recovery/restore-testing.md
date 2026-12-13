# Restore Testing Checklist

## Metadata

- **Checklist ID:** BDR-RESTORE
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Backup vaults, isolated sandbox networks, compute/Kubernetes clusters, databases, and IaC pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A backup that has never been restored is an assumption rather than a verified security control. Organizations frequently discover missing
decryption keys, broken application dependencies, undocumented restore steps, or underestimated transfer bottlenecks only during a live
catastrophe when downtime costs escalate rapidly.

This checklist specifies controls for empirical full-medium restore drills, strict sandbox network containment during tests, automated
continuous restore verification pipelines, bare-metal and IaC reconstitution testing, application-owner sign-off, and defect tracking
remediation SLAs.

## 2. Scope

**In scope**

- Scheduled full-medium end-to-end restore drills (`BDR-RESTORE-001`)
- Isolated sandbox network containment for restore tests (`BDR-RESTORE-002`)
- Automated continuous restore verification pipeline (`BDR-RESTORE-003`)
- Bare-metal and infrastructure-as-code reconstitution testing (`BDR-RESTORE-004`)
- Application functional and dependency post-restore sign-off (`BDR-RESTORE-005`)
- Restore test defect tracking and remediation SLA (`BDR-RESTORE-006`)

**Out of scope**

- Checksum, storage scrub, and malware inspection of backup media (see [Backup Integrity Verification](backup-integrity-verification.md)).
- Full regional failover and organizational business continuity exercises (see [Disaster Recovery Planning](disaster-recovery-planning.md)).
- Formal RTO and RPO calculation and SLA benchmarking (see
  [Recovery Time and Recovery Point Objectives](recovery-time-and-rpo-objectives.md)).

## 3. Applicability

This checklist applies to all production systems, databases, infrastructure platforms, and SaaS backups subject to recovery objectives.
Test cadence scales by service criticality tier (at least monthly or quarterly for Tier-1 systems and annually for lower tiers).

## 4. Prerequisites

- **Access required:** Read-only access to restore drill reports, sandbox network firewall configs, automated restore testing plans,
  application sign-off tickets, and remediation trackers.
- **Permissions:** Security auditor or restore viewer permissions, plus change-approved non-production sandbox access if live drill
  observation is included in scope.
- **Preparation:** Obtain the annual restore test calendar, system tier classifications, and historical test logs for the past 12 months.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owners and must not extend
  beyond the agreed scope.

### Verification safety

- Reviewing restore drill logs, sandbox isolation policies, automated pipeline results, and remediation tickets is passive and safe.
- Live restore drills MUST run exclusively inside isolated non-production sandboxes and MUST NEVER overwrite production data, register
  into production DNS/Active Directory, or send outbound notifications to real customers.

## 5. Security Checklist

### BDR-RESTORE-001 Scheduled Full-Medium End-to-End Restore Drills

- **Requirement:** Organizations MUST perform scheduled end-to-end restore drills directly from primary and offsite backup media (not
  merely inspecting snapshot listings or job logs) against recovery points **no older than** the stated RPO — proving the
  recovery point that RPO compliance depends on is actually restorable — plus, separately, representative long-term archive
  points for retention-era recoverability, at least quarterly for Tier-1 systems and annually for all other in-scope systems.
- **Security Objective:** Prove empirically that stored backups can be decrypted, extracted, mounted, and brought online from actual
  offsite or immutable storage media.
- **Risk:** Relying on green backup job logs conceals missing prerequisites, expired encryption keys, or broken restore procedures until a
  production emergency occurs.
- **Applicability:** All in-scope production workloads, databases, and critical SaaS/configuration backups.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the restore testing schedule and execution reports for the past 12 months across all criticality tiers.
  2. Verify that drills actually pulled payloads from offsite or immutable vaults rather than local fast-cache snapshots alone.
  3. Confirm test records capture recovery point timestamps, decryption confirmation, service startup logs, and operator names.
- **Expected Result:** Every critical tier has completed scheduled end-to-end restore drills from actual backup media within the required
  cadence with documented success records.
- **Evidence:** Restore drill execution reports, timestamps of restored recovery points, and vault restore job logs.
- **Remediation:** Establish a mandatory quarterly/annual restore drill calendar covering offsite and immutable media and assign owners
  to execute and document each drill.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 11.5 — <https://www.cisecurity.org/controls>

### BDR-RESTORE-002 Isolated Sandbox Network Containment for Restore Tests

- **Requirement:** All restore testing MUST execute inside an isolated, non-routable sandbox network with outbound internet access,
  production email/webhook relays, and production directory synchronization blocked by firewall controls.
- **Security Objective:** Prevent restored production workloads under test from colliding with live production IPs, corrupting shared
  databases, or leaking test transactions externally.
- **Risk:** Restoring live server images onto production-connected subnets creates IP/DNS conflicts, triggers duplicate customer billing
  or notifications, and mutates live external integrations.
- **Applicability:** All restore test sandboxes, staging recovery VPCs/VNets, and isolated hypervisor vSwitches.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect firewall rules, security groups, and routing tables attached to designated restore test sandboxes.
  2. Verify zero network routing exists between the restore sandbox and production VPCs/VLANs, and outbound SMTP, webhook, and public
     egress are blocked.
  3. Confirm restored test environments use overridden local hosts/DNS or synthetic credentials so production APIs cannot be called.
- **Expected Result:** Restore test sandboxes enforce strict network containment with zero connectivity to production services or
  external customer endpoints.
- **Evidence:** Sandbox VPC/VLAN firewall configurations, routing table exports, and egress-block verification records.
- **Remediation:** Provision a dedicated air-gapped or strictly firewalled restore testing subnet with default-deny egress and automated
  endpoint scrubbing during test startup.
- **References:** NIST SP 800-53 Rev. 5, CP-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.5 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-RESTORE-003 Automated Continuous Restore Verification Pipeline

- **Requirement:** Mission-critical databases and virtual machine tiers MUST utilize automated restore verification pipelines that
  periodically restore snapshots into ephemeral sandboxes, run automated health and query checks, log metrics, and destroy test resources
  upon completion.
- **Security Objective:** Scale restore validation beyond manual quarterly exercises so backup recoverability is verified continuously
  without heavy operational toil.
- **Risk:** Infrequent manual restore tests leave wide multi-month blind spots where configuration drift or schema changes silently break
  automated recovery.
- **Applicability:** Cloud-hosted and virtualized Tier-1 databases, core VMs, and Kubernetes persistent workloads.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query automated restore testing plans and CI/CD restore job histories in the cloud or backup platform:

     ```bash
     aws backup list-restore-testing-plans
     aws backup list-restore-jobs --by-status COMPLETED
     ```

  2. Inspect post-restore validation scripts to verify they execute genuine application/database probes (not just hypervisor power-on).
  3. Confirm ephemeral sandbox cleanup jobs run automatically after verification so stray unmonitored data copies do not persist.
- **Expected Result:** Automated restore verification jobs run on schedule, pass synthetic data/health assertions, and cleanly tear down
  ephemeral test environments.
- **Evidence:** Restore testing plan configurations, automated restore job logs, health probe outputs, and teardown confirmation records.
- **Remediation:** Implement cloud-native restore testing plans or scheduled CI/CD sandbox restore pipelines with automated health checks
  and resource teardown.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-03 — <https://www.nist.gov/cyberframework>

### BDR-RESTORE-004 Bare-Metal and Infrastructure-as-Code Reconstitution Testing

- **Requirement:** Organizations MUST test full reconstitution of foundational infrastructure layers—including hypervisor/cloud landing
  zones, IaC state, Kubernetes control planes, secrets managers, and network configurations—from cold backup artifacts at least annually.
- **Security Objective:** Confirm that core hosting and orchestration layers can be rebuilt from scratch before attempting to restore
  application data payloads onto them.
- **Risk:** Restoring database or VM backups fails if the underlying Kubernetes cluster, Terraform state, KMS keys, or hypervisor
  configuration needed to host them was lost and never tested from cold backups.
- **Applicability:** Infrastructure platforms, Kubernetes clusters, Terraform/OpenTofu state, and foundational network/PKI services.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review annual infrastructure reconstitution drill records covering IaC state recovery, cluster rebuilds (such as `etcd` snapshot
     restores), and hypervisor/network configuration restores.
  2. Verify the drill executes in an empty target project, subscription, or isolated hardware rack without relying on pre-existing live
     control-plane components.
  3. Confirm restored platform services reach healthy operational readiness capable of accepting workload data restores.
- **Expected Result:** Foundational infrastructure layers have been successfully reconstituted from cold backups into a clean target
  within the last 12 months.
- **Evidence:** Infrastructure reconstitution test reports, `etcd`/IaC recovery transcripts, and clean-environment readiness logs.
- **Remediation:** Document cold-start platform rebuild runbooks and schedule an annual clean-environment IaC and control-plane
  reconstitution test.
- **References:** NIST SP 800-53 Rev. 5, CP-10, CP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.5 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-RESTORE-005 Application Functional and Dependency Post-Restore Sign-Off

- **Requirement:** Restore tests MUST conclude with application-owner verification of functional transaction paths, recent record
  completeness, TLS certificate validity, and internal service bindings rather than accepting OS boot or volume mount alone as success.
- **Security Objective:** Ensure restored services are functionally usable by the business rather than booting into broken dependency
  states or stale data.
- **Risk:** Infrastructure teams often mark a VM restore successful at OS login even though database connections, expired internal
  certificates, or missing message queues prevent the application from processing transactions.
- **Applicability:** All Tier-1 and Tier-2 business applications and integrated multi-service platforms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect completed restore drill checklists and sign-off tickets for business-critical applications.
  2. Verify that functional test assertions (such as authenticated user login, read/write database transaction, and batch job execution)
     were tested and passed post-restore.
  3. Confirm documented sign-off from the application owner or designated engineering lead on every completed drill.
- **Expected Result:** Restore test records include passing application-level functional checks and formal sign-off from system owners.
- **Evidence:** Application post-restore verification checklists, synthetic transaction test outputs, and owner sign-off approvals.
- **Remediation:** Add application-specific smoke tests and mandatory system-owner sign-off gates to the restore testing procedure.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RC.RP-05 — <https://www.nist.gov/cyberframework>

### BDR-RESTORE-006 Restore Test Defect Tracking and Remediation SLA

- **Requirement:** Every restore drill failure, missing dependency, documentation gap, or objective miss MUST be logged as a formal
  remediation ticket with root-cause owner, severity-based due date, and mandatory re-test verification before closure.
- **Security Objective:** Prevent recurring restore test failures from being ignored or deferred indefinitely without fixing the underlying
  recovery defect.
- **Risk:** Repeatedly documenting the same backup script gap or missing runbook step across quarterly tests leaves the organization just
  as unrecoverable during a real outage.
- **Applicability:** All scheduled and automated restore testing programs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Query the issue tracker (Jira, ServiceNow, or equivalent) for tickets linked to restore drills over the past 12 months.
  2. Verify that failed or partial restore tests generated remediation tickets with assigned owners and target remediation dates.
  3. Confirm that closed defect tickets reference passing re-test evidence rather than administrative closure without verification.
- **Expected Result:** All restore test defects are tracked to closure with verified re-test evidence within defined remediation SLAs.
- **Evidence:** Remediation ticket register, SLA tracking report, and post-fix re-test verification logs.
- **Remediation:** Link restore testing pipelines and drill templates directly to the issue tracker and prohibit closing restore defects
  without passing re-test proof.
- **References:** NIST SP 800-53 Rev. 5, CP-4(1), CA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.5.3 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-RESTORE-001 | Scheduled Full-Medium End-to-End Restore Drills | Required | `NOT-TESTED` | | | | |
| BDR-RESTORE-002 | Isolated Sandbox Network Containment for Restore Tests | Required | `NOT-TESTED` | | | | |
| BDR-RESTORE-003 | Automated Continuous Restore Verification Pipeline | Recommended | `NOT-TESTED` | | | | |
| BDR-RESTORE-004 | Bare-Metal and Infrastructure-as-Code Reconstitution Testing | Required | `NOT-TESTED` | | | | |
| BDR-RESTORE-005 | Application Functional and Dependency Post-Restore Sign-Off | Required | `NOT-TESTED` | | | | |
| BDR-RESTORE-006 | Restore Test Defect Tracking and Remediation SLA | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Security and Privacy Controls (5.2.0), CA-5, CP-2, CP-4, CP-10, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
