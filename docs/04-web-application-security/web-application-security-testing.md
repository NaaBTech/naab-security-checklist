# Web Application Security Testing

## Metadata

- **Checklist ID:** WEB-TESTING
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-18
- **Last Reviewed:** 2026-11-18
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

A web application that is never tested for security defects ships those defects to
production, and the defects that reach production are the ones that become
incidents. Security testing is not a single activity: it is a programme that
combines an automated baseline, a manual investigation, a coverage measure, an
automation pipeline, a reporting discipline and a review of the results. Each
part fails in a different way — an automated scanner that is never run, a
penetration test that is never remediated, a report that is never read — and
each must be verified independently.

This checklist states the verifiable requirements for a web application security
testing programme: the strategy, the automated scanning, the manual penetration
testing, the coverage measure, the automation in CI/CD, the reporting and the
review of findings. Each control is independently testable against the
organisation's process and tooling records.

## 2. Scope

**In scope**

- The security testing strategy and its scope
- Automated security scanning (DAST and SAST)
- Manual penetration testing
- Security test coverage measurement
- Security test automation in CI/CD
- Security test reporting
- Review and remediation of security test findings

**Out of scope**

- The security of the CI/CD pipeline itself — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- Infrastructure and host security testing — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- Network-layer testing — see
  [02 · Network Security](../02-network-security/index.md)
- The implementation of the controls being tested — see the individual
  Web Application Security checklists

## 3. Applicability

Every control applies to every web application in scope. An application that is
still in development applies the controls to its development and staging
environments; controls that cannot be satisfied are recorded as `N/A` with a
written justification. The depth of testing is scaled to the application's risk
and to the data it processes.

## 4. Prerequisites

- **Access required:** the application's endpoint inventory, the source code or
  build artefacts, the CI/CD pipeline configuration, the test environment and the
  authorisation to test.
- **Permissions:** written authorisation from the system owner before any active
  testing, including automated scanning against a live environment and manual
  penetration testing.
- **Preparation:** a non-production test instance with synthetic data, so that
  active testing does not affect production data or availability.
- **Authorisation:** all verification procedures that send payloads or probe the
  application are active checks and require written authorisation and a defined
  scope. Passive checks read configuration and documentation only.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| WEB-TESTING-001 .. WEB-TESTING-007 | Active security testing against a test instance, plus passive configuration and record review | No disruption to production if run against a non-production instance; automated scanning must not be run against production without written authorisation and a maintenance window |

No control in this checklist modifies application configuration or data. All
active testing is performed against a non-production instance with synthetic
data unless a production authorisation is on file.

## 5. Security Checklist

### WEB-TESTING-001 Security Testing Strategy

- **Requirement:** A documented security testing strategy exists that defines
  the scope, the methods, the frequency, the environments, the tools, the
  authorisation and the ownership of security testing, and the strategy is
  reviewed and updated when the application changes.
- **Security Objective:** Security testing is a defined, repeatable programme
  rather than an ad-hoc activity.
- **Risk:** Without a strategy, testing is performed inconsistently or not at
  all, and the coverage is determined by whoever happens to run a tool. A
  strategy that is never reviewed drifts out of date as the application grows,
  and the parts of the application that were added after the last review are
  never tested.
- **Applicability:** Applies to every web application in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a security testing strategy document exists and is under
     version control.
  2. Confirm that the strategy defines the scope: the applications, the
     endpoints and the environments in scope, and those explicitly excluded.
  3. Confirm that the strategy defines the methods: automated scanning (DAST
     and SAST), manual penetration testing, and any specialised testing such as
     authorisation or business-logic testing.
  4. Confirm that the strategy defines the frequency of each method, the tools
     used, the authorisation required and the owner of each.
  5. Confirm that the strategy is reviewed when the application changes
     materially, and that the review record identifies the reviewer.
- **Expected Result:** A versioned security testing strategy exists that
  defines scope, methods, frequency, tools, authorisation and ownership, and is
  reviewed on change.
- **Evidence:** The strategy document, its version history, and the review
  record.
