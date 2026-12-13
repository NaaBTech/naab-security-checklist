# Infrastructure as Code (IaC) Security Checklist

## Metadata

- **Checklist ID:** DEV-IAC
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

Infrastructure as Code (IaC) has revolutionized infrastructure provisioning, allowing engineering teams to define, version, and deploy
cloud environments using declarative configuration templates such as Terraform, OpenTofu, AWS CloudFormation, Azure Bicep, and Kubernetes
manifests. However, when security controls are absent from IaC workflows, misconfigurations—such as overly permissive security groups,
unencrypted storage buckets, public database endpoints, and excessive IAM privileges—are codified and deployed automatically into cloud
environments at scale. Detecting and preventing infrastructure misconfigurations before deployment represents a crucial shift-left
security discipline.

Securing IaC pipelines requires comprehensive static analysis, continuous drift monitoring, robust state file protection, and strict
change governance. IaC templates must undergo automated scanning using policy-as-code frameworks (such as Checkov, Trivy, KICS, or Open
Policy Agent) integrated into CI/CD quality gates. Furthermore, because Terraform state files frequently contain decrypted passwords,
cryptographic certificates, and cloud provider access tokens, remote state backends must enforce server-side encryption, transit
protection, and strict access control. Aligning IaC practices with NIST SP 800-218 (SSDF) and CIS benchmarks ensures consistent cloud
hardening.

This checklist establishes mandatory security requirements for infrastructure-as-code development, scanning, and execution. Assessment
procedures verify that static analysis blocks insecure configurations in CI pipelines, state files are encrypted and scrubbed of sensitive
secrets, configuration drift is continuously reconciled, policy-as-code gates enforce architectural baselines, external provider modules
are pinned to immutable digests, and infrastructure plans undergo structured multi-party review.

## 2. Scope

**In scope**

- Static IaC Configuration Scanning (`DEV-IAC-001`)
- Terraform State File Encryption and Access Control (`DEV-IAC-002`)
- State File Secret Scrubbing and Vault Integration (`DEV-IAC-003`)
- Automated IaC Drift Detection (`DEV-IAC-004`)
- Policy as Code Enforcement (`DEV-IAC-005`)
- Pinned Module and Provider Versions (`DEV-IAC-006`)
- Blast Radius Reduction and Plan Review (`DEV-IAC-007`)

**Out of scope**

- Adjacent controls in other checklists within 09 · DevSecOps & Software Development Security and
  cross-cutting host, identity, or logging requirements (see [domain overview](index.md)).

## 3. Applicability

Applicability binds per requirement across the target environment:

- All repositories managing infrastructure code, cloud manifests, or container orchestration templates.
- All Terraform and OpenTofu projects utilizing remote state backends.
- All IaC templates provisioning databases, compute instances, API services, or identity accounts.
- All cloud infrastructure environments managed via Infrastructure as Code.
- All enterprise cloud provisioning pipelines and automated deployment workflows.
- All Terraform, OpenTofu, and CloudFormation module configurations.
- All automated IaC deployment pipelines executing against staging or production environments.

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

### DEV-IAC-001 Static IaC Configuration Scanning

- **Requirement:** All Infrastructure as Code templates (including Terraform, OpenTofu, CloudFormation, Bicep, Helm charts, and Kubernetes
  manifests) MUST undergo automated static security scanning in CI/CD pipelines prior to applying changes. Scanners (such as Checkov,
  Trivy IaC — which supersedes legacy tfsec — or KICS) MUST enforce security baselines and block pull requests containing critical or
  high-severity misconfigurations.
- **Security Objective:** Intercept cloud infrastructure misconfigurations and compliance violations during code review before resources
  are provisioned in live cloud environments.
- **Risk:** Unscanned IaC templates frequently codify insecure defaults—such as wide-open ingress firewall rules (`0.0.0.0/0`), public S3
  buckets, and unencrypted volumes—leading to immediate cloud resource exposure upon deployment.
- **Applicability:** All repositories managing infrastructure code, cloud manifests, or container orchestration templates.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD pipeline definitions for automated IaC scanning steps (e.g., `checkov -d .` or `trivy config .`).
  2. Verify that the scanner is configured with a blocking failure threshold (e.g., `--soft-fail=false` or `--exit-code 1`).
  3. Verify that scanning triggers on every pull request modifying infrastructure templates.
  4. Test the pipeline with a simulated misconfiguration (e.g., a security group permitting unrestricted port 22 ingress); verify that the
     pipeline fails and blocks merge.
