# Single Sign-On Checklist

## Metadata

- **Checklist ID:** IAM-SSO
- **Domain:** 10 · Identity & Access Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise OIDC/OAuth 2.0 providers, SAML 2.0 identity federations, SSO clients, and APIs
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Single Sign-On (SSO) centralizes authentication across web applications, SaaS platforms, and APIs using federated
protocols such as OpenID Connect (OIDC), OAuth 2.0/2.1, and SAML 2.0. Subtle implementation defects—including legacy
implicit flows, missing PKCE verification, unvalidated JWT signing headers, issuer mix-up vulnerabilities, or
uncoordinated logout—allow attackers to forge assertions, steal authorization codes, or retain access after offboarding.

This checklist specifies mandatory federation and token-validation controls aligned with IETF RFC 9700 (OAuth 2.0
Security BCP), RFC 8725 (JWT BCP), RFC 9207, OpenID Connect Core 1.0, NIST SP 800-63C-4, and OWASP ASVS v5.0.0.

## 2. Scope

**In scope**

- Authorization Code Flow with PKCE and Elimination of Legacy OAuth Grants (`IAM-SSO-001`)
- Assertion Signature Verification, Algorithm Allowlisting, and Issuer Validation (`IAM-SSO-002`)
- OIDC Nonce, State Binding, and SAML Assertion Replay Prevention (`IAM-SSO-003`)
- Authentication Context Class Reference and Assurance Enforcement at Relying Parties (`IAM-SSO-004`)
- Sender-Constrained Tokens and Confidential Client Cryptographic Authentication (`IAM-SSO-005`)
- Federated Session Lifetimes and Coordinated Back-Channel Logout Propagation (`IAM-SSO-006`)

**Out of scope**

- MFA authenticator strength and enrollment policies (see
  [Multi-Factor Authentication](multi-factor-authentication.md))
- API authorization scopes and fine-grained resource access control (see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md))
- Non-human OIDC workload identity federation (see [Machine Identities](machine-identities.md))

## 3. Applicability

Applicability binds per requirement across the target environment:

- **IAM-SSO-001, IAM-SSO-002, IAM-SSO-003:** Mandatory for all enterprise IdPs, OAuth 2.0 authorization servers,
  OpenID Providers, and SAML/OIDC relying-party applications.
- **IAM-SSO-004:** Applies whenever relying parties expose high-privilege operations requiring verified MFA or AAL
  assurance from an external IdP.
- **IAM-SSO-005:** Applies to high-security (ASVS L3 / regulated) OAuth clients and APIs requiring cryptographic
  sender constraint and replay-resistant client authentication.
- **IAM-SSO-006:** Applies to all federated SSO ecosystems managing user sessions across an IdP and multiple relying
  parties.

## 4. Prerequisites

- **Access required:** Read-only access to IdP enterprise application registrations, OIDC discovery metadata, SAML
  metadata XML, and relying-party client configurations.
- **Permissions:** Cloud Application Administrator (read), Security Reader, or application configuration read access.
- **Preparation:** Inventory all federated OIDC/OAuth clients, SAML service providers, and custom relying-party token
  validation middleware.
- **Authorisation:** Verification must be performed with written authorization of the identity platform and application
  owners within the approved assessment boundary.

### Verification safety

- Inspecting IdP application registrations, JWKS metadata, and relying-party configuration files is passive and safe for
  production environments.
- Negative protocol probes (submitting `alg=none` tokens, replaying SAML assertions, or testing invalid `redirect_uri`
  values) MUST execute exclusively in staging or non-production environments.

## 5. Security Checklist

### IAM-SSO-001 Authorization Code Flow with PKCE and Elimination of Legacy OAuth Grants

- **Requirement:** All interactive OIDC and OAuth 2.0 SSO clients MUST use the Authorization Code flow with Proof Key for
  Code Exchange (PKCE) enforcing `code_challenge_method=S256` (`plain` MUST be rejected). Legacy Implicit (`token`) and
  Resource Owner Password Credentials (`password`) grants MUST be disabled, and the authorization server MUST validate
  `redirect_uri` values using exact string matching against a client-specific allowlist.
