# SMTP Security Checklist

## Metadata

- **Checklist ID:** EDM-SMTP
- **Domain:** 16 · Email, DNS & Domain Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-18
- **Last Reviewed:** 2026-12-18
- **Review Frequency:** Semiannual
- **Applicable Environments:** Inbound/outbound MTAs, cloud email gateways, SMTP relays, and MX
  DNS configurations
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Simple Mail Transfer Protocol (`RFC 5321`) between Mail Transfer Agents defaults to unauthenticated
routing and opportunistic `STARTTLS` (`RFC 3207`), making server-to-server email transit vulnerable
to open-relay abuse, TLS downgrade stripping, and forged MX certificates. Deploying strict relay
boundaries alongside `MTA-STS` (`RFC 8461`), `TLSRPT` (`RFC 8460`), and `DANE` (`RFC 7672`)
prevents passive interception and active downgrade attacks in transit.

This checklist specifies verifiable requirements for open-relay prevention, mandatory MX `STARTTLS`
cipher hygiene, inbound `MTA-STS` publication, outbound `MTA-STS` enforcement, `TLSRPT` reporting,
and DNSSEC-backed `DANE` `TLSA` authentication aligned with NIST SP 800-177 Rev. 1.

## 2. Scope

**In scope**

- Open relay prevention and authorized outbound relay scoping (`EDM-SMTP-001`)
- Mandatory `STARTTLS`, TLS 1.2/1.3, and cipher suite hardening on MX listeners (`EDM-SMTP-002`)
- Inbound `MTA-STS` TXT and HTTPS policy enforcement (`EDM-SMTP-003`)
- Outbound `MTA-STS` certificate validation and downgrade prevention (`EDM-SMTP-004`)
- SMTP TLS Reporting (`TLSRPT`) policy and failure analysis (`EDM-SMTP-005`)
- `DANE` for SMTP (`_25._tcp` `TLSA` records) over DNSSEC (`EDM-SMTP-006`)

**Out of scope**

- Authenticated MUA client submission ports 465/587 and IMAPS/POP3S — see
  [Email Server Security](email-server-security.md) (`EDM-SERVER-002`)
- Content filtering, attachment sandboxing, and ARC verification — see
  [Mail Gateway Security](mail-gateway-security.md) (`EDM-GATEWAY`)
- General HTTP/TLS certificate automation (`ACME`) — see
  [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md)

## 3. Applicability

- Controls `EDM-SMTP-001`, `EDM-SMTP-002`, `EDM-SMTP-003`, and `EDM-SMTP-005` bind to all domains
  operating `MX` records or sending outbound SMTP mail.
- Control `EDM-SMTP-004` applies to self-managed and configurable outbound MTAs.
- Control `EDM-SMTP-006` applies as an `Advanced` control where the MX host's parent DNS zone and
  domain zone are both DNSSEC-signed (`EDM-DNSSEC`).

## 4. Prerequisites

- **Access required:** MTA relay/TLS configuration files (`postfix/main.cf`, gateway policies),
  public DNS query capability, HTTPS access to `https://mta-sts.<domain>/.well-known/mta-sts.txt`,
  and `TLSRPT` report ingestion logs.
- **Permissions:** Read permissions on MTA routing/relay ACLs and HTTPS policy servers.
- **Preparation:** List every MX host FQDN, authorized outbound relay CIDR, and active domain.
- **Authorisation:** Passive DNS/HTTPS fetches and read-only `STARTTLS` handshakes require written
  scope authorisation; relay probing must target only approved domains and synthetic recipients.

### Verification safety

- Checking `STARTTLS` ciphers, querying `_mta-sts` / `_smtp._tls` DNS records, and fetching
  `.well-known/mta-sts.txt` are passive and safe in production.
- External open-relay probe tests (`RCPT TO` toward unowned domains) must use benign verification
  destinations approved in the rules of engagement so mail queues and DNSBL reputation remain
  unaffected.

## 5. Security Checklist

