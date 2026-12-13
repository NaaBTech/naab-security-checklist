# Fixture — a structurally valid checklist

This file is a test fixture. It is intentionally excluded from the repository
validation scan (the `tests/` directory is excluded) and must never be published
as documentation.

## Metadata

- **Checklist ID:** WEB-SESS
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Annual
- **Applicable Environments:** Internet-facing web applications
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

This fixture exercises the happy path of the validator.

## 2. Scope

In scope: session cookies. Out of scope: authentication.

## 3. Applicability

Applies to session-bearing cookies.

## 4. Prerequisites

- **Access required:** read access to the application.
- **Permissions:** none beyond ordinary user access.
- **Preparation:** a test account.
- **Authorisation:** assessment of a system you are authorised to assess.

### Verification safety

All checks in this fixture are passive.

## 5. Security Checklist

### WEB-SESS-001 Session Cookies Carry the Secure Attribute

- **Requirement:** The session cookie carries the Secure attribute.
- **Security Objective:** The cookie is not transmitted over a plaintext connection.
- **Risk:** An intercepted session cookie permits impersonation of the account holder.
- **Applicability:** Applies to all session-bearing cookies.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Authenticate to the application and capture the Set-Cookie header.
  2. Confirm the Secure attribute is present.
- **Expected Result:** The Secure attribute is present on the session cookie.
- **Evidence:** Captured Set-Cookie header excerpt.
- **Remediation:** Set the attribute in the session configuration.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SESS-001 | Session Cookies Carry the Secure Attribute | Required | NOT-TESTED | | | | |

**Summary**

| Metric | Count |
|---|---|
| Total controls | 1 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

## 7. References

- OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/ — CC BY-SA 4.0
