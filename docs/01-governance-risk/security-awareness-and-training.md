# Security Awareness and Training Checklist

## Metadata

- **Checklist ID:** GRC-AWARE
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** Organization-wide onboarding, annual security awareness, role-based
  technical/executive training, phishing simulations, and security culture metrics
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Human decisions sit behind every link clicked, credential entered, pull request approved, vendor
contract signed, and AI prompt pasted. A mature awareness program shifts from punitive annual
checkbox slides to **relevant, role-based, measurable education** paired with easy, blame-free
incident reporting.

This checklist specifies verifiable security awareness and training governance aligned with
**NIST SP 800-53 Rev. 5** (`AT-1` through `AT-4`), **NIST CSF 2.0** (`PR.AT-01`, `PR.AT-02`),
and **CIS Controls v8.1** alignment (Control 14 — identifiers/names only).

## 2. Scope

**In scope**

- Onboarding and annual baseline security awareness (`GRC-AWARE-001`)
- Role-based training for developers, admins, executives, and AI users (`GRC-AWARE-002`)
- Social engineering and phishing simulation exercises (`GRC-AWARE-003`)
- Blame-free incident reporting channels and reinforcement (`GRC-AWARE-004`)
- Curriculum currency covering emerging threats (`GRC-AWARE-005`)
- Completion tracking, non-compliance escalation, and metrics (`GRC-AWARE-006`)

**Out of scope**

- Technical email filtering and DMARC/SPF controls — see
  [16 · Email, DNS & Domain Security](../16-email-dns-domain-security/index.md)
- Policy distribution acknowledgment mechanics — see
  [Security Policies and Procedures](security-policies-and-procedures.md) (`GRC-POL`)

## 3. Applicability

- Controls `GRC-AWARE-001` through `GRC-AWARE-006` apply to all employees, contractors, temporary
  staff, and privileged third parties handling organizational systems or data.

## 4. Prerequisites

- **Access required:** LMS/training catalog, completion metrics dashboard, role-based curricula,
  phishing simulation reports (anonymized), and security-awareness charter.
- **Permissions:** Read-only auditor access to training records and HR headcount reconciliations.
- **Preparation:** Identify high-risk role cohorts (software developers, cloud/IT admins, finance/
  wire approvers, executives, HR/recruiting, AI builders/users).
- **Authorisation:** Passive record inspection requires security/HR approval; phishing simulations
  must carry explicit HR/executive approval before execution.

### Verification safety

- Report phishing-simulation and overdue-training metrics in aggregate or anonymized form inside
  audit working papers to respect employee privacy.

## 5. Security Checklist

### GRC-AWARE-001 Onboarding & Annual Baseline Security Awareness Training

- **Requirement:** All personnel (full-time, part-time, contractors, and temps accessing corporate
  systems) must complete **baseline security awareness training** during **onboarding** (within
  `30 days` of start; prior to accessing sensitive systems where risk warrants) and **annually**
  thereafter (`NIST SP 800-53 AT-2`, `NIST CSF 2.0 PR.AT-01`), covering phishing, password/MFA
  hygiene, data classification, device/physical security, and safe acceptable use.
- **Security Objective:** Ensure every workforce member shares a current baseline understanding of
  everyday security risks and expected behaviors.
- **Risk:** Untrained new hires or stale workforce habits leave staff vulnerable to trivial social
  engineering, accidental data leaks, and credential theft.
- **Applicability:** All employees and system-accessing contractors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect LMS curriculum confirming baseline modules cover core risk topics with comprehension
     checks (not passive click-through slides alone).
  2. Reconcile active HR/contractor roster against LMS completion logs confirming onboarding and
     annual completion rates meet SLA targets (e.g., `>= 98%`).
- **Expected Result:** Baseline training is mandatory at onboarding and annually with tracked
  comprehension and near-100% completion across active headcount.
- **Evidence:** Curriculum syllabus and LMS completion-rate export reconciled to active headcount.
- **Remediation:** Automate HR-triggered LMS enrollment on start date, enable annual recertification
  reminders, and include contractor accounts inside mandatory tracking.
- **References:** NIST SP 800-53 Rev. 5 (`AT-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AT-01`) —
  <https://www.nist.gov/cyberframework>; CIS Controls v8.1 (alignment — Control 14) —
  <https://www.cisecurity.org/controls>

### GRC-AWARE-002 Role-Based Training for Privileged, Dev, Finance & Executive Staff

