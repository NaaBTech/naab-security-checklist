# Security Governance Checklist

## Metadata

- **Checklist ID:** GRC-GOV
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise-wide executive leadership, boards/audit committees, security
  steering committees, and information security governance bodies across organizations of any size
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Effective cybersecurity begins with executive accountability, clear strategic direction, aligned
risk appetite, and formal oversight — not isolated technical tools. Without governance, security
teams lack authority to enforce baselines, budgets drift from real business risk, and critical
decisions happen informally without accountability.

This checklist specifies verifiable organizational security governance controls aligned with
**NIST CSF 2.0** (`GV.OC`, `GV.RM`, `GV.OV`), **NIST SP 800-53 Rev. 5** (`PM-1`, `PM-2`, `PM-9`,
`PL-1`), and **NIST SP 800-39**. It verifies *existence, approval, communication, and oversight*
of governance mechanisms rather than technical system configurations.

## 2. Scope

**In scope**

- Executive charter, organizational context, and security strategy (`GRC-GOV-001`)
- Formal risk appetite and risk tolerance statements (`GRC-GOV-002`)
- Security steering committee cadence and decision authority (`GRC-GOV-003`)
- Legal, regulatory, and contractual obligation tracking (`GRC-GOV-004`)
- Board and executive security oversight reporting (`GRC-GOV-005`)
- Policy-exception and governance escalation authority (`GRC-GOV-006`)

**Out of scope**

- Written policy lifecycle mechanics — see
  [Security Policies and Procedures](security-policies-and-procedures.md) (`GRC-POL`)
- Day-to-day program operations and KPI tracking — see
  [Security Program Management](security-program-management.md) (`GRC-PGM`)
- Technical domain configurations — see Domains `02`–`20`

## 3. Applicability

- Controls `GRC-GOV-001` through `GRC-GOV-006` apply to all organizations operating an enterprise
  information security program, scaled proportionally to organizational size and risk exposure.

## 4. Prerequisites

- **Access required:** Information security charter, board/steering committee minutes, risk
  appetite statements, regulatory obligation register, and organizational reporting lines.
- **Permissions:** Read-only auditor access to governance artifacts and executive-committee
  records (redacted where board-confidential).
- **Preparation:** Identify executive sponsor (e.g., CEO/COO/CRO), CISO/security leader reporting
  line, and primary legal/regulatory jurisdictions.
- **Authorisation:** Document review and stakeholder interviews require approval from the
  security leader or compliance sponsor.

### Verification safety

- Governance verification is passive and non-disruptive; protect confidential board minutes,
  pending M&A disclosures, and open legal exposures inside restricted audit working papers.

## 5. Security Checklist

### GRC-GOV-001 Security Charter, Organizational Context & Strategic Alignment

- **Requirement:** Executive leadership must approve and maintain a formal **information security
  charter and strategy** grounded in the organization's mission, business objectives, critical
  services, and stakeholder expectations (`NIST CSF 2.0 GV.OC-01`, `GV.RM-01`; `NIST SP 800-53
  PM-1`). The charter must define program scope, authority, independence from pure IT delivery
  pressure, and annual strategic review cadence.
- **Security Objective:** Anchor cybersecurity priorities directly to business mission and grant
  formal executive mandate to enforce enterprise-wide controls.
- **Risk:** Without an approved charter, security initiatives operate ad hoc, lose authority during
  business deadlines, and misalign investments away from critical organizational assets.
- **Applicability:** All organizations establishing or operating a formal security program.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the current security charter and strategy confirming executive sign-off, approval
     date within the past 12 months, explicit scope, and stated business-mission alignment.
  2. Verify the charter grants independent escalation access to senior executives or the audit
     committee.
- **Expected Result:** An executive-approved, current security charter links security objectives
  to organizational mission and grants clear enforcement and escalation authority.
- **Evidence:** Signed security charter, strategic plan, and latest annual review approval record.
- **Remediation:** Draft and approve a formal charter aligned with NIST CSF 2.0 `GV.OC`/`GV.RM`,
  establish annual executive review, and publish scope summaries to stakeholders.
