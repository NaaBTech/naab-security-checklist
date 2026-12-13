# Security Assessment Report — [System or Environment Name]

**Report reference:** [ASSESS-YYYY-NNN]
**Assessment type:** [Configuration review | Gap analysis | Targeted audit | Continuous assessment]
**Standard(s) applied:** [OWASP ASVS v5.0.0 Level 2, NIST CSF 2.0, …]
**Date of assessment:** [YYYY-MM-DD]
**Assessor(s):** [Name / role / organisation]
**Authorisation reference:** [Change ticket, signed authorisation or engagement identifier]
**Classification:** [Public | Internal | Confidential | Restricted]

---

## 1. Executive Summary

[Three to five sentences covering: what was assessed, the overall security posture
observed, the highest-risk findings, and whether the system is fit for its intended purpose.
State plainly whether any critical finding remains open. Do not use the words "compliant"
or "certified" — this report records findings, not a certification.]

**Overall outcome:** [Acceptable | Acceptable with conditions | Not acceptable]

## 2. Scope

### 2.1 In scope

| System / asset | Identifier | Environment | Owner | Assessment method |
|---|---|---|---|---|
| | | | | |

### 2.2 Out of scope

| System / asset | Reason for exclusion | Risk accepted by |
|---|---|---|
| | | |

### 2.3 Applicability constraints

[State any dependency that limited the assessment — an unavailable component, an
unverifiable configuration, an account without sufficient privilege, a service that could
not be safely tested. Explain the effect on confidence for each.]

## 3. Method

- **Passive verification only:** [List the read-only checks performed.]
- **Active verification performed:** [List the active checks, and the authorisation under
  which each was performed.]
- **Not tested:** [List the controls not assessed, and why.]

## 4. Summary of Results

| Metric | Count |
|---|---|
| Total controls assessed | 0 |
| `PASS` | 0 |
| `FAIL` | 0 |
| `PARTIAL` | 0 |
| `NOT-TESTED` | 0 |
| `N/A` (justified) | 0 |
| Priority `Required` controls failing | 0 |

### 4.1 Result by priority

| Priority | Assessed | PASS | FAIL | PARTIAL | NOT-TESTED | N/A |
|---|---|---|---|---|---|---|
| Required | 0 | 0 | 0 | 0 | 0 | 0 |
| Recommended | 0 | 0 | 0 | 0 | 0 | 0 |
| Advanced | 0 | 0 | 0 | 0 | 0 | 0 |

## 5. Findings

Findings are ordered by the priority of the control that failed, then by risk. Every finding
identifies the control, the observed state, the expected state, the impact, and a remedy.

### F-001 — [Finding title]

| Field | Value |
|---|---|
| **Finding ID** | F-001 |
| **Control ID** | [DOMAIN-TOPIC-NNN] |
| **Control title** | [Title] |
| **Control priority** | Required |
| **Assessment status** | FAIL |
| **Checklist** | [Checklist title and path] |
| **Asset affected** | [System, host, application, database, identity] |

**Expected state**
[What the requirement mandates.]

**Observed state**
[What was found, with the specific evidence.]

**Impact**
[What an attacker or an accident can achieve as a result.]

**Remediation**
[Concrete corrective action, prerequisites, and how to verify the fix.]

**Owner:** [Name or role]
**Target date:** [YYYY-MM-DD]
**Evidence reference:** [Link or artefact identifier]

---

### F-002 — [Finding title]

[Repeat the structure above.]

## 6. Risk Treatment Summary

| Treatment | Findings | Notes |
|---|---|---|
| Remediate | 0 | |
| Mitigate (compensating control) | 0 | |
| Transfer (insurance / third party) | 0 | |
| Avoid (change scope) | 0 | |
| Accept (documented) | 0 | Requires a risk acceptance memo — see `risk-acceptance-template.md`. |

## 7. Residual Risk and Limitations

[State the residual risk that remains after the recommended treatment, and the limitations
of this assessment. Be explicit about what was not assessed and why, and about any check
that could only be performed partially.]

## 8. Reassessment

| Item | Value |
|---|---|
| Next scheduled reassessment | [YYYY-MM-DD] |
| Trigger for unscheduled reassessment | [e.g. a failed control, a change in the system architecture, a new applicable standard] |
| Prior assessment reference | [ASSESS-YYYY-NNN] |

## 9. Sign-off

| Role | Name | Date |
|---|---|---|
| Assessor | | |
| Technical reviewer | | |
| System owner | | |
| Risk owner (if findings accepted) | | |

---

*This report records findings from a point-in-time assessment. It is not a certification and
does not assert compliance with any standard. Refer to `SECURITY.md` for how to report a
security issue with this repository itself.*
