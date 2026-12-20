# Security Operations Environment — Environment Profile

**Status:** Draft
**Review State:** Authoring Complete

## Target environment

Applies to Security Operations Center (SOC) and incident response platforms:
centralized log pipelines, SIEM clusters, detection-as-code repositories, alert
routing and SOAR automation engines, forensic workstations, evidence vaults,
and out-of-band incident communication and recovery tooling.

This profile does **not** cover:

- Monitored downstream workload hardening (web apps, APIs, Kubernetes clusters,
  or CI/CD runners), covered by their dedicated environment profiles.
- Standard corporate endpoint management outside dedicated SOC/responder
  workstations, covered by [17 · Endpoint Security](../17-endpoint-security/index.md)
  (responder host telemetry, EDR containment, and PAW hardware isolation are cross-linked
  below).
- Physical access control, CCTV, hardware cages, and secure media disposal for
  on-premises SOC facilities and forensic evidence lockers in
  [19 · Physical Security](../19-physical-security/index.md) (planned) and
  governance/legal compliance frameworks in
  [01 · Governance, Risk & Compliance](../01-governance-risk/index.md)
  (planned), whose controls are not yet authored.

The authoritative requirement, verification procedure, evidence, and remediation
for each control live in its defining checklist. **This profile never restates
control text.** It maps which controls protect SOC telemetry integrity,
detection engineering, incident containment, forensics, and resilient recovery.

## Applicable domains

| Domain | Status | Contribution |
|---|---|---|
| [13 · Logging, Monitoring & SIEM](../13-logging-monitoring/index.md) | Authored | Out-of-band log transport, time sync, log immutability, SIEM HA, detection-as-code, correlation, and alert management (`LOG-*`). |
| [15 · Incident Response](../15-incident-response/index.md) | Authored | Playbooks, triage, containment, forensics, tamper-evident evidence preservation, and out-of-band communications (`IR-*`). |
| [10 · Identity & Access Management](../10-identity-access-security/index.md) | Authored | Just-in-time administrative elevation and hardened Privileged Access Workstations (`IAM-PAM`). |
| [14 · Backup & Disaster Recovery](../14-backup-disaster-recovery/index.md) | Authored | Logically air-gapped immutable vaults preserving SOC tooling and clean recovery artifacts (`BDR-IMMUTABLE`). |
| [17 · Endpoint Security](../17-endpoint-security/index.md) | Authored | Endpoint forensic telemetry, EDR network containment, and dedicated SOC PAW isolation (`END-EDR`, `END-MONITOR`, `END-DESKTOP`). |
| [01 · Governance, Risk & Compliance](../01-governance-risk/index.md) | Planned | Regulatory reporting governance, legal retention mandates, and SOC program charters (controls not yet authored). |
| [19 · Physical Security](../19-physical-security/index.md) | Planned | Physical SOC room access control, evidence locker security, and media disposal (controls not yet authored). |

