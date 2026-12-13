# Disaster Recovery Planning Checklist

## Metadata

- **Checklist ID:** BDR-DR
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise IT infrastructure, multi-region cloud environments, data centers, and DR failover sites
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Having intact backups does not automatically translate into timely service restoration after a regional outage, data center destruction,
or widespread infrastructure failure. Without clear system-level runbooks, geographically independent alternate processing sites, offline
plan availability, rehearsed failover/failback procedures, and security parity in recovery environments, recovery teams stall under
pressure or expose vulnerabilities during emergency cutovers.

This checklist specifies verifiable requirements for disaster recovery runbooks, alternate processing site separation, out-of-band plan
accessibility, annual failover/failback exercises, external dependency contingencies, and security control parity in failover sites.

## 2. Scope

**In scope**

- Documented system-level disaster recovery runbooks (`BDR-DR-001`)
- Geographically separated alternate processing sites (`BDR-DR-002`)
- Offline and out-of-band accessibility of recovery plans (`BDR-DR-003`)
- Annual full failover and failback exercise execution (`BDR-DR-004`)
- Third-party and telecommunications dependency contingency (`BDR-DR-005`)
- Security control parity in failover environments (`BDR-DR-006`)

**Out of scope**

- Enterprise governance, BIA prioritization, and non-IT manual continuity (see [Business Continuity](business-continuity.md)).
- Specific RTO/RPO metric calculation and replication lag alerting (see
  [Recovery Time and Recovery Point Objectives](recovery-time-and-rpo-objectives.md)).
- Adversarial clean-room recovery after cyber intrusion (see [Ransomware Recovery](ransomware-recovery.md)).

## 3. Applicability

This checklist applies to all critical IT platforms, multi-tier enterprise applications, cloud environments, and supporting network
infrastructure designated for disaster recovery capability.

## 4. Prerequisites

- **Access required:** Read-only access to Disaster Recovery Plans (DRPs), secondary site/region infrastructure configurations, offline
  plan repositories, annual DR exercise reports, and failover firewall/IAM policies.
- **Permissions:** Security auditor or infrastructure reviewer permissions across primary and secondary DR environments.
- **Preparation:** Obtain the system contingency plan inventory, alternate site specifications, and the past 12 months of DR test
  after-action reports.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the infrastructure and business continuity
  owners, and must not extend beyond the agreed scope.

### Verification safety

- Reviewing DR runbooks, secondary region capacities, offline plan storage, exercise reports, and failover security configs is passive
  and safe.
- Live production failover or traffic cutover exercises MUST ONLY run during formally approved maintenance windows with rollback gates
  prepared in advance.

## 5. Security Checklist

### BDR-DR-001 Documented System-Level Disaster Recovery Runbooks

- **Requirement:** Every critical system MUST maintain a current, version-controlled Disaster Recovery Plan (DRP) defining activation
  triggers, declaration authority, dependency order, step-by-step technical recovery commands, DNS cutover procedures, and failback
  steps.
- **Security Objective:** Enable designated recovery engineers—including backup or on-call personnel—to execute deterministic recovery
  without relying on tribal knowledge during high-stress incidents.
- **Risk:** Ambiguous or outdated recovery documentation causes misordered service restarts, prolonged outages, and operator errors
  during regional disasters.
- **Applicability:** All Tier-1 and Tier-2 systems and shared platform services.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the DRP repository for all in-scope critical systems and verify last-reviewed dates fall within the past 12 months.
  2. Confirm each DRP includes explicit activation criteria, step-by-step technical commands or IaC invocation steps, external DNS/GSLB
     cutover actions, and post-failover validation checks.
  3. Verify runbooks cover controlled failback once the primary site is restored rather than leaving systems permanently split.
- **Expected Result:** Complete, current, versioned DRPs exist for every critical system with actionable recovery and failback steps.
- **Evidence:** Versioned DRP documents, review history logs, and system-to-DRP coverage matrix.
- **Remediation:** Author missing system DRPs using standardized templates covering activation, ordered recovery, validation, and
  failback, and enforce annual owner reviews.
- **References:** NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-DR-002 Geographically Separated Alternate Processing Sites

