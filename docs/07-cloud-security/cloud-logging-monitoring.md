# Cloud Logging and Monitoring Security Checklist

## Metadata

- **Checklist ID:** CLD-LOGGING
- **Domain:** 07 · Cloud Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-21
- **Last Reviewed:** 2026-11-21
- **Review Frequency:** Annual
- **Applicable Environments:** Public, private, and hybrid cloud environments (AWS, Azure, GCP, and SaaS)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Comprehensive logging and continuous monitoring form the bedrock of threat detection, incident response, and regulatory compliance
across enterprise cloud estates. Cloud platforms execute millions of API calls daily, controlling infrastructure provisioning, identity
authorization, and data access. In the absence of centralized, tamper-resistant audit trails, sophisticated attackers can modify
architectural configurations, create persistent administrative backdoors, and exfiltrate sensitive databases completely undetected.
Furthermore, if audit logs reside in the same cloud account where workloads run, compromised administrative credentials can disable
logging and destroy forensic evidence, blinding investigators.
This checklist establishes verifiable technical security requirements and assessment procedures for architecting and operating secure
cloud logging and monitoring across AWS, Azure, and Google Cloud Platform. It covers multi-region management and data plane audit
logging, isolated tamper-resistant log repository accounts, cryptographic log digest verification, real-time SIEM analytics, critical
security event alerting, application log sanitization, and regulatory retention lifecycle management.

## 2. Scope

**In scope**

- Cloud management plane and control plane audit logs (AWS CloudTrail, Azure Activity Log, GCP Cloud Audit Logs).
- Data plane telemetry (AWS S3/KMS/Lambda data events, Azure Storage/Key Vault diagnostic logs, GCP Data Access logs).
- Centralized log aggregation architectures utilizing dedicated, isolated security log archive accounts.
- Cryptographic hash validation, log file integrity validation, and Object Lock immutable retention.
- Real-time event streaming to enterprise SIEM, SOAR, and Cloud Detection and Response (CDR) platforms.
- Automated alert rules for high-risk security actions (root usage, logging deactivation, IAM tampering).
- Application and container log collection, masking of sensitive PII/secrets, and structured format enforcement.
- Long-term archival policies, warm/cold lifecycle tiering, and compliance retention enforcement (minimum 365 days).

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Enterprise cloud audit logging relies on five core architectural principles:

1. **Multi-Region Organization-Wide Coverage:** A single centralized trail or diagnostic sink is deployed at the organizational root
   level, capturing control plane events across 100% of member accounts, management groups, and geographic regions.
2. **Dedicated Log Archive Account Isolation:** Log streams are exported to an isolated, dedicated security account inaccessible to
   workload administrators. Workload accounts retain write-only permissions to log delivery buckets, preventing audit tampering.
3. **Cryptographic Tamper-Resistance:** CloudTrail digest files and immutable storage policies (S3 Object Lock Compliance Mode, Azure
   Immutable Blob Storage) prevent log modification or deletion, guaranteeing evidential integrity for forensic investigations.
4. **Data Plane Event Visibility:** In addition to control plane API calls, high-risk data stores (S3 buckets, Key Vaults, Cloud SQL)
   capture object-level and key-level data access events, exposing unauthorized data staging and mass download operations.
5. **Real-Time Detection and Escalation:** High-priority security violations (e.g., root account login, disabling guardrails, network
   gateway deletions) trigger automated alerts to the Security Operations Center (SOC) within 5 minutes of event generation.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud logging and monitoring MUST:

1. **Verify Trail and Sink Coverage:** Audit CloudTrail, Azure Activity Log, and GCP Audit Log configurations to verify that multi-region
   logging is active across 100% of accounts and projects.
2. **Inspect Log Storage Architecture:** Verify that audit logs are delivered to a dedicated security account, encrypted with customer-
   managed keys (CMEK), and protected by immutable WORM retention policies.
3. **Verify Cryptographic Validation:** Execute log file integrity validation commands to prove that stored log records have not been
   altered, truncated, or forged.
4. **Audit Data Plane Telemetry:** Confirm that S3 data events, KMS decrypt calls, and Key Vault secret operations are actively captured
   for all production data repositories.