- **Requirement:** Personnel holding **specialized or high-risk responsibilities** must complete
  targeted **role-based security training** at least annually (`NIST SP 800-53 AT-3`, `PR.AT-02`):
  secure coding/OWASP for developers, cloud/IAM least privilege for admins, BEC/wire-fraud
  verification for finance/AP, spear-phishing/travel security for executives, privacy handling for
  HR/support, and safe prompt/data-leakage rules for teams using generative AI tools.
- **Security Objective:** Equip high-impact roles with practical defenses matching the specific
  threats and privileged blast radius they manage daily.
- **Risk:** Generic end-user slides do not teach developers to stop injection flaws or finance
  teams to verify out-of-band vendor bank-account change requests.
- **Applicability:** Developers, IT/cloud/security admins, finance/procurement, HR, and executives.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the role-to-training matrix verifying tailored curricula exist for each high-risk
     cohort (including secure development and safe AI usage).
  2. Sample cohort completion records confirming specialized training completion and periodic
     refreshing aligned with evolving job stacks.
- **Expected Result:** High-risk role groups complete relevant, practical annual training aligned
  to their actual technical and operational responsibilities.
- **Evidence:** Role-to-training matrix and anonymized cohort completion summary.
- **Remediation:** Assign targeted modules (e.g., OWASP secure coding labs, BEC verification drills,
  cloud IAM labs) mapped automatically from HR/IdP job-role groups.
- **References:** NIST SP 800-53 Rev. 5 (`AT-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AT-02`) —
  <https://www.nist.gov/cyberframework>

### GRC-AWARE-003 Phishing & Social-Engineering Simulation Program

- **Requirement:** Organizations should run periodic, **realistic, non-punitive social-engineering
  simulations** (phishing email, and where risk-appropriate SMS/vishing/deepfake awareness drills)
  approved by HR/Legal — delivering **immediate supportive teachable-moment micro-lessons** on
  clicks, tracking **both click rates and positive report rates**, and avoiding humiliating or
  deceptive internal crises (e.g., fake layoffs/medical emergencies).
- **Security Objective:** Measure real-world resilience to phishing and reinforce rapid suspicious-
  message reporting habits without damaging internal trust.
- **Risk:** Relying solely on passive videos misses real inbox behavior; conversely, hostile
  punitive phishing tests drive employees to hide mistakes rather than report real breaches.
- **Applicability:** All corporate email/collaboration users (`Recommended` mature awareness).
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect simulation program governance verifying HR/executive approval, acceptable pretext
     boundaries, and constructive micro-training triggered after failures.
  2. Review trend reports across the last 4+ campaigns checking improvement in **report-to-click
     ratio** and extra coaching offered to repeat-affected cohorts.
- **Expected Result:** Periodic ethical simulations run smoothly with immediate coaching and
  measurable reporting-rate gains over time.
- **Evidence:** Campaign charter/pretext policy and anonymized quarterly trend report.
- **Remediation:** Replace punitive click shaming with positive reporting recognition, retire
  harmful pretexts, and diversify scenarios (QR/quishing, collaboration chat, BEC).
