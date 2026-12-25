# Security Policies and Procedures Checklist

## Metadata

- **Checklist ID:** GRC-POL
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Organization-wide information security policy hierarchy (policies,
  standards, procedures, guidelines), document control repositories, and staff attestation systems
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Security policies translate leadership's risk appetite into clear, enforceable obligations, while
standards and procedures explain how teams implement and verify them. Shelfware PDFs buried in
stale drives — lacking owners, approval dates, staff distribution, or exception tracking — fail
both operational enforcement and external audits.

This checklist verifies the *existence, approval, hierarchy, distribution, review, and exception
control* of organizational policy documents aligned with **NIST CSF 2.0** (`GV.PO-01`), **NIST SP
800-53 Rev. 5** (`PL-1`, `-1` family policies), and **CIS Controls v8.1** alignment. It does not
prescribe verbatim policy text.

## 2. Scope

**In scope**

- Structured policy hierarchy and completeness (`GRC-POL-001`)
- Formal approval, document control, and version history (`GRC-POL-002`)
- Accessible distribution and staff acknowledgment tracking (`GRC-POL-003`)
- Scheduled policy review and change-triggered updates (`GRC-POL-004`)
- Time-bounded policy exception and waiver management (`GRC-POL-005`)
- Policy enforcement monitoring and non-compliance handling (`GRC-POL-006`)

**Out of scope**

- Technical system settings implementing policies — see Domains `02`–`20`
- Risk acceptance methodology for residual risk — see
  [Risk Treatment and Acceptance](risk-treatment-and-acceptance.md) (`GRC-TREAT`)

## 3. Applicability

- Controls `GRC-POL-001` through `GRC-POL-006` apply across the entire organization, covering
  employees, contractors, and temporary workers subject to security policies.

## 4. Prerequisites

- **Access required:** Central policy repository/intranet, policy index, approval logs, version
  history, LMS/attestation completion reports, and exception register.
- **Permissions:** Read-only auditor access to published policies and anonymized attestation rates.
- **Preparation:** Obtain the list of all active policies, standards, and core operational SOPs
  plus applicable regulatory/audit policy mandates.
- **Authorisation:** Passive document and workflow inspection requires compliance/security approval.

### Verification safety

- Document review is passive and non-disruptive; never alter live policy approval dates or push
  unapproved draft revisions to employee-facing portals during audits.

## 5. Security Checklist

### GRC-POL-001 Structured Policy Hierarchy & Core Coverage

- **Requirement:** The organization must maintain a clearly tiered **security policy hierarchy**
  separating **policies** (mandatory high-level intent), **standards** (mandatory measurable
  technical/operational baselines), **procedures/SOPs** (step-by-step execution), and **guidelines**
  (advisory best practices) — covering all material operational domains (e.g., acceptable use,
  access control, data classification, cryptography, vulnerability/patch management, incident
  response, backup/DR, third-party risk, secure development, physical security, and AI use).
- **Security Objective:** Keep high-level obligations stable while allowing technical standards and
  procedures to evolve cleanly without contradicting leadership policy.
- **Risk:** Mixing granular firewall parameters into executive policies causes rapid staleness,
  while omitting core policy topics leaves operators without defensible expectations.
- **Applicability:** All organizations operating formal information security governance.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the master policy register confirming clear tier definitions (policy vs standard vs
     procedure vs guideline) and absence of conflicting requirements across documents.
  2. Verify coverage maps against applicable organizational risk domains and regulatory mandates.
- **Expected Result:** A coherent, non-contradictory policy hierarchy covers every material domain
  with clear mandatory vs advisory wording (`must`/`shall` vs `should`/`may`).
- **Evidence:** Master policy index and domain-coverage mapping table.
- **Remediation:** Refactor monolithic documents into concise policies + maintained standards/SOPs,
  author missing core topic policies, and standardize normative keywords.
