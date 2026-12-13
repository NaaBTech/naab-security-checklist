# Secure Coding Standards Checklist

## Metadata

- **Checklist ID:** DEV-CODING
- **Domain:** 09 · DevSecOps & Software Development Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-22
- **Last Reviewed:** 2026-11-22
- **Review Frequency:** Annual
- **Applicable Environments:** CI/CD pipelines, source repositories, build environments, and SDLC workflows
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Secure coding practices establish the baseline defense against exploitable software flaws by ensuring that
source code is written defensively from the outset. Guided by NIST SP 800-218 (SSDF v1.1, Practice PS.1.1 and
PW.5.1) and OWASP ASVS v5.0.0 (Chapter 15: Secure Coding and Architecture), secure coding requires software
engineers to employ safe language idioms, leverage memory-safe abstractions, avoid dangerous standard library
functions, implement strict parameterization, handle errors without disclosing internal implementation details,
and enforce safe concurrency primitives.

Relying solely on post-build testing or perimeter firewalls to compensate for insecure coding practices is
ineffective. Vulnerabilities such as buffer overflows, format string injections, type confusions, prototype
pollutions, race conditions, and unparameterized query constructions originate directly at the authoring
stage. When developers lack formal secure coding baselines, preventable design and syntax bugs inevitably
reach production runtimes, creating severe remote code execution, denial-of-service, and privilege escalation
vectors.

This checklist establishes mandatory controls for enforcing secure coding practices across all development
stacks. Assessment procedures verify that language-specific secure coding standards are codified and adopted,
memory safety guarantees are enforced through modern runtimes or strict bounds checks, cryptographic APIs
enforce approved algorithms and key sizes, data queries mandate complete parameterization, error handlers
suppress sensitive stack traces and state information, multithreaded logic prevents TOCTOU race conditions,
and automated compiler or linter rules ban dangerous legacy APIs.

## 2. Scope

**In scope**

