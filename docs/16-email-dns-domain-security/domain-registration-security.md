# Domain Registration Security Checklist

## Metadata

- **Checklist ID:** EDM-DOMAIN
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Corporate domain registrars, portfolio management portals, billing
  accounts, and domain lifecycle operations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

The domain registrar account sits at the root of an organization's digital identity: whoever
controls registrar settings can rewrite nameservers (`NS`), delete `DS` records, intercept inbound
email (`MX`), pass domain-validated ACME/TLS challenges, and hijack customer authentication portals.
Shared registrar logins, SMS-only MFA, circular in-domain recovery emails, unmonitored billing
expirations, and abandoned legacy domains remain frequent root causes of high-impact takeovers.

This checklist establishes verifiable controls for domain portfolio inventory, registrar portal MFA
and out-of-band administrative contact isolation (`ICANN SAC044`), multi-year auto-renewal,
least-privilege registrar RBAC, audit alerting, and safe legacy domain decommissioning.

## 2. Scope

**In scope**

- Authoritative domain portfolio inventory and ownership accountability (`EDM-DOMAIN-001`)
- Phishing-resistant registrar MFA and out-of-band admin/recovery isolation (`EDM-DOMAIN-002`)
- Multi-year registration, auto-renewal, and expiration alerting (`EDM-DOMAIN-003`)
- Enterprise registrar capabilities and least-privilege role separation (`EDM-DOMAIN-004`)
- Registrar change notifications, audit logging, and RDAP contact accuracy (`EDM-DOMAIN-005`)
- Safe legacy domain decommissioning and residual link cleanup (`EDM-DOMAIN-006`)

**Out of scope**

- EPP client/server Registry Locks (`serverTransferProhibited`), AuthInfo protection, and subdomain
  takeovers — see [Domain Hijacking Protection](domain-hijacking-protection.md) (`EDM-HIJACK`)
- Zone record contents and DNSSEC key management — see
  [Public DNS Security](dns-configuration-security.md) (`EDM-DNS`) and
  [DNSSEC Security](dnssec-security.md) (`EDM-DNSSEC`)

## 3. Applicability

Applies universally to every domain registrar account holding production, staging, internal, brand-
protection, or parked domains owned by or operated on behalf of the organization.

## 4. Prerequisites

- **Access required:** Read-only access to all registrar portals, corporate asset/domain registers,
  registrar IAM/RBAC settings, billing profiles, and SIEM webhook/email alert logs.
- **Permissions:** Security auditor view permissions across registrar accounts and corporate domain
  inventories.
- **Preparation:** Reconcile finance credit card/invoice records and DNS provider zones against
  registrar accounts to uncover shadow registrations made by marketing or regional teams.
- **Authorisation:** Reading registrar portal settings and public RDAP outputs requires system owner
  approval within the review scope.

### Verification safety

- Auditing registrar account MFA settings, RBAC roles, renewal terms, and RDAP contact fields is
  passive and safe in production.
- Do not modify registrar nameservers, contacts, or `AuthInfo` settings during read-only reviews.

## 5. Security Checklist

### EDM-DOMAIN-001 Authoritative Corporate Domain Inventory & Lifecycle Ownership

- **Requirement:** Organizations must maintain an authoritative central inventory covering every
  owned domain name—including production, subsidiary, campaign, redirect, and defensive domains—
  recording the registrar, TLD, managing account ID, business and technical owners, expiration
  date, lock state (`EDM-HIJACK-001`), and auto-renewal status, reconciled at least semiannually
  against finance and DNS records.
- **Security Objective:** Prevent shadow marketing or regional domain accounts from drifting unpatched,
  unprotected, or expiring silently into attacker hands.
- **Risk:** Domains registered on personal employee cards or scattered retail accounts routinely lack
  MFA, registry locks, and renewal oversight, creating unnoticed expiration and hijacking targets.
- **Applicability:** All business units, subsidiaries, and marketing/engineering teams.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Compare the central domain inventory against active registrar portal exports, corporate billing
     records, and DNS provider zones (`EDM-DNS`).
  2. Confirm every production and defensive domain sits under approved corporate registrar accounts
     with named active business and technical owners rather than departed employees.
- **Expected Result:** A complete, consolidated inventory accounts for all active and defensive
  domains under corporate control with named current owners.
- **Evidence:** Consolidated domain inventory export reconciled against registrar/finance records.
- **Remediation:** Consolidate stray/marketing domains from retail or personal accounts into
  approved enterprise registrar accounts and assign active owners.
- **References:** ICANN SSAC SAC044, *A Registrant's Guide to Protecting Domain Name Registration
  Accounts* — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>; M3AAWG Published
  Documents — <https://m3aawg.org/published-documents>

### EDM-DOMAIN-002 Hardened Registrar Account Authentication & Out-of-Band Recovery

- **Requirement:** All domain registrar accounts and delegated DNS portal accounts must enforce
  phishing-resistant hardware MFA (FIDO2/WebAuthn security keys or corporate SSO backed by FIDO2; SMS
  and voice 2FA prohibited) (`IAM-MFA-002`), and administrative/recovery contact emails MUST resolve
  on an independent out-of-band secure mailbox or separate domain rather than relying exclusively on
  mail hosted on the managed domain itself (`ICANN SAC044`).
