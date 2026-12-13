# Cloud Network Security Checklist

## Metadata

- **Checklist ID:** CLD-NETWORK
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

Cloud networking provides the communications fabric interconnecting virtual compute, managed databases, storage buckets, and external
clients. In flat or poorly segmented cloud environments, compromised perimeter assets can pivot laterally to backend data stores
without encountering inspection or access barriers. Furthermore, inadvertent internet gateways, unmonitored egress paths, and direct
public IP allocation to database nodes create immediate paths for data exfiltration and external compromise.
This checklist provides verifiable technical security requirements and assessment procedures for architecting and operating secure
cloud networks across AWS, Microsoft Azure, and Google Cloud Platform. It covers virtual network segmentation, security group least
privilege, encrypted hybrid transit gateways, private endpoints for managed cloud services, centralized egress inspection, Web
Application Firewall (WAF) shielding, and continuous VPC flow logging.

## 2. Scope

**In scope**

- Virtual Private Cloud (VPC / VNet) network topologies, multi-tier subnet zoning, and private routing boundaries.
- Stateful security groups, network security groups (NSGs), and stateless network access control lists (NACLs).
- Encrypted inter-region and hybrid transit infrastructure (AWS Transit Gateway, Azure Virtual WAN, GCP Cloud Interconnect).
- Private cloud service connectivity via AWS PrivateLink, Azure Private Endpoints, and GCP Private Service Connect.
- Centralized perimeter egress security, Next-Generation Firewall (NGFW) appliances, and domain allowlisting.
- Distributed Denial-of-Service (DDoS) mitigation and Layer 7 Web Application Firewall (WAF) filtering.
- Comprehensive network telemetry, VPC/VNet flow logging, and automated network anomaly detection.

## 3. Applicability

Requirements bind according to platform, service tier, and capability prerequisites specified in each control.

Enterprise cloud network security enforces Zero Trust segmentation across four discrete layers:

1. **Subnet-Level Tiering:** Workloads are partitioned into functional tiers: Public (Internet-facing ALBs only), Private Application
   (compute, microservices, container nodes), and Private Data (managed databases, storage accounts, cache nodes). Direct internet
   routes (via Internet Gateways) are restricted strictly to public subnets.
2. **Micro-Segmentation via Stateful Firewalls:** Security groups and NSGs act as virtual firewalls at the network interface (ENI/NIC)
   layer. Ingress and egress rules follow strict least-privilege principles, referencing source security groups or exact CIDRs.
3. **Private Service Integration:** Internal cloud workloads communicate with managed cloud APIs (e.g., S3, Key Vault, Cloud Storage)
   exclusively over private IP space using Private Endpoints or PrivateLink, eliminating traffic traversal across the public internet.
4. **Centralized Inspection and Egress Filtering:** Outbound traffic from private subnets traverses a centralized transit hub equipped
   with Next-Generation Firewalls (NGFW) or stateful proxy appliances to enforce SNI/DNS domain filtering and prevent C2 communication.

## 4. Prerequisites

- **Access required:** Read-only IAM/Security Auditor role across target cloud organizations, accounts,
  subscriptions, and projects (`aws sts get-caller-identity`, `az account show`, `gcloud auth list`).
- **Permissions:** Cloud posture read-only roles (e.g., AWS `SecurityAudit`/`ReadOnlyAccess`, Azure
  `Reader`/`Security Reader`, GCP `roles/iam.securityReviewer`).
- **Preparation:** Confirm target account/subscription/project scope, delegated administrator accounts,
  and active compliance standards before querying.
- **Authorisation:** Verification must be authorized in writing by cloud platform owners and scoped to
  designated accounts and regions.

Auditors and security engineers evaluating cloud network security MUST:

1. **Review Route Tables and Gateways:** Verify that private subnets contain no direct routes to Internet Gateways (`igw-`) or public
   internet destinations (`0.0.0.0/0`), routing outbound traffic solely through NAT gateways or centralized firewall hubs.
