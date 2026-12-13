# Release and Deployment Security Checklist

## Metadata

- **Checklist ID:** DEV-RELEASE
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

The release and deployment phase represents the final, decisive transition where software artifacts are promoted from build pipelines into
live operational environments. If security controls and verification gates are weak or bypassable at this junction, unvetted binaries,
untested configurations, or malicious compromises introduced upstream can be deployed directly into production, causing immediate
outages or catastrophic security breaches. Implementing robust deployment security ensures that only validated, cryptographically
attested, and authorized software runs in production infrastructure.

Securing releases requires establishing policy-driven deployment admission, automated progressive rollouts, strict separation of duties,
post-deployment runtime verification, and proven rollback mechanisms. Continuous deployment engines and admission controllers must enforce
binary authorization rules, validating that software artifacts possess valid cryptographic signatures, approved vulnerability scan
attestations, and passing test records before deployment manifests are applied. Furthermore, production deployments must follow staged
canary or blue/green patterns with automated error rollbacks, while emergency hotfixes remain subject to retrospective audits. Aligning
deployment controls with NIST SP 800-218 (SSDF Practice PS.1) and CIS benchmarks guarantees production integrity.

This checklist establishes mandatory security controls for release governance and deployment automation. Assessment procedures verify that
binary authorization gates validate artifact signatures, progressive deployment strategies minimize blast radiuses, separation of duties
governs deployment authorization, post-deployment health checks verify runtime integrity, emergency hotfix procedures maintain compliance,
release activities are permanently audited, and automated rollback capabilities are verified through regular testing.

## 2. Scope

**In scope**

