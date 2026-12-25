# Security Compliance and Auditing Checklist

## Metadata

- **Checklist ID:** GRC-COMP
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Internal audit programs, external certifications/attestations
  (SOC 2, ISO/IEC 27001, PCI DSS, HIPAA, GDPR), continuous control monitoring, and CAPA tracking
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Compliance and auditing provide **objective, evidence-backed proof** that designed controls
actually operate consistently over time. Without structured cross-framework mapping, independent
internal audits, immutable evidence retention, and tracked corrective-action plans (POA&M/CAPA),
teams scramble through ad-hoc screenshot marathons before every audit and miss silent control drift
between assessments.

This checklist specifies verifiable compliance and auditing governance aligned with **NIST SP
800-53 Rev. 5** (`CA-2`, `CA-5`, `CA-7`), **NIST SP 800-53A Rev. 5**, **NIST SP 800-37 Rev. 2**,
and **NIST CSF 2.0** (`GV.OC`, `GV.OV`).

## 2. Scope

**In scope**

- Unified control framework and cross-standard mapping (`GRC-COMP-001`)
- Independent internal and external audit cadence (`GRC-COMP-002`)
- Continuous control monitoring (CCM) between audits (`GRC-COMP-003`)
- Tamper-resistant audit evidence collection and retention (`GRC-COMP-004`)
- Audit finding management and CAPA / POA&M closure (`GRC-COMP-005`)
- Auditor independence, scoping honesty, and non-retaliation (`GRC-COMP-006`)

**Out of scope**

- Log pipelines and SIEM event retention tooling — see
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md)
- External legal interpretation of regulations — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md)

## 3. Applicability

- Controls `GRC-COMP-001` through `GRC-COMP-006` apply to all organizations demonstrating
  assurance internally to boards/regulators or externally to customers and auditors.

## 4. Prerequisites

- **Access required:** Annual audit plan, framework control matrix, recent internal/external audit
  reports, POA&M/CAPA tracker, continuous-monitoring dashboards, and evidence-retention policies.
- **Permissions:** Read-only auditor access to compliance platforms and sample evidence artifacts.
- **Preparation:** Identify all active compliance frameworks, external audit cycles, and regulatory
  reporting deadlines.
- **Authorisation:** Passive document review and stakeholder interviews require compliance sponsor
  approval.

### Verification safety

- Restrict access to unredacted external audit findings and regulatory correspondence strictly to
  authorized reviewers inside encrypted storage.

## 5. Security Checklist

### GRC-COMP-001 Unified Control Framework & Cross-Standard Traceability

- **Requirement:** Organizations subject to multiple standards or contractual obligations should
  maintain a **unified internal control framework** mapping each internal control once to every
  applicable external requirement (e.g., NIST CSF 2.0, SP 800-53, OWASP ASVS, customer addenda) —
  distinguishing `Direct`, `Partial`, and `Related` coverage honestly without duplicating
  contradictory audits ("test once, satisfy many").
- **Security Objective:** Eliminate conflicting duplicate compliance requests and maintain clear
  visibility into exact control gaps when new regulations or customer questionnaires arrive.
- **Risk:** Tracking frameworks in isolated spreadsheets causes duplicate evidence requests, missed
  cross-cutting gaps, and overstated "equivalent" compliance claims.
- **Applicability:** All organizations managing two or more regulatory, audit, or customer
  security frameworks.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the control-to-framework traceability matrix verifying internal control IDs link to
     exact external requirement versions and scope-difference notes where partial.
  2. Confirm updates to internal controls or new obligations trigger matrix synchronization.
- **Expected Result:** One authoritative control library traces cleanly across active obligations
  with honest gap/partial labeling.
- **Evidence:** Sample unified control-mapping export and change-maintenance procedure.
- **Remediation:** Consolidate siloed framework spreadsheets into a unified control catalog using
  exact versioned identifiers (mirroring `docs/mappings/` conventions).
