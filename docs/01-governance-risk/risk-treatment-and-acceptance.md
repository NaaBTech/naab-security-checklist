# Risk Treatment and Acceptance Checklist

## Metadata

- **Checklist ID:** GRC-TREAT
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise risk-treatment decision workflows, remediation funding,
  compensating controls, cyber-insurance/risk transfer, and formal risk-acceptance governance
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Identifying a risk in a spreadsheet accomplishes nothing until an accountable business owner
deliberately selects, funds, and executes a **risk treatment option**: *mitigate*, *avoid*,
*transfer*, or *accept*. Risk treatment differs from technical operations because **only an
accountable business leader — never a security engineer acting alone — can fund a fix or accept
material residual business exposure**.

This checklist specifies verifiable risk-treatment and acceptance governance aligned with
**NIST SP 800-39**, **NIST SP 800-37 Rev. 2**, **NIST CSF 2.0** (`GV.RM-02`, `ID.RA`), and
**NIST SP 800-53 Rev. 5** (`PM-9`, `CA-5`, `CA-6` authorization concept).

## 2. Scope

**In scope**

- Standardized risk-response selection and rationale (`GRC-TREAT-001`)
- Funded risk-mitigation plans with verified residual risk (`GRC-TREAT-002`)
- Tiered authority matrix for formal risk acceptance (`GRC-TREAT-003`)
- Time-bounded risk acceptances and mandatory renewal reviews (`GRC-TREAT-004`)
- Verified compensating controls for deferred/accepted risks (`GRC-TREAT-005`)
- Risk transfer and cyber-insurance readiness verification (`GRC-TREAT-006`)

**Out of scope**

- Initial threat/likelihood/impact scoring methodology — see
  [Security Risk Assessment](security-risk-assessment.md) (`GRC-RISK`)
- Technical policy-waiver ticketing for minor config standards — see
  [Security Policies and Procedures](security-policies-and-procedures.md) (`GRC-POL-005`)

## 3. Applicability

- Controls `GRC-TREAT-001` through `GRC-TREAT-005` apply to every material risk recorded in the
  enterprise risk register (`GRC-RISK-002`).
- Control `GRC-TREAT-006` applies to organizations using cyber insurance, contractual liability
  transfer, or indemnity clauses as part of their risk-treatment strategy.

## 4. Prerequisites

- **Access required:** Risk-treatment SOP, approval-authority matrix, risk-acceptance register
  (using e.g. `templates/risk-acceptance-template.md`), active mitigation plans, and cyber-
  insurance policy coverage summaries (excluding sensitive legal privilege memos).
- **Permissions:** Read-only auditor access to risk registers and treatment-approval records.
- **Preparation:** Reconcile open High/Critical risks (`GRC-RISK-002`) to verify every single one
  maps to an explicit, approved, funded treatment decision.
- **Authorisation:** Passive document review and risk-owner interviews require compliance/risk
  leader approval.

### Verification safety

- Accepted unmitigated risks represent sensitive exposure records; keep exported acceptance
  registers strictly inside encrypted, access-controlled audit repositories.

## 5. Security Checklist

### GRC-TREAT-001 Standardized Risk-Response Options & Documented Selection

- **Requirement:** Every material risk in the risk register must receive a formal, documented
  **treatment decision** selecting one of four recognized strategies (`NIST CSF 2.0 GV.RM-02`,
  `NIST SP 800-39`): **Mitigate** (implement/strengthen controls), **Avoid** (retire the risky
  process/asset/feature), **Transfer/Share** (contractual liability/cyber insurance — noting
  reputational/regulatory duty cannot be fully outsourced), or **Accept** (consciously retain
  exposure within approved tolerance), stating clear rationale and business owner sign-off.
- **Security Objective:** Eliminate "unattended" risks lingering in Limbo without a conscious
  funding, avoidance, transfer, or acceptance decision.
- **Risk:** Unassigned risks default silently to *unapproved acceptance*, exposing organizations to
  surprises nobody consciously agreed to carry.
- **Applicability:** All risks exceeding the low/informational threshold in the risk register.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Export open risks verifying each entry records an explicit treatment option (`Mitigate`,
     `Avoid`, `Transfer`, `Accept`), rationale, and accountable business owner.
  2. Flag any High/Critical risk lacking a formal treatment selection older than policy triage SLA
     (e.g., `<= 30 days`).
- **Expected Result:** Every material risk carries an explicit, documented, owner-backed treatment
  strategy aligned to risk appetite.
- **Evidence:** Risk-register treatment breakdown report and SLA-aging check.
- **Remediation:** Mandate a treatment-selection field in the risk register, assign decision SLAs
  for newly logged High/Critical risks, and escalate undecided items to the steering committee.