- Binary Authorization and Policy Enforcement at Deployment (`DEV-RELEASE-001`)
- Automated Multi-Stage Deployment Gates (`DEV-RELEASE-002`)
- Separation of Duties in Deployment Authorization (`DEV-RELEASE-003`)
- Automated Post-Deployment Health and Integrity Verification (`DEV-RELEASE-004`)
- Emergency Hotfix Governance and Retrospective Compliance (`DEV-RELEASE-005`)
- Deployment Auditability and Immutable Release Logging (`DEV-RELEASE-006`)
- Automated and Tested Release Rollback Mechanisms (`DEV-RELEASE-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All production deployment environments, Kubernetes clusters, and cloud compute platforms.
- All production software deployments and microservice updates.
- All production deployment environments and sensitive cloud infrastructure.
- All production releases across web services, APIs, and microservices.
- All production software engineering teams and emergency operational response workflows.
- All deployment tools, CD orchestrators, and production environments.
- All automated deployment pipelines targeting production infrastructure.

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

### DEV-RELEASE-001 Binary Authorization and Policy Enforcement at Deployment

- **Requirement:** Deployment engines, Kubernetes admission controllers, and cloud deployment pipelines MUST enforce binary authorization
  policies that cryptographically verify software artifacts prior to deployment into production. Deployment targets MUST validate that
  artifacts possess valid cryptographic signatures from approved build pipelines, passing vulnerability scan attestations, and valid SBOMs,
  rejecting any unsigned, unvetted, or tampered images.
- **Security Objective:** Guarantee that only authorized, verified, and policy-compliant software artifacts can execute within production
  environments.
- **Risk:** Without binary authorization, anyone with deployment privileges or compromised pipeline credentials can deploy unapproved,
  vulnerable, or malicious third-party container images directly to production clusters.
- **Applicability:** All production deployment environments, Kubernetes clusters, and cloud compute platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect deployment admission control configurations (e.g., Kubernetes ValidatingAdmissionPolicy, Kyverno,
     or Google Binary Authorization).
  2. Verify that admission policies require valid Cosign or Notary signatures from the organization's release engineering key.
  3. Verify that policies require attached attestations for passing vulnerability scans and approved SBOMs.
  4. Attempt to deploy an unsigned container image or an image signed with an untrusted test key; verify that the admission controller
     rejects the deployment request with a policy denial.
- **Expected Result:** Binary authorization policy enforces signature and attestation requirements; unsigned or non-compliant images are
  rejected at admission time.
- **Evidence:** Admission controller policy manifests, enforcement logs, and rejection transcripts from unauthorized deployment attempts.
- **Remediation:** Deploy binary authorization admission controllers (such as Kyverno, Sigstore Policy Controller, or native Kubernetes
  ValidatingAdmissionPolicy). Configure policies to block deployments lacking valid release signatures.
- **References:** Sigstore Documentation — <https://docs.sigstore.dev/>;
  NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SI-7, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  SLSA v1.0 — <https://slsa.dev/spec/v1.0/>

### DEV-RELEASE-002 Automated Multi-Stage Deployment Gates

- **Requirement:** Deployments to production environments MUST follow progressive rollout strategies (such as canary deployments, blue/green
  switches, or phased ring deployments) controlled by automated health metrics. Deployment pipelines MUST monitor application error
  rates, latency spikes, and HTTP 5xx responses, automatically halting the rollout and triggering automated rollback if error thresholds
  are exceeded.
- **Security Objective:** Minimize the blast radius of unexpected runtime bugs, configuration failures, or security regressions introduced
  during deployment.
- **Risk:** Deploying changes instantaneously across an entire production fleet without progressive stages causes immediate global outages
  and prolonged downtime whenever an unvetted defect or configuration error is introduced.
- **Applicability:** All production software deployments and microservice updates.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review deployment pipeline configurations (e.g., Argo Rollouts, Flagger, or cloud deployment manager workflows).
  2. Verify that progressive delivery rules route a small initial percentage of traffic (e.g., 5 to 10 percent) to canary instances.
  3. Verify that automated metric analysis queries Prometheus/Datadog metrics (e.g., error rate < 0.5%, P99 latency within thresholds).
  4. Verify that metric failures trigger automated rollback and abort the promotion process without requiring manual intervention.
- **Expected Result:** Rollouts execute progressively; automated health analysis evaluates live performance; abnormal error rates trigger
  immediate, automated rollbacks.
- **Evidence:** Deployment rollout configurations, automated canary analysis rules, and simulated failure rollback transcripts.
- **Remediation:** Implement progressive deployment controllers (such as Argo Rollouts or Flagger). Define objective health metrics that
  automatically abort promotions and restore prior release baselines upon anomalies.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CP-2, SI-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-RELEASE-003 Separation of Duties in Deployment Authorization

- **Requirement:** Organizations MUST enforce strict separation of duties regarding production release authorization. Individual developers
  and code authors MUST be technically prevented from unilaterally deploying their own changes to production. Promotion to production
  MUST require explicit multi-party authorization from designated release managers, operations leads, or security representatives.
- **Security Objective:** Enforce four-eyes governance and dual authorization over production deployments, preventing unilateral rogue
  releases and internal fraud.
- **Risk:** Without separation of duties, a single rogue, disgruntled, or compromised developer can write code, approve the pull request,
  and deploy directly to production, bypassing all organizational oversight.
- **Applicability:** All production deployment environments and sensitive cloud infrastructure.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query repository deployment environment protection settings via API:
     `curl -s -H "Authorization: token <token>" https://<vcs-api-endpoint>/repos/<org>/<repo>/environments/production`
  2. Verify that 'required_reviewers' specifies authorized release managers or operations teams.
  3. Verify that the user who committed the code or opened the pull request cannot act as the sole approver for the deployment.
  4. Attempt to trigger and approve a production deployment using the author identity; verify that the platform blocks self-authorization.
- **Expected Result:** Production deployments require independent reviewer approval; self-authorization is technically prohibited;
  dual authorization is enforced by deployment environments.
- **Evidence:** VCS environment protection API responses and deployment approval timeline records.
- **Remediation:** Configure environment protection rules in repository settings requiring approval from designated release managers.
  Enable `Prevent self-review` on deployment environments.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AC-3, AC-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-RELEASE-004 Automated Post-Deployment Health and Integrity Verification

- **Requirement:** Following deployment execution, automated verification scripts MUST perform post-deployment health checks and runtime
  integrity audits. Checks MUST verify that running container image digests match the approved release manifest, database schema
  migrations executed successfully, TLS certificates and security headers are properly bound, and smoke test synthetic transactions pass.
- **Security Objective:** Validate that the deployed release is healthy, correctly configured, and functioning as intended before release
  workflows complete and traffic shifts fully to the new version.
- **Risk:** Deployments can appear successful in CI while the running application enters a crash-loop state, fails to connect to databases,
  or serves broken security configurations to end users.
- **Applicability:** All production releases across web services, APIs, and microservices.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect post-deployment pipeline steps for automated smoke tests and health verification commands.
  2. Query running container pods or instances via API to verify that live image digests match the approved release digest.
  3. Execute automated HTTP health checks verifying TLS handshake parameters, HTTP status 200 responses, and expected security headers.
  4. Confirm that failure of post-deployment verification initiates automated rollback and issues an alert.
- **Expected Result:** Post-deployment smoke tests execute automatically; live image digests match release manifests; TLS and health
  checks validate runtime integrity.
- **Evidence:** Pipeline post-deployment verification step execution logs and smoke test reporting outputs.
- **Remediation:** Add automated post-deployment validation steps in CI/CD release workflows. Execute curl or Playwright smoke tests to
  verify application health before marking deployments successful.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>; NIST SP 800-53 Rev. 5,
  SI-2, CA-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DEV-RELEASE-005 Emergency Hotfix Governance and Retrospective Compliance

- **Requirement:** Organizations MUST maintain a formal emergency hotfix procedure for deploying urgent security patches or restoring
  critical service outages. While hotfix workflows MAY utilize expedited approval gates, they MUST NOT bypass commit signing, automated
  build provenance, or immutable audit logging. Every emergency hotfix MUST undergo mandatory retrospective security review within 48 hours.
- **Security Objective:** Provide an expedited deployment path for critical incidents while preserving traceability and enforcing
  mandatory post-incident security compliance.
- **Risk:** Uncontrolled emergency hotfix bypasses allow engineers to deploy completely untested, unreviewed code directly to production,
  frequently introducing secondary vulnerabilities or destabilizing critical infrastructure.
- **Applicability:** All production software engineering teams and emergency operational response workflows.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review organizational emergency change management policies and expedited hotfix runbooks.
  2. Verify that hotfix deployment pipelines enforce commit signing, automated build generation, and immutable audit logging.
  3. Inspect recent emergency hotfix deployment records from the preceding 12 months.
  4. Confirm that every emergency release was followed by a documented retrospective review and AppSec audit within 48 hours.
- **Expected Result:** Hotfix procedures provide expedited deployment without disabling audit logging or cryptographic signing;
  retrospective reviews are documented within 48 hours.
- **Evidence:** Documented hotfix policy, deployment audit logs for emergency changes, and completed retrospective review reports.
- **Remediation:** Establish a dedicated hotfix branch workflow (e.g., `hotfix/*`) with designated on-call approvers. Mandate an automated
  ticketing rule requiring AppSec retrospective sign-off within 48 hours of hotfix deployment.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, CP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-RELEASE-006 Deployment Auditability and Immutable Release Logging

- **Requirement:** All release and deployment actions MUST generate immutable, tamper-evident audit records. Audit logs MUST capture the
  deploying actor identity, triggering pull request or commit SHA, release tag, artifact digest, target environment, approval timestamps,
  and deployment outcome. Audit logs MUST be streamed to a centralized SIEM and retained for at least 365 days.
- **Security Objective:** Guarantee comprehensive, non-repudiable audit evidence for all production modifications to satisfy regulatory
  audits and support forensic investigations.
- **Risk:** Missing or mutable deployment logs prevent organizations from determining what version was active during a security breach,
  who authorized a compromised release, or which components were impacted.
- **Applicability:** All deployment tools, CD orchestrators, and production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query deployment API or CI/CD platform audit log feeds for recent release events. (GitHub's organization audit
     log has no `action:environment.deploy` event — its environment category covers protection-rule/secret/variable/
     delete actions — so deployment evidence must come from the deployment provider's own audit trail or streamed
     deployment webhooks, not from that query.)
  2. Verify that log entries record the user identity, commit SHA, environment name, and timestamp.
  3. Verify that deployment event streaming is active, exporting logs to a centralized, write-once log archive.
  4. Confirm that the _archive_ retention enforces at least 365 days. (Platform audit logs themselves are typically
     retained online far shorter — for example GitHub retains audit-log events 180 days — so the 365-day evidence is
     the exported archive's retention policy, not the platform query in step 1.)
- **Expected Result:** All deployment actions generate comprehensive audit logs; logs stream to central SIEM; retention satisfies
  enterprise compliance standards.
- **Evidence:** VCS deployment audit log outputs, SIEM log query results, and log retention configuration documentation.
- **Remediation:** Configure automated deployment event webhooks streaming release metadata to the enterprise SIEM. Ensure deployment logs
  are stored in immutable, append-only storage archives.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  GitHub Documentation — <https://docs.github.com/>

### DEV-RELEASE-007 Automated and Tested Release Rollback Mechanisms

- **Requirement:** Continuous deployment pipelines MUST provide automated, one-click or fully autonomous rollback capabilities to revert
  production environments to the immediately preceding known-good release baseline. Rollback mechanisms MUST be tested regularly in staging
  environments, ensuring rollbacks complete within defined Recovery Time Objectives (RTO <= 15 minutes) without data corruption.
- **Security Objective:** Guarantee rapid and reliable restoration of operational service following a compromised release or catastrophic
  runtime failure.
- **Risk:** Untested or manual rollback procedures frequently fail during high-stress outages due to schema migration mismatches, missing
  historical container images, or broken rollback scripts, prolonging downtime and exposure.
- **Applicability:** All automated deployment pipelines targeting production infrastructure.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect deployment orchestration configurations for automated rollback definitions (e.g., Kubernetes `kubectl rollout undo` or Argo).
  2. Review rollback test drill records executed within staging environments in the preceding 6 months.
  3. Execute a simulated rollback in a staging environment; verify that the previous release baseline is restored within 15 minutes.
  4. Verify that database migrations support backwards-compatible rollbacks or utilize expand-and-contract migration patterns.
- **Expected Result:** Rollback automation successfully restores prior release baseline; restoration completes within 15 minutes;
  backwards-compatible schema patterns prevent database corruption.
- **Evidence:** Staging rollback drill execution logs, deployment pipeline rollback configurations, and documented RTO metrics.
- **Remediation:** Automate rollback triggers in continuous deployment pipelines. Enforce expand-and-contract database migration patterns
  that ensure schema changes remain compatible with both current and preceding application releases.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CP-2, CP-10 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-RELEASE-001 | Binary Authorization and Policy Enforcement at Deployment | Required | NOT-TESTED | | | | |
| DEV-RELEASE-002 | Automated Multi-Stage Deployment Gates | Required | NOT-TESTED | | | | |
| DEV-RELEASE-003 | Separation of Duties in Deployment Authorization | Required | NOT-TESTED | | | | |
| DEV-RELEASE-004 | Automated Post-Deployment Health and Integrity Verification | Required | NOT-TESTED | | | | |
| DEV-RELEASE-005 | Emergency Hotfix Governance and Retrospective Compliance | Required | NOT-TESTED | | | | |
| DEV-RELEASE-006 | Deployment Auditability and Immutable Release Logging | Required | NOT-TESTED | | | | |
| DEV-RELEASE-007 | Automated and Tested Release Rollback Mechanisms | Required | NOT-TESTED | | | | |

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

- Sigstore Documentation — <https://docs.sigstore.dev/> — APACHE-2.0
- NIST SP 800-218 Secure Software Development Framework (1.1) — <https://csrc.nist.gov/pubs/sp/800/218/final>
  — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- Supply-chain Levels for Software Artifacts (SLSA) (v1.0) — <https://slsa.dev/spec/v1.0/> — CC-BY-4.0
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- GitHub Documentation — <https://docs.github.com/> — CC-BY-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
