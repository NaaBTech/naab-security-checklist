# Incident Containment Checklist

## Metadata

- **Checklist ID:** IR-CONTAINMENT
- **Domain:** 15 · Incident Response
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-12-07
- **Last Reviewed:** 2026-12-07
- **Review Frequency:** Annual
- **Applicable Environments:** Enterprise networks, cloud IAM/VPCs, IdPs, EDR endpoints, Kubernetes clusters, and SOAR platforms
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Incident containment limits the scope, duration, and operational impact of an active security incident by isolating affected
networks, identities, endpoints, and cloud control planes. Aligned with NIST SP 800-61 Rev. 3 (April 2025) as a CSF 2.0 Community
Profile, containment operationalizes `RS.MI` (incident mitigation) following deliberate triage and evidence decisions.

Without pre-authorized isolation mechanisms, tested token-revocation paths, and control-plane lockdown procedures, adversaries
continue lateral movement, credential harvesting, and data exfiltration while teams debate firewall changes or wait for manual
approvals. This checklist verifies that technical containment controls across network, identity, host, cloud, and automation layers
work reliably without causing unintended outages or losing responder management access.

## 2. Scope

**In scope**

- Pre-Authorized Network Isolation and Segment Quarantine Procedures (`IR-CONTAINMENT-001`)
- Compromised Identity Suspension and Session Token Revocation (`IR-CONTAINMENT-002`)
- Endpoint Host Quarantine and Workload Cordon Execution (`IR-CONTAINMENT-003`)
- Cloud Control-Plane Lockdown and Compromised Key Quarantining (`IR-CONTAINMENT-004`)
- Containment Blast-Radius Verification and Business Continuity Guardrails (`IR-CONTAINMENT-005`)
- Automated SOAR Containment Playbooks with Human Approval Gates (`IR-CONTAINMENT-006`)

**Out of scope**

- Deliberate containment-versus-observation trade-offs and volatile evidence checks covered in [Incident Triage](incident-triage.md).
- Permanent malware removal, patching, and credential rotation covered in [Incident Eradication](incident-eradication.md).

## 3. Applicability

Controls in this checklist bind across operational infrastructure teams and security responders:

- `IR-CONTAINMENT-001`, `IR-CONTAINMENT-002`, and `IR-CONTAINMENT-003` apply to all enterprise networks, identity providers,
  servers, endpoints, and container orchestrators.
- `IR-CONTAINMENT-004` applies to all organizations running workloads on public or private cloud platforms (AWS, Azure, GCP).
- `IR-CONTAINMENT-005` applies universally to prevent self-inflicted outages during containment; `IR-CONTAINMENT-006` applies to
  environments deploying SOAR-driven automated containment.

## 4. Prerequisites

- **Access required:** Read-only access to network ACL/firewall policies, IdP session controls, EDR quarantine policies, cloud IAM
  quarantine SCPs/policies, Kubernetes network policy capabilities, and SOAR playbook definitions.
- **Permissions:** Security auditor and read-only infrastructure administrator access across network, identity, EDR, and cloud.
- **Preparation:** Document critical shared infrastructure (DNS, NTP, IdP, SIEM collectors, backup planes) that must remain
  protected from accidental isolation during containment testing.
- **Authorisation:** Verification must be performed by, or with written authorization of, the infrastructure and security owners.

### Verification safety

- Reviewing IAM quarantine policies, firewall runbooks, EDR policy settings, and SOAR approval workflows is passive and safe.
- Never run live network isolation, token revocation, or host quarantine commands against production systems or active accounts
  during an audit; execute functional containment tests only against dedicated non-production test hosts or canary identities
  inside an approved test window.

## 5. Security Checklist

### IR-CONTAINMENT-001 Pre-Authorized Network Isolation and Segment Quarantine Procedures

