# Security Program Management Checklist

## Metadata

- **Checklist ID:** GRC-PGM
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise cybersecurity program operations, multi-year roadmaps,
  security budgeting, KPI/KRI scorecards, architecture-review intake, and continuous improvement
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Even strong policies and tools stagnate without disciplined **program management** connecting
strategy to funded execution, measurable KPIs/KRIs, project-intake security gates, and regular
maturity reviews. Without a living roadmap and resourced plan, security teams stay trapped in
reactive firefighting while foundational risks compound year over year.

This checklist specifies verifiable program-management controls aligned with **NIST SP 800-53
Rev. 5** (`PM-1`, `PM-3`, `PM-4`, `PM-9`, `SA-3`), **NIST CSF 2.0** (`GV.RM`, `GV.OV`), and
**OWASP ASVS 5.0.0** governance context.

## 2. Scope

**In scope**

- Risk-prioritized multi-year security roadmap and milestones (`GRC-PGM-001`)
- Dedicated security resourcing, staffing, and budget planning (`GRC-PGM-002`)
- Outcome-focused KPIs, KRIs, and executive scorecards (`GRC-PGM-003`)
- Security architecture review embedded in project intake (`GRC-PGM-004`)
- Program maturity assessments and target-profile benchmarking (`GRC-PGM-005`)
- Cross-domain lessons learned and continuous program improvement (`GRC-PGM-006`)

**Out of scope**

- Board governance charter and committee authority — see
  [Security Governance](security-governance.md) (`GRC-GOV`)
- Secure coding pipelines and CI/CD technical checks — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)

## 3. Applicability

- Controls `GRC-PGM-001` through `GRC-PGM-006` apply to all organizations operating an ongoing
  information security program, scaled proportionally to organizational size and risk exposure.

## 4. Prerequisites

- **Access required:** Annual/multi-year security roadmap, budget allocation summary, KPI/KRI
  scorecards, architecture-review/intake queue, and recent maturity assessment reports.
- **Permissions:** Read-only auditor access to program-management artifacts and sanitized budget/
  staffing summaries.
- **Preparation:** Identify active strategic initiatives, known resource bottlenecks, and major
  upcoming business launches requiring security engineering support.
- **Authorisation:** Passive document review and program-lead interviews require owner approval.

### Verification safety

- Treat detailed budget figures, staffing plans, and unpatched roadmap gaps as confidential
  internal records stored strictly inside approved audit repositories.

## 5. Security Checklist

### GRC-PGM-001 Risk-Prioritized Security Roadmap & Execution Tracking

- **Requirement:** The security program must maintain a **rolling 12–36 month roadmap** aligned to
  the organization's strategic charter (`GRC-GOV-001`), risk register (`GRC-RISK`), and audit POA&M
  (`GRC-COMP-005`), translating priorities into **funded projects with named owners, measurable
  milestones, dependencies, and quarterly progress reviews** (`NIST SP 800-53 PM-1`, `PM-4`).
- **Security Objective:** Shift security operations from purely reactive firefighting to planned,
  risk-reducing execution delivering measurable posture gains each quarter.
- **Risk:** Operating without a prioritized roadmap causes endless urgent pivots, unfinished tool
  rollouts, and chronic neglect of foundational architecture risks.
- **Applicability:** All enterprise information security programs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the active security roadmap confirming traceable links back to top enterprise risks,
     regulatory obligations, and maturity gaps — with named owners and milestone dates.
  2. Review last 2–4 quarterly status updates verifying milestones track honestly (delays flagged
     and re-baselined rather than hidden).
- **Expected Result:** A living, risk-linked roadmap guides funded security initiatives with
  consistent quarterly progress tracking.
- **Evidence:** Current security roadmap export and quarterly milestone-review summary.
- **Remediation:** Build a 12-month prioritized roadmap anchored in top risk-register items,
  assign accountable delivery owners, and review execution quarterly in steering committee.
- **References:** NIST SP 800-53 Rev. 5 (`PM-1`, `PM-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.RM-01`, `GV.OV-01`) —
  <https://www.nist.gov/cyberframework>

### GRC-PGM-002 Security Budget, Staffing & Resource-Adequacy Governance