## Required baseline controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`LOG-CENTRAL-001`](../13-logging-monitoring/centralized-logging.md) | Operate an out-of-band central log aggregation architecture | Isolate SIEM ingestion and storage in a security account or management plane separate from monitored workloads. |
| [`LOG-CENTRAL-002`](../13-logging-monitoring/centralized-logging.md) | Enforce encrypted and authenticated log transport | Require TLS/mTLS for all forwarders, syslog collectors, and SIEM ingestion APIs. |
| [`LOG-TIME-001`](../13-logging-monitoring/time-synchronization.md) | Maintain authoritative redundant stratum time sources | Synchronize SIEM, sensors, and monitored hosts to consistent NTP/NTS hierarchies. |
| [`LOG-INTEGRITY-001`](../13-logging-monitoring/log-integrity.md) | Enforce immutable append-only log storage | Lock security log buckets and SIEM indices with WORM retention to prevent attacker tampering. |
| [`LOG-ACCESS-002`](../13-logging-monitoring/log-access-control.md) | Require phishing-resistant MFA for SIEM consoles | Enforce FIDO2/WebAuthn hardware authenticators for SOC analysts and SIEM administrators. |
| [`LOG-SIEM-001`](../13-logging-monitoring/siem-configuration.md) | Deploy SIEM infrastructure with high availability | Replicate ingestion, indexing, and search tiers across failure domains to survive outages. |
| [`LOG-DETECTION-001`](../13-logging-monitoring/detection-engineering.md) | Manage detection rules via version control and review | Store correlation queries and alert rules in Git with peer review and CI validation. |
| [`LOG-CORRELATION-001`](../13-logging-monitoring/security-event-correlation.md) | Correlate cross-source identity and network sessions | Link IdP logins, proxy/firewall flows, EDR alerts, and cloud API audit trails automatically. |
| [`LOG-ALERTS-002`](../13-logging-monitoring/alert-management.md) | Enforce triage SLAs and escalation routing | Define severity-based response targets and redundant paging paths for critical alerts. |
| [`IR-PLANNING-003`](../15-incident-response/incident-response-planning.md) | Maintain scenario-based incident playbooks and runbooks | Keep tested playbooks for ransomware, cloud takeover, identity compromise, and data theft. |
| [`IR-TRIAGE-001`](../15-incident-response/incident-triage.md) | Standardize initial alert validation and disposition | Document structured triage steps and false-positive closure criteria for analysts. |
| [`IR-CONTAINMENT-001`](../15-incident-response/incident-containment.md) | Maintain pre-authorized network isolation procedures | Pre-approve firewall, NAC, and cloud VPC quarantine actions to eliminate delay during attacks. |
| [`IR-EVIDENCE-001`](../15-incident-response/evidence-preservation.md) | Cryptographically hash and seal forensic evidence | Generate SHA-256/SHA-512 hashes immediately upon disk, memory, or log export acquisition. |
| [`IR-COMMUNICATION-001`](../15-incident-response/incident-communication.md) | Establish out-of-band crisis communication channels | Maintain independent messaging, conferencing, and runbook mirrors outside corporate SSO/email. |
| [`IAM-PAM-002`](../10-identity-access-security/privileged-access-management.md) | Enforce just-in-time elevation and zero standing access | Grant SOC and containment privileges on demand with short TTLs rather than permanent admin rights. |
| [`END-EDR-005`](../17-endpoint-security/antivirus-and-edr.md) | Maintain EDR host network containment and live triage | Isolate compromised endpoints off- and on-network immediately while retaining SOC live-response access. |
| [`END-MONITOR-001`](../17-endpoint-security/endpoint-monitoring.md) | Collect full endpoint process, PowerShell, and persistence logs | Capture process command lines, ScriptBlock logs, and persistence events across endpoints. |
| [`BDR-IMMUTABLE-002`](../14-backup-disaster-recovery/immutable-and-offline-backups.md) | Isolate recovery vaults behind logical air gaps | Protect SIEM configs, playbooks, and clean golden images from compromised corporate admin planes. |

## Recommended additional controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`LOG-TIME-002`](../13-logging-monitoring/time-synchronization.md) | Authenticate time sync via Network Time Security | Protect NTP synchronization against spoofing on critical security collectors and log vaults. |
| [`LOG-ACCESS-004`](../13-logging-monitoring/log-access-control.md) | Meta-audit SIEM queries, exports, and dashboard views | Detect insider snooping or attacker reconnaissance inside the SIEM platform itself. |
| [`LOG-DETECTION-005`](../13-logging-monitoring/detection-engineering.md) | Map detection rules to threat techniques and gaps | Track coverage across adversary tactics and prioritize telemetry or rule blind spots. |
| [`LOG-RETENTION-003`](../13-logging-monitoring/log-retention.md) | Support legal hold preservation and purge suspension | Freeze automated retention expiry on relevant log partitions during active investigations. |
| [`IR-DETECTION-005`](../15-incident-response/incident-detection.md) | Automate alert enrichment and queue deduplication | Enrich alerts with asset criticality, user risk, and threat context before analyst triage. |
| [`IR-FORENSICS-004`](../15-incident-response/digital-forensics.md) | Standardize cloud, container, and ephemeral forensics | Pre-build snapshot automation and memory capture tooling for transient cloud workloads. |
| [`IR-PLANNING-004`](../15-incident-response/incident-response-planning.md) | Conduct regular tabletop exercises and simulations | Test technical containment, escalation, and out-of-band communications quarterly. |
| [`IAM-PAM-003`](../10-identity-access-security/privileged-access-management.md) | Isolate Privileged Access Workstations for admin tiers | Operate SOC tooling and containment consoles from hardened, dedicated PAWs. |

