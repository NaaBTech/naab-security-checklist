# Web Application Architecture Security

## Metadata

- **Checklist ID:** WEB-ARCH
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

The architecture of a web application determines which security controls can be applied
and which cannot. A control that is added to an application whose architecture does not
support it is a control that is bypassed. This checklist states the requirements that
the architecture must satisfy before the other controls in this domain can be relied upon.

## 2. Scope

**In scope**

- The layered structure of the application
- The separation of concerns between layers
- Security by design in the architecture
- The reduction of the attack surface
- Secure defaults in the architecture
- Component isolation
- Trust boundaries in code
- Dependency isolation
- Architecture review

**Out of scope**

- The network path to the application — see
  [02 · Network Security](../02-network-security/index.md)
- The server that runs the application — see
  [03 · Server & OS Security](../03-server-os-security/index.md)
- The API surface — see
  [05 · API & Web Services Security](../05-api-web-services-security/index.md)

## 3. Applicability

Every control applies to every web application. An application that is a single-purpose
service records the controls its architecture cannot satisfy as not applicable with a
written justification.

## 4. Prerequisites

- **Access required:** the application's architecture documentation, the source code
  repository, the dependency manifest, and the deployment configuration.
- **Permissions:** read access to the source code and the deployment configuration.
- **Preparation:** record the application's framework, version, and deployment model.
- **Authorisation:** all verification procedures are passive.

### Verification safety

All controls are read-only. No control changes the application's configuration or
restarts a service.

## 5. Security Checklist

### WEB-ARCH-001 The Application Has a Documented Layered Architecture

- **Requirement:** The application is structured into distinct layers — presentation,
  business logic, data access, and integration — and the boundaries between the layers
  are documented and enforced by the code structure.
- **Security Objective:** A change in one layer does not bypass the security controls
  of another.
- **Risk:** An application without layer boundaries allows business logic to be invoked
  directly from the presentation layer, bypassing the authorisation and validation
  controls that the business layer is supposed to enforce.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the architecture documentation and the source code repository.
  2. Confirm that the code is organised into distinct layers, and that the layer
     boundaries are enforced by the package or module structure.
  3. Confirm that the presentation layer does not access the data layer directly, and
     that all data access passes through the business logic layer.
  4. Confirm that the architecture documentation describes the layers and their
     responsibilities.
- **Expected Result:** The application has a documented layered architecture with
  enforced boundaries.
- **Evidence:** The architecture documentation and the source code structure.
- **Remediation:** Refactor the application to enforce layer boundaries, and document
  the architecture. Where a full refactor is impractical, introduce an API layer that
  all presentation-layer access must pass through.
- **References:** OWASP ASVS v5.0.0, V15.1.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SA-8, Security and Privacy Engineering Principles —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-002 Security Controls Are Centralised, Not Scattered

- **Requirement:** The application's security controls — authentication, authorisation,
  input validation, output encoding, and logging — are implemented in centralised
  components that all code paths pass through, rather than being reimplemented in each
  feature.
- **Security Objective:** A security control that is implemented once is implemented
  correctly, and a control that is reimplemented is reimplemented inconsistently.
- **Risk:** Security controls that are scattered across the codebase are implemented
  inconsistently. One feature validates input and another does not; one feature checks
  authorisation and another trusts the caller. The gaps are invisible until they are
  exploited.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the security controls the application uses: authentication,
     authorisation, input validation, output encoding, and logging.
  2. For each control, confirm that it is implemented in a centralised component — a
     middleware, a filter, an interceptor, or a base class.
  3. Confirm that every code path that requires the control passes through the
     centralised component.
  4. Confirm that no feature reimplements the control independently.
- **Expected Result:** Every security control is centralised and all code paths pass
  through it.
- **Evidence:** The source code and the component inventory.
- **Remediation:** Introduce centralised components for each security control, and
  refactor the features to use them. Where a feature cannot be refactored, add a
  test that verifies the control is applied.
- **References:** OWASP ASVS v5.0.0, V15.1.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-003 The Application's Attack Surface Is Minimised

- **Requirement:** The application exposes only the endpoints, features, and
  capabilities that its role requires, and unused endpoints, debug routes, and
  development features are removed or disabled in production.
- **Security Objective:** The set of entry points an attacker can reach is known and
  bounded.
