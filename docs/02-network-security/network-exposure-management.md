# Network Exposure Management

## Metadata

- **Checklist ID:** NET-EXPOSE
- **Domain:** 02 · Network Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete

- **Created:** 2026-11-12
- **Last Reviewed:** 2026-11-12
- **Review Frequency:** Monthly
- **Applicable Environments:** All environments that operate any internet-facing service, or that consume cloud or third-party services
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Everything in this domain assumes a boundary. A firewall rule, a segmentation policy and
a monitoring capability all act on the assumption that the environment knows what it
exposes. That assumption fails quietly: a service is published, a certificate is issued,
a cloud resource is created with a public address, and the exposure record is never
updated because nothing required it to be.

This checklist verifies that the organisation knows what it exposes to the internet, to
partners and to the public internet's intermediaries, that each exposure has a business
requirement and an owner, that the exposure is terminated at a controlled edge rather
than at the protected host itself, and that the inventory of exposure is reconciled
against reality rather than trusted.

The controls treat discovery as a control rather than as a test. An inventory that is
only updated by hand describes what the organisation believes it exposes, which is a
different and weaker statement than what it does expose.

## 2. Scope

**In scope**

- The inventory of internet-facing assets and the ownership of each entry
- The business requirement that justifies each exposed service
- The edge termination of exposed services and the avoidance of direct exposure
- The discovery of exposure by authorised external scanning and the definition of the
  scanning scope
- The reconciliation of discovered exposure against the inventory
- The exposure of management and administrative interfaces
- The exposure created by third parties, cloud services and unmanaged services
- The review cycle that keeps the inventory current

**Out of scope**

- The firewall configuration that enforces the edge — see
  [Firewall Security](firewall-security.md)
- The segmentation behind the edge — see
  [Network Segmentation and Isolation](network-segmentation.md)
- The TLS configuration of the exposed endpoints — see
  [TLS Configuration](tls-configuration.md)
- The vulnerability management of the exposed applications — see
  [09 · DevSecOps & Software Development Security](../09-devsecops-security/index.md)
- The incident handling of an exploitation of an exposed service — see
  [15 · Incident Response](../15-incident-response/index.md)

## 3. Applicability

Every control applies to any environment with an internet-facing service. Controls that
depend on the presence of a particular kind of exposure state that dependency.

The discovery and reconciliation controls bind to whatever discovery capability the
environment operates — an external attack-surface scanning service, an internal scanner
with an outside vantage point, or the periodic review of the edge configuration. The
requirement is that exposure is determined by observation rather than by assumption.

## 4. Prerequisites

- **Access required:** the asset inventory, the edge configuration, the DNS record set,
  the certificate inventory, the cloud resource inventory, and the discovery tool's
  configuration and results.
- **Permissions:** read access to the inventory and to the edge configuration. Running
  an external scan is a **disruptive** check: see the safety section below.
- **Preparation:** establish the organisation's address ranges — the public
  address blocks, the domain names and the cloud provider accounts — that constitute
  the organisation's exposure. A discovery scan against an address range that belongs to
  somebody else is not permitted and is not an acceptable way to find exposures.
- **Authorisation:** the discovery scan is an **active** check that generates traffic
  against the organisation's own systems from an external vantage point. It requires
  written authorisation naming the source addresses, the target ranges, the ports, the
  test window and the rate limit, and it must be agreed with the owners of the systems
  being scanned. Where the organisation operates an external attack-surface
  management service under contract, the service's own terms are the authorisation.

### Verification safety

| Control | Type | Disruptive? |
|---|---|---|
| NET-EXPOSE-001, NET-EXPOSE-002 | Passive inventory review | No |
| NET-EXPOSE-003 | Passive configuration review | No |
| NET-EXPOSE-004 | **Active** external discovery | Yes — generates traffic against production services; requires authorisation |
| NET-EXPOSE-005 | Passive reconciliation of discovery results | No |
| NET-EXPOSE-006 | Passive configuration review | No |
| NET-EXPOSE-007 | Passive inventory review | No |
| NET-EXPOSE-008 | Passive record review | No |

