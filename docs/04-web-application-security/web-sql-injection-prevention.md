# Web SQL Injection Prevention

## Metadata

- **Checklist ID:** WEB-SQLI
- **Domain:** 04 · Web Application Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-19
- **Last Reviewed:** 2026-11-19
- **Review Frequency:** Quarterly
- **Applicable Environments:** Every web application in the estate
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

SQL injection is the classic injection vulnerability. An application that concatenates
user input into SQL queries allows an attacker to execute arbitrary SQL. This
checklist states the requirements for preventing SQL injection and related
injection types.

## 2. Scope

**In scope**

- Parameterized queries
- ORM safety
- Input validation for SQL
- Stored procedure safety
- NoSQL query safety
- LDAP filter safety
- XPath query safety
- Error handling
- Database permissions

**Out of scope**

- General input validation — see
  [Web Input Validation](web-input-validation.md)
- Output encoding — see
  [Web Output Encoding and XSS](web-output-encoding-xss.md)

## 3. Applicability

Every control applies to every web application that accesses a database or directory.

## 4. Prerequisites

- **Access required:** the application's data access code and the source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the database and ORM in use.
- **Authorisation:** all verification procedures are passive except where noted.

### Verification safety

All controls are read-only. Active tests require authorisation.

## 5. Security Checklist

### WEB-SQLI-001 Parameterized Queries Are Used

- **Requirement:** All SQL queries use parameterized queries or prepared statements,
  and no query concatenates user input into the SQL string.
- **Security Objective:** User input cannot alter the structure of a SQL query.
- **Risk:** An application that concatenates user input into SQL allows an attacker
  to inject arbitrary SQL. The injection is the query.
- **Applicability:** Applies to every web application that uses SQL.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the data access code.
  2. Confirm that all queries use parameterized queries or prepared statements.
  3. Confirm that no query concatenates user input.
  4. Search for string concatenation in SQL queries.
- **Expected Result:** All queries are parameterized.
- **Evidence:** Data-access repository code, code-search/SAST scan output showing zero SQL string
  concatenation, and prepared-statement examples.
- **Remediation:** Refactor all dynamic SQL string concatenation and interpolation to
  parameterized queries/prepared statements (using explicit bind placeholders), and add
  SAST rules blocking raw query string formatting in CI.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>

### WEB-SQLI-002 ORM Safety Is Verified

- **Requirement:** The application uses an ORM safely — avoiding raw query
  construction, and using the ORM's parameterized methods.
- **Security Objective:** The ORM does not introduce injection.
- **Risk:** An ORM used incorrectly — with raw queries or string interpolation —
  is as vulnerable as hand-written SQL.
- **Applicability:** Applies to every web application that uses an ORM.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the ORM in use.
  2. Review the ORM usage.
  3. Confirm that raw queries use parameterized methods.
  4. Confirm that no string interpolation is used in queries.
- **Expected Result:** ORM queries use parameterized builder APIs without unparameterized raw string
  interpolation.
- **Evidence:** ORM query source files and SAST/lint results confirming raw query helpers accept
  bound parameters only.
- **Remediation:** Use ORM query-builder methods and bound parameters exclusively,
  eliminate raw/interpolation APIs (`raw()`, `text()`, f-strings) unless parameterized, and
  allowlist dynamic sort columns/identifiers that cannot be bound as values.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>

### WEB-SQLI-003 Input Is Validated Before Database Use

- **Requirement:** Input is validated before it is used in a database query, even
  when parameterized queries are used.
- **Security Objective:** Defence in depth against injection.
- **Risk:** Parameterized queries prevent injection, but validation prevents other
  attacks — oversized input, type confusion, and logic errors.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that input is validated before database use.
  2. Confirm that validation covers type, length, and format.
  3. Confirm that validation is enforced server-side.
- **Expected Result:** Input is validated before database use.
- **Evidence:** Server-side validation schemas/DTOs invoked before database calls, paired with
  negative test cases rejecting malformed inputs.
- **Remediation:** Validate input type, length, range, and allowlisted format server-side
  at the API/service boundary before constructing database parameters, complementing
  prepared statements with defense in depth.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.4, V2.2.1 — <https://asvs.owasp.org/>

### WEB-SQLI-004 Stored Procedures Are Used Safely

- **Requirement:** Stored procedures do not concatenate user input into dynamic
  SQL, and parameters are passed safely.
- **Security Objective:** Stored procedures do not introduce injection.
- **Risk:** A stored procedure that builds dynamic SQL from user input is as
  vulnerable as a query that does the same.
- **Applicability:** Applies to every web application that uses stored procedures.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the stored procedures.
  2. Confirm that no dynamic SQL is built from user input.
  3. Confirm that parameters are passed safely.
- **Expected Result:** Stored procedures are safe.
- **Evidence:** The stored procedure code.
- **Remediation:** Remove string-concatenated dynamic SQL (`EXEC`, `EXECUTE IMMEDIATE`)
  inside stored procedures, using typed procedure parameters or parameterized execution
  APIs (`sp_executesql` with parameter bindings) instead.
- **References:** OWASP ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SQLI-005 NoSQL Queries Are Safe

- **Requirement:** NoSQL queries are constructed safely — using the driver's
  parameterized methods, and not concatenating user input into query objects.
- **Security Objective:** NoSQL injection is prevented.
- **Risk:** An application that builds NoSQL queries from user input allows an
  attacker to inject query operators — $gt, $ne, $where — and bypass
  authentication.
- **Applicability:** Applies to every web application that uses NoSQL.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the NoSQL database and driver.
  2. Review the query construction.
  3. Confirm that parameterized methods are used.
  4. Confirm that no user input is concatenated into query objects.
