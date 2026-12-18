# Domain Hijacking Protection Checklist

## Metadata

- **Checklist ID:** EDM-HIJACK
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Domain registrar lock controls, DNS zone change pipelines, cloud PaaS/
  CDN integrations, and domain incident response playbooks
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Domain hijacking and subdomain takeovers give adversaries complete control over authentication flows,
session cookies, corporate email, and TLS certificate issuance (`ACME` HTTP-01/DNS-01) without
needing to breach origin servers. Hijacking occurs both at the registrar plane (unauthorized domain
transfers, EPP `AuthInfo` theft, malicious `NS`/`DS` re-delegation) and at the DNS plane (dangling
`CNAME`/`A`/`NS` records pointing to unclaimed third-party cloud resources).

This checklist defines verifiable controls for client and TLD server Registry Locks (`ICANN SAC044`),
EPP `AuthInfo` protection, automated subdomain takeover prevention, continuous nameserver/delegation
integrity monitoring, DNS Infrastructure-as-Code (`IaC`) change control, and emergency domain hijack
response playbooks aligned with ICANN SAC044, NIST SP 800-81r3, and OWASP guidance.

## 2. Scope

**In scope**

- EPP client locks and TLD server-side Registry Locks on critical domains (`EDM-HIJACK-001`)
- EPP authorization code (`AuthInfo`) custody and transfer governance (`EDM-HIJACK-002`)
- Automated subdomain takeover scanning and dangling resource elimination (`EDM-HIJACK-003`)
- Continuous external monitoring of TLD `NS`, `DS`, and apex `SOA`/`MX` records (`EDM-HIJACK-004`)
- DNS API token scoping and peer-reviewed IaC zone change pipelines (`EDM-HIJACK-005`)
- Emergency domain and DNS hijack response playbook and rollback (`EDM-HIJACK-006`)

**Out of scope**

- Registrar account MFA, billing, and portfolio ownership records — see
  [Domain Registration Security](domain-registration-security.md) (`EDM-DOMAIN`)
- Authoritative DNS anycast architecture and PDNS filtering — see
  [Public DNS Security](dns-configuration-security.md) (`EDM-DNS`)
- General IaC pipeline checks across cloud infrastructure — see
  [Infrastructure as Code Security](../09-devsecops-security/infrastructure-as-code-security.md) (`DEV-IAC`)

## 3. Applicability

- Controls `EDM-HIJACK-001` (client locks baseline), `EDM-HIJACK-002`, `EDM-HIJACK-003`,
  `EDM-HIJACK-004`, `EDM-HIJACK-005`, and `EDM-HIJACK-006` apply to all owned domains and public
  DNS zones.
- TLD server-side Registry Lock (`serverTransferProhibited`, `serverUpdateProhibited`,
  `serverDeleteProhibited` under `EDM-HIJACK-001`) applies wherever the underlying TLD registry
  supports Registry Lock for high-value corporate, authentication, mail, and customer domains.

## 4. Prerequisites

- **Access required:** Public RDAP/WHOIS status queries, DNS zone manifests, subdomain takeover
  scanner reports, registrar/DNS API token inventories, external synthetic DNS monitors, and IR
  runbooks.
- **Permissions:** Unprivileged RDAP/DNS queries; auditor read access across DNS IaC repositories,
  cloud DNS providers, and IR documentation.
- **Preparation:** Identify Tier-0/critical domains (corporate email, SSO/IdP, primary web/API, and
  payment domains) requiring server-side Registry Locks.
- **Authorisation:** Passive RDAP/DNS inspection and read-only takeover scanning require scope
  authorisation; do not claim third-party cloud resources as proof-of-concept without explicit
  written permission and clean immediate handoff.

### Verification safety

- Checking RDAP domain status flags (`serverTransferProhibited`, etc.), reviewing IaC PR protections,
  and scanning dangling `CNAME`/`A` targets non-destructively are passive and safe in production.
- Never register or claim an exposed cloud resource (`S3`, `Azure App Service`, `GitHub Pages`)
  under a production subdomain unless authorized under controlled remediation.

## 5. Security Checklist

### EDM-HIJACK-001 EPP Client & Server Registry Locks on Critical Domains