- **Requirement:** Organizations must formally document and review **cybersecurity resource plans**
  (`NIST SP 800-53 PM-3`, `GV.RR-03` context) — covering staffing/headcount, training, tooling,
  independent testing, incident-response retainers, and modernization budgets — linking unfunded
  critical demands explicitly back to **risk-acceptance decisions** (`GRC-TREAT`) so resource
  constraints never masquerade as resolved controls.
- **Security Objective:** Ensure security commitments match actual funding and skilled capacity,
  making resource trade-offs visible and consciously approved by leadership.
- **Risk:** Underfunding critical monitoring, patching, or cloud-security skills while mandating
  strict policies guarantees burnout, ignored alerts, and silent control failure.
- **Applicability:** All organizations operating formal security budgets and teams.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review annual security budgeting materials confirming explicit alignment to roadmap projects,
     mandatory compliance needs, IR retainer readiness, and team training/retention.
  2. Verify unapproved/deferred critical security budget requests translate explicitly into tracked
     residual risk statements visible to executive leadership.
- **Expected Result:** Security resourcing is planned annually, linked to actual risk priorities,
  and transparently escalated when gaps exceed tolerance.
- **Evidence:** Sanitized budget-planning framework/summary and capacity-review notes.
- **Remediation:** Tie security budget requests directly to quantified risk-reduction outcomes and
  regulatory obligations; log unfunded critical gaps formally for executive acceptance.
- **References:** NIST SP 800-53 Rev. 5 (`PM-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.OV-01`) —
  <https://www.nist.gov/cyberframework>

### GRC-PGM-003 Actionable KPI / KRI Metrics & Executive Scorecards

- **Requirement:** Program management must track and publish **periodic security KPIs and KRIs**
  measuring **control coverage, effectiveness, and risk trend** — not vanity activity counts —
  such as MFA/EDR/encryption coverage, authenticated scan coverage, MTTR for KEV/Critical CVEs,
  MTTD/MTTR for incidents, overdue exception count, training/report rates, and vendor-review
  currency, complete with **target thresholds and data-source provenance**.
- **Security Objective:** Provide objective, repeatable signals proving whether security posture
  is genuinely improving or silently degrading over time.
- **Risk:** Reporting "5 million firewall blocks" communicates nothing about real risk while hiding
  falling EDR coverage or aging critical vulnerabilities.
- **Applicability:** All enterprise security programs reporting to management or governance.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the active KPI/KRI scorecard verifying metrics define exact formulas, authoritative
     data sources, target thresholds, review cadence, and historical trend lines.
  2. Confirm red/amber threshold breaches trigger assigned corrective actions tracked to closure.
- **Expected Result:** Clear, reproducible outcome metrics track posture trends consistently and
  drive management intervention when thresholds slip.
- **Evidence:** Current sanitized KPI/KRI scorecard and metric-definition dictionary.
- **Remediation:** Retire vanity counts, automate core metric pulls from authoritative tools (IdP,
  VM, EDR, SIEM, GRC), define green/amber/red targets, and review monthly.