- **References:** NIST CSF 2.0 (`GV.PO-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PL-1`, `AC-1`, `PM-1`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-POL-002 Document Control, Named Ownership & Formal Approval

- **Requirement:** Every policy, standard, and operational procedure must carry standardized
  **document-control metadata** — unique ID, title, version number, named **document owner**,
  **executive approver** (separate from author where feasible), approval date, effective date,
  next review date, classification, and change-log summary — stored inside a single authoritative
  version-controlled repository with unauthorized editing restricted.
- **Security Objective:** Guarantee readers always follow the single current, legitimately approved
  version rather than obsolete local PDF copies or unapproved drafts.
- **Risk:** Uncontrolled drafts circulating by email or SharePoint duplicates cause teams to follow
  outdated rules and fail audit traceability checks.
- **Applicability:** All published security policies, standards, and core SOPs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample policies across domains confirming complete metadata headers, authorized approval
     signatures/PR merges, and intact version history.
  2. Verify write/publish permissions on the policy repository restrict edits strictly to approved
     document-control roles/workflows.
- **Expected Result:** Every published policy displays complete control metadata, authoritative
  approval, and immutable version history in one canonical location.
- **Evidence:** Sampled policy metadata audit table and repository permission settings.
- **Remediation:** Standardize a policy metadata template, consolidate duplicate copies into a
  single portal/GitOps repo, and enforce approval workflows before publication.
- **References:** NIST SP 800-53 Rev. 5 (`PL-1`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.PO-01`) —
  <https://www.nist.gov/cyberframework>

### GRC-POL-003 Distribution, Accessibility & Recorded Staff Acknowledgment

- **Requirement:** Approved security policies must be **readily accessible** to all in-scope
  employees, contractors, and third parties (plain language, searchable portal), actively
  communicated upon publication or material revision, and require **tracked acknowledgment** upon
  **onboarding and at least annually** for core user-facing policies (e.g., Acceptable Use, Code of
  Conduct, Data Handling, AI Acceptable Use).
- **Security Objective:** Ensure personnel cannot reasonably claim ignorance of mandatory security
  obligations and establish enforceable accountability.
- **Risk:** Unpublished policies buried inside restricted folders cannot be followed by staff and
  fail compliance/disciplinary enforceability requirements.
- **Applicability:** All employees, contractors, and privileged users subject to corporate policies.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify the policy portal is readable by all active staff and search returns current versions
     only (archived versions clearly marked superseded).
  2. Export onboarding and annual policy-attestation completion reports verifying >= target
     completion SLA (e.g., `>= 98%`, with active manager escalation for overdue personnel).
- **Expected Result:** Current policies are easily discoverable, material updates are announced,
  and tracked staff acknowledgments meet completion targets.
- **Evidence:** Policy-portal accessibility check and latest attestation completion dashboard.
- **Remediation:** Publish policies to a searchable company-wide portal, integrate mandatory policy
  attestation into HR onboarding + annual LMS campaigns, and escalate delinquent acknowledgments.
- **References:** NIST CSF 2.0 (`GV.PO-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PL-1`, `AT-2`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-POL-004 Scheduled Review & Change-Triggered Policy Maintenance

- **Requirement:** All policies must undergo formal **review at least annually** (even if unchanged,
  recording a "reviewed — no changes" attestation and next review date), and standards/SOPs must
  also trigger **out-of-cycle updates** following significant incidents, regulatory changes, new
  technology adoption (e.g., cloud/AI), audit findings, or organizational restructuring.
- **Security Objective:** Keep policies accurate and aligned with evolving threats, technology, and
  legal requirements rather than drifting into obsolescence.
- **Risk:** Outdated policies referencing retired tools or missing new risks (e.g., AI, remote work,
  cloud IAM) mislead staff and trigger recurring audit exceptions.
- **Applicability:** All active policies, standards, and operational security procedures.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Check `last_reviewed` / `next_review` dates across the entire master policy register, flagging
     any document past its review window without an approved extension.
  2. Verify recent major incidents, audit findings, or tech rollouts triggered corresponding policy
     or standard revisions where gaps were identified.
- **Expected Result:** Zero active policies sit overdue past scheduled review, and major changes
  consistently drive timely policy/SOP updates.
- **Evidence:** Policy review-currency report and sample change-triggered revision commit/record.
- **Remediation:** Configure automated 60/30-day review reminders for document owners, link IR/audit
  post-mortems to policy-update tickets, and archive obsolete documents formally.
- **References:** NIST CSF 2.0 (`GV.PO-01`, `GV.OV-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PL-1`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-POL-005 Formal Policy Exception & Waiver Lifecycle

- **Requirement:** Any deviation from a mandatory policy or technical standard must be recorded in
  a centralized **policy-exception register** specifying exact control waived, affected asset/scope,
  business justification, **compensating controls**, risk rating, accountable **approver** aligned
  to risk tolerance, and **mandatory expiration date** (commonly `<= 90–180 days`, max 1 year —
  never permanent blank waivers), triggering renewal review or remediation prior to expiry.
- **Security Objective:** Make deviations visible, bounded, compensated, and owned rather than
  allowing silent drift or "temporary" waivers that persist forever.
- **Risk:** Untracked or permanent policy waivers quietly accumulate unmonitored attack surface
  and undermine audit integrity across the entire environment.
- **Applicability:** All mandatory security policies and technical hardening standards.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect the exception register verifying every active waiver includes scope, compensating
     controls, authorized approver, rationale, and future expiration date.
  2. Flag any expired exceptions still open without renewed approval or completed remediation.
- **Expected Result:** Every active deviation is formally justified, compensated, approved at the
  right authority level, and bounded by an enforced expiry date.
- **Evidence:** Active/expired policy-exception register export and sample approved waiver ticket.
- **Remediation:** Centralize exceptions in a ticketing workflow with automated expiry alerts,
  require compensating controls for all waivers, and retire expired exceptions via remediation or
  fresh executive re-approval.
- **References:** NIST SP 800-53 Rev. 5 (`PL-1`, `PM-9`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.RM-02`) —
  <https://www.nist.gov/cyberframework>

### GRC-POL-006 Policy Compliance Measurement & Consequence Management

- **Requirement:** Policies must define clear, HR-reviewed **compliance expectations and equitable
  consequence handling** for willful or repeated policy violations, supported by periodic
  **compliance telemetry** (automated policy-as-code / MDM / IAM checks plus audit sampling)
  verifying actual adherence rather than assuming written policies equal real behavior.
- **Security Objective:** Ensure policies carry practical teeth and detect systemic non-compliance
  patterns early for coaching, technical guardrails, or formal remediation.
- **Risk:** Written policies lacking measurement or fair enforcement become ignored suggestions,
  leaving real security posture disconnected from documented standards.
- **Applicability:** All mandatory policies across employees, contractors, and technical teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify core policies include HR-aligned non-compliance escalation language applied equitably
     across all organizational levels.
  2. Review compliance dashboards/sample audit checks showing policies are measured technically
     (e.g., MFA adoption, encryption rate, training completion) and reported to governance.
- **Expected Result:** Policies pair clear HR-reviewed accountability clauses with recurring
  empirical compliance measurement.
- **Evidence:** Compliance-metrics dashboard snapshot and HR-reviewed policy enforcement clause.
- **Remediation:** Instrument high-value policies with automated compliance checks, report trends
  to the steering committee, and align disciplinary processes fairly with HR/Legal.
- **References:** NIST CSF 2.0 (`GV.PO-01`, `GV.RR-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`PS-8`, `PL-1`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-POL-001 | Structured Policy Hierarchy & Core Coverage | Required | `NOT-TESTED` | | | | |
| GRC-POL-002 | Document Control, Named Ownership & Formal Approval | Required | `NOT-TESTED` | | | | |
| GRC-POL-003 | Distribution, Accessibility & Recorded Staff Acknowledgment | Required | `NOT-TESTED` | | | | |
| GRC-POL-004 | Scheduled Review & Change-Triggered Policy Maintenance | Required | `NOT-TESTED` | | | | |
| GRC-POL-005 | Formal Policy Exception & Waiver Lifecycle | Required | `NOT-TESTED` | | | | |
| GRC-POL-006 | Policy Compliance Measurement & Consequence Management | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the policies, standards, SOPs,
attestation tools, and exception registers actually in scope.

## 7. References

- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
