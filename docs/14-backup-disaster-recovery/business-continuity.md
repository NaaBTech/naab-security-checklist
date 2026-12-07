# Business Continuity Checklist

## Metadata

- **Checklist ID:** BDR-BCM
- **Domain:** 14 · Backup, Recovery & Disaster Recovery
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise business operations, critical organizational functions, crisis teams, and remote workforce systems
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Technical backups and failover sites cannot sustain organizational operations on their own if leadership lacks a prioritized recovery
order, crisis decision authority is unclear, external stakeholder communications stall, or staff cannot execute manual workarounds while
systems are down. Business continuity bridges IT recovery with operational survival so mission-essential functions continue under severe
disruption.

This checklist defines requirements for Business Impact Analysis (BIA) prioritization, crisis governance and succession authority,
out-of-band crisis communications, manual workaround playbooks, workforce remote-capacity readiness, and change-driven plan
maintenance.

## 2. Scope

**In scope**

- Business impact analysis and critical function prioritization (`BDR-BCM-001`)
- Crisis governance roles and succession authority (`BDR-BCM-002`)
- Out-of-band stakeholder and regulatory crisis communications (`BDR-BCM-003`)
- Manual workaround procedures for extended system outages (`BDR-BCM-004`)
- Workforce continuity and remote access capacity readiness (`BDR-BCM-005`)
- Continuous plan maintenance upon architectural change (`BDR-BCM-006`)

**Out of scope**

- System-level IT failover runbooks and alternate data centers (see [Disaster Recovery Planning](disaster-recovery-planning.md)).
- Quantitative RTO/RPO SLA design and replication monitoring (see
  [Recovery Time and Recovery Point Objectives](recovery-time-and-rpo-objectives.md)).
- Enterprise-wide governance frameworks outside continuity (see [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)).

## 3. Applicability

This checklist applies to all critical business units, executive crisis response teams, IT service owners, and operational support groups
responsible for sustaining mission-essential business processes during disruptions.

## 4. Prerequisites

- **Access required:** Read-only access to the enterprise Business Impact Analysis (BIA), Business Continuity Plans (BCPs), crisis team
  rosters, out-of-band alerting tools, and change management records.
- **Permissions:** Security or resilience auditor permissions without modification access to crisis notification platforms or live
  network gateways.
- **Preparation:** Obtain the current list of mission-essential business functions, crisis governance charters, and the last 12 months of
  continuity exercises or architectural changes.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the executive continuity sponsor and
  business owners, and must not extend beyond the agreed scope.

### Verification safety

- Reviewing BIA documents, succession rosters, communication templates, manual workaround playbooks, and change records is passive and
  safe.
- Testing mass notification tools or remote-access failover capacity MUST use designated test distribution groups or non-production
  capacity tests so real staff or customer alerts are never triggered erroneously.

## 5. Security Checklist

### BDR-BCM-001 Business Impact Analysis and Critical Function Prioritization

- **Requirement:** Organizations MUST conduct and annually update a formal Business Impact Analysis (BIA) that identifies mission-essential
  business functions, quantifies financial, regulatory, and operational impacts over outage durations, defines Maximum Tolerable Downtime
  (MTD), and establishes recovery priority tiers.
- **Security Objective:** Direct scarce recovery engineering, backup tiers, and crisis resources to the most critical business processes
  first.
- **Risk:** Without a current BIA, IT recovery teams restore low-priority or isolated systems ahead of revenue-critical or safety-critical
  services, violating business survival thresholds.
- **Applicability:** All business units, operational processes, and supporting IT services.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the enterprise BIA document and confirm it was reviewed and approved by executive stakeholders within the past 12 months.
  2. Verify every mission-essential business process maps to underlying IT applications, third-party services, and staffing dependencies.
  3. Confirm Maximum Tolerable Downtime (MTD) values drive downstream recovery tier assignments across IT systems.
- **Expected Result:** A current, executive-approved BIA maps all mission-essential functions to supporting IT systems, MTD bounds, and
  prioritized recovery tiers.
- **Evidence:** Signed BIA report, business-process-to-IT dependency matrix, and annual review sign-off records.
- **Remediation:** Perform a structured BIA across business units using NIST SP 800-34 guidance, map supporting IT assets, and obtain
  executive approval of recovery priority tiers.