### EDM-SMTP-001 Open Relay Prevention & Authorised Outbound Relay Scoping

- **Requirement:** Public and internal MTAs MUST reject unauthenticated external attempts to relay
  mail to non-local domains (`550 5.7.1 Relay access denied` per `RFC 5321`), restricting outbound
  forwarding strictly to explicitly authorized source CIDR blocks (`mynetworks`) or authenticated
  service identities (`EDM-SERVER-003`).
- **Security Objective:** Prevent spammers and phishing operators from routing malicious mail
  through organizational IPs and poisoning corporate domain/IP reputation.
- **Risk:** An open relay turns corporate mail gateways into spam/phishing amplifiers, causing rapid
  IP blocklisting (DNSBL) and fraudulent mail carrying valid organizational IP/DKIM alignment.
- **Applicability:** All inbound MX listeners, internal SMTP relays, and hybrid connectors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `smtpd_relay_restrictions`, `smtpd_recipient_restrictions`, `mynetworks`, and cloud
     connector IP allowlists verifying `0.0.0.0/0` or overly broad VPC/ISP blocks are absent.
  2. Probe external port 25 from an unauthorized outside IP with an unauthenticated `MAIL FROM`
     and external `RCPT TO` address, confirming immediate `550`/`554` relay rejection.
- **Expected Result:** Unauthorized relay attempts are strictly rejected (`550`/`554`), and internal
  relay `mynetworks` contain solely verified authorized application hosts/subnets.
- **Evidence:** MTA relay restriction configs and unauthorized-relay negative probe transcript.
- **Remediation:** Narrow `mynetworks` to explicit relay host IPs, place `permit_mynetworks`,
  `permit_sasl_authenticated`, and `reject_unauth_destination` in strict order, and remove open
  connectors.
- **References:** IETF RFC 5321, *Simple Mail Transfer Protocol* —
  <https://www.rfc-editor.org/info/rfc5321>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SMTP-002 Mandatory STARTTLS Support, Strong TLS Ciphers & Protocol Versions

- **Requirement:** All MX endpoints (port 25) and outbound MTAs MUST advertise and negotiate
  `STARTTLS` (`RFC 3207`) using TLS 1.2 or TLS 1.3 (`RFC 9325`), disable SSLv3, TLS 1.0, and TLS
  1.1 (`RFC 8996`), exclude `NULL`, `EXPORT`, `RC4`, `3DES`, and anonymous ciphers, and present a
  valid publicly trusted certificate containing all MX hostnames in `subjectAltName` (`RFC 9525`).
- **Security Objective:** Encrypt inter-MTA mail transit against passive wiretapping and ensure
  valid server identity presentation for downstream `MTA-STS` and TLS-verifying peers.
- **Risk:** Missing `STARTTLS` or weak TLS 1.0/RC4 ciphers expose inter-domain email contents in
  cleartext or break `MTA-STS` delivery from strict external senders.
- **Applicability:** All inbound MX servers and outbound MTA relay interfaces.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Run `openssl s_client -starttls smtp -connect <mx>:25` and automated cipher scans (`testssl.sh`)
     against every published `MX` host.
  2. Verify TLS 1.2/1.3 negotiation succeeds, TLS 1.0/1.1 fail handshake, weak ciphers are rejected,
     and leaf certificate `dNSName` matches the exact `MX` FQDN (`RFC 9525`).
- **Expected Result:** Every `MX` host advertises `250-STARTTLS`, enforces TLS 1.2/1.3 with strong
  forward-secret ciphers, and presents a valid CA certificate matching its MX FQDN.
- **Evidence:** Automated `STARTTLS` TLS/cipher scan outputs and certificate chain inspection.
- **Remediation:** Enable `STARTTLS`, restrict `smtpd_tls_mandatory_protocols` / `smtp_tls_protocols`
  to `!SSLv2, !SSLv3, !TLSv1, !TLSv1.1`, renew certs matching MX FQDNs, and deploy ACME automation.
