# Cryptographic Configuration Auditing Checklist

## Metadata

- **Checklist ID:** CRY-AUDIT
- **Domain:** 12 · Cryptography & Secrets Management
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise application portfolios, CI/CD pipelines, host/container OS crypto policies, KMS, and SIEM
  pipelines
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Cryptographic configurations drift silently over time: developers reintroduce deprecated hashes, OS upgrades reset policy profiles,
third-party libraries embed unapproved cipher suites, and temporary legacy exceptions persist years past their planned retirement. Without
continuous inventory, automated discovery, CBOM tracking, and runtime telemetry, organizations lack visibility into where weak
cryptography exists until a breach or compliance audit uncovers it.

This checklist defines verifiable controls for cryptographic asset inventories, automated code and runtime cryptographic discovery,
Cryptographic Bill of Materials (CBOM) tracking, OS/runtime FIPS and crypto-policy enforcement, time-bound exception governance, and
telemetry for cryptographic misuse aligned with OWASP ASVS v5.0.0 V11.1–V11.2, NIST SP 800-131A Rev. 2, SP 800-53 Rev. 5, and FIPS 140-3.

## 2. Scope

**In scope**

- Centralized Cryptographic Inventory and Asset Register (`CRY-AUDIT-001`)
- Automated Cryptographic Discovery in Code and Runtime (`CRY-AUDIT-002`)
- Cryptographic Bills of Materials Generation and Tracking (`CRY-AUDIT-003`)
- Cryptographic Module Compliance and FIPS Mode Verification (`CRY-AUDIT-004`)
- Cryptographic Exception Register and Sunset Governance (`CRY-AUDIT-005`)
- Continuous Telemetry for Cryptographic Misuse and Decryption Failures (`CRY-AUDIT-006`)

**Out of scope**

- Specific cipher suite, hash, and key-length acceptability criteria — see [Cryptographic Algorithms](cryptographic-algorithms.md)
- Certificate expiration and CT log monitoring — see [Certificate Management](certificate-management.md)
- Secrets vault access logging — see [Secrets Management](secrets-management.md)

## 3. Applicability

Applicability binds per requirement across the target environment:

- All enterprise systems, applications, and infrastructure handling cryptographic operations (`CRY-AUDIT-001`, `CRY-AUDIT-002`,
  `CRY-AUDIT-005`).
- All software release pipelines and container build pipelines (`CRY-AUDIT-003`).
- All Linux/Windows hosts, containers, and regulated workloads enforcing system-wide crypto policies (`CRY-AUDIT-004`).
- All KMS, TLS termination, and authentication platforms integrated with centralized SIEM monitoring (`CRY-AUDIT-006`).

## 4. Prerequisites

- **Access required:** Read-only access to cryptographic asset registers, SAST/CBOM pipeline outputs, host `crypto-policies`/FIPS status,
  risk-acceptance registers, and SIEM cryptographic alert dashboards.
- **Permissions:** Security auditor read permissions across CI/CD scan logs, host configuration baselines, and SIEM queries.
- **Preparation:** Obtain the latest cryptographic inventory, CBOM exports, exception register, and host OS baseline profiles.
- **Authorisation:** Verification must be performed with written authorisation of security engineering and system owners.

### Verification safety

- Auditing inventories, CI/CD scanner reports, OS `update-crypto-policies` status, and SIEM dashboards is passive and safe during normal
  operations.
- Do not flip FIPS mode on live production hosts during an audit; inspect current effective mode via read-only commands.

## 5. Security Checklist

### CRY-AUDIT-001 Centralized Cryptographic Inventory and Asset Register

- **Requirement:** Organizations MUST maintain a centralized, regularly updated cryptographic inventory documenting all cryptographic keys,
  algorithms, certificates, cryptographic libraries, and protected data classifications across in-scope systems, including explicit rules
  stating where each key may and may not be used.
- **Security Objective:** Maintain authoritative situational awareness over all cryptographic assets so deprecated algorithms and exposed
  keys can be located and remediated rapidly.
- **Risk:** Without a central inventory, deprecated primitives (SHA-1, 3DES, RSA-1024) and orphaned keys remain hidden across legacy
  services until exploited or flagged during emergency advisories.
