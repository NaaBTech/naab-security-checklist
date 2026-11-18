# Fixture — a checklist that defines the same control identifier twice

This file is a test fixture. It is intentionally excluded from the repository
validation scan and must never be published as documentation.

## Metadata

- **Checklist ID:** WEB-DUP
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

This fixture exercises the duplicate control identifier detection.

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

### WEB-DUP-001 First Definition

- **Requirement:** A first control is defined here.
- **Security Objective:** To exercise duplicate detection.
- **Risk:** A duplicate identifier makes every reference ambiguous.
- **Applicability:** Applies to test fixtures.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Define the control twice.
- **Expected Result:** The validator reports a duplicate identifier.
- **Evidence:** The validator output.
- **Remediation:** Give each control a unique identifier.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/

### WEB-DUP-001 Second Definition

- **Requirement:** A second control reuses the same identifier.
- **Security Objective:** To exercise duplicate detection.
- **Risk:** A duplicate identifier makes every reference ambiguous.
- **Applicability:** Applies to test fixtures.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Define the control twice.
- **Expected Result:** The validator reports a duplicate identifier.
- **Evidence:** The validator output.
- **Remediation:** Give each control a unique identifier.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-DUP-001 | First Definition | Required | NOT-TESTED | | | | |

## 7. References

- OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/ — CC BY-SA 4.0