- **References:** NIST CSF 2.0 (`GV.OC-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PL-2`, `CA-2`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-COMP-002 Risk-Based Internal & External Audit Program

- **Requirement:** Organizations must execute a **formal annual audit plan** covering high-risk
  domains and mandatory external attestations (`NIST SP 800-53 CA-2`, `SP 800-53A Rev. 5`) —
  combining **independent internal audits** (testing design *and* operating effectiveness using
  reproducible sampling) with accredited **external assessments** (e.g., SOC 2 Type II, ISO/IEC
  27001, PCI DSS where applicable).
- **Security Objective:** Verify independently that documented controls actually operate throughout
  the entire review period rather than only on audit day.
- **Risk:** Relying solely on self-attestation hides failing backups, stale access reviews, and
  unmonitored drift until regulators or customers discover them.
- **Applicability:** All organizations operating formal assurance or regulated programs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the approved annual audit plan and completion status covering the last 12–24 months.
  2. Inspect completed internal/external audit reports verifying defined scope boundaries, sample
     methodology, test dates, and clear pass/exception conclusions.
- **Expected Result:** Scheduled internal and external audits execute consistently against clear
  risk-based scopes with reproducible assessment procedures.
- **Evidence:** Annual audit plan, completed report covers/summaries, and attestation dates.
- **Remediation:** Establish an annual risk-based internal audit calendar aligned with `SP 800-53A`
  testing methods and track external audit milestones continuously.
- **References:** NIST SP 800-53 Rev. 5 (`CA-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53A Rev. 5 —
  <https://csrc.nist.gov/pubs/sp/800/53/a/r5/final>

### GRC-COMP-003 Continuous Control Monitoring (CCM) Between Audits

- **Requirement:** Critical automated controls (MFA enforcement, disk encryption, public-bucket
  blocking, backup success, endpoint EDR health, patching SLAs, logging ingestion) must be tracked
  via **continuous automated monitoring** (`NIST SP 800-53 CA-7`) alerting owners immediately upon
  drift rather than waiting 12 months for annual audit sampling to spot failures.
- **Security Objective:** Convert point-in-time annual compliance checks into ongoing real-time
  assurance catching control regressions inside hours or days.
- **Risk:** Controls that pass during audit week often drift disabled months later, leaving the
  organization exposed for the majority of the year.
- **Applicability:** All enterprise cloud, IAM, endpoint, and security-operations environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CCM / GRC / CSPM dashboards confirming automated continuous tests cover core control
     families with live pass/fail status and owner alert routing.
  2. Sample a recent detected control-drift alert verifying timely triage and restoration.
- **Expected Result:** Key controls emit automated continuous posture metrics with active drift
  alerting and measurable mean-time-to-remediate.
- **Evidence:** CCM dashboard snapshot and sample drift-alert remediation ticket.
- **Remediation:** Automate API-driven posture checks (CSPM, MDM, IAM, SIEM health) feeding a
  centralized compliance dashboard with alert thresholds and owner routing.
- **References:** NIST SP 800-53 Rev. 5 (`CA-7`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-37 Rev. 2 —
  <https://csrc.nist.gov/pubs/sp/800/37/r2/final>

### GRC-COMP-004 Audit Evidence Integrity, Provenance & Retention

- **Requirement:** Evidence collected to demonstrate control operation must be **authentic,
  timestamped, reproducible** (e.g., exact query/command + date + population scope — never cropped
  undated screenshots), stored in **access-controlled, tamper-resistant repositories**, and retained
  for the full statutory/contractual audit window (commonly `>= 3–7 years` depending on sector)
  with strict redaction of unnecessary credentials or raw customer PII.
- **Security Objective:** Maintain defensible, unaltered audit trails supporting regulatory
  inquiries and preventing accidental leakage of secrets inside evidence bundles.
- **Risk:** Incomplete or editable evidence fails external audit sampling, while attaching raw
  unredacted secrets/PII inside GRC tickets creates a secondary data-breach target.
- **Applicability:** All internal and external compliance evidence repositories.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Sample stored evidence items confirming source provenance, full capture timestamp, query/
     population context, and absence of unmasked passwords/tokens/keys.
  2. Verify evidence repository RBAC, immutability/version history, and retention settings match
     applicable legal/audit periods.
- **Expected Result:** Evidence artifacts carry complete provenance/timestamps, remain protected
  against silent tampering, omit raw secrets, and meet retention mandates.
- **Evidence:** Sampled evidence-quality audit log and repository retention/RBAC config.
- **Remediation:** Standardize evidence-capture templates (full query + timestamp + scope), scan
  evidence uploads for secrets, and enable immutable versioned archive storage.
- **References:** NIST SP 800-53 Rev. 5 (`CA-2`, `AU-9` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-53A Rev. 5 —
  <https://csrc.nist.gov/pubs/sp/800/53/a/r5/final>

### GRC-COMP-005 Corrective Action Plans (POA&M / CAPA) & Verified Closure

- **Requirement:** Every audit finding, control deficiency, or compliance gap must enter a tracked
  **Plan of Action & Milestones (POA&M) / CAPA register** (`NIST SP 800-53 CA-5`) assigning risk
  severity, root cause, corrective action, **named owner**, milestone dates, and compensating
  controls — requiring **independent evidence-backed retest** before closure and executive review
  for any overdue milestone or repeated finding.
- **Security Objective:** Ensure audit findings actually drive durable root-cause remediation
  rather than recycling identically year after year.
- **Risk:** Closing findings on paper promises or letting repeat findings linger unescalated
  destroys audit credibility and exposes known gaps to attackers.
- **Applicability:** All internal/external audit findings, pentest gaps, and self-identified issues.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the POA&M/CAPA tracker verifying all open findings assign owner, severity, target
     date, remediation plan, and current status; flag overdue or repeat items.
  2. Sample 3–5 closed findings confirming independent auditor/reviewer sign-off backed by post-
     remediation evidence.
- **Expected Result:** Findings track cleanly from discovery through root-cause fix and
  independently verified closure, with overdue items escalated to leadership.
- **Evidence:** Redacted POA&M/CAPA register export and sampled closure verification records.
- **Remediation:** Centralize findings across internal/external audits into one POA&M tracker,
  require retest evidence before closure, and report aging monthly to steering committee.
- **References:** NIST SP 800-53 Rev. 5 (`CA-5`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.OV-01`) —
  <https://www.nist.gov/cyberframework>

### GRC-COMP-006 Assessor Independence, Scope Transparency & Honesty

- **Requirement:** Audit and assessment activities must enforce **separation of duties /
  assessor independence** (control owners do not audit or formally attest to their own controls),
  document **exact in-scope vs excluded systems and sampling limits** transparently (no silent
  omission of troubled legacy units), and protect internal auditors and staff reporting compliance
  concerns against retaliation.
- **Security Objective:** Preserve trustworthy, unbiased assurance so leadership receives honest
  risk visibility rather than curated "green-washed" audit results.
- **Risk:** Excluding problem systems from audit scope or allowing teams to grade their own work
  produces misleading clean reports right before catastrophic failures.
- **Applicability:** All internal and third-party security/compliance assessments.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify internal audit reports functionally to an independent authority (e.g., Audit Committee/
     CFO/CEO) separate from IT/engineering operations owning the tested controls.
  2. Inspect recent audit charters confirming explicit written scope boundaries, exclusions, and
     rationale signed off prior to fieldwork.
- **Expected Result:** Assessors maintain functional independence, report scopes honestly without
  cherry-picking, and operate under anti-retaliation protections.
- **Evidence:** Audit charter independence clause and sample signed scope statement.
- **Remediation:** Separate internal audit reporting lines from operational IT, mandate written
  exclusion justifications reviewed by leadership, and enforce non-retaliation policies.
- **References:** NIST SP 800-53 Rev. 5 (`CA-2(1)`, `AC-5` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.OV-01`) —
  <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-COMP-001 | Unified Control Framework & Cross-Standard Traceability | Recommended | `NOT-TESTED` | | | | |
| GRC-COMP-002 | Risk-Based Internal & External Audit Program | Required | `NOT-TESTED` | | | | |
| GRC-COMP-003 | Continuous Control Monitoring (CCM) Between Audits | Required | `NOT-TESTED` | | | | |
| GRC-COMP-004 | Audit Evidence Integrity, Provenance & Retention | Required | `NOT-TESTED` | | | | |
| GRC-COMP-005 | Corrective Action Plans (POA&M / CAPA) & Verified Closure | Required | `NOT-TESTED` | | | | |
| GRC-COMP-006 | Assessor Independence, Scope Transparency & Honesty | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the compliance frameworks, audit
plan, CCM dashboards, evidence archives, and POA&M trackers actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53A Rev. 5 — <https://csrc.nist.gov/pubs/sp/800/53/a/r5/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-37 Rev. 2 — <https://csrc.nist.gov/pubs/sp/800/37/r2/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