- **Requirement:** Organizations MUST maintain pre-authorized procedures and tested network controls (VLAN/subnet quarantine ACLs,
  cloud security group isolation rules, and egress/C2 sinkholing) capable of rapidly severing lateral and external attacker traffic
  while preserving out-of-band forensic or administrative access where required.
- **Security Objective:** Halt network-based lateral movement and command-and-control communication rapidly without requiring slow
  emergency change boards.
- **Risk:** Lack of pre-staged quarantine security groups or egress blocking rules leaves compromised segments free to pivot laterally
  and exfiltrate data during prolonged change-approval delays.
- **Applicability:** Enterprise data centers, corporate LANs/VPNs, and cloud VPC/VNet environments.
- **Priority:** Required
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inspect network containment runbooks to verify pre-approved emergency firewall, DNS sinkhole, and cloud quarantine security group
     templates exist.
  2. Verify cloud quarantine security groups explicitly block all ingress and egress except authorized forensic jump-host traffic:

     ```bash
     aws ec2 describe-security-groups --filters "Name=group-name,Values=*quarantine*" \
       --query "SecurityGroups[*].{ID:GroupId,In:IpPermissions,Out:IpPermissionsEgress}"
     ```

  3. Review non-production test logs or past incident records confirming quarantine isolation applies within policy SLA.
- **Expected Result:** Pre-approved network quarantine rules and runbooks exist, permit only controlled forensic access, and have
  been verified in non-production testing.
- **Evidence:** Network isolation runbook, quarantine ACL/security group inspection output, and staging test verification log.
- **Remediation:** Pre-create deny-all quarantine security groups and ACL templates across all network zones, document out-of-band
  forensic allow-list exceptions, and test in staging.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-01`, `RS.MI-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CONTAINMENT-002 Compromised Identity Suspension and Session Token Revocation

- **Requirement:** Incident containment procedures MUST verify the capability to immediately disable compromised user or service
  identities and simultaneously revoke all active sessions, refresh tokens, OAuth grants, and API keys across the identity provider
  and downstream applications.
- **Security Objective:** Terminate attacker access cleanly so stolen session cookies or long-lived refresh tokens cannot survive an
  account disablement or password reset.
- **Risk:** Simply disabling an account or resetting a password without revoking active refresh tokens and OAuth sessions leaves
  adversaries with persistent valid access until tokens naturally expire.
- **Applicability:** All corporate identity providers (IdPs), SSO platforms, directories, and API token services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect IdP containment playbooks to verify steps explicitly include account disablement, active session revocation, refresh-token
     invalidation, and MFA factor reset.
  2. Test the revocation script or IdP API call against a dedicated non-production test user account and confirm existing access and
     refresh tokens fail immediately on subsequent API requests.
  3. Verify downstream SSO-connected applications honor session invalidation or short token lifetimes.
- **Expected Result:** IdP containment workflows immediately revoke active sessions and refresh tokens alongside account suspension,
  verified against a non-production test account.
