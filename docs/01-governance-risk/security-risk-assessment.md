# Security Risk Assessment Checklist

## Metadata

- **Checklist ID:** GRC-RISK
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise, business-process, system, project, and third-party
  information security risk assessments supporting prioritization across all 20 domains
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Risk assessment drives every prioritization decision across cybersecurity — informing BCP/DR RTOs
(`14-backup-disaster-recovery`), incident severity tiers (`15-incident-response`), remediation
SLAs, and budget allocation. Ad-hoc or inconsistent scoring produces arbitrary lists where minor
cosmetic issues compete equally with existential threats.

This checklist specifies verifiable risk-assessment methodology and execution controls aligned
with **NIST SP 800-30 Rev. 1**, **NIST SP 800-39**, **NIST SP 800-37 Rev. 2**, **NIST SP 800-53
Rev. 5** (`RA-3`, `PM-9`), and **NIST CSF 2.0** (`GV.RM`, `ID.RA`).

## 2. Scope

**In scope**

- Standardized, repeatable risk-assessment methodology (`GRC-RISK-001`)
- Authoritative central risk register and metadata hygiene (`GRC-RISK-002`)
- Scheduled enterprise and change-triggered assessments (`GRC-RISK-003`)
- Threat, vulnerability, likelihood, and impact analysis (`GRC-RISK-004`)
- Stakeholder validation and business-context calibration (`GRC-RISK-005`)
- Threat-intelligence integration into ongoing risk updates (`GRC-RISK-006`)

**Out of scope**

- Risk response options, acceptance sign-offs, and residual risk tracking — see
  [Risk Treatment and Acceptance](risk-treatment-and-acceptance.md) (`GRC-TREAT`)
- Technical vulnerability scanning operations — see
  [Vulnerability Management](vulnerability-management.md) (`GRC-VULN`)

## 3. Applicability

- Controls `GRC-RISK-001` through `GRC-RISK-006` apply to all organizations performing enterprise,
  system, product, cloud, or supplier security risk assessments.

## 4. Prerequisites

- **Access required:** Risk-assessment methodology doc, central risk register, completed recent
  risk assessments, risk-appetite matrix (`GRC-GOV-002`), and asset inventory (`GRC-ASSET`).
- **Permissions:** Read-only auditor access to risk registers and supporting assessment artifacts.
- **Preparation:** Identify critical business services, recent major architecture/vendor changes,
  and historical incidents/audit findings feeding the risk register.
- **Authorisation:** Document review and risk-owner interviews require compliance/risk approval.

### Verification safety

- Risk registers often document unmitigated critical exposures; protect exported evidence strictly
  inside encrypted, access-controlled audit repositories.

## 5. Security Checklist

### GRC-RISK-001 Standardized Risk-Assessment Methodology & Scoring Scales

- **Requirement:** The organization must approve and apply a **documented, repeatable
  risk-assessment methodology** aligned with recognized frameworks (e.g., **NIST SP 800-30 Rev. 1**
  or quantitative models such as FAIR) defining consistent scope criteria, threat/vulnerability
  analysis steps, **likelihood and impact scales** (financial, operational, safety, regulatory,
  reputational), inherent vs residual risk calculation, and mapping directly to approved risk
  appetite thresholds (`GRC-GOV-002`).
- **Security Objective:** Ensure two assessors evaluating the same system produce comparable,
  defensible risk ratings rather than subjective guesses.
- **Risk:** Inconsistent or undefined scoring scales hide severe systemic risks behind arbitrary
  "Medium" labels and distort executive funding priorities.
- **Applicability:** All enterprise, project, system, and vendor risk assessments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the approved risk methodology verifying defined scales (likelihood, impact, inherent
     vs residual scoring, quantitative ranges where used) and explicit review/approval dates.
  2. Sample 3–5 completed risk assessments confirming teams actually followed the documented
     methodology rather than inventing ad-hoc spreadsheets.
- **Expected Result:** A current, approved risk methodology exists and is applied consistently
  across sampled assessments.
- **Evidence:** Approved risk-assessment methodology and sampled completed assessments.
- **Remediation:** Publish a standardized methodology based on NIST SP 800-30 Rev. 1, anchor impact
  tiers to measurable business thresholds, and retire conflicting local templates.
- **References:** NIST SP 800-30 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/30/r1/final>;
  NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>

### GRC-RISK-002 Centralized Risk Register & Traceability Metadata