An external discovery scan is the one genuinely disruptive activity in this checklist.
Even a port connection attempt against a production service can trip a rate limiter,
trigger an intrusion detection rule or consume a connection slot on a service that has
a small connection budget. The scan must therefore be rate-limited, must exclude the
services the organisation has declared sensitive, and must be run in a window agreed
with the service owners. Where the organisation already operates a contracted external
discovery service, its scheduled reports are the evidence and no additional scan is
run as part of this assessment.

## 5. Security Checklist

### NET-EXPOSE-001 An Authoritative Inventory of Internet-Facing Assets Exists, With an Owner for Each Entry

- **Requirement:** The environment maintains a single authoritative record of every
  internet-facing asset, and for each entry it records the asset's identity, the
  address or name through which it is reached, the ports that are open on it, the
  service or protocol behind each port, the owning team, the business function, and
  the date the entry was last confirmed.
- **Security Objective:** The organisation knows exactly what it publishes, so that
  every other control can act on a definite set.
- **Risk:** Exposure management cannot begin without a definitive list. An inventory
  assembled from several partial sources — the DNS records, the certificate
  transparency logs, the firewall rules — each of which shows a different subset,
  produces a picture that is wrong in a way nobody can see. The entries with no owner
  are the ones that are never reviewed.
- **Applicability:** Applies to every environment with an internet-facing service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the inventory exists and that it is authoritative — that the other
     inventories in the environment refer to it rather than duplicating it.
  2. Confirm that each entry carries all the fields in the requirement, and count the
     entries with a missing field or a missing owner.
  3. Confirm that the inventory's address ranges and domain names match the
     organisation's actual registered and allocated ranges. The ranges the
     organisation holds can be confirmed against the registry records for its address
     space and against the provider's account records.
  4. Confirm the date of the last confirmation for each entry and that entries with a
     stale confirmation date are identified.
  5. Confirm that the inventory includes the assets that are published but not
     administered by the network team — a marketing site hosted by an agency, a
     partner-run service, a personal domain.
- **Expected Result:** A single authoritative inventory exists, every entry has the
  required fields and an owner, and the inventory's scope matches the organisation's
  actual registered and allocated address space and domains.
- **Evidence:** The inventory with its field completeness and ownership statistics, the
  registry and provider records it was reconciled against, and the stale-entry list.
- **Remediation:** Reconcile the inventory against the registry, the provider accounts
  and the certificate transparency records, and correct the scope. Assign an owner to
  every entry without one, and record a review date for each.
- **References:** NIST SP 800-53 Rev. 5, CM-8, System Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-115, Technical Guide
  to Information Security Testing and Assessment, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-EXPOSE-002 Every Internet-Facing Service Has a Documented Business Requirement and an Accountable Owner

- **Requirement:** Every internet-facing service in the inventory states the business
  requirement that justifies its exposure, the consequence of withdrawing it, the
  alternative to exposure if one exists, and a named accountable owner, and each
  service is either re-approved at the review interval or withdrawn.
- **Security Objective:** Exposure is a decision that somebody made and can explain,
  rather than an accumulation of decisions nobody recalls making.
- **Risk:** Exposure that survives its purpose is the normal state of most estates. The
  service was required for a campaign, a supplier integration, a temporary
  demonstration, or a function that has since been moved internally. Nobody removes it,
  because removing it requires a decision and nobody knows it exists.
- **Applicability:** Applies to every entry in the internet-facing inventory.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm each entry records the business requirement, the consequence of
     withdrawal, the alternative and the owner.
  2. Confirm the accountable owner is an accountable role rather than an individual
     whose accountability ends when they leave, and confirm the review date for each
     service.
  3. Select a sample of entries and confirm the stated requirement matches the actual
     service and that the alternative — if one is claimed — is feasible.
  4. Confirm that services whose requirement has lapsed are either withdrawn or have a
     recorded, dated decision to retain them.
  5. Confirm that the exposure is proportionate: that a service exposed for a low
     sensitivity does not carry a high sensitivity's data or its administration
     interface.
- **Expected Result:** Every exposed service has a current, specific business
  requirement and a named accountable owner.
- **Evidence:** The inventory with its requirement and owner fields, the sample
  review records, and the withdrawal decisions.