- **Requirement:** Alternate processing sites or secondary cloud regions MUST be geographically separated from primary facilities outside
  shared power grids, flood plains, and single metropolitan disaster zones, with reserved compute, storage, and quota capacity to run
  critical workloads.
- **Security Objective:** Ensure physical, environmental, or regional cloud failures cannot simultaneously incapacitate both primary and
  disaster recovery environments.
- **Risk:** Hosting DR infrastructure in the same data center campus, metropolitan zone, or unprovisioned cloud region with insufficient
  compute quotas prevents failover when a regional disaster strikes.
- **Applicability:** All workloads requiring disaster recovery resilience beyond single-site redundancy.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare primary and DR site geographic locations or cloud region pairs to confirm separation across independent fault domains.
  2. Verify cloud service quotas, reserved capacity, or warm/cold standby hardware inventory at the secondary site matches projected
     failover load.
  3. Confirm secondary sites do not share single points of failure with primary sites (such as the same primary DNS authoritative host or
     single ISP carrier hub).
- **Expected Result:** Secondary processing sites reside in geographically distinct disaster domains with verified compute, storage, and
  network capacity.
- **Evidence:** Primary/DR site mapping table, cloud quota verification screenshots, and standby hardware capacity reports.
- **Remediation:** Relocate DR targets to a separate geographic region or facility and reserve required compute/storage quotas in the
  secondary environment.
- **References:** NIST SP 800-53 Rev. 5, CP-7, CP-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4.2 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-DR-003 Offline and Out-of-Band Accessibility of Recovery Plans

- **Requirement:** Disaster recovery runbooks, network architecture diagrams, vendor escalation contacts, and emergency recovery
  credentials MUST be accessible out-of-band (encrypted offline copies or an independent external platform) when the primary intranet,
  wiki, or SSO provider is completely offline.
- **Security Objective:** Prevent a total primary site or identity outage from locking responders out of the exact instructions and
  contacts needed to execute recovery.
- **Risk:** Storing DRPs exclusively on an internal Confluence wiki authenticated by primary corporate SSO creates a circular dependency
  during a catastrophic outage.
- **Applicability:** All disaster recovery documentation, crisis contact lists, and emergency orchestration playbooks.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Identify where DR plans, emergency contact rosters, and architecture diagrams are stored.
  2. Verify that synchronized offline/encrypted copies or an independent out-of-band emergency repository exist outside the primary
     corporate network and primary IdP trust chain.
  3. Confirm designated recovery leads hold current access credentials and test retrieval of the out-of-band DR package.
- **Expected Result:** Authorized recovery leads can retrieve current DRPs and vendor contacts independently even when internal wikis,
  VPNs, and primary SSO are down.
- **Evidence:** Out-of-band repository inventory, offline encrypted media/print sync logs, and access verification records.
- **Remediation:** Replicate DR runbooks automatically to an out-of-band encrypted store or independent emergency platform with periodic
  sync checks and printed/encrypted offline copies for crisis leads.
- **References:** NIST SP 800-53 Rev. 5, CP-2(3), CP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-DR-004 Annual Full Failover and Failback Exercise Execution

- **Requirement:** Organizations MUST conduct formal DR exercises at least annually—culminating in live or isolated parallel failover to
  the alternate site and controlled failback—followed by an after-action report tracking lessons learned to closure.
- **Security Objective:** Validate people, runbooks, traffic routing, and data synchronization end-to-end under realistic failover and
  failback conditions.
- **Risk:** Untested DR plans fail on unforeseen asymmetric routing, DNS TTL delays, or data divergence during failback to the primary
  site.
- **Applicability:** All Tier-1 and Tier-2 disaster recovery environments and operational recovery teams.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review DR exercise reports and sign-off records for the past 12 months.
  2. Confirm exercises validated not only failover to the secondary site, but also data reconciliation and controlled failback to primary.
  3. Inspect the post-exercise after-action report (AAR) and verify remediation tickets were created and tracked for all identified gaps.
- **Expected Result:** A documented annual DR failover and failback exercise completed within the past 12 months with an AAR and tracked
  action items.
- **Evidence:** Annual DR exercise report, failover/failback cutover timeline logs, and AAR remediation tracking tickets.
- **Remediation:** Schedule and execute a formal annual DR exercise covering failover and failback, publish an AAR, and assign tracked
  remediation owners.