- Mandatory Language-Specific Secure Coding Standards and Style Guides (`DEV-CODING-001`)
- Memory Safety and Array Bounds Checking Enforcement (`DEV-CODING-002`)
- Cryptographic Algorithm and API Implementation Standards (`DEV-CODING-003`)
- Parameterized Queries and Structured Data Marshaling (`DEV-CODING-004`)
- Error Handling and Sensitive Information Leakage Prevention in Source (`DEV-CODING-005`)
- Safe Concurrency, Atomic Operations, and TOCTOU Race Prevention (`DEV-CODING-006`)
- Deprecated, Unsafe, and Dangerous Function Banning via Linters (`DEV-CODING-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All software engineering teams and development repositories.
- All software components developed in C, C++, or low-level unmanaged code.
- All application codebases performing encryption, hashing, signing, or token generation.
- All application code interacting with databases, system shells, or structured query engines.
- All application controllers, API endpoints, and error handling middleware.
- All concurrent services, background processing workers, and financial transaction processors.
- All software codebases across all languages.

## 4. Prerequisites

- **Access required:** Read-only access to SCM repository settings, branch protection rules, CI/CD
  workflow YAML, SAST/SCA/DAST consoles, artifact registries, and SDLC policy artifacts.
- **Permissions:** Repository/organization security auditor and pipeline configuration read permissions.
- **Preparation:** Inventory in-scope repositories, CI runners, build pipelines, artifact feeds, and
  deployment gates before inspection.
- **Authorisation:** Verification must be performed with written authorization of engineering and
  DevSecOps leads; active DAST/exploit validation must run exclusively in non-production environments.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DEV-CODING-001 Mandatory Language-Specific Secure Coding Standards and Style Guides

- **Requirement:** Engineering organizations MUST establish, maintain, and enforce formal secure coding
  standards tailored to every programming language utilized in production (e.g., Python, Go, Rust, Java,
  TypeScript/JavaScript, C/C++, C#). Coding standards MUST specify safe language idioms, mandate safe standard
  library abstractions, prohibit dangerous patterns (such as dynamic code evaluation and insecure deserialization),
  and be enforced automatically via IDE extensions and pipeline linters.
- **Security Objective:** Provide developers with definitive, technology-tailored rules that prevent the
  introduction of common vulnerability patterns during code creation.
- **Risk:** Without explicit language-specific guidelines, developers rely on outdated idioms or insecure code
  snippets copied from internet forums, introducing preventable injection, deserialization, and memory flaws.
- **Applicability:** All software engineering teams and development repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repositories for active linter configurations enforcing secure coding style rules (e.g., ESLint,
     Ruff/Flake8, GolangCI-Lint, SpotBugs, Clippy):
     `find . -maxdepth 2 -name '.eslintrc*' -o -name 'ruff.toml' -o -name '.golangci.yml'`
  2. Verify that linter configurations activate security-specific rulesets (e.g. eslint-plugin-security,
     bandit, gosec, or cargo clippy security categories).
  3. Verify that CI build pipelines enforce linter checks and fail builds on unresolved security style violations:
     `grep -rn -E '(eslint|golangci-lint|ruff|clippy)' .github/workflows/`
- **Expected Result:** Language-specific secure coding rules are codified in repository configuration files;
  security linter plugins are enabled; CI builds strictly fail when security linter violations occur.
- **Evidence:** Repository linter configuration manifests (.eslintrc, ruff.toml, .golangci.yml) and CI lint stage logs.
- **Remediation:** Publish standardized linter configurations for each language stack. Integrate security linter
  plugins into root repository templates and configure pre-commit hooks and CI gates.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, SI-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.1.1 — <https://asvs.owasp.org/>

### DEV-CODING-002 Memory Safety and Array Bounds Checking Enforcement

- **Requirement:** New application development SHOULD utilize memory-safe programming languages (such as Rust,
  Go, Java, C#, or Python). Where unmanaged or systems programming languages (such as C or C++) are strictly
  required, source code MUST enforce explicit bounds checking on all buffer, string, and array operations.
  Production compilers MUST enable memory safety hardening flags (stack smashing protection, fortified sources,
  PIE/RELRO as applicable). AddressSanitizer is a testing/fuzzing instrument (CI builds) with large runtime
  overhead and fail-stop semantics — it MUST NOT be mandated in production binaries. Manual pointer arithmetic
  MUST be strictly prohibited.
- **Security Objective:** Prevent memory corruption vulnerabilities—including buffer overflows, use-after-free,
  and dangling pointers—that enable arbitrary remote code execution.
- **Risk:** Unmanaged memory manipulation allows attackers to overwrite return addresses, corrupt heap structures,
  and execute arbitrary payloads in application address spaces.
- **Applicability:** All software components developed in C, C++, or low-level unmanaged code.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect build configuration files (e.g., CMakeLists.txt, Makefile) for mandatory production compiler hardening
     flags: `grep -rn -E '(-fstack-protector-strong|-D_FORTIFY_SOURCE=2)' .`
     (AddressSanitizer flags are expected in CI/test builds, not production builds.)
  2. Audit source code for prohibited unsafe memory functions (such as strcpy, sprintf, gets, strcat):
     `grep -rn -E '\b(strcpy|sprintf|gets|strcat)\b' src/`
  3. Verify that zero prohibited memory manipulation functions exist without safe, bounds-checked alternatives
     (e.g., snprintf, std::string, or strlcpy where available). `strncpy` is not a safe alternative — it can leave
     the destination unterminated and is prohibited alongside the functions above.
- **Expected Result:** Compilers enforce stack protection and source fortification; unsafe legacy memory APIs
  are completely absent from code; bounds checks precede all pointer and array offsets.
- **Evidence:** Compiler flags in build scripts and source code static analysis reports confirming absence of
  banned memory manipulation primitives.
- **Remediation:** Replace unsafe C string functions with safe alternatives (snprintf, or strlcpy where the
  platform provides it — glibc since 2.38) or migrate critical unmanaged modules to memory-safe languages such as Rust.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V1.4.1 — <https://asvs.owasp.org/>

### DEV-CODING-003 Cryptographic Algorithm and API Implementation Standards

- **Requirement:** Source code MUST NOT implement custom cryptographic algorithms or proprietary encryption
  protocols. Cryptographic operations MUST utilize established, audited system libraries (such as OpenSSL,
  BoringSSL, libsodium, or standard runtime crypto modules). Code MUST enforce approved algorithms (AES-GCM-256,
  ChaCha20-Poly1305, RSA >= 3072, Ed25519, SHA-256/384/512) and cryptographically secure random number generators
  (CSPRNG), strictly prohibiting weak primitives (MD5, SHA-1, DES, RC4, ECB mode).
- **Security Objective:** Ensure cryptographic integrity, authenticity, and confidentiality through proven,
  hardened cryptographic primitives and safe API abstractions.
- **Risk:** Flawed custom cryptography or deprecated algorithms allow attackers to decrypt confidential payloads,
  forge authentication tokens, or execute known plaintext attacks.
- **Applicability:** All application codebases performing encryption, hashing, signing, or token generation.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan source code for deprecated or banned cryptographic primitives:
     `grep -rn -i -E '\b(md5|sha1|des|rc4|ecb)\b' src/`
  2. Verify that random number generation utilizes CSPRNG interfaces (such as crypto/rand, secrets, or os.urandom):
     `grep -rn -E '(Math\.random|random\.random|rand\(\))' src/`
  3. Verify that cryptographic key sizes meet the requirement's minimum security thresholds (AES >= 128,
     RSA >= 3072 for new keys — RSA-2048 provides only ~112 bits and does not meet the 128-bit floor above).
- **Expected Result:** Zero instances of weak hash or cipher algorithms exist in source; random generation utilizes
  approved CSPRNG interfaces exclusively; verified cryptographic libraries are imported.
- **Evidence:** Source code search transcripts and automated crypto linter rule evaluation reports.
- **Remediation:** Replace weak hash and cipher invocations with SHA-256 and AES-256-GCM. Replace standard pseudo-random
  generators (Math.random) with cryptographic random functions (crypto.getRandomValues).
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SC-12, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V11.2.1, V11.2.3,
  V11.3.2, V11.4.1 — <https://asvs.owasp.org/>

### DEV-CODING-004 Parameterized Queries and Structured Data Marshaling

- **Requirement:** All database interactions, operating system commands, LDAP queries, and XML/XPath evaluations
  MUST utilize parameterized interfaces, prepared statements, or object-relational mapping (ORM) frameworks. Source
  code MUST NOT construct database queries or operating system process arguments through dynamic string concatenation
  or template interpolation of untrusted input.
- **Security Objective:** Eliminate injection vulnerabilities by maintaining strict separation between executable
  code instructions and untrusted data arguments.
- **Risk:** Concatenating user input into query strings or shell executions allows attackers to alter command
  semantics, resulting in SQL injection, command execution, or full database takeover.
- **Applicability:** All application code interacting with databases, system shells, or structured query engines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Scan source code for dynamic query string concatenation or format string queries:
     `grep -rn -E '(execute\(.*%.*\)|query\(.*\+.*\)|raw\(.*\$\{.*\))' src/`
  2. Scan for shell command invocations with unquoted or concatenated arguments (such as exec, system, popen):
     `grep -rn -E '\b(child_process\.exec|os\.system|Runtime\.getRuntime\(\)\.exec)\b' src/`
  3. Verify that all SQL queries use bind variables or ORM parameter abstractions.
- **Expected Result:** Database queries utilize prepared statements with bind parameters; OS process execution uses
  argument arrays without invoking shell interpreters.
- **Evidence:** Source code search outputs and SAST parameterization check transcripts.
- **Remediation:** Refactor dynamic queries into parameterized prepared statements. Replace shell execution calls
  (exec) with structured array execution (execFile, spawn) with shell interpreters disabled.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V1.2.4 — <https://asvs.owasp.org/>

### DEV-CODING-005 Error Handling and Sensitive Information Leakage Prevention in Source

- **Requirement:** Application source code MUST implement centralized, defensive error handling routines. Catch
  blocks and exception handlers MUST log detailed diagnostic information to secure internal logs but MUST return
  generic, sanitized error messages to external callers. Code MUST NOT expose stack traces, database schema details,
  internal server hostnames, or environment variables to client responses.
- **Security Objective:** Prevent information leakage that facilitates attacker reconnaissance and exploit targeting.
- **Risk:** Exposing stack traces and exception messages reveals internal library versions, database table names,
  and code logic paths, drastically reducing attacker effort to construct working exploits.
- **Applicability:** All application controllers, API endpoints, and error handling middleware.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect error handling middleware and controllers for default exception serialization:
     `grep -rn -E '(res\.send\(err\)|res\.json\(err\)|printStackTrace\(\))' src/`
  2. Verify that global error filters catch all unhandled exceptions and return standardized error objects.
  3. Test API error responses by submitting malformed payloads and verifying that returned bodies omit stack traces:
     `curl -s -X POST https://<api-endpoint>/test -d 'invalid' | grep -i 'trace'`
- **Expected Result:** Global error handling middleware catches exceptions; responses return sanitized generic
  messages (e.g., Internal Server Error with correlation ID); zero stack traces reach client responses.
- **Evidence:** Source code middleware definitions and HTTP response transcripts demonstrating sanitized error outputs.
- **Remediation:** Remove direct printStackTrace and error object reflection from controllers. Implement centralized
  exception filter middleware returning standardized, opaque error envelopes.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SI-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; OWASP ASVS v5.0.0, V16.2.5, V16.5.1 —
  <https://asvs.owasp.org/>

### DEV-CODING-006 Safe Concurrency, Atomic Operations, and TOCTOU Race Prevention

- **Requirement:** Multithreaded, concurrent, and asynchronous code MUST utilize thread-safe data types and atomic
  synchronization primitives (such as mutexes, semaphores, or atomic variables) when accessing shared mutable state.
  Code MUST NOT perform separate non-atomic state validation and resource access (Time-of-Check to Time-of-Use, TOCTOU)
  on files, user balances, or access tokens.
- **Security Objective:** Eliminate race conditions, data corruption, and authorization bypasses in concurrent systems.
- **Risk:** TOCTOU flaws and uncoordinated shared state access allow attackers to manipulate resource states between
  the validation check and the operational action, enabling double-spending, privilege escalation, or unauthorized writes.
- **Applicability:** All concurrent services, background processing workers, and financial transaction processors.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect shared mutable collections in multithreaded services to verify synchronization locking or concurrent types:
     `grep -rn -E '(static.*Map|static.*List|global.*dict)' src/`
  2. Scan file access routines for check-then-open anti-patterns (e.g., access() followed by open()):
     `grep -rn -B 2 -A 2 -E '\b(open|fopen|unlink)\b' src/ | grep -E '\b(access|stat)\b'`
  3. Verify that database state transitions utilize atomic updates, transactions with appropriate isolation levels, or
     optimistic locking mechanisms (version columns).
- **Expected Result:** Shared state access enforces thread safety; file operations use atomic flags (e.g. O_EXCL, O_CREAT);
  database transactions enforce atomic updates.
- **Evidence:** Code review records, linter race detector reports (e.g. 'go test -race'), and transaction logic extracts.
- **Remediation:** Replace non-thread-safe data structures with concurrent equivalents. Wrap state checks and operations
  into single atomic database transactions or lock-protected blocks.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-8, SI-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V15.4.1 — <https://asvs.owasp.org/>

### DEV-CODING-007 Deprecated, Unsafe, and Dangerous Function Banning via Linters

- **Requirement:** Development pipelines MUST configure static analysis linters to identify and block the use of
  deprecated, obsolete, or inherently unsafe language functions and APIs. Banned functions MUST include dynamic code
  evaluation (eval, Function constructor), dangerous reflection, insecure deserialization (pickle.loads, yaml.load without
  SafeLoader, Java ObjectInputStream without Look-Ahead Object Filtering), and unvalidated XML external entity parsing.
- **Security Objective:** Programmatically eradicate inherently hazardous coding primitives that cannot be made safe
  through parameter validation.
- **Risk:** Banned functions frequently offer direct exploit primitives: insecure deserialization yields arbitrary code
  execution, eval permits immediate remote code injection, and default XML parsers trigger XXE file disclosure.
- **Applicability:** All software codebases across all languages.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repository linter rules for banned API lists (e.g., ESLint no-eval, Bandit B301/B307/B506, Semgrep rules):
     `grep -rn -E '(no-eval|no-implied-eval|B301|B506)' .eslintrc* ruff.toml 2>/dev/null`
  2. Scan source code for prohibited dynamic execution functions:
     `grep -rn -E '\b(eval\(|yaml\.load\(.*Loader=Loader|pickle\.loads\()\b' src/`
  3. Verify that any discovered usage of banned functions triggers an immediate build failure in CI.
- **Expected Result:** Banned API rules are active in pipeline linters; dangerous primitives are absent from codebase;
  builds fail if banned functions are introduced.
- **Evidence:** Linter rule configuration files and automated build scan results.
- **Remediation:** Replace eval with structured JSON parsing. Replace unsafe deserialization with typed serializers
  (e.g., protocol buffers, JSON). Configure linters to enforce strict prohibition on banned APIs.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, SI-16 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V1.3.2 — <https://asvs.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-CODING-001 | Mandatory Language-Specific Secure Coding Standards and Style Guides | Required | NOT-TESTED | | | | |
| DEV-CODING-002 | Memory Safety and Array Bounds Checking Enforcement | Required | NOT-TESTED | | | | |
| DEV-CODING-003 | Cryptographic Algorithm and API Implementation Standards | Required | NOT-TESTED | | | | |
| DEV-CODING-004 | Parameterized Queries and Structured Data Marshaling | Required | NOT-TESTED | | | | |
| DEV-CODING-005 | Error Handling and Sensitive Information Leakage Prevention in Source | Required | NOT-TESTED | | | | |
| DEV-CODING-006 | Safe Concurrency, Atomic Operations, and TOCTOU Race Prevention | Required | NOT-TESTED | | | | |
| DEV-CODING-007 | Deprecated, Unsafe, and Dangerous Function Banning via Linters | Required | NOT-TESTED | | | | |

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
| Total controls | 7 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 7 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
platforms, and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
