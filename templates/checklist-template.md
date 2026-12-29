# [Checklist Title]

## Metadata

- **Checklist ID:** [DOMAIN-TOPIC]
- **Domain:** [Security domain name and directory]
- **Version:** [x.y.z — semantic version of this checklist]
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** [YYYY-MM-DD]
- **Last Reviewed:** [YYYY-MM-DD]
- **Review Frequency:** [Monthly | Quarterly | Semiannual | Annual | On change]
- **Applicable Environments:** [e.g. Linux servers, Kubernetes clusters, all internet-facing services]
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

[Explain what this checklist covers and why it matters. State the security problem this
checklist addresses and the consequence of not addressing it. Two to four sentences. Do not
restate the requirement list here.]

## 2. Scope

**In scope**

- [Explicit list of what this checklist covers.]

**Out of scope**

- [Explicit list of what this checklist does not cover, with a pointer to the checklist that
  does cover it, where one exists.]

## 3. Applicability

[Describe the environments in which this checklist applies and the conditions under which
each group of controls is relevant. Distinguish universal requirements from those that apply
only to a specific platform, version, deployment model or business context. State explicitly
any dependency that changes a control's applicability.]

## 4. Prerequisites

- **Access required:** [e.g. read access to host configuration; administrative access to the
  identity provider; network capture capability.]
- **Permissions:** [Required privilege level for each verification activity.]
- **Preparation:** [Any setup needed before verification, such as an approved test window,
  a backup of the configuration under test, or notification to the system owner.]
- **Authorisation:** [State that verification must be performed by, or with the written
  authorisation of, the system owner, and that it must not extend beyond the agreed scope.]

### Verification safety

[State which checks are passive (read-only inspection), which are active but non-disruptive,
and which are disruptive or could affect service availability. Identify checks that must not
be run against production without a maintenance window. Give a safe alternative where one
exists, for example reading the effective configuration instead of generating load.]

## 5. Security Checklist

Controls are grouped into logical sections. Each control represents exactly one independently
verifiable security requirement.

### [DOMAIN-TOPIC-001] Control Title

- **Requirement:** [What must be implemented or maintained. State it as a testable condition
  using the RFC 2119 requirement keywords only where the cited standard itself uses them.]
- **Security Objective:** [What security outcome is achieved by satisfying this requirement.]
- **Risk:** [What could happen if the requirement is not met.]
- **Applicability:** [Under which conditions this control binds.]
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. [Concrete step.]
  2. [Concrete step.]
  3. [Concrete step.]
- **Expected Result:** [What constitutes a successful result, stated so that two independent
  assessors would agree.]
- **Evidence:** [What artefact to collect — configuration excerpt, command output, log
  excerpt, ticket reference, screenshot — and any retention expectation. Evidence must
  never contain live secrets: redact or hash session values, tokens, credentials,
  private keys and other secret material before recording it, and store the collected
  evidence securely with access limited to those who need it for the assessment.]
- **Remediation:** [How to correct a failure, including prerequisites, validation of the fix
  and any rollback consideration.]
- **References:** [Source name, version, exact section or requirement identifier, URL.]

### [DOMAIN-TOPIC-002] Control Title

- **Requirement:** [ ... ]
- **Security Objective:** [ ... ]
- **Risk:** [ ... ]
- **Applicability:** [ ... ]
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. [ ... ]
- **Expected Result:** [ ... ]
- **Evidence:** [ ... ]
- **Remediation:** [ ... ]
- **References:** [ ... ]

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result. The **Summary** counts below the table must
agree with the table row by row and priority by priority (in a newly authored checklist
every row is `NOT-TESTED`, so each priority's fourth count equals its row count); the
validator rejects a summary whose counts disagree with its own table.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DOMAIN-TOPIC-001 | [Control Title] | Required | NOT-TESTED | | | | |
| DOMAIN-TOPIC-002 | [Control Title] | Recommended | NOT-TESTED | | | | |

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
| Total controls | 2 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- [Source name], [version], [section or requirement identifier] — [URL] — [licence or access note]

---

_Contributions to this checklist are welcome. See `CONTRIBUTING.md` for the authoring
standards, the control identifier rules and the validation requirements._