- **Expected Result:** NoSQL queries use typed, parameterized driver builders and reject injected
  query operators.
- **Evidence:** NoSQL data-access source code and negative test results showing operator-injection
  payloads (`$gt`, `$ne`, `$where`) are blocked.
- **Remediation:** Use typed driver query builders/filters, validate scalar input types
  (rejecting unexpected JSON objects carrying `$gt`, `$ne`, `$regex`, or `$where`
  operators), and disable server-side JavaScript query execution where unused.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>

### WEB-SQLI-006 LDAP Filters Are Safe

- **Requirement:** LDAP filters are constructed safely — using the directory
  server's escaping functions, and not concatenating user input.
- **Security Objective:** LDAP injection is prevented.
- **Risk:** An application that builds LDAP filters from user input allows an
  attacker to inject filter operators and bypass authentication or extract data.
- **Applicability:** Applies to every web application that uses LDAP.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the LDAP usage.
  2. Review the filter construction.
  3. Confirm that escaping functions are used.
  4. Confirm that no user input is concatenated.
- **Expected Result:** LDAP search filters escape all user-supplied input via directory SDK helpers
  without raw concatenation.
- **Evidence:** LDAP query construction source code and unit test results verifying special filter
  characters (`*`, `(`, `)`, `\`) are safely escaped.
- **Remediation:** Escape all user-supplied values in LDAP search filters (RFC 4515) and
  distinguished names (RFC 4514) using the directory SDK's escaping helpers, rejecting
  unescaped wildcards and control characters.
- **References:** OWASP ASVS v5.0.0, V1.2.6 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SQLI-007 XPath Queries Are Safe

- **Requirement:** XPath queries are constructed safely — using parameterized
  queries where supported, and not concatenating user input.
- **Security Objective:** XPath injection is prevented.
- **Risk:** An application that builds XPath queries from user input allows an
  attacker to inject XPath operators and extract data.
- **Applicability:** Applies to every web application that uses XPath.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the XPath usage.
  2. Review the query construction.
  3. Confirm that parameterized queries or escaping is used.
  4. Confirm that no user input is concatenated.
- **Expected Result:** XPath queries use parameterized APIs or strict escaping/allowlisting without
  raw input concatenation.
- **Evidence:** XPath evaluation source code and negative test results confirming XPath injection
  payloads fail to alter query logic.
- **Remediation:** Replace string-concatenated XPath expressions with precompiled,
  parameterized XPath APIs passing untrusted values as variables, or strictly escape and
  allowlist values when the runtime lacks parameterized XPath support.
- **References:** OWASP ASVS v5.0.0, V1.2.7 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-SQLI-008 Database Errors Are Not Exposed

- **Requirement:** Database errors are not exposed to the user, and the
  application returns a generic error message.
- **Security Objective:** An attacker cannot learn the database structure.
- **Risk:** An error message that reveals the SQL query or the database schema
  gives the attacker information they can use to craft an injection.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Trigger a database error.
  2. Confirm that the response is generic.
  3. Confirm that no SQL or schema information is exposed.
  4. Confirm that the error is logged.
- **Expected Result:** Database errors are not exposed.
- **Evidence:** The test result and the log entries.
- **Remediation:** Disable verbose database error output in production responses,
  return generic user-facing errors with a correlation ID, and record the full SQL error
  details solely in protected server-side application logs.
- **References:** NIST SP 800-53 Rev. 5, SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V16.5.1 — <https://asvs.owasp.org/>

### WEB-SQLI-009 Database Permissions Are Least Privilege

- **Requirement:** The application's database account has the minimum permissions
  required — no DDL, no administrative privileges, and no access to other
  databases.
- **Security Objective:** A compromised application cannot modify the database
  schema or access other data.
- **Risk:** A database account with excessive permissions allows an attacker who
  compromises the application to modify the schema, drop tables, or access other
  databases.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the database account used by the application.
  2. Confirm that it has only the required permissions.
  3. Confirm that it has no DDL or administrative privileges.
  4. Confirm that it cannot access other databases.
- **Expected Result:** Database permissions are least privilege.
- **Evidence:** The database permissions.
- **Remediation:** Configure the application database role with least-privilege
  `SELECT`/`INSERT`/`UPDATE`/`DELETE` rights scoped to required tables/views only, revoking
  DDL, admin/superuser, file I/O, shell-execution, and cross-database privileges.
- **References:** NIST SP 800-53 Rev. 5, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V13.2.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-SQLI-001 | Parameterized Queries Are Used | Required | NOT-TESTED | | | | |
| WEB-SQLI-002 | ORM Safety Is Verified | Required | NOT-TESTED | | | | |
| WEB-SQLI-003 | Input Is Validated Before Database Use | Required | NOT-TESTED | | | | |
| WEB-SQLI-004 | Stored Procedures Are Used Safely | Required | NOT-TESTED | | | | |
| WEB-SQLI-005 | NoSQL Queries Are Safe | Required | NOT-TESTED | | | | |
| WEB-SQLI-006 | LDAP Filters Are Safe | Required | NOT-TESTED | | | | |
| WEB-SQLI-007 | XPath Queries Are Safe | Required | NOT-TESTED | | | | |
| WEB-SQLI-008 | Database Errors Are Not Exposed | Required | NOT-TESTED | | | | |
| WEB-SQLI-009 | Database Permissions Are Least Privilege | Required | NOT-TESTED | | | | |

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
| Total controls | 9 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 9 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (Release 5.2.0) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