- **Applicability:** All production applications, cloud accounts, PKI environments, and infrastructure services.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect the cryptographic inventory register and confirm it records system name, cryptographic library/provider, algorithms/key sizes,
     certificate/key identifiers, protected data classification, and technical owner.
  2. Verify review timestamps confirming the inventory is updated at least annually and upon major system deployments.
  3. Spot-check three production services against the register to confirm deployed KMS keys, TLS certificates, and signing algorithms match
     recorded entries.
- **Expected Result:** A complete, current cryptographic inventory exists with ownership and permitted usage scope, and spot checks match
  deployed production assets.
- **Evidence:** Cryptographic inventory export, last-reviewed sign-off records, and spot-check reconciliation notes.
- **Remediation:** Establish a centralized cryptographic register fed by cloud KMS/certificate inventories and CI/CD metadata, assign system
  owners, and schedule recurring reconciliation reviews.
- **References:** OWASP ASVS v5.0.0-V11.1.2 — <https://asvs.owasp.org/>;
  NIST SP 800-57 Part 1 Rev. 5, Section 7 — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final>

### CRY-AUDIT-002 Automated Cryptographic Discovery in Code and Runtime

- **Requirement:** CI/CD pipelines and security scanning platforms MUST run automated cryptographic discovery rules (SAST rulesets and
  network/host crypto scanners) to detect all encryption, hashing, signing, and RNG invocations in source code and live endpoints, failing
  builds or raising findings on unapproved primitives.
- **Security Objective:** Continuously detect shadow cryptography, weak algorithms, and policy regressions before code reaches production.
- **Risk:** Relying solely on manual questionnaires misses third-party library usages, developer-added legacy workarounds, and accidental
  weak-cipher regressions.
- **Applicability:** All active software repositories, CI/CD pipelines, and production network/host environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD SAST configurations (e.g., Semgrep, CodeQL, SonarQube) to verify cryptographic detection rulesets are enabled for weak
     ciphers, hashes, padding, and PRNGs.
  2. Verify scheduled network/TLS and host cryptographic scans discover live protocols, ciphers, and certificates across external and
     internal subnets.
  3. Trigger or inspect a recent CI scan finding for a synthetic weak primitive (such as MD5 or ECB) in staging to confirm detection and
     reporting.
- **Expected Result:** Automated SAST and runtime discovery continuously catalog cryptographic usage and block or flag unapproved primitives
  in CI/CD.
- **Evidence:** CI SAST crypto ruleset configurations, recent runtime crypto discovery scan reports, and staging gate test output.
- **Remediation:** Enable cryptographic SAST rulesets in CI pipelines with blocking gates on critical weak primitives, and schedule periodic
  network/host cryptographic discovery scans.
- **References:** OWASP ASVS v5.0.0-V11.1.3 — <https://asvs.owasp.org/>;
  NIST SP 800-53 Rev. 5, CA-7, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CRY-AUDIT-003 Cryptographic Bills of Materials Generation and Tracking

- **Requirement:** Software build pipelines SHOULD generate machine-readable Cryptographic Bills of Materials (CBOM) alongside SBOMs
  capturing embedded cryptographic libraries, algorithms, key lengths, and certificates, enabling automated tracking of deprecated
  primitives and post-quantum migration readiness.
- **Security Objective:** Provide standardized, queryable visibility into cryptographic dependencies across third-party packages, binaries,
  and container images.
- **Risk:** Vulnerable cryptographic primitives embedded inside transitive dependencies remain invisible in traditional SBOMs unless
  algorithmic metadata is explicitly inventoried.
- **Applicability:** All internally built applications, microservices, and container images in CI/CD pipelines.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect CI/CD release workflows to verify CBOM generation steps (e.g., CycloneDX CBOM generators or crypto-scanner plugins) execute on
     build artifacts.
  2. Inspect a generated CBOM artifact to verify it enumerates cryptographic algorithms, modes, key sizes, and library components.
  3. Verify that CBOM artifacts are archived in the artifact/security platform and queryable for impact analysis.