2. **Audit Security Group and NSG Rules:** Programmatically inspect all ingress and egress rules to ensure no unrestricted inbound
   access (`0.0.0.0/0`) is granted to sensitive ports (SSH 22, RDP 3389, databases).
3. **Inspect Transit Gateway and Peering Topologies:** Validate route propagation, peering encryption, and segment isolation between
   production and non-production virtual networks.
4. **Audit Private Endpoint Implementations:** Verify that access to cloud storage, databases, and key vaults is restricted to private
   VPC endpoints and that public network access is disabled on all managed services.
5. **Inspect Centralized Egress Controls:** Verify that egress traffic from private subnets undergoes stateful domain filtering and
   intrusion prevention inspection.
6. **Evaluate WAF and DDoS Protection:** Confirm that all public entry points (ALBs, API Gateways, CDNs) are shielded by managed WAF
   rule sets and automated rate limiting.
7. **Verify Flow Log Coverage:** Confirm that VPC/VNet flow logs are enabled across 100% of subnets and delivered to secure central
   storage for SIEM analysis.

### Verification safety

- Configuration file inspection, catalog queries, and read-only CLI checks are passive and safe during
  approved assessment windows.
- Active negative tests (connection or webhook rejection probes, DAST scans, or secret-push tests) MUST
  run exclusively in staging or non-production environments.

## 5. Security Checklist

### CLD-NETWORK-001 Virtual Private Cloud (VPC/VNet) Segmentation and Micro-segmentation Architecture

- **Requirement:** Organizations MUST architect cloud networks using distinct, isolated Virtual Private Clouds (AWS VPCs, Azure VNets,
  GCP VPCs) partitioned into strictly separated subnet tiers: (1) Public Ingress Subnets (reserved exclusively for load balancers and
  reverse proxies); (2) Private Application Subnets (compute instances, container nodes, serverless endpoints); and (3) Private Data
  Subnets (relational databases, document stores, caches). Data subnets MUST NOT possess route table associations to Internet Gateways
  or NAT Gateways. Direct inter-tier communication MUST be restricted to explicit port and protocol flows.
- **Security Objective:** Prevent lateral movement between infrastructure tiers and eliminate direct internet exposure for backend
  data storage and processing engines.
- **Risk:** Flat cloud network architectures allow attackers who compromise a single public web server to directly access internal
  databases, administrative services, and backend data stores without network hindrance.
- **Applicability:** All virtual networks, subnets, and routing configurations across all cloud environments.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect subnet route table associations: `aws ec2 describe-route-tables` and verify that private data subnets contain
     zero routes targeting an Internet Gateway (`igw-`) or NAT Gateway (`nat-`).
  2. In Azure, query route tables associated with database subnets: `az network route-table list` and confirm absence of default
     internet routes.
  3. In GCP, query VPC subnet routes: `gcloud compute routes list` and verify private subnets do not route to the default internet
     gateway without passing through a proxy/firewall appliance.
  4. Verify that production VPC CIDRs do not overlap with non-production or on-premises networks to avoid routing collisions.
- **Expected Result:** Tiered subnets exist across all VPCs; database subnets have zero internet route table targets.
- **Evidence:** VPC route table configuration dumps, subnet topology architecture diagrams, and routing policy verification logs.
- **Remediation:** Re-architect non-compliant VPCs into three-tier subnet models; remove internet routes from database and application
  subnets; deploy internal application load balancers between tiers.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-NETWORK-002 Stateful Security Groups and Network Access Control Lists (NACLs) Least Privilege