- **Remediation:** Author the strategy from the application's endpoint
  inventory and risk profile, and place it under version control. Define the
  owner and the review trigger. Where no strategy exists, start with the
  automated baseline and add manual testing on the next cycle.
- **References:** NIST SP 800-115, _Technical Guide to Information Security
  Testing and Assessment_ —
  <https://csrc.nist.gov/pubs/sp/800/115/final> OWASP WSTG v4.2, _Web
  Application Security Testing Methodology_ —
  <https://wstg.owasp.org/> NIST SP 800-53
  Rev. 5, CA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TESTING-002 Automated Security Scanning (DAST/SAST)

- **Requirement:** Automated security scanning is performed against the
  application using both dynamic application security testing (DAST) and static
  application security testing (SAST), the scans run against the current code
  and a deployed instance, and every finding is triaged.
- **Security Objective:** A repeatable automated baseline detects the common
  classes of defect without manual effort.
- **Risk:** Manual testing alone cannot cover the whole application on every
  change, and the defects that are introduced between tests are the ones that
  reach production. Automated scanning that runs only occasionally, or that is
  never triaged, produces a report that no one reads and gives a false sense of
  coverage.
- **Applicability:** Applies to every web application in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a DAST tool is configured to scan a deployed instance of the
     application, and that the scan covers the authenticated surface using a
     test account.
  2. Confirm that a SAST tool is configured to scan the application's source
     code or build artefacts.
  3. Run both scans against the current code and a deployed instance, and
     confirm that each completes without error.
  4. Confirm that every finding from both scans is triaged as true positive,
     false positive or accepted risk, with a record of the triage.
  5. Confirm that the scan configuration is under version control and that
     changes to it require review.
- **Expected Result:** DAST and SAST run against the current code and a
  deployed instance, and every finding is triaged.
- **Evidence:** The scan configurations, the scan reports, and the triage
  record.
- **Remediation:** Configure the DAST tool against the staging environment with
  an authenticated session, and the SAST tool against the source repository.
  Establish a triage process with a defined owner and a defined interval.
  Where a finding cannot be remediated immediately, record it as an accepted
  risk with an expiry.
- **References:** OWASP ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/> OWASP
  WSTG v4.2, _Information Gathering_ and _Configuration and Deployment
  Management Testing_ —
  <https://wstg.owasp.org/> NIST SP 800-53
  Rev. 5, RA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> NIST SP
  800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final>

### WEB-TESTING-003 Manual Penetration Testing

- **Requirement:** A manual penetration test is performed against the
  application by a tester who is independent of the development team, using a
  defined methodology, at least once per release or annually, whichever is
  sooner, and every finding is remediated and re-tested.
- **Security Objective:** The defects that automated scanning cannot find —
  authorisation bypasses, business-logic flaws, chained vulnerabilities — are
  found by a human tester.
- **Risk:** Automated scanners find only the defects they are written to find,
  and the most damaging web application defects — broken access control,
  business-logic abuse, chained vulnerabilities — are not detectable by a
  scanner. An application that is never manually tested retains these defects
  until they are found in production.
- **Applicability:** Applies to every web application in scope, with the depth
  scaled to the application's risk.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a penetration test scope and methodology document exists,
     defining the applications, the endpoints, the environments and the
     authorisation.
  2. Confirm that the tester is independent of the development team, and that
     the test was performed within the last release cycle or the last twelve
     months, whichever is sooner.
  3. Review the penetration test report and confirm that it covers at least:
     authentication, authorisation, session management, input validation,
     business logic and configuration.
  4. Confirm that every finding of severity medium or higher was remediated,
     and that the remediation was re-tested by the tester or an independent
     party.
  5. Confirm that the test is repeated when the application changes
     materially.
- **Expected Result:** An independent manual penetration test runs per release
  or annually, covers the defined scope, and all findings are remediated and
  re-tested.
- **Evidence:** The scope and methodology document, the penetration test
  report, the remediation record and the re-test record.
- **Remediation:** Commission an independent penetration test against the
  staging environment, with a scope that covers the whole application. Require
  a remediation and re-test cycle before release. Where a finding cannot be
  remediated immediately, record it as an accepted risk with an expiry and a
  review date.