- **References:** NIST SP 800-53 Rev. 5, CP-4, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, ID.IM-02 — <https://www.nist.gov/cyberframework>

### BDR-DR-005 Third-Party and Telecommunications Dependency Contingency

- **Requirement:** Disaster recovery plans MUST document redundant providers or contingency paths for critical external dependencies
  including authoritative DNS, TLS certificate authorities, identity providers, WAN telecommunications, and critical SaaS APIs.
- **Security Objective:** Ensure internal failover does not remain blocked by an unaddressed external telecommunications, DNS, or vendor
  single point of failure.
- **Risk:** Failing over application servers to a secondary region brings zero service availability if primary ISP circuits, external DNS
  control planes, or IdP tenants are down simultaneously.
- **Applicability:** All external-facing services and multi-site enterprise networks.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect dependency maps in DRPs for telecommunications circuits, DNS providers, identity providers, and external payment/API vendors.
  2. Verify diverse carrier routing or secondary DNS/connectivity failovers exist for critical ingress paths.
  3. Review vendor contingency SLAs and secondary failover test evidence where third-party services are critical to recovery.
- **Expected Result:** Critical external and telecommunications dependencies are mapped with documented diverse paths or fallback
  procedures.
- **Evidence:** Dependency inventory, carrier diversity documentation, secondary DNS configuration, and vendor DR SLA attestations.
- **Remediation:** Provision diverse telecommunications carriers, secondary authoritative DNS or automated traffic steering, and fallback
  vendor contingency procedures.
- **References:** NIST SP 800-53 Rev. 5, CP-8, CP-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4.2 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-DR-006 Security Control Parity in Failover Environments

- **Requirement:** Alternate processing sites and DR failover environments MUST enforce equivalent security controls—including firewall
  policies, WAF/DDoS protection, encryption at rest and in transit, IAM boundaries, and SIEM telemetry forwarding—as primary production.
- **Security Objective:** Prevent adversaries from exploiting weakened security postures during disaster failover modes.
- **Risk:** Emergency DR sites deployed hastily with permissive security groups, disabled WAFs, or unmonitored logging pipelines become
  prime targets for secondary compromise during an incident.
- **Applicability:** All DR cloud regions, warm/cold standby infrastructure, and alternate data centers.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Compare IaC security definitions, firewall rules, WAF policies, KMS encryption, and SIEM agents between primary and DR
     environments by diffing the deployed configuration exports (or by planning each environment from its own state with its
     own variable files). A single `terraform plan` against the primary state with an altered variable proves nothing about
     DR parity — and exit code 2 ("changes present") is the expected outcome of any cross-region plan, not a parity signal.

  2. Verify that DR endpoints sit behind equivalent WAF, TLS, and network segmentation controls as production.
  3. Confirm SIEM log ingestion and EDR telemetry remain active on standby or newly spun-up DR hosts during exercises.
- **Expected Result:** DR failover environments maintain verified parity in network controls, encryption, IAM guardrails, and security
  monitoring with production.
- **Evidence:** IaC parity diff reports, DR firewall/WAF configuration exports, and SIEM log ingestion records from the latest DR test.
- **Remediation:** Codify identical security modules across primary and DR IaC templates and verify security telemetry and WAF/firewall
  parity as a mandatory gate in every DR exercise.
- **References:** NIST SP 800-53 Rev. 5, CP-7, CP-10, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, PR.IR-01 — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-DR-001 | Documented System-Level Disaster Recovery Runbooks | Required | `NOT-TESTED` | | | | |
| BDR-DR-002 | Geographically Separated Alternate Processing Sites | Required | `NOT-TESTED` | | | | |
| BDR-DR-003 | Offline and Out-of-Band Accessibility of Recovery Plans | Required | `NOT-TESTED` | | | | |
| BDR-DR-004 | Annual Full Failover and Failback Exercise Execution | Required | `NOT-TESTED` | | | | |
| BDR-DR-005 | Third-Party and Telecommunications Dependency Contingency | Recommended | `NOT-TESTED` | | | | |
| BDR-DR-006 | Security Control Parity in Failover Environments | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), CP-2, CP-4, CP-7, CP-8, CP-10, CP-11, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