- **Evidence:** IdP revocation runbook, API/CLI test execution transcript against a test identity, and token expiration configuration.
- **Remediation:** Update identity containment scripts to invoke full session and token revocation APIs (beyond simple password
  resets) and reduce maximum session lifetimes on critical applications.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-01`, `PR.AA-05`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, AC-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CONTAINMENT-003 Endpoint Host Quarantine and Workload Cordon Execution

- **Requirement:** Endpoints, servers, and containerized workloads MUST support remote host network containment (EDR network
  isolation) or orchestrator workload cordoning and network-policy quarantine that preserves telemetry and remote response channels
  while severing arbitrary network connectivity.
- **Security Objective:** Rapidly isolate compromised compute nodes and pods across distributed remote fleets without physical access.
- **Risk:** Compromised remote laptops or Kubernetes pods without remote containment capability remain connected to corporate VPNs or
  cluster networks until users manually power them down.
- **Applicability:** All EDR-managed workstations and servers, plus Kubernetes and container orchestration platforms.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Verify EDR agent coverage across managed endpoints and confirm the network-containment policy permits only the EDR cloud
     control channel and authorized forensic collectors.
  2. For Kubernetes environments, confirm an emergency isolate `NetworkPolicy` manifest is pre-staged and verified:

     ```bash
     kubectl get networkpolicy -A
     ```

  3. Inspect non-production containment test logs confirming an isolated test endpoint or pod cannot reach internal or internet hosts
     while remaining controllable by responders.
- **Expected Result:** EDR host isolation and orchestrator workload quarantine mechanisms are deployed, preserve responder control
  channels, and pass non-production isolation tests.
- **Evidence:** EDR containment coverage report, pre-staged Kubernetes `NetworkPolicy` manifests, and staging test results.
- **Remediation:** Deploy EDR agents with verified network-isolation permissions to unmanaged hosts and stage deny-all Kubernetes
  quarantine `NetworkPolicy` templates in all production namespaces.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-01`, `RS.MI-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, SC-7 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS Controls v8.1, Control 10, Control 17 — <https://www.cisecurity.org/controls>

### IR-CONTAINMENT-004 Cloud Control-Plane Lockdown and Compromised Key Quarantining

- **Requirement:** Cloud environments MUST have tested, pre-staged mechanisms to quarantine compromised IAM principals, deny
  unauthorized STS/credential usage (via explicit deny policies or token revocation), isolate compromised accounts via organization
  Service Control Policies (SCPs) or deny assignments, and freeze rogue resource creation.
- **Security Objective:** Prevent attackers holding stolen cloud IAM keys or role sessions from provisioning cryptominers, deleting
  backups, or altering audit trails.
- **Risk:** Network firewalls cannot stop an adversary using stolen cloud API keys from outside the VPC to wipe storage buckets,
  disable CloudTrail, or exfiltrate snapshots.
- **Applicability:** All public cloud accounts, subscriptions, and projects (AWS, Azure, GCP).
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect cloud incident response runbooks for explicit IAM containment steps, including attaching an explicit `DenyAll`
     quarantine policy, revoking active temporary role sessions (`aws:TokenIssueTime` condition), and deleting compromised access keys.
  2. Verify an account-level emergency quarantine SCP or management-group policy exists for severe multi-principal compromises.
  3. Confirm in a sandbox cloud account that attaching the quarantine policy immediately blocks control-plane API mutations while
     preserving read-only audit logs and IR forensic role access.
- **Expected Result:** Pre-staged IAM and account quarantine policies immediately block compromised cloud API actions in sandbox
  tests while preserving responder and logging access.
- **Evidence:** IAM quarantine policy JSON/Bicep/Terraform definitions, cloud IR runbook, and sandbox policy verification transcript.
- **Remediation:** Pre-create explicit deny quarantine policies and session-revocation scripts across cloud accounts, ensuring IR
  automation roles are explicitly excluded from accidental self-lockout.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-01`, `RS.MI-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, AC-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CONTAINMENT-005 Containment Blast-Radius Verification and Business Continuity Guardrails

- **Requirement:** Containment runbooks MUST include pre-execution dependency checks and safeguards to prevent isolating critical
  shared control planes (such as DNS resolvers, identity providers, backup appliances, or SIEM ingestion endpoints) without
  executive sign-off and defined fallback paths.
- **Security Objective:** Ensure containment actions neutralize the adversary without inadvertently triggering an enterprise-wide
  self-inflicted outage or blinding responder visibility.
- **Risk:** Blindly isolating a core identity provider, DNS server, or responder VPN gateway disrupts business operations across
  unaffected units and cuts off responders from the environment.
- **Applicability:** All production networks, shared infrastructure services, and SOAR containment playbooks.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Review containment playbooks and SOAR exclusion lists for protected Tier-0 infrastructure (IdP, DNS, SIEM, backup vault,
     responder jump hosts).
  2. Verify automated containment tools enforce allow-list/safelist checks prohibiting automated isolation of protected assets
     without explicit Incident Commander override.
  3. Confirm rollback steps (re-attaching original security groups or lifting EDR isolation) are documented alongside every isolation
     procedure.
- **Expected Result:** Containment tools and playbooks enforce protected-asset safelists, require IC approval for Tier-0 isolation,
  and specify verified rollback procedures.
- **Evidence:** Containment safelist configuration, playbook guardrail sections, and rollback procedure documentation.
- **Remediation:** Build an authoritative protected-asset safelist in EDR/SOAR tools, document Tier-0 containment approval gates,
  and add explicit rollback steps to every containment runbook.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-01`, `GV.RM`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, CP-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### IR-CONTAINMENT-006 Automated SOAR Containment Playbooks with Human Approval Gates