- **Security Objective:** Defeat credential theft, SIM-swap attacks, and circular password-reset
  lockouts where hijacking a domain's own DNS would also intercept its registrar recovery mail.
- **Risk:** Using `admin@example.com` as the registrar recovery email for `example.com` lets an
  attacker who alters MX records or hijacks the domain intercept every registrar lock/transfer
  alert and password-reset token.
- **Applicability:** All registrar accounts and external DNS management portals.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect registrar account security settings verifying hardware FIDO2/WebAuthn MFA or SSO
     enforcement for 100% of users and absence of SMS/email OTP fallback.
  2. Inspect registrar login and administrative recovery contact emails confirming the address domain
     is structurally independent from the managed domain (or backed by dedicated out-of-band
     privileged recovery mailboxes).
- **Expected Result:** Registrar accounts require hardware FIDO2 MFA / enterprise SSO and avoid
  single-domain circular recovery dependencies.
- **Evidence:** Registrar MFA configuration screenshots/exports and account contact settings.
- **Remediation:** Enroll hardware FIDO2 keys across all registrar accounts, disable SMS recovery,
  and update registrar admin/recovery emails to an isolated out-of-band corporate address.
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  NIST SP 800-63B-4 — <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>

### EDM-DOMAIN-003 Multi-Year Auto-Renewal, Billing Redundancy & Expiration Alerts

- **Requirement:** Mission-critical domains must maintain multi-year registration buffers (where TLD
  policies allow), enabled auto-renewal backed by redundant corporate billing/invoicing (never
  single personal payment cards), and staged automated expiration notifications (90, 60, and 30 days
  prior to expiry) monitored by domain and infrastructure operations.
- **Security Objective:** Eliminate accidental domain expiration, drop-catching, and temporary DNS/
  email outages caused by expired corporate payment methods.
- **Risk:** An expired credit card coupled with unmonitored expiration notices regularly drops live
  organizational domains into registrar redemption or drop-catching auctions within days.
- **Applicability:** All active production, authentication, email, and brand-critical domains.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit `autoRenew` flags, expiry dates, and payment methods across registrar portfolios verifying
     corporate invoice/PO or redundant payment methods govern every domain.
  2. Confirm automated 90/60/30-day expiry alerts deliver to shared monitored IT/ops distribution lists
     rather than a single individual inbox.
- **Expected Result:** Auto-renewal is active with corporate billing redundancy and monitored multi-
  recipient expiration alerting across all owned domains.
- **Evidence:** Registrar renewal status export, billing configuration check, and alert routing rule.
- **Remediation:** Enable auto-renewal across portfolio domains, extend registration horizon on
  critical domains, transition billing to corporate accounts, and route alerts to ops aliases.
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  NIST SP 800-53 Rev. 5, CP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### EDM-DOMAIN-004 Enterprise Registrar Selection & Least-Privilege Account RBAC

- **Requirement:** Critical organizational domains should be consolidated under an enterprise-grade
  registrar supporting granular Role-Based Access Control (RBAC), dual-control / multi-approver
  authorization for ownership, nameserver (`NS`), `DS`, and transfer actions (`ICANN SAC044` §3),
  and strict separation between routine billing/viewers and domain-transfer administrators (`IAM-PAM`).
- **Security Objective:** Prevent single compromised credentials, rogue contractors, or registrar
  support social engineering from unilaterally executing domain transfers or NS edits.
- **Risk:** Consumer registrars with flat single-admin accounts and chat-based password resets let a
  single compromised marketing login or social-engineered helpdesk call transfer core assets away.
- **Applicability:** Core production, identity (`IdP`/`SSO`), and brand-critical corporate domains.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Audit registrar portal user lists verifying named individual logins (no shared team credentials),
     least-privilege role assignments (billing vs. DNS vs. transfer admin), and active dual-control
     authorization on NS/transfer/EPP unlock operations.
  2. Verify registrar account recovery and support escalation policies require out-of-band identity
     verification rather than chat/ticket-only overrides (`ICANN SAC044`).
- **Expected Result:** Named RBAC accounts separate routine billing/DNS tasks from transfer powers,
  requiring documented dual-party or out-of-band authorization for structural changes.
- **Evidence:** Registrar RBAC user roster, enterprise SLA/support verification policy, and change
  approval logs.
- **Remediation:** Transfer critical domains to an enterprise registrar supporting RBAC and out-of-
  band Registry Lock, remove shared accounts, and separate billing from domain transfer privileges.
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### EDM-DOMAIN-005 Registrar Change Notifications, Audit Logging & Ownership Contact Accuracy

- **Requirement:** Registrars must keep corporate entity legal ownership, technical, and security
  contact records accurate in registration/RDAP records (using privacy/redaction controls to suppress
  individual employee personal emails/phones per data protection policies), and emit real-time
  out-of-band audit alerts (`SIEM` + security team inbox) on every login, contact update, `NS`/`DS`
  change, lock change, or `AuthInfo` request.