- **Expected Result:** Static IaC scanning executes on all PRs modifying infrastructure code; critical and high-severity findings fail
  the CI pipeline and block merging.
- **Evidence:** CI/CD pipeline workflow definitions and scanner execution logs demonstrating build failure on high-severity findings.
- **Remediation:** Integrate Checkov, Trivy (`trivy config .`), or KICS into repository pull request workflows. Configure the scanner
  to fail with a non-zero exit code whenever critical or high misconfigurations are identified.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-2, CM-3, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

### DEV-IAC-002 Terraform State File Encryption and Access Control

- **Requirement:** Remote backend state storage for Terraform and OpenTofu (such as AWS S3, Azure Blob Storage, or Google Cloud Storage)
  MUST enforce server-side encryption at rest using customer-managed keys (KMS), mandatory TLS encryption in transit, state locking
  (e.g., DynamoDB or native backend locks), and strict IAM access control restricting read and write access to designated CI runners.
- **Security Objective:** Protect sensitive infrastructure state maps, resource metadata, and configuration outputs against unauthorized
  tampering and exposure.
- **Risk:** Unencrypted or publicly accessible state backends allow attackers to download complete infrastructure architecture topologies,
  network layouts, and embedded secrets, or tamper with state data to corrupt cloud infrastructure.
- **Applicability:** All Terraform and OpenTofu projects utilizing remote state backends.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect backend configuration blocks in Terraform configurations (`backend "s3"` or equivalent).
  2. Verify that remote state storage buckets enforce server-side encryption with KMS (`sse_algorithm = "aws:kms"` or equivalent).
  3. Verify that bucket policies enforce TLS (`aws:SecureTransport = true`) and block public access.
  4. Verify that state locking is configured (e.g., `dynamodb_table` or native backend locking).
  5. Audit IAM policies governing state buckets; confirm that only authorized CI execution roles have read/write access.
- **Expected Result:** Remote state backends enforce KMS encryption at rest, HTTPS in transit, state locking, and least-privilege IAM
  access controls.
- **Evidence:** Backend configuration manifests, cloud storage bucket encryption configurations, and bucket IAM policy documents.
- **Remediation:** Configure remote state backends with server-side KMS encryption, enable versioning and object locking, and apply
  restrictive bucket policies denying unencrypted transit and unauthorized IAM identities.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SC-12, SC-13, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### DEV-IAC-003 State File Secret Scrubbing and Vault Integration

- **Requirement:** Infrastructure as Code templates MUST NOT hardcode plaintext passwords, private keys, or API tokens. Where a
  credential must be supplied at runtime, use ephemeral or dynamic credentials (for example Vault database secrets engines,
  AWS IAM database authentication, or cloud-managed identity) whose lifetime is short and revocable, in preference to static
  secrets. Note that any value Terraform reads — including from a vault data source — is still persisted in plaintext in state
  and plan files (`sensitive = true` only masks CLI output): state must therefore be encrypted at rest, access to it tightly
  restricted and audited, and treated as secret material itself.
- **Security Objective:** Prevent long-lived plaintext credentials from persisting in Terraform state files or execution plans.
- **Risk:** Terraform state files record all resource attributes in JSON format; passing sensitive credentials directly into resource
  arguments stores plaintext passwords in the state file indefinitely, exposing them to anyone with state read permissions.
  Reading the same secret from a vault data source does not remove it from state — it only changes where it was fetched from.
- **Applicability:** All IaC templates provisioning databases, compute instances, API services, or identity accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review Terraform resource configurations for password and credential arguments.
  2. Verify that sensitive values are marked with `sensitive = true` on outputs and variables.
  3. Confirm that credentials are ephemeral or dynamically issued (for example Vault database leases, AWS IAM database
     authentication, or managed cloud identity) rather than static secrets read from a vault into long-lived state; where a
     static secret is unavoidable, confirm it is marked `sensitive` and that state encryption and access controls treat the
     state file itself as secret material.
  4. In a non-production test environment, inspect a generated state file and record which credential values it contains in
     plaintext — including values obtained from data sources — and confirm each is short-lived or the state file is protected
     accordingly (encrypted backend, restricted and audited access).
- **Expected Result:** Static secrets are absent from IaC code; credentials are ephemeral/dynamic where achievable; any secret
  value that does reach state is short-lived or the state is encrypted and access-controlled as secret material.