- **References:** NIST CSF 2.0 (`GV.OV-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`CA-7`, `PM-4`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-PGM-004 Security Architecture Review & Design-Time Intake Gates

- **Requirement:** New systems, major product features, cloud migrations, M&A integrations, and
  AI launches must pass through a **lightweight, documented security intake and architecture
  review** *during design* (`SA-3`, `NIST SP 800-37 Rev. 2`) — applying threat modeling, data-
  classification checks, applicable domain checklists/profiles (`docs/profiles/`), and clear
  go-live security gates before production exposure.
- **Security Objective:** Catch costly structural flaws (missing auth boundaries, wrong tenancy,
  unapproved data flows) cheaply during design rather than after production launch.
- **Risk:** Bringing security in only days before launch turns necessary fixes into schedule wars
  and rushed permanent workarounds.
- **Applicability:** All engineering, IT, cloud, product, and AI delivery portfolios.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the project/architecture intake process confirming explicit trigger criteria, threat-
     modeling expectations, and defined go-live sign-off rules.
  2. Sample 3–5 recent major initiatives confirming security design review completed early in the
     lifecycle with findings tracked to closure before production launch.
- **Expected Result:** Major changes consistently enter security architecture review during design,
  producing actionable control requirements tracked prior to launch.
- **Evidence:** Architecture-review SOP and sampled completed design-review tickets.
- **Remediation:** Embed self-service security intake questionnaires inside project/RFC templates,
  publish clear fast-track rules for low-risk changes, and track design-review SLAs.
- **References:** NIST SP 800-53 Rev. 5 (`SA-3`, `PL-8` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-37 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/37/r2/final>

### GRC-PGM-005 Periodic Program Maturity Assessment & Target Profile

- **Requirement:** Organizations should evaluate overall **cybersecurity program maturity at least
  annually** against an authoritative framework (e.g., **NIST CSF 2.0 Current vs Target Profile**)
  documenting honest current-state ratings, prioritized target states aligned to risk appetite, and
  year-over-year progress — using external/independent calibration periodically to reduce self-
  scoring bias.
- **Security Objective:** Maintain an objective macro-level view of program strengths, systemic
  weaknesses, and multi-year investment effectiveness.
- **Risk:** Without periodic holistic benchmarking, organizations over-invest in familiar tools
  while neglecting entire weak domains (e.g., recovery, supply chain, or AI governance).
- **Applicability:** All organizations maturing structured enterprise security programs
  (`Recommended`).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the latest current-vs-target framework maturity assessment confirming evidence-backed
     ratings across all functions (`Govern`, `Identify`, `Protect`, `Detect`, `Respond`, `Recover`).
  2. Verify identified priority gaps feed directly into next year's security roadmap (`GRC-PGM-001`).
- **Expected Result:** Annual evidence-based maturity profiles track steady movement toward target
  posture and inform strategic roadmap investment.
- **Evidence:** Latest CSF 2.0 current/target profile comparison and roadmap mapping.
- **Remediation:** Conduct an evidence-backed annual NIST CSF 2.0 self-assessment (periodically
  independently validated) and align budget/roadmap goals directly to priority tier gaps.
- **References:** NIST CSF 2.0 (`GV.OV-01`, Current/Target Profiles) —
  <https://www.nist.gov/cyberframework>

### GRC-PGM-006 Cross-Domain Lessons Learned & Continuous Program Improvement

- **Requirement:** The program must operate a formal **continuous-improvement feedback loop**
  synthesizing insights from incidents/PIRs (`15-incident-response`), red-team/pentest trends,
  audit findings (`GRC-COMP`), near-misses, and regulatory updates directly into **updated
  policies, standards, checklists, training, and architecture patterns** — verifying root-cause
  fixes prevent recurrence of systemic issue classes.
- **Security Objective:** Make the security program smarter and more resilient after every event
  rather than repeatedly fixing identical failures in isolation.
- **Risk:** Failing to institutionalize lessons learned wastes painful incident experience and
  guarantees recurring findings across teams and business units.
- **Applicability:** All enterprise security programs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample recent major incidents, pentests, or audit themes tracing how systemic root causes
     produced updated standards, golden templates, training modules, or automated guardrails.
  2. Verify quarterly steering-committee agendas review recurring systemic themes explicitly.
- **Expected Result:** Operational findings drive measurable upstream updates to policies,
  architecture templates, automation, and training.
- **Evidence:** Sample finding-to-standard-update trace records and quarterly theme summary.
- **Remediation:** Add a mandatory "systemic prevention action" field to PIRs and major audit
  reviews, linking themes directly to roadmap/standards backlog tickets.
- **References:** NIST CSF 2.0 (`GV.OV-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PM-9`, `IR-4` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-PGM-001 | Risk-Prioritized Security Roadmap & Execution Tracking | Required | `NOT-TESTED` | | | | |
| GRC-PGM-002 | Security Budget, Staffing & Resource-Adequacy Governance | Required | `NOT-TESTED` | | | | |
| GRC-PGM-003 | Actionable KPI / KRI Metrics & Executive Scorecards | Required | `NOT-TESTED` | | | | |
| GRC-PGM-004 | Security Architecture Review & Design-Time Intake Gates | Required | `NOT-TESTED` | | | | |
| GRC-PGM-005 | Periodic Program Maturity Assessment & Target Profile | Recommended | `NOT-TESTED` | | | | |
| GRC-PGM-006 | Cross-Domain Lessons Learned & Continuous Program Improvement | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the security roadmap, resourcing
plan, KPI/KRI scorecards, architecture-intake gates, and maturity reviews actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-37 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/37/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