- **Security Objective:** Prevent authorization code interception, token leakage via browser history or Referer headers,
  and open-redirect phishing abuse.
- **Risk:** Implicit flows expose access tokens in URL fragments, missing PKCE permits code interception on public and
  mobile clients, and wildcard redirect URIs enable attackers to exfiltrate authorization codes to malicious domains.
- **Applicability:** All OAuth 2.0 authorization servers, OpenID Providers, and SSO client registrations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect OpenID Provider discovery metadata (`.well-known/openid-configuration`) and authorization server client
     configurations to verify `code_challenge_methods_supported` excludes `plain` and includes `S256`.
  2. Query enterprise app and OAuth client registrations to confirm `implicit` and `password` grant types are disabled
     and every redirect URI uses exact HTTPS paths without wildcards:

     ```powershell
     Get-MgApplication -All |
       Select-Object DisplayName,@{N='ImplicitToken';E={$_.Web.ImplicitGrantSettings.EnableAccessTokenIssuance}},
       @{N='RedirectUris';E={$_.Web.RedirectUris}}
     ```

  3. In staging, submit an authorization request using `code_challenge_method=plain`, a wildcard redirect path, or
     `response_type=token` and confirm the authorization server rejects each request.
- **Expected Result:** Only Authorization Code with `S256` PKCE is accepted for interactive flows; Implicit and ROPC
  grants are disabled; redirect URIs match exact registered strings.
- **Evidence:** OIDC discovery JSON excerpt, client grant/redirect registration audit, and staging rejection responses.
- **Remediation:** Migrate legacy SPA/native clients to Authorization Code with PKCE (`S256`), disable Implicit and ROPC
  grants at the authorization server, and replace wildcard redirect URIs with exact registered endpoints.
- **References:** IETF OAuth 2.0 Security BCP (RFC 9700) — <https://www.rfc-editor.org/info/rfc9700>;
  OWASP ASVS v5.0.0-V10.4.1, v5.0.0-V10.4.4, v5.0.0-V10.4.6, v5.0.0-V10.6.1 — <https://asvs.owasp.org/>;
  NIST SP 800-63C-4 — <https://csrc.nist.gov/pubs/sp/800/63/c/4/final>

### IAM-SSO-002 Assertion Signature Verification, Algorithm Allowlisting, and Issuer Validation

- **Requirement:** Relying parties MUST cryptographically verify every SAML assertion, ID Token, and JWT against keys
  obtained from pre-configured trusted IdP metadata or JWKS endpoints, strictly enforcing an explicit asymmetric signing
  algorithm allowlist (never `none` and rejecting untrusted `jku`, `x5u`, or embedded `jwk` headers). Relying parties
  supporting multiple authorization servers MUST verify the `iss` parameter per RFC 9207 and RFC 8414 metadata rules.
- **Security Objective:** Prevent assertion forgery, algorithm confusion attacks, untrusted key injection, and OAuth
  mix-up impersonation.
- **Risk:** Accepting unsigned assertions, trusting attacker-supplied `jku`/`jwk` headers, or skipping `iss`/`aud`/`exp`
  verification allows full authentication bypass and cross-application token replay.
- **Applicability:** All OIDC, OAuth 2.0, and SAML 2.0 relying-party applications and token-validating services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect relying-party JWT/SAML validation libraries and configuration to confirm strict enforcement of `algorithms`
     allowlist (e.g., `RS256` or `ES256`), `iss`, `aud` matching `client_id`, `exp`, and `nbf` with minimal clock skew.
  2. Verify JWKS and IdP metadata URLs are pinned to trusted configurations and reject arbitrary `jku`, `x5u`, or
     self-signed `jwk` header parameters; confirm `iss` verification against RFC 9207 responses.
  3. In staging, replay a tampered JWT with `alg=none`, an expired `exp`, a mismatched `aud`, and an unexpected `iss`
     against the relying party callback and verify HTTP 401/403 rejection.
- **Expected Result:** Relying parties reject unsigned, expired, wrong-audience, wrong-issuer, and untrusted-key tokens
  and assertions unconditionally.
