# Asset Inventory and Classification Checklist

## Metadata

- **Checklist ID:** GRC-ASSET
- **Domain:** 01 · Governance, Risk & Compliance
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-25
- **Last Reviewed:** 2026-12-25
- **Review Frequency:** Semiannual
- **Applicable Environments:** Enterprise hardware, software, cloud resources, SaaS apps, APIs,
  data stores, AI systems, identities, and network inventories (CMDB / asset catalogs)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

You cannot protect, patch, monitor, or back up assets you do not know exist. Shadow cloud
accounts, forgotten internet-facing hosts, unowned SaaS apps, and unclassified databases derail
vulnerability triage, incident containment, and regulatory audits.

This checklist specifies verifiable asset-inventory and classification governance aligned with
**NIST CSF 2.0** (`ID.AM-01`, `ID.AM-02`, `ID.AM-08`), **NIST SP 800-53 Rev. 5** (`CM-8`, `PM-5`,
`RA-2`), and **CIS Controls v8.1** alignment (Controls 1 & 2 — identifiers/names only). Detailed
data-labeling/DLP controls sit in [11 · Data Protection & Privacy](../11-data-privacy-security/index.md).

## 2. Scope

**In scope**

- Authoritative hardware, endpoint, and network asset inventory (`GRC-ASSET-001`)
- Software, SaaS, cloud, API, and AI service inventory (`GRC-ASSET-002`)
- Mandatory asset ownership and business criticality tiering (`GRC-ASSET-003`)
- Automated discovery and unauthorized/shadow-asset reconciliation (`GRC-ASSET-004`)
- System/data sensitivity classification aligned to control baselines (`GRC-ASSET-005`)
- Asset lifecycle governance from onboarding to decommissioning (`GRC-ASSET-006`)

**Out of scope**

- Technical DLP tagging and masking enforcement — see
  [11 · Data Protection & Privacy](../11-data-privacy-security/index.md) (`DPB-CLASS`)
- Physical rack serial verification and disposal — see
  [19 · Physical Security](../19-physical-security/index.md) (`PHY-HARDWARE`, `PHY-DISPOSAL`)

## 3. Applicability

- Controls `GRC-ASSET-001` through `GRC-ASSET-006` apply to every production, staging, corporate,
  cloud, SaaS, and third-party hosted asset inside organizational scope.

## 4. Prerequisites

- **Access required:** CMDB/asset catalog exports, cloud org resource inventories, MDM/EDR fleet
  counts, SSO/CASB SaaS catalogs, and asset classification standards.
- **Permissions:** Read-only auditor access to asset registries and discovery-tool dashboards.
- **Preparation:** Identify authoritative sources of truth per asset type (e.g., MDM for laptops,
  cloud API for VPCs/instances, SSO for SaaS apps, DNS/ASM for external surface).
- **Authorisation:** Passive inventory reconciliation requires owner approval; never run noisy
  unapproved network scans to discover assets.

### Verification safety

- Read-only CMDB and cloud API reconciliation is safe and non-disruptive on live environments.

## 5. Security Checklist

### GRC-ASSET-001 Authoritative Hardware & Infrastructure Asset Inventory

- **Requirement:** Organizations must maintain a centralized, continuously updated inventory of
  all **physical and virtual hardware/infrastructure assets** (`NIST CSF 2.0 ID.AM-01`, `CM-8`) —
  servers, endpoints, mobile devices, network gear, OT/IoT devices, and cloud compute instances —
  recording unique ID, hostname/serial, IP/MAC or cloud ARN, OS/version, environment (`prod`/`dev`),
  location/region, and owner.
- **Security Objective:** Maintain accurate visibility across every managed computing asset so
  patching, EDR coverage, and incident scoping have no blind spots.
- **Risk:** Untracked devices escape vulnerability scanning, EDR agents, and log collection,
  providing attackers unmonitored entry points inside enterprise networks.
- **Applicability:** All corporate, on-premises, branch, cloud, and remote computing assets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Compare CMDB/asset counts against independent telemetry (AD/Entra joined hosts, MDM, EDR,
     DHCP/NAC, cloud org APIs) identifying gaps or stale entries.
  2. Sample records verifying unique ID, owner, OS version, environment, and location fields are
     populated accurately.
- **Expected Result:** Hardware/infrastructure inventory reconciles cleanly with fleet telemetry
  (e.g., `< 2%` unexplained variance) and tracks required metadata consistently.
- **Evidence:** Cross-source inventory reconciliation report and sample CMDB records.
- **Remediation:** Connect automated discovery feeds (MDM, cloud APIs, EDR, NAC) directly into the
  CMDB, purge retired records systematically, and investigate untracked hosts immediately.