5. **Inspect Alerting and SIEM Integration:** Test that simulated high-severity security events trigger automated alerts and incident
   tickets in the enterprise SIEM/SOAR platform.
6. **Review Log Sanitization Controls:** Inspect application log streams to confirm that sensitive credentials, session tokens, and
   unmasked PII are not logged in plaintext.
7. **Audit Retention and Lifecycle Rules:** Confirm that audit log storage buckets enforce automated lifecycle retention rules
   preserving records for at least 365 days.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-LOGGING-001 Multi-Region Management and Control Plane Audit Logging

- **Requirement:** Organizations MUST enable multi-region control plane and management audit logging across 100% of cloud accounts,
  subscriptions, and projects. In AWS, an organization-level CloudTrail trail MUST be deployed at the organization root, configured as a
  multi-region trail capturing both read and write management events, and set to record global service events (IAM, STS, CloudFront).
  In Azure, diagnostic settings MUST export the Azure Activity Log across all subscriptions to a centralized Log Analytics workspace.
  In GCP, Cloud Audit Logs MUST be enabled at the organization root, capturing Admin Activity and System Event logs across all projects.
- **Security Objective:** Guarantee comprehensive, unbroken visibility into every administrative and programmatic API call executed
  across the entire cloud infrastructure estate.
- **Risk:** Incomplete or single-region logging creates unmonitored blind spots in foreign regions, allowing attackers to deploy
  unauthorized resources, crypto-miners, or shadow infrastructure undetected.
- **Applicability:** All cloud organizations, accounts, subscriptions, projects, and geographic regions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query CloudTrail trails: `aws cloudtrail describe-trails`.
  2. Verify that at least one trail has `IsOrganizationTrail: true`, `IsMultiRegionTrail: true`, and `IncludeGlobalServiceEvents: true`.
  3. Verify trail status: `aws cloudtrail get-trail-status --name <trail-name>` confirms `IsLogging: true`.
  4. In Azure, verify Activity Log diagnostic settings: `az monitor diagnostic-settings subscription list`.
  5. In GCP, verify organization audit log configuration: `gcloud organizations get-iam-policy <org-id>`.
  6. Confirm that zero active regions or member accounts are excluded from control plane audit collection.
- **Expected Result:** Multi-region organization trails capture 100% of control plane API calls across all accounts and regions.
- **Evidence:** CloudTrail trail configuration JSON, Azure diagnostic setting exports, and GCP organization audit log policies.
- **Remediation:** Deploy an organization-wide multi-region trail via AWS Control Tower or Terraform landing zone templates; enforce
  logging via organization Service Control Policies.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-3, AU-12 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-LOGGING-002 Centralized Tamper-Resistant Security Logging Architecture and Account Isolation

- **Requirement:** Cloud audit logs MUST be aggregated and stored in a dedicated, isolated Log Archive cloud account segregated from
  workload and production accounts. The central log storage repository (AWS S3, Azure Storage Account, GCP Cloud Storage) MUST: (1) be
  inaccessible to workload administrators; (2) enforce server-side envelope encryption using Customer Managed Keys (KMS CMEK); (3) deny
  direct delete or modify permissions across all IAM identities; and (4) enforce Write Once Read Many (WORM) immutable retention (S3
  Object Lock in Compliance Mode, Azure Immutable Blob Storage) preventing deletion even by cloud root credentials.
- **Security Objective:** Protect audit log records against tampering, deletion, or suppression by compromised administrative
  credentials during a cloud security incident.
- **Risk:** Storing audit logs in the same account as workloads allows an attacker who acquires administrative credentials to disable
  logging, purge existing logs, and erase all forensic evidence of their intrusion.
- **Applicability:** All centralized audit log storage buckets, vaults, and analytical repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect the destination S3 bucket / storage account for centralized logs; confirm it resides in a dedicated Log Archive account.
  2. In AWS, inspect bucket policy: `aws s3api get-bucket-policy --bucket <log-bucket>`; verify explicit Deny for `s3:Delete*`.
  3. Verify S3 Object Lock configuration: `aws s3api get-object-lock-configuration --bucket <log-bucket>`.
  4. Confirm that Object Lock is enabled in `COMPLIANCE` mode with an approved retention period.
  5. In Azure, verify immutable blob storage policy: `az storage container immutability-policy show`.
  6. Attempt an authorized test deletion of a dummy log object; confirm the operation is strictly denied by the storage platform.