- **References:** NIST SP 800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final>
  OWASP WSTG v4.2 —
  <https://wstg.owasp.org/> OWASP ASVS v5.0.0,
  V8.1.1 — <https://asvs.owasp.org/> NIST SP 800-53 Rev. 5, CA-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TESTING-004 Security Test Coverage

- **Requirement:** Security test coverage is measured against the application's
  endpoint inventory and the ASVS requirement set, and the coverage is reported
  and reviewed, and gaps are tracked to closure.
- **Security Objective:** The organisation knows which parts of the application
  are tested and which are not.
- **Risk:** Testing that is not measured is testing that is assumed to be
  complete. An endpoint that was never tested, or an ASVS requirement that was
  never verified, is an untested defect waiting to be found. Without a
  coverage measure, gaps are invisible until they are exploited.
- **Applicability:** Applies to every web application in scope.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that an endpoint inventory exists, listing every endpoint, method
     and the roles that may use it.
  2. Confirm that a mapping exists between the test suite and the endpoint
     inventory, showing which endpoints are covered by which tests.
  3. Confirm that a mapping exists between the test suite and the ASVS
     requirements applicable to the application.
  4. Report the coverage as a percentage of endpoints covered and of ASVS
     requirements verified, and review it.
  5. Confirm that uncovered endpoints and unverified requirements are tracked
     as gaps with an owner and a target date.
- **Expected Result:** Security test coverage is measured, reported and reviewed,
  and gaps are tracked to closure.
- **Evidence:** The endpoint inventory, the coverage mapping, the coverage
  report and the gap tracker.
- **Remediation:** Build the endpoint inventory from the route table and the
  client bundle, and map the test suite against it. Add tests for the uncovered
  endpoints, starting with the highest-risk. Where an ASVS requirement cannot
  be verified, record it as a gap with a justification.
- **References:** OWASP ASVS v5.0.0, V8.1.1 — <https://asvs.owasp.org/> OWASP
  WSTG v4.2 —
  <https://wstg.owasp.org/> NIST SP 800-53
  Rev. 5, CA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TESTING-005 Security Test Automation in CI/CD

- **Requirement:** Security tests — at minimum the automated scans and the
  security-relevant unit and integration tests — run automatically on every
  change, in the CI/CD pipeline, and a failing security test blocks the merge
  or the release.
- **Security Objective:** A security defect introduced by a change is detected
  before the change reaches production.
- **Risk:** Security tests that run only on demand are run only when someone
  remembers to run them, and the changes that introduce defects are the ones
  that are never tested. A pipeline that runs security tests but does not block
  on failure gives a report that is ignored, and the defect ships anyway.
- **Applicability:** Applies to every application with a CI/CD pipeline.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that the CI/CD pipeline runs the automated security scans and the
     security-relevant tests on every change, including pull requests.
  2. Confirm that the pipeline fails when a security test fails, and that the
     failure blocks the merge or the release.
  3. Confirm that the scan results and test results are retained as pipeline
     artefacts.
  4. Confirm that the pipeline configuration is under version control and that
     changes to it require review.
  5. Confirm that a bypass of a failing security test requires an explicit,
     recorded authorisation.
- **Expected Result:** Security tests run automatically on every change and
  block the merge or release on failure.
- **Evidence:** The pipeline configuration, a sample pipeline run, and the
  artefact retention record.
- **Remediation:** Add the security scan and test steps to the pipeline, and
  configure them as required checks. Retain the results as artefacts. Where a
  test is flaky, fix the test rather than bypassing it; where a bypass is
  unavoidable, record the authorisation and the expiry.
- **References:** OWASP ASVS v5.0.0, V1.1.1 — <https://asvs.owasp.org/> NIST SP
  800-218, _Secure Software Development Framework_ (SSDF) 1.1 —
  <https://csrc.nist.gov/pubs/sp/800/218/final> NIST SP 800-53 Rev. 5, SA-11 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TESTING-006 Security Test Reporting

- **Requirement:** Every security test produces a report that records the
  scope, the method, the findings with severity, the evidence, the remediation
  and the re-test result, and the report is delivered to the owner of the
  application and retained.
