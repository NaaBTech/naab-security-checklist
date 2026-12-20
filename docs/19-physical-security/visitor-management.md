# Visitor Management Checklist

## Metadata

- **Checklist ID:** PHY-VISITOR
- **Domain:** 19 · Physical Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-20
- **Last Reviewed:** 2026-12-20
- **Review Frequency:** Annual
- **Applicable Environments:** Corporate office reception areas, data-center visitor desks,
  contractor/vendor check-in portals, and escorted access workflows for restricted zones
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Visitors, auditors, HVAC technicians, telecom engineers, and delivery couriers routinely require
temporary physical entry into controlled buildings and IT rooms. Without pre-authorization,
identity verification, visually distinct expiring badges, continuous escorting, and check-out
reconciliation, social engineers and unvetted contractors bypass perimeter controls directly.

This checklist specifies verifiable visitor and contractor management controls aligned with
NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `PE-8`) and NIST CSF 2.0 (`PR.AA-06`).

## 2. Scope

**In scope**

- Pre-registration and named host approval before arrival (`PHY-VISITOR-001`)
- Government-issued photo ID verification and visitor check-in (`PHY-VISITOR-002`)
- Visually distinct, time-bounded, non-privileged visitor badges (`PHY-VISITOR-003`)
- Mandatory continuous escorting inside restricted areas (`PHY-VISITOR-004`)
- Contractor/maintenance vendor pre-clearance and background checks (`PHY-VISITOR-005`)
- Check-out reconciliation, badge return, and electronic visitor logs (`PHY-VISITOR-006`)

**Out of scope**

- Permanent employee badge issuance and PACS architecture — see
  [Access Control Systems](access-control-systems.md) (`PHY-ACS`)
- Retention and SIEM correlation of access logs — see
  [Physical Access Logging](physical-access-logging.md) (`PHY-ACCESSLOG`)

## 3. Applicability

- Controls `PHY-VISITOR-001` through `PHY-VISITOR-006` apply to all staffed offices, server
  rooms, and data centers permitting entry by guests, auditors, couriers, or external contractors.

## 4. Prerequisites

- **Access required:** Visitor management system (VMS) configuration, reception SOPs, sample
  visitor logs (redacted), contractor NDA/approval records, and badge stock samples.
- **Permissions:** Written approval from physical security and privacy leads before inspecting
  visitor identity logs containing personal data.
- **Preparation:** Identify high-security zones requiring advance ticket approval vs standard
  lobby reception visits and review applicable privacy retention limits for visitor ID data.
- **Authorisation:** Passive observation at reception and log review require written owner approval.

### Verification safety

- Do not photograph visitor IDs or store unredacted personal contact data inside audit working
  papers; verify presence and completeness using anonymized samples.

## 5. Security Checklist

### PHY-VISITOR-001 Pre-Registration & Named Host Approval

- **Requirement:** External visitors — especially those requesting entry to data centers, server
  rooms, or sensitive operational zones — must be **pre-registered** with a named internal host,
  business justification, expected arrival/departure window, and authorized zones prior to arrival.
  Unannounced walk-ins must be held outside secured doors until the named host verifies identity
  and approves entry in person or via documented authorization.