- **Expected Result:** Build pipelines produce valid CBOM artifacts detailing cryptographic algorithms and libraries, stored for
  portfolio-wide querying.
- **Evidence:** CI/CD workflow definitions, sample CBOM JSON excerpt, and central dependency/CBOM repository query output.
- **Remediation:** Integrate automated CBOM generation into CI/CD build pipelines and ingest generated CBOMs into the vulnerability and
  cryptographic inventory platform.
- **References:** OWASP ASVS v5.0.0-V11.1.2, v5.0.0-V11.1.4 — <https://asvs.owasp.org/>;
  NIST SP 800-131A Rev. 2, Section 1 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>

### CRY-AUDIT-004 Cryptographic Module Compliance and FIPS Mode Verification

- **Requirement:** Operating systems, container base images, and runtime cryptographic libraries MUST enforce system-wide cryptographic
  policy baselines (such as RHEL/Fedora `crypto-policies`, Ubuntu/Debian OpenSSL security levels, or Windows cryptographic policy GPOs),
  and regulated workloads MUST verify FIPS 140-3 validated provider mode is active and enforced without silent fallback.
- **Security Objective:** Ensure underlying OS and runtime cryptographic libraries block deprecated algorithms consistently even when
  applications rely on platform defaults.
- **Risk:** Permissive OS OpenSSL defaults allow applications using default TLS or cipher settings to negotiate weak algorithms or
  unvalidated implementations.
- **Applicability:** All Linux/Windows servers, container base images, and FIPS-regulated application runtimes.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Query active system cryptographic policy or FIPS status across representative hosts and container images:

     ```bash
     update-crypto-policies --show 2>/dev/null || openssl version -a
     cat /proc/sys/crypto/fips_enabled 2>/dev/null || true
     ```

  2. Verify configuration management (Ansible, Chef, Puppet, or container Dockerfiles) enforces hardened crypto policy baselines (`DEFAULT`
     with TLS 1.2+/SHA-256+, `FUTURE`, or `FIPS`) consistently.
  3. On FIPS-mandated systems, verify OpenSSL/JVM/BoringCrypto FIPS providers load cleanly and reject non-FIPS algorithms (e.g., MD5
     signatures) at runtime.
- **Expected Result:** Hosts and container runtimes enforce approved OS cryptographic policies, and FIPS-required systems operate strictly
  in validated FIPS mode without silent non-FIPS fallback.
- **Evidence:** Host `update-crypto-policies`/`fips_enabled` outputs, configuration management policy baselines, and FIPS provider check
  transcripts.
- **Remediation:** Enforce hardened OS crypto policies via configuration management and container base images, and configure FIPS 140-3
  validated providers on regulated workloads.
- **References:** NIST FIPS 140-3 — <https://csrc.nist.gov/pubs/fips/140-3/final>;
  OWASP ASVS v5.0.0-V11.2.1 — <https://asvs.owasp.org/>

### CRY-AUDIT-005 Cryptographic Exception Register and Sunset Governance

- **Requirement:** Any production use of deprecated, legacy, or non-standard cryptographic algorithms, key sizes, or protocol versions
  (such as 2048-bit RSA legacy compatibility or TLS 1.0/1.1 legacy client interfaces) MUST be recorded in a formal exception register with
  security leadership approval, documented compensating controls, and a mandatory expiration/sunset date <= 12 months.
- **Security Objective:** Prevent temporary legacy compatibility workarounds from becoming permanent cryptographic technical debt.
- **Risk:** Undocumented or indefinite exceptions allow deprecated algorithms to survive migrations and audits until an active cryptanalytic
  compromise occurs.
- **Applicability:** All environments requesting deviations from enterprise cryptographic policy baselines.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review the cryptographic exception / risk-acceptance register for all active deviations against Domain 12 standards.
  2. Verify every entry states the affected system, exact deprecated primitive, business justification, compensating controls (e.g., network
     ACL isolation), approver, and explicit expiration date.
  3. Confirm that expired exceptions trigger mandatory remediation or re-approval escalation rather than rolling forward automatically.
- **Expected Result:** Every active cryptographic deviation has a formal, approved, time-bounded exception record with compensating controls
  and zero unreviewed expired entries.
