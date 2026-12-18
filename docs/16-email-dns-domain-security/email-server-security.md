# Email Server Security Checklist

## Metadata

- **Checklist ID:** EDM-SERVER
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Self-hosted MTAs, cloud email relays, IMAP/POP3 servers, and
  enterprise hosted mail suites
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Mail Transfer Agents (MTAs), submission endpoints, and mailbox servers sit on the public
internet perimeter and handle organizational correspondence, password reset tokens, and sensitive
attachments. Weak listener isolation, cleartext submission or IMAP/POP access, shared SMTP relay
credentials, or unlogged authentication abuse expose internal identities and allow adversaries to
send authenticated phishing directly from trusted infrastructure.

This checklist defines verifiable security controls for mail service plane separation, encrypted
client submission and retrieval (`RFC 8314`, `RFC 6409`), strong authentication, anti-enumeration
hardening (`RFC 5321`), queue/store protection, and centralized audit logging aligned with NIST
SP 800-177 Rev. 1.

## 2. Scope

**In scope**

- Service-plane separation and MTA process privilege isolation (`EDM-SERVER-001`)
- Encrypted mail submission and mailbox access enforcement (`EDM-SERVER-002`)
- Strong mail authentication and per-application relay credentials (`EDM-SERVER-003`)
- Banner minimization and SMTP `VRFY`/`EXPN` disablement (`EDM-SERVER-004`)
- Mail queue, spool, and message store protection (`EDM-SERVER-005`)
- Mail server security event and audit logging (`EDM-SERVER-006`)

**Out of scope**

- Inter-MTA STARTTLS, MTA-STS, TLSRPT, and DANE transport rules — see
  [SMTP Security](smtp-security.md) (`EDM-SMTP`)
- Inbound attachment sandboxing and content filtering — see
  [Mail Gateway Security](mail-gateway-security.md) (`EDM-GATEWAY`)
- Base Linux or Windows OS hardening and patching — see
  [03 · Server & OS Security](../03-server-os-security/index.md)

## 3. Applicability

- **All mail infrastructures:** Control `EDM-SERVER-003` and `EDM-SERVER-006` apply to both
  self-managed mail servers and cloud/SaaS mail suites.
- **Self-hosted MTA and MDA deployments:** Controls `EDM-SERVER-001`, `EDM-SERVER-002`,
  `EDM-SERVER-004`, and `EDM-SERVER-005` bind directly to on-premises and IaaS mail nodes;
  managed SaaS tenants verify equivalent tenant configuration policies where exposed.

## 4. Prerequisites

- **Access required:** Read-only access to MTA/MDA configuration files (`postfix/main.cf`,
  `master.cf`, `dovecot.conf`, Exchange receive connectors, or cloud mail tenant settings),
  network listener tables, and mail SIEM dashboards.
- **Permissions:** Auditor read permissions on host service configs and cloud mail admin consoles.
- **Preparation:** Inventory all inbound MX hosts, MUA submission servers, internal SMTP relays,
  and webmail portals.
- **Authorisation:** Passive config inspection and banner probes require written authorisation from
  the mail platform and security owners within the approved test window.

### Verification safety

- Reading MTA configurations, inspecting listener sockets (`ss -tlnp`), and reviewing log exports
  are passive and safe for production hosts.
- Running active `AUTH` brute-force checks against live mailboxes risks account lockouts; verify
  lockout policies in configuration and test only against designated non-production accounts.

## 5. Security Checklist

### EDM-SERVER-001 Service Plane Separation & MTA Privilege Isolation

- **Requirement:** Mail architectures must separate untrusted internet-facing inbound MX listeners
  (port 25) from authenticated user submission endpoints (ports 465/587), internal application
  relays, and backend mailbox stores, running each MTA daemon under a dedicated unprivileged
  service account with filesystem chroot or mandatory access confinement where supported.
- **Security Objective:** Prevent an exploit in an external SMTP parser or webmail frontend from
  gaining arbitrary access to user mailboxes or internal outbound relay capabilities.
- **Risk:** Co-locating public MX parsing, privileged root execution, and mailbox storage allows a
  single RCE or parser flaw to compromise entire corporate email archives and spoof outbound mail.
