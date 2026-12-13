---
title: 05 API and Web Services Security
---

# 05 · API & Web Services Security

**Status:** Draft

## Scope

This domain covers machine-to-machine interfaces: REST, SOAP, GraphQL and gRPC services; the
authentication and authorisation applied to them; the specific failure modes that occur when
object- and function-level authorisation is broken; the rate limiting that protects them;
the gateway, key management and inventory controls that keep them discoverable and bounded;
and the OAuth 2.0, OpenID Connect and JWT mechanisms that carry their credentials.

API security has structural differences from browser application security that justify a
separate domain:

- The client is usually not a browser, so browser-centric mitigations — the same-origin
  policy, cookie `SameSite`, user interaction for CSRF protection — either do not apply or
  apply differently.
- Object identifiers arrive as path segments, query parameters or GraphQL variables, so
  authorisation must be enforced on every single request rather than inferred from session
  context.
- API responses are consumed programmatically, so an over-broad response is a data leak even
  when no human ever sees it.

It does **not** cover the browser-side rendering and session behaviour of a web front end;
see [04 · Web Application Security](../04-web-application-security/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| REST API Security | `API-REST` | Draft | Authoring Complete | 8 | [rest-api-security.md](rest-api-security.md) |
| SOAP Web Services Security | `API-SOAP` | Draft | Authoring Complete | 7 | [soap-web-services-security.md](soap-web-services-security.md) |
| GraphQL Security | `API-GRAPHQL` | Draft | Authoring Complete | 7 | [graphql-security.md](graphql-security.md) |
| gRPC Security | `API-GRPC` | Draft | Authoring Complete | 7 | [grpc-security.md](grpc-security.md) |
| API Authentication | `API-AUTH` | Draft | Authoring Complete | 8 | [api-authentication.md](api-authentication.md) |
| API Authorization | `API-AUTHZ` | Draft | Authoring Complete | 8 | [api-authorization.md](api-authorization.md) |
| Broken Object Level Authorization (BOLA) | `API-BOLA` | Draft | Authoring Complete | 7 | [broken-object-level-authorization.md](broken-object-level-authorization.md) |
| Broken Function Level Authorization (BFLA) | `API-BFLA` | Draft | Authoring Complete | 7 | [broken-function-level-authorization.md](broken-function-level-authorization.md) |
| Rate Limiting and Throttling | `API-RATELIMIT` | Draft | Authoring Complete | 7 | [rate-limiting-throttling.md](rate-limiting-throttling.md) |
| API Gateway Security | `API-GATEWAY` | Draft | Authoring Complete | 7 | [api-gateway-security.md](api-gateway-security.md) |
| API Key Management | `API-KEYS` | Draft | Authoring Complete | 7 | [api-key-management.md](api-key-management.md) |
| OAuth 2.0 Security | `API-OAUTH2` | Draft | Authoring Complete | 8 | [oauth2-security.md](oauth2-security.md) |
| OpenID Connect Security | `API-OIDC` | Draft | Authoring Complete | 7 | [openid-connect-security.md](openid-connect-security.md) |
| JWT Security | `API-JWT` | Draft | Authoring Complete | 7 | [jwt-security.md](jwt-security.md) |
| Webhook Security | `API-WEBHOOK` | Draft | Authoring Complete | 6 | [webhook-security.md](webhook-security.md) |
| API Input Validation | `API-INPUT` | Draft | Authoring Complete | 7 | [input-validation.md](input-validation.md) |
| API Output Filtering and BOPLA | `API-OUTPUT` | Draft | Authoring Complete | 7 | [output-filtering.md](output-filtering.md) |
| API Versioning and Deprecation | `API-VERSION` | Draft | Authoring Complete | 6 | [api-versioning-deprecation.md](api-versioning-deprecation.md) |
| API Inventory and Exposure Management | `API-INVENTORY` | Draft | Authoring Complete | 6 | [api-inventory-exposure.md](api-inventory-exposure.md) |
| Third-Party API Integration Security | `API-THIRDPARTY` | Draft | Authoring Complete | 6 | [third-party-api-integration.md](third-party-api-integration.md) |
| **Total** | | | | **140** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 20 security documents · 140 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 121 · `Recommended`: 19 · `Advanced`: 0 |
| **Verification types** | `Automated`: 122 · `Hybrid`: 0 · `Manual`: 18 |
| **Related environment profiles** | [`public-api-service.md`](../profiles/public-api-service.md), [`internet-facing-web-application.md`](../profiles/internet-facing-web-application.md) |
| **Standards mappings** | [`owasp-api-top10.csv`](../mappings/owasp-api-top10.csv), [`owasp-asvs.csv`](../mappings/owasp-asvs.csv), [`owasp-top10.csv`](../mappings/owasp-top10.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| OWASP API Security Top 10 | 2023 | API1 BOLA, API2 Broken Authentication, API3 Broken Object Property Level Authorization, API4 Unrestricted Resource Consumption, API5 BFLA, API6 Unrestricted Access to Sensitive Business Flows, API7 SSRF, API8 Security Misconfiguration, API9 Improper Inventory Management, API10 Unsafe Consumption of APIs. |
| OWASP ASVS | v5.0.0 | V4 API and Web Service, V9 Self-contained Tokens, V10 OAuth and OIDC, V6 Authentication, V8 Authorization. |
| OWASP Web Security Testing Guide | v4.2 | API testing scenarios, cited as `WSTG-v42-<category>-<number>`. |
| IETF RFC 9700 (BCP 240) | Jan 2025 | OAuth 2.0 Security Best Current Practice — the authoritative source for redirect URI matching, PKCE, sender-constrained tokens, grant-type restrictions and mix-up defence. |
| IETF RFC 6749 | Oct 2012 | OAuth 2.0 framework, read together with RFC 9700. |
| IETF RFC 7636 | Sep 2015 | Proof Key for Code Exchange. |
| IETF RFC 8705 / RFC 9449 | 2020 / 2024 | mTLS and DPoP sender-constrained access tokens. |
| IETF RFC 9207 | Feb 2022 | `iss` response parameter for mix-up attack defence. |
| IETF RFC 8414 | Jun 2018 | Authorization server metadata. |
| IETF RFC 8252 | Oct 2017 | Native application redirect URI rules. |
| IETF RFC 8725 (BCP 225) | Feb 2020 | JSON Web Token Best Current Practices. |
| IETF RFC 7519 / RFC 9068 | 2015 / 2021 | JWT base specification and the JWT access token profile. |
| OWASP Cheat Sheet Series | — | REST, GraphQL, OAuth 2.0 and JWT cheat sheets. |

## Development Notes

- **Requirement keywords are preserved.** Where RFC 9700 states a `MUST` or `MUST NOT`, the
  control uses the same keyword and cites the section. The strength of the obligation is not
  softened in paraphrase.
- **BOLA and BFLA get dedicated checklists.** These two failure modes account for the
  majority of serious API vulnerabilities, and the verification procedures differ materially:
  BOLA requires horizontal privilege testing across at least two accounts, BFLA requires
  vertical privilege testing across at least two privilege levels. Both require a test
  environment with controlled identities and explicit authorisation.
- **Protocol-specific controls are kept separate.** GraphQL depth and complexity limits,
  introspection policy and batching abuse are GraphQL problems; SOAP XML external entity
  and WSDL exposure are SOAP problems. They are not merged into a generic "API hardening"
  checklist that would apply the wrong control to the wrong protocol.
- **No token format is assumed.** The OAuth, OIDC and JWT checklists describe mechanisms and
  their verification, not a specific library or a specific claim set layout.

## Related Domains

- [04 · Web Application Security](../04-web-application-security/index.md) — the browser
  client that consumes many of these APIs.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — key
  material for signing and encryption.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — API access logging
  and detection of abuse patterns.
- [07 · Cloud Security](../07-cloud-security/index.md) — API gateways and serverless
  endpoints in cloud environments.