- **Risk:** Every endpoint is a potential entry point. Endpoints that are not used
  are not tested, and endpoints that are not tested are the ones that are
  vulnerable.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Obtain the application's route table and compare it against the documented
     feature set.
  2. Confirm that every route is required by a documented feature.
  3. Confirm that debug routes, development endpoints, and administrative interfaces
     are not present in the production build.
  4. Confirm that the route table is reviewed when a feature is added or removed.
- **Expected Result:** The application exposes only the endpoints its role requires.
- **Evidence:** The route table, the feature set, and the review record.
- **Remediation:** Remove unused endpoints and debug routes, and add a review of the
  route table to the release process.
- **References:** OWASP ASVS v5.0.0, V15.2.1 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-004 Secure Defaults Are Used Throughout the Application

- **Requirement:** The application's default configuration is the secure
  configuration, and a feature that is not explicitly enabled is disabled, and a
  permission that is not explicitly granted is denied.
- **Security Objective:** A misconfigured application is secure rather than insecure.
- **Risk:** An application whose defaults are permissive is one that is insecure
  whenever a configuration step is missed. The missed step is the common case.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the application's default configuration for each security-relevant
     setting.
  2. Confirm that the default is the secure value, and that enabling a feature
     requires an explicit action.
  3. Confirm that the default permission is deny, and that granting a permission
     requires an explicit action.
  4. Confirm that the defaults are documented and that a change to a default
     requires review.
- **Expected Result:** The application's defaults are secure.
- **Evidence:** The default configuration and the documentation.
- **Remediation:** Change the defaults to secure values, and document the change.
- **References:** OWASP ASVS v5.0.0, V15.2.2 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-005 Components Are Isolated From One Another

- **Requirement:** The application's components — modules, services, and
  microservices — are isolated so that a compromise of one component does not grant
  access to another, and the isolation is enforced by the runtime or the network
  rather than by convention.
- **Security Objective:** A compromised component is contained.
- **Risk:** Components that share a process, a database connection, or a credential
  are components that are compromised together. The isolation must be enforced by
  the platform, not by the code.
- **Applicability:** Applies to every web application with more than one component.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the application's components and the isolation between them.
  2. Confirm that the isolation is enforced by the runtime — separate processes,
     containers, or virtual machines — or by the network — separate segments with
     firewall rules.
  3. Confirm that components do not share credentials or database connections.
  4. Confirm that a compromise of one component is contained by the isolation.
- **Expected Result:** Components are isolated by the platform.
- **Evidence:** The deployment configuration and the network configuration.
- **Remediation:** Isolate the components by runtime or network, and remove shared
  credentials and connections.
- **References:** OWASP ASVS v5.0.0, V15.2.3 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-006 Trust Boundaries Are Defined in Code

- **Requirement:** The application defines its trust boundaries in code — the points
  where untrusted input enters, where data crosses a trust zone, and where output
  leaves — and the boundaries are enforced by the framework or the middleware.
- **Security Objective:** Untrusted data is identified and handled at the point of
  entry.
- **Risk:** An application that does not define its trust boundaries in code cannot
  enforce them. Input that is trusted in one path and untrusted in another is the
  source of injection vulnerabilities.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Identify the trust boundaries in the application: the HTTP request entry
     points, the deserialization points, the database query points, and the output
     points.
  2. Confirm that each boundary is enforced by the framework or the middleware, and
     that untrusted input is identified at the boundary.
  3. Confirm that the boundaries are documented and that new code paths are
     reviewed against them.
- **Expected Result:** Trust boundaries are defined and enforced in code.
- **Evidence:** The source code and the architecture documentation.
- **Remediation:** Define the trust boundaries in the framework or middleware, and
  document them.
- **References:** OWASP ASVS v5.0.0, V15.2.4 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SA-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-007 Dependencies Are Isolated and Pinned

- **Requirement:** The application's dependencies are pinned to specific versions,
  are isolated from one another, and are reviewed for vulnerabilities before they
  are introduced.
- **Security Objective:** A vulnerable dependency cannot be introduced without
  detection.
- **Risk:** Dependencies that are not pinned can change between builds, and
  dependencies that are not reviewed can introduce vulnerabilities that the
  application's own code does not contain.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the dependency manifest and that every dependency is pinned to a
     specific version.
  2. Confirm that a dependency review process exists, and that new dependencies are
     reviewed before they are merged.
  3. Confirm that the dependency scan runs in the build pipeline, and that a
     vulnerable dependency blocks the build.
  4. Confirm that the dependency inventory is maintained and reviewed.