- **Remediation:** Complete the requirement and ownership fields for every entry, and
  withdraw the services whose requirement has lapsed. Where withdrawal is blocked by a
  dependency that is not documented, record that dependency as a separate finding.
- **References:** NIST SP 800-30 Rev. 1, Guide for Conducting Risk Assessments,
  Section 3 — <https://csrc.nist.gov/pubs/sp/800/30/r1/final>; NIST SP 800-53 Rev. 5,
  CM-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### NET-EXPOSE-003 Internet-Facing Services Are Terminated at a Controlled Edge Rather Than Exposed Directly

- **Requirement:** Each internet-facing service is terminated at a controlled edge —
  a reverse proxy, a gateway, a web application firewall or an equivalent — and the
  protected host or the internal service behind it does not accept connections
  directly from the internet, and the edge applies the organisation's transport,
  filtering and rate-limiting requirements before the traffic reaches the origin.
- **Security Objective:** The exposed host is not the thing that is attacked.
- **Risk:** A service published directly on a host exposes that host's entire
  interface surface, its operating system, its management interfaces and its
  vulnerabilities. The edge exists precisely so that the origin does not have to
  defend itself, and where the origin is published directly the edge's protections
  are bypassed entirely, whether or not the edge is configured well.
- **Applicability:** Applies to every internet-facing service. A service that cannot be
  proxied — a protocol with no proxy equivalent — records the direct exposure as a
  finding with the compensating control applied.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. For each internet-facing entry, identify the enforcement point through which the
     traffic reaches the origin, and confirm that the origin's own address is not
     published and is not reachable from the internet.
  2. Confirm the edge's controls: that the transport is terminated or passed at the
     edge as the design requires, that the filtering and rate limiting are configured,
     and that the edge's own administrative interface is not exposed.
  3. Confirm that the edge hides the origin's address from the client — that the
     response does not disclose the origin's address or its internal hostname. From an
     authorised test host, the response headers and body are inspected; the command
     requires no privilege on the origin.
  4. Confirm that a connection made directly to the origin's address from outside is
     refused. This is an **active** check, requires authorisation, and is performed
     only where the organisation's exposure policy permits it.
  5. For cloud environments, confirm that the origin's security group or network
     security rules admit the edge's addresses and not the internet.
- **Expected Result:** Every internet-facing service is reached through a controlled
  edge, and the origin is not directly reachable.
- **Evidence:** The edge configuration, the origin's address and its reachability
  rules, the response inspection, and the direct-connection test result.
- **Remediation:** Place the origin behind the edge and restrict its reachability
  rules to the edge's addresses. Where the origin's address is already published,
  change it as a coordinated change with the edge reconfigured first and the origin
  address retired second, because the reverse order produces an outage.
- **References:** NIST SP 800-41 Rev. 1, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-53 Rev. 5, SC-7,
  Boundary Protection — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST
  SP 800-207, Section 3.1 — <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-EXPOSE-004 External Exposure Is Discovered by Authorised Scanning, and the Scanning Scope Is Defined

- **Requirement:** The organisation operates a capability that determines its external
  exposure from an outside vantage point, the scope of that discovery is defined — the
  address ranges, the domain names, the cloud provider accounts and the ports it
  covers — the discovery is rate-limited and excludes the services the organisation has
  declared sensitive, and the discovery results are retained.
- **Security Objective:** The exposure record is produced by observation, not by
  recollection.
- **Risk:** A hand-maintained inventory records intention. An internet-wide scan
  records fact. The gap between them is where the exposure that nobody knows about
  lives: a forgotten subdomain, a certificate issued for a name nobody remembers
  registering, a cloud resource whose public address was assigned automatically.
- **Applicability:** Applies to every environment with an internet-facing service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the discovery capability and its vantage point. The vantage point must be
     outside the organisation's perimeter; a scan from inside the network cannot see an
     exposure that is hidden from the interior.
  2. Confirm the defined scope, and that the scope covers the organisation's
     registered address space, its domain names and its cloud accounts. The address
     space is confirmed against the registry records; the cloud accounts are confirmed
     against the provider's account inventory.
  3. Confirm the discovery cadence, the rate limit and the exclusion list, and that
     the exclusions are reviewed rather than accumulated.
  4. Confirm the results are retained for a period sufficient to establish whether a
     newly observed exposure is new.
  5. Confirm that the discovery covers more than open ports — that it identifies the
     service behind each port and the certificate presented, since a port that was
     already open for a legitimate service may have changed its service entirely.
