# Database Network Exposure Security Checklist

## Metadata

- **Checklist ID:** DB-NETWORK
- **Domain:** 06 · Database Security
- **Version:** 1.0.0
- **Status:** Draft
- **Review State:** Authoring Complete
- **Created:** 2026-11-20
- **Last Reviewed:** 2026-11-20
- **Review Frequency:** Annual
- **Applicable Environments:** Relational, document, and NoSQL database servers (on-premises and
  cloud-managed)
- **Maintainer:** NaaB Security Checklist Maintainers

## 1. Purpose

Database network exposure governs the network-layer visibility, routing topology, listener interface binding, and firewall filtering
applied to database server listeners. Because databases are backend storage repositories designed strictly for application-to-database
communication, exposing database listeners to untrusted network segments—and especially the public Internet—constitutes one of the most
severe and easily exploitable configuration defects in information security.

Ransomware operators and automated threat actors scan the public Internet continuously for open database ports (PostgreSQL 5432,
MySQL 3306, Microsoft SQL Server 1433, Oracle 1521, MongoDB 27017, Redis 6379), exploiting unpatched buffer overflows, brute-forcing weak
credentials, or extracting unencrypted data. A secure database network architecture isolates databases within private, non-routable
subnets, binds listeners strictly to internal IP addresses or Unix domain sockets, enforces strict microsegmentation allowlists from
application tiers, brokers administrative connectivity through hardened bastions, and restricts outbound egress traffic to prevent
data exfiltration.

This checklist defines mandatory and recommended network security controls to eliminate unauthorized network access and minimize the
exposure surface of database listeners. It aligns with OWASP Top 10 (2025) A02:2025 (Security Misconfiguration), OWASP ASVS v5.0.0,
NIST SP 800-53 Rev. 5 System and Communications Protection (SC) family, and CIS Database Benchmarks.

## 2. Scope

**In scope**

- Eliminating public Internet routing, public IP assignment, and dual-homed database listeners.
- Hardening database daemon listener interface binding (binding to specific private IPs or Unix sockets).
- Evaluating non-standard listener port allocation and reconnaissance mitigation.
- Enforcing network microsegmentation and default-deny firewall/security group rules.
- Deploying secure, audited database bastion jump hosts and Zero Trust Network Access (ZTNA) gateways.
- Inspecting native database protocol traffic via database-aware firewalls and activity monitors.
- Restricting outbound egress traffic and blocking access to cloud instance metadata services.

**Out of scope**

- Database encryption in transit (TLS cipher suites and certificates) is detailed in
- encryption in transit controls (planned, DB-ENCTRANSIT). Network-layer firewall baseline rules are governed in Domain 02
- (`NET-FW`).

## 3. Applicability

These requirements apply across all systems and service boundaries defined in Scope above.

Securing database network exposure requires multi-layered network containment:

1. **Private Subnet Isolation:** Database instances reside in private database tiers that lack Internet gateways or public routing
   tables. In cloud environments (AWS, Azure, GCP), databases reside in private subnets with no public IPv4 addresses and no public
   IPv6 allocations.
2. **Listener Interface Binding:** Database daemons default to listening on all available interfaces (`0.0.0.0` or `::`). Hardening
   the `listen_addresses` or `bind-address` parameter ensures the socket listens exclusively on internal management adapters or local
   domain sockets.
3. **Application Tier Microsegmentation:** Firewalls and cloud security groups implement stateful packet filtering that permits inbound
   connections to the database port strictly from explicitly identified application server instances or security groups. All other
   inbound traffic is dropped silently.
4. **Isolated Administrative Access:** Direct administrative connections from human workstations to database ports are prohibited.
   All DBA interventions route through a hardened bastion host or ZTNA proxy that terminates client traffic, logs sessions, and enforces
   multi-factor authentication.
5. **Egress Restriction:** Database servers have no legitimate business requirement to initiate outbound Internet connections. Outbound
   egress is blocked by default, neutralizing reverse-shell payloads and preventing exfiltration to attacker-controlled C2 servers.

## 4. Prerequisites

- **Access required:** Read-only DBA / audit metadata access to database system catalogs, configuration
  files, and vendor management consoles.