- **Expected Result:** Central log repository resides in a segregated account and enforces compliance-mode immutable WORM retention.
- **Evidence:** Log archive account architecture diagrams, bucket policy JSON documents, and Object Lock configuration exports.
- **Remediation:** Migrate audit log destinations to a dedicated Log Archive account; enable S3 Object Lock in Compliance mode; apply
  strict KMS key policies granting write-only access to logging services.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-4, AU-9, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-LOGGING-003 Audit Log Integrity Validation and Cryptographic Digest Verification

- **Requirement:** Organizations MUST enable cryptographic log file integrity validation across all cloud audit trails. In AWS,
  CloudTrail log file integrity validation MUST be enabled (`EnableLogFileValidation: true`), generating hourly cryptographic digest
  files containing SHA-256 hashes of delivered log files and signed with RSA-2048 private keys. Security automation MUST execute
  scheduled, automated integrity checks comparing stored log file hashes against published digest signatures, generating high-severity
  alerts upon detection of altered, missing, or out-of-order log files.
- **Security Objective:** Provide mathematically verifiable proof of audit trail integrity and detect any unauthorized modification,
  truncation, or deletion of historical log records.
- **Risk:** Without cryptographic integrity validation, security teams cannot verify whether forensic log files have been altered or
  selectively redacted by sophisticated adversaries to hide their activity.
- **Applicability:** All cloud audit logging trails and analytical repositories.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect CloudTrail log file validation setting: `aws cloudtrail describe-trails`.
  2. Verify that `LogFileValidationEnabled` is `true` for all active trails.
  3. Execute cryptographic integrity validation across delivered log files:
     `aws cloudtrail validate-logs --trail-arn <trail-arn> --start-time <start-time>`.
  4. Verify that the validation utility reports zero corrupted, modified, or missing log files across the inspected timeframe.
  5. In Azure and GCP, verify that analytical data sinks enforce append-only guarantees and hash chain verification.
- **Expected Result:** Log file integrity validation is enabled; cryptographic verification proves zero log tampering.
- **Evidence:** CloudTrail trail configuration exports and `validate-logs` execution output reports.
- **Remediation:** Enable log file validation immediately: `aws cloudtrail update-trail --name <name> --enable-log-file-validation`;
  configure automated SIEM jobs to run daily cryptographic hash verifications.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-9, SI-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-LOGGING-004 Real-Time Threat Detection, SIEM Integration, and Security Analytics

- **Requirement:** Cloud audit logs, network flow records, and data plane events MUST stream continuously in real time to an enterprise
  Security Information and Event Management (SIEM) or Cloud Detection and Response (CDR) platform (e.g., Microsoft Sentinel, Google
  Chronicle, Splunk, Datadog, Amazon OpenSearch). Streaming pipelines MUST: (1) use resilient, decoupled event buses (AWS EventBridge,
  Amazon Kinesis, Azure Event Hubs, GCP Pub/Sub); (2) enforce end-to-end transport encryption; (3) parse and normalize log schemas into
  an open standard format (e.g., OCSF); and (4) execute automated behavioral threat detection rules continuously.
- **Security Objective:** Enable near real-time detection of cloud attacks, lateral movement, and privilege abuse through continuous
  automated correlation across multi-cloud event streams.
- **Risk:** Batch or manual log analysis results in days of detection delay, allowing attackers to complete data exfiltration and
  destruction objectives before security teams become aware of the intrusion.
- **Applicability:** All enterprise cloud accounts, streaming hubs, and analytical SIEM ingestion pipelines.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect event streaming configurations: `aws kinesis list-streams`, `az eventhubs namespace list`, `gcloud pubsub topics list`.
  2. Verify that event streaming infrastructure actively forwards CloudTrail, VPC flow, and guardrail logs to the enterprise SIEM.
  3. Inspect SIEM ingestion health metrics; confirm that event ingestion lag does not exceed 10 minutes from event generation.
  4. Perform an authorized test event (e.g., generate a simulated non-impacting API error);
     verify event visibility in SIEM within 5 minutes.
  5. Review SIEM detection rules; confirm coverage against the MITRE ATT&CK Cloud Matrix techniques.
