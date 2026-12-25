# Security Roles and Responsibilities Checklist

## Metadata

- **Checklist ID:** GRC-ROLE
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Organizational cybersecurity accountability structures, RACI
  matrices, HR lifecycle integration, separation of duties, and backup/succession coverage
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

When security accountability is "everyone's job," it quietly becomes **nobody's job**. Ambiguous
ownership between IT, Engineering, Legal, HR, Privacy, and Security creates dropped alerts,
unowned assets, conflicting approvals, and key-person fragility when staff depart.

This checklist specifies verifiable accountability and workforce-security role controls aligned
with **NIST CSF 2.0** (`GV.RR-02`), **NIST SP 800-53 Rev. 5** (`PM-2`, `AC-5`, `PS-1`–`PS-4`),
and **NIST SP 800-39**.

## 2. Scope

**In scope**

- Designated security leader (CISO/equivalent) with clear authority (`GRC-ROLE-001`)
- Enterprise RACI matrix covering all security domains (`GRC-ROLE-002`)
- Separation of duties across incompatible functions (`GRC-ROLE-003`)
- HR lifecycle security integration (screening, transfer, exit) (`GRC-ROLE-004`)
- Cross-training, deputies, and elimination of single-point key roles (`GRC-ROLE-005`)
- Performance evaluation and security objective alignment (`GRC-ROLE-006`)

**Out of scope**

- Technical IAM RBAC/PAM enforcement inside directories/cloud — see
  [10 · Identity & Access Management](../10-identity-access-security/index.md)
- Training curriculum delivery mechanics — see
  [Security Awareness and Training](security-awareness-and-training.md) (`GRC-AWARE`)

## 3. Applicability

- Controls `GRC-ROLE-001` through `GRC-ROLE-006` apply to all organizations operating formal
  security governance, scaled appropriately for lean teams (using compensating oversight where
  headcount limits full role separation).

## 4. Prerequisites

- **Access required:** Org chart, CISO/security-lead mandate/job description, RACI matrix, SoD
  policy, HR screening/offboarding SOPs, and backup-contact roster.
- **Permissions:** Read-only auditor access to governance charters and anonymized HR process
  completion records (never view raw personal background-check reports!).
- **Preparation:** Identify critical security, IT admin, financial approval, and compliance roles
  plus recent organizational restructures affecting ownership.
- **Authorisation:** Passive document inspection and role interviews require HR/security approval.

### Verification safety

- Never inspect or copy sensitive individual HR background-check or disciplinary files into audit
  evidence; verify process execution through anonymized attestation flags only.

## 5. Security Checklist

### GRC-ROLE-001 Designated Senior Security Leader & Clear Mandate

- **Requirement:** Organizations must formally appoint a **qualified senior information security
  leader** (e.g., CISO, Head of Security, or designated accountable executive per `NIST SP 800-53
  PM-2`, `GV.RR-02`) with a written mandate covering budget influence, program oversight, policy
  enforcement authority, and direct escalation access to executive leadership/board. Smaller
  organizations must explicitly designate a named accountable executive + qualified virtual/shared
  security advisor rather than leaving the role vacant.
- **Security Objective:** Anchor enterprise-wide security accountability in a clearly empowered,
  identifiable leader.
- **Risk:** Leaving security responsibility split informally across busy IT leads stalls program
  prioritization, cross-team enforcement, and decisive incident command.
- **Applicability:** All organizations (scaled by size/regulatory profile).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the org chart and role description/appointment record confirming a named accountable
     security leader, defined authority scope, and reporting/escalation line to leadership.
  2. Verify operational staff across IT, engineering, and HR know who holds security authority.
- **Expected Result:** A formally appointed, qualified security leader holds documented authority
  and direct executive escalation channels.
- **Evidence:** Appointment charter/job description and current executive org chart excerpt.
- **Remediation:** Formally designate a senior security owner with written authority, establish
  dotted-line board/audit-committee access, and communicate the mandate organization-wide.
- **References:** NIST SP 800-53 Rev. 5 (`PM-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.RR-02`) —
  <https://www.nist.gov/cyberframework>

### GRC-ROLE-002 Documented Cross-Functional RACI Matrix