- **Security Objective:** Ensure legal ownership remains provable during transfer disputes without
  doxxing staff PII while alerting security teams immediately on unauthorized registrar activity.
- **Risk:** Inaccurate registrant names (e.g., former contractor or agency name) delay or defeat
  dispute recovery after hijacking, while silent registrar changes leave attacks unnoticed until DNS
  propagates globally.
- **Applicability:** All corporate domain registrations.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect registrar entity/RDAP records confirming legal organization ownership (`Registrant
     Organization`) reflects current corporate entity and uses role aliases (`hostmaster@` /
     `domain-admin@`) rather than personal employee names/phones.
  2. Confirm registrar portal API/email audit webhooks integrate into central monitoring (`LOG-CENTRAL`)
     and alert immediately on logins, contact edits, lock removals, `NS`/`DS` edits, and transfer
     initiations.
- **Expected Result:** Legal registrant attribution is accurate with PII redacted/role-aliased, and
  registrar audit logs trigger real-time SOC/ops notifications.
- **Evidence:** RDAP/registrar registrant printout and SIEM/webhook alert rules for registrar events.
- **Remediation:** Correct legal entity ownership fields to match corporate governance, replace
  personal employee contact info with role-aliased privacy contacts, and forward audit logs to SIEM.
- **References:** ICANN SSAC SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>;
  M3AAWG Published Documents — <https://m3aawg.org/published-documents>

### EDM-DOMAIN-006 Decommissioned Domain Disposition & Post-Expiration Residual Defense

- **Requirement:** Before allowing any decommissioned or legacy organizational domain to expire and
  return to public availability, owners must unlink all enterprise SSO/OAuth redirect URIs, SaaS/cloud
  tenant verification records, internal API callbacks, and third-party references, maintain a parking
  hold-and-sinkhole quarantine window (monitoring DNS/HTTP/mail hits with `v=spf1 -all` and `p=reject`
  DMARC) to verify zero active dependencies or PII traffic, and obtain formal security sign-off.
- **Security Objective:** Prevent drop-catching adversaries from re-registering abandoned domains to
  hijack legacy password resets, SaaS integrations, OAuth callbacks, or internal scripts.
- **Risk:** Attackers monitor expiring corporate domains aggressively; buying an un-scrubbed legacy
  domain often exposes residual customer emails, broken CDN scripts (XSS), or legacy admin logins.
- **Applicability:** Any corporate, subsidiary, campaign, or acquired domain scheduled for retirement.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the domain offboarding checklist confirming checks across SSO/IdP tenants, SPF/DMARC,
     cloud DNS, and web app/JS references prior to non-renewal approval.
  2. Confirm retired domains sit in a monitored sinkhole/parked state (`EDM-SPF-005`, `EDM-DMARC-002`)
     for a minimum 90-day soak period verifying residual traffic drops cleanly before final release.
- **Expected Result:** A documented pre-release dependency purge and sinkhole monitoring window
  precedes every intentional domain non-renewal.
- **Evidence:** Domain decommissioning checklist, SSO/reference scrub logs, and 90-day sinkhole report.
- **Remediation:** Implement a mandatory domain-retirement workflow requiring SSO/TXT/script cleanup
  and defensive sinkhole soak periods (or retain low-cost defensive parking indefinitely for brand
  domains).
- **References:** M3AAWG Published Documents — <https://m3aawg.org/published-documents>; ICANN SSAC
  SAC044 — <https://www.icann.org/en/system/files/files/sac-044-en.pdf>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-DOMAIN-001 | Authoritative Corporate Domain Inventory & Lifecycle Ownership | Required | `NOT-TESTED` | | | | |
| EDM-DOMAIN-002 | Hardened Registrar Account Authentication & Out-of-Band Recovery | Required | `NOT-TESTED` | | | | |
| EDM-DOMAIN-003 | Multi-Year Auto-Renewal, Billing Redundancy & Expiration Alerts | Required | `NOT-TESTED` | | | | |
| EDM-DOMAIN-004 | Enterprise Registrar Selection & Least-Privilege Account RBAC | Required | `NOT-TESTED` | | | | |
| EDM-DOMAIN-005 | Registrar Change Notifications, Audit Logging & Ownership Contact Accuracy | Required | `NOT-TESTED` | | | | |
| EDM-DOMAIN-006 | Decommissioned Domain Disposition & Post-Expiration Residual Defense | Recommended | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the registrar portals, portfolio
inventories, billing profiles, and domain retirement workflows actually in scope, and excluded items.

## 7. References

- ICANN SSAC SAC044, *A Registrant's Guide to Protecting Domain Name Registration Accounts*
  (2010) — <https://www.icann.org/en/system/files/files/sac-044-en.pdf> — ICANN-PUBLIC
- NIST SP 800-63B-4, *Authentication and Authenticator Management* (2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- M3AAWG Published Documents and Best Practices —
  <https://m3aawg.org/published-documents> — M3AAWG-PUBLIC

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