- **References:** NIST SP 800-34 Rev. 1, Section 3.2 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2, RA-9 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-BCM-002 Crisis Governance Roles and Succession Authority

- **Requirement:** Business continuity plans MUST define named primary and alternate leads for crisis command, IT recovery, security
  response, legal, and communications, specifying explicit delegation of authority to declare disasters and authorize emergency spend.
- **Security Objective:** Prevent leadership paralysis or single-person bottlenecks when primary decision-makers are unavailable during an
  emergency.
- **Risk:** Unclear declaration authority or missing deputy succession stalls crisis activation for hours while operational and financial
  damage compounds.
- **Applicability:** Executive crisis management teams, incident commanders, and business unit continuity leads.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the crisis governance charter and contact roster within the Business Continuity Plan.
  2. Verify that every critical leadership role names at least one trained alternate and explicitly states disaster-declaration and
     emergency-procurement authorities.
  3. Confirm rosters are verified quarterly to remove departed personnel and reflect current organizational assignments.
- **Expected Result:** Every crisis role has named primaries and alternates with documented declaration authority, updated within the past
  quarter.
- **Evidence:** Crisis governance charter, quarterly roster audit logs, and emergency delegation-of-authority policy.
- **Remediation:** Assign primary and alternate leads for every crisis function, codify disaster declaration thresholds, and schedule
  quarterly contact roster verification.
- **References:** NIST SP 800-34 Rev. 1, Section 3.3 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2, CP-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-BCM-003 Out-of-Band Stakeholder and Regulatory Crisis Communications

- **Requirement:** Organizations MUST maintain pre-approved communication templates and an independent out-of-band mass notification
  mechanism to alert employees, customers, critical vendors, and regulators even when corporate email and chat platforms are offline.
- **Security Objective:** Ensure timely, coordinated crisis messaging and regulatory notifications without relying on compromised or downed
  internal communication systems.
- **Risk:** Relying on corporate email or internal chat during a network outage or cyberattack prevents staff coordination and delays
  mandatory regulatory breach or outage disclosures.
- **Applicability:** Crisis communications teams, human resources, legal/compliance, and IT incident leadership.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the crisis communications plan and verify existence of an out-of-band notification service (SMS/voice/external portal)
     independent of corporate email and primary SSO.
  2. Review pre-approved templates for employee mobilization, customer status updates, and statutory/regulatory incident notifications.
  3. Inspect test-alert logs from the past 6 months confirming contact lists are current and delivery checks succeeded on a test group.
- **Expected Result:** An independent out-of-band notification channel, current contact directories, and pre-approved crisis templates exist
  and have been tested within the past 6 months.
- **Evidence:** Out-of-band notification platform config, crisis communication templates, and test-group delivery reports.
- **Remediation:** Deploy an out-of-band emergency notification platform decoupled from corporate infrastructure, draft stakeholder
  templates, and run semi-annual delivery tests.
- **References:** NIST SP 800-53 Rev. 5, CP-2, IR-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, RS.CO-02, RC.CO-03 — <https://www.nist.gov/cyberframework>

### BDR-BCM-004 Manual Workaround Procedures for Extended System Outages

- **Requirement:** Mission-essential business units MUST maintain documented manual or offline workaround procedures—covering paper or
  offline intake, temporary authorization controls, and post-recovery data backlog reconciliation—and rehearse them annually.
- **Security Objective:** Enable critical customer, safety, and operational workflows to proceed safely during prolonged IT system outages
  without bypassing essential fraud or authorization controls.
- **Risk:** Staff improvising ad-hoc workarounds during multi-day outages introduce compliance violations, unauthenticated approvals, or
  lost transactions that cannot be reconciled afterward.
- **Applicability:** Business units operating customer-facing, clinical, manufacturing, financial, or logistics processes.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect manual workaround playbooks for each Tier-1 business function identified in the BIA.
  2. Verify playbooks define fallback intake forms, dual-control verification rules, and clear reconciliation procedures once IT systems
     return online.
  3. Review tabletop exercise records from the past 12 months confirming business staff rehearsed the manual procedures.
- **Expected Result:** Documented, rehearsed manual workaround and post-outage reconciliation procedures exist for all Tier-1 business
  functions.
- **Evidence:** Business unit manual workaround playbooks, reconciliation checklists, and annual tabletop exercise notes.
- **Remediation:** Partner with Tier-1 business owners to author structured manual continuity playbooks with reconciliation steps and
  validate them during annual tabletop drills.
