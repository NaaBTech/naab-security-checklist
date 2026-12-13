---
title: 13 Logging, Monitoring and SIEM
---

# 13 · Logging, Monitoring & SIEM

**Status:** Draft

## Scope

This domain covers the collection, protection, retention and analysis of security-relevant
records: what is logged, how the logs are collected, how their integrity is protected, how
long they are kept, who may read them, how they are correlated into detections, and how the
detections are managed as a lifecycle rather than a pile of alerts.

Logging is the evidence substrate for almost every other control in this repository. A
control that cannot be verified over time is a control that cannot be demonstrated to an
auditor, and the checks here are written to produce evidence a third party can examine.

It does **not** cover the logging configuration of a specific platform in depth — host audit
records are covered in [03 · Server & OS Security](../03-server-os-security/index.md) — and
it does **not** cover the incident response process that consumes the detections, which is
[15 · Incident Response](../15-incident-response/index.md).

## Planned Checklists

| Checklist | Checklist ID | Status | Review state | Controls | Document |
|---|---|---|---|---|---|
| Security Logging | `LOG-SECURITY` | Draft | Authoring Complete | 6 | [View](security-logging.md) |
| Audit Trails | `LOG-AUDIT` | Draft | Authoring Complete | 6 | [View](audit-trails.md) |
| Centralized Logging | `LOG-CENTRAL` | Draft | Authoring Complete | 6 | [View](centralized-logging.md) |
| Log Integrity | `LOG-INTEGRITY` | Draft | Authoring Complete | 6 | [View](log-integrity.md) |
| Log Retention | `LOG-RETENTION` | Draft | Authoring Complete | 6 | [View](log-retention.md) |
| Security Monitoring | `LOG-MONITORING` | Draft | Authoring Complete | 6 | [View](security-monitoring.md) |
| SIEM Configuration | `LOG-SIEM` | Draft | Authoring Complete | 6 | [View](siem-configuration.md) |
| Alert Management | `LOG-ALERTS` | Draft | Authoring Complete | 6 | [View](alert-management.md) |
| Security Event Correlation | `LOG-CORRELATION` | Draft | Authoring Complete | 6 | [View](security-event-correlation.md) |
| Time Synchronization | `LOG-TIME` | Draft | Authoring Complete | 6 | [View](time-synchronization.md) |
| Log Access Control | `LOG-ACCESS` | Draft | Authoring Complete | 6 | [View](log-access-control.md) |
| Detection Engineering | `LOG-DETECTION` | Draft | Authoring Complete | 6 | [View](detection-engineering.md) |
| **Total** | | | | **72** | |

### Summary & Quick Navigation

| Metric | Details |
|---|---|
| **Authored documents / controls** | 12 security documents · 72 controls (`Draft / Authoring Complete`) |
| **Priority distribution** | `Required`: 48 · `Recommended`: 23 · `Advanced`: 1 |
| **Verification types** | `Automated`: 42 · `Hybrid`: 13 · `Manual`: 17 |
| **Related environment profiles** | [`security-operations-environment.md`](../profiles/security-operations-environment.md), [`enterprise-network.md`](../profiles/enterprise-network.md) |
| **Standards mappings** | [`owasp-asvs.csv`](../mappings/owasp-asvs.csv), [`nist-sp-800-53.csv`](../mappings/nist-sp-800-53.csv), [`nist-csf.csv`](../mappings/nist-csf.csv), [`owasp-top10.csv`](../mappings/owasp-top10.csv) |

## Relevant Standards

| Source | Version | Relevance |
|---|---|---|
| NIST SP 800-61 Rev. 3 | Apr 2025 | Incident response recommendations as a CSF 2.0 Community Profile — the detection, analysis and logging expectations. |
| NIST SP 800-92 | Sep 2006 | Guide to Computer Security Log Management — the foundational log lifecycle reference (Rev. 1 *Cybersecurity Log Management Planning Guide* is an initial public draft). |
| NIST SP 800-53 Rev. 5 | Release 5.2.0 | AU (Audit and Accountability) family, including AU-2 Event Logging, AU-6 Audit Record Review, AU-9 Protection of Audit Information. |
| NIST CSF 2.0 | — | The Detect function and the outcome categories that detections map onto. |
| OWASP ASVS | v5.0.0 | V16 Security Logging and Error Handling (17 requirements), including V16.4 Log Protection. |
| OWASP Top 10 | 2025 | A09 Security Logging and Alerting Failures. |
| OWASP Cheat Sheet Series | — | Logging, Application Logging Vocabulary and Intrusion Detection cheat sheets. |
| CIS Controls | v8.1 | Audit log management, network monitoring and centralised log management safeguards. |

## Development Notes

- **Time synchronisation is a logging control.** A record whose clock is wrong cannot
  support correlation, cannot support a forensic timeline and may be inadmissible. The
  `LOG-TIME` checklist covers synchronisation source, drift monitoring and the record of
  the synchronisation itself.
- **Log integrity is a separate control from log availability.** Centralised storage that
  the target system can rewrite does not provide evidence. The integrity checklist covers
  write-once or append-only destinations, transport authentication, and detection of
  sequence gaps.
- **Detections are versioned artefacts.** A detection is a rule with an owner, a data
  source, a severity, a validation method and a test case. The checklist requires that
  evidence exist for each detection, and that a detection which has never fired be
  distinguished from one which does not work.
- **Alert volume is treated as a security property.** An alert set that cannot be actioned
  is equivalent to no detection, and this is stated as a finding rather than a metric
  observation.

## Related Domains

- [15 · Incident Response](../15-incident-response/index.md) — the process that consumes
  detections and evidence.
- [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) — retention periods
  and audit obligations.
- [12 · Cryptography & Secrets Management](../12-cryptography-secrets/index.md) — signing
  and hashing for log integrity.
- [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) — self reference.
