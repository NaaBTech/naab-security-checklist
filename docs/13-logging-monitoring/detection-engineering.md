# Detection Engineering Checklist

## Metadata

- **Checklist ID:** LOG-DETECTION
- **Domain:** 13 · Logging, Monitoring & SIEM
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** SIEM/EDR detection rule repositories, CI/CD detection pipelines, and threat detection engineering programs
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Ad-hoc detection rules created directly in a SIEM web interface without version control, peer review, test fixtures, or operational
runbooks quickly decay into an unmaintainable pile of broken or silent queries. Treating detections as versioned software artifacts—with
explicit owners, required log sources, test cases, canary rollouts, and continuous validation—ensures a rule that has never fired because no
attack occurred is reliably distinguished from a rule that silently stopped working.

This checklist specifies controls for detection-as-code version control, rule metadata and runbooks, automated synthetic attack testing,
silent detection distinction, threat coverage mapping, and staged canary rollouts. It aligns with NIST CSF 2.0 DE.AE and DE.CM, NIST SP
800-61 Rev. 3, NIST SP 800-53 Rev. 5 SI-4 and CM-3, and OWASP Top 10:2025 A09.

## 2. Scope

**In scope**

- Detection-as-Code Version Control and Peer Review (`LOG-DETECTION-001`)
- Detection Rule Metadata Ownership and Runbook Linkage (`LOG-DETECTION-002`)
- Automated Synthetic Attack Replay and Rule Unit Testing (`LOG-DETECTION-003`)
- Silent Detection Distinction and Continuous Efficacy Audits (`LOG-DETECTION-004`)
- Threat Technique Coverage Mapping and Gap Prioritization (`LOG-DETECTION-005`)
- Staged Rule Promotion and Canary Production Rollout (`LOG-DETECTION-006`)

**Out of scope**

- Alert severity routing, analyst triage SLAs, and false-positive disposition (see [Alert Management](alert-management.md)).
- Multi-source correlation architecture and lookback window tuning (see [Security Event Correlation](security-event-correlation.md)).

## 3. Applicability

Applicability binds across environments according to each control's scope:

- All detection engineering teams, SOC content developers, and security automation pipelines managing SIEM, EDR, NDR, or cloud detections.
- Both custom-authored rules (Sigma, YARA-L, KQL, SPL, EQL) and customized vendor-supplied detection packs deployed to production.

## 4. Prerequisites

- **Access required:** Read-only access to the detection-as-code Git repository, CI/CD test pipelines, SIEM rule registry, rule execution
  health logs, and threat coverage matrices.
- **Permissions:** Read-only repository and SIEM rule-catalog permissions.
- **Preparation:** Obtain the detection rule schema specification, CI pipeline definitions, and threat technique coverage tracker.
- **Authorisation:** Verification must be performed by, or with the written authorisation of, the system owner, and must not extend beyond
  the agreed scope.

### Verification safety

- Inspecting Git repositories, CI logs, rule metadata, and coverage matrices is passive and safe in production.
- Purple-team or synthetic attack replay tests generating live host or cloud telemetry MUST run only in authorized staging environments or
  strictly scoped purple-team windows with SOC coordination.

## 5. Security Checklist

### LOG-DETECTION-001 Detection-as-Code Version Control and Peer Review

- **Requirement:** All custom and modified production detection rules MUST be managed as Detection-as-Code (DaC) in a version-controlled Git
  repository enforcing branch protection, peer review before merge, syntax/schema linting, and automated CI deployment rather than
  unreviewed
  manual edits in the SIEM UI.
- **Security Objective:** Guarantee auditability, rollback capability, and consistent quality across every production detection rule.
- **Risk:** Direct unreviewed edits in the SIEM UI introduce syntax typos, accidental wildcards, or rule deletions with no history,
  rollback,
  or accountability.
- **Applicability:** All production SIEM, EDR, and cloud detection rule sets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the detection-as-code Git repository branch protection settings and CI deployment workflow.
  2. Compare active custom rules exported from the SIEM API against committed rules in the `main` branch to detect unmanaged UI drift.
  3. Verify recent rule commits show required pull-request peer approval and passing CI schema validation checks.
- **Expected Result:** Production custom rules match the protected Git repository with zero unmanaged UI drift, and changes pass peer review
  and CI linting.
- **Evidence:** Branch protection configuration, CI workflow logs, and Git-vs-SIEM rule drift comparison output.
- **Remediation:** Export existing UI rules into a protected GitOps repository (e.g., Sigma/Terraform/SIEM CLI), restrict UI rule-edit
  permissions to CI service principals, and enforce PR review gates.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, CM-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.AE-06 — <https://www.nist.gov/cyberframework>