- **Evidence:** Token validation middleware configuration, SAML SP verification settings, and negative staging test logs.
- **Remediation:** Upgrade outdated JWT/SAML libraries, pin allowed asymmetric algorithms and trusted JWKS URIs, enable
  RFC 9207 `iss` validation, and enforce strict `aud`, `exp`, and signature checks on every callback.
- **References:** IETF JWT Best Current Practices (RFC 8725) — <https://www.rfc-editor.org/info/rfc8725>;
  IETF RFC 9207 — <https://www.rfc-editor.org/info/rfc9207>;
  IETF RFC 8414 — <https://www.rfc-editor.org/info/rfc8414>;
  OpenID Connect Discovery 1.0 — <https://openid.net/specs/openid-connect-discovery-1_0.html>;
  OWASP ASVS v5.0.0-V6.8.2, v5.0.0-V9.1.1, v5.0.0-V9.1.2, v5.0.0-V9.1.3, v5.0.0-V9.2.1, v5.0.0-V9.2.3,
  v5.0.0-V10.2.2, v5.0.0-V10.5.3 — <https://asvs.owasp.org/>

### IAM-SSO-003 OIDC Nonce, State Binding, and SAML Assertion Replay Prevention

- **Requirement:** OIDC clients MUST generate unpredictable, session-bound `state` and `nonce` values using a CSPRNG
  and verify both on callback to defeat CSRF and ID Token replay. SAML Service Providers MUST enforce single-use
  processing of SAML assertion IDs within their validity window and verify `InResponseTo`. Multi-IdP applications MUST
  namespace users by combining the IdP identifier (`iss`) with the immutable subject identifier (`sub`).
- **Security Objective:** Prevent login CSRF, SAML/ID Token replay attacks, and cross-IdP account takeover via username
  or email collision.
- **Risk:** Missing `state` or `nonce` allows attackers to inject stolen tokens or force victim browsers into attacker
  sessions, while un-namespaced user mapping lets a rogue IdP impersonate users of another trusted IdP.
- **Applicability:** All OIDC relying parties, SAML service providers, and multi-IdP federated applications.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect OIDC client authentication initiation and callback handlers to confirm `state` and `nonce` are generated
     per transaction via CSPRNG, bound to an `HttpOnly` encrypted session cookie, and verified upon callback.
  2. Inspect SAML SP configuration to verify an assertion-ID replay cache (`NotOnOrAfter`-bounded) and `InResponseTo`
     correlation check are active.
  3. Inspect user-lookup logic in multi-IdP applications to verify identity keys pair `iss` + immutable `sub` rather than
     matching raw `email` across disparate IdPs.
- **Expected Result:** `state`, `nonce`, and SAML assertion IDs are validated and single-use; multi-IdP accounts are
  strictly namespaced by issuer and immutable subject.
- **Evidence:** OIDC/SAML client configuration excerpts, user-mapping schema or code review notes, and staging replay
  rejection trace.
- **Remediation:** Enable strict `state`/`nonce` validation in OIDC middleware, activate SAML assertion replay caching,
  and refactor multi-IdP identity tables to index on `(issuer, subject)` composite keys.
- **References:** OpenID Connect Core 1.0 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  OWASP ASVS v5.0.0-V6.8.1, v5.0.0-V6.8.3, v5.0.0-V10.1.2, v5.0.0-V10.5.1, v5.0.0-V10.5.2 —
  <https://asvs.owasp.org/>;
  NIST SP 800-63C-4 — <https://csrc.nist.gov/pubs/sp/800/63/c/4/final>

### IAM-SSO-004 Authentication Context Class Reference and Assurance Enforcement at Relying Parties

- **Requirement:** Relying parties protecting sensitive or administrative workflows MUST inspect and enforce the
  authentication strength, method, and recency returned by the Identity Provider—such as OIDC `acr`, `amr`, and
  `auth_time` claims or SAML `AuthnContextClassRef`. Where an IdP omits assurance claims, the relying party MUST treat
  the assertion as minimum single-factor assurance and step up or deny high-risk actions.
- **Security Objective:** Ensure relying parties enforce application-specific assurance levels rather than blindly
  trusting any assertion issued by an IdP.
- **Risk:** If a relying party ignores `acr`/`amr` claims, a user authenticated with a weak factor on another low-risk
  app can silently SSO into a privileged admin portal without satisfying phishing-resistant MFA.