- **References:** IETF RFC 3207, *SMTP Service Extension for Secure SMTP over TLS* —
  <https://www.rfc-editor.org/info/rfc3207>; IETF RFC 9325 —
  <https://www.rfc-editor.org/info/rfc9325>; IETF RFC 9525 —
  <https://www.rfc-editor.org/info/rfc9525>; NIST SP 800-52 Rev. 2 (under review) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final>

### EDM-SMTP-003 Inbound MTA-STS Policy & HTTPS Well-Known Enforcement

- **Requirement:** Every mail-receiving domain SHOULD publish an active `MTA-STS` DNS TXT record at
  `_mta-sts.<domain>` (`v=STSv1; id=<timestamp>`) and host a matching HTTPS policy file at
  `https://mta-sts.<domain>/.well-known/mta-sts.txt` (`RFC 8461` §3.2) transitioning from `mode:
  testing` to `mode: enforce` once `TLSRPT` reports confirm zero valid-TLS mismatches across all
  active `mx:` patterns and `max_age`.
- **Security Objective:** Prevent on-path attackers from stripping `STARTTLS` commands or redirecting
  inbound corporate email to rogue MX listeners lacking a valid trusted certificate.
- **Risk:** Opportunistic `STARTTLS` alone silently drops back to plaintext if an adversary tampers
  with the unencrypted SMTP banner (`250-STARTTLS` downgrade attack).
- **Applicability:** All active mail-receiving domains publishing `MX` records.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `_mta-sts.<domain>` `TXT` and fetch `https://mta-sts.<domain>/.well-known/mta-sts.txt`
     over TLS 1.2+ verifying valid HTTPS certificate (`mta-sts.<domain>`), HTTP 200 without HTTP
     redirect loops (`RFC 8461` §3.3), and exact `mx:` parity with active DNS `MX` targets.
  2. Confirm `mode: enforce` (or justified `mode: testing` actively monitored via `TLSRPT`) and an
     appropriate `max_age` (`>= 86400`, typically `604800`+).
- **Expected Result:** Both `_mta-sts` TXT and HTTPS policy files validate cleanly under `RFC 8461`,
  list every active MX FQDN, and enforce `mode: enforce`.
- **Evidence:** `_mta-sts` DNS output, policy file capture, and `MTA-STS` validator test output.
- **Remediation:** Provision `mta-sts.<domain>` HTTPS endpoint, publish `_mta-sts` TXT record, verify
  MX coverage in `testing` mode via `TLSRPT`, then update `id=` and promote to `mode: enforce`.
- **References:** IETF RFC 8461, *SMTP MTA Strict Transport Security (MTA-STS)* —
  <https://www.rfc-editor.org/info/rfc8461>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SMTP-004 Outbound MTA-STS Verification & Fallback Prevention

- **Requirement:** Self-managed and relay outbound MTAs SHOULD support and enforce recipient domain
  `MTA-STS` policies (`RFC 8461` §4) and `DANE` where available, verifying recipient MX certificate
  trust and hostname match and deferring delivery rather than silently falling back to plaintext when
  a recipient domain declares `mode: enforce`.
- **Security Objective:** Protect sensitive outbound correspondence against `STARTTLS` stripping
  targeting partner or customer domains.
- **Risk:** Even when recipient organizations publish strict `MTA-STS` or `DANE` policies, an
  outbound MTA ignoring those signals falls back to cleartext upon active MiTM interference.
- **Applicability:** Self-hosted outbound MTAs (`postfix-mta-sts-resolver` / equivalent) and
  configurable cloud email relays.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect outbound MTA resolver/TLS policy map configuration (`smtp_tls_policy_maps`, cloud MTA-STS
     outbound toggle) confirming `MTA-STS` policy lookup is enabled.
  2. Test delivery from staging toward an intentional broken-cert `MTA-STS` `mode: enforce` test
     domain (`invalid-sts` target) verifying delivery is deferred rather than downgraded to plaintext.