- **Permissions:** Catalog and parameter inspection privileges (`VIEW SERVER STATE`,
  `pg_read_all_settings`, `SHOW VARIABLES`, or equivalent read-only audit roles).
- **Preparation:** Coordinate active negative connection or privilege-escalation probes against staging
  instances rather than live production.
- **Authorisation:** Verification must be performed with written authorization of the database and
  application owners.

Evaluating database network exposure combines port scanning, routing table audits, and network configuration reviews:

- **External Attack Surface Scanning:** Execute port scans from the public Internet against all organizational IP ranges to verify that
  no database listener ports (3306, 5432, 1433, 1521, 27017) are reachable or open.
- **Routing and Subnet Audits:** Review cloud VPC and on-premises network routing tables to ensure database subnets lack default routes
  to Internet Gateways (IGWs).
- **Daemon Configuration Review:** Inspect daemon configuration files (`postgresql.conf`, `my.cnf`, `mongod.conf`) to verify that
  `bind-address` or `listen_addresses` does not specify wildcard `0.0.0.0` or `*`.
- **Egress Dropping Verification:** Initiate outbound connection probes (e.g., `curl` or `ping`) from database host operating systems to
  external Internet IP addresses and cloud metadata services (`169.254.169.254`) to confirm egress blocking.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### DB-NETWORK-001 Complete Isolation from Public Internet Routing

- **Requirement:** Database servers, managed cloud database instances, and cluster replica nodes MUST NOT be assigned public IP
  addresses (IPv4 or IPv6) and MUST NOT be reachable from the public Internet. Databases MUST reside exclusively in dedicated, private,
  isolated database subnets that lack Internet Gateway routes. In cloud environments, managed database instances MUST have public
  accessibility disabled (e.g., AWS RDS `PubliclyAccessible = false`, Azure SQL Public Network Access = `Disabled`, GCP Cloud SQL
  `ipv4Enabled = false` with Private IP enabled).
- **Security Objective:** Eliminate the external attack surface of database servers, ensuring that Internet-based port scans and
  automated vulnerability exploitation cannot reach database listeners.
- **Risk:** Publicly accessible databases are targeted within minutes by automated scanners, resulting in credential brute-forcing,
  ransomware encryption of database files, and massive data exfiltration.
- **Applicability:** All relational, document, and NoSQL databases across cloud and on-premises environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect network interface configurations across all database virtual machines and bare-metal servers (`ip addr` or `Get-NetIPAddress`).
  2. Verify that no public, routable IP addresses are bound to any database server network interface.
  3. In cloud consoles, query database instance properties to confirm that public access flags are disabled.
  4. Review subnet routing tables to confirm that the database subnet lacks a route to an Internet Gateway (`0.0.0.0/0 -> igw`).
  5. Execute an external Nmap scan from the Internet against the organization's public IP blocks to confirm database ports are unreachable.
- **Expected Result:** Database servers possess zero public IP addresses; database subnets have no Internet gateway routes.
- **Evidence:** Network interface configurations, cloud database configuration exports, and external port scan reports.
- **Remediation:** Disable public accessibility on cloud databases, re-provision instances into private VPC subnets, and revoke public
  IP allocations from database network interfaces.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5,
  AC-4, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-NETWORK-002 Specific IP Binding and Listener Address Hardening

- **Requirement:** Database daemon listener configurations MUST bind specifically to authorized private internal network interfaces
  or local Unix domain sockets. Database engines MUST NOT bind to wildcard addresses (`0.0.0.0`, `::`, or `*`) that expose the service
  on all network adapters. On servers with dual network interfaces (e.g., a management network and a storage network), the database
  listener MUST bind only to the adapter dedicated to authorized application traffic.
- **Security Objective:** Prevent unintentional service exposure across unintended network adapters (such as backup, out-of-band
  management, or public interfaces).
- **Risk:** Wildcard binding (`0.0.0.0`) exposes database listeners to all current and future network interfaces added to the host,
  potentially bypassing perimeter firewalls if a secondary interface with external routing is attached.
