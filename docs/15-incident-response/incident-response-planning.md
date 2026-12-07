# Incident Response Planning Checklist

## Metadata

- **Checklist ID:** IR-PLANNING
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise IT, cloud infrastructure, SaaS applications, hybrid networks, and operational security teams
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident response planning establishes the governance, authority, staffing, playbooks, external retainers, and responder
infrastructure required to manage cybersecurity incidents as part of enterprise risk management. Aligned with NIST SP 800-61
Rev. 3 (April 2025) as a NIST CSF 2.0 Community Profile, planning integrates Govern (`GV`) and Respond (`RS`) outcomes rather than
relying on ad-hoc crisis coordination.

Without pre-established incident response plans, exercised playbooks, and dedicated responder tooling, organizations suffer delayed
decisions, conflicting command lines, and uncoordinated containment during active compromises. This checklist verifies that
governance charters, staffing models, scenario runbooks, exercises, third-party support agreements, and hardened response
environments are operational before an incident occurs.

## 2. Scope

**In scope**

- Incident Response Policy, Charter, and Executive Authority (`IR-PLANNING-001`)
- Incident Response Plan Scope, Roles, and On-Call Staffing (`IR-PLANNING-002`)
- Scenario-Based Incident Playbooks and Runbook Maintenance (`IR-PLANNING-003`)
- Incident Response Tabletop Exercises and Simulation Drills (`IR-PLANNING-004`)
- External Retainer, Third-Party Support, and Supply Chain Coordination (`IR-PLANNING-005`)
- Responder Tooling Readiness and Isolated Jump-Host Infrastructure (`IR-PLANNING-006`)

**Out of scope**

- Detection telemetry pipelines and alert engineering covered in [Incident Detection](incident-detection.md) and
  [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md).
- Communication escalations, regulatory notifications, and post-incident reviews covered in
  [Incident Communication](incident-communication.md) and [Post-Incident Review](post-incident-review.md).
- Enterprise business continuity and backup infrastructure management covered in
  [14 · Backup, Recovery & Disaster Recovery](../14-backup-disaster-recovery/index.md).

## 3. Applicability

Controls in this checklist apply across all organizational business units, production environments, and security operations teams:

- `IR-PLANNING-001`, `IR-PLANNING-002`, and `IR-PLANNING-003` apply universally to every organization operating production systems.
- `IR-PLANNING-004` and `IR-PLANNING-005` are recommended for all organizations and essential where regulatory, SLA, or multi-vendor
  dependencies exist.
- `IR-PLANNING-006` applies to organizations operating internal CSIRT/SOC teams or managing high-sensitivity or internet-exposed
  infrastructure where attacker presence on corporate endpoints is a realistic threat.

## 4. Prerequisites

- **Access required:** Read-only access to governance document repositories, incident response plan (IRP) wikis, on-call rotation
  schedules, playbook libraries, exercise after-action reports, vendor retainer contracts, and responder jump-host configurations.
- **Permissions:** Security Governance/GRC reviewer and SOC/CSIRT read-only administrative privileges.
- **Preparation:** Obtain the current asset inventory, organizational chart for incident command, and the list of tabletop exercises
  and third-party retainers active over the preceding 12 months.
- **Authorisation:** Verification must be performed by, or with written authorization of, the CISO or Incident Response Program Owner,
  and must remain strictly within the agreed assessment scope.

### Verification safety

- Document reviews, schedule inspections, contract checks, and read-only configuration queries on jump hosts are passive and safe to
  conduct during standard business hours.
- Do not trigger live paging escalations or invoke production break-glass workflows without prior written maintenance-window approval.
  Inspect rotation rules, dry-run test logs, and IAM role definitions instead.

## 5. Security Checklist

### IR-PLANNING-001 Incident Response Policy, Charter, and Executive Authority

- **Requirement:** Organizations MUST maintain a formally approved incident response policy and CSIRT charter that establishes
  mission scope, legal and executive mandate, and explicit authority to isolate systems, revoke credentials, and suspend services
  during active incidents. The policy MUST align with NIST CSF 2.0 governance outcomes and undergo review at least annually.
- **Security Objective:** Empower incident responders with unambiguous decision-making authority so critical containment actions are
  not stalled by organizational hierarchy disputes.
- **Risk:** Without executive-backed authority, responders hesitate to isolate revenue-generating or shared systems, allowing
  adversaries additional dwell time for lateral movement and data exfiltration.
- **Applicability:** All enterprise environments, subsidiaries, and operational security teams.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the incident response policy and CSIRT charter from the official governance repository.
  2. Verify executive sponsorship sign-off (CISO, CIO, or Risk Committee) and confirm the last review date is within 12 months.
  3. Confirm the charter explicitly grants emergency authority to disconnect hosts, block network traffic, and disable accounts.
  4. Verify alignment with NIST SP 800-61 Rev. 3 CSF 2.0 Govern (`GV.OC`, `GV.RM`, `GV.RR`) and Respond (`RS.MA`) responsibilities.