- **Evidence:** Terraform variable definitions showing `sensitive = true`, credential-issuing configuration (vault leases,
  IAM database authentication, managed identity), state-backend encryption/access settings, and the test state inspection.
- **Remediation:** Refactor IaC templates to remove hardcoded credential strings. Prefer ephemeral credentials (vault lease
  engines, AWS IAM database authentication, managed identity) so state contains only short-lived values; encrypt state at
  rest, restrict and audit access to it, and rotate any credential that has persisted in state.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, IA-5, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP ASVS v5.0.0, V13.3.1 — <https://asvs.owasp.org/>

### DEV-IAC-004 Automated IaC Drift Detection

- **Requirement:** Organizations MUST execute automated, scheduled infrastructure drift detection (daily or weekly) comparing declared
  IaC configurations against the live state of cloud resources. Detected configuration drift—whether introduced via manual console
  modifications or emergency hotfixes—MUST generate security alerts and be reconciled back to approved code baselines.
- **Security Objective:** Eliminate unmanaged, out-of-band infrastructure changes and ensure live cloud environments match validated code.
- **Risk:** Manual console modifications bypass all CI/CD scanning and review controls, allowing engineers to accidentally disable
  firewalls, relax IAM roles, or expose storage buckets without auditability or security oversight.
- **Applicability:** All cloud infrastructure environments managed via Infrastructure as Code.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD scheduled workflows for drift detection jobs (e.g., scheduled `terraform plan -detailed-exitcode`).
  2. Verify that drift detection runs at least daily across production and staging cloud environments.
  3. Verify that an exit code of 2 (indicating drift detected) triggers an automated notification to operations and security channels.
  4. Confirm that documented procedures exist to review and remediate or reconcile detected drift into Git.
- **Expected Result:** Automated drift scans run on a recurring schedule; out-of-band cloud modifications generate immediate alerts;
  live environments are reconciled to Git baselines.
- **Evidence:** Scheduled workflow configuration files, drift detection execution logs, and incident alerting records for drift events.
- **Remediation:** Implement a recurring CI workflow running `terraform plan -detailed-exitcode`. Configure webhook alerting on detected
  differences and disable manual console write permissions on production accounts.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DEV-IAC-005 Policy as Code Enforcement

- **Requirement:** Cloud infrastructure provisioning pipelines MUST enforce declarative Policy as Code frameworks (such as Open Policy
  Agent/Rego, Conftest, Sentinel, or AWS CloudFormation Guard) to validate planned resource changes against organizational compliance
  rules before resources are provisioned. Policies MUST mandate tagging standards, approved instance types, encryption, and
  network boundaries.
- **Security Objective:** Codify organizational security policies and compliance guardrails into automated, non-bypassable CI/CD gates.
- **Risk:** Relying on informal review guidelines or manual inspection allows non-compliant resources—such as unencrypted volumes, missing
  cost allocation tags, or unapproved geographic regions—to be deployed into production.
- **Applicability:** All enterprise cloud provisioning pipelines and automated deployment workflows.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect repository CI workflows for Policy as Code evaluation steps (e.g., `conftest test tfplan.json` or OPA policy checks).
  2. Review the organizational policy rule set to confirm mandatory enforcement of encryption, tagging, and network isolation rules.
  3. Verify that policy evaluations execute against the converted plan output (`terraform show -json tfplan.binary`).
  4. Test the pipeline with a plan violating an organizational policy (e.g., an unencrypted EBS volume); verify that the pipeline fails.
- **Expected Result:** Policy-as-code evaluations run on every execution plan; compliance violations abort pipeline execution with
  actionable failure messages.
- **Evidence:** Policy rule definition files (e.g., `.rego` files), pipeline execution logs, and failed test transcripts on
  non-compliant plans.
- **Remediation:** Author Rego or Conftest policy rules codifying organizational security standards. Integrate policy validation into CI
  pipelines after plan generation and prior to deployment execution.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, SA-11 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-IAC-006 Pinned Module and Provider Versions

- **Requirement:** All external IaC provider plugins and reusable modules MUST be pinned to immutable, explicit version constraints
  or full commit digests. Unconstrained provider versions (e.g., `version = ">= 1.0"`) and unpinned remote module source URLs MUST be
  prohibited to prevent upstream breaking changes or malicious module substitution.
- **Security Objective:** Guarantee reproducibility and supply chain integrity for infrastructure provisioning engines and
  third-party modules.