- **Applicability:** All self-managed database daemon installations.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect database configuration files: in PostgreSQL check `listen_addresses`, in MySQL check `bind-address`, in MongoDB check
     `net.bindIp`.
  2. Verify that the configured value specifies an explicit private IP address (e.g., `10.10.2.50`) or localhost, not `0.0.0.0` or `*`.
  3. Execute `ss -tulpn` or `netstat -an` on the database server host operating system.
  4. Confirm that the database process listening socket is bound to the specific private IP address rather than wildcard
     `*:port` or `0.0.0.0:port`.
  5. Attempt to connect to the database via unauthorized network interfaces on the host and verify connection failure.
- **Expected Result:** Database daemons bind strictly to designated private IP addresses; wildcard listener bindings are absent.
- **Evidence:** Operating system socket status (`ss -tulpn`) outputs and database configuration file excerpts.
- **Remediation:** Edit the database configuration file (e.g., `bind-address = 10.10.2.50` in `my.cnf`, or `listen_addresses = '10.10.2.50'`
  in `postgresql.conf`), and restart the database service.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; PostgreSQL Documentation —
  <https://www.postgresql.org/docs/>; MySQL Reference Manual — <https://dev.mysql.com/doc/refman/8.4/en/>;
  NIST SP 800-53 Rev. 5, CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-NETWORK-003 Non-Standard Listener Port Assignment and Port Obfuscation

- **Requirement:** Organizations SHOULD evaluate the risk of default database listener port exposure (e.g., 5432, 3306, 1433, 1521, 27017).
  Where database servers reside in internal shared network segments or multi-purpose subnets where internal port scanning is an active
  threat vector, administrators SHOULD configure non-standard listener ports. However, port obfuscation MUST NOT be treated as a
  substitute for strong authentication, network microsegmentation, or firewall controls.
- **Security Objective:** Reduce opportunistic reconnaissance and automated worm propagation within internal networks.
- **Risk:** Worms and automated malware scanning internal subnets look specifically for standard database ports to target known exploits.
- **Applicability:** All self-managed database instances.
- **Priority:** Recommended
- **Verification Type:** Manual
- **Verification Procedure:**
  1. Inspect database configuration files for configured listener ports (`port` in PostgreSQL/MySQL).
  2. Confirm whether non-standard port assignments are implemented where mandated by organizational risk policies.
  3. Verify that all connecting application clients are updated to specify the custom port.
  4. Confirm that robust network firewall rules and authentication mechanisms are active alongside the port configuration.
- **Expected Result:** Port configurations align with documented risk assessments, and firewall rules enforce access regardless of port.
- **Evidence:** Database configuration extracts showing assigned ports, and network firewall rules enforcing access controls.
- **Remediation:** Configure a non-standard listener port in database configuration (e.g., `port = 54321`), update client connection
  strings, and adjust firewall ingress rules accordingly.
- **References:** CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>; NIST SP 800-53 Rev. 5,
  CM-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>

### DB-NETWORK-004 Microsegmentation and Zero Trust Database Access Policies

- **Requirement:** Network firewalls, cloud security groups, and host-based packet filters (e.g., `nftables`, `ufw`, Windows Firewall)
  MUST enforce strict microsegmentation on all database servers. Ingress traffic to the database listener port MUST be permitted
  strictly from the explicit IP addresses or security group IDs of designated application servers or connection poolers. All other
  inbound network traffic MUST be dropped by default (`default deny`). Database servers MUST NOT accept ingress connections from general
  workstation subnets, guest Wi-Fi networks, or unauthorized application tiers.
- **Security Objective:** Restrict network traffic reaching the database to verified, authorized application workloads, preventing
  lateral movement and unauthorized network probing.
- **Risk:** Permissive network rules that allow entire subnets or arbitrary servers to reach database ports allow compromised web servers,
  developer workstations, or lateral-moving malware to attack the database.
- **Applicability:** All network firewalls, cloud security groups, and database host firewalls.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Review firewall rules, cloud security group configurations, or host packet filtering tables protecting the database.
  2. Verify that ingress rules explicitly whitelist only authorized application server IPs or security group IDs.
  3. Confirm the presence of a default-deny rule dropping all non-whitelisted traffic.
  4. Attempt a TCP connection to the database port from an unwhitelisted server or workstation in another subnet.
  5. Verify that the connection is dropped or rejected with no response.