## Advanced controls

| Control | Requirement in one line | Environment note |
|---|---|---|
| [`LOG-INTEGRITY-002`](../13-logging-monitoring/log-integrity.md) | Apply cryptographic log chaining and hash signing | Sign log batches periodically with hardware-isolated keys to prove forensic non-tampering. |
| [`IR-DETECTION-006`](../15-incident-response/incident-detection.md) | Perform threat intel matching and anomaly hunting | Operationalize proactive hypothesis-driven threat hunting across historical SIEM stores. |
| [`IR-CONTAINMENT-006`](../15-incident-response/incident-containment.md) | Run SOAR containment playbooks with human approval gates | Automate high-speed host/token containment while requiring analyst sign-off on destructive steps. |
| [`IR-FORENSICS-006`](../15-incident-response/digital-forensics.md) | Reconstruct cross-artifact forensic timelines | Unify disk, memory, cloud audit, and network evidence into verified attack timelines. |
| [`IR-PLANNING-006`](../15-incident-response/incident-response-planning.md) | Maintain isolated responder tooling and jump hosts | Deploy pre-staged, identity-independent jump infrastructure for clean-room incident response. |
| [`END-DESKTOP-005`](../17-endpoint-security/desktop-security.md) | Isolate Tier-0/SOC workflows on dedicated PAWs | Operate SIEM, EDR, and IR admin consoles exclusively from dedicated email-blocked PAWs. |

## Implementation notes

### Blast-radius separation of the SOC plane

A security operations environment is a Tier-Zero target: if attackers reach the
SIEM or SOAR platform via compromised corporate directory credentials, they can
blind detections, erase audit trails, or abuse automated containment tools.
Keep log aggregation (`LOG-CENTRAL-001`), SIEM identity and phishing-resistant
MFA (`LOG-ACCESS-002`), immutable WORM storage (`LOG-INTEGRITY-001`), and
responder jump infrastructure (`IR-PLANNING-006`) independent of the production
and corporate directory domains they monitor.

### Time accuracy and forensic defensibility

Cross-source correlation (`LOG-CORRELATION-001`) and timeline reconstruction
(`IR-FORENSICS-006`) fail when log producers drift out of sync. Authoritative
UTC time (`LOG-TIME-001`, `LOG-TIME-002`) paired with immutable storage
(`LOG-INTEGRITY-001`), cryptographic evidence hashing (`IR-EVIDENCE-001`), and
legal-hold purge suspension (`LOG-RETENTION-003`) preserves evidentiary
admissibility throughout prolonged incidents.

### Automated containment without self-denial-of-service

SOAR playbooks (`IR-CONTAINMENT-006`) accelerate containment (`IR-CONTAINMENT-001`)
but risk cascading outages if triggered on noisy alerts. Enforce
version-controlled detection engineering (`LOG-DETECTION-001`), alert
deduplication (`IR-DETECTION-005`), and explicit human approval gates before
executing high-impact isolation or account revocation actions.

## Important dependencies

- **Depends on:** `LOG-TIME-001` and `LOG-CENTRAL-001` — cross-source
  correlation (`LOG-CORRELATION-001`), forensic timeline reconstruction
  (`IR-FORENSICS-006`), and immutable log chaining (`LOG-INTEGRITY-002`) rely
  on synchronized UTC clocks and complete, out-of-band log delivery.
- **Depends on:** `LOG-ACCESS-002` and `IAM-PAM-002` — SOAR playbooks
  (`IR-CONTAINMENT-006`) and pre-authorized containment (`IR-CONTAINMENT-001`)
  introduce severe privilege-abuse risk unless analyst access uses
  phishing-resistant MFA and just-in-time elevation.