- **Applicability:** Applies to all self-hosted mail servers and hybrid on-premises mail topologies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review architecture diagrams and listening socket tables (`ss -tulpen`) to verify inbound MX,
     authenticated submission, and IMAP/POP mailbox store processes run on separate hosts or
     isolated containers/listeners.
  2. Inspect MTA process ownership (`ps -ef | grep -E 'postfix|exim|dovecot'`) and verify worker
     processes execute under dedicated non-root accounts with confined `chroot` or AppArmor/SELinux
     profiles rather than running delivery workers as `root`.
- **Expected Result:** Inbound, submission, and mailbox tiers are logically/network separated, and
  MTA worker processes execute unprivileged under OS confinement.
- **Evidence:** Listener socket inventories, process privilege outputs, and MTA topology diagrams.
- **Remediation:** Split public MX ingress onto dedicated DMZ gateway nodes, relocate mailbox stores
  to segmented internal tiers, and enable `chroot`/MAC confinement for Postfix or equivalent MTAs.
- **References:** NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>; IETF RFC 6409, *Message Submission for Mail* —
  <https://www.rfc-editor.org/info/rfc6409>

### EDM-SERVER-002 Encrypted Client Submission & Mailbox Access

- **Requirement:** Mail User Agent (MUA) submission and mailbox access services MUST enforce
  TLS encryption—preferring implicit TLS per RFC 8314 on port 465 (submissions), port 993
  (IMAPS), and port 995 (POP3S), or mandatory `STARTTLS` prior to authentication on port 587—and
  MUST disable plaintext authentication on cleartext ports (110, 143, and port 25 for MUAs).
- **Security Objective:** Protect user passwords, OAuth tokens, and message contents submitted by
  email clients from passive eavesdropping and credential theft on untrusted networks.
- **Risk:** Permitting unencrypted SMTP `AUTH PLAIN`/`LOGIN` or plaintext IMAP/POP sessions exposes
  corporate mailbox credentials and message bodies to on-path network interception.
- **Applicability:** Applies to all internet-facing and internal MUA submission and mailbox access
  endpoints.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan mail servers (`nmap -p 25,110,143,465,587,993,995`) and connect via `openssl s_client`
     to verify ports 465/993/995 negotiate TLS 1.2+ and reject TLS 1.0/1.1 (`RFC 8996`).
  2. Test plaintext submission and IMAP/POP connections prior to `STARTTLS`; confirm the MTA
     refuses `AUTH` commands until TLS is active (`smtpd_tls_auth_only = yes` /
     `disable_plaintext_auth = yes`) and port 25 rejects client `AUTH` advertising.
- **Expected Result:** Cleartext ports are closed or prohibit authentication prior to TLS, and only
  TLS 1.2/1.3 cipher suites are accepted on implicit TLS and STARTTLS submission listeners.
- **Evidence:** Configuration excerpts (`main.cf`, `dovecot.conf`) and automated port/TLS probe
  reports.
- **Remediation:** Disable unencrypted ports 110/143 where unneeded, enable `smtpd_tls_auth_only`,
  disable `AUTH` on port 25 MX listeners, and standardize clients on implicit TLS 465/993.
- **References:** IETF RFC 8314, *Cleartext Considered Obsolete: Use of TLS for Email Submission
  and Access* — <https://www.rfc-editor.org/info/rfc8314>; IETF RFC 6409 —
  <https://www.rfc-editor.org/info/rfc6409>; IETF RFC 8996 —
  <https://www.rfc-editor.org/info/rfc8996>

### EDM-SERVER-003 Strong Mail Server Authentication & Per-Application Credentials

- **Requirement:** Human mailbox access and webmail/admin interfaces must enforce phishing-resistant
  MFA or federated SSO (`IAM-MFA-002`), legacy basic authentication protocols must be disabled,
  and automated applications must authenticate to SMTP submission relays using unique per-service
  credentials (OAuth 2.0 `XOAUTH2`, mTLS client certificates, or rotated per-app credentials)
  protected by authentication rate limits.
- **Security Objective:** Eliminate credential stuffing, password spraying against IMAP/SMTP basic
  auth, and shared-secret blast radius across automated mail senders.
- **Risk:** Legacy basic auth over IMAP/SMTP bypasses modern IdP MFA policies and enables stealthy
  password spraying, while a single shared relay key lets any compromised service spoof all senders.