- **Requirement:** Organizations MUST enforce strict least-privilege ingress and egress rules on stateful host-level firewalls (AWS
  Security Groups, Azure Network Security Groups, GCP Firewall Rules). Ingress rules MUST NOT permit unrestricted access (`0.0.0.0/0`
  or `::/0`) to administrative ports (e.g., SSH 22, RDP 3389) or database listeners. Ingress rules MUST reference explicit source
  security groups, private IP CIDR ranges, or managed prefix lists. Outbound egress rules MUST restrict destination ports and IP ranges
  rather than permitting blanket outbound access to `0.0.0.0/0`. Stateless NACLs MUST be deployed as a secondary subnet-level defense.
- **Security Objective:** Restrict network traffic strictly to authorized operational pathways at both the virtual network interface
  (NIC) and subnet boundary layers.
- **Risk:** Permissive security groups permitting ingress from `0.0.0.0/0` expose internal management interfaces to automated brute-force
  attacks, port scanning, and remote exploitation within minutes of provisioning.
- **Applicability:** All cloud compute instances, network interfaces, load balancers, and managed database services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, scan for open administrative ingress rules:
     `aws ec2 describe-security-groups --filters Name=ip-permission.cidr,Values='0.0.0.0/0'`.
  2. Verify that zero security groups allow inbound traffic from `0.0.0.0/0` on ports 22, 3389, 1433, 3306, 5432, or 27017.
  3. In Azure, query NSG security rules permitting broad internet inbound access:
     `az network nsg rule list --resource-group <rg> --nsg-name <nsg-name>`.
  4. In GCP, inspect firewall rules for broad ingress allowances:
     `gcloud compute firewall-rules list --filter="direction=INGRESS AND allowed.ports:(22 OR 3389) AND sourceRanges:0.0.0.0/0"`.
  5. Inspect default security groups across all VPCs; verify that default security groups deny all inbound and outbound traffic.
- **Expected Result:** Zero security groups permit inbound administrative access from `0.0.0.0/0`; default security groups are restricted.
- **Evidence:** Security group rule audit scripts, NSG evaluation reports, and firewall rule analysis outputs.
- **Remediation:** Immediately revoke ingress rules permitting `0.0.0.0/0` on sensitive ports; restrict access to authorized corporate
  bastion/proxy CIDRs; restrict default security groups to deny all traffic.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, AC-3 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-NETWORK-003 Secure Cloud Interconnects and Encrypted Transit Gateways

- **Requirement:** Inter-VPC, inter-region, and hybrid on-premises cloud connectivity MUST be established exclusively through centralized,
  encrypted transit hub architectures (AWS Transit Gateway, Azure Virtual WAN, GCP Cloud Interconnect / HA Cloud VPN). All inter-region
  and hybrid network links MUST enforce cryptographic protection in transit using IPsec (minimum AES-256-GCM / SHA-384) or MACsec (IEEE
  802.1AE). Route tables across transit hubs MUST enforce strict route segmentation, preventing development or test virtual networks
  from establishing routing paths into production environments.
- **Security Objective:** Provide scalable, centralized, and cryptographically secure interconnectivity while preventing unauthorized
  cross-environment transit between environments of differing trust levels.
- **Risk:** Unmonitored direct VPC peering and unencrypted hybrid links expose sensitive internal traffic to eavesdropping and allow
  lateral movement across production and non-production boundaries.
- **Applicability:** All inter-VPC peering connections, hybrid dedicated interconnects, and transit gateways.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Transit Gateway route tables: `aws ec2 describe-transit-gateway-route-tables` and verify separate route tables
     for `Production` and `Non-Production` attachments without cross-propagation.
  2. In Azure, inspect Virtual WAN hub routing configurations: `az network vhub route-table list --resource-group <rg> --vhub-name <hub>`.
  3. In GCP, verify Cloud VPN and Interconnect encryption configurations: `gcloud compute vpn-tunnels list`.
  4. Inspect IPsec VPN tunnel settings; confirm encryption cipher is AES-GCM-256 or AES-CBC-256 with SHA-256+ integrity and DH Group 14+.
  5. Verify that direct VPC peering between production and development accounts does not exist.
