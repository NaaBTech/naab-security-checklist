# Dynamic Application Security Testing (DAST) Checklist

**Checklist ID:** DEV-DAST
**Domain:** 09 · DevSecOps & Software Development Security
**Review State:** Draft / Authoring Complete
**Generated:** 2026-11-22
**Status:** Active

## Overview

Dynamic Application Security Testing (DAST) evaluates running software applications from an external, black-box perspective, analyzing
HTTP/S request and response behaviors without requiring access to underlying source code. By testing deployed applications in staging,
ephemeral test environments, or pre-production pipelines, DAST tools (such as OWASP ZAP, Burp Suite Enterprise, StackHawk, or Nuclei)
uncover runtime vulnerabilities—including server misconfigurations, authentication bypasses, broken object-level authorization, SQL
injection, cross-site scripting (XSS), insecure direct object references, and exposed sensitive headers—that only manifest when the
complete application stack, web server, and database interact.

Effective DevSecOps implementation demands that DAST evolves from an occasional, manual penetration testing activity into an automated,
continuous verification gate. Automated DAST pipelines must support authenticated scanning across modern session and token architectures,
ingest OpenAPI and GraphQL schemas to achieve comprehensive endpoint discovery, enforce non-destructive test profiles to protect data
integrity, and execute against isolated testing environments populated with synthetic data. Correlating runtime DAST findings with static
SAST and SCA results provides a holistic, verifiable assessment of application risk.

This checklist establishes mandatory security requirements for dynamic application security testing. Assessment procedures verify that
DAST runs automatically in staging pipelines, authenticated sessions are maintained during scans, API schemas guide automated fuzzing,
non-destructive test boundaries protect system state, quality gates block releases on verified flaws, test environments remain isolated
from production systems, and findings are correlated with static analysis results.

## Controls

### DEV-DAST-001 Automated Staging Pipeline DAST Integration

- **Requirement:** Dynamic Application Security Testing (DAST) scans MUST execute automatically in continuous deployment pipelines against
  dedicated, ephemeral staging or pre-production environments following successful build and deployment stages. Scans MUST evaluate the
  live application runtime prior to promoting releases into production environments.
- **Security Objective:** Detect runtime vulnerabilities, server misconfigurations, and environment-specific security defects before
  software is deployed to live production users.
- **Risk:** Relying solely on static code analysis misses runtime vulnerabilities resulting from web server misconfigurations, framework
  routing bugs, SSL/TLS negotiation weaknesses, and environment-specific variable overrides.
- **Applicability:** All web applications, APIs, and microservices with automated deployment pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD deployment workflow files (e.g., `.github/workflows/deploy-staging.yml`).
  2. Verify that an automated DAST scanning job (e.g., OWASP ZAP baseline or full scan) is triggered immediately following
     staging deployment.
  3. Verify that the DAST scan targets the staging URL and completes prior to production deployment promotion gates.
  4. Verify that DAST execution logs and vulnerability summary reports are generated and preserved as build artifacts.
- **Expected Result:** DAST executes automatically post-deployment in staging; results are archived as pipeline artifacts; promotion to
  production is dependent on passing DAST quality gates.
- **Evidence:** Pipeline deployment workflow definitions and DAST scan execution reports archived in CI/CD run artifacts.
- **Remediation:** Add an automated DAST step (using tools such as OWASP ZAP or StackHawk) to staging deployment pipelines. Configure the
  step to target the staging endpoint and execute before triggering production release approval.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, RA-5 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Web Security Testing Guide — <https://wstg.owasp.org/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-DAST-002 Authenticated Application and API Scanning

- **Requirement:** DAST scanning engines MUST be configured with valid authentication credentials, automated session management, and token
  refresh handlers (supporting OAuth2 flows, JWT bearer tokens, or session cookies) to enable comprehensive scanning of authenticated
  endpoints, protected views, and user-role-specific functionalities.
- **Security Objective:** Ensure dynamic security testing exercises protected business logic and authenticated endpoints rather than
  stopping at login forms and public unauthenticated entry points.
- **Risk:** Unauthenticated DAST scans only evaluate public login and registration pages, leaving the vast majority of an application's
  attack surface, business logic, and API operations completely untested.
- **Applicability:** All web applications and APIs requiring user or client authentication.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect DAST engine configuration files (e.g., ZAP automation context or StackHawk configuration YAML).
  2. Verify that authentication parameters (login scripts, token endpoints, or test user credentials) are configured.
  3. Verify that session verification and re-authentication mechanisms are defined to handle expired tokens during long-running scans.
  4. Inspect scan transcripts to confirm that HTTP requests to authenticated routes receive valid 200 OK responses rather than
     401 or 403 errors.