- **Apply in order:** `LOG-TIME-001` → `LOG-CENTRAL-001` → `LOG-CENTRAL-002` →
  `LOG-INTEGRITY-001` → `LOG-ACCESS-002` → `LOG-SIEM-001` → `LOG-DETECTION-001`
  → `IR-PLANNING-003` → `IR-CONTAINMENT-001`. Telemetry integrity and platform
  hardening must precede detection engineering and automated response.
- **Operational interplay:** `IR-COMMUNICATION-001`, `BDR-IMMUTABLE-002`, and
  `IR-PLANNING-006` reinforce one another during severe ransomware or identity
  takeover incidents, ensuring responders retain communications, clean recovery
  artifacts, and isolated jump hosts even if primary corporate SSO fails.

## Control references

- [`LOG-CENTRAL`](../13-logging-monitoring/centralized-logging.md) — central
  out-of-band log aggregation and encrypted transport.
- [`LOG-TIME`](../13-logging-monitoring/time-synchronization.md) — stratum time
  hierarchy and Network Time Security.
- [`LOG-INTEGRITY`](../13-logging-monitoring/log-integrity.md) — immutable log
  storage and cryptographic chaining.
- [`LOG-ACCESS`](../13-logging-monitoring/log-access-control.md) — phishing-resistant
  MFA and SIEM meta-auditing.
- [`LOG-SIEM`](../13-logging-monitoring/siem-configuration.md) — SIEM high
  availability and architecture.
- [`LOG-DETECTION`](../13-logging-monitoring/detection-engineering.md) —
  detection-as-code and threat technique mapping.
- [`LOG-CORRELATION`](../13-logging-monitoring/security-event-correlation.md)
  — cross-source identity and session correlation.
- [`LOG-ALERTS`](../13-logging-monitoring/alert-management.md) — alert triage
  SLAs and escalation routing.
- [`LOG-RETENTION`](../13-logging-monitoring/log-retention.md) — legal hold
  preservation and retention tiers.
- [`IR-PLANNING`](../15-incident-response/incident-response-planning.md) —
  playbooks, tabletop exercises, and isolated responder infrastructure.
- [`IR-TRIAGE`](../15-incident-response/incident-triage.md) — alert validation
  and disposition workflows.
- [`IR-DETECTION`](../15-incident-response/incident-detection.md) — alert
  enrichment and threat hunting.
- [`IR-CONTAINMENT`](../15-incident-response/incident-containment.md) —
  pre-authorized isolation and gated SOAR playbooks.
- [`IR-EVIDENCE`](../15-incident-response/evidence-preservation.md) — evidence
  hashing and chain of custody.
- [`IR-FORENSICS`](../15-incident-response/digital-forensics.md) — cloud/ephemeral
  forensics and timeline reconstruction.
- [`IR-COMMUNICATION`](../15-incident-response/incident-communication.md) —
  out-of-band incident communication channels.
- [`IAM-PAM`](../10-identity-access-security/privileged-access-management.md)
  — just-in-time elevation and hardened PAWs.
- [`BDR-IMMUTABLE`](../14-backup-disaster-recovery/immutable-and-offline-backups.md)
  — logically air-gapped recovery vaults.
- [`END-DESKTOP`](../17-endpoint-security/desktop-security.md) — dedicated Privileged
  Access Workstations (`PAWs`) for Tier-0/SOC consoles.
- [`END-EDR`](../17-endpoint-security/antivirus-and-edr.md) — EDR host network
  containment and live forensic triage.
- [`END-MONITOR`](../17-endpoint-security/endpoint-monitoring.md) — endpoint command-
  line, ScriptBlock, and persistence audit telemetry.

## Sources

- NIST SP 800-61 Rev. 3, Incident Response Recommendations and Considerations for
  Cybersecurity Risk Management —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>
- NIST SP 800-92, Guide to Computer Security Log Management —
  <https://csrc.nist.gov/pubs/sp/800/92/final>
- NIST SP 800-86, Guide to Integrating Forensic Techniques into Incident
  Response —
  <https://csrc.nist.gov/pubs/sp/800/86/final>
- NIST SP 800-53 Rev. 5 (Release 5.2.0), Security and Privacy Controls —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
- W3C Web Authentication (WebAuthn) Level 3 —
  <https://www.w3.org/TR/webauthn-3/>

---

*Contributions to this profile are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements.*