- **References:** NIST CSF 2.0 (`ID.AM-01`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`CM-8`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1 (alignment — Control 1) — <https://www.cisecurity.org/controls>

### GRC-ASSET-002 Software, Cloud Service, SaaS, API & AI Inventory

- **Requirement:** Organizations must maintain an inventory of **authorized software, operating
  systems, libraries/SBOMs, web applications, APIs, cloud services, SaaS tenants, and AI systems**
  (`NIST CSF 2.0 ID.AM-02`, `PM-5`), recording version, vendor/publisher, business owner, licensing
  status, end-of-support date, authentication model, and external internet exposure.
- **Security Objective:** Track software/service lifecycles accurately to eliminate unsupported
  software, shadow SaaS, and forgotten public APIs or AI integrations.
- **Risk:** Uninventoried SaaS apps, legacy frameworks, or retired API endpoints linger unpatched
  and unmonitored while holding sensitive corporate data.
- **Applicability:** All enterprise software, internal/external apps, APIs, SaaS, and AI tools.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Reconcile the authorized software/SaaS catalog against endpoint installed-app telemetry, SSO
     app lists, API gateway routes, expense/procurement feeds, and AI egress logs.
  2. Verify end-of-life (EOL) software flags feed remediation/replacement tracking.
- **Expected Result:** Active software, SaaS, API, and AI services are cataloged with versions,
  owners, exposure, and support-lifecycle visibility.
- **Evidence:** Authorized software/SaaS/API catalog export and EOL/shadow-app variance report.
- **Remediation:** Integrate SSO/CASB, endpoint software telemetry, and CI SBOM catalogs into the
  central registry; block or onboard unapproved shadow SaaS and retire EOL packages.
- **References:** NIST CSF 2.0 (`ID.AM-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`CM-8`, `PM-5`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Controls v8.1 (alignment — Control 2) — <https://www.cisecurity.org/controls>

### GRC-ASSET-003 Mandatory Asset Ownership & Business Criticality Tiering

- **Requirement:** Every inventoried asset and business application must assign **both a named
  business owner** (accountable for data sensitivity, access approvals, and risk acceptance) **and
  a technical/operational owner** (accountable for patching, backups, and alerts), alongside a
  **business criticality tier** (e.g., Tier 0–3 / Critical-High-Med-Low) aligned with BIA/DR RTOs.
- **Security Objective:** Eliminate "orphan" systems nobody takes responsibility for patching,
  certifying access on, or responding to during incidents.
- **Risk:** During active zero-day patching or breaches, unowned systems stall containment for
  hours or days while teams debate who owns the host and whether it can be rebooted.
- **Applicability:** All production, corporate, and shared non-production assets.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query the asset registry calculating percentage of active assets with valid (non-departed,
     named-team or individual) business owner, technical owner, and criticality tier.
  2. Verify HR offboarding triggers reassignment alerts when a listed asset owner departs.
- **Expected Result:** Nearly 100% of active assets assign current business and technical owners
  plus clear criticality tiers reconciled against active HR records.
- **Evidence:** Owner-completeness metric report and HR-departure reassignment workflow check.
- **Remediation:** Use team/role-backed ownership groups paired with named accountable leads, block
  new cloud/app provisioning missing owner tags, and run quarterly orphan-asset sweeps.
- **References:** NIST CSF 2.0 (`ID.AM-08`, `GV.RR-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`CM-8`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-ASSET-004 Automated Discovery & Unauthorized Asset Reconciliation

- **Requirement:** Organizations must run continuous or scheduled **automated discovery** across
  corporate networks, cloud accounts, and external internet-facing attack surfaces (DNS, certificates,
  cloud IPs, MDM/NAC, CASB) comparing discovered entities against the approved inventory, flagging
  **unmanaged, rogue, or shadow assets** into security/IT triage queues inside defined SLAs.
- **Security Objective:** Detect newly spun-up shadow servers, unauthorized Wi-Fi/USB devices, or
  forgotten external domains before attackers find them first.
- **Risk:** Relying solely on manual spreadsheet updates guarantees rapid inventory decay within
  weeks in dynamic cloud and remote-work environments.
- **Applicability:** All enterprise networks, cloud estates, and internet-facing footprints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review discovery automation schedules across internal LANs, cloud organizations, and external
     attack-surface monitoring (ASM) tooling.
  2. Sample recent "unmatched/rogue asset" alerts confirming timely triage resulting in either
     authorized onboarding (EDR/logging/patching) or decommissioning/blocking.
- **Expected Result:** Automated discovery runs continuously/regularly and reconciles exceptions
  promptly into tracked onboarding or removal tickets.
- **Evidence:** Discovery coverage report and sample resolved shadow-asset triage tickets.
- **Remediation:** Deploy passive/agentless network, cloud-API, and external ASM discovery feeds
  and integrate unmatched findings directly into IT/SOC ticketing queues.
- **References:** NIST CSF 2.0 (`ID.AM-01`, `ID.AM-02`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`CM-8(3)` context) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### GRC-ASSET-005 Asset & System Security Categorization / Classification Standard

- **Requirement:** Organizations must operate a formal **classification standard** categorizing
  information systems and data assets by confidentiality, integrity, and availability impact (e.g.,
  Public, Internal, Confidential, Restricted/Regulated per `RA-2` / `FIPS 199` concepts), explicitly
  mapping **each classification tier to baseline control expectations** (encryption, MFA, logging,
  backup, disposal, and external-AI rules) across repository domains.
- **Security Objective:** Focus strongest protective controls on genuinely sensitive assets while
  avoiding unnecessary friction on truly public data.
- **Risk:** Without linked control baselines, labels become decorative tags while regulated data
  sits unprotected alongside low-risk test files.
- **Applicability:** All enterprise information systems, applications, and data stores.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the classification standard confirming clear tier definitions, concrete examples, and
     an explicit **tier-to-control matrix** mapping encryption, access, logging, and disposal rules.
  2. Sample critical systems verifying assigned classifications match actual data processed (e.g.,
     customer PII/payment databases are never labeled `Internal`/`Public`).
- **Expected Result:** Approved classification tiers bind directly to enforceable technical
  control baselines and accurately reflect sampled production systems.
- **Evidence:** Classification standard matrix and sampled system categorization sign-offs.
- **Remediation:** Publish concise classification tiers linked directly to control checklists,
  classify untagged production systems, and review labels upon major schema/feature changes.
- **References:** NIST SP 800-53 Rev. 5 (`RA-2`) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST CSF 2.0 (`ID.AM-05`, `ID.AM-08`) —
  <https://www.nist.gov/cyberframework>

### GRC-ASSET-006 End-to-End Asset Lifecycle Governance (Onboarding to Retirement)

- **Requirement:** Asset management must govern every lifecycle phase (`NIST CSF 2.0 ID.AM-08`):
  standardized **provisioning/baseline onboarding** (tagging, EDR, monitoring, patching prior to
  production), **change/ownership transfer updates**, and formal **decommissioning** (revoking DNS,
  certificates, IAM, backups/RAG indexes, EDR licenses, and updating CMDB status to `Retired` after
  verified sanitization/disposal per `PHY-DISPOSAL` / `DPB-DISPOSAL`).
- **Security Objective:** Prevent half-built unprotected systems entering production and eliminate
  "zombie" retired resources lingering with dangling DNS or stale credentials.
- **Risk:** Skipping retirement checklists leaves orphaned cloud buckets, dangling CNAMEs
  (`EDM-HIJACK-003`), or unsanitized drives exposed long after teams assume systems are gone.
- **Applicability:** All enterprise hardware, cloud workloads, apps, APIs, and SaaS services.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect onboarding and decommissioning checklists confirming mandatory security gates
     (classification, owner, baseline hardening, monitoring; DNS/IAM/sanitization at retirement).
  2. Sample 3–5 recently provisioned and retired assets verifying checklist completion end-to-end.
- **Expected Result:** Provisioned assets meet baseline gates before launch and retired assets
  complete full security teardown and CMDB retirement cleanly.
- **Evidence:** Sample completed onboarding and decommissioning checklists with ticket references.
- **Remediation:** Integrate automated onboarding tags/checks and decommissioning teardown tickets
  linking IT, DNS, IAM, SOC, and asset-disposal teams.
- **References:** NIST CSF 2.0 (`ID.AM-08`) — <https://www.nist.gov/cyberframework>;
  NIST SP 800-53 Rev. 5 (`CM-8`, `MP-6`) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| GRC-ASSET-001 | Authoritative Hardware & Infrastructure Asset Inventory | Required | `NOT-TESTED` | | | | |
| GRC-ASSET-002 | Software, Cloud Service, SaaS, API & AI Inventory | Required | `NOT-TESTED` | | | | |
| GRC-ASSET-003 | Mandatory Asset Ownership & Business Criticality Tiering | Required | `NOT-TESTED` | | | | |
| GRC-ASSET-004 | Automated Discovery & Unauthorized Asset Reconciliation | Required | `NOT-TESTED` | | | | |
| GRC-ASSET-005 | Asset & System Security Categorization / Classification Standard | Required | `NOT-TESTED` | | | | |
| GRC-ASSET-006 | End-to-End Asset Lifecycle Governance (Onboarding to Retirement) | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the CMDBs, discovery tools,
classification standards, and lifecycle workflows actually in scope.

## 7. References

- NIST CSF 2.0 — <https://www.nist.gov/cyberframework> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- CIS Controls v8.1 (alignment) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