- **Expected Result:** DAST engine successfully logs in, acquires session tokens, refreshes credentials upon expiration, and scans
  protected routes under authenticated context.
- **Evidence:** DAST scanner authentication configuration blocks and HTTP traffic logs showing successful authenticated requests.
- **Remediation:** Configure authenticated scanning profiles in the DAST engine. Provide test accounts with designated roles and configure
  automated token exchange scripts to maintain authenticated sessions during scans.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, IA-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Web Security Testing Guide — <https://wstg.owasp.org/>

### DEV-DAST-003 OpenAPI and GraphQL Schema-Driven API Fuzzing

- **Requirement:** For RESTful APIs, microservices, and GraphQL services, DAST scanners MUST ingest formal machine-readable API
  specifications (OpenAPI/Swagger JSON/YAML or GraphQL schemas) to discover all endpoints, HTTP verbs, parameters, and query structures,
  executing automated payload fuzzing across the declared schema surface.
- **Security Objective:** Guarantee complete and systematic dynamic test coverage across modern headless APIs and microservices.
- **Risk:** Traditional web crawlers rely on HTML hyperlinks and cannot discover modern headless REST or GraphQL endpoints, resulting in
  near-zero dynamic test coverage for modern API architectures.
- **Applicability:** All RESTful APIs, microservice architectures, and GraphQL services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect DAST workflow definitions for API schema ingestion arguments (e.g., ZAP `-open-api` or GraphQL endpoint configurations).
  2. Verify that the OpenAPI specification URL or local file path is valid and up to date with the latest deployment commit.
  3. Review the DAST endpoint crawl tree to confirm that all operations defined in the OpenAPI/GraphQL schema were targeted.
  4. Confirm that the scanner injects security fuzzing payloads across path parameters, query strings, and JSON request bodies.
- **Expected Result:** DAST scanner parses API schema specifications; all declared routes and methods are fuzzed; fuzzing covers all
  request body parameters.
- **Evidence:** DAST crawl coverage report matching declared OpenAPI routes and test logs demonstrating parameter fuzzing.
- **Remediation:** Configure DAST tools with explicit OpenAPI/GraphQL schema input flags. Ensure schema generation is automated during the
  build step so that dynamic tests always reflect current API contracts.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  OWASP API Security Top 10 — <https://api-security.owasp.org/>;
  OWASP Web Security Testing Guide — <https://wstg.owasp.org/>

### DEV-DAST-004 Non-Destructive Scanning Boundaries

- **Requirement:** Automated DAST scan profiles MUST be configured to enforce non-destructive scanning boundaries in CI/CD pipelines.
  Scanners MUST be restricted from executing destructive HTTP methods (such as unconstrained `DELETE` operations or bulk update operations)
  against shared test resources, and MUST explicitly exclude administrative actions (such as account purge, tenant deletion, or
  password resets).
- **Security Objective:** Prevent dynamic security testing tools from corrupting test environments, locking service accounts, or triggering
  accidental data destruction.
- **Risk:** Unconstrained DAST fuzzing that invokes destructive endpoints or password reset workflows can corrupt staging databases,
  exhaust shared testing infrastructure, and invalidate test accounts mid-scan, aborting subsequent test suites.
- **Applicability:** All automated DAST workflows operating in continuous testing environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect DAST scanner URL exclude rules and method restriction configurations.
  2. Verify that dangerous administrative endpoints (e.g., `/admin/purge`, `/users/delete`, `/logout`) are included in scan exclude lists.
  3. Verify that rate limits or concurrency controls are applied to prevent denial-of-service on test environments.
  4. Review test environment logs post-scan to confirm that test databases remain functional and intact.
- **Expected Result:** Destructive endpoints and account deletion routes are explicitly excluded from automated fuzzing; scan completes
  without corrupting test data.
- **Evidence:** DAST exclusion lists in configuration files and post-scan test environment integrity verification logs.
- **Remediation:** Define URL regex exclude lists in DAST configurations covering destructive routes, bulk deletion endpoints, and logout
  handlers. Use dedicated, idempotent test accounts with scoped permissions.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Web Security Testing Guide — <https://wstg.owasp.org/>

### DEV-DAST-005 DAST Quality Gate and Vulnerability SLAs

- **Requirement:** Automated DAST pipeline executions MUST enforce verifiable quality gates. Discoveries of confirmed Critical or High
  severity runtime vulnerabilities (such as active SQL injection, unauthenticated command execution, or exposed administrative endpoints)
  MUST automatically fail the CI/CD pipeline and block production release. Confirmed findings MUST adhere to organizational remediation
  SLAs (Critical <= 7 days, High <= 30 days).