- **Expected Result:** A discovery capability exists with an outside vantage point, a
  defined and complete scope, a bounded rate, and retained results.
- **Evidence:** The discovery configuration, the scope definition, the rate and
  exclusion configuration, the cadence, and the retained results for a sample period.
- **Remediation:** Extend the scope to the ranges, names and accounts that are not
  covered, and record the discovery cadence. Where no external vantage point is
  available, contract one rather than relying on an internal scan, and record the
  limitation as a finding.
- **References:** NIST SP 800-115, Technical Guide to Information Security Testing and
  Assessment, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-53 Rev. 5, RA-5,
  Vulnerability Monitoring and Scanning —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### NET-EXPOSE-005 Discovered Exposure Is Reconciled Against the Inventory and Investigated

- **Requirement:** The discovery results are compared against the inventory at a defined
  interval, and every discovered service that does not appear in the inventory is
  investigated, and every inventory entry that is not discovered is investigated, and
  each investigation produces a recorded outcome — an inventory entry created, an
  inventory entry corrected, a service withdrawn, or a finding raised.
- **Security Objective:** The difference between the recorded exposure and the actual
  exposure is treated as a defect rather than as noise.
- **Risk:** Discovery results are read once, at the moment they are interesting, and
  then filed. The reconciliation is what converts a discovery into a maintained
  record, and it is the step that is most often skipped, because the discovery output
  looks like a list of assets rather than like a difference.
- **Applicability:** Applies to every environment with an internet-facing service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the reconciliation runs at the defined interval and that it produces a
     difference list in both directions.
  2. Confirm each difference has a recorded outcome and an owner.
  3. Review the difference list for the review period and confirm the outcomes are
     present, and identify any difference that was closed without an investigation.
  4. Confirm that a discovered service that cannot be attributed to a known owner is
     investigated as a potential unauthorised exposure rather than being closed as
     "not ours".
  5. Confirm that an inventory entry that is no longer discovered is either
     withdrawn or has a recorded reason, such as the service having moved to an
     address the discovery does not cover.
- **Expected Result:** The inventory and the observed exposure are reconciled in both
  directions at a defined interval, and every difference has a recorded outcome.
- **Evidence:** The reconciliation output for the period, the outcome records, and the
  investigation records for unattributed discoveries.
- **Remediation:** Perform the reconciliation as a scheduled task with a named owner,
  and require an outcome for every difference. Treat an unattributed discovered service
  as a security event until it is identified.
- **References:** NIST SP 800-115, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>; NIST SP 800-30 Rev. 1, Section 3 —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final>; NIST SP 800-53 Rev. 5, RA-5 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### NET-EXPOSE-006 Management and Administrative Interfaces Are Not Exposed to the Internet

- **Requirement:** No management, administration, monitoring or control interface is
  reachable from the internet, and the interfaces that would be used for such access —
  a jump host, a management appliance, an out-of-band interface — are themselves
  reached only from the designated administrative sources over an encrypted channel.
- **Security Objective:** The internet-facing surface contains no interface whose
  compromise yields control of the environment.
- **Risk:** Exposing a management interface publishes the most privileged function in
  the system behind a mechanism that is exposed to the whole internet. It is
  frequently introduced by convenience — a vendor's support tunnel, a temporary
  remote-access tool, a monitoring agent configured with an inbound listener — and
  frequently forgotten.
- **Applicability:** Applies to every environment with an internet-facing service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm from the discovery results that no discovered port is an administrative
     interface, and cross-check the discovery output against the inventory's entry for
     the host.
  2. Confirm that the inbound rules on the edge and on the cloud resources permit only
     the ports the inventory records, and that no rule permits a management port.
  3. Confirm that any remote administration path exists — a bastion host, a provider
     console, a vendor support tunnel — and that it is authenticated, encrypted,
     individually attributable and restricted to the administrative sources.
  4. Confirm that the vendor support tunnels and the remote administration tools that
     are in use are recorded in the inventory, with their purpose and their expiry.
