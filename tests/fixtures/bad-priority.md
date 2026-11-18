# Fixture — a control with an invalid priority value

This file is a test fixture. It is intentionally excluded from the repository
validation scan and must never be published as documentation.

## Metadata

- **Checklist ID:** WEB-PRIO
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

This fixture exercises the invalid priority detection.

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

### WEB-PRIO-001 A Control With An Invalid Priority

- **Requirement:** A control declares a priority outside the permitted set.
- **Security Objective:** To exercise priority enumeration validation.
- **Risk:** An invalid priority makes the assessment summary unaggregatable.
- **Applicability:** Applies to test fixtures.
- **Priority:** Critical
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Declare a priority outside the permitted set.
- **Expected Result:** The validator reports the invalid priority.
- **Evidence:** The validator output.
- **Remediation:** Use Required, Recommended or Advanced.
- **References:** OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-PRIO-001 | A Control With An Invalid Priority | Critical | NOT-TESTED | | | | |

## 7. References

- OWASP ASVS v5.0.0, V7.2.1 — https://asvs.owasp.org/ — CC BY-SA 4.0