- **Applicability:** Federated relying parties protecting administrative interfaces, financial transactions, or regulated
  data.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review relying-party authorization policies to identify operations requiring elevated assurance (e.g., AAL2/AAL3 or
     phishing-resistant FIDO2 `amr` / `acr` values).
  2. Inspect relying-party token validation logic to verify `acr`, `amr`, and `auth_time` claims are parsed and checked
     against expected policy values, with a documented conservative fallback when claims are absent.
  3. In staging, present a single-factor ID token (`amr` containing `pwd`) to a protected endpoint and confirm step-up or
     denial.
- **Expected Result:** Relying parties validate IdP-asserted `acr`/`amr`/`auth_time` claims and reject or step up
  sessions that fail required assurance levels.
- **Evidence:** Relying-party claim validation code/configuration and staging step-up test transcript.
- **Remediation:** Configure the IdP to emit `acr`/`amr`/`auth_time` claims and update relying-party middleware to
  require matching assurance values before issuing privileged sessions.
- **References:** OWASP ASVS v5.0.0-V6.8.4, v5.0.0-V10.3.4 — <https://asvs.owasp.org/>;
  OpenID Connect Core 1.0 — <https://openid.net/specs/openid-connect-core-1_0.html>;
  NIST SP 800-63C-4 — <https://csrc.nist.gov/pubs/sp/800/63/c/4/final>

### IAM-SSO-005 Sender-Constrained Tokens and Confidential Client Cryptographic Authentication

- **Requirement:** Confidential OAuth 2.0/OIDC clients MUST authenticate at token, revocation, and pushed authorization
  request (PAR) endpoints using replay-resistant public-key cryptography (`private_key_jwt` or mutual TLS
  `tls_client_auth`) rather than static client secrets. High-assurance authorization servers and resource servers SHOULD
  issue and validate sender-constrained access and refresh tokens via mTLS certificate binding or DPoP.
- **Security Objective:** Eliminate shared client secret sprawl and render stolen bearer tokens unusable by unauthorized
  parties.
- **Risk:** Static client secrets leaked from backend configs allow impersonation, while stolen bearer access or refresh
  tokens can be replayed from any attacker host until expiration.
- **Applicability:** High-assurance (ASVS L3), financial, healthcare, and privileged enterprise OAuth/OIDC integrations.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Query OIDC client configurations on the authorization server to inspect `token_endpoint_auth_method` and verify
     confidential clients use `private_key_jwt` or `tls_client_auth` rather than `client_secret_post`.
  2. Inspect authorization server and resource server settings for DPoP (`dpop_signing_alg_values_supported`) or mTLS
     (`cnf.x5t#S256`) token-binding enforcement.
  3. In staging, attempt to replay a captured DPoP-bound or mTLS-bound access token from an unbound host or key and
     verify rejection.
- **Expected Result:** Confidential clients authenticate via asymmetric cryptography, and high-assurance APIs reject
  replayed tokens lacking valid proof-of-possession binding.
- **Evidence:** Authorization server client auth policy export and staging sender-constraint rejection log.
- **Remediation:** Migrate confidential clients from shared client secrets to `private_key_jwt` or mTLS, enable PAR,
  and roll out DPoP or mTLS token binding for sensitive resource servers.
- **References:** IETF OAuth 2.0 Security BCP (RFC 9700) — <https://www.rfc-editor.org/info/rfc9700>;
  OWASP ASVS v5.0.0-V10.3.5, v5.0.0-V10.4.5, v5.0.0-V10.4.14, v5.0.0-V10.4.16 — <https://asvs.owasp.org/>

### IAM-SSO-006 Federated Session Lifetimes and Coordinated Back-Channel Logout Propagation

- **Requirement:** Federated Identity Providers and relying parties MUST document and coordinate session lifetimes, idle
  timeouts, and logout propagation. Systems supporting OIDC Back-Channel Logout MUST validate `logout+jwt` token typing,
  the `events` claim, and absence of `nonce`, and MUST invalidate local application sessions immediately upon logout or
  account disablement.
- **Security Objective:** Prevent orphaned relying-party sessions from remaining active after global user logout or
  administrative account revocation.
