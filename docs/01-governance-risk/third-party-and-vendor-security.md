# Third-Party and Vendor Security Checklist

## Metadata

- **Checklist ID:** GRC-TP
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Annual
- **Applicable Environments:** SaaS providers, cloud/infrastructure hosts, managed service providers
  (MSPs), software suppliers, colocation sites, contractors, and critical fourth-party dependencies
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Modern organizations extend trust deeply into external suppliers — cloud platforms, SaaS vendors,
open-source dependencies, MSPs, colocation operators, and AI API providers. A breach at one
over-privileged vendor instantly becomes your breach. Strong Third-Party / Supply Chain Risk
Management (C-SCRM) screens suppliers *before* contracting, binds enforceable security clauses,
monitors posture continuously, tracks customer-owned controls (CUECs), and executes clean
offboarding when relationships end.

This checklist specifies verifiable vendor-security governance aligned with **NIST CSF 2.0**
(`GV.SC-01`, `GV.SC-07`), **NIST SP 800-161 Rev. 1**, **NIST SP 800-53 Rev. 5** (`SR-1`, `SR-6`,
`SA-9`), and **NIST SP 800-218 v1.1**.

## 2. Scope

**In scope**

- Authoritative vendor inventory and risk-based tiering (`GRC-TP-001`)
- Pre-contract due diligence and independent assurance review (`GRC-TP-002`)
- Contractual security, breach-notification, and DPA clauses (`GRC-TP-003`)
- Sub-processor / fourth-party visibility and CUEC tracking (`GRC-TP-004`)
- Continuous third-party monitoring and annual reassessment (`GRC-TP-005`)
- Vendor offboarding, access revocation, and data sanitization (`GRC-TP-006`)

**Out of scope**

- Technical software dependency/SBOM scanning in CI/CD — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- Colocation physical cage inspections — see
  [Data Center Physical Security](../19-physical-security/data-center-physical-security.md) (`PHY-DATACENTER`)
- External AI API zero-retention technical routing — see `AIS-DISCLOSURE-006`

## 3. Applicability

- Controls `GRC-TP-001` through `GRC-TP-006` apply to all external vendors, SaaS applications,
  MSPs, consultants, and software suppliers accessing corporate systems, networks, or data.

## 4. Prerequisites

- **Access required:** Vendor register, procurement intake workflow, contract/DPA templates,
  recent vendor SOC 2/ISO 27001 reviews, CUEC tracker, and offboarding checklists.
- **Permissions:** Read-only auditor access to vendor-risk tooling and procurement records (redacted
  for commercial pricing terms).
- **Preparation:** Identify critical/Tier-1 vendors (cloud providers, IdP, payroll, source host,
  managed SOC, AI APIs) and reconcile against accounts-payable spend feeds.
- **Authorisation:** Document review requires compliance/procurement/security owner approval.

### Verification safety

- Vendor audit reports (SOC 2 Type II, pentest summaries) are strictly confidential under NDA;
  store evidence summaries inside restricted audit repositories only.

## 5. Security Checklist

### GRC-TP-001 Authoritative Vendor Inventory & Risk-Based Tiering

- **Requirement:** Organizations must maintain a complete **third-party/supplier inventory**
  (`NIST CSF 2.0 GV.SC-01`, `ID.AM-04` context) reconciled periodically against procurement/accounts-
  payable feeds and SSO/CASB telemetry — recording internal business owner, service description,
  data classification processed, network/system access, criticality, and **inherent risk tier**
  (e.g., Critical / High / Medium / Low) determining review depth.
- **Security Objective:** Eliminate unvetted shadow vendors and focus deep assurance effort on
  suppliers holding sensitive data or critical operational dependencies.
- **Risk:** Treating a low-risk stationery supplier identically to a core payroll SaaS wastes review
  bandwidth while leaving critical SaaS integrations uninventoried.
- **Applicability:** All active suppliers, SaaS vendors, MSPs, and external contractors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Reconcile the vendor-risk register against finance AP spend and SSO/OAuth app lists to detect
     unregistered active suppliers.
  2. Verify every Tier-1/Tier-2 supplier carries a named internal business owner, data scope,
     inherent risk tier, and next reassessment date.
- **Expected Result:** A complete, tiered vendor inventory aligns with spend/SSO records and drives
  proportionate due-diligence rigor.
- **Evidence:** Vendor inventory export, tiering criteria, and AP/SSO reconciliation note.
- **Remediation:** Require security-register intake inside procurement PO workflows, classify
  backlogged active vendors, and flag shadow SaaS for formal review or removal.