- **Expected Result:** Real-time event forwarding is operational; SIEM actively ingests and analyzes
  multi-cloud telemetry with < 10 min lag.
- **Evidence:** Event stream architecture manifests, SIEM ingestion rate metrics, and test event detection query results.
- **Remediation:** Deploy native cloud event forwarders to route audit streams to enterprise SIEM event hubs; automate pipeline
  health alerting for ingestion stoppages.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-6, SI-4, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-LOGGING-005 Alerting on Critical Cloud Security Events and Architectural Anti-patterns

- **Requirement:** Organizations MUST configure automated, high-priority real-time alerts for critical cloud security events and
  architectural anti-patterns. Mandatory automated alert triggers MUST include: (1) Cloud root / break-glass account console sign-in or
  API usage; (2) Disabling, stopping, or deleting audit logs (e.g., `StopLogging`, `DeleteTrail`); (3) Modifying or deleting KMS Customer
  Managed Keys; (4) Altering organization guardrails or Service Control Policies; (5) Modifying network gateways or routing tables
  exposing subnets; (6) IAM policy changes granting administrative or wildcard permissions; and (7) Multi-Factor Authentication
  deactivation on any administrative user. Alerts MUST dispatch to the SOC within 5 minutes.
- **Security Objective:** Ensure immediate operational awareness and rapid response when critical security boundaries or administrative
  invariants are altered or breached.
- **Risk:** Without real-time alerting on foundational security modifications, attackers can quietly dismantle defenses, blind logging,
  and grant themselves persistence before the organization discovers the breach.
- **Applicability:** All cloud accounts, organizational roots, and management groups.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect CloudWatch metric filters and alarms: `aws logs describe-metric-filters` and `aws cloudwatch describe-alarms`.
  2. Verify active alarms for root account usage, CloudTrail changes, IAM policy changes, and security group modifications.
  3. In Azure, verify Activity Log alert rules: `az monitor activity-log alert list`.
  4. In GCP, verify log-based metrics and alerting policies: `gcloud logging metrics list`.
  5. Review alert notification endpoints (e.g., PagerDuty, Amazon SNS, webhook to SOC ticketing); confirm active subscriber bindings.
  6. Verify that alert notifications contain event timestamp, caller identity, source IP, and exact API parameters.
- **Expected Result:** Real-time alert rules cover all critical security anti-patterns; notifications are routed to the 24/7 SOC.
- **Evidence:** Metric filter JSON definitions, CloudWatch / Azure alert rule exports, and SOC alert delivery logs.
- **Remediation:** Deploy CIS Benchmark automated compliance alerting packs via CloudFormation or Terraform; attach alert subscriptions
  to dedicated SOC on-call notification channels.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-5, SI-4, IR-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-LOGGING-006 Application and Container Log Aggregation and Sanitization

- **Requirement:** Application workloads, container microservices, and serverless runtimes MUST stream structured operational logs to
  centralized cloud log aggregation services (AWS CloudWatch Logs, Azure Monitor Logs, GCP Cloud Logging). Logging libraries and container
  runtimes MUST enforce automated data sanitization: (1) prohibiting plaintext passwords, API tokens, authorization headers, private
  keys, and connection strings from appearing in log streams; (2) masking or tokenizing Personally Identifiable Information (PII) such
  as credit card numbers, national identification numbers, and health records; and (3) enforcing structured JSON log formats.
- **Security Objective:** Provide centralized debugging and application security telemetry while preventing sensitive authentication
  tokens and regulated customer PII from leaking into log storage.
- **Risk:** Applications that inadvertently log raw HTTP headers or database queries expose authentication tokens, session cookies, and
  customer PII to anyone with log read access, causing secondary data breaches.
- **Applicability:** All cloud applications, container workloads, serverless functions, and microservices.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect application logging framework configurations (e.g., Winston, Logback, Serilog); verify log sanitization filters.
  2. Query centralized application log groups: `aws logs filter-log-events --log-group-name <name> --filter-pattern "password"`.
  3. Verify that queries for sensitive terms (`password`, `Authorization: Bearer`, `secret_key`) return zero plaintext credentials.
  4. In Azure, inspect Log Analytics workspace queries for masked fields.
  5. In GCP, inspect Cloud Logging log sinks and data masking policies.
  6. Confirm that container stdout/stderr streams are collected automatically by daemonsets (e.g., Fluent Bit, OpenTelemetry Collector).