- **Security Objective:** Ensure that exploitable runtime vulnerabilities prevent software releases from proceeding into production.
- **Risk:** Treating DAST findings as advisory logs without automated release blocking allows proven, exploitable runtime vulnerabilities
  to be deployed directly to external threat actors.
- **Applicability:** All software release pipelines subject to automated DAST scanning.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review DAST scanner failure threshold parameters (e.g., `--fail-on-severity HIGH` or ZAP alert thresholds).
  2. Verify that confirmed high-severity vulnerabilities cause the CI/CD step to exit with a non-zero return code.
  3. Check the repository deployment gate configuration to confirm that a failing DAST check blocks release promotion.
  4. Verify that confirmed findings are exported to the vulnerability tracking system with assigned remediation SLA deadlines.
- **Expected Result:** DAST scanner fails the build upon identifying confirmed Critical/High vulnerabilities; deployment gates halt release;
  vulnerability tracking tickets are generated with mandatory SLAs.
- **Evidence:** DAST scanner configuration files, failed pipeline execution logs on simulated runtime findings, and tracking tickets.
- **Remediation:** Configure DAST pipeline steps to exit with failure status codes when Critical or High alerts are confirmed. Require
  security engineering sign-off on any release exception.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-11, CM-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-DAST-006 Test Environment Isolation and Data Mocking

- **Requirement:** Target environments subjected to DAST scanning MUST be completely isolated from production systems and production
  data. DAST targets MUST utilize synthetic mock data and simulated third-party integrations (e.g., sandbox payment gateways, mock SMS
  gateways) to prevent dynamic test payloads from triggering real-world external transactions, financial charges, or unintended
  notifications.
- **Security Objective:** Protect production systems, external third-party partners, and real customer data from unintended disruption
  or data leakage during dynamic vulnerability fuzzing.
- **Risk:** Pointing DAST fuzzers at environments connected to live payment processors, notification services, or shared production
  databases can trigger thousands of fraudulent transactions, spam real users, or incur significant financial costs.
- **Applicability:** All test, staging, and pre-production environments subjected to automated or manual DAST fuzzing.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect network architectures and environment variable configurations for DAST target environments.
  2. Verify that database connection strings point to isolated staging or ephemeral test databases containing only synthetic data.
  3. Verify that external service API keys (e.g., Stripe, Twilio, SendGrid) use test/sandbox keys or mock service stubs.
  4. Confirm that production customer records and personally identifiable information (PII) are not present in the test database.
- **Expected Result:** DAST targets operate with complete data and network isolation; third-party integrations use sandboxes or mocks;
  zero production data is present.
- **Evidence:** Environment configuration manifests, database seed scripts confirming synthetic data usage, and network boundary diagrams.
- **Remediation:** Reconfigure test and staging environments to use sandboxed third-party credentials and synthetic database seeding.
  Enforce network egress blocks preventing test environments from contacting production databases or live customer notification APIs.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SC-7, CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.4.1 — <https://asvs.owasp.org/>

### DEV-DAST-007 Correlation with SAST and SCA Findings

- **Requirement:** Organizations SHOULD ingest and correlate DAST runtime findings with static analysis (SAST) and dependency (SCA) findings
  within a unified Application Security Posture Management (ASPM) or vulnerability management platform. Runtime validation from DAST
  SHOULD be used to prioritize remediation of reachable code flaws and deprioritize theoretical unreachable vulnerabilities.
- **Security Objective:** Provide actionable risk contextualization and reduce remediation fatigue by verifying exploitability across
  runtime and static analysis perspectives.
- **Risk:** Treating SAST, SCA, and DAST as disconnected silos results in duplicate findings, inefficient triage, and wasted engineering
  effort spent remediating unreachable theoretical vulnerabilities while critical exploitable flaws remain unaddressed.
- **Applicability:** All enterprise software development organizations utilizing multi-scanner DevSecOps pipelines.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the centralized vulnerability management platform (e.g., DefectDojo, GitHub Advanced Security, or ASPM tool).
  2. Verify that DAST, SAST, and SCA scan reports are ingested into the centralized platform.
  3. Verify that findings affecting the same endpoint or component are correlated into single tracking entities.
  4. Review triage workflows to confirm that vulnerabilities confirmed by both SAST and DAST receive highest remediation priority.
- **Expected Result:** Multi-scanner findings are aggregated and deduplicated in a central platform; runtime exploitability accelerates
  remediation prioritization.
- **Evidence:** Centralized ASPM dashboard screenshots, unified vulnerability tracking records, and correlation rule configurations.
- **Remediation:** Deploy an open-source or commercial ASPM platform (such as DefectDojo). Configure automated CI/CD pipelines to export
  SARIF and scan results to the central platform for automated correlation.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, RA-5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>