- **Requirement:** Organizations must maintain and publish a **RACI matrix** (*Responsible,
  Accountable, Consulted, Informed*) explicitly assigning security duties across **all material
  domains** — IAM, cloud, patching, backups, SOC/IR, vendor risk, physical security, privacy, AI
  governance, audit, and policy exceptions — ensuring **exactly one `Accountable` role** per
  control area with zero unowned gaps (`GV.RR-02`).
- **Security Objective:** Eliminate "diffusion of responsibility" across IT, DevOps, Security,
  Legal, Privacy, Facilities, and business units during normal operations and crises.
- **Risk:** Ambiguous ownership causes critical tasks (e.g., patching SaaS apps, revoking ex-vendor
  badges, backing up new databases) to fall silently between teams.
- **Applicability:** All organizations spanning multiple operational teams or external MSPs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the RACI matrix confirming coverage of all active security domains, clear single
     `Accountable` assignments, and inclusion of outsourced MSP/cloud shared responsibilities.
  2. Review change history verifying the matrix updates after major reorganizations or team shifts.
- **Expected Result:** A published, current RACI assigns unambiguous single-point accountability
  across every internal and outsourced security function.
- **Evidence:** Current published RACI matrix and latest stakeholder review sign-off.
- **Remediation:** Workshop cross-functional responsibilities covering Domains `01`–`20`, assign
  exactly one `Accountable` owner per area, publish centrally, and review annually.
- **References:** NIST CSF 2.0 (`GV.RR-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>

### GRC-ROLE-003 Separation of Duties (SoD) Policy & Compensating Controls

- **Requirement:** Governance must document **incompatible duty pairs** (`NIST SP 800-53 AC-5`) —
  e.g., code authoring vs production release approval, IAM admin vs audit-log deletion, payment
  setup vs payment release, security control owner vs internal auditor, risk requester vs high-risk
  approver — enforcing technical separation where feasible, and **documented detective compensating
  controls** (mandatory independent post-action log review) where small team size precludes full
  role splitting.
- **Security Objective:** Prevent single-person fraud, silent sabotage, unreviewed production
  changes, and self-approved security bypasses.
- **Risk:** Concentrating conflicting privileges in one role lets a single mistake or compromised
  account alter systems, disburse funds, and erase audit evidence undetected.
- **Applicability:** All privileged IT, engineering, finance, security, and audit functions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the SoD matrix verifying explicit incompatible duty pairs across IT/DevOps/Finance/
     Security/Audit and checking role assignments for conflicts.
  2. Where lean staffing requires temporary overlap, verify written risk-owner approval and
     active independent compensating log reviews exist.
- **Expected Result:** Conflicting duties are formally defined, prevented technically where
  possible, and independently monitored where lean teams require exceptions.
- **Evidence:** SoD matrix, sampled role-conflict check output, and compensating-control logs.
- **Remediation:** Define incompatible duty pairs, decouple conflicting entitlements in IdP/CI/
  finance systems, and document independent detective reviews for unavoidable overlaps.
- **References:** NIST SP 800-53 Rev. 5 (`AC-5`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.RR-02`, `PR.AA-05`) —
  <https://www.nist.gov/cyberframework>

### GRC-ROLE-004 Workforce Lifecycle Security (Screening, Transfer & Offboarding)

- **Requirement:** Human Resources processes must integrate cybersecurity into every workforce
  lifecycle stage (`NIST SP 800-53 PS-2`–`PS-4`, `GV.RR-02`): lawful **pre-employment screening**
  scaled to role sensitivity, signed **confidentiality/NDA & acceptable-use agreements**, **access
  re-evaluation on role transfer/promotion** (preventing privilege creep), and rapid **offboarding
  triggers** feeding IT/IAM/PACS/asset-return SLAs immediately on termination.
- **Security Objective:** Protect organizational trust from unvetted privileged hires, accumulated
  transfer privileges, and lingering access after departure.
- **Risk:** Disconnected HR-to-IT workflows leave terminated staff holding active VPN, SSO, cloud,
  and physical badge access long after leaving the company.
- **Applicability:** All employees, interns, contractors, and privileged external staff.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review HR onboarding/transfer/termination SOPs verifying risk-tiered screening, NDA signing,
     role-change access review triggers, and immediate involuntary-exit IT/PACS notification.
  2. Sample anonymized recent hires, transfers, and terminations confirming documented completion
     inside policy SLAs (without inspecting raw personal background reports).