- **Expected Result:** An approved, current policy and charter exist, explicitly authorize emergency containment actions, and were
  reviewed within the past 12 months.
- **Evidence:** Signed incident response policy and charter document, governance approval minutes, and revision history log.
- **Remediation:** Draft or update the incident response policy and charter with explicit containment authority thresholds, obtain
  executive sign-off, and schedule annual governance review reminders.
- **References:** NIST SP 800-61 Rev. 3, Section 2 and CSF 2.0 Profile (`GV.OC`, `GV.PO`, `RS.MA`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-1, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 — <https://www.nist.gov/cyberframework>

### IR-PLANNING-002 Incident Response Plan Scope, Roles, and On-Call Staffing

- **Requirement:** Organizations MUST document a current Incident Response Plan (IRP) defining covered environments, RACI role
  assignments (Incident Commander, Technical Lead, Communications Lead, Legal Liaison, Scribe), and 24/7 on-call coverage with
  designated primary and backup responders.
- **Security Objective:** Guarantee continuous response availability and clear role accountability across all hours and operating
  environments.
- **Risk:** Undefined responsibilities or single-point-of-failure staffing leads to unstaffed alerts, duplicated effort, and missed
  escalation windows outside business hours.
- **Applicability:** All production infrastructure, cloud accounts, and corporate networks.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the Incident Response Plan to confirm all in-scope environments (on-premises, cloud, SaaS, remote endpoints) are listed.
  2. Verify defined role descriptions and RACI matrices covering Incident Commander, technical, legal, privacy, and PR functions.
  3. Inspect the on-call scheduling platform to confirm active primary and secondary responder rotations covering 24/7 operations.
  4. Confirm backup coverage exists for key leadership roles when primaries are unavailable or fatigued during multi-day events.
- **Expected Result:** The IRP covers all production environments, assigns unambiguous roles, and maps to an active, gap-free 24/7
  primary and backup on-call rotation.
- **Evidence:** Current IRP document, RACI matrix, and exported 90-day on-call rotation calendar showing primary and backup coverage.
- **Remediation:** Update the IRP scope inventory to include missing platforms, formalize RACI assignments, and configure secondary
  fallback rotations in the paging platform before the next review cycle.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.RR-02`, `RS.MA-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 17 — <https://www.cisecurity.org/controls>

### IR-PLANNING-003 Scenario-Based Incident Playbooks and Runbook Maintenance

- **Requirement:** Incident response teams MUST maintain actionable, scenario-specific playbooks for high-probability and
  high-impact threats (including ransomware, credential compromise, cloud account takeover, data exfiltration, and web/API
  exploitation). Playbooks MUST specify detection indicators, triage queries, containment options, and escalation criteria, and MUST be
  updated after major architecture changes or incidents.
- **Security Objective:** Provide repeatable, low-error operational guidance so responders execute consistent investigations under
  time pressure.
- **Risk:** Generic high-level plans force responders to improvise technical queries and containment commands during crises,
  increasing error rates and prolonging exposure.
- **Applicability:** All security operations teams and platform engineering responders.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inventory the playbook repository and map coverage against the organization's top threat scenarios.
  2. Sample at least three playbooks (for example, ransomware, identity compromise, and cloud privilege abuse) for technical depth.
  3. Confirm each sampled playbook specifies concrete telemetry queries, containment decision gates, owner roles, and review dates.
  4. Verify version-control commit logs show playbooks were updated within the past 12 months or after significant system changes.
- **Expected Result:** Scenario playbooks exist for all major threat categories, contain executable investigation and containment
  steps, and reflect current architecture and tooling.
- **Evidence:** Playbook directory listing, sampled playbook excerpts, and Git or wiki revision logs from the past 12 months.
- **Remediation:** Author missing scenario playbooks prioritizing top organizational risks, link concrete SIEM/EDR queries, and
  enforce quarterly or post-change review ownership.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MA-01`, `RS.MA-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PLANNING-004 Incident Response Tabletop Exercises and Simulation Drills

- **Requirement:** Organizations MUST conduct structured incident response exercises (tabletop scenarios, functional drills, or
  purple-team simulations) at least annually, involving technical responders, management, legal, and communications stakeholders.
  Exercise findings MUST be documented with tracked corrective actions.
- **Security Objective:** Validate plan usability, cross-functional coordination, and decision-making under realistic crisis
  conditions before an actual breach occurs.
- **Risk:** Unexercised plans conceal stale contact details, misunderstood legal triggers, and broken technical workflows until an
  adversary exploits those gaps in production.
- **Applicability:** All organizations operating an incident response capability.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect exercise records and calendars to confirm at least one multi-stakeholder exercise occurred within the preceding 12 months.
  2. Review attendance rosters to verify participation from technical IR, IT/cloud operations, executive leadership, legal, and PR.
  3. Examine the exercise after-action report (AAR) for documented gaps, timing measurements, and remediation tickets.
  4. Confirm corrective action items from the last exercise are tracked in the engineering or security backlog with target dates.
- **Expected Result:** At least one realistic exercise was completed in the last 12 months with cross-functional participation and
  tracked remediation items in the backlog.
- **Evidence:** Exercise scenario brief, attendance list, after-action report, and linked remediation ticket identifiers.
- **Remediation:** Schedule a facilitated tabletop exercise using a current threat scenario, invite technical and non-technical
  decision-makers, and log all identified gaps into tracked tickets.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`ID.IM-02`, `RS.MA-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 17 — <https://www.cisecurity.org/controls>

### IR-PLANNING-005 External Retainer, Third-Party Support, and Supply Chain Coordination

- **Requirement:** Organizations relying on external DFIR retainers, managed security service providers (MSSPs), cloud vendors, or
  critical SaaS suppliers MUST pre-establish contractual SLAs, onboarding authorization, communication protocols, and technical
  access prerequisites prior to an incident.
- **Security Objective:** Eliminate procurement, legal, and access-provisioning delays when specialist surge capacity or third-party
  supplier coordination is required during a severe incident.
- **Risk:** Negotiating DFIR retainers or discovering missing cloud support entitlements mid-incident wastes critical hours while
  attackers consolidate access or exfiltrate data.
- **Applicability:** Organizations utilizing external DFIR firms, MSSPs, cyber insurance panels, or critical third-party suppliers.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect active DFIR/MSSP retainer contracts and cyber insurance panel approvals for guaranteed response SLAs and scope coverage.
  2. Verify pre-authorized technical onboarding steps (such as pre-staged read-only IAM roles or VPN runbooks) for external responders.
  3. Check supplier security contact directories for critical cloud, identity, and SaaS providers.
  4. Confirm third-party coordination workflows align with NIST CSF 2.0 supply chain (`GV.SC`) and response (`RS.CO`) guidance.
- **Expected Result:** Active retainer agreements specify response SLAs, pre-staged access procedures are documented, and critical
  vendor emergency contacts are verified.
- **Evidence:** Executed retainer SOW summary, pre-staged access runbook, and verified vendor emergency contact matrix.
- **Remediation:** Establish or renew a DFIR retainer with defined activation SLAs, pre-approve legal NDA/MSA terms, and document
  emergency support escalation paths for Tier-1 suppliers.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`GV.SC-08`, `RS.CO-03`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, IR-9 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-PLANNING-006 Responder Tooling Readiness and Isolated Jump-Host Infrastructure

- **Requirement:** Incident responders MUST have access to pre-validated investigative tooling, break-glass administrative
  credentials stored in a segregated vault, and dedicated, hardened jump hosts isolated from standard corporate Active Directory or
  endpoint management planes.
- **Security Objective:** Ensure responders can investigate and execute containment even when primary corporate identity providers
  or administrative workstations are compromised.
- **Risk:** If response tooling depends on the compromised corporate identity plane or unsegregated laptops, adversaries can observe
  responder activity, revoke responder access, or tamper with investigative tools.
- **Applicability:** Internal CSIRT/SOC teams and organizations managing critical or internet-exposed production infrastructure.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect responder jump-host architecture to verify network isolation and independent authentication from primary corporate IdP.
  2. Verify break-glass credentials for cloud root, IdP super-admin, and firewall management are vaulted with hardware MFA protection.
  3. Validate responder CLI and forensic tool integrity on a dedicated response host:

     ```bash
     ls -la /opt/ir-tools/bin/
     sha256sum -c /opt/ir-tools/checksums.sha256
     ```

  4. Confirm break-glass access tests are logged and verified within the last 6 months without disrupting production workloads.
- **Expected Result:** Isolated responder jump hosts authenticate independently of corporate IdP, break-glass credentials are
  hardware-MFA protected, and responder tool checksums pass verification.
- **Evidence:** Architecture diagram of isolated IR infrastructure, break-glass vault audit log, and tool checksum verification output.
- **Remediation:** Provision dedicated out-of-band jump hosts with independent MFA, separate break-glass accounts from routine admin
  planes, and maintain signed, hash-verified responder toolkits.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`PR.AA`, `RS.MA-01`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, AC-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-PLANNING-001 | Incident Response Policy, Charter, and Executive Authority | Required | `NOT-TESTED` | | | | |
| IR-PLANNING-002 | Incident Response Plan Scope, Roles, and On-Call Staffing | Required | `NOT-TESTED` | | | | |
| IR-PLANNING-003 | Scenario-Based Incident Playbooks and Runbook Maintenance | Required | `NOT-TESTED` | | | | |
| IR-PLANNING-004 | Incident Response Tabletop Exercises and Simulation Drills | Recommended | `NOT-TESTED` | | | | |
| IR-PLANNING-005 | External Retainer, Third-Party Support, and Supply Chain Coordination | Recommended | `NOT-TESTED` | | | | |
| IR-PLANNING-006 | Responder Tooling Readiness and Isolated Jump-Host Infrastructure | Advanced | `NOT-TESTED` | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 3 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST Cybersecurity Framework (2.0) — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