- **Risk:** Dynamic or unpinned provider versions allow upstream maintainer compromises or registry tampering to inject malicious plugin
  binaries into the CI build environment during `terraform init`.
- **Applicability:** All Terraform, OpenTofu, and CloudFormation module configurations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect `versions.tf` or provider requirement blocks in all IaC repositories.
  2. Verify that provider versions specify exact semantic versions or tight patch constraints (e.g., `version = "= 5.30.0"`).
  3. Verify that module `source` URLs reference specific git commit tags or commit SHAs (e.g., `?ref=v1.2.3` or commit hash).
  4. Confirm that the Terraform dependency lockfile (`.terraform.lock.hcl`) is committed to version control and verified during CI.
- **Expected Result:** All providers and modules are pinned to exact versions; dependency lockfiles are checked into version control and
  validated with `terraform init -lockfile=readonly`.
- **Evidence:** `versions.tf` configuration files, module declaration blocks, and committed `.terraform.lock.hcl` files.
- **Remediation:** Pin all provider versions to exact releases in `required_providers`. Pin all module references with explicit `ref=`
  tags or commit hashes. Commit `.terraform.lock.hcl` to Git and enforce readonly lockfile checks in CI.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, SA-12, SR-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OpenSSF Scorecard — <https://securityscorecards.dev/>

### DEV-IAC-007 Blast Radius Reduction and Plan Review

- **Requirement:** Deployments of Infrastructure as Code MUST enforce structured plan review gates. Pipeline workflows MUST generate and
  publish a readable summary of resource additions, modifications, and deletions. Automated destruction thresholds MUST prevent large-scale
  unintended resource destruction, and plans destroying sensitive resources (such as databases, VPCs, or IAM policies) MUST require
  multi-party approval from infrastructure leads.
- **Security Objective:** Prevent catastrophic accidental outages and unauthorized destruction of critical production cloud assets.
- **Risk:** Automated execution of unreviewed plans can result in accidental deletion of production databases, load balancers, or identity
  configurations due to minor naming changes or dependency refactoring.
- **Applicability:** All automated IaC deployment pipelines executing against staging or production environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review pipeline deployment workflow definitions for plan generation and approval steps.
  2. Verify that `terraform plan` is executed and its summary (add, change, destroy counts) is posted to pull request discussions.
  3. Verify that an automated safety threshold aborts the pipeline if the number of planned resource destructions exceeds defined limits.
  4. Verify that applying plans to production environments requires manual approval from designated infrastructure leads.
- **Expected Result:** Deployment pipelines publish plan diffs for peer review; excessive destructions trigger automated aborts; production
  applies require human sign-off on plan outputs.
- **Evidence:** Pipeline deployment workflow configurations showing approval gates and plan summary posting steps.
- **Remediation:** Configure CI pipelines to generate plan summaries and post them to pull requests. Implement blast-radius guardrail
  scripts failing pipelines when destructive changes exceed policy thresholds. Require manual approval on production deployment
  environments.
- **References:** NIST SP 800-218 — <https://csrc.nist.gov/pubs/sp/800/218/final>;
  NIST SP 800-53 Rev. 5, CM-3, CP-2 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Top 10 CI/CD Security Risks — <https://owasp.org/www-project-top-10-ci-cd-security-risks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DEV-IAC-001 | Static IaC Configuration Scanning | Required | NOT-TESTED | | | | |
| DEV-IAC-002 | Terraform State File Encryption and Access Control | Required | NOT-TESTED | | | | |
| DEV-IAC-003 | State File Secret Scrubbing and Vault Integration | Required | NOT-TESTED | | | | |
| DEV-IAC-004 | Automated IaC Drift Detection | Recommended | NOT-TESTED | | | | |
| DEV-IAC-005 | Policy as Code Enforcement | Recommended | NOT-TESTED | | | | |
| DEV-IAC-006 | Pinned Module and Provider Versions | Required | NOT-TESTED | | | | |
| DEV-IAC-007 | Blast Radius Reduction and Plan Review | Required | NOT-TESTED | | | | |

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
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 5 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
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
- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- OWASP Top 10 CI/CD Security Risks (2022) — <https://owasp.org/www-project-top-10-ci-cd-security-risks/> —
  CC-BY-SA-4.0
- OWASP Application Security Verification Standard (5.0.0) — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- OpenSSF Scorecard (v5.0) — <https://securityscorecards.dev/> — Apache-2.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