- **Requirement:** All registered domains MUST enforce client-side EPP protection flags
  (`clientTransferProhibited`, and `clientUpdateProhibited` / `clientDeleteProhibited` where
  supported), while Tier-0 corporate, identity, mail, and customer domains on supported TLDs MUST
  enable TLD-level **Registry Lock** (`serverTransferProhibited`, `serverUpdateProhibited`,
  `serverDeleteProhibited`) requiring out-of-band multi-party verification with the registrar/registry
  before modifying `NS`, `DS`, or registrar ownership (`ICANN SAC044`).
- **Security Objective:** Prevent even a fully compromised registrar portal session or social-
  engineered support ticket from re-delegating nameservers or transferring critical domains.
- **Risk:** Client-side locks can be toggled off instantaneously inside a breached registrar UI;
  without TLD server Registry Locks, attackers hijack core `NS`/`DS` delegation within minutes.
- **Applicability:** Client locks apply to all domains; server Registry Locks bind on Tier-0 domains
  where the TLD offers Registry Lock service.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query RDAP/WHOIS (`whois <domain>` or RDAP JSON endpoint) across every organizational domain
     and parse EPP `status` flags.
  2. Verify 100% of domains report `clientTransferProhibited`, and verify Tier-0 corporate/mail/IdP
     domains on supported TLDs report `serverTransferProhibited`, `serverUpdateProhibited`, and
     `serverDeleteProhibited`.
- **Expected Result:** Every domain displays client transfer lock, and all Tier-0 critical domains
  confirm active server-side Registry Lock flags in public RDAP responses.
- **Evidence:** Automated RDAP/EPP status audit output covering the entire domain inventory.
- **Remediation:** Enable client locks on all domains immediately via registrar console and enroll
  Tier-0 domains in registrar/registry server-side Registry Lock programs with vetted authorized
  approvers.
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>

### EDM-HIJACK-002 Protection of EPP Authorization Codes (AuthInfo) & Transfer Workflows

- **Requirement:** Registrar EPP transfer authorization codes (`AuthInfo`) must remain unset,
  disabled, or cryptographically randomized only for the immediate duration of an approved transfer,
  must require dual-person approval (`EDM-DOMAIN-004`) to generate or expose, and must be rotated or
  cleared immediately upon transfer completion or cancellation (`ICANN SAC044`).
- **Security Objective:** Prevent theft or reuse of static `AuthInfo` transfer secrets to authorize
  unwanted outbound domain transfers.
- **Risk:** Registrars displaying persistent or weak `AuthInfo` codes in portal emails allow an
  attacker gaining temporary read access to trigger unauthorized transfers later once locks lapse.
- **Applicability:** All registered domains in corporate registrar portals.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review registrar transfer SOPs and recent domain transfer tickets verifying two-person approval
     prior to `AuthInfo` generation and lock removal.
  2. Verify that newly onboarded or transferred domains have `AuthInfo` rotated/cleared and client/
     server locks re-engaged immediately post-transfer.
- **Expected Result:** `AuthInfo` tokens are protected as high-privilege ephemeral secrets requiring
  dual approval and locked immediately after transfer actions.
- **Evidence:** Transfer SOPs, recent transfer change tickets, and post-transfer lock verification logs.
- **Remediation:** Rotate any static/known `AuthInfo` strings on existing domains, enforce dual
  approval in transfer runbooks, and lock newly acquired domains upon completion.
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

### EDM-HIJACK-003 Automated Subdomain Takeover Prevention & Cloud Endpoint Auditing

- **Requirement:** Organizations must run automated subdomain takeover scanning (weekly and upon
  cloud infrastructure deletion) across all authoritative DNS records to detect dangling `CNAME`,
  `ALIAS`, `A`/`AAAA` (released cloud Elastic IPs), and delegated sub-zone `NS` records pointing to
  unclaimed cloud PaaS, CDN, GitHub Pages, or object-storage tenants (`OWASP WSTG` / `ASVS`),
  remediating vulnerable records immediately.
- **Security Objective:** Prevent adversaries from claiming abandoned external cloud resources to
  serve malicious content, steal cookies (`*.domain`), or issue valid TLS certificates on corporate
  subdomains.
- **Risk:** An attacker claiming an orphaned Azure Web App or AWS S3 target referenced by a valid
  corporate `CNAME` instantly receives trusted TLS certs via ACME HTTP-01 and can compromise sibling
  application cookies or host convincing phishing.