### LOG-DETECTION-002 Detection Rule Metadata Ownership and Runbook Linkage

- **Requirement:** Every enabled detection rule MUST declare structured metadata identifying its owner, required telemetry data sources,
  intended threat technique, severity, expected false-positive conditions, and a linked analyst triage runbook explaining verification and
  containment steps.
- **Security Objective:** Ensure responders can immediately understand, validate, and act upon any fired alert without guesswork.
- **Risk:** Orphaned rules lacking data-source dependencies or triage runbooks leave analysts unable to determine what triggered an alert or
  whether a schema change broke the rule.
- **Applicability:** All enabled production detection rules across SIEM and EDR platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run a schema validation check across the detection repository confirming mandatory metadata fields (`id`, `author/owner`, `logsource`,
     `severity`, `tactic/technique`, `runbook_url`) are populated and non-empty.

     ```bash
     python3 scripts/validate_detection_schema.py --rules-dir detections/ --require-runbook
     ```

  2. Verify sampled `runbook_url` links resolve to substantive analyst triage playbooks rather than empty stubs.
  3. Confirm disabled or deprecated rules record explicit rationale and sunset dates.
- **Expected Result:** 100% of enabled detection rules contain complete ownership, data-source, threat, and valid runbook metadata.
- **Evidence:** Schema validation output and sample rule metadata paired with resolved runbook pages.
- **Remediation:** Enforce required metadata keys and runbook-link validation in the CI linter, and backfill missing metadata and triage
  guides for legacy rules.
- **References:** NIST SP 800-61 Rev. 3, DE.AE, RS.MA — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### LOG-DETECTION-003 Automated Synthetic Attack Replay and Rule Unit Testing

- **Requirement:** Every detection rule MUST be accompanied by at least one positive test fixture (confirming malicious pattern match)
  and one
  benign negative test fixture (confirming non-alert on normal activity), executed automatically in CI on every rule or parser change and
  validated periodically via purple-team attack replay.
- **Security Objective:** Verify detections genuinely trigger on target adversary behaviors without breaking during parser or schema
  updates.
- **Risk:** Untested rules frequently contain subtle field-name mismatches, case-sensitivity bugs, or inverted boolean logic that render
  them permanently blind to real attacks.
- **Applicability:** All custom detection rules and critical vendor rules supporting enterprise threat scenarios.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI pipeline test results and detection unit-test coverage across the detection repository.
  2. Verify each rule directory or manifest pairs rule logic with positive and negative synthetic event fixtures.
  3. Review results from the latest scheduled purple-team / atomic replay exercise confirming end-to-end log generation, ingestion, and rule
     firing in the SIEM.
- **Expected Result:** CI unit tests enforce positive/negative fixture coverage for every rule change, and periodic end-to-end replay
  exercises confirm live pipeline firing.
- **Evidence:** CI unit-test coverage report and most recent purple-team validation report.
- **Remediation:** Build synthetic positive/negative JSON test fixtures for all rules in CI and schedule recurring end-to-end atomic attack
  simulations against staging/purple-team hosts.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, CA-2, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST CSF 2.0, DE.AE-06, ID.RA-05 — <https://www.nist.gov/cyberframework>

### LOG-DETECTION-004 Silent Detection Distinction and Continuous Efficacy Audits

- **Requirement:** Detection engineering MUST monitor rule execution health and underlying data-source presence continuously—distinguishing
  healthy silent rules (zero matches because no attack occurred) from broken rules (execution errors, missing indices, renamed fields, or
  dropped log sources) through automated dependency and liveness checks.
- **Security Objective:** Prevent silent detection rot caused by upstream log format changes, index renames, or disabled telemetry streams.
- **Risk:** A critical rule that stops firing due to an upstream field rename looks identical to a peaceful environment until a major breach
  goes completely undetected.
- **Applicability:** All production SIEM detection rule sets and scheduled search pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query SIEM rule execution status logs for failures, partial-shard errors, missing index warnings, or skipped executions over the
     past 30
     days.
  2. Run a dependency check verifying every rule's required `logsource` index and referenced CIM fields actively contain non-zero events in
     the last 24 hours.
  3. Inspect automated alerting for rule-execution failures or broken field dependencies.
- **Expected Result:** Automated checks verify both rule execution health and live upstream field presence, immediately flagging any
  broken or
  starved rule.
- **Evidence:** 30-day rule execution health log, field-presence validation script output, and rule-health alert definitions.
- **Remediation:** Implement automated daily dependency checks validating every rule's target indices and fields against live data, and
  alert detection engineers on any execution error or zero-source match.