- **References:** NIST SP 800-53 Rev. 5 (`AT-2(3)` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1 (alignment — Control 14)
  — <https://www.cisecurity.org/controls>

### GRC-AWARE-004 Easy, Blame-Free Incident Reporting & Security Champions

- **Requirement:** Awareness programs must visibly promote **simple, single-action, blame-free
  incident reporting channels** (e.g., one-click report-phishing button, dedicated security email/
  Slack/hotline for lost devices, accidental sends, or suspected AI leaks) reinforced through
  regular reminders, and should nurture departmental **security champions** bridging central
  security with product, IT, and business teams.
- **Security Objective:** Shorten mean-time-to-detect by empowering staff to report mistakes
  instantly instead of hiding them out of fear of punishment.
- **Risk:** When reporting feels hard or punitive, employees stay silent after clicking malware or
  emailing a file wrongly — turning containable mistakes into major breaches.
- **Applicability:** All workforce members and partner contractors.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Verify reporting instructions are prominently accessible (intranet home, email client button,
     desktop shortcut) and explicitly state timely good-faith reporting is encouraged.
  2. Check SOC ticket intake confirming user-submitted reports receive prompt acknowledgement and
     feedback ("thanks — confirmed phish/safe").
- **Expected Result:** Frictionless, blame-free reporting channels operate actively with responsive
  SOC triage and positive reinforcement.
- **Evidence:** Intranet/email-button capture and sample SOC user-report response metrics.
- **Remediation:** Deploy one-click email reporting, simplify intranet "Report a Concern" links,
  respond to every reporter, and establish departmental security champions.
- **References:** NIST CSF 2.0 (`PR.AT-01`, `DE.AE` context) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`IR-6`, `AT-2`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-AWARE-005 Curriculum Currency & Emerging-Threat Refreshes

- **Requirement:** Security awareness and role-based curricula must be **reviewed and updated at
  least annually** (and supplemented with concise ad-hoc bulletins during major active threats or
  internal incident trends) to cover **emerging risks** — e.g., MFA push-bombing, QR-code phishing,
  deepfake voice/video BEC, malicious packages/browser extensions, and shadow AI data leakage.
- **Security Objective:** Keep education relevant to the actual tactics adversaries use today
  rather than repeating decade-old password-complexity slides.
- **Risk:** Outdated training leaves staff unprepared for modern phishing proxies, AI-crafted BEC,
  and voice-cloning scams.
- **Applicability:** All security awareness and role-based training programs.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect curriculum revision logs verifying annual content updates referencing current threat
     patterns and recent anonymized internal incident/near-miss learnings.
  2. Review sample timely threat bulletins/micro-updates distributed during the past year.
- **Expected Result:** Training content evolves annually and incorporates timely advisories
  grounded in real internal and sector threats.
- **Evidence:** Curriculum change log and sample threat-bulletin archives.
- **Remediation:** Refresh core modules annually using SOC/IR trend inputs and publish brief
  quarterly/ad-hoc micro-tips addressing current scam tactics.
- **References:** NIST SP 800-53 Rev. 5 (`AT-2`, `AT-3`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-AWARE-006 Training Records Retention, Overdue Escalation & Effectiveness Metrics

- **Requirement:** Organizations must retain **auditable training completion records** (`AT-4`,
  recording user ID, module/version, completion date, and score per audit/regulatory retention
  periods), enforce **automated manager escalation** (and optional conditional restrictions for
  persistent non-completion of mandatory training), and report **effectiveness KPIs** (not just
  completion percentage — e.g., mean time to report, simulation trends, repeat findings) to
  governance oversight (`GRC-GOV-005`).
- **Security Objective:** Prove audit compliance unambiguously and drive continuous improvement
  in human-layer risk reduction.
- **Risk:** Missing records fail external SOC 2/ISO/regulatory audits, and lacking escalation lets
  repeat delinquents ignore mandatory security training indefinitely.
- **Applicability:** All organizations operating formal compliance and awareness programs.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Sample LMS historical records verifying user, course version, timestamp, and quiz pass status
     are retained across the required audit window (typically `>= 3 years`).
  2. Verify automated reminder/manager-escalation workflows trigger on overdue assignments and
     leadership dashboards track both completion and behavioral outcomes.
- **Expected Result:** Auditable training records persist per retention schedules, overdue learners
  escalate automatically, and outcome metrics inform steering-committee reviews.
- **Evidence:** Sample retained LMS record export, escalation rule config, and KPI report excerpt.
- **Remediation:** Archive annual LMS completion snapshots immutably, configure automated 14/30-day
  manager escalations, and track reporting/outcome metrics alongside completion rates.
- **References:** NIST SP 800-53 Rev. 5 (`AT-4`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`GV.OV-01`) —
  <https://www.nist.gov/cyberframework>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-AWARE-001 | Onboarding & Annual Baseline Security Awareness Training | Required | `NOT-TESTED` | | | | |
| GRC-AWARE-002 | Role-Based Training for Privileged, Dev, Finance & Executive Staff | Required | `NOT-TESTED` | | | | |
| GRC-AWARE-003 | Phishing & Social-Engineering Simulation Program | Recommended | `NOT-TESTED` | | | | |
| GRC-AWARE-004 | Easy, Blame-Free Incident Reporting & Security Champions | Required | `NOT-TESTED` | | | | |
| GRC-AWARE-005 | Curriculum Currency & Emerging-Threat Refreshes | Recommended | `NOT-TESTED` | | | | |
| GRC-AWARE-006 | Training Records Retention, Overdue Escalation & Effectiveness Metrics | Required | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the LMS, role-based curricula,
simulation campaigns, reporting channels, and completion-record archives in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Controls v8.1 (alignment) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