- **Expected Result:** HR-to-security workflows execute consistently across hire, move, and exit
  events with verified SLA adherence.
- **Evidence:** HR security SOP excerpts and anonymized lifecycle sample audit table.
- **Remediation:** Connect HRIS lifecycle events directly to automated IAM/MDM/PACS tickets, add
  role-change access recertification, and standardize NDA/screening checklists.
- **References:** NIST SP 800-53 Rev. 5 (`PS-2`, `PS-3`, `PS-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.RR-02`) —
  <https://www.nist.gov/cyberframework>

### GRC-ROLE-005 Succession, Cross-Training & Key-Person Continuity

- **Requirement:** Every critical security, infrastructure, and governance role (e.g., SOC lead,
  cloud org admin, root PKI custodian, PACS admin, DB lead, incident commander) must have a **named,
  cross-trained deputy/backup** and current documented runbooks — eliminating "bus factor = 1"
  dependencies during vacations, sudden departures, or multi-day crises.
- **Security Objective:** Maintain uninterrupted security operations, recovery capacity, and
  privileged governance when key personnel are unavailable.
- **Risk:** Losing the single engineer who knows the firewall, HSM ceremonies, or backup keys can
  stall incident containment or cause catastrophic recovery delays.
- **Applicability:** All critical IT, security, compliance, and executive-crisis roles.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the critical-role continuity roster confirming every Tier-1 technical/security role
     lists at least one trained deputy and current operational runbook link.
  2. Confirm break-glass/recovery credentials and HSM quorums are never held exclusively by one
     single individual (`CRY-KM-005` context).
- **Expected Result:** Critical roles carry trained deputies, maintained runbooks, and multi-person
  custody of recovery secrets.
- **Evidence:** Critical-role deputy roster and sample runbook currency verification.
- **Remediation:** Document tribal knowledge into maintained runbooks, pair deputies during routine
  drills/rotations, and distribute recovery quorums across multiple custodians.
- **References:** NIST SP 800-53 Rev. 5 (`CP-2`, `PM-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-ROLE-006 Security Objectives & Accountability in Performance Reviews

- **Requirement:** Organizations should embed measurable **cybersecurity responsibilities and
  expectations** directly inside role descriptions and annual performance goals for leaders,
  product owners, engineers, and IT operators (rewarding secure outcomes, timely remediation, and
  risk transparency rather than solely feature-delivery speed).
- **Security Objective:** Align everyday team incentives with organizational security culture so
  controls are treated as quality engineering rather than inconvenient blockers.
- **Risk:** When bonuses reward shipping velocity exclusively while ignoring SLA breaches or repeat
  findings, teams predictably route around security gates.
- **Applicability:** All management, engineering, IT, procurement, and business-owner roles
  (`Recommended`).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample job descriptions across engineering, IT, and product/management roles confirming
     explicit security responsibilities are written into core duties.
  2. Verify leadership reinforces positive security behaviors (e.g., proactive bug reporting, clean
     remediation SLA performance) inside formal goal-setting cycles.
- **Expected Result:** Security accountability is embedded directly inside job descriptions and
  leadership incentive structures.
- **Evidence:** Sample job-description excerpts and security-goal guidance summary.
- **Remediation:** Add concise security duty clauses to standard HR job templates and incorporate
  SLA/hygiene outcomes into engineering and leadership scorecards.
- **References:** NIST CSF 2.0 (`GV.RR-02`) — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-ROLE-001 | Designated Senior Security Leader & Clear Mandate | Required | `NOT-TESTED` | | | | |
| GRC-ROLE-002 | Documented Cross-Functional RACI Matrix | Required | `NOT-TESTED` | | | | |
| GRC-ROLE-003 | Separation of Duties (SoD) Policy & Compensating Controls | Required | `NOT-TESTED` | | | | |
| GRC-ROLE-004 | Workforce Lifecycle Security (Screening, Transfer & Offboarding) | Required | `NOT-TESTED` | | | | |
| GRC-ROLE-005 | Succession, Cross-Training & Key-Person Continuity | Recommended | `NOT-TESTED` | | | | |
| GRC-ROLE-006 | Security Objectives & Accountability in Performance Reviews | Recommended | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the leadership mandates, RACI,
SoD matrix, HR lifecycle integrations, and deputy coverage actually in scope.

## 7. References

- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
