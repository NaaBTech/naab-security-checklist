# Web Command and Template Injection

## Metadata

- **Checklist ID:** WEB-CMDTEMPL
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

Command injection allows an attacker to execute arbitrary commands on the server.
Template injection allows an attacker to execute arbitrary code in the template
engine. Expression language injection allows an attacker to execute arbitrary
expressions. All three are injection vulnerabilities, and all three are prevented by
the same principle: never pass user input to an interpreter. This checklist states
the requirements.

## 2. Scope

**In scope**

- Command execution avoidance
- Input validation for OS commands
- Safe APIs
- Template engine safety
- Sandboxed template evaluation
- Expression language injection prevention
- Expression evaluation safety
- Command injection testing

**Out of scope**

- General input validation — see
  [Web Input Validation](web-input-validation.md)
- SQL injection — see
  [Web SQL Injection Prevention](web-sql-injection-prevention.md)

## 3. Applicability

Every control applies to every web application.

## 4. Prerequisites

- **Access required:** the application's source code.
- **Permissions:** read access to the source code.
- **Preparation:** record the template engine and command execution points.
- **Authorisation:** mostly passive source review; the template-syntax tests in
  individual controls are active and require authorisation and test accounts.

### Verification safety

Source review is read-only. Active tests (submitting template/command syntax in
test inputs) MUST be performed only with authorisation, against test accounts,
and in a test/staging environment where supported.

## 5. Security Checklist

### WEB-CMDTEMPL-001 Command Execution Is Avoided

- **Requirement:** The application does not execute operating system commands
  based on user input, and avoids command execution where possible.
- **Security Objective:** No user input reaches a shell.
- **Risk:** An application that executes commands based on user input allows an
  attacker to execute arbitrary commands. The command is the injection.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the source code for command execution functions.
  2. Confirm that none take user input.
  3. Confirm that command execution is avoided where possible.
- **Expected Result:** Command execution is avoided.
- **Evidence:** Codebase search/SAST scan results confirming absence of shell-execution calls on
  untrusted input, or sandbox isolation configuration where execution is required.
- **Remediation:** Replace OS command invocations with native language or library APIs;
  where unavoidable, isolate execution inside a minimal, unprivileged container/sandbox
  with strict resource limits, read-only filesystem, and no egress network access.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.5, V1.3.2 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-002 Input Is Validated for OS Commands

- **Requirement:** Where command execution cannot be avoided, input is validated
  against an allowlist before it is used in a command.
- **Security Objective:** Only known-good input reaches a command.
- **Risk:** An application that does not validate input before command execution
  allows an attacker to inject command separators and additional commands.
- **Applicability:** Applies to every web application that executes commands.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the command execution points.
  2. Confirm that input is validated against an allowlist.
  3. Confirm that the validation is enforced server-side.
  4. Test with command separators.
- **Expected Result:** Input is validated for OS commands.
- **Evidence:** The source code and the test result.
- **Remediation:** Validate every dynamic command argument against a strict server-side
  allowlist of exact values or constrained characters (never relying on blocklists alone),
  and reject unexpected lengths, control characters, or path traversal sequences.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.5 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-003 Safe APIs Are Used

- **Requirement:** The application uses safe APIs that do not invoke a shell, and
  does not use functions that pass user input to a shell.
- **Security Objective:** User input never reaches a shell interpreter.
- **Risk:** An application that uses a shell function — system, exec, or
  equivalent — passes user input to a shell interpreter. The interpreter
  interprets metacharacters.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Search the source code for shell functions.
  2. Confirm that none take user input.
  3. Confirm that safe APIs are used instead.
- **Expected Result:** Only parameterized, non-shell process execution APIs are used wherever
  external commands are invoked.
- **Evidence:** Relevant process-invocation source code and SAST rule output confirming
  shell-invoking functions (`system`, `shell=True`, `exec`) are absent.
- **Remediation:** Replace shell-invoking calls (`system()`, `shell=True`, `exec()`)
  with parameterized process APIs passing explicit argument arrays (`execFile`,
  `subprocess.run(..., shell=False)`) so input cannot be interpreted by a shell parser.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.5, V1.3.2, V1.3.3 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-004 Template Engines Are Used Safely

- **Requirement:** The application uses template engines safely — user input is
  never used as template source, and auto-escaping is enabled for values rendered
  into templates. Auto-escaping alone does not prevent server-side template
  injection: if an attacker controls the template string itself, directives such
  as `{{7*7}}` are parsed and executed by the engine before any escaping applies.
- **Security Objective:** User input cannot become template code.
- **Risk:** An application that renders user input as a template allows an attacker
  to inject template directives. The directives are executed by the engine,
  regardless of output escaping settings.
- **Applicability:** Applies to every web application that uses templates.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the template engine and every place a template string is constructed.
  2. Confirm that no user input reaches the template _source_ (only fixed,
     developer-authored templates are compiled); dynamic template construction
     from untrusted input is absent or sanitised to a safe subset.
  3. Confirm that auto-escaping of rendered values is enabled.
  4. Test with template syntax in user-supplied _values_ (they must render as
     inert text) — a passing auto-escape test never substitutes for step 2.
