# Secure Software Development Lifecycle (SSDLC) Checklist

## Metadata

- **Checklist ID:** DEV-SDLC
- **Domain:** 09 · DevSecOps & Software Development Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-22
- **Last Reviewed:** 2026-11-22
- **Review Frequency:** Annual
- **Applicable Environments:** CI/CD pipelines, source repositories, build environments, and SDLC workflows
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The Secure Software Development Lifecycle (SSDLC) integrates verifiable security controls, risk assessments,
and assurance activities throughout every phase of the software engineering process. Built upon the National
Institute of Standards and Technology Secure Software Development Framework (NIST SP 800-218, SSDF v1.1),
an SSDLC transitions security from a late-stage audit blocker into an automated, continuous discipline across
an SSDLC transitions security from a late-stage audit blocker into an automated, continuous discipline across
four practice groups: Prepare the Organization (PO), Protect the Software (PS), Produce Well-Secured Software (PW),
and Respond to Vulnerabilities (RV).

Without a structured lifecycle, software development teams inadvertently introduce architectural flaws,
unvalidated third-party dependencies, and preventable coding vulnerabilities into production releases.
Retrofitting security into deployed systems incurs exponential operational cost and exposes organizations
to catastrophic supply chain tampering, data breaches, and systemic compliance failures.

This checklist establishes mandatory controls for institutionalizing an enterprise SSDLC. Assessment procedures
verify that organizational security policies are codified and assigned to accountable roles, threat modeling
is executed systematically during architecture design, security requirements are tracked with bidirectional
traceability, release phase gates enforce objective verification criteria, developers receive role-specific
secure coding training, vulnerability disclosure channels operate under defined coordination SLAs, and
post-incident retrospectives drive continuous lifecycle refinement.

## 2. Scope

**In scope**