- **Expected Result:** Database port is reachable only from whitelisted application servers; all other inbound traffic is blocked.
- **Evidence:** Firewall rulesets, cloud security group definitions, and network port scanning test transcripts proving rejection.
- **Remediation:** Restrict database security groups and firewall rules, removing overly broad subnet CIDRs (e.g., `/16` or `/8`) and
  specifying explicit application server security group references or `/32` IP addresses.
- **References:** NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS
  Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-NETWORK-005 Database Bastion and Jump Host Security

- **Requirement:** Direct network routing from engineer workstations to production database subnets MUST be prohibited. Where human
  administrative access is required for maintenance, connections MUST route through hardened, dedicated bastion jump hosts or Zero
  Trust Network Access (ZTNA) proxies. Bastions MUST enforce multi-factor authentication (MFA), originate from isolated management
  VPCs, terminate direct TCP forwarding from untrusted endpoints, record all administrative session keystrokes, and drop inactive
  connections after 15 minutes of inactivity.
- **Security Objective:** Provide an audited, hardened choke point for all human database administration, preventing compromised
  workstations from directly attacking database network ports.
- **Risk:** Allowing direct routing from laptops to databases means that malware or ransomware infecting a single engineer's laptop
  can directly access production database ports and compromise all data.
- **Applicability:** All remote administrative access paths to production database environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Attempt a direct TCP connection from an engineer workstation to a production database IP and port; verify it times out.
  2. Initiate an administrative connection through the approved bastion or ZTNA proxy (e.g., Teleport, AWS SSM Session Manager, Boundary).
  3. Verify that the bastion mandates multi-factor authentication before permitting session establishment.
  4. Verify that the bastion session is logged with the authenticated engineer identity, timestamp, and client IP.
  5. Leave the administrative session idle for 15 minutes and confirm automatic session termination.
- **Expected Result:** Direct workstation access is blocked; bastion mediates all administrative access with MFA, logging,
  and idle timeouts.
- **Evidence:** Network routing tables, bastion authentication logs, session recording captures, and idle timeout configuration files.
- **Remediation:** Deploy an identity-aware proxy or hardened bastion host in an isolated management subnet, block direct workstation
  routes, and mandate SSH key/certificate authentication backed by enterprise MFA.
- **References:** NIST SP 800-53 Rev. 5, AC-3, AC-17, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-NETWORK-006 Database Protocol Firewalling and Traffic Inspection

- **Requirement:** Organizations SHOULD deploy database-aware protocol firewalls, Database Activity Monitoring (DAM) agents, or eBPF
  network inspection tools between application tiers and database listeners. These tools MUST perform deep packet inspection on native
  database wire protocols (TDS, PostgreSQL protocol, MySQL protocol, Oracle TNS), detecting protocol anomalies, blocking unauthorized
  administrative commands (e.g., `SHUTDOWN`, `DROP DATABASE`), and alerting on suspicious bulk data export queries.
- **Security Objective:** Provide deep application-layer inspection of database traffic, detecting and preventing malicious commands
  even when transmitted over legitimate application connections.
- **Risk:** Standard network firewalls inspect only IP and port metadata, allowing SQL injection attacks or malicious DBA queries to
  pass undetected through open database ports.
- **Applicability:** High-assurance database environments processing sensitive, regulated, or mission-critical data.
- **Priority:** Recommended
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect network architecture to verify the deployment of database-aware firewalls or DAM inspection sensors.
  2. Transmit a malformed database wire protocol packet or crafted administrative statement from an application connection.
  3. Verify that the protocol inspection engine intercepts the anomaly and blocks or alerts on the execution.
  4. Review security operations dashboards to verify that database protocol alerts are ingested into SIEM systems in real time.
- **Expected Result:** Protocol-aware firewalls inspect database traffic, detect protocol anomalies, and block dangerous statements.
- **Evidence:** Database firewall rule configurations, DAM alert logs, and SIEM event correlation transcripts.
- **Remediation:** Deploy database activity monitoring (DAM) appliances (e.g., Imperva, IBM Guardium) or open-source eBPF network
  inspection filters to monitor and enforce protocol-level boundaries on database connections.