- **Requirement:** Identified security risks must be recorded in a **single authoritative risk
  register** capturing unique risk ID, concise scenario description (threat + vulnerability +
  asset + consequence), affected asset/system (`GRC-ASSET`), **risk owner**, inherent rating,
  existing controls, residual rating, treatment plan link (`GRC-TREAT`), status, and next review date.
- **Security Objective:** Provide a unified, auditable source of truth for organizational security
  exposure across IT, audit, legal, and executive stakeholders.
- **Risk:** Scattered spreadsheets, emails, and ticket backlogs leave leaders blind to cumulative
  risk concentration and lose track of high-priority items across staff turnover.
- **Applicability:** All organizations managing enterprise security and privacy risks.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Export the active risk register checking field completeness across all open entries (zero
     unowned risks, zero blank descriptions, zero missing review dates or ratings).
  2. Verify risks link cleanly to originating sources (audit finding, pentest, incident, vendor
     review, change request) for end-to-end traceability.
- **Expected Result:** One complete, current risk register tracks every material security risk with
  assigned business ownership and traceable evidence links.
- **Evidence:** Redacted risk register export and field-completeness summary.
- **Remediation:** Consolidate shadow registers into one GRC/ticketing system, mandate owner and
  rating fields prior to saving, and perform quarterly hygiene scrubs.
- **References:** NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>;
  NIST CSF 2.0 (`GV.RM-01`, `ID.RA-01`) — <https://www.nist.gov/cyberframework>

### GRC-RISK-003 Scheduled Enterprise & Change-Triggered Risk Assessments

- **Requirement:** Organizations must conduct **formal enterprise/system risk assessments at
  least annually** (`NIST SP 800-53 RA-3`) **and** trigger targeted assessments **prior to major
  changes** — new external-facing products, cloud migrations, AI deployments, M&A integrations,
  critical vendor onboarding, material regulatory shifts, or major security incidents.
- **Security Objective:** Catch newly introduced attack surfaces and shifting threat conditions
  *before* launching changes rather than retroactively after incidents.
- **Risk:** Annual-only paper reviews miss rapid product launches, cloud shifts, or AI integrations
  that fundamentally alter organizational risk mid-year.
- **Applicability:** All business units, system owners, and product/engineering release gates.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify an enterprise-wide risk assessment completed within the past 12 months covering critical
     business systems and shared infrastructure.
  2. Sample 3–5 major recent launches/vendor onboardings/migrations confirming targeted risk
     assessments ran *before* production go-live.
- **Expected Result:** Both annual holistic assessments and change-triggered pre-launch reviews
  execute consistently with documented completion dates.
- **Evidence:** Annual risk assessment report date/summary and sampled pre-launch review records.
- **Remediation:** Embed lightweight security risk intake gates inside change management, SDLC
  architecture reviews, and procurement onboarding workflows.