- **Expected Result:** No administrative interface is reachable from the internet, and
  every remote administration path is authenticated, attributable and recorded.
- **Evidence:** The discovery results, the inbound rule sets, the remote administration
  inventory and its configuration.
- **Remediation:** Remove the inbound rule that exposes the management port and close
  it at the edge, and place the administration behind the designated path. Where a
  vendor support tunnel cannot be closed, restrict it to the vendor's published
  addresses, make it time-bounded, and record it in the inventory.
- **References:** NIST SP 800-53 Rev. 5, SC-7, Boundary Protection —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1, Section 4
  — <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-207, Section 3.1 —
  <https://csrc.nist.gov/pubs/sp/800/207/final>

### NET-EXPOSE-007 Third-Party, Cloud and Unmanaged Exposure Is Included in the Scope

- **Requirement:** The exposure inventory includes the exposure created by the
  organisation's cloud provider accounts, its managed service providers, its
  outsourced hosting, its marketing and campaign properties, its supplier-operated
  services that operate on the organisation's data, and any service the organisation
  uses that is neither administered nor hosted by it, and for each such entry the
  contract, the owner and the data processed are recorded.
- **Security Objective:** The organisation's exposure is assessed across every
  provider it depends on, not only across the estate it administers.
- **Risk:** A large part of an organisation's internet surface is operated by somebody
  else. A cloud account with a default public network setting, an agency-operated
  marketing site with the organisation's name in the certificate, or a supplier
  processing the organisation's data through its own platform are all exposure, and
  none of them appear in the network team's inventory. The supplier's vulnerability is
  the organisation's exposure.
- **Applicability:** Applies to every environment that consumes a cloud or third-party
  service. An organisation with no such dependency records this control as not
  applicable with a justification.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the inventory of provider accounts, and that each account's own resource
     inventory — including the public addresses assigned to it — is reconciled into
     the exposure record.
  2. Confirm the register of third-party services that operate on the organisation's
     data or provide a service under the organisation's name, and that each entry
     records the provider, the contract, the data processed and the owner.
  3. Confirm that the certificate transparency records for the organisation's domains
     have been reviewed, and that every name found is attributable to a known service
     in the inventory. The review is performed against the public certificate
     transparency logs and requires no privilege in the organisation.
  4. Confirm that the third-party entries are reviewed at the defined interval, and
     that a provider that no longer serves the organisation is removed.
  5. Confirm that the organisation's contractual position on the provider's security
     and on notification of incidents is recorded, and that the provider's own
     reporting is reconciled against what the organisation can observe.
- **Expected Result:** Every provider, account and third-party service that contributes
  to the organisation's exposure is in the inventory, and every certificate issued for
  the organisation's names is attributable.
- **Evidence:** The provider account list, the third-party register, the certificate
  transparency review output, and the provider reporting reconciliation.
- **Remediation:** Bring the provider accounts and third-party services into the
  inventory with their owners, and review the certificate transparency records
  periodically. Where a certificate is found that cannot be attributed, treat it as a
  finding and identify the holder before allowing it to remain.
- **References:** NIST SP 800-53 Rev. 5, CM-8, System Component Inventory —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-41 Rev. 1 —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final>; NIST SP 800-115, Section 4 —
  <https://csrc.nist.gov/pubs/sp/800/115/final>

### NET-EXPOSE-008 The Exposure Inventory Is Maintained and Reviewed on a Defined Cycle

- **Requirement:** The exposure inventory is reviewed at a defined interval, each
  review produces a dated record identifying the reviewer and the changes reviewed,
  the entries that require re-approval are re-approved or withdrawn at that review,
  and the addition of a new exposure triggers a review of the inventory rather than
  waiting for the cycle.
- **Security Objective:** The inventory remains a description of the present, not of
  the organisation's history.
- **Risk:** An inventory with no review cycle becomes a historical document. Each entry
  records what was true when it was created, and an entry that was created three years
  ago is indistinguishable from one created last week. The re-approval requirement is
  what makes the entry's continued existence a decision.
