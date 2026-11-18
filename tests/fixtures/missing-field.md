# Fixture — a control missing a required field

This file is a test fixture. It is intentionally excluded from the repository
validation scan and must never be published as documentation.

## Metadata

- **Checklist ID:** WEB-MISS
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

This fixture exercises the missing control field detection.

## 2. Scope

In scope: a single control. Out of scope: everything else.

## 3. Applicability

Applies to test fixtures.

## 4. Prerequisites

- **Access required:** none.
- **Permissions:** none.
- **Preparation:** none.
- **Authorisation:** none.

### Verification safety

All checks in this fixture are passive.

## 5. Security Checklist

### WEB-MISS-001 A Control With No Remediation Field

- **Requirement:** A control is defined without its remediation guidance.
- **Security Objective:** To exercise missing field detection.
- **Risk:** A finding cannot be corrected without guidance.
- **Applicability:** Applies to test fixtures.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Omit the Remediation field.
- **Expected Result:** The validator reports the missing field.
- **Evidence:** The validator output.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-MISS-001 | A Control With No Remediation Field | Required | NOT-TESTED | | | | |

## 7. References

- OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/ — CC BY-SA 4.0