- **References:** NIST SP 800-53 Rev. 5 (`RA-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-37 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/37/r2/final>

### GRC-RISK-004 Structured Threat, Vulnerability, Likelihood & Impact Analysis

- **Requirement:** Risk assessments must evaluate **realistic adversarial and non-adversarial
  threats** (external attackers, ransomware, insiders, supply chain, third-party outages, human
  error, natural hazards), known control weaknesses/vulnerabilities, **existing verified control
  effectiveness** (never crediting unverified planned controls), and concrete **likelihood and
  impact** ratings supported by evidence (loss history, pentest results, threat data).
- **Security Objective:** Prevent optimism bias and ensure risk ratings reflect actual implemented
  defenses rather than wishful design assumptions.
- **Risk:** Crediting "planned" controls or omitting non-cyber threats artificially lowers risk
  scores and masks catastrophic single-point failure scenarios.
- **Applicability:** All formal risk assessments conducted under `GRC-RISK-001`.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect sampled risk assessments verifying explicit threat sources, vulnerability evidence,
     distinction between inherent vs residual ratings, and documentation of verified existing
     controls supporting any likelihood/impact reduction.
  2. Confirm impact analysis evaluates confidentiality, integrity, **and** availability (plus
     privacy/regulatory impact where personal data is in scope).
- **Expected Result:** Risk analyses cite concrete evidence for threats, weaknesses, and existing
  control effectiveness across CIA and regulatory impact dimensions.
- **Evidence:** Sampled completed risk-assessment worksheets with evidence citations.
- **Remediation:** Require evidence links for every control credited in residual scoring, adopt
  standardized threat catalogs (`NIST SP 800-30` Appendix D/E concepts), and train assessors.
- **References:** NIST SP 800-30 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/30/r1/final>;
  NIST SP 800-53 Rev. 5 (`RA-3`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-RISK-005 Stakeholder Validation & Business-Impact Calibration

- **Requirement:** Risk ratings and impact assumptions must be **validated with accountable
  business/mission owners** — not determined solely by IT or security engineers in isolation —
  confirming downtime tolerance, financial loss exposure, regulatory penalties, and customer
  impact align accurately with operational reality (and feeding directly into `14 · Backup & DR`
  RTO/RPO targets and `15 · Incident Response` severity tiers).
- **Security Objective:** Bridge technical insight with accurate business consequence knowledge so
  critical mission workflows receive appropriate protection.
- **Risk:** Security teams acting alone frequently misjudge which systems drive actual revenue,
  safety, or regulatory exposure, leading to misallocated defensive spend.
- **Applicability:** All enterprise, mission-process, and tier-1 system risk assessments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect completed risk assessments confirming sign-off or documented workshop participation
     from business/process owners (not security staff alone).
  2. Cross-check risk-impact tiers of critical applications against BCP/DR RTO/RPO tiers confirming
     consistent prioritization.
- **Expected Result:** Business owners validate impact assumptions and risk priorities consistently
  across risk, BCP/DR, and incident-response documentation.
- **Evidence:** Business-owner sign-off records and cross-check vs DR tiering table.
- **Remediation:** Include system/business owners in risk scoring workshops and align impact
  classification tables across risk, DR, and IR standards.
- **References:** NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final>;
  NIST SP 800-37 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/37/r2/final>

### GRC-RISK-006 Threat-Intelligence & Post-Incident Feedback into Risk Posture

- **Requirement:** Organizations should continuously feed **external threat intelligence** (active
  exploitation advisories, sector ransomware trends, vendor breach notices) and **internal event
  signals** (incidents, near-misses, red-team findings, recurring audit failures) back into risk
  re-evaluation so likelihood ratings update dynamically as threats evolve (`NIST CSF 2.0 ID.RA`).
- **Security Objective:** Keep the risk register alive and responsive to real-world attacker
  activity rather than freezing assumptions between annual reviews.
- **Risk:** Ignoring active industry exploitation of deployed stacks leaves critical risks rated
  "Low likelihood" right up until compromise.
- **Applicability:** All organizations running mature risk and threat-intelligence functions
  (`Recommended`).
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect recent risk-register updates confirming entries modified outside the annual cycle in
     response to major threat advisories, pentest findings, or security incidents.
  2. Verify post-incident reviews (`15-incident-response`) include a formal step checking whether
     risk likelihood/impact ratings require recalibration.
- **Expected Result:** Risk scores respond dynamically to active threat intelligence, red-team
  results, and internal incident learnings.
- **Evidence:** Sample mid-cycle risk-score update logs linked to advisories or incident PIRs.
- **Remediation:** Add a mandatory risk-register check to PIR and major threat-advisory triage
  workflows and review top emerging threats quarterly in the steering committee.
- **References:** NIST CSF 2.0 (`ID.RA-01`, `GV.OV-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`RA-3`, `PM-16` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-RISK-001 | Standardized Risk-Assessment Methodology & Scoring Scales | Required | `NOT-TESTED` | | | | |
| GRC-RISK-002 | Centralized Risk Register & Traceability Metadata | Required | `NOT-TESTED` | | | | |
| GRC-RISK-003 | Scheduled Enterprise & Change-Triggered Risk Assessments | Required | `NOT-TESTED` | | | | |
| GRC-RISK-004 | Structured Threat, Vulnerability, Likelihood & Impact Analysis | Required | `NOT-TESTED` | | | | |
| GRC-RISK-005 | Stakeholder Validation & Business-Impact Calibration | Required | `NOT-TESTED` | | | | |
| GRC-RISK-006 | Threat-Intelligence & Post-Incident Feedback into Risk Posture | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the risk methodology, central risk
register, system assessments, and threat-feedback processes actually in scope.

## 7. References

- NIST SP 800-30 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/30/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-37 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/37/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-39 — <https://csrc.nist.gov/pubs/sp/800/39/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