- **References:** NIST CSF 2.0 (`GV.SC-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>

### GRC-TP-002 Pre-Contract Due Diligence & Independent Assurance Verification

- **Requirement:** Before signing contracts or granting data/network access to Critical or High
  vendors, organizations must complete **risk-tiered security due diligence** (`SR-6`, `SA-9`) —
  evaluating independent third-party assurance reports (**SOC 2 Type II**, **ISO/IEC 27001**,
  penetration-test executive summaries), architecture/SSO/encryption controls, vulnerability/SBOM
  maturity (`NIST SP 800-218`), and privacy/AI-training policies — recording risk exceptions formally
  before onboarding.
- **Security Objective:** Catch weak security posture *before* sensitive data or credentials leave
  organizational boundaries, when negotiating leverage is highest.
- **Risk:** Signing first and assessing later forces teams either to accept severe unresolved gaps
  or unwind expensive live integrations under deadline pressure.
- **Applicability:** All newly onboarded Critical/High/Medium vendors and major contract renewals.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample 3–5 recently onboarded Tier-1/Tier-2 suppliers confirming documented due-diligence
     reviews completed *before* contract signature and production data exchange.
  2. Verify reviewers actually read SOC 2/ISO report scopes, cover periods, and **qualified
     opinions/exceptions** (not merely archiving PDFs unread).
- **Expected Result:** Pre-contract reviews validate relevant assurance scope and exceptions, with
  identified gaps remediated or formally risk-accepted prior to go-live.
- **Evidence:** Sampled pre-contract review memos, assurance checklists, and exception sign-offs.
- **Remediation:** Insert a mandatory security-signoff gate into procurement CLM workflows blocking
  PO execution for High/Critical suppliers until due diligence closes.
- **References:** NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>;
  NIST SP 800-53 Rev. 5 (`SR-6`, `SA-9`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-TP-003 Contractual Security, Breach-Notification & Data-Protection Clauses

- **Requirement:** Contracts and DPAs with suppliers handling sensitive data or critical services
  must include enforceable **security addenda** specifying: baseline control commitments, **breach/
  incident notification SLA** (e.g., `<= 24–72 hours`), right-to-audit or annual independent report
  delivery, **sub-processor change notice/objection rights**, data residency/no-AI-training limits,
  minimum cyber insurance (where risk warrants), and **data return/destruction obligations** on exit.
- **Security Objective:** Establish legally enforceable security, transparency, and incident-
  coordination rights with external suppliers.
- **Risk:** Without contractual notification SLAs or exit-erasure clauses, vendors can delay
  disclosing breaches for weeks and retain customer data indefinitely after termination.
- **Applicability:** All Critical, High, and personal-data-processing supplier contracts.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review standard Legal/Security vendor addendum templates verifying presence of incident SLA,
     audit-report, sub-processor, residency/no-training, and termination-erasure clauses.
  2. Sample active Tier-1 contracts confirming security addenda/DPAs were executed cleanly (with
     deviations tracked via Legal + Security sign-off).
- **Expected Result:** Standard security clauses protect Tier-1/Tier-2 relationships consistently,
  with negotiated carve-outs explicitly approved and logged.
- **Evidence:** Standard security addendum checklist and sampled contract-clause verification log.
- **Remediation:** Standardize Legal security/DPA riders, integrate addendum verification into CLM
  checklists, and remediate legacy gaps at next contract renewal.
- **References:** NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>;
  NIST CSF 2.0 (`GV.SC-01`, `GV.SC-07`) — <https://www.nist.gov/cyberframework>

### GRC-TP-004 Sub-Processor (Fourth-Party) Tracking & CUEC Ownership

- **Requirement:** For Critical/High cloud, SaaS, and managed providers, organizations must track
  **material fourth-party sub-processors** (concentration risk — e.g., multiple vendors sharing one
  single underlying cloud/region) and explicitly assign **internal owners to every Complementary
  User Entity Control (CUEC)** / shared-responsibility obligation listed inside vendor audit reports
  (e.g., enabling MFA, configuring bucket privacy, maintaining authorized user lists).
- **Security Objective:** Avoid blind spots caused by shared downstream failures and close the
  classic gap where teams wrongly assume a vendor's SOC 2 covers customer-side settings.
- **Risk:** Ignoring CUECs leaves misconfigured cloud/SaaS tenants wide open even when the vendor
  itself holds spotless SOC 2 / ISO 27001 certifications.
- **Applicability:** All Critical and High SaaS, IaaS, PaaS, and MSP suppliers.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect annual SOC 2 review records verifying listed CUECs are mapped to verified internal
     controls or tracked remediation tickets.
  2. Review sub-processor change notifications and critical single-provider concentration risks.
- **Expected Result:** Vendor-report CUECs map cleanly to accountable internal owners, and major
  fourth-party concentration risks are visible to governance.
- **Evidence:** CUEC responsibility tracker and sub-processor review log.
- **Remediation:** Add a CUEC verification section to every annual SOC 2 review template and map
  critical vendor dependencies in BCP/DR impact tables (`GRC-BCM`).
- **References:** NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>;
  NIST SP 800-53 Rev. 5 (`SR-6`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-TP-005 Continuous Third-Party Monitoring & Periodic Reassessment

- **Requirement:** Vendor risk is not "one and done" at signing: Critical/High suppliers must
  undergo **annual reassessment** (refreshing SOC 2/ISO/pentest reports, reviewing security
  incidents, and verifying renewed contracts), supplemented by **continuous monitoring** of vendor
  breach disclosures, major CVEs, external posture signals, and status changes (`GV.SC-07`), with
  defined escalation workflows when a supplier suffers a material incident.
- **Security Objective:** Detect deteriorating vendor security or newly disclosed supply-chain
  breaches promptly rather than years after initial onboarding.
- **Risk:** A vetted supplier acquired, breached, or silently dropping certifications can expose
  dependent customers long before the next contract renewal date.
- **Applicability:** All active Critical, High, and Medium vendors (`annual` for Tier 1–2;
  proportionate cadence for Tier 3).
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Verify active Tier-1/Tier-2 suppliers hold reassessment reviews completed within the past
     12 months (or documented overdue escalation tickets).
  2. Confirm monitoring alerts cover vendor breach announcements, sub-processor updates, and
     critical CVEs affecting vendor software/platforms, routing directly to IR/TPRM queues.
- **Expected Result:** Tier-1/Tier-2 vendors maintain current annual reviews paired with active
  breach/advisory monitoring and escalation runbooks.
- **Evidence:** Vendor reassessment schedule/status report and sample breach-monitoring alert log.
- **Remediation:** Automate annual reassessment tickets 60 days before report expiry, subscribe to
  vendor security trust portals/advisories, and integrate supplier breaches into IR playbooks.
- **References:** NIST CSF 2.0 (`GV.SC-07`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>

### GRC-TP-006 Vendor Offboarding, Access Revocation & Exit Data Sanitization

- **Requirement:** Terminating or replacing a vendor must execute a documented **offboarding
  checklist** covering immediate revocation of SSO/SAML, API keys, OAuth tokens, VPN/firewall
  tunnels, and physical badges (`PHY-VISITOR-005`), confirmation of **data export/retrieval**, and
  written **vendor data-deletion/sanitization attestation** (`DPB-DISPOSAL-005`) within contractual
  timelines — transitioning the vendor record to `Retired` cleanly.
- **Security Objective:** Eliminate lingering external backdoors and orphaned corporate/customer
  data inside ex-suppliers' environments.
- **Risk:** Former MSPs or canceled SaaS tools routinely retain active API keys, VPN tunnels, or
  unpurged backups for months or years after contract cancellation.
- **Applicability:** All terminating external vendor, contractor, SaaS, and MSP engagements.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample 3–5 recently terminated vendors confirming completed offboarding tickets evidencing
     SSO/IAM/API/network/badge revocation timestamps.
  2. Verify written data-deletion confirmations from exiting vendors holding confidential or
     personal data.
- **Expected Result:** Exiting vendors lose all logical/physical access promptly and deliver
  documented data-sanitization confirmation prior to record closure.
- **Evidence:** Sample completed vendor offboarding checklists and vendor deletion attestations.
- **Remediation:** Link procurement contract-termination notices directly to automated IT/IAM
  revocation tickets and track deletion certificates until received and archived.
- **References:** NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final>;
  NIST SP 800-53 Rev. 5 (`SR-6`, `MP-6`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-TP-001 | Authoritative Vendor Inventory & Risk-Based Tiering | Required | `NOT-TESTED` | | | | |
| GRC-TP-002 | Pre-Contract Due Diligence & Independent Assurance Verification | Required | `NOT-TESTED` | | | | |
| GRC-TP-003 | Contractual Security, Breach-Notification & Data-Protection Clauses | Required | `NOT-TESTED` | | | | |
| GRC-TP-004 | Sub-Processor (Fourth-Party) Tracking & CUEC Ownership | Recommended | `NOT-TESTED` | | | | |
| GRC-TP-005 | Continuous Third-Party Monitoring & Periodic Reassessment | Required | `NOT-TESTED` | | | | |
| GRC-TP-006 | Vendor Offboarding, Access Revocation & Exit Data Sanitization | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the vendor register, TPRM intake
workflow, contract addendum templates, reassessment schedules, and offboarding records in scope.

## 7. References

- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-161 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/161/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-218 v1.1 — <https://csrc.nist.gov/pubs/sp/800/218/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