- **References:** NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>;
  NIST CSF 2.0 (`GV.RM-02`) — <https://www.nist.gov/cyberframework>

### GRC-TREAT-002 Funded Mitigation Plans & Verified Residual Risk Recalculation

- **Requirement:** Risks assigned **Mitigate** must link to a tracked **remediation plan**
  (`CA-5`, `GRC-COMP-005`) specifying concrete control changes, **committed budget/engineering
  capacity**, target completion date, and interim protections — and must **recalculate residual
  risk only *after* objective verification** confirms the new controls operate effectively (never
  lowering scores immediately upon ticket creation).
- **Security Objective:** Ensure mitigation commitments translate into funded, verified risk
  reduction rather than optimistic paper promises.
- **Risk:** Prematurely downgrading risk scores based on "planned" controls blinds executives to
  real ongoing exposure if projects slip or get deprioritized.
- **Applicability:** All risks assigned the `Mitigate` treatment option.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample 3–5 active High/Critical mitigation plans confirming assigned delivery owners, funded
     roadmap/sprint allocation, and realistic target dates.
  2. Sample recently lowered residual-risk ratings confirming independent verification evidence
     predates the score reduction.
- **Expected Result:** Mitigation plans are concretely resourced and tracked, and residual scores
  drop strictly after verified implementation.
- **Evidence:** Sampled mitigation plan tickets and post-implementation verification evidence.
- **Remediation:** Lock residual-risk score edits behind reviewer sign-off requiring attached
  implementation proof; escalate unfunded mitigation plans back to `Accept`/`Avoid` decisions.