- **Expected Result:** Dependencies are pinned, reviewed, and scanned.
- **Evidence:** The dependency manifest, the review process, and the scan
  configuration.
- **Remediation:** Pin the dependencies, add the review process, and add the scan to
  the pipeline.
- **References:** OWASP ASVS v5.0.0, V15.2.5 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SA-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-008 The Architecture Is Reviewed for Security

- **Requirement:** The application's architecture is reviewed for security before it
  is implemented, and the review is repeated when the architecture changes.
- **Security Objective:** Security is considered in the design, not only in the
  implementation.
- **Risk:** An architecture that is not reviewed for security is an architecture
  that contains security flaws that cannot be fixed by better code, because they are
  structural.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that an architecture review process exists, and that it includes a
     security review.
  2. Confirm that the security review is performed before implementation, and that
     it is repeated when the architecture changes.
  3. Confirm that the review produces a recorded outcome, and review the records.
  4. Confirm that the review covers the trust boundaries, the data flows, and the
     security controls.
- **Expected Result:** The architecture is reviewed for security before
  implementation and on change.
- **Evidence:** The review process and the review records.
- **Remediation:** Introduce a security architecture review, and add it to the
  design process.
- **References:** OWASP ASVS v5.0.0, V15.2.5 — <https://asvs.owasp.org/>; NIST SP
  800-53 Rev. 5, SA-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### WEB-ARCH-009 The Application Uses a Secure Development Lifecycle

- **Requirement:** The application is developed using a secure development lifecycle
  that includes threat modeling, secure coding standards, code review, security
  testing, and vulnerability management.
- **Security Objective:** Security is integrated into the development process.
- **Risk:** An application that is developed without a secure lifecycle accumulates
  security debt that is discovered only in production.
- **Applicability:** Applies to every web application.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm that a secure development lifecycle is documented.
  2. Confirm that it includes threat modeling, secure coding standards, code review,
     security testing, and vulnerability management.
  3. Confirm that the lifecycle is followed, and that deviations are recorded.
  4. Confirm that the lifecycle is reviewed and updated.
- **Expected Result:** A secure development lifecycle is documented and followed.
- **Evidence:** The lifecycle documentation and the compliance records.
- **Remediation:** Document the secure development lifecycle and integrate it into
  the development process.
- **References:** OWASP ASVS v5.0.0, V15.3.1 — <https://asvs.owasp.org/>; NIST SP
  800-218, Secure Software Development Framework —
  <https://csrc.nist.gov/pubs/sp/800/218/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| WEB-ARCH-001 | The Application Has a Documented Layered Architecture | Required | NOT-TESTED | | | | |
| WEB-ARCH-002 | Security Controls Are Centralised, Not Scattered | Required | NOT-TESTED | | | | |
| WEB-ARCH-003 | The Application's Attack Surface Is Minimised | Required | NOT-TESTED | | | | |
| WEB-ARCH-004 | Secure Defaults Are Used Throughout the Application | Required | NOT-TESTED | | | | |
| WEB-ARCH-005 | Components Are Isolated From One Another | Required | NOT-TESTED | | | | |
| WEB-ARCH-006 | Trust Boundaries Are Defined in Code | Required | NOT-TESTED | | | | |
| WEB-ARCH-007 | Dependencies Are Isolated and Pinned | Required | NOT-TESTED | | | | |
| WEB-ARCH-008 | The Architecture Is Reviewed for Security | Required | NOT-TESTED | | | | |
| WEB-ARCH-009 | The Application Uses a Secure Development Lifecycle | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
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
- NIST SP 800-218, _Secure Software Development Framework (SSDF) Version 1.1_ (2022) —
  <https://csrc.nist.gov/pubs/sp/800/218/final> — US Government public domain
- NIST SP 800-218A, _Secure Software Development Practices for Generative AI and Dual-Use
  Foundation Models_ (2024) — <https://csrc.nist.gov/pubs/sp/800/218/a/final> — US
  Government public domain
- OWASP ASVS v5.0.0 — <https://asvs.owasp.org/> — CC BY-SA 4.0
- OWASP Top 10:2025 — <https://top10.owasp.org/> — CC BY-SA 4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