- **Evidence:** Cryptographic exception register export, approval tickets, and overdue-exception escalation logs.
- **Remediation:** Document all discovered legacy cryptographic usages in the formal risk-acceptance register with compensating isolation,
  assign sunset dates <= 12 months, and decommission overdue exceptions.
- **References:** NIST SP 800-131A Rev. 2, Section 1 — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final>;
  NIST SP 800-53 Rev. 5, CA-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### CRY-AUDIT-006 Continuous Telemetry for Cryptographic Misuse and Decryption Failures

- **Requirement:** Cryptographic services, KMS/HSM control planes, and TLS gateways MUST log and alert via centralized SIEM telemetry on
  anomalous cryptographic events—including deprecated cipher negotiations, sudden spikes in decryption/HMAC/signature verification failures,
  KMS access denials, and unapproved key deletion requests—without logging plaintext keys, secrets, or sensitive payloads.
- **Security Objective:** Detect active cryptographic attacks (such as padding oracles, token forgery bursts, or unauthorized KMS decryption
  attempts) and configuration drift in near real time.
- **Risk:** Without telemetry on cryptographic failures and deprecated protocol usage, attackers probing decryption oracles or forging
  signatures operate unnoticed, and legacy downgrade drift goes undetected.
- **Applicability:** All cloud KMS accounts, HSM audit streams, TLS proxies, and authentication/token verification services.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect SIEM ingestion pipelines and alert rules for KMS events (`ScheduleKeyDeletion`, `DisableKey`, `Decrypt` access denied), TLS
     legacy handshake events, and signature/MAC failure rate spikes.
  2. Verify log schemas confirm error events record algorithm/key ID and source metadata without capturing ciphertexts, keys, or secrets.
  3. Review recent alert test records or incident correlation dashboards confirming detection rules trigger within expected latency.
- **Expected Result:** SIEM ingests cryptographic audit/error telemetry cleanly without secret leakage and fires active alerts on key
  destruction actions, legacy protocol fallbacks, and verification failure anomalies.
- **Evidence:** SIEM detection rule exports, sanitized KMS/TLS telemetry samples, and alert verification test logs.
- **Remediation:** Forward KMS/HSM audit trails and TLS handshake/auth verification failure metrics to the SIEM, build anomaly and
  key-deletion alerts, and scrub sensitive fields from error logs.
- **References:** NIST SP 800-53 Rev. 5, AU-6, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CRY-AUDIT-001 | Centralized Cryptographic Inventory and Asset Register | Required | `NOT-TESTED` | | | | |
| CRY-AUDIT-002 | Automated Cryptographic Discovery in Code and Runtime | Required | `NOT-TESTED` | | | | |
| CRY-AUDIT-003 | Cryptographic Bills of Materials Generation and Tracking | Recommended | `NOT-TESTED` | | | | |
| CRY-AUDIT-004 | Cryptographic Module Compliance and FIPS Mode Verification | Required | `NOT-TESTED` | | | | |
| CRY-AUDIT-005 | Cryptographic Exception Register and Sunset Governance | Required | `NOT-TESTED` | | | | |
| CRY-AUDIT-006 | Continuous Telemetry for Cryptographic Misuse and Decryption Failures | Recommended | `NOT-TESTED` | | | | |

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
| Total controls | 6 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 4 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 2 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- OWASP Application Security Verification Standard (5.0.0), V11 Cryptography — <https://asvs.owasp.org/> — CC-BY-SA-4.0
- NIST SP 800-57 Part 1 Key Management (Rev. 5) — <https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-131A Transitioning Cryptographic Technologies (Rev. 2) — <https://csrc.nist.gov/pubs/sp/800/131/a/r2/final> —
  US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0), AU-6, CA-6, CA-7, SI-4 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US-GOV-PUBLIC-DOMAIN
- FIPS 140-3 Security Requirements for Cryptographic Modules (140-3) — <https://csrc.nist.gov/pubs/fips/140-3/final> —
  US-GOV-PUBLIC-DOMAIN
- OWASP Cheat Sheet Series, Cryptographic Storage Cheat Sheet — <https://cheatsheetseries.owasp.org/> — CC-BY-SA-4.0

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