- **Security Objective:** Security test results are communicated to the people
  who can act on them, and are available for audit.
- **Risk:** A test whose results are not reported is a test whose findings are
  not remediated. A report that is delivered but not retained cannot be audited,
  and a report that lacks severity or evidence cannot be prioritised or
  verified. The testing programme exists to reduce risk, and the report is the
  mechanism by which risk is reduced.
- **Applicability:** Applies to every security test, automated or manual.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a report template exists, defining the required fields:
     scope, method, findings, severity, evidence, remediation and re-test
     result.
  2. Confirm that the most recent automated scan and the most recent
     penetration test each produced a report in that format.
  3. Confirm that each report was delivered to the application owner, and that
     the delivery record exists.
  4. Confirm that each report is retained for a defined period, and that the
     retention period is documented.
  5. Confirm that findings are tracked to closure with an owner and a target
     date.
- **Expected Result:** Every security test produces a report with the required
  fields, delivered to the owner and retained.
- **Evidence:** The report template, the most recent reports, the delivery
  records, the retention policy and the finding tracker.
- **Remediation:** Adopt a standard report template, deliver each report to the
  application owner, and track findings to closure. Retain reports for the
  period defined by the organisation's record-retention policy.
- **References:** OWASP WSTG v4.2 —
  <https://wstg.owasp.org/> NIST SP 800-115 —
  <https://csrc.nist.gov/pubs/sp/800/115/final> NIST SP 800-53 Rev. 5, CA-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-TESTING-007 Security Test Review

- **Requirement:** Security test findings are reviewed for accuracy and
  completeness by a person who did not perform the test, the review covers
  false positives, missed coverage and severity accuracy, and the review record
  is retained.
- **Security Objective:** The test results are trustworthy, because they have
  been independently checked.
- **Risk:** A test whose findings are not reviewed may contain false positives
  that waste remediation effort, or false negatives that leave defects
  unremediated. A severity that is wrong prioritises the wrong work. An
  independent review catches these errors before they affect the remediation
  plan.
- **Applicability:** Applies to every security test.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a review procedure exists, defining the reviewer, the scope
     of the review and the criteria for accuracy, completeness and severity.
  2. Confirm that the most recent automated scan and the most recent
     penetration test were reviewed by a person who did not perform the test.
  3. Confirm that the review covers at least: false positives, missed coverage
     and severity accuracy.
  4. Confirm that the review record identifies the reviewer, the date and the
     outcome, and that disagreements are recorded and resolved.
  5. Confirm that a review that identifies a defect in the test is tracked to
     closure.
- **Expected Result:** Every security test is independently reviewed for
  accuracy and completeness, and the review record is retained.
- **Evidence:** The review procedure, the review records for the most recent
  tests, and the resolution record for any disagreement.
- **Remediation:** Establish an independent review step in the testing process,
  with a defined reviewer and criteria. Review the most recent tests
  retrospectively where no review exists. Track any defect in the test to
  closure.
- **References:** NIST SP 800-115 — <https://csrc.nist.gov/pubs/sp/800/115/final>
  OWASP WSTG v4.2 —
  <https://wstg.owasp.org/> NIST SP 800-53
  Rev. 5, CA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-TESTING-001 | Security Testing Strategy | Required | NOT-TESTED | | | | |
| WEB-TESTING-002 | Automated Security Scanning (DAST/SAST) | Required | NOT-TESTED | | | | |
| WEB-TESTING-003 | Manual Penetration Testing | Required | NOT-TESTED | | | | |
| WEB-TESTING-004 | Security Test Coverage | Required | NOT-TESTED | | | | |
| WEB-TESTING-005 | Security Test Automation in CI/CD | Required | NOT-TESTED | | | | |
| WEB-TESTING-006 | Security Test Reporting | Required | NOT-TESTED | | | | |
| WEB-TESTING-007 | Security Test Review | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-218, _Secure Software Development Framework (SSDF) Version 1.1_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/218/final> — US Government public domain
- OWASP ASVS v5.0.0, _Application Security Verification Standard_ (2025) —
  <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Web Security Testing Guide v4.2 —
  <https://wstg.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/2025/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