- **Applicability:** Applies to every environment with an internet-facing service.
- **Priority:** Required
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Confirm the review interval and confirm a dated review record exists for the
     interval, identifying the reviewer.
  2. Confirm that entries whose re-approval was due at that review were either
     re-approved or withdrawn, and record the count of each.
  3. Confirm that the addition of a new exposure — a new domain, a new certificate, a
     new cloud resource with a public address, a new published service — triggers a
     review of the inventory, and that the trigger is in the change procedure.
  4. Confirm that the inventory is the source used by the other controls in this
     checklist, and that the other inventories in the environment do not hold
     divergent copies of it.
  5. Confirm that the review record states what the reviewer did, not only that a
     review took place — the counts and the changes are what makes the record
     auditable.
- **Expected Result:** The inventory is reviewed at the defined interval with a dated
  and attributable record, entries are re-approved or withdrawn, and a new exposure
  triggers a review.
- **Evidence:** The review records for the period, the re-approval and withdrawal
  counts, and the change procedure that names the trigger.
- **Remediation:** Schedule the review with a named owner, require the re-approval or
  withdrawal of each due entry, and add the inventory update as a required step in
  the process that publishes a new service.
- **References:** NIST SP 800-53 Rev. 5, CM-8 —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; NIST SP 800-30 Rev. 1,
  Section 3 — <https://csrc.nist.gov/pubs/sp/800/30/r1/final>

## 6. Assessment Summary

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| NET-EXPOSE-001 | An Authoritative Inventory of Internet-Facing Assets Exists, With an Owner for Each Entry | Required | NOT-TESTED | | | | |
| NET-EXPOSE-002 | Every Internet-Facing Service Has a Documented Business Requirement and an Accountable Owner | Required | NOT-TESTED | | | | |
| NET-EXPOSE-003 | Internet-Facing Services Are Terminated at a Controlled Edge Rather Than Exposed Directly | Required | NOT-TESTED | | | | |
| NET-EXPOSE-004 | External Exposure Is Discovered by Authorised Scanning, and the Scanning Scope Is Defined | Required | NOT-TESTED | | | | |
| NET-EXPOSE-005 | Discovered Exposure Is Reconciled Against the Inventory and Investigated | Required | NOT-TESTED | | | | |
| NET-EXPOSE-006 | Management and Administrative Interfaces Are Not Exposed to the Internet | Required | NOT-TESTED | | | | |
| NET-EXPOSE-007 | Third-Party, Cloud and Unmanaged Exposure Is Included in the Scope | Required | NOT-TESTED | | | | |
| NET-EXPOSE-008 | The Exposure Inventory Is Maintained and Reviewed on a Defined Cycle | Required | NOT-TESTED | | | | |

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
| Total controls | 8 |
| Required — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Recommended — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |
| Advanced — PASS / FAIL / PARTIAL / NOT-TESTED / N/A | 0 / 0 / 0 / 0 / 0 |

**Assessor:** _To be completed during the assessment_
**Assessment date:** _To be completed during the assessment_
**Authorisation reference:** _To be completed during the assessment_
**Scope boundaries:** _To be completed during the assessment_ — the systems, networks,
applications and accounts actually in scope, and those explicitly excluded.

## 7. References

- NIST SP 800-30 Rev. 1, _Guide for Conducting Risk Assessments_ (2012) —
  <https://csrc.nist.gov/pubs/sp/800/30/r1/final> — US Government public domain
- NIST SP 800-41 Rev. 1, _Guidelines on Firewalls and Firewall Policy_ (2009) —
  <https://csrc.nist.gov/pubs/sp/800/41/r1/final> — US Government public domain
- NIST SP 800-53 Rev. 5, _Security and Privacy Controls for Information Systems and
  Organizations_ (2020, with update 1) —
  <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final> — US Government public domain
- NIST SP 800-115, _Technical Guide to Information Security Testing and Assessment_ (2008)
  — <https://csrc.nist.gov/pubs/sp/800/115/final> — US Government public domain
- NIST SP 800-207, _Zero Trust Architecture_ (2020) —
  <https://csrc.nist.gov/pubs/sp/800/207/final> — US Government public domain

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