- **References:** NIST SP 800-53 Rev. 5, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

### DB-NETWORK-007 Cloud Metadata and Outbound Egress Isolation

- **Requirement:** Database server operating systems, container pods, and database virtual machines MUST be restricted by egress
  firewalls and cloud security groups from initiating arbitrary outbound connections to external Internet IP addresses and internal
  cloud instance metadata services (specifically `169.254.169.254` and `fd00:ec2::254`). Outbound connectivity MUST be restricted strictly
  to documented, necessary internal destinations (such as central backup storage endpoints, NTP servers, and centralized logging daemons).
  All other outbound egress traffic MUST be dropped by default (`default deny`).
- **Security Objective:** Prevent compromised database servers from exfiltrating data, establishing reverse shells to external C2
  servers, or harvesting cloud IAM instance credentials via SSRF or command execution vulnerabilities.
- **Risk:** If an attacker executes code on a database server (via UDF or OS command injection), unrestricted egress allows them to
  download attack tools, exfiltrate entire databases to external storage, or steal cloud IAM role credentials from the metadata service.
- **Applicability:** All cloud-hosted and virtualized database servers.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. Inspect outbound egress firewall rules and cloud security groups attached to database instances.
  2. Verify that outbound egress rules enforce a default-deny policy, whitelisting only essential internal services.
  3. From a test host in the same network segment, attempt an outbound connection to a controlled external endpoint
     you own (a routable address whose behaviour you can observe). (Probing unroutable documentation prefixes such
     as 203.0.113.0/24 proves nothing — they time out regardless of firewall policy.)
  4. Verify that the connection is refused or dropped by the egress firewall.
  5. Verify metadata-service protection by rule/policy inspection (IMDSv2-required hop-limit-1 configuration,
     security-group egress rules showing no route to 169.254.169.254) — do not harvest instance metadata from the
     database host as a "test": if the path is open, the probe itself collects the credentials.
- **Expected Result:** Database server cannot initiate outbound connections to the Internet or cloud metadata services.
- **Evidence:** Cloud security group egress rule exports and terminal transcripts demonstrating blocked outbound requests.
- **Remediation:** Remove `0.0.0.0/0` outbound allow rules from database security groups, apply host-based firewall rules blocking
  `169.254.169.254`, and enforce IMDSv2 with hop-limit 1 in AWS environments.
- **References:** NIST SP 800-53 Rev. 5, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>; CIS
  Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| DB-NETWORK-001 | Complete Isolation from Public Internet Routing | Required | NOT-TESTED | | | | |
| DB-NETWORK-002 | Specific IP Binding and Listener Address Hardening | Required | NOT-TESTED | | | | |
| DB-NETWORK-003 | Non-Standard Listener Port Assignment and Port Obfuscation | Recommended | NOT-TESTED | | | | |
| DB-NETWORK-004 | Microsegmentation and Zero Trust Database Access Policies | Required | NOT-TESTED | | | | |
| DB-NETWORK-005 | Database Bastion and Jump Host Security | Required | NOT-TESTED | | | | |
| DB-NETWORK-006 | Database Protocol Firewalling and Traffic Inspection | Recommended | NOT-TESTED | | | | |
| DB-NETWORK-007 | Cloud Metadata and Outbound Egress Isolation | Required | NOT-TESTED | | | | |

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

- CIS Benchmarks — <https://www.cisecurity.org/cis-benchmarks> — PROPRIETARY-MEMBER-GATED
- NIST SP 800-53 Security and Privacy Controls (5.2.0) — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>
  — US-GOV-PUBLIC-DOMAIN
- PostgreSQL Documentation (16 / 17) — <https://www.postgresql.org/docs/> — PostgreSQL License
- MySQL Reference Manual (8.4 LTS) — <https://dev.mysql.com/doc/refman/8.4/en/> — GPLv2 / Commercial

---

_Contributions to this checklist are welcome. See
[`docs/00-overview/contributing-checklist.md`](../00-overview/contributing-checklist.md)
for the authoring standards, the control identifier rules and the validation requirements._