- **References:** NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>;
  NIST SP 800-53 Rev. 5 Release 5.2.0, SI-4, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10:2025, A09 — <https://top10.owasp.org/>

### LOG-DETECTION-005 Threat Technique Coverage Mapping and Gap Prioritization

- **Requirement:** Organizations MUST maintain a living threat coverage map linking active detection rules and data sources to recognized
  adversary tactics and techniques (such as MITRE ATT&CK or OWASP threat categories), reviewing high-priority blind spots quarterly against
  the current threat landscape and asset risk.
- **Security Objective:** Align detection engineering effort with the highest-likelihood attacker techniques rather than ad-hoc rule
  creation.
- **Risk:** Without systematic technique coverage mapping, teams over-invest in easy commodity alerts while leaving critical persistence,
  credential dumping, or cloud IAM abuse techniques unmonitored.
- **Applicability:** All enterprise detection engineering and SOC capability management programs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the organization's threat technique coverage matrix (e.g., ATT&CK Navigator export derived programmatically from detection
     metadata).
  2. Verify coverage assessments distinguish between untested/theoretical rules and validated rules with verified telemetry.
  3. Review quarterly gap-prioritization records showing top unmonitored techniques linked to active detection backlog items.
- **Expected Result:** A data-driven threat coverage matrix tracks validated rule coverage and feeds a prioritized quarterly detection
  roadmap.
- **Evidence:** Programmatically generated coverage matrix export and quarterly gap-review meeting notes/backlog.
- **Remediation:** Tag all detections with standardized technique IDs, auto-generate coverage heatmaps in CI, and prioritize quarterly
  telemetry onboarding and rule sprints around top unmonitored risks.
- **References:** NIST CSF 2.0, ID.RA-02, DE.AE-06 — <https://www.nist.gov/cyberframework>;
  NIST SP 800-61 Rev. 3, ID.RA, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

### LOG-DETECTION-006 Staged Rule Promotion and Canary Production Rollout

- **Requirement:** New or substantially modified detection rules MUST undergo staged rollout—running first in silent/shadow or dry-run
  evaluation mode against live production telemetry for a defined soak period to measure match rate and false-positive impact before
  promoting to active SOC alerting.
- **Security Objective:** Prevent newly deployed rules from flooding SOC queues or exhausting paging channels during production rollout.
- **Risk:** Promoting an untested query directly to high-severity paging routinely generates thousands of spurious alerts within minutes,
  overwhelming analysts and causing emergency rule disabling.
- **Applicability:** All production SIEM and XDR rule deployment pipelines.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the detection-as-code lifecycle states (`experimental` / `canary` / `production`) and promotion criteria in the deployment
     pipeline.
  2. Review recent rule promotions over the last 60 days to confirm rules soaked in canary/shadow mode with documented volume evaluation
     prior
     to enabling SOC notifications.
  3. Verify emergency rollback procedures can disable or demote a misbehaving rule via Git revert within minutes.
- **Expected Result:** Detection rules pass through documented canary/soak evaluation against live traffic before enabling SOC paging, with
  rapid Git rollback supported.
- **Evidence:** Detection lifecycle policy, canary soak volume evaluation records, and recent PR promotion history.
- **Remediation:** Implement a `canary`/`dry-run` rule stage in the SIEM pipeline that logs matches without creating SOC tickets until soak
  false-positive thresholds pass.
- **References:** NIST SP 800-53 Rev. 5 Release 5.2.0, CM-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-61 Rev. 3, DE.AE — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| LOG-DETECTION-001 | Detection-as-Code Version Control and Peer Review | Required | `NOT-TESTED` | | | | |
| LOG-DETECTION-002 | Detection Rule Metadata Ownership and Runbook Linkage | Required | `NOT-TESTED` | | | | |
| LOG-DETECTION-003 | Automated Synthetic Attack Replay and Rule Unit Testing | Required | `NOT-TESTED` | | | | |
| LOG-DETECTION-004 | Silent Detection Distinction and Continuous Efficacy Audits | Required | `NOT-TESTED` | | | | |
| LOG-DETECTION-005 | Threat Technique Coverage Mapping and Gap Prioritization | Recommended | `NOT-TESTED` | | | | |
| LOG-DETECTION-006 | Staged Rule Promotion and Canary Production Rollout | Recommended | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5 (Release 5.2.0), AU-6, CA-2, CM-3, IR-4, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for Cybersecurity Risk Management (2025) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (CSF) 2.0, ID.RA, DE.AE, DE.CM — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- OWASP Top 10 (2025), A09 Security Logging and Alerting Failures — <https://top10.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See [`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