- **Applicability:** All public authoritative DNS zones pointing to cloud/CDN/PaaS resources.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect all zone `CNAME`, `A`/`AAAA`, `MX`, and sub-zone `NS` records automatically against
     recognized takeover signatures (`NXDOMAIN`/cloud "NoSuchBucket"/"There isn't a GitHub Pages
     site here" responses) and active owned cloud IP inventories (`EDM-DNS-002`).
  2. Verify automated CI/CD or scheduled jobs open high-severity alerts when any dangling pointer is
     detected.
- **Expected Result:** Zero live subdomains resolve to unclaimed cloud endpoints, unowned IPs, or
  lame `NS` delegations; continuous scanning alerts on drift.
- **Evidence:** Subdomain takeover scan output (`0` dangling targets) and recurring scanner schedule.
- **Remediation:** Delete dangling `CNAME`/`A`/`NS` DNS records prior to (or automatically alongside)
  cloud resource teardown (`EDM-DNS-002`) rather than tearing down endpoints while DNS persists.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; OWASP
  Cheat Sheet Series — <https://cheatsheetseries.owasp.org/>

### EDM-HIJACK-004 Delegated NS Subzone & Nameserver Integrity Monitoring

- **Requirement:** External multi-vantage monitoring must continuously poll parent-zone `NS` and `DS`
  delegations alongside critical apex `SOA`, `MX`, `TXT` (`_dmarc`, `v=spf1`), and `CAA` records
  against an expected baseline, triggering immediate high-priority SOC alerts within minutes of any
  unplanned change.
- **Security Objective:** Detect BGP/DNS hijacks, silent `NS` re-delegations, or unauthorized TXT/MX
  record tampering before widespread resolver caches propagate poisoned answers.
- **Risk:** Adversaries breaching a DNS API key commonly add stealthy `MX` entries or temporary `_acme-
  challenge` TXT records for minutes to issue rogue certs (`EDM-CT`) without altering `A` records.
- **Applicability:** All Tier-0/production corporate domains and public DNS zones.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect external DNS monitoring rules confirming continuous polling of parent TLD `NS`/`DS` and
     critical apex/auth records (`MX`, `_dmarc`, `SPF`, `CAA`) from independent external vantage points.
  2. Confirm alerts correlate with approved DNS IaC change tickets (`EDM-HIJACK-005`) and page on-call
     teams immediately on unapproved diffs.
- **Expected Result:** Unplanned mutations across `NS`, `DS`, `SOA`, `MX`, `SPF`, `DMARC`, or `CAA`
  records alert SOC/ops automatically within minutes.
- **Evidence:** External DNS integrity monitor configuration and recent test/change alert logs.
- **Remediation:** Deploy external multi-vantage DNS polling checking delegation and security TXT/MX
  parity against Git-stored expected baselines.
- **References:** NIST SP 800-81 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/81/r3/final>; ICANN
  SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>

### EDM-HIJACK-005 DNS API Token Isolation, IaC Change Control & Dual Review

- **Requirement:** Public DNS zone modifications should execute strictly through version-controlled
  Infrastructure as Code (DNSControl/Terraform) pipelines enforced by branch protection and peer
  review (`DEV-SCM`, `DEV-IAC`) rather than ad-hoc console edits, using zone-scoped, record-scoped
  (e.g., dedicated `_acme-challenge` write tokens separated from apex `MX`/`NS` permissions), and
  IP/OIDC-restricted API tokens (`IAM-MACHINE-001`).
- **Security Objective:** Eliminate broad wildcard DNS admin keys (whose leak via ACME clients could
  allow altering `MX` or apex `A` records) and enforce peer-reviewed auditability for all zone edits.
- **Risk:** Giving Certbot/ACME bots a full organization DNS write token lets any compromised web host
  modify `MX`, `NS`, `_dmarc`, or production `A` records across all company domains.
- **Applicability:** All cloud/API-managed public DNS zones.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit DNS provider IAM/API tokens confirming ACME/Certbot automation tokens are restricted solely
     to `_acme-challenge` TXT sub-zones (via separate delegated challenge zone or granular IAM
     conditions) rather than apex zone write access.
  2. Inspect DNS IaC repository branch protection confirming mandatory peer review (`>= 2` reviewers
     for Tier-0 zones) and signed commits before `apply`.
- **Expected Result:** DNS edits flow through peer-reviewed IaC pipelines, and ACME/automated tokens
  cannot mutate apex `NS`, `MX`, `SPF`, `DMARC`, or production `A` records.
- **Evidence:** Scoped DNS API IAM policies, delegated ACME challenge zone config, and PR approval
  rules.
- **Remediation:** Delegate `_acme-challenge` (`CNAME` to isolated validation zone) so web hosts hold
  zero permission over production zones, rotate legacy DNS tokens, and enforce GitOps DNS workflow.
- **References:** NIST SP 800-53 Rev. 5, AC-6, CM-3 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-81 Rev. 3 —
  <https://csrc.nist.gov/pubs/sp/800/81/r3/final>

### EDM-HIJACK-006 Emergency Domain & DNS Hijack Response Playbook

- **Requirement:** Incident response runbooks (`IR-PLAN`) must maintain an actionable domain/DNS
  hijack playbook containing pre-verified 24/7 registrar security escalation contacts, TLD registry
  emergency transfer-dispute procedures, out-of-band proof-of-ownership documentation, offline/
  versioned golden zone backups (`EDM-HIJACK-005`), and CA mis-issuance revocation links (`EDM-CT-005`).
- **Security Objective:** Minimize recovery downtime if a registrar account compromise, malicious
  transfer, or DNS hijack occurs.
- **Risk:** Discovering registrar emergency contacts or assembling legal ownership evidence mid-crisis
  adds hours or days of prolonged traffic interception while attacker-controlled caches persist.
- **Applicability:** Enterprise incident response and domain/network operations teams.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the IR playbook repository verifying dedicated procedures for unauthorized domain
     transfer, malicious `NS`/`DS` re-delegation, and subdomain takeover containment (`IR-CONTAINMENT`).
  2. Confirm listed registrar/registry escalation contacts and golden zone restore snapshots were
     reviewed/tabletop-tested within the past 12 months.
- **Expected Result:** A documented, up-to-date DNS/domain hijack playbook with out-of-band registrar
  contacts and immutable golden zone backups is ready and tested.
- **Evidence:** Domain/DNS hijack IR playbook, registrar escalation contact sheet, and tabletop test
  notes.
- **Remediation:** Draft the domain hijack playbook, verify emergency registrar contacts directly with
  account teams, and store signed zone snapshots off-platform (`BDR-IMMUTABLE`).
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  NIST SP 800-61 Rev. 3 — <https://csrc.nist.gov/pubs/sp/800/61/r3/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-HIJACK-001 | EPP Client & Server Registry Locks on Critical Domains | Required | `NOT-TESTED` | | | | |
| EDM-HIJACK-002 | Protection of EPP Authorization Codes (AuthInfo) & Transfer Workflows | Required | `NOT-TESTED` | | | | |
| EDM-HIJACK-003 | Automated Subdomain Takeover Prevention & Cloud Endpoint Auditing | Required | `NOT-TESTED` | | | | |
| EDM-HIJACK-004 | Delegated NS Subzone & Nameserver Integrity Monitoring | Required | `NOT-TESTED` | | | | |
| EDM-HIJACK-005 | DNS API Token Isolation, IaC Change Control & Dual Review | Required | `NOT-TESTED` | | | | |
| EDM-HIJACK-006 | Emergency Domain & DNS Hijack Response Playbook | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the EPP-locked domains, DNS IaC
pipelines, takeover scanners, and hijack runbooks actually in scope, and those explicitly excluded.

## 7. References

- ICANN SSAC SAC044, *A Registrant's Guide to Protecting Domain Name Registration Accounts*
  (2010) — <https://www.icann.org/en/system/files/files/sac-044-en.pdf> — ICANN-PUBLIC
- NIST SP 800-81 Rev. 3, *Secure Domain Name System (DNS) Deployment Guide* (2026) —
  <https://csrc.nist.gov/pubs/sp/800/81/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-61 Rev. 3, *Incident Response Recommendations and Considerations for Cybersecurity
  Risk Management* (2025) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- OWASP Cheat Sheet Series —
  <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