- **Expected Result:** Application logs use structured JSON, stream to central stores, and contain
  zero plaintext credentials or unmasked PII.
- **Evidence:** Log filtering query results, application logging configuration manifests, and log masking rule exports.
- **Remediation:** Implement regex-based log masking interceptors in application middleware; configure CloudWatch / Cloud Logging data
  protection policies to redact sensitive data identifiers automatically.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-3, SI-10, SC-28 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-LOGGING-007 Cloud Log Retention Lifecycle and Regulatory Archival Compliance

- **Requirement:** Organizations MUST enforce automated lifecycle retention policies on all cloud audit and security log repositories.
  Log retention configurations MUST: (1) retain raw audit logs in immediately queryable hot/warm analytical storage for a minimum of
  90 days; (2) automatically transition log archives to secure, cost-effective cold archival tiers (AWS S3 Glacier Flexible / Deep Archive,
  Azure Archive Blob Storage, GCP Cloud Storage Archive) for an additional 275+ days, achieving a minimum total retention of 365 days;
  (3) maintain immutable retention throughout the archival period; and (4) automatically purge expired log records upon completion of
  the mandatory regulatory retention window.
- **Security Objective:** Guarantee that historical audit trails remain accessible for long-term forensic investigations, legal discovery,
  and regulatory compliance, while preventing indefinite retention liabilities.
- **Risk:** Premature deletion of audit logs blinds post-incident forensic investigations when attacker dwell time exceeds short log
  retention windows, while indefinite retention creates unnecessary storage costs and regulatory exposure.
- **Applicability:** All audit log storage buckets, analytical workspaces, and compliance archives.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect S3 bucket lifecycle rules on the centralized log bucket:
     `aws s3api get-bucket-lifecycle-configuration --bucket <log-bucket>`.
  2. Verify that lifecycle rules transition log objects to Glacier after 90 days and enforce expiration only after >= 365 days.
  3. In Azure, verify Log Analytics retention settings:
     `az monitor log-analytics workspace show --resource-group <rg> --workspace-name <ws>`.
  4. Verify that total retention meets or exceeds 365 days.
  5. In GCP, verify bucket lifecycle rules: `gcloud storage buckets describe gs://<log-bucket>` and inspect `lifecycle` rules.
  6. Confirm that Object Lock / immutable retention periods match the defined lifecycle expiration schedule.
- **Expected Result:** Lifecycle rules enforce >= 90 days hot retention, transition to cold archive,
  and maintain >= 365 days total retention.
- **Evidence:** Bucket lifecycle policy JSON files, Log Analytics retention property exports, and compliance retention attestations.
- **Remediation:** Configure S3 / Azure / GCP lifecycle management rules on central logging buckets; update Log Analytics retention to
  meet enterprise policy (minimum 365 days).
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-4, AU-11, CM-6 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-LOGGING-001 | Multi-Region Management and Control Plane Audit Logging | Required | NOT-TESTED | | | | |
| CLD-LOGGING-002 | Centralized Tamper-Resistant Security Logging Architecture and Account Isolation | Required | NOT-TESTED | | | | |
| CLD-LOGGING-003 | Audit Log Integrity Validation and Cryptographic Digest Verification | Required | NOT-TESTED | | | | |
| CLD-LOGGING-004 | Real-Time Threat Detection, SIEM Integration, and Security Analytics | Required | NOT-TESTED | | | | |
| CLD-LOGGING-005 | Alerting on Critical Cloud Security Events and Architectural Anti-patterns | Required | NOT-TESTED | | | | |
| CLD-LOGGING-006 | Application and Container Log Aggregation and Sanitization | Required | NOT-TESTED | | | | |
| CLD-LOGGING-007 | Cloud Log Retention Lifecycle and Regulatory Archival Compliance | Required | NOT-TESTED | | | | |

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

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- AWS Security Documentation — <https://docs.aws.amazon.com/security/> — PROPRIETARY
- Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/> —
  MICROSOFT-PROPRIETARY
- Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices> — PROPRIETARY

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