- **Risk:** Without coordinated session termination, an offboarded user or victim of session hijacking remains logged in
  to downstream SaaS and internal web applications long after their central IdP session ends.
- **Applicability:** All federated SSO ecosystems comprising an enterprise IdP and connected relying parties.
- **Priority:** Recommended
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Review the SSO architecture documentation for defined IdP and relying-party idle/absolute session timeouts and
     supported logout mechanisms (OIDC Back-Channel Logout, SAML SLO, or Continuous Access Evaluation).
  2. Inspect relying-party OIDC back-channel logout handlers to confirm verification of `typ: logout+jwt`, `events` claim
     presence, `nonce` absence, and short token lifetime.
  3. In staging, trigger a global IdP session revocation (`Revoke-MgUserSignInSession`) and verify relying-party session
     invalidation within documented SLA.
- **Expected Result:** Session lifetimes are coordinated across IdP and RPs, back-channel logout tokens are strictly
  validated, and IdP revocation terminates downstream sessions promptly.
- **Evidence:** Federated session policy matrix, back-channel logout handler configuration, and staging revocation test
  output.
- **Remediation:** Implement OIDC Back-Channel Logout or CAE across relying parties, align RP maximum session lifetimes
  with IdP re-authentication intervals, and validate `logout+jwt` claims strictly.
- **References:** OpenID Connect Back-Channel Logout 1.0 —
  <https://openid.net/specs/openid-connect-backchannel-1_0.html>;
  OWASP ASVS v5.0.0-V7.1.3, v5.0.0-V7.4.1, v5.0.0-V7.4.2, v5.0.0-V7.6.1, v5.0.0-V10.5.5 — <https://asvs.owasp.org/>;
  NIST SP 800-63C-4 — <https://csrc.nist.gov/pubs/sp/800/63/c/4/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IAM-SSO-001 | Authorization Code Flow with PKCE and Elimination of Legacy OAuth Grants | Required | `NOT-TESTED` | | | | |
| IAM-SSO-002 | Assertion Signature Verification, Algorithm Allowlisting, and Issuer Validation | Required | `NOT-TESTED` | | | | |
| IAM-SSO-003 | OIDC Nonce, State Binding, and SAML Assertion Replay Prevention | Required | `NOT-TESTED` | | | | |
| IAM-SSO-004 | Authentication Context Class Reference and Assurance Enforcement at Relying Parties | Recommended | `NOT-TESTED` | | | | |
| IAM-SSO-005 | Sender-Constrained Tokens and Confidential Client Cryptographic Authentication | Advanced | `NOT-TESTED` | | | | |
| IAM-SSO-006 | Federated Session Lifetimes and Coordinated Back-Channel Logout Propagation | Recommended | `NOT-TESTED` | | | | |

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

- IETF OAuth 2.0 Security Best Current Practice (RFC 9700 / BCP 240) — <https://www.rfc-editor.org/info/rfc9700> —
  IETF Trust Legal Provisions
- IETF JSON Web Token (JWT) Best Current Practices (RFC 8725 / BCP 225) —
  <https://www.rfc-editor.org/info/rfc8725> — IETF Trust Legal Provisions
- IETF OAuth 2.0 Authorization Server Metadata (RFC 8414) — <https://www.rfc-editor.org/info/rfc8414> —
  IETF Trust Legal Provisions
- IETF OAuth 2.0 Authorization Server Issuer Identification (RFC 9207) — <https://www.rfc-editor.org/info/rfc9207> —
  IETF Trust Legal Provisions
- OpenID Connect Core 1.0 — <https://openid.net/specs/openid-connect-core-1_0.html> — OpenID Foundation IPR Policy
- OpenID Connect Discovery 1.0 — <https://openid.net/specs/openid-connect-discovery-1_0.html> —
  OpenID Foundation IPR Policy
- OpenID Connect Back-Channel Logout 1.0 — <https://openid.net/specs/openid-connect-backchannel-1_0.html> —
  OpenID Foundation IPR Policy
- NIST SP 800-63C-4 Federation and Assertions (4) — <https://csrc.nist.gov/pubs/sp/800/63/c/4/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (v5.0.0) — <https://asvs.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