- Organization-Wide SSDLC Policy and Security Role Definition (`DEV-SDLC-001`)
- Threat Modeling and Secure Architecture Review (`DEV-SDLC-002`)
- Security Requirements Engineering and Traceability Matrix (`DEV-SDLC-003`)
- Phase-Gate Security Criteria and Deployment Sign-Off (`DEV-SDLC-004`)
- Role-Specific Developer Security Training and Certification (`DEV-SDLC-005`)
- Vulnerability Disclosure and Coordinated Vulnerability Management (`DEV-SDLC-006`)
- Post-Incident Review and Continuous SSDLC Improvement (`DEV-SDLC-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All software engineering teams and development projects across the enterprise.
- All new software architectures, API redesigns, and significant feature updates.
- All software engineering products and project backlogs.
- All software release pipelines and deployment staging environments.
- All software developers, QA engineers, and engineering management personnel.
- All public-facing software applications, APIs, and open-source repositories.
- All software engineering teams and product incident response processes.

## 4. Prerequisites

- **Access required:** Read-only access to SCM repository settings, branch protection rules, CI/CD
  workflow YAML, SAST/SCA/DAST consoles, artifact registries, and SDLC policy artifacts.
- **Permissions:** Repository/organization security auditor and pipeline configuration read permissions.
- **Preparation:** Inventory in-scope repositories, CI runners, build pipelines, artifact feeds, and
  deployment gates before inspection.
- **Authorisation:** Verification must be performed with written authorization of engineering and
  DevSecOps leads; active DAST/exploit validation must run exclusively in non-production environments.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DEV-SDLC-001 Organization-Wide SSDLC Policy and Security Role Definition

- **Requirement:** Organizations MUST establish, approve, and enforce a formal Secure Software Development
  Lifecycle policy. The policy MUST define security gates across all lifecycle phases (planning, design,
  implementation, testing, deployment, and maintenance) and MUST assign explicit, accountable security roles
  (including Security Champions, AppSec Engineers, and Product Security Leads) within engineering teams.
- **Security Objective:** Ensure security responsibilities are formally institutionalized across engineering
  teams and integrated into standard software delivery workflows.
- **Risk:** Without a formal policy and defined roles, engineering teams treat security as an optional or
  ad-hoc activity, leading to inconsistent security practices and unmitigated application risks.
- **Applicability:** All software engineering teams and development projects across the enterprise.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the organizational SSDLC policy document for executive approval and recent review within 12 months.
  2. Verify that the policy defines explicit security gates for each lifecycle stage (design, build, release).
  3. Inspect engineering organizational rosters to confirm assigned Security Champions or AppSec leads.
  4. Interview engineering managers and developers to verify familiarity with mandatory SSDLC gates.
- **Expected Result:** SSDLC policy is formally approved, accessible to all engineering personnel, defines
  explicit gates for each stage, and assigns qualified Security Champions across development squads.
- **Evidence:** Approved SSDLC policy document, organizational responsibility matrices, and Security Champion
  appointment records.
- **Remediation:** Draft and publish a comprehensive SSDLC policy aligned with NIST SP 800-218. Appoint and
  train Security Champions within each software development squad.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-3, SA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SDLC-002 Threat Modeling and Secure Architecture Review

- **Requirement:** Engineering teams MUST perform formal threat modeling and secure architecture reviews during
  the design phase for all new software applications, major feature additions, and substantial architectural
  refactorings. Threat models MUST identify trust boundaries, enumerate potential threats using a structured
  methodology (such as STRIDE or PASTA), document required security countermeasures, and register residual risks.
- **Security Objective:** Identify, analyze, and neutralize structural architectural vulnerabilities before code
  authoring commences.
- **Risk:** Architectural vulnerabilities (such as flawed authentication flows, missing access controls, or
  unprotected inter-service channels) cannot be remediated by code-level scanners and require costly redesigns.
- **Applicability:** All new software architectures, API redesigns, and significant feature updates.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review architecture design packages to verify that threat modeling was conducted prior to implementation.
  2. Inspect threat models for clear system boundary diagrams, data flow diagrams (DFD), and asset inventories.
  3. Verify that identified threats are mapped to concrete engineering backlog tasks and compensating controls.
  4. Confirm that high-risk threat items require AppSec engineering sign-off before design approval.
- **Expected Result:** Threat models are completed using a recognized methodology, identify all trust boundaries,
  and track mitigation countermeasures through verified Jira or issue backlog items.
- **Evidence:** Threat model artifacts (DFDs, threat matrices), design review sign-off records, and backlog tickets.
- **Remediation:** Integrate threat modeling sessions into early sprint planning. Require threat model completion
  and AppSec sign-off as mandatory criteria for architecture design approval.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-8, RA-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SDLC-003 Security Requirements Engineering and Traceability Matrix

- **Requirement:** Security, compliance, and privacy requirements MUST be formally defined, categorized, and
  documented as actionable user stories or non-functional requirements (NFRs) during the project inception and
  planning phase. Requirements MUST maintain bidirectional traceability from compliance frameworks and threat
  models through engineering test cases and automated verification gates.
- **Security Objective:** Ensure that all necessary security constraints are explicitly specified, prioritized,
  and tested alongside business functional requirements.
- **Risk:** Vague or undocumented security expectations result in security capabilities being overlooked during
  sprint execution or abandoned under delivery deadline pressures.
- **Applicability:** All software engineering products and project backlogs.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect project requirement specifications and Jira backlogs for dedicated security user stories and NFRs.
  2. Verify that security requirements reference applicable compliance baselines (OWASP ASVS, NIST SP 800-53).
  3. Trace a sample of security requirements from threat model findings through to automated test execution cases.
  4. Confirm that acceptance criteria define explicit pass/fail conditions for security capabilities.
- **Expected Result:** Security user stories exist in development backlogs with measurable acceptance criteria
  and verifiable test cases linked to original threat model or regulatory requirements.
- **Evidence:** Requirement specifications, Jira security epics and user stories, and test case traceability reports.
- **Remediation:** Author standardized security requirement templates based on OWASP ASVS. Mandate inclusion of
  security user stories in sprint backlog grooming.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SA-4, CA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SDLC-004 Phase-Gate Security Criteria and Deployment Sign-Off

- **Requirement:** Organizations MUST establish formal security phase gates with objective, automated entry and
  exit criteria that software releases MUST pass before advancing between development lifecycle stages. Production
  deployment MUST mandate automated quality gate sign-off verifying zero unresolved Critical vulnerabilities,
  passing automated security scans (SAST, SCA, secrets), and documented architectural approvals.
- **Security Objective:** Prevent vulnerable, untested, or unapproved software builds from transitioning into
  production environments.
- **Risk:** Without enforced release gates, unresolved high-severity vulnerabilities and unverified code changes
  are promoted to production, exposing the organization to immediate exploitation.
- **Applicability:** All software release pipelines and deployment staging environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review CI/CD pipeline definitions for automated deployment gatekeeper configurations:
     `grep -rn -E '(security-gate|sonar\.qualitygate|trivy|checkmarx)' .github/workflows/`
  2. Inspect release logs to confirm that builds failing security criteria are halted automatically.
  3. Verify that release bypasses require cryptographic break-glass approval with automated audit log generation.
  4. Confirm that zero production releases in the preceding 90 days bypassed security gates without authorization.
- **Expected Result:** Deployment pipelines enforce automated security quality gates; failing security tests
  strictly block artifact promotion; exceptions require documented, auditable approval.
- **Evidence:** Pipeline gate configuration files, build failure logs for security test breaks, and sign-off records.
- **Remediation:** Implement automated quality gates in release pipelines. Configure CI/CD orchestrators to reject
  deployment triggers when security test stages report unresolved high or critical findings.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  CM-3, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SDLC-005 Role-Specific Developer Security Training and Certification

- **Requirement:** Software developers, system architects, and DevOps engineers MUST complete role-specific secure
  software development training upon onboarding and at least annually thereafter. Training curricula MUST cover
  safe language idioms, common vulnerability patterns (OWASP Top 10), threat modeling, secrets hygiene, and
  organization-specific SSDLC tooling and verification procedures.
- **Security Objective:** Equip engineering personnel with the requisite technical knowledge to prevent, identify,
  and remediate security flaws during daily development activities.
- **Risk:** Developers untrained in secure coding principles repeatedly introduce well-known vulnerability classes
  (such as injection flaws, deserialization errors, and race conditions) into application codebases.
- **Applicability:** All software developers, QA engineers, and engineering management personnel.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the enterprise developer security training curriculum for technical depth and relevance to tech stacks.
  2. Audit learning management system (LMS) completion records for engineering personnel:
     `verify completion rate >= 90% across active software developers within the preceding 12 months`
  3. Verify that onboarding checklists mandate secure coding training prior to granting production code push rights.
  4. Review hands-on secure code challenge or lab participation metrics.
- **Expected Result:** Comprehensive, role-tailored secure development training is active; developer completion
  rates exceed 90%; onboarding workflows mandate training completion before repository write access.
- **Evidence:** Training course outlines, LMS completion transcripts, and repository access onboarding audit logs.
- **Remediation:** Deploy interactive developer security training platforms (such as Secure Code Warrior or internal
  AppSec labs). Automate reminders and track annual compliance metrics.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  AT-2, AT-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-SDLC-006 Vulnerability Disclosure and Coordinated Vulnerability Management

- **Requirement:** Organizations MUST maintain a publicly accessible security vulnerability disclosure policy
  (such as a 'security.txt' file conforming to RFC 9116 and a dedicated security contact email) establishing a
  safe harbor for ethical security researchers. The policy MUST define clear intake workflows, triaging SLAs
  (e.g., initial acknowledgment <= 48 hours), and coordinated vulnerability remediation timelines.
- **Security Objective:** Provide a secure, standardized channel for external security researchers and customers to
  report software vulnerabilities responsibly.
- **Risk:** Without a coordinated disclosure policy, external researchers may disclose zero-day vulnerabilities
  publicly or report them through unmonitored channels, leaving the organization exposed to exploit attacks.
- **Applicability:** All public-facing software applications, APIs, and open-source repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify the presence of a valid security.txt file at the canonical well-known URI:
     `curl -sI https://<organization-domain>/.well-known/security.txt`
  2. Inspect security.txt fields to confirm valid 'Contact', 'Expires', and 'Policy' directives.
  3. Review vulnerability intake queues to verify that reported vulnerabilities are triaged within defined SLAs.
  4. Confirm that the policy provides an explicit safe harbor commitment for good-faith vulnerability research.
- **Expected Result:** The security.txt file is published at /.well-known/security.txt with valid syntax and unexpired
  date; disclosure intake workflows actively monitor reports with documented response SLAs.
- **Evidence:** HTTP response transcripts for /.well-known/security.txt and ticketing queue triage time logs.
- **Remediation:** Publish a standardized security.txt file at /.well-known/security.txt. Establish an internal AppSec
  triage rotation and SLA escalation policy for inbound vulnerability reports.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, RA-5, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  RFC 9116 — <https://www.rfc-editor.org/info/rfc9116>

### DEV-SDLC-007 Post-Incident Review and Continuous SSDLC Improvement

- **Requirement:** Organizations MUST conduct a blameless post-incident review (retrospective) following any
  exploited security vulnerability, security incident, or high-severity production finding. The retrospective
  MUST analyze the root cause of the flaw, determine why existing SSDLC and pipeline testing gates failed to detect
  it, and mandate actionable enhancements to automated scanner rule sets, threat models, or coding standards.
- **Security Objective:** Ensure systemic weaknesses in development processes are identified, corrected, and
  prevented from recurring across future software releases.
- **Risk:** Treating security defects merely as isolated bug fixes without root-cause analysis allows the underlying
  systemic process failures to introduce identical vulnerability patterns across multiple applications.
- **Applicability:** All software engineering teams and product incident response processes.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review recent post-incident review records for security vulnerabilities resolved within the preceding 12 months.
  2. Verify that each review identifies root causes across both technical implementation and SSDLC process gates.
  3. Inspect Jira or engineering backlogs to confirm that corrective action items (e.g. new SAST rules, updated
     threat models, or architectural refactorings) are tracked and implemented.
  4. Confirm that corrective actions are verified by the AppSec team prior to closing the incident record.
- **Expected Result:** Post-incident reviews are systematically documented for all security incidents; root-cause
  corrective action items are tracked to completion; pipeline detection rules are updated to prevent regression.
- **Evidence:** Post-incident review documents, Jira preventive action tickets, and updated SAST or linter rulesets.
- **Remediation:** Mandate post-incident reviews for all P1/P2 security vulnerabilities. Require AppSec validation
  of regression test cases and automated scanner rule enhancements before closing post-incident reports.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  CP-2, IR-4, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-SDLC-001 | Organization-Wide SSDLC Policy and Security Role Definition | Required | NOT-TESTED | | | | |
| DEV-SDLC-002 | Threat Modeling and Secure Architecture Review | Required | NOT-TESTED | | | | |
| DEV-SDLC-003 | Security Requirements Engineering and Traceability Matrix | Required | NOT-TESTED | | | | |
| DEV-SDLC-004 | Phase-Gate Security Criteria and Deployment Sign-Off | Required | NOT-TESTED | | | | |
| DEV-SDLC-005 | Role-Specific Developer Security Training and Certification | Recommended | NOT-TESTED | | | | |
| DEV-SDLC-006 | Vulnerability Disclosure and Coordinated Vulnerability Management | Required | NOT-TESTED | | | | |
| DEV-SDLC-007 | Post-Incident Review and Continuous SSDLC Improvement | Recommended | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- IETF RFC 9116 A File Format to Aid in Security Vulnerability Disclosure (RFC 9116) —
  <https://www.rfc-editor.org/info/rfc9116> — IETF Trust Legal Provisions

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