- **Expected Result:** Outbound MTA resolves recipient `MTA-STS` policies and rejects/defers
  downgraded plaintext delivery on enforced destinations.
- **Evidence:** Outbound MTA TLS policy configuration and staging enforcement test logs.
- **Remediation:** Deploy an outbound `MTA-STS` policy resolver (`postfix-mta-sts-resolver`) or
  enable managed cloud outbound `MTA-STS` validation.
- **References:** IETF RFC 8461, Section 4 — <https://www.rfc-editor.org/info/rfc8461>; NIST SP
  800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SMTP-005 SMTP TLS Reporting (TLSRPT) Collection & Analysis

- **Requirement:** Every domain publishing `MTA-STS` or `DANE` MUST publish a valid `TLSRPT` DNS
  TXT record at `_smtp._tls.<domain>` (`v=TLSRPTv1; rua=...` per `RFC 8460`) and ingest daily JSON
  TLS reports to alert on certificate expiry, `STARTTLS` negotiation failures, or policy mismatches.
- **Security Objective:** Detect misconfigured MX certificates, expiring certs, or active TLS
  downgrade attempts against inbound email transport promptly.
- **Risk:** Enforcing `MTA-STS` or `DANE` without `TLSRPT` visibility causes silent inbound email
  outages when an MX certificate rotates improperly or expires.
- **Applicability:** All mail-receiving domains publishing `MTA-STS` or `DANE`.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query `_smtp._tls.<domain>` `TXT` records confirming valid `v=TLSRPTv1; rua=` syntax (`mailto:`
     or `https:` reporting URI per `RFC 8460`).
  2. Verify recent `TLSRPT` JSON reports arrive in the reporting collector and confirm alert rules
     notify mail admins when `failure-details` exceed zero.
- **Expected Result:** `_smtp._tls` records validate per `RFC 8460` and automated ingestion tracks
  inbound SMTP TLS failure counts continuously.
- **Evidence:** DNS `_smtp._tls` TXT records and sample `TLSRPT` ingestion/alert logs.
- **Remediation:** Publish `_smtp._tls.<domain>` TXT pointing to a `TLSRPT`-capable inbox/endpoint
  and configure daily failure-ratio alerting.
- **References:** IETF RFC 8460, *SMTP TLS Reporting* — <https://www.rfc-editor.org/info/rfc8460>;
  NIST SP 800-177 Rev. 1 — <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

### EDM-SMTP-006 DANE for SMTP (TLSA Records Over DNSSEC)

- **Requirement:** Where MX host domains and their authoritative zones are DNSSEC-signed (`EDM-DNSSEC`),
  organizations SHOULD publish valid `_25._tcp.<mx-host>` `TLSA` records (`RFC 7672` §3) binding
  mail transport authentication to DNSSEC (preferring `3 1 1` DANE-EE SPKI SHA-256 or rollover-safe
  `2 1 1` DANE-TA with staged key rollover) and enable outbound `DANE` validation on self-hosted
  MTAs (`smtp_dns_support_level = dnssec`, `smtp_tls_security_level = dane`).
- **Security Objective:** Eliminate trust dependence on any arbitrary WebPKI CA issuing rogue MX
  certificates via cryptographic DNSSEC `TLSA` pinning.
- **Risk:** Even with `MTA-STS`, an attacker obtaining a rogue certificate from any misbehaving
  trusted CA can intercept SMTP connections unless `DANE` or strict CAA (`EDM-CT`) binds the key.
- **Applicability:** High-security organizations running DNSSEC-signed MX domains and self-managed
  or DANE-capable cloud mail gateways.
- **Priority:** Advanced
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Confirm both the mail domain (hosting `MX`) and the `MX` target domain validate cleanly under
     DNSSEC (`EDM-DNSSEC-001`).
  2. Query `_25._tcp.<mx-host>` `TLSA` records verifying valid usage/selector/matching-type tuples
     (`3 1 1` or `2 1 1`), exact SHA-256 SPKI digest match against the live port-25 `STARTTLS`
     certificate, and staged rollover coverage (`next` key pre-published before cert rotation).