- **Applicability:** All enterprise mail platforms, webmail portals, and internal/cloud SMTP relays.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Audit mail tenant authentication policies to verify legacy basic authentication (SMTP AUTH/IMAP
     /POP without modern auth/MFA) is blocked for human accounts.
  2. Review SMTP relay service accounts/API keys to confirm each application uses a distinct,
     sender-scoped credential or mTLS identity rather than a shared organization-wide password.
  3. Inspect intrusion-prevention/rate-limiting rules (`fail2ban`, gateway throttling, IdP Smart
     Lockout) verifying automated throttling triggers on repeated AUTH failures.
- **Expected Result:** Basic auth is disabled for human users, modern MFA/SSO governs mailbox login,
  service relays use unique scoped identities, and failed AUTH attempts are rate-limited.
- **Evidence:** Cloud mail authentication policy exports, relay service credential inventories, and
  rate-limit test logs.
- **Remediation:** Decommission legacy basic auth clients, migrate services to per-app OAuth or
  mTLS relay credentials, and enforce automated AUTH throttling.
- **References:** NIST SP 800-63B-4, *Authentication and Authenticator Management* —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SERVER-004 Banner, Version Disclosure & VRFY/EXPN Disablement

- **Requirement:** Public SMTP `EHLO`/greeting banners and IMAP/POP greetings should suppress exact
  MTA/OS software versions, and SMTP servers MUST disable or strictly restrict `VRFY` and `EXPN`
  commands (`disable_vrfy_command = yes`) per RFC 5321 §3.5.3 on untrusted interfaces.
- **Security Objective:** Prevent unauthenticated attackers from fingerprinting mail server patch
  levels and harvesting valid corporate mailbox or distribution-list rosters.
- **Risk:** Exposed `VRFY`/`EXPN` responses and verbose software version strings facilitate targeted
  CVE exploitation and high-precision spear-phishing recipient enumeration.
- **Applicability:** All public-facing MX gateways, submission servers, and IMAP/POP endpoints.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Connect to port 25/587 banners via `nc`/`openssl s_client` and inspect the `220` greeting and
     HTTP webmail `Server` headers for absence of OS or minor daemon version strings.
  2. Issue `VRFY <user>` and `EXPN <list>` against the public MX listener and confirm the server
     returns `502` (`Command not implemented`) or `252` (`Cannot VRFY user`).
- **Expected Result:** SMTP/IMAP greetings omit software/OS build details and `VRFY`/`EXPN` are
  disabled (`502`) or non-disclosing (`252`) for unauthenticated callers.
- **Evidence:** Banner probe transcripts and `VRFY`/`EXPN` command response logs.
- **Remediation:** Configure custom generic SMTP banners (`smtpd_banner = $myhostname ESMTP`),
  set `disable_vrfy_command = yes`, and strip distribution-list expansion on external ports.
- **References:** IETF RFC 5321, *Simple Mail Transfer Protocol*, Section 3.5.3 —
  <https://www.rfc-editor.org/info/rfc5321>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SERVER-005 Mail Queue, Spool & Message Store Access Controls

- **Requirement:** Mail spool queues, temporary working directories, mailbox stores, and mail
  backups must restrict access strictly to dedicated mail system principals via POSIX ACLs and
  encryption at rest, with defined queue retention limits and secure clean-up of failed bounce files.
- **Security Objective:** Protect sensitive queued email bodies, attachments, and stored mailboxes
  from unauthorized local OS read access or stale spool accumulation.
- **Risk:** World-readable queue directories or unencrypted mail spools allow local unprivileged
  accounts or backup breaches to harvest sensitive enterprise communications in plaintext.
- **Applicability:** All self-hosted MTAs, mail stores, and on-premises archive servers.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect filesystem ownership and permissions on mail queue directories (`/var/spool/postfix`,
     `/var/vmail`) verifying mode `0700`/`0750` owned strictly by the MTA/MDA user/group.
  2. Confirm queue storage volumes use OS/KMS disk encryption at rest (`SRV-CRYPT` / `CRY-DATA`) and
     `maximal_queue_lifetime` / `bounce_queue_lifetime` enforce bounded cleanup without unbounded
     dead-letter retention.
- **Expected Result:** Queue and mailbox directories reject unauthorized local users, rest on
  encrypted storage, and age out undeliverable messages cleanly.
