# Business Continuity Management Checklist

## Metadata

- **Checklist ID:** GRC-BCM
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise-wide business continuity governance, Business Impact
  Analysis (BIA), crisis communications, supplier continuity, and annual continuity exercises
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Backup servers and failover clusters alone do not keep a business running when ransomware locks
identity systems, a key region goes dark, a facility becomes inaccessible, or a Tier-1 SaaS vendor
suffers an extended outage. **Business Continuity Management (BCM)** establishes the executive
priorities, Business Impact Analysis (BIA), non-IT manual workarounds, crisis communications, and
tested recovery exercises that align technical DR (`14-backup-disaster-recovery`) with mission
survival.

This checklist specifies verifiable BCM governance aligned with **NIST SP 800-34 Rev. 1**,
**NIST SP 800-53 Rev. 5** (`CP-1` through `CP-4`), and **NIST CSF 2.0** (`PR.IR`, `RC.RP`).

## 2. Scope

**In scope**

- Business Impact Analysis (BIA) and dependency mapping (`GRC-BCM-001`)
- Executive-approved BCP charter, plans, and manual workarounds (`GRC-BCM-002`)
- Alignment of RTO, RPO, and MTPD with business priorities (`GRC-BCM-003`)
- Out-of-band crisis management and stakeholder communications (`GRC-BCM-004`)
- Critical vendor and cloud concentration continuity planning (`GRC-BCM-005`)
- Scheduled BCP tabletop/live exercises and plan maintenance (`GRC-BCM-006`)

**Out of scope**

- Technical backup snapshots, immutability, and restore drills — see
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md)
- Technical security incident containment playbooks — see
  [15 · Incident Response](../15-incident-response/index.md)

## 3. Applicability

- Controls `GRC-BCM-001` through `GRC-BCM-006` apply to all organizations operating critical
  business services, customer-facing platforms, or regulated mission processes.

## 4. Prerequisites

- **Access required:** BCM policy/charter, latest BIA, BCP plans, crisis-comm call trees, critical-
  vendor exit/continuity plans, and last 12 months of exercise after-action reports.
- **Permissions:** Read-only auditor access to BCP repositories (confirm offline copies exist!).
- **Preparation:** Identify top-tier mission-critical business processes and their underlying IT,
  vendor, facility, and personnel dependencies.
- **Authorisation:** Document review and exercise-log inspection require BCM owner approval.

### Verification safety

- Never trigger live crisis notification broadcasts or actual production site failovers during a
  governance audit; review recorded exercise reports and sandboxed notifications.

## 5. Security Checklist

### GRC-BCM-001 Business Impact Analysis (BIA) & Dependency Mapping

- **Requirement:** Organizations must maintain an **annual (and change-triggered) Business Impact
  Analysis (BIA)** (`NIST SP 800-34 Rev. 1`) identifying every critical business process, quantifying
  operational, financial, regulatory, and safety impacts over time (1h, 4h, 24h, 72h, 7d), and
  mapping **upstream/downstream dependencies** — IT applications, databases, identity providers,
  facilities, key staff, and external suppliers (`GRC-TP`).
- **Security Objective:** Anchor continuity investments in actual business consequence rather than
  treating every system as equally urgent during a crisis.
- **Risk:** Missing a hidden dependency (such as an auth service or payroll bank link) causes
  recovery plans to stall even after primary applications come back online.
- **Applicability:** All core business units and supporting IT/security operations.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the current BIA confirming sign-off by business-unit owners within the past 12 months
     and quantified impact-over-time assessments.
  2. Trace 2–3 Tier-1 processes through their mapped dependency chains (apps, IdP, DNS, cloud
     region, SaaS vendors, key personnel).
- **Expected Result:** A current, business-validated BIA quantifies outage impacts and exposes
  complete technical, vendor, and personnel dependency chains.
- **Evidence:** Signed BIA summary and sample critical-process dependency map.
- **Remediation:** Facilitate annual BIA workshops with business leaders, map hidden IT/vendor
  dependencies (especially IdP/DNS/KMS), and update when major launches occur.