- **References:** NIST SP 800-53 Rev. 5 (`CA-5`, `PM-9`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-37 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/37/r2/final>

### GRC-TREAT-003 Tiered Risk-Acceptance Authority Matrix

- **Requirement:** Formal **risk acceptance** must follow a leadership-approved **tiered authority
  matrix** matching risk severity to the accountable **business executive** empowered to bear the
  loss — e.g., Low = team/service owner, Medium = Director/VP + Security review, High = C-suite /
  CRO + CISO advisory sign-off, Critical = CEO / Board Risk Committee (never allowing security
  engineers or project managers alone to silently accept High/Critical business risk).
- **Security Objective:** Place risk-acceptance authority directly with the executive accountable
  for the business impact, informed by independent security advisory assessment.
- **Risk:** Allowing delivery teams to self-approve acceptance of Critical exposures creates massive
  conflicts of interest and leaves executives unaware of catastrophic liabilities.
- **Applicability:** All formal risk acceptances across enterprise, project, and audit queues.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the risk-acceptance authority matrix confirming clear role-tiered approvers aligned
     with risk-appetite bands (`GRC-GOV-002`) and explicit separation between requester and approver.
  2. Sample recent High/Critical risk acceptances confirming recorded sign-off by the properly
     authorized executive **plus** documented security-lead advisory review.
- **Expected Result:** High/Critical acceptances bear independent security advice and explicit
  executive sign-off matching the authority matrix.
- **Evidence:** Approved authority matrix and sampled signed risk-acceptance records.
- **Remediation:** Publish a binding severity-to-approver matrix, prohibit self-approval, and
  escalate any improperly approved historical acceptance for fresh executive sign-off.
- **References:** NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>;
  NIST SP 800-37 Rev. 2 (`Authorize` step) — <https://csrc.nist.gov/pubs/sp/800/37/r2/final>

### GRC-TREAT-004 Time-Bounded Risk Acceptances, Renewal & Aggregate Visibility

- **Requirement:** Every formal risk acceptance must carry a **mandatory expiration date**
  (commonly `<= 90 days` Critical, `<= 180 days` High, `<= 1 year` Medium — never indefinite
  "permanent" waivers), trigger **mandatory re-review before expiry** (plus immediate re-evaluation
  on major threat/incident changes), and display inside **aggregate executive reporting** so leaders
  see **cumulative accepted risk** rather than evaluating waivers solely one by one.
- **Security Objective:** Prevent "death by a thousand acceptances" and ensure temporary waivers
  face recurring scrutiny as threats and business stakes change.
- **Risk:** Individually "acceptable" waivers accumulate quietly into systemic fragility when
  expired acceptances are forgotten or never viewed in aggregate.
- **Applicability:** All formal risk acceptances and policy-level deferred findings.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the risk-acceptance register flagging any active acceptance missing an expiry date or
     sitting **past expiration** without renewed approval or remediation.
  2. Confirm steering-committee / executive briefings include a rolled-up summary of **total active
     accepted risks** by severity and business unit.
- **Expected Result:** Zero expired or undated acceptances linger unreviewed, and aggregate
  accepted-risk exposure is surfaced transparently to leadership.
- **Evidence:** Risk-acceptance register expiry report and executive aggregate-view excerpt.
- **Remediation:** Configure automated 30-day pre-expiry notifications in GRC tooling, enforce
  expiry dates programmatically, and add aggregate risk-acceptance counts to board packs.
- **References:** NIST SP 800-37 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/37/r2/final>;
  NIST CSF 2.0 (`GV.OV-01`, `GV.RM-02`) — <https://www.nist.gov/cyberframework>

### GRC-TREAT-005 Verified Compensating Controls for Accepted or Deferred Risks

- **Requirement:** Whenever a High/Critical control requirement is deferred or accepted (via
  `templates/risk-acceptance-template.md`), documented **compensating controls** must measurably
  reduce likelihood or blast radius (e.g., network micro-segmentation, read-only isolation,
  enhanced SOC alerting, MFA wrap), must be **independently verified active** prior to acceptance
  approval, and must be **monitored continuously** for the duration of the waiver.
- **Security Objective:** Ensure interim protection genuinely exists rather than relying on vague
  assurances ("we'll keep an eye on it").
- **Risk:** Unverified compensating controls routinely fail silently, leaving deferred Critical
  gaps completely exposed without anyone knowing.
- **Applicability:** All accepted or temporarily waived High/Critical security findings.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample active High/Critical risk acceptances verifying specific, testable compensating
     controls are named (not vague statements like "developer awareness").
  2. Inspect attached proof confirming each compensating control was verified active at approval
     and remains monitored inside `GRC-COMP-003` / SOC checks.
- **Expected Result:** Every High/Critical deferral relies on concrete, verified, monitored
  compensating controls matching the risk being buffered.
- **Evidence:** Sampled acceptance records with attached compensating-control verification proof.
- **Remediation:** Require concrete testable compensating controls plus verification evidence on
  the risk-acceptance form prior to routing to executive approvers.
- **References:** NIST SP 800-53 Rev. 5 (`CA-5`, `RA-5` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-39 —
  <https://csrc.nist.gov/pubs/sp/800/39/final>

### GRC-TREAT-006 Risk Transfer, Cyber-Insurance Alignment & Coverage Verification

- **Requirement:** Organizations relying on **cyber insurance or contractual indemnity** as a
  risk-transfer mechanism should review coverage limits, exclusions (e.g., war/state-sponsored,
  social engineering/BEC, unpatched-software warranties), sub-limits, and **underwriter security
  warranties** (MFA, immutable backups, EDR) annually with Legal/Finance/Security — ensuring
  attestations submitted to insurers are **factually accurate** and verified against live telemetry.
- **Security Objective:** Prevent false security attestations or hidden policy exclusions from
  voiding expected insurance payouts precisely when a catastrophic breach hits.
- **Risk:** Inaccurate MFA/backup answers on insurance renewal questionnaires give carriers grounds
  to deny claims during major ransomware incidents.
- **Applicability:** Organizations carrying cyber-liability insurance or relying on contractual
  risk transfer (`Recommended`).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the annual cyber-insurance renewal checklist confirming Security, Legal, and Finance
     jointly validate every technical security answer against empirical evidence (e.g., live MFA/
     EDR/backup coverage rates).
  2. Verify coverage exclusions, incident-response panel contact details, and carrier notification
     SLAs are integrated directly into `15-incident-response` playbooks.
- **Expected Result:** Risk-transfer policies align accurately with verified live controls, known
  exclusions are documented, and carrier contacts live inside IR playbooks.
- **Evidence:** Insurance warranty-verification sign-off and IR playbook carrier-contact check.
- **Remediation:** Route all insurer questionnaires through Security evidence verification before
  submission, log gaps into remediation/acceptance queues, and add carrier SLA steps to IR plans.
- **References:** NIST CSF 2.0 (`GV.RM-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-TREAT-001 | Standardized Risk-Response Options & Documented Selection | Required | `NOT-TESTED` | | | | |
| GRC-TREAT-002 | Funded Mitigation Plans & Verified Residual Risk Recalculation | Required | `NOT-TESTED` | | | | |
| GRC-TREAT-003 | Tiered Risk-Acceptance Authority Matrix | Required | `NOT-TESTED` | | | | |
| GRC-TREAT-004 | Time-Bounded Risk Acceptances, Renewal & Aggregate Visibility | Required | `NOT-TESTED` | | | | |
| GRC-TREAT-005 | Verified Compensating Controls for Accepted or Deferred Risks | Required | `NOT-TESTED` | | | | |
| GRC-TREAT-006 | Risk Transfer, Cyber-Insurance Alignment & Coverage Verification | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the risk-treatment workflow,
acceptance authority matrix, expiry registers, compensating controls, and insurance warranties in scope.

## 7. References

- NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-37 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/37/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