- **Expected Result:** Transit hubs enforce strict route isolation between environments; all hybrid and cross-region traffic is encrypted.
- **Evidence:** Transit gateway route table dumps, VPN tunnel encryption parameters, and interconnect audit reports.
- **Remediation:** Disconnect non-compliant point-to-point VPC peerings; route all inter-network traffic through segmented transit
  gateways; mandate IPsec/MACsec encryption on all hybrid circuits.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, SC-8, SC-13 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-NETWORK-004 Private Endpoints and Cloud Service Virtual Network Integration

- **Requirement:** Workloads communicating with managed cloud platform services (e.g., AWS S3, DynamoDB, Secrets Manager; Azure Blob
  Storage, Key Vault, SQL Database; GCP Cloud Storage, Secret Manager) MUST connect exclusively via private endpoints (AWS PrivateLink,
  Azure Private Endpoints, GCP Private Service Connect). Cloud services MUST disable public network access and enforce resource-level
  firewall policies accepting connections solely from designated private endpoint network interfaces. DNS resolution in virtual networks
  MUST resolve managed service FQDNs to private IP addresses via private DNS zones.
- **Security Objective:** Eliminate data transmission over the public internet when accessing managed cloud APIs and prevent data
  exfiltration to external cloud tenants.
- **Risk:** Accessing cloud storage and secrets stores over public IP endpoints allows compromised workloads to exfiltrate proprietary
  data to attacker-controlled cloud storage buckets in foreign accounts.
- **Applicability:** All cloud workloads interacting with native cloud PaaS and SaaS services.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, verify VPC endpoints for critical services: `aws ec2 describe-vpc-endpoints` and verify private DNS is enabled.
  2. Inspect storage bucket policies; confirm access is restricted to authorized VPC endpoints via `aws:sourceVpce` condition keys.
  3. In Azure, verify Private Endpoints: `az network private-endpoint list` and confirm public network access is disabled on Key Vaults
     and Storage accounts (`az keyvault show --query "properties.publicNetworkAccess"`).
  4. In GCP, verify Private Service Connect endpoints: `gcloud compute forwarding-rules list`.
  5. Test DNS resolution inside a private VM; confirm service FQDN resolves to a private RFC 1918 address.
- **Expected Result:** Cloud services are accessible exclusively through private endpoints; public network access is disabled.
- **Evidence:** Private endpoint configurations, private DNS zone records, and service-level firewall denial test logs.
- **Remediation:** Provision private endpoints for all consumed PaaS services; update private DNS zones; toggle public network access
  to disabled across all managed storage and vault resources.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AC-4, SC-7, SC-8 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-NETWORK-005 Centralized Cloud Egress Filtering and Next-Generation Firewall (NGFW) Inspection

- **Requirement:** Outbound internet traffic originating from private cloud subnets MUST route through a centralized egress inspection
  hub equipped with stateful Next-Generation Firewalls (AWS Network Firewall, Azure Firewall Premium, GCP Cloud NGFW, or approved
  virtual firewall appliances). The egress firewall MUST: (1) enforce domain name (FQDN/SNI) allowlisting, denying outbound connections
  to unapproved domains; (2) perform TLS inspection or Server Name Indication (SNI) verification; (3) block direct outbound IP-based
  connections bypassing DNS; and (4) run Intrusion Prevention System (IPS) engines with automated signature updates to detect C2 traffic.
- **Security Objective:** Prevent malware beaconing, command-and-control (C2) communication, and unauthorized data exfiltration from
  compromised internal compute workloads.
- **Risk:** Unrestricted outbound internet egress through standard NAT gateways allows compromised instances to download malicious
  payloads, join botnets, and exfiltrate sensitive data to arbitrary internet destinations.
