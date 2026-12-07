# Access Reviews Checklist

## Metadata

- **Checklist ID:** IAM-REVIEWS
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Identity governance platforms, enterprise IdPs, cloud IAM, SaaS applications, and databases
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Access reviews (entitlement recertification campaigns) verify periodically that granted roles, group memberships, guest
access, and API credentials remain strictly necessary for current business duties. Superficial "rubber-stamp"
campaigns lacking attributable decision logs, automated revocation upon denial, self-approval blocks, or scope
completeness checks create audit theater while leaving excessive privileges intact.

This checklist specifies controls for scheduled campaign cadence, dated and attributable decision records, automated
revocation enforcement, risk-prioritized reviews, event-driven micro-certifications, and scope completeness
verification aligned with NIST SP 800-53 Rev. 5, NIST SP 800-207, OWASP ASVS v5.0.0, and CIS Controls v8.1.

## 2. Scope

**In scope**

- Scheduled Periodic Access Certification Campaigns Across All Entitlement Tiers (`IAM-REVIEWS-001`)
- Attributable Decision Records and Prohibition of Self-Approval in Reviews (`IAM-REVIEWS-002`)
- Automated Deprovisioning Enforcement for Denied or Uncertified Access (`IAM-REVIEWS-003`)
- Risk-Prioritized Certification for Privileged Roles, API Keys, and External Identities (`IAM-REVIEWS-004`)
- Event-Driven Micro-Certifications Triggered by Organizational or Risk Changes (`IAM-REVIEWS-005`)
- Independent Audit Verification of Review Completeness and Scope Coverage (`IAM-REVIEWS-006`)

**Out of scope**