- **Evidence:** `ls -ld` / ACL outputs on queue and mailbox paths, encryption verification, and MTA
  queue lifetime configuration excerpts.
- **Remediation:** Tighten POSIX ownership/modes (`postfix set-permissions`), enable volume or store
  encryption at rest, and configure explicit queue expiration lifetimes.
- **References:** NIST SP 800-53 Rev. 5, AC-3, SC-28 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SERVER-006 Mail Server Security Event & Audit Logging

- **Requirement:** Mail servers and cloud mail platforms must generate structured logs covering
  authentication successes/failures, SMTP relay rejections, TLS handshake versions/downgrades,
  message trace identifiers, and mailbox forwarding/delegation rule changes, and forward logs to
  centralized SIEM storage (`LOG-CENTRAL-001`) with time synchronization.
- **Security Objective:** Provide forensic visibility to detect compromised accounts, business email
  compromise (BEC) auto-forwarding rules, and unauthorized outbound relay spikes.
- **Risk:** Without centralized forwarding-rule and SMTP AUTH audit trails, attackers use stealthy
  inbox rules to exfiltrate mail weeks after a credential compromise goes undetected.
- **Applicability:** All self-hosted mail servers and cloud/SaaS mail platforms.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Confirm audit logging captures SMTP AUTH events, TLS cipher/protocol outcomes, message-ID
     routing headers, and user/admin mailbox rule modifications (`New-InboxRule`, Sieve updates).
  2. Verify real-time shipping to the SIEM (`LOG-CENTRAL-001`), NTP synchronization (`SRV-TIME`),
     and active detection rules alerting on suspicious external auto-forwarding rule creation.
- **Expected Result:** Mail logs capture authentication, TLS, routing, and inbox-rule events, reach
  the SIEM within SLA, and trigger alerting on BEC indicators.
- **Evidence:** Mail audit policy configs, SIEM ingestion queries, and forwarding-rule alert rules.
- **Remediation:** Enable unified mailbox audit logging, configure TLS/auth verbosity in MTA logs,
  forward via syslog/API collector, and enable inbox-forwarding detection rules.
- **References:** NIST SP 800-92, *Guide to Computer Security Log Management* —
  <https://csrc.nist.gov/pubs/sp/800/92/final>; NIST SP 800-53 Rev. 5, AU-2, AU-6 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-SERVER-001 | Service Plane Separation & MTA Privilege Isolation | Required | `NOT-TESTED` | | | | |
| EDM-SERVER-002 | Encrypted Client Submission & Mailbox Access | Required | `NOT-TESTED` | | | | |
| EDM-SERVER-003 | Strong Mail Server Authentication & Per-Application Credentials | Required | `NOT-TESTED` | | | | |
| EDM-SERVER-004 | Banner, Version Disclosure & VRFY/EXPN Disablement | Recommended | `NOT-TESTED` | | | | |
| EDM-SERVER-005 | Mail Queue, Spool & Message Store Access Controls | Required | `NOT-TESTED` | | | | |
| EDM-SERVER-006 | Mail Server Security Event & Audit Logging | Required | `NOT-TESTED` | | | | |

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
**Scope boundaries:** *To be completed during the assessment* — the mail gateways, submission
listeners, mailbox platforms, and domains actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- IETF RFC 8314, *Cleartext Considered Obsolete: Use of TLS for Email Submission and Access*
  (2018) — <https://www.rfc-editor.org/info/rfc8314> — IETF-TRUST-LEGAL
- IETF RFC 6409, *Message Submission for Mail* (2011) —
  <https://www.rfc-editor.org/info/rfc6409> — IETF-TRUST-LEGAL
- IETF RFC 5321, *Simple Mail Transfer Protocol* (2008) —
  <https://www.rfc-editor.org/info/rfc5321> — IETF-TRUST-LEGAL
- IETF RFC 8996, *Deprecating TLS 1.0 and TLS 1.1* (2021) —
  <https://www.rfc-editor.org/info/rfc8996> — IETF-TRUST-LEGAL
- NIST SP 800-63B-4, *Authentication and Authenticator Management* (2025) —
  <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Rev. 5 (Rel. 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-92, *Guide to Computer Security Log Management* (2006) —
  <https://csrc.nist.gov/pubs/sp/800/92/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