- **Expected Result:** Template engines are used safely: fixed developer-authored
  templates only, user values escaped, no user-controlled template source.
- **Evidence:** The source code and the test result.
- **Remediation:** Remove every path where user input becomes template source;
  compile only fixed templates, enable auto-escaping for rendered values, and
  sandbox any unavoidable dynamic templating (see WEB-CMDTEMPL-005).
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.3.7 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-005 Template Evaluation Is Sandboxed

- **Requirement:** Where user-controlled templates are unavoidable, evaluation is
  sandboxed — with restricted functions, no file access, and no network access.
- **Security Objective:** A user-controlled template cannot escape the sandbox.
- **Risk:** A sandboxed template that is not properly sandboxed allows an attacker
  to escape and execute arbitrary code.
- **Applicability:** Applies to every web application that allows user-controlled
  templates.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the sandbox.
  2. Confirm that it restricts functions, file access, and network access.
  3. Attempt to escape the sandbox.
  4. Confirm that the escape is prevented.
- **Expected Result:** Template evaluation is sandboxed.
- **Evidence:** The source code and the test result.
- **Remediation:** Avoid compiling user-supplied template strings; if required, render
  logic-less templates (such as Mustache) or strict sandboxes (e.g. Jinja2
  `SandboxedEnvironment`) disabling filesystem, network, reflection, and unsafe globals.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.3.5, V1.3.7 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-006 Expression Language Injection Is Prevented

- **Requirement:** The application prevents expression language injection — user
  input is not evaluated as an expression.
- **Security Objective:** User input cannot be evaluated as code.
- **Risk:** An application that evaluates user input as an expression — in Spring
  EL, OGNL, or similar — allows an attacker to execute arbitrary code.
- **Applicability:** Applies to every web application that uses expression
  languages.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the expression language in use.
  2. Confirm that user input is not evaluated as an expression.
  3. Test with expression syntax in user input.
  4. Confirm that the input is treated as data.
- **Expected Result:** Expression language injection is prevented.
- **Evidence:** The source code and the test result.
- **Remediation:** Never pass untrusted input into `eval()`, SpEL, OGNL, MVEL, or
  equivalent expression evaluators; treat user values strictly as typed data parameters
  and replace dynamic rules with structured AST/allowlist operators.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.3.2, V1.3.7 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-007 Expression Evaluation Is Safe

- **Requirement:** Where expression evaluation is required, it is performed in a
  sandboxed environment with restricted functions.
- **Security Objective:** An evaluated expression cannot escape the sandbox.
- **Risk:** An expression evaluated without a sandbox can access the runtime and
  execute arbitrary code.
- **Applicability:** Applies to every web application that evaluates expressions.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the expression evaluation points.
  2. Confirm that evaluation is sandboxed.
  3. Attempt to escape the sandbox.
  4. Confirm that the escape is prevented.
- **Expected Result:** Expression evaluation is safe.
- **Evidence:** The source code and the test result.
- **Remediation:** Restrict dynamic expression evaluation to an isolated, allowlist-based
  evaluator with disabled reflection/type instantiation, bounded memory and CPU execution
  timeouts, and no OS, file, or network access.
- **References:** NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.3.2, V1.3.7 — <https://asvs.owasp.org/>

### WEB-CMDTEMPL-008 Command Injection Is Tested

- **Requirement:** The application is tested for command injection, template
  injection, and expression language injection, and the tests are automated and
  run in the pipeline.
- **Security Objective:** Injection weaknesses are found before production.
- **Risk:** Injection that is not tested is injection that is assumed to be absent.
  The assumption is tested in production, by an attacker.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that injection tests exist.
  2. Confirm that they cover command, template, and EL injection.
  3. Confirm that they run in the pipeline.
  4. Confirm that a failure blocks the build.
- **Expected Result:** Injection is tested in the pipeline.
- **Evidence:** The test suite and the pipeline configuration.
- **Remediation:** Add SAST rules flagging shell/template/expression sinks and automated
  DAST/integration test cases with OS command, SSTI, and EL payloads in CI, configured to
  block merges on confirmed findings.
- **References:** NIST SP 800-53 Rev. 5, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP
  ASVS v5.0.0, V1.2.5, V1.3.7 — <https://asvs.owasp.org/>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-CMDTEMPL-001 | Command Execution Is Avoided | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-002 | Input Is Validated for OS Commands | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-003 | Safe APIs Are Used | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-004 | Template Engines Are Used Safely | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-005 | Template Evaluation Is Sandboxed | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-006 | Expression Language Injection Is Prevented | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-007 | Expression Evaluation Is Safe | Required | NOT-TESTED | | | | |
| WEB-CMDTEMPL-008 | Command Injection Is Tested | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 8 / 0 |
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