- Joiner-Mover-Leaver provisioning pipelines (see [User Lifecycle Management](user-lifecycle-management.md))
- Initial RBAC role catalog and SoD modeling (see [Role-Based Access Control](role-based-access-control.md))
- Team-owned service account periodic revalidation (see [Service Accounts](service-accounts.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-REVIEWS-001 through IAM-REVIEWS-004:** Mandatory across all enterprise IdPs, IGA platforms, cloud control
  planes, and business-critical applications holding sensitive or regulated data.
- **IAM-REVIEWS-005:** Applies to organizations operating automated HR-linked IGA or Zero Trust event workflows.
- **IAM-REVIEWS-006:** Applies to internal audit, GRC, and security assurance teams governing compliance certification
  cycles.

## 4. Prerequisites

- **Access required:** Read-only access to Identity Governance and Administration (IGA) access review campaigns,
  campaign decision logs, revocation job histories, and application entitlement inventories.
- **Permissions:** Identity Governance Reader, Compliance Auditor, or Security Reader roles.
- **Preparation:** Gather the previous 12 months of completed access review campaign exports, reviewer-exclusion rules,
  and the authoritative Tier-0/Tier-1/Tier-2 application catalog.
- **Authorisation:** Verification must be performed with written authorization of the identity governance and audit
  leads within the agreed assessment boundary.

### Verification safety

- Reviewing historical campaign logs, decision exports, and revocation records is passive and safe in production.
- Do NOT modify active review campaign configurations or trigger live denial-revocation jobs during assessment; test
  auto-revocation logic only in staging.

## 5. Security Checklist

### IAM-REVIEWS-001 Scheduled Periodic Access Certification Campaigns Across All Entitlement Tiers

- **Requirement:** Organizations MUST execute formal access certification campaigns on a risk-tiered schedule—at least
  quarterly for privileged administrative roles, Tier-0/Tier-1 applications, and external guests, and at least
  semiannually or annually for standard enterprise user access and non-critical applications.
- **Security Objective:** Ensure every active human entitlement is periodically re-justified against current job
  responsibilities rather than remaining indefinitely after initial grant.
- **Risk:** Without recurring certification cadences, historical project permissions and legacy roles accumulate across
  years of organizational change.
- **Applicability:** All enterprise IdPs, cloud tenants, production databases, and business-critical SaaS applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the access governance policy to confirm documented certification frequencies per risk tier (privileged,
     external guest, standard application).
  2. Query the IdP or IGA access review schedule definitions for the preceding 12 months:

     ```powershell
     Get-MgIdentityGovernanceAccessReviewDefinition -All |
       Select-Object DisplayName,Status,CreatedDateTime,@{N='Recurrence';E={$_.Settings.Recurrence.Pattern.Type}}
     ```

  3. Verify every in-scope Tier-0/Tier-1 system and privileged role completed scheduled certification within its
     defined SLA without skipped quarters.
- **Expected Result:** Documented certification frequencies exist by risk tier, and completed campaign logs verify
  consistent on-time execution across all in-scope entitlements.
- **Evidence:** Access governance schedule policy, IGA review definition export, and 12-month campaign completion
  calendar.
- **Remediation:** Configure recurring access review schedules in the IGA platform aligned with risk tiers, and assign
  backup reviewers and automated escalation reminders to prevent missed cycles.
- **References:** NIST SP 800-53 Rev. 5, AC-2(3), AC-6(7) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>

### IAM-REVIEWS-002 Attributable Decision Records and Prohibition of Self-Approval in Reviews

- **Requirement:** Every access review campaign MUST produce an immutable, dated, and attributable decision record
  identifying the exact reviewer, decision timestamp, subject, entitlement evaluated, action taken (Approve or Revoke),
  and business justification for privileged approvals. Reviewers MUST be technically prevented from approving their own
  access or circumventing independent review.
- **Security Objective:** Provide verifiable forensic and audit proof of who attested to each entitlement and block
  conflicts of interest.
- **Risk:** Summary reports showing merely that "a campaign closed" hide rubber-stamping and self-approvals, rendering
  certification useless for security assurance and compliance audits.
- **Applicability:** All IGA platforms, custom certification scripts, and manual spreadsheet-based review workflows.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect IGA campaign settings (`AutoApplyDecisionsEnabled`, `DefaultDecision`, self-review restrictions) to verify
     reviewers cannot certify their own entitlements:

     ```powershell
     Get-MgIdentityGovernanceAccessReviewDefinition -All |
       Select-Object DisplayName,@{N='BlockSelfReview';E={$_.Settings.JustificationRequiredOnApproval}}
     ```

  2. Export detailed decision line items from the most recent completed campaign and verify every record preserves
     `reviewedBy`, `reviewedDateTime`, `decision`, `targetPrincipal`, and `justification`.
  3. Run a cross-check comparing `reviewedBy` against `principalId` across all approved rows to confirm zero
     self-approvals occurred.
- **Expected Result:** Campaign exports contain complete per-entitlement attributable decision logs with zero instances
  of self-approval.
- **Evidence:** Detailed campaign decision CSV/JSON export, IGA anti-self-review configuration, and self-approval
  validation query output.
- **Remediation:** Enable technical self-review prohibition and mandatory justification for privileged approvals in the
  IGA platform, and route manager/owner entitlements to an independent peer or skip-level reviewer.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-5, AU-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>

### IAM-REVIEWS-003 Automated Deprovisioning Enforcement for Denied or Uncertified Access

- **Requirement:** Entitlements marked `Deny` or `Revoke` during a certification campaign—as well as entitlements left
  undecided past the campaign deadline under a fail-closed policy—MUST be removed automatically upon campaign completion
  (or within <=24–72 hours via automated ITSM fulfillment). Auto-approval of unreviewed items at deadline MUST be
  prohibited for privileged and sensitive access.
- **Security Objective:** Ensure access certification outcomes actually reduce excess privilege rather than stalling in
  unworked manual ticket queues.
- **Risk:** Default-approve fallback rules or manual revocation backlogs allow denied and unverified permissions to
  remain active for months after review completion.
- **Applicability:** All IGA certification campaigns and downstream connected entitlement targets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IGA review settings for `DefaultDecision` and `AutoApplyDecisionsEnabled` to confirm auto-apply is active
     and default fallback for unreviewed items is `Deny` (or escalated, never `Approve`) for privileged/sensitive tiers.
  2. Sample at least ten `Deny` decisions from the latest completed campaign and verify corresponding group/role
     removal timestamps in IdP/cloud audit logs occurred within SLA.
  3. Check open revocation failure queues to verify failed automated removals trigger escalation and remediation tickets.
- **Expected Result:** Denied and uncertified sensitive items are automatically revoked on schedule, zero privileged
  campaigns default to auto-approve, and sampled denials show verified removal logs.
- **Evidence:** IGA campaign `DefaultDecision` settings export, sampled revocation audit logs, and failure-escalation
  records.
- **Remediation:** Enable automated decision application in IGA campaigns, switch `DefaultDecision` from `Approve` to
  `Deny` or skip-level escalation, and automate ITSM integration for non-SCIM targets.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6(7) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0-V8.3.2 — <https://asvs.owasp.org/>;
  CIS Controls v8.1, Safeguards 6.2, 6.8 — <https://www.cisecurity.org/controls>

### IAM-REVIEWS-004 Risk-Prioritized Certification for Privileged Roles, API Keys, and External Identities

- **Requirement:** Access review interfaces MUST surface contextual risk and usage telemetry—including last sign-in or
  role-activation timestamp, dormant-entitlement flags, Segregation of Duties violations, personal API keys, and external
  guest indicators—so reviewers can rapidly identify and revoke unused or high-risk permissions rather than guessing from
  cryptic group names.
- **Security Objective:** Improve reviewer decision quality and focus scrutiny on dormant privileges, SoD conflicts, and
  external exposures.
- **Risk:** Presenting cryptic technical group names (`app-prd-rw-99`) with zero usage or risk context causes reviewer
  fatigue and blind approval of unused administrative rights.
- **Applicability:** Enterprise IGA certification portals, cloud entitlement reviews, and privileged access reviews.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect active review definitions (`RecommendationsEnabled`, `RecommendationLookBackDuration`) and verify reviewer
     screens display plain-language role descriptions, last-used dates, and peer/dormancy recommendations.
  2. Verify high-risk review scopes explicitly cover standing personal access tokens (PATs), cloud privilege escalations,
     and B2B guest memberships alongside standard application roles.
  3. Interview a sample of business/engineering reviewers to confirm visibility into usage telemetry and role meaning
     during certification.
- **Expected Result:** Review campaigns present human-readable entitlement metadata, usage inactivity signals, and SoD
  warnings, and cover privileged roles, API keys, and external guests.
- **Evidence:** IGA recommendation settings export, reviewer portal UI sample, and scope checklist covering PATs/guests.
- **Remediation:** Enrich directory group/role metadata with plain-language descriptions, enable IdP usage-based review
  recommendations, and extend certification coverage to PATs and guest packages.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AC-6(7) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguard 6.8 — <https://www.cisecurity.org/controls>

### IAM-REVIEWS-005 Event-Driven Micro-Certifications Triggered by Organizational or Risk Changes

- **Requirement:** Beyond calendar schedules, IGA workflows SHOULD automatically launch targeted event-driven
  micro-certifications when high-risk triggers occur—such as manager changes, department transfers, extended leave
  returns, high user-risk alerts, or project offboarding.
- **Security Objective:** Promptly validate or strip contextual entitlements at the exact moment an employee's reporting
  chain or risk posture shifts.
- **Risk:** Waiting up to 6–12 months for the next calendar review leaves transferred personnel or elevated-risk accounts
  holding outdated project privileges across organizational boundaries.
- **Applicability:** Enterprise IGA deployments integrated with HRIS and SIEM/identity-risk pipelines.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IGA lifecycle event triggers to confirm micro-certification workflows are bound to HR manager/department
     change attributes and identity risk alerts.
  2. Review recent micro-certification campaign logs from the preceding 90 days to verify automatic creation and
     completion upon mover events.
  3. Confirm reviewer assignment routes to the user's new manager or resource owner rather than the obsolete prior
     manager.
- **Expected Result:** Automated micro-certifications trigger upon organizational transfers and risk elevations, routing
  reviews to the current accountable manager or data owner.
- **Evidence:** IGA event-trigger rule configuration and recent micro-certification execution logs.
- **Remediation:** Configure HR attribute-change triggers in the IGA platform to launch targeted 14-day manager
  micro-certifications on role, department, or manager changes.
- **References:** NIST SP 800-53 Rev. 5, AC-2(3), PS-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  NIST SP 800-207 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### IAM-REVIEWS-006 Independent Audit Verification of Review Completeness and Scope Coverage

- **Requirement:** Before closing each certification cycle, governance or internal audit personnel MUST reconcile
  reviewed entitlements against authoritative application, cloud, database, and directory inventories to confirm zero
  in-scope accounts, local admins, or shadow SaaS tenants were omitted from certification scope.
- **Security Objective:** Eliminate blind spots caused by unintegrated local databases, orphaned admin groups, or new
  applications missed during campaign scoping.
- **Risk:** Certifying only IGA-connected applications creates false assurance while unreviewed local DBAs and shadow
  SaaS admins escape oversight completely.
- **Applicability:** Enterprise GRC/IAM governance functions and regulated compliance environments.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the master authoritative inventory of Tier-0/Tier-1 systems, cloud accounts, databases, and critical SaaS
     applications.
  2. Compare the master inventory against the completed review campaign population counts and application list for the
     latest cycle.
  3. Verify documented remediation plans exist for any newly discovered or disconnected systems missing automated review
     coverage.
- **Expected Result:** Campaign scope covers 100% of in-scope systems and privileged populations, with completeness
  reconciliation signed off before cycle closure.
- **Evidence:** Scope-completeness reconciliation workbook, population count comparison, and remediation tracking items.
- **Remediation:** Establish a mandatory pre-campaign scope reconciliation check against the CMDB/SaaS discovery catalog
  and incorporate non-federated critical apps via CSV ingestion until SCIM/IGA integration completes.
- **References:** NIST SP 800-53 Rev. 5, AC-2, AU-6, CA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1, Safeguards 5.1, 6.8 — <https://www.cisecurity.org/controls>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-REVIEWS-001 | Scheduled Periodic Access Certification Campaigns Across All Entitlement Tiers | Required | `NOT-TESTED` | | | | |
| IAM-REVIEWS-002 | Attributable Decision Records and Prohibition of Self-Approval in Reviews | Required | `NOT-TESTED` | | | | |
| IAM-REVIEWS-003 | Automated Deprovisioning Enforcement for Denied or Uncertified Access | Required | `NOT-TESTED` | | | | |
| IAM-REVIEWS-004 | Risk-Prioritized Certification for Privileged Roles, API Keys, and External Identities | Required | `NOT-TESTED` | | | | |
| IAM-REVIEWS-005 | Event-Driven Micro-Certifications Triggered by Organizational or Risk Changes | Recommended | `NOT-TESTED` | | | | |
| IAM-REVIEWS-006 | Independent Audit Verification of Review Completeness and Scope Coverage | Recommended | `NOT-TESTED` | | | | |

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

- NIST SP 800-53 Security and Privacy Controls (5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-207 Zero Trust Architecture — <https://csrc.nist.gov/pubs/sp/800/207/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> —
  Proprietary (member-gated guidance; identifiers and alignment only)

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