- **References:** NIST SP 800-34 Rev. 1, Section 3.4 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5, CP-2, CP-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### BDR-BCM-005 Workforce Continuity and Remote Access Capacity Readiness

- **Requirement:** Organizations MUST maintain verified capacity across VPN/ZTNA remote access gateways, cloud VDI pools, MFA systems,
  and alternate work sites to support 100% of essential personnel working remotely or from fallback locations during facility disruptions.
- **Security Objective:** Ensure physical building closures, regional transit failures, or local utility outages do not prevent staff
  from securely operating essential services.
- **Risk:** Remote access gateways sized only for normal hybrid usage collapse under 100% workforce surge during a crisis, forcing
  insecure emergency bypasses or operational halt.
- **Applicability:** Remote access infrastructure, identity/MFA gateways, endpoint pools, and alternate workplace facilities.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Compare peak licensed and bandwidth capacity of VPN, ZTNA, and VDI platforms against the headcount of all essential remote workers.
  2. Inspect redundant remote-access ingress PoPs across geographically separate regions:

     ```bash
     dig +short vpn-primary.example.org vpn-dr.example.org
     ```

  3. Review results of full-workforce remote surge tests or load assessments conducted within the past 12 months.
- **Expected Result:** Remote access capacity, licensing, and regional gateway redundancy support 100% of essential staff without degrading
  MFA or security controls.
- **Evidence:** Gateway license and throughput capacity reports, multi-region ingress DNS configs, and surge test results.
- **Remediation:** Provision burst capacity or multi-region ZTNA/VPN gateways covering 100% essential workforce demand and validate under
  periodic remote-work surge drills.
- **References:** NIST SP 800-53 Rev. 5, CP-7, CP-11, AC-17 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.4.2 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### BDR-BCM-006 Continuous Plan Maintenance Upon Architectural Change

- **Requirement:** Business continuity and contingency plans MUST be integrated into the enterprise change management lifecycle so major
  application launches, cloud migrations, vendor replacements, or organizational restructurings trigger mandatory plan updates within 30
  days.
- **Security Objective:** Prevent continuity and recovery documentation from drifting out of sync with live production architectures and
  current personnel.
- **Risk:** Static annual plan reviews leave newly deployed critical microservices, replaced SaaS vendors, or new network dependencies
  completely absent from continuity playbooks for up to a year.
- **Applicability:** Enterprise change advisory boards, architecture review processes, and continuity program owners.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect enterprise change management and architecture review checklists for mandatory BIA/BCP impact fields.
  2. Sample major infrastructure or SaaS changes completed in the past 6 months and verify corresponding continuity plans and backup
     tiers were updated within 30 days.
  3. Confirm automated or scheduled quarterly checks validate personnel turnover against crisis rosters.
- **Expected Result:** Major architectural and vendor changes consistently trigger timely updates to BIA mappings, continuity plans, and
  contact rosters.
- **Evidence:** Change management workflow templates showing continuity gates, sampled change tickets, and updated plan revision logs.
- **Remediation:** Add mandatory continuity impact assessment gates to change management and project launch checklists, auditing
  synchronization quarterly.
- **References:** NIST SP 800-53 Rev. 5, CP-2(2), CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-34 Rev. 1, Section 3.6 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| BDR-BCM-001 | Business Impact Analysis and Critical Function Prioritization | Required | `NOT-TESTED` | | | | |
| BDR-BCM-002 | Crisis Governance Roles and Succession Authority | Required | `NOT-TESTED` | | | | |
| BDR-BCM-003 | Out-of-Band Stakeholder and Regulatory Crisis Communications | Required | `NOT-TESTED` | | | | |
| BDR-BCM-004 | Manual Workaround Procedures for Extended System Outages | Recommended | `NOT-TESTED` | | | | |
| BDR-BCM-005 | Workforce Continuity and Remote Access Capacity Readiness | Recommended | `NOT-TESTED` | | | | |
| BDR-BCM-006 | Continuous Plan Maintenance Upon Architectural Change | Required | `NOT-TESTED` | | | | |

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

- NIST SP 800-34 Contingency Planning Guide for Federal Information Systems (Rev. 1) —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), AC-17, CM-3, CP-2, CP-3, CP-7, CP-11, IR-6, RA-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