- **References:** NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5 (`CP-2`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-BCM-002 Documented BCP Plans, Offline Access & Manual Workarounds

- **Requirement:** Each critical business function must maintain an approved **Business Continuity
  Plan (BCP)** (`CP-2`) defining activation triggers, emergency roles/deputies, decision authority,
  **offline/alternate access copies** (surviving ransomware or loss of intranet/SaaS), and practical
  **degraded/manual operating procedures** allowing essential work to continue safely while IT
  systems recover.
- **Security Objective:** Enable calm, repeatable operational execution during major disruptions
  even when corporate networks, wikis, or chat tools are unavailable.
- **Risk:** Storing the sole copy of the BCP inside SharePoint/Confluence leaves teams blind the
  moment corporate SSO or file systems go offline.
- **Applicability:** All critical business units and executive crisis teams.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect BCP documents for critical functions confirming named primary/backup leads, clear
     activation thresholds, step-by-step degraded operations, and review dates `<= 12 months`.
  2. Verify current **offline copies** (encrypted portable storage, isolated external vault, or
     controlled hard copies) are reachable by crisis leads without corporate SSO.
- **Expected Result:** Current BCPs cover critical workflows with practical degraded-mode steps and
  verified offline accessibility independent of primary IT infrastructure.
- **Evidence:** BCP inventory with review dates and offline-copy accessibility test record.
- **Remediation:** Author missing critical-unit BCPs, add explicit degraded/manual procedures,
  assign backup deputies for single-point roles, and store encrypted offline copies.
- **References:** NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5 (`CP-2`, `CP-1`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-BCM-003 Alignment of RTO, RPO & MTPD With Technical DR Capabilities

- **Requirement:** Governance must formally approve **Maximum Tolerable Period of Disruption
  (MTPD)**, **Recovery Time Objective (RTO)**, and **Recovery Point Objective (RPO)** targets for
  every critical service from the BIA, and verify **annual reconciliation** proving technical DR
  and backup architectures (`14-backup-disaster-recovery`) actually **meet or beat** those targets
  under realistic restore tests — escalating mismatches formally as funded gaps or risk acceptances.
- **Security Objective:** Eliminate the dangerous gap between executive uptime promises and what
  IT backups can physically restore.
- **Risk:** Promising a 2-hour RTO to customers when full database restoration takes 28 hours
  guarantees SLA breach and chaotic crisis improvisation.
- **Applicability:** All Tier-1 and Tier-2 business services and supporting infrastructure.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare BIA-approved RTO/RPO/MTPD targets side-by-side against latest measured restore-drill
     timings from Domain 14 (`BDR-RESTORE`).
  2. Verify any shortfall has an active remediation project or signed executive risk acceptance.
- **Expected Result:** Approved business targets reconcile cleanly with proven technical recovery
  measurements, with gaps transparently tracked and funded.
- **Evidence:** Target-vs-measured RTO/RPO reconciliation matrix and gap tickets.
- **Remediation:** Either invest in faster recovery architectures (warm standby/replication) or
  re-align business/customer SLA commitments honestly to verified restore capabilities.
- **References:** NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST CSF 2.0 (`PR.IR-03`) — <https://www.nist.gov/cyberframework>

### GRC-BCM-004 Out-of-Band Crisis Management & Stakeholder Communications

- **Requirement:** Organizations must operate an **out-of-band crisis communication capability**
  (independent of primary corporate email, Slack/Teams, and SSO) backed by pre-drafted holding
  templates and current **contact/escalation rosters** covering crisis leaders, legal, PR, HR,
  employees, key customers, regulators, insurers, and law enforcement — honoring statutory breach-
  notification clocks and legal-privilege workflows (`GRC-GOV-004`).
- **Security Objective:** Coordinate leadership and inform affected stakeholders promptly even
  when primary corporate communication tools are compromised or offline.
- **Risk:** Using compromised corporate email during an active breach tips off adversaries and
  stalls mandatory regulatory or customer notifications past legal deadlines.
- **Applicability:** All organizations maintaining formal crisis/incident governance.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify an independent out-of-band communication channel (separate platform/SMS/phone bridge)
     is provisioned, tested semiannually, and holds updated contact lists accessible offline.
  2. Inspect pre-approved legal/PR communication templates for outage, cyber breach, and customer
     notification scenarios.
- **Expected Result:** Independent out-of-band crisis channels work reliably with current rosters
  and legal-reviewed stakeholder templates.
- **Evidence:** Out-of-band channel test record and sanitized template inventory.
- **Remediation:** Provision an independent mass-notification/bridge tool, update call trees
  quarterly via HR feeds, and pre-approve holding templates with Legal/PR.
- **References:** NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>;
  NIST SP 800-53 Rev. 5 (`CP-2`, `IR-4` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-BCM-005 Critical Third-Party, Cloud & Single-Point Continuity Planning

- **Requirement:** BCP plans must explicitly address **loss or insolvency of critical external
  suppliers** (primary cloud region outage, IdP outage, payment processor downtime, key MSP breach),
  evaluating concentration risk (`GRC-TP-004`), documenting exit/switching/manual-fallback options,
  and maintaining **escrowed data exports or alternate regional capabilities** proportional to MTPD.
- **Security Objective:** Prevent an extended external vendor outage or bankruptcy from halting
  mission-critical internal operations indefinitely.
- **Risk:** Treating SaaS vendors as "always up" leaves organizations completely paralyzed during
  major cloud/IdP outages or sudden supplier termination.
- **Applicability:** All organizations relying on critical SaaS, cloud, payment, or MSP suppliers.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review Tier-1 vendor continuity assessments checking whether each critical vendor outage
     scenario maps to an explicit workaround, failover region, or alternate provider plan.
  2. Verify independent data-export/escrow arrangements exist for critical SaaS business records.
- **Expected Result:** Critical supplier/region loss scenarios carry documented realistic fallback
  options and periodic independent data exports.
- **Evidence:** Supplier continuity matrix and critical SaaS export/escrow confirmation.
- **Remediation:** Add multi-region/offline fallback steps for Tier-1 SaaS/IdP outages, maintain
  independent exports, and test alternate processing procedures annually.
- **References:** NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>;
  NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

### GRC-BCM-006 Scheduled BCP Exercises, After-Action Reviews & Plan Updates

- **Requirement:** Business continuity plans must be **tested at least annually** (`CP-4`) through
  progressive exercises — **tabletop walkthroughs** (involving executives, IT, legal, PR, and
  business units), **functional failovers**, and **full crisis-comm drills** covering realistic
  scenarios (ransomware, cloud region loss, facility loss, key-vendor breach) — generating formal
  **After-Action Reports (AARs)** with tracked CAPAs (`GRC-COMP-005`) and mandatory plan updates.
- **Security Objective:** Expose untested assumptions, stale phone numbers, and coordination bottlenecks
  safely before a real crisis hits.
- **Risk:** Unexercised plans routinely fail inside the first hour due to expired credentials,
  departed contacts, or unpracticed executive decision authority.
- **Applicability:** All enterprise BCM programs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect exercise records for the past 12 months verifying cross-functional participation,
     realistic threat scenarios, and documented objectives/outcomes.
  2. Sample AAR findings confirming corrective actions were tracked to completion and incorporated
     directly into revised BCP plan versions.
- **Expected Result:** Annual BCM exercises execute realistically across leadership and business
  units, yielding tracked improvements updated into current plans.
- **Evidence:** Latest exercise AAR summary, participant list, and updated BCP version log.
- **Remediation:** Schedule recurring annual tabletops rotating realistic scenarios (cyber, site,
  vendor), capture actionable AAR tickets, and require plan revision sign-off post-exercise.
- **References:** NIST SP 800-53 Rev. 5 (`CP-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-34 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/34/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-BCM-001 | Business Impact Analysis (BIA) & Dependency Mapping | Required | `NOT-TESTED` | | | | |
| GRC-BCM-002 | Documented BCP Plans, Offline Access & Manual Workarounds | Required | `NOT-TESTED` | | | | |
| GRC-BCM-003 | Alignment of RTO, RPO & MTPD With Technical DR Capabilities | Required | `NOT-TESTED` | | | | |
| GRC-BCM-004 | Out-of-Band Crisis Management & Stakeholder Communications | Required | `NOT-TESTED` | | | | |
| GRC-BCM-005 | Critical Third-Party, Cloud & Single-Point Continuity Planning | Recommended | `NOT-TESTED` | | | | |
| GRC-BCM-006 | Scheduled BCP Exercises, After-Action Reviews & Plan Updates | Required | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the BIAs, BCP plans, out-of-band
channels, critical vendor scenarios, and annual exercises actually in scope.

## 7. References

- NIST SP 800-34 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/34/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