- **Applicability:** All private virtual networks and egress routing paths across the cloud estate.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect Network Firewall rule groups: `aws network-firewall describe-rule-group --rule-group-arn <arn>` and verify
     active stateful domain filtering rules.
  2. In Azure, inspect Azure Firewall policy: `az network firewall policy show --resource-group <rg> --name <policy>` and verify
     application rule collections enforce explicit target FQDN allowlists.
  3. In GCP, inspect Cloud NGFW enterprise rules: `gcloud compute network-firewall-policies rules describe <priority>`.
  4. Perform an egress validation test from a private instance: attempt an HTTP/HTTPS connection to an unapproved external IP and domain.
  5. Verify that the connection is blocked at the egress firewall and that a drop log event is generated in the central SIEM.
- **Expected Result:** All outbound internet traffic passes through centralized inspection; unlisted domains and raw IPs are dropped.
- **Evidence:** Firewall policy definitions, stateful rule group exports, and egress connection drop audit logs.
- **Remediation:** Route all 0.0.0.0/0 traffic from private subnets through a centralized inspection VPC/VNet; replace open NAT gateways
  with stateful Next-Generation Firewalls enforcing FQDN allowlists.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-7, SI-4, AC-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-NETWORK-006 Web Application Firewall (WAF) and Distributed Denial-of-Service (DDoS) Shielding

- **Requirement:** All internet-facing cloud endpoints (Application Load Balancers, API Gateways, CloudFront/CDN distributions, Azure
  Front Door, GCP Cloud Load Balancers) MUST be shielded by an active Web Application Firewall (AWS WAF, Azure WAF, Google Cloud Armor).
  WAF configurations MUST: (1) enable managed core rule sets protecting against OWASP Top 10 vulnerabilities (SQLi, XSS, SSRF, RCE);
  (2) enforce automated rate limiting to mitigate Layer 7 brute-force and scraping; (3) block known malicious IP reputation lists; and
  (4) operate in `Block` mode rather than passive `Count` mode in production. Cloud accounts MUST also enroll in managed DDoS protection
  (AWS Shield Advanced, Azure DDoS Protection, GCP Cloud Armor Adaptive Protection).
- **Security Objective:** Defend public cloud web services against application-layer exploits, bot abuse, and volumetric Distributed
  Denial-of-Service attacks.
- **Risk:** Exposing web applications and APIs without WAF and DDoS filtering leaves endpoints vulnerable to immediate automated
  exploitation, data theft via SQL injection, and availability collapse under volumetric attack.
- **Applicability:** All public-facing cloud load balancers, web applications, APIs, and edge CDN distributions.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, inspect WAF WebACL associations: `aws wafv2 list-resources-for-web-acl --web-acl-arn <arn>`.
  2. Verify that 100% of public ALBs and API Gateways are associated with an active WebACL.
  3. Verify that WebACL rules are set to `Block` action and include AWS Managed Rules (CommonRuleSet, KnownBadInputs, SQLi).
  4. In Azure, verify WAF policy state: `az network front-door waf-policy show --resource-group <rg> --name <policy>` and confirm
     policy mode is `Prevention`.
  5. In GCP, inspect Cloud Armor security policies: `gcloud compute security-policies describe <policy>`.
  6. Verify enterprise DDoS protection enrollment: `aws shield describe-drt-access` or `az network ddos-protection show`.
- **Expected Result:** 100% of public endpoints are protected by WAF in blocking mode; enterprise DDoS mitigation is operational.
- **Evidence:** WAF WebACL association manifests, rule group configuration dumps, and blocked request telemetry logs.
- **Remediation:** Associate mandatory WAF WebACLs to all internet-facing load balancers; transition rule actions from Count to Block;
  enable automated DDoS protection plans.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, SC-5, SC-7, SI-4 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

### CLD-NETWORK-007 VPC Flow Logging and Network Traffic Analysis