- **Expected Result:** DNSSEC validates end-to-end across MX records and `TLSA` bindings match live
  SMTP certificates cleanly via independent DANE verifiers.
- **Evidence:** DNSSEC/`TLSA` query outputs and DANE interoperability check logs.
- **Remediation:** Publish DNSSEC-signed `_25._tcp.<mx-host>` `TLSA 3 1 1` (or `2 1 1`) records
  synchronously with ACME cert-reuse/rollover pipelines and enable `TLSRPT` monitoring (`EDM-SMTP-005`).
- **References:** IETF RFC 7672, *SMTP Security via Opportunistic DANE TLS* —
  <https://www.rfc-editor.org/info/rfc7672>; IETF RFC 7671 —
  <https://www.rfc-editor.org/info/rfc7671>; NIST SP 800-177 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| EDM-SMTP-001 | Open Relay Prevention & Authorised Outbound Relay Scoping | Required | `NOT-TESTED` | | | | |
| EDM-SMTP-002 | Mandatory STARTTLS Support, Strong TLS Ciphers & Protocol Versions | Required | `NOT-TESTED` | | | | |
| EDM-SMTP-003 | Inbound MTA-STS Policy & HTTPS Well-Known Enforcement | Required | `NOT-TESTED` | | | | |
| EDM-SMTP-004 | Outbound MTA-STS Verification & Fallback Prevention | Recommended | `NOT-TESTED` | | | | |
| EDM-SMTP-005 | SMTP TLS Reporting (TLSRPT) Collection & Analysis | Recommended | `NOT-TESTED` | | | | |
| EDM-SMTP-006 | DANE for SMTP (TLSA Records Over DNSSEC) | Advanced | `NOT-TESTED` | | | | |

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

**Assessor:** *To be completed during the assessment*
**Assessment date:** *To be completed during the assessment*
**Authorisation reference:** *To be completed during the assessment*
**Scope boundaries:** *To be completed during the assessment* — the MX servers, outbound relays,
MTA-STS domains, `TLSRPT` sinks, and `TLSA` records actually in scope, and those excluded.

## 7. References

- IETF RFC 5321, *Simple Mail Transfer Protocol* (2008) —
  <https://www.rfc-editor.org/info/rfc5321> — IETF-TRUST-LEGAL
- IETF RFC 3207, *SMTP Service Extension for Secure SMTP over TLS* (2002) —
  <https://www.rfc-editor.org/info/rfc3207> — IETF-TRUST-LEGAL
- IETF RFC 8461, *SMTP MTA Strict Transport Security (MTA-STS)* (2018) —
  <https://www.rfc-editor.org/info/rfc8461> — IETF-TRUST-LEGAL
- IETF RFC 8460, *SMTP TLS Reporting* (2018) —
  <https://www.rfc-editor.org/info/rfc8460> — IETF-TRUST-LEGAL
- IETF RFC 7672, *SMTP Security via Opportunistic DANE TLS* (2015) —
  <https://www.rfc-editor.org/info/rfc7672> — IETF-TRUST-LEGAL
- IETF RFC 7671, *The DANE Protocol: Updates and Operational Guidance* (2015) —
  <https://www.rfc-editor.org/info/rfc7671> — IETF-TRUST-LEGAL
- IETF RFC 9325, *Recommendations for Secure Use of TLS and DTLS* (2022) —
  <https://www.rfc-editor.org/info/rfc9325> — IETF-TRUST-LEGAL
- IETF RFC 9525, *Service Identity in TLS* (2023) —
  <https://www.rfc-editor.org/info/rfc9525> — IETF-TRUST-LEGAL
- NIST SP 800-177 Rev. 1, *Trustworthy Email* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/177/r1/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-52 Rev. 2 (under review), *Guidelines for TLS Implementations* (2019) —
  <https://csrc.nist.gov/pubs/sp/800/52/r2/final> — US-GOV-PUBLIC-DOMAIN

---

*Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