- **References:** NIST CSF 2.0 (`GV.OC-01`, `GV.RM-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PM-1`, `PM-9`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-GOV-002 Formal Risk Appetite & Risk Tolerance Statements

- **Requirement:** Leadership must establish, approve, communicate, and review **risk appetite and
  risk tolerance statements** (`NIST CSF 2.0 GV.RM-02`, `NIST SP 800-39`) defining acceptable
  exposure bands across major risk categories (data breach, downtime, regulatory penalty, supply
  chain) and specifying quantitative/qualitative thresholds requiring executive escalation.
- **Security Objective:** Provide consistent, pre-agreed criteria so operators and business owners
  make aligned prioritization and risk-acceptance decisions rather than ad-hoc calls.
- **Risk:** Absent defined risk tolerance, teams either over-block low-risk work or silently accept
  critical exposures exceeding what the board is willing to bear.
- **Applicability:** All organizations operating formal risk-management processes.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review approved risk appetite/tolerance statements confirming executive sign-off, alignment
     with Enterprise Risk Management (ERM), and unambiguous escalation thresholds.
  2. Confirm downstream risk-assessment scoring matrices and acceptance authorities (`GRC-TREAT`)
     reference those exact thresholds consistently.
- **Expected Result:** Approved, current risk appetite statements translate clearly into usable
  thresholds applied across risk assessments and treatment approvals.
- **Evidence:** Executive-approved risk appetite document and mapped escalation matrix.
- **Remediation:** Workshop risk tolerance bands with executive/ERM leadership, codify escalation
  triggers (e.g., High/Critical risk acceptance requires C-suite/board sign-off), and review yearly.
- **References:** NIST CSF 2.0 (`GV.RM-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>

### GRC-GOV-003 Cross-Functional Security Steering Committee & Decision Authority

- **Requirement:** Organizations must operate a recurring **security steering committee** (or
  equivalent governance forum) uniting security, IT/engineering, legal, privacy, HR, finance, and
  business-unit leaders (`at least quarterly`), with a documented charter, quorum rules, recorded
  minutes, decision logs, and action-item tracking across enterprise security priorities.
- **Security Objective:** Prevent security from operating in a technical silo and ensure business,
  legal, and operational trade-offs receive coordinated cross-functional leadership review.
- **Risk:** Uncoordinated governance causes policy resistance, conflicting priorities, unowned
  cross-departmental risks, and slow decisions during major regulatory or architectural shifts.
- **Applicability:** Medium and large organizations (scaled executive review cadence for smaller
  teams).
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the steering committee charter, membership list, and last 12 months of meeting
     minutes verifying regular cadence, cross-functional attendance, and tracked decisions.
  2. Sample action items confirming assigned owners, target dates, and documented closure status.
- **Expected Result:** A chartered cross-functional governance committee meets on schedule with
  traceable decisions, escalated risks, and tracked action closures.
- **Evidence:** Committee charter, redacted meeting minutes, and decision/action tracker sample.
- **Remediation:** Charter a quarterly steering committee with executive sponsorship, standardize
  agendas (risks, exceptions, audits, incidents, roadmap), and track actions formally.
- **References:** NIST CSF 2.0 (`GV.OV-01`, `GV.RR-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PM-9`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-GOV-004 Legal, Regulatory & Contractual Security Obligation Register

- **Requirement:** Governance must maintain an authoritative, legal-reviewed **obligation
  register** mapping all applicable cybersecurity laws, regulations, privacy statutes, industry
  frameworks, and customer contract security commitments (`NIST CSF 2.0 GV.OC-03`), assigning an
  internal owner and review cadence so changes in jurisdictions or products update controls promptly.
- **Security Objective:** Ensure security obligations are identified proactively before launch or
  market expansion rather than discovered during regulatory inquiry or customer audit failure.
- **Risk:** Missing binding breach-notification windows, residency clauses, or sectoral mandates
  creates severe fines, contractual liability, and emergency retrofits.
- **Applicability:** All organizations subject to statutory, regulatory, or customer contract
  security commitments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the obligation register verifying coverage of active jurisdictions, customer MSA/DPA
     commitments, and named internal compliance owners.
  2. Confirm legal/compliance reviews the register at least annually and upon product launches or
     geographic expansion.
- **Expected Result:** A current, legal-validated obligation register maps external requirements to
  responsible owners and internal control domains.
- **Evidence:** Obligation register export and latest legal/compliance review sign-off.
- **Remediation:** Inventory regulatory and contractual clauses with Legal/Sales, map each entry to
  applicable internal checklists, and institute annual + change-triggered reviews.
- **References:** NIST CSF 2.0 (`GV.OC-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PM-1`, `PL-1`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-GOV-005 Board & Executive Cybersecurity Oversight Reporting

- **Requirement:** Executive leadership and the board (or audit/risk committee) must receive
  structured **periodic cybersecurity oversight briefings** (`at least semiannually`; quarterly
  preferred for high-risk/regulated entities) presenting material risk posture, key control metrics,
  open high/critical audit findings, incident trends, regulatory changes, third-party exposures, and
  resourcing adequacy — enabling informed oversight (`NIST CSF 2.0 GV.OV-01`).
- **Security Objective:** Equip fiduciary leaders with decision-useful risk intelligence rather
  than raw technical vulnerability dumps.
- **Risk:** Lack of board visibility hides systemic under-resourcing, chronic overdue critical
  risks, and strategic exposures until a public breach forces crisis oversight.
- **Applicability:** All corporate entities with executive boards, owners, or audit committees.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the dates and sanitized agenda/summaries of the last 2–4 executive/board briefings
     confirming regular cadence and balanced risk, compliance, incident, and budget coverage.
  2. Verify leadership feedback or directives recorded during briefings translate into tracked
     governance adjustments.
- **Expected Result:** Regular, risk-oriented oversight packages reach leadership and drive
  documented strategic decisions and funding adjustments.
- **Evidence:** Redacted board/executive briefing schedule, agenda outline, and oversight minutes.
- **Remediation:** Establish a concise quarterly executive risk dashboard aligned to risk appetite
  and schedule recurring briefings with leadership/audit committee.
- **References:** NIST CSF 2.0 (`GV.OV-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>

### GRC-GOV-006 Governance Escalation Paths & Authority for Disputed Risk Decisions

- **Requirement:** The governance framework must define unambiguous **escalation paths** resolving
  deadlocks between business delivery speed and security policy enforcement — empowering the CISO
  (or security lead) to escalate unacceptable exposures formally to executive risk owners and
  requiring documented sign-off (never silent verbal override) whenever mandatory controls are
  deferred or bypassed.
- **Security Objective:** Ensure high-impact security objections cannot be buried quietly beneath
  operational reporting lines.
- **Risk:** Informal verbal overrides ("just ship it, we'll fix it later") erode accountability
  and leave organizations carrying unapproved, uncompensated critical risks.
- **Applicability:** All organizations operating formal policy enforcement and risk governance.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect governance escalation procedures confirming explicit severity-based escalation tiers
     up to the CEO/board and independent reporting access for security leadership.
  2. Sample recent disputed or urgent deployment waivers confirming documented sign-off by the
     authorized accountable executive rather than informal chat/verbal overrides.
- **Expected Result:** Clear escalation tiers and non-retaliatory reporting paths operate in
  practice, eliminating undocumented overrides of mandatory controls.
- **Evidence:** Escalation procedure document and sample recorded exception/escalation decision.
- **Remediation:** Publish an authority matrix linking risk ratings to executive approvers, ensure
  direct security escalation access to leadership, and prohibit informal policy overrides.
- **References:** NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>;
  NIST CSF 2.0 (`GV.RR-02`, `GV.RM-02`) — <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-GOV-001 | Security Charter, Organizational Context & Strategic Alignment | Required | `NOT-TESTED` | | | | |
| GRC-GOV-002 | Formal Risk Appetite & Risk Tolerance Statements | Required | `NOT-TESTED` | | | | |
| GRC-GOV-003 | Cross-Functional Security Steering Committee & Decision Authority | Required | `NOT-TESTED` | | | | |
| GRC-GOV-004 | Legal, Regulatory & Contractual Security Obligation Register | Required | `NOT-TESTED` | | | | |
| GRC-GOV-005 | Board & Executive Cybersecurity Oversight Reporting | Required | `NOT-TESTED` | | | | |
| GRC-GOV-006 | Governance Escalation Paths & Authority for Disputed Risk Decisions | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the executive committees, charters,
obligation registers, and oversight cadences actually in scope.

## 7. References

- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