- **Requirement:** Organizations MUST enable network flow logging (AWS VPC Flow Logs, Azure VNet Flow Logs / Network Watcher, GCP VPC
  Flow Logs) across 100% of Virtual Private Clouds, subnets, and network interfaces. Flow logging configurations MUST: (1) capture both
  `ACCEPT` and `REJECT` traffic records; (2) use maximum aggregation intervals not exceeding 60 seconds; (3) capture extended flow
  metadata (TCP flags, packet source/destination, flow direction); and (4) export flow records continuously to a centralized,
  tamper-resistant security data lake with automated SIEM anomaly detection (e.g., DNS exfiltration, port scanning, lateral movement).
- **Security Objective:** Provide comprehensive, forensic-grade network telemetry across the entire virtual cloud fabric for threat
  hunting, incident investigation, and policy compliance verification.
- **Risk:** Without network flow logging, security teams have zero visibility into network traffic patterns, lateral movement, or data
  exfiltration during a security breach, making forensic reconstruction impossible.
- **Applicability:** All virtual networks, subnets, and elastic network interfaces across all cloud accounts.
- **Priority:** Required
- **Verification Type:** Automated
- **Verification Procedure:**
  1. In AWS, query flow log status for all VPCs: `aws ec2 describe-flow-logs`.
  2. Verify that flow logging is active on all VPCs, `TrafficType` is `ALL`, and `DeliverLogsStatus` is `SUCCESS`.
  3. Confirm that flow logs are delivered to a central S3 bucket or CloudWatch log group with encryption enabled.
  4. In Azure, verify Network Watcher flow log configuration:
     `az network watcher flow-log list --location <location>`.
  5. In GCP, verify VPC subnet flow log status: `gcloud compute networks subnets list --format="table(name,enableFlowLogs)"`.
  6. Confirm that SIEM ingestion pipelines actively parse flow logs and alert on port scanning and anomalous outbound data transfers.
- **Expected Result:** Flow logging is enabled across all VPCs and subnets; traffic records are centralized and monitored by SIEM.
- **Evidence:** Flow log configuration exports, central log ingestion metrics, and sample network flow query results.
- **Remediation:** Deploy organization-level policy guardrails (e.g., AWS Config rule `vpc-flow-logs-enabled`) mandating flow logs on
  all VPCs; automate flow log provisioning in landing zone IaC templates.
- **References:** CIS Benchmarks: Cloud Benchmarks — <https://www.cisecurity.org/cis-benchmarks/>;
  NIST SP 800-53 Rev. 5, AU-2, AU-12, SC-7 — <https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final>;
  AWS Security Documentation — <https://docs.aws.amazon.com/security/>;
  Microsoft Azure Security Documentation — <https://learn.microsoft.com/en-us/azure/security/>;
  Google Cloud Security Documentation — <https://cloud.google.com/security/best-practices>

## 6. Assessment Summary

Record the outcome of assessing this checklist. Priority is the implementation expectation
and is independent of the assessment result.

| Control ID | Control Title | Priority | Status | Finding / Observation | Evidence Ref. | Owner | Target Date |
|---|---|---|---|---|---|---|---|
| CLD-NETWORK-001 | Virtual Private Cloud (VPC/VNet) Segmentation and Micro-segmentation Architecture | Required | NOT-TESTED | | | | |
| CLD-NETWORK-002 | Stateful Security Groups and Network Access Control Lists (NACLs) Least Privilege | Required | NOT-TESTED | | | | |
| CLD-NETWORK-003 | Secure Cloud Interconnects and Encrypted Transit Gateways | Required | NOT-TESTED | | | | |
| CLD-NETWORK-004 | Private Endpoints and Cloud Service Virtual Network Integration | Required | NOT-TESTED | | | | |
| CLD-NETWORK-005 | Centralized Cloud Egress Filtering and Next-Generation Firewall (NGFW) Inspection | Required | NOT-TESTED | | | | |
| CLD-NETWORK-006 | Web Application Firewall (WAF) and Distributed Denial-of-Service (DDoS) Shielding | Required | NOT-TESTED | | | | |
| CLD-NETWORK-007 | VPC Flow Logging and Network Traffic Analysis | Required | NOT-TESTED | | | | |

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