- **Security Objective:** Stop opportunistic social-engineering pretexts ("here to inspect the
  servers") from gaining lobby entry without prior accountability.
- **Risk:** Allowing ad-hoc unverified walk-ins enables pretexting attacks where adversaries pose
  as telecom techs, auditors, or couriers to enter restricted floors.
- **Applicability:** All controlled corporate facilities and data centers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the visitor-entry SOP verifying advance approval rules for restricted IT zones and
     walk-in verification steps for standard reception lobbies.
  2. Sample recent visitor logs confirming every restricted-zone visit maps to a pre-approved
     ticket/request naming a valid internal host and stated purpose.
- **Expected Result:** Every restricted-area visitor is pre-authorized by a named host with
  documented business purpose and time window prior to badge issuance.
- **Evidence:** Visitor policy excerpt and sampled pre-approval ticket reconciliation.
- **Remediation:** Deploy digital visitor pre-registration integrated with ticketing/calendars,
  require advance manager sign-off for server/data-hall entry, and enforce hold-at-lobby rules.
- **References:** NIST SP 800-53 Rev. 5 (`PE-2`, `PE-8`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-VISITOR-002 Identity Verification & Electronic Check-In

- **Requirement:** Upon arrival, every visitor and external contractor must present valid
  **government-issued photo identification** verified visually (or via privacy-compliant scanner
  without retaining unnecessary raw ID images unless legally mandated) by reception/security staff,
  sign applicable NDA/safety/recording notices, and be logged electronically with full name,
  organization, host, arrival timestamp, and badge number (`PE-8`).
- **Security Objective:** Ensure individuals entering the facility match their pre-authorized
  identity and establish reliable accountability prior to granting entry.
- **Risk:** Paper sign-in clipboards expose prior visitors' names/companies to every caller, omit
  legible timestamps, and accept fabricated names without ID checks.
- **Applicability:** All controlled offices, data centers, and restricted IT facilities.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Observe check-in procedures verifying photo ID checks occur before badges print, NDAs/site
     rules are acknowledged, and prior visitors' personal data is hidden from waiting guests.
  2. Sample electronic visitor-log entries confirming required `PE-8` fields are complete and
     stored under privacy-compliant retention limits.
- **Expected Result:** Visitors undergo photo-ID verification at electronic check-in with
  confidentiality protection for other guests' entries and complete `PE-8` metadata.
- **Evidence:** Observation notes, sample anonymized log export, and NDA prompt screen capture.
- **Remediation:** Replace open paper clipboards with an electronic visitor management system,
  train reception staff on ID checks, and configure automatic privacy-compliant PII purging.
- **References:** NIST SP 800-53 Rev. 5 (`PE-8`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-VISITOR-003 Visually Distinct, Time-Bounded & Non-Privileged Visitor Badges

- **Requirement:** Visitors must be issued **visually distinct, brightly colored or clearly labeled
  `VISITOR` / `ESCORT REQUIRED` badges** displaying the visitor name, host, photo (for multi-day
  or restricted sites), and expiration date — using **automatically expiring** paper/electronic
  badges (never reusable blank permanent passes) configured with zero unescorted access to server
  rooms, data halls, or restricted floors.
- **Security Objective:** Make unescorted visitors immediately identifiable to staff and prevent
  unreturned or reused visitor passes from granting persistent access.
- **Risk:** Generic white badges indistinguishable from employee cards let trespassers blend in,
  and un-expiring electronic guest passes retain silent facility access indefinitely.
- **Applicability:** All controlled enterprise facilities and data centers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect blank and issued visitor badge samples confirming unmistakable visual distinction from
     employee badges, visible expiry/date markings, and `ESCORT REQUIRED` labeling.
  2. Verify electronic temporary/visitor credentials inside PACS auto-expire automatically at end
     of scheduled visit (max end of business day unless approved multi-day contractor pass).
- **Expected Result:** Visitor badges are visually unmistakable, clearly dated/expiring, worn
  visibly above the waist, and carry zero unescorted restricted-area privileges.
- **Evidence:** Redacted badge-design comparison notes and PACS temp-badge expiry rule export.
- **Remediation:** Adopt color-coded/time-expiring adhesive or printed photo visitor badges and
  configure strict PACS expiration timestamps (`<= 24h` default for single-day visits).
- **References:** NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `PE-8`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-VISITOR-004 Continuous Escort Enforcement in Restricted Areas

- **Requirement:** All visitors, couriers, and non-cleared contractors inside controlled zones —
  and **100% of external personnel** inside data halls, server rooms, telecom closets, and media
  vaults — must remain under **continuous line-of-sight escort** by an authorized employee host
  (`PR.AA-06`), with explicit staff guidance to politely challenge or report unescorted individuals
  wearing visitor badges or lacking visible credentials.
- **Security Objective:** Prevent unauthorized tampering, photography, cable tracing, or data
  removal by guests who hold valid lobby entry but lack independent clearance.
- **Risk:** Dropping off an unescorted contractor inside a server room ("just call me when you're
  done") grants unrestricted opportunity for malicious taps, drives swapped, or photos taken.
- **Applicability:** All controlled corporate spaces and restricted IT infrastructure rooms.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm posted escort policies and staff training explicitly define line-of-sight escort
     duties, maximum visitor-to-escort ratios, and challenge/escalation procedures.
  2. Sample restricted-area CCTV/entry logs verifying visitor badge check-ins pair closely in time
     with the assigned employee escort's badge event.
- **Expected Result:** Escort obligations are clear, actively trained, and evidenced by paired
  host-and-visitor access records inside restricted rooms.
- **Evidence:** Escort policy excerpt, awareness training module, and sample paired log check.
- **Remediation:** Train hosts on continuous line-of-sight escort duties, set maximum escort ratios
  for data halls, and review random paired badge events monthly.
- **References:** NIST SP 800-53 Rev. 5 (`PE-3`, `PE-8`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`PR.AA-06`) —
  <https://www.nist.gov/cyberframework>

### PHY-VISITOR-005 Recurring Contractor, Vendor & Maintenance Pre-Clearance

- **Requirement:** Recurring third-party personnel requiring unescorted or frequent access (e.g.,
  facilities engineers, HVAC/generator vendors, armed guards, cleaning crews) must undergo
  documented **background screening** (where permitted by law), NDA execution, formal sponsorship
  by an internal business owner, tightly scoped door/schedule permissions (time-of-day restricted
  to maintenance windows), and **quarterly access recertification** alongside immediate revocation
  when contracts end or vendor staff rotate off the account.
- **Security Objective:** Prevent unvetted, former, or over-privileged vendor personnel from
  retaining persistent unmonitored facility entry.
- **Risk:** Contractor companies frequently rotate technicians without notifying customers, leaving
  departed third-party workers holding active keys and badges to critical sites.
- **Applicability:** All recurring onsite vendors, facility contractors, and managed service staff.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Sample recurring vendor badges/access profiles confirming named internal sponsor, active
     contract dates, scoped time-of-day/zone permissions, and screening attestation on file.
  2. Verify quarterly recertification records specifically confirm each active contractor still
     works on the engagement and revoke expired/inactive (`> 60–90d`) vendor passes.
- **Expected Result:** Recurring vendor personnel hold sponsored, screened, time-scoped badges
  subject to quarterly recertification and contract-end revocation.
- **Evidence:** Vendor access roster sample, contract screening clause, and quarterly review log.
- **Remediation:** Bind vendor badge expiry strictly to contract dates (`<= 6–12 months` max),
  enforce SLA requiring vendors to notify HR/security immediately on staff turnover, and review
  vendor rosters quarterly.
- **References:** NIST SP 800-53 Rev. 5 (`PE-2`, `PE-3`, `PS-7` context) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### PHY-VISITOR-006 Check-Out Reconciliation, Badge Return & Lost-Pass Handling

- **Requirement:** Visitors must check out upon departure recording departure timestamps (`PE-8`)
  and returning any reusable electronic/temporary badges. Reception/security must reconcile open
  un-checked-out visitors **daily at close of business** — verifying no unauthorized person remains
  onsite, disabling any unreturned electronic pass immediately in PACS, and updating accurate
  muster rosters for emergency evacuation safety.
- **Security Objective:** Maintain accurate knowledge of external personnel currently inside
  buildings and neutralize unreturned temporary badges before reuse.
- **Risk:** Missing check-out tracking hides lingering trespassers overnight, prevents accurate
  fire-evacuation headcounts, and leaves unreturned badges active for future unauthorized entry.
- **Applicability:** All staffed corporate receptions and data-center visitor checkpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect daily end-of-day visitor reconciliation logs confirming open badges are reviewed,
     contacted with hosts, and deactivated if unreturned.
  2. Verify electronic visitor-management records accurately export current onsite visitor counts
     for emergency mustering drills.
- **Expected Result:** Visitors check out with recorded departure times, end-of-day reconciliation
  catches missing returns, and unreturned electronic badges disable immediately.
- **Evidence:** Sample daily reconciliation report and PACS deactivation ticket for lost pass.
- **Remediation:** Configure automated end-of-day alerts in the visitor system listing overdue
  check-outs, enforce immediate PACS kill on unreturned passes, and charge/replace missing tokens.
- **References:** NIST SP 800-53 Rev. 5 (`PE-8`, `PE-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| PHY-VISITOR-001 | Pre-Registration & Named Host Approval | Required | `NOT-TESTED` | | | | |
| PHY-VISITOR-002 | Identity Verification & Electronic Check-In | Required | `NOT-TESTED` | | | | |
| PHY-VISITOR-003 | Visually Distinct, Time-Bounded & Non-Privileged Visitor Badges | Required | `NOT-TESTED` | | | | |
| PHY-VISITOR-004 | Continuous Escort Enforcement in Restricted Areas | Required | `NOT-TESTED` | | | | |
| PHY-VISITOR-005 | Recurring Contractor, Vendor & Maintenance Pre-Clearance | Required | `NOT-TESTED` | | | | |
| PHY-VISITOR-006 | Check-Out Reconciliation, Badge Return & Lost-Pass Handling | Required | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 6 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the reception desks, data-center
check-in points, contractor workflows, and visitor logs actually in scope.

## 7. References

- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
