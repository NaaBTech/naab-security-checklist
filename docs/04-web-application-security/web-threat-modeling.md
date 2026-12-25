# Web Threat Modeling

## Metadata

- **Checklist ID:** WEB-THREAT
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Threat modeling is the activity that identifies the security requirements the
application needs before they are implemented. A threat model that does not exist
cannot be used, and an application built without one is built without knowing what it
must resist. This checklist states the requirements for threat modeling a web
application.

## 2. Scope

**In scope**

- The existence of a threat model
- The identification of assets
- The identification of threats
- The analysis of attack trees
- The mapping of mitigations
- The maintenance of the threat model
- The review of the threat model

**Out of scope**

- The application architecture — see
  [Web Application Architecture Security](web-application-architecture-security.md)
- The trust boundaries — see
  [Web Security Boundaries and Trust Zones](web-security-boundaries-trust-zones.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's architecture documentation, the source code
  repository, and the feature set.
- **Permissions:** read access to the source code.
- **Preparation:** record the application's framework and deployment model.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only.

## 5. Security Checklist

### WEB-THREAT-001 A Threat Model Exists for the Application

- **Requirement:** The application has a threat model that is documented, versioned,
  and stored with the application's source code.
- **Security Objective:** The application's threats are known before they are
  exploited.
- **Risk:** An application without a threat model is built without knowing what it
  must resist. The threats are discovered in production, by an attacker, rather than
  in design, by the team.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a threat model document exists.
  2. Confirm that it is versioned and stored with the source code.
  3. Confirm that it is current — that it reflects the application as it is today.
  4. Confirm that it is referenced by the development team.
- **Expected Result:** A current threat model exists and is stored with the source
  code.
- **Evidence:** The threat model document and its version history.
- **Remediation:** Author a living threat model covering architecture, data flows, trust
  boundaries, threats, and mitigations, commit it in version control alongside application
  code (e.g., `docs/threat-model.md`), and track revisions via PR reviews.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-THREAT-002 Assets Are Identified

- **Requirement:** The threat model identifies the assets the application protects —
  data, accounts, sessions, and business operations — and the value of each.
- **Security Objective:** The application knows what it is protecting.
- **Risk:** An application that does not identify its assets cannot prioritise its
  defences. The most valuable asset is not necessarily the one that receives the most
  protection.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the threat model.
  2. Confirm that the assets are identified and that each has a value.
  3. Confirm that the assets include data, accounts, sessions, and business
     operations.
  4. Confirm that the asset list is reviewed when the application changes.
- **Expected Result:** Assets are identified with their values.
- **Evidence:** Version-controlled threat model section listing protected assets, sensitivity
  classifications, business impact ratings, and assigned asset owners.
- **Remediation:** Inventory protected assets (PII, credentials, tokens, financial data,
  signing keys, critical workflows), classify each by sensitivity and business impact, and
  record asset owners in the threat model document.
- **References:** NIST SP 800-53 Rev. 5, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-THREAT-003 Threats Are Identified Using a Structured Methodology

- **Requirement:** The threat model identifies threats using a structured methodology
  — STRIDE, PASTA, or an equivalent — and the threats are recorded with their
  category and their target.
- **Security Objective:** Threats are identified systematically rather than by
  intuition.
- **Risk:** Threats identified by intuition miss the categories that the team does
  not think of. A structured methodology ensures that every category is considered.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the threat model.
  2. Confirm that a structured methodology is used.
  3. Confirm that the threats are recorded with their category and target.
  4. Confirm that all categories of the methodology are considered.
- **Expected Result:** Threats are identified using a structured methodology.
- **Evidence:** Version-controlled threat model documenting identified threats, methodology applied
  (e.g., STRIDE/PASTA), categories, and affected components.
- **Remediation:** Walk every data-flow diagram component and trust boundary using a
  structured method (such as STRIDE, PASTA, or OWASP Threat Dragon), documenting each
  threat's category, affected component, attack scenario, and risk rating.
- **References:** NIST SP 800-53 Rev. 5, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-THREAT-004 Attack Trees Are Analysed

- **Requirement:** The threat model includes attack trees or equivalent analysis for
  the high-value assets, showing the paths an attacker could take to reach them.
- **Security Objective:** The paths to the assets are known.
- **Risk:** An asset that is protected against the obvious attack is still vulnerable
  to the less obvious one. Attack trees reveal the paths that a single control does
  not cover.
- **Applicability:** Applies to every web application.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the threat model.
  2. Confirm that attack trees or equivalent analysis exist for the high-value
     assets.
  3. Confirm that the trees show the paths to the assets.
  4. Confirm that the trees are reviewed when the application changes.
- **Expected Result:** Attack trees exist for high-value assets.
- **Evidence:** Version-controlled attack tree diagrams or structured path tables for high-value
  assets identifying preconditions and blocking controls.
- **Remediation:** Construct attack trees (or equivalent step-by-step adversary path
  graphs) for top-tier assets documenting entry points, required preconditions, chained
  weaknesses, and blocking controls along each branch.
- **References:** NIST SP 800-53 Rev. 5, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-THREAT-005 Threats Are Mapped to Mitigations

- **Requirement:** Every identified threat is mapped to a mitigation — a control, a
  design change, or an accepted risk — and the mapping is recorded.
- **Security Objective:** Every threat has a response.
- **Risk:** A threat that is identified but not mitigated is a threat that is known
  and unaddressed. The mapping is what converts the threat model into a work plan.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the threat model.
  2. Confirm that every threat is mapped to a mitigation.
  3. Confirm that the mitigation is a control, a design change, or an accepted risk.
  4. Confirm that accepted risks are recorded with an approver and a review date.
- **Expected Result:** Every threat is mapped to a mitigation.
- **Evidence:** Traceability matrix inside the threat model linking every threat ID to a mitigation
  control ID, remediation ticket, or signed risk acceptance.
- **Remediation:** Link every threat ID in the threat model to a concrete mitigation
  control ID, backlog remediation ticket, architectural change, or time-bound documented
  risk acceptance signed by the asset owner.
- **References:** NIST SP 800-53 Rev. 5, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-THREAT-006 The Threat Model Is Maintained

- **Requirement:** The threat model is updated when the application's architecture,
  features, or dependencies change, and the update is reviewed.
- **Security Objective:** The threat model stays current.
- **Risk:** A threat model that is not maintained describes an application that no
  longer exists. The threats it identifies are not the threats the application
  faces.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the threat model has been updated since the last significant
     change.
  2. Confirm that the update is reviewed.
  3. Confirm that the update covers the new features and dependencies.
  4. Confirm that the update process is documented.
- **Expected Result:** The threat model is maintained.
- **Evidence:** The threat model version history.
- **Remediation:** Trigger a threat-model update and PR review as part of the engineering
  change process whenever new endpoints, auth flows, third-party dependencies, data stores,
  or deployment topologies are introduced.
- **References:** NIST SP 800-53 Rev. 5, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-THREAT-007 The Threat Model Is Reviewed

- **Requirement:** The threat model is reviewed by someone other than its author, and
  the review produces a recorded outcome.
- **Security Objective:** The threat model is challenged.
- **Risk:** A threat model that is not reviewed reflects one person's view of the
  threats. The review is what surfaces the threats the author did not think of.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a review is performed.
  2. Confirm that the reviewer is not the author.
  3. Confirm that the review produces a recorded outcome.
  4. Confirm that the review covers the assets, the threats, and the mitigations.
- **Expected Result:** The threat model is reviewed by an independent person.
- **Evidence:** Recorded peer/security review sign-off (PR approval or review log) naming the
  independent reviewer, review date, findings, and dispositions.
- **Remediation:** Schedule an independent peer or security-engineer review of the threat
  model (separate from the author), recording reviewer identity, date, identified gaps, and
  resolved/accepted action items in version control.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-THREAT-001 | A Threat Model Exists for the Application | Required | NOT-TESTED | | | | |
| WEB-THREAT-002 | Assets Are Identified | Required | NOT-TESTED | | | | |
| WEB-THREAT-003 | Threats Are Identified Using a Structured Methodology | Required | NOT-TESTED | | | | |
| WEB-THREAT-004 | Attack Trees Are Analysed | Recommended | NOT-TESTED | | | | |
| WEB-THREAT-005 | Threats Are Mapped to Mitigations | Required | NOT-TESTED | | | | |
| WEB-THREAT-006 | The Threat Model Is Maintained | Required | NOT-TESTED | | | | |
| WEB-THREAT-007 | The Threat Model Is Reviewed | Required | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