- **Requirement:** High-confidence, time-critical containment actions (such as isolating an endpoint exhibiting ransomware behavior
  or blocking a confirmed malicious outbound IP) SHOULD be automated via SOAR playbooks, while disruptive or broad-scope actions
  MUST require an authenticated human approval gate and generate an immutable audit trail.
- **Security Objective:** Achieve machine-speed containment for fast-spreading threats while retaining human accountability over
  high-impact business disruptions.
- **Risk:** Purely manual containment is too slow against automated ransomware, whereas unguarded full automation can be weaponized
  by false positives or adversary spoofing to cause denial of service.
- **Applicability:** Organizations operating SOAR platforms or automated EDR/cloud response workflows.
- **Priority:** Advanced
- **Verification Type:** Hybrid
- **Verification Procedure:**
  1. Inventory active automated containment playbooks in the SOAR or XDR platform.
  2. Verify each playbook classifies actions into auto-execute (bounded scope, safelist-checked) versus human-approval-gated
     (multi-host, VIP user, or production service isolation).
  3. Inspect SOAR execution audit logs to confirm every automated and approved containment action records actor, timestamp, target,
     and triggering alert ID.
- **Expected Result:** Automated containment playbooks enforce safelists and human approval gates for high-impact actions, logging
  full execution provenance.
- **Evidence:** SOAR playbook workflow definitions, approval-gate configuration, and immutable execution audit log excerpts.
- **Remediation:** Implement bounded SOAR containment playbooks with safelist validation, enforce interactive approval prompts for
  broad or Tier-0 targets, and forward all SOAR audit logs to the SIEM.
- **References:** NIST SP 800-61 Rev. 3, CSF 2.0 Profile (`RS.MI-01`, `RS.MI-02`) —
  <https://csrc.nist.gov/pubs/sp/800/61/r3/final>; NIST SP 800-53 Rev. 5, IR-4, AU-2 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| IR-CONTAINMENT-001 | Pre-Authorized Network Isolation and Segment Quarantine Procedures | Required | `NOT-TESTED` | | | | |
| IR-CONTAINMENT-002 | Compromised Identity Suspension and Session Token Revocation | Required | `NOT-TESTED` | | | | |
| IR-CONTAINMENT-003 | Endpoint Host Quarantine and Workload Cordon Execution | Required | `NOT-TESTED` | | | | |
| IR-CONTAINMENT-004 | Cloud Control-Plane Lockdown and Compromised Key Quarantining | Required | `NOT-TESTED` | | | | |
| IR-CONTAINMENT-005 | Containment Blast-Radius Verification and Business Continuity Guardrails | Recommended | `NOT-TESTED` | | | | |
| IR-CONTAINMENT-006 | Automated SOAR Containment Playbooks with Human Approval Gates | Advanced | `NOT-TESTED` | | | | |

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
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 1 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-61 Incident Response Recommendations (3) — <https://csrc.nist.gov/pubs/sp/800/61/r3/final> — US-GOV-PUBLIC-DOMAIN
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> —
  US-GOV-PUBLIC-DOMAIN
- CIS Critical Security Controls (v8.1) — <https://www.cisecurity.org/controls> — PROPRIETARY-MEMBER-GATED

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
